# A town at the end of a city's road

A town too far for the city's map is set down where the city's own highway ended: moved by whole metres, never turned, joined where the
two pieces of highway have the same bearing, so one drives straight in (Rõngu on Tartu's map, 23 Dec 2026; Martin: "it can
essentially just be dropped in the tartu map right next to tartu"). A page has it with its city's new look (`ATTACHED` in `src/city.js`):
Rõngu and Tapa everybody since 24 Dec 2026.

`<town>.json` says it all (its fields: `town.py`). `SRC` holds the Land Board's downloads and what these tools make of them, `WORK` the bake;
neither is in the repository. Every line below with `ATTACH=rongu CITY=tartu` before it. Rõngu: about 15 minutes with the downloads.

1. Find the join and fill in `<town>.json`: the shift, the line, the new squares, those the old edge runs through (`touched`), `like`
   (a few old photo tiles beside the edge whose colours the new ones take).
2. `sources.py ... SRC`: heights, ETAK, LOD2 houses and trees of both sides as one source in the city's frame (its head names the downloads).
3. `ortho.py SRC public/data`: the new squares' photo tiles from one flight, without the Land Board's stamps, in the city's colours, and
   the far ground's picture.
4. `BAKE_ONLY=<new and touched squares> RIVER_LEVEL=31.5 DTM_DETAIL=1 python3 tools/bake/bake.py SRC WORK`, then as for any bake
   `stream_crossings.py`, `road_banks.py`, `street_labels.py`, and with `DATA_DIR=WORK` `busstops.py`, `osm_pois`, signs, props
   (`tools/mapillary/features.py`), `fuel.py`, `stores.py`; `places.py` makes the moved OpenStreetMap, ETAK and Mapillary files those read.
   `stream_crossings.py` overwrites `tools/bake/stream_crossings.json` (the city's): `git checkout` it afterwards.
5. `publish.py WORK public/data public/data/<town> DTM_25m_eesti.tif`: the new squares' own files beside the city's (no other page's `meta.json` lists them), what is
   the whole map's into the town's folder. The old squares' ground stays; the new runs into it over 60 m.
6. `node tools/bake/ortho-ktx2.mjs public/data/ortho public/data/<town>/ortho` and `python3 tools/bake/overview-small.py public/data/<town>/ortho`.
7. Trees where the Land Board's single-tree list has none (Elva's ends at N 6 446 853, half way through Rõngu): `laser_trees.py`, off the low
   laser flight. Look at a picture of the list over the map before believing it: a bake does not notice.
8. `ground.py`: the flight's black shadows and white yards out of the town's ground photo, and the yards' paving, gravel and earth into the
   squares. Then 6 again (and `overview-small.py`).
9. The houses, kerbs, fences and plants by the city's own tools with `CITY=<town>` (`tools/tartu/README.md`, last section).
10. `highways.py <town> look OUT`, then `highways.py <town> write` (its head has every field of `<town>-highways.json`): the highways as wide as their
   tarmac is and with their own paint, read off the photo straightened along them, for the national map counts gravel shoulders and bus bays
   as road and the game painted four lanes on two. After 5 and 9, and again after either was run again; a second run changes nothing.
    Then `street.py <town> [poles.json]`: the survey's lamps, signs and benches (Mapillary's: 2 to 10 m off, many twice) moved to the laser flight's own posts,
    those at nothing left out; where street pictures show every one of them, a list by hand (`tools/<town>/street.json`: `parts` a ring and all that stands in it,
    `not` and `zebras` crossings the register has wrong, `clear` where no bar is painted, `stone` yards laid with paving blocks). It keeps `posts.json` and the survey's own list beside that, so it
    can run again. Then `zebras.py <town>`, for `highways.py write` drops all paint. Always in this order: highways, street, zebras.
    And last of all the town's bridges: `sh tools/bake/bridges.sh <town>` (`tools/hel/README.md`, 13),
    then `node tools/bridge-ends-test.mjs city=<town>` and `node tools/overpass-test.mjs --drive city=<town>` (Tapa's road under the highway was filled with earth, 24 Dec 2026).
    The bumps in the streets' own ground go with the whole city's: `python3 tools/bake/street_bumps.py city=tln` (or `city=`) after it (`tools/hel/README.md`, 15); it writes the town's own squares at the seam too.
11. Landmarks by hand in Blender (`tools/rongu/blender/landmarks.py`: the church, the castle's ruin, the song stage, the Coop's front, KEVILI's grain terminal; `src/world/rongu/marks.js`).
    Whole houses after somebody's own pictures: `homes.py` beside it is the kit (walls of boards, bricks and plaster laid round their windows, casements,
    roofs, gutters, chimneys, steps, fences), `places.py` the houses round Vahe tn 8, `centre.py` the community centre with its clock, the market's stalls and flags,
    `highway.py` the guesthouse on the highway, `pagar.py` Rõngu Pagar with its shop and hall and Terminal, `pilli.py` the bent house of brick with the
    instrument museum and the green houses beside it, `park.py` the junction's kerbed islands (their outlines: `src/world/rongu/park.json`, which the wheels
    feel too), its boards, the baskets and flags on its lamps and the monument (their letters are open fonts: `FONTS=<folder>`), `viljandi.py` the pharmacy, the fire station and the yellow house on Viljandi mnt,
    `kool.py` the school with its hall, the workshop with the painted walls, the ball court and the sports field (`ONLY=kool,staadion` some of its files), `pargi15.py` Pargi tn 15. A house longer than 30 m is cut in units (`split`: a
    unit's corners reach 16 m from its middle). A map house's outline is its roof's at times: look where the laser's points stand on the wall itself. Each file: `cd tools/rongu/blender; <Blender's python> <script>.py --file <name>` (5 to 20 s), its ground in
    `ground.json` (`world.heightAt` every 2 m), a line in `MARKS` (`marks.js`), where the map's own houses are hidden and what a car meets is set.
    Gardens (hedges, fences, single plants, gravel drives, trees out and in) are lists in `src/world/rongu/gardens.js`.

The game reads the town's folder in `src/world/attached.js`, `data.js`, `terrain.js` (the far photo) and `bigmap.js`; the towns' names are in `TOWN_OF`
(`src/city.js`) and in `tools/vite-vectors.mjs` (the far ground's heights packed).

Checks: `node tools/attach/files-test.mjs` (a page without the town asks for none of it), `node tools/attach/shots.mjs <dir> name:x,z,bearing`,
`node tools/rongu/shots.mjs <dir>` (the town's views), `freeze-profile.cjs route=rongu q=city=tartu`.
