#!/usr/bin/env python3
"""
Builds the "Corvette Z06 GT3.R" SimHub dashboard.

Output (relative to the repository root):
  * dist\\Corvette Z06 GT3R Dash.simhubdash - import in SimHub Dash Studio
  * docs\\previews\\*.png - rendered previews of every screen

Requires Pillow:  pip install pillow
Edit the THRESHOLDS section below and re-run to customise the colour bands.
"""
import colorsys
import copy
import hashlib
import io
import json
import math
import os
import re
import uuid
import zipfile

from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONT_DIR = os.path.join(HERE, "assets", "fonts")
PREVIEW_DIR = os.path.join(HERE, "docs", "previews")
DIST_DIR = os.path.join(HERE, "dist")

DASH_NAME = "Corvette Z06 GT3R Dash"
TITLE = "Corvette Z06 GT3.R"
AUTHOR = "GibsonITSolutions"
DESCRIPTION = ("Version 1.0. Replica of the race display in the Chevrolet Corvette Z06 GT3.R. "
               "Pages: Race, Race Basic, Extended (brake temps, flags, fuel) and an automatic pit-limiter overlay "
               "with wheel-lockup quadrants. Low-glare night palette: map a button to SimHub's 'Toggle day/night "
               "brightness mode' or to this dash's 'Dash action A'. Designed for Assetto Corsa / ACC at 1280x720.")
W, H = 1280, 720
NS = uuid.UUID("6f1c2a52-2b51-4f5e-9d3c-0a6b7c5d9e21")  # stable GUIDs between builds

# ---------------------------------------------------------------- THRESHOLDS
PRESSURE_PSI = (26.0, 28.5)       # hot pressure window (blue below / green / red above)
CORE_TEMP_C = (70.0, 100.0)       # tyre core temperature window
BRAKE_TEMP_C = (200.0, 650.0)     # brake disc temperature window (Extended page)
PIT_LIMIT_DEFAULT_KMH = 80.0      # used when the game does not report the pit speed limit
PIT_ORANGE_BAND_KMH = 20.0        # orange when less than this above the limit, red above it
PIT_BAR_RANGE_KMH = 50.0          # side bars start filling this far above the limit
LOCK_LIGHT_RATIO = 0.80           # wheel surface speed / car speed below which a lock starts to show
LOCK_HEAVY_RATIO = 0.55           # ... and below which the quadrant is fully lit
LOCK_MIN_SPEED_KMH = 15.0
LOCK_MIN_BRAKE_PCT = 5.0
WHEEL_RADIUS_M = {"01": 0.340, "02": 0.340, "03": 0.355, "04": 0.355}

# ------------------------------------------------------------------- COLOURS
BG = "#FF121212"
VALUE = "#FFDCDCDC"
YELLOW = "#FFE1E33F"
LABEL = "#FFD2D2D2"
GEAR_GREEN = "#FF5CD626"
GEAR_RED = "#FFE42828"
GEAR_WHITE = "#FFE6E6E6"
SPLIT_GREEN = "#FF4CDB2C"
SPLIT_RED = "#FFF03030"

# ---------------------------------------------------------------- NIGHT MODE
# Night = SimHub's global "Toggle day/night brightness mode" XOR this dash's "Dash action A" press count.
_NIGHT_SUM = ("(if(isnull([DataCorePlugin.DayNightMode],'Day') = 'Night', 1, 0) + "
              "isnull(dashactioncount('ActionA'),0)) % 2")
NIGHT = f"({_NIGHT_SUM} = 1)"
DAY = f"({_NIGHT_SUM} = 0)"

# Hand-tuned low-glare equivalents; anything else goes through night_color()'s generic dimming.
NIGHT_MAP = {
    VALUE: "#FF8C8C8C",
    LABEL: "#FF7A7A7A",
    YELLOW: "#FFAA8A30",      # yellow -> dim amber (kinder to night vision)
    GEAR_WHITE: "#FF969696",
    GEAR_GREEN: "#FF3E9620",
    GEAR_RED: "#FFA82222",
    SPLIT_GREEN: "#FF3A9624",
    SPLIT_RED: "#FFA82626",
}
NIGHT_TEXT_ON_GRAY = "#FF9C9C9C"  # Yaw box: dark text on light gray by day, light text on dark gray by night


def night_color(c):
    if c in NIGHT_MAP:
        return NIGHT_MAP[c]
    a, r, g, b = (int(c.lstrip("#")[i:i + 2], 16) for i in (0, 2, 4, 6))
    if a == 0:
        return c
    h, s, v = colorsys.rgb_to_hsv(r / 255, g / 255, b / 255)
    if v < 0.16:
        v *= 0.45
    else:
        v, s = v * 0.58, s * 0.85
    r, g, b = (int(round(x * 255)) for x in colorsys.hsv_to_rgb(h, s, v))
    return f"#{a:02X}{r:02X}{g:02X}{b:02X}"

# fill-top, fill-bottom, border, corner tab, plate-top, plate-bottom, plate-border, text
PALETTES = {
    "neutral": ((10, 10, 10), (50, 50, 50), (86, 86, 86), (118, 118, 118), (54, 54, 54), (30, 30, 30), (98, 98, 98)),
    "blue":    ((2, 10, 18), (14, 80, 130), (54, 148, 216), (70, 150, 210), (20, 62, 96), (10, 38, 62), (42, 106, 152)),
    "green":   ((4, 18, 4), (30, 112, 22), (68, 192, 56), (80, 178, 68), (26, 82, 22), (14, 52, 12), (50, 132, 42)),
    "red":     ((22, 4, 4), (130, 22, 22), (222, 62, 62), (206, 80, 80), (92, 22, 22), (58, 12, 12), (162, 46, 46)),
    "magenta": ((24, 4, 16), (120, 16, 80), (206, 58, 152), (196, 76, 156), (86, 18, 60), (54, 10, 38), (152, 42, 112)),
    "gray":    ((172, 172, 172), (112, 112, 112), (242, 242, 242), (238, 238, 238), (206, 206, 206), (162, 162, 162), (250, 250, 250)),
    "pitred":  ((160, 26, 26), (104, 14, 14), (206, 52, 52), (220, 90, 90), None, None, None),
    "pitgreen": ((18, 66, 20), (8, 40, 10), (42, 122, 42), (70, 150, 70), None, None, None),
}

# ---------------------------------------------------------------------- FONTS
RUSSO, CHAKRA = "Russo One", "Chakra Petch"
FONT_FILES = {
    (RUSSO, "Normal"): "RussoOne-Regular.ttf",
    (CHAKRA, "Normal"): "ChakraPetch-Regular.ttf",
    (CHAKRA, "Medium"): "ChakraPetch-Medium.ttf",
    (CHAKRA, "SemiBold"): "ChakraPetch-SemiBold.ttf",
    (CHAKRA, "Bold"): "ChakraPetch-Bold.ttf",
}
FONT_METRICS = {RUSSO: (0.926, 0.279), CHAKRA: (0.992, 0.308)}  # ascent, descent (em) as used by WPF
CAP_HEIGHT = 0.70

# ------------------------------------------------------------- SIMHUB PATHS
G = "DataCorePlugin.GameData."
COMP = "DataCorePlugin.Computed."
RAW = "DataCorePlugin.GameRawData.Physics."
CORNERS = [("FL", "FrontLeft", "01"), ("FR", "FrontRight", "02"), ("RL", "RearLeft", "03"), ("RR", "RearRight", "04")]


def gd(name):
    return f"[{G}{name}]"


PU = f"isnull({gd('TyrePressureUnit')},'Psi')"
IS_KPA = f"({PU} = 'Kpa' || {PU} = 'KPa' || {PU} = 'kPa')"
PRESS_FMT = f"if({PU} = 'Bar', '0.00', if({IS_KPA}, '0', '0.0'))"

# Unit handling: every value is displayed in the unit configured in SimHub (Settings > Units, including any
# per-game override). SimHub already delivers the GameData readings, and the Computed fuel statistics derived from
# them, in that unit and publishes its name in
# GameData.TemperatureUnit / TyrePressureUnit / FuelUnit / SpeedLocalUnit ('Celcius'|'Fahrenheit'|'Kelvin',
# 'Psi'|'Kpa'|'Bar', 'Liters'|'Gallons', 'KMH'|'MPH'|'KTS'). Missing units fall back to SimHub's defaults.
# Colour thresholds stay in psi / °C, so the live values are converted back to those units for comparisons only.
TU = f"isnull({gd('TemperatureUnit')},'')"
IS_F = f"({TU} = 'Fahrenheit' || {TU} = 'Farenheit')"
IS_K = f"({TU} = 'Kelvin')"
TEMP_UNIT_TEXT = f"if({IS_F}, '°F', if({IS_K}, 'K', '°C'))"
FU = f"isnull({gd('FuelUnit')},'')"
IS_GAL = f"({FU} = 'Gallons' || {FU} = 'Gallon')"
FUEL_UNIT_TEXT = f"if({IS_GAL}, 'gal', 'L')"
SU = f"isnull({gd('SpeedLocalUnit')},'')"
IS_MPH = f"({SU} = 'MPH' || {SU} = 'Mph')"
IS_KTS = f"({SU} = 'KTS' || {SU} = 'Kts' || {SU} = 'Knots')"
SPEED_UNIT_TEXT = f"if({IS_MPH}, 'mph', if({IS_KTS}, 'kts', 'km/h'))"
SPEED_KMH = f"isnull({gd('SpeedKmh')},0)"
SPEED_USER = f"if({IS_MPH}, {SPEED_KMH} / 1.609344, if({IS_KTS}, {SPEED_KMH} / 1.852, {SPEED_KMH}))"
PIT_LIMIT = f"if(isnull({gd('PitLimiterSpeedMs')},0) > 0, {gd('PitLimiterSpeedMs')} * 3.6, {PIT_LIMIT_DEFAULT_KMH:g})"
LAP_FMT = "mm\\:ss\\:ff"

# ------------------------------------------------------- TC2 / WIPER / LIGHTS
# SimHub has no normalised property for these, so each sim's raw shared-memory field is read. Only the running
# sim's GameRawData paths exist (the others evaluate to null), so the per-sim terms can simply be chained.
RAW_ROOT = "DataCorePlugin.GameRawData."
ACC_G = "Graphics."                 # Assetto Corsa Competizione
EVO_E = "Graphics.electronics."     # Assetto Corsa EVO
EVO_I = "Graphics.instrumentation."
LMU_T = "PlayerNativeTelemetry."    # Le Mans Ultimate
CSP_C = "CSP.Car."                  # Assetto Corsa + Custom Shaders Patch (all zero without CSP)
IRT = "Telemetry."                  # iRacing (a variable only exists when the car has that control)


def rp(path):
    return f"[{RAW_ROOT}{path}]"


def _have(path):
    """Numeric field present and not a negative 'not available' marker."""
    return f"isnull({rp(path)},-1) >= 0"


def _first(*terms, default):
    expr = default
    for cond, val in reversed(terms):
        expr = f"if({cond}, {val}, {expr})"
    return expr


def _used(value_path, count_path):
    """AC/CSP and LMU always publish the field, so only trust it when the car reports having the control."""
    return f"(isnull({rp(count_path)},0) > 0 || isnull({rp(value_path)},0) > 0)"


# Yaw box = TC2 (TC cut); without a TC2 value it mirrors TC, as the Z06's Yaw is linked to TC.
TC2_VALUE = _first(
    (_have(ACC_G + "TCCut"), rp(ACC_G + "TCCut")),
    (_have(EVO_E + "tc_cut_level"), rp(EVO_E + "tc_cut_level")),
    (_used(LMU_T + "mTCCut", LMU_T + "mTCCutMax"), rp(LMU_T + "mTCCut")),
    (_used(CSP_C + "TractionControl2", CSP_C + "TractionControl2Modes"), rp(CSP_C + "TractionControl2")),
    (_have(IRT + "dcTractionControl2"), rp(IRT + "dcTractionControl2")),
    default=f"isnull({gd('TCLevel')},0)")
# Wiper level (0 = off); iRacing uses toggle/momentary activity, not an inferred speed.
WIPER_VALUE = _first(
    (_have(ACC_G + "WiperLV"), rp(ACC_G + "WiperLV")),
    (_have(EVO_I + "wiper_level"), rp(EVO_I + "wiper_level")),
    (_have(LMU_T + "mWiperState"), rp(LMU_T + "mWiperState")),
    (_have(CSP_C + "WiperMode"), rp(CSP_C + "WiperMode")),
    default=f"if(isnull({rp(IRT + 'dcToggleWindshieldWipers')},false) || "
            f"isnull({rp(IRT + 'dcTriggerWindshieldWipers')},false), 1, 0)")
# Headlights on (or flashing). iRacing intentionally uses flash-only feedback.
HEADLIGHTS_ON = "(" + " || ".join([
    f"isnull({rp(ACC_G + 'LightsStage')},0) > 0",
    f"isnull({rp(ACC_G + 'FlashingLights')},0) > 0",
    f"isnull({rp(EVO_I + 'main_light_stage')},0) > 0",
    f"isnull({rp(EVO_I + 'flashing_lights')},false)",
    f"isnull({rp(LMU_T + 'mHeadlights')},false)",
    f"isnull({rp(CSP_C + 'HeadlightsActive')},0) > 0",
    f"isnull({rp(CSP_C + 'FlashingLightsActive')},0) > 0",
    f"isnull({rp(IRT + 'dcHeadlightFlash')},false)",
]) + ")"

# AC's Extended Controls fuel map is exported by the UDP connector, not AC shared memory.
# The connector reports zero-based presets; only offset values from that source in AC.
UDP_MAP = "[UDPConnectorDataPlugin.FuelMap]"
UDP_FUEL_EXT_MAP = "[UDPConnectorDataPlugin.FuelExt_fuelMap]"
NATIVE_ENGINE_MAP = f"isnull({gd('EngineMap')},-1)"
ENGINE_MAP_VALUE = _first(
    (f"isnull({UDP_MAP},-1) >= 0", f"{UDP_MAP} + 1"),
    (f"isnull({UDP_FUEL_EXT_MAP},-1) >= 0", f"{UDP_FUEL_EXT_MAP} + 1"),
    default=NATIVE_ENGINE_MAP)
ENGINE_MAP_VALUE = f"if(isnull([DataCorePlugin.CurrentGame],'') = 'AssettoCorsa', {ENGINE_MAP_VALUE}, {NATIVE_ENGINE_MAP})"
ENGINE_MAP_TEXT = f"if({ENGINE_MAP_VALUE} < 0, '1', format({ENGINE_MAP_VALUE},'0'))"


def psi_expr(corner):
    v = f"isnull({gd('TyrePressure' + corner)},0)"
    return f"if({PU} = 'Bar', {v} * 14.5038, if({IS_KPA}, {v} * 0.145038, {v}))"


def degc_expr(v):
    return f"if({IS_F}, ({v} - 32) / 1.8, if({IS_K}, {v} - 273.15, {v}))"


def avg_fuel_per_lap():
    """Despite its name, Fuel_LitersPerLap is derived from GameData.Fuel, so it is already in the configured unit."""
    return f"isnull([{COMP}Fuel_LitersPerLap],0)"


def band_exprs(x, lo, hi):
    return {"blue": f"{x} < {lo:g}", "green": f"{x} >= {lo:g} && {x} <= {hi:g}", "red": f"{x} > {hi:g}"}


def band_of(x, lo, hi):
    return "blue" if x < lo else ("red" if x > hi else "green")


# =================================================================== ASSETS
SS = 4
ASSETS = {}


def lerp(a, b, t):
    return tuple(int(round(a[i] + (b[i] - a[i]) * t)) for i in range(len(a)))


def vgradient(size, top, bottom, gamma=1.0, scan=None):
    w, h = size
    col = Image.new("RGB", (1, h))
    px = col.load()
    for y in range(h):
        t = (y / max(1, h - 1)) ** gamma
        c = lerp(top, bottom, t)
        if scan and (y // scan[0]) % 3 == 0:
            c = tuple(int(v * scan[1]) for v in c)
        px[0, y] = c
    return col.resize((w, h), Image.NEAREST)


def chamfer_poly(x0, y0, x1, y1, tl, br):
    pts = []
    pts += [(x0 + tl, y0)] if tl else [(x0, y0)]
    pts += [(x1, y0)]
    pts += [(x1, y1 - br), (x1 - br, y1)] if br else [(x1, y1)]
    pts += [(x0, y1)]
    if tl:
        pts += [(x0, y0 + tl)]
    return pts


def poly_mask(size, pts, radius=0):
    m = Image.new("L", size, 0)
    ImageDraw.Draw(m).polygon(pts, fill=255)
    return m


def inset_poly(w, h, inset, tl, br):
    k = 0.4142 * inset
    tl2 = max(0, tl - k) if tl else 0
    br2 = max(0, br - k) if br else 0
    return chamfer_poly(inset, inset, w - 1 - inset, h - 1 - inset, tl2, br2)


def render_box(w, h, pal_name, tl=None, br=None, plate=None, fill_alpha=232, border_w=2.0):
    """Chamfered Bosch-style box. plate=(x0, y0, x1, y1) draws an inset label plate."""
    pal = PALETTES[pal_name]
    top, bot, border, tab = pal[0], pal[1], pal[2], pal[3]
    if tl is None:
        tl = max(12, min(26, round(h * 0.24)))
    if br is None:
        br = max(10, min(20, round(h * 0.18)))
    S = SS
    size = (w * S, h * S)
    rgb = Image.new("RGB", size, (0, 0, 0))
    alpha = Image.new("L", size, 0)

    outer = poly_mask(size, inset_poly(*size, 0, tl * S, br * S))
    rim = poly_mask(size, inset_poly(*size, 1.2 * S, tl * S, br * S))
    inner = poly_mask(size, inset_poly(*size, (1.2 + border_w) * S, tl * S, br * S))

    rgb.paste((4, 4, 4), mask=outer)
    alpha.paste(210, mask=outer)
    rgb.paste(border, mask=rim)
    alpha.paste(255, mask=rim)
    fill = vgradient(size, top, bot, gamma=0.85, scan=(S, 0.93))
    rgb.paste(fill, mask=inner)
    alpha.paste(fill_alpha, mask=inner)

    # subtle top inner shadow
    shade = Image.new("L", size, 0)
    sd = ImageDraw.Draw(shade)
    for i in range(int(10 * S)):
        sd.line([(0, (1.2 + border_w) * S + i), (size[0], (1.2 + border_w) * S + i)], fill=int(70 * (1 - i / (10 * S))))
    shade = ImageChops.multiply(shade, inner)
    rgb.paste((0, 0, 0), mask=shade)

    if tl:
        g = 2.6 * S
        tri = [(0, 0), (tl * S - g * 1.4, 0), (0, tl * S - g * 1.4)]
        tm = poly_mask(size, tri)
        tgrad = vgradient(size, lerp(tab, (255, 255, 255), 0.25), lerp(tab, (0, 0, 0), 0.45), gamma=1.0)
        rgb.paste(tgrad, mask=tm)
        alpha.paste(255, mask=tm)

    if plate and pal[4] is not None:
        px0, py0, px1, py1 = [v * S for v in plate]
        ptl = 7 * S
        pm_outer = poly_mask(size, [(px0 + ptl, py0), (px1, py0), (px1, py1), (px0, py1), (px0, py0 + ptl)])
        pm_inner = poly_mask(size, [(px0 + ptl + 0.6 * S, py0 + 1.5 * S), (px1 - 1.5 * S, py0 + 1.5 * S),
                                    (px1 - 1.5 * S, py1 - 1.5 * S), (px0 + 1.5 * S, py1 - 1.5 * S),
                                    (px0 + 1.5 * S, py0 + ptl + 0.6 * S)])
        rgb.paste(pal[6], mask=pm_outer)
        alpha.paste(255, mask=pm_outer)
        rgb.paste(vgradient(size, pal[4], pal[5], gamma=1.0), mask=pm_inner)

    img = rgb.convert("RGBA")
    img.putalpha(alpha)
    return img.resize((w, h), Image.LANCZOS)


def asset(name, factory):
    if name not in ASSETS:
        ASSETS[name] = factory()
    return name


def box_asset(w, h, pal, plate=None, **kw):
    key = f"box_{w}x{h}_{pal}" + ("_plate" if plate else "")
    return asset(key, lambda: render_box(w, h, pal, plate=plate, **kw))


def lock_asset(kind, heavy):
    name = f"lock_{kind}_{'heavy' if heavy else 'light'}"

    def make():
        w, h = 637, 358
        color = (215, 22, 22) if kind == "front" else (240, 122, 18)
        amax = 225 if heavy else 120
        img = Image.new("RGBA", (w, h), color + (0,))
        a = Image.new("L", (1, h))
        for y in range(h):
            t = y / (h - 1) if kind == "front" else 1 - y / (h - 1)
            a.putpixel((0, y), int(amax * (0.18 + 0.82 * t ** 1.6)))
        img.putalpha(a.resize((w, h)))
        return img
    return asset(name, make)


def headlight_asset():
    def make():
        S = SS
        w, h = 94, 58
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = (62, 80, 112, 255)
        for i in range(4):
            y = (11 + i * 12) * S
            d.rounded_rectangle([2 * S, y - 2 * S, 32 * S, y + 2 * S], radius=2 * S, fill=c)
        d.line([(44 * S, 4 * S), (44 * S, 54 * S)], fill=c, width=4 * S)
        d.arc([16 * S, 4 * S, 92 * S, 54 * S], start=-90, end=90, fill=c, width=4 * S)
        d.line([(44 * S, 4 * S + 2 * S), (54 * S, 4 * S + 2 * S)], fill=c, width=4 * S)
        d.line([(44 * S, 54 * S - 2 * S), (54 * S, 54 * S - 2 * S)], fill=c, width=4 * S)
        return im.resize((w, h), Image.LANCZOS)
    return asset("icon_headlight", make)


def headlight_off_asset():
    """Greyed-out headlight symbol shown while the lights are off."""
    def make():
        on = ASSETS[headlight_asset()]
        grey = on.convert("L").point(lambda p: int(round(p * 0.55)))
        out = Image.merge("RGBA", (grey, grey, grey, on.getchannel("A").point(lambda p: int(round(p * 0.7)))))
        return out
    return asset("icon_headlight_off", make)


def defrost_asset():
    def make():
        S = SS
        w, h = 56, 48
        im = Image.new("RGBA", (w * S, h * S), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        c = (92, 92, 92, 255)
        d.line([(4 * S, 6 * S), (52 * S, 6 * S)], fill=c, width=3 * S)
        d.line([(4 * S, 6 * S), (14 * S, 26 * S)], fill=c, width=3 * S)
        d.line([(52 * S, 6 * S), (42 * S, 26 * S)], fill=c, width=3 * S)
        d.arc([10 * S, 14 * S, 46 * S, 38 * S], start=200, end=340, fill=c, width=3 * S)
        for x in (19, 28, 37):
            pts = []
            for i in range(24):
                yy = 44 - i * 1.2
                pts.append(((x + 2.2 * math.sin(i / 3.0)) * S, yy * S))
            d.line(pts, fill=c, width=int(2.4 * S))
            d.polygon([((x - 3.5) * S, 17 * S), ((x + 3.5) * S, 17 * S), (x * S, 11 * S)], fill=c)
        return im.resize((w, h), Image.LANCZOS)
    return asset("icon_defrost", make)


def checker_asset(w, h, sq=10, plate=(376, 46)):
    """Chequered banner with a dark centre plate so the flag text stays readable."""
    def make():
        im = Image.new("RGBA", (w, h), (240, 240, 240, 255))
        d = ImageDraw.Draw(im)
        for yy in range(0, h, sq):
            for xx in range(0, w, sq):
                if ((xx // sq) + (yy // sq)) % 2 == 0:
                    d.rectangle([xx, yy, xx + sq - 1, yy + sq - 1], fill=(12, 12, 12, 255))
        pw, ph = plate
        x0, y0 = (w - pw) // 2, (h - ph) // 2
        d.rounded_rectangle([x0, y0, x0 + pw - 1, y0 + ph - 1], radius=4, fill=(14, 14, 14, 255),
                            outline=(240, 240, 240, 255), width=2)
        return im
    return asset(f"checker_{w}x{h}", make)


def pit_bar_asset(color_name):
    cols = {"green": ((46, 178, 46), (22, 112, 22)), "orange": ((240, 140, 32), (182, 92, 10)),
            "red": ((214, 36, 36), (140, 16, 16))}

    def make():
        w, h = 146, 660
        img = vgradient((w, h), *cols[color_name], gamma=1.0).convert("RGBA")
        edge = Image.new("L", (w, h), 0)
        ed = ImageDraw.Draw(edge)
        for i in range(10):
            ed.rectangle([i, 0, w - 1 - i, h - 1], outline=int(60 * (1 - i / 10)))
        img.paste((0, 0, 0), mask=edge)
        return img
    return asset(f"pit_bar_{color_name}", make)


def pit_frame_asset():
    def make():
        w, h = 164, 672
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, w - 1, h - 1], fill=(22, 22, 22, 255))
        d.rectangle([0, 0, w - 1, h - 1], outline=(70, 70, 70, 255), width=2)
        d.rectangle([5, 4, w - 6, h - 5], outline=(8, 8, 8, 255), width=2)
        return im
    return asset("pit_bar_frame", make)


def pit_ticks_asset(mirror=False):
    def make():
        w, h = 34, 664
        im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.line([(3, 0), (3, h - 1)], fill=(54, 54, 54, 255), width=2)
        for i in range(11):
            y = 8 + i * (h - 16) / 10
            col = (52, 200, 52, 255) if i == 0 else (176, 34, 34, 255)
            d.line([(3, y), (14, y)], fill=col, width=2)
            d.rectangle([15, y - 5, 26, y + 5], outline=col, width=2)
            d.line([(26, y), (31, y)], fill=col, width=2)
        return im.transpose(Image.FLIP_LEFT_RIGHT) if mirror else im
    return asset("pit_ticks_r" if mirror else "pit_ticks_l", make)


def pit_speed_asset(color_name):
    cols = {"green": ((30, 150, 30), (20, 116, 20), (60, 190, 60)),
            "orange": ((236, 128, 26), (190, 94, 12), (255, 170, 70)),
            "red": ((196, 28, 28), (146, 16, 16), (236, 70, 70))}

    def make():
        top, bot, border = cols[color_name]
        PALETTES["pit_" + color_name] = (top, bot, border, border, None, None, None)
        return render_box(740, 400, "pit_" + color_name, tl=0, br=0, fill_alpha=255, border_w=1.5)
    return asset(f"pit_speed_{color_name}", make)


def night_params(name):
    """(brightness, saturation, alpha) used to derive the low-glare night twin of an image asset."""
    if name.startswith("box_"):
        pal = name.split("_")[2]
        return {"gray": (0.30, 0.8, 1.0), "neutral": (0.50, 1.0, 1.0)}.get(pal, (0.45, 0.8, 1.0))
    if name.startswith("lock_"):
        return (0.75, 0.9, 0.6)
    if name.startswith("icon_"):
        return (0.60, 0.8, 1.0)
    if name.startswith("pit_ticks"):
        return (0.55, 0.8, 1.0)
    return (0.45, 0.8, 1.0)  # checker, pit bars/frame, pit speed boxes


def night_asset(name):
    def make():
        k, sat, a = night_params(name)
        src = ASSETS[name]
        rgb = ImageEnhance.Color(src.convert("RGB")).enhance(sat).point(lambda p: int(round(p * k)))
        alpha = src.getchannel("A")
        if a != 1.0:
            alpha = alpha.point(lambda p: int(round(p * a)))
        out = rgb.convert("RGBA")
        out.putalpha(alpha)
        return out
    return asset(name + "_night", make)


# ================================================================== ITEMS
NS_T = "SimHub.Plugins.OutputPlugins.GraphicalDash.Models."


def binding(target, expr, fmt=None):
    b = {"Formula": {"Expression": expr}, "Mode": 2, "TargetPropertyName": target}
    if fmt:
        b["FormatString"] = fmt
    return b


def _r(v):
    return round(float(v), 2)


def image_item(name, img, x, y, visible_expr=None, pv=True):
    im = ASSETS[img]
    it = {"$type": NS_T + "ImageItem, SimHub.Plugins", "Image": img, "AutoSize": False,
          "BackgroundColor": "#00FFFFFF", "Height": _r(im.height), "Left": _r(x), "Top": _r(y),
          "Visible": bool(pv), "Width": _r(im.width), "Name": name, "RenderingSkip": 0,
          "MinimumRefreshIntervalMS": 0.0, "_pv": {"visible": bool(pv)}}
    if visible_expr:
        it["Bindings"] = {"Visible": binding("Visible", visible_expr)}
    return it


def rect_item(name, x, y, w, h, color, color_expr=None, visible_expr=None, radius=0, pv_color=None, pv=True):
    it = {"$type": NS_T + "RectangleItem, SimHub.Plugins", "IsRectangleItem": True, "BackgroundColor": color,
          "Height": _r(h), "Left": _r(x), "Top": _r(y), "Visible": bool(pv), "Width": _r(w), "Name": name,
          "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0,
          "_pv": {"visible": bool(pv), "color": pv_color or color, "radius": radius}}
    if radius:
        it["BorderStyle"] = {"RadiusTopLeft": radius, "RadiusTopRight": radius,
                             "RadiusBottomLeft": radius, "RadiusBottomRight": radius}
    b = {}
    if color_expr:
        b["BackgroundColor"] = binding("BackgroundColor", color_expr)
    if visible_expr:
        b["Visible"] = binding("Visible", visible_expr)
    if b:
        it["Bindings"] = b
    return it


def text_item(name, x0, x1, cy, text, size, color=VALUE, family=RUSSO, weight="Normal", align=1,
              expr=None, fmt=None, color_expr=None, visible_expr=None, shadow=True, pv=None, pv_color=None,
              pv_visible=True, night=None, pv_night=None):
    """Text whose capital/digit glyphs are vertically centred on cy (WPF line-box maths).
    night = explicit night colour (default: derived from the day colour), pv_night = night preview text."""
    asc, desc = FONT_METRICS[family]
    lh = (asc + desc) * size
    ih = math.ceil(lh + 6)
    cap_off = asc * size - CAP_HEIGHT * size / 2 - lh / 2
    top = cy - ih / 2 - cap_off
    it = {"$type": NS_T + "TextItem, SimHub.Plugins", "IsTextItem": True, "Font": family, "FontWeight": weight,
          "FontSize": float(size), "Text": text, "TextColor": color, "HorizontalAlignment": align,
          "VerticalAlignment": 1, "BackgroundColor": "#00FFFFFF", "Height": _r(ih), "Left": _r(x0),
          "Top": _r(top), "Visible": bool(pv_visible), "Width": _r(x1 - x0), "Name": name, "RenderingSkip": 0,
          "MinimumRefreshIntervalMS": 0.0,
          "_pv": {"visible": bool(pv_visible), "text": text if pv is None else pv, "color": pv_color or color}}
    if night:
        it["_pv"]["night"] = night
    if pv_night is not None:
        it["_pv"]["night_text"] = pv_night
    if shadow:
        it.update({"ShadowDepth": 0, "ShadowBlur": 5, "ShadowDirection": 315, "ShadowColor": "#FF000000"})
    b = {}
    if expr:
        b["Text"] = binding("Text", expr, fmt)
    if color_expr:
        b["TextColor"] = binding("TextColor", color_expr)
    if visible_expr:
        b["Visible"] = binding("Visible", visible_expr)
    if b:
        it["Bindings"] = b
    return it


def layer(name, children, visible_expr=None, pv=True):
    it = {"$type": NS_T + "Layer, SimHub.Plugins", "Group": True, "Repetitions": 0, "Childrens": children,
          "Visible": bool(pv), "Name": name, "RenderingSkip": 0, "MinimumRefreshIntervalMS": 0.0,
          "_pv": {"visible": bool(pv)}}
    if visible_expr:
        it["Bindings"] = {"Visible": binding("Visible", visible_expr)}
    return it


# ============================================================ SAMPLE DATA
SAMPLE_LIVE = {
    "press": [27.4, 27.9, 25.6, 28.9], "press_txt": ["27.4", "27.9", "25.6", "28.9"],
    "temp": [80, 84, 67, 102], "brake": [400, 410, 310, 671],
    "gear": "4", "rpm": "6420", "speed": "118", "speed_kmh": 190,
    "fuel_lap": "3.0", "last": "01:47:23", "best": "01:46:91", "pred": "01:47:05",
    "split": -0.18, "bias": "54.0", "laps": "12", "tc": "3", "tc2": "2", "abs": "3", "map": "1",
    "wiper": "1", "lights": True,
    "flag": "yellow", "fuel": "55.2", "fuel_laps": "18.2", "fuel_avg": "3.03", "lock": {},
}
SAMPLE_REF = dict(SAMPLE_LIVE, **{
    "press": [23.9] * 4, "press_txt": ["23.9"] * 4, "temp": [44] * 4, "gear": "N", "rpm": "1947",
    "speed": "0", "speed_kmh": 0, "fuel_lap": "0.0", "last": "00:01:00", "best": "00:01:00", "pred": "00:01:00",
    "split": None, "laps": "0", "flag": None, "wiper": "0", "lights": False,
})
SAMPLE_PIT = dict(SAMPLE_LIVE, gear="1", speed="25", speed_kmh=40)
SAMPLE_LOCK = dict(SAMPLE_LIVE, gear="3", rpm="5943", speed="105", lock={"01": "heavy", "02": "light"}, split=0.42)


# ============================================================ SCREEN PARTS
def lockup_layer(s):
    kids = []
    pos = {"01": (0, 0, "front"), "02": (643, 0, "front"), "03": (0, 362, "rear"), "04": (643, 362, "rear")}
    for code, (x, y, kind) in pos.items():
        corner = {"01": "FL", "02": "FR", "03": "RL", "04": "RR"}[code]
        r = WHEEL_RADIUS_M[code]
        surface = f"abs(isnull([{RAW}WheelAngularSpeed{code}],1000)) * {r}"
        car = f"({SPEED_KMH} / 3.6)"
        base = (f"[DataCorePlugin.GameRunning] && {SPEED_KMH} > {LOCK_MIN_SPEED_KMH:g} && "
                f"isnull({gd('Brake')},0) > {LOCK_MIN_BRAKE_PCT:g}")
        light = f"{base} && {surface} < {car} * {LOCK_LIGHT_RATIO:g} && {surface} >= {car} * {LOCK_HEAVY_RATIO:g}"
        heavy = f"{base} && {surface} < {car} * {LOCK_HEAVY_RATIO:g}"
        state = s["lock"].get(code)
        kids.append(image_item(f"Lock {corner} light", lock_asset(kind, False), x, y, light, pv=state == "light"))
        kids.append(image_item(f"Lock {corner} heavy", lock_asset(kind, True), x, y, heavy, pv=state == "heavy"))
    return layer("Wheel lockup quadrants", kids)


def tyre_grid(s, kind, y0, box_h=86, x_cols=(6, 184), w=174, size=70):
    """kind = 'press' | 'temp' | 'brake'"""
    items = []
    rows = (y0, y0 + box_h + 3)
    for i, (short, corner, _code) in enumerate(CORNERS):
        x, y = x_cols[i % 2], rows[i // 2]
        if kind == "press":
            val = psi_expr(corner)
            lo, hi = PRESSURE_PSI
            text_expr = f"format(isnull({gd('TyrePressure' + corner)},0), {PRESS_FMT})"
            pv_band = band_of(s["press"][i], lo, hi)
            pv_txt = s["press_txt"][i]
        else:
            prop = ("TyreTemperature" if kind == "temp" else "BrakeTemperature") + corner
            raw = f"isnull({gd(prop)},0)"
            val = degc_expr(raw)
            lo, hi = CORE_TEMP_C if kind == "temp" else BRAKE_TEMP_C
            text_expr = f"format({raw},'0')"
            sv = s["temp" if kind == "temp" else "brake"][i]
            pv_band = band_of(sv, lo, hi)
            pv_txt = f"{sv:.0f}"
        exprs = band_exprs(val, lo, hi)
        for variant in ("blue", "green", "red"):
            items.append(image_item(f"{short} {kind} {variant}", box_asset(w, box_h, variant), x, y,
                                    exprs[variant], pv=pv_band == variant))
        items.append(text_item(f"{short} {kind} value", x, x + w - 4, y + box_h / 2, pv_txt, size,
                               expr=text_expr, pv=pv_txt))
    return layer({"press": "Tyre pressures", "temp": "Tyre core temps", "brake": "Brake temps"}[kind], items)


def temp_label(name, x0, x1, cy, title, size=27):
    return text_item(name, x0, x1, cy, f"{title} [°C]", size, LABEL, CHAKRA, "SemiBold", shadow=False,
                     expr=f"'{title} [' + {TEMP_UNIT_TEXT} + ']'")


def setting_box(name, x, y, pal, label, value_expr, pv_value, label_color=None, value_color=None, w=115, h=115):
    img = box_asset(w, h, pal, plate=(14, 11, w - 7, 49))
    dark = pal == "gray"
    lc = label_color or ("#FF141414" if dark else "#FFEAEAEA")
    vc = value_color or ("#FF141414" if dark else VALUE)
    nc = NIGHT_TEXT_ON_GRAY if dark else None
    return layer(name, [
        image_item(name + " box", img, x, y),
        text_item(name + " label", x + 14, x + w - 7, y + 30.5, label, 24, lc, CHAKRA, "SemiBold", shadow=False,
                  night=nc),
        text_item(name + " value", x, x + w - 6, y + 80, pv_value, 56, vc, expr=value_expr, pv=pv_value,
                  shadow=not dark, night=nc),
    ])


def small_box(name, x, y, label, value, color, h=89, value_expr=None, pv_night=None):
    img = box_asset(115, h, "neutral", plate=(13, 15 if h > 85 else 11, 108, 50 if h > 85 else 46))
    ly = y + (33 if h > 85 else 29)
    vy = y + (70 if h > 85 else 64)
    return layer(name, [
        image_item(name + " box", img, x, y),
        text_item(name + " label", x + 13, x + 108, ly, label, 21, color, CHAKRA, "SemiBold", shadow=False),
        text_item(name + " value", x + 4, x + 111, vy, value, 30, color, CHAKRA, "Bold", shadow=False,
                  expr=value_expr, pv_night=pv_night),
    ])


def plate_value_box(name, x, y, w, h, label, label_expr, value_expr, pv_value, value_color, value_size, value_cy,
                    align=1, plate_h=44, label_size=26, fmt=None):
    img = box_asset(w, h, "neutral", plate=(10, 12 if h < 130 else 18, w - 14, (12 if h < 130 else 18) + plate_h))
    py = y + (12 if h < 130 else 18) + plate_h / 2
    x1 = x + w - 14 if align == 2 else x + w - 8
    return layer(name, [
        image_item(name + " box", img, x, y),
        text_item(name + " label", x + 10, x + w - 14, py, label, label_size, LABEL, CHAKRA, "SemiBold",
                  expr=label_expr, shadow=False),
        text_item(name + " value", x + 8, x1, value_cy, pv_value, value_size, value_color, align=align,
                  expr=value_expr, fmt=fmt, pv=pv_value),
    ])


def core_items(s, page_no, basic=False):
    """Everything common to Race / Race Basic / Extended."""
    items = []
    if not basic:
        items.append(tyre_grid(s, "press", 4))
        items.append(temp_label("Core temps label", 6, 358, 196.5, "Core Temps"))
        items.append(tyre_grid(s, "temp", 213))

    # brake bias + laps
    bias_raw = f"isnull({gd('BrakeBias')},0)"
    bias_expr = (f"format(if({bias_raw} > 0, {bias_raw}, isnull([{RAW}BrakeBias],0) * 100), '0.0')")
    items.append(layer("Brake bias", [
        image_item("Brake bias box", box_asset(204, 86, "neutral"), 6, 392),
        text_item("Brake bias value", 6, 163, 435, s["bias"], 64, align=2, expr=bias_expr, pv=s["bias"]),
        text_item("Brake bias %", 163, 204, 422, "%", 36, family=CHAKRA, weight="SemiBold", align=0),
    ]))
    items.append(layer("Laps completed", [
        image_item("Laps box", box_asset(144, 86, "neutral"), 214, 392),
        text_item("Laps value", 214, 352, 435, s["laps"], 64, expr=f"format(isnull({gd('CompletedLaps')},0),'0')",
                  pv=s["laps"]),
    ]))

    tc = f"format(isnull({gd('TCLevel')},0),'0')"
    absx = f"format(isnull({gd('ABSLevel')},0),'0')"
    mapx = ENGINE_MAP_TEXT
    items.append(layer("Driver aids", [
        setting_box("TC", 6, 482, "blue", "TC", tc, s["tc"]),
        setting_box("Multi", 124.5, 482, "green", "Multi", None, "1"),
        setting_box("ABS", 243, 482, "magenta", "ABS", absx, s["abs"]),
        setting_box("Yaw", 6, 601, "gray", "Yaw", f"format({TC2_VALUE},'0')", s["tc2"]),
        setting_box("Map", 243, 601, "red", "Map", mapx, s["map"]),
    ]))

    # gear
    gear = f"isnull({gd('Gear')},'N')"
    gear_color = f"if({gear} = 'N', '{GEAR_GREEN}', if({gear} = 'R', '{GEAR_RED}', '{GEAR_WHITE}'))"
    pvg = s["gear"]
    items.append(text_item("Gear", 312, 632, 143.5, pvg, 330, GEAR_GREEN, expr=gear, color_expr=gear_color, pv=pvg,
                           pv_color=GEAR_GREEN if pvg == "N" else (GEAR_RED if pvg == "R" else GEAR_WHITE)))

    # split + predicted
    d = f"isnull([PersistantTrackerPlugin.SessionBestLiveDeltaSeconds],0)"
    sp = s["split"]
    items.append(layer("Split", [
        image_item("Split box", box_asset(340, 118, "neutral"), 362, 270),
        text_item("Split value", 362, 698, 329, "", 76, SPLIT_GREEN, expr=f"if({d} = 0, '', format({d},'+0.00;-0.00'))",
                  color_expr=f"if({d} > 0, '{SPLIT_RED}', '{SPLIT_GREEN}')",
                  pv="" if sp is None else f"{sp:+.2f}", pv_color=SPLIT_RED if (sp or 0) > 0 else SPLIT_GREEN),
    ]))
    items.append(layer("Predicted lap", [
        image_item("Predicted box", box_asset(340, 86, "neutral"), 362, 392),
        text_item("Predicted value", 362, 702, 435, "00:00:00", 60,
                  expr="isnull([PersistantTrackerPlugin.EstimatedLapTime],'00:00:00')", fmt=LAP_FMT, pv=s["pred"]),
    ]))

    # rpm, speed, fuel per lap
    items.append(layer("RPM", [
        image_item("RPM box", box_asset(352, 147, "neutral"), 706, 4),
        text_item("RPM value", 712, 1044, 76.5, s["rpm"], 128, YELLOW, align=2,
                  expr=f"format(isnull({gd('Rpms')},0),'0')", pv=s["rpm"]),
    ]))
    items.append(plate_value_box(
        "Speed", 1062, 4, 212, 147, "Speed (mph)",
        f"'Speed (' + {SPEED_UNIT_TEXT} + ')'", f"format({SPEED_USER},'0')", s["speed"], YELLOW, 74, 105, align=2))
    items.append(plate_value_box(
        "Fuel per lap", 1062, 155, 212, 113, "Liter/Lap",
        f"if({IS_GAL}, 'Gal/Lap', 'Liter/Lap')",
        f"format(isnull([{COMP}Fuel_LastLapConsumption],0),'0.0')",
        s["fuel_lap"], YELLOW, 62, 238,
        label_size=22))

    # last + best lap
    items.append(layer("Last lap", [
        image_item("Last lap box", box_asset(352, 118, "neutral"), 706, 270),
        text_item("Last lap value", 706, 1058, 330, "00:00:00", 80, YELLOW,
                  expr=f"isnull({gd('LastLapTime')},'00:00:00')", fmt=LAP_FMT, pv=s["last"]),
    ]))
    items.append(layer("Best lap", [
        image_item("Best lap box", box_asset(352, 86, "neutral"), 706, 392),
        text_item("Best lap value", 706, 1058, 435, "00:00:00", 60,
                  expr=f"isnull({gd('BestLapTime')},'00:00:00')", fmt=LAP_FMT, pv=s["best"]),
    ]))
    items.append(layer("Headlights", [
        image_item("Headlight icon", headlight_asset(), 1172, 410, HEADLIGHTS_ON, pv=s["lights"]),
        image_item("Headlight icon off", headlight_off_asset(), 1172, 410, f"!{HEADLIGHTS_ON}", pv=not s["lights"]),
    ]))
    return items


def decor_items(s, page_no):
    return [
        image_item("Defrost icon", defrost_asset(), 1186, 488),
        layer("Function boxes", [
            small_box("Page", 802, 541, "Page", str(page_no), "#FFE0307A"),
            small_box("Wiper", 921, 541, "Wiper", s["wiper"], "#FF3C9BDA", value_expr=f"format({WIPER_VALUE},'0')"),
            small_box("Dimmer", 1040, 541, "Dimmer", "4", "#FFE5E54A", value_expr=f"if({NIGHT}, '1', '4')",
                      pv_night="1"),
            small_box("Func A", 1159, 541, "Func  A", "1", "#FFE8A030"),
            small_box("Launch", 1040, 634, "Launch", "11", "#FF5FE04A", h=82),
            small_box("Func B", 1159, 634, "Func  B", "1", "#FFF0F0F0", h=82),
        ]),
        text_item("A/c", 830, 930, 653, "A/c", 34, "#FF3C9BDA", CHAKRA, "SemiBold", shadow=False),
        text_item("Auto", 828, 928, 703, "Auto", 34, "#FF3C9BDA", CHAKRA, "SemiBold", shadow=False),
        text_item("Fans", 943, 1043, 653, "Fans", 34, "#FFD23030", CHAKRA, "SemiBold", shadow=False),
        text_item("On", 943, 1043, 703, "On", 34, "#FFD23030", CHAKRA, "SemiBold", shadow=False),
    ]


FLAGS = [  # property, text, fill, text colour
    ("Checkered", "CHEQUERED FLAG", "#FFF0F0F0", "#FFFFFFFF"),
    ("Black", "BLACK FLAG", "#FF050505", "#FFF0F0F0"),
    ("Yellow", "YELLOW FLAG", "#FFF2D21B", "#FF101010"),
    ("Blue", "BLUE FLAG", "#FF2F6FE0", "#FFF4F4F4"),
    ("White", "WHITE FLAG", "#FFF0F0F0", "#FF101010"),
    ("Green", "GREEN FLAG", "#FF2BB52B", "#FF101010"),
    ("Orange", "ORANGE FLAG", "#FFF08A20", "#FF101010"),
]


def flag_items(s, x, y, w, h):
    def chain(idx, none_value):
        expr = none_value
        for prop, *vals in reversed(FLAGS):
            expr = f"if(isnull({gd('Flag_' + prop)},0) = 1, '{vals[idx]}', {expr})"
        return expr
    pv = next((f for f in FLAGS if f[0].lower() == (s["flag"] or "")), None)
    ix0, iy0, ix1, iy1 = x + 26, y + 10, x + w - 24, y + h - 16
    chk = f"isnull({gd('Flag_Checkered')},0) = 1"
    return layer("Flag", [
        image_item("Flag box", box_asset(w, h, "neutral"), x, y),
        rect_item("Flag colour", ix0, iy0, ix1 - ix0, iy1 - iy0, "#00000000", color_expr=chain(1, "'#00000000'"),
                  radius=4, pv_color=pv[2] if pv else "#00000000"),
        image_item("Flag chequered", checker_asset(int(ix1 - ix0), int(iy1 - iy0)), ix0, iy0, chk,
                   pv=bool(pv and pv[0] == "Checkered")),
        text_item("Flag text", ix0, ix1, (iy0 + iy1) / 2, "NO FLAG", 40, "#FF6A6A6A", CHAKRA, "Bold",
                  expr=chain(0, "'NO FLAG'"), color_expr=chain(2, "'#FF6A6A6A'"),
                  shadow=False, pv=pv[1] if pv else "NO FLAG", pv_color=pv[3] if pv else "#FF6A6A6A"),
    ])


def extended_items(s):
    fuel = f"isnull({gd('Fuel')},0)"
    items = [
        plate_value_box("Fuel remaining", 1062, 272, 212, 116, "Fuel (L)",
                        f"'Fuel (' + {FUEL_UNIT_TEXT} + ')'", f"format({fuel},'0.0')",
                        s["fuel"], YELLOW, 62, 358, label_size=22),
        temp_label("Brake temps label", 362, 790, 498, "Brake Temps", size=25),
        tyre_grid(s, "brake", 514, box_h=99, x_cols=(362, 578), w=212, size=66),
        flag_items(s, 802, 484, 472, 92),
        plate_value_box("Fuel laps", 802, 580, 234, 136, "Fuel Laps", None,
                        f"format(isnull([{COMP}Fuel_RemainingLaps],0),'0.0')", s["fuel_laps"], YELLOW, 66, 676,
                        label_size=24),
        plate_value_box("Fuel avg", 1040, 580, 234, 136, "Avg/Lap (L)",
                        f"'Avg/Lap (' + {FUEL_UNIT_TEXT} + ')'",
                        f"format({avg_fuel_per_lap()},'0.00')", s["fuel_avg"], YELLOW, 66, 676,
                        label_size=24),
    ]
    return items


def background():
    return rect_item("Background", 0, 0, W, H, BG)


def race_screen(s):
    return [background(), lockup_layer(s)] + core_items(s, 1) + decor_items(s, 1)


def race_basic_screen(s):
    return [background(), lockup_layer(s)] + core_items(s, 2, basic=True) + decor_items(s, 2)


def extended_screen(s):
    return [background(), lockup_layer(s)] + core_items(s, 3) + extended_items(s)


def pit_screen(s):
    v, lim = SPEED_KMH, PIT_LIMIT
    tol = 1.0
    states = {
        "green": f"{v} <= {lim} + {tol:g}",
        "orange": f"{v} > {lim} + {tol:g} && {v} < {lim} + {PIT_ORANGE_BAND_KMH:g}",
        "red": f"{v} >= {lim} + {PIT_ORANGE_BAND_KMH:g}",
    }
    limit_kmh = PIT_LIMIT_DEFAULT_KMH
    pv_state = ("green" if s["speed_kmh"] <= limit_kmh + tol else
                "orange" if s["speed_kmh"] < limit_kmh + PIT_ORANGE_BAND_KMH else "red")
    items = [rect_item("Background", 0, 0, W, H, "#FF141414")]
    seg, n = 33.0, 20
    for side, fx, bx, tx, mirror in (("left", 8, 17, 176, False), ("right", 1108, 1117, 1070, True)):
        kids = [image_item(f"Pit bar frame {side}", pit_frame_asset(), fx, 26)]
        for c in ("green", "orange", "red"):
            kids.append(image_item(f"Pit bar {side} {c}", pit_bar_asset(c), bx, 32, states[c], pv=pv_state == c))
        for k in range(n):  # k = 0 is the bottom segment
            thr = PIT_BAR_RANGE_KMH * (1 - (k + 1) / n)
            lit = s["speed_kmh"] <= limit_kmh + thr
            kids.append(rect_item(f"Pit bar {side} cover {k + 1:02d}", bx, 32 + (n - 1 - k) * seg, 146, seg,
                                  "#FF161616", visible_expr=f"{v} > {lim} + {thr:g}", pv=not lit))
        kids.append(image_item(f"Pit ticks {side}", pit_ticks_asset(mirror), tx, 30))
        items.append(layer(f"Pit bars {side}", kids))
    items.append(text_item("Pit gear", 316, 636, 135, s["gear"], 330, "#FFB4B4B4", expr=f"isnull({gd('Gear')},'N')",
                           pv=s["gear"]))
    items.append(image_item("Stop box", box_asset(355, 139, "pitred"), 711, 4))
    items.append(text_item("Stop", 711, 1066, 73, "Stop", 108, "#FFCFCFCF", CHAKRA, "SemiBold"))
    items.append(image_item("Pit box", box_asset(355, 109, "pitgreen"), 711, 150))
    items.append(text_item("Pit", 711, 1066, 204, "Pit", 108, "#FFC9C232", CHAKRA, "SemiBold"))
    for c in ("green", "orange", "red"):
        items.append(image_item(f"Pit speed box {c}", pit_speed_asset(c), 271, 293, states[c], pv=pv_state == c))
    items.append(text_item("Pit speed", 271, 1011, 492, s["speed"], 340, "#FFBDBDBD",
                           expr=f"format({SPEED_USER},'0')", pv=s["speed"]))
    return items


def screen(name, items, idle=True, ingame=True, overlay_expr=None):
    sid = str(uuid.uuid5(NS, "screen:" + name))
    return {"RenderingSkip": 0, "Name": name, "InGameScreen": ingame and not overlay_expr,
            "IdleScreen": idle and not overlay_expr, "PitScreen": False, "ScreenId": sid, "AllowOverlays": True,
            "IsForegroundLayer": False, "IsOverlayLayer": bool(overlay_expr),
            "OverlayTriggerExpression": {"Expression": overlay_expr or ""},
            "ScreenEnabledExpression": {"Expression": ""}, "OverlayMaxDuration": 0, "OverlayMinDuration": 0,
            "IsBackgroundLayer": False, "BackgroundColor": "#00FFFFFF", "MinimumRefreshIntervalMS": 0.0,
            "Items": items}


SCREENS = [
    ("Race", race_screen, {}),
    ("Race Basic", race_basic_screen, {}),
    ("Extended", extended_screen, {}),
    ("Pit Limiter", pit_screen, {"overlay_expr": f"isnull({gd('PitLimiterOn')},0) > 0"}),
]


def build_screens(sample_for, night=False):
    return [screen(name, nightify(fn(sample_for(name)), night), **kw) for name, fn, kw in SCREENS]


# ============================================================== NIGHT PASS
_COLOR_LIT = re.compile(r"'(#[0-9A-Fa-f]{8})'")


def _night_expr(expr):
    return _COLOR_LIT.sub(lambda m: f"'{night_color(m.group(1).upper())}'", expr)


def _color_binding(it, prop, night_override):
    b = it.setdefault("Bindings", {})
    day = b[prop]["Formula"]["Expression"] if prop in b else f"'{it[prop]}'"
    nexpr = f"'{night_override}'" if night_override else _night_expr(day)
    b[prop] = binding(prop, f"if({NIGHT}, {nexpr}, {day})")


def _gate_visible(it, gate):
    b = it.setdefault("Bindings", {})
    base = b["Visible"]["Formula"]["Expression"] if "Visible" in b else None
    b["Visible"] = binding("Visible", f"({base}) && {gate}" if base else gate)


def nightify(items, night_preview=False):
    """Give every element a low-glare night variant switched by the NIGHT expression.
    Images get a dimmed twin (day copy gated on DAY, night copy on NIGHT); text and rectangle
    colours get an if(NIGHT, night, day) binding. night_preview only affects the PNG previews."""
    out = []
    for it in items:
        t = it["$type"].split(",")[0].rsplit(".", 1)[-1]
        pv = it["_pv"]
        if t == "Layer":
            it["Childrens"] = nightify(it["Childrens"], night_preview)
            out.append(it)
        elif t == "ImageItem":
            twin = copy.deepcopy(it)
            twin["Image"] = night_asset(it["Image"])
            twin["Name"] = it["Name"] + " (night)"
            twin["Visible"] = False
            _gate_visible(it, DAY)
            _gate_visible(twin, NIGHT)
            twin["_pv"]["visible"] = pv["visible"] and night_preview
            pv["visible"] = pv["visible"] and not night_preview
            out += [it, twin]
        elif t == "TextItem":
            _color_binding(it, "TextColor", pv.get("night"))
            if night_preview:
                pv["color"] = pv.get("night") or night_color(pv["color"])
                pv["text"] = pv.get("night_text", pv["text"])
            out.append(it)
        elif t == "RectangleItem":
            _color_binding(it, "BackgroundColor", None)
            if night_preview:
                pv["color"] = night_color(pv["color"])
            out.append(it)
        else:
            out.append(it)
    return out


# ================================================================ PREVIEW
_font_cache = {}


def pil_font(family, weight, size):
    key = (family, weight, size)
    if key not in _font_cache:
        fn = FONT_FILES.get((family, weight)) or FONT_FILES[(family, "Normal")]
        _font_cache[key] = ImageFont.truetype(os.path.join(FONT_DIR, fn), size)
    return _font_cache[key]


def argb(c):
    c = c.lstrip("#")
    a, r, g, b = (int(c[i:i + 2], 16) for i in (0, 2, 4, 6))
    return (r, g, b, a)


def render_items(canvas, items):
    for it in items:
        pv = it.get("_pv", {})
        if not pv.get("visible", True):
            continue
        t = it["$type"].split(",")[0].rsplit(".", 1)[-1]
        if t == "Layer":
            render_items(canvas, it["Childrens"])
        elif t == "ImageItem":
            im = ASSETS[it["Image"]]
            canvas.paste(im, (int(round(it["Left"])), int(round(it["Top"]))), im)
        elif t == "RectangleItem":
            col = argb(pv.get("color", it["BackgroundColor"]))
            if col[3] == 0:
                continue
            ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            x0, y0 = it["Left"], it["Top"]
            ImageDraw.Draw(ov).rounded_rectangle([x0, y0, x0 + it["Width"] - 1, y0 + it["Height"] - 1],
                                                 radius=pv.get("radius", 0), fill=col)
            canvas.alpha_composite(ov)
        elif t == "TextItem":
            txt = pv.get("text", it["Text"])
            if not txt:
                continue
            fam, size = it["Font"], int(round(it["FontSize"]))
            font = pil_font(fam, it["FontWeight"], size)
            asc, desc = FONT_METRICS[fam]
            lh = (asc + desc) * size
            baseline = it["Top"] + (it["Height"] - lh) / 2 + asc * size
            tw = font.getlength(txt)
            al = it["HorizontalAlignment"]
            x = it["Left"] + (0 if al == 0 else (it["Width"] - tw) / 2 if al == 1 else it["Width"] - tw)
            col = argb(pv.get("color", it["TextColor"]))
            if it.get("ShadowBlur"):
                sh = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
                ImageDraw.Draw(sh).text((x, baseline), txt, font=font, fill=(0, 0, 0, 255), anchor="ls")
                a = sh.getchannel("A").filter(ImageFilter.GaussianBlur(it["ShadowBlur"] / 2.2))
                a = a.point(lambda p: min(255, p * 2))
                sh.putalpha(a)
                canvas.alpha_composite(sh)
            ov = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
            ImageDraw.Draw(ov).text((x, baseline), txt, font=font, fill=col, anchor="ls")
            canvas.alpha_composite(ov)


def render_screen(items, base=None):
    canvas = base.copy() if base is not None else Image.new("RGBA", (W, H), (0, 0, 0, 255))
    render_items(canvas, items)
    return canvas


# ================================================================ EXPORT
def strip_preview(obj):
    if isinstance(obj, dict):
        return {k: strip_preview(v) for k, v in obj.items() if k != "_pv"}
    if isinstance(obj, list):
        return [strip_preview(v) for v in obj]
    return obj


def collect_images(items, used):
    for it in items:
        if "Image" in it:
            used.add(it["Image"])
        if "Childrens" in it:
            collect_images(it["Childrens"], used)


def png_bytes(im):
    buf = io.BytesIO()
    im.save(buf, "PNG", optimize=True)
    return buf.getvalue()


def save_grid_previews():
    """Centre the 1280x720 Race previews on the GRID Porsche 1920x720 panel without stretching."""
    for src, dst in (("Race.png", "GRID Porsche 1920x720.png"),
                     ("Race (night).png", "GRID Porsche 1920x720 (night).png")):
        panel = Image.new("RGB", (1920, 720), (0, 0, 0))
        with Image.open(os.path.join(PREVIEW_DIR, src)) as dash:
            panel.paste(dash.convert("RGB"), ((1920 - dash.width) // 2, 0))
        panel.save(os.path.join(PREVIEW_DIR, dst))


def main():
    live = build_screens(lambda n: SAMPLE_PIT if n == "Pit Limiter" else SAMPLE_LIVE)
    ref = build_screens(lambda n: SAMPLE_PIT if n == "Pit Limiter" else SAMPLE_REF)
    lock = build_screens(lambda n: SAMPLE_LOCK)

    os.makedirs(PREVIEW_DIR, exist_ok=True)
    previews = {}
    for scr in live:
        img = render_screen(scr["Items"])
        previews[scr["Name"]] = img
        img.convert("RGB").save(os.path.join(PREVIEW_DIR, f"{scr['Name']}.png"))
    render_screen(ref[0]["Items"]).convert("RGB").save(os.path.join(PREVIEW_DIR, "Race (idle reference).png"))
    render_screen(lock[0]["Items"]).convert("RGB").save(os.path.join(PREVIEW_DIR, "Race (lockup demo).png"))
    night = build_screens(lambda n: SAMPLE_PIT if n == "Pit Limiter" else SAMPLE_LIVE, night=True)
    for scr in night:
        render_screen(scr["Items"]).convert("RGB").save(os.path.join(PREVIEW_DIR, f"{scr['Name']} (night).png"))
    render_screen(build_screens(lambda n: SAMPLE_LOCK, night=True)[0]["Items"]).convert("RGB").save(
        os.path.join(PREVIEW_DIR, "Race (lockup demo, night).png"))
    save_grid_previews()

    screens = strip_preview(ref)
    used = set()
    for scr in screens:
        collect_images(scr["Items"], used)
    image_blobs = {name: png_bytes(ASSETS[name]) for name in sorted(used)}
    images_meta = [{"Name": n, "Extension": ".png", "Modified": False, "Optimized": True,
                    "Width": ASSETS[n].width, "Height": ASSETS[n].height, "Length": len(b),
                    "MD5": hashlib.md5(b).hexdigest()} for n, b in image_blobs.items()]

    normal = [i for i, s in enumerate(screens) if not s["IsOverlayLayer"]]
    metadata = {"SimHubVersion": "9.2.8", "Title": TITLE, "Description": DESCRIPTION, "Author": AUTHOR,
                "ScreenCount": float(len(screens)), "InGameScreensIndexs": normal, "IdleScreensIndexs": normal,
                "MainPreviewIndex": 0, "IsOverlay": False, "Width": float(W), "Height": float(H),
                "OverlaySizeWarning": False, "MetadataVersion": 2.0, "EnableOnDashboardMessaging": True,
                "PitScreensIndexs": []}
    dash = {
        "Variables": {"DashboardVariables": []},
        "DashboardDebugManager": {"WindowPositionSettings": {
            "IsFullScreen": False, "Position": "100,100,1280,720", "TopMost": False, "AllowTransparency": False,
            "CloseOnMonitorLoss": False, "NoWindowActivate": False}},
        "Version": 2, "Id": str(uuid.uuid5(NS, "dash:" + DASH_NAME)), "BaseHeight": H, "BaseWidth": W,
        "BackgroundColor": "#FF000000", "Screens": screens, "SnapToGrid": False, "HideLabels": True,
        "ShowForeground": True, "ForegroundOpacity": 100.0, "ShowBackground": True, "BackgroundOpacity": 100.0,
        "ShowBoundingRectangles": False, "GridSize": 10, "Images": images_meta, "Metadata": metadata,
        "ShowOnScreenControls": True, "IsOverlay": False, "EnableClickThroughOverlay": True,
        "EnableOnDashboardMessaging": True,
    }

    res = io.BytesIO()
    with zipfile.ZipFile(res, "w", zipfile.ZIP_DEFLATED) as rz:
        for n, b in image_blobs.items():
            rz.writestr(n + ".png", b)

    meta_file = dict(metadata)
    meta_file = {"SimHubVersion": metadata["SimHubVersion"], "Category": None,
                 **{k: v for k, v in metadata.items() if k != "SimHubVersion"}}

    root = DASH_NAME + "/"
    base = root + DASH_NAME + ".djson"
    os.makedirs(DIST_DIR, exist_ok=True)
    out = os.path.join(DIST_DIR, DASH_NAME + ".simhubdash")
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr(base, json.dumps(dash, ensure_ascii=False, separators=(",", ":")).encode("utf-8"))
        z.writestr(base + ".metadata", json.dumps(meta_file, indent=2, ensure_ascii=False).encode("utf-8"))
        z.writestr(base + ".carclasses", "[]")
        z.writestr(base + ".png", png_bytes(previews["Race"].convert("RGB")))
        for i, scr in enumerate(screens):
            z.writestr(f"{base}.{i:02d}.png", png_bytes(previews[scr["Name"]].convert("RGB").resize((640, 360), Image.LANCZOS)))
        z.writestr(base + ".ressources", res.getvalue())
        for fn in sorted(os.listdir(FONT_DIR)):
            if fn.lower().endswith((".ttf", ".txt")):
                z.write(os.path.join(FONT_DIR, fn), root + "_SHFonts/" + fn)
    print(f"Wrote {out}  ({len(screens)} screens, {len(images_meta)} images)")
    print(f"Previews in {PREVIEW_DIR}")


if __name__ == "__main__":
    main()
