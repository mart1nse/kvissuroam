#!/bin/sh
# The 320d Touring from its lines to the game's two files: sh tools/cars/f31/make.sh <python with bpy, numpy, scipy, pillow> [work folder]
# (some 3 minutes, two of them the lamps' picture; from the repository's root). Then the far form anew: node tools/bake/parked-lods.mjs f31 (dev server)
set -e
B=$1; R=$PWD; H=$R/tools/cars/f31; W=${2:-/tmp/f31}
mkdir -p "$W"; cd "$W"
$B "$H/shape.py"
$B "$H/shell.py" & P=$!
$B "$H/parts.py"; wait $P
$B "$H/trim.py" 2>&1 | grep -i "error\|saved" || true
$B "$H/pack.py" trim.pkl f31.bin
cp f31.bin f31.webp "$R/public/data/cars/"
cd "$R"
MADE=$(cat public/data/cars/f31.bin public/data/cars/f31.webp | sha1sum | cut -c1-8)
sed -i "s/const MADE = '[0-9a-f]*'/const MADE = '$MADE'/" src/cars/models/legends/f31.js
echo "$MADE"
