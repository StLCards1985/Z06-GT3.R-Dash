# Corvette Z06 GT3.R (SimHub dashboard)

**Dashboard version: 1.0.** See [FEATURES.TXT](FEATURES.TXT) for an overview
and [CHANGELOG.TXT](CHANGELOG.TXT) for the reconstructed pre-release history.

A replica of the race display in the Chevrolet Corvette Z06 GT3.R, built for SimHub and
Assetto Corsa / Assetto Corsa Competizione at **1280 x 720**.

![Race page](./previews/Race.png)

## Install

1. Download [Corvette Z06 GT3R Dash.simhubdash](../dist/Corvette%20Z06%20GT3R%20Dash.simhubdash) and double-click it (or in SimHub: *Dash Studio → Import dashboard*).
2. The fonts (Russo One and Chakra Petch) are embedded in the package, and SimHub should load them on import.
   If text shows in a fallback font, install the files in [fonts](../assets/fonts) in Windows
   (right-click → *Install for all users*) and restart SimHub.
3. Open the dash on your display. On the GRID 1920x720 screen, show it as a centered 1280x720
   region (or fit with the aspect ratio preserved), leaving 320 black pixels on each side; do not stretch it.
4. In *Dash Studio → Settings* (or the device settings), map **Next screen / Previous screen** to wheel
   buttons so you can change pages while driving.

### Assetto Corsa Engine Map (Extended Controls)

The Map box reads CSP's fuel/engine map through the external UDP connector. On the racing PC:

1. Download the plugin from the [SimHubUDPConnector releases](https://github.com/Dasde/SimHubUDPConnector/releases).
   With SimHub closed, copy `DaZD.UDPConnector.dll` into the SimHub installation
   folder (normally `C:\Program Files (x86)\SimHub`), then start SimHub and enable **UDP Connector** if prompted.
2. Install the **complete** [SimHubUDPConnector Lua app](https://github.com/Dasde/SimHubUDPConnector/releases)
   through Content Manager. Enable the app and open its window in Assetto Corsa.
   `SimHubUDPConnector.lua` is the app's main script, not a standalone
   installation: it also needs its manifest, `extensions` and other support files.
3. In the Lua app, enable **LegacyDataExtension** (enabled by default). Alternatively enable **FuelExtension**.
   Use matching UDP settings in the app and SimHub plugin: normally `127.0.0.1`, port `20777` on the same PC.
   Keep the plugin's reset-values-on-game-stop option enabled to clear old session data.
4. Import the updated dashboard, enter a driving session and change the map using Extended Controls.
   In SimHub's Available properties, `UDPConnectorDataPlugin.FuelMap` should change with it
   (or `UDPConnectorDataPlugin.FuelExt_fuelMap` with FuelExtension).

The standard connector already exports the required value; neither the upstream Lua script nor DLL needs
modification. Only the Map binding uses this additional data; all other controls and the appearance are unchanged.
The dashboard adds 1 to the connector's zero-based map number: Low (0) shows **1**,
Balanced (1) shows **2**, and High (2) shows **3**.

**Displayed units:** the dash follows the units set in *SimHub → Settings → Units* (or a per-game override).
Changes apply live, with no rebuild or reload, and the labels switch with them:

| Quantity | Options | Labels shown |
|----------|---------|--------------|
| Speed | km/h, mph, knots | `Speed (km/h)`, `Speed (mph)`, `Speed (kts)` (the pit-limiter overlay follows too) |
| Temperature (tyre core, brakes) | °C, °F, K | `Core Temps [°C]`, `Brake Temps [°F]`, and so on |
| Pressure | psi, kPa, bar | Shown as `0.0`, `0` or `0.00` respectively |
| Fuel | litres, gallons | `Liter/Lap` or `Gal/Lap`, `Fuel (L)` or `Fuel (gal)`, `Avg/Lap (L)` or `Avg/Lap (gal)` |

If SimHub reports no unit, the dash falls back to SimHub's defaults (km/h, °C, litres, psi).

## Pages

| # | Page | Content |
|---|------|---------|
| 1 | **Race** | The car's *Race* page: gear, RPM, speed, fuel per lap, tyre pressures and core temps (coloured blue / green / red), brake bias, laps, live split, last / best / predicted lap, TC, ABS, map. |
| 2 | **Race Basic** | The car's *Race Basic* page: the same without the tyre blocks. |
| 3 | **Extended** | Race page plus brake temperatures, a flag panel, fuel remaining, laps of fuel left and average fuel per lap. |
| – | **Pit Limiter** (overlay) | Opens automatically when the pit limiter is on. Background is green at or below the limit, orange when less than 20 km/h above it and red above that. The side bars fill from the bottom as you slow down to the limit. |

**Wheel-lockup quadrants** appear on all three pages. A front lock fills the top half of the screen
(red) and a rear lock fills the bottom half (orange), split left and right by wheel. This uses AC/ACC
raw wheel speeds, so it only works in Assetto Corsa and ACC.

Previews of every page (including an idle-state and a lockup example) are in [previews](./previews).

## Night mode (low-glare)

A button switches **every colour on the dash** to a dimmed, low-glare palette for night racing:

- Box backgrounds, the lockup and pit-limiter fills and the icons drop to about 30–60 % brightness.
- Text drops from white to a soft grey, and yellow values become amber.
- Status colours (tyre and brake bands, flags, split) keep their hue but are darker and less saturated, so you can still read them.
- Peak brightness falls from 255 to about 170 and average screen brightness by about 45 %.
- The **Dimmer** box shows **4** in day mode and **1** in night mode.

![Race page, night mode](./previews/Race%20(night).png)

Map a button in either of two ways (both can be used together; each press flips the mode):

1. **Global (recommended).** Go to *SimHub → Controls and events → New mapping*, press your wheel button
   and pick the action **Toggle day/night brightness mode** (`DataCorePlugin.ToggleDayNightMode`).
   This mode is SimHub-wide, so it survives reloading the dash and also switches any day/night
   brightness you have set on your SimHub devices.
2. **This dash only.** In *Dash Studio*, open the dash's settings or the device that shows it, and map
   **Dash action A** (*Trigger dash action A*) to your button. This only affects this dash.
   Reloading clears the local override, returning to the current global day/night mode.

Night mode is on when exactly one of the two is active, so either button returns the dash to day.
Assign only one action to a given physical button; assigning both would toggle
twice and cancel the change.
Night previews are the `(night)` images in [previews](./previews).

## Data sources

| Display | SimHub property |
|---------|-----------------|
| Gear / RPM / Speed | `GameData.Gear`, `Rpms`, `SpeedKmh` (converted using `SpeedLocalUnit`) |
| Tyre pressures / core temps | `GameData.TyrePressure*`, `TyreTemperature*` (already in your units; labelled with `TyrePressureUnit`, `TemperatureUnit`) |
| Brake temps | `GameData.BrakeTemperature*` (already in your temperature unit) |
| Brake bias | `GameData.BrakeBias` (falls back to `GameRawData.Physics.BrakeBias`) |
| TC / ABS | `GameData.TCLevel`, `ABSLevel` (Multi shows a fixed 1, as no sim provides it) |
| Map | In Assetto Corsa: `UDPConnectorDataPlugin.FuelMap`, then `UDPConnectorDataPlugin.FuelExt_fuelMap`, then `GameData.EngineMap`. The two connector sources are displayed as their reported value plus 1. Unavailable/negative values fall through; 0 is valid. `GameData.EngineMap` is not offset in any sim. If no source is available, the display falls back to 1. |
| Yaw (TC2) | `GameRawData.` + ACC `Graphics.TCCut`, AC EVO `Graphics.electronics.tc_cut_level`, LMU `PlayerNativeTelemetry.mTCCut`, AC + CSP `CSP.Car.TractionControl2`, iRacing `Telemetry.dcTractionControl2`; mirrors TC when the car has no TC2 |
| Wiper | `GameRawData.` + ACC `Graphics.WiperLV`, AC EVO `Graphics.instrumentation.wiper_level`, LMU `PlayerNativeTelemetry.mWiperState`, AC + CSP `CSP.Car.WiperMode`, iRacing `Telemetry.dcToggleWindshieldWipers` / `dcTriggerWindshieldWipers` (on/off or momentary wipe, shown as 1/0, not a speed) |
| Headlight icon | Lit when the lights are on or flashing, dimmed grey otherwise (iRacing: flash only). `GameRawData.` + ACC `Graphics.LightsStage` / `FlashingLights`, AC EVO `Graphics.instrumentation.main_light_stage` / `flashing_lights`, LMU `PlayerNativeTelemetry.mHeadlights`, AC + CSP `CSP.Car.HeadlightsActive` / `FlashingLightsActive`, iRacing `Telemetry.dcHeadlightFlash` |
| Laps | `GameData.CompletedLaps` |
| Last / Best lap | `GameData.LastLapTime`, `BestLapTime` |
| Predicted lap / Split | `PersistantTrackerPlugin.EstimatedLapTime`, `SessionBestLiveDeltaSeconds` |
| Fuel | `GameData.Fuel`, `Computed.Fuel_LastLapConsumption` and `Fuel_LitersPerLap`, all in your fuel unit (despite its name, `Fuel_LitersPerLap` is in gallons when SimHub is set to gallons; `FuelUnit` selects the label); `Fuel_RemainingLaps` is a lap count |
| Flags | `GameData.Flag_*` (priority: chequered, black, yellow, blue, white, green, orange) |
| Pit limiter | `GameData.PitLimiterOn`, `PitLimiterSpeedMs` |
| Lockup | `GameRawData.Physics.WheelAngularSpeed01..04` against `SpeedKmh` while braking |
| Night mode | `DataCorePlugin.DayNightMode` XOR `dashactioncount('ActionA')` |

## Customising

The colour bands and other settings are at the top of [build_dash.py](../src/build_dash.py):

| Setting | Default |
|---------|---------|
| `PRESSURE_PSI` | 26.0 – 28.5 psi (blue below, green inside, red above) |
| `CORE_TEMP_C` | 70 – 100 °C |
| `BRAKE_TEMP_C` | 200 – 650 °C |
| `PIT_LIMIT_DEFAULT_KMH` | 80 km/h, used when the game does not report the pit speed limit |
| `LOCK_LIGHT_RATIO` / `LOCK_HEAVY_RATIO` | 0.80 / 0.55 (wheel speed ÷ car speed) |
| `WHEEL_RADIUS_M` | 0.340 m front, 0.355 m rear |

Thresholds are always given in psi and °C. Live pressures and temperatures are converted back to psi and °C
only for the colour comparison, so the bands stay the same whichever units you choose. The values on screen
are shown in your units.

The night palette lives in `NIGHT_MAP` and `night_color()` (text and fill colours) and `night_params()`
(image brightness and saturation), also in [build_dash.py](../src/build_dash.py).

To rebuild after editing:

```powershell
python -m pip install -r requirements.txt
python src\build_dash.py
```

Run these commands from the repository root. This rewrites the package in `dist` and the images in
`docs/previews`. Re-import the dash in SimHub to use the new version.

## Notes and limitations

- The Multi, Func A/B, Launch, A/c and Fans boxes, and the defrost icon, are static.
  The sims don't provide this data. Page shows the current page number, and Dimmer shows the night-mode state.
- Yaw, Wiper and the headlight icon read each sim's own raw data, because SimHub has no common property for
  them. Bindings cover ACC, AC EVO, Le Mans Ultimate, iRacing, and Assetto Corsa with Custom Shaders Patch (CSP),
  subject to the telemetry limits below.
  In any other sim, Yaw mirrors TC, Wiper shows 0 and the headlight icon stays dimmed.
- Original Assetto Corsa only reports TC2, wipers and lights through CSP. Without CSP you get the fallbacks above.
- Assetto Corsa Engine Map needs a car exposing CSP's fuel map and the complete UDP connector setup above.
  Without connector data the dash retains its standard SimHub EngineMap source, which may not update in AC.
  This is telemetry feedback only; the dashboard does not send control inputs or alter Extended Controls.
- iRacing uses the agreed limited behavior: Wiper shows 1 when the toggle or momentary-wipe control is
  active, otherwise 0; it is not a speed readout. The headlight icon responds only to the flash control.
  A dim icon means no flash is reported, not that normal headlights are off. No wiper speed or steady
  headlight state is inferred: neither was found in the checked SDK variable catalog, and a live iRacing
  session was not available to verify car-specific additions. iRacing only provides controls on cars that
  have them; otherwise Yaw mirrors TC, matching the Z06's TC-linked Yaw setting.
- In Le Mans Ultimate, Yaw shows TC Cut. LMU's separate TC Slip setting is not shown.
- The split shows nothing until a best lap is set in the session.
- Fuel per lap and average-per-lap figures need one completed lap.
- In Assetto Corsa, SimHub reads TC and ABS levels from the car's `electronics.ini`.
- Shift and TC LEDs on the real display are hardware LEDs. They are not drawn on screen; use a SimHub LED profile for them.

## Testing

During pre-1.0 development, the dash was tested in SimHub 9.13.7 against simulated Assetto Corsa telemetry, viewed in SimHub's
web dash viewer (`http://localhost:8888/Dash`). These were checked live:

- Import, including the embedded fonts.
- All binding expressions evaluate in SimHub without errors.
- Gear, RPM, speed, tyre/brake temperatures, brake bias, TC, ABS, laps,
  last/best/predicted lap, live split and fuel per lap, all updating over simulated laps.
- Paging through Race, Race Basic and Extended.
- Brake-temperature colour bands.
- Yellow, blue and chequered flag banners.
- The fuel remaining, fuel-laps and average-per-lap boxes.
- The pit-limiter overlay.
- Wheel-lockup quadrants.
- Night mode through both the global toggle and Dash action A, in each direction.
- Unit handling: every dash binding that depends on units was evaluated in SimHub's formula engine for all
  speed (km/h, mph, kts), temperature (°C, °F, K), pressure (psi, kPa, bar) and fuel (L, gal) settings.
  Labels, displayed values and colour bands were all correct. SimHub's own unit properties were confirmed
  to deliver values already converted to your chosen units. I did not flip the unit setting in the SimHub
  UI during a live session, so the first time you change a unit it is worth a quick look at the dash.
- Yaw, Wiper and headlight icon: with simulated CSP data in Assetto Corsa, all three changed live in the web
  viewer as TC2, wiper mode and lights were changed (lights on, off and flashing). The per-sim expressions were
  also evaluated in SimHub's formula engine with sample values for ACC, AC EVO, Le Mans Ultimate, iRacing and
  AC with and without CSP, on every page, in day and night mode. The raw field names for each sim come
  from SimHub's own game readers. They have not been tested in ACC, AC EVO, LMU or iRacing themselves, as those
  sims aren't installed on the test PC.
- Additional iRacing formula checks cover a valid TC2 value of 0 and a momentary wipe without the toggle
  field. These validate the agreed limited behavior, not wiper speed or steady headlight state.
- Engine Map: 42 formula checks cover all three pages, Low/Balanced/High numbering, connector priority,
  missing/negative values and isolation from other sims. Local UDP packets through the upstream DLL
  verified the display values 3, 2 and 1 with simulated AC telemetry, including the FuelExtension path.
  Image assets, previews, layouts and every non-Map binding are unchanged.

End-to-end latency from telemetry change to screen was about 50 ms. Testing found one issue: the
chequered-flag text was hard to read on the chequerboard. Version 0.2 added a dark
plate inside a chequered border; version 1.0 retains that readability fix.

## Credits

Fonts: [Russo One](https://fonts.google.com/specimen/Russo+One) and
[Chakra Petch](https://fonts.google.com/specimen/Chakra+Petch), both under the SIL Open Font License
(see [fonts](../assets/fonts)). The layout follows the iRacing Corvette Z06 GT3.R user manual;
the manual is not redistributed here. See [third-party notices](../THIRD_PARTY_NOTICES.md).
