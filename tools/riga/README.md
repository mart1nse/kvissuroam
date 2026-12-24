# Riga, the seventh city and the first of Latvia, hidden behind `?riga=1` (from 24 Dec 2026)

Martin, 24 Dec 2026: "lets broaden the map. Lets build Riga! New country and new city. Lets put it under riga=1. go for full realism with blender in terms again of facades,
colors, shapes, greenery, pavement ttypes, kerbstones and sidewalks, signage, etc. Main gas stations stores. Add 5 POI points and detail them highly. Lets gor for a bit of an
artsy vaporwave look. Woudl liek to see llight falling through the trees in a dramatic way, so perhaps some hazyenss, fogginess, but not too drastic. Not too dark. Still keep
realism". And: "make sure that plaster is not too dirty looking" (first typed "player"). The Bikernieki circuit is a thread of its own (`track.json` its ground, where the city sets nothing down);
this folder is the city. `?riga=1&city=riga`; `&blender=0` the plain map. No other page knows of it.

**Frame** (`common.py`): x = E - 506000, z = 312000 - N, y = height over the sea (LAS-2000.5), from LKS-92 / Latvia TM (EPSG:3059). 514 squares of 640 m from (-800, -800) round
`outline.json` (his pink line on a map, 170 km2). Files in `public/data/riga/`, code in `src/world/riga/` and `src/cities/riga.js`. Much of the code is Helsinki's and
Tallinn's, which reads the page's own city: marks (`src/world/placeplan.js`), quays, rails, platforms, pavements, recipe houses, fences, plants.

## Where it comes from (all open; `fetch.py` and `register.py` bring it into `RIGA_SRC`, never into the repository)

| what | from | licence |
|---|---|---|
| ground, trees, bridges, kerbs, roofs: the laser scan, 5 to 7 points a square metre, flown 2015 to 2018, 258 sheets | Latvian Geospatial Information Agency (LGIA), s3.storage.pub.lvdc.gov.lv | CC0 |
| air photo, true colour and infrared, 0.25 m | LGIA, the same place | CC0 |
| 3D houses with their real roofs, 58 neighbourhoods | Riga City, GEO RIGA (LOD2), data.gov.lv | CC BY 4.0 |
| every building's year, storeys, use, what its walls and roof are of | the State Land Service's land register, data.gov.lv | CC BY 4.0 |
| old trees with their kinds | Riga City, data.gov.lv | CC BY 4.0 |
| streets, lanes, surfaces, paths, shops, lamps, benches, rails, fences | OpenStreetMap (`osm.py`) | ODbL |
| wall colours | Mapillary street photographs, read by `tools/tartu/seen.py` and never kept | CC BY-SA |

## In order (`export RIGA_SRC=...` first; python3 -I)

1. `fetch.py`, `register.py`, `osm.py`; `roads.py` (the streets' net), `scan.py` (some 15 min: ground, plants' tops, bridges' points out of the scan).
2. `widths.py` (each street's own width and the height of its kerbs, off the scan's step at its edges), then `ground.py` (4 min): ground levelled under the streets, 394 bridges at the scan's heights,
   a brook that falls down a slope in small pools (`BROOKS`; `brook.py` puts it into squares baked before).
3. `houses0.py`, `street.py`, `bake.py` (3 s a square: `sec`, `ortho`, `bm`), `lod2.py` and `roofs.py` (houses with their real roofs into the squares), `vectors.py`,
   `node tools/bake/ortho-ktx2.mjs public/data/riga/ortho`, `python3 tools/bake/overview-small.py public/data/riga/ortho`.
4. `pave.py` (kerbs and pavements), `looks.py` and `CITY=riga TT=$RIGA_SRC/tt python3 tools/tartu/houses.py` (a recipe a house).
5. `bake.py --standing` (what stops a car, once `roofs.py` has said which houses of the register stand no longer).
6. What covers the ground, stands and grows, each with its own tools and its own "run again": `parts/fronts.md` (the houses' fronts and colours),
   `parts/ground-and-green.md`, `parts/streets.md` (street things, shops, fuel stations, stores, parked cars), `parts/rails.md` (rails, stations, quays, boats, bridges).
After ANY new bake of squares: 3 (roofs), 4, 5 and 6 again for them; and the Bikernieki thread's own ground tool where one of 12_-3, 12_-2, 13_-3, 13_-2, 13_-1 was written.

## Landmarks in Blender (`blender/*.py`)

As Helsinki's (`tools/hel/README.md`): `blender/riga.py` is that kit with Riga's lists. `see.py` brings street photographs of a place to look at, `measure.py` draws the scan and the
city's 3D model with a metre grid, `lab.mjs` shows a model alone, `CITY=riga node tools/hel/shots.mjs` the place in the game, `CITY=riga node tools/hel/marks-test.mjs only=...` drives at it (`drives/`).

## The look

The sky, clouds and trees built for Helsinki (`FIN_LOOK`), opening with a sky of Riga's own, ROSE (`src/sky/styles.js`): light, lilac over rose and peach. The towns' look with a lighter fog and
fresher colours (`RIGA` under `LOOK_OPTS` in `src/main.js`). Plaster is clean: `RIGA_CLEAN` in
`src/world/tartu/houses.js` for the recipe houses, the grain `render` for `plaster` in `src/world/tln/bake.js` for the landmarks.
