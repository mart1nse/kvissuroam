#!/bin/sh
# Every street runs smoothly onto each bridge of a city and off it again, and under it: the bakes in their order, the very last of a city's making.
#     sh tools/bake/bridges.sh hel        (<folder of public/data>; some 5 minutes for a big city; numpy, scipy and shapely are all it wants)
# Then: node tools/bridge-ends-test.mjs city=hel, and where it still finds lips: python3 tools/bake/bridge_corners.py city=hel; node tools/overpass-test.mjs --drive city=hel. What each does stands in its own head (tools/hel/README.md, 13).
set -e
cd "$(dirname "$0")/../.."
for t in phantoms span_streets span_width lids bridge_dips bridge_gaps bridge_ends under_open lids bridge_ends under_open street_kinks bridge_ends street_kinks bridge_ends street_kinks track_beds; do
  echo "== $t $(date +%T)"
  python3 -W ignore tools/bake/$t.py city="$1"
done
