# Riga: rails, stations, quays, boats and bridges

All tools read what was downloaded (`RIGA_SRC`), so run them with `python3 -I`. No photograph and nothing downloaded is in the repository. Street photographs,
the air photo and the laser scan were looked at for shapes and colours only. Nobody stands anywhere, and no operator's name or number is on a vehicle.

| file | what it is | writes |
| --- | --- | --- |
| `rails.py` | tram lines, the railway, their wires and poles, the trolleybuses' wires | `public/data/riga/rails.json` (`src/world/hel/rails.js` draws it) |
| `platforms.py` | the stations' platforms; the trains, trams, trolleybuses and buses that stand still | `public/data/riga/platforms.json` (`src/world/hel/stations.js`) |
| `blender/rolling.py` | those vehicles, made in Blender | `public/data/riga/bake/rolling.bin` |
| `quays.py` | where the land ends at the water in a wall; the city canal's stone edging | `public/data/riga/quays/` (`src/world/hel/quays.js`) |
| `river.py` | the embankment's parapet and steps, boats, ships, yacht harbours (the bridges over the Daugava: `blender/{vansu,akmens,dzelzcels,salu,dienvidu}.py`) | `src/world/riga/river.json` (`src/world/riga/river.js`) |
| `blender/river.py` | their shapes, made in Blender | `public/data/riga/bake/river.bin`, `ships.bin` |
| `ends.py` | the bridges' ends brought level with the streets; `vectors.py` calls it | `work/ends.pkl` |
| `spans.py` | every street bridge read again from the laser scan, along its own street's line: its height, how wide it is to the left and to the right | `work/spans.pkl` |
| `young.py`, `through.py` | the bridges newer than the scan; the streets under a bridge, and a way up onto the next bridge, held against each other (`ends.py` calls both) | |
| `lower.py` | the ground: dams the scan left out (`banks`), streets and tracks under a bridge laid at their true height | `work/ground.npy`, the heights in `sec/*.kvs` |
| `tubes.py` | the streets that go through in a tunnel under the railway or a street (`lower.py banks` and `ends.py` call it) | `work/tubes.pkl` |
| `joints.py`, `feet.py` | the roads smoothly onto a bridge and off it: the bridges' ends (`ends.py` calls it), the ground at their feet (`lower.py` calls it) | |
| `clear.py` | trees, huts and pumping stations out of the roadways and off the bridges | `sec/*.kvs`, `walls.json` |
| `bridgecheck.py` | says what is wrong at the bridges and the waters; writes no map | `tools/riga/drives/bridges.json`, the test's drives |

## In order, after a new bake

    python3 -I tools/riga/ends.py                         some 12 minutes, 0.5 GB; after ground.py, only if the net of bridges changed (it finds an end
                                                          that moved by up to 5 m by itself). `ends.py further`, 3 minutes: the long ways alone
    python3 -I tools/riga/vectors.py                      (the map's lists: the bridges come into vectors.json there; `ends.py write`, 90 s, puts them alone anew)
    python3 -I tools/riga/spans.py                        30 s; the scan along each street's bridge (after ends.py)
    python3 -I tools/riga/lower.py banks                  2 to 3 minutes; the dams into the ground, the tunnels' floors. `look` as a last word writes nothing, here and in the next
    python3 -I tools/riga/ends.py write                   90 s; the bridges on that ground
    python3 -I tools/riga/lower.py                        60 s; the streets and tracks under them, the ground at the bridges' feet
    python3 -I tools/riga/ends.py write                   90 s; once more, their ends on the ground as it is now
    python3 -I tools/riga/lower.py feet                   70 s; the ground at the bridges' feet alone
    python3 -I tools/riga/ends.py settle                  20 s; the bridges as they stand, their ends alone laid to it
    (and those two once more: a foot and a bridge's end lay themselves to each other. Not `ends.py write` again: it finds each end anew, and a place that was good may break.
                                                          `settle` reads `work/foot.json`, which `ends.py write` leaves: which bridges are footbridges)
    python3 -I tools/riga/clear.py all                    2 minutes; after anything that writes sec/*.kvs
    python3 -I tools/riga/underdecks.py roads             6 s; after every ends.py write
    node tools/overpass-test.mjs city=riga --drive        3 minutes: a car along every street over and under a bridge, both ways
    node tools/overpass-test.mjs city=riga --onoff        13 s: how smoothly the roads go onto the bridges and off them
    python3 -I tools/riga/ends.py lamps                   2 s; after furniture.py: the lamps at the foot of a highway's dam set up on it
    python3 -I tools/riga/rails.py                        1 to 2 minutes, 1.1 GB: under the lock; after street.py, ground.py and bake.py
    python3 -I tools/riga/platforms.py                    40 s; after rails.py
    python3 tools/hel/tramstreets.py                      2 s; after rails.py or pave.py: which streets of stone have rails (src/world/tramstreets.json)
    python3 -I tools/riga/quays.py                        a minute; after bake.py and vectors.py. `quays.py 0_1 1_1` for some squares
    python3 -I tools/riga/river.py                        20 s; after quays.py
    python3 -I tools/riga/bridgecheck.py 60               1 to 2 minutes: what is left
    flock /tmp/riga-browser.lock env CITY=riga node tools/hel/marks-test.mjs only=bridges      some 5 minutes

The Blender files only after a change of a shape: `/tmp/bv/bin/python tools/riga/blender/rolling.py` and `.../river.py [river | ships]`, some seconds each.

## Rails

Where a track runs is OpenStreetMap's. The railway is broad gauge, 1520 mm, the trams 1524. A tram's track lies in what the street has (`work/street.pkl`: setts
or tarmac) where it runs in the street, else in grass where the infrared air photo is green, else in setts within 1.7 km of the city's middle and in ballast
beyond. The map's corners are rounded, and a branch leaves its track in a bend that begins 9 m before the switch. The railway has portals over its electrified
lines, the trams poles or hooks on the houses' walls. A trolleybus has two wires 0.6 m apart over each direction's lane, on the streets that have them.
The wires fade out with distance, as Helsinki's. The concrete piers of a railway bridge are left out where the steel arches stand.
No mast stands under a street's bridge (it would come up through the deck, and stop a car on it): the wires hang from the bridge there. A train or a wagon under
a bridge stops a car down there alone (`src/world/hel/stations.js`, `lies`).
Rail Baltica's line and station, which are being built, are left out, and so is everything inside the race track's outline.

## Stations and what stands there

Riga Central, on its bank, and the suburban stops have their platforms, benches, lamps and boards. At some of them a train stands: the new electric ones (dark
grey, white, a yellow line) and the older ER2 (yellow and blue). Trams stand at stops where no car drives over their track and in the depots: the low floor
tram in blue and white, and pairs of old Tatras. Trolleybuses and buses stand in the bays of their stops, in the turning loops and in the depots, never in a
car's lane. Goods wagons stand on the longer sidings. It is a seeded pick, the same on every page. Each vehicle has a simple form for afar.

## Quays and what floats

The quay walls follow the baked squares' own water line, 1.6 m out from it (the ground's 2 m grid slopes down before it, and lay over the wall's foot): granite from the ferry terminal to the Central Market, concrete elsewhere, a low edging of stones along
the city canal, whose tops go up with the lawn behind them (`crest` in `quays.py`). The river, the canal and the lakes that are open to the sea lie at 0.2 m.
The parapet of 11. novembra krastmala is granite posts with cast iron panels, 1.07 km of it, with three flights of steps a car can drive down to the water's edge.
Two river boats, a steamer and the ferry lie at their quays, launches on the canal, house boats at the AB dam, and yachts and motor boats at the piers that
OpenStreetMap has. The piers are to look at only: a car does not get onto them.
The ferry's name is made up. The bridges over the Daugava are landmarks (`blender/bridgekit.py` and a recipe each), drawn over and beside the map's own decks; run them again after a change of `vectors.json`'s decks.

## Bridges

A bridge's place is OpenStreetMap's, its height the laser scan's. `ends.py` makes these things good:

- the ground is laid up to a bridge every 2 m, so its end stood 5 to 40 cm over or under the street. Each end goes on until the two are level, and the rest is eased out;
- the scan calls many ramps and highways "water" or "low plants", and the ground under them was filled in from beside them, up to 8 m too low. The street goes on there
  at the scan's height and width, on a dam between two walls with a parapet (`wall: 1`: `src/world/decks.js` draws it, `src/world/data.js` makes it solid), and open where
  another street runs through under it: 450 and 290 m between Dienvidu tilts and Slavu tilts, both ends of the Gaisa, Kalnciema and Ziepniekkalna bridges, Deglava, Akmens, Salu.
  Its walls and parapets are `src/world/riga/damwall.js`; the lines painted on the road and the lamps come up onto it (`topAt` in data.js), and no tree of the map's
  stands under a bridge (`river.js`);
- a bridge's carriageways and paths came each as wide as the whole bridge, one over the other, with railings across the roadway. What one covers is taken off the next,
  and a railing stands only where nothing lies beside it. A path that is gone that way leaves its pavement along the edge (`fw`);
- its piers are said here (`pr`), clear of the streets, tracks and bridges below: Vansu tilts' 312 m under the cables stand free, Dienvidu tilts has a pier under each pylon;
- a footbridge that ends in the air goes down the flight of steps OpenStreetMap has there, as a ramp; short pieces that hang in the air with both ends are left out;
- two bridges newer than the scan are left out (`GONE`).

`src/world/data.js` (on a Riga page alone) takes a car over the joints of a bridge's pieces without a step: a piece used to go on level past its end, a step of up to
30 cm where the next one climbs, and there was a hole on the outer side of a bend.

### Over and under: the ground, the tunnels, the joints (24 Dec 2026)

- **What the scan hides.** `spans.py` reads the scan again along each street's own line over a bridge: the bridge's true height and where its roadway ends to the left and to the
  right. `through.py` then takes off what stands across a way: a railing, a parapet or an end wall where a street runs through, and a bridge's end that another street passes under.
- **Dams.** Where the scan called a ramp "water" or "low plants" the ground lay 5 to 8 m too low beside or under it, and a car drove off an edge. `lower.py banks` raises 32 such dams to their
  street, the roadway's edges with it, and lets them fall off to the sides; `BLACK` is a list of pieces of interchange to be read whole from the scan's own points (J. Cakstes gatve by
  Ziepniekkalna iela, the ramp of Kugu iela up to Akmens tilts) and of three pits: the ground was dug through 13. janvara iela over the canal's pipe (1.3 m), Ranka dambis over
  a brook's (3 m) and Ogres iela over a walkers' tunnel (1.5 m), because the net has those as water or as a way below. A street at a dam's foot keeps its own roadway (`beside`, `keeps`).
- **The street below.** `ground.py` brought the ground up to a bridge's end as wide as the bridge, and a street right behind that end was lifted with it (11. novembra krastmala by 4 m, Lacplesa
  iela under the railway by 3.3 m: a hump with 2.1 m left under the slab). `lower.py` lays every street, yard way and track with a bridge over it at the scan's height, straight on where the
  scan could not see it, 45 m each way, and fills a short ditch beside or between two bridges (water the scan saw on the road, J. Cakstes gatve's ramp); `OPEN` is a list of ways laid by hand: one the scan sees lower
  than the street net has it, Mukusalas iela before its new bridge (a bank of 1 m across it), the ramp by Vansu tilts (a walkers' ramp lay 1 m high across it). `lower.py open` lays those alone, `lower.py feet` ends with them.
- **Tunnels.** Three streets run through a dam: Dzirnavu iela (95 m) and Emilijas Benjaminas iela (67 m) under the railway, and a ramp under the ring road at (8957, -4372) (42 m).
  `tubes.py` lays their floor and makes the lid a bridge with `tube: 1`: what goes over it drives on it, a railing stands over each mouth, and `src/world/riga/damwall.js` (`tube`) draws the walls and
  the ceiling. The trench is 2.85 m wider than the walls on each side: the ground's squares are 2.8 m from corner to corner, and with less the bank stood in through the walls
  as a row of spikes. The lid is wider still, its edges at the ground's own height. The other ways the map calls level -1 need nothing: they lie on the ground as it is (their tops are not built, or are houses), or are a house's car park.
- **The joints.** `joints.py` (from `ends.py`) gives every bridge five heights across, a station every 1.5 m near its ends, and lays its end to what goes on there: the same height, tilt and slope, over
  some 8 m. `feet.py` (from `lower.py`) lays the ground at its foot the same way, 14 m out, the roadway and a metre to each side, and fills the slits a slanting end leaves over the
  ground's 2 m grid. A row of vectors.json has two heights or five then, nine or thirteen where a bridge is wider than 16 or 28 m; every reader takes the mean of what is there.
  The pieces one bridge is cut in (a dam, then the span) are smoothed as one; a joint gets no tilt over 5 % (ground and bridge had tilted one another a little more with every run); a wide
  roadway's end that turned off into the street beside it ends straight (`unhooked` in `ends.py`); strips of one roadway that ran up to half a metre apart are closed (`seams`: a wheel fell through).
  Where the drop beside a slanting end reaches back into the roadway the bridge goes on over it, 3 m at most, to firm ground (`joints.over_slits`, 123 ends); where the bank laid up to a bridge breaks
  off further out (Mukusalas iela), the ground is eased up to 28 m out.
  `feet.through` puts the ground under a bridge's top wherever it came up through the roadway (Slokas iela 0.4 m, Salu tilts 13 cm across the whole road: 160 bridges had such places).
- **Bends.** At a bend two pieces of a bridge meet on the line that halves it (`mitres` in `src/world/data.js`, `on` in `joints.py`). A piece used to reach 2.5 m into the next one, a step of
  up to 20 cm at the inner edge of 92 bends. The drawn top (`src/world/decks.js`) meets on that same line.
- **Railings where a car could drive off.** A railing that stood across a merging lane was taken off a few metres too far, and beside a ramp by Slavu tilts a car could drive off the edge, 10 m down.
  `joints.guarded` (from `ends.py`; `ends.py rails`, 4 s, does it alone) puts one wherever an edge has none and nothing to drive onto lies 0.3 to 0.7 m outside it, over 1.2 m and more of it: 558 m at some 70 bridges, then 96 m at 36.
- **No railing in a lane.** A footbridge beside a highway is as wide as road and path together (`spans.py`), and its inner railing stood up to 5 m inside the carriageway: a lane of Karla Ulmana gatve
  was shut off for 270 m one way and 220 m the other. `joints.open_lanes` takes a railing off wherever it stands over 0.9 m within a carriageway and the ground beyond it is as high as the bridge (538 m on
  14 bridges); the outer railing stays, and between two bridges every railing does. It runs before `guarded` in `ends.py write`, `rails` and `settle`.
- **An edge beside a bridge at another height.** `guarded` asked only for a drop of 1.2 m: where two carriageways part (Slavu tilts (4822, 2494), G. Zemgala gatve (4160, -1095)) the other one stood 0.35 to
  1 m higher or lower behind a slit, and a wheel went into it. For 2 m of that and more both edges get their railing (97 m).
- **Slits between two pieces.** Where two ramps merge, the narrow V between them was open for 1 to 2 m before its railings began, wide enough for a wheel. `WEBS` in `joints.py` is a list of four such places
  (Slavu tilts, Dienvidu tilts twice, Ziepniekkalna iela): a small piece across, its heights those of what lies beside it, and `guarded` gives it a railing on the open side.
- **By hand.** `BY_HAND` in `through.py` is for a ramp that neither the scan nor the photo has: the one off Ziepniekkalna iela's new bridge at (2116, 5613), down to its street at 7 %; and for the
  forecourt by Eksporta iela (-66, -659), which lies on a slab over a brook: the scan sees a hole of 1 to 7 m there. It is one level piece now, a railing to the water.
- **A bridge that lies there twice** (OpenStreetMap's two ways over one slab, or a short piece on a longer one) is there once (`joints.once`).

How it is looked at: `node tools/overpass-test.mjs city=riga --drive [x z radius]` (`tools/overpass-riga.mjs`: a car along every street that has a bridge over, under or within reach, both ways; `TRACE=1`
prints a drive and, where the car stops, the walls round it) and `--onoff` (`onoff.mjs`: steps, kinks and tilts where a road comes onto a bridge or leaves it, worst first). `OT_DATA=<folder>/` tests another copy of the
map, `RIGA_OUT` and `RIGA_SRC` make one. `FEET=x,z python3 -I tools/riga/lower.py look` says what the ground at one bridge's foot is given. Other cities' test is as it was.

### What lies and stands under and on them

`under.py` says where a bridge is, how high over the ground, and what is a dam; every tool that lays, plants, paints or sets something asks it. The street net's own list of
bridges (`net.pkl`) is shorter than what `ends.py` draws: no tool goes by that one any more.

- **The photo.** A bridge's top lies in the air photo on the ground below it, with its cars and beside it its shadow. `underdecks.py photo` paints those places again: what lies there is
  known (the lower streets' outlines, `land.py`'s lawns, yards, gravel), so each pixel gets the mean colour of its own kind near by and the grain of real ground of that kind.
  Bare pale earth where a lawn would lie: it never rains there (its colour is one line in `src/world/terrain.js`, Riga's alone). No streaks drawn in from the sides. Each run begins with the raw photo, so a second one gives the same picture.
- **The roads.** A street on a bridge (`e: 1`) is not painted on the ground (`src/world/roadtex.js`, Riga alone). The streets below go on under the bridge: their tarmac (`bake.py --streets`),
  their lines, pavements and kerbs (`pave.py`). A bridge reaches a few metres further than OpenStreetMap says, so its street's last metres were painted on the ground under its end:
  `underdecks.py roads` gives them to the bridge (`end: 1`). It is the last step after anything that writes vectors.json, and works them out anew each time (the pieces of its last run are
  joined to their streets first: 64 had grown stale when the dams went into the ground, 22 are right).
  A bridge may also stand in the middle of a street that OpenStreetMap calls no bridge (Akmens tilts over Kugu iela, the ring road over its tunnel): `tails` in `under.py` tells which street
  lies on top by the height of the ground, or of the dam, 3 m before the bridge and 3 m after it. A street that passes below keeps its tarmac, and is given it where street.py took the place for a crossing (`on`).
- **Pavements on a dam's bank.** The city's base map has pavements and paths where a dam's slope lies in this ground (a wall holds it in life): `Under.leans()` names those steeper than
  31 degrees (13), and out of a longer one `Under.lies()` cuts what is on the bank's own face within 40 m of a bridge (120 pieces, 3,600 m2: Slavu tilts at (4440, 2950), Jurmalas gatve at
  (-3250, -30)); `pave.py` and `land.py` lay grass there. A river's or a canal's own bank keeps its paving.
  And what no street covers of a bank steeper than 39 degrees within 40 m of a bridge is grass whatever the photo shows (`Under.bank()`, `land.py`): grey from the wall that stands there in
  life, or from the street above it, it was a lump of rock with green spots beside Kugu iela. Where a carriageway's own outline goes down such a face the tarmac ends at its crest, never in
  a lane (`Under.lies()` and `off()`, 28 places, 1,800 m2, the largest by Dienvidu tilts at (376, 3133)): `bake.py --streets` and `cover.py`.
- **The slit beside a street tunnel's lid.** Its trench is a step wider than the lid, and 8 railway tracks ran down into it, up to 5 m, and up again: `rails.py low` (`lids`) takes each over it
  on a small slab without walls (and one that runs along the lid's slanting edge, a rail of it in the air before Dzirnavu iela's portal), and puts the metre of a tram's track that lay up on the deck, where another crosses it there, down to the rest of it (3).
- **The bridge's own tarmac as a street below.** The street tool follows tarmac in the air photo, and over a street the photo has the bridge: eight strips of carriageway with kerbs lay on the
  ground under Slavu, Dienvidu, Deglava and Piedrujas' bridges where no street is. `Under.bare()` says where a carriageway cannot be the ground's; `bake.py`, `land.py` and `pave.py` ask it.
- **The seam at a bridge's end.** A street's outline and the deck's end were up to half a metre apart, and the lawn under both lay across the lanes as a green line. `foot` in `bake.py`
  draws the street 1.5 m in under the deck (164 of the city's bridge ends had such a gap, 4 have one now). And `street.py`'s carriageway ends there with an edge across the lanes, where the scan of a
  kerb near by put a kerbstone: `Under.feet()` says where the streets come onto the bridges, and `pave.py` lays no kerb across there.
- **The wheels.** `cover.py` says tarmac, gravel or earth under a bridge, not the top's tarmac. Grey ground round a bridge of the suburbs is trodden ground more often than a
  yard, so between its lower streets gravel lies there, not a yard's tarmac with an edge (`land.py`).
- **Wires and poles.** `rails.py`: a trolleybus's wire goes up onto the bridge its street goes up onto (they hung over the river), its poles stand in the bridge's outer edges (two decks side
  by side are one bridge), and a wire below somebody else's bridge hangs 0.3 m under its slab. The railway's two wires come down under a low one together (`rail`): such a length has four
  figures more, how high both hang over the rail at its two ends (`src/world/hel/rails.js`, `hang`).
- **The railway's own bridges** reach from bank to bank (`long`): OpenStreetMap ends many where the bank already falls to the street, and the tracks went down into the street and up again.
- **Lamps.** A lamp on a wires' pole of a bridge stands up there (`furniture.py`, `src/world/props.js`: kind 66 with 1 as its last figure). No other lamp, sign, bench or fence comes under a
  bridge it would not fit under.
- **Trees.** None stands under a bridge or within 4.5 m beside one (`src/world/riga/river.js`; `BY` in underdecks.py is the same figure).
- **Houses.** Two pumping stations stood through the ends of Akmens tilts: clear.py takes them out of the squares; one it does not know `underdecks.py houses` hides (walls.json), and `check` names it.
- **Piers and slabs.** `src/world/riga/bridgelook.js`: rows of columns with widened heads on dry land, as the street photographs show them (how many: the third figure of a pier in vectors.json's `pr`,
  written by `underdecks.py roads`; a car meets each by itself, `src/world/data.js`), a wall where a pier stands in water, the slab's underside darker towards its middle. The river bridges
  (`decks` in plan.json) have their piers from their own recipes; `WALL` in underdecks.py is the one pier on land that is a wall (it is painted, under Salu tilts).
- **Hard ground the photo hides.** `TARMAC` in `land.py`: outlines of places that look like sand from above and are paved (the bus turning place under Salu tilts, the big arena's front).
- **Street tunnels** (`tube`, `tubes.py`) are bridges to all these tools: the ground under them is the street's.
  Their floor is tarmac from wall to wall and out to where the street begins again (`floors` in `under.py`, read by `bake.py --streets` and `cover.py` by themselves): before, the railway's
  gravel lay across both streets under the central railway, to the eye and the wheels. `pave.py` takes pavements and kerbs off it (outside a mouth only off the lanes: a raised pavement lay
  across both ends of Emilijas Benjaminas iela's), `green.py` fences, there and on every carriageway below a bridge (`on`): a guard rail stood in the ring road's ramp. Both must run after
  the last change of a lid. After a change to a tunnel: `green.py 15_-6 3_2` (40 s), `pave.py 15_-6 3_2` (75 s), `bake.py --streets --only 3_2,15_-6 --workers 1` (25 s), `cover.py 3_2 15_-6` (25 s).

The bridges themselves, after a new bake of the squares, a new scan or street net (the race track's five squares are never touched). `ends.py write` begins anew from the scan each time; what comes
after it only settles the ground and the ends on each other, twice, for a whole pass more would let them drift:

    python3 -I tools/riga/spans.py                            30 s
    python3 -I tools/riga/lower.py banks                      2 min: the dams, the pits and the tunnels' trenches (`lower.py tubes`, 5 s: those alone, then `ends.py rails`)
    python3 -I tools/riga/ends.py write                       1 min and a half
    python3 -I tools/riga/lower.py                            1 min and a half
    python3 -I tools/riga/ends.py write                       1 min and a half
    python3 -I tools/riga/lower.py feet; python3 -I tools/riga/ends.py settle        1 min and 16 s, both twice
    python3 -I tools/riga/clear.py all                        2 min: no tree in a roadway, no house's corner in a ramp
    python3 -I tools/riga/bridgecheck.py 60                   1 min and a half: reads the map as it stands (it lays nothing) and writes the drives of tools/riga/drives/bridges.json
    node tools/overpass-test.mjs city=riga --drive            1 to 6 min, by how busy the machine is; then --onoff, 10 s to 1 min
    node tools/bridge-ends-test.mjs city=riga list            25 s: each lane's two wheels at a bridge's end, and a bank or a trench across a street beside one

Then what stands on and under them. After a change of the bridges, in this order (all for the squares with a bridge alone: `SQ=$(python3 -I tools/riga/underdecks.py squares)`; never the race track's five):

    for n in vansu akmens salu dienvidu; do <blender python> tools/riga/blender/$n.py; done      a minute: the river bridges stand on the decks of vectors.json
    python3 -I tools/riga/underdecks.py roads                 6 s
    python3 -I tools/riga/underdecks.py houses                5 s
    python3 -I tools/riga/rails.py                            90 to 140 s, 1.1 GB; then platforms.py 45 to 65 s, quays.py 15 s, river.py 8 s
    python3 -I tools/riga/furniture.py $SQ                    2 min; then ends.py lamps
    python3 -I tools/riga/green.py $SQ                        90 s
    python3 -I tools/riga/pave.py $SQ                         3 min, 2 GB
    python3 -I tools/riga/bake.py --streets --only=...        1 min (the squares with commas between them, and the = or a minus sign is taken for a word)
    python3 -I tools/riga/cover.py $SQ                        6 min
    JOBS=2 python3 -I tools/riga/underdecks.py photo          4 to 10 min; then the KTX2 of the tiles in RIGA_SRC/work/underdecks.txt (`node tools/bake/ortho-ktx2.mjs`)
    python3 -I tools/riga/underdecks.py check 20              20 s: everything that reaches a slab, stands on a road below one or lies there and belongs up on it

## Trams, trains and boats that move (26 Dec 2026)

Martin's picks 1 to 3 of twenty ideas for the city. `src/world/lines.js` draws and moves them (Helsinki's stand on the same file; `&lines=0` without), `src/world/riga/lines.js` says which kinds Riga has, `src/world/riga/timetable.js` where each is at
any second: from the clock all players share and nothing else, so everybody sees the same tram and nothing is sent. In order, after `rails.py` and `platforms.py` ran:

    python3 -I tools/riga/lines.py fetch                      once: the lines' routes and stops (OpenStreetMap)
    python3 -I tools/riga/lines.py ways                       40 s: seven tram lines and four train routes laid along the city's own rails
    python3 -I tools/riga/lines.py apart, ways, gaps, ways    (one after another, once after rails.py: tracks too near one another for two trams moved apart, gaps closed)
    node tools/riga/lines-heights.mjs                         20 s: the tracks' heights, from the map a car drives on
    python3 -I tools/riga/lines.py times                      the speeds (bends, stops, what goes before) -> public/data/riga/lines.json
    python3 -I tools/riga/lines.py clear                      the parked trams and trains on a driven track out of platforms.json, lamps and bins within 1.75 m out of the props; run again after platforms.py
    node tools/riga/lines-test.mjs                            half a minute: no two of them on one place at any second of a round, heights, speeds, stops
    python3 -I tools/riga/boats.py                            15 s: the boats' rounds under the bridges -> public/data/riga/boats.json
    <venv python> tools/riga/blender/trams.py                 1 min: the trams' paint, dirt and shade baked into one picture -> public/data/riga/bake/trams.webp
    <venv python> tools/riga/blender/trains.py                2 min: the trains' the same way -> public/data/riga/bake/trains.webp
    python3 tools/bake/leaf-small.py                          some seconds, after either: the same pictures half as wide and high for phones -> trams-s.webp, trains-s.webp (light-lint asks for it)
    <venv python> tools/riga/blender/lines.py                 15 s: the sections and the boats, near, middle and far -> public/data/riga/bake/lines.bin

- A tram is three sections (an old one two cars, a train four or five), each stood on two points of its line: a wrong place is mended in `lines.py`, a wrong shape of a tram
  in `trams.py`, of a train in `trains.py`, of a boat in `lines.py`. A new kind is a unit there, a line in `UNITS` and one in `SETS`.
- The trams are `blender/trams.py` (their shapes) and `trampaint.py` (their paint), made anew on 26 Dec (Martin: "trams could use perhaps some more detail and blendered look? with shades
  etc"), after open street photographs of Riga's own two kinds; no operator's name, number or maker's badge on them. A body is one bent skin (`Skin`: a profile up, a nose) that both files
  read, so what is painted lies where the shape has it; the windows, doors, joints and dirt are paint with a little height, and Blender works out the shade where shapes meet (`charts`: which part of the
  picture shows which wall). A changed colour or line: both tools; a changed shape that bends no wall: `lines.py` alone.
  Three forms: whole within 36 m of the camera (a phone 22), a simpler one to 95 (55), a plain one past that. 16-bit places in the picture (`Kit.atlas`).
- The trains the same way the same day (`trains.py`, `trainpaint.py`, on the kit Helsinki's and Tallinn's were made with, `tools/hel/blender/carkit.py`): the graphite and yellow one of 2023, low between
  its doors, and the older blue and yellow one with the red foot, every third. Their picture lies under the trams' in the game's one (`pictures` in `src/world/riga/lines.js`), so all of it stays one program.
  High up a nose may not begin behind the first figure of its `lean`, or the roof folds over there: a black wedge in the shade.
- A low floor tram's bellows and the blue covers over its wheels under the joints turn with the next section in the corners' program (`lnTurn`, by the two angles in `aLive`).
- The parked trams, at stops and in the two depots, and the trains that stand at the platforms are the same ones (`DRAWN` in `src/world/hel/stations.js`): a line with one place on it. What a car meets of them is the stations' own.
- All of them are one material and one program: what a corner is of (lacquer, rubber, a window, a lamp, the sign) is in `aKind`. Lacquer and glass mirror what the cars' paint mirrors. Behind a
  window the lit room is worked out in the pixel, by where the eye looks: ceiling lights, seats, yellow poles, the street through the far windows, the dark cab. Nobody sits there.
- A car that a tram meets is shoved off its rails, takes on some of its speed and can drive on; the tram never stops for it (`tick`). One pinned against a house goes through after a third of a second.
- The canal's launches are 1.7 m high because the lowest footbridge leaves 1.8 m (361, -483). They turn by the Central Station, where the canal goes underground, and out on the river by the railway bridge.

Birds go up before a tram or a train that comes near (`passing` in `lines.js`): Riga's places for them are lists in `src/world/riga/birds.js`, the birds themselves `src/world/birds.js`.

## Checked by

`node tools/riga/lab.mjs <dir> river models=vansu ground=0 view:-30,8,95,20,20,0,60` shows a model alone. The game's pictures are `tools/hel/shots.mjs` with `CITY=riga`.
