# The Biķernieki speedway (Riga, `?riga=1&city=riga`)

Martin, 27 Dec 2026, with two recordings: "build also the speedway track. go frame by frame and all in blender". The oval beside the circuit's start straight,
383 m along its middle, anticlockwise, 10.6 m wide on the straights and up to 15.6 in the bends. It is a track of its own with lap times and no races (`speed` in Riga's room).

An hour later he sent the organisers' picture of it after its rebuilding: 7 % of banking in the bends, 3 % on the straights, bends 15 m wide. The laser flight is older
(3.5 to 4 and 1.5 to 2 %), so the banking is the picture's (`BANK` in `ground.py`); the width was right already.

The recordings, the picture, street and air photos are for looking and measuring only: no frame of them here or in the build. No people, no club's or firm's name; the
words on the fence are invented.

## Data
Frame as the city's: x = E - 506000, z = 312000 - N (EPSG:3059). `edges.json`: both edges of the shale off the state's open air photograph and laser flight (CC0). `nets.json`: the green nets.
`oval.py`: the course for the tools, and `OUTLINE`, the piece of the map that is the speedway's own (squares 13_-2 and 13_-1, tiles 13_-2_1_1 and 13_-1_1_0). The circuit's tools own the rest.

## In order (numpy, shapely; the `blender/` files with a Python that has `bpy`)
1. `course.py` -> `src/race/speedway.json`
2. `ground.py <heights.npz>` (the circuit's half metre laser grid, in the project's folder): banking, concrete, surfaces, trees and blocks out of the way. Safe to run again.
3. `paint.py` (with a file name it only makes a picture to look at): the two photo tiles, then their KTX2: copy the two JPGs with `meta.json` into an empty `ortho` folder,
   `BASISU=<basisu> node tools/bake/ortho-ktx2.mjs <that folder>`, and copy the two `.ktx2` back.
4. `blender/speedstands.py`, `speedthings.py`, `shale.py`, `worn.py`, `flag.py` -> `public/data/riga/bake/speedway*`
5. `plan.py` -> `src/world/riga/speedway-plan.json`: every bay, thing and box. It stops if one stands in another.

After a new bake of the two squares, or the circuit's `again.sh`: 2 and 3 once more, last.

## In the game
- `src/world/riga/speedway.js`: before the squares load its solids, and gravel to the wheels exactly from the white line to the fence; then in the work queue what is drawn. The shale is one mesh of its
  own (its picture runs with the track); cones and the starting tapes give way.
- `src/race/speedwayrules.js` course and rules, `speedlap.js` what `main.js` asks of the lap (clock, H, map, start lane). `speedline.json` is its outline on the cards.
- Limits: two wheels over the white line and 0.2 m +2 s (`edge` in `speedwayrules.js`; Martin, 30 Dec 2026), all four past 1.2 m +5 s, once in each part of the lap; 50 m the wrong way ends it. On the outside stands the fence.

## The worn line and what is thrown out of it (29 Dec 2026)

Martin: "add speedway worn ideal line and gravel and sand thron out of the csar tracks and perhaps some car tracks use blender if needed and go for realism".
`blender/worn.py` (a minute and a half; `draft` guesses the light, 50 s) works out the quickest way round between the strip and the fence and then 44 cars' tracks near it and 30 more that take the bends wide, every one as wide as a car's tyre, some of them
slides, in a field of heights 4096 by 512 over the lap: each track presses the shale down and throws a ridge out beside it, more in the bends, and the fence gathers the rest. Cycles lights that field on the
oval itself with the game's own sun.

- `speedway-worn.webp` (4096 x 256 px, the lap by 16 m out from the white strip): red the light on the relief (a half is flat ground), green how packed and damp, blue how loose. `wornShale` in
  `src/world/riga/speedway.js` reads it; the shale's own grains (`shale.py`) say where within a few centimetres the packed gives way to the loose.
- `speedway-worn-fine.bin` (`worn.py fine`, 8 minutes; Martin, the same evening: "a bit soft and low resolution when more far away ... on computers if there is room, then perhaps indeed make it sharper"): the
  same tracks at 8192 x 1024, 4.7 by 1.6 cm a pixel, the light and the packed ground alone, for computers. The soft one was what one saw far off: seen flat along the track a pixel of the screen is 2 to 4 cm across at
  40 to 60 m, and the soft one has 6. It comes once all else stands, packed by a worker (11 MB on the card) and sent 2 MB a frame, and takes the soft one's place (`sharpen`); a phone, a weak computer and a card
  without such blocks never ask for it. Run both (`worn.py`, then `worn.py fine`) after any change of the tracks: the dice are thrown alike, so they lie in the same places.
- `speedway-loose.bin`: 11,186 stones, pebbles, crumbs and lumps, four bytes each (how far round, how far out, kind and size), thickest on the ridges. `src/world/riga/speedloose.js` lays them near the car
  and tyres throw them. `clod` there is a lump of shale: the other tracks' own is torn-up turf.
- The tile of `shale.py` holds nothing larger than some 12 cm: a larger patch comes again every 4 m and shows as a lattice from above.
- `&swworn=0` is the oval without any of it. No height, grip or lap changes.

## The lap
From before the tapes: a robot that never slides takes 24.8 to 29.4 s by car. One that leans on the fence flat out takes 27.7 s where the same car has 24.8 on the
shale, so riding it does not pay. The fence hardly holds a car since 30 Dec 2026 (`FENCE_SCRUB` 0.2 for 0.7); a post 10 cm out of it every 12 m throws whoever rides it round instead (`fenceSnags`,
`src/cars/snag.js`; Martin). Searched for the M3, the LFA and the E61 in both bends on a flat copy of the oval: no way along the fence beats the shale (0.08 s at most, a single brush). Under 11.5 s no lap is believed.

## Checks
- `node --import ./tools/draw-nothing.mjs tools/speedway-test.mjs` (dev server; `only=ground|fence|laps|ways`, two side by side, a minute each)
- `node tools/tapa-cuts-test.mjs track=speedway` (no page): the limits, and that no short cut pays
- `node tools/speedway-board-test.mjs`: a lap into the room, its board and its replay; `node tools/start-way-test.mjs city=riga only=SPEEDWAY`
- `node tools/freeze-profile.cjs route=speedway step=0.35 "q=riga=1&city=riga"` (and `touch`), `phone-lap-memory.cjs track=speedway`, `drawn-lap.cjs route=speedway`
- `node tools/speedway-shots.mjs <dir> [views]`

- `speedway-ruts.bin` (written by `worn.py`, `draft` too) is the same field as the wheels feel it (`src/world/riga/speedruts.js`; `&swruts=0` without): evened over a tyre's foot and
  pressed together to 5 cm in all. Each wheel stands on it, and the sides of ruts and ridges push a tyre softly down them (`SOFT`). No grip changes, on every device alike. After a change
  `tools/speedway-test.mjs only=laps`: four cars' laps were the same within 0.1 s with and without it.
- A car's own tracks look the same (29 Dec 2026, Martin: "the car shoudl leave the exact same deep tracks that look liek the ones there are now? i think the physics of the track and ridges can remain the same",
  "the worn in tracks perhaps need to be from wider tyres? as we are going around with cars and not motos"): `LOOK.SHALE` in `src/skidmarks.js`, wherever a world says `shaleAt(x, z)`. Its lines there
  (`shaleField`, `shaleMark`) are `worn.py`'s rut and ridge lit by the same sun and in `wornShale`'s colours: a change to one is a change to the other. Rolling tyres leave them too. No wheel feels them.

## The flag, the white line, the stands from afar (30 Dec 2026)
Martin: "one idea with the logn latvian flag for the grandstands", "in blender anw tih high quality and some small wavy wrinkles"; "the transition to the inside corner around the white line ... more unified";
"th egrandstand detail can perhaps in good computers be kept"; "done down the darker patches ... just a touch"; "the timing small hut ... on the outer side of the barrier".
- `blender/flag.py` (4 minutes; `keep`: a minute, the cloth as it fell last time): 32.7 by 7.1 m of cloth let fall by Blender over the seats of st3 and st4, over two ways and the gap. The game has its shape (161 by 30 points,
  28 KB) and one picture with its folds lit (43 KB), one drawing (`flag` in `speedway.js`). A car never meets it. Its ends are `U0`, `U1`, how deep it sinks over the two ways `DIP` (30 Dec 2026, Martin:
  "make the sides shorter of the flag. also the outer row dips,make them more shallow").
- The launches before the tapes (`worn.py`) begin each at its own place and come in from behind it: twelve holes in one row with their sand thrown back stood as a band straight across the track
  (the same day, "fairly sharp cut to the speedway tracks on the line"). They have dice of their own (`st`), so the rest of the lap lies as it did.
- The white line is drawn by the shale's own program (`LINE`), as wide as it is in every dot, buried here and there; the shale goes on some 2 m inside it as a see-through rim (`speedway rim`), grain by grain into the
  pale sand. Limits, surfaces and heights are as they were.
- `KEPT`: a good computer keeps the stands fine within 270 m, so from anywhere on the oval; phones and weak computers go by `REACH`.
- How dark the worn tracks are: the two colours and the clamp in `wornShale`, and the same in `shaleMark` (`src/skidmarks.js`): change both.

## Sections of the fence somebody put together badly (30 Dec 2026)
Martin: "redo also the speedway barriers, use blender and try to take an approach where it looks almost like usual, but with some irregulatiry due to how the people put them together etc".
- Four in `speedthings.py`: `airb1`, `airb2` (cushions) and `brdb1`, `brdb2` (cloth): the next length just sits a bit out of the last one, with nothing tied, taped, nailed or screwed over it (he, an hour later: "just let it
  sit the way it sits a bit ourside, do not add any wood etc to it"). Their proud end is the 10 cm
  bump that spins a car riding the fence (`src/cars/snag.js`), in the middle of the bay nearest to each 12 m (`fenceSnags` in `speedway.js`), where the solid is. All other bays stand a hair out of line, to the eye alone.

## The ambulances by the riders' gate
Martin, 1 Jan 2027: "details the ambulances aswell in blender". `blender/ambulance.py`, called by `speedthings.py`: `van` closed, `vanopen` with its back doors open on a lit room (cupboards, seat,
stretcher), each with a far form past 32 m. The body is one skin in three sheets (nose, roof and back in one; the two sides), and all that is painted on it is cut INTO a sheet (`cut`), never laid over it,
so nothing flickers; `bend` gives the curves. No maker's badge, no real service's name or sign: a star of six arms, 113. The open doors are part of that van's box in `plan.py`.
