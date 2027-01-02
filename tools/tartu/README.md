# Tartu, house by house and kerb by kerb

Every Tartu page's since 24 Dec 2026 (`TOOME_PREVIEW` in `src/city.js`; `&toome=0` off, `&blender=0` the whole page as it was), Martin, 22 Dec 2026: "perhaps try the city
centre streets and houses lika küüni, rüütli magasiini and all the neghbourhood, also do karlova aswell and then lets see",
then "use blender to convert thes" and "include in these areas real life pavement, kerbs, with correct heights etc. do not
change any kerbs in the track". The first eleven squares (`FIRST` in `frame.py`) are the centre, Karlova and the lap's; that
night, "tartu looks also absolutely amazing. totally next level look. feel free to tackle all the rest of the city too", the whole
map (`HOUSE_SQUARES` in `src/city.js` says yes to every square). No kerb or walk within 45 m of the Toomemägi lap, Majoraadi, the
drag strip or where the ERM's jump lands.

## In order

1. `python -I tools/tartu/sources.py <estonia.osm.pbf> <E_401_hoone_ka.shp>`: the Land Board's houses and OpenStreetMap's
   houses, shops, ways and crossings into the work folder (`/tmp/tt`, or `TT`). Never in the build.
2. What the photographs say of the houses. `tools/realism/list_images.py <images.jsonl>` lists them (Mapillary, a quarter of an
   hour), `seen.py <images.jsonl> <workdir>` samples the walls' colours into `seen.json`, and `SMALL=2 fronts.py <images.jsonl>
   <workdir> all 4000` cuts out the houses a photograph shows in the open, 90 a sheet, each with a swatch of its sampled colour;
   read by eye, two letters a house (its kind, its colour), into `kinds.txt`, which `kinds.py <workdir>` makes into `looks-city.txt`. The first eleven
   squares' `looks.txt` was read off bigger pictures (`fronts.py <images.jsonl> <workdir> 3_7`), colours and all.
   What the city says of the new ones (23 Dec 2026; Martin, of Kvissentali: "the architecture for instance in kvissentali, tartu is
   more funk style. can you check perhaps detailplaneerings ofr tartu areas and let that guide the architecture?"), three more
   files that `houses.py` reads, below in "New houses".
3. `python tools/tartu/houses.py [square ...]` (some minutes for the map, four squares side by side; given squares alone leave the
   others' rows as they are): `public/data/tartu/houses/*.bin` and `looks.bin`. Houses no photograph shows go by the rules
   `tartu_rule` (and in the first eleven squares by those they were made by, so they stay as they were looked at). Reads the map's own houses (`walls.py` takes the LOD2 triangles apart into walls) and `looks.txt`, what was
   read off the street photographs house by house (`fronts.py` cuts the photographs out into sheets to read from), and
   `painted.txt`, what the houses painted by hand (`skinHouses`) are painted as (`node tools/tartu/painted.mjs` on a dev server writes
   it: run it again after such a place's houses change), so their other sides are of the same kind and colour. Behind the fronts
   two places on the lap hang up to a height of their own (`WALLS` in vallistreet.js and baeristreet.js) it lays no eaves and prints
   which: those names are `TALL` in baeristreet.js.
4. `<python with bpy 5.3.1 and Pillow> tools/tartu/blender/houseparts.py --samples 48` (a minute): the 36 shared parts into
   `public/data/tartu/bake/`; then `node tools/tartu/partsfar.mjs` (a second), the simpler forms of the heavy ones for past 80 m.
5. `python -I tools/tartu/kerbs.py <folder>`: where the kerbs stand and how high, into `kerbs.npz` (`N` sheets side by side, 3; half
   an hour). The 155 sheets of the low flight with streets or houses on them (`<sheet>_2024_madal.laz`, from sheet 480 on `_2022_`, 38 GB:
   the 77 of the city first, the villages out to Äksi and Külitse since 24 Dec 2026) are fetched one by one
   into the folder and let go again, only their ground points near a street kept. They come from the Land Board:
   `https://geoportaal.maaruum.ee/index.php?lang_id=1&plugin_act=otsing&page_id=614&dl=1&kaardiruut=<sheet>&andmetyyp=lidar_laz_madal&f=<sheet>_2024_madal.laz`.
6. `python tools/tartu/walks.py`: the pavements and kerbs as the game has them, a file a map square in `public/data/tartu/walks/`. Needs no
   flight, only `kerbs.npz`. `AT='x,z,r' PNG=prefix` draws them over the air photo.
7. Fences, hedges and what grows (24 Dec 2026; Martin: "Would it be possible to add the blender look with correct facades to everywhere in the
   map in tartu"), Pärnu's tools: `CITY=tartu python tools/prn/yards.py lines <folder> <sheet> ...` finds the fences and hedges in the same sheets
   (best with step 5, a sheet at a time: down, both, away), `CITY=tartu python tools/prn/greens_zones.py` says what each 4 m of land is
   (OpenStreetMap's and the Land Board's lists; one minute), `CITY=tartu python tools/prn/yards.py write` puts both into `tools/prn/town/` and cuts them
   into a file a map square, `public/data/green/`. `handmade.py` says where nothing of it may stand: 1.5 m round every piece a place was built by
   hand with (read off the forged pieces), 50 m round the four laps. `TOWN` in `src/world/townfine.js` has the game's rules for Tartu.

After a new bake of one of the squares: 3 and 6 again, and last `python3 tools/bake/street_bumps.py city=` (no bump in a street's own ground: `tools/hel/README.md`, 15). After a new hand-made place: 7's last two. After a change to a street's width or line: 5 and 6.

## New houses, by the detail plans

A house of this century is no old one: without a photograph the rules gave Kvissentali carved timber casings, where the plan says
"Keelatud on palkmaja ehitamine". What a new house looks like is decided in this order: what a street photograph says (`looks.txt`,
`kinds.txt`), what its own walls show on the slanted air photographs, what the plan of its street asks, the rule most plans share.

- `python3 tools/tartu/ages.py` (some minutes): when each house was built, from the Land Board's old maps of about 1950, 1963, 2003
  and 2009, into `ages.json.gz`. Every other tool here asks it which houses are new.
- `plans.txt`: a line a street or two of the city's detailed plans (detailplaneeringud), the plan named: which kinds of house, how many of a
  hundred. Read by hand from the register (`info.raad.tartu.ee`). A new plan is a line there.
- `python3 tools/tartu/slant/run.py cells 0 3` (and `1 3`, `2 3`), then `pack`: every new house's walls cut out of the Land Board's
  slanted air photographs (up to four ways), laid straight, tied to the house's own corners and read: the wall's colour, its
  second stuff's, the openings and the panels in metres, into `slant.json.gz` (no picture kept). A cell of 300 m is one to three minutes;
  the cells with the most new houses first, those not read yet fall to the composed fronts.
- `python3 tools/tartu/slant/paint.py choose`, `read 0 3` (and `1 3`, `2 3`; three hours for Tartu's 1,857 photographs), `pack`: the colour of every other
  house of the map, old and new, off the site's small copies of the same photographs, into `paint.json.gz` (24 Dec 2026; before it two in three houses
  outside the centre had a colour made up by the rule).
- `funkis.py`: the kind `funkis` (14), the modern plain house. Its front is a list of plates, not rows of windows: `from_photo` tidies
  what the photographs showed (floors in line, bays alike in a block of flats), `compose` makes one up by the house's size, use and
  side (big panes to the garden, slits to the street, the garage door, the door under a slab, the upper storey or the bays between
  the windows in the second stuff). Colours in plaster's range, never the photo's shade: a dark wall in the shade is blue there
  and graphite in truth (`out_of_shade`). A plan's share of plain plastered houses never falls on a flat roof nor on a house whose own
  windows were read (`rule` in `houses.py`).

In the game a plate is a rectangle on the wall (`plateOf` in `houses.js`; the last section of a square's file, there only where a square has
some) drawn by the same program, and near the car the Blender parts over it: `slab`, `rail`, `sill`, `shelf`, `fin`, `updown`,
`pump`, `flue`.

What the country's building register says of each house (`python3 tools/tartu/ehr.py get`, then `pack`; any `CITY`; Martin, 23 Dec 2026,
allowed the site): the year, the storeys, what the walls are finished with and what lies on the roof, into the city's `ehr.json.gz`. `houses.py`
takes its word after `looks.txt` and before what a house's neighbours or its street's plan say (`registered`). A year it only presumes is
written under nought and not used (its fillers are 1999, 1977 and 1947); a sure one goes before the maps' (a house drawn anew looks new on them).
It has no word for silicate brick and calls it `keraamiline tellis` too: red only where the photograph saw red. Boards may have been plastered since.
A new house's plates take their stuff from it too (`finishes` and `by_register` in `funkis.py`): an air photograph gives the colour and
cannot tell white boards from white plaster, so the colour is the photograph's and the stuff the register's, one stuff all over or two.
Graded on the houses read by eye off street photographs, each guessed as if it had none (Tartu, 1,311 older ones): the wall's stuff right
for 51 of a hundred without it, 58 with. What it is not taken for, by the same grading: plaster or brick on an old house among timber ones
(it was timber in nine of twelve; `timbered`), plaster where it names boards as well, and in Tartu every other `tellis` (plastered over).
A new house by a sure year is new to `slant/run.py` as well.
A wall is blind only behind a neighbour that hides it: a carport (a roof on posts) or a garage half as high no longer takes the windows off
the house behind it, nor the street from its front (Künni's row houses had none on that side).

The other Estonian cities the same way (Martin, the same day: "same approach could be done for other cities as well?"): `CITY=parnu`,
`rapla` or `tallinn` before each tool, and the three files lie beside that city's `looks.txt` (`OWN` in `frame.py`: `tools/prn`, `tools/rpl`,
`tools/tln`). A file that is not there is not asked: a city without `ages.json.gz` has its houses as before. The old maps are the whole
country's in the same colours; the slanted flights of 2023 and 2024 are of one camera in all of them, Tallinn's own of May 2024 of another
(`LENS_BIG` in `slant/photos.py`). Try one cell first: `run.py cells 0 1 at=x,z every`, then `read.py` draws what it read. `every` reads the old houses
too, but those `looks.txt` has, from their two sunny sides. The photographs' site answers 429 to an address that asks some 240 things in a
minute, and a tile that did not come used to be a black patch the houses' lines "fitted" (a photograph that agreed by 1.00, a whole direction
lost): all processes ask through one pace now (`ask` in `slant/photos.py`), and a photograph is lined up on the site's own small copy of it, one
request for some 180 tiles. Which flights a city's walls are read off is `FLIGHTS` and the figures beside it in `frame.py`.
A cell that goes on for an hour is a photograph the site has no tiles of (it answers 200 with nothing, for every one): `served` leaves such a one
out now, and Tapa's cells went from some 18 an hour to one in two minutes (23 Dec 2026).

`run.py pack` also finds gables of another stuff than the walls under them (`gable_of`: `g` in the file; brown, red or yellow boards over white
plaster or silicate brick): `houses.py` writes the colour into the house's row and the program draws upright boards there. A house whose only lit walls
are small is read half from those in the shade at most, and one that reads as black is not read at all. In Pärnu and Rapla the colour off the air
photograph goes before what `tools/realism/colours.py` sampled off a street photograph (a wall in the shade as often as not).

A whole town's old houses too, their colour alone (`CITY=parnu python3 tools/tartu/slant/paint.py choose`, `read 0 3`, `read 1 3`, `read 2 3`, then `pack`; any city):
from the site's small copies of the same photographs, a megabyte each and some 300 houses in one, so Pärnu took 894 requests and half an hour. Each
photograph is laid on the map's houses, its light made even by its own white walls, and a house's paint is what most of its walls agree on
(`paint.json.gz`), its strength given back by what the air takes off the 600 houses street photographs show too (`unfaded`). `houses.py` gives it to
every house no street photograph shows. A street photograph's own colour stays (the air washes a paint out), unless the air shows another colour and
the register another stuff as well: then it was the neighbour's front.

## What draws them

- `src/world/tartu/houses.js`: one merged piece a square, one program for all houses (`HOUSE_GLSL` of
  `src/world/hml/houses.js`), no picture. A house a place has taken apart by hand (`hide`, `cut`, `plain`, `stone`) goes to
  the old builder.
- `src/world/tartu/houseparts.js` on `src/world/partkit.js` (`createPartCopies`: any list of Blender units as copies near the
  car). A wall that a place has painted by hand (`skinHouses`) gets none: the paint has its own windows (`frontAt` in
  `houseskin.js`), and depth from `src/world/relief.js`.
- `src/world/relief.js`: the hand-painted fronts (`skinHouses`) in these squares keep their paint; on a computer their windows and
  doors are drawn again as shapes over it (`sash`, `doorShape`), and those with a painted surround get the Blender one
  (`kitFronts`, laid by houseparts.js). A painted house's sides that nobody has described get no paint there: the recipe draws them. `tools/tartu/blender/soften.py` runs by itself after the parts' bake.
- `src/world/hml/walks.js`: the stones, slabs, setts, grass strips; what is drawn is what `world.addBump` lifts the wheels by.

## Checks

What stands on a road goes to its side (Rõngu with Tartu; Pärnu and Rapla the same way): `node tools/roadside-dump.mjs tartu /tmp/tartu.json`, then
`python3 tools/bake/roadside.py city=tartu /tmp/tartu.json`, after a new survey, new kerbs or a new bake of the streets.

`npx vite --port 5198`, then `node tools/tartu/walks-test.mjs` (a minute and a half: the kerbs' heights, the car over 24 of
them, none by the lap, none without the switch), `node tools/toome-parity.mjs` (the lap as it was), `node
tools/tartu/house-shots.mjs <dir> [names]` (pictures; `DPR=2` for showing), `node tools/freeze-profile.cjs route=karlova (and `oldtown`)
q=city=tartu` (and `touch`).

## The song festival grounds

`<python with bpy> tools/tartu/blender/laululava.py` (3 s) writes the models (`public/data/tartu/bake/laululava.bin`) and the numbers a car meets
(`src/world/tartu/laululavaplan.json`). Everything is in the arch's own frame (u away from the benches, v to the right, y the map's height); its roof
is a polynomial of the laser's points, its rows, walls and edges are tables read from them. What no air photo shows (the arch's underside: brown
boards, light strips, lamp tubes; the stand and the walls under it) is after two photographs from the benches, of 2012 and 2014 (Wikimedia
Commons, "Tartu Song Festival Grounds"; the boards were painted anew in 2018, their shade since is not known here). `tools/bakelab.html?city=tartu&name=tartu/bake/laululava&models=shell,hall&ground=0.3`
shows it alone. Checks: `node tools/tartu/laululava-test.mjs`, `node tools/freeze-profile.cjs route=laululava q=city=tartu` (and
`touch`), `node tools/phone-lap-memory.cjs track=laululava q=city=tartu`.

## Five sights of the town, a star each on the big map

Martin, 26 Dec 2026: "add a few tartu POI's and detail them in high detail, with blender if possible. Pick 5 spots". The cathedral ruins on Toomemägi, the
town hall square (the hall, the Kissing Students' fountain, the Leaning House and its neighbours), St John's church, the Snail Tower and the railway station
with its platforms, tracks, a train and the old water tower. Each is a recipe in `tools/tartu/blender/` (`toomkirik.py`, `raekoda.py` and `viltune.py`,
`jaani.py`, `tigutorn.py`, `vaksal.py`; 5 to 20 s each) over Helsinki's kit (`tools/hel/blender/hel.py`, set to Tartu's map by `tartu.py`): it
writes `public/data/tartu/bake/<name>.bin`, what a car meets of it into `src/world/tartu/plan.json` and which houses of the map it stands in for into
`remaster.json`. `src/world/tartu/places.js` hands both to the shared modules (`placeplan.js`, `remasterkit.js`): a wrong wall, height or door is mended
in the recipe, never in the game. Bricks and figures are Riga's (`tools/riga/blender/brickwork.py`, `statue.py`), pointed openings `gothic.py`.

Measured on the 2024 laser flight (eaves, ridges, towers, the Snail Tower's spiral every ten degrees), read off street photographs and the slanted air ones.
The cathedral's nave is open to the sky and driven through: in by the west door between the towers, out under the arches to the south. The station's first
platform and its island are slabs at 29.9 m with a ramp at each end; `python3 tools/tartu/tracks.py` lays the ground under the tracks level after every new
bake of squares 1_6 and 2_6. What the older hand-made files had there (`raekoda.js`, `ulikooli.js`, `turu3.js`, `vaksali.js`) is built only on the plain page.
The stars are `SIGHTS` in `src/world/spots.js`.

Checks: `CITY=tartu node tools/hel/marks-test.mjs [only=<name>]` (`tools/tartu/drives/<name>.json`), `node tools/freeze-profile.cjs route=sights q=city=tartu`
(and `touch`), `node tools/phone-lap-memory.cjs track=sights q=city=tartu`, `node tools/toome-parity.mjs` (the lap as it was), `node tools/map-spots-test.mjs only=tartu`.

## Kaarsild, Lodjakoda, St Paul's, the palm house and the Upside Down House

Martin, 27 Dec 2026: "research how kaarsild looks and buidl it in. blender. tartu. also check how lodjakoda looks and try to detaila few more tartu sightseeing places, your pick".
Five recipes of the same kind as the sights above (`kaarsild.py`, `lodjakoda.py`, `pauluse.py`, `palmimaja.py`, `tagurpidi.py`; the boats are Helsinki's `boats.py`), measured on the 2024 laser
flight and read off published photographs. Stars for all but the palm house, which stands beside the Toomemägi lap.

- Kaarsild is driven over, on either side of its middle arch. Its deck is the record of that name in `decks` of `public/data/vectors.json`, laid anew by hand for the hump the laser flight
  shows (33 points along 64 m, 3.78 m to each side): a new bake of the decks makes it flat again, and the arch then stands off it. `decks.js` leaves its old plain body out.
- Lodjakoda's barge hall is driven through, in by the folding gate on the yard and out at the back; so is the summer hall beside it. Two roofs reach down to the ground, as they do there,
  and a car can climb them. The inside is after photographs, its lengths by eye. Only the barge Jõmmu has its real name.
  Jõmmu is five times its size (31 Dec 2026, Martin: "could you make jõmmu around 5x bigger?"; `jommu` in the recipe): 60 m, lying in the river past the spit's end, as the basin is too
  narrow for it. Its hull, deck and cabin are solid, for whoever flies there.
- St Paul's walls are the map's own to a car; what `riia2.js` had there is built on the plain page alone.
- The palm house: only what is drawn is new, no solid, kerb or ground of it, as the lap runs past its wall. What grows inside is made up.
- The Upside Down House is drawn in a frame that leans two ways (`X(u, v, h)` in the recipe: h metres down from its floor). Pink, as it is since its last painting; the 2024 air photo has it yellow.

Checks: `marks-test` with `only=kaarsild`, `lodjakoda`, `pauluse`, `tagurpidi`; `freeze-profile` and `phone-lap-memory` with `kaarsild` for `sights`; `toome-parity.mjs`; `node tools/bridge-ends-test.mjs`.

## Elva 35b, a house one can look into

Martin, 27 Dec 2026: "make a revamp of the leva tn house in tartu, where the kia stands. in blender, as mucch detail as possible. also make the rooms glow (can be looked in)". The house, its yard and its
fence are one recipe, `<python with bpy 5.3.1> tools/tartu/blender/elva/elva35b.py` (8 s) -> `public/data/tartu/bake/lm-elva35b.bin`, set down by `src/world/tartu/landmarks.js`. Its frame is `elva.js`'s: s along Elva
towards the lane, v in from the road.
- A room is a `Room` of `elva/rooms.py`: walls with the windows' own openings, lamps that light its corners in the bake (nothing glows in the game's sense: the parts `lit` and `things` take no light),
  furniture by the wall it stands at. The panes before it are `pane`, see-through and drawn once for all of them; inside is drawn within 70 m alone. What is in the rooms is made up.
- What grows there and what a car meets is `src/world/elva35b.js`. The plain house of before is still in `src/world/elva.js`, for `?blender=0` and for a page whose file did not come.
- `CITY=tartu node tools/hel/marks-test.mjs only=elva` drives through its fence and gates and at its walls; `tools/freeze-profile.cjs route=elva` past it.
- Behind it (the same day; "add a terrace behind it ... a 40 year old 180cm tall man ... making the last finishing touches of building it ... a tünnisaun which is steaming", then "cut the end of the terrace off and make the sauna a tünnisaun", with a picture of a kümblustünn): `elva/terrass.py` has
  the terrace, what stands on it and the hot tub with its stove, baked with the house. `WORK` there is where the last boards are missing; the man (`builder` in `tools/heroes/blender/people.py`, his drill in
  `gear.py`) kneels at it by the clock all players share (`src/world/elvabuilder.js`). The steam is Estonia's own air (`STEAM_35B`, the places by hand of `src/world/ee/air.js`: another city's file
  can say `STEAM_OWN` too). Nobody can drive onto the terrace. The photographs it was made after are private: none in the repository.
- Its fence and gates break ("make the elva house fence break so you can drive into the garden"): `fence_units()` in the recipe writes a file of its own, `elva35bfence.bin`, a unit a panel (its ends in
  `kinds`, three boards of it as pieces that come off), and `src/world/blenderfence.js` draws all of it as one piece, lets a panel fly as the car reaches it and writes it back where it lies. Another fence of
  uneven panels can go through the same file. There is a way all round the house for a car: whatever is set down in the garden leaves it some 2.5 m.

## The Terminal station in Kärkna (29 Dec 2026)
Martin, with a picture of the game and one of the street: "terminal in kärkna". The round tower of dark glass, the long teal house with its yellow end, the
canopy, the charging bays, the terrace and the price sign are one recipe, `blender/terminal.py` (7 s; the station's own frame: u along the long house's front,
v towards the road), measured on the air photos, the laser flight and the street pictures. The laser is older than the station, so the map had a building site there.
- The ground first: `python3 tools/tartu/terminal_ground.py` levels the site's pit and trench. ONCE after a new bake of square -4_-9, then `terminal.py`.
- The site's netting is out of `tools/prn/town/tartu-yards.bin`, and `handmade.py` keeps fences and plants away (its two circles by Kärkna).
- The tower's glass is the kind `terminal` of `src/world/curtain.js`: it mirrors a row of trees, not a street's houses (`cTown` 0). Parked cars: `src/world/karknaterminal.js`.
- `CITY=tartu node tools/hel/marks-test.mjs only=terminal`, `node tools/freeze-profile.cjs route=karkna q=city=tartu` (and `touch`).

## The drag strip at Ülenurme (28 Dec 2026)

`runway.py` makes the runway's pictures (`runway-stones`, a smaller one for phones, `runway-wear`, `runway-rubber`; `stones`, `wear` or `rubber` alone after a
change to one, `--look <dir>` pictures to look at), `src/world/runwayfine.js` reads them: the metres in its `TILE`, `ACROSS`, `LONG`, `RD0` ... are the recipe's own, so
a change goes into both. `dragstrip.py` writes `public/data/tartu/bake/dragstrip.bin`, the things beside the strip, for `src/race/dragthings.js`. Checks:
`toome-parity.mjs lap=drag`, `drag-desk-test`, `drag-challenge-test`, `freeze-profile route=drag`, `coplanar.mjs public/data/tartu/bake dragstrip`.

## Shopping centres and halls one drives into

Martin, 26 Dec 2026: "make it possible to drive into kaubamaja, kvartal, tasku, ahhaa keskus, aura center and lõunakeskus in tartu". The Delta's way as a kit
for any house: `tools/tartu/blender/halls.py` has the fronts of clear glass with their open doors, the shops with what stands in them, galleries round a
skylight, escalators, roofs, and the light inside (worked out there, in the corners' colours: no lamp, no picture). A house is a recipe over it
(`tasku.py` ...): its outline, its doors, where the ways and the shops lie. `<python with bpy> tools/tartu/blender/<name>.py` (15 s) writes
`public/data/tartu/bake/<name>.bin` (outside, and one lit sheet behind each pane for the halls from afar), `<name>in.bin` (the halls, asked for within 230 m, a
phone's 130) and `src/world/tartu/<name>plan.json`, what a car meets, in the house's frame (u along its front, y the map's height).

In the game `src/world/tartu/malls.js` is the list, a line a house: its plan and the survey's houses it stands in for. `halls.js` sets it down (floors and roofs
as slabs, walls as ledges, columns and stands as piers, a ceiling for the camera), `hollow.js` takes the survey's walls out inside the plan's `hide` alone, so a
neighbour that shares the survey's house keeps its own. What the place had there by hand goes from that place's own file, and its forge piece is dumped and
forged again. A way in is at least 6 m wide and 3.2 m high, a way between shops 8 m; a column hugs a shop's front; nothing stands before a door.

### After real photographs and plans (27 Dec 2026)

Martin: "would you be able to do a realism update to all the insides you are building or alreaedy built, use whatever tools needed to get photos or layouts". All eight insides of the day before
(the six here, Delta, the ERM's hall) were made again. `tools/tartu/blender/real.py` (`from real import *`) is the kit over `halls.py`: inlaid floors, dropped rings and drums, atriums with
their glass, lattices and ribs of wood, leaning and golden columns, slatted walls and benches, palms, trusses, `strong(k)` for what really has a strong colour. Photographs and plans are looked at only:
none is in the repository. `node tools/tartu/hall-shots.mjs <dir> file=tartu/bake/<name>in u,y,v,tu,ty,tv[,fov] ...` (dev server, `halllab.html`) takes pictures of a bake alone.

What each goes by, and what stays a guess:

| | known | guessed |
|---|---|---|
| Tasku | the centre's own floor plan, photographs | which shop is where, the ways in from Turu through the row of shops; the gallery above is only seen |
| Kvartal | floor plans, the architects' photographs | its two floors lie beside each other where the real ones lie over each other, a ramp where the escalators are, the way in from the loading gate, the way to Riia 6.8 m wide for 3.6 |
| Kaubamaja | photographs | the plan of the rooms, the ramp, the shops' places |
| Lõunakeskus | photographs | the same |
| Aura | one good photograph of the pool hall, the pools' own figures (50 m, ten lanes) | where the small pools and slides stand, the café, the rooms at the back |
| AHHAA | photographs | where each exhibit stands, the planetarium |
| Delta | the ground floor's plan, photographs | which room is behind which wall, some furniture; the foyer's second stairs are left out |
| ERM | Martin's pictures, the museum's own book of its house | measures by eye; the exhibition behind the glass is one hall of it, only looked at |

A bench or a tree beside a way costs it 3 m: a car wants 5.5 m of radius. Whatever stands there hugs a wall, and the three ways of `DRIVES` say whether it is enough.

Tasku was the first, Aura (`aura.py`) the second: a hall with pools instead of shops. Its floor slopes down into the water (`basin`, a level given by three figures), the
water is a part of its own (`pool`: `src/world/tartu/poolwater.js`, ripples from one small picture and the clock, wheels throw it up), and where the map's ground lies
higher than such a floor it is dug out under the house (`H.dig`). `H.hide` takes the survey's walls out a little past the outline where some stick out of the new ones.

AHHAA (`ahhaa.py`) is the third: two domes one stands under, a rocket before its door, exhibits as the stands a car goes round. The survey's house there was bigger than the
new outline, so both `H.hide` and `finish(free=...)` reach over all of the old one: with the first alone its walls still stopped a car before the open doors.

Kaubamaja (`kaubamaja.py`) is the fourth, on a slope: two floors 3.25 m apart, each level with the streets it opens to, and a ramp between them (a hall with a `plane`, asked
`first`). Under a floor that lies over the map's ground the ground is raised to just below it (`H.dig` with a third figure, True), or a car put down there stands in the storey under it.
Its side on Riia has no way in for a car (28 Dec 2026, Martin: "no large doors actually on this side of kaubamaja in tartu"), measured off street photographs: the K, 21 m across, on a
white wall down to the pavement, a corner shop under the canopy, shop windows behind the terrace. The ways in are Küüni, the park, the car park and Turu.

Kvartal (`kvartal.py`) is the fifth, on the same hill: a lower floor open to Turu, Riia and Soola, an upper one 3.15 m over it open to Aleksandri and the corner of Riia, two wide
ramps between them (one, since 27 Dec). A canopy a car may land on is a roof in the plan (`H.roofs`). The new outline steps out of the survey's old one in places and in from it in others, so
`H.hide` and `free` are both the union of the two.

Lõunakeskus (`lounakeskus.py`) is the sixth and the longest, 265 m: more than 160 m from its first corner, so its shapes are set out from the house's middle (`mid` in the plan;
a corner's place is kept in 16 bits). Its streets are higher than its shops, with windows under their roofs (`way`, `uppers`), Coop is an open hall with its shelves as stands, and
the rink of the ice hall is ice (`H.ice`): three tenths of a tyre's grip, under each wheel by itself (`world.verge`), only while the car is in there. The parking deck and its ramp
are roofs in the plan, what is under them a ceiling for the camera (`H.under`). `H.fat` makes the goods in the shops broader and fewer: the house has 90 thousand triangles inside
with it, 120 without. The survey's house 3829 goes on to the west (Euronics, H&M): the ice hall stands in a hole in it.

Kvissentali's Magaziin (`magaziin.py`, 27 Dec 2026; Martin: "kvissentali magaziin to be drivable") is the seventh, one room of 40 by 36 m. The survey is older than the house, so
there is nothing of it to hide. Its place among the road's and Circle K's things was made by hand in `src/world/astelpaju.js`, which keeps the car park and the junipers. The outline is
the Land Board's, the front and the place of its door are from his photographs, the door is widened; the goods gate on the south side is made up. Inside it is fitted out as photographs of the
chain's other shops have it (magaziin.ee): white shelves with red price rails, lattice beams, grey tills with blue baskets, the goods painted by `magaziinart.py`; which shelf stands where is guessed. Its red and
blue are the chain's own: `parts.hold(0.3)` keeps more of a colour than the towns' pastel does.

Checks: `node tools/tartu/malls-test.mjs [name] [touch] [only=drives|walls|roofs] [way=<words>]` (every door both ways, the ways of `DRIVES`, every wall at full throttle, the
roofs), `node tools/freeze-profile.cjs route=<name> q=city=tartu` (and `touch`), `node tools/phone-lap-memory.cjs track=<name> q=city=tartu`,
`node tools/coplanar.mjs public/data/tartu/bake <name>`.

Nothing in one place twice (28 Dec 2026; Martin, in the door of the Old Prison beside Häme Castle: "flickering here. coming out of doors ... have seen some flickering in other insides too"). A card
that finds two surfaces equally far off shows now one, now the other. There were two kinds: the house's recipe and the hall's both draw a doorway's sides (16 m2 of them in the prison), each file clean by
itself; and inside one file a shop's sign lay in the plane of its wall, a lamp in its ceiling, one floor in another (280 m2 in Lõunakeskus, 180 in Tallinn's airport). So a hall's own surfaces are drawn 8 mm
nearer to the eye than they stand (`NEARER` in `src/world/halllight.js`, four words in their program), and the files were put right by a tool, in all seven cities, without a new bake or new light:
- `node --import ./tools/draw-nothing.mjs tools/same-place.mjs [city=] [hall ...] mend` (dev server, some 15 s a hall) goes to each hall in the game, lists every pair of faces that lie in one another as they stand there,
  whichever files they come from, and with `mend` rewrites the bakes (`tools/apart.mjs`): what is drawn twice in one colour is left out, what lies on a larger face comes forward with all of its flat piece, 5 mm in a hall, 10
  outside. Run it after EVERY bake of a hall or of the house round it, twice where the first run listed much. `HIDDEN` beside a pair: it does not flicker, one now lies behind the other for good.
- In a recipe: two centimetres between what lies on a wall and the wall, never the same number for both; a lamp hangs a centimetre under its ceiling; a floor ends where the next begins.

### The same in another city (27 Dec 2026)

A recipe says whose it is in `begin(..., city='hel')` (the map's folder: hel, hml, tln, prn, rpl, riga). Its ground is that map's, its two files go to
`public/data/<map>/bake/halls/`, its plan to `src/world/<map>/halls/<name>.json`. In the game: a list in `src/world/<map>/halls.js`,
`export const { hallsWorld, createHalls } = hallsOf([{ plan: STATION }, { plan: MUSEUM, houses: [['4_1', 1234]], also: [] }]);` (`hallsOf` in
`src/world/tartu/halls.js`), and one line in `src/cities/<city>.js` that exports both; `src/main.js` asks for them by itself (`DRIVE_IN` in `src/city.js`).
- A sight whose outside another recipe draws has no `houses` and nothing but `in` and `near` in its recipe: open its doorways in that other recipe (no
  door leaves, no walls or `free` boxes across them in its plan) and set the inside behind them.
- A house of the survey is taken away inside `hide` alone, in every city's way of drawing houses, Hämeenlinna's own too.
- Churches and old halls: `naves.py` on top of it (`from naves import *`): arches cut through walls, vaults with windows cut in, domes, apses, pews, chandeliers, an organ. Helsinki's are the examples (`tools/hel/blender/in_*.py`).
- `node tools/tartu/malls-test.mjs city=helsinki [name]` drives every door by itself; the ways through, roofs to be dropped on and short runs before
  a door are in `src/world/<map>/halls/drives.mjs` (`DRIVES`, `ROOFS`, `SHORT`, a key a name).
- More than one floor over the same ground: `H.decks.append(dict(p=, y=))` is a gallery or a bridge a car is on and under (`y` a height or a plane), and whatever stands
  on it or hangs under it has a foot (`low`: a car lower than that passes beneath), or it stops cars on the floor below.
- The ground digs itself out: `plan()` lowers the map's nodes that stand up through a floor (`sunk`), and where a phone's coarser ground still would, the floor is cut
  out of what is drawn there (`phonecut`). A house whose floor lies well under the street says `H.level = 'rooms'` (Kvartal): only the ways and the shops one looks
  into count, and no node outside its walls moves. `tools/tln/groundcheck.py <name> [map folder] [source folder]` says what is left, `PHONE=1` for a phone.
- A hall's walls are felt one by one, the deepest first (`room` of a ledge, `ledgePush` in `src/world/data.js`): in a corner the shallow one had pushed a car through the other.
- The map's lamps, signs and bins before a door go by themselves (`hallsClear`).

### The light inside, and real floors (27 Dec 2026)

Martin: "would you be able to do a realism update to all the insides you are building or alreaedy built, use whatever tools needed to get photos or layouts". Any recipe over
`halls.py` that is run again gets it by itself; a hall that was not goes on in its old light until then.
- `lightmap.py` lets Blender's own renderer follow the light of `H.lamps`, the `lamp` faces, the windows (`H.open`) and the doorways, five times round the room, and lays it on the walls as
  one picture a house: `<name>in.webp` beside the `.bin` (1024 dots wide, 100 to 250 KB, `-s.webp` half as wide for a phone). A lamp has a pool, a bench its shade. What is smaller than a
  chair's seat has its light in its corners' colours. In the game (`src/world/halllight.js`) it is one picture a hall and one program for all: no lamp, no shadow, no drawing more.
- That light holds the shade of every nook already, so the outdoor corner shade (`src/corner.js`), worked out of the frame's own depths, is a quarter as strong while the camera is under such a hall's
  ceiling (`roomPut` in `src/main.js`, `world.litRoom`; `?roomshade=1` whole): it lay over the baked one as dirt in the corners and dark bands across a vault, in every city. The sun's rays and the
  drifting mist stay outside by the same word: both came in through the roof.
- A full bake takes 1 to 8 minutes on four processor cores, alone: never two at once. A house of many narrow strips (the Helsinki Cathedral's piers: three to five dots wide, nothing for the denoiser to
  go by) comes out smudged with the usual 24 ways a dot: `H.ways = 144` in its recipe. `QUICK=1` in front makes a draft in one, coarse and grainy, for looking at; never merge a draft.
- `/tools/halllab.html?city=helsinki&hall=station&view=u,v,y,tu,tv,ty[,fov]` (dev server; `&phone=1` a phone's light) shows a hall alone in some seconds, in its true light.
- `H.even` (m; none without): the light on small things that look one way is shared out over that many metres. A thousand seats or shells each ask a few ways of their own, and one came out black beside a white one.
- `H.bright` is how bright the middle of the floors is to be, 0.6 without: a dim church 0.42, a white library 0.7. The picture's scale follows it, so lamps are weighed only against each other.
- A large house (a mall of 150 m) does not fit into 1024 dots: `H.dots = 1536` (a phone 768), `H.small` 2 to 2.5 m2 (what is smaller takes its light in its corners, 0.5 without) and
  `H.ways = 16` (ways followed a dot, 24 without: Blender's denoiser, `clean`, takes the grain out; without it hundreds of lamps left cloudy patches on the floors at four times as many). `H.bright` 0.44 there: white walls and pale floors at 0.6 burn out. All four are said before `finish`.
- A recipe that is not over `halls.py` (Delta, the ERM) calls `house(K, lamps, floor, path, shines=, sun=, bright=, small=, dots=, ways=)` of `lightmap.py`, puts what it gives into its plan as
  `light`, and its game file asks `askHallLight` and `hallLight` as `delta.js` does. The laboratory knows both (`hall=delta`, `hall=erm`).
- `shine((u0, v0, u1, v1), y1, k=0.6, blur=4, at=None)` polishes the floors of that room, whose ceiling is at y1: seen flat along it such a floor mirrors the room (0.3 worn
  limestone, 0.6 terrazzo, 0.8 new granite). One read more on that floor alone. A recipe that says
  nothing gets it on its six largest halls, by what they are laid of (`GLOSS`).
- `H.open` lets the sky and the low sun in at the windows. The sun stands where the city's sky has it (`begin`'s `sun`; Pärnu's sets further south than the others'). Look at a draft with it
  and without: a wall that is one sheet thick lets the sun through its foot.
- `furnish.py` tells wood by its colour: what is oiled gets `strips`, what is painted no grain. `wood` is for rough planks out of doors: on a pew it is waves a hand wide.
- Floors and walls by their own scans (`tools/bake/inside_tiles.py`, all CC0): `lit terrazzo`, `polished` (granite slabs of 80 cm), `marble`, `parquet`, `strips`, `glazed`, `limestone`, `rock`,
  `stacked`, `stencil`, beside the ones that are there. They are near grey: the face's colour says which stone it is.
- `naves.py` has `coffers`, `lustre` (a chandelier), `panelled` walls, `boxpews`, `saint`, `sconce`, `icon` (a painted panel; no face on it) besides what it had.
- A hall's own painted picture (`lit art <name>`: icons, a carpet, a painted vault; `artkit.py`, `lay` and `paint` in `tools/tln/blender/insides.py`) takes this light as any wall does; one laid with
  `lit=True` (a stained glass window) stays as bright as it is painted.
- Photographs before all else: the categories "Interior of ..." on Wikimedia Commons, looked at only, never in the repository. A plan with a scale mends more than any detail.

### Sights whose outside stays as it is: Pärnu and Rapla (27 Dec 2026)

Martin: "find 5-10 places/buildkings/landmarks in every city (every one we have) and make them possible to drive into. try to locate the exact door
locations and if possible floor plan etc." Pärnu: St Elizabeth's (`elis`), the Kuursaal (`kuur`), the Museum (`muus`), the Mud Baths (`mudin`), Endla
(`teater`), the Concert Hall (`kontsert`), Tervise Paradiis (`vesi`), recipes in `tools/prn/blender/`; Rapla: the culture centre (`kultuurin.py`), the
station (`jaamin.py`), the church (`kirikin.py`), the Sadolin sports hall (`spordin.py`) and Okta Centrum (`oktan.py`), in `tools/rpl/blender/`. Their kit is
`sights.py` over `halls.py`: thick walls with arches (`arches`), roofs with their timber under the map's own (`under`), pews, counters, lamps.
- Such a recipe says `kept()`: the house goes on being drawn and met by who draws it now (the survey, a painted front, a recipe house, a Blender page),
  and each `gate` writes a doorway into the plan's `ways`. `doorway` in `src/world/tartu/hollow.js` hands those to everybody who draws a wall: `houses.js`
  and its parts, the plain builder in `scenery.js`, the painted fronts in `houseskin.js`. A model with walls of its own asks `inDoorway` or `cutDoors`
  (`src/world/prn/marksfine.js`), or gets its hole in its own recipe (`src/world/rpl/remaster.json`'s: `tools/rpl/blender/landmarks.py`, `places.py`).
  Only Okta is drawn whole anew, as the survey has it as a plain block.
- A door is where the real one is, about 3 m wide where it is 1.2 to 2 in life. What was read off a photograph and what is a guess is said at each
  recipe's head.
- The rooms are what photographs of them show since the same evening (he: "would you be able to do a realism update to all the insides you are building or
  alreaedy built, use whatever tools needed to get photos or layouts"): colours, floors, ceilings, lamps and furniture of eleven of the twelve, off the houses'
  own and the tourist boards' pictures (visitestonia.com, visitparnu.com, hga.ee, visitraplamaa.ee, raplakultuur.ee, failedarchitecture.com and the like, for
  looking at only: none in the repository), and the Mud Baths' rooms where their architects' floor plan has them. Of the station nothing was found, nor a plan of
  the other houses: where a room lies there follows the outline, the windows and the doors. What such rooms are furnished with is `furnish.py` over `sights.py`:
  spots on rails, lamps in balls of slats, doors, pianos, pools, pews, pictures, folded and slatted walls.
- Ground that stands higher than a floor (a house in a slope, a cellar step) is brought down inside the walls by itself (`dig`), and what the map draws
  coarser than the walls is cut along them (`cuts`, `world.groundCuts`). `begin(..., banked=True)` for a house drawn anew that stands in a bank.
- The map's lamps, signs and benches inside a hall or before its doors are left out (`hallsClear`), the low mist stays out of a house that is drawn anew
  (`world.roofSoon`), its shop signs too. Trees and bushes: `world.addClearing`.
- After a change to a wall of the house itself, look at each door from outside: `node tools/tartu/malls-test.mjs city=parnu` knows only what a car meets.
- Routes for the freeze check: `prnhalls`, `prnbeachhalls` (`q=city=parnu`), `rplhalls`, `rplhalls2` (`q=city=rapla`).

## Delta, open on its ground floor

Martin, 26 Dec 2026: "tartu delta keskus. open up all the entrances to the inside of it so you can drive through it". The university's Delta centre and
the office block beside it (Narva mnt 18 and 20) stand hollow on their ground floors: 13 doors, a hall from the street to the river, the foyer, the south
hall, the glass pavilion, the office corridor and the way under the south wing, all driven through; upstairs is only seen.

`<python with bpy> tools/tartu/blender/delta.py` (some 15 minutes, `QUICK=1` a draft) writes two files of models in `public/data/tartu/bake/`, `delta.bin` (the shell, its net, gold frames,
sun blades and what stands for the ground floor from afar) and `deltain.bin` (the halls, asked for within 330 m, and what is seen only up close), and the
numbers a car meets (`src/world/tartu/deltaplan.json`: outlines, floor, ceilings, walls, posts, doors), all in the house's own frame (u along the forecourt, v
along the river, y the map's height). `src/world/delta.js` sets both down. The halls' light is the malls' ("The light inside", `house` of `lightmap.py`): parts
called `lit <kind>` in a bake (`bakeMat` in `src/world/tln/bake.js`), `clear` is glass to see a lit hall through. A wide hall's ceiling
says how much closer the camera may come under it (`close` in `world.addCeiling`; a tunnel's 1, Delta's 0.1). The rooms are from the house's plan and
photographs since 27 Dec 2026 (the table above). Checks: `node tools/tartu/delta-test.mjs` (`touch`; every door both ways, walls, roofs), `node
tools/freeze-profile.cjs route=delta q=city=tartu` (and `touch`), `node tools/phone-lap-memory.cjs track=delta q=city=tartu`, `node tools/coplanar.mjs
public/data/tartu/bake delta`.

## The ERM's entrance, open to its hall

Martin, 26 Dec 2026: "remodel the erm entrance. it actual is not flat from the frotn ... maek it possible to go in the main doors. do everything in
blender, make sure that the erm jump though works and looks as beofre". The museum's west end is a deep funnel: its two glass walls run together under one
dark, falling ceiling of steel mesh to a low front with the doors, open to the north before the long wall begins. The doors stand open, and the white
hall behind them (the KASSA cube, the library, the cloakroom, the way down to the crossing hall) is driven through.

`<python with bpy> tools/tartu/blender/erm.py <heights.json>` (6 s; the heights by `node tools/tartu/erm-ground.mjs <heights.json>`) writes two files of
models in `public/data/tartu/bake/`, `erm.bin` (the funnel, the forecourt, what stands before it and the sheets that stand for the rooms from afar) and
`ermin.bin` (the hall and the rooms behind the glass, asked for within 260 m, a phone's 150, never by a car on the roof or in the air off it), and the
numbers a car meets (`src/world/tartu/ermplan.json`), all in the frame of `src/world/erm.js` (s along the house, v across, y the map's height).
`src/world/ermfront.js` sets both down and paints their three pictures (the printed glass, the mesh, the concrete); the hall's light is worked out in
Blender, as Delta's, and laid on those pictures too (`lit ermmesh`, `lit ermfloor`). A page without the new look, or one the file does not reach, builds the flat front as before (`entrance` in `erm.js`).

The jump off the roof goes by `src/world/ermroof.js`, and neither the roof nor its edges are the recipe's: the funnel is drawn to the game's roof,
which reaches 4 m further west than the real one, and nothing solid stands before the west edge where a car flies (v -38 to 39). Checks: `node
tools/tartu/erm-test.mjs` (`touch`; the drives, the walls, the roof, three jumps against the page of before), `node tools/ermjump-test.mjs`, `node
tools/toome-parity.mjs lap=erm`, `node tools/freeze-profile.cjs route=ermhall q=city=tartu` (and `touch`), `node tools/phone-lap-memory.cjs track=ermhall
q=city=tartu`, `node tools/phone-flight-memory.cjs`, `node tools/coplanar.mjs public/data/tartu/bake erm` (and `ermin`).

## Another city: Pärnu

`tools/tartu/frame.py` holds what is a city's own: its frame in the national grid, its map's folder, the squares, the laser
sheets and their year, the box the kerbs are measured in, the laps nothing comes near, the places made by hand, the files of
colours and kerbs. `CITY=parnu` before a tool works on Pärnu, `TT=<folder>` says where its sources lie:

    CITY=parnu TT=/tmp/pt python -I tools/tartu/sources.py <estonia.osm.pbf> <E_401_hoone_ka.shp>
    CITY=parnu TT=/tmp/pt python tools/tartu/houses.py            # public/data/prn/town/houses, 16,000 houses
    CITY=parnu TT=/tmp/pt python -I tools/tartu/kerbs.py <sheets>  # tools/prn/kerbs.npz, the 2023 flight
    CITY=parnu TT=/tmp/pt python tools/tartu/walks.py             # public/data/prn/town/walks, a file a map square
    node tools/tartu/walks-test.mjs city=parnu                    # none within reach of Audru's laps, a car over 24 kerbs

Its colours read off street photographs are `tools/prn/looks.txt` (934 houses, by square and number); the kinds are those of
`SPEC` in `houses.py`. The next city is another branch in `frame.py`, `HOUSE_SQUARES` and `TOWN_DIR` in `src/city.js`, and its
kerbs and parts in its line of `PLACES` in `src/main.js` (left out there, neither is ever drawn). What its new houses look like is
`tools/prn/plans.txt` (180 streets by some 20 detailed plans), and `ages.json.gz`, `ehr.json.gz`, `slant.json.gz` and `paint.json.gz` beside it
("New houses" above has the tools).

The hand-built places' forge works on Pärnu too: `node tools/tartu/forge-dump.mjs <dir> city=parnu at=places` (dev server), then
`CITY=parnu <venv python with bpy> tools/tartu/blender/forge.py <dir>` into `public/data/prn/bake/forge` (`src/world/forge.js` reads the
city's own folder). A place whose pieces go through `shapes()` (`src/world/tln/piritasild.js`) is offered there as `Parts` is.
Then `node tools/tartu/forge-check.mjs city=tartu|tallinn|parnu|rapla` (dev server, up to 8 minutes): it goes to every place and lists the
pieces the game does not take, which stand plain without a word otherwise.

Rapla is the third city made so (`CITY=rapla`, the 2021 flight): what differs is in `tools/rpl/README.md`.

## A town at the end of a city's road: Rõngu, Tapa

A town moved to where a city's own road ends (`tools/attach`) is a `CITY` of these tools as well: `CITY=rongu` (on Tartu's map), `CITY=tapa`
(on Tallinn's). It is moved by whole metres and not turned, so with an origin of its own (the city's less the move) its x and z are the
city map's, and nothing else changes: the same tools in the same order, its `looks.txt`, `plans.txt`, `ages.json.gz`, `ehr.json.gz`,
`slant.json.gz` and `kerbs.npz` in `tools/<town>/`. What is its own is a line of `TOWNS` (whose map, which squares) and one in the branch under
it in `frame.py` (origin, laser sheets, year). `sources.py`, `ages.py` and `ehr.py` need no baked map, the rest do.

The files go into the city's folders beside the city's own. `houses.py`, `walks.py` and `greensquares.py` write and clear only the squares that are
theirs (`frame.mine`) and keep the others' rows and names in the shared table and lists, so either can be made again without the other.

## Broken edges of tarmac (26 Dec 2026, `?fin=1`)

After a new bake of the streets, the kerbs or a place's own ground, dev server running: `node tools/roadside-dump.mjs tartu <dump.json>`, then
`python3 -I tools/bake/roadwear.py city=tartu dump=<dump.json>` (under a minute; `wear/` and `src/world/tartu/wearlist.json`, Rõngu's with them).
An edge that lies wrong is mended in that tool, never in the game (its head says how they are found). (Pärnu: `parnu` for the dump, `city=prn` for the bake.)

## The sights' own insides

Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan". A
sight whose outside another recipe draws gets its inside from a recipe of its own over `halls.py` and `inside.py` (walls with openings cut out of them, windows seen from
inside with the evening's light falling in, vaults, pillars, beams): it writes only `<name>in.bin` and `<name>plan.json`, and a line without `houses` in `malls.js`. The outside
recipe leaves the doorways open: no leaves, no `S.wall` or `S.solid` across them. Where the map's ground swells up under a house (it was guessed there) `H.dig` lowers it, deep along the walls, hardly at a door.
A doorway is as wide as a car needs, 3.2 m at least, where the real one is; what is known and what is made up stands at the head of each recipe.

St John's church (`jaanihall.py`, outside `jaani.py`) is the first: in from the street through the wall's gap and the great west doorway, under the tower, along the nave, out by the
north door. Since the realism pass of the same day it goes by photographs of the real nave (visitestonia.com, visittartu.com; looked at only): raw old brick, the boarded ceiling, pale benches, the hanging lamps, the
terracotta figures; guessed are the ground floor of the tower, the walls' thickness and how many benches stand there. Checks: `node tools/tartu/malls-test.mjs jaanihall` (and `touch`), `CITY=tartu node tools/hel/marks-test.mjs only=jaani`, `node tools/freeze-profile.cjs route=jaani q=city=tartu`.

The railway station (`vaksalhall.py`, outside `vaksal.py`): up the square's steps into the tall middle hall, a waiting room to the west and a buffet to the east, three doors out to the platform.
The doors are where the house has them (widened to 3 m). The middle hall is as photographs of its opening in 2012 have it (postimees.ee): grey plaster, cream mouldings, the painted fields, the
chandelier; of the wings neither plan nor picture was found, so their walls and all furniture are made up. The canopy's posts stand clear of the open doors, and the
porch's steps run out 4.9 m so that a car climbs them. From the rails nobody gets up onto the platform (0.8 m), so those drives are one way in `malls-test.mjs vaksalhall`. Route `vaksal`.

The town hall (`raekodahall.py`, outside `raekoda.py`): up the front steps (5 m of them now, a car's slope) into the vestibule with its stair, through two arches a side into the visitors' room
(south) and the pharmacy (north), out at the back between the parked cars (`ULIKOOLI_CARS` in `ulikooli.js` leaves the way free). The front door, windows and storeys are the house's; the back door, the
walls inside, all furniture and which room is whose are guessed: no plan or photograph of the ground floor was found. Route `raekoda`.
Its two wide openings stand shut until a car comes near (28 Dec 2026; Martin: "make the large added entrances ... pop up with a fade only when arriving near to them? show the original facade from
far with a small icon"; a tryout, one house): `raekodafront.py` makes the door and the window that are there in life with the wall round them (run it after `raekoda.py`, whose `way` cuts the opening alone;
its white case is in the front's file and comes as the door goes), `src/world/closedfront.js` dissolves them and hangs the sign. Another house: such a recipe with `shut<n>` and `open<n>` for its plan's doors, and
`front` in its line of `malls.js`. What a car meets never changes, on a lap the front stays shut, `?fronts=0` shows it open. `node tools/closed-front-test.mjs` holds the rule of when.
Fourteen houses of all seven cities followed on 30 Dec 2026: `closedfronts.py [house ...]` has one table of doors for them (`<bv>/bin/python`, seconds), `front: [doors]` in the hall's line says which doors
have one, and their ramps are taken out of the hall's shape while the door is shut (`rampsOf`). From afar all halls' open doors and panes wear a small picture of their inside: `farviews.mjs`, run after a bake.

Sireli 7a in Kõrveküla (`sirelihall.py`, 27 Dec 2026; Martin: "make the indows glow and you can look into them ... so you can drive upthe rterrace and drive thourgh the windowy part"): a home, not a
hall. The house itself is still `src/world/sireli.js` (walls with real holes for the windows); the recipe has the lit rooms, the ramp onto the terrace and what a car meets. The great gable's lower
panes and posts break when a car goes through and are whole again once it is 70 m off (`src/world/sireliglass.js`: another place's big panes can go the same way). The rooms and the ramp are made up. After a change to `sireli.js`:
`forge-dump.mjs <dir> at=4020,-2311`, `forge.py`. Checks: `malls-test.mjs sirelihall`, `freeze-profile route=sireli` (and `touch`).
The University's main building (`ulikoolhall.py`; its whole outside is `ulikool.py`, new with it: columns, storeys and windows off the slanted air photographs): up the steps between the middle
columns, the lobby round the great stair, out to the yard by either of its two doors and on to Jakobi through the gate; through two arches into the Art Museum in the Jakobi side, whose hall of
plaster casts and mummy chamber are told by the museum's own page. Doors, windows and storeys are the house's; the inside walls and which cast stands where are guessed. The museum's halls look as
in its own photographs since the realism pass: a blue hall, a red one, a yellow mummy chamber (far smaller in life), their walls one painted picture (`ulikoolart.py`, run before `ulikoolhall.py`; Tallinn's `artkit.py`), the open
doors widened to 3 to 3.4 m, the steps drawn out to 4.6 m. `ulikooli2.js` keeps its painted house and the old steps for `?blender=0`. Route `ulikool`.

The A. Le Coq brewery in Tähtvere (`alecoq.py`, outside and inside, the survey's houses 2117 and 2237 taken out): through the shop and over its yard into the beer museum in the
old malt house: the time tunnel, the round room under the malt tower, between the green drums and out through the pub. Known: outlines, heights and roofs (the laser flight), the
fronts (the slanted air photographs), what each room shows, how it looks and the order they come in (the museum's own pictures and texts, ollemaailm.alecoq.ee). Guessed: where each
room lies and its size, that all of them are on the ground floor, the two doors in the end wall; the picture on that wall is made up. Route `alecoq`.

Tartu Airport in Ülenurme (`lennujaam.py`, the hall of the survey's house 2985 and its porch 3305 taken out; the wing, the tower and the annex stay `src/world/lennujaam.js`'s, which leaves out its
painted hall, porch and letters where `DRIVE_IN`): in by the porch, past the check-in desks, through security to the gate, over the apron, back in by the other gate past the baggage belt. Known: outline and
heights (the laser flight), the front, the canopy and the letters (the slanted air photographs, the architects' drawing of 2009), the apron's side (airport.ee), the check-in hall with its desks, belts, signs and
the wood upstairs (a newspaper's photograph of December 2009). Guessed: all that lies behind the desks, and which gate is for whom; no plan was found. Route `lennujaam`.

The Old Observatory on Toomemägi (`tahetorn.py`, outside and inside, the survey's house 2975 taken out; the low passage and the house to the west stay): by the main door into the foyer,
left past Fraunhofer's telescope, right under the star chart, out by a door in each hall's front. Known: the plan, the section and the four fronts (the architect's drawings of 2008 among the papers of the
museum's own competition, muuseum.ut.ee), how each room looks and what stands in it (the photographs in the same papers). Changed so that a car gets through: the main door 3.3 m for 2.2, the foyer's side doors
4 m for 2.1, the foyer two metres longer where the stairs are, and the outermost window of each hall's front is a doorway, which it is not. The lavatory and one block of stone are left out. Route `tahetorn`.

Aparaaditehas on Riia (`aparaat.py`, outside and inside, the survey's house 2321 taken out): in by the gateway on Kastani, whose ceiling carries the two wings over it, round
the open yard (the map's own ground), through between the bookshop and the café to Riia, along the bar of Kolm Tilli, through Armastuse saal to the gallery. Known: the outline,
heights and roofs (the laser flight), the fronts, the signs and what stands in the yard (the slanted air photographs, aparaaditehas.ee), the doors (OpenStreetMap), how the rooms
look (the house's own pictures of them). Guessed: each room's length and width, the furniture, that the gallery is beside the hall, the doors' width (4 m). Route `aparaat`.

The Gunpowder Cellar on Toomemägi (`pyssihall.py`, front, yard and vault): in from the yard by any of its three doorways, round the floor under the vault past the bar and the stage. It lies UNDER a hill that stays
as it is: `H.hill` in a recipe (the floor's height, the lip of the hill behind the front's top, how far along the front the ground is set anew, `lean` for buttresses) and `src/world/tartu/hillhall.js`,
which gives whoever is down there the hall's own floor and whoever is on the grass over it the hill's, as Helsinki's tunnels do; another cellar takes the same. A line of `malls.js` may say `walls`: the map's own
garden walls that go (told by their first point). Known: where the front stands and the hill (laser flight), the doors, buttresses, hood, canopy and all of the inside's look (photographs of the house's own page,
pyss.ee). Guessed: the walls' thickness, the vault's length and width, what is under the eastern gallery, the doorways' width (3.2 to 3.4 m). Route `pyssi`.

The market hall (`turg.py`, the whole house, outside and in; the survey's block is hidden): in by the glazed way on the river's side, by Vabaduse or by the goods' end, round four blocks of stalls under the
gallery, down a ramp into the fish hall and out by its own door. Outline, heights, windows, roofs and the river side's glazed way are the house's (laser flight, slanted air photographs); that it has a gallery round
one great hall, how high its ceiling is and how big the two halls are is told by a study of the house (TalTech, digikogu.taltech.ee). After photographs of the inside (visitestonia.com, 27 Dec 2026): the cream tiles
with their oxblood border, slate pillars, pale wooden boards between two lines of light, crates in rows, the round pictures of dishes under the skylight; what lies in crates and counters is one painted picture
(`turgart.py`). Guessed: where the pillars stand, the gallery's width, stalls, the ramp's place, the
goods' door and how wide the doors are. `keskus.js` keeps its painted fronts for `?blender=0`. Route `turg`.

The Ice Age Centre in Äksi (`jaaaeg.py`, the whole house, outside and in; what stands round it, the piers with it, is still `src/world/jaaaeg.js`, which keeps its plain house for `?blender=0`): in by the glass doors, by the side door,
by the goods' door in the south end or from the square by the lake, round the mammoth under two floors of gallery and through the café. Outline, heights, windows, banners and the four doors' places are the house's (laser flight,
slanted air photographs, street pictures); that a mammoth, an Irish elk, a cave lion, a cave for children, ice to touch and the polar bear Franz are shown there is told by the centre's own page (jaaaeg.ee). After photographs of the halls (visittartu.com, 27 Dec 2026): the nearly black hall with its polished floor, the mammoth before a
storm painted two storeys high, elk, boulder and lion on one white base before a red steppe, the three yellow rounds on the gallery, the polar bear and a penguin in one glass case over a map, the children's drawn
boards, violet lines of light (`jaaart.py`). Guessed: where exactly each of them stands,
the well through the floors, desk, shop and café, the doors' width, the ramps. An animal is a field of distances (`statue.py`) whose corners' light is evened (`body`, `ROUND`): the way to anything round in a hall. Route `jaaaeg`.

The Vanemuine concert house (`vanemuinehall.py`; its outside is `landmarks.py`'s `kh_block`, whose three glass doors stand open now, its terrace, ramp and steps `src/world/kontserdimaja.js`'s as before): up the steps
from the park or the ramp from the yard, in by any of the three doors, through the foyer into the great hall, up a ramp onto the stage and back by the other aisle. Known: doors, terrace, the block and the brick
box of the hall, that the hall is 400 m2 and 11 m high (the house's own page). After the house's own photographs of its rooms (vanemuine.concert.ee, 27 Dec 2026): the hall's plum walls and lit panels, the green seats
in pale wood, the falling side balconies, the organ on its red wall, the trusses; the foyer's tiles and dark border, its long light, mirrors, desks and granite columns. No floor plan was found: that all of it lies level
with the terrace, how many rows there are (fewer, so that a car goes round them) and the ramps for the stage's steps are guessed. The foyer is within 16 m of the Toomemägi lap: `toome-parity.mjs` leaves out what lies behind its front wall (`open` there) and nothing else. Route `vanemuine`.

## Tamme staadion (31 Dec 2026)

Martin: "Implement in pristine quality and realism the tamme staadion in Tartu. Use for all the elements blender ... to the football pitch and everything around it." Four recipes over Helsinki's kit
(`tools/hel/blender/hel.py`) and one of their own (`blender/tammekit.py`: the ground's frame, u along the pitch, w towards Kungla; rails, nets, lettering, lines), 20 to 60 s each:
- `tamme.py` the grandstand of 2011: concrete rows with their red seats, press box, glued beams and roof, terrace, ramps, stairs, the street's fence and gates (the survey's house taken out).
- `tammeplats.py` the grass pitch, the eight lanes, jumping and throwing grounds, hammer cage, goals, shelters, four 30 m masts, scoreboard, flags (cloth in the page's wind: `CLOTH` in `src/world/blown.js`), the road round it.
- `tammekyljed.py` the artificial pitch with its nets and masts, the service house, its yard, beach volleyball, the children's oval, climbing frame and swings.
- `tammelaas.py` basketball and tennis courts, their houses and fences, the practice strip, the discus cage.
Pitch, track, turf and courts are one ground sheet drawn by `src/world/tartu/tammeground.js`: all lines are worked out in the pixel from distances (never a painted canvas), over one small picture of blades and rubber
grains made in Blender (`tammeturf.py` -> `public/data/tartu/tamme-turf.webp`, a phone's `-s`). A line or a colour of the ground is mended there, a wall, seat or net in its recipe. What a car feels and meets is `plan.json`'s.
Known: every outline and height (the laser flight of 2024), roofs, lines and colours (air photographs straight and slanted), the look of stand, house and courts (open photographs, looked at only). Guessed: the inside of the press box,
which boards hang where (their words are made up, no sponsor's name), the scoreboard's figures. No people.
The garden lists of the town (`tools/prn/town`) had fences and plants on the grounds: `CITY=tartu python tools/prn/yards.py clear` takes out what stands in a hand-made place (`GROUNDS` in `handmade.py` is an outline for one), without making the rest anew.
`CITY=tartu node tools/hel/marks-test.mjs only=tamme`, route `tamme` (0 hitches over 25 ms on a computer and a phone, a phone 462 MB at most).

### Its fences give way (1 Jan 2027)

Martin: "let al the fencings be breakable. also the side" football pitch's ones. 327 lengths: the railing round the track, the high mesh round the side pitch, the tennis and practice courts'
fences and nets, the hammer and discus cages, the boards beside the track, the bars and gate leaves along Kungla. Each falls whole with its own shape, bent over by the car, and lies flat; the
car loses 2 to 4 m/s. Goals, gate piers, and the railings of the stand, the terrace and the ramps stay firm.

- A recipe writes a length as `[x0, z0, x1, z1, y0, y1, height, kg, width]` into `plan.json`'s `bays` (`bay` in `tammekit.py`).
- `node tools/loose/fences.mjs tartu` (a second) after every bake finds which triangles of the bake are each length's and writes `src/world/tartu/loose.json`. A bake newer than that file has
  its lengths as plain walls, and the game says so in the console ("baked anew").
- `length` in `src/world/tln/remasterkit.js` hands each to `world.giveWay`; `press` in `src/world/props.js` lays it down (`lies: true`).
- `node --import ./tools/draw-nothing.mjs tools/loose/fence-test.mjs city=tartu [each=18] [touch]` drives through a share of them; `CITY=tartu node tools/hel/marks-test.mjs only=tamme` the rest.

## The map's east: Ringraja tee, Hobunurme tee, Kakumetsa, Põvvatu (2 Jan 2027)

Martin: "planning an extension of tartu to east. main focus on the ringraja tee and hobunurme tee". 4.4 km2 inside the line he drew on a map (the edge itself moved out round
the yards it cut), sixteen new map squares (12_5 to 15_8) and three that grew (10_6, 11_6, 11_7), 373 houses. For the next piece of ground joined to Tartu, in order:

1. The edge into `tools/bake/boundary.json`, the squares into `rural_sectors.json`, then the bake for those squares alone (`BAKE_ONLY`), `tools/bake/merge_extension.py <out> public/data <squares.json>`
   (base and Rõngu's whole `meta.json` alike) and `NEW=<squares.json> tools/bake/stream_crossings.py`; without `NEW` that goes over the whole city.
2. True widths, mouths, bus bays and yards: `tools/bake/street_outlines.py tools/bake/seen/tartu-east.json`, outlines drawn along the edges read off the newest 10 cm air photo. A wrong width is mended in that list.
3. `frame.py`'s squares, then `ages.py`, `ehr.py`, the slanted photos, `houses.py`, `kerbs.py`, `walks.py` for the new squares (an older square that a newer street map changed is put back with git).
   A walk no survey has is a line in `kerbs.py` (`add=` a street, `walk=` its width: Vankri tee).
4. `greens_zones.py <pbf> <squares>` and `yards.py write <squares>`, `greensquares.py`; `roadwear.py`, `roadside-dump.mjs` and `roadside.py`, `street_bumps.py`, `map_under.py` last.
5. Stops, lamps, signs, benches and poles by hand where no survey has them: a stop that is only a sign on a post has `bin` -1, and `hw` 0 where no yellow zigzag is painted. Look each new stop up against the edge:
   one 440 m outside it came along.
6. Before the houses: `tools/tartu/spoil.py` (the height flight caught the gardens while they were being built: old heaps of soil go) and `tools/tartu/nocrown.py` (one tree in five of the list stood in mown gardens and
   ploughed fields: what the newest air photo does not show goes; `show=x0,z0,x1,z1,out.jpg` draws it first). A road or a lap's tool that writes one of these squares anew from older data runs both again.
7. Its 180 homes are twenty recipes, `tools/tartu/blender/{ringraja,ratsu,kaariku,vankri,hobu,toone}*.py` over `eastkit.py`: one `E.home(...)` a house on the survey's own walls, `made=` where the survey is older than the
   house, `on=` what stands before a wall. Hedges, netting and thujas newer than the 2024 flight are lists in `src/world/tartu/eastgardens.js`. Drives: `CITY=tartu marks-test only=east`. A garden thing (a shed, a table, a trampoline) that lands on a street is moved off it by the bake, which says so; a hedge or a net is not: look.
   The farms and single houses round the estates are eight more (`east1` to `east8`, 35 houses); what stands deep in trees was read off the slanted photos as far as they show it.

Guessed: the exact spot of some signs and of the lamps (read off the air photo), what a garden fence is made of. Checks: `freeze-profile route=ringraja` and `eastfarms`, `phone-lap-memory.cjs track=ringraja`, both with `q=city=tartu`.
