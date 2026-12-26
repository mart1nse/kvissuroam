# Riga: the flower market, the wooden houses, what blooms

Three of the twenty ideas for Riga Martin picked on 25 Dec 2026 ("Do, 1 2 3 ... 13 ... 15 16"): the flower market on Tērbatas, open day and night; the carved timber houses with
gardens in Pārdaugava; lilac and chestnut in bloom, with petals over the road. No people anywhere, nothing solid on a street, `?riga=1` alone.

| file | what it is | writes |
| --- | --- | --- |
| `blender/ziedi.py` | the flower market: two rows of glass shops under wings of green sheet, their stands, the park's gate, the limes before them (`S.plant`) | `bake/ziedi.bin`, its lines of `remaster.json` and `plan.json` |
| `blender/flowerkit.py` | thirteen kinds of cut flower, bouquets, wreaths, pots, beds: for any recipe | |
| `blender/kalnciema.py` | the corner of Kalnciema iela and Melnsila iela: the low red house, the passage on columns, the yellow villa, its slatted fence and garden, the cobbled yard | `bake/kalnciema.bin`, the same two lists |
| `blender/timber.py` | fourteen carved parts for every wooden house: window cases, lace, a gable's sawn boards and spire, corner boards, doors, verandas with coloured panes, galleries | `bake/timber.bin` |
| `src/world/riga/timber.js` | which of them a house wears (`wears`, by its own seed) and the copies near the car (`?timber=0` without) | |
| `repaint.py` | colours of houses changed without building them anew: the lines of `looks.txt`, the wooden houses whose photograph was taken in shade | `town/houses/looks.bin` |
| `repave.py` | pavements laid of another stone than the city's list says | `pave/*` |
| `unfence.py` | the map's fences a hand-made place has built anew, taken out | `green/*` |
| `bloom.py`, `chestnuts.json` | which trees are horse chestnuts (tree kind 36) and lilacs (37): 2,069 and 7,354 | `sec/*.kvs` |
| `tools/trees/crown.py`, `sprays.py` | the two trees themselves (`tools/trees/README.md`) | `public/data/trees/` |
| `src/world/riga/petals.js` | the petals under them (`?petals=0` without) | |

## Run again

After a bake of the squares: `bloom.py` (40 s). After `pave.py`: `repave.py`. After `green.py`: `unfence.py`. After `houses.py` nothing: it goes by the same lines as `repaint.py`.
After a change to `timber.py`: `node tools/tartu/partsfar.mjs public/data/riga/bake/timber` as well. A second run of any of them changes nothing.

## Where it comes from

Street photographs (Mapillary contributors, CC BY-SA), looked at and measured, none kept; the trees somebody has written down from OpenStreetMap contributors (ODbL) and the city's list of old trees.
Made up: the shops' names (what they sell, in Latvian), every bouquet, the villa's street side behind its trees, the yard's market tables, and which third of the centre's unnamed maples are chestnuts.

## The petals

- One list of patches round the car, filled again in the queue every 8 m; the carpet is drawn in the pixel from a grid fixed to the map, so nothing of it swims and two patches agree where they meet.
  Its pavement has to be laid first (`pave.laid`): the drifts lie at a kerb's foot, and a height asked before that knows no kerb.
- The clock and three cars' places move everything: the page writes 16 figures a frame. On wet streets (`AFTER RAIN`) they stick.
- A petal in the air is drawn larger than it is. In a picture built up over several frames (`src/temporal.js`) a thing of two pixels that moves is hardly there.
- What falls is seen against the dark crowns, not against a pale house: that is why more fall than would from a real tree.
- A phone has the same carpet over a shorter way, and a third of the loose ones.

## Drives

`CITY=riga node tools/hel/marks-test.mjs only=ziedi` and `only=kalnciema` (`drives/`): past the shops, through the park's gate, into the fences, the gate, the red house and a table.
