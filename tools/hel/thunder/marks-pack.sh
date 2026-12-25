#!/bin/sh
# The wear's pictures for the graphics card (blender/marks.py makes the PNGs): colour and cover, relief with gloss and metal, and the colour at half its
# size for phones, halved with each point weighed by its cover (or the clear parts' black would creep into every edge).
#   sh tools/hel/thunder/marks-pack.sh <basisu> [python]
set -e
here=$(cd "$(dirname "$0")" && pwd); out="$here/../../../public/data/hel/bake"; bu=${1:-basisu}; py=${2:-python3}; tmp=$(mktemp -d)
"$py" - "$here/marks.png" "$tmp/s.png" <<'P'
import sys
import numpy as np
from PIL import Image
a = np.asarray(Image.open(sys.argv[1])).astype(np.float32); h, w = a.shape[:2]
b = a.reshape(h // 2, 2, w // 2, 2, 4); c = b[..., 3:4]
rgb = (b[..., :3] * c).sum((1, 3)) / np.maximum(c.sum((1, 3)), 1); clear = c.sum((1, 3)) < 1
rgb = np.where(clear, b[..., :3].mean((1, 3)), rgb)
Image.fromarray((np.dstack([rgb, c.mean((1, 3))]) + 0.5).astype(np.uint8), 'RGBA').save(sys.argv[2])
P
"$bu" -ktx2 -mipmap -y_flip -q 255 -comp_level 2 "$here/marks.png" -output_file "$out/thunder-marks.ktx2" > /dev/null
"$bu" -ktx2 -mipmap -y_flip -q 255 -comp_level 2 "$tmp/s.png" -output_file "$out/thunder-marks-s.ktx2" > /dev/null
"$bu" -ktx2 -mipmap -y_flip -linear -q 220 -comp_level 2 "$here/marks-n.png" -output_file "$out/thunder-marks-n.ktx2" > /dev/null
rm -r "$tmp"; ls -l "$out"/thunder-marks*.ktx2
