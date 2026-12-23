# Rapla in Blender, behind `?city=rapla&fin=1`

Martin, 22 Dec 2026: "do the blender look for rapla city aswell", and of the tracks "rapla actually track wise is currently pretty
fine ... currently focus only on rapla city". So the town first; what stands round the two tracks followed on 23 Dec from his picks of a list. Neither lap
meets anything else than before (`node tools/toome-parity.mjs lap=kart` and `lap=sm`). `RPL_PREVIEW` in `src/city.js`;
`&rplrev=0` takes it off again. A plain Rapla page asks for none of these files.

The tools are the other cities', told by `CITY=rapla` (its branch in `tools/tartu/frame.py`). `TT=<folder>` is where the sources lie
(OpenStreetMap, the building register, the Land Board's low flight of 2021: addresses in `tools/tartu/README.md`).

| What | Tool | File |
| --- | --- | --- |
| 3,900 houses, each a recipe | `CITY=rapla TT=… python tools/tartu/houses.py`; colours read off street photos in `tools/rpl/looks.txt` (417, `x z kind storeys wall …`) | `public/data/rpl/town/houses/` |
| 34 km of pavements and kerbs, each point's height measured | `tools/tartu/kerbs.py` → `tools/rpl/kerbs.npz`, then `tools/tartu/walks.py`; `node tools/tartu/walks-test.mjs city=rapla` | `public/data/rpl/town/walks.bin` |
| 44 km of garden fences and hedges | `CITY=rapla python tools/prn/yards.py lines …`, `write` | `tools/prn/town/rapla-yards.bin`, cut into `public/data/rpl/green/` |
| what the land is, for the plants | `CITY=rapla python tools/prn/greens_zones.py` | `tools/prn/town/rapla-greens.bin`, cut into the same (`tools/prn/greensquares.py`) |
| the church, its yard's walls, the memorial | `tools/rpl/blender/landmarks.py --file kirik --samples 48`; set down by `src/world/tartu/landmarks.js`, where: `src/world/rpl/marks.js` | `bake/lm-kirik.bin` |
| the culture centre, the central square, the stone bridge, the railway station | `tools/rpl/blender/places.py [kultuur] [valjak] [sild] [jaam]` (Tallinn's kit, `tools/tln/blender`); set down by `src/world/tln/remaster.js` | `bake/<name>.bin`, `src/world/rpl/remaster.json` |
| what stands round KART and SUPERMOTO: paddock, pit lane, gantries, bikes, bales, stones, bulbs, birds, the bridge's fittings (no people anywhere: Martin) | `tools/rpl/blender/tracks.py [pit] [paddock] [things]` (the karts are `kart()` in `tools/tln/blender/fk.py`); set down by `src/world/rpl/trackblend.js` | `bake/{pit,paddock,things}.bin`, `src/world/rpl/trackplan.json` |
| the other 16 hand-made pieces | `node tools/tartu/forge-dump.mjs <dir> city=rapla at=places "q=fin=1"`, then `CITY=rapla <venv python> tools/tartu/blender/forge.py <dir>` | `bake/forge/` |

The python with Blender is a 3.13 venv with `pip install bpy==5.3.1 numpy scipy shapely pillow`. The painted fronts (health centre, bank,
Konsum, Selver ...) keep their paint and get Pärnu's Blender windows, doors, sills and gutters (`src/world/prn/frontfine.js`,
`src/world/townfine.js`).

Pictures: `node tools/rpl/town-shots.mjs <dir> church square bridge …` (dev server, some 25 s a view; `PORT=`, `DPR=2`).

Worth knowing
- Two houses of one map square can have the same base number (6028 is the culture centre and a house at (−3088, 2276)): `walls` and
  `M.house` ask for a middle and a reach.
- A long house is hidden by several `hide` entries of `addHouseColours` (centre.js): an entry counts only where it is the nearest
  one with its base, and the colour survey's own may be nearer.
- The central square is warped in the real world too: its slabs lie on the map's own ground (`M.ground`), 5 cm over it, so a car
  drives on what is drawn. The pool is level with the slabs and a car drives through it; its water is a piece of the map's.
- The churchyard's wall is drawn on the line measured from the flight; a car meets the map's own line, up to 4 m off at the south end.
