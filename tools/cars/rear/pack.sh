#!/bin/sh
# The pictures of cars.py for the card: sh tools/cars/rear/pack.sh <dir> [car ...]    (Basis Universal's basisu on the path, or BASISU=<it>; see tools/bake/ortho-ktx2.mjs)
d=$1; shift
for c in ${@:-audi200 cgt f40 focus impreza lfa m3 murcielago passat rocket w201}; do for k in rear glow; do
  o=public/models/$c.rear.ktx2; [ $k = glow ] && o=public/models/$c.rearglow.ktx2
  [ -f "$d/$c.$k.png" ] && "${BASISU:-basisu}" -ktx2 -mipmap -q 255 -comp_level 2 "$d/$c.$k.png" -output_file "$o" > /dev/null && ls -l "$o"
done; done
