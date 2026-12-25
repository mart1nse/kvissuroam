# Riga: what covers the ground, what grows, and the trees' kinds

Six files of `tools/riga`. All of them read what was downloaded (`RIGA_SRC`), so run them with `python3 -I`.

| file | what it is | writes |
| --- | --- | --- |
| `land.py` | what each half metre of ground is; the other three ask it, it writes nothing | pictures to look at: `python3 -I tools/riga/land.py DIR 1_1 ...` |
| `hollow.py` | where a house's outline is wider than the house | `work/hollow.npz`; `write`: the fields that stop a car in `public/data/riga/sec/` |
| `treekinds.py` | the ten kinds of tree for the laser's trees, and which of the laser's trees are none | nothing itself: `bake.py` asks it for each square |
| `cover.py` | lawns, sand, gravel, earth, paving inside the blocks | `public/data/riga/cover/<square>.bin`, and the list `beside` in `bm/<square>.json` |
| `green.py` | hedges, shrubs, flower beds, fences, reeds, the land's kinds, the floor's picture | `public/data/riga/green/<square>.bin`, `green/list.json`, `driven.png`, `driven.json` |

## Where it comes from

- OpenStreetMap: parks, cemeteries, allotments, woods, meadows, beaches, pitches, playgrounds, flower beds, 3,000 km of fence and hedge, rails, tree
  rows, single trees with a kind.
- The air photo with its infrared, 0.5 m a pixel. It tells grass from paving and gravel from tarmac where the map says nothing, and pine from leaf.
- `street.pkl` (`street.py`): the streets, walks and paths with their widths and paving, so nothing is laid or planted on them.
- `houses.pkl`, `links.pkl` (the river and the canal), the city's own list of trees for the few that have a kind there.
- The race track at Bikernieki (`track.json`) and the landmarks' own ground are left alone.

## The ground (`cover.py`)

Inside a real wood (over 1.5 ha) no lawn is drawn: what lies there is the wood's floor, by `driven.png`. A yard is what the photo shows it is. Grass inside a block is drawn as a lawn with its own edge, so the photo's blue shade between the houses does not
matter there: the game gives a drawn lawn a fresh green of its own. Big yards are tarmac, yards of the Old Town and the centre stone, sand is the
river's beaches, the playgrounds' and the sports courts', gravel and earth what is bare in the photo and warm in colour (in the centre only when it is
very warm, a stone square is pale too). Paths in the parks take their exact shape from `street.pkl`. The same lists mend what a wheel feels.

## What grows (`green.py`)

The map's flower beds, hedges and shrubberies stand where the map has them, none on paving, a street, a track or in a house. What a fence is made of is
written for one in eight. The others are picked a garden at a time: boards, pickets and slats round wooden houses, netting and thin bars round newer
ones, low iron round the lawns of the centre. Where the laser scan shows green along a garden's fence (113 km of it) the fence is a hedge as high as the
scan has it, and the map's own hedges get their height from it too. No fence runs more than 0.6 m inside a
paved walk or across a path (3 km of them did). The land's kinds, 4 m a cell, say what the game grows by itself near the car: nothing in the mown parks of the centre (within 2.3 km), borders in gardens, ferns in
a wood, reeds along wild banks, high grass in a meadow, nothing high in a park.

`driven.png` is the whole city's floor in one small picture, 64 m a pixel: red how much of the grass's litter lies there, green how wild it is (a park's
and a yard's lawn is kept: no molehills, no bare earth), blue where a wood stands, and there the ground gets needles, leaves and moss. The blue is
Riga's alone (`RIGA` in `src/world/terrain.js`).

## The trees (`treekinds.py`)

Place, height and crown are the laser's and are not touched. A tree goes when its crown is not green in the photo (a lamp, a crane, a corner of a roof),
when it stands within 1.7 m of a rail, or when it is only a hedge's top: some 10 in 100 over the city, up to 20 in the centre. The kind comes in this order:
a word of the map or the city's list; the row or street it stands in (a street has one kind, limes on the boulevards); in a wood needles or leaves by the
photo (a pine is dark, bluish and weak in infrared), evened over the stand so a pine wood is a pine wood; else a kind picked by the place from what grows
there: limes, oaks, maples in a park, birches among the blocks of flats, everything in a garden. Look at a baked square before and after with
`python3 -I tools/riga/treekinds.py DIR 6_-6`.

## Run again

**Hollow outlines (`hollow.py`).** The register's outline of a house is often wider than the house: a yard over a garage, the forecourt of the Art Museum, a hall half
pulled down (5,057 places, 436,000 m2). `hollow.py` finds them from the squares themselves (`work/hollow.npz`); `land.py` asks it, so such a place is a yard or a lawn like any
other; and `hollow.py write` opens it in the field that stops a car, which would stop before nothing there. `write` also puts the feet of walls that are drawn down to
the ground and that nothing stood for (a garage's ramp hall under an open roof) into that field. A house a landmark's recipe hides keeps its outline.

After `street.py`: `bake.py` (asks `treekinds.py` itself), `hollow.py`, `hollow.py write`, then `cover.py`, then `green.py`. `cover.py` must follow every bake, because a bake writes `bm/`
anew and the game asks for the ground's files only where `beside` is there. `green.py` needs nothing of the bake.

    export RIGA_SRC=...
    python3 -I tools/riga/cover.py          (two processes, 7 to 10 minutes; one square: cover.py 1_1)
    python3 -I tools/riga/green.py          (one process, about a minute; one square: green.py 1_1)

`LIST=1 green.py 1_1 ...` writes the list and the floor's picture with that part alone in them: for a trial copy only.

## Areas of `tools/race/track-woods.py`

Not worth it for the parks. An area lays a wood's whole floor under the trees, and the lawns under the limes of Bastejkalns, Vermanes or Esplanade are mown;
an area is also a mask of its own, built in the garage, for 160 m round one point. The floor's picture above does all parks, cemeteries and woods for one read
the ground makes anyway. The ground reads it only once some area is there; the race track's own (`BIK_FLOOR`, src/world/riga) is the one, so nothing more
is needed. A page without the track's floor would want one line in `SPOTS`.
