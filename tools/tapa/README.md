# Tapa, at the end of Narva maantee (23 Dec 2026)

Martin: "Lets do the same for Tapa ... add it as an extension to Tallinn. Driving out from the tallinn narva maantee and portalling to any logical
street in tapa edges that is roughly the same angle". The way is Rõngu's (`tools/attach/README.md`, `ATTACH=tapa CITY=tallinn`, its houses, kerbs, fences
and plants `CITY=tapa`); here is what is Tapa's own. `?tapa=0` leaves the town out, `?portal=0` the portal, `?army=0` the vehicles on the big yards.

The town is moved, not turned: x = E - 596193, z = 6573785 - N, height - 47.25. Road 1 past Maardu and road 15123 (Lehtse tee) both head 93.6
degrees where they meet, x 11360, z 1143.8. New squares 18..31 by 0..13. The Land Board's laser sheets are named north first: `570611` is N 6570, E 611 km.

After a new bake of the squares, in this order (each says in its head what it needs):

1. `tools/attach/laser_trees.py`, `tools/attach/ground.py --skip 21_6,22_6` (the autocross track's two squares are `tools/tapa/cross`'s own), then
   `python3 tools/tapa/trees_off.py`: stems the laser saw in a street or on the pitch.
2. `python3 tools/attach/roofs.py public/data/tln LAZ 596193,6573785,47.25 10720,-800,18880,8160 --skip "<Blender houses>" --write`: every roof of the
   national 3D houses held against the low laser flight of the same ground. 42 of 2,900 were wrong: dark roofs send no light back, and the
   model has a spike of several metres or a flat lid there. A house is made taller only where a clean roof fits (over a shed it is a tree's boughs).
3. `houses.py`, `kerbs.py`, `walks.py`, `yards.py`, `greens_zones.py`, `greensquares.py` (`CITY=tapa`; it leaves 21_6 and 22_6), `tools/tapa/looks.txt` what
   was read off street photographs by eye. A line there names a house by the middle of one of its walls.
4. `python3 tools/attach/highways.py tapa write`, `python3 tools/attach/zebras.py tapa --skip 21_6,22_6`.
5. `python3 tools/tapa/rails.py rail.json`: tracks, wires, wagons, crossings (`src/world/tapa/rails.js`).
   The orange electric train at the platform is a model of its own (`blender/elron.py` -> `tapa-train.bin`, from Martin's three photographs of
   24 Dec 2026, which are not in the repository): its livery, windows and nose are tables at the head of the file, a car is one call at its foot,
   and the game draws each car by itself, fine only within 42 m (a phone 18). A new one: look at it in `tools/bakelab.html` first.
6. The hand-made places, a recipe each in `tools/tapa/blender/{houses,station,town,quarter,centre,rails}.py <name>`: written to
   `public/data/tln/bake/tapa-<name>.bin`, set down and the map's own house taken away by `src/world/tln/remaster.json`. A `hide` there takes every
   house whose foot is as high within its reach, a neighbour's too: keep the reach small and look at the houses beside it.

The slanted photographs (`tools/tartu/slant`, `CITY=tapa`): 1,650 houses' own windows and panels (`run.py`), 2,130 houses' paint (`paint.py`). Some
photographs have no tiles on the site, which answers 200 with nothing: one such held a cell of 65 houses up for an hour; two minutes since `served`
(photos.py) asks once. Those of Tapa are of 2019 to 2022, hazy and with a green cast: what is read off them is put right by the 68 houses `looks.txt`
has from the street (`AS_SEEN` in houses.py: their paint 21 off before, 18 after, a colour drawn by lot 31; the lightness off `run.py` said nothing at
all). Both tools read every house of a square: the army's ground was taken out of their lists before they ran, and has to be again (its outline is
OpenStreetMap's `landuse=military`, and the fenced yard east of the sawmill).

The army base inside the outline, as agreed with Martin: the houses' real shapes, roads, runway and courts off the public air photo; no word on what
any building is for, nothing of its bunkers, gates, fences or guarding, no other source looked at, and none of its houses read off the slanted
photographs. The vehicles on its yards are plain kinds without make or badge (`blender/army.py`), and where they stand is a rule and a lot
(`python3 tools/tapa/yards.py`), not any photograph.

Checks: `node tools/attach/files-test.mjs city=tallinn town=tapa`; `node tools/attach/shots.mjs <dir> "q=city=tallinn" name:x,z,bearing`;
`freeze-profile.cjs route=tapa` (7.3 km) and `route=tapayards` with `q=city=tallinn`, plain and `touch`; `phone-lap-memory.cjs track=tapa`;
`node tools/tln-parity.mjs` where a file Tallinn shares was touched. His pictures and all street photographs stay out of the repository.
