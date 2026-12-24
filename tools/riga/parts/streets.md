# Riga: what stands in and along the streets, shops, fuel stations, stores, parked cars

All tools read what was downloaded (`RIGA_SRC`), so run them with `python3 -I`. No photograph and nothing downloaded is in the repository.

| file | what it is | writes |
| --- | --- | --- |
| `furniture.py` | lamps, signs, signals, crossings and lane paint, benches, bins, bollards, stops, pillars, terraces | the lists `lamps` and `marks` in `public/data/riga/bm/<square>.json`, `busstops.json`, `wires.json` |
| `blender/streetthings.py` | the shapes only Riga has, made in Blender | `public/data/riga/bake/street.bin`, `street-manifest.json` |
| `shops.py` | names on the house fronts, fuel stations, store halls | `signs.json`, `fuel.json`, `stores.json` |
| `cars.py` | cars parked at the kerb and in the car parks of the centre | `src/world/riga/streetcars.json` |

## Street things (`furniture.py`)

Where OpenStreetMap has a thing (signals, crossings, benches, bins, bollards, stops, pillars, lockers, café terraces, bicycle stands), it stands there.
Lamps follow the streets, by what the street photographs show for each part of the city:

- the Old Town: iron lanterns on the house walls and on posts, and lamps hung on a wire between two houses (Audeju, Kalku, Skunu ...);
- the boulevards and the park paths: low park lanterns with a round head;
- streets with trams or trolleybuses: the lamp sits on the pole that carries the wire. Those poles and wires are `rails.py`'s, so run that first;
- the rest: steel posts with an arm, wooden or concrete poles in the garden suburbs.

Paint is Latvian: all white. A middle line is broken, whole before a crossing, zebras are white bars, stop lines stand before signals. No street names on the
road. Signs are blue zebra signs, give way and main road signs, stops with their blue T, blue P signs at car parks. They are drawn from one shared picture
that the game paints once (`src/world/props.js`, new columns only on a Riga page).

A thing near the car (60 to 80 m, a phone 42) takes its Blender form as a copy (`src/world/streetforms.js`), past that it is a part of its square's one merged
piece. The wires of the hung lamps are thin lines that fade out with distance (`src/world/hel/rails.js`, `wires.json`). Nothing of it stands in a carriageway, in a house,
in a landmark or inside the race track's outline, but the lamps that hang over the middle of a street and a bollard that closes a small one (`post`).
A map's bollard that stands out in a wide street's roadway, or in a row along its lanes, is the red flexible post with two white bands that stands there in life
(kind 77, `FLEXPOST` in `src/world/props.js`, Riga's alone; a car bends it over).

## Shops (`shops.py`)

The names are OpenStreetMap's, the colours the brand's own as seen in street photographs. The brands Riga has and no other city are styles 89 to 117 in
`src/world/signs.js`: Virsi, Viada, KOOL, Straujupite, mego, top! (and SPAR, Forevers), LaTS, ELVI, aibe, DEPO, Kursi, DROGAS, Narvesen, Meness aptieka,
Latvijas Aptieka, BENU, Latvijas Balzams, Banknote, Caffeine, LIDO, Citadele, Luminor, Latvijas Pasts, Pica Lulu, Janis Roze, PEPCO, Bite, COSTA, Fix Price.
Any other shop has a dark board with white letters. `tools/realism/signs.py` puts each on the street side of its house. No sign hangs where a landmark stands.
A sign goes on a wall that comes down to the street: the city's 3D houses have upper storeys set back whose walls begin over a lower roof, and `buildings()` in
`tools/realism/world.py` leaves those out for Riga (377 signs hung in the air before their fronts without it).

## Fuel stations

Circle K, Neste, Virsi, Viada, KOOL and Straujupite are dressed by `src/world/fuel.js` (the last four are new there, drawn on a Riga page alone). Virsi is royal
blue with a white line, Viada white with a red line and a red pylon, KOOL black with green, Straujupite dark green with white letters. Other cities find a
canopy by its grey colour in the baked squares; in Riga an open roof is a house like the others, so `shops.py` hands `tools/realism/fuel.py` the list of roofs
(`FUEL_ROOFS`): their outline from `houses.pkl`, their height from the laser flight. Pumps for gas alone, a company's own and the boat harbour's are left out. The price pylon
stands on the verge of the nearest street with a name, 75 m off at most (`totems`): in OpenStreetMap a station is one point among its pumps.

## Stores

`tools/realism/stores.py` finds the Rimi, Maxima and Lidl halls: a house of their own of 500 m2 and more, under 12 m high, not in the Old Town, not a shopping
centre, not a shop under flats. `src/world/stores.js` gives each its band, its board, the glass front with a canopy, a trolley shed beside the door and
a pylon by the street (Lidl's square one with the yellow disc). The pylon's place is worked out by `shops.py`: the nearest verge before the front, off every
carriageway, house and lamp. The blue signs of the car parks are `furniture.py`'s.

## Parked cars (`cars.py`)

About 910 cars, 200 at most in one square: in the bays the city's map has drawn along the streets, along streets tagged with parking, and by rule at
the kerb of the centre's side streets (six places in ten taken, never by a crossing, a signal, a stop, a gate or a corner, never on a tram's street). The game
makes them as in every city (`src/world/parked.js`): a few kinds of car, a light form from afar, whole only beside you.

## Run again

After a new bake of the squares, in this order (`rails.py`, `roofs.py` and the street list come first):

    export RIGA_SRC=...
    python3 -I tools/riga/furniture.py        (2 to 6 minutes with JOBS=2, 1.5 GB; one square, half a minute: furniture.py 1_1; after rails.py, whose poles carry lamps)
    python3 -I tools/riga/cars.py             (half a minute)
    python3 -I tools/riga/shops.py            (3 minutes, 1.5 GB; needs the houses in the squares, and furniture.py before it; `shops.py marks` after a new landmark, some seconds)

`/tmp/bv/bin/python tools/riga/blender/streetthings.py` only after a change to a shape (6 seconds).

Drawn over a plan afterwards nothing may stand in a carriageway but the lamps over its middle and the bollards that close a small street. What stood on 24 Dec 2026
(third bake): 63,500 things (943 in the fullest square, by the station), 31,700 bars of paint, 480 shelters, 710 lamps on wires; 4,600 signs and
3,440 names on 3,110 houses; 113 stations (106 canopies, 68 shops); 67 stores; 909 cars.
