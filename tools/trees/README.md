# The trees and bushes of the new look (24 Dec 2026)

Martin, for Helsinki: "Research tree types and bushes, feel fre to reinvent them to make it phtoorealistic. Rays coming trhough small gaps between
the leaves and painting the shadows ion the ground." Drawn in Finland's cities behind `?fin=1` (`FIN_LOOK`, `NEW_TREES` in `src/city.js`; `&newtrees=0` the painted ones).

Kinds, by the city's own tree statistics (https://www.hel.fi/static/hkr/julkaisut/2007/puutilasto2007.pdf). A map says a kind in a tree's record with
**16 + its number** (`src/trees/kinds.js`):

| 0 | 1 | 2 | 3 | 4 | 5 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|
| lime | silver birch | oak | aspen | spruce | pine | Norway maple | rowan, whitebeam | wych elm |

A tree with an old number (0 to 6: broad or needle, from a laser scan) is given a kind by its place (`kindOf` in `src/trees/index.js`), and a crown thinner than
its kind grows is widened there.

1. `sprays.py` sets a species' leaves one by one on the last two metres of its branches, Blender lights them (`light.py`), four sprays a kind. `bark.py` its bark.
2. `crown.py` grows the stem and limbs towards the light, sets the sprays at the twigs' ends and works out how much of the sun reaches each corner from four sides and from
   above. The game picks among them by where the sun is: a lit side, a dark inside, bright gaps, and no shadow looked up.
3. `build.py` writes `public/data/trees/<kind>.bin` and `-s.bin` (phones and the lower levels: half the picture, two fifths of the triangles).

        /tmp/bv/bin/pip install bpy==5.3.1 numpy scipy pillow
        /tmp/bv/bin/python tools/trees/build.py lime oak      # some two minutes a kind; --draft to look; --mesh the crowns alone

In the game (`src/trees/`): `skin.js` and `light.js` the tree near the car; `views.js` its far form, 64 views taken as the page starts, two triangles; `shade.js` its shadow, eight pictures of it as the
sun sees it, with the round flecks a low sun throws through small gaps; `bushes.js` hedges, bushes and garden shrubs from the same leaves; `grain.js` leaves over a far view near by.
A new kind: its spray in `sprays.py`, its habit in `crown.py`, a line in `KINDS`. `tools/leaflab.html` on the dev server shows them alone.
