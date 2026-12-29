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
   `parts/ground-and-green.md`, `parts/flowers.md` (after a bake of the squares `bloom.py`, after `pave.py` `repave.py`, then `overpave.py` (the squares' stone over the pavements; after every bake of a square too), after `green.py` `unfence.py`), `parts/streets.md` (street things, shops, fuel stations, stores, parked cars), `parts/rails.md` (rails, stations, quays, boats, bridges).
7. Last, `node tools/roadside-dump.mjs riga /tmp/riga.json` and `python3 tools/bake/roadside.py city=riga /tmp/riga.json`: lamps, signs, stops and the poles of the trams' wires that stand on a road as it is
   drawn go to its side (182 poles between the lanes of a street with trams in its middle stay); then `underdecks.py check`.
8. First no pit in the paving: `python3 tools/riga/pits.py` (a minute; its head says why). No bump in a street's own ground, the very last (26 Dec 2026; Martin: "yes fix riga aswell"): `python3 tools/bake/street_bumps.py city=riga` (a minute and a half; `tools/hel/README.md`, 15), then
   `node tools/street-bumps-test.mjs city=riga` (half a minute): 1,644 places before, 254 after, most of those a street or a ramp drawn over the wall beside it. The circuit's squares and `track.json` are held.
   The rails of `public/data/riga/lines.json` go with the ground by the tool itself; after it `node tools/riga/lines-test.mjs`. To do it anew: `git checkout -q HEAD -- public/data/riga/sec public/data/riga/lines.json` first.
9. The bank between two streets side by side at two heights out of the lower one's lane (27 Dec 2026; Martin: "do extensive testing on all latvia"): `python3 tools/bake/lane_banks.py city=riga` (seconds, after 8;
   its four places are a list in it). `node tools/street-drive-test.mjs city=riga only=named list` finds such places: the 190E through the game's own physics along every named street both ways, 2,200 km,
   some 12 minutes in four processes (`at=x,z,20` a place again). What it tells inside the outline now: the archways under houses, closed in the game (Vidrižu, Pīlādžu, Kalēju, Konventa sēta, Ūdensvada,
   Mednieku, Zaķu iela), lanes a tree or a shed narrows, and one hop of half a second where Lubānas iela's lower lane brushes the foot of its own bridge.
10. How worn the streets are (26 Dec 2026): `python3 -I tools/bake/roadwear.py city=riga src=<downloads>` (a minute; `wear/`, `src/world/riga/wearlist.json`), after any change to the streets, their lines
   or their kerbs. All out of OpenStreetMap (ODbL): street class, lights, bus stops. CLAUDE.md, "Worn streets"; the water in the tracks comes with the look's `rain`.

After ANY new bake of squares: 3 (roofs), 4, 5, 6 and 8 again for them; and the Bikernieki thread's own ground tool where one of 12_-3, 12_-2, 13_-3, 13_-2, 13_-1 was written.

## Landmarks in Blender (`blender/*.py`)

As Helsinki's (`tools/hel/README.md`): `blender/riga.py` is that kit with Riga's lists. `see.py` brings street photographs of a place to look at, `measure.py` draws the scan and the
city's 3D model with a metre grid, `lab.mjs` shows a model alone, `CITY=riga node tools/hel/shots.mjs` the place in the game, `CITY=riga node tools/hel/marks-test.mjs only=...` drives at it (`drives/`).

The five map stars and what stands round them (each `.py` a page `public/data/riga/bake/<name>.bin`; what a car meets of it is in `src/world/riga/plan.json`, the map's houses it takes away in `remaster.json`):
- **House of the Blackheads**: `melngalvji`, `ratslaukums` (with `ratusnams`, `okupacija`, `laukums`), St Peter's `petera`, the cathedral and its square `doms`, `domalaukums`.
- **Freedom Monument**: `brivibas` (its mass is the city's own 3D model's, `brivibas.npz`), `bastejkalns` (the canal's gardens), `opera`.
- **Central Market**: `tirgus1` to `tirgus6` (all five halls can be driven through), the warehouses beside it `spikeri` to `spikeri5`.
- **National Library**: `biblioteka` with `biblioteka_square`.
- **The Old Town**: the Cat House `kakunams`, the Three Brothers `trisbrali`, the Swedish Gate `zviedruvarti` (on `oldhouse`), and all that hangs and stands in its lanes: `parts/oldtown.md`.
- **The flower market** `ziedi` and **the Kalnciema quarter** `kalnciema`, and with them the wooden houses' carved parts, the chestnuts and lilacs in bloom and their petals: `parts/flowers.md`.
- **Alberta iela**: `alberta1` to `alberta5`, `elizabetes`; their ornament is `jugend.py`, for any front of the kit.
And the skyline: `stacija`, `akademija`, `katedrale`, `gertrude`, `jana`, `latvija`, `saulesakmens`, `ztowers`, `tvtornis`; the river's bridges `vansu`, `akmens`, `dzelzcels`, `salu`, `dienvidu`
(on the decks of `vectors.json`: bake them and `bastejkalns` again after ANY new `vectors.json`, a minute in all).
Shared: `skykit`, `brickwork`, `squarekit`, `greenkit`, `warekit`, `tirguskit`, `bridgekit`, `statue` and `figurines` (carved and cast figures out of fields of distances), `citypave` (other stone on a stretch of the city's
pavements, asked by the recipe, so that two layers never lie in one place).
Learned: a landmark whose map house is on `walls.json`'s list or under a recipe house keeps that one inside it unless `remaster.json` hides both (`hidden.py` says what is not found);
light stone wants a colour a third darker than the photograph's (the evening's light is strong, or it bleaches to snow); figures and masks want their contact shade held (`parts.hold`).

## Landmarks one drives into (`blender/*in.py`)

Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan etc." Eight in Riga, on the
kit all cities have (`tools/tartu/README.md`, "The same in another city"). `blender/inside.py` is that kit with Riga's own: vaults on pillars, pews, an altar, an organ, stalls, chandeliers. What a car meets is
in `src/world/riga/halls/<name>.json`, the list in `src/world/riga/halls.js`. Their outsides are the recipes from before, with the doorways left open there (no leaves, no wall across them).
All of them were made again after photographs the same day ("would you be able to do a realism update to all the insides you are building or alreaedy built, use whatever tools needed to get photos or layouts").
Each recipe's head says what it was made after; the photographs were looked at only, none is in the repository.

| recipe | the place, its doors | known | guessed |
|---|---|---|---|
| `peterain` | St Peter's: the west portals | the plan's sizes, three aisles, the way round the choir with its chapels; brick, star vaults, altar, chairs, arms, the seven-armed candlestick after some 20 photographs | where each thing stands to the metre, the vaults' exact heights |
| `domsin` | the Cathedral: the west tower's door, the porch on the square | the plan of nave, aisles, chapels, transept, chancel and apse; white blocks, brick ribs, organ, pulpit, benches, glass after some 30 photographs | vault heights, how many benches |
| `melngalvjiin` | the Blackheads: the great door on the square, one on the side street | the doors and windows; the festival hall and the cabinet as the house's own photographs show them | where the rooms lie: no plan was found, the real festival hall is a floor higher |
| `operain` | the Opera: the portico, the garden side, the scene dock | the house's own technical figures (proscenium 12.45 by 9.90 m, stage 24.7 by 25.9, apron, pit) and floor plan (lobby, stairs, stalls, boxes), the hall after photographs | the lobby's walls and lamps, the dock as a gate; the way down the stalls' middle and the ramp over the pit are the game's own |
| `tirgusa`, `b`, `c`, `d`, `g` (`tirgusin`) | the Central Market's five halls, each by its ends | portals, roofs and steel; the meat hall after two round photographs, the food hall after 14 of its opening | how many stalls there are and where; the vegetable, fish and dairy halls' trades |
| `katedralein` | the Nativity Cathedral: the bell tower, the park, the esplanade | the outline and domes; paintings, icon screen, floor, galleries, lustres after 28 photographs | how deep the corner rooms are |
| `bibliotekain` | the National Library: the entrance, the terrace | the atrium of eight storeys, its galleries, the people's bookshelf, floor and walls after some 15 photographs | which end the books stand at, where desk, cloakroom and cafe are |
| `stacijain` | the Central Station: the hall's door, the one by the clock tower | both halls after three photographs: glass front, globes, slats and board, marble wall, floors, roof light | the passage and its shops, the hall's east end, the rooms' lengths |

A real door is some 1.9 m wide and a car as much, so every door here is 2.6 to 3 m.
- What is painted (icons, ornament, arms, book backs, goods, boards) is drawn by `blender/art.py` into two pictures all eight share (`public/data/tiles/rigaart.jpg`, `rigaware.jpg`); `art.json` says where each
  cell lies. In a recipe: `art(...)`, `artface(...)`, `band(...)`. A cell moved or added: run it, then EVERY recipe again. No saint is a copy of a real painting, no sign has a real firm's name.
- Their light is every city's (`tools/tartu/README.md`, "The light inside, and real floors": `QUICK=1` a draft of a minute, a full bake 5 to 20 each, one at a time, never a draft merged). Riga's own, in
  `inside.py`: what shines by itself (coloured glass, a globe, a skylight) is on the list `GLOW` and lights the room by its picture's mean colour; `halls.LAMP` is a recipe's colour of light; a vault's webs carry
  their light in their corners and `calm_` evens it (a corner that lies in a rib or a wall is asked at night there: dark patches between the ribs). A new maker of vaults takes `@web_` or puts each web on `WEBS`.
  `planes_` parts sheets that lie some millimetres before one another (goods on a shelf, a sign's face on its board), or they share one place in the picture and come out black; a part whose bends are all flat
  (a roof of boards) goes on the list `FLAT`. `apart_` leaves out a face that later ones cover whole and sets one laid over another in its own plane a centimetre forward (they flickered). A draft hides black sheets: look at each hall again after its full bake.
- A shell with gaps shows the sky as grey-blue wedges high up: look up from every corner of a new hall. `lunette` closes a vault's open end, `swept(..., edge=...)` a way round a choir.
- `inside.py` lowers the map's ground under each hall (`H.dig`): the squares' ground, and the station's embankment, stood up through the floors. A new one looks at that first.
- `CITY=riga <venv python> tools/riga/blender/<name>in.py` makes one (and the outside's own recipe after a changed doorway; the market `tirgusin.py [a b c d g]`); then `node tools/tartu/malls-test.mjs
  city=riga [name] [only=drives|walls|touch]`, `CITY=riga node tools/hel/marks-test.mjs only=<name>`, `node tools/coplanar.mjs public/data/riga/bake/halls`, `node tools/freeze-profile.cjs route=rigahalls |
  rigakate | rigabib "q=city=riga&riga=1"` (and `touch`), `prn-phone-memory.cjs city=riga`.

## Where car people meet (`blender/cars_*.py`)

Martin, 24 Dec 2026: "Oh and car underground culture hotspots too". Helsinki's way (`tools/hel/README.md`, the section of the same name: the kit, the limits, the legends), ten recipes and one row of cars.
Most are real places where public sources tell of such a day; what a source does not say is made up. No people, no real firm's, club's or person's name, no badge, every plate with a number that begins with 0.
Each has a star on the map (`PLACES` in `src/world/riga/world.js`).

| recipe | the place | what is told of it | made up |
|---|---|---|---|
| `cars_mols` | the open car park of the shopping centre at Krasta iela 46, by the river | motorcyclists open their season there in April (2017, 2018: some thousands); an open-air car show with a fenced drift course at the end of August 2025 | both on one day, a tenth of the size, the course's shape, words, cars |
| `cars_akropole` | the mall's car park, Latgales iela 257 | the tuned cars' weekly night of autumn 2019, 22:00 to 01:00: 40 cars at first, over 900 at last, judges with a TOP 50 | where on the car park, the portal, every name on the board, cars |
| `cars_lucavsala` | the end of Lucavsalas iela, where the bus turns | cars sliding there at night without leave, spring 2026 | the container, the mast, words, cars |
| `cars_patilts` | under Salu tilts on Lucavsala's north tip | nothing: the hangout is invented, only the place is real | all of it |
| `cars_garazas` | a lane of the garage cooperative between Krasta iela and the Daugava | an article of 2024 on the life between the rows: pits, sofas, games, cats | numbers, colours, sign, whose things and cars |
| `cars_arena` | the car park before the big arena, Skanstes iela | the Japanese cars' owners opened their season there on 22 May 2022, over 150 cars | words, flags, lanterns, blossom, cars |
| `cars_kipsala` | the open ground before the exhibition hall, Kipsala | the motor show every spring with prizes for tuned cars; stunt drivers outside it | words, prizes, posters, the ramp and the hoop, cars |
| `cars_muzejs` | the court beside the motor museum, Sergeja Eizensteina iela | a retro gathering of a hundred and more on 18 August 2018; cars over coffee on 12 September 2021, some 150; the Japanese cars' day that year | the start ramp, the filling station, words, cars |
| `cars_krastmala` | the parking bays and the green of 11. novembra krastmala | the motorcyclists' season ride ended there on 28 April 2018 with a stage and a concert | the stage's spot, its picture, words, motorcycles of no make |
| `cars_raf` | a yard off Duntes iela | a works on that street built bus bodies from 1949 and the round minibus from the end of the fifties; the square one came from Jelgava from 1976 | that it stands here (whether the yard's house was one of the halls is not known), the painting shop, the stop, words |
| no recipe: `kongress` in `src/world/riga/meets.js` | the paved square before the congress house | the old cars' parade shows itself there in the summer | which seven cars |

- A recipe is a few dozen lines on `tools/hel/blender/carlife.py` with `blender/carkit.py` (pens, arches, loudspeaker boots, sofas, the board game, planted tyres) or `blender/meetkit.py` (a stage, blossom,
  lanterns, easels, posters, enamel plates). `<Blender python> tools/riga/blender/cars_<place>.py` (some 5 s) writes the bake and the place's lines in `remaster.json`, `plan.json` and `meets.json`, never
  to be edited by hand; then `python3 -I tools/riga/cars.py tidy`, or a street car stands in it. After a new `ground.py` or `vectors.json` near one: bake it again, its things stand on the ground of then
  (`cars_patilts` first of all: its neon hangs under the bridge's deck).
- Limits a place: 45 thousand triangles, 700 KB, 25 cars (`cars_arena` and `cars_kipsala` are full: something goes out for whatever comes in), nothing within the circuit's ground (`track.json` and 8 m round it).
- Light on the ground is added light and Riga's ground is pale: a pool of over 0.2 (`L.pool`), a mast of over 0.05 (`L.flood`) burns out to white. Engine headers in a skin colour read as a hand, round globes as heads.
- A car that shows a real badge or shield is left out (the Accord's own, the Delta's grille), and what a bus is called is not written over it.
- Ways in that are not plain from the map: to `cars_raf` from Vitolu iela by the second lane (the first runs through a passage of the long house, which is closed in the game); to `cars_patilts` by the way along
  the bank of Salu tilts, past the parked rows and round their end.
- The bays, the way in and every solid are driven at: `CITY=riga node tools/hel/marks-test.mjs only=cars_<place>` (`drives/cars_*.json`; one of them starts at the map's star). The freeze routes `rigacars`,
  and `rigacentre`, pass most of them.

## The look

The sky, clouds and trees built for Helsinki (`FIN_LOOK`), opening with the theme AFTER RAIN since 26 Dec 2026 (Martin: "Riga sky to after rain default"; `SKY_FIRST` in `src/cities/riga.js`). ROSE, the sky before it
(`src/sky/styles.js`; `&sky=rose`), is light, lilac over rose and peach. The towns' look with a lighter fog and
fresher colours (`RIGA` under `LOOK_OPTS` in `src/main.js`). Plaster is clean: `RIGA_CLEAN` in
`src/world/tartu/houses.js` for the recipe houses, the grain `render` for `plaster` in `src/world/tln/bake.js` for the landmarks.
Five themes beside ROSE (Martin, 25 Dec 2026), with `?tune=1` by the SKY pill, the RIGA THEME slider or the address: `&sky=baltic+amber` (a low honey sun, long
shadows), `white+night` (lilac over mint, the lamps on), `jugendstil` (cream, sage and dusty gold), `after+rain` (wet streets under a pink sky), `riga+86` (faded film, teal
shadows). `after+rain` has wet streets with a mirror of their own, streaks under the lamps, puddles, leaves, lit rooms and a rainbow (`CLAUDE.md`, "And AFTER RAIN"). Each is one entry of `STYLES` in `src/sky/styles.js`: its colours, and in `look` the sliders' values that go with it.
What drifts, steams and shines (Martin, 26 Dec 2026) is `src/world/riga/ambience.js`; `CLAUDE.md`, "What drifts, steams and shines there", says how the parts hang together. Its one tool is `covers.py`: the
manhole covers and drains of the whole city into `public/data/riga/covers/<square>.bin`, those that street photographs show (Mapillary's own finds) and, along streets nobody photographed, by rule: one each 26 m,
each 14 m in a lane. Run it after a new bake of the streets, then `python3 tools/north/covers-paved.py riga`, which takes those on gravel, in parks and most of those outside the town off.
