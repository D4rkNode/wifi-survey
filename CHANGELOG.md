# Changelog

New versions are released automatically: change `VERSION` in `version.py`, add a section here with the same number, and push to `main`. The text under the version number becomes the release notes.

## 1.30.0

- **Explain signal.** In the Plan view, pick the new *Explain* tool (key F) and click anywhere on the map. A panel shows the signal there, which access point it comes from, and what weakens it on the way: walls by type, doors (open doors cost nothing), furniture and floors, with the dB each one takes. If the spot is below the requirement, you get the quickest fix: move that access point to a better place. The suggestion looks at the whole floor, not only at the spot you clicked, and it never puts the access point in a bedroom, bathroom or shed. Hallways and common areas in front of several bedrooms are preferred. The map previews the new place with a blue arrow and dot before you press *Move AP here*, and Ctrl+Z undoes it. Only that one access point moves. The advice is a prediction from the drawing, so measure after moving.

## 1.29.0

- **Fine-tune walls from your measurements.** In the Plan view, open *Visning* and press *Fine-tune walls* (shown when the selected survey has at least 12 points). The app compares your measurements with the model and finds how much each wall type really attenuates, for example brick 12 dB instead of 8 dB. You see the old and the new values and the expected error before you accept, and the error is measured on points that were not used for the calculation, so it is not flattered. Only wall types that the measurements actually cross are changed, and the values stay close to the defaults when data is thin. One click uses the values, *Back to defaults* resets them, and Ctrl+Z undoes it. The heatmap, the automatic placement and the wall menus all use the adjusted values.

## 1.28.1

- Outdoor areas snap to the edge of the plot and to the edges of other outdoor areas (as well as to the walls), so lawn, terrace and driveway fit together without white gaps.
- 3D evening and night: ceiling and floor lamps no longer cast streaky shadows from their own light.
- New README screenshots: outdoor areas, evening and night in 3D, and the new access point icons.

## 1.28.0

- Switching between light and dark theme is now a smooth circle that spreads out from the button you pressed, instead of a hard switch. Respects "reduce motion".
- New theme option: Match system. Choose Light, Dark or Match system under Settings, Appearance. With Match system the app follows your Windows or Mac setting and changes along with it. Match system is the default if you have never picked a theme.

## 1.27.3

- 3D evening and night: lamp light now stays inside its room and no longer shines through walls. Lamps cast real shadows.
- Light spills out through the windows of rooms with a lamp on: a soft patch on the ground outside, and things right outside the window are lit.
- Only windows in rooms with a lamp on glow at night.

## 1.27.2

- New rooms keep the floor you last picked. Choose Auto to go back to automatic floors from the room name.
- 3D evening and night: light now only comes from lamps you have placed. Rooms without lamps stay dark, and a lamp in a room is its only light.
- New furniture item: Wall light (outdoor). It snaps to the wall and lights the facade in the 3D evening and night views. Facade lights are no longer added automatically.
- The 3D view always opens in daylight.
- The 3D toolbar text is sharp again.

## 1.27.1

- The mouse wheel now scrolls the furniture library (and other panel lists) when the pointer is over a card.
- The library keeps its scroll position after you pick or place an item instead of jumping to the top.

## 1.27.0

- Furniture size can be changed: type the width and depth straight into the bar above the selected piece.
- More beds: 120, 140, king size 180 and super king 200 cm, plus a bunk bed and a cot.
- New bathroom items: walk-in shower with glass panel, double basin, towel rail and a washer-dryer stack.
- New group *Garden and terrace*: garden table with chairs, lounge set, sun lounger, barbecue, trampoline, pot with plant, fence, hedge, deciduous tree, conifer, shrub and box topiary as a cone or a ball.
- New tool *Outdoor area*: drag a box outside the house for a lawn, terrace or driveway and choose lawn, striped lawn, wild meadow, soil and beds, stone, decking, gravel, concrete or tiles. Grass areas get thousands of real grass blades in 3D. Outdoor areas are not rooms and have no walls, and they show in 3D.
- Wi-Fi coverage is also shown on outdoor areas (lawn, terrace and so on), with the surface toned down underneath so the colours are as clear as indoors. Each area shows how much of it has at least -72 dBm, and the house figures are unchanged. In 3D the grass blades take the colour of the signal.
- Wi-Fi points in 3D are real access points under the ceiling (or on the wall) with a light ring in the role's colour, a thin line down to the floor and a soft mark on the floor, so you see both where they hang and where they are in the room.
- The 3D bar is tidier and fits on one line: light settings and view settings sit in two small menus, and the bar adapts to narrow windows.
- In 3D the *Lamps* switch hides the ceiling spots and facade lamps while the light stays on.
- Eight new floors: light oak, grey laminate, dark wood, herringbone, dark tiles, carpet, decking and grass. Each room now shows small floor samples to pick from.
- New flush ceiling light, which lights up the whole room like the pendant lamp.
- The 3D view has wall lights on the facade in the evening and at night, a choice between warm and cool light, stairs in 3D, and black wall tops in the classic drawing style.

## 1.26.0

- The 3D view has three light settings: *Day*, *Evening* and *Night*. In the evening and at night the house gets ceiling spots in every room, soft pools of light on the floor, glowing windows and lamps that switch on.
- You can place your own ceiling spotlights. A room with its own spotlights or a pendant lamp uses those instead of the automatic spots, and a pendant lamp lights up the whole room.
- New furniture under *Lights and decor*: spotlight, floor lamp, table lamp, pendant lamp, round side table, round rug, mirror, radiator and a large plant, drawn in 2D and built in 3D.

## 1.25.5

- Wi-Fi points, names and lines grow less when you zoom in (at most 1.6 times), so an access point no longer looks oversized next to the furniture.

## 1.25.4

- Wi-Fi points on the floor plan look like a ceiling access point seen from above: a white disc with a soft shadow and a light ring around the centre button in the role's colour (main point blue, wired green, mesh orange). The selected point is lifted slightly with a softer shadow and a tight blue halo instead of a dashed ring, and a point being moved looks the same instead of a dark circle.
- When you zoom in, icons, names and lines on the map now grow with the drawing (a bit slower than the drawing, up to 2.4 times), so they no longer look tiny next to the rooms. Wi-Fi points and room names are drawn in their own layer at screen resolution, so they stay sharp at any zoom.

## 1.25.3

- *Start over* on the floor plan now also removes the Wi-Fi points placed on that floor. Measurements stay, and everything comes back with undo.

## 1.25.2

- Furniture in the classic drawing style is now drawn as crisp black lines that stay sharp at any zoom level, instead of faint grey edges.
- *Start over* is now a button in the top bar of the floor plan, so you can clear the drawing on the floor without opening the room tool. Furniture is cleared too, and it can still be undone.
- Blue info messages are easier to read in the dark theme.
- In the room overview, the room name now sits in the middle of the room and moves aside when a door or a staircase is in the way.

## 1.25.1

- The *Draw the house yourself* dialog is wider, so the template texts fit on fewer lines and the style previews are bigger, and it no longer gets a horizontal scroll bar.

## 1.25.0

- **Classic drawing style:** a drawing you make yourself can now be shown as a black and white architect's drawing: black walls, thin windows, doors as arcs, dimensions in black and furniture as line drawings. Pick *Colours* or *Classic* with live previews when you start a drawing, and switch at any time under *View* (undo works). The Wi-Fi calculation is the same in both styles, and the heatmap can still be shown on top.
- **Walls without a material yet:** choose *Not chosen yet* for outer or inner walls, for example for an extension still on the drawing board. Such walls are drawn hollow with a dashed centre line, are counted as an ordinary 8 dB wall, and the panel says how many walls still need a material.
- **Drawing export** follows the chosen style, and room names get a white edge and shrink to fit small rooms, so they can be read on top of furniture.

## 1.24.2

- **Drag furniture from the library:** drag an item from the list straight onto the drawing. Clicking an item and then clicking the drawing still works.
- **Rugs keep their colours** on top of the heatmap like the other furniture, in 2D and 3D.
- **Dark theme:** the furniture library no longer has a white background.
- **Narrow menu:** the search button only shows its icon when the side menu is collapsed.

## 1.24.1

- **Furniture keeps its colours:** furniture is now drawn on top of the heatmap instead of under it (rugs stay under it).
- **Turns to the wall by itself:** beds, sofas, TVs, cabinets, kitchen and appliances turn their back to the nearest wall when placed or dragged close to it, and sit flush against it. Also works on imported floor plans with slightly crooked walls. An item you have rotated yourself keeps its direction.
- **Rotation handle:** a selected item has a round arrow above it; drag it to rotate (snaps every 15° and exactly to 90°, hold Shift for free rotation). The angle is shown while rotating.
- **Right-click a piece of furniture** for rotate, turn towards the wall, duplicate and delete, instead of the room menu.
- **Clearer cursor:** a hand over furniture, a grabbing hand while moving and a rotate arrow on the handle, instead of a cross.
- The furniture toolbar is placed on the other side of the item than the rotation handle, so the handle is never hidden, and it is hidden in 3D.
- On Windows the program opens in Chrome when it is installed, otherwise in Edge (both work the same).

## 1.24.0

- **Furniture:** a new *Furniture* tool (I) with about 35 items in a warm, lifelike style: beds, sofas, armchair, coffee table, rug, TV bench, wall-mounted TV, TV on a stand, bookcase, plants, wood stove, dining tables, kitchen counter and island, fridge, oven, dishwasher, bathroom, washing machine and dryer, desk, car, bicycle and more. Search the library, click an item and click the drawing. R rotates, Shift places several, and items snap against walls when dragged. A small toolbar by the selected item rotates, duplicates or deletes it.
- **Furniture that weakens Wi-Fi counts:** fridge (10 dB), car (8 dB), oven, wood stove, metal shelving, aquarium (6 dB), washing machine, dishwasher (4 dB) and TVs (3 dB) are included in the heatmap and in *Place automatically*. They have a dashed outline, and the value can be changed per item. Ordinary furniture does not change the result.
- **New 3D view:** 3D is now drawn with Three.js, with real light, soft shadows and detailed furniture models (beds with headboard, duvet and pillows, sofas with loose cushions, tables with chairs, kitchen with wall cabinets, car with wheels and lights). Walls stay light with shading and the material colour on top, and the heatmap, Wi-Fi points and names work as before. Everything is included in the program, so it works offline. Computers without WebGL automatically get the previous 3D view. Furniture models are adapted from floorplan-3d (MIT).
- **Floors:** rooms you draw get wood, tiles (bathroom, utility room), concrete (garage, shed) or stone (terrace) from their name. The floor can be changed per room, and furniture and floors can be hidden under *View*.
- While the furniture tool is active, the heatmap is toned down so you can see what you move. Fixed: moving a wall or opening a door now always updates the heatmap.

## 1.23.0

- **Clearer doors:** a door is always drawn with its leaf and a solid swing arc, as on a floor plan; the symbol shows where the door is and which way it opens, not whether it stands open. Choose between door, double door, sliding door and doorway (a hole without a door) in the *Door* panel.
- **Open or closed is worked out for you:** doors in outer walls count as closed (3 dB), doors inside the house as open (0 dB), and doorways never weaken the signal. You can change it on each door. Existing doors count as before.
- **Click a door to change it:** a small toolbar by the door flips it, mirrors the hinge, switches between open and closed, or deletes it (the wall is closed again). The distances to the ends of the wall are shown, the door can be dragged along the wall, and type and width can be changed in the panel. Works on imported floor plans too.


## 1.22.0

- **Draw the house yourself:** a third choice on the overview, and next to the floor plan import. You get a blank drawing with a grid in metres, so no scale step is needed. Start blank or from a template (detached house, L-shaped house, terraced house).
- **Rooms as boxes (R):** drag a room from corner to corner, or point and type the size (`4,5 x 3,2` + Enter). Rooms that touch share one wall, and walls facing outside become outer walls automatically. Click a room to change its name, width and depth; the neighbouring room follows along.
- **Windows (W) and stairs (S):** point at a wall to add a window of 0.6 to 3 m, and drag a box for stairs. The window tool also works on imported floor plans.
- **Exact wall lengths:** while drawing a wall, type the length and press Enter.
- **Drawn like a floor plan:** walls are filled in their material colour with a dark edge, windows as thin double lines, doors with their swing, rooms with name and area, and dimension lines along the house. The outline of the rooms becomes the boundary, so the heatmap stays inside the house.
- **Glass and doors replace the wall:** a window, glass wall or door drawn with *Draw wall* on top of an existing wall now replaces that part of the wall instead of lying on top of it. Windows are drawn as thick as the wall they sit in.
- Right-click or Esc cancels a room you have started. A drawing made in the app starts the *Plan a new setup* track, so the overview continues from there; you can switch on the overview. Everything is saved automatically.
- **Move several walls at once:** in *Edit wall*, hold Shift and click walls to select them together, then drag one of them. On a drawing made in the app, one click selects the whole wall from corner to corner including its doors and windows. Walls move in one direction at a time (Alt for free), snap to the grid, and walls attached to the ends stretch along. Rooms follow when their whole edge is moved.
- **Doors and windows keep clear of corners:** they stay half a wall thickness plus 5 cm away from walls meeting at the ends, so they no longer cut into the corner.
- **Start over:** clears rooms, walls, doors, windows and stairs on the floor (Wi-Fi points and measurements stay). Ctrl+Z undoes it.
- Short pieces between selected walls (e.g. at a T-junction) move along, so no stub is left behind. A move that would leave floor without a room is refused with an explanation. New rooms snap onto existing walls, so no thin gaps appear between rooms.
- Several separate buildings (e.g. house and garage) are all inside the boundary. *Room overview* shows the drawn walls, and the report crops the drawing to the house.
- A room dragged past the edge stops at the edge of the drawing area. Typed sizes make a new room where you point; they only resize the selected room when you point inside it.
- Opening *Wi-Fi points* no longer creates an empty, unplaced main point; the first click on the map makes it.
- **Drawing as an image:** *Tegning* downloads a clean floor plan with dimensions as a PNG.


## 1.21.7

- Concrete walls are now light grey with a dark edge instead of deep red, which looked purple and was easy to mix up with plasterboard. The edge keeps them visible on both light and dark drawings.


## 1.21.6

- **Release notes in Danish:** the "What's new" dialog now shows Danish notes when the program runs in Danish. Versions without Danish notes fall back to English.
- Italic text in the release notes is shown inline as normal italics instead of a blue box.


## 1.21.5

- **Walls are easier to see on dark drawings:** while a wall tool is active, the floor plan is faded slightly so the drawn walls stand out from the drawing's own lines. Concrete is now shown in a deep red instead of near-black, which disappeared on drawings with dark walls.
- *Find walls automatically* now suggests aerated concrete (gasbeton, 6 dB) for inner walls instead of concrete, which matches most Danish houses. It can still be changed before applying.

## 1.21.4

- **Right-click while drawing walls only stops the wall.** It no longer opens the material menu when the mouse is over another wall. To change the material of a finished wall, use *Edit wall* (E) and right-click the wall.

## 1.21.3

- The angle shown while drawing a wall with Shift is now measured from horizontal (0°, 45° or 90°), so both diagonals show 45° instead of 45° and 135°.

## 1.21.2

- The default door width is now 0.7 m, which matches the doors on most house plans. 0.6 m and 0.7 m are added to the width list.

## 1.21.1

- **Doors can be turned:** while pointing at a wall with the Door tool, move the mouse to one side of the wall to choose which way the door opens, and towards one end of the opening to choose the hinge side. The door stays in place while you do this. Placed doors show their door swing on the floor plan.
- The door symbol is a little smaller, and the default width is now 0.8 m.

## 1.21.0

- **Shift draws straight lines:** holding Shift locks a wall to horizontal, vertical or 45°, as in drawing programs. Without Shift nearly straight lines are still straightened. Alt draws completely freely. The locked angle is shown next to the cursor.
- **Clearer snapping between walls:** a wall now snaps onto another wall (T-junction), not only to its corners, and lines up with the corners of other walls horizontally and vertically with a dashed guide. A small marker shows what it snaps to: circle for a corner, square for a wall, cross for a guide. The same snapping is used when dragging the end of a wall.
- **New Door tool (O):** click a wall to cut out an opening and insert a closed door (3 dB) or leave an open doorway. Width 0.8-1.8 m. A preview with a door swing follows the mouse. Without a scale the door gets an approximate width.
- The preview of the wall being drawn no longer disappears when the heatmap redraws.

## 1.20.0

- **Wall and window detection measured against real tracings:** the settings of *Find walls automatically* were tuned against 20 floor plans traced by hand by an experienced user. On that set the overall score rose from 0.59 (1.19.1) to 0.65.
- **Windows in architect drawings:** where an outer wall is drawn as an outer and an inner line, the band between them is checked. Hatched or filled means wall; an empty band with lines along the wall means window.
- Lines on coloured areas (tiles, terraces) are no longer taken for thin walls.

## 1.19.1

- **Doors:** a door arc with its leaf marks an opening. Doors inside the house stay open; a door in an outer wall gets the door material. Door frames and openings are no longer drawn as glass or brick.
- **Thin inner walls** drawn as two thin parallel lines (common on architect drawings) are now found. A single line, such as a dimension line, is not a wall.
- Glass is only placed in outer walls. Glass inside the house was almost always a door frame or a cabinet.

## 1.19.0

- **Better wall and window detection:**
  - Windows that continue along an outer wall (long glass sections, windows next to a door) are found, and the dark piers between panes become wall in the outer wall material.
  - Slanted glass walls and bay windows at about 45° are found.
  - Outer and inner walls are now told apart by where they are (a wall facing the outside is an outer wall), not only by line thickness.
  - Walls drawn with two lines are kept as one wall, so the loss is not counted twice.
  - Dimension lines, sinks, cabinets and other loose bits are no longer turned into walls.
  - Door openings between inner walls are left open instead of becoming windows.
- Finding rooms uses the new walls, so rooms behind windows and glass walls are found more often.

## 1.18.0

- **Room names are read from the drawing:** *Find rooms automatically* now reads the text on the floor plan (Stue, Køkken/alrum, Værelse, Bad, Gang, Garage ...) and fills in the names. Each name found also becomes its own room, so rooms that used to be merged are split correctly. Terrace and covered areas are left unticked. Rooms that already exist can get their names with *Read the names on the drawing* in the *Place automatically* dialog. Everything runs locally in the browser with Danish language data that comes with the program; nothing is sent anywhere. It works best on clean drawings with horizontal text; very small or underlined text may not be read.

## 1.17.0

- **Place automatically thinks like an installer:** it finds the doors between rooms and prefers the hallway outside the doors to several rooms, and in large living rooms and kitchens a spot along the wall towards the bedrooms. Bedrooms and offices only get a point when it cannot be avoided; bathrooms, utility rooms, garages, sheds and carports never do. Garages and sheds count less towards the coverage goal. After placing, each point is moved around locally and a point is removed if the others reach the goal without it.
- **Terrace through the glass:** a new option also covers the terrace and garden inside the boundary (with lower weight than indoors), and prefers spots near glass walls and glass doors.
- **Name the rooms first:** if most rooms are still called "Rum 1", "Rum 2" ..., the dialog says so and has a button to name them. Room names now come with suggestions (Living room, Hallway, Bedroom, Bathroom, Garage ...).
- **Wall detection on architect drawings:** walls drawn as two lines with hatching in between are now found too. Small images are scaled up on import so walls, windows and rooms can be found.

## 1.16.0

- **Search and do anything (Ctrl+K):** one search for rooms, access points, floors, projects, pages and actions such as *Place automatically*, *New survey* and *Make PDF report*. Also under *Search* at the top of the menu.
- **Keyboard shortcuts:** press **?** to see all of them.
- **What's new:** after an update the most important changes are shown once. Click the version number at the bottom of the menu to see all versions.
- **Connection lost:** if the program stops (the console window is closed or the computer sleeps), a message says so and the page reconnects by itself. Nothing is lost.
- **Devices:** select several devices and place them in a room or check their response time in one go. Empty pages show what to do next, and loading shows a skeleton instead of "Loading ...".
- The installation plan and report steps on the overview turn green when the PDF or HTML file has been made.

## 1.15.0

- New messages (toasts): they slide in from the side at the bottom right, above the zoom bar on the floor plan, and push older messages softly up. Each has a coloured icon, a short title with details underneath and a time bar that pauses while the mouse is over it. They can be swiped away.
- Work that takes time (finding walls and rooms, placing automatically, scanning, importing, making the report) shows a spinner that turns into the result in the same message.
- Undo (for example after deleting a floor) is a button in the message.

## 1.14.2

- Delete a floor right from the floor plan: *Delete floor* next to *Rename* (or right-click the floor tab). The dialog says what is deleted, access points on the floor are kept in the list, and the deletion can be undone from the message afterwards.

## 1.14.1

- Neutral wording for everyone who uses the program, not only for customer visits: the report is called a PDF report, and texts no longer assume a customer.
- The planning track clearly ends in a PDF installation plan.

## 1.14.0

- Two ways to use the program: **Plan a new setup** or **Fix the current Wi-Fi**. A new project asks which one, and you can switch on the overview at any time.
- Planning: the setup steps are floor plan, walls and rooms, place access points, check the plan, installation plan and a verification walk once the points are up. The overview shows the planned coverage, the area that meets the requirement and the models.
- Check the plan: coverage per floor, rooms that do not meet the requirement, points on the same channel, little overlap for roaming, and missing scale or walls, with buttons to show it on the map or place points automatically.
- Installation plan: the report shows the room, mounting, model, band and channel and the distance to the nearest walls for each access point, plus a shopping list with cable and PoE.

## 1.13.0

- Wi-Fi Survey is now open source under the MIT License.
- Prepared for code signing of the Windows exe through SignPath: code signing policy (CODE_SIGNING.md), product name and version in the exe's file details, and a signing step in the release build that is used once SignPath is set up.
- Settings: the check for new versions on GitHub can be turned off. The settings now list exactly what the program contacts over the network.

## 1.12.0

- Automatic placement only places access points inside the house walls, even when the boundary includes a terrace or garden. It never puts a point on the border between two rooms, prefers the hallway, and in large living rooms and kitchens places the point along a wall rather than in the middle of the ceiling.
- One button system: one blue main button per screen, white secondary buttons and text buttons, with the same heights, a clear hover, a small press and a visible keyboard focus ring.
- The setup on the overview is shown as one step line with the next step and its button underneath. Each step can be clicked.
- Room names on the floor plan and in the room overview no longer overlap or get cut. Small rooms show only the signal, and the full name appears on hover.
- Calmer device list: no "OK" badge on every line, new devices are marked with a small dot, and the room is chosen with a compact button.
- The Inter font is included in the program (works offline), and figures use fixed-width digits.
- Pages fade in softly, toasts slide in, and the report shows a skeleton while it is being made. Reduced motion is respected.

## 1.11.2

- 3D: inner walls stop at the face of the wall they meet, so they no longer show on the outside of the outer walls. Corners still close neatly.
- 3D: access points are shown as a single marker on the floor (glow, ring and Wi-Fi symbol) with a thin line up to the name, instead of a floating disc plus an icon on the floor.

## 1.11.1

- 3D: dragging to rotate no longer selects text on the page.
- 3D: walls are closed boxes with end faces and overlapping corners, so you can no longer see through them. Windows have a sill with a glass pane and frame on top.
- 3D: the signal legend is easier to read.

## 1.11.0

- New 3D view: the house is shown as a model (cut to the boundary) with solid, shaded walls coloured by material on top, the heatmap as a sharp floor and access points as glowing ceiling units with names that always face you.
- 3D toolbar: angled, top and front view, no / low / full walls, heatmap and names on or off. The choices are remembered.

## 1.10.2

- English: the remaining Danish texts are translated (6 GHz band option, View panel groups, layer chips, survey actions, device names, error messages).

## 1.10.1

- Automatic placement now prefers spots in the hallway in front of two or more rooms, favours covering whole rooms, and no longer places points in bathrooms, utility rooms or very small rooms.

## 1.10.0

- New *Placér automatisk* (place automatically) button in the Wi-Fi points panel. Choose a model (UniFi U7 Lite by default), a maximum number of points and a coverage goal, and the program finds the fewest ceiling positions that cover the floor, based on walls, floors, antenna pattern and calibration. Channels are spread automatically, existing points can be kept, and Ctrl+Z undoes it.
- Calibration now compares the measurements with the access points as they stood when the survey was made, so moving or adding points no longer skews the prediction.

## 1.9.2

- Logo upload handles unsuitable images better: the preview always stays inside its box at the size used in the report, empty white or transparent borders are trimmed automatically, and a short hint appears if the logo is almost square or has a dark, filled background.

## 1.9.1

- Your own logo, accent colour and company details on the report (*Indstillinger* → *Rapportens udseende*). The colour is suggested from the logo and darkened automatically if it is too light to read on paper. Heatmap colours are never changed. Applies to all projects on the computer.
- Report layout: logo on the same line as the title, *Udarbejdet af* on its own line, company name in the page footer, table headings repeat on new pages, and fewer forced page breaks.

## 1.9.0

- New report: instead of a before/after form, *Rapport* now shows a live preview of a report on the Wi-Fi as it is now. It contains a summary with key figures, heatmaps per floor (survey and predicted coverage, optionally roaming and channel interference), room by room, access points, channels and neighbours, findings and recommendations, and method and limitations.
- Choose which sections to include and which survey to use per floor. Before and after is an optional section when a floor has two surveys.
- *Download PDF* gives an A4 report with page numbers and a footer; it can also be saved as an HTML file. Neutral design without branding, in Danish or English.

## 1.8.7

- New option *Vis etagepunkter* (show floor points) under *Visning*, to hide the purple floor points while still using them in the calculation.
- The *Visning* menu now opens upwards and to the left, so it always stays on screen, and long choices are no longer cut off.

## 1.8.6

- Floors are shown from the bottom up (*Grundplan*, *1. sal*, ...). A new floor is placed on top, and a floor named *Kælder* (basement) at the bottom.
- Choose what the floor between two storeys is made of under *Etagepunkter*: open/mezzanine, timber joists, light floor, concrete or heavy concrete. The prediction uses the chosen value for each storey.
- Clearer explanation of floor points and why signal from other floors matters.
- Fixed: access points on the floor above were marked as being below.

## 1.8.5

- The internet speed you pay for is now the first step in the setup guide on the overview, with quick choices (100/20, 300/50, 500/100, 1000/1000 Mbit) and a *Ved ikke* (don't know) option. It can still be changed under Settings.
- Wording: "subscription" is now "internet connection" / "internet speed" throughout, e.g. "Even the best room only reaches 42 % of the internet speed".
- Wider survey menu on the floor plan, so the survey name is not cut off.

## 1.8.4

- New app icon in high resolution for the window, taskbar and `WifiSurvey.exe` (instead of the generic globe).
- No more page scrolling on the floor plan: the drawing fills the window exactly.
- *Opmål*: average, weakest point and share meeting the requirement now sit as small figures in the top bar instead of a separate box below the map. The box is only shown when comparing two surveys.

## 1.8.3

- The app window now opens at full screen size: the program passes the screen's work area to Edge/Chrome and resizes the window on start if the browser opened it smaller.

## 1.8.2

- UI/UX improvements: the power field on an access point is now labelled *Effekt (dBm)* so it lines up with the other fields, the requirement menu at the bottom is wider, and the zoom box has the same height as the bar next to it.

## 1.8.1

- UI/UX improvements: the top and bottom bars on the floor plan now span the full width, the view controls stay on one line, and the layer legends are shorter.

## 1.8.0

- More room for the floor plan: the drawing now fills the whole workspace, and key figures, tool options and view settings float on top of it, as in Ekahau. The tool panel on the right can be closed, and the less used view settings are gathered in a *Visning* menu.
- The program opens in its own window (Edge or Chrome in app mode) without tabs and address bar. Falls back to the normal browser if neither is installed. Use `--browser-tab` for an ordinary tab.
- *Fuldskærm* (or the F key) now uses real full screen, so the taskbar and window bars disappear too. Esc goes back.
- On screens narrower than 1500 px the tool bar starts as icons only.

## 1.7.3

- Smoother, sharper contour lines on the heatmap: they are now drawn as smooth vector lines, so they stay crisp at any zoom level and no longer look grainy while the live signal moves.

## 1.7.2

- Live signal now moves gently all the time: the colour edges and contour lines drift slowly, most at the edge of coverage. It pauses while you drag, draw or measure.
- Wi-Fi point names are hidden on the map by default and appear when you point at or select a point. Turn them on with "Show Wi-Fi point names" under View.

## 1.7.1

- Heatmap in Ekahau style: softer colours on top of the floor plan, thin white lines for every 5 dBm, grey where the signal is too weak, and a brighter line at the chosen requirement.
- Live signal now animates the coverage itself: it grows out when the map opens and glides smoothly when you place, move or change Wi-Fi points. The pulsing waves are gone.

## 1.7.0

- Live signal: soft waves pulse out from each Wi-Fi point on the floor plan, and the heatmap fades smoothly when it changes. Turn it on or off under View.
- 3D view: the 3D button in the zoom bar raises the walls (2.5 m, coloured by material, glass see-through) on top of the heatmap and shows the Wi-Fi points at ceiling height. Drag to rotate, scroll to zoom.

## 1.6.2

### Changed
- UI/UX improvements in *Plan*: the key figures for the predicted coverage (average, share that meets the requirement, area and calibration) now sit as compact figures next to the title, instead of in a box below the map. Less scrolling.
- The *Predicted signal (model)* label is readable in the dark theme.

## 1.6.1

### New
- **Floor alignment points** (tool *Floor alignment*, shortcut J, shown when the project has more than one floor). Set 2–4 numbered points at spots found on every floor, such as corners of the outer wall or a staircase. The floors are then stacked precisely, also when the floor plans have different scale, crop or rotation. Without alignment points, the floors are stacked using the boundary or the outer walls as before.

## 1.6.0

### New
- **Signal through floors.** The predicted coverage now includes access points on the floor above and below, reduced by the floor between them. Choose *Timber joists (typical home)*, *Concrete slab* or *Don't include (basement, concrete or industrial)* under *Signal from other floors* in *Plan*. Access points from other floors are shown as faded, dashed points with the floor name. Floors are stacked using the boundary or the outer walls, in the order of the floor list from the bottom.

### Changed
- The floor plan in *Room overview* now fits the screen height, so there is much less scrolling.

## 1.5.3

### Fixed
- **Dragging an access point** now follows the mouse right away; the heatmap catches up while you drag.
- **Deleting or removing an access point in Survey** now removes it from the map at once.
- **The small toolbar above an access point** stays open long enough to reach it, also when the point has a direction arrow.
- **Right-clicking an access point** opens only the access point menu, not the room menu as well, and the page no longer jumps.

## 1.5.2

### Changed
- UI/UX improvements in the channel recommendation: a clear *now → recommended* comparison, a load bar for every channel, and the how-to folded into *How to change the channel*.
- More space above the channel charts, so the numbers no longer touch the band headings.

## 1.5.1

### Changed
- UI/UX improvements in the bottom of the menu: one Wi-Fi status icon with details on hover when the menu is collapsed, and the language and theme switches as icon buttons.
- The collapse button is hidden in full screen.

## 1.5.0

### New
- **Dark theme.** Switch between light and dark with the sun/moon button at the bottom of the menu. The first time, the app follows the computer's setting.
- **Download heatmap** as a PNG from the floor plan, both in *Plan* (coverage, roaming or channels) and in *Survey*. The image has the project, floor, date, colour scale and key figures, ready for the customer report.

### Changed
- UI/UX improvements.

## 1.4.0

### New
- **Channel recommendation** under *Neighbours' Wi-Fi and channels*. The app rates each channel as free, some use or busy from the neighbours' signal strength, recommends a quieter channel when yours is shared, and shows the quietest channels on 2.4 GHz, 5 GHz and 5 GHz DFS. The quietest channels are marked in green in the chart. When your channel is fine, it says so.

### Changed
- **More of the floor plan without scrolling.** The live signal now sits as a compact field at the end of the toolbar row in *Survey*, instead of its own row.
- The *Survey / Plan / Room overview* switch has the same height as the *Full screen* button.

## 1.3.0

### New
- **Collapsible menu.** The arrow at the edge of the left menu folds it down to icons, so the floor plan gets more room. Hover over an icon to see its name. The choice is remembered.
- **Right-click a room** on the floor plan or in the room overview to rename or delete it. Deleting asks first and can be undone with Ctrl+Z.

### Changed
- Deleting a room no longer deletes the access points placed in it; they stay on the floor plan.

## 1.2.2

### Fixed
- **Scan now finds the neighbours' networks on Windows.** The scan asks Windows for a fresh scan and reads signal strength in dBm directly, instead of Windows' saved list, which is often empty while you are connected. If Windows does not allow the scan, a short notice says to turn on Location.
- **The measurement shows a quiet spinner** next to the step it is working on. The spinner was invisible on white backgrounds.
- The *Scan now* button shows a spinner while it scans.

## 1.2.1

### New
- **Drag beside the drawing to pan**, whatever tool is selected. Inside the drawing the tools work as before; the hand tool, the space bar and the middle mouse button still pan everywhere.

## 1.2.0

### New
- **Fortinet FortiAP models** with antenna patterns for planning: 221E, 222E, 223E, 224E, 321E, 421E, 423E, 431F, 433F, C24JE, the S-series and the U-series, on 2.4 and 5 GHz. Choose them under *Model* on an access point; the model list is grouped by vendor.

## 1.1.7

### Fixed
- UniFi import showed "1 clients". It now says "1 client" (and "1 klient" in Danish).

### Documentation
- The README explains what to do if the executable is blocked by Microsoft Defender or a company policy: download *Source code (zip)* from the release and start `Start-Windows.bat` (Mac: `Start-Mac.command`).
- New screenshots in the README, including the setup guide.

### If the executable will not start
Download **Source code (zip)** under *Assets*, unzip it and double-click `Start-Windows.bat` (Mac: `Start-Mac.command`). It is the same program. Projects made with the executable can be moved with *Export* and *Import* under *All projects*.

## 1.1.6

### New
- **New project goes straight to the floor plan.** You can pick the floor plan already when creating the project, and the setup guide starts right away. A first floor ("Ground floor") is created automatically.
- **Calm notice when the Wi-Fi signal can't be read**, with the reason: Location is turned off, the computer has no Wi-Fi, or it isn't connected to Wi-Fi. For Location, *Show me how* explains the fix and opens the right Windows setting.

## 1.1.5

### New
- **Setup guide** after importing a floor plan: scale, walls, rooms and access points, step by step. Each step can be done automatically, by hand, or skipped, and the guide can be continued later from the bar above the drawing.
- **Tips** when you start drawing walls, naming rooms or placing access points by hand, with a button for the automatic version.
- **Tool names** are shown in the toolbar. Press « Icons only to collapse it.
- The version number is now shown correctly when the app is run from the source code.

## 1.1.3

### Fixed
- Messages that combine a name with text are fully translated in English mode.
- Mounting showed "Attic" instead of "Ceiling". The options are now "On the ceiling" and "On the wall".
- Note placeholder and speed test errors are translated. Decimal numbers use a point in English.

## 1.1.2

### Fixed
- Remaining Danish texts in English mode.

## 1.1.1

### Fixed
- Room name suggestions were saved in Danish when the interface was in English.

## 1.1.0

### New
- English and Danish interface. Switch with EN / DA at the bottom of the menu.
- README in English with screenshots.

## 1.0.0

- First release.
