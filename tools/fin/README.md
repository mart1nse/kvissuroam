# Finland: the Ahvenisto circuit and Hämeenlinna (behind `?fin=1`)

The fifth city, the first outside Estonia. Its data is the National Land Survey of Finland's (Maanmittauslaitos) open
data, CC BY 4.0: the orthophoto of 2026, the open laser scans of 2020 and 2026 (0.5 points a square metre), the
Topographic Database of 2025. Frame EPSG:3067 (ETRS-TM35FIN), heights N2000. The game's frame for it:
x = E - 360365, z = 6765950 - N, y = H - 100 (`tools/bake/config.py`, CITY `hameenlinna`). Credit in every shipped
`meta.json` (`attribution`), with the years; the data is modified (gridded, tiled, toned, the track fitted).

The source pack (rasters, point clouds, geopackages, reference photographs) is never in the repository or in `public/`:
unzip it outside and point `FIN_SRC` at it. Nothing is taken from Google Street View, from videos or from gallery
photographs. No paid scan, no municipal map service.

In order, each a few seconds to four minutes:

    export FIN_SRC=/path/to/the/unzipped/pack
    python3 tools/fin/ahvenisto-edges.py /tmp/edges.json          # the lap's line and both edges, photo and scan
    python3 tools/fin/ahvenisto-ground.py /tmp/edges.json /tmp/track.json   # heights, tilt, the crossing, the bends' table
    python3 tools/fin/ahvenisto-refit.py /tmp/track.json /tmp/orto         # both edges again from six years of photos (below)
    python3 tools/fin/ahvenisto-lines.py /tmp/track.json /tmp/edges2.json  # both edges from Martin's yellow lines (below)
    python3 tools/fin/ahvenisto-ground.py /tmp/edges2.json /tmp/track.json # the ground again for the new line
    python3 tools/fin/ahvenisto-lap.py /tmp/track.json            # src/race/ahvenisto.json, src/world/hml/ahvenisto-shape.json
    python3 tools/fin/ahvenisto-dress.py /tmp/track.json          # src/world/hml/ahvenisto-rails.json
    python3 tools/fin/bake.py /tmp/track.json public/data/hml     # the map squares
    node tools/bake/ortho-ktx2.mjs public/data/hml/ortho          # the photos packed; sets ortho.ktx2 (bake.py clears it)
    node tools/race/pace-geometric.mjs ahvenisto                  # worker/pace-ahvenisto.json; LAP_MIN = 1.3 x its lap
    node tools/ahvenisto-test.mjs                                 # dev server: the key, the ground, the crossing, two laps

The measured track (`track.json`, kept in the project's shared folder as `finland/ahvenisto-track.json`) is the one
source for all of them. `common.py` `crossing_widths` is where the widths the game uses are settled: the scan's edge
where crowns hide the photo's, and the roads' own widths carried across the bridge.

Rules that came out of the first stage:
- The lap is never scaled to a published length. The trace measures 2,817 m (the lap's middle line 2,825 m); the
  operator says 2,840 m. Public timing stays behind the key until that is settled on site data.
- The photo reads an edge short under overhanging crowns and long at the bridge (its shadow, its parapets); the scan's
  intensity reads 0.8 m narrow over the whole lap. Neither alone is the edge.
- The scans class the bridge's deck as ground: its returns are taken out before the ground is gridded.
- The cutting under the bridge is hard-edged only under the deck and 2.2 m wider than the abutments drawn in it; the
  abutments stop cars as piers (they have a top), never as solids, which would stop a car up on the deck too.
- The rails of the wooded lap stand by a rule (`ahvenisto-dress.py`), not by survey: each run says `rule` or `photo`.

## The edges from six years of air photos (20 Dec 2026)
`ahvenisto-refit.py` wants the circuit cut from every flight of orthophoto sheet M4131A as `rgb<year>.tif` in one scratch
folder (2010, 2015, 2018, 2020, 2023, 2026; National Land Survey of Finland, CC BY 4.0; 2026 is the pack's own rgb26):
`https://mirrors.nic.funet.fi/index/geodata/mml/orto/normal_color_3067/<flight>/<year>/M41/02m/1/M4131A.jp2` with
flight `mara_v_25000_50` for 2010, 2018 and 2023, `mavi_v_25000_50` for 2015, `smk_v_15000_50` for 2020 and 2026 (the
index of all sheets is `ortho_all.shp` there), each about 100 MB, cut with rasterio to E 359780..360680,
N 6765480..6766180. Scratch only: nothing of them ships. `ahvenisto-overlay.py` then draws the first reading in red and
the refit in cyan over the 2026 photo. The loop round the paddock (560 to 760 m) was repaved after 2023: there only
2026 speaks.

## The edges from Martin's lines (21 Dec 2026)
Martin drew both edges in yellow on the 2026 photo and said "You can use the yellow lines everywhere I think", and of the
loop round the small grass island in the paddock: "it goes straight through, the darker other loop is for drift". So the
lap now crosses the apron, and both edges are his lines (`ahvenisto-lines.json`, read off his picture, which is not kept
here). The stations' numbers changed: the wooded lap is `wood` in track.json and in ahvenisto-shape.json, and the pit
wall and the stand's rail are placed by their ends' coordinates (`ahvenisto-dress.py`). Lap 2,801.5 m on the middle
line, geometric pace 46.5 s, LAP_MIN 60.5 s.

## The ground round the pack (21 Dec 2026)
The game's squares round the circuit are now 3 x 3 (x and z from -800 to 1120, 1.92 km a side). `wide.py` makes a wider
copy of the pack in a scratch folder: the 2026 photo and infrared cut from sheet M4131A, the 2008 open scan (0.5 p, tiles
M4131A3 and A4, the only open scan there) as `lidar08.npz`, and the pack's Topographic Database with the sheet's features
that do not touch the pack's box added (FIDs from 90 000 000). Sources and paths are in its head. Then
`FIN_SRC=<that folder> python3 tools/fin/bake.py ...` and `ortho-ktx2.mjs` as before. Inside the pack nothing changes
(its 2020 and 2026 scans, its FIDs); outside it the 2008 scan gives the ground and the canopy, and a tree stands only
where the 2026 infrared still shows plants. The drivable outline ends 8 m inside the photo's box.

## The town centre, plain (21 Dec 2026)
The squares are 7 x 4 now (x from -800 to 3680, z from -800 to 1760): the circuit, the Ahvenisto side and Hämeenlinna's
centre to past the railway station. `wide.py` takes sheet M4131C's 2023 photo and infrared beside sheet A's 2026 ones (no
2026 flight over C; C brought to A's tone by each band's mean and spread 300 m either side of the seam at E 362 000), the
2008 scan's tiles C1 and C2 for the canopy and the houses' heights, and the Land Survey's 2 m elevation model (sheets A and
C) as the ground outside the pack: the 2008 scan's few ground points under a town drew bumps. It adds the database's
`VERSUH` to its rows: `bake.py` paints no road in a tunnel (-11: E12 under the centre) and makes a road on a bridge (1)
a deck from ground to ground with railings (38, the longest Paasikiventie's 171 m over Vanajavesi). Bake with
`FIN_SRC=<wide.py's folder>`, then `ortho-ktx2.mjs`. The houses are the game's plain blocks; the façades come next.
Martin's whole outline (some 47 km2) is wider still.
