# Helsinki, the sixth city, live since 26 Dec 2026 (begun 24 Dec 2026)

Martin, 23 Dec 2026: "Start also work on a totally new city in finland: Helsinki. Under fin=1 ... it will include also vantaa area to some
extent. Build a realistic city in blender, real kerbs, pavement types, house facades, greenery, gardens, barriers, street furniture etc.
Correct house heights". The Helsinki Thunder circuit and the Vantaa kart track are threads of their own (`thunder/`, their keep-out rings in
`keep.json`); this folder is the city. `?city=helsinki&fin=1`; `&blender=0` the plain map.

**Frame** (`common.py`): x = E - 386000, z = 6682000 - N, y = N2000 height, from ETRS-TM35FIN (EPSG:3067). Squares of 640 m from (-800, -800),
824 of them inside `outline.json` (his pink line on a map). Files in `public/data/hel/`, code in `src/world/hel/`, `src/cities/helsinki.js`.

## Where it comes from (all open; `fetch.py` brings them into `HEL_SRC`, never into the repository)

| what | from | licence |
|---|---|---|
| houses: outline, storeys, year, use, facade stuff | kartta.hel.fi WFS `avoindata:Rakennukset_alue_rekisteritiedot`; gis.vantaa.fi `gis:rakennukset`; kartta.hsy.fi `pks_rakennukset_paivittyva` (the strip of Espoo) | CC BY 4.0 |
| streets, walks, kerbs and what each is laid of, green areas, hedges | kartta.hel.fi `avoindata:YLRE_Katu_ja_viherosat_kaikki_alue`, `YLRE_*_viiva`, `YLRE_*_piste`; gis.vantaa.fi `taustakartta:kaupunkikartta_yleistetty`, `liikenne:kevytliikenne`, `liikenne:keskilinjat` | CC BY 4.0 |
| every street tree with its species | kartta.hel.fi `avoindata:Puurekisteri_piste` | CC BY 4.0 |
| land cover 2024, tree crowns by height | kartta.hsy.fi `maanpeite_*_2024` | CC BY 4.0 |
| air photo 2023 (true colour, infrared) | kartta.hsy.fi WMS `Ortoilmakuva_2023`, `Vaaravariortoilmakuva_2023` | CC BY 4.0 |
| heights (2 m model), laser scan 2008 (houses' roofs, bridges), topographic database 2025 | mirrors.nic.funet.fi `geodata/mml/{dem2m,laserkeilaus,maastotietokanta}` | CC BY 4.0 |
| widths, lanes, signs, signals | Digiroad 2025 (`geodata/vayla/digiroad`) | CC BY 4.0 |
| shops, benches, lamps, crossings, surfaces, trams | OpenStreetMap, the extract of openstreetmap.fr (`osm.py`) | ODbL |
| wall colours of the inner city | Mapillary street photographs, read by `tools/tartu/seen.py` and never kept | CC BY-SA |

## In order

1. `osm.py`, `vantaa.py`, `scan.py`: OpenStreetMap, Vantaa's own words and the laser sheets brought to the frame.
2. `ground.py`, `roads.py`, `deckscan.py`: the ground, the streets' net, the bridges' real heights (from the scan) and the ground up to their ends.
3. `houses0.py`, `bake.py`: the registers' houses, then the squares (`sec`, `ortho`, `bm`); `node tools/bake/ortho-ktx2.mjs`, `python3 tools/bake/overview-small.py public/data/hel/ortho`.
4. `vectors.py`: roads, waters, bridges, the far ground.
   Then `crown.py` (half a minute): the Crown Bridges of 2026, which neither the scan (2008) nor the topographic map (2025) has: Kruunuvuorensilta (1,182 m, its decks, heights and
   the tower's place into `kruunu.json`), Finkensilta, Merihaansilta, the canal's and Korkeasaari's bridges, the ground raised at their ends. The long bridge leaves Martin's outline:
   `drivable()` in `common.py` is what a car may drive on, the outline and a strip along that bridge to its landing in Kruunuvuorenranta. The end of the map is a wall in each square's own
   distances (`walls_near` in `bake.py`), so what moves it writes those too (`farther`). A second run writes the same.
   Then `flat.py` (a minute): the bridges that are none. The registers call many a street a bridge that lies on the ground (the ramps of the old Hakaniemi bridge across today's junction):
   64 of them out, the ground under them laid level, their streets streets again; 82 real ones cut back to where they leave the ground. Its squares are in `work/flat.txt`.
   Then `slabs.py` (half a minute): a bridge as one slab from edge to edge of its outline in OpenStreetMap, where the registers had a strip for each carriageway and path with gaps between
   them (64 in the place of 146); `fw` is how wide its footways are, which `src/world/decks.js` paves (and it sets each landed end on a foot of its own, `footing`). What a strip had
   past the outline, down on the ground, is street again; trees that stood up through any bridge are felled out of the squares. Its squares are in `work/slabs.txt`, `HEL_SRC=... slabs.py --look` only lists.
   For the squares of both: `bake.py --streets --only=...`, then steps 5 to 9 and 11. A bridge's top needs no paint of its own: here the ground's program draws every one as tarmac by
   itself (`gDeck` in `src/world/terrain.js`; before that it read the photo's water or lawn under the bridge, and grass grew on 1,300 of them).
5. `roofs.py`: walls to their scanned eaves and real roofs. Mean miss 0.17 m where the scan knows the house.
6. `looks.py`, then `CITY=helsinki tools/tartu/houses.py`: a recipe a house (what it is by its register, its colour by `seen.json` where a photograph shows it). A house that looks wrong is a line in `looks.txt`.
7. `pave.py`: 1,667 km of kerbs and what each pavement is laid of (`src/world/tln/pave.js` draws and lifts the car). `cover.py`: each metre of ground (bare sand, gravel yards and rock
   where neither city's map says what lies there: by the land cover and the air photo, `bare()`). `green.py`: hedges, shrubs, flower beds, fences (none inside a landmark's `clear`; in
   the old centre's parks the knee-high rail they have).
   After it `pavestray.py` (a second): pavement and kerbs the registers still have where a bank stands today, a list of outlines.
8. `furniture.py`: lamps, signs, benches, bins, signals, crossings, bus stops; a steel pole on a street with trams is the mast their wires hang from (`MAST`). `shops.py`: shop signs and fuel stations with their brands. Then `shopfronts.py` (the windows under the signs, below).
   After it and after `rails.py` (11): `node tools/roadside-dump.mjs helsinki /tmp/hel.json` and `python3 tools/bake/roadside.py city=helsinki /tmp/hel.json`: what stands on a road as it is drawn goes to its side.
9. `quays.py` (10 to 40 s, or its squares by name; once more after step 13): where the shore is built up in a wall (paved ground a few metres in, over the sea by 0.5 to 5 m), 40 km of it, granite in the old harbours and concrete in
   the new, into `public/data/hel/quays/`: the paving carried on level to the edge, on which the car drives, and the line the wall stands on. `src/world/hel/quays.js` draws them (`&quays=0`).
10. `cars.py` (a second): the cars in the kerbside bays OpenStreetMap has drawn, 900 nearest the centre. Where car people meet, by hand: `src/world/hel/meets.js`.
11. `rails.py` (2.5 min), then `platforms.py` (10 s) and `tramstreets.py` (2 s, Helsinki's and Riga's streets of stone with rails in them: `src/world/tramstreets.json`): the railway, the metro and the trams. 283 km of railway track, 180 of tram track (the lanes' rails and wires, and the
    grass or gravel of a track of its own), the wires' masts, and 235 bridges that carry nothing but tracks -> `rails.json` (a tram on a street's bridge: its rails
    from end to end of the deck, its poles in the deck's own edges; after it `blender/kruunu.py`, which takes the Crown Bridge's poles from there); 49 platforms with their paving, what
    stands on them, 20 trains and 58 trams that stand still -> `platforms.json`. Drawn by `src/world/hel/rails.js` and `stations.js` in squares near the car
    (`squares` in `src/world/railkit.js`, which Tapa's railway uses too); the benches and boards are `blender/rolling.py`, the trains and trams their own (below). A car stands on the
    same triangles that are drawn; a platform's edge stops it from the track's side alone. Both tools run again after a bake of the squares or a change of the bridges.

12. Over and under the bridges (Martin, 24 Dec 2026: "Do in the new cities the usual underpass and overpass audit. Aero photo painted belo bridge etc."), over the finished files, the
    downloads not needed, the two in this order:
    - `mend.py` (a minute and a half): each bridge's height where the scan of 2008 took a lamp, a sign or a tree for its road; its ends brought to their streets and the ground to them (never a
      filling onto a street or a track that goes by below); the humps, ditches and piers' feet the ground model has under it; bridges the registers lack (a carriageway of
      Länsiväylä was a hole of 94 m; 15 underpasses into which the ground model let the street above them down: `underways.json`, where a wrong one is mended); railings that stood across a street.
      It leaves the two tracks' squares alone. `--look` only says what it would do. For the clean state to begin from: `git checkout` of `sec/` and `vectors.json`, or steps 3 to 11.
    - `under.py` (a minute and a half): what lies under each bridge, carried across from both sides into `cover/` (its shapes with 8 in their kind, painted last by `src/world/roadtex.js`):
      the lower street between its own two edges, its median and verges, gravel where no rain comes. Before it the tarmac of the bridge's top lay on the ground below.
    - The street under Redi: `blender/thunder_redi.py` cuts Itäväylä's way through the shopping centre's block (`through()`); it stood across the road as a wall.
    - After `rails.py` also `mend.py pillars` (no railway bridge's pillar in a street's lane), after `platforms.py` `mend.py platforms` (none across a street under the tracks), after `green.py`
      `mend.py fences` (a fence, hedge or bed that lies across a street's lanes is cut there). `mend.py` does all three itself.
    - Before 13, `heaps.py` (some seconds): the ground model of 2021 has the building sites' earth heaps where Nihti's and Jätkäsaari's new streets and houses stand; they are taken off (`HEAPS`), in the coarse ground too.
13. Smoothly onto every bridge and off again (the same day; he: "also roads going smoothly onto bridge and back"), the very last, any city's: `sh tools/bake/bridges.sh hel`
    (5 minutes for Helsinki; the numpy, scipy and shapely of the other steps are all it wants). It runs, some of them twice:
    - `phantoms.py`, `span_streets.py`, `span_width.py`, `lids.py` (25 Dec 2026, for Tartu and Tallinn; Martin, asked whether to smooth theirs too, away from the laps: "yep i think so"): an old bake's
      spans that are no bridge taken away (`GONE`: one of 456 m floated 4 m over Narva maantee; `BELOW`: a ramp that goes under the highway had a deck of 169 m up over it), a piece of street in the middle of a bridge told that it lies on it, a bridge half as wide as its street made whole,
      and the lids. In those two cities a tunnel is a trench with a lid over it (k 0): the street above lies on the lid as on a bridge and what is in the trench stays as deep as it is; the lids are laid anew
      as one surface with the street round them, a hole beside one gets a lid, and an open ramp's slope is kept out of the lanes beside it. What lies in a trench is never filled in by the easing, how little room there is. They also say there `wh: 1` of every bridge not by a lap: a wheel stands on it as it is drawn.
    - `bridge_dips.py`: a bridge with one end 0.5 to 6 m down in the cutting or river bank the ground model shows there (69 streets), and the ground before it, brought up to the street's own line. A valley
      that is real is a line in `REAL` there.
    - `bridge_gaps.py`: ribbons that do not quite touch get a plate between them (62), and two bridges that meet at one point one height; of two end to end one goes on under the other by the wedge a turn leaves open between them (`meet`). A bridge that is narrower than its own street is widened the same way (Tuusulanväylä's southbound side over Asesepäntie lacked half).
    - `bridge_ends.py`: the ground eased onto each bridge at the bridge's own height, slope and tilt. A lap's ground is kept (`KEEP`).
    - `under_open.py`: earth the ground model kept under a short bridge dug out. What dives under a bridge is told by its height on both sides (`dive` in `bridge_ends.py`), as few maps say it: such a street is never filled in to meet the bridge.
    - `street_kinks.py`: a street that runs by a bridge or under it and has a bank of earth, a drop or a trench across it there laid anew as softly as the bridges let it (18 streets). A trench that
      wants a bridge of its own is a line in `SPAN` (Pärnu's highway over the Jänesselja path); a tunnel's mouth or a real slope one in `LEAVE`.
    - `track_beds.py`: the foot of a new bank taken off the railway's and the metro's tracks again (it ran out over the rails in the cuttings).
    `node tools/bridge-ends-test.mjs city=hel [list]` walks each lane over each end (step, kink, tilt; a minute) and every street beside the bridges. `node tools/overpass-test.mjs --drive city=hel box=x0,z0,x1,z1` drives a car over and
    under every bridge in the box (the whole city in six boxes, some 6 minutes): what it calls a fail is looked at, not believed (it cuts sharp bends, and does not know the way through Redi).
    Then the rails over the new ground (Helsinki alone): `joints.py` (15 s a round; `look` writes nothing): where one length of a railway, metro or tram line goes on as the next both lie equally high, a length
    lies over or under a bridge as the straight way on from it does (some lay on top of the bridge they pass under), a tram on a street's bridge follows it to its edge, a line that dived into the hole under a bridge gets a bridge of its own
    from rim to rim (42), and the wires hang over the track they follow. Then `mend.py pillars`, so none of the new bridges stands in a street.
    Then `mend.py dives` (a footbridge's end that lay under the pavement it goes on as, two pits by the airport road) and, for any city, `python3 tools/bake/bridge_corners.py city=hel`
    (6 s a place): `bridge-ends-test` says where a wheel still finds a step, and at each such place the corners of ground that fell away right at the bridge's edge are filled, kept only where the test likes it better.
    `mend.py stems` (3 min, any time): 509 trees stood on the tarmac (the scan's of 2008 where a street was laid since, the register's a metre off its kerb), and where `slabs.py` had felled one
    its stem was still in the square's own distances: a post nobody sees. After any bake of a square, too; it leaves the two tracks' squares alone unless they are named (`mend.py stems 3_13 4_13`). Some 25 streets that run in under a house (Veturitie under Tripla, Esterinportti,
    Malmin kauppatie ...) end at its wall: the houses are whole blocks here, but for Redi.
    Then `quays.py` once more (9 s): the paving it carries out to a quay's edge is so much over the ground of the square as it was, and where a bridge's end was laid anew it stood up in heaps of 2 m.
14. The road tunnels, once, after all of 13 (`tunnels.py`, 12 s): 14 tubes under the hills (Mestarintunneli, Hagalundintie under Tapiola with its two ramps, Hakamäentie, Teollisuuskatu, Eliel Saarisen
    tie, Mallaskatu, Maistraatinpuisto, Paloheinä), whose streets ended at a cliff. It writes `src/world/hel/tunnels.json` (each tube's stations: floor, walls, open sides) and lays the ground at each mouth: the
    street's own floor before the front, the hill at the roof's height behind it. A second run digs into what the first laid: `git checkout` of `sec/` and `vectors.json` as 13 left them first. A tunnel is a line in `TUBES`.
    What the game does with it: `src/world/hel/tunnels.js` (the clean edge at a front: `world.groundCuts`, `src/world/groundcut.js`). `node tools/hel/tunnels-test.mjs [only=hakW,hakE]` (dev server) drives all of them.
    It also cuts the measured kerbs and paving (`pavecut.py`) where a way or a front now lies; so after a new `pave.py` it runs again too, `pave/` checked out first with the other two.
    A street that runs on close beside an open cutting (Hakamäentie's slip roads, Teollisuuskatu) stands behind a concrete wall of its own (`sides`, `side` in the json; six of them, 57 to 114 m long):
    found by itself, as far as the street stays 0.8 m and more over the way.
    Not dug: the ways down into garages, and Veturitie through Tripla.
15. No bump in a street's own ground (Martin, 26 Dec 2026: "some bumps/jumps in helsinki"), the very last, after 14: `python3 tools/bake/street_bumps.py city=hel` (a minute and a half). A bank, a wall's foot
    or a cutting's edge beside a street reached in over its outer lane by a node or two of the 2 m ground, 10 to 40 cm of it, at 2,300 places of the 2,800 km. The tool walks every wheel's line and moves the ground least for
    all of them to be even (100,000 nodes, half of them by under 3 cm); a line that is even stays so, whatever its neighbour asks. The laps, the tunnels, the quays, the landmarks' ground and what a bridge's end was
    laid to are held. Left are 700, nearly all where the map draws a ramp or a street over the edge of a bridge or a wall beside it (over 4 m to go: the tool says where).
    `node tools/street-bumps-test.mjs [at=x,z] [list]` (half a minute, no dev server) walks them in the game's own code and fails over 720.
    And the quays' paving is drawn and driven on at its own height (`y` of `quays/`), not at the ground's with a rise on it: between two corners the ground falls into the sea, and the rise by itself stood up
    as a hump of 80 cm on Kanavakatu, at the canal bridge.
    Every city has the same bumps, so the same tool is the last of its bakes too (the same day; Martin: "yes fix riga aswell. any other city has them too?"): `city=<folder of public/data>`, then the test with
    `city=`. How many places it found in each and how many are left stands in `LEFT` of the test. What it holds there besides: the streets under the ground where lids lie over them (`dug`), all that Blender or
    the forge made at a height of its own (`made`), and what the code sets down at one (`PLACED`: a new place of that kind gets its circle there). An empty square's height 0 past the map's edge is no ground (`blank`).
    No lane may lean to its side for it by more than it did, or by more than a street does (`LEAN`: a smooth line on each side of a lane is no even lane), and the squares at the seam of Tapa and Rõngu
    go along in the town's own folder (`seam`).
    To do a city anew: `git checkout -q HEAD -- public/data/<folder>/sec` first, or it goes over its own work.
16. How worn the streets are (26 Dec 2026): `python3 -I tools/bake/roadwear.py city=hel src=<downloads>` (a minute; `wear/`, `src/world/hel/wearlist.json`): wheel tracks, stopping zones, sealed cracks,
    dug-up strips and edges without a kerb, after any change to the streets, their lines or their kerbs. Traffic counts: the city's own (kartta.hel.fi, CC BY 4.0) and the state roads' (Fintraffic /
    Väylävirasto, CC BY 4.0); streets, lights and bus stops: OpenStreetMap (ODbL). CLAUDE.md, "Worn streets".

After ANY new bake of squares (3): 5 to 9 and 11 to 15 again for them, as the bake writes the squares and `bm` anew. Four squares of the Thunder circuit (2_14, 3_13, 3_14, 4_13)
then want `thunder/ground.py` once more.

`node tools/hel/shots.mjs <dir> name:ex,up,ez,tx,ty,tz` takes pictures from where one likes.

## Landmarks in Blender (`blender/*.py`)

One recipe a place, on `blender/hel.py` (the site, its frame, steps, granite walls, railings) and, for the Empire style houses of the centre, `blender/palace.py`
(`palace(...)` a front by its sections, `portico(...)`, `storey(...)` a row of windows). Measured on the 2008 laser scan and the city's own outlines;
street photographs are looked at only. `<Blender python> tools/hel/blender/<name>.py` (some 10 s) writes `public/data/hel/bake/<name>.bin`, the place's line
in `src/world/hel/remaster.json` (the map's houses it takes the place of) and in `plan.json` (floors, walls and posts a car meets there, and `bare`, the map's
walls a front stands before); run them one after another, they write the same two lists. `src/world/hel/marks.js` lays all of them, so a new place is
a recipe and nothing in the game (after it `shops.py marks`: the shop signs that hung on the house whose place it took go). After one: `node tools/hel/marks-test.mjs only=...` (its drives are a list at the top) and `node tools/hel/shots.mjs <dir>
name:ex,up,ez,tx,ty,tz`. A house that needs no recipe of its own but looks wrong is a line in `looks.txt`.

What stands so far: the Senate Square (`senate.py`, `government.py`, `university.py`, `aleksi.py`), `station.py`, `uspenski.py`, the Market Square (`kauppatori.py`, `tori.py`, `halli.py`), `parlamentti.py`, `kallio.py`, the Olympic Stadium (`stadion.py`: one drives in beside the tower and round the track),
Linnanmäki (below), Oodi (`oodi.py`), Kamppi's chapel (`kappeli.py`), the Rock Church (`temppeli.py`),
the Allas pools with the big wheel (`allas.py`), Kiasma (`kiasma.py`), Finlandia Hall (`finlandia.py`), the National Museum (`museo.py`), Stockmann with the old brick house on Esplanadi's corner (`stockmann.py`), the National Library
(`kirjasto.py`). A house the recipe hides (`S.house(..., hide=True)`) is still met by a car at its old walls: where one is to drive through them, `S.free(x, z, degrees, hx, hz)`. `blender/shapes.py` has what curves:
`skin` a net of points with shared normals (a wave of boards, a shell of zinc), `vault`, `curve`, `ring`, `reveal`. A front's outside is on the right of a to b in a frame turned as the map is:
look at a new one from all four sides, a wall laid the other way is not there at all.

Linnanmäki, the whole park (26 Dec 2026; Martin: "could yu find pics of linnanmäki attractions and all the buildings and model them to be real life looking more? also use blender as always"): every ride and house after
photographs of 2022 to 2026 (looked at only), their places off the city's 5 cm air photo and the laser scan. Six recipes, a zone each, on `linna.py`'s helpers (`zone`, `at(x, z, degrees)`, `carpet` a yard's paving on the ground, `flag`,
`bulbs`, `word`, `stall`, `table`, `disc`): `linnanmaki.py` (the coasters by their measured courses in `linnanmaki.json`, the towers, the big wheel, the brick water tower), `linnagate.py` (gate, theatre, cup carousel, round restaurant, terraces, old
carousel), `linnayard.py` (ghost hotel, food court, Kirnu, Kehrä, bumper cars), `linnasouth.py` (Magia, Hiphop, the rapids, the small coasters, the playground), `linnaeast.py` (Kingi's castle, Swingi, chain carousel, circus castle,
haunted lane, games) and `linnasea.py` (Mustekala, Pilotti, the sea world, the stage). Outlines read off the air photo are in `linnanmaki-plan.json`. What a new thing there wants to know:
- The square before the gate, where a car is set down (28 Dec 2026; Martin: "just make it a lot nicer"), is a seventh, `linnaentry.py`: paving, bulbs, kiosks, the two walls dressed, flowers. It lies level in the bank because
  `python3 tools/hel/linnacourt.py` cut it there: after a new bake of square 0_13, last of all (15), then `linnagate.py` and `linnaentry.py`. Paving laid over a bank there goes by the ground's drawn triangles (`laid`), and the way
  straight ahead from the car into the gate stays free of things.
- Under ten thousand triangles a big ride, 3 MB a zone on the page: a trestle's member, a cable, a handrail is one face of the part `net` (seen from both sides, still), not a box; small things go into `t.small()` (drawn within 200 m).
- The hill is 16 m high: a floor stands on `gy(...)` where it is asked, not on one height; a hall whose floor would lie in the hill is built out before it, as in life.
- The park's own name and its rides' names are on their signs; a sponsor's never (their stands have invented words). Nobody stands in it.
- After any of them: `python3 tools/hel/greenclear.py` (what the map plants on the new paving goes), `shops.py marks` (map shop signs inside the park go), `node tools/coplanar.mjs public/data/hel/bake linnagate` (and the
  others), `node tools/hel/marks-test.mjs only=park:`, `freeze-profile route=hellinna`.

Raketti takes a car up (28 Dec 2026; Martin: "there is something that shoots you straight up. perhaps allow for the car to go onto it, and theen shoot to the air?"): `blender/raketti.py`
(the carriage: deck, turning disc, flames; where they stand in `src/world/hel/raketti.json`), the ramps and the low wall in `linnanmaki.py`, the ride in `src/world/hel/raketti.js` (a count of three,
40 m/s up, let go at 45 m, then speed the way the nose points once over the mast's head: 190 m off, 310 with gas). A height or a pace is a figure at the head of that file. After a change:
`node --import ./tools/draw-nothing.mjs tools/hel/raketti-test.mjs only=ramps,ride` (and `only=round`, `cars`, `touch`), a minute each.

Round the Central Station (24 Dec 2026, Martin's nine street pictures: "some more details around houses etc near helsinki train station"): `kaivokatu.py` (City-Center, Ylva's white house, the granite hotel),
`asemaaukio.py` (Sokos and Vaakuna, the Post House, Vltava, the way down to the metro, the bus stops' roof), `asematori.py` (what stands on the squares: the tram stop's glass and railings, the garage ramp one drives
down, bikes, planters, signs), `ateneum.py`, the National Theatre `teatteri.py` and the station's office wing beside it, a hotel now, `asemasiipi.py` (its map house is one with the station's, which `station.py` hides: whatever of that block neither draws is an empty lot). The square's east side is `rautatientori.py`: the casino, the Jugend house, the long cinema block, and the brown brick house that closes Kaivokatu; whole map houses are hidden
there, so it draws their roofs too (`cap`: rings one inside the other; an outline with a short side next to a deep ring sends its corners across the street, leave such a side out). Ribbons of glass, awnings and shop names they share are in `blender/street.py`. Two trams always stand at that stop (`HAND` in `platforms.py`), the taxis wait in rows of
their own (`src/world/hel/meets.js`, a list with `true` at its end wears a taxi's yellow lamp and is drawn whole only right beside the car), the lamp posts carry petunias (`baskets` in `src/world/townfine.js`).

The Crown Bridge (`kruunu.py`, after `crown.py` and `rails.py`: it takes the tram's poles from `rails.json`) is a bridge of eight pieces of 160 m or less, each a place of its own in the
two lists, so only what is near is on the card: decks, slatted fences, the 135 m tower with its two fans of cables, V piers. The deck a car stands on is the city's (`world.decks`,
drawn by nobody else: `d.own` in `marks.js`). Put a car on a bridge with `place({ x, z, yaw, y })`: without `y` it lands on the ground under it, which here is the sea's floor.

The ships are recipes too (`ships.py`, on `boats.py`'s `hull`, `liner`, `breaker`): MyStar and Megastar at West Harbour, Viking XPRS at Katajanokka, Silja Serenade at the Olympia
quay, the six icebreakers at Katajanokka's north side, each at its own berth, length and height. Only looked at: nobody drives there.

## Sights one drives into (27 Dec 2026)

Martin: "find 5-10 places/buildkings/landmarks in every city (every one we have) and make them possible to drive into. try to locate the exact door locations and if possible floor plan etc. focus on main landmarks and
sightseeing places like linnahalln in tallin, train station in helsinki etc." Eight here, each a recipe `blender/in_<name>.py` that writes the halls, their light and what a car meets there, behind the doors that the
sight's own recipe (`blender/<name>.py`) leaves open. The kit is Tartu's `tools/tartu/blender/halls.py` (its README: "The same in another city"), with `naves.py` beside it for what a church or an old hall wants: walls
cut by arches with their sides and mouldings, windows with their sky, barrel vaults cut into by windows (`lunettes`), domes on pendentives, apses, ribs, pews, chandeliers, an organ, open door leaves (`gate`).

| Sight | Ways in | Known (plans, photographs, the laser scan, the air photo) | Guessed |
|---|---|---|---|
| Central Station, `in_station.py` | 13 doors: Kaivokatu, both sides, the platforms | the halls, their vaults of small panels and the doors, the wheels of glass horns, the green foot of the walls, the slate floor with red lines, the way out to the trains | the depth of the rooms between, which shops stand where, a slope in place of the eastern porch's steps |
| Helsinki Cathedral, `in_tuomio.py` (outside `senate.py`) | the doors under three of its four porticoes | the plan of four arms, the dome on its pillars, altar, pulpit, organ | the walls' depth, the vaults' height; an aisle in every arm and the crossing are kept free of pews |
| Rock Church, `in_temppeli.py`, `temppeli_plan.py` | the street entrance, in and out the same way | the round of rock with its dry wall on top, the dome of copper bands, thin ribs with daylight between, violet cushions, the organ, off the air photo and photographs | how the rock runs behind the gallery, how many pews |
| Old Market Hall, `in_halli.py` | four doors, one at each end and one on each side | stalls of red-brown carved wood under their names, white enamel lamps on bent arms, the dark brick floor with its pale strips, steel under white sheets | which stall sells what; the way between them is 4.4 m, wider than it is |
| Oodi, `in_oodi.py`, `oodishape.py` | two doors to the square, one to the street, one to the south | the architects' own floor plan: the glass under the wave, the black double stair, escalators, lifts, desk, cinema, restaurant; the ceiling of slats | the door to the street, what stands on the shelves and at the bar |
| Uspenski, `in_uspenski.py` | the bell tower's covered stairs (a slope here), the west porch | four granite pillars, walls painted on dark brown, the blue dome with gold stars, the wall of icons in three rows | the pillars' height; the doors are 3.3 m wide for 2.3, the icons robes and gold, nobody's face |
| Kallio Church, `in_kallio.py` | the great arch under the tower, in and out the same way | the barrel vault with dotted ribs, galleries, the chancel's green pattern and blue vault, iron chandeliers, the wooden relief | the porch's inside, the columns' places |
| National Museum, `in_museo.py`, `museoart.py` | the granite arch on Mannerheimintie, a door to the gravel yard | the entrance hall's four Kalevala paintings in their mosaic borders, the coloured windows, the prehistory hall's low white vault, the church hall's figures on blue | which wing the church hall is in, the rooms round the yard, the yard door. The house is closed for its renovation till spring 2027 |

What makes an inside read as the real one (the same day; Martin: "would you be able to do a realism update to all the insides ... use whatever tools needed to get photos or layouts"). Some thirty open photographs of each were
looked at first (Wikimedia Commons by the building's own category, Flickr's search, a museum's own pages; none in the repository), and what had been made up was taken out:
- True colours. A recipe's colours are softened with the game's (`parts.hold`, 1): a deep red carpet came out pink, the prison's yellow cream. `parts.hold(0.2)` round what is strong in life, then 1 again.
- Paintings, mosaics, icons, posters and boards are one painted sheet a building (`museoart.py`, `hmlart.py`: painted there, after nobody's picture; `naves.painted` hangs a piece of it), never flat fields of colour.
- A floor that shines says so (`halls.shine`: how much, how blurred), and `H.bright` is how light the floor's middle is to be: white rooms want 0.5, or they burn out.
- What is round (vaults, domes, a curved wall) keeps its light in its corners, one with its neighbours' (`lightmap.py`): a cell that keeps some of its own shows as a patch.
- In the game: a line in `src/world/hel/halls.js`; the halls come within 230 m (a phone's 130). A wrong wall, door or height is mended in the recipe. No people, no real shop's name, no face on an icon.
- A sight's old walls stop a car however wide its doorway stands open: `S.free` in the outer recipe over what the inside covers, and that inside's own `wall`s all round. The map's survey may be longer than the
  model (the museum's great hall was, by 5 m: a car stood before a wall nobody saw): hold the recipe against `M.house(...)` and the air photo first.
- A ceiling lower than the hall's `ceil` wants its lamps' height said (`spots(..., y=)`), or the room stays black.
- After either recipe: `shops.py marks`, `litglass.py <name>`, `node tools/coplanar.mjs public/data/hel/bake <name>` and `.../bake/halls <name>`, then
  `node --import ./tools/draw-nothing.mjs tools/tartu/malls-test.mjs city=helsinki <name> only=drives` (and `touch`; `only=walls`), its ways in `src/world/hel/halls/drives.mjs`, and `marks-test.mjs only=<its line>`; `freeze-profile route=helhalls q=city=helsinki` drives through six of them.

## Lit rooms, shops, neon and worn walls (26 Dec 2026, both Finnish cities; Martin: "Warm windows and lanterns ... not too dramatic with the gold and red")

What it is in the game: `src/world/rooms.js` (the rooms behind the windows, which are lit, and the walls' weather), read by both cities' house programs
(`src/world/hml/houses.js`, `src/world/tartu/houses.js`) and by the landmarks' glass (`src/world/landrooms.js`); `src/world/alive.js` (light on the
pavement, neon); `src/world/walllamps.js`. `?rooms=0` none of it, `?alive=0` no light on the ground and no neon; the look's `rooms` (LIT WINDOWS, 0.36 of a
home's windows) and `wear` (WORN WALLS, 1) are sliders in `?tune=1`.

- `blender/rooms.py` (6 minutes; `only=home3,shop1` some of them) paints `rooms.webp`: sixteen rooms at home, four shops, curtains and what stands on a
  sill, all seen from outside. `blender/neon.py` paints `neon.webp`: 16 neon signs, 8 words, 8 old boards (invented names only). Both have a half-size `-s` for a phone.
  `blender/walllamps.py` (seconds): the two lamps on the walls beside the tracks, for both cities (Hämeenlinna asks for Helsinki's file).
- `shopfronts.py`: Helsinki's registers say nothing of shop windows, so the house recipes get theirs where a shop's sign hangs (2,714 signs, 3,323 pieces of
  front). After step 6 (`tools/tartu/houses.py`) or step 8's `shops.py`, always: `houses.py` writes the squares without them.
- `litglass.py`: a landmark's recipe that painted some of its windows as flat lit panes (part `lamp`) has them moved into its glass, so there is a room behind them.
  After a landmark's recipe is run; a second run finds nothing.
- A landmark's window is worked out from its glass by itself: what touches in one plane. Rooms are homes where `HOMES` in `landrooms.js` names the file, offices
  elsewhere; a wide or tall pane on the ground floor is a shop's and lights the pavement. Glass that is no window (a train, a big wheel) is a line in `NONE`.
- No window stands in the plane of another face: which of the two shows changes from frame to frame, and since each pane has a room of its own it flickers (26 Dec
  2026, Martin: "some windows flickering", by the Thunder start: shop glass laid over the brick behind it, a plain pane under the curtain wall's). A recipe cuts
  the shop's zone out of its wall. After any landmark is baked, any city's: `node tools/coplanar.mjs public/data/<city>/bake [name]` (seconds, no page).
- A window keeps its light for 10 to 40 minutes (`roomLit`): with a few minutes each, a long house had one going on or off every second or two.
- A lamp on a wall by hand: a line in a list for `wallLamps` (`lampsOf` in `src/world/hml/paddock.js`, `LAMPS` in `src/world/hel/vantaa.js`).

## Trams, commuter trains and the metro (26 Dec 2026; Martin, of Riga's new ones: "can all the trams etc be revamped in finland aswell?")

    <venv python> tools/hel/blender/railcars.py               3 min: the paint with the shade where shapes meet -> public/data/hel/bake/railcars.webp, then the shapes -> railcars.bin
    ... shapes | paint | view <dir> [plain] [names]           the shapes alone; the paint without the shade; pictures of them in a small studio
    python3 tools/bake/leaf-small.py                          some seconds, after a new paint: the same picture half as wide and high for phones -> railcars-s.webp (light-lint asks for it)

- Four kinds: the low green tram, the older jointed one with the low middle, the purple commuter train, the orange metro, each its sections in three forms by distance. `railcars.py` has the shapes,
  `railpaint.py` the paint (dirt, joints, doors, what of a pane is clear); both read one bent skin (Riga's kit, `tools/riga/blender/trams.py`), so paint lies where the shape has it.
- `src/world/hel/lines.js` says which stands where: the trams and trains of `platforms.json`, two trams in three the low kind and a line number by the place, the trains a letter.
  `src/world/lines.js` draws them, Riga's as well: one material, one program, the room behind a window worked out in the pixel. What a car meets of one is `stations.js`'s own, as it was.
- They stand still, but the metro over the Thunder circuit (`METRO` in `src/world/hel/metro.js`: a train a way every 96 s, by the clock all players share). `&lines=0` has the plain ones of `rolling.py` instead.
- No operator's name, number or badge, nobody in them. Hämeenlinna has no rails in its map and so none of these.

## Where car people meet (`blender/cars_*.py`, both Finnish cities)

Martin, 24 Dec 2026: "research up to 20 (total for two cities) car culture hot spots and gathering places, underground things, some car club things etc.
Detail them in Helsinki and hämeenlinna. Add some performance and local legend cars parking here and there and other viby parts". Real places, told of in
public sources; what a source does not say is made up and the recipe's head says so. No people, no real firm's, club's or person's name, no badge, no real plate.

| recipe | the place |
|---|---|
| `cars_kauppatori` | the Market Square, where the first Friday's cruise ends by the sea |
| `cars_kaivopuisto`, `cars_mutteri` | the shore road by the sea café, and the round kiosk of the motorcycles |
| `cars_ruoholahti`, `cars_lepakko` | where the first cruise set off on 2 July 1982, and the rock house over the road |
| `cars_nordis` | the ice hall's car park of the eighties, with its burnout strip |
| `cars_messu` | the exhibition centre of the American cars' Easter show |
| `cars_taivas` | the hamburger hut at the tram's end, Ruskeasuo |
| `cars_kylasaari` | the night strip beside the old incinerator |
| `cars_malmi` | the closed airfield's runway: the cruise's pre-party and street races two by two |
| `cars_tattarisuo`, `cars_hotrod` | the workshop quarter: breakers, garages, rod builders, a swap meet |
| `cars_luola` | a car club's garage in the rock (Jakomäki; the real ones' addresses are not told) |
| `cars_haltiala` | the farm of the Wednesday motorcycles |
| `cars_heureka`, `cars_keha`, `cars_keimola` | Vantaa: the third Friday's car park, the hot rods' coffee run, the race circuit's control tower (moved 1.1 km onto the map) |
| `cars_tori`, `cars_linna`, `cars_kantola` | Hämeenlinna: the truck weekend on the square, the drift cars' parade before the castle, the event park by the lake |
| `cars_tiirio`, `cars_areena`, `cars_vanaja` | the service station by the motorway, the old-car show, the works where lorries were built |

The same evening, he: "In addition to US stuff, what about tuner and performance and drift scene". Fourteen more, on `tunerlife.py` (`carlife.py` with barriers, clipping posts, a
rolling road, a judges' scaffold, paddock tents, wheels, turbos and a car carrier):

| recipe | the place |
|---|---|
| `cars_vermo` | the trotting track's car park, Finland's first gymkhana grid (May 2017): two mirrored courses side by side; a drift pad |
| `cars_malmidrift` | the closed airfield, the drifting championship's third round (6 July 2018): the tandem course, judges, the sixteen best on a board; a drift pad |
| `cars_halli7` | the back door of the exhibition centre's hall 7 on the evening the drift teams build their hall for the Easter show (2024, 2025) |
| `cars_xtreme` | the ice hall's yard at the tuning show that closed the season (about 2007 to 2009) |
| `cars_kimppa` | Tattarisuo: the garage hobbyists hire by the hour behind the workshops |
| `cars_ohjelma` | a rolling road's evening by the railway, Kannelmäki |
| `cars_tekno` | the fuel station of Ruskeasanta, where hundreds of the young come on weekend nights |
| `cars_uutis` | the straight sixes' autumn meet in a parts house's yard, and two rows of garages let by the half hour |
| `cars_tammisto` | the first Thursday of the rotary cars |
| `cars_tuonti` | the yard of cars from Japan, Aviapolis (about 2022 to 2025) |
| `cars_tolkki` | Hämeenlinna: a lane of night garages |
| `cars_kaivo` | the gravel lot between two rounds of the centre about 1992, its cassette in neon |
| `cars_pulleri` | the tuners' side of the season's last show |
| `cars_leiri` | the drivers' camp at the European championship's round, by the event park |

- Still going on of these: the drift hall, the shared and the night garages, the rolling road, the techno station, the autumn meet, the first Thursday, the camp. History: Vermo, Malmi, the tuning show, the
  import yard, the gravel lot. What a drift course looked like is not told anywhere, so both are laid out by hand; every name, number and prize on a sign is made up.
- The tuned cars (13 kinds of the legends: 200SX, E36, RX-7 and Volvo 940 each as a street car and as a drift car, Supra, Civic, Golf 2, S2, Sierra; `tuned.js` has the cage, wings, wide arches and
  wheels they share). A start number is never 14, 18, 88 or 1488. They stand among the cars of the castle, Heureka, Malmi, the Market Square and Kaivopuisto too.
- A drift pad (`src/race/driftpads.js`): an outline on open tarmac inside which the wheels have Rapla's lock against a slide, as Vantaa's kart track has; past it the town's own within 15 m. By place alone,
  nobody's time is taken there. `marks-test.mjs only=cars:` asks the lock on both and beside them.
- A great hall the map takes for flats by its height: `L.S.house(...)` and then `L.S.houses[-1]['style'] = 2` (`src/world/scenery.js` has the styles), as `cars_halli7` does.
- Light on uneven ground: `L.pool` goes from ring to ring and a swell of the ground cuts it (`cars_kaivo` lays its own over each swell); a car on a lift or a trailer says how high (`L.car(..., lift)`).
- Malmi's start faces north since 26 Dec 2026: a drag strip of 1/8 mile runs from its gate (d 8 m past the line) to a finish gate 201 m on (`MALMI` in `src/race/dragrules.js`; CLAUDE.md, "The drag race on Malmi's runway").
  The gate's two boards and the far one are blank in the recipe: the game writes the last races on them. The rubber in its lanes is a picture of its own, `tools/hel/malmi-rubber.py`. After a change to it, `tools/hel/cars.py tidy` and `marks-test.mjs only=cars:`.
- The places were checked against what is written of them (organisers' pages, Mobilisti's history of the cruising, news; 24 Dec 2026). Still going on: the Market Square, Heureka, Malmi's pre-party, Haltiala,
  the ring road station, Tattarisuo with its swap meet, the show in Messukeskus; Tiiriö, the square, the castle's evening and Pulleri in Hämeenlinna. History: Kantola (2018 and 2019), Ruoholahti and Lepakko (1982), Kaivopuisto, Nordis, Kyläsaari, the
  burger hut, Keimola (1966 to 1978), the lorry works (1945 to 1971). Weakest: the riders at Mutteri rest on forum posts, the burger hut on one article, and which street Kyläsaari's straight was is a guess.
- A recipe is a few dozen lines on `carlife.py` (its head says how): grill kiosks, neon, strings of bulbs, tyre marks, halls with lifts, stages, pumps, mopeds. `carbikes.py` has light
  motorcycles, `lorry.py` the show lorries. `<Blender python> tools/hel/blender/cars_<place>.py` (some 10 s) writes the bake, the place's line in `remaster.json`, what a car
  meets in `plan.json`, and its parked cars in `meets.json` (`L.car`, `L.row`: a car that is met and pushed as any parked car is). Hämeenlinna's go to `src/world/hml/` and are laid by
  `src/world/hml/places.js`; its map houses cannot be hidden.
- Limits a place: 45 thousand triangles, 700 KB, 25 cars; what is small goes in the `fine` model (seen within 200 m, a phone's 90). Neon and light on the ground are added light: a pool of light is
  a pale stain on pale ground, keep it low.
- A colour given as a function to `T.face` or `T.box` is asked in the recipe's own frame, not in the turned one.
- The legends (`src/cars/models/legends/`, 17 kinds: Datsun 100A, Volvo 240 and Amazon, Saab 96 and 900, Escort Mk2, AE86, Evo 6, Delta, Bel Air, Mustang, E30, W123, R32, Beetle,
  Lada, HiAce; and the 13 tuned ones) only ever stand parked. Each is a file of its own that the car worker alone fetches; from afar it is `public/data/parked/<kind>.bin`, on a computer too, and it is built whole when the player
  is near one. After a change: `node tools/bake/parked-lods.mjs <kind>`. `tools/car-viewer/index.html?car=<kind>` shows one.
- One street car in eleven is such a car, or a quick one (`HERE_AND_THERE` in `src/world/parked.js`), in Hämeenlinna one in six of the car parks' cars (`tools/fin/cars.py`; none by the circuit).
- After a new recipe or a moved car: `python3 tools/hel/cars.py tidy` (Helsinki), `python3 tools/fin/cars.py` (Hämeenlinna), or a street car stands in it.

## Leaves, moss, creeper, reeds, birds and the wind (26 Dec 2026)
Helsinki has them from the same files as Hämeenlinna: `tools/fin/README.md`, "Nature under the northern lights". What is Helsinki's own is three lists: the squares' pigeons and crows
(`src/world/fin/flocks.js`), where creeper is at home (`HOME` in `src/world/housewalls.js`) and how much of a natural shore has reeds (`SHARE` in `src/world/fin/shore.js`).

## The lift up the Olympic Stadium's tower

Martin, 28 Dec 2026: "yes create a lift there, with jumpg off etc - helsinki stadium i mean", and of its map star "should then go near the tower lift". Tallinn's TV tower's lift and jump, made into a
kit any tower can take: `src/world/towersite.js` (the sums of a place: where the lift, the rail's gaps and the board are), `towerlift.js`, `towerjump.js`, `chuterule.js`.
- `src/world/hel/stadiontowersite.js` is the place: the lift on the forecourt, a deck 71 m up, the board towards the pitch, the target on its centre spot. A figure changed there wants
  `tools/hel/blender/stadiontower.py` run again (it asks node for the rail's line) and `node --import ./tools/draw-nothing.mjs tools/hel/stadiontower-test.mjs` (dev server, half a minute).
- The deck is made up: the real platform is 7.5 by 4.6 m. The roofs of the stands hold a car that comes down on them (`stadion.py`).
- No terrace lap there (too small) and no board on the server: the best landing is kept in the browser, as in Tallinn.
- Another tower is a site of its own, a deck, and a file like `src/world/hel/stadiontower.js`; `main.js` asks `tower`, the one of the page's city. `beam` is how bright the column of light is.
- `freeze-profile route=helstadion` drives in under it.

## The SkyWheel that takes a car round

Martin, 28 Dec 2026: "skywheel helsinki - make it possible to dfive on to it and then it will take you for a loop. you can use arrows to look rigth left and jump of at any time".

- What stands is `blender/allas.py`'s (legs, axle, deck, a ramp to the street and one to the quay, the booth, and what a car meets of them); what turns is `blender/skywheel.py`'s (rims and spokes, a cabin,
  the open gondola in the place of three cabins); how it moves is `src/world/hel/skywheel.js`, whose figures `R`, `HANG`, `SLOT` and `HUB` are the recipes' own: change them together.
- The gondola comes down for a car within 95 m, takes it at up to 40 km/h (no bus), goes round in 45 s and lets it go towards the street. The arrows turn the view, GAS pressed anew (or the
  handbrake) leaps the way one looks, BRAKE holds the wheel. Straight across near the deck, at least 37 degrees out of the wheel higher up: its rims stand along it. Nothing goes over the net for it: a
  page sees another player's car on the wheel by where that car is and turns its own wheel by it, or gives it a gondola of its own while our car rides.
- `python3 -I tools/hel/greencut.py allas` cuts the baked hedges and fences out of a landmark's `clear` without `green.py` for the whole city; `green.py` leaves them out by itself.
- `node --import ./tools/draw-nothing.mjs tools/hel/skywheel-test.mjs only=ride` and `only=leaps` (dev server, a minute each).
