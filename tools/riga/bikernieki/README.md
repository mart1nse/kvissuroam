# The Biķernieki circuit in Riga

The forest circuit as a timed lap of the Riga page (`?riga=1&city=riga`; Martin, 24 Dec 2026: "also create the bikernieki racing track. attaching two inboard videos,
go frame by frame to add all the details in blender, as much as you can see, implement everything without asking"). Both recordings show the High Speed Ring, 3,654 m
driven clockwise, so that is the layout. They, the street photographs and the air photo are for looking at and measuring only: no frame of them is in the repository or
the build. Nobody stands beside the track, and nothing carries a real firm's name.

Frame: EPSG:3059 and LAS-2000.5, x = E - 506000, z = 312000 - N, y = H (metres), squares of 640 m from -800. Along the lap `m` is metres from the start line (a station is
2 m) and `q` metres right of the middle between the two borders; a border is the outer side of the white line. `box.json` is the ground that is the track's: inside it the
city's tools leave houses with looks, kerbs, fences, plants and street furniture out. Squares 12_-3, 12_-2, 13_-3, 13_-2, 13_-1.

Data: Latvia's Geospatial Information Agency's laser flight (sheets 4311-33-33 to -55, 2016) and air photos (sheet 4311-33_4: colour and infrared, 0.25 m), open data under
CC0; the first line of the course from OpenStreetMap (ODbL). The scripts run in a Python with numpy, scipy, shapely, pillow, laspy, rasterio and, for the models, `bpy`.

1. `laser.py <folder of .las> heights.npz`: the laser flight as grids (ground, tops, plants, what grows between 1 and 6 m).
2. `lap.py heights.npz` writes the lap `src/race/bikernieki.json` and `src/world/riga/bikernieki-shape.json` (both borders, height and tilt at each station) from
   `course.json`, the borders read off the air photo a point a metre. One place is not the photo's: the left border from m 144 to 200 runs on evenly (31 Dec 2026, Martin, with a line drawn over it:
   "perhaps smooth out this kink"), where the real line steps out by 0.8 m at m 160.
   And nine more since 1 Jan 2027 (Martin, of a review of both lines: "implement all"), places where the photo's line had a step or a wobble and no kerb or road mouth a reason for it: right m 732 to 792, 1712 to 1820,
   2166 to 2222, 3404 to 3440, 3436 to 3530, 3526 to 3622, left m 1554 to 1590, 1596 to 1632, 3540 to 3612; moved by 0.15 to 0.9 m at the most, the lap's other stations and all heights as they were.
   Such a place is mended in `course.json` and at its own stations of `bikernieki.json` and `bikernieki-shape.json` alone: `lap.py` whole would move every station a little. After a change: every step below, and `node tools/race/pace-geometric.mjs bikernieki`.
3. `trees.py heights.npz cir.tif trees.npz`: the forest tree by tree, 12,661 of them, each with the height, crown and kind it has.
4. `plan.py` makes `src/world/riga/bikernieki-plan.json` out of `survey/sec*.json` (below), `things/graffiti.json` and the models' files: runs, things, kerbs, lines, tarmac,
   beds, and the boxes a car meets. It tells what it had to move off the tarmac and which model it does not have. A wall or a thing that is wrong is mended in the
   survey, never in the game (`survey/sec_more.json` and `sec_back.json`: small things and what stands behind the track, made after the first seven; a note `in place of the X` takes the
   older entry away). Stacks of tyres that no belt holds (`FREE`: tyrestack, tyrered, tyreblock, tyrerow, tyreshort) get no box: they are bodies (`src/world/riga/biktyres.js`, `node tools/bik-tyres-test.mjs`). The stands, the pit and the posts stand where `things/*.json` have them, set by the laser flight (`settled`). It also writes `marks.json` for steps 5 and 7 (what the game does not need). The bushes that hang
   over walls and fences, single trees, tall broadleaves among the pines (`leafy`) and the rings where the laser's trees are gone or were lamps and wires (`felled`) are `plants.json`'s.
5. `ground.py heights.npz trees.npz` after every bake of those five squares by the city, and after a change of the plan's beds or houses: across the track one even curve a
   station fitted to the laser's points (a bend keeps the bank it has), the forest's own ground beside it, what a wheel is on, the trees, the plain blocks of the
   houses the track has models for taken away. Then `python3 tools/race/track-woods.py bikernieki` (the forest floor's plants).
6. `paint.py heights.npz rgb.tif`: the ground picture there anew, four tiles a square (a forest from above is a dark carpet under trees that stand there themselves), and
   the colours the tall grass takes. After `ground.py`.
7. `line.py`: the worn line, the grid's launches, the tyre marks and the sealed cracks (`public/data/riga/bikernieki-line.json`). The drives are made up until laps are logged
   (27 Dec 2026: 9 laps in Riga's room, 6 of them a bus's, too few to bake from). Since that day the line is firm, 3 m wide, with pairs of tyre marks into each bend (Martin: "also perhaps add the
   ideal line too?": the one of before was 8 m wide and lost in the damp road's blotches). How dark: `rubber`, `tyre` and `blot` in `src/world/riga/bikernieki.js`, bluer than elsewhere because the
   mist over it is tan: a grey there reads as brown. The dry strip it lies on: `RUN_M` in `src/world/wetground.js`.
   From the last corner (Seiler) over the start straight to the kerb inside the first right-hander it is his own pink line of 29 Dec 2026, a point every 10 m (`DRAWN` in the file: another drawn stretch goes the same way);
   then the left kerb before the hairpin (`HELD`: single places).
   Then `dryline.py` (27 Dec 2026): the middle of that worn line into `src/world/riga/bikdry.json`, where the road has dried under the cars (`src/world/riga/dry.js`).
8. `kerb.py`, `graffiti.py`: the two pictures (a metre of kerb a square; six painted panels of the yard's wall and five pieces, all invented, no letters or names).
   `blender/<file>.py` with the venv's Python: `walls`, `fences`, `pit`, `posts`, `stands`, `graffiti`, `back`, `more` -> `public/data/riga/bake/bik<file>.bin` (`bik.py` is their kit).
   `node tools/riga/bikernieki/lab.mjs` takes pictures of single models.

After any new bake of the five squares by the city, before their photos are packed: `PY=<venv python> sh tools/riga/bikernieki/again.sh /mnt/project-files/riga/bikernieki/data` (a minute: steps 4 to 7 with the woods between them). The squares have one ground picture each until then, four after.

## The survey
`survey/sec0.json` to `sec6.json`, stretches of the lap that begin at m 0, 420, 860, 1330, 1800, 2300 and 2780. Each was read off both recordings frame by frame, against the air photo
and the laser flight:
- `kerbs`: side, m0, m1, w (wide), d (its inner side's distance outside the border), block (metres a colour), style (redwhite, white, worn, bare, yellow), rise, flat;
- `runs`: a model laid bay by bay along a line of [m, q]; `things`: a model at [m, q], yaw = degrees clockwise from the driving direction to the way its front looks;
- `areas`: rings of [m, q], gravel | sand | earth | dust (sandy, but hard) | paved | mown | leaves (`straight`: corner to corner over the ground, for a ring no metres along the lap reach round;
  the verge between the line and the first wall is mown lawn by itself, `verge` in `paint.py`); `lines`: white | yellow | hatch | check | stopline | pale and tar (narrow repairs); `tarmac`: m0, m1, q0, q1 and what is laid there;
- `missing`: what was seen and has no model. Each entry's `note` says what it was read from and how sure it is.

The ground under each wall, rail and fence is evened along its line (`footings` in `ground.py`, how far for which kind: `LEVEL`): the laser's ground there has the wall itself, weeds and heaps in it, and a straight wall's top ran in waves. A new kind of run gets its place in that list.
Four walkers' tunnels go under the track (m 178 by the main stand, 1324, 2456 and 3158): their portals are `tunnelmouth` and `tunnelwide` in `blender/back.py`, and `mouths` in `ground.py` keeps the shoulder level right up to them.

## In the game
- `src/world/riga/bikernieki.js` sets it down: `bikWorld` before the squares load (tarmac, beds, solids, the exact edge, kerbs a wheel feels), `createBikernieki` what is drawn, in the
  work queue as the car comes within 500 m. `biktrack.js` the lap's own measure, `bikkerbs.js` kerbs, `biklines.js` the white lines, `biksides.js` runs and things.
- Rules: `src/race/biklimits.js` (all four wheels 0.3 m past the line of `src/race/bikrelax.js`, or past the white line where it has none: +2 s, a metre further +5 s, 1.5 m more on the outside of a bend; a hidden gate every 10 m, 8 m past that on a bend's inside, so sliding a little wide costs the seconds alone), the same in the room (`worker/follow.js`).
  Searched on 27 Dec 2026: none of 164,000 short cuts inside the limits saves over 8 m, no ride along a wall beats the road, and the room holds a lap to where it saw the car (`node tools/lap-cheat-test.mjs`).
- A run in a squares' pieces: fine bays near the car, a tenth of the triangles past that, which also cast the shadows. The far squares are not in the page as it is built, so the
  heights beside the lap are a small file of its own (`bake/bikernieki-ground.bin`, step 5).
- The rays through the trees are worked out from the map's trees by the light's own code: nothing of it here.

## The rallycross track
Martin, 27 Dec 2026: "build also the bikernieki rx track. joker not needed. go frame by frame in the videos and build everythign with high detail in blender. also shift the race part of
bikernieki to this smaller track". 1,313 m since 2 Jan 2027 (its first bend goes round the loop, "The shared corner" below; 1,282 before), anticlockwise, inside the circuit and over its start line the other way; everything of it is in `rx/` and in `bikrx*` files.
- **What it is of.** Tarmac, and 551 m of a pale bed (`PALE` in `rx/survey.py`: m 500 to 950 and 996 to 1096). He first took it for dusty concrete, then: "the lighter part is then still some
  kind of gravel. something very flat and firm it seems". That is what it is: the builder's own pages (Binders, the project and its news of 8 June 2016) and the patent of 2019 say crushed
  stone and mineral material mixed with cement, laid by asphalt pavers as smooth as they can, rough on purpose to take grip and raise dust, bonded to the tarmac beside it by a straight seam; the
  track's own figures are 60 % tarmac and 40 % "gravel, dirt". Three small jumps lie in it.
- **In the game** it is gravel laid over tarmac (`bedAt` in `src/race/bikrxgrip.js`, `world.gravelAt`): six tenths of the way from tarmac to loose gravel for a wheel but for
  its grip, which is 0.88 of tarmac's (`GRIP` there, `world.gravelHold`; Martin, 29 Dec 2026: "lets try 88?"; 0.83 before), dust behind every
  car (`world.dustAt`, `bedDust` in `src/smoke.js`), and a look of its own in the ground's program (`gHard` in `src/world/terrain.js`, wherever a gravel's tone is over 0.9 inside the circuit's box). The
  circuit's own road has none of it: its laps are what they were.
- **Order** after a new bake of 13_-2 or 13_-1, after `again.sh`: `rx/course.py`, `rx/ground.py`, `rx/paint.py` (with the tiles' KTX2), `blender/rxwalls.py` and `rxthings.py`, `rx/plan.py`, `rx/line.py`, `rx/marks.py`.
  `rx/rxframe.py` `BASE` is the commit whose squares and tiles the patches start from: they are safe to run twice, and `BASE` moves on when another thread has changed those files.
- **Tyre marks on the bed** (29 Dec 2026; he: "revamp the tire marks, check the videos how they looked ... a combination of fain black rubber tire marks + then some tracks ... perhaps main place where
  the pieces of blacks lines, were the landing of the jump?", as the recordings have it): short black slabs in pairs behind the jump, a fan of thin streaks under the brakes, broken arcs and torn up grit round the bends,
  rubber across each of the four seams, the same lines on the tarmac's side as on the bed's, thinning out over some 35 m (30 Dec 2026). Which lies where is `rx/marks.py` (seconds; `LOOK=x.png` a picture of them), what they are painted with `rx/markpaint.py`; `line.py`'s soft ones stay on the tarmac. A car's own marks there
  (`LOOK.FIRM`, `firmMark` in `src/skidmarks.js`, where the world says `firmBed`) are the same kind by the same program, a slab under each tyre as it lands (its colour from dust brown to black by how hard it slides and how much worn rubber `marks.py` laid there, `world.rubberAt`): nothing is swept aside on such a bed, so no ruts.
- **Rules**: `src/race/bikrxrules.js` (two wheels 0.3 m past the line of `src/race/bikrxrelax.js` +2 s, 1.3 m +5 s, hidden gates every 10 m). Track `rx` of Riga's room. Which of the two tracks a car is on where they share the road is
  told by the way it looks (`bikRxWay`).
- **Races** are here and not on the circuit: `src/race/bikrxrace.js` (`BIKRX_LAPS`, one since 30 Dec 2026; the server reads the same file). The circuit keeps its timed laps and its board.
- The recordings and photographs were for looking at only; the names on the cloths (`rx/banners.py`) are made up, and there are no people.

Where that track cuts the circuit's walls, `opened` in `plan.py` ends them 2.8 m from its border (`BACK`), behind its own row of walls, and leaves out a circuit's wall that stands where the rallycross has one. After either plan runs, the other runs too: `plan.py`, then `rx/plan.py`.

### What gives there

Martin, 29 Dec 2026: "make the inside tyres soft so they compress a little when cutting the corner", "make this outside wall soft, a bit like the ahvenisto
soft walls but perhaps not that much", "softness pls also to this wall". The banks of lorry tyres (`rxbank`), the walls under a printed cloth (`rxpink` ...)
and the belted one (`belttyres`, on this track alone; the circuit's stands firm).

- How far, how much of it stays, how it holds a car that leans on it: `KIND` in `src/world/riga/bikbays.js`. A bank gives 28 cm and comes back, a wall 42 cm
  (Ahvenisto's 90) and keeps half of it until the garage. The same rooms are `GIVE` in `rx/plan.py`, whose boxes stand firm behind each bay: change
  both, run `rx/plan.py`, then `node tools/bik-gives-test.mjs` (seconds, no page). It also drives round each bend leaning on the wall: with less `rub` that
  is quicker than the road.
- `src/world/riga/bikgive.js` draws them: a bay that is pushed gets a shape of its own whose corners move, the rest are copies. So a long face of such a model
  is made in pieces (`cut` in `blender/walls.py`, `printed` in `blender/rxwalls.py`), or it stays straight and comes out through the cloth.
- The bank, its grass and the wrapped bundle are `blender/rxbank.py`; every run has its end closed by a piece of its own (`<kind>end`).
- What they look like up close (the same evening; Martin: "a bit omre realism if at all possible ... the tires, the grass ontop of it, make it look real and the transition
  over to the field") is one picture, modelled blade by blade and rendered: `blender/rxturf.py` (tread, side wall, turf, its ragged edge, fringes, tufts; 3 minutes, a row alone by
  its name), then `tools/bake/leaf-small.py` for the phone's, then `blender/rxwalls.py` and `rxthings.py`, whose shapes read its `ROWS`. Tyres, earth and grass wear one paint
  (`src/world/riga/bikturf.js`), so a bay is one drawing; its greens are lighter in the picture than they should look, the evening takes them down.
- Only a bay's front dents. What lies behind (`rxbankback`, one piece a run) is laid on the real ground by `outOf` in `bikgive.js` and ends in the turf's torn edge over the
  field. A bank's end is its own round piece (`rxbankend`), as high as the bank where they meet.

### What stands beside both tracks, up close, and what falls

Martin, 30 Dec 2026: "the track side elements ... redo them with high immersion and quality in blender. aim for the same realism as was with th erx inner corner tires and
grass. also make the poles and flags and tents and other stuff be possibel to knock over".

- Pictures first, shapes after: `blender/gear.py` (tent cloth, flags, worn paint, zinc, boards, a cabinet's door, lamps: one sheet for all, 4 minutes, then
  `tools/bake/leaf-small.py`) and `blender/rxcloth.py` (the printed cloths, hung and creased), both rendered by `studio.py`. Nearly all of the sheet is pale: a corner's
  colour paints it, so a new colour needs no picture.
- `blender/dress.py` lays that sheet on a model: every plain painted, wooden, zinc or concrete face finds its row by its paint's name and its size, so a new thing in
  `bik.py` or `rxthings.py` needs nothing more than the usual paints. All of it wears the turf's kind of paint (`askGear` in `src/world/riga/bikturf.js`), one program.
- What falls is its weight by name in `src/world/riga/bikloose.js`. One with boxes of its own in the plan (a tent's legs, a cage, a booth, a year board) has them in
  `FEET` there, and they go with it. `feelOf` in `biksides.js` says which box it lies on: its own, not the one along the map's axes, or a tent that stands askew comes to
  rest on end and a board on its edge.
- Firm on purpose: gantry, tower, masts, stands, the big screen, the lift, huts of concrete, containers, whatever hangs on a fence, and the wrapped blocks.
- After a bake: `bikernieki-test` (`only=walls`, `rx`, `laps`), then `node --import ./tools/draw-nothing.mjs tools/loose/drive-test.mjs city=riga at=x,z`.

## Checks
`node tools/bikernieki-test.mjs` (dev server; `only=road`, `only=walls from= to=`, `only=laps`, `only=rx`, side by side), `node tools/bikernieki-shots.mjs <dir> [views]`,
`node tools/freeze-profile.cjs route=lap "q=riga=1&city=riga"` (and `touch`), `node tools/phone-lap-memory.cjs track=bikernieki`,
`node tools/drawn-lap.cjs "q=riga=1&city=riga"`, `node tools/start-way-test.mjs city=riga`.
The rallycross: `node tools/tapa-cuts-test.mjs track=bikrx` (no page), `node tools/bikernieki-shots.mjs <dir> rx [views]`, `freeze-profile` and `phone-lap-memory` with `route=bikrx`, `track=bikrx`,
and a race of two players, `node --import ./tools/draw-nothing.mjs tools/riga-city-test.mjs only=race` (after `npm run build`, 6 minutes).

## Its own look

The sliders' values that Martin sent for the circuit on 29 Dec 2026 are `LINE` in `src/world/riga/biklook.js`; `src/placelook.js` lays them over the city's as
the view comes within 600 m of the circuit's middle line, whole from 300 m (`?placelook=0` without, `?tune=1` shows the ones in force). A phone keeps its own
car mirror (`PHONE_KEEPS`). `node tools/bik-look-test.mjs` (dev server) after a change.

## Where a car is put (30 Dec 2026)

2 Jan 2027: the circuit's own is 702 m before its line (`spawn` 1476), with the gate 15 m ahead of it (`src/world/riga/bikgate.js`; `?bikgate=0`; Martin: "fit also 3 portals", "left be speedway and right be
Rx", "keep the speed you are driving through the portal", "Old town van start from standstill", "new riga spawn point. move the portal here too"; for a day both stood 192 m further on, before the last corner).
Its left side comes out on the speedway's straight (point 212), its right on the rallycross's (point 1020), both before the last bends (`GATE_OUT`), H there going to each track's own start as ever. The car
drives on there from its first frame with its speed, gear and revs (`gateGo`, `hopHolds` in `src/main.js`: no cover, unless that map square is not in yet). The portal on the grass at the right leads to
Rātslaukums, from standstill. Its car stands where his own did in a picture, `BIK_START` in bikgate.js (the lap's `spawn` is only where the
spare spots and the start lane begin). How bright it all is: `DIM`. It is all light: no wall, no height, and not there on a timed lap nor for 12 s after one.
`node --import ./tools/draw-nothing.mjs tools/bik-gate-test.mjs only=sides|lap|city` (dev server). Before that:

Martin: "move speedway spawn back 50m, RX spawn back 100m. bikerniki circuit back 250m". Buttons, H, the garage's cards and the page's start: the circuit 294 m before its line (702 now),
the rallycross 154 m, ahead of its last hairpin (`SPAWN` in `rx/course.py`; it faces along the course, `spawnAhead` in `src/race/bikrxrules.js`), the speedway 97 m, in its south bend (`SPAWN_M` in
`../speedway/course.py`). The road is some 9 m wide at the circuit's, so its spare spots go back along the lap only, none beside it (`startSlots` in `src/main.js`).

## Rubber beside the line

`src/world/riga/bikmarbles.js` lays loose rubber outside the driven line of the circuit and of the rallycross's tarmac, by the code of the Estonian laps (`src/world/ee/lapbits.js`: how much is `MUCH`, how
black `SOOT`). For the eye alone; `?lapbits=0` without. It reads the lines' own files, so nothing runs after a new line.

## The houses on the left after the spawn (2 Jan 2027)

Martin, with eight pictures from the air: "model these houses in blender. location on the left after spawn in bikernieki ... the yellow outlien actually seems to be two seac containers side by side not a house". One recipe,
`tools/riga/blender/bikyard.py` (seconds; the place `bikyard`): the white workshops, the storey over them, the round tower, the hall under its curved roof, the small block at the yard's end, two pairs of containers, the yards' lines, beds and 25
parked cars. Everything stands in the houses' own frame (u across, v along the track; origin and turn at the file's head), heights are the laser flight's. The map's houses 706, 750 and 782 give way to it.
- The survey's trees on the roofs and in the yards are left out one by one (`fell`), and the wood floor keeps out of the yards (`BARE` in `tools/race/track-woods.py`).
- Nothing of it stands on the track's side of its wire fence. Invented: what the graffiti on the small block shows. Left off: the names on two containers.
- After a bake: `node tools/loose/plan.mjs riga`, `node tools/coplanar.mjs public/data/riga/bake bikyard`, `CITY=riga node tools/hel/marks-test.mjs only=bikyard`.

## The drift course (1 Jan 2027)

Martin: "review the dirft masters 2026 layout and check would it be possible to add also drift track here ... create it in maximum relaism in blender ... regular circuit track spawn i think works for drift
too, with always the drift scorin starting rom the score line ... the drift track shoudl be open by defaul". The course of the Riga round of July 2026: from the score line before the circuit's last right hander
(lap m 3165) down the tarmac the rallycross comes up, round the loop below the stands and up onto the start straight, against the circuit's way. 476 m, six zones, three changes of side.

Where it comes from: the round's published briefing (the zones, what the judges want of each) and judging rules (line 60, angle 20, style 20), its track map, his three recordings of 2026 and one of 2023, street
photographs. All for looking at only. The names on walls, arch and balloon are invented; no people.

| What | Made by | Read by |
|---|---|---|
| the way, its borders, zones, fork | `drift/course.py` | `src/world/riga/bikernieki-drift.json` |
| what stands beside it, a car's boxes | `drift/plan.py` (after course.py, plan.py, rx/plan.py) | `src/world/riga/bikdrift-plan.json` |
| its shapes | `blender/drift.py` | `public/data/riga/bake/bikdrift.bin` |
| the loop's long concrete wall, what stands on it and lies at its foot | `blender/loopmarks.py` (its pictures; a row's name alone paints that row), then `tools/bake/leaf-small.py`, then `blender/loop.py` (its shapes) | `bake/bikloop.webp`, `-n`, `-s`, `bikwire.webp`, `bikrope.webp`, `bikspray.webp`, `bikloop.bin` |
| the black lines worn in | `drift/rubber.py` | `public/data/riga/drift-rubber.webp`, `src/world/driftrubber.js` |

- Nobody says which track is meant: what stands when is "The shared corner" below. By itself the drift course is open.
- Its borders, kerbs and walls are the shared corner's (below), its square and loop tarmac (`pad` in the course's file, out of `FLOOR` in `corner.py`; laid in `bikernieki.js` under both tracks' own).
- The judge is Ahvenisto's, made general (`src/race/driftrun.js`, `driftlap.js`, `driftzonelights.js`): a course is its figures, `bikdriftrun.js`. Raise `RUN_V` there with any figure or after course.py moves a zone. Two wheels off is 1 m past the edge on both courses (`WHEELS`; 2 Jan 2027).
  Here alone a zone also pays for how near its border the rear wheel runs (`CLOSE`, `J.close`): on Ahvenisto's board all good runs fill every zone alike, and the event's judges ask for just that.
- It starts from the circuit's own start: whoever slides over the score line has a run, whoever drives on has a lap. The DRIFT button and the garage's card open the run's box at once.
- `node --import ./tools/draw-nothing.mjs tools/bikernieki-drift-test.mjs [only=rules|page]` (`page`: dev server, 20 s) after any change to the course, the walls or the rules.

The tyre walls give (2 Jan 2027; he, with a picture of the long black one: "soften the tire stacks"): `dmpack`, `dmnear`, `dmpack1`, `dmrow`, `rxnear`, the blocks at their ends and, with `"soft":1` in the survey, the circuit's three
belted rows by the last corner (`survey/sec6.json`). Each is a ring of points round a firm core, or a line of points with nothing firm in it, 36 to 64 cm of give, two fifths of a dent kept until the garage; `bikpacks.js` has the
figures, `SOFT` in `drift/plan.py` the same for the cores, `bikgive.js` draws them pressed. A cloth hung before one goes with it. Nothing of it costs a run or a lap: a car pressed in as deep as it goes still has a wheel on
the course. `node tools/bik-gives-test.mjs` presses a car into every bay from both sides.

The loop's long concrete wall (2 Jan 2027; he, with five stills and a recording: "there is no fence inside the concrete barrier long clip zone. however on top of the concrete barrier there is a fence. see the yellow
stripes i draw ... the long conrete barrier in the clipping zone has quite a bit of tire marks and rubber laying inthe corner etc."). All by metres along `LOOP` of `corner.py`, from its north end (152.7 m):

- The fence stands on the concrete, never before it, along two stretches: m 30 to 42 (three fields; his rough stripe there was drawn at 23 to 38, two of his stills say where the posts are) and m 70.5 to 126.
  Square zinc posts bolted to the blocks' joints, bent in over the track, chain link, eight ropes of twisted wire and two pipes. Wire is two tiling pictures laid on by how much of a dot they cover, never shapes: it would blink.
- The blocks go from hardly touched (`looppale`) over the first scrapes (`loopworn`) to black (`loopdark`, `loopeast`) as the cars reach them, each a picture Blender lit; `loopheap`, `loopthin` is the rubber heaped at
  their foot, `loopbits1` to `3` the soft cones left standing up there, `loopplate` a number on the net. What stands on a block is a bay over that block's own, so they lean and sink together.
- Its clipping zone is measured off the same stills (`ZONE_OFF`: the white line stands 2.8 m from the concrete where it begins, 2.25 through the middle, 1.9 at its end), its line sprayed anew with a closing line at each end. What is sprayed is strips
  out of one picture (`spray` in `blender/loopmarks.py`; the looks `sprayed` and `zone` in `bikrx.js`): a soft line in a clear band, faint streaks along it on the wall's side, and on its last 12 m the wet paint that tyres dragged off towards
  the wall, a rung a tyre. For whoever drives the rallycross it goes with the black of the drift's tyres (`fades`, `bikswitch.js`). The black round the loop (`drift/rubber.py`) is laid by metres from that wall, so its arcs run as even as the wall does.
- All but the bare blocks is of the set `norx`: on the rallycross its own printed cloth hangs before them (`stays` in `drift/plan.py` keeps the two's joints together).

The glowing edges end where the course leaves the circuit's road and where it comes back to it (2 Jan 2027; he: "drift track halos extend to the main track and go over it to the grass"): a course that is no lap says
`open` to `createRxHalo` and hands over `keep`, how much of each border shows by the metre (`bikdrifthalo.js`). Its right border round the loop's end is one even curve (`RIGHT` in `corner.py`; "right hand side yellow
kink is not needed"). `tools/bik-halo-test.mjs` says whether any of it lies across that road.

The steering there (2 Jan 2027; he: "when coming from the general spawn and if you have driven past the portas by 20m, the quick steering is enabled ... crossing start/finish puts your steering back to normal",
and of timed laps "let it be on from that point until the start line"): `src/race/bikdriftsteer.js`. Simulated on keys (a hold of 5 s and a change of side, the M3, the Carrera GT, the GT3 RS and the 190E): half the
slides held for a quarter with all of Riga's own steering, half as many spins. On a lap's last bends it is a few tenths either way by the car, a second in the Carrera GT: he knows and wants it so.

## The shared corner (2 Jan 2027)

Martin, with a picture marked in yellow and red: "Wouldn't the yellow line make more sense perhaps? Also the red highlighted barrier seems to be on the tarmac ... Do a whole full detailed audit of the track, the
barriers, the kerbs etc etc and re implement ... Make sure there is a logical possibility to do both the Rx and the drift", and: "if no other good option you can always remove some props if the other discipline is
driven and vice versa, like in ahvenisto". The circuit leaves its last bend here for the start straight, the rallycross leaves that straight for the loop and comes back onto it, the drift goes round the same loop the
other way, and the gates to the speedway lie across the road.

- **One list**, `corner.py`: where every kerb, wall, painted line and patch of ground there really is, in map metres. All the tools below read it, none has figures of its own. Both faults he had pointed at came of the
  drone film of 2023 having been laid on the map by its edges, 3 to 7 m off; it lies now by its white paint (49 marks, 0.2 m). Read a wall in a film by its foot: its top leans up to 2 m away from the camera.
- **The rallycross's first bend goes through the loop**, as his three recordings show it, on board and on TV: 30 m more of lap, so every metre of that track past the first bend moved by 30.
- **What stands when** (a `set` of a run or a thing in `drift/plan.py` and the survey; `bikplan.js` joins the three plans, `bikswitch.js` says `need`, how deep it goes down `DEEP`, for the eye and the wheels together):

| Set | Stands | What |
|---|---|---|
| none | always | the loop's concrete wall from (7861.5, -1523.7) to (7880.5, -1520), the kerbs |
| `norx` | for all but the rallycross | the loop's wall on from there to the pit wall and the pit wall's last 10 m, the fence on the loop's wall, the near wall between the loop's two roads with its white cloth and end block, and the west side: the loop's wall back along the access road, the long strapped tyres with their end blocks, the drift crowd's fences, stand, lounge, tents and flags |
| `pit` | on a timed lap of the circuit | its concrete pit wall with the fence, the belted tyres before it |
| `rx` | for a car on the rallycross's way | its own straight tyre wall at the apex of the first S with the strapped block it ends in, a second one behind it, the white barriers on the verge; the loop's wall printed from end to end and on over the lawn in the west, one short block on the point of the grass by the access road |
| `crowd` | else | the drift event's crowd triangle with its printed belts |
| `loop` | on a drift run that has turned into the loop | the loop's wall over the start straight, the cloth row by the stands |

  Whoever drives shows it by 14 m of their way. Whoever is put on the rallycross with the nose its way is on it at once, and the sets stand so in that very frame (the same day; Martin, of "when I am on RX spawn and
  lap": "it seems to still have some parts of the drift layout"): its spawn, R and H, the portal's way out, a race's grid (`faces` in `src/world/riga/bikrxrise.js`, `cut` in `bikswitch.js`). While a car is on
  it the drift's zones show no outlines (`silent` of `createDriftRuns`) and the black of the drift's tyres is off the road, fading over a second (`strong` of `driftRubber`).
  The west side is the rallycross's own since that day too (he, with three more recordings: "review and chekc if it looks right now"): in all three there is lawn west of the loop's road, no crowd, no long tyres, and the printed wall
  goes straight on over that lawn (`RXWALL`, `TONGUE` in `corner.py`). What of a set a car may knock over (the lounge, tents, flags) is met while its set stands and no longer (`given` in `bikswitch.js`, `off` of a
  `world.giveWay` list). Its course, borders and length are as they were.
  Its first corner too, by the pits (the same day; he, with pictures: "frist corner turnign left looks different in vids"): one smooth black wall with big round signs runs before the pit wall's last stretch and straight on past
  its end (`BLACK` in `corner.py`, `rxblack` in `blender/packs.py`), a metre off the white line with the kerb at its foot, and ends beside the kerb's tip (he, with four more pictures: "there is a longish gap between wall Nd inside
  kerb": the wall had turned away five metres early), the tall fence goes on behind it, the kerb widens from a narrow beginning (a kerb's tenth
  figure in `rx/survey.py`), and between it and the loop's wall (`OPEN`) it is open tarmac back to the lane behind the pits, where the photo of 2016 has lawn (a `paved` area in `survey/sec6.json`: no tile painted).
  And the wall at the apex of its first S (the same day; he, with eight pictures: "it is a straight wall with a specifc endign in the apex ... pay special attention to the tire wall shape and location in the apex"):
  the drift's near wall, which bends round the loop, is away in a rallycross and a dead straight one of 40 m stands there (`STRAIGHT` in `corner.py`, off the widest picture, its camera solved by the lower green's corners
  and the straight's white lines, to a metre): smooth black sheets, two rows of tyres half a tyre apart, a row of pale concrete behind (`rxnear` in `blender/packs.py`), and at the apex a block of three rows in tight belt
  with a white sheet bent round its near corner over a red foot, a dark blue hem at its end (`rxnearend`, `_edging`; he: "add this small wraparound white edging too"). Before its face lies old tarmac (a `paved` area in
  `survey/sec6.json`), along its edge one dead straight white line from the kerb at the apex out to the start straight (`PAINT`) with flat red and white blocks behind it (`FLAT`; he: "make this white line and kerb fully straight").
  The right-hand edge light lies along that line (`src/world/riga/bikrxglow.js`, which has the line's two ends too: change both). The rallycross's border is as it was: its limit
  there runs behind the walls (`src/race/bikrxrelax.js`).
  What is half up stops nobody, and nothing comes up within 3.4 m of the car. Nothing solid may stand in the access road's two openings nor in the gates to the speedway (`../between/README.md`).
- **Order** after a change in `corner.py`: `rx/course.py`, `rx/ground.py`, `drift/course.py`, `blender/drift.py` (bakes `blender/packs.py`, the strapped walls, end blocks, cloths and the marquee, too), `blender/loop.py`, then the three plans in
  this order, `plan.py`, `rx/plan.py`, `drift/plan.py`; `drift/rubber.py`, `rx/line.py` and `rx/marks.py` if a course moved. Raise `RUN_V` with a moved zone.
- A cloth's print runs over two bays (`biksides.js`: `pairs` of `baysOf`), so a run with a print is an even number of bays long; `joints` in `drift/plan.py` keeps its seams together round a bend.
- Checks: the four of "Checks", `bikernieki-drift-test`, `tapa-cuts-test track=bikrx` (four parts side by side), `bik-gate-test`, `between-test`, `replay-props-test city=riga`.
