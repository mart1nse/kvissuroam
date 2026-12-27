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
  It also hangs a shirt's back straight from side to side, brings what is worn under it behind it and lets that go with the cloth (else a leg that runs comes through in dark splinters),
  and paints the scalp as the hair. After any change look at the figures from behind, running and bent: `tools/herolab.html?who=mint&at=0,0.25,0.5&view=...`.
- `blender/people.py` is the list: one recipe a person. `python people.py drape <name>`, `make <name>`, `look <name>`, then `pack.py <name>`. A ninth since 27 Dec 2026: `builder`, who
  finishes the terrace behind Elva 35b (`src/world/elvabuilder.js`), nobody's likeness.
- `blender/gear.py`: rack, bar, plates, plate tree, mat, basket, discs, bag, garden chair, tables, drinks (`public/data/heroes/gear.bin`).

After a change to a file in `public/data/heroes` raise `MADE` in `src/world/figure.js`, or a browser keeps the old one for a year.

In the game: `src/world/figure.js` reads a person (a skinned mesh, one Lambert material a person, all of one program), `heroes.js` puts them and their gear in through
the queue, `herofine.js` and `lifterfine.js` turn the plain figures' poses into the bones'. Within 22 m the whole figure, to 70 m the thinner one, then the thinnest; its shadow is never the whole one.
`tools/herolab.html?who=lifter` on the dev server shows one alone, moving.

Checks: `node tools/boys-clear-test.mjs <port>` (no car ever touches them), `freeze-profile` routes `janese`, `sireli`, `aksi`, `karkna`, plain and `touch`.

## The houses round the runners in Äksi

Twelve houses of Angerja tänav with their sheds, decks and gardens (`blender/aksi/`), whole houses of the kit `tools/rongu/blender/homes.py`, each at its own place on
the map. Measured off the Land Board's slanted air photographs of 2024 (`tools/prn/oblique.py`), tied to the laser scan's roofs; no street photograph shows their
backs. What an air photograph cannot show (a door's panes, what grows under a wall) is made up, and nothing of who lives there is written down.

- `kit.py`: `Lot(G, O, E, base)` is a house's own frame, s along its front from O to E, r out of it, heights over `base`. `kolla.py` (the yellow house, the white one,
  the garages, the new white one), `pruun.py` (the brown roofs with the barn), `laane.py`, `pohi.py`, and `aed.py`: greenhouses, trampolines, the children's house.
  `ground.json` is the ground under them.
- `python kolla.py --samples 48` writes `public/data/tartu/bake/lm-aksikoll.bin`, a few seconds each; `PLACES` in `src/world/tartu/landmarks.js` sets them down. A
  corner more than 16 m from its unit's `at` is pushed in to that (the bake says `!!`): make two units of it, as the white house and its yard are.
- What grows there and what a car meets beside the map's own walls are lists in `src/world/aksigardens.js`, in the houses' frames. The runners' round on the front lawn
  stays free of both. `src/world/angerja.js` keeps the plain look for `?blender=0`.
- Checks: `CITY=tartu node tools/hel/marks-test.mjs only=aksi` (`tools/tartu/drives/aksi.json`), then the ones above.
