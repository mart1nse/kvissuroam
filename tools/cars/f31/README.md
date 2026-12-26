# The BMW 320d Touring (F31)

Martin, 26 Dec 2026: "remake the local heroes. lifter and his equipment, his bmw 320d touring ... do it all in blender". It is the lifter's car on
Jänese tänav (`src/world/janese.js`, mineral grey) and one of the cars that stand parked in Tartu, Pärnu, Tallinn and Helsinki in cyan, white, black or
red (`f31` in `src/world/parked.js`). Until that day it was boxes drawn out along two outlines by the cars' shared kit. Nobody can drive it.

What it is: a 320d Touring of 2012, five spokes in pairs, roof rails, the third lamp in the lip over the rear window, the plate `320 JNS` it has always had.
Its sizes, its place and what a car meets of it are the ones it had.

- `data.py` and `lines.py` are the car: the lines read off photographs of real ones, several cameras solved together, so they agree within some 1 to 2 cm.
  The photographs are not in the repository. A shape that is wrong is a line there.
- `shape.py` lays one smooth sheet through them (`surf.py`); `shell.py` presses the shoulder's fold into it and cuts arches, shut lines, windows, lamps and
  grilles; `parts.py` makes what is bolted on: kidneys' frames, mirrors, handles, rails, lip, wipers, plates, pipe, wheels with their brakes.
- `trim.py` models the lamps, the kidneys' bars and the lower intakes and photographs each straight on in Cycles into its cell of one picture of 1024 x 512
  (`cells.py`), then prints plate, roundel and type into it.
- `pack.py` writes `public/data/cars/f31.bin` (half the car, one wheel, one brake: 60 KB); `src/cars/models/legends/f31.js` reads it with `baked.js`, which the
  open 356 has too.
- `sh tools/cars/f31/make.sh <python with bpy>` does all of it, then `node tools/bake/parked-lods.mjs f31` (dev server) the far form.

A piece whose triangles look the wrong way shows in Blender and not in the game (the wheel wells were holes at first): look at it in
`tools/car-viewer/index.html?car=f31` on the dev server, not only with `view.py`.

Weight: 18,100 triangles near, 3,200 far, one picture for all of it; the lamps glow by that same picture, so every material is of a kind the cars have already.
