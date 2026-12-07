# Audru rallycross: where the course came from (Martin, 7 Dec 2026)

`tools/race/audru-rx.py` makes `src/race/audrurx.json` from `borders.json` and `corridor.json`. Those two files hold
the borders as they were agreed. Change them only when Martin moves a border on a picture.

The scripts here are one-off working scripts from the rounds on pictures. They read and write a scratch folder,
`/tmp/rx`, by fixed paths, so set that folder up before running them again.

1. `mosaic.py` builds an air photo mosaic from `public/data/prn/ortho`, and `crop.py` / `grid.py` cut the
   pictures. The game frame is x = E - 526300, z = 6473800 - N, and an ortho sector's x0 = -800 + 640·sx (4x4 tiles of
   160 m, 1024 px).
2. Round 1: `trace.py` and `assemble.py` make `round1.json`, my own guess. It has the middle line R, the left
   border L and the right border Rt, and kinds K (t = circuit lap, g = gravel, b = diagonal and hook, c = link).
   `draw.py` paints it on the pictures.
3. Martin painted his lines on the clean overview: x0 -60, z0 -160, 5.76 px per m. Yellow and cyan are the gravel's
   edges, and magenta is a tarmac correction. `lines.py` reads them into `martin_lines.json` (game metres).
4. `recentre.py` moves the gravel's middle onto the midpoint of his two lines, and takes the link merge's middle
   from his two magenta lines. `fix.py` then casts rays from the middle to his lines (`hits.json`), and `fix2.py`
   lays the borders on the hits (yellow left, cyan right, magenta either side). After that comes a width median of 5
   and gaussian smoothing, and the result is `borders.json`.

In `borders.json`, `gravel` holds the index range of the gravel part. `audru-rx.py` turns it into metres along the
course and adds the 10 m blends, the tyre rows and the start corridor.

## Tyre walls, banks, tractor tyre and the hairpin's gravel fade (Martin, 7 Dec 2026 evening)

- Where the walls stand comes from his 2024 kaldaerofotod (the screenshots in /mnt/project-files/), registered to the
  game frame (template search over angle and scale, then ECC affine, then a homography on the grey road masks). The
  black tyre rows seen there are the `WALLS` list in `audru-rx.py`: side, course index range, and the name, each with
  the screenshot that shows it. Two black strips by the start corridor were left out (not sure what they are).
- Each wall is lorry tyres three high (`LORRY_R` 0.5 m), with a grass bank behind it (`rallycross.js` `bank()`,
  a smooth bump drawn with the ground's own grass). The hairpin island's wall is held off the belt barrier
  (read from `src/world/prn/audru-dress.json`) and has no bank.
- `tractor` is the big tractor tyre at the island's tip (his pink ring), 3.5 m past the island wall's end.
- `rim.json` holds the light rim widths that I measured on the photo inside and along the hairpin (course points 0-110,
  his blue outlines). `audru-rx.py` smooths them into `rim` with road flags from `vectors.json`, so that no gravel fade
  goes over painted road. `rallycross.js` `rxVectors` paints the fade bands.
- Tests: `node tools/rx-tyre-wall-test.mjs` (crashes into the walls and the tractor tyre, and the garage mend),
  `node tools/rx-lap-test.mjs`. Pictures: `node tools/rx-wall-shots.mjs`.
