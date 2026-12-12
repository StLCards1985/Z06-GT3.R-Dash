<p align="center">
  <img src="assets/flaming_gsr_transparent.png" alt="Flaming GSR logo" width="520">
  <br>
  <strong><a href="https://www.simhubdash.com/">Compatible with SimHub</a></strong>
</p>

<h1 align="center">Corvette Z06 GT3.R Dash</h1>

<p align="center"><strong>Dashboard version: 1.0</strong></p>

<p align="center">
  A 1280 x 720 race dashboard for SimHub, featuring three telemetry pages,
  an automatic pit-limiter overlay, low-glare night mode, and live unit selection.
</p>

![Sample Race dashboard](docs/previews/Race.png)

An independent, community-built dashboard inspired by the Corvette Z06 GT3.R
race display. Designed primarily for Assetto Corsa and Assetto Corsa Competizione,
with additional per-sim telemetry bindings where available.

See the [features and functionality guide](docs/FEATURES.TXT) and
[changelog](docs/CHANGELOG.TXT) for the completed 1.0 release and reconstructed
pre-1.0 development milestones.

## Download and install

1. Download [Corvette Z06 GT3R Dash.simhubdash](dist/Corvette%20Z06%20GT3R%20Dash.simhubdash).
   On GitHub, open the file and select **Download raw file**.
2. Install [SimHub](https://www.simhubdash.com/) on Windows.
3. Double-click the package, or use **Dash Studio > Import dashboard**.
4. Map next/previous page controls and an optional night-mode button.

No Python installation is needed to use the dashboard. Fonts are embedded.
For setup, controls, units, telemetry limits, and the AC Engine Map connector,
see the [user guide](docs/USER_GUIDE.md) or [plain-text guide](docs/README.txt).

## Features

- **Race, Race Basic, Extended** pages, plus an automatic **Pit Limiter** overlay.
- Gear, RPM, speed, tyres, brakes, laps, delta, fuel, and driver-aid telemetry.
- Wheel-lockup indicators for supported AC/ACC telemetry.
- Low-glare day/night palettes, switched by a mapped button.
- Speed, temperature, pressure, and fuel units follow SimHub settings.
- AC connector fuel maps show **High = 3, Balanced = 2, Low = 1**.

## Screens

| Screen | Contents |
| --- | --- |
| 1 - Race | The car's *Race* page: gear, RPM, speed, fuel per lap, tyre pressures and core temps (blue / green / red bands), brake bias, laps, live split, last / best / predicted lap, TC, Multi, ABS, Yaw, Map, Wiper, Dimmer and the headlight icon |
| 2 - Race Basic | The *Race* page without the tyre pressure and core-temperature blocks |
| 3 - Extended | The *Race* page plus brake temperatures, a flag panel, fuel remaining, laps of fuel left and average fuel per lap |
| Overlay - Pit Limiter | Opens automatically when the pit limiter is on: green at or below the limit, orange when less than 20 km/h above it, red above that; side bars fill as you slow to the limit |

Use your SimHub next/previous-screen controls to change pages; the Page box shows the
current page number. **Wheel-lockup quadrants** appear on all three pages in AC and ACC:
a front lock fills the top half (red), a rear lock the bottom half (orange), split by wheel.

## GRID Porsche display layout

The target hardware is the **GRID Porsche 911 GT3 Cup Dashboard Display Unit (1920x720)**.
The dashboard itself is **1280x720** on a black base, using the full canvas. Its boxes are
laid out for that 16:9 canvas and are not stretched or squeezed for the wider panel.

Use a centered 1280x720 output region, or fit the dash with its aspect ratio preserved.
At the panel's native 1920x720 resolution this leaves **320 black pixels on each side**, with no
vertical padding. Do not stretch the 1280-pixel layout to 1920 pixels or the digits and boxes
will look too wide. The GRID previews below show this exact placement.

## Night mode (mapped button)

All pages and the pit-limiter overlay have day and low-glare night palettes. Every colour switches,
including box backgrounds, lockup and pit-limiter fills, icons, values and labels.

- Box backgrounds, fills and icons drop to about 30-60% brightness.
- Text drops from white to a soft grey, and yellow values become amber.
- Status colours (tyre and brake bands, flags, split) keep their hue but are darker and less saturated.
- Peak brightness falls from 255 to about 170 and average screen brightness by about 45%.
  This changes the artwork, not the display's physical backlight setting.
- The **Dimmer** box shows **4** in day mode and **1** in night mode. Telemetry keeps updating in either palette.

![Race dashboard at night](docs/previews/Race%20(night).png)

Map a button using either of the same options supported by the S10 dashboard:

1. **Global toggle (recommended):** in **SimHub > Controls and events > New mapping**, press your
   wheel button and select **Toggle day/night brightness mode**
   (`DataCorePlugin.ToggleDayNightMode`). The dash follows `DataCorePlugin.DayNightMode`;
   reloading the dash preserves the current global mode. This action also affects any device
   day/night brightness settings you have configured in SimHub.
2. **This dash only:** in **Dash Studio**, open this dashboard's or its display device's control
   mappings and assign **Dash action A / Trigger dash action A**. Each press flips the palette.
   Reloading the dash clears this local override, returning to the current global mode.

The global mode and the Action A press count are combined with XOR, so either control can flip
the current palette. **Assign only one of these actions to the same physical button**;
assigning both would toggle twice and cancel the change. No button is preassigned.

## Live data

Core properties are SimHub `DataCorePlugin.GameData.*` values. Speed, temperature, pressure and
fuel follow **SimHub > Settings > Units** (or a per-game override) live, and their labels switch with them.
Colour-band thresholds are compared in psi and °C whichever units are displayed.

| Display | Property | Behaviour |
| --- | --- | --- |
| Gear / RPM / Speed | `Gear`, `Rpms`, `SpeedKmh` with `SpeedLocalUnit` | Speed in km/h, mph or knots; the label and pit-limiter overlay follow the unit |
| Tyre pressures / core temps | `TyrePressure*`, `TyreTemperature*`, `TyrePressureUnit`, `TemperatureUnit` | Blue below, green inside, red above 26.0-28.5 psi and 70-100 °C |
| Brake temps (screen 3) | `BrakeTemperature*` | Coloured against 200-650 °C |
| Brake bias | `BrakeBias`, then `GameRawData.Physics.BrakeBias` | Percent |
| TC / ABS | `TCLevel`, `ABSLevel` | Reported level; Multi shows a fixed 1 because no sim provides it |
| Map | AC: `UDPConnectorDataPlugin.FuelMap`, then `UDPConnectorDataPlugin.FuelExt_fuelMap`, then `EngineMap` | Connector values +1: Low 1, Balanced 2, High 3; falls back to 1 when unavailable |
| Yaw (TC2) | Per-sim raw data: ACC, AC EVO, LMU, AC + CSP `TractionControl2`, iRacing | Mirrors TC when the car has no TC2 |
| Wiper | Per-sim raw data: ACC, AC EVO, LMU, AC + CSP `WiperMode`, iRacing | Reported level; iRacing shows 1/0 for an active toggle or momentary wipe |
| Headlight icon | Per-sim raw data: ACC, AC EVO, LMU, AC + CSP `HeadlightsActive/FlashingLightsActive`, iRacing flash | Lit when lights are on or flashing, dimmed grey otherwise |
| Laps / Last / Best | `CompletedLaps`, `LastLapTime`, `BestLapTime` | Lap count and lap times |
| Predicted lap / Split | `PersistantTrackerPlugin.EstimatedLapTime`, `SessionBestLiveDeltaSeconds` | Split is blank until a best lap is set |
| Fuel (screen 3) | `Fuel`, `Computed.Fuel_LastLapConsumption`, `Fuel_LitersPerLap`, `Fuel_RemainingLaps` | Litres or gallons; per-lap figures need one completed lap |
| Flags (screen 3) | `Flag_*` | Priority: chequered, black, yellow, blue, white, green, orange |
| Pit limiter | `PitLimiterOn`, `PitLimiterSpeedMs` | 80 km/h default when the game reports no limit |
| Lockup | `GameRawData.Physics.WheelAngularSpeed01..04` against `SpeedKmh` while braking | AC and ACC only |
| Night mode | `DataCorePlugin.DayNightMode` XOR `dashactioncount('ActionA')` | See night mode above |

Func A/B, Launch, A/c and Fans, and the defrost icon, are static because the sims do not provide
that data. Shift and TC LEDs are hardware LEDs on the real car; use a SimHub LED profile for them.
Full per-sim field names are in the [user guide](docs/USER_GUIDE.md#data-sources).

## Assetto Corsa Extended Controls / UDP connector

In Assetto Corsa the connector is used **only by the Map box**, so the fuel/engine map changed
with CSP Extended Controls is shown on the dash. All other telemetry uses SimHub's standard properties.
Neither `SimHubUDPConnector.lua` nor `DaZD.UDPConnector.dll` needs modification: the Lua app's
**LegacyDataExtension** exports the CSP fuel map, and the DLL publishes it as
`UDPConnectorDataPlugin.FuelMap`.

On the racing PC (reuse your existing working installation if already configured):

1. Download the plugin from the [SimHubUDPConnector releases](https://github.com/Dasde/SimHubUDPConnector/releases).
   With SimHub closed, copy `DaZD.UDPConnector.dll` into the SimHub installation
   folder, normally `C:\Program Files (x86)\SimHub`. Restart and enable **UDP Connector**.
2. Install/enable the **complete** SimHubUDPConnector Lua app through Content Manager and open its
   window in AC. A standalone `.lua` file is not a complete app: its manifest, extensions and
   support files are also required.
3. Enable **LegacyDataExtension** (enabled by default), or alternatively **FuelExtension**, which
   publishes `UDPConnectorDataPlugin.FuelExt_fuelMap`. Use matching host/port settings, normally
   `127.0.0.1:20777` on the same PC. Keep reset-values-on-game-stop enabled in the SimHub plugin.
4. Re-import this dashboard, enter a driving session and change the map using Extended Controls.
   `UDPConnectorDataPlugin.FuelMap` should change with it in SimHub's Available properties.

The connector's map number is zero-based, so the dash adds 1: **Low (0) = 1, Balanced (1) = 2,
High (2) = 3**. A reported 0 is valid; missing or negative values fall through to the next source.
`GameData.EngineMap` is never offset. Connector data is used only when the current game is
Assetto Corsa. The car must expose CSP's fuel map. This is telemetry feedback only: the dashboard
does not send control inputs or alter Extended Controls.

## Previews

All preview images are in [docs/previews/](docs/previews), produced by rendering the dashboard's
own layout with sample telemetry, not a recorded driving session:

- `Race.png`: screen 1 in 4th gear at 6420 RPM and 118 mph
- `Race Basic.png`: screen 2
- `Extended.png`: screen 3 with brake temperatures, a yellow flag and fuel data
- `Pit Limiter.png`: the pit-limiter overlay in 1st gear at 25 mph
- `Race (idle reference).png`: screen 1 in neutral at idle, with no laps or flags
- `Race (lockup demo).png`: screen 1 with a heavy front-left and light front-right lockup
- `Race (night).png`, `Race Basic (night).png`, `Extended (night).png`, `Pit Limiter (night).png`:
  the same pages with the low-glare palette
- `Race (lockup demo, night).png`: the lockup demo in night mode
- `GRID Porsche 1920x720.png`: the 1280x720 day Race page centered on the physical panel
- `GRID Porsche 1920x720 (night).png`: the same placement in night mode

All previews except the two GRID previews are native 1280x720. GRID previews are 1920x720 with
black side margins. See [known limitations](docs/USER_GUIDE.md#notes-and-limitations).

## Repository layout

```text
assets/
  fonts/                 Fonts and original SIL OFL notices
  flaming_gsr_transparent.png  Project owner's logo
dist/                    Ready-to-import SimHub package
docs/
  previews/              Day/night and GRID 1920x720 sample images
  USER_GUIDE.md          Full setup and telemetry documentation
  README.txt             Windows/macOS-friendly plain-text guide
  FEATURES.TXT           Version 1.0 features and functionality
  CHANGELOG.TXT          Version 1.0 and retrospective pre-release history
src/
  build_dash.py          Dashboard and preview generator
tests/
  test_package.py        Package, asset, and documentation checks
LICENSE                  MIT license for original project work
THIRD_PARTY_NOTICES.md    Font licenses and external dependencies
requirements.txt         Generator dependencies
```

## Build from source

From the repository root, with Python installed:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src\build_dash.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

The generator writes the package to `dist` and previews to `docs/previews`.
Re-import the package after a rebuild. SimHub is required for live telemetry
testing; offline checks do not certify real in-game behavior.

## License and credits

Original project code, dashboard artwork, and documentation are licensed
under [MIT](LICENSE). Bundled fonts retain their **SIL Open Font License 1.1**;
see [third-party notices](THIRD_PARTY_NOTICES.md).

The optional [SimHubUDPConnector](https://github.com/Dasde/SimHubUDPConnector)
is downloaded separately and is not relicensed or redistributed by this repo.

The project owner's logo is not covered by the MIT license and is not an
official SimHub or Corvette logo.
This project is not affiliated with or endorsed by Chevrolet, General Motors,
SimHub, or iRacing. Product names and trademarks belong to their owners.
