==============================================================================
 CORVETTE Z06 GT3.R (SimHub dashboard)
==============================================================================

Dashboard version: 1.0
See FEATURES.TXT for features and functionality and CHANGELOG.TXT for the
completed 1.0 release and retrospective pre-release history.

A replica of the race display in the Chevrolet Corvette Z06 GT3.R,
built for SimHub and Assetto Corsa / Assetto Corsa Competizione at
1280 x 720.

(This is the plain-text version of USER_GUIDE.md. It reads the same in any
editor on Windows or macOS. SimHub itself is Windows software.)

Package contents:

  dist/                              Ready-to-import .simhubdash package
  src/build_dash.py                  Dashboard and preview generator
  assets/fonts/                      Fonts and original SIL OFL notices
  assets/flaming_gsr_transparent.png Project owner's logo
  docs/previews/                     PNG preview of every page
  docs/USER_GUIDE.md                  Full Markdown user guide
  docs/FEATURES.TXT                   Version 1.0 features and functionality
  docs/CHANGELOG.TXT                  Version 1.0 and pre-release history
  tests/                             Offline repository validation
  LICENSE                            MIT license for original project work
  THIRD_PARTY_NOTICES.md              Font and external software notices

The optional SimHubUDPConnector app and DLL are downloaded separately.
Vendor manuals and reference photographs are not part of the public repo.


------------------------------------------------------------------------------
 1. INSTALL
------------------------------------------------------------------------------

 1. Open "dist/Corvette Z06 GT3R Dash.simhubdash", or in SimHub use
    Dash Studio > Import dashboard.

 2. The fonts (Russo One and Chakra Petch) are embedded in the package and
    SimHub should load them on import. If text shows in a fallback font,
    install the files in "assets/fonts" in Windows (right-click >
    Install for all users) and restart SimHub.

 3. Open the dash on your display. On the GRID 1920x720 screen, show it
    as a centered 1280x720 region (or fit with the aspect ratio
    preserved), leaving 320 black pixels on each side. Do not stretch it.

 4. In Dash Studio > Settings (or the device settings), map "Next screen"
    and "Previous screen" to wheel buttons so you can change pages while
    driving.

ASSETTO CORSA ENGINE MAP (EXTENDED CONTROLS)

The Map box reads CSP's fuel/engine map through the external UDP
connector. On the racing PC:

 1. Download the plugin from the upstream releases:
    https://github.com/Dasde/SimHubUDPConnector/releases
    With SimHub closed, copy DaZD.UDPConnector.dll into the SimHub
    installation folder (normally C:\Program Files (x86)\SimHub). Start
    SimHub and enable "UDP Connector" if prompted.

 2. Install the COMPLETE SimHubUDPConnector Lua app through Content Manager:
    https://github.com/Dasde/SimHubUDPConnector/releases
    Enable the app and open its window in Assetto Corsa.
    SimHubUDPConnector.lua is the main script, not a standalone
    installation. It also needs its manifest, extensions and support files.

 3. In the Lua app, enable LegacyDataExtension (enabled by default).
    Alternatively enable FuelExtension. Use matching UDP settings in the
    app and SimHub plugin: normally 127.0.0.1, port 20777 on the same PC.
    Keep the plugin's reset-values-on-game-stop option enabled to clear old
    session data.

 4. Import the updated dashboard, enter a driving session and change the
    map using Extended Controls. In SimHub's Available properties,
    UDPConnectorDataPlugin.FuelMap should change with it, or
    UDPConnectorDataPlugin.FuelExt_fuelMap with FuelExtension.

The standard connector already exports the value; neither the upstream Lua
script nor DLL needs modification. Only the Map binding uses this extra
data; all other controls and the appearance are unchanged. The dash adds
1 to the connector's zero-based map number: Low (0) shows 1, Balanced (1)
shows 2, and High (2) shows 3.


------------------------------------------------------------------------------
 2. DISPLAYED UNITS
------------------------------------------------------------------------------

The dash follows the units set in SimHub > Settings > Units (or a per-game
override). Changes apply live, with no rebuild or reload, and the labels
switch with them:

  Speed         km/h, mph or knots
                Labels: "Speed (km/h)", "Speed (mph)", "Speed (kts)"
                The pit-limiter overlay follows this too.

  Temperature   degrees C, degrees F or Kelvin (tyre core and brakes)
                Labels: "Core Temps [°C]", "Brake Temps [°F]", and so on

  Pressure      psi, kPa or bar
                Shown with 1 decimal (psi), none (kPa) or 2 decimals (bar)

  Fuel          litres or gallons
                Labels: "Liter/Lap" or "Gal/Lap"
                        "Fuel (L)" or "Fuel (gal)"
                        "Avg/Lap (L)" or "Avg/Lap (gal)"

If SimHub reports no unit, the dash falls back to SimHub's defaults
(km/h, °C, litres, psi).


------------------------------------------------------------------------------
 3. PAGES
------------------------------------------------------------------------------

 1. RACE
    The car's Race page: gear, RPM, speed, fuel per lap, tyre pressures and
    core temps (coloured blue / green / red), brake bias, laps, live split,
    last / best / predicted lap, TC, ABS, map.

 2. RACE BASIC
    The car's Race Basic page: the same without the tyre blocks.

 3. EXTENDED
    Race page plus brake temperatures, a flag panel, fuel remaining, laps of
    fuel left and average fuel per lap.

 -  PIT LIMITER (overlay)
    Opens automatically when the pit limiter is on. The background is green
    at or below the limit, orange when less than 20 km/h above it and red
    above that. The side bars fill from the bottom as you slow down to the
    limit.

WHEEL-LOCKUP QUADRANTS appear on all three pages. A front lock fills the top
half of the screen (red) and a rear lock fills the bottom half (orange),
split left and right by wheel. This uses AC/ACC raw wheel speeds, so it only
works in Assetto Corsa and ACC.

Previews of every page (including an idle-state and a lockup example) are
in the "docs/previews" folder.


------------------------------------------------------------------------------
 4. NIGHT MODE (LOW-GLARE)
------------------------------------------------------------------------------

A button switches EVERY colour on the dash to a dimmed, low-glare palette
for night racing:

  - Box backgrounds, the lockup and pit-limiter fills and the icons drop to
    about 30-60 % brightness.
  - Text drops from white to a soft grey, and yellow values become amber.
  - Status colours (tyre and brake bands, flags, split) keep their hue but
    are darker and less saturated, so you can still read them.
  - Peak brightness falls from 255 to about 170 and average screen
    brightness by about 45 %.
  - The "Dimmer" box shows 4 in day mode and 1 in night mode.

Map a button in either of two ways (both can be used together; each press
flips the mode):

 1. GLOBAL (recommended)
    Go to SimHub > Controls and events > New mapping, press your wheel
    button and pick the action "Toggle day/night brightness mode"
    (DataCorePlugin.ToggleDayNightMode). This mode is SimHub-wide, so it
    survives reloading the dash and also switches any day/night brightness
    you have set on your SimHub devices.

 2. THIS DASH ONLY
    In Dash Studio, open the dash's settings or the device that shows it,
    and map "Dash action A" (Trigger dash action A) to your button. This
    only affects this dash. Reloading clears the local override, returning
    to the current global day/night mode.

Night mode is on when exactly one of the two is active, so either button
returns the dash to day. Night previews are the "(night)" images in the
"docs/previews" folder.

Assign only one action to a given physical button; assigning both would
toggle twice and cancel the change.


------------------------------------------------------------------------------
 5. DATA SOURCES
------------------------------------------------------------------------------

  Gear / RPM / Speed
      GameData.Gear, Rpms, SpeedKmh (converted using SpeedLocalUnit)

  Tyre pressures / core temps
      GameData.TyrePressure*, TyreTemperature* (already in your units;
      labelled with TyrePressureUnit and TemperatureUnit)

  Brake temps
      GameData.BrakeTemperature* (already in your temperature unit)

  Brake bias
      GameData.BrakeBias (falls back to GameRawData.Physics.BrakeBias)

  TC / ABS
      GameData.TCLevel, ABSLevel
      (Multi shows a fixed 1, as no sim provides it)

  Map
      Assetto Corsa source priority:
        UDPConnectorDataPlugin.FuelMap
        UDPConnectorDataPlugin.FuelExt_fuelMap
        GameData.EngineMap
      The connector values are displayed as reported plus 1.
      Unavailable/negative values fall through; 0 is valid.
      GameData.EngineMap is not offset in any sim.
      If no source is available, the display falls back to 1.

  Yaw (TC2), all under GameRawData.
      ACC     Graphics.TCCut
      AC EVO  Graphics.electronics.tc_cut_level
      LMU     PlayerNativeTelemetry.mTCCut
      AC+CSP  CSP.Car.TractionControl2
      iRacing Telemetry.dcTractionControl2
      Mirrors TC when the car has no TC2.

  Wiper, all under GameRawData.
      ACC     Graphics.WiperLV
      AC EVO  Graphics.instrumentation.wiper_level
      LMU     PlayerNativeTelemetry.mWiperState
      AC+CSP  CSP.Car.WiperMode
      iRacing Telemetry.dcToggleWindshieldWipers / dcTriggerWindshieldWipers
              (on/off or momentary wipe, shown as 1/0, not a speed)

  Headlight icon, all under GameRawData.
      Lit when the lights are on or flashing, dimmed grey otherwise.
      In iRacing the icon responds only to flashes.
      ACC     Graphics.LightsStage, FlashingLights
      AC EVO  Graphics.instrumentation.main_light_stage, flashing_lights
      LMU     PlayerNativeTelemetry.mHeadlights
      AC+CSP  CSP.Car.HeadlightsActive, FlashingLightsActive
      iRacing Telemetry.dcHeadlightFlash

  Laps
      GameData.CompletedLaps

  Last / Best lap
      GameData.LastLapTime, BestLapTime

  Predicted lap / Split
      PersistantTrackerPlugin.EstimatedLapTime, SessionBestLiveDeltaSeconds

  Fuel
      GameData.Fuel, Computed.Fuel_LastLapConsumption and
      Fuel_LitersPerLap, all in your fuel unit. Despite its name,
      Fuel_LitersPerLap is in gallons when SimHub is set to gallons;
      FuelUnit selects the label. Fuel_RemainingLaps is a lap count.

  Flags
      GameData.Flag_*
      (priority: chequered, black, yellow, blue, white, green, orange)

  Pit limiter
      GameData.PitLimiterOn, PitLimiterSpeedMs

  Lockup
      GameRawData.Physics.WheelAngularSpeed01..04 against SpeedKmh while
      braking

  Night mode
      DataCorePlugin.DayNightMode XOR dashactioncount('ActionA')


------------------------------------------------------------------------------
 6. CUSTOMISING
------------------------------------------------------------------------------

The colour bands and other settings are at the top of src/build_dash.py:

  PRESSURE_PSI           26.0 - 28.5 psi
                         (blue below, green inside, red above)
  CORE_TEMP_C            70 - 100 °C
  BRAKE_TEMP_C           200 - 650 °C
  PIT_LIMIT_DEFAULT_KMH  80 km/h, used when the game does not report the
                         pit speed limit
  LOCK_LIGHT_RATIO /     0.80 / 0.55 (wheel speed / car speed)
  LOCK_HEAVY_RATIO
  WHEEL_RADIUS_M         0.340 m front, 0.355 m rear

Thresholds are always given in psi and °C. Live pressures and temperatures
are converted back to psi and °C only for the colour comparison, so the
bands stay the same whichever units you choose. The values on screen are
shown in your units.

The night palette lives in NIGHT_MAP and night_color() (text and fill
colours) and night_params() (image brightness and saturation), also in
src/build_dash.py.

To rebuild after editing (needs Python 3 and Pillow):

    python -m pip install -r requirements.txt
    python src\build_dash.py

Run from the repository root. This rewrites the package in "dist" and the
images in "docs/previews". Re-import the dash to use the new version.


------------------------------------------------------------------------------
 7. NOTES AND LIMITATIONS
------------------------------------------------------------------------------

  - The Multi, Func A/B, Launch, A/c and Fans boxes, and the defrost icon,
    are static. The sims don't provide this data. "Page" shows the current
    page number, and "Dimmer" shows the night-mode state.
  - Yaw, Wiper and the headlight icon read each sim's own raw data, because
    SimHub has no common property for them. Bindings cover ACC, AC EVO,
    Le Mans Ultimate, iRacing, and Assetto Corsa with Custom Shaders Patch
    (CSP), subject to the telemetry limits below. In any other sim, Yaw
    mirrors TC, Wiper shows 0 and the headlight icon stays dimmed.
  - Original Assetto Corsa only reports TC2, wipers and lights through CSP.
    Without CSP you get the fallbacks above.
  - Assetto Corsa Engine Map needs a car exposing CSP's fuel map and the
    complete UDP connector setup above. Without connector data the dash
    retains its standard SimHub EngineMap source, which may not update in
    AC. This is telemetry feedback only; the dashboard does not send
    control inputs or alter Extended Controls.
  - iRacing uses the agreed limited behavior: Wiper shows 1 when the toggle
    or momentary-wipe control is active, otherwise 0; it is not a speed
    readout. The headlight icon responds only to the flash control.
    A dim icon means no flash is reported, not that normal headlights are
    off. No wiper speed or steady headlight state is inferred: neither was
    found in the checked SDK variable catalog, and a live iRacing session
    was not available to verify car-specific additions. iRacing only
    provides controls on cars that have them; otherwise Yaw mirrors TC,
    matching the Z06's TC-linked Yaw setting.
  - In Le Mans Ultimate, Yaw shows TC Cut. LMU's separate TC Slip setting
    is not shown.
  - The split shows nothing until a best lap is set in the session.
  - Fuel per lap and average-per-lap figures need one completed lap.
  - In Assetto Corsa, SimHub reads TC and ABS levels from the car's
    electronics.ini.
  - Shift and TC LEDs on the real display are hardware LEDs. They are not
    drawn on screen; use a SimHub LED profile for them.


------------------------------------------------------------------------------
 8. TESTING
------------------------------------------------------------------------------

During pre-1.0 development, the dash was tested in SimHub 9.13.7 against simulated Assetto Corsa
telemetry, viewed in SimHub's web dash viewer (http://localhost:8888/Dash).
These were checked live:

  - Import, including the embedded fonts.
  - All binding expressions evaluate in SimHub without errors.
  - Gear, RPM, speed, tyre/brake temperatures, brake bias, TC, ABS, laps,
    last/best/predicted lap, live split and fuel per lap, all updating over
    simulated laps.
  - Paging through Race, Race Basic and Extended.
  - Brake-temperature colour bands.
  - Yellow, blue and chequered flag banners.
  - The fuel remaining, fuel-laps and average-per-lap boxes.
  - The pit-limiter overlay.
  - Wheel-lockup quadrants.
  - Night mode through both the global toggle and Dash action A, in each
    direction.
  - Unit handling: every dash binding that depends on units was evaluated in
    SimHub's formula engine for all speed (km/h, mph, kts), temperature
    (°C, °F, K), pressure (psi, kPa, bar) and fuel (L, gal) settings.
    Labels, displayed values and colour bands were all correct. SimHub's own
    unit properties were confirmed to deliver values already converted to
    your chosen units. The unit setting was not flipped in the SimHub UI
    during a live session, so the first time you change a unit it is worth
    a quick look at the dash.
  - Yaw, Wiper and headlight icon: with simulated CSP data in Assetto
    Corsa, all three changed live in the web viewer as TC2, wiper mode and
    lights were changed (lights on, off and flashing). The per-sim
    expressions were also evaluated in SimHub's formula engine with sample
    values for ACC, AC EVO, Le Mans Ultimate, iRacing and AC with and
    without CSP, on every page, in day and night mode. The raw field names
    for each sim come from SimHub's own game readers. They have not been
    tested in ACC, AC EVO, LMU or iRacing themselves, as those sims aren't
    installed on the test PC.
  - Additional iRacing formula checks cover a valid TC2 value of 0 and a
    momentary wipe without the toggle field. These validate the agreed
    limited behavior, not wiper speed or steady headlight state.
  - Engine Map: 42 formula checks cover all three pages, Low/Balanced/High
    numbering, connector priority, missing/negative values and isolation
    from other sims. Local UDP packets through the upstream DLL verified
    the display values 3, 2 and 1 with simulated AC telemetry, including
    the FuelExtension path. Image assets, previews, layouts and every
    non-Map binding are unchanged.

End-to-end latency from telemetry change to screen was about 50 ms. Testing
found one issue: the chequered-flag text was hard to read on the
chequerboard. Version 0.2 added a dark plate inside a chequered border;
version 1.0 retains that readability fix.


------------------------------------------------------------------------------
 9. CREDITS
------------------------------------------------------------------------------

Fonts: Russo One (https://fonts.google.com/specimen/Russo+One) and
Chakra Petch (https://fonts.google.com/specimen/Chakra+Petch), both under
the SIL Open Font License (see "assets/fonts"). The layout follows the
iRacing Corvette Z06 GT3.R user manual; the manual is not redistributed.

Original project work is MIT licensed; see LICENSE. Fonts retain their
SIL OFL license. See THIRD_PARTY_NOTICES.md for external dependencies.
The project logo is original, not an official SimHub or Corvette logo.
This project is not affiliated with or endorsed by Chevrolet, General
Motors, SimHub, or iRacing.
