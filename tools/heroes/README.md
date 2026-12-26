# The local heroes

Martin, 26 Dec 2026: "remake the local heroes. lifter and his equipment, his bmw 320d touring. runners in äksi and the houses aeround them. the disc golf
family with their drinks and discs. do it all in blender". Eight people and what they have round them: the lifter on Jänese tänav, the jogger and two boys on
Angerja tänav in Äksi (the boys stand in Kärkna too), the family at Sireli 7a. (The car is `tools/cars/f31`.)

What they do, where they stand, when they do it and how a car keeps off them is what it was: `src/world/squatter.js`, `aksi.js`, `karkna.js`, `discgolf.js`, by the
clock all players share. Only what is drawn is new, and only where `TOOME_PREVIEW` is on (`src/city.js`); `?heroes=0` shows the plain figures, and so does a
page whose file did not come.

- `blender/human.py`: a person's shape, out of MakeHuman's own base mesh and targets (CC0), as the PyPI package `anny` 0.6.2 ships them
  (`pip download anny==0.6.2 --no-deps`, unpacked; `HUMAN` says where). Only head, neck, hands and what the clothes leave bare is ever taken from it.
- `blender/garment.py`, `wear.py`: clothes cut out of the body stocking, let out and dropped by Blender's cloth. `hair.py`: hair grown lock by lock, then one skin round it.
  `person.py`, `extras.py`: skin, face, eyes, shoes, cap, sunglasses.
- `blender/bake.py`: each fine piece thinned, laid flat, its colour, folds and open sky looked up into one picture a person. `pack.py`: what the game reads,
  `public/data/heroes/<name>.bin` and `.webp`, with two thinner lists of triangles over the same points and a bone half way in each joint.
- `blender/people.py` is the list: one recipe a person. `python people.py drape <name>`, `make <name>`, `look <name>`, then `pack.py <name>`.
- `blender/gear.py`: rack, bar, plates, plate tree, mat, basket, discs, bag, garden chair, tables, drinks (`public/data/heroes/gear.bin`).

After a change to a file in `public/data/heroes` raise `MADE` in `src/world/figure.js`, or a browser keeps the old one for a year.

In the game: `src/world/figure.js` reads a person (a skinned mesh, one Lambert material a person, all of one program), `heroes.js` puts them and their gear in through
the queue, `herofine.js` and `lifterfine.js` turn the plain figures' poses into the bones'. Within 22 m the whole figure, to 70 m the thinner one, then the thinnest; its shadow is never the whole one.
`tools/herolab.html?who=lifter` on the dev server shows one alone, moving.

Checks: `node tools/boys-clear-test.mjs <port>` (no car ever touches them), `freeze-profile` routes `janese`, `sireli`, `aksi`, `karkna`, plain and `touch`.
