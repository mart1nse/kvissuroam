# Helsinki Thunder 1997

The street circuit of 1997 as a timed lap of the Helsinki page, set on today's streets and houses (Martin, 23 Dec 2026: "Lets use the 1997 verison.
Research as much as possible. use the same streets and barriers and logos etc and buidl them on the current houses/facades"). His recording of the race
is for looking at only: no frame of it is in the repository or the build, and no people stand beside the track.

Frame: EPSG:3067 and N2000, x = E - 386000, z = 6682000 - N, y = H (metres). The scripts run in a Python with `bpy`, numpy, scipy, shapely and pillow.

1. `course.json`: the course's two edges (`L` and `R`, the driver's left and right, a point a metre) and a rough middle, read off the City of Helsinki's own
   air photos of 1996 and 1998 and the race video, then drawn again corner by corner where a house or a bridge pillar of today stands in the way. The
   chicane by the metro goes between Työpajankatu 6 and 8, some 25 m west of where it was. Every edge is 0.8 m and more from any registered house.
2. `lap.py` writes `src/race/thunder.json` (the lap) and `src/world/hel/thunder-shape.json` (both edges at each station, with their heights as the map squares have them).
   It sets the drawn edges out anew first (`fair`): straights and even arcs within a metre or so of them, 0.6 m in a bend, for lines drawn by hand a corner at a time swung to and fro all
   the way round (Martin, 24 Dec 2026: "review all the barrier placements. in some parts it is somewhat wavy"; an edge's way turned about 104 times a lap, now 72, the bends). In `course.json`:
   `close` where a house leaves no room (the line stays as drawn there) and `inward` where a house of today reaches past the old wall. The lap's neon edge lies on these
   lines too (`fixed` in `src/race/race.js`): slid off the walls as off houses it swung by up to 2 m along a straight one. The stations stay 1,526, for the lists of
   `thunderplan.js` count in them. After it: `ground.py` if an edge moved over a metre, else `heights.py`; `patches.py`, `line.py`, `node tools/race/pace-geometric.mjs thunder`,
   `metro.py` and every `thunder_*.py`, which set things down by the edges and stop where one would stand on the course.
3. `boards.py` paints the boards, cloths and the big screen: `public/data/hel/bake/thunder-ads.jpg`, 1024 px. Then pack it:
   `basisu -ktx2 -mipmap -y_flip -q 255 -comp_level 2 public/data/hel/bake/thunder-ads.jpg -output_file public/data/hel/bake/thunder-ads.ktx2`.
   Where the real circuit had a beer's name the boards are the Anderson's (Martin, 24 Dec 2026: "replace all the warsteiner logos with andersons logos. with
   link to the page"), black on pale cloth as that one's were, no neon (he, 25 Dec: "wihtout the black banckround ... so it will fit in"), and every other one in teal (he, the same
   day: "try a few also with neon green lettering? every other", then "try more teal instead of green"; `inTurn` in `thunderplan.js` says which): `andersons.mjs` (dev server) paints
   them with the game's own mark into `andersons.png`, which `boards.py` lays in; `blender/things.py` only when a face's size or place changes. A short press on one opens
   the taproom's page (`src/world/hel/thunderads.js`, as `ht`). Before the city opens: `ht` into `ADS` and `AD_KEY` of `worker/stats.js` and onto `public/ads.html`, or its taps go uncounted.
4. `blender/things.py` models everything beside the track and writes `public/data/hel/bake/thunder.bin`; with names after it, only those, as `thunder-look`.
   `tools/bakelab.html?city=hel&file=thunder&ads=data/hel/bake/thunder-ads.jpg` shows one by itself.
   `blender/metro.py` does the same for the metro over the course (`public/data/hel/bake/metro.bin`): its tunnel's mouth, the viaduct, Kalasatama station, a train.
5. `ground.py heights.npz` after every bake of the city's squares sx 1-4, sz 12-15 and after every run of the city's `vectors.py`: the course's own ground in them. At each
   station one even curve from edge to edge (the city's 1 m terrain model of 2021 with kerbs and medians out of it), straight under today's bridges and over the
   trench of the tram's works (`under` in `course.json`, in stations), on for 2 m past each edge and eased into the map's ground over 6 more; tarmac in the
   surface grid; the building-site hall that stands on the old road today out (the city's building 881567). It writes each station's height and tilt back into
   `thunder-shape.json`. And in `vectors.json` it mends Itäväylä over stations 1054 to 1073 (`spans`): the ramp, its footway and a stair there are newer than the laser
   flight of 2008 the city's bridge heights come from, so they hung down to the road; the ramp is one deck at the 2021 model's heights. Run twice it changes nothing more.
   At its end it runs `heights.py`: the ground beside the course as one small file (`bake/thunder-ground.bin`, 44 KB), for the build stands the far side's walls up
   before that side's squares are in the page. Run `heights.py` alone after anything else that writes these squares.
   `check` after it only prints. `heights.npz` is `h` (metres, north up), `x0`, `z0`, `step` 1: the WCS layer `avoindata__Korkeusmalli_2021_1m`
   of kartta.hel.fi, read at the game's own metres. Scratch only.
   It also runs `foot.py`: ground beside the course that no height model has. `FEET`, the walk under Itäväylä's bridge, level up to the yellow wall (the 2021 model has a building pit
   there); `CONES`, the bank of field stones under a bridge's end, an even cone where the model read the deck and the pit in turn and stood up in teeth. `ROADS` and `DECKS` (25 Dec 2026, from the audit of the city's bridges): Junatie level onto its
   bridge, no fill through Itäväylä's west end. `SPANS`, the footbridge over the course at station 645 with its own points and heights, 3.1 m and more over the cars: the city's round of
   footbridges had it 1.2 m over the course's left edge, as it knows today's street alone (`mend` on a bridge keeps that tool off it). Run alone it changes nothing the second time; run
   it, then `heights.py` and `thunder-test only=road`, after any round over the city's bridges.
6. `patches.py` writes `src/world/hel/thunder-patches.json`: what the ground beside the course is of (tarmac, gravel, grass, setts, pavers, pale slabs), as rings read off the city's
   5 cm air photo of 2026 along the whole lap, a list a kind there, less the course and its walls. `src/world/hel/thunderground.js` lays them into the game's road picture and
   surface grid as the page starts, so they need no bake and the wheels feel them. Why: the city's register of surfaces says nothing for most ground beside this lap (depots, building sites,
   verges), and what it says nothing of the game takes for tarmac (Martin, 24 Dec 2026: "coming out of the birdge, the side is tarmacy in the game and under the bridge too").
7. `line.py` bakes the worn racing line and the slides' marks from the laps players have driven (`CITY=helsinki node tools/race/lap-lines.mjs fetch` first; `tools/race/lap-line-bake.py
   thunder`: finished laps since the launch within 10 % of their car's best, 130 of them on 29 Dec 2026) and puts the launch marks on the grid on top (`public/data/hel/thunder-line.json`,
   drawn by `src/world/hel/thunderline.js`). The rubber beside the line (`thundermarbles.js`) reads that same file, so it moves with it. Then `python3 tools/hel/thunder/gloss.py`: the picture by which the tarmac mirrors
   less on that line (`public/data/hel/thunder-gloss.png`, the look's `line` and `lgloss`; Martin, 30 Dec 2026).

## In the game
- `src/world/hel/thunderplan.js` is where everything stands, by metres along the lap (a station is 2 m) and metres behind the edge; `src/world/hel/thunder.js` draws it
  and tells the world what is solid. The wall is 2.4 m slabs with openings where today's streets cross the course (`GAPS`): the city's traffic goes through, and
  a hot lap that leaves by one is caught by the track limits (`src/race/thunderlimits.js`, a hidden gate every 10 m). The wall goes back behind a row of tyres, and comes
  in again after a gap, over 16 m (`SLIP`): over 6 it put a kink in a straight wall each time.
- The road is painted as one sheet of tarmac between the walls (`roadOf`): today's lanes, medians and zebras are not drawn there. 1997's own paint is, as copies of nothing: flat strips laid
  over the tarmac (`LANES`, `ZEBRAS`, `ACROSS`, `ARROWS`, `PARKING`, `HATCHED`, `ESCAPE` in thunderplan.js, by station and share of the width, 0 the left wall).
- The tarmac's age and colour (24 Dec 2026; Martin: "in some parts the tarmac is a bit fresher and darker. bring perhaps some variety into the tarmac colors"): `TARMAC` in
  thunderplan.js, a stretch a line (from, to, shares of the width, brightness, warmth, blue), as his street photographs of 2023 to 2026 have it, squares cut out for pipes and
  round repairs (`ROUND`) over them. They go into the road's tone picture (`toneOver`), blue 68 new tarmac and 44 an old one that keeps its tone: the ground's program reads that
  (`src/world/terrain.js`), nothing is laid over the road.
- `src/world/hel/metro.js` lays the metro at the heights of the 2008 laser flight: x 1257 to 1858. Its pillars are moved along the line until each stands 1.5 m
  clear of the course; a car meets nothing else of it. The train goes by the clock, one each way in 96 s, eight places written a frame while the car is within 900 m.
- What a wall takes (`SCRUB` in thunderplan.js, Martin, 26 Dec 2026: "review scenarios of riding the walls fro quicker corner speed. review any other cheating or exploit options"). A search drove
  the M3 and the LFA round all 13 bends some thousand times each, freely and without touching a wall, four more cars round three of them. With walls that only push back, a bend taken along its outside
  wall hardly braking was 1.5 to 2 s quicker than the best way on the road. A wall that only rubs always leaves some of that in a long bend, so `wallScrub` (physics.js) takes a fixed share as well
  for as long as a car touches, less of it under 54 km/h, or a car set against the wall could not pull away, and more the harder it is hit (`WALL_HARD`), or the 190E, slow to brake, was 0.2 s
  quicker into the tyres of the hairpin at 400 m than on its brakes. What was looked at besides: any straight way from one place of the lap to another through
  openings, walls and houses alike (28 m saved at most where the hidden gates still count it, for 2 s and more), the free run-off, and R, which puts a car back three seconds and stands it still.
  The same evening ("reduce the stickyness of the walls in helsinki thunder in the places it will not gain much time. leave the stickyness to to the outer edges of turns") it went down to 0.1 but for the
  outside of each turn, from some 20 m before it to some 35 m past it (`OUTER`, 42 % of the walls), and the search ran again with the walls so: the 190E, the LFA and the GT3 RS round all 13 bends, no way along
  a wall quicker than the best on the road. A touch of 3 degrees at 140 km/h on a straight costs some 2 km/h now, 13 on the outside of a bend.
  Since 30 Dec 2026 the wall no longer holds a car there (Martin: "reduce the potential cheating places stickyness by quite a lot, but try to solve it by spinning the car in these areas ... take like
  10cm of the wall out abruptly"): `SCRUB` 0.2 for 0.7, and every 12 m along those outsides a block stands 10 cm out of the wall (`wallSnags`; what it does to a car `src/cars/snag.js`, how it looks
  `src/world/snagblocks.js`; none where a row of tyres stands). Riding the wall at 120 km/h the first one turns a car half round and more; at 18 km/h or a hand off the wall nobody knows of them. The rows of
  tyres take what a hard hit had (`CRASH_OWE` in `src/cars/tyrewall.js`), or a car used the hairpin's as its brake. Searched again, the M3 and the LFA in all 13 bends, the GT3 RS and the 190E in the hairpin: no way along a
  wall beats the road (0.08 s at most, a single brush, which is the search's own noise).
- The start and finish line has the game's black gantry with LINNARING alone on it (`src/world/hel/thundergantry.js`; he, the same evening), its towers right behind the walls.
- What the server holds a lap to (`worker/seenline.js`, `node tools/lap-cheat-test.mjs`): `tools/fin/README.md`, "What a lap is held to on the server"; the same for both cities.
- The run-off that costs nothing (`src/race/thunderrelax.js`): the mouth of the side street behind the opening at 1,574 to 1,587 m, as he drew it.
- A hard hit and the tyres (Martin, the same night: "Make it bounce or spin so the speed drop is not so severe ... review where the barriers have non concrete parts like tires etc, and have
  them be soft and bouncy and move etc"). `world.wallSwing` (`SWING_*` and `wallSwing` in `src/cars/physics.js`): from 2.5 m/s into a wall the car is thrown off, turned round and rocked, and
  what it was spared at once (half of it) goes in the next second. An M3 at 140 km/h and 20 degrees has 80 km/h a quarter of a second later where it had 2. Leaning on a wall is as it was.
  The 24 rows of tyres are 1,280 bodies (`STACK`, `tyreStacks` in thunderplan.js, `spring`, `home` and `rub` of `addTyreWall`; drawn by `src/world/hel/thundertyres.js`): they give, spring the car
  off, go back to their places and lose tyres off their tops; the garage mends them. The cones are knocked over. After a change to any of those figures search the bends again: a wall that
  gives speed back is a brake that costs nothing (with a third in place of the half one car came level with its road line in one bend).
- Checks: `node tools/thunder-limits-test.mjs` (no page), `node tools/thunder-test.mjs` (dev server: `only=road`, `only=walls from= to=`, `only=laps`, side by side), `node tools/thunder-shots.mjs <dir>`,
  `node tools/freeze-profile.cjs route=lap "q=fin=1&city=helsinki"` (and `touch`), `node tools/phone-lap-memory.cjs track=thunder`. After a change to the course:
  step 2.
- The physics of a wall under one of today's bridges is a pier with a top, not a box: a box would stand on the viaduct too. A pier holds a car only while it is
  1.1 m and more under that top, so the wall's is given 1.5 m over its real one.

## The street's own wear (26 Dec 2026)
Martin, of a list of street-race details: "do 1, 2, 3, 4 in blender of course and just a touch of 4 in some parts of the track", and "make sure that it is videorealistic as much as possible": 1 manhole
covers and drain grates with a soft clunk, 2 leaves and litter along the walls that swirl up as a car goes by, 3 scrapes and car paint on the walls with splinters under them, 4 old
markings painted over for the race. (5, the tarmac's seams, he did not pick.) Only for the eye and the ear: the car feels nothing of it, no lap changes.
- What it looks like: `blender/marks.py` models each lid, grate, scrape and drift of leaves in metres, takes it down from straight above and writes one picture with its relief, gloss and metal (`marks.png`,
  `marks-n.png`; half a minute, with names only those tiles as a look in /tmp); then `sh tools/hel/thunder/marks-pack.sh <basisu> <python>` makes the three KTX2s the game reads (a phone the
  colour alone, at half size). `tools/race/blender/street.py` models what lies loose (leaves of three trees, a cup, barrier tape, a handbill, splinters, a chunk of concrete): `public/data/litter/street.bin`.
- Where it lies: `src/world/hel/thunderwear.js`, by station and side, each thing by its own place: `RUBBED` (where cars touch the wall), `drifted` (how thick the leaves are), `iron()` (a lid in each round
  patch of newer tarmac and one every 30 to 50 m, grates half a metre from the wall), `BLACKED` and `BLACKED_LINES` (the touch of 4). A wrong one is mended there.
- `src/world/hel/thundermarks.js` lays the flat ones, a piece a 60 m square, two materials for all; `src/world/hel/thunderlitter.js` the loose ones on the engine of `src/race/litter.js` (what a tyre throws, what a
  car's wind takes, the bits near the car drawn alone; 15,000 of them, a phone 6,000; some 0.03 ms a frame) and asks which wheel went over which iron: `src/audio-cover.js` is the clunk, a lid, a grate or a cap.
- The rubber beside the line (the same day; he: "add marbles to thunder track, feel free ot be generous with them"): `src/world/hel/thundermarbles.js`, `?marbles=0` without. Both sides of the worn line read off its
  own picture, all the way round: a ridge half a metre to two past it, thickest on the outside of a bend and some 50 m on past it, thicker where they brake, some strewn on to the wall and in the corner
  at its foot (none across an opening), the line itself clean. 115,000 bits, a phone 40 of 100 of them; `HEAP`, `LOOSE`, `FOOT` are how many. On the dark new tarmac under the northern lights black
  rubber alone was not to be seen, so they go from black to grey with dust (`pale` of a kind in `litter.js` and of the fine layer in `litterfine.js`). Shapes and pictures are Ahvenisto's
  (`tools/race/blender/litter.py`). A tyre throws them; no grip, no lap time and no limit knows of them. Look at them from the player's own camera, standing in the walls' shade.
  Since 30 Dec 2026 (he: "the chunkier marbles looka bit liek stones ... remove half of the marbles from the inside lines") the bigger a bit the blacker, as the cars' lamps light
  whatever is pale, and the inside of every bend has half (`INSIDE`).
- No name on a lid but HELSINKI, none on the litter. Under the northern lights, which have little red, a brown leaf is black and a yellow one green: the leaves are paler and redder than they
  look, and give a little of their own colour (`glow`).

## The houses and the street beside the lap (24 Dec 2026)
Martin sent 69 street photographs of 2023 to 2026 ("go pic by pic and "pixel by pixel""). They are for looking at only, as the race's recording; painted walls and murals are our own.
- `tools/hel/blender/thunder_<part>.py`, a landmark recipe each (`tools/hel/README.md`; 5 s each, no order): `start` and `shore` (the brick warehouses, the white office and the dark
  red one with the round top along the shore street), `west` (the long factory), `trooli` (Trooli and Lindstrom), `tyopajankatu` (six houses to the round glass tower), `suvilahti` (both
  gasholders, the power plant, Cirko's brick hall, the low house and the halls, the painted walls), `hanasaari` (the power plant, tanks, pylon, the frame with car parts; and
  `thunderswitch`, the black switch house by the new street), `redi` (REDI, its towers, the white office), `underpass` (under Itäväylä's bridge:
  the yellow punched wall with the bicycle doors, the beams, pipes, lamps and round pillars, the stone slope, and the metro station's west hall; the bridge's own piers stay away from there by
  `d.clear` in `src/world/decks.js`, set in `src/world/hel/thunder.js`). They share
  `blender/blocks.py` (a house from the map's own outline, its fronts by `Side`, flags, awnings, stacks, masts, pylons), and `blender/streetart.py` paints the skate park's and the long
  wall, the containers and the poster boards: words and animals of our own as shapes in one plane, 120 triangles a metre near the camera and the grounds alone from afar.
- `blender/thunder_things.py` is the street's own furniture, set down by those recipes: both footbridges' sides, signs over the road, lamps on wires, bollards, fences, the tram stop's
  railings, barriers, the tent; `rubble` a bank of field stones inside a ring, `flight` a stair with its railing. Its places are stations and metres behind the edge (`edge`), and `off` stops the bake where one would stand on the course. Nothing of it is met by a car:
  what the lap is driven between stays the walls'.
- What of the map's own is hidden under them goes with `S.house(..., hide=True)`; after a recipe that hides another house: `python3 tools/hel/shops.py marks`, or its old shop sign hangs on.
- The next houses out are lines in `tools/hel/looks.txt` ([2_14], [3_13], [3_14], [4_13]).
- `ground.py` also fills a trench of the tram's works that the 2021 terrain model has beside stations 1290 to 1330 (`TRENCHES`), off the course.
