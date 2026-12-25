#!/bin/sh
# The open 356 from its measurements to the game's two files: sh tools/cars/p356/make.sh <python with bpy, numpy, scipy, pillow> [work folder]
# (about a minute; from the repository's root). Then the far form anew: node tools/bake/parked-lods.mjs p356 (dev server)
set -e
B=$1; R=$PWD; H=$R/tools/cars/p356; W=${2:-/tmp/p356}
mkdir -p "$W"; cd "$W"
$B "$H/shape.py"
$B "$H/shell.py"
$B "$H/parts.py" & P=$!
$B "$H/inside.py"; wait $P
$B "$H/trim.py" 2>&1 | grep -i "turned\|seen\|picture\|error"
$B "$H/pack.py" trim.pkl p356.bin
cp p356.bin p356.webp "$R/public/data/cars/"
cd "$R"
MADE=$(cat public/data/cars/p356.bin public/data/cars/p356.webp | sha1sum | cut -c1-8)
sed -i "s/const MADE = '[0-9a-f]*'/const MADE = '$MADE'/" src/cars/models/legends/p356.js
echo "$MADE"
