# The Old Town dressed (26 Dec 2026)

Martin, of twenty ideas for the city's ambience: "Do, 1 2 3 4 5 8 9 10 11 12 ...". This is 8 to 12: the Cat House, the Three Brothers and the Swedish Gate by hand; café terraces with
candles, blankets and lines of lights over the lanes; iron signs and small neon; ivy, window boxes and geraniums; gateways that stand open on lit courtyards. `&oldtown=0` leaves all but the
three landmarks and the terraces out. Nothing here stands on a street's own carriageway, nothing but the chairs, slates and barrels (which give way) is met by a car. No people, no real firm's name.

## The three landmarks (`tools/riga/blender/`)
`kakunams.py`, `trisbrali.py`, `zviedruvarti.py` on `oldhouse.py` (plaster, stone frames, plank doors, stepped gables), as every landmark of the README. Measured on the laser scan and street photographs.
- The Swedish Gate's arch is open: a car drives through from Aldaru iela to Torņa iela, 3.3 m wide, 3.9 m high. North of Torņa iela stand the barracks: 7 m to turn in.
- `CITY=riga node tools/hel/marks-test.mjs only=kakunams` (`trisbrali`, `zviedruvarti`): `tools/riga/drives/`. After a bake `python tools/riga/hidden.py`.

## Where things hang (`tools/riga/oldtown.py` -> `src/world/riga/oldtown.json`, 3 s)
`<Blender's python> -I tools/riga/oldtown.py`, with `osm/oldtown.json` in `RIGA_SRC` (cafés, bars, shops, lanes' names of the box round the Old Town, OpenStreetMap). It reads the recipe houses' walls out of
`town/houses`, so it runs again after `houses.py` or `tenements.py` for an Old Town square. Fixed dice: the same map gives the same town.
- `gates`: ground floors' window columns on lanes, one house at most each, never a shop's or a door's. `signs`: the pier nearest to a café's or shop's own door, 24 m from another of its kind, clear of the rain pipes
  and of the shops' boards (`signs.json`). `neon`: a third of the bars and cafés, between two windows or over one. `strings`: from house to house over a lane, 9 to 13 m over the ground, only near a place
  where people sit. `ivy`: blind walls and gables that a street sees, a house's end strip, an old church's piers; what it grows round is worked out as the houses' own programs draw it (`church_holes` for the tall
  church windows and doors: `RIGA_CHURCH` in `src/world/tartu/houses.js`).
- The chairs, slates and barrels are props of the map squares (`bm/*.json`, kinds 78 to 80 of `src/world/props.js`), written by the same run (it takes its own out first). None on a carriageway.
- A sign or a gate that is wrong: a rule there, never a line in the JSON.

## What hangs there
- `tools/riga/blender/oldtownparts.py` -> `bake/oldtown.bin` (30 units: 15 iron signs, 9 neons, 3 window boxes, the gateway's stones, its railing, its lamp; 1 MB, 214 KB over the wire). In the game copies near the
  car (`src/world/riga/oldtown.js` on `src/world/partkit.js`). A neon's tube is a corner's alpha of 100: the copy's own colour, alight (`neon: true`).
- `tools/riga/blender/courtyard.py` -> `bake/courtyard.webp`: nine pictures (two back walls, two sides, the passage's vault, the floor, a tree, a table, a bicycle), the lamps' light in the alpha. A gateway is a flat
  arch on the wall whose program looks into a passage and a yard put together of them (`lookIn` in `oldtown.js`): one drawing for all 51, no room, no light, nothing built.
- `src/world/riga/dress.js` (`ungated`) keeps the houses' own kit off a gateway and its printed boards away from the iron signs.
- Ivy is Hämeenlinna's and Helsinki's (`src/world/fin/creeper.js`), the walls of 48 m of town one piece, in a fresh green of its own (`tone`): no red creeper beside geraniums in bloom.
- `tools/riga/blender/streetthings.py`: the cane chairs and marble table, the slate, the barrel, the terrace's candle and blankets (`bake/street.bin`).
