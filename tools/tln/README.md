# Tallinn in Blender (22 Dec 2026, every Tallinn page's since 24 Dec)

What is part of it asks `TLN_PREVIEW` (`src/city.js`); `?city=tallinn&blender=0` is the city as it was, for a comparison.

Blender runs without a window: `pip install bpy==5.3.1` in a Python 3.13 environment, then `python tools/tln/blender/<file>.py`,
a minute or less each. The same recipe gives the same file.

| file | writes | what |
| --- | --- | --- |
| `blender/parts.py` | | the tool set: `Kit` (faces, boxes, bars, tubes, lathed shapes, any Blender object), `shade` (the dark where shapes meet, kept in the corners' colours), `facade` (a wall with real openings), `write` |
| `blender/tiles.py [kind ...]` | `public/data/tiles/<kind>.jpg` | fifteen tiling pictures of modelled stones, bricks, tiles, boards, kerb blocks, tarmac and gravel; metres a tile in `src/world/tiles.js` and `GRAIN` in parts.py (keep the two alike) |
| `blender/tiles.py heights` | `public/data/tiles/heights.webp` | how high the same stones stand (slabs, pavers, setts, flags, one under the other; it prints what white is, in metres: `TOP` in `src/world/tln/pave.js`), for `src/world/stone3d.js`; after a change to one of the four |
| `blender/things.py` | `public/data/tln/bake/things.bin` | furniture many places share: benches, picnic tables, bins, boulders, a basketball hoop, table tennis, an old lamp post, a notice board |
| `blender/velodrome.py` | `.../velodrome.bin` | the velodrome's stands, main building, tunnels, goals, benches, masts. `velo-tunnels.json` is the tunnels' and the ground's own lines, written by `node tools/tln/velo-profile.mjs` from the running game: run that first when `velodroom.js` changes them |
| `blender/start.py` | `.../start.bin` | the kiosk shelter and the curved wall by the laps' start |
| `blender/oldtown.py [side ...]` | `.../oldtown.bin`, `src/world/tln/remaster.json` | Raekoja plats: the town hall (`townhall.py`) and the houses round the square; one side by itself goes to `oldtown-try.bin` to look at |
| `blender/kadriorg.py` | `.../kadriorg.bin`, `src/world/tln/kadriplan.json` | Kadriorg palace, its gatehouses, forecourt walls, stairs, balustrades, benches and lamps, in the garden's own frame (`kadrimesh.js`); the plan has what the game needs of it: the walls' lines, the terraces' heights, where the balusters and the furniture stand |
| `blender/vabaduse.py` | `.../vabaduse.bin`, `src/world/tln/vabaplan.json` | Vabaduse väljak itself, off the low laser flights of 2022 and 2023: the Victory Column with the Cross of Liberty, its terrace, stairs, pits and walls, the concrete slabs, the amphitheatre, lamp masts, flags, the stairs up Harju hill; the plan has the floors the wheels stand on, the walls' lines and what stands in copies (`src/world/tln/vabaduseblend.js`; `node tools/tln-vabaduse-test.mjs`) |
| `blender/vabafronts.py [model ...]` | `.../vabafronts.bin`, its line in `remaster.json` | the houses round it: the City Government, the Art Hall, the grey house, the limestone house up Harju and St John's church, whole; one model by itself goes to `vabafronts-try.bin` |
| `blender/citywall.py [area ...]` | `.../muur-<area>.bin`, their lines in `remaster.json` | the old town's wall and 17 of its towers, and the walls and round towers of Toompea castle (13 areas, 4 to 180 KB each): `WALLS`, `TOWERS`, `CASTLE` and `ROUND` hold the heights, read off the low laser flights, and what street photographs show (arches in the wall, slits, roofs, the covered walk) |

In the game: `src/world/tln/bake.js` (`askBake` early, `yield* bakedModels(name)` in a queued job, then `bakedMesh` for one of a
thing and `bakedCopies` for many), `src/world/tiles.js` (`tiled(material, kind)`), and what sets the velodrome's and the start's
models down, `src/world/tln/veloblend.js`.

## A place's houses

A front is a recipe (`blender/fronts.py`: its width, its rows of windows, doors, shop windows, belts, cornice, gable, signs),
measured on street photos: `tools/tln/elevation.py list <the wall's ends>` finds the photos that see it best, `... draw` draws one
square on with a metre grid and the map's own walls over it, the camera fitted to a few ties. The photos stay out of the repo.
`blender/mapdata.py` reads the ground and the houses' scanned bodies from the map's squares, so a front stands on the map's own wall
and its roof is laid in tiles over the map's own roof. `blender/place.py` puts a place's fronts and roofs together (a model a side of
the square) and writes the bake and `src/world/tln/remaster.json`: where the place stands, which map houses it covers and which of
their walls and roofs are hidden, cut or painted in the new front's colour. `src/world/tln/remaster.js` does that in the game and builds the parts in the queue as the
car comes near, their lamps, ironwork and awnings seen only from near. A new place: a file like `oldtown.py`, and its name.

The town wall is the same with `blender/citywall.py`. What a car meets there stays `src/world/tln/citywalls.js`'s (its pieces are solids alone under the
switch) and the map's towers', but for the gate tower at the foot of Pikk jalg, whose way is open there as in life. Three towers are part of
a bigger house in the map: `STANDS` in `tools/tartu/houses.py` leaves their walls and roofs out of it (`houses.py -8_5` after a change). After a
change to any of it: `node tools/tln-wall-test.mjs` (dev server, a minute).

## The houses of the whole city

Tartu's way (`tools/tartu/README.md`): one recipe a house, one program for all (`src/world/tartu/houses.js`), Blender's parts near the
car. All of Tallinn and the villages round it, 84,000 houses in 894 squares, the Pirita-Kose lap's own with them since 27 Dec 2026 (`LAP_HOUSES` in `tools/tartu/frame.py`), but not what is
made by hand. The city's branch is in `tools/tartu/frame.py`; `TT` is a folder for the sources:

    python -I tools/tln/asum.py <estonia.osm.pbf>                                       # tools/tln/asum.json: the parts of the city (its head says from what)
    CITY=tallinn TT=/tmp/tl python -I tools/tartu/sources.py <estonia.osm.pbf> <E_401_hoone_ka.shp>
    python tools/tln/house-colours.py list /tmp/tl/images.jsonl           # wall colours of the outer parts off street photos
    python tools/tln/house-colours.py /tmp/tl/images.jsonl /tmp/tl/col    # tools/tln/house-colours.json (the centre's: walls.json)
    node tools/tartu/painted.mjs city=tallinn                             # tools/tln/painted.txt: what the painted fronts of hand-made places are
    CITY=tallinn TT=/tmp/tl python tools/tartu/houses.py                  # public/data/tln/town/houses

A house's kind comes from its map tags (material, use, storeys) and the part of the city it stands in (`MIX` and `tallinn_rule` in
`houses.py`: Kalamaja and Pelgulinn timber, Mustamäe panels, Nõmme villas), a colour no photo gave from the seen houses of its kind
near it. A house a street photo shows otherwise gets a line in `tools/tln/looks.txt`. The painted fronts of hand-made places
(`skinHouses`) take Blender's windows, doors and shop windows as Pärnu's do (`FINE_FRONTS`); those houses' other sides are the
recipe's, in the paint's kind and colours. The outer squares' roads and wall colours are in files of their own (`public/data/tln/sv`):
a tool that reads `vectors.json` and `walls.json` alone finds nothing there.

How old each house is and what it is finished with (23 Dec 2026; Martin, of Tartu's new houses: "same approach could be done for other
cities as well?") go before those rules, in the order and by the tools of `tools/tartu/README.md`, "New houses", with `CITY=tallinn TT=/tmp/tl`:

    python3 tools/tartu/ages.py                                           # tools/tln/ages.json.gz, off the old maps
    python3 tools/tartu/ehr.py get                                        # the building register, 67,000 houses, half an hour
    python3 tools/tartu/ehr.py pack                                       # tools/tln/ehr.json.gz
    python3 tools/tartu/slant/run.py cells 0 2   (and 1 2), then pack     # tools/tln/slant.json.gz, off the slanted air photographs
    python3 tools/tartu/slant/paint.py choose, read 0 4 (to 3 4), pack    # tools/tln/paint.json.gz, every house's paint off their small copies

- `plans.txt`: what the detailed plans ask, by the part of the city (`@ Merirahu`) or a street in it (`Kroosi tee @ Peetri alevik`).
- Tallinn's register presumes the year of whole quarters at once (`FILLERS` in `houses.py`: 1987, 1994, 1995, 2002): there the maps' word stands.
  And in the old quarters and Nomme the maps' own is not used (`tallinn_age`): their sheets draw Kalamaja as one block, and Nomme's villas under
  the pines not at all.
- A house of the old quarters with timber walls and stone, brick or plaster among its finishes is a Tallinn house, a stone stair between two
  wooden halves (`stonetimber`); all plaster over timber stays plain plaster.
- Houses of one builder's row look alike (`alike`): the same size within 60 m, the same windows, door and colours.
- `looks.txt`: 154 houses along the most driven streets, their stuff and colour read by eye off street photographs (`tools/tartu/fronts.py ... all`
  makes the sheets). On a new house only the colour counts.
- A colour sampled off a street photograph is a wall under a car's dull sky, dark and bluish: a grey one is taken lighter and warmer
  (measured on 107 houses that were read by eye too). A bright cyan is the sky.
- `paint.json.gz`: on the air photographs only a wall with the sun on it (30 m2 of it at least) and none of the map's trees before it tells its
  colour, and half of the strength that comes out is not the house's (`CALM` in `paint.py`). A house with both colours gets their middle, the nearest
  to what the eye saw (11.4 off in Lab on average, the street's alone 13.2, the air's 15.3, any other house's 18).
  A dark blue on an old house is a tree's or the next house's shadow and is not taken (`in_the_shade` in `houses.py`); on a new one it is graphite.
- `of_its_size`: no works hall, block or school as a wooden cottage, whatever the rest says.
- What a photograph saw goes to a house's neighbours only if it is a colour of that stuff (`usual`): white silicate brick seen in the shade
  is dark blue there.

## Everything built by hand

Tartu's forge (`tools/tartu/README.md`): `node tools/tartu/forge-dump.mjs <dir> city=tallinn at=places` writes down the boxes and tubes of
every hand-made place from the running game, `CITY=tallinn <venv python with bpy> tools/tartu/blender/forge.py <dir>` makes them anew
(`public/data/tln/bake/forge`, 111 pieces of some 50 places) and `src/world/forge.js` swaps the shapes. After a change to a place's code
its piece shows plain until both ran again for it (`--only <key>`). `&forge=0` without. A piece shows plain without a word when the game does
not know it by its sums: `node tools/tartu/forge-check.mjs city=tallinn` (dev server, 5 minutes) goes to every place and lists such pieces. Until
23 Dec 2026 66 of Tallinn's were (their colours' sums taken after the pastel pass), and 36 had been made against houses the place itself hides.

## Pavements, kerbs and stone streets

`<python with shapely and pyogrio> tools/tln/pave.py TAR_aluskaart_gdb_<date>.gdb --write` reads the city's own base map (Tallinna
aluskaart, the file `basemap.py` reads too) and writes `public/data/tln/pave/<square>.bin` (the file's
head says the format): each pavement's outline and what it is laid of, every road edge with a kerb, where it is let down, and the
streets laid in stone. The whole city in a minute (342 squares, 14 MB); the squares near the two timed laps are left out, and what
hand-made places lay, paint and kerb themselves: `node tools/tln/handground.mjs <cells.json> at=x,z;x,z` writes that down from the
running game, `python3 tools/tln/handground.py <cells.json> ...` makes `tools/tln/handground.json` of it. `--at x,z` one block. `src/world/tln/pavefile.js` loads a square's file with the
square; `pave.js` has its 160 m tiles near the car made (`pavetile.js`, on the shape worker: `src/world/shapework.js`; one mesh a tile, one material for all, its pictures the layers of one array) and
lifts the wheels by the same triangles; `roadtex.js` marks the stone streets in the ground's own picture, each with the way it runs,
and the ground's program lays the setts across it (`TLN_STONE` in `terrain.js`). `&pave=0` without the pavements and kerbs.
Check: `node tools/tln-pave-test.mjs`.

## What grows, and the gardens' fences

`<python with pyogrio, shapely, numpy, scipy, pillow> tools/tln/green.py TAR_aluskaart_gdb_<date>.gdb --write` (a minute; after `pave.py`,
whose squares and hand-made places it leaves out too) reads the same base map: every fence with what it is made of and its height
class (2,240 km), every hedge (650 km with those along fences), 2,195 flower beds in their outlines, 2,956 single bushes, and the kinds of the land in cells of
4 m. It writes `public/data/tln/green/<square>.bin` (2.2 MB for all 489; the file's head says the format) and `list.json`. The map does not tell
a picket fence from boards or netting from bars, so that is picked a garden at a time, the same all round one house; another kind for a
street is a line in the tool's `kind = ` rules, never in the game.
`src/world/tln/greenfile.js` loads a square's file with the square, `src/world/prn/yards.js` sets the fences (Pärnu's Blender panels; a car knocks
them down; none where a hand-made place has a solid already), `src/world/prn/greens.js` plants the rest with Pärnu's 20 Blender plants:
hedges, gardens round the recipe houses, lawns, thickets, reeds, graves, and the beds in six ways of planting (`bedPlants`). The ground
has bare earth and old leaves under them (`feet.js`). None within 1.2 km of a race track: a lap loads no file of it. Past the city's
border (Viimsi, Peetri, Saue) only the houses' own gardens grow. `&greens=0`, `&yards=0` without.
Check: `freeze-profile route=tlnnomme` (and `touch`), `drawn-lap route=tlnnomme`.

## A palace: Kadriorg

`src/world/tln/kadriblend.js` sets the models down and says what a car meets. The map's 2 m ground smears a 2 m wall into a bank, so
its points under a terrace are taken down as the square comes, and terraces, stairs and walks are laid over it for the wheels from the
plan's numbers (`world.addBump` without a kerb's knock). What the map has there itself (its walls, benches, lamps, the stone
forecourt that is gravel) is left out by `kadriWallHide`, `kadriClear` and `kadriVectors`. Check: `node tools/tln-kadri-test.mjs`,
`freeze-profile route=tlnkadriorg`.

## A shell: the song festival grounds

`<python with bpy> tools/tln/blender/laulu.py` (5 s) writes the arch, the singers' stand, the hall behind it, the wings and both towers
(`laulu.bin`) and the numbers a car meets (`lauluplan.json`). All of it measured in the arch's own frame from the Land Board's low laser
flights: the shell's surface is a polynomial fitted to them, the stand's rows, floors and parapets are read from them; colours and glass
from slanted air photos and street photos. `src/world/tln/laulublend.js` sets it down: the stand and the shell carry a car as slabs, the
walls under them are ledges with a top of their own (a solid's top would count from the shell over it), and the map's low walls across
both ways through under the wings go (`lauluWallHide`). The stone lines on the arena are `arenaLines` in `lauluvaljak.js`. Check:
`node tools/tln-laulu-test.mjs` (1.5 minutes), `freeze-profile route=tlnlaulu`, `drawn-lap route=tlnlaulu`.

## The airport

`<python with bpy> tools/tln/blender/airport.py` (4 s; `term`, `pier`, `park`, `walk`, `floor` or `north` alone writes a try) makes the
terminal with its ribbed roof, the glazed way north of it, the pier with its gates and bridges, the parking house's 1,093 twisted
fins, the covered walk and the deck's paving (`airport.bin`), and the places of all that stands in rows and of what a car meets
(`src/world/tln/airportplan.json`). Heights and lines from the Land Board's laser flights and slanted air photos, the rest from
Martin's street pictures. `src/world/tln/airportblend.js` sets it down; the deck itself, its ramps and its edges are
`airportdeck.js`'s as before. The deck's painted lines are strips of their own there (`deckLines` in `airport.js`), no picture. Its
small boxes go through the forge: after a change to `airport.js` both forge tools at `at=-2648,5300`. Check: `node
tools/airport-test.mjs`, `freeze-profile route=tlnairport`.

A test that runs the physics in Node writes `data.js` with what it imports through `writeWorld` (`tools/world-node.mjs`): a new
import of `data.js` gets its line there, or eleven such tests stop loading.

## Linnahall
`<python with bpy> tools/tln/blender/linnahall.py` (6 s) makes the hall from a plan of areas (`AREAS`, `KNOTS`: from v to v across,
s to s along, height, kind), read off the map's block, the Land Board's laser model and slanted air photos: every wall between two
areas is raised from it with its coping, its openings cut through (`hole(...)`), every top laid (paving with moss, worn felt, blue
sheet), then the stairs, the blue barrel over the sea doors, vents and rails (`linnahall.bin`), and the numbers a car meets
(`src/world/tln/linnahallplan.json`). `src/world/tln/linnahallblend.js` sets it down and puts right what the map has wrong there: two
courts with a lid nobody sees, the west side's roofs (over 32 m outside their map square, so a car went through them), the walks
round the halls and the stairs up the banks and down into the southern courts, all to be driven. The flights over the top, the helipad
and the tunnel are `linnahalltop.js`'s and `rumbi.js`'s as before. After a change to those both forge tools at `at=-5244,1890;-5236,2070`.
Check: `node tools/tln-linnahall-test.mjs` (what is drawn on top is what a car stands on, every 1.5 m), `freeze-profile
route=tlnlinnatop` and `tlnlinnahall`.

## The seaplane harbour (Lennusadam)

`tools/tln/blender/lennusadam.py` is the hangar in its own axes (`lennusadam.bin`): the domes from tables of the laser's heights, the arches,
lanterns, towers, the tall steel doors. `harbour.py` is what lies before it (`harbour.bin`, 12 s): the icebreaker Suur Tõll, the five ships
on land and the one at the pier, buoys, drums, masts, flags, the pen, the café, the playground, and the quay with its pier in setts. A ship
is a `Hull`: half her breadth, her deck's height and her keel as tables along her length, how full she is and how far bow and stern draw in;
`draw(bands)` paints her side from level to level, `words`, `ports`, `rail` and `band` lay letters, portholes, rails and slanted stripes
on it. Where each lies, her outline, decks and masts are the laser's (2022 and 2023), her colours street photos'. The numbers a car
meets go to `src/world/tln/harbourplan.json`. `src/world/tln/lennusadamblend.js` sets both down, lays the map's ground under water outside
the quay's wall and 0.3 m under its setts (`world.onSectorGround`; the car stands on a slab at the setts' height), and levels the playground.
The pavements of `pave.py` leave the quay out (its outline is the last polygon of `handground.json`).
Check: `node tools/tln-harbour-test.mjs`, `freeze-profile route=tlnlennu`.

## Landmarks one drives into (27 Dec 2026)

Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan etc. focus on
main landmarks and sightseeing places like linnahalln in tallin". Tartu's halls (`tools/tartu/README.md`, "Shopping centres and halls one drives into"), each a recipe over
`tools/tartu/blender/halls.py` with `city='tln'`, a line in `src/world/tln/halls.js`, its drives in `src/world/tln/halls/drives.mjs`. What several of them share (deep doorways and
passages, posts with a foot over the road, domes, lofts, lamps, pews, vaults, glass walls, seats, signs, show cases) is `tools/tln/blender/insides.py`.

| place | recipe | what is known | what is made up |
| --- | --- | --- | --- |
| Linnahall | `linnahallin.py`, outside `linnahall.py` | by the architects' own plans of both levels (archiweb.cz; a thesis of 2021 at TU Delft drew the lower one anew) and photographs of 1980 and since: the half round hall of ochre seats before a round stage, its ring half way up and its ways out through the upper rows, the white shells over it, the round wall between hall and foyer, the broad stairs behind the stage, slatted foyers with their stairwells of stone, the rink with round corners and stands all round, its ceiling of shells | how deep the rooms are where the measured outside is wider than the plan, slopes for steps, the slopes down to the ice, the ice hall's two gates, the two doors to the sea, the curtain's pattern |
| Seaplane hangar | `lennusadamin.py`, its painted things `lennuart.py`, outside `lennusadam.py` | by the architects' own plans of both floors (KOKO's, archdaily.com 780358) and photographs: the three domes with their pale streaks, vaults, piers and lanterns, the doors on three sides, the footbridge with its arch and ramps, the café and its stage over the lobby, Lembit across the middle, the seaplane, the ice yachts, the wreck, the buoys, mines and torpedoes on their islands, the floor painted as a sea chart, the guns | what each screen shows, the desks, the bridge's slope (its real one is steps at one end), the west doors open wider |
| Airport | `airportin.py`, outside `airport.py` | three street doors, arrivals and departures, the pier and its gates, the glass room at its end, how many desks, lanes and belts; after photographs the pier's white girders with panes of daylight, its floor of grey boards laid as a fish's bones, the yellow cubes of the gates, the piano by the bookshop, gate 5's golden bull, the shop one walks through behind security with its round black ceilings and woven lampshades, the lounge | every wall inside, so how hall, belts, security and shops lie to one another, at which gate most of that stands, the way down to the apron |
| Alexander Nevsky | `nevski.py`, its paintings `nevskiart.py` | outline, eaves, ridges, domes, three porches with their doors, three altars; after some 35 photographs the carved white and gold screen before the altars with its icons, the painted arches, the blue vaults, the tiled floor, the icon cases and the great lamps | the pillars' exact places, the rooms by the choir, what each painting shows |
| Kadriorg palace | `kadriorgin.py`, its painted things `kadriorgart.py`, outside `kadriorg.py` | after the plan of the main floor in the museum's own guide (kadriorumuuseum.ekm.ee) and some 40 photographs: the great hall of two storeys with its fireplaces, stucco and ceiling, the banqueting hall along the garden with its green walls, the front rooms with their doors in one line, the stairs' halls, the low street door a storey under the garden's | slopes for the stairs, doors on the round 3.4 m wide and the ways in 4.2, which picture hangs where, the shop on the low floor; the bathers of the ceiling's painting are left out |
| St Olaf's | `oleviste.py`, its painted things `oleviart.py` | outline, tower, eaves and ridges, the pillars' rows, the choir's slender ones, the tower's walls, west door and south porch; after some 50 photographs the cream and white walls, brown ribs, closed oak pews, stone gallery and organ, the pulpit, the lamps with their arms, the altars | the other walls' thickness, the arches by the Lady chapel, a middle way as wide as a car needs, what the paintings show |
| Baltic station, the tall hall | `baltijaam.py` | the block, the covered way to the commuter trains, the canopies, the bridge to the hotel, roofs, the front; after a photograph of 2006 on the owner's page of the station's history (goproperty.ee) the white hall along the street's glass, its steel frame, the stair of frosted glass, the ticket windows as a warm strip, the board on the balcony; that page: the wall of the station of 1870 still stands inside | how the low part, its limestone arches and the way of shops lie to the hall, which shop is where, the doors' places but the street's |
| Baltic station, the domed hall | `paviljon.py` | outline, the shell's height and curve by the laser scan; after photographs of 2016 and 2022 the shell without a pillar over the whole hall, its arches of windows, the ledge with its railing, the grey granite pillars, the floor of pale terrazzo with dark lines; since May 2022 Elron's ticket office and waiting room are here | how the wing to the south is shared out (its shops really are in the house), the court's umbrellas, the ticket windows' own wall |
| KUMU | `kumu.py`, its painted things `kumuart.py`, outside also `src/world/tln/kumu.js` | the sickle's circle and the long block by the laser scan, the court and the way down into it, the garden terrace a storey higher; after the museum's own map of its court and some 35 photographs the limestone wall along the curve and the copper one over against it under the glass roof, the long ramp up between them with its two concrete bridges, the foyer's dark floor and mezzanine, the shop behind glass, the great hall with its slanting skylights, the galleries with oak on the floor | how far each room reaches (no plan with measures was found), every picture, that the great hall and the galleries are driven into from the corridor and the terrace |

Doors are widened to what a car needs (4.2 m at least), steps made slopes. A floor plan that could be measured was found for the seaplane hangar, Kadriorg's main floor and Linnahall alone.
- The outside of a place with a recipe of its own stays that recipe's: it leaves the doorways open and the inside is set behind them. A shape of the outside that stands within a driven
  hall shows purple there (it has the evening's light, not the hall's): start it above the rooms.
- `hallsClear` (`src/world/tartu/halls.js`) takes the map's lamps, signs and bins out of the way of each door, 14 m to both sides of it; its trees and bushes go with the walls inside `hide`.
- `<python with numpy and shapely> tools/tln/groundcheck.py <name>` prints where the map's ground stands up through a floor (it is dug away by the recipe, `sunk`); with
  `PHONE=1` as a phone draws it, in triangles of 4 m: there the floors along a buried wall are cut out of the drawn ground (`phonecut`, `src/world/groundcut.js`). Both say 0 for every place.
- The second pass (the same day; Martin: "a realism update to all the insides ... use whatever tools needed to get photos or layouts"), place by place, by photographs and plans for looking at only:
  - A place's own painted things (icons, a patterned floor, stained glass) are one picture of 1024 px, painted by `<place>art.py` over `artkit.py` (shapes, curls, lettering, saints without faces of
    anybody; a second or two): `public/data/tln/bake/halls/<place>art.webp`. The recipe says `art('<place>')` and lays a piece `R[...]` of it with `paint` (on a wall), `lay` (over any surface)
    or `paint_shape`; the part `lit art <place>` is the light baked in times that picture (`bakeMat` in `src/world/tln/bake.js`). Pieces stand 8 px and more apart: each has a margin of 4 round it.
  - `parts.hold(0.1)` at the inside's start keeps the real colours (without it every colour goes to the game's pastel), and `finish(power=...)` is found by a picture: pale walls with the usual
    1.3 burn out. A lamp stands clear of its own metal, or that burns.
  - Its light is Blender's own (`tools/tartu/README.md`, "The light inside, and real floors"): `QUICK=1` for a look, the whole bake alone on the machine, some 11 minutes for the hangar.
    A piece that is bent (a shell's corner between a dome and its arches) is given in triangles: its light is worked out on a flat sheet, and one end of that lay behind the shell, black.
    A dark painted floor mirrors nothing one can see at a stone floor's strength: `shine(..., k=1.3)` there.
- Checks: `node tools/tartu/malls-test.mjs city=tallinn [name]`, the outside's own test, `node tools/tln-parity.mjs area=lap` and `area=velo` (a hall is nothing to a lap), `node
  tools/freeze-profile.cjs route=tlninside q=city=tallinn` (and `touch`), `node tools/phone-lap-memory.cjs track=tlninside q=city=tallinn`, `node tools/coplanar.mjs public/data/tln/bake/halls <name>`.

## The ferries at the passenger port

Two ships at their own berths by the D-terminal (Martin, 25 Dec 2026: "add a tallink and a silja line ship to tallinn port aswell, blender
realism"), live for every Tallinn page: Tallink's Megastar with her bow to the car ramp, and across the quay from her the Silja Europa in
Silja Line's colours of 2011 (in 2020 her side said TALLINK). Both lay there side by side in the Land Board's laser flight of 2020: where they lie,
their outlines, decks, funnels and masts are read off it, their windows, boats and colours off photographs, which are not in the repository.
- `<python with bpy> tools/tln/blender/ferries.py [megastar|silja]` (some 20 s a ship) writes `bake/megastar.bin` and `silja.bin`; the figures it goes by are
  `ferries.json`, what is painted on a side (bands, letters, the wave, the seal) is `shipskin.py`. The small things (window frames, railings, boats)
  are parts of their own by where they stand along her, so the game draws only the near ones.
- `<python with bpy> tools/tln/blender/dquay.py` makes what is between them: the quay's wall and its strip of concrete, fenders, bollards, ropes, mooring
  towers, the gangways from the terminal to the ships' doors, the ramp up to the Megastar's bow, trailers (no firm's name) (`bake/dquay.bin`), and the
  numbers a car meets (`src/world/tln/ferryplan.json`). What holds the ramp up is a pier (`PIERS`), never a solid: a solid under a deck stops a
  car up on it too.
- `src/world/tln/ferries.js` sets it down in the queue as the car comes within 700 m (no lap passes within 4 km): the ground is levelled to
  the wall, the ramp is a deck of its own, a ship's side is a row of boxes. The survey's lamps and signs that stood where the ramp is now are
  left out (`fyClear`). `&ferries=0`: the bare quays, to compare.
- Check: `node tools/tln-ferries-test.mjs` (45 s), `freeze-profile route=tlnport q=city=tallinn` (and `touch`), `drawn-lap route=tlnport`.

## The TV tower and its garden
`<python with bpy> tools/tln/blender/tvtower.py` (12 s) writes two files from the numbers `teletorn.js` and `teletornfront.js` have:
`tvtower.bin`, the round building (panels, windows let into the wall, balcony, slatted saucer, what stands on its roof), the shaft's
round windows, the collar, deck, lattice and mast, built within 900 m of the car; and `tvgarden.bin`, the entrance walk with its halls
and the glass wall's frames, the plaza's kiosk, tanker and ambulance, the playground, the café and the flags, built within 450 m.
Neither on a lap. `src/world/tln/teletornblend.js` sets them down. What a car meets, the panes that break, the lawn roof, the lift, the
terrace's near detail and the jump are the old files' own: change a shape's place there and in the recipe both.
Check: `node tools/tower-front-test.mjs`, `node tools/tower-glass-test.mjs`, `freeze-profile route=tlntower`.

## The towers on Tartu maantee and Rävala

`blender/citytowers.py` makes nine houses into two files, because a model's corners reach 160 m from its point: `citytowers` (Tornimäe,
Maakri torn with the old house at its foot, SEB, SKYON, the Radisson Collection, the hotel at Laikmaa 5) and `cityplaza` (the
striped flats at Maakri 36, Postimees, City Plaza). A name after the command tries that one alone and writes nothing.
- The map's own houses give the shape: `walls()` joins a house's upright triangles into planes (the biggest triangle of a plane says where it
  stands; the scan's walls step by some centimetres, and planes left apart drew a pale seam across the glass), `roofs()` lays the
  tops. Every map wall of such a house is hidden (`PL.house(..., hide=True)`), what a car meets stays the map's.
- Glass is a program, not a model (Martin, 24 Dec 2026: "revamp the end of tartu mnt in tallin with its nice shiny buildings";
  `src/world/curtain.js`). A wall of it is one flat piece whose corners count its panes and floors (`Wall.curtain(area, kind, bay, row)`, part
  `curtain <kind>`); the program draws the bars, floor lines and panels under the windows, shows how far they stand out as one looks along the wall, and
  mirrors: the car's own look round or the sky (the environment the cars' paint reads), clouds, and a made-up row of houses across the street,
  each pane leaning a little its own way so the picture breaks from pane to pane. Behind it the rooms of the picture `panes`
  (`blender/tiles.py panes`, 8 windows by 8 floors). A new tower's glass is a line in `KINDS` there: a pane's size, its bars, how strongly it mirrors, its
  tint. One program for all kinds, no picture more, and a tower is some hundreds of triangles where its bars were thousands. A window of a plain
  wall is one such piece too (`win` in `tartumnt.py`; kinds `window`, `windark`).
- `blender/tartumnt.py` makes the houses at the street's end into two more files: `tartumnt` (Tartu mnt 18 with Marsh and Bigbank, Tartu mnt 16
  with Pindi, the yellow house at Tornimäe 7, Novira Plaza, OlyBet) and `stockmann` (Stockmann and the ribbed Melior house beside it).
  `Path` there is a wall that goes round a corner (a drum, a round corner), `word` letters that follow it.
  `tools/bakelab.html?name=tartumnt` shows them alone, with a sky for the glass to mirror.
- SKYON's panes are triangles, each a pane of its own to the glass (`curtain shard`: its colour, its lean). It is newer than the map: its outline, roof (98.5 m) and place are read off the laser flight of 2023, and `Place.block` hands the car
  its walls and roof (`blocks` in `remaster.json`). On the ground the map has its foot.
- `ravala.js` and `liivalaia.js` leave their painted walls off the houses that are Blender's.

## The kart track by Harku lake (FK Keskus)

`blender/fk.py` makes what stands round the track into `fk` (the long house with its terrace and porch, the garage with the karts'
shelves, the lap counter's hut, the paintball field's shelter, huts, chapel and lookout, the board, the barrier with its banners, the kerbs) and
`fkthings` (a pile of tyres near and further off, stacks of four to six, a kart: copies). A name after the command tries that one alone
and writes nothing. Read off the Land Board's 10 cm air photo and its
slanted ones from four sides; the houses stand on the map's own walls.
- The pieces are drawn in a `Loc` frame: `a` along a wall, `b` across it. A face that looks towards +b reads left to right with `a`;
  one that looks the other way needs `L - a`, or its letters come out backwards.
- `sheet()` is a wall of profiled steel or boards with its openings, `lid()` a roof of the same, `letters` and `badge` the painted signs.
- What a car meets beside the old shapes (the barrier between the straights, the pit rail, the hut's counter, the shelter's end, the blue
  fence) goes from the recipe into `src/world/tln/fkplan.json`; the tyres, kerbs' feel and the track's edge are `fkkart.js`'s own, as they were.
- `src/world/tln/fkblend.js` lays the copies: the nearest 110 piles fine within 45 m (a phone 26 within 24 m) over the plain ones,
  filled again every 6 m; stacks and karts fine within 70 m (30). The lamps, net fences and the hedge's boxes are the forge's.
Check: `freeze-profile route=tlnfk` (and `touch`), `drawn-lap route=tlnfk`.

## Street furniture

Tartu's (`src/world/streetforms.js`, `tools/tartu/blender/street.py`): the map's lamps, signs, benches and bins near the car, all over
Tallinn but for what stands by the Pirita-Kose lap (`plainOnly`).

Where they stand is the survey's (`props.json`, a square's `sv` and `bm`), put off the road as it is drawn by `node tools/roadside-dump.mjs tallinn /tmp/tln.json` and
`python3 tools/bake/roadside.py city=tallinn /tmp/tln.json` (Tapa's with them): run both after a new survey or a new bake of the streets.

Looking at a model by itself: `tools/bakelab.html?name=start&models=shelter` on the dev server.

Checks: `node tools/tln-parity.mjs` (nothing a car meets differs), `node tools/drawn-lap.cjs "q=city=tallinn" route=velo`
(nothing made or sent inside a drawing), `node tools/pirita-audit.cjs lap=velo` and `lap=kose` (nothing built on a lap),
`node tools/phone-lap-memory.cjs track=kose` (an iPhone's memory). A place in the city: a drive through it, `node
tools/freeze-profile.cjs route=tlnold "q=city=tallinn"` (and `touch`), and `drawn-lap.cjs route=tlnold`.

## What the ground is made of

`cover.py TAR_aluskaart_gdb_20261027.gdb --write` (75 s, three processes; `--at -12_14` a square alone) reads what the base map says of
every metre between the streets and writes `public/data/tln/cover/{sx}_{sz}.bin`, 4.1 MB in all, some 11 KB with a square; how the file is
laid out is at the tool's head. Two things from it, in the squares whose streets are painted from the base map (`basemap.py`'s, none
within 1.2 km of the two laps) less the hand-made places' own ground (`handground.json`) and what lies under a bridge:

- the 1 m grid of surfaces put right as a square loads (`mendSurfaces`, `src/world/tln/coverfile.js`): 610 hectares of tarmac yards the
  wheels took for grass, 310 of gravel and earth, 140 of lawns they took for tarmac. Strips under 3 m are left: they are the wobble of two grids.
- the ground under what the map has as built is told by what lies round it (lawn, tarmac, a big plot gravel with a tarmac rim), for the
  house or canopy the game has not; where it has the house, only the foot of its walls (`plot`, `stands`).
- the shapes painted into the square's road picture (`src/world/roadtex.js`): what is known to be green gets a green of its own under any
  street's (`LAWN`), which the ground's program lays as lawn whatever the air photo's colour; gravel and earth yards are gravel and
  earth; yards of concrete are paving stones or half-metre slabs along the yard's long side (`pavers` in `src/world/terrain.js`).

`&cover=0` leaves it all out. After `basemap.py`, a new bake of the squares, or a change of `handground.json`, run it again. A yard the
map has wrong is mended in the tool, never in the game.

## No bump in a street's own ground

The very last after any new bake of the squares (26 Dec 2026): `python3 tools/bake/street_bumps.py city=tln` (some 3 minutes; `tools/hel/README.md`, 15), then
`node tools/street-bumps-test.mjs city=tallinn`: 3,174 places before, 287 after, some 40 of them at the map's edge. The trams go along with the ground (`tramlines.json`), so it runs after the trams' tools
(below) too, and their cuts and the tunnel's mouths stay as `railground.py` made them. Nothing within 150 m of the Pirita-Kose lap and the velodrome or 60 m of Tapa's track is touched.

## The trams

56 trams on the six lines T1 to T6 (26 Dec 2026, Martin: "add trams (tallinn specific) etc to tallinn aswell?"), each where the clock all players share says it
is: no message, no list of them anywhere. `&lines=0` leaves the trams out, `&rails=0` the tracks and the wires too (then the old painted rails show).

| file | what |
| --- | --- |
| `rails.py` -> `public/data/tln/rails.json` | the tracks, what they lie in, their poles and wires, from OpenStreetMap's lines on the game's own ground; drawn by Helsinki's `src/world/hel/rails.js` |
| `railground.py` | the ground itself where a square has it wrong for a tram: the cut and the ramp to the tunnel by the airport, Kopli, Tondi |
| `railpave.mjs` | how high a tram's own strip stands over the street (12 cm along 9 km, off the pavements' tiles), written into `rails.json` as `k` |
| `tramlines.py` -> `tramlines.json` | the ways, the stops and the timetable: Riga's tool (`tools/riga/lines.py`) with Tallinn's lines; a tram every five minutes on each |
| `tramdecks.py` | the inner parapets of the Pärnu maantee viaduct, which stood on the rails |
| `blender/railcars.py`, `railpaint.py` -> `bake/railcars.bin`, `.webp` | the four trams and the orange train, their shapes and one picture with the shade baked in; the kit is Helsinki's; after a new paint `python3 tools/bake/leaf-small.py` (phones have it half as wide and high: `railcars-s.webp`) |
| `src/world/tln/lines.js` | which kinds there are, how each is made up, which line has which; drawn and moved by `src/world/lines.js` |
| `src/world/tln/tramtunnel.js` | the tunnel's two mouths and the walls of its cut |

After a new bake of the squares, the pavements or the survey, in this order (a dev server for the two with a browser; some minutes in all):

    python3 -I tools/tln/railground.py                            (first of all, on fresh squares)
    python3 -I tools/tln/rails.py
    node tools/tln/railpave.mjs
    python3 -I tools/tln/tramlines.py ways,apart,ways,gaps,ways
    python3 -I tools/tln/tramdecks.py
    node tools/riga/lines-heights.mjs city=tln
    python3 -I tools/tln/tramlines.py times
    node tools/riga/lines-clear.mjs city=tln /tmp/finds.json      (goes along each line in the running game: what would a tram drive through?)
    python3 -I tools/tln/tramlines.py clear,greens /tmp/finds.json
    node tools/riga/lines-test.mjs city=tln                       (every second of the round: no two meet, none leaves the rails or stands steeper than it can)

Then `roadside.py` (above), which puts a wire's pole off the carriageway. Nothing of it is within 1.2 km of the two laps. A tram stops for nothing: a car in its
way is shoved off the rails. A wrong colour is mended in the paint, a wrong way in `tramlines.py`, never in the game. Tallinna Transport's
badge and name are on them (`tltname.py`, the buses' own drawing), on the bus shelters' boards and timetables too; none on the orange train. No numbers, nobody
in them, and no bell (nobody asked for sounds).

### The railway and its orange trains

The same file of tracks holds the railway (26 Dec 2026): 250 km of it with masts, portals and wires, 34 platforms, and some 15 orange trains on the three ways out of the main
station: west by Nõmme and Laagri, east by Ülemiste, south by Liiva. A train comes in, stands at its platform and goes out the other way as a train of the line back (`first` in
`src/world/riga/timetable.js`). South of Liiva there is one track for both ways, so there the next one comes when the last has left.

| file | what |
| --- | --- |
| `rails.py railway` | the railway laid in beside the trams' tracks, which stay as the file has them. It has bridges of its own where the ground under a track falls into a street (`dips`); on the map's own decks it lies on those, its wires with it (`onto`) |
| `platforms.py` -> `platforms.json` | the platforms where the base map has them, their height by the track beside them; drawn by Helsinki's `src/world/hel/stations.js`, and at Ülemiste by the place's own code |
| `trainlines.py` -> into `tramlines.json` | the three ways there and back, the stops, the timetable |

After the trams' steps above, in this order:

    python3 -I tools/tln/rails.py railway                         (four minutes; it may run again on its own file)
    python3 -I tools/tln/platforms.py
    python3 -I tools/tln/trainlines.py ways
    node tools/riga/lines-heights.mjs city=tln file=train
    python3 -I tools/tln/trainlines.py times
    node tools/riga/lines-clear.mjs city=tln /tmp/finds.json trains
    python3 -I tools/tln/tramlines.py clear,greens /tmp/finds.json
    node tools/riga/lines-test.mjs city=tln

Nothing of it is within 2 km of the two laps, and none of it is fetched there (`tramsNear` in `src/world/tln/lines.js`: `LAND` has a box for each stretch of line).

## Broken edges of tarmac (26 Dec 2026, `?fin=1`)

After a new bake of the streets, the kerbs or a place's own ground, dev server running: `node tools/roadside-dump.mjs tallinn <dump.json>`, then
`python3 -I tools/bake/roadwear.py city=tln dump=<dump.json>` (under a minute; `wear/` and `src/world/tln/wearlist.json`, Tapa's with them).
An edge that lies wrong is mended in that tool, never in the game (its head says how they are found).

## The Pirita-Kose lap in Blender (27 Dec 2026)

Everything that stood beside the lap as plain shapes, and its houses. `&lapblend=0` shows the lap's things as they were, `&blender=0` the houses too. Nothing here changes what a car
meets: heights, solids, rows and kerb lines stay in the game's own code, and only the drawing asks for these files.

| file | what |
| --- | --- |
| `blender/pirita.py` -> `bake/pirita.bin` | the shapes laid along the lap: straw sacks round the trees, tape stakes, a tyre and its stack, padded posts, bollards; `src/world/tln/lapshapes.js` hands them out |
| `blender/piritakeskus.py` -> `bake/piritakeskus.bin` | the Pirita Keskus by the road, its planters, advert stands and the sign gantry; set down by `src/world/tln/piritakeskus.js` |
| `bake/forge/tln-pirita-*`, `tln-piritasild-*`, `tln-selver-*`, `tln-tyredraw-*` | rails, start gantry, timing tower, both bridges, the Selver, the boards behind the tyres: the forge's |
| `src/world/tln/kerb.js` | the kerbs as stones with joints and a paved top, on the same line and at the same height |

After a change to a hand-made place by the lap: `node tools/tartu/forge-dump.mjs <dir> city=tallinn at=pirita`, then `CITY=tallinn <venv python> tools/tartu/blender/forge.py <dir> --only <key>`,
then `node tools/tartu/forge-check.mjs city=tallinn`. Then the lap itself: `node tools/tln-parity.mjs area=lap` in parts, `area=velo`, `prove=1`, `node tools/pirita-audit.cjs`
(a second lap builds nothing), `node tools/drawn-lap.cjs q=city=tallinn`.

## A house drawn twice (28 Dec 2026)
Martin, of Stockmann's brick strips and of Linnahall's helipad: "flickering heavily". What a recipe draws over a house of the map goes only while the map's own walls there are hidden, or both lie in one plane:
- `houses` in `remaster.json` hides the colour survey's points (`public/data/tln/walls.json`) within 30 m of the house's middle, and each triangle goes to the nearest point. A large house may have a point further off, round
  which its walls stay: it gets a line of its own there (Stockmann, Postimees). Two houses can bear one number: then `reach` keeps the line to its own (SKYON's foot).
- What a place's code still draws itself (`linnahalltop.js`) asks `LH_BLEND` or the like before it lays anything where Blender's paving is now.
- `tools/same-place.mjs` lists such pairs for the halls.
