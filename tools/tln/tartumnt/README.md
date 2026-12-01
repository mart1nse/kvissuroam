# Tartu maantee: where its carriageways, medians, islands, footways and tram strip are

Makes `public/data/tln/tartumnt.json`, read by `src/world/tln/tartumnt.js` (1 Dec 2026). Run the scripts in this order
from an empty work directory (they keep their pictures and rasters there), with Python 3, numpy, scipy, Pillow and
opencv-python-headless; the air photo comes from the Land Board's WMS (kaart.maaamet.ee, 10 cm, 2025).

1. `line.py`: a rough line along the road (`line.json`, a point every 2 m) from Kaubamaja to the Peetri dealers;
   s = metres along it, o = metres to the right. Only a frame: the road drifts up to 20 m off it.
2. `strip.py`: the air photo straightened along the line, 0.2 m a pixel, 40 m either side (`strip/cNN.npy`, 250 m each).
3. `core.py`: where the base map's Tartu mnt strips lie in that frame (`core.json`).
4. `mask2.py 0 25`: from Ülemiste on: tarmac against grass (grass: G - B > 22, darker than 165) column by column; the
   runs of tarmac that meet the base map's strips are the carriageways, the grass between them (gaps under 25 m) the
   medians and islands, 2.5 m of verge by the kerb, and what else the base map painted (`strip/mNN.npy`, `mvNN.jpg`).
5. `city.py 1 8`, `cityedge.py`, `cityfeat.py`, `cityras.py`: in town (s 440 to 1960) the carriageway from colour
   (grey asphalt against the warm sand of the tram strip and the pale footways), its edges smoothed, the far edge in a
   house's shadow from the width where both are seen; the gaps in it are islands (a list of false ones, cars and
   painted chevrons, is dropped by hand in `cityras.py`); the tram strip and footways measured out from the kerbs.
   The Ülemiste junction under the flyovers (s 1960 to 2240) is cleared and left as the map had it.
6. `poly.py`: the classes as polygons in map coordinates, 30 m pieces, each piece's tarmac shade from the photo.

`zoom.py s0 s1 o0 o1 out.jpg [features.json] [scale]` draws a stretch of the strip with a metre grid to check by eye.

## The roadside out of town (round 2, 1 Dec 2026)

`side.py side.json ../../../src/world/tln/tartumntsidedata.js` writes the roadside data for `src/world/tln/tartumntside.js`
(the LED 110 signs, the median's guard rail and twin lamps, the noise walls at Mõigu). `side.json` was measured by
hand on the strips above and the Land Board's oblique photos (fotoladu.maaamet.ee); the dealer fronts facing the road
(`src/world/tln/peetrirow.js`) were painted from the obliques and Mapillary, their places from the LOD2 walls.
