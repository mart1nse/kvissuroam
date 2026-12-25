# The open Porsche 356 at Kvissentali tee 10

Martin, 25 Dec 2026: "perhaps a new take on the 356 porsche model at kviss4ntali tee 10? to make it more relaistic. cabrio". It stood there
since 18 Nov as a handful of balls and tubes. It is a parked car now (`p356`), of the kind the legends of Helsinki are: built whole only for a
player within 26 m, a small far form past that, and it gives way when it is hit. Nobody can drive it.

What it is: a 356 B cabriolet of about 1962 with the hood down, dark navy enamel, cognac leather, a light hood under its cover, no maker's name or
crest anywhere, a plate that no real car has.

- `data.py` is the car: lines read off photographs of real ones (their cameras solved together, so the lines agree within some 1 to 2 cm).
  The photographs are not in the repository. A shape that is wrong is a line there.
- `shape.py` lays one smooth sheet through those lines (`surf.py`), `shell.py` cuts the arches, lamps, slots and shut lines into it, `parts.py`
  makes what is bolted on (bumpers, lamps, screen, wheels), `inside.py` the cockpit and the folded hood.
- `trim.py` bakes the cockpit's leather, cloth and carpet with the shade of the open sky into one picture of 512 px (Cycles) and paints the
  plate, lamp glass and dials into its foot; `backs.py` finds pieces that are looked at from behind and turns them.
- `pack.py` writes `public/data/cars/p356.bin` (one half and one wheel, 93 KB) which `src/cars/models/legends/p356.js` reads.
- `sh tools/cars/p356/make.sh <python with bpy>` does all of it, then `node tools/bake/parked-lods.mjs p356` (dev server) the far form.

To look at it: `tools/car-viewer/index.html?car=p356` on the dev server, or `view.py` in Blender alone.

Weight: 25,600 triangles near, 4,600 far, one picture; no graphics program that other parked cars have not made already.
Its place, heading and colour are `KVISSENTALI_CARS` in `src/world/kvissentalitee.js`. After a change to what else stands in that yard run the
dump and the forge again (`tools/tartu/forge-dump.mjs <dir> at=70,0`, `tools/tartu/blender/forge.py <dir> --only <key>`).
