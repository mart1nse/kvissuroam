# Tapa's autocross track, behind `?fin=1`

Martin, 23 Dec 2026: "create a timed lap on the autocross tracks ... recreate the 2023 autokross tapa etapp track, its layout,
the look and feel of the whole track with all the details (similar as in ahvenisto) and modeled in blender ... add all the grass,
gravel, tires, tapes, buildings etc etc. do not add people."

`?city=tallinn&fin=1`, the TAPA button (or the star on the big map, or H while there). `&tapa=0` leaves the town and the track out.
Tapa stands at the end of Tallinn's map (`src/world/attached.js`), so the lap is a second track of Tallinn's room: its times are
kept as track `rx`, as Pärnu's rallycross and Rapla's SUPERMOTO are in theirs.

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
| `paint.py` | the two squares' ground picture (`ortho/21_6_*`, `22_6_*`, JPG and KTX2; `BASISU=` the encoder): the clay, sand and lanes painted by the course over the 2025 air photo |
| `ground.py` | the two squares' heights, surfaces and trees: 6 cm rms from the laser, the track one even curve across at each metre; `check` only prints |
| `green.py` | what grows there (`green/21_6.bin`, `22_6.bin`: the kind PIT) and `tapa-grass.jpg`, the tall grass's colours |
| `python3 tools/race/track-woods.py tapacross` | the wood floor's mask (`src/world/trackwoods.js`) |
| `blender/things.py [things] [paddock]` | `bake/tapacross.bin` (tyres, barriers, boards, flags, heaps, stones), `bake/tapapaddock.bin` and the boxes a car meets, `src/race/tapapaddock.json` (needs `bpy`) |

After a new bake of the two squares: `paint.py`, `ground.py`, `green.py`, `track-woods.py tapacross`, in that order.
`tools/prn/greensquares.py` clears a city's green files that are not in its own list: `21_6` and `22_6` are this track's, leave them.

## In the game
- `src/race/taparules.js`: the course as a rallycross course (`rxRules`), its bends and the cut penalties; the server's check is
  `TAPA_CHECK` in `worker/rxcheck.js`, laps under 42 s are refused.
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
- `node tools/tapa-cross-test.mjs` (dev server, some 4 minutes): the plain page knows nothing of it, the button, H, the ground, the
  tyres, a robot's laps through the clock into the room, the board.
- `node tools/tapa-cross-shots.mjs <dir>`: the views.
- `node tools/freeze-profile.cjs route=tapax "q=city=tallinn&fin=1"` (and `touch`), `node tools/phone-lap-memory.cjs track=tapax
  "q=city=tallinn&fin=1"`, `node tools/drawn-lap.cjs route=tapax "q=city=tallinn&fin=1"`; the perf check drives it as `tapacross`.
- `node tools/start-way-test.mjs city=tapa` (a built page with its server): a bus across the way to the line.

## Not done
- The worn line and the damp: baked from real laps once some are logged.
- /stats counts the lap under Tallinn's rows; a row of its own when the track goes live.
