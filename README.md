# Wi-Fi Survey

A local web app for on-site Wi-Fi surveys and planning, in the spirit of Ekahau. It measures signal and speed where you stand, draws a heatmap on the floor plan, predicts coverage before you move or buy access points, finds devices on the network, and produces a PDF report.

Everything runs on your own computer. The heatmap is drawn in Ekahau style with contour lines and a gently moving live signal, the floor plan can be shown in 3D (by day, evening or night), you can draw gardens and other outdoor areas, there is a light and a dark theme that can follow your system, and every heatmap can be downloaded as a PNG. The interface is available in **English and Danish**: switch with **EN / DA** at the bottom of the menu. It starts in Danish when the browser is set to Danish, otherwise in English.

![Predicted coverage on the floor plan](docs/screenshots/planning-coverage.png)

## Download

Get the program from the [latest release](https://github.com/D4rkNode/wifi-survey/releases/latest):

- **Windows:** `WifiSurvey.exe`. Double-click it. No installation and no Python needed.
- **Mac (Apple silicon):** `WifiSurvey-mac`.
- **If the exe is blocked** by Microsoft Defender or a company policy: download **Source code (zip)** from the same release, unzip it and double-click `Start-Windows.bat` (Mac: `Start-Mac.command`). It is the same program; it installs Python the first time if it is missing.

More details under [Getting started](#getting-started).

**[Privacy and security](PRIVACY.md)**: how releases are built, what the program does on your computer and what it sends over the network. Licensed under the [MIT License](LICENSE). Bundled third-party files: the Inter font (SIL OFL, `assets/Inter-OFL.txt`) tesseract.js with Danish language data for reading room names (Apache-2.0, `assets/ocr/README.txt`), and Three.js for the 3D view (MIT, `assets/three/LICENSE-three.txt`) with furniture models adapted from [floorplan-3d](https://github.com/wy51ai/floorplan-3d) (MIT, `assets/three/LICENSE-floorplan-3d.txt`).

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

## Getting started

**Testers:** download `WifiSurvey.exe` (Windows) or `WifiSurvey-mac` from the latest release and double-click it. No Python needed. If the exe is blocked, use **Source code (zip)** and `Start-Windows.bat` instead (see below).

The first time:

- **Windows SmartScreen** warns because the file is not signed. Click *More info* (*Flere oplysninger*), then *Run anyway* (*Kør alligevel*).
- **Location must be on** (Windows 11 24H2 and later): *Settings > Privacy & security > Location*, turn on location services and *Let desktop apps access your location*. Otherwise Windows does not let the program read the Wi-Fi signal. The program then shows a quiet notice with *Show me how* (*Sådan*), which opens the right setting.
- A black console window opens, then the program in its own window (Microsoft Edge or Google Chrome in app mode: no tabs or address bar, so the floor plan gets more room). Without Edge or Chrome it opens in your normal browser. The console window is the program itself; close it to stop.
- **Mac:** the Mac build runs on Apple silicon (M1 and later). The first time, right-click and choose *Open*.

**If the executable will not start.** On managed PCs, Microsoft Defender or a company policy may block `WifiSurvey.exe` because it is new and not signed (for example the attack surface reduction rule *Block executable files from running unless they meet a prevalence, age, or trusted list criterion*). The program is the same when run from source, so use that instead:

1. On the release page, download **Source code (zip)** under *Assets*.
2. Unzip it, for example to *Documents*.
3. Double-click `Start-Windows.bat` (Mac: `Start-Mac.command`). See *Running from source* below.

The source version keeps its projects in the `data/` folder next to the program, not in the same place as the executable. To move a project between them, use *Export* and *Import* under *All projects* (*Alle projekter*).

### Running from source

Requires Python 3.8+ and nothing else (no packages to install).

- **Windows:** unzip and double-click `Start-Windows.bat`. If Python is missing, it installs it with winget (first time only); close the window and double-click again.
- **Mac:** double-click `Start-Mac.command` (the first time, right-click and choose *Open*).
- **Command line:** `python wifi_diagnose.py` on Windows (or `py wifi_diagnose.py`), `python3 wifi_diagnose.py` on Mac.
- **Demo without measuring:** add `--demo` for example data and simulated measurements.

The program opens in its own window at `http://127.0.0.1:8765` (add `--browser-tab` to use an ordinary browser tab instead). Close the console window or press Ctrl+C to stop.

## Search and shortcuts

Press **Ctrl+K** (Mac: Cmd+K) or click **Search** at the top of the menu to jump to a room, access point, floor, project or page, or to run an action such as *Place automatically* or *Make PDF report*. Press **?** to see all keyboard shortcuts. Click the version number at the bottom of the menu to see what is new.

## Floors

Add a floor with **+ Etage** above the floor plan, rename it with **Omdøb**, and delete the selected floor with **Slet etage** (or right-click the floor tab). Deleting can be undone from the message that appears.

## Two ways to use it

When you create a project, the overview asks what you want to do. You can switch at any time on the overview, and nothing is lost.

- **Plan a new setup:** no access points are up yet. Add the floor plan and walls, place the access points yourself or with *Place automatically*, and see the calculated coverage. *Check the plan* (in place of *Find the problems*) lists floors and rooms that do not meet the requirement, points on the same channel and missing scale or walls. The report becomes an **installation plan**: drawing, room, mounting, model, channel and distance to the nearest walls for each point, plus a shopping list. When the points are up, a *verification walk* measures the real coverage.
- **Fix the current Wi-Fi:** the points are already up. Mark them on the floor plan, walk around and measure, find the problems and make the PDF report (the workflow below).
- **Draw the house yourself:** no floor plan? Draw it in the app (see *Drawing a house* below), then plan or troubleshoot as above.

## Typical workflow

1. **Project:** one project per house or address (*Alle projekter*). You can pick the floor plan already when creating the project, and the app goes straight to it. Projects can be duplicated, exported and imported as a single file including floor plans.
2. **Floor plan:** import an image (JPG, PNG, WebP or SVG; save a PDF page as an image first). The program asks for the scale straight away: click both ends of a known length and type it in metres.
   After the import, a **setup guide** walks you through scale, walls, rooms and access points. Each step can be done automatically, by hand, or skipped, and you can continue the guide later from the bar above the drawing.
3. **Walls:** use *Find vægge automatisk* (magic wand) or draw them yourself. Pick materials so the prediction and the heatmap respect the walls.
4. **Plan:** place access points, choose UniFi models, and check predicted coverage, roaming and channel overlap before anything is moved.
5. **Measure:** walk around and click where you stand (*Mål punkt*), or walk a route (*Gå rute*). The heatmap shows real signal, speed or latency.
6. **Find the problem:** *Find fejlen* gives a prioritised list of causes with concrete steps, and *Flyt-guide* follows the signal live while you move a mesh point.
7. **Report:** *Rapport* shows a live preview of a report on the Wi-Fi as it is now: summary and key figures, heatmaps per floor (survey and/or predicted coverage, optionally roaming and channel interference), room by room, access points, channels and neighbours, findings with recommendations, and method. A before/after comparison is an optional section when a floor has two surveys. Tick the sections you want, then *Download PDF* (A4 with page numbers) or save it as an HTML file. The report follows the selected language. Under *Indstillinger* → *Rapportens udseende* you can add your own logo, accent colour (suggested from the logo and darkened automatically if it is too light to read), company name, contact and address. The logo sits opposite the title, the colour is used only for lines and headings, and the heatmap colours never change. These settings apply to all projects on the computer.

The *Overblik* page shows the setup in six steps with progress, so a colleague can see what is missing.

## Drawing a house

*Tegn huset selv* (draw the house yourself) is on the overview and next to the floor plan import. You get a blank drawing with a grid in metres, so there is no scale step. Start blank or from a template (detached house, L-shaped house, terraced house), choose the size of the drawing area and the materials for outer and inner walls.

- **Rooms (R):** drag a box from corner to corner, or click two corners. While drawing, the size and area are shown. You can also point and type the size, e.g. `4,5 x 3,2`, then press Enter. Rooms that touch share one wall, and walls facing outside become outer walls automatically; walls whose material you set by hand are left alone. Points snap to a 10 cm grid (5 to 50 cm under *Visning*) and to the corners of other walls.
- **Change a room:** click inside it to change its name (with suggestions) and its width and depth. The room next to it follows along. *Slet rum* or Delete removes the room and the walls only it used.
- **Walls (V):** type a length and press Enter while drawing to place a wall of exactly that length in the direction you are pointing.
- **Doors (O):** choose door, double door, sliding door or doorway, point at a wall and click. Doors in outer walls count as closed (3 dB), doors inside the house as open (0 dB); doorways never weaken the signal. Click a door to flip it, mirror the hinge, switch open/closed, change type or width, drag it along the wall, or delete it (the wall closes again). Distances to the wall ends are shown.
- **Windows (W) and stairs (S):** point at a wall and click. Windows can be energy glass or ordinary glass in widths from 0.6 to 3 m.
- **Moving walls:** in *Edit wall (E)* one click selects the whole wall from corner to corner, including doors and windows; hold Shift to add or remove pieces. Drag to move them in one direction at a time (Alt for free); attached walls stretch along and rooms follow when their whole edge moves.
- **Furniture (I):** a library of about 35 items drawn in a warm, lifelike style: beds, sofas, TV bench, wall-mounted TV, dining tables, kitchen, fridge, oven, bathroom, washing machine, desk, car and more. Click an item, then click the drawing; R rotates, Shift places several. Drag to move (it snaps against walls), and use the small toolbar to rotate, duplicate or delete. Items that weaken Wi-Fi (fridge 10 dB, car 8 dB, oven, metal shelving, aquarium, wall-mounted TV ...) count in the heatmap and in *Place automatically*; the dB value can be changed per item. Furniture also works on imported floor plans and is shown as real 3D models in the 3D view.
- **Classic or colours:** show the drawing as a black and white architect's drawing or with materials, wood floors and coloured furniture; switch at any time under *View*. Walls can be left as *Not chosen yet* and given a material later, for example for an extension that is still being planned.
- **Floors:** rooms get wood, tiles (bathroom, utility room), concrete (garage, shed) or stone (terrace) from their name; change it per room. Turn furniture and floors on or off under *Visning*.
- **Start forfra** (start over) clears the drawing on the floor; Ctrl+Z undoes it.
- **Dimensions** are drawn along the house, both in total and per room. Turn the grid and dimensions on or off under *Visning*, and add 5 m of space with *+5 m plads*.
- The outline of the rooms becomes the boundary, so the heatmap stays inside the house.
- **Tegning** downloads a clean drawing with rooms, areas and dimensions as a PNG.

Everything else (heatmap, *Place automatically*, 3D, report) works as on an imported floor plan.

## The floor plan workspace

- **One mode switch** at the top: *Opmål* (measure), *Planlæg* (plan) and *Rumoversigt* (room overview).
- **The drawing fills the workspace.** Everything else floats on top of it, as in Ekahau: key figures and *Heatmap* download at the top, the options for the current tool in a panel on the right (close it with × to get more room), and the colour scale, layers, requirement and the *Visning* (view) menu at the bottom. *Visning* holds calibration, colour options, live signal, names, walls, boundary and *Skift plantegning* (change floor plan).
- **Full screen** (*Fuldskærm*, or press F): hides the menu and puts the browser in real full screen, so the taskbar and window bars disappear too. Esc goes back.
- **Tools float on the drawing** with their names shown (on screens narrower than 1500 px they start as icons only). Press « at the bottom of the bar for icons only; hover an icon to see its name and shortcut. If you start drawing walls or naming rooms by hand, a tip points to the automatic version.
- **Shortcuts:** V draw wall, O door or doorway, W window, R room and S stairs (on a drawing made in the app), E edit wall, D delete wall, A access points, M measure point (in *Planlæg*: measure distance), L measure distance, K set scale, B boundary, N note, T name room, R walk route, X delete measurement point, H pan, F full screen, Esc cancel, + and - zoom, 0 fit to screen, Ctrl+Z undo.
- **Zoom and pan:** the mouse wheel zooms where the pointer is. Pan by holding the space bar and dragging, with the middle mouse button, or with the hand tool. Trackpad: pinch to zoom, two fingers to pan. Tablet: pinch with two fingers.
- **Access points:** names are hidden on the drawing and appear when you point at or select a point; tick *Vis navne på Wi-Fi-punkter* (show names) under *Visning* to show them all the time. The report always shows names. Hover for quick buttons, right-click for a menu (model, type, band, mounting, direction, duplicate, remove, delete). Press and drag to move. Drag the small arrow on directional models to rotate them.
- **Walls:** select a wall to drag its ends or move it; connected walls follow at the corners. Right-click a wall to change material or delete it.
- **Heatmap style:** colours lie softly over the drawing, thin white lines mark every 5 dBm, areas below about -86 dBm are grey, and the line at the chosen requirement is drawn brighter.
- **Live signal** (*Levende signal* under *Visning*): the coverage grows out when the map opens, glides smoothly when you place, move or change access points, and drifts gently (a visual effect of a few dB; figures and report use the calculated values). It pauses while you drag or draw. Turn it off on slow computers.
- **3D view:** the *3D* button in the zoom bar shows the house as a model: only the area inside the boundary, solid walls with the top coloured by material (glass see-through), the heatmap as floor and access points as glowing markers on the floor with their names above. The bar at the bottom switches between angled, top and front view, no / low (1.3 m) / full (2.5 m) walls, and heatmap and names on or off. Drag to rotate, scroll to zoom, *2D* to go back. View only, one floor at a time.
- **Boundary:** click around the outer wall to close the shape. The heatmap is clipped to it.
- **Measure tools:** *Mål skala* and *Mål afstand* show a live line and length. Hold Shift for a straight line.
- **Notes** on the drawing appear in the report.
- **Autosave:** everything is saved immediately. The status at the bottom of the menu shows *Gemt* (saved) or *Ikke gemt!* (not saved, retrying). F5 brings you back to the same page, floor and mode.
- **Messages and progress:** short notices appear at the bottom of the screen. Long tasks (import, scan, wall detection, report) show a spinner. Confirmations and prompts use the app's own dialogs, never the browser's pop-ups.
- **Tablet friendly:** on touch screens all buttons and fields are at least 44 px high, and keyboard focus is always visible.

## Planning and prediction

- **Access point models:** Ubiquiti UniFi U6 Lite, U6+, U6 Pro, U6 Long-Range, U6 Enterprise, U6 Mesh, U6 In-Wall, U7 Lite, U7 Pro, U7 Pro Max, U7 Pro XGS, U7 Long-Range, U7 Pro Wall, U7 In-Wall and U7 Mesh. Transmit power and antenna gain come from the datasheets (techspecs.ui.com). **Fortinet FortiAP:** 221E, 222E, 223E, 224E, 321E, 421E, 423E, 431F, 433F, C24JE, the S-series (S221E, S223E, S421E, S422E, S423E) and the U-series (U221EV, U223EV, U24JEV, U321EV, U323EV, U421EV, U422EV, U423EV, U431F, U433F), on 2.4 and 5 GHz. EU limits on radiated power (EIRP) are applied, so the model matters less than placement.
- **Antenna patterns:** FortiAP models use azimuth and elevation cuts from a JSON pattern library; antenna gain is the peak of the pattern, and transmit power is set to 23 dBm (5 GHz) and 21 dBm (2.4 GHz), which the EU limit caps anyway. Wi-Fi 6E/7 FortiAPs (G and K series) are not included yet.
- **UniFi antenna patterns:** each model uses Ubiquiti's measured patterns from the .ant files (help.ui.com, *AP Antenna Radiation Patterns*), azimuth and elevation per band. Ceiling models use azimuth plus elevation (receiver about 1.7 m below), wall models use the elevation cut as the angle from the front, and mesh models use the azimuth pattern. Caveat: the zero direction of the .ant files is assumed to point up on the drawing and turn clockwise.
- **Bands:** 2.4, 5 and 6 GHz. 6 GHz is available for models whose datasheet values have been checked (U6 Enterprise, U7 Pro, U7 Pro Max, U7 Pro XGS, U7 Pro Wall). 6 GHz is modelled with slightly shorter range and slightly more wall loss than 5 GHz, reusing the 5 GHz antenna pattern.
- **Wall materials:** concrete 12 dB, brick 8, aerated concrete 6, wood/light wall 4, plasterboard 3, ordinary glass 3, **energy-efficient glass** 26 and **wooden door** 3. Modern low-emission windows have a metal coating that typically attenuates 20-40 dB and are one of the most common causes of poor coverage in houses; 26 dB is a middle estimate.
- **Drawing walls:** the point snaps to corners of other walls (circle), onto another wall for a T-junction (square) and lines up with corners horizontally or vertically (cross and dashed guide). Nearly straight lines are straightened automatically. Hold **Shift** to lock the line to horizontal, vertical or 45°, and **Alt** to draw completely freely.
- **Doors:** the *Door* tool (O) puts a door into an existing wall with one click: it cuts out the opening (0.6-1.8 m, 0.7 m by default) and inserts either a **closed door** (wood, 3 dB) or an **open doorway** (just a gap). Move the mouse to either side of the wall and towards either end of the opening to choose which way the door opens; placed doors show their swing. Inside doors are usually open, so a doorway is the right choice there; use a closed door for the front door and doors that are normally shut. Ctrl+Z undoes it.
- **Automatic wall detection:** thick lines become outer walls, thin lines inner walls, and gaps in an outer wall with lines across them become windows. Empty gaps are doors. You choose a material for each group and preview the result before applying it. Walls drawn as two lines with hatching in between (architect drawings) are found too, and small images are scaled up on import. Only horizontal and vertical walls are detected; it works best on clean drawings.
- **Layers in *Planlæg*:** *Signal* (strongest signal), *Roaming* (green where at least two access points meet the requirement, so devices can move without dropping) and *Kanaler* (orange/red where another access point on the same channel is heard above -82 dBm). Set the channel on each access point or import it from UniFi. On 2.4 GHz, channels less than 5 apart count as overlapping.
- **Requirements:** video/Teams -67 dBm, browsing -70 dBm, voice/many devices -62 dBm. *Vis kun opfyldt / ikke opfyldt* and *Trin-farver* give Ekahau-style views.
- **Several floors:** Wi-Fi also reaches the floor above and below, only weaker. Access points on neighbouring floors are included in the prediction, reduced by the floor between them. Under *Etagepunkter* (floor points) you line the floors up with 2–4 shared points and choose what each floor is made of: open/mezzanine 4 dB, timber joists 12 dB (typical house), light floor 16 dB, concrete 22 dB or heavy reinforced concrete 30 dB. It can be switched off under *Visning*. Floor tabs read from the bottom up; a new floor is added on top, and a floor called *Kælder* (basement) at the bottom.
- **Place automatically** (*Placér automatisk* in the Wi-Fi points panel): choose a model (UniFi U7 Lite by default), a maximum number of points and a coverage goal. The program tries hundreds of ceiling positions at least 0.6 m from walls and only inside the house walls, using the same model as the heatmap (walls, floors, antenna pattern and calibration), and picks the fewest points that reach the goal. It finds the doors between rooms and prefers the hallway outside the doors to several rooms, places points along the wall towards the bedrooms in large living rooms and kitchens rather than in the middle of the ceiling, puts points in bedrooms and offices only when needed, and never in bathrooms, utility rooms, garages, sheds or on the border between two rooms (garages and sheds also count less towards the goal). Optionally the terrace and garden inside the boundary are covered too, with lower weight, preferring spots near glass doors. Room names matter: *Find rooms automatically* reads the names on the drawing (local text recognition in the browser, Danish language data included, nothing is sent anywhere), and the dialog offers to read or type them if most rooms are unnamed. It fine-tunes each position, drops a point if the others reach the goal without it, and spreads the 5 GHz channels so neighbours do not share a channel. Existing points can be kept. One Ctrl+Z undoes it.
- **Calibration:** if a survey exists on the floor, the prediction is calibrated against the measurements automatically, using the access points as they stood when the survey was made, so moving or adding points does not skew it.

The prediction is a simple model (free-space loss plus wall attenuation), not Ekahau-level simulation. Use it as guidance and measure afterwards.

## Optional: import from UniFi

Under *Wi-Fi-punkter*, *Hent fra UniFi* reads access points, models, channels and client counts from a UniFi controller using UniFi's official API and an API key (UniFi Network > Settings > Integrations). Nothing is changed on the controller. New access points are added as "not placed", and you put them on the drawing.

- Requires UniFi Network 9 or later and a computer on the same network.
- The key is stored in the browser only if you tick the box, and it is never included in project files.
- Transmit power is taken from the datasheet, because the API does not report it.
- The program works fully without this feature. It has been tested against a simulated controller, not a real one.

## Room overview

When a floor has a plan, rooms are shown directly on the drawing, coloured by measurement (good, medium, poor, not measured) with signal and speed, and access points are marked. A list of all rooms is on the right. Click a room to measure it or see details. *+ Rum* and *Placér* let you drag a rectangle where the room is. Floors without a plan are shown as boxes.

*Find rum automatisk* finds rooms from the walls on the drawing and names them "Rum 1, 2 …" until you rename them. Points measured on the drawing count as a measurement in the room they are in.

## Speed test

Servers are tried in order with fallback. Cloudflare measures both download and upload (usually via Copenhagen). If it cannot be reached, the Danish mirrors at Aalborg University (dotsrc.org) and one.com are used, and finally OVH in France. The last three measure download only. Choose the server under settings (*Indstillinger*), where you can also enter the internet subscription so speed is judged correctly.

## Limitations

- Signal, channel, band and link speed are read from the computer running the program. Other devices' signal cannot be measured, only whether they respond.
- Router firmware cannot be read reliably and is not shown.
- **macOS** hides the Wi-Fi name and BSSID from programs without location permission. The program still works but cannot always tell which access point you are connected to. Live readings on Mac take 1-3 seconds per update.
- Manufacturer names are looked up in the IEEE public list, downloaded once and cached.
- The browser's own warning when closing a tab with unsaved changes cannot be replaced by an app dialog.

## Security and data

- The server listens on 127.0.0.1 only and rejects requests with a foreign Host or Origin.
- It runs read-only commands (`netsh`, `system_profiler`, `ping`, `arp`) and brief connection attempts to a few insecure ports (21, 23, 3389, 5900) on devices in your own network. It changes no settings and guesses no passwords.
- **Where data is stored:** the executable stores projects in `%LOCALAPPDATA%\WifiSurvey` (Windows) or `~/Library/Application Support/WifiSurvey` (Mac), so they survive updates. Running from source stores them in `data/` next to the program. The `data/` folder is excluded from git.

## Releasing a new version (for maintainers)

1. Change `VERSION` in `version.py`, for example to `"1.2.0"`.
2. Add a section with the same number at the top of `CHANGELOG.md`, for example `## 1.2.0`, with what is new. That text becomes the release notes.
3. Commit and push to `main`.

GitHub Actions runs the tests, creates the tag `v1.2.0`, builds `WifiSurvey.exe` and `WifiSurvey-mac` and publishes the release. It takes about five minutes. A push that does not change `VERSION` only runs the tests. If a run fails, open it under *Actions* to see the step that stopped; the tests run before the build, so broken code never reaches a release.

Use `1.2.1` for fixes, `1.3.0` for new features and `2.0.0` for big changes.

## Languages (for maintainers)

All interface text is written in Danish in the code. English is applied while the page is shown:

- The translations live in the JSON block `<script type="application/json" id="i18n-en">` near the top of the script in `dashboard.html`, as `"Danish": "English"` pairs.
- Use `{}` for numbers and names that change, e.g. `"{} rum klar": "{} rooms ready"`. Use `{0}`, `{1}` in the English text if the order must change.
- Text that has no translation is simply shown in Danish, so a missing entry never breaks anything. To find missing text, switch to EN and look for Danish words.
- Names the user types (projects, rooms, access points) are not translated, except common room names such as *Stue* and *Køkken*.
- The findings from *Find fejlen* come from `diagnose.py`, where each text is written as `L("dansk", "english")`.
- Default names created by the program (floors, rooms, access points) use the selected language.

## Files

- `wifi_diagnose.py` server and API
- `probes.py` measurements and parsers (Mac, Windows, Linux)
- `diagnose.py` the rules that find the cause
- `projects.py` project storage, export and import
- `unifi.py` optional UniFi import
- `dashboard.html` the user interface
- `version.py` version number: change it and push to `main` to release a new version
- `CHANGELOG.md` what is new in each version; becomes the release notes
- `WifiSurvey.spec`, `.github/` building and releasing the executable (see *Releasing a new version*)
- `tests/test_all.py` unit tests: `python tests/test_all.py`
