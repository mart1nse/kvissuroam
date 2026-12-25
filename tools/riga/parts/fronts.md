# Riga: the houses' fronts and their colours

86,000 houses, each a recipe drawn by the one program the other cities have (`src/world/tartu/houses.js`), with Blender parts as copies near the car. No
house is a model of its own but the landmarks (`src/world/riga/remaster.json`), which hide the map's house under them.

| file | what it is | writes |
| --- | --- | --- |
| `looks.py` | the kind and the colours of a house by rule: its use, year, storeys, what its walls are of | `etak.json` for `houses.py` |
| `looks.txt` | what street photographs show, house by house, read by eye; it says better than any rule | read by `houses.py` |
| `seen.json` | the colour of 7,201 houses' walls as street photographs have it (`tools/tartu/seen.py`); found by the house's place, so a new bake of the ground keeps them | read by `houses.py` |
| `tenements.py` | what stands out of a tenement's front: oriels, gables, corner turrets, the order of its front | called by `houses.py` |
| `tools/tartu/houses.py` | the recipes, a file a map square | `public/data/riga/town/houses/`, `town/looks.bin` |
| `blender/tenement.py` | 22 small parts: masks, shells, keystones, garlands, pilasters, brackets, iron balconies, great doorways, shop arches, finials | `public/data/riga/bake/tenement*` |
| `src/world/riga/dress.js` | which of the parts a front wears, storey by storey | |
| `src/world/riga/tenements.js` | lays the parts on the fronts near the car (`partkit.js`) | |

## Where it comes from

- Outline, year, storeys, use and the walls' stuff: the land register (`houses0.py`). Heights and roofs: the city's own 3D model and the laser flight (`roofs.py`).
- Street photographs: Mapillary contributors, CC BY-SA. They are looked at and measured, none is kept.
- What the parts are: Riga's own fronts of 1870 to 1914 as those photographs show them, drawn anew in simple forms.

## How a tenement is made

A third of the centre is Art Nouveau (1899 to 1914), most of the rest eclectic (1870 to 1899). A house's year picks its order: `a` a grooved ground floor and
hoods over the windows, `b` plain with belts, `j` Art Nouveau with upright bands, panels under the windows and rounded frames, `n` national romanticism on
rough granite, `k` brick faces between plaster bands, `p` the thirties, smooth. Its storeys, its width and its own number pick the oriels (one to three,
over two to six storeys), the gables over the cornice, the turret at a street corner and the balconies, so no two neighbours are alike and a second run
gives the same town. Oriels, gables and turrets are walls of the house's own, so they stand there at any distance. The Blender parts are seen from 46 to 260 m.

The old merchants' houses of the Old Town (before 1850) have loading hatches up the middle of some fronts. Wooden houses are boards in ochre, olive,
grey-blue and brown. Panel blocks have pale walls with their joints, and balcony sheets in one colour a house, as at Imanta and Purvciems.

A roof on posts (`open`, 40 m2 and more) is pale steel with its posts and its underside, never a plastered wall's colour: a station's own canopy goes round it (`src/world/fuel.js`).
An old church that no landmark takes has no storeys: tall windows with round or pointed heads between piers, a tower's stages, one door (`church` in `looks.py`,
`RIGA_CHURCH` in `houses.js`). Where OpenStreetMap has a shop, a cafe or a bank the front it is in has shop windows (`looks.py` writes them into `osm.json`).

A house's walls are drawn as straight lines a few centimetres in from the map's own; `stitched` in `houses.py` draws them on to where they meet, or the sky
shows as a bright line down a corner.

## A house looks wrong

Write a line into `looks.txt` under its map square, then run `houses.py` for that square. The form is

    [2_1]
    793 219 classic 6 e8cfa0 s=8c7a68 t=efe6d4 f=j,o2,g1,t1

The point in game metres (any point on or near the house), the kind, its storeys (`-`: as measured), the wall's colour. `t=` the frames, `s=` the second colour
(ground floor and panels), `r=` the roof, `d=` the door, `g=` the foot. `f=` a letter for the order, `o2` two oriels, `g1` one gable, `t1` a corner turret, `h1` loading
hatches; `o0` says none. An old tower: `w=0` walls of no windows, `p=4.8` its foot of stone so many metres high (the Powder Tower). It never needs a change in the game.

## Run again

After `bake.py` and `roofs.py`, for all squares or some by name (a square whose houses are of another bake than its file is drawn by the plain builder, so
nothing breaks meanwhile, but it looks like it):

    export RIGA_SRC=...
    python3 -I tools/riga/looks.py                                                     (half a minute at most; after houses0.py)
    CITY=riga TT=$RIGA_SRC/tt JOBS=2 python3 tools/tartu/houses.py [2_1 1_1 ...]       (the whole city 7 minutes with 2 processes of 0.6 GB, one square 11 s)

Only after more photographs, or a change of the houses' outlines (25 minutes for 346,000 photographs; it has read the centre, the Old Town, the wooden quarters,
Mezaparks and parts of the panel districts):

    CITY=riga N=2 PER=3 python3 -I tools/tartu/seen.py <photographs.jsonl> <work folder>     (the list by tools/realism/list_images.py; then houses.py)

After a change of a part in Blender (half a minute):

    <blender python> tools/riga/blender/tenement.py
    node tools/tartu/partsfar.mjs public/data/riga/bake/tenement

## To look at it

`tools/riga/houselab.html` draws the houses and their parts alone in seconds, `node tools/riga/house-shots.mjs <dir> name:@x,z` takes pictures of it.
`TRIAL=<folder>` shows a trial map written with `RIGA_OUT=<folder>`. `?houseparts=0` on a Riga page is the town without its parts.
