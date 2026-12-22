# Tallinn in Blender (22 Dec 2026, behind `?city=tallinn&fin=1`)

What shows only there asks `TLN_PREVIEW` (`src/city.js`); `&blender=0` takes it off again for a comparison.

Blender runs without a window: `pip install bpy==5.3.1` in a Python 3.13 environment, then `python tools/tln/blender/<file>.py`,
a minute or less each. The same recipe gives the same file.

| file | writes | what |
| --- | --- | --- |
| `blender/parts.py` | | the tool set: `Kit` (faces, boxes, bars, tubes, lathed shapes, any Blender object), `shade` (the dark where shapes meet, kept in the corners' colours), `facade` (a wall with real openings), `write` |
| `blender/tiles.py [kind ...]` | `public/data/tiles/<kind>.jpg` | eleven tiling pictures of modelled stones, bricks, tiles and boards; metres a tile in `src/world/tiles.js` and `GRAIN` in parts.py (keep the two alike) |
| `blender/things.py` | `public/data/tln/bake/things.bin` | furniture many places share: benches, picnic tables, bins, boulders, a basketball hoop, table tennis, an old lamp post, a notice board |
| `blender/velodrome.py` | `.../velodrome.bin` | the velodrome's stands, main building, tunnels, goals, benches, masts. `velo-tunnels.json` is the tunnels' and the ground's own lines, written by `node tools/tln/velo-profile.mjs` from the running game: run that first when `velodroom.js` changes them |
| `blender/start.py` | `.../start.bin` | the kiosk shelter and the curved wall by the laps' start |

In the game: `src/world/tln/bake.js` (`askBake` early, `yield* bakedModels(name)` in a queued job, then `bakedMesh` for one of a
thing and `bakedCopies` for many), `src/world/tiles.js` (`tiled(material, kind)`), and what sets the velodrome's and the start's
models down, `src/world/tln/veloblend.js`.

Looking at a model by itself: `tools/bakelab.html?name=start&models=shelter` on the dev server.

Checks: `node tools/tln-parity.mjs` (nothing a car meets differs), `node tools/drawn-lap.cjs "q=city=tallinn&fin=1" route=velo`
(nothing made or sent inside a drawing), `node tools/pirita-audit.cjs lap=velo q=fin=1` and `lap=kose` (nothing built on a lap),
`node tools/phone-lap-memory.cjs track=kose q=fin=1` (an iPhone's memory).
