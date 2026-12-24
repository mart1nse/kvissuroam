# Helsinki Thunder 1997

The street circuit of 1997 as a timed lap of the Helsinki page, set on today's streets and houses (Martin, 23 Dec 2026: "Lets use the 1997 verison.
Research as much as possible. use the same streets and barriers and logos etc and buidl them on the current houses/facades"). His recording of the race
is for looking at only: no frame of it is in the repository or the build, and no people stand beside the track.

Frame: EPSG:3067 and N2000, x = E - 386000, z = 6682000 - N, y = H (metres). The scripts run in a Python with `bpy`, numpy, scipy, shapely and pillow.

1. `course.json`: the course's two edges (`L` and `R`, the driver's left and right, a point a metre) and a rough middle, read off the City of Helsinki's own
   air photos of 1996 and 1998 and the race video, then drawn again corner by corner where a house or a bridge pillar of today stands in the way. The
   chicane by the metro goes between Työpajankatu 6 and 8, some 25 m west of where it was. Every edge is 0.8 m and more from any registered house.
2. `lap.py [heights.npz]` writes `src/race/thunder.json` (the lap) and `src/world/hel/thunder-shape.json` (both edges at each station, with their heights).
3. `boards.py` paints the boards, cloths and the big screen: `public/data/hel/bake/thunder-ads.jpg`, 1024 px. Then pack it:
   `basisu -ktx2 -mipmap -y_flip -q 255 -comp_level 2 public/data/hel/bake/thunder-ads.jpg -output_file public/data/hel/bake/thunder-ads.ktx2`.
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
6. `line.py` works out the worn racing line, the launch marks on the grid and the locked wheels before the tyre rows (`public/data/hel/thunder-line.json`, drawn by
   `src/world/hel/thunderline.js`). It is made up, as Ahvenisto's was, until laps are logged there; then `tools/race/lap-line-bake.py thunder`.

## In the game
- `src/world/hel/thunderplan.js` is where everything stands, by metres along the lap (a station is 2 m) and metres behind the edge; `src/world/hel/thunder.js` draws it
  and tells the world what is solid. The wall is 2.4 m slabs with openings where today's streets cross the course (`GAPS`): the city's traffic goes through, and
  a hot lap that leaves by one is caught by the track limits (`src/race/thunderlimits.js`, a hidden gate every 10 m).
- The road is painted as one sheet of tarmac between the walls (`roadOf`): today's lanes, medians and zebras are not drawn there. 1997's own paint is, as copies of nothing: flat strips laid
  over the tarmac (`LANES`, `ZEBRAS`, `ACROSS`, `ARROWS`, `PARKING`, `HATCHED`, `ESCAPE`, `RED` in thunderplan.js, by station and share of the width, 0 the left wall).
- `src/world/hel/metro.js` lays the metro at the heights of the 2008 laser flight: x 1257 to 1858. Its pillars are moved along the line until each stands 1.5 m
  clear of the course; a car meets nothing else of it. The train goes by the clock, one each way in 96 s, eight places written a frame while the car is within 900 m.
- Checks: `node tools/thunder-test.mjs` (dev server: `only=road`, `only=walls from= to=`, `only=laps`, side by side), `node tools/thunder-shots.mjs <dir>`,
  `node tools/freeze-profile.cjs route=lap "q=fin=1&city=helsinki"` (and `touch`), `node tools/phone-lap-memory.cjs track=thunder`. After a change to the course:
  `lap.py`, `ground.py`, `node tools/race/pace-geometric.mjs thunder`.
- The physics of a wall under one of today's bridges is a pier with a top, not a box: a box would stand on the viaduct too. A pier holds a car only while it is
  1.1 m and more under that top, so the wall's is given 1.5 m over its real one.
