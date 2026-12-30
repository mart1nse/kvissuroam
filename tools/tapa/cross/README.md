# Tapa's autocross track, on every Tallinn page since 24 Dec 2026

Martin, 23 Dec 2026: "create a timed lap on the autocross tracks ... recreate the 2023 autokross tapa etapp track, its layout,
the look and feel of the whole track with all the details (similar as in ahvenisto) and modeled in blender ... add all the grass,
gravel, tires, tapes, buildings etc etc. do not add people."

`?city=tallinn`, the TAPA button (or the star on the big map, or H while there). `&tapa=0` leaves the town and the track out (`&blender=0` too, with
the whole of Tallinn's new look; a computer that keeps the plain look has neither).
Tapa stands at the end of Tallinn's map (`src/world/attached.js`), so the lap is a second track of Tallinn's room, its times track
`rx` there as Pärnu's rallycross and Rapla's SUPERMOTO are in theirs, once they are kept.

## For practice, for now
Martin, 24 Dec 2026: "lets currently remove autocross from the garage menu as a separate track. keep the timing, but show that it is
practice mode and do not save lap times as of yet." One switch, `TAPA_PRACTICE` in `src/race/tapapractice.js`. While it is true the garage
has no card of it (from Tapa its DRIVE goes back there), the panel says PRACTICE and shows the visit's best alone, LAP TIMES has no
TAPA tab, a lap is neither posted nor kept in the browser, and Tallinn's room answers a posted one and keeps none (`worker/index.js`).
The TAPA button, the map's star and H stay. When it goes false: wipe the `rx` laps Tallinn's room had before it (one, 71.88 s, of 23
December), let the drives' lines go to the room too (`sendRxLine` in `src/net/multiplayer.js` sends Pärnu's and Rapla's alone), or
the worn line has nothing to be baked from, and look at the rows on /stats.

## The frame
Game x = E - 596193, z = 6573785 - N, y = height - 47.25 (EPSG:3301, Tapa moved and not turned). The track lies in the map squares
21_6 and 22_6, which are Tallinn's own numbering: `public/data/tln/{sec,ortho,green}`.

## Which layout
The lap of June 2023 was read off two in-car recordings, bend by bend against the clock, and set on the Land Board's slanted photo
of 8 May 2023: the big outer ring, clockwise, with the diagonal at its west end (three plastic barriers shut the lane further west
that day). 1,415 m from line to line; the club's own page says 1,100 m for the track, which is a shorter way through the infield.
He, 23 Dec: "like the layout! ... not worth shortening though if its a legit lap".

## The tools, in order
All but the last two need the laser flights (`lidar.py`, 200 MB) and the air photos (`ortho.py`), fetched once into `/tmp/laz`.

| tool | what it writes |
| --- | --- |
| `course.py` | `src/race/tapacross.json` (middle, both borders, the start straight, finish, checkpoints) and `tapaline.json` from `course.json`, which is traced by hand |
| `worn.py` (2.5 min, after `course.py`) | the clay's look: `public/data/tln/bake/tapa-clay.webp` (the whole lap unrolled: the damp groove, tyre tracks, clods and heaped edges, lit), `tapa-clay-fine.bin` (the same finer, computers alone), `tapa-clay-near.webp` (cracks and crumbs from near) and `src/world/tln/tapagroove.json` (where the groove runs, metres right of the middle). Drawn by `src/world/tln/tapaclay.js`; `?tapaclay=0` without |
| `paint.py` | the two squares' ground picture (`ortho/21_6_*`, `22_6_*`, JPG and KTX2; `BASISU=` the encoder): the clay, sand and lanes painted by the course over the 2025 air photo |
| `ground.py` | the two squares' heights, surfaces and trees: 6 cm rms from the laser, the track one even curve across at each metre; `check` only prints |
| `green.py` | what grows there (`green/21_6.bin`, `22_6.bin`: the kind PIT) and `tapa-grass.jpg`, the tall grass's colours |
| `python3 tools/race/track-woods.py tapacross` | the wood floor's mask (`src/world/trackwoods.js`) |
| `blender/things.py [things] [paddock]` | `bake/tapacross.bin` (tyres, barriers, boards, flags, heaps, stones), `bake/tapapaddock.bin` and the boxes a car meets, `src/race/tapapaddock.json` (needs `bpy`) |

After a new bake of the two squares: `paint.py`, `ground.py`, `green.py`, `track-woods.py tapacross`, in that order.
`tools/prn/greensquares.py` clears a city's green files that are not in its own list: `21_6` and `22_6` are this track's, leave them.

## In the game
- `src/race/taparules.js`: the course as a rallycross course (`rxRules`) and its bends; the server's check is `TAPA_CHECK` in
  `worker/rxcheck.js`, laps under 42 s are refused.
- `src/race/rxwheels.js`: judged by the wheels, not the car's middle (Martin, 24 Dec 2026: "implement track limits (4 wheels over edge +
  50cm). also add the gates and reverse blocks and the usual shebang"). Limits: all four wheels over 0.5 m past a border, the wheel nearest
  the track counting, +2 s, over 1.5 m +5 s, the worst once in each of the lap's 19 parts (a bend, the straight before and after it).
  Gates nobody sees every 10 m of the lap, from border to border and 3.5 m past a bend's inside: one missed is let go, two running end
  the lap (SHORT CUT). The wrong way is told from 10 m back and ends the lap past 50. The start straight counts as track.
- `strokeTapa` in `src/main.js`: the ring, its way round, the start straight and the line on both maps (no road of the map shows it).
- `src/world/tln/tapacross.js`: what stands there, by metres along the lap and metres off its middle (+ left, the outside).
- `src/world/tln/tapatyres.js`: the 1,055 old tyres, each where the photo has one. A car shoves them; a row with a bank behind it
  gives half a metre, a tractor's tyre stands like a rock. H and the garage put them back.
- The ground's program lays stones and crumbs where the picture is bare clay (`FIN_EARTH` in `src/world/terrain.js`), the wheels
  are on gravel there, and a page puts gravel tyres on as at the other gravel laps.

## Rules
- The videos, his stills and the slanted photos were looked at and nothing else: no frame of them in the repository or the build.
- No people. No real firm's name on a board or a truck.
- The training ground next door: nothing about it is built or described here beyond what the town's own map has.

## Checks
- `node tools/tapa-cuts-test.mjs [longest cut, m]` (no page; half a minute): drives laid by hand through the rules: the middle and both
  borders free, the limits in every part, the wrong way, a lap driven backwards, and every straight way across from each metre of the
  lap to each up to 300 m on: none may save time once its seconds are added. The room's check of a clean and a cut drive.
- `node tools/tapa-cross-test.mjs` (dev server, some 6 minutes; `part=course|ways|laps` side by side): the plain page knows nothing of
  it, the button, H, the ground, the tyres, the garage, the rules on the page, the ways out, a robot's laps timed and kept nowhere.
- `node tools/tapa-cross-shots.mjs <dir>`: the views.
- `node tools/freeze-profile.cjs route=tapax "q=city=tallinn"` (and `touch`), `node tools/phone-lap-memory.cjs track=tapax
  "q=city=tallinn"`, `node tools/drawn-lap.cjs route=tapax "q=city=tallinn"`; the perf check drives it as `tapacross`.
- `node tools/start-way-test.mjs city=tapa` (a built page with its server): a bus across the way to the line.

## Not done
- The worn line and the damp: baked from real laps once some are logged.
- /stats counts the lap under Tallinn's rows; a row of its own when the track goes live.

## Loose clods

`src/world/tln/tapaclods.js` lays clods and crumbs of dry clay in a ridge outside the worn groove, most in the bends (`HEAP`, `LOOSE`; a phone two fifths). A wheel throws them; no lap knows of them. It reads the
groove from the baked clay itself, so nothing runs after a new bake. `?tapaclods=0` without.
