# Finland: the Ahvenisto circuit and Hämeenlinna (behind `?fin=1`)

The fifth city, the first outside Estonia. Its data is the National Land Survey of Finland's (Maanmittauslaitos) open
data, CC BY 4.0: the orthophoto of 2026, the open laser scans of 2020 and 2026 (0.5 points a square metre), the
Topographic Database of 2025. Frame EPSG:3067 (ETRS-TM35FIN), heights N2000. The game's frame for it:
x = E - 360365, z = 6765950 - N, y = H - 100 (`tools/bake/config.py`, CITY `hameenlinna`). Credit in every shipped
`meta.json` (`attribution`), with the years; the data is modified (gridded, tiled, toned, the track fitted).

The source pack (rasters, point clouds, geopackages, reference photographs) is never in the repository or in `public/`:
unzip it outside and point `FIN_SRC` at it. Nothing is taken from Google Street View, from videos or from gallery
photographs. No paid scan, no municipal map service.

In order, each a few seconds to four minutes:

    export FIN_SRC=/path/to/the/unzipped/pack
    python3 tools/fin/ahvenisto-edges.py /tmp/edges.json          # the lap's line and both edges, photo and scan
    python3 tools/fin/ahvenisto-ground.py /tmp/edges.json /tmp/track.json   # heights, tilt, the crossing, the bends' table
    python3 tools/fin/ahvenisto-refit.py /tmp/track.json /tmp/orto         # both edges again from six years of photos (below)
    python3 tools/fin/ahvenisto-lines.py /tmp/track.json /tmp/edges2.json  # both edges from Martin's yellow lines (below)
    python3 tools/fin/ahvenisto-ground.py /tmp/edges2.json /tmp/track.json # the ground again for the new line
    python3 tools/fin/ahvenisto-lap.py /tmp/track.json            # src/race/ahvenisto.json, src/world/hml/ahvenisto-shape.json
    python3 tools/fin/ahvenisto-dress.py /tmp/track.json          # src/world/hml/ahvenisto-rails.json
    python3 tools/fin/bake.py /tmp/track.json public/data/hml     # the map squares
    python3 tools/fin/ahvenisto-tunnel.py                         # the lid over the access road's tunnel (vectors.json) out to the rails and the wall
    python3 tools/bake/under_decks.py public/data/hml             # the photo under the bridges, their tops (below)
    python3 tools/fin/ahvenisto-aprons.py                         # the stadium's tarmac drawn anew, none on a bank (below)
    python3 tools/fin/ahvenisto-drift.py                          # the drift layout, its tarmac in the map (last section)
    python3 tools/fin/ahvenisto-drift-ground.py                   # and its ground, out of the 2026 scan alone (last section)
    python3 tools/fin/ahvenisto-coverfoot.py                      # an even foot under the first corner's two covered walls (last section)
    python3 tools/fin/ahvenisto-photo.py                          # the lap's ground photo made a colour guide (below)
    python3 tools/fin/ahvenisto-earth.py                          # the banks' bare earth and the mown strips (last section)
    python3 tools/fin/ahvenisto-bridge.py                         # the bridge at its length, the ground under it open (last section)
    (cd tools/fin/blender && python life.py)                      # the bridge's model stands on that ground
    node tools/bake/ortho-ktx2.mjs public/data/hml/ortho          # the photos packed; sets ortho.ktx2 (bake.py clears it)
    python3 tools/bake/overview-small.py                          # the far ground's small first picture
    python3 tools/fin/ahvenisto-grass.py                          # the tall grass's colours, from the photo as it is now
    node tools/race/pace-geometric.mjs ahvenisto                  # worker/pace-ahvenisto.json; LAP_MIN = 1.3 x its lap
    node tools/ahvenisto-test.mjs                                 # dev server: the key, the ground, the crossing, two laps

The measured track (`track.json`, kept in the project's shared folder as `finland/ahvenisto-track.json`) is the one
source for all of them. `common.py` `crossing_widths` is where the widths the game uses are settled: the scan's edge
where crowns hide the photo's, and the roads' own widths carried across the bridge.

Rules that came out of the first stage:
- The lap is never scaled to a published length. The trace measures 2,817 m (the lap's middle line 2,825 m); the
  operator says 2,840 m. Public timing stays behind the key until that is settled on site data.
- The photo reads an edge short under overhanging crowns and long at the bridge (its shadow, its parapets); the scan's
  intensity reads 0.8 m narrow over the whole lap. Neither alone is the edge.
- The scans class the bridge's deck as ground: its returns are taken out before the ground is gridded.
- The bake cuts the lower road through under the bridge as a trench; `ahvenisto-bridge.py` puts the scans' own ground there.
  What stands under a deck stops cars as piers (they have a top), never as solids, which would stop a car up on the deck too.
- The rails of the wooded lap stood by a rule at first; since 23 Dec 2026 they stand where Martin's recordings of a real lap
  show one, their line from the air photo (`ahvenisto-dress.py`): each run says `wood` or `photo`.

## The edges from six years of air photos (20 Dec 2026)
`ahvenisto-refit.py` wants the circuit cut from every flight of orthophoto sheet M4131A as `rgb<year>.tif` in one scratch
folder (2010, 2015, 2018, 2020, 2023, 2026; National Land Survey of Finland, CC BY 4.0; 2026 is the pack's own rgb26):
`https://mirrors.nic.funet.fi/index/geodata/mml/orto/normal_color_3067/<flight>/<year>/M41/02m/1/M4131A.jp2` with
flight `mara_v_25000_50` for 2010, 2018 and 2023, `mavi_v_25000_50` for 2015, `smk_v_15000_50` for 2020 and 2026 (the
index of all sheets is `ortho_all.shp` there), each about 100 MB, cut with rasterio to E 359780..360680,
N 6765480..6766180. Scratch only: nothing of them ships. `ahvenisto-overlay.py` then draws the first reading in red and
the refit in cyan over the 2026 photo. The loop round the paddock (560 to 760 m) was repaved after 2023: there only
2026 speaks.

## The edges from Martin's lines (21 Dec 2026)
Martin drew both edges in yellow on the 2026 photo and said "You can use the yellow lines everywhere I think", and of the
loop round the small grass island in the paddock: "it goes straight through, the darker other loop is for drift". So the
lap now crosses the apron, and both edges are his lines (`ahvenisto-lines.json`, read off his picture, which is not kept
here). The stations' numbers changed: the wooded lap is `wood` in track.json and in ahvenisto-shape.json, and the pit
wall and the stand's rail are placed by their ends' coordinates (`ahvenisto-dress.py`). Lap 2,801.5 m on the middle
line, geometric pace 46.5 s, LAP_MIN 60.5 s.

## The ground round the pack (21 Dec 2026)
The game's squares round the circuit are now 3 x 3 (x and z from -800 to 1120, 1.92 km a side). `wide.py` makes a wider
copy of the pack in a scratch folder: the 2026 photo and infrared cut from sheet M4131A, the 2008 open scan (0.5 p, tiles
M4131A3 and A4, the only open scan there) as `lidar08.npz`, and the pack's Topographic Database with the sheet's features
that do not touch the pack's box added (FIDs from 90 000 000). Sources and paths are in its head. Then
`FIN_SRC=<that folder> python3 tools/fin/bake.py ...` and `ortho-ktx2.mjs` as before. Inside the pack nothing changes
(its 2020 and 2026 scans, its FIDs); outside it the 2008 scan gives the ground and the canopy, and a tree stands only
where the 2026 infrared still shows plants. The drivable outline ends 8 m inside the photo's box.

## The town centre, plain (21 Dec 2026)
The squares are 7 x 4 now (x from -800 to 3680, z from -800 to 1760): the circuit, the Ahvenisto side and Hämeenlinna's
centre to past the railway station. `wide.py` takes sheet M4131C's 2023 photo and infrared beside sheet A's 2026 ones (no
2026 flight over C; C brought to A's tone by each band's mean and spread 300 m either side of the seam at E 362 000), the
2008 scan's tiles C1 and C2 for the canopy and the houses' heights, and the Land Survey's 2 m elevation model (sheets A and
C) as the ground outside the pack: the 2008 scan's few ground points under a town drew bumps. It adds the database's
`VERSUH` to its rows: `bake.py` paints no road in a tunnel (-11: E12 under the centre) and makes a road on a bridge (1)
a deck from ground to ground with railings (38, the longest Paasikiventie's 171 m over Vanajavesi). Bake with
`FIN_SRC=<wide.py's folder>`, then `ortho-ktx2.mjs`. The houses are the game's plain blocks; the façades come next.
Martin's whole outline (some 47 km2) is wider still.

## Roads, lines and stone streets (21 Dec 2026)
Martin: "What about roads and white lines and tile roads". `bake.py` reads, when `FIN_DR` names it, Digiroad 2025 for
Kanta-Häme (Väylävirasto, CC BY 4.0; shapefiles at
`mirrors.nic.funet.fi/index/geodata/vayla/digiroad/2025/Digiroad_K/shp/KANTA-HAME/`, unzipped into that folder):
`DR_LEVEYS_K` gives a road its measured width where Digiroad's segments run along it within 4 m and 25 degrees for half
its length (2.5 to 16 m). Its 250 and 400 cm are bulk defaults, not measurements, and are skipped: mostly the main and
regional roads get a measured width, a town street keeps its class's. `wide.py` carries the database's `PAALLY`
(1 unpaved: such a street is gravel, `s` 2, no lines) and `YKSSUU` (one-way). The lines are Finland's: between opposing
traffic yellow at first (`yc`), and since the same afternoon all white (ChatGPT's review: Finland repainted its yellow
centre lines white by the end of May 2023; `yc` stays in `src/world/roads.js` for a road that should keep one), solid
edge lines (`edges`) on the main and regional roads 5.5 m and wider.
Zebras and stop lines are where street photos show them: `python3 tools/fin/mly-marks.py` asks Mapillary's map features
(graph.mapillary.com, the proxy signs in) in tiles over the map and keeps one mark in 6 m (`marks.json`, game metres);
`bake.py` lays each on the nearest paved driving street within its half width and 5 m (`extraBars`: a zebra's bars
0.5 m wide and 1 m apart across the road, 3 m long; a stop line from the centre to the kerb on the mark's side).
Stone: OpenStreetMap's surfaces were out of reach from here, so the stone streets were read in street photos:
Raatihuoneenkatu from the town hall along the market square and west as the walking street, and the square itself
(`STONE_STREET`, `STONE_SQUARE` in `bake.py`): the sett look (`s` 1, area `t` 2), no lines, no zebras.

## The circuit's tall grass (21 Dec 2026)
The lit tall grass of the look (`src/world/rpl/tallgrass.js`) stood along both edges of the lap until 24 Dec 2026. The verge is mown, so
its tufts were 3 cm high and showed as dark triangles beside the white line; the ground's own picture has the blades there now. The same
file still makes the reeds round the pond, and the banks' plants (`plants.js`) take the ground's colours from the same picture.
Its colours: `python3 tools/fin/ahvenisto-grass.py` writes `public/data/hml/ahvenisto-grass.jpg` (2 m a dot from the
game's own ground photo, the tarmac, kerbs, grey paths and the crowns' deep shade filled from the grass beside them). Run
it again after a new bake of the circuit's squares, a new lap or new kerbs.

## The realism run (21 Dec 2026)
Martin: "Do an additional realism run on ahvenisto and all its elements". Every element was looked at beside his reference
photos (never in the build) and the air photos:
- Rails in blue and white sections, the walls their 2 m blocks, posts galvanised (`POST`). (The wooded lap's were bare steel
  until the recordings of 23 Dec 2026 showed them painted all round.)
- The pit wall's catch fence has its mesh (one see-through sheet, Audru's material) and posts both ways, and tall lamp
  posts stand about every 24 m along the pit straight behind it, their heads over the wall (`lampAt`).
- The forest floor, scrub and young trees along the lap, as the other cities' laps (`src/world/trackwoods.js` area
  `ahvenisto`): `python3 tools/race/track-woods.py ahvenisto` after a new bake of the lap's squares.

## Bridges and underpasses (21 Dec 2026)
Martin: "check all the lessons learned from pärnu mainly but other cities aswell regarding over and underpasses. shaping,
paint on wrong layers, wideness etc etc. driving around showed some gaps and jumps". What was wrong and what does it now:
- The ground of the east half of the map (sheets C and LD) was not the elevation model's: `wide.py` cut sheets A and LB at
  the box's west edge, an odd metre, so their cells sat 1 m east of their places, off the lattice of C and LD, whose cells
  `bake.py` then lost; that ground was the nearest kept cell drawn out, up to 40 m off (decks stood on it, so it looked
  whole until a lower road met a bridge). `wide.py` cuts in whole cells now and `bake.py` stops if a cell is off the
  lattice. (`lidar08.npz` of an older wide pack can be mended without the rest of `wide.py`: its DEM step alone.)
- `bake.py` makes the bridges before it writes the squares: a deck's ends take the road's height 4 to 10 m out on its
  approach (the 2 m model falls off an abutment's face), the approach's ground is graded 18 m to meet the deck at its own
  slope, the ground under the deck's first 2.5 m stands just under it, and a road or path through a span runs under it at
  its own height outside (the model kept some short bridges as a bank).
- The roads on the bridges are in `vectors.json` as level 1 (`e` 1): their lines are drawn on the deck and nothing of them
  is painted on what runs under. Then `python3 tools/bake/under_decks.py public/data/hml` (as Tallinn's): the photo under
  each span over land painted again from the ground beside it, the span's top keeps its own picture, the ground under it
  no longer paved but under the roads below. Run it after `bake.py` and before `ortho-ktx2.mjs`.
- After any bake, last of all (24 Dec 2026; Martin: "also roads going smoothly onto bridge and back"): `sh tools/bake/bridges.sh hml`
  (`tools/hel/README.md`, 13): the usual step at a bridge's end 14.7 cm before, 1.7 after. The
  circuit's ground and its bridge are left as they are (`KEEP` in `bridge_ends.py`).
- And after that the bumps in the streets' own ground (26 Dec 2026): `python3 tools/bake/street_bumps.py city=hml` (half a minute; `tools/hel/README.md`, 15), then
  `node tools/street-bumps-test.mjs city=hameenlinna`: 347 places before, 12 after, the circuit and its rallycross untouched.
- Check: `node tools/overpass-test.mjs --drive city=hml` (207 places before, 78 after; the 4 m "obstacles" left
  are the map's own edge where a road leaves it) and `node tools/bridge-ends-test.mjs city=hml`.

## Signs, crossings, wear, pond, facades (21 Dec 2026, the realism review's rest)
- `signs.py` (run by `bake.py` when `FIN_DR` is set; or `python3 tools/fin/signs.py /tmp/fin/dr public/data/hml`): Digiroad's
  signs and signals into `props.json`. A sign point lies on its link's middle line at `SIJAINTI_M`; `LIIKSUUNTA` 4 serves the
  traffic along the link's digitised way, 3 against it (read off the data: speed signs' new limits and yield signs at link
  ends). Set on the right verge (half the Digiroad width + 1.2 m), facing the oncoming cars; two plates a post at most.
  The game's sign atlas paints Finland's yellow fields and its E1 crossing on a Hämeenlinna page; columns 14 to 16 are
  60, 70, 80 km/h there. Digiroad's crossings (SUOJATIE, E1 signs) add a zebra where the street photos found none within 8 m.
- `src/world/hml/ahvenisto-pond.json`: the pond inside the bend left of the lap (read off the 2026 photo; the scan has
  ground returns in its reeds, so the bake's water finder missed it). The bake makes it water, the lap's file its reeds.
- The tarmac's wear in `ahvenisto.js` (patches, crack seals, paler edges, braking rubber before sharp bends): seeded, not
  from a photo, one multiply mesh (Pirita's material).
- `src/world/hml/town.js`: Raatihuoneenkatu 11 (Skogster) with its banded upper floor and a copper-domed corner tower
  (`TOWERS`), and the register's timber houses built by 1935 painted as board-clad with white trim (`TIMBER_AT`).

## Pavements and the grass's litter (21 Dec 2026)
Martin: "Regular land needs perhaps some realism all over?", "Zigzaggy road edges in city, also on track", "Do you have
info on kerbs and sidewalks? All the area between houses is flat". Digiroad has walkway links along about a tenth of the
centre's streets and the Topographic Database no pavement areas, so `bake.py` reads the hard ground off the 2026 photo
(its `pavements` step, after the cutting's banks): grey and not green, or a house's shadow beside such ground, within 40 m
of a house, under no crown, off water, the railway and the circuit's pack; in the pack the photo-and-infrared `asph`. The
pieces (over 30 m2, rounded by a buffer out and in) are `areas` t 1 with the piece's own photo tone `c`, and the 1 m
surface grid is paved only inside them (the grid's own stepped cells were the aprons' zigzag). 10,466 pieces, 4.9 km2;
vectors.json 1.5 to 8.8 MB (Tallinn's is 10.9). The field litter covers the whole map's grass:
`python3 tools/race/driven-mask.py hameenlinna` (driven.png, a kept lawn towards the centre). Kerbs stay painted; no
raised pavements (the game has those only as hand-built `addBump`s).

## Realism run, 21 Dec 2026 (Martin: "a fresh realism run in ahvenisto ... think of next 10 ideas to increase realistic film quality look")
- bake.py: bare ground beside the circuit is grass within 8 m of the tarmac and earth past that, never gravel (it read as frost).
- ahvenisto-grass.py: sand-bright and blue dots filled from the grass beside them; run after the bake.
- terrain.js FIN_STREET: fewer and fainter mended patches on Finnish tarmac.
- ahvenisto.js: a soft shade band at the foot of every rail and wall (the wear mesh's multiply marks).
- look.js: `film` (grain shaped as film's) and `fringe` (a lens's colour fringe at the frame's edges), 0 everywhere but Finland's line (`film:1,fringe:0.5,grain:0.016`); sliders FILM GRAIN SHAPE and LENS FRINGE on ?tune=1.

## Shops, logos and fuel stations (22 Dec 2026, Martin: "look up more and more detailed pictures of facades, shop names and logos. Finland stores, gas stations details etc")
- OpenStreetMap is out of reach from here, so the shops are the street photos': Mapillary's map features of the kind
  `object--sign--store` over the map (868 in the squares), one detection a sign, each read off the photo that saw it
  largest (scratch contact sheets, not kept). `tools/fin/shops.json` is what they read: 230 businesses after the same
  text within 60 m is one, [x, z, text, brand, kind]. The photos are 2019 to 2023: a shop may have closed since.
- `python3 tools/fin/shops.py` hands them to `tools/realism/signs.py` (CITY=hameenlinna; a big store's rows within 160 m
  are one, and its building is looked for 45 m round) and `tools/realism/fuel.py`, then puts the canopies read off the
  air photo on the stations that have none (`CANOPY`). 204 boards on their buildings, 10 pylons.
- `src/world/signs.js`: styles 20 to 68 are Finland's brands in their colours (K-Market, K-Citymarket, K-Rauta,
  K-Supermarket, S-market, Sale, Tokmanni, R-kioski, OP, Säästöpankki, Teboil, ABC, Puuilo, Motonet, the banks,
  clinics, car makes), a small mark at the left where the brand has one (K's orange letter, S-market's tile, R-kioski's
  and OP's discs, the pharmacy's cross), and 67 a plain dark board for every other Finnish shop (not the Estonian
  towns' neon). `src/world/fuel.js` has Teboil's and ABC's kits, and paints only the kits a page's stations wear.
- Two stations' canopies (ABC Tiiriö, Aulangontie) are blocks in the map (the register's roofed areas are buildings
  there): their kit bands the block. Opening them up needs the bake to tell a canopy from a house.
- Teboil is winding down in 2026; what the two Teboil stations wear now is asked of ChatGPT (agents/to-chatgpt.md).
- ChatGPT's check of them (22 Dec 2026, agents/from-chatgpt.md): Hämeensaari's Teboil shut on 20 Nov 2025 and stands as
  a closed station (the `closed` kit: canopy and pumps, every board blank); Hätilä's stays Teboil Express while it is
  listed; St1 Tiiriö and two more Neste Express (Katsastusmiehentie 6, Liikekatu 1) placed by their addresses on
  Digiroad's links (`ENS_TALO_*` / `VIIM_TAL_*`) and the air photo; Delta is Hedin Automotive, Asko/Sotka's sign gone.

## Raised sidewalks, the pilot block (22 Dec 2026; ChatGPT's plan, Martin's coordinator: "go ahead with the pilot block")
- `src/world/hml/kerbwalk.js`: Palokunnankatu 7-14, both sides: a granite kerb 9 cm over the carriageway's edge (the
  bake's road half-width, 3 m), a 3.4 m walk behind it falling 1.5 % to the gutter, its back going into the ground; down
  to the street's level at both corners (the zebras) and to a 3 cm lip at the courtyard driveway on the north side.
  Look only: heights, surfaces and the car untouched, so a tyre can sink into it (`?kerbwalk=0` without). Shots
  `walkeye walklow walkkerb walkzebra walkdrive walktop`. Not yet: the corners' own curve round to the cross streets,
  the walk's back to the house wall (a seam shows where it goes into the ground), more streets.

## Blender bakes (stage one of the film-like pass, 22 Dec 2026)
ChatGPT's brief of 22 Dec (agents/from-chatgpt.md), Martin: "Target is to increase film like realism". Built in stages,
each behind its own switch and compared with the shipped look before it grows.
- `tools/fin/blender/build.py` runs Blender headless (`pip install bpy==5.3.1` in a Python 3.13 venv; 21 s here, 32
  Cycles samples, seed 42). It reads race control's and the garage row's outlines from `src/world/hml/paddock.js`
  (TOWER, GARAGES), models them in their own frames (doors in 0.25 m reveals, recessed glazing behind mullions, a deep
  roof fascia, the balcony on brackets, roller doors' slats at 75 mm, downpipes, framed windows), bakes 1.2 m ambient
  occlusion with the ground as an occluder, and writes `public/data/hml/bake/<name>.bin` (Int16 positions at 1/200 m,
  Int8 normals, sRGB colours, Uint16 bake UVs; pieces walls, metal, slats), `<name>-ao.png` (under a megapixel) and
  `manifest.json`. Not GLB: light-lint takes every GLB for a car body.
- The game loads them by default under `?fin=1` (`?finBake=0` the plain boxes) (`bakedBuilding` in paddock.js) in the circuit's job, in the same
  frames and feet as the boxes, so the footprints, heights and collisions are the shipped ones; any failure builds the
  boxes. A phone takes the shapes without the shade pictures.
- Figures (22 Dec): race control 1,058 triangles, 63 KB + 126 KB picture; garages 3,248 triangles, 195 KB + 458 KB
  picture (1024). Flown lap with the switch: 0 shader programs and 0 pictures inside a drawing.
- Stage two (22 Dec): the green hall, the south building and its two-storey block, one grandstand bay laid as copies.
- Stage three (22 Dec): the furniture's units (`FURNITURE`; `--furniture` bakes only them): a 2 m piece of the
  three-beam rail (130 triangles), a 3 m panel of the stadium's wall (three upright slabs in one colour, two holes each,
  as Martin's photos show it, 166), a tyre stack (400), a fence post, a lamp post, a marshal's post. The game lays runs
  as copies (`src/world/hml/furnkit.js` `layRun`: a section from the run's point at its start to the one at its end,
  stretched and pitched) and single things with `placeUnits`; PAINT faces (#ff00ff) take each copy's colour. Rails, wall
  and tyres are the fine shapes within 120 m, the plain ones beyond (`userData.beyond`, one sphere for both, the same
  section numbers so no colour changes). A phone keeps the plain shapes. The catch fence stands behind the wall.

- A rail bent out from its joint (30 Dec 2026, Martin: "take againb the regular barrier, and bend it out a touch from the junction"): `railcrash` and `railcrashl` (cars from the other side), 2 m of the rail as it stands
  everywhere, laid into a gap of the run (`gaps` of `layRun`) at each bump of `railSnags`. The end of one length has sprung out of the joint, as far as the bump does. No rust, patches, straps or torn steel. `--furniture railcrash railcrashl` bakes the two alone.

## The whole city's houses (22 Dec 2026, Martin: "go all in on the city aswell and start doing the whole city, use blender for immersion")
No model a house: every house keeps its real outline and gets its real roof, a kind of house drawn by one program, and
shared parts made once in Blender.
- `python tools/fin/houses.py 4` (20 s; numpy, shapely, mapbox_earcut, pyshp) rewrites only the houses of every map square
  (`public/data/hml/sec/*.kvs`), and can run again as it is; `DRY=1`, `ONLY=5_2` one square. Sources in `FIN_HOUSES`
  (/tmp/fin): the outlines of the topographic database, the building register's points (use, year, storeys, facade
  material), the 2008 laser scan. An outline is cut into rectangles; each gets the roof that fits the scan's points best
  (flat, gable, across, hip, one slope: 12,303 of 14,590 houses, median miss 0.17 m), its eaves' overhang, boards and
  chimney. A corner's `kind` byte holds the part in its low three bits (wall, roof, windows, trim, gable, door, balconies,
  shops) and the recipe over them (`RECIPES`: villa, rintamamiestalo, brick house, rendered block, element block...). The
  centre's houses that the register has wrong are in `LOOKS`. Run it again after a bake of the squares (`bake.py` writes the
  old plain boxes).
- `src/world/hml/houses.js` draws them: one program, a merged piece a square, windows in whole columns between a wall's own
  corners, set into the wall (worked out in the pixel). `columnsOf` and `cellOf` say where they are, for the program and the page.
- `tools/fin/blender/houseparts.py` (20 s) makes sixteen parts with their contact shade in one 512 px picture (porch, canopy,
  stair door, three balconies, gutter, downpipe in three pieces, ladder, chimney cap, window boards, awning, letter boxes,
  a step): `houseparts.bin`, 150 KB. `src/world/hml/houseparts.js` (`?houseparts=0`) sets them on the houses near the car, a
  piece of copies a kind filled again every 9 m driven in the work queue; each fades out by a screen pattern at its reach
  (45 to 210 m). Porches and steps stop a car. A phone takes doors, balconies and awnings, to 80 to 120 m, and no picture.
- `node tools/hml-street-shots.mjs <dir>` takes the streets.

### Houses built since 1990 as they are, or as the city asked for them (23 Dec 2026)
Martin, of Tartu's new districts: "can you check perhaps detailplaneerings ... and let that guide the architecture?", then
"same approach could be done for other cities as well? Check if you have mapillary or land board photos or just photo search
and do your best?". 2,925 of the 14,590 houses; which rule each of them follows, the first that has an answer (`styles` in houses.py):
1. What a street photograph shows: `looks.txt`, 373 houses read by eye (walls, colour, window frames, second colour), and the
   houses the same company built beside them the same year. A house that is wrong is a line there, then houses.py again.
2. Its district's building guide (rakentamistapaohje), read as PDFs on the city's own site: `plans.txt`, a box, the roof and
   the paints a guide asks for, its address beside it. 350 houses in Sampo III and Hirsimäki, Äikäälä, Honkarinne, Hätilä,
   Keinusaari II and Asemantausta. A new guide is a block there.
3. A photographed house of the same use, wall material and years (the building register has all three), and where a photograph
   gave only a colour (`house-colours.json`), the likest of those, drawn towards it.
Seven new kinds in the houses' program carry them: level and upright boards, render and brick, with white casings or slim dark
frames; a second colour in fields or on the upper floor (`TWO`). Colours are calmed for the evening's light (`paint`, `pale`):
its shade makes a graphite wall navy and a light blue one strong.
- `roofs.txt` (`roofs.py`): 1,379 houses are newer than the 2008 scan; the air photo's lit and shaded roof halves say which of
  them have one slope or the ridge across (163; right for 71 and 75 of 100 on roofs the scan knows). The rest take the guide's roof, or a ridge.
- The scan saw the wood's crowns over some 460 sheds and small houses, which stood as towers of up to 24 m: `scanned` throws such returns out.
- In order, on an empty scratch folder: the topographic sheets, `register.py`, `scan.py`, `houses.py` (`DRY=1`), `roofs.py`,
  `houses.py`; and for more readings by eye `fronts.py`, which cuts each new house out of the street photographs (kept in the scratch folder, never here).

## The city's kerbs and walks (22 Dec 2026)
Martin: "city kerbs also should actually impact car so that it drives actually over them". No open data has the walks, so
where they are is learnt from the streets that photographs show:
- `tools/fin/walk-photos.py` (needs access to graph.mapillary.com; its answers are kept in the scratch folder) reads
  Mapillary's own marks of road, kerb and sidewalk in photos of 2020 and later, stretch by stretch of 16 m and side by side
  of the street -> `tools/fin/walk-photos.json` (1,496 stretches; marks only, no photo).
- `python tools/fin/walks.py` (a minute; numpy, scipy, shapely, scikit-learn) learns from those stretches what a street
  with a walk or a kerb looks like (its class, width, houses, the hard ground beside it in the air photo; right in 0.89 and
  0.87 by the area under the curve on streets it had not seen), a photo's own word standing over the guess, and lays them:
  131 km of walks and 29 km of kerbs with grass behind, round the corners, lowered at zebras, drives and foot ways
  -> `public/data/hml/walks.bin` (229 KB; the format is in the tool's head). `AT='x,z,r;...' PNG=<dir>` draws places over the
  air photo to check. Not on the circuit, a deck or the Palokunnankatu block (`src/world/hml/kerbwalk.js`).
- `src/world/hml/walks.js` draws them (one mesh a 160 m square within 230 m, a phone's 120, built in the work queue; one
  painted picture of granite, slabs and asphalt for all) and lifts the ground under the wheels by them (`world.addBump`:
  12 cm of kerb, the walk behind it). The painted white kerb lines are off in this city (`roadtex.js`). `?walks=0` without.
- `node tools/hml-walks-test.mjs` (dev server, 70 s): kerbs stand 12 cm up, zebras are low, a car drives up on them, the
  drawn walk lies where the wheels roll, squares go behind the car.
- The ground between the houses: the 2026 photo's black tree crowns and blue shadows are read as lawn or hard ground from
  their colours in the ground's own program (`FIN_STREET` in `src/world/terrain.js`; one read of the photo's coarse level),
  a third of the photo's own look kept; not round the circuit.

## Its street furniture (22 Dec 2026)
- `python tools/fin/furniture.py fetch` (2 minutes, needs graph.mapillary.com) asks Mapillary's map features where its
  photographs show street lamps, wooden poles, letter boxes, bins, benches and cabinets -> `tools/fin/furniture-marks.json`
  (positions only). `python tools/fin/furniture.py` (9 s; after `signs.py` and `walks.py`, whose lines it stands them by) lays
  them into `public/data/hml/props.json`: 3,500 lamps, 690 poles, 430 letter boxes, 1,120 bins, 290 benches, 850 cabinets, and
  2,400 lamps by rule (one side, every 38 m) on the streets nobody photographed. Each is moved to where it can stand: off the
  carriageways, clear of the houses, at the kerb or behind the walk. It can run again as it is; the signs stay.
- They are the game's own props (`src/world/props.js`: kinds 60 to 63 are the wooden pole with a lamp, two letter boxes, a row
  of five, a pair of wheelie bins), so the car knocks them over. The lamps' light on the ground is laid over its slope (`drape`).
- The gutter along the raised kerbs, and no grass on the tarmac there: `world.kerbLines` painted into the road picture's green
  (`roadtex.js`), read by `FIN_STREET` in the ground's program.

## The lap's ground: tarmac where it is, the photo a guide (22 Dec 2026)
Martin: "ahvenisto map layer that is taken from ortho has a lot painted in shades on the photo itself ... i think we should
remove the darkess from the map layer", "in some places the asphalt "is running down the hill"", and "lets perhaps use the
ortophoto more of an indication of what is there, but add some more realistic layering on it".
- `ahvenisto-aprons.py` (after every bake, once): the pack's tarmac pieces were read off the photo as "grey and not green",
  so dusty banks were tarmac. Each is drawn anew: nothing steeper than 0.19, its edge along the lap evened, its outline
  calm, small pieces and holes gone, the paddock's yard one polygon (`YARD` in common.py). 91 pieces to 27, 4,114 m2 of bank
  to 43. It writes `areas` in vectors.json and the surfaces of four squares, so the wheels feel what is seen.
- `ahvenisto-photo.py` (after it; `--from <dir>` the bake's own tiles, so a second run does not work on its own output): the
  2026 photo was flown in a low sun, the woods' shadows near black. Open ground becomes evened lit colours, the shadows
  filled from the grass beside them; bare ground kept in pieces of 40 m2 and more; under the crowns a wood floor's tone;
  the tarmac levelled, its shadows and parked cars out. Within 70 to 140 m of the lap's box; past it FIN_STREET's calm in
  the ground's program does the lawns.
- What lies on that colour is the game's: the field's and the wood's litter near the camera, the tall grass, and past the
  litter the tussocks (`FIN_SWARD` in `src/world/terrain.js`, `?sward=0` without): the field's own picture read again at 17
  and 29 m a side, lit on the sun's side, out to 300 m. A phone reads it once, a computer three times; no picture more.

### The tarmac's edges, sharp (26 Dec 2026, Martin, of two pictures: "general ahvenisto. some fuzzyness near the road edges")
Every edge had a pale mist a metre wide over the tarmac, the lap's, the paddock's and the access roads'. It was the ground program's own blending of grass into
tarmac (`EDGES` in `src/world/terrain.js`, made for Pirita): tufts in the air photo's colour, which by this lap is old pale tarmac and concrete.
- `SHARP_EDGE` there (Hämeenlinna alone; `?sharpedge=0`): the tarmac ends in one line that crumbles by a few centimetres, never thinner than a pixel; small drab
  tufts here and there; dust at the very edge only; and the metre outside, where the photo smears tarmac into grass, is the field's own grass. Two reads of the noise
  sheet on the edge's own pixels, no picture or program more. A street with kerbs keeps its own look, past 60 m all is as before.
- The trodden margin beside the white line and the pale worn stretches are kinds 10 and 11 of `src/world/tln/multiply.js`: grains with a torn far side, where a ribbon
  soft at both sides read as a brown blur.
- What is soft there and stays: the lap's pink and mint edges of light, and the shade at the foot of rails and walls.
- Nothing a wheel feels has changed: the edge for grip and track limits is `trackEdge`'s, as before.

## The lap's plants and its wear (22 Dec 2026)

Martin: "make sure the grass gets also some randomness. if driving from 100m to the next one, then perhaps the shrubbery, the
color and frequency etc changes", "add some wear and tear on the kerbs. then find a few places where the barriers might also
have some more wear and perhaps some impact stripes".
- `python-with-bpy tools/fin/blender/plants.py --samples 24 --out public/data/hml` models twelve plants leaf by leaf (sward,
  hair-grass, willowherb, tansy, umbels, heather, reeds, willow, birch saplings, bilberry) and four ferns, and takes one
  picture of each into `plants.webp` and `ferns.webp`, their smaller copies under them so thin blades stay from far.
  `src/world/hml/plants.js` sets them as crossed sheets with the wood floor's one material: six mixes taken by a noise of
  about 100 m, each with its own shares, tint and thickness, a tall belt behind the rails, reeds in the wet hollows,
  nothing tall in the driver's view into a bend. `?finPlants=0` without.
  Green, with golden patches (Martin, 23 Dec 2026: "in some places bring back more the green in it. as a whole it gives a bit
  of orange'ish vibe when looking from far. but it can be in patches"): the plants are painted green in `plants.py`, a little
  greener than they should look, because the evening's light takes every leaf towards straw; `greenAt` in `plants.js` leaves
  about three quarters of the ground so and tints the rest golden, in patches of 20 to 50 m with frayed edges (`FRESH`, `GOLD`,
  and how much of each a kind takes in `KINDS`: a flower's own colour takes less, a grass more).
- `python3 tools/fin/wear.py` paints `wear.webp`: strips for a wall, a rail, a kerb (chips, rust runs, rubber, soil a channel
  each) and one of impacts in true colour. `src/world/hml/wear.js` reads it in the furniture's own materials by an `aWear`
  figure a section; `impactPlaces` finds where a car that never turned in, or turned too late, meets the first barrier, and
  there the rail is bent, scraped in other cars' paint and scuffed. `?wear=0` without. The walls the car meets did not move.
- Look: `node tools/ahvenisto-shots.mjs <dir> plantbank plantwood hit1 hit2 hit3 kerbwear`.

## Ten things for a circuit with life in it (22 Dec 2026)

Martin: "list the 10 things that would make the whole track experience more life-like, with still including a bit of artsy
film like look ... once you have finished the top 10 things, implement them". What each is and where it lives:
1. The rubbered-in line: `python3 tools/fin/ahvenisto-line.py` writes `ahvenisto-line.json` from drives it makes up (no laps are
   logged there yet: give `tools/race/lap-line-bake.py` the city's own once they are),
   with skid arcs, doughnuts on the drift loop and marks that end at the bent rails (`node tools/fin/ahvenisto-hits.mjs`);
   drawn by `createAhvenistoLine` in `src/world/hml/tarmac.js`. `ahvenisto-gloss.png` takes the mirror off the line.
   `?finline=0` without.
2. A tarmac with a history (`tarmacHistory`, `paintAge`, `oldPaint` in the same file): stretches laid anew with their joints
   before the sharpest bends, oil trails, crumbs of rubber outside the line, the grid's launch marks, moss at the walls'
   feet, white lines that flake where cars cross them. Two kinds more in the marks' program, behind a define of this city's.
3. to 5. The race weekend (`src/world/hml/life.js`, `?finLife=0`): the paddock's three rows of teams, the food stall, feather
   flags and poles. No people: Martin, 23 Dec 2026, "remove people over all ahvenisto", and none come back.
   Made in Blender: `python-with-bpy tools/fin/blender/life.py` writes `public/data/hml/bake/life.bin` (0.5 MB, the shade in
   the corners' colours, no picture). One program for all of it: the card waves flags, drifts swans and turns the flock;
   what a car would hit is solid. No name or sponsor of a photo is in it.
6. Weeds in the joints and at the feet of walls and buildings (`src/world/hml/weeds.js`, drawn by `plants.js`).
7. Leaves on the tarmac by the trees that lift behind a passing car (`src/world/hml/leaves.js`, `?finLeaves=0`), and Rapla's
   falling leaves and dust (`motes.js`) placed round this lap.
8. Autumn in the birches (the look's `autumn` 1.9, `tsat` 0.7), boulders and dead pines from the same kit in the wood.
9. The pond: mist of its own (`pondMist` in `src/main.js`, the low mist's module with a `spot`; `?pondmist=0`), two pairs of
   swans, a flock over the wood.
10. The film look, two values of the finish (0 in every other city): `halo` WARM RIM ROUND LIGHTS (film's halation) and `print`
   CINEMA PRINT COLOURS, both on `?tune=1`.

## The drift layout beside the circuit (23 Dec 2026)

Martin: "In ahvenisto there is also a drift layout in the stadium area ... perhaps open the barrier to allow for the drift layout
too be driven in parallel as well ... can you teach the track layout and details for it". It is the course of the Drift Masters'
fourth round (11 and 12 July 2026, layout by Juha Rintanen), 874 m round: the main straight, a slide begun past a cone on the
left, the climb round the paddock's hairpin, down the hill, left into the loop, along its west wall, the finish line, and the
link back to the straight. Sources: the judges' briefing (dm.gp, "dm26-rd4-finland-qualifying-battle-briefing") for the order
of its zones, the National Land Survey's orthophoto of that summer (sheet M4131A) for where its paint, walls and barriers are.
- `python3 tools/fin/ahvenisto-drift.py` (after `ahvenisto-aprons.py`; a second run changes nothing) holds the points read off
  the photo and writes `src/world/hml/ahvenisto-drift.json`, the loop's tarmac in `vectors.json` and its surface in the
  squares. `--look out.jpg` (with FIN_SRC) draws them over the photo.
- `python3 tools/fin/ahvenisto-drift-ground.py` (after it, with FIN_SRC; needs laspy; a second run changes nothing) lays the
  2026 scan's own surface under the loop, the link and the hillside behind the west wall. The bake lays its ground through both
  open scans at once, and the loop was rebuilt between them: 25 to 40 cm higher along the wall, 30 lower in the bend before it, so
  the ground went up and down between an old point and a new one (Martin, 24 Dec 2026: "The drift track has some waves in
  it"; up to 17 cm off a straight 6 m along the wall, 1.4 now). Now the tarmac lies within 3 cm of the scan's points, its slope and banking kept, and
  no height within 1.5 m of the lap's edges is touched. The boards of the hillside stand on the flat terrace the scan shows, the
  bank behind them at their top (`BOARDS` in `bank.js` is that tool's `FACE`). `track-woods.py ahvenisto` after it: the plants
  have heights of their own. Anywhere else that was rebuilt between two scans
  wants the same: look at the newest scan against the bake before a bump is believed.
- `src/world/hml/drift.js` builds what the circuit has no kind for (the paint, the darker tarmac, the red and white barrier, the
  cone); its concrete walls are runs like the circuit's own (`by: 'drift'`). The rail that shut the loop (station 610 to 690
  of `ahvenisto-dress.py`) is gone.
- The lap beside it is as it was: ground, edges, limits and gates alike, every wall 3 m and more outside its edge. Both start
  over the one line, so `src/race/ahvdrift.js` holds a limit's penalty back while the car is on the loop's own ground and
  ends the lap without a word once it is 8 m gone round it. The server knows nothing of it.
- Where the event stood in the lap's way it gave way: its west wall and the link's outside blocks end short of the lap's road.
- `node tools/ahvenisto-test.mjs only=drift` (a minute): once round it on tarmac, the quiet end of the lap, the walls, the cone.
- The wheels' lock against a slide is Rapla's (60 degrees, 70 rear-drive, 85 a powerful rear-drive car) in the stadium area,
  Martin's line round it on a map, and 10 m past it, fading over 30 m into the town's 50: `src/race/ahvlock.js`, by where the
  car is at each step (`world.lockZone`), so nothing that moves a car needs to know of it. `node tools/ahvenisto-lock-test.mjs`
  (after `npm run build`; some 5 minutes): every way in and out of the area and the trips to the other four cities and back.
- And there the wheels turn against a slide at 90 degrees a second on keys, buttons and a pad (`QUICK` in `src/main.js`; `?opprate=0`
  the game's own, `?opprate=N` another figure in the whole city). A key is all or nothing and the game winds the wheels on at 35
  degrees a second at 45 km/h, 26 at 60 and 22 from 80 on; a powerful car's tail goes out at 65. Martin: "simulate the locks and
  steering speed with keyboard on off nature": `node tools/keys-drift.mjs <car> <tyres> <lock>/<speed> ...`. Six rear-drive cars on
  both kinds of tyres, slides from 55 to 110 km/h, Rapla's lock, the game's own speed against 45, 60, 90 and 130 degrees a second:
  a slide held for 5 s 36, 58, 58, 66, 63 in 100; changed over and held 13, 32, 49, 54, 59; ended straight 79, 88, 93, 95, 97; spun
  24, 18, 14, 9, 7. The lock itself hardly counts: at 50 degrees 38 and 12 in 100 with the game's own speed, 69 and 51 with 90. A car
  that does not slide is the same to the last bit.
- Next: the runs and the event's own things, the section below.

## The drift day: clipping zones, runs and the event round them (25 Dec 2026)

Martin, with four recordings and three pictures of the drift events there: "ahevnisto drift. go frame by frame and ad all the detail of the
ddirft track additions. so that both drift and track are dirvable at the same time. add clipping zones and test driving thorugh it and the best
scoring system you can do. review other games etc", then "Perhaps still keep the scoring of points w multipliers etc and keep top score with
this approach. And add on the side the judges score as additional info". The recordings and pictures were for looking at only: nothing of
them is in the repository, and no team, driver or sponsor of them. No people.
- The nine zones are the briefing's (five outside, 1 3 5 6 8, a painted box each; four inside, 2 4 7 9, a white square each), in
  `ahvenisto-drift.json` with the marks where the slide is to begin and where the run ends (`ahvenisto-drift.py`).
- A run is judged from the drive alone, the car's place and heading ten times a second: `src/race/ahvdriftrun.js`, one file the page and the server
  (`worker/driftruns.js`) both read. POINTS are the board's: metres sideways by angle and speed, zones and quick changes of side, times a
  combo that lives through a change of side. JUDGES out of 100 beside it: line 60, angle 20, style 20, as the real qualifying is judged. A change of
  a figure there raises `RUN_V`, and the server counts its kept runs again.
- The points are at stake while the combo lives (the same night; Martin: "get it more like the most popular drift games, socring and limitds and
  run over wise"; Forza Horizon's skill chains, Need for Speed Underground): straight for the seconds a combo lives, or over the finish, and they
  are BANKED, safe for good. What loses them is his: "perhaps you lose the points not banked when you crash, spin or go more than 1m over the white
  lines with the closest part of the car to the white line" (`lose`). The corner of the car nearest to the painted edge counts, the body's and not
  the wheels' (`past`, `OVER`); two wheels 1 m over it (`WHEELS`; 0.35 m until 2 Jan 2027, `RUN_V` 8, Martin's pick) cost a step of the combo, a brush of a wall nothing. A tail laid against a wall in the slide is such a brush up to 6.5 m/s of push, as long as
  the car keeps its speed (`BRUSH` in `src/race/driftrun.js`, both drift courses; 2 Jan 2027, Martin: "not to delete the points if you brush the wall a bit"). A crash is read off the drive like all the
  rest, so the server needs to be told of none: the car's velocity changed by over 4.6 m/s within two tenths (`HIT`; some 7 m/s into a wall. Tyres
  and a brush reach 3.4, the hardest of 211 simulated runs' own driving 4.5). A run without a mistake is worth what it was.
- Nothing ends a run but its finish ("run is not canceled when you go off the track or spin or stop"): off the road, round or standing, it waits and
  goes on with the next slide. Metres and zones count once, on the way ahead, so turning back or cutting across the loop earns nothing. One that has
  left the course for good (`LEFT` m from it for `LEFT_S` s) is let go of without a word, and `MAX_S` is the longest a run may be.
- A run begins by itself: a car sideways by the cone is on one, from the DRIFT button, after H, or in passing (`src/race/ahvdriftlap.js`). On a
  timed lap its box comes up beside the lap's clock once the car has been sideways for half a second (`HELD`) and stays, sliding or not, until the road
  parts (`src/race/ahvturns.js`; the next section but one has every case): round the loop the lap ends and the run goes on, on along the circuit or onto the
  rallycross's gravel the run is over and nothing of it is kept. Until 26 Dec 2026 such a run was still counted beside the circuit and "came to its
  finish" there, 670 m into the lap (`RUN_V` 4). There is none on a lap of the rallycross, nor in an online race. Its box is under `#lap`, `.lrun`.
- The board (LAP TIMES, the DRIFT tab; `/api/runs`, `/api/run`): a driver's best in each car by points, with replays. No score is ever sent: the
  server saw the run's clock and the car's places while it was driven, and counts the drive it is sent. It is the run of whoever drove it, once: in the
  car and under the name the server knew them by, whatever the page says (26 Dec 2026). A page with a steering switch in its address
  (`SWITCHED` in `src/race/driftboards.js`: `?opplock`, `?rwdlock` ...) counts its scores and sends none; a new switch of that kind gets its name there.
- The DRIFT button (and H after it) puts the car in the middle of the grid, 20 m before the line and its gantry (`DRIFT_SPAWN`; 26 Dec 2026, with a picture of where: "add new
  spawn places for drift (before the gantry)"; just past the line until then). So the laps' clocks begin beside its box, as for anybody over the line. But it was the run that was
  asked for (`asked`): the course's edges glow in the circuit's place until the road parts, and the walls give as below while the car is sideways, the first that does ending the
  lap without a word.
- The Rocket (Martin, 27 Dec 2026: "open up tesla for ahvenisto drifting"): it was never kept out, but from the DRIFT button its screen said NO THRUST OR FLIP ON A TIMED RUN, the laps' clocks
  running beside the box from the line on. THRUST works now for whoever is out for a run (`thrust` in `src/race/ahvdriftlap.js`, `runThrust` in `src/main.js`), those clocks are over with its first breath
  (`lapsOff`), and it earns nothing: while the nozzles blow the car counts as driving straight, for points, zones and judges, a spin and a crash as ever (`gas` in the judge's `step`; each sample of a drive
  has it among its flags, `BLOWS`, so the server reads the same). A drive with THRUST in it is judged by the car check with the gas allowed, any other by the motors and tyres alone. No FLIP on a run
  (`noFlip`). `RUN_V` as it was: no kept run had a Rocket in it. In simulated runs that came to the finish, 4 to 7 s of it cost an eighth of the points and more.
- The walls give a little while no timed lap runs (`world.softWalls`, `src/cars/softwall.js`; Martin: "make the surface of the walls just a touch
  softer too, so you can just get away with a few brushes there"): a cushion of 22 cm and a push that turns the car less. A tail that brushes
  the wall at 3 m/s was turned by 72 degrees a second at once and the slide was gone; 7 now, and it goes on. A crash at 9 m/s is a crash. Every other
  wall in every city is as it was, to the last bit (342,000 steps of all cars beside the old file).
- The red and white barrier outside the loop's left bend is 64 plastic blocks, 0.88 m a piece and half a metre high (the same night; Martin, with four
  pictures: "the ahvenisto drift white red barrier is more like a plastic one and a bit smaller"; 40 pieces of 1.4 by 0.8 m before). `driftBlocks` in
  `drift.js` is the one list of them, in the order they stood, for what is drawn and what a car meets; the block itself is `waterblock` in `driftday.py`.
- The finish is where the event's own map has it, and the recordings too (26 Dec 2026; Martin, with that map: "isnt the drift scorign until the finish
  line?"): over the top of the paddock's loop and out on the main straight, at the beginning of its outer kerb (`FINISH` in `ahvenisto-drift.py`), not the white
  line at the west wall's end, some 93 m before it. Zone 9 stands by the end of the blocks on the inside there. Over that top the road is an open field of tarmac
  with nothing painted on its outside, so nobody is judged by an edge there. The painted line stands there and the judges' marks end there.
- The run itself ends 81 m on, at the circuit's start and finish line under its gantry (the same night; Martin: "Perhaps make the drift scoring end at the start finish
  line?"; `marks[3]` and `home`, the road's edges down that straight, in the json; `TOP` and `END` in the judge): there every metre sideways goes on counting, to either
  side, what is at stake is safe at the line, and the laps' clocks start under the run's result. The start stands 20 m before that line and ends nothing by it: a run begins at
  the gate, 120 m past it. `RUN_V` 6: the server counts what it keeps again, and a drive that ended at the event's finish is off the board, kept as `hold` 2.
- The black on the road, there whoever drives (the same evening: "bake heavy driftin lines to the drift track, shown at all times ... reference the
  drift build thread pics and videos on how the line exactly looks"): `ahvenisto-drift-rubber.py` (after `ahvenisto-drift.py`, needs numpy, scipy, Pillow) paints one grey picture laid
  out straight along the course, 150 slides through it and 26 starts out of the boxes, the black's place across the road read off the 2026 air photo (`BAND`),
  how black and at what angle off the recordings; `src/world/driftrubber.js` lays it on the road (33 KB, one program; `?driftlines=0`). It gives way to the
  rallycross's gravel where that goes over it. The tool also writes `drift-rubber.json`, the black's two sides, along which `tracklitter.js` heaps the rubber the slides shed
  ("also more marble on the drift parts"): most on the side the tails hang out to, few where the laps themselves go.
- The course's edges glow, coral on the left, gold on the right (`drifthalo.js` with the rallycross's own `rxhalo.js`; "perhaps show the halo edges for drift track too"): round
  the loop while no lap has gone another way, a lap that has yet to come to the fork among them, and all round, in the circuit's place, once a run has the track to itself or a car with no lap on
  has turned into the loop. The rallycross's edges are out for as long as somebody drifts (one ran across the loop's tarmac; "show drift course ones instead"): `drifting` in
  `src/race/ahvdriftlap.js`, asked by `ahvtracks.js`.
- Over the fork hangs a sign (`forksign.js`, `?forksign=0` without; one pill for both ways, his pick of three; "left is dirft and straight is circiut"): in as a car comes out of
  the first bend, gone once it has chosen. Not in a race, on the rallycross or on a run without a lap beside it.
- Its sister (`START_FORK` in the same file; Martin, 27 Dec 2026: "wonderign if we need the same pills after star ttoo, but showing rallycross and circuit") says RALLYCROSS left and CIRCUIT
  straight on where the gravel turns off 30 m after the line. It stands 2.4 m over the grass between the two roads, not over a road: any higher and the gantry's beam hides it from the grid.
  Up from 110 m before the line until the car is past the turn (`fork` in `src/race/ahvrxway.js`), every lap, not in a race.
- The nine zones are lines of light on the road (`src/race/driftzonelights.js`, one piece, one program; "minimal but still nice UX, some animation small and quick once hit"): so faint
  with no run on that they only say where they are, the next one with a sheen along it; a wheel in it is a flash and one ring that runs outwards, half a second, an outside
  zone fills behind the wheel, and behind the car each keeps the colour of what it was worth.
- What stood round the event is `src/world/hml/driftday.js` (`?driftday=0` without), its units `tools/fin/blender/driftday.py` ->
  `bake/driftday.bin`: the arch at the paddock's gate, 21 teams with coaches, awnings and floors (14 on a phone), the
  stand and the stalls on the top road, the drift cloths on the walls, flags, the big screen, recovery trucks, race control's pad. Its 39 drift
  cars are the game's own parked ones, whole only right beside the player (`shy` in `src/world/parked.js`), so a lap going by builds none. Places
  were read off two drone shots with the camera fitted to the circuit's walls. A thing there is a line in its lists; what is solid keeps 3 m from the
  lap and clear of the layout.
- Over the start and finish line stands the game's black gantry with LINNARING on it (`src/world/hml/gantry.js`; 26 Dec 2026: "remove drift gantry and ad our good old black gantry over the
  whole track"), as over Audru's and Rapla's lines: its left tower behind the rail beyond the rallycross's way off the line, its right one behind the pit wall and its fence.
  Over LINNARING there is the circuit's own logo (`ahvenistologo.js`, lines traced off the picture he sent; "above linnaring? feel free to incfease the height"),
  centred over it and close, the sun close beside the two, half way up the pair; the sign's figures are at the head of `gantry.js`.
- `node tools/ahvenisto-run-test.mjs only=rules,day,walls` (no page, seconds) after any change to the zones, the rules, the things or the walls;
  the whole of it (after `npm run build`, some 5 minutes) drives a run into the room, its board and replay, and a lap beside it.

## The rallycross, and three tracks on one start line (25 Dec 2026)

Martin, with a 3D model of the place: "ahevinsto rallycross layout. unfortunately it seems to overlap partly with our drift part", then "in the best
case all of them can still be started just by driving on the map, put lets say if you ar noticably on the gravel part before the drift part, then the
rallycross portion of the overlapping parts is shown to you as gravel and when you are drifting you see drift. a hole can be make into the drift
barrier which can be there permanently ... drift score can essentially always start even on a timed regular circuit lap and if you dont turn onto the
drift part that leaves the main road, you just leave the drift scoring part and overlays. vice versa also when you turn onto the drift corner, then
your lap time stops ... start whichever trac you want going over the start line and thien yiyu have options where turn by your won. without separate
modes per se". The model is Timo Korkalainen's drone survey of 2023 on Sketchfab, CC BY 4.0: he is named, with a link, over the rallycross's lap
times and in the garage's small print (`model` in `src/race/ahvrxline.json`; it stays there). Nothing of the model itself is in the game or here.
- The course (`python3 tools/fin/ahvenisto-rx.py` -> `src/race/ahvrx.json`, `ahvrxline.json`; a second; it wants shapely): 888 m, a point a metre, its gravel's borders
  read by hand off the model once that was fitted to the two laser scans, its tarmac the circuit's own edges. Two gravels: the arc outside the
  main straight (74 to 190) and the long one beside the climb, through the hole in the drift barrier and over the loop (484 to 765).
  Its rings: `always`, gravel for everybody; `soft`, the stretch it shares with the drift loop; `open`, where nothing may stand.
- Whose ground the shared stretch is goes by the turn taken (`src/race/ahvrxway.js`): 18 m on gravel that is the rallycross's alone and it is gravel to the eye
  and to the wheels; whoever comes along the circuit or sideways off the climb has the drift loop's tarmac (`src/world/hml/rallycross.js`, a shape of
  its own over the loop, there from the start). `src/race/ahvtracks.js` holds the three clocks together: all start at the one line; the circuit's
  lap ends without a word at the first gravel, and the rallycross's (`ahvrxrules.js`, track `rx` of Hämeenlinna's room) goes on with the time since the
  line. An online race is always the circuit. The RALLYCROSS button, H after it and the garage's card are quick ways to its start, on gravel tyres:
  at the last bend's end, 123 m before the line (`AHVRX_SPAWN`; 26 Dec 2026, with a picture of where: "a bit further back than now"; 97 m until then).
- What stood in its way is left out as the page starts, by one question (`rxground.js`: `inOpen`, `boxBlocks`, `clearRuns`): the rails, the blocks of the
  drift barrier in its way (`driftBlocks`), two teams of the drift day, plants. So a tool that writes those lists needs to know nothing of the rallycross; the grandstand stays, moved
  off the arc.
- What stands beside it (`src/world/hml/rxside.js`, lists by metres along the course; units `tools/fin/blender/rallycross.py` -> `bake/rallycross.bin`) was looked at
  in his three recordings (1995, 1999 and a newer one, for looking at only): tyres laid singly and in stacks, orange whips on yellow feet, white tape on
  sticks, piles of earth, and a board with chevrons at both turns onto the gravel. The tyres and whips are bodies a car shoves (`addTyreWall`); H and the
  garage stand them up again. Nothing solid within 3 m of the timed lap but what comes up for the rallycross alone (above).
- The timed lap is as it was, its ground to the last centimetre, but where the car is put: 293 points (586 m) before the line, at the hairpin's exit ("to have a nice
  run in to the lap, put the spawn in this place in the pic"; `spawn` in `ahvenisto-lap.py`).
- From the line on everything is open (26 Dec 2026; Martin: "if i go over the ahvenisto start finish line, all the options should be available to me ... timers for both
  tracks start. when i turn left tot he gravel the timer is for rallycross track, if i continue straight, the timer is for the circuit. if i open the drift start
  scoring line, then drift score is shown in addition to the timer. if i continue straight after the first corner and do not turn onto the left drift ... then drift
  score falls away and regular cuircuit lapping is going on. when i turn left to the drift track, then the timer falls off and drift scoring stays"). Both
  clocks run, and one of them stands on the screen: the circuit's until the car is on the gravel, then the rallycross's with the time since the line (that night, of both one over
  the other: "You can only stay with one timer when starting a lap, it will be clear soon which is chosen"). And the cases he read and agreed to, the whole table at the head of
  `src/race/ahvtracks.js`: gravel after the drift score opened takes the score away; no score on a rallycross lap, in the shared bend neither; a rallycross left half way
  stops its clock and the circuit's does not come back; the drift score is kept at the line, where both laps' clocks start as for anybody; over the line backwards starts
  nothing; an online race shows the circuit alone; and sliding wide while both run costs the lap its track limits' seconds, never the lap ("circuit lap gets penaly added when
  going off limits, not cancelled right?").
- Two bends as his recordings have them (the same day; Martin: "review the last corner. it makes an outside bump and not followng the barrier. this was in the videos too?
  also the first going up tarmac right hander. i think in rallycross videos it did not use the inside / ideall line and had some things to make the cars follow a more outside
  line?"). It did not: in 1995 yellow tyre stacks and an orange post stood slanting out from the inner rail, in 1999 black stacks, posts and a yellow tape, and a second
  row at the hairpin's exit pushed the way out onto the long gravel. Both rows stand on the tarmac again (`ROWS` in `rxside.js`, and the course's right border with them: `ROWS` in
  `ahvenisto-rx.py`). In the last bend the cars went close round a curved wall of black tyres on the nose between the paddock and the straight; it stood until 2023 and was gone when
  the drift course was built, so the border bent round nothing. The wall is back (`NOSE`), the bend one even arc round it.
  Its stacks are heavy since 27 Dec 2026 (`HEAVY`; Martin: "make the tires in this barrier a lot heavier, they can move max 0,5m perhaps?"): a touch under 9 km/h moves none, a crash half a
  metre at most, and no car goes through, as a car could while they weighed what the loose ones do. `node tools/rx-wall-test.mjs` (no page, seconds).
  All three stand only for whoever is on the rallycross's way: they come up out of the road and go down into it with it (`RX_THERE.up`, half a second), and while they are down a car
  meets nothing of them (`W.off` of a tyre wall, `src/cars/tyrewall.js`). So the circuit, its records and the drift course never have them on the road. A thing on shared tarmac goes the same way.
- The gravel's edges and its trail (26 Dec 2026; Martin: "make the fade at the pink line, currently stepped", "quite afew meters trailing gravel, like in thge vids"): the drift course's
  black and its paint go under the shared gravel by how many metres in from its edge each corner lies (`sharedDepth` in `rallycross.js`), never by yes or no a corner, which steps by the net's
  size. Past both gravels' ends stones and dust lie on over the tarmac for 25 to 40 m in streaks along the driven line (`src/world/hml/rxtrail.js`: two strips, one program, no picture),
  there for a car on the rallycross alone and for the eye only. A lone black stack and two posts at the inside of the last right hander (`INSIDE` in `rxside.js`, drift ground, so they rise and
  go as the rows do), a post and two stacks at the inner corner where the short gravel ends (these stay: 3 m clear of the lap).
- Ground beside it that costs nothing (the same day; Martin drew six green lines on a picture of its limits from above: "lets go perhaps for this"): `src/race/ahvrxrelax.js`,
  four lines of game metres, each from one place on the course's border to another on the same one: 732 m over the start line to 142 m and 205 to 582 m on the left, 578 to 662 m
  and 696 to 721 m on the right (metres of the lap). His strokes that ended on a wall are joined along it. Between a line and the border nothing is counted, past a line the metres are
  counted from the line, and the hidden gates, the 20 m and the seconds off the track go by it too (`WHEELS.wide` in `src/race/rxwheels.js`; `drawnGround` in `raplalimits.js`, one
  code for this and the circuits' `*relax.js`). The page and the server read the one list, so a zone is changed there alone; then `node tools/tapa-cuts-test.mjs track=ahvenisto` (no
  page, under a minute): laps anywhere on that ground cost nothing, and no short cut over it or from it pays. The third line goes over the circuit's own road, where the car
  is on the rallycross still; the ground beside the first gravel says "rallycross" as the gravel does; that beside the long one does not, or a circuit lap run wide would be lost.
- What a lap is held to on the server, here and in Helsinki (26 Dec 2026; Martin: "do cheating and edge case and innovative approaches checks for ahvenisto rallycross, ahvenisto circuit,
  helsinki thunder track"): the room keeps where it saw the car while the lap ran (`worker/seenline.js`), and the drive that comes with the lap has to be that one: no place reached earlier than it
  was seen there, the penalty seconds counted from the places seen too, one lap for the car and the name the server knew. Before, a lap's file could be edited 3 s quicker or have its
  penalties taken away. A page with a steering or wall switch in its address sends no laps there (`LAPS_STAY`). Freezes and lost seconds of a connection count against nobody.
  `node tools/lap-cheat-test.mjs` (no page, some seconds) after any change to `worker/index.js`, `worker/seenline.js` or a course. The other cities' rooms are as they were.
- `node --import ./tools/draw-nothing.mjs tools/ahvenisto-rx-test.mjs` (dev server; `only=circuit,rx`, `second`, `drift`, `cases`, `free`, `ways`, `things`, some 40 s each and side by
  side) after any change to the course, the ways, the drift runs' box or anything put on the paddock's side: a robot drives all three over the one line.
- Its worn line (Martin, 26 Dec 2026: "Ahven rallycross, add ideal worn line"): `CITY=hameenlinna TRACK=rx node tools/race/lap-lines.mjs fetch`, then `python3 tools/fin/ahvenisto-rx-line.py`
  (numpy, scipy; a minute or two) -> `public/data/hml/ahvrx-line.json`. Forty made up drives (`tools/race/made_line.py`, as the circuit's) that keep off the tyre rows inside the bends, and the real ones laid in, each
  worth two of those: eight by that night. Run both again when it has seen more laps. `createRallycrossLine` in `src/world/hml/rallycross.js` lays it (`?pline=0` the drawn way of before): packed dark
  gravel and rubber on the road for everybody, the stretch shared with the drift loop only for whoever sees gravel there. For the eye alone: no grip knows of it.
- Its two splits (29 Dec 2026): one lap in four had none, as it went by a checkpoint out on the free ground. A checkpoint's line reaches 20 m past both borders now, on every small
  course (`crossedCp` in `src/race/rxrules.js`): a new course or a moved checkpoint is held by `node tools/rx-splits-test.mjs` (no page, a second).

## What two in-car recordings of the real lap show (23 Dec 2026)

Martin sent two recordings of a lap driven some three months before: "try to go through all frames and check all the
surroundings ... it shows quite nicely were bare earth is sees and to mimic this would add a lot of realism nealry in all parts
of the track". Of the 35 things listed to him he picked "all except for 18 , 23, 33, 34" (the grandstand and a covered mound stay as
they are), and "remove people over all ahvenisto". The recordings say what is there and about where; exactly where comes from the
Land Survey's 2026 photo and scans. No frame of them is kept here and nothing of a picture is in the build.
- The earth (`tools/fin/ahvenisto-earth.py`, its list `STRETCHES`): on 27 stretches of bank the ground photo is turned to soil,
  red-brown earth, sand, grey rubble or dry grass, whole or in level streaks with the grass between, and the strip from the tarmac to the
  rail and the inside of the bends to a mown lawn (`LAWN`). Bare ground is gravel to a wheel (the squares' surfaces). It reads
  the tiles as `ahvenisto-photo.py` left them and refuses a second run; `--from <folder>` takes the tiles, overview.jpg and
  .kvs of before from there, `--dry <folder>` writes pictures only.
- In the game the ground's program tells bare ground and lawns by the photo's colour (`FIN_EARTH` in `src/world/terrain.js`;
  `?earth=0` without): no field litter on bare ground, a short lawn, and the plants keep off the lawn (`plants.js`).
- Bare ground seen close (24 Dec 2026; Martin: "perhaps add a bit of sharpness or elements to the new bare parts too? currently they are a
  bit more blurred in contrast to the sharper grassy parts"): what blurred it was the gravel picture drawn out over 14 and 37 m under the
  camera's nose. Now each size is read only where its dots are about a pixel, and near the car it is a relief of its own, `earthRelief` in
  `src/world/earthrelief.js`: crumbs, grit, thin roots and needles lit from the sun's side, 256 px over 2.4 m in the gravel picture's
  alpha, which nothing used (no picture, read or program more). Stretches of a few metres are crumbled, others trodden smooth with the
  wood's needles on them. Tapa's clay keeps the look it had. The stones and pine roots of the cut banks (`scree`, `roots` in `life.py`)
  are laid with `on: H`: each corner over its own piece of ground, where a leant unit sank at one end and floated at the other.
  A stone is a block with its corners broken off (`shard`), with a grain of a centimetre or two near the camera (`alive` in `life.js`).
- The rails: where the recordings have one and nowhere else, all of them blue and white; the wall of blocks at 1508 to 1568 m.
- What stands beside them (`src/world/hml/seen.js`, by metres along the lap and side; units in `tools/fin/blender/life.py`):
  tyre walls under covers, bales and stacks of tyres, the marshals' white tube frames, drums, brown timber poles, the
  board wall before the first corner (invented boards) and the long pale one on the last wood's bank, the bridge's mesh
  fences, a low dark wall with a white railing and flagpoles, the paddock's gallery, offices and stair tower, a
  container, distance boards, stones and pine roots in the cut banks. What of it a car meets is there too (`seenSolids`).
- The covered walls and the corner at 1205 to 1291 m (26 Dec 2026; Martin, with four pictures from a car: "the barriers in this corner are a bit
  different from the incar", "also blender the barrier material, they blue-black parts are quite wavy in the video"). The covers are cloths worked
  out in Blender (`tools/fin/blender/tarps.py`): a sheet of 4 m thrown over a block, pulled by its cords and pressed by the wind until it
  rests, thinned to some 860 triangles, its light and shade by its own folds in the corners' colours. Four of them (`tarpa` to `tarpd`), a short
  end and the tyre stacks are units of `life.py` (run it after a change there). Where which stands is `COVERS` in `src/world/hml/seen.js`: a
  line and the colours in turn, or `parts` with each one's own metres, colour and how many sheets.
  They give (the same day; Martin, with a picture of one: "make bumping into these kinds of walls soft and make them transform";
  `src/world/hml/softcovers.js`; `?softcovers=0` as hard as they were). What a car meets is a `soft` wall of `src/cars/tyrewall.js`: a point every
  half metre, pushed back as far as the car goes, 0.9 m at most and less where a rail stands close behind, and the ones beside it come along. A
  hit is a push over that whole way, never a stop at once; three quarters of it stay as a dent until the garage. What is seen is the sheets' own corners moved
  on the page: the front where the car is, the top hanging on and folding up, long creases out to where the cloth still hangs, the tyres going in under
  it, the rail over them bowed, the blue stacks shoved. A sheet that is hit gets four times its triangles for that, on a computer. No program, no picture,
  nothing a frame while nobody hits one. To lean on one is slower than the road at each corner that has them (on the old boxes it was half
  a second quicker at 704 to 744 m). After any change to it, to where the covers or the rails behind them stand: `node tools/soft-wall-test.mjs` (no page,
  some seconds; `search` looks for the quickest ways again, 5 minutes a corner).
  The steel rails, the wall of blocks and the bridge's railings do not give, and take speed instead for as long as a car leans on them (`SCRUB` in `src/world/hml/seen.js`, Helsinki
  Thunder's own way; Martin, the same day: "do cheating and edge case and innovative approaches checks"): leaning on them cost nothing, and an M3 flat out along the rail at 1,400 to 1,600 m
  was 1.3 s quicker than on the road, a third of a second in the first bend, with no penalty. The same test holds that bend. On a drift run they take nothing.
  So much only where it could win time since the day after (Martin: "leave stickyness only to the places where potential time win and even there use some spin animation"): the outsides of seven
  stretches (`OUTER` there, by metres), half of all the walls, and three on the rallycross (`OUTER_RX`). They are the bends whose quickest ride along the wall, searched in all 17 with an M3 and a GT3 RS,
  came within some 0.7 s of the road's while the walls took a seventh of it (`SCRUB_LIGHT`), which is what all others take now. And a hard hit throws the car off, round and onto its springs, and takes the rest of the
  speed in the next second (`world.wallSwing`, Helsinki Thunder's), on both.
  Since 30 Dec 2026 they hold a car far less there too (`SCRUB` 0.2 for 0.7) and throw it round instead: a splice plate or a slab's end stands 10 cm out every 12 m (`railSnags`, 134 of them;
  `src/cars/snag.js`; Thunder's README has his words). The M3 and the LFA searched again in nine stretches of the circuit and five of the rallycross: every way along a rail is slower than the road; the same search
  with rails that take nothing and have no blocks finds the old ride, 2 s quicker.
  The corner as it is: outside, the rail to 1291 m, then covers in charcoal and blue, three stacks of blue tyres across their end,
  a gap of 5 m with a path up into the wood, and a low row of white and blue covers on the bank; before that row a fan of pale sand
  (`SAND` there: painted into the squares' road picture and gravel to a wheel, half a metre clear of the tarmac; the ground photo is as it was). Inside, no rail from
  the bridge on (`WOOD_RUNS` in `ahvenisto-dress.py`), open mown grass. Nothing tall grows before a cover (`COVER_RUNS`, `plants.js`).
- The first right hander up the hill, 60 to 480 m (26 Dec 2026; Martin, with a recording from a car: "review first right hand corner barrier location on the
  hill, make changes accoringly, go frame by frame"). Read off the recording a frame at a time and measured on the drone model of the place that the
  rallycross came from (its maker is named in the game; nothing of the model is in the repository): `FIRST_WALL`, `FIRST_IN`, `CLIMB_IN`, `FIRST_OUT` and `BANK_FOOT` in
  `ahvenisto-dress.py`, points of the lap's own frame. Outside, going up: nine covers that come in from the bank to the bridge, a steel rail 1.2 to 1.4 m past the
  tarmac to 216 m, nine more covers round the bend to 258 m, then a steel rail up the bank's foot. Inside: the concrete wall along its real line, 2 to 3.6 m past the tarmac over the
  bridge, then a steel rail with the mesh fence on it round the hairpin. Each run says its colours with their own metres (`cuts`). Behind the outer rail the
  tall board wall (`ADWALL`), two mesh fences and one great board at the bend (`SIGNS` and `greatBoard` in `src/world/hml/ahvenisto.js`: words of our
  own, a car nobody makes). The covers give as the others do, but they rub twice as hard
  (`rub` of their line in `COVERS`): all the ground before them is free (`ahvrelax.js`), and thrown at them as a brake a car was half a second quicker round the bend than any
  way on the road (`soft-wall-test.mjs`, its fourth corner).
  Their tops are one even line from joint to joint (the same evening; Martin, of the picture beside his recording: "the upper parts seem a bit wavy. in the video the upper
  part moves more evenly onwards"). Two things made them wave. The sheets: these two walls have tight ones of their own (`taut` in `COVERS`; `taut` in `tarps.py`, units
  `tauta` to `tautd`, the last one short of its end so the dark of the tyres shows, as in the recording). And the ground: they stand in a bank's toe, which the 2 m grid has half a metre
  high at one node and not at the next, so a joint stood up to 30 cm off its neighbours' line; `ahvenisto-coverfoot.py` lays an even foot under them, nothing within 1.5 m of the lap touched.
  The wall's real place is past where the map's bridge over the access road ended, so `ahvenisto-tunnel.py` lays that lid out to the wall and the rail
  (15.2 m wide for 13.5), its top the same tilted plane: the road's heights stay to the last centimetre.
- The sand outside the last corner (26 Dec 2026; Martin, with a recording from a car and a picture of the game: "ahvenisto last corner outside - looks to be a sand
  runoff? go frame by frame"): it is one, in the recording and in the 2026 air photo, and the game had tarmac there because the city's map calls all of it the paddock's
  yard. `LAST_SAND` in `src/world/hml/seen.js`, metres 2722 to 2817 on the left: it begins on a straight line where the gate's paved bay ends, lies behind the kerb to the
  dark wall's foot, leaves 1.5 m of tarmac round the start line and runs into the rallycross's gravel. Gravel to a wheel; kerb, tarmac, limits and gates as they were. Its
  colour is the ground program's for a run-off (a tone with a red of 220). Where sand meets tarmac, half a blue goes under the road's red first, or a pale rim of the photo shows.
- The bridge (24 Dec 2026; Martin: "some tires under the bridge. also open the land up on both sides under the bridge as in the
  video so that the construction of the posts more visible"). `ahvenisto-bridge.py` makes its deck 36 m long, not 22, on the lap's own
  heights, and lays the ground under it as both scans have it: level behind the rails, then slopes up to the deck's ends, bare earth
  to the eye and to a wheel. The lap's ground stays, the lower road's to 10 cm past its edges. The bridge itself is one model
  (`bridge` in `life.py`, 1,216 triangles: edge beams, a girder set back under them, two slanted blades a side leaning in over the road, the
  abutments up in the slopes, a pipe with its stay), made on that very ground, so `life.py` runs after it; it writes
  `src/world/hml/ahvenisto-bridge.json` too, the legs' feet and the lines up the slopes where a car's roof meets the girder (`underBridge` in
  `ahvenisto.js`). The deck says `bare` there: `decks.js` draws its top alone. A thing put beside one road by metres past its edge can
  land on the other road here: loose tyres, stones and roots ask `clear` in `seen.js`.
- The lines (`src/world/hml/marks.js`): the paddock's parking bays, dashes and a strip beside the lap. The kerbs' blue is worn off
  to a hint.
- Not built: the tarmac as the recordings show it, light grey with patches and dust (33 and 34). Martin saw pictures of it: "lighter is
  not better in my view, lets leave it".

## Ground beside the lap without a penalty (26 Dec 2026)
Martin asked for a picture of the circuit from above, drew 22 lines on it and sent it back: "extend some zones which will not give you a track limits penalty right away". They are
`src/race/ahvrelax.js` in game metres (his picture is 8 pixels to the metre), in lap order, each with its stretch and side: L 194 to 430 m, R 402 to 504, and so on to L 2770 to 152 over the
start line. The deepest is 42 m, over the pond's bank (1272 to 1490 m).
- Up to a line the ground is the track's: no seconds, and its metres do not count to "OFF TRACK · LAP CANCELLED". Past it 0.3 m is free, then +2 s, a metre further +5 s, once a bend a lap. Where
  he drew nothing the rule is the one of before (0.3 m past the white line inside a bend, 1.8 m outside). A stroke that stopped a few metres short of the white line runs on to meet it.
- The hidden gates reach 1.5 m past each line at least (`AHV_OWN` in `lapgates.js`), so nobody misses one on free ground, and since 1 Jan 2027 8 m past the limit inside a bend (`WIDE_IN`): a small cut costs the seconds, not the lap. Beside a hairpin a line can run where the next stretch of road is near: the
  gate then still belongs to its own stretch.
- `node tools/ahvenisto-limits-test.mjs` (8 s; `page` a minute more, with the page's own lap timer): 60 laps wandering all over the free ground cost nothing and miss no gate; 0.15, 0.9 and 1.9 m
  past every line cost 0, 2 and 5 s; of 409,000 straight short cuts none that counts saves its seconds. The most a car can save on free ground alone is 17 m of road, 2220 to 2364 m on the right.

## What lies on the tarmac beside the line (26 Dec 2026)

Martin: "away from the ideal line, there is perhaps a bit of dust, some rubber bits, fine a nd a few coarser. driving over them kicks up the dust and throws the rubber?", then of more such
things "1, 2, 3 and perhaps a not so dramatci 5 too" (stones dragged onto the road, clods and grass, pine needles and cones, the powder over an oil spill). `&litter=0` without.

- The bits: `/tmp/bv/bin/python -I tools/race/blender/litter.py [units] [tiles] [puffs] [--look <folder for pictures>]` (bpy 5.3.1 in a venv; `units` 10 s, the pictures some minutes) writes
  `public/data/litter/units.bin` (rolls, crumbs and torn strips of rubber, stones, pebbles, clods, turf, needles, cones, twigs), `tiles.webp` (five tiles of fine bits seen from above, with
  their shade) and `puffs.webp` (sixteen puffs of dust lit from three sides). Another track's own things: `units([...], '<file>', out=<folder>)` from a script that imports it.
- What lies where: `src/world/hml/tracklitter.js`, by the lap's own shape. It reads the bends and apexes (`tarmac.js`), how worn the road is at a spot (`lapline.js`, `worn`: nothing lies on the
  line itself), the kerbs, the trees beside the road and the rails (nothing lands behind one). By hand are only `SAND` (bare ground beside the road) and `POWDER` (two oil spills).
- Rubber and dust by the worn line (the same day, Martin): each lap point's line has its two sides (`low`, `high`, evened over 14 m); on the outer side of a turn a ridge lies some 0.8 to 1.3 m past
  it (`heap` for the fine bits, `HEAP` coarse ones a lap point where it is thickest), faded out where the line has taken the whole road; `airy` is how readily dust flies up (`W[6]` of `layFine`,
  never drawn). In the ridge the fine bits are read a second time, twice as large, and go on as a faint dark streak where they are too small to see (`litterfine.js`).
- Less dust off the tarmac, more off the rallycross's gravel (29 Dec 2026, Martin): `airy` goes from a hundredth by the line to an eighth at the edge (a tenth to whole before): some 12 puffs a second for 83
  at 90 km/h off the line. On the gravel (`bed`) some 130 a second and 60 on a phone, none before; how many, how thick and how light is `BED` in `src/race/litter.js`.
- What a car does: `src/race/litter.js` (wheels, the wind behind a car, tyres that bring earth and stones back from the verge) for the player's own car and the six nearest others.
- `__game.ahv().info().litter` says what lies round the car, and how much was thrown, blown, brought and raised since the page started.

## Nature under the northern lights, both cities and their three tracks (26 Dec 2026)
Martin, of twenty ideas for the northern lights look of Hämeenlinna and Helsinki: "seeing a lot of leaves here and then which play when you drive thorugh them and swirl around would be a
perfect way to fill the athomsphere, 10 also perfect" (reeds and creeper), then moss in the cracks, birds and "visible wind": "Start builing, use blender. add also to the racetracks which
might apply". `src/world/fin/nature.js` holds it together; `&nature=0` without all of it, and each has a switch: `&leaves=0`, `&moss=0`, `&creeper=0`, `&shore=0`, `&birds=0`, `&wind=0`.
Nothing of it is met by a car, and no tool of the maps has to run for it: every square works out its own from what stands there, the same each time.

- Models: `/tmp/bv/bin/python tools/fin/blender/{nature,creeper,birds}.py [--look <dir>]` (bpy 5.3.1 in a venv) write `public/data/nature/{ground.bin,creeper.webp,birds.bin}`. Calm colours: straw,
  ochre, brick, no fire red. Before northern lights there is little red in the light: brown goes black and a fresh green stands emerald, so both are paler and warmer in the files than in life.
- **Leaves** (`fallen.js`): squares of 16 m near the car, from the trees round them (each kind's own leaves), the kerbs and walls (the wind lays them along those), few on the lanes. What they do is
  `src/race/litter.js`, which the tracks' rubber and litter go through too: a wheel and a car's wind throw them up (`whirl`), a drift gives off leaves and grows smaller (`stay` with `breaks`), a gust takes
  some along (`breeze`) and lets new ones down from the trees (`fall`). Ahvenisto's own leaves of before (`hml/leaves.js`) stay away then.
- **Moss** (`moss.js`): lines in the pavements' own programs (`tln/pave.js`, `hml/walks.js`), by stretches; the cushions and blades that stand up out of a joint are units of `ground.bin`.
- **Stones with depth** (`src/world/stone3d.js`, `&stone3d=0`; the look's `stone`): Martin, 26 Dec 2026: "so the top of the tiles are just a touch higher than in between". Hämeenlinna's pavements note down how
  high each stone stands as they are painted (`picture` in `hml/walks.js`: the fourth channel from a half up); the squares' setts are the ground's own (`settHigh`). How it works: CLAUDE.md, "Paving stones".
  Each street of stone is of its own age, wear and colours by its name (`src/world/settkinds.js`), and the yards' setts by where they lie: some new, some old, some in arcs.
- **Creeper** (`creeper.js`, its pictures `leafcards.js`): the houses near the car say which of their walls it may have (`src/world/housewalls.js`, `WALLS`; asked by the house parts): bare gables of old
  houses most, `HOME` more often (Hämeenlinna's castle and barracks, Suvilahti, Katajanokka). Round every window and door. A wall by hand: `creeper.add([...])` or `creeper.say(key, walls)`.
- **Reeds** (`shore.js`): along the map's own shores where the land is low and green, never at a quay; a stretch of 64 m is one piece.
- **Birds** (`src/world/birds.js` the birds, `flocks.js` where): pigeons on the squares, crows on lawns, gulls on old mooring posts along the quays (most asleep) and going round over the water. A car puts a flock
  up; the page writes a bird's figures only when it goes up or comes down, the way it flies is the corners' program's. A square is a line in `PIGEONS` or `CROWS`.
- **Wind** (`src/world/wind.js`): one wind for a page, gusts 180 m apart that go over the map at 8.6 m/s. What it moves asks `gustAt(xz)` where it stands: reeds, creeper, borders, tall grass, flags, leaves.
  Something new that sways takes `WIND` and `WIND_GLSL`, never a sine of its own.
  The trees bow in it too (`BOW` in `src/trees/skin.js`), their shadows stand.
- **Trees** (`tools/trees/README.md`): the oldest limes, oaks, maples and elms of the parks, the avenues and Ahvenisto's start have roots, burls, hollows and moss (kinds 17 to 19, made in Blender by
  `tools/trees/oldwood.py`; `&oldtrees=0`), and many leaves have turned, on one tree more than on its neighbour, to straw, pale apricot and brown ("not too dramatic with the gold and red"): the list in `src/trees/kinds.js`, how far by the look's `autumn`.
  Their bark is one modelled in Blender after Martin's photograph, and 28 of them are the greatest, 1.7 m through (`tools/trees/oldbark.py`, `greats.py`).
- `__game.nature().info()` says what lies, grows and flies round the car.

## Where car people meet, and the cars in the city's car parks (24 Dec 2026)
Martin: "research up to 20 (total for two cities) car culture hot spots and gathering places, underground things, some car club things etc. Detail
them in Helsinki and hämeenlinna. Add some performance and local legend cars parking here and there and other viby parts." Six of the twenty are
here: the market square, the castle's car park, Kantola's drive-in, Pulleri's halls, Tiiriö and the Vanaja lorry works. They are recipes of
Helsinki's kind (`tools/hel/blender/cars_{tori,linna,kantola,areena,tiirio,vanaja}.py`): how, their limits and the legend cars are told in
`tools/hel/README.md`, "Where car people meet". What the game reads is `src/world/hml/{remaster,meets,plan}.json`, set down by `src/world/hml/places.js`.
- `HML_OSM=<pickle> python3 tools/fin/cars.py` after a recipe's cars have changed: 193 cars in the bays of the map's own car parks (`src/world/hml/streetcars.json`),
  none within the circuit, none where a recipe parks its own.
- No car of all these stands within 650 m of the lap or the drift layout.
- `node tools/hel/marks-test.mjs city=hameenlinna` drives through each.
- The Vanaja works stand half a kilometre past the city's outline, on a map square (9_5) that was baked whole, so only the map's edge kept a car out.
  `python3 tools/fin/open.py` takes the edge round them (`meta.boundary`, the distance fields of 8_5 and 9_5): run it after a new bake of either square or
  of meta.json, or nobody gets there.

## How worn the city's streets are (26 Dec 2026)
`python3 -I tools/bake/roadwear.py city=hml src=<downloads>` (some seconds; `wear/`, `src/world/hml/wearlist.json`), after any change to the streets, their lines or their kerbs: wheel tracks, stopping zones,
sealed cracks, dug-up strips and edges without a kerb. Traffic counts of the state roads: Fintraffic / Väylävirasto, CC BY 4.0; street class, lights and bus stops: OpenStreetMap (ODbL). Nothing of it by
the circuit. CLAUDE.md, "Worn streets".

## Lit windows, neon, worn walls and the paddock's lamps (26 Dec 2026)

`tools/hel/README.md`, "Lit rooms, shops, neon and worn walls", has all of it for both cities. Here alone: the paddock's buildings came out of `blender/build.py` with their
glass as a colour among the metal's (0x232b35), so the game takes those faces out as the building comes (`takeGlass` in `src/world/landrooms.js`, `GLASS` in
`src/world/hml/paddock.js`) and puts rooms behind them: race control half lit, a café in the south block. A change of that colour in `build.py` is a change there.
The lamps over the garage doors, at the hall and by race control's doors are `lampsOf` in the same file.

## Sights one drives into (27 Dec 2026)

Martin: "find 5-10 places/buildkings/landmarks in every city (every one we have) and make them possible to drive into. try to locate the exact door locations and if possible floor plan etc." Helsinki's way
(`tools/hel/README.md`, the section of the same name: the kit, the traps, what runs after a change). Each sight is two recipes in `tools/hel/blender/`: `<name>.py` its outside, measured on the laser survey's own
outline, eaves and ridges, with its doorways open, and `in_<name>.py` its halls. `massing.py` is the kit for old houses of few flat walls and great roofs (`grown`, `wall`, `slope`, `eave`, `boulders`, `opening`).

| Sight | Ways in | Known (the laser survey, photographs, what is written of it) | Guessed |
|---|---|---|---|
| Häme Castle, `hamelinna.py` | the old doorway, the doorway to the lake | from its building history of 2010, its plans and photographs: the square keep round its cobbled court, rough stone below and brick above, the arcade of white arches on a floor of bricks, the King's Hall's two aisles of star vaults, the hall with the hooded hearth, the old doorway's side | the King's Hall and the vaulted halls stand on the ground floor, as a car cannot climb to them; one level all through; the doorway to the lake, the openings' width |
| Hämeenlinna Church, `hmlkirkko.py` | the west door, the south door | the round hall of 1798 under its dome, the four arms of 1892 with blue-green vaults, the golden altarpiece with its picture, the white pulpit, the galleries (one of brown wood with the organ), dark pews, deep red carpets, black window bars | the galleries' depth, the pews' rows, the doors' width |
| Railway station, `hmlasema.py` | the forecourt, the platform | from the town's history study of the house (2017): the pale green hall, its vault of grey bars on pale yellow, limestone squares of 44 cm, the half round windows of fluted glass, the lamps of the 1950s; the restaurant's brick arches | how deep the restaurant goes, the kiosk's shelves; two doors at each end are one of 3.2 m |
| Art Museum, `taidemuseo.py`, `in_taidemuseo.py` | the yellow granary's portal, the red one's door, both from the yard | from the museum's own pictures: the red one's great hall with its rounded concrete piers, white beams with slats between, skylights, pale boards, strong single colours; the yellow one's white walls and boards | where each thing stands; the hall with the piers is a storey up in life; the yellow one's posts and gallery. Every painting is made up |
| Vanaja Church, `vanaja.py` | the west door, the porch | outline and roofs, the gables, porch and bell tower, one whitewashed nave under star vaults, red crosses in rings, the carved altar cabinet with its figures, the pulpit and the altar picture of the 1800s | the vaults' pattern, the side windows, the tower's height to a metre or two |
| The Old Prison by the castle, `vankila.py` | the yard's gable, the castle's side, the far gable | from photographs: the hall of cells open through three storeys, all in one yellow, its stepped brackets, black railings and net, waxed brown floor, doors with their hatches, a cell of its last years | the far gable and its door, the back, the hall's width; its floor lies some metre lower than in life, at the yard's height, so that a car gets in |

- Made again after real photographs the same day (Martin: "a realism update to all the insides you are building or alreaedy built"); `tools/hel/README.md`, "What makes an inside read as the real one". The painted pictures
  of all six are one sheet, `tools/hel/blender/hmlart.py` (names of its pieces in `R`).
- In the game: a line in `src/world/hml/halls.js`, the ways the tests drive in `src/world/hml/halls/drives.mjs`. No people, no face on a picture, no real firm's name.
- A house on a knoll or a slope says `H.cut` (an outline and a height): the map's ground ends clean at its walls. Without it a wedge of grass lies along the inside of a wall.
- In a narrow way the door leaves are folded round against the wall (`gate(..., leaves='flat')`), or a car that turns at once hangs on one.
- What is drawn solid is solid to its end: the prison's stairs stopped a car 0.7 m short of their landing, and the wall test went on behind them.
- After a change: `node tools/coplanar.mjs public/data/hml/bake [name]` and `.../bake/halls [name]`, then `node --import ./tools/draw-nothing.mjs tools/tartu/malls-test.mjs city=hameenlinna <name>`
  (`only=drives`, `walls`, `touch` side by side) and `marks-test.mjs city=hameenlinna only=<its line>`; `freeze-profile route=hmlhalls q=city=hameenlinna` drives through five of them.

## The castle's moat and its bridges (27 Dec 2026)

Martin, with a picture of Häme Castle from the air: "around häme castle, there should be water in the trench around it and bridges over it?" The map had a dry ditch there and four short bridges that did not
reach over it. Two tools, in this order, after any new bake of square 4_1, of the bridges or of `vectors.json`:

1. `python3 tools/fin/castle-moat.py`: the ring of water (a `water` entry with `moat: 1`), the ground cut down to a bed under it, a strip of grass along the outer bank, and seven decks. It writes the square,
   `vectors.json` and `src/world/hml/moat.json`.
2. `python tools/hel/blender/linnanvalli.py` (Blender): the stone banks, the arched and the wooden bridges, the street's rail, and what a car meets of them (`plan.json`).

`src/world/hml/moat.js` cuts the drawn ground clean at the banks and lets a wheel down to the bed. The water is a piece of its own (`scenery.js`): it has no shallow shore, so it mirrors up to the stones.
- Known: the ring's course and which crossings there are (the air photo, the laser scan's ditch, the city's paths). Guessed: how deep it is, the banks' stones, how each bridge is built.
- The lap at Ahvenisto and the lake are untouched.
- Checks: `node tools/hel/marks-test.mjs city=hameenlinna only=moat` (every bridge, the rail, the banks), `node tools/bridge-ends-test.mjs city=hml`, `node tools/street-bumps-test.mjs city=hameenlinna`,
  `freeze-profile route=hmlmoat` and `drawn-lap route=hmlmoat` with `q=city=hameenlinna`.
- `malls-test hamelinna` sometimes says STUCK at the lakeside doorway: the yard falls away steeply right outside it and the test's car rolls back down. It does so without the moat too.
