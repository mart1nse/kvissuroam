# The Vanamõisa ringrada

Martin, 2 Jan 2027: "this would be a new track in Tartu ... some parts of the roads are gone and we need to build it onto the current map ... it is not
important to keep the contemporary roads as is ... still leave the surroundings of today as much as possible. lets call it vanamõisa ringrada". The road
circuit east of Tartu that was raced from 1959 to 1965: 4.34 km, anticlockwise, the track `rx` of Tartu's room. `?vanamoisa=0` is Tartu without it.

## The course
Metres go from the line (the straight after Linna kurv, as the programme of 1959 has START-FINIŠ), a car starts 210 m before it.

| metres | what is there | where the course came from |
|---|---|---|
| 0 to 1510 | the start straight towards Luunja, its slight kinks | today's road 22251 |
| 1510 to 1620 | Vanamõisa kurv | the corner of Ringraja tee |
| 1620 to 2690 | the back of the lap | today's Ringraja tee |
| 2690 to 3200 | off Ringraja tee, across road 45 (2790 to 2810) and over a field into Põvvatu kurv | gone: the satellite pictures of 1965, the maps of 1969 and 1977 |
| 3200 to 3760 | Põvvatu kurv's end and the lane back | gone at first, then today's village lane |
| 3760 to 3930 | the Jüriöö S: through the western end of a yard, then a meadow | gone; the house stays, hedge and lawn give way; the left banked 6.9 % |
| 3930 to 4030 | into Linna kurv | road 45's southern half |
| 4070 to 4220 | Linna kurv (a left of 11 m radius) onto the start straight | gone: today's cycle path and the grass beside the road |

Guesses, as no source shows them: the boards with the bends' names, the straw, the cloth of the banner, the judges' stand's exact shape, the white edge stones, the poles
on the far side of the lap and some of the loudspeakers. The limewashed trees, the wire poles, the gate, the plank edges and both white lines are on the film
of the race. The film, its frames, the research pages and the photographs are for looking at only and are not in the repository.

## The tools, in order (after any new bake of Tartu's squares 11_6 to 15_8)
Python with numpy, scipy, shapely; `common.py` has the frame (x = E - 657800, z = 6477150 - N, y = height - 34).
1. `course.py` the course itself: `src/race/vanamoisa.json` and what the game draws its tarmac from. A wish about the line is a knot in it.
2. `ground.py` the ground under it: the lap's own heights and tilt, easing out into what is there. Not twice on the same squares.
3. `tidy.py` what stood on it: trees, plants, fences, walks, lamps and signs within reach of the tarmac. Then `stumps.py` (a minute): the unseen trunks of trees taken off the list, in all the squares of the east.
4. `python3 tools/race/track-woods.py vanamoisa`, the floor of woods and fields along it.
5. `node tools/roadside-dump.mjs tartu <dump.json>`, then `python3 -I tools/bake/roadwear.py city=tartu dump=<dump.json>`: today's broken road edges keep off it.
6. `<bpy python> tools/tartu/blender/vanamoisa.py` what stands beside it, then `side.py`, which says where each thing stands (`src/world/tartu/vanamoisaplan.js`).
7. `node tools/track-heights.mjs`, `node tools/garage-shapes.mjs` after the course moved.

The ground photo is untouched: the vanished parts are painted by the road picture (`src/world/tartu/vanamoisatrack.js`).

## The game's side
`src/race/vanamoisarules.js` the lap (four wheels 0.3 m past the edge +2 s, 1.3 m +5 s, a hidden gate every 10 m), `src/world/tartu/vanamoisa.js` the place in bays of 125 m built as
the car comes, `vanamoisalines.js` the paint, `vanamoisaside.js` what stands beside it: one piece a bay, and everything but the stand gives way to a car. Seven cars of the time stand
by the S and behind the pits (`vanamoisacars.js`). No people.

## Checks
- `node tools/tapa-cuts-test.mjs track=vanamoisa part=1/4` to `4/4` side by side: the limits, and that no short cut pays.
- `node --import ./tools/draw-nothing.mjs tools/start-way-test.mjs city=tartu`, `node tools/city-row-test.mjs only=tartu`.
- `node tools/freeze-profile.cjs route=vanamoisa q=city=tartu` (and `touch`); the perf check drives it as `vanamoisa`.
- `node tools/toome-parity.mjs`, with `lap=raadi`, `lap=drag` and `lap=erm`: Tartu's other laps are as they were.

## Practice for now
`VANAMOISA_PRACTICE` in `src/race/vanamoisapractice.js` (Martin, 2 Jan 2027). To make it a timed track: false there, `VANA_BOARD` true in `public/stats.html`, then run `tools/city-row-test.mjs only=tartu`, `tools/start-way-test.mjs city=tartu` and a lap into the room's board.
