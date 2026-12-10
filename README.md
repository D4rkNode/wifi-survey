# Wi-Fi Survey

Plan and check Wi-Fi in a house, in the spirit of Ekahau. Draw or import the floor plan, place access points and see the coverage before anything is bought, or walk around and measure the Wi-Fi you already have. It runs locally on your own computer, in English and Danish.

![Predicted coverage on the floor plan](docs/screenshots/planning-coverage.png)

## Download

Get it from the [latest release](https://github.com/D4rkNode/wifi-survey/releases/latest) and double-click it. No installation.

- **Windows:** `WifiSurvey.exe`
- **Mac (Apple silicon):** `WifiSurvey-mac` (the first time: right-click, *Open*)
- **Exe blocked** by Defender or a company policy? Download **Source code (zip)**, unzip it and double-click `Start-Windows.bat` (Mac: `Start-Mac.command`).

The first time on Windows, SmartScreen warns because the file is not signed: click *More info*, then *Run anyway*. On Windows 11 24H2 and later, location services must be on so the program may read the Wi-Fi signal; the program shows you where.

## What it does

- **Plan:** place access points yourself or automatically and see coverage, roaming and channel overlap. UniFi and FortiAP models with real antenna patterns.
- **Measure:** click where you stand or walk a route; the heatmap shows signal, speed or latency.
- **Find the problem:** a prioritised list of causes with concrete steps, and a guide for moving a mesh point.
- **Draw the house:** rooms, doors, windows, furniture and garden, or import a floor plan and let the program find the walls and rooms.
- **3D:** the house and garden in 3D, by day or night, with the heatmap as floor.
- **Report:** a PDF with heatmaps, room by room, findings and an installation plan, with your own logo.

## Screenshots

| | |
|---|---|
| ![Survey heatmap](docs/screenshots/survey-heatmap.png) **Survey:** measured signal as a heatmap | ![Room overview](docs/screenshots/room-overview.png) **Room overview:** rooms on the plan, coloured by result |
| ![Roaming](docs/screenshots/planning-roaming.png) **Roaming:** where at least two access points meet the requirement | ![Channels](docs/screenshots/planning-channels.png) **Channels:** where access points on the same channel interfere |
| ![Wall detection](docs/screenshots/wall-detection.png) **Wall detection:** outer walls, inner walls and windows found automatically | ![UniFi import](docs/screenshots/unifi-import.png) **UniFi import (optional):** access points, models and channels from the controller |
| ![Overview](docs/screenshots/overview.png) **Overview:** live status, setup progress and the most important findings | ![Setup guide](docs/screenshots/setup-guide.png) **Setup guide:** scale, walls, rooms and access points, step by step after importing a floor plan |
| ![3D view](docs/screenshots/view-3d.png) **3D view:** the house and garden as a 3D model with light and shadows, furniture, the heatmap as floor and access points marked on it | ![Dark theme](docs/screenshots/dark-theme.png) **Dark theme:** switch with the moon/sun at the bottom of the menu, or choose Light, Dark or Match system under Settings |
| ![Report](docs/screenshots/report.png) **Report:** live preview of the current state, ready as PDF | ![Draw the house with furniture](docs/screenshots/draw-house-furniture.png) **Draw the house yourself:** rooms, doors, windows and furniture; fridges, cars and other items that weaken Wi-Fi count in the heatmap |
| ![Furniture in 3D](docs/screenshots/furniture-3d.png) **Furniture in 3D:** detailed furniture with soft shadows, so the plan is easy to recognise for anyone | ![Outdoor areas](docs/screenshots/outdoor-areas.png) **Outdoor areas:** lawn, terrace, driveway, hedges and trees around the house, with the coverage shown outside too |
| ![Evening and night in 3D](docs/screenshots/night-3d.png) **Evening and night:** only the lamps you place give light; it stays in the room and spills out through the windows | |

## More

- **[User guide](docs/GUIDE.md):** getting started, running from source, every feature, shortcuts, limitations and where data is stored.
- **[Privacy and security](PRIVACY.md):** how releases are built, what the program does on your computer and what it sends over the network.
- **License:** [MIT](LICENSE). Bundled third-party files are listed under [For developers](docs/DEVELOPERS.md#licenses).
- **[For developers](docs/DEVELOPERS.md):** releasing, translations, files and licenses.
