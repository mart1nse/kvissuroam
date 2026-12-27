#!/bin/sh
# Everything of the track that hangs on the map's squares, in its order, after the city has baked 12_-3, 12_-2, 13_-3, 13_-2 or 13_-1 anew
# (a minute and a half):   PY=<venv python> sh tools/riga/bikernieki/again.sh <folder with heights.npz, trees.npz (laser.py, trees.py) and rgb.tif (the air photo)>
set -e
D=$(cd "$1" && pwd); PY=${PY:-python3}
cd "$(dirname "$0")"
$PY plan.py
$PY ground.py "$D/heights.npz" "$D/trees.npz"
(cd ../../.. && $PY tools/race/track-woods.py bikernieki)
$PY paint.py "$D/heights.npz" "$D/rgb.tif"
$PY line.py
$PY dryline.py
