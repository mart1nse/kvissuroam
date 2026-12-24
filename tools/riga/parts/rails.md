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
| `bridgecheck.py` | says what is wrong at the bridges and the waters; writes no map | `tools/riga/drives/bridges.json`, the test's drives |

## In order, after a new bake

    python3 -I tools/riga/ends.py                         some 12 minutes, 0.5 GB; after ground.py, only if the net of bridges changed (it finds an end
                                                          that moved by up to 5 m by itself). `ends.py further`, 3 minutes: the long ways alone
    python3 -I tools/riga/vectors.py                      (the map's lists: the bridges come into vectors.json there; `ends.py write`, 10 s, puts them alone anew)
    python3 -I tools/riga/ends.py lamps                   2 s; after furniture.py: the lamps at the foot of a highway's dam set up on it
    python3 -I tools/riga/rails.py                        1 to 2 minutes, 1.1 GB: under the lock; after street.py, ground.py and bake.py
    python3 -I tools/riga/platforms.py                    40 s; after rails.py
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

### What lies and stands under and on them

`under.py` says where a bridge is, how high over the ground, and what is a dam; every tool that lays, plants, paints or sets something asks it. The street net's own list of
bridges (`net.pkl`) is shorter than what `ends.py` draws: no tool goes by that one any more.

- **The photo.** A bridge's top lies in the air photo on the ground below it, with its cars and beside it its shadow. `underdecks.py photo` paints those places again: what lies there is
  known (the lower streets' outlines, `land.py`'s lawns, yards, gravel), so each pixel gets the mean colour of its own kind near by and the grain of real ground of that kind.
  Bare pale earth where a lawn would lie: it never rains there. No streaks drawn in from the sides. Each run begins with the raw photo, so a second one gives the same picture.
- **The roads.** A street on a bridge (`e: 1`) is not painted on the ground (`src/world/roadtex.js`, Riga alone). The streets below go on under the bridge: their tarmac (`bake.py --streets`),
  their lines, pavements and kerbs (`pave.py`). A bridge reaches a few metres further than OpenStreetMap says, so its street's last metres were painted on the ground under its end:
  `underdecks.py roads` gives them to the bridge (`end: 1`). It is the last step after anything that writes vectors.json.
- **The wheels.** `cover.py` says tarmac, gravel or earth under a bridge, not the top's tarmac.
- **Wires and poles.** `rails.py`: a trolleybus's wire goes up onto the bridge its street goes up onto (they hung over the river), its poles stand in the bridge's outer edges (two decks side
  by side are one bridge), and a wire below somebody else's bridge hangs 0.3 m under its slab. The railway's two wires come down under a low one together (`rail`): such a length has four
  figures more, how high both hang over the rail at its two ends (`src/world/hel/rails.js`, `hang`).
- **The railway's own bridges** reach from bank to bank (`long`): OpenStreetMap ends many where the bank already falls to the street, and the tracks went down into the street and up again.
- **Lamps.** A lamp on a wires' pole of a bridge stands up there (`furniture.py`, `src/world/props.js`: kind 66 with 1 as its last figure). No other lamp, sign, bench or fence comes under a
  bridge it would not fit under.
- **Trees.** None stands under a bridge or within 4 m beside one (`src/world/riga/river.js`).
- **Houses.** Two pumping stations stood through the ends of Akmens tilts: `underdecks.py houses` hides them (walls.json), `river.js` frees the ground.
- **Piers and slabs.** `src/world/riga/bridgelook.js`: rows of columns with widened heads on dry land, as the street photographs show them (how many: the third figure of a pier in vectors.json's `pr`,
  written by `underdecks.py roads`; a car meets each by itself, `src/world/data.js`), a wall where a pier stands in water, the slab's underside darker towards its middle.

After a change of the bridges, in this order (all for the squares with a bridge alone: `SQ=$(python3 -I tools/riga/underdecks.py squares)`; never the race track's five):

    python3 -I tools/riga/underdecks.py roads                 6 s
    python3 -I tools/riga/underdecks.py houses                5 s
    python3 -I tools/riga/rails.py                            90 s, 1.1 GB; then platforms.py 40 s, quays.py 17 s, river.py 40 s
    python3 -I tools/riga/furniture.py $SQ                    2 min; then ends.py lamps
    python3 -I tools/riga/green.py $SQ                        90 s
    python3 -I tools/riga/pave.py $SQ                         3 min, 2 GB
    python3 -I tools/riga/bake.py --streets --only=...        6 min (the squares with commas between them, and the = or a minus sign is taken for a word)
    python3 -I tools/riga/cover.py $SQ                        6 min
    JOBS=2 python3 -I tools/riga/underdecks.py photo          10 min; then the KTX2 of the tiles in RIGA_SRC/work/underdecks.txt (`node tools/bake/ortho-ktx2.mjs`)
    python3 -I tools/riga/underdecks.py check 20              20 s: everything that reaches a slab, stands on a road below one or lies there and belongs up on it

## Checked by

`node tools/riga/lab.mjs <dir> river models=vansu ground=0 view:-30,8,95,20,20,0,60` shows a model alone. The game's pictures are `tools/hel/shots.mjs` with `CITY=riga`.
