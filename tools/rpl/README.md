# Rapla in Blender, live since 23 Dec 2026

Martin, 22 Dec 2026: "do the blender look for rapla city aswell", and of the tracks "rapla actually track wise is currently pretty
fine ... currently focus only on rapla city". So the town first; what stands round the two tracks followed on 23 Dec from his picks of a list. Neither lap
meets anything else than before (`node tools/toome-parity.mjs lap=kart` and `lap=sm`). `RPL_PREVIEW` in `src/city.js`;
`&rplrev=0` takes it off again, `&blender=0` the engine's new ideas with it. A page without it asks for none of these files.

The tools are the other cities', told by `CITY=rapla` (its branch in `tools/tartu/frame.py`). `TT=<folder>` is where the sources lie
(OpenStreetMap, the building register, the Land Board's low flight of 2021: addresses in `tools/tartu/README.md`).

| What | Tool | File |
| --- | --- | --- |
| 3,900 houses, each a recipe | `CITY=rapla TT=… python tools/tartu/houses.py`; colours read off street photos in `tools/rpl/looks.txt` (417, `x z kind storeys wall …`), the rest as "How a house gets its look" below | `public/data/rpl/town/houses/` |
| 34 km of pavements and kerbs, each point's height measured | `tools/tartu/kerbs.py` → `tools/rpl/kerbs.npz`, then `tools/tartu/walks.py`; `node tools/tartu/walks-test.mjs city=rapla` | `public/data/rpl/town/walks.bin` |
| 44 km of garden fences and hedges | `CITY=rapla python tools/prn/yards.py lines …`, `write` | `tools/prn/town/rapla-yards.bin`, cut into `public/data/rpl/green/` |
| what the land is, for the plants | `CITY=rapla python tools/prn/greens_zones.py` | `tools/prn/town/rapla-greens.bin`, cut into the same (`tools/prn/greensquares.py`) |
| the church, its yard's walls, the memorial | `tools/rpl/blender/landmarks.py --file kirik --samples 48`; set down by `src/world/tartu/landmarks.js`, where: `src/world/rpl/marks.js` | `bake/lm-kirik.bin` |
| the culture centre, the central square, the stone bridge, the railway station | `tools/rpl/blender/places.py [kultuur] [valjak] [sild] [jaam]` (Tallinn's kit, `tools/tln/blender`); set down by `src/world/tln/remaster.js` | `bake/<name>.bin`, `src/world/rpl/remaster.json` |
| what stands round KART and SUPERMOTO: paddock, pit lane, gantries, bikes, bales, stones, bulbs, birds, the bridge's fittings (no people anywhere: Martin) | `tools/rpl/blender/tracks.py [pit] [paddock] [things]` (the karts are `kart()` in `tools/tln/blender/fk.py`); set down by `src/world/rpl/trackblend.js` | `bake/{pit,paddock,things}.bin`, `src/world/rpl/trackplan.json` |
| the word RAPLA wherever it stands on the map: gantries, van, flag, banner, culture centre, summer school, health centre (after Rapha's uppercase wordmark, Martin, 25 Dec 2026) | `tools/rpl/lettering.py`, then `tracks.py pit`, `tracks.py paddock` (each by itself: run together they draw their chances from one row and `pit.bin` comes out another) and `places.py kultuur`; on a painted canvas `raplaWord` | `tools/rpl/blender/rapla.ttf`, `src/world/rpl/lettering.js` |
| the same name by hand, as that brand signs with its other logo: on every flag by the track that has a name, and on every other name along the barrier before the benches (he, the same day) | the same tool (`HAND`: the ways of a round brush); in Blender `'Rapla'` in `rapla-hand.ttf`, on a canvas `raplaHand` | `tools/rpl/blender/rapla-hand.ttf`, `src/world/rpl/lettering.js` |
| the other 16 hand-made pieces | `node tools/tartu/forge-dump.mjs <dir> city=rapla at=places "q=fin=1"`, then `CITY=rapla <venv python> tools/tartu/blender/forge.py <dir>` | `bake/forge/` |

The python with Blender is a 3.13 venv with `pip install bpy==5.3.1 numpy scipy shapely pillow`. The painted fronts (health centre, bank,
Konsum, Selver ...) keep their paint and get Pärnu's Blender windows, doors, sills and gutters (`src/world/prn/frontfine.js`,
`src/world/townfine.js`).

## How a house gets its look

Martin, 23 Dec 2026, of Tartu's new houses with old carved casings, then of the others: "same approach could be done for other cities as well?
Check if you have mapillary or land board photos or just photo search and do your best?" In this order, the first that says something:

1. `looks.txt`: the 417 houses street photographs show, by eye. One newer than its kind can be (boards or plaster read on a house of 2015)
   keeps its colour and gets a new house's windows and doors.
2. `slant.json.gz`: the walls of the others read off the Land Board's slanted air photographs (`tools/tartu/slant/run.py cells 0 3 every`, then
   `pack`; flights of 2019 to 2024 by `FLIGHTS` in `frame.py`): the wall's colour, a second one, a new house's windows, and `g`, the colour of
   gables of boards over plastered or brick walls, as many houses of 1955 to 1990 have (`gable_of`; the program draws the boards).
   It goes before the colours sampled off street photographs (`walls.json`): of 264 houses with both, those were mostly a wall in the shade.
3. `ehr.json.gz`: the country's building register (`tools/tartu/ehr.py get`, `pack`): the walls' finish, the roofing, the year where it is sure.
   Graded on the 411 of (1) by hiding them: the wall's stuff right for 231, 185 without the register.
4. `plans.txt`: what the detail plans on rapla.ee ask of a street's new houses, and `ages.json.gz`: when a house first stood on the old maps.
5. Its neighbours, as before.

A house that looks wrong is a line in `looks.txt` and `houses.py <square>` again.

Pictures: `node tools/rpl/town-shots.mjs <dir> church square bridge …` (dev server, some 25 s a view; `PORT=`, `DPR=2`).

Worth knowing
- Two houses of one map square can have the same base number (6028 is the culture centre and a house at (−3088, 2276)): `walls` and
  `M.house` ask for a middle and a reach.
- A long house is hidden by several `hide` entries of `addHouseColours` (centre.js): an entry counts only where it is the nearest
  one with its base, and the colour survey's own may be nearer.
- The central square is warped in the real world too: its slabs lie on the map's own ground (`M.ground`), 5 cm over it, so a car
  drives on what is drawn. The pool is level with the slabs and a car drives through it; its water is a piece of the map's.
- The churchyard's wall is drawn on the line measured from the flight; a car meets the map's own line, up to 4 m off at the south end.

Last of all, after any new bake of the squares: `python3 tools/bake/street_bumps.py city=rpl` (no bump in a street's own ground, 26 Dec 2026; `tools/hel/README.md`, 15), then
`node tools/street-bumps-test.mjs city=rapla`: 69 places before, 12 after, nothing within 320 m of the two laps.

## Broken edges of tarmac (26 Dec 2026, `?fin=1`)

After a new bake of the streets, the kerbs or a place's own ground, dev server running: `node tools/roadside-dump.mjs rapla <dump.json>`, then
`python3 -I tools/bake/roadwear.py city=rpl dump=<dump.json>` (under a minute; `wear/` and `src/world/rpl/wearlist.json`).
An edge that lies wrong is mended in that tool, never in the game (its head says how they are found).
