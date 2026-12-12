<p align="center">
  <img src="assets/flaming_gsr_transparent.png" alt="Flaming GSR logo" width="520">
  <br>
  <strong>Compatible with SimHub</strong>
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

![Race dashboard at night](docs/previews/Race%20(night).png)

All screenshots use sample telemetry, not a recorded driving session.
See [all previews](docs/previews) and [known limitations](docs/USER_GUIDE.md#notes-and-limitations).

## Repository layout

```text
assets/
  fonts/                 Fonts and original SIL OFL notices
  flaming_gsr_transparent.png  Project owner's logo
dist/                    Ready-to-import SimHub package
docs/
  previews/              Day/night dashboard sample images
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
