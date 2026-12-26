# Vantaa's kart track, Helsinki's second track, behind `?fin=1`

Martin, 24 Dec 2026: "Vantaa kart track. It is situated right beside the airport. It's a bit longer than rapla, but perhaps more
twistier. It has elevation changes and nice scenery and also quite a lot of trackside elements. I have added a an onboard view from a
kart, recorded in 2026 so all the detaisl should be nice and recent. Build again everything in blender. Also add drift to Vantaa kart
with same approach as in rapla. Rapca steering angles and quickness for the whole kart track too."

`?city=helsinki&fin=1`, its star on the big map (or H while there); `&vantaa=0` is the city without it. Its lap is track `rx` of
Helsinki's room, as the rallycross is Pärnu's. No people, no real firm's name: the boards say what the game says.

## For practice, for now
Martin, 26 Dec 2026: "you can keep the POI of vantaa circuit and you can keep the timing and even show result for like 5 sec, but it is
not saved, hence show a note of Practice under the timing. currently remove vantaa track from the list of tracks in the garage and lap
times board etc. we will get to it in some lagter phase". One switch, `VANTAA_PRACTICE` in `src/race/vantaapractice.js`. While it is true
no garage has a card of it (from there DRIVE goes back there), the driving screen has no button of it, LAP TIMES has no VANTAA KART or
DRIFT tab and no city is told of its records; the lap's panel says PRACTICE under the clock, a finished lap's time and drift score stand
for 5 s and are gone, and Helsinki's room answers a lap sent by an older page and keeps none. When it ends: make it false, take the
laps and drift scores of 24 to 26 Dec 2026 out of Helsinki's room (`rx`; hidden, not deleted), and run the two board tests below.

His recording and stills are for looking at only: no frame of them is in the repository or in anything built from it.

## The lap
1,286 m, anticlockwise, 5.3 to 9.1 m wide (half of it over 7.4), from 38.0 m over the sea (287 m from the line) to 40.7 m (at 945).
The steepest are 5.2 % up at 926 m and 4.7 % down at 967. Its bends are tilted 1 to 3.6 %, at most 5.6: `ground.py` prints each. Two
of them fall outwards. All of it measured (below), nothing levelled when the game runs.

## The frame
Helsinki's own (`tools/hel/README.md`): x = E - 386000, z = 6682000 - N, y = height (N2000). The track lies in the map square 1_-12;
its site reaches a few metres into 0_-12, 0_-13 and 1_-13. x -450 to 550, z -8800 to -8000 is this track's: the city's own tools set
no kerb, fence, lamp, plant or recipe house there.

## The tools, in order
Their sources (`fetch.py`, some 60 MB into a scratch folder, `VK`) are the City of Vantaa's air photo of 2026, the Helsinki region's
of June 2023 and the National Land Survey's height model and photo of 2020, all CC BY 4.0.

1. `course.py` -> `src/race/vantaa.json`: both white edge lines followed on three years' photos.
2. `things.py` -> `src/world/hel/vantaathings.json`, `vantaaground.json`: what stands where, from `things.json` and `ground.json`
   (drawn by eye over the photo; the tyre walls are laid on the dark line the photo has there). A thing in the wrong place is a line in
   those two files.
3. `tidy.py`, `ground.py`, `paint.py`, in this order and again after EVERY new bake of the squares above: the city's blocks off the
   site, the real heights and tilt with what each metre is to a wheel, the ground picture at sixteen tiles (`BASISU=` for the KTX2).
   All three are safe to run twice, but `paint.py` cuts its south rows out of the picture it finds: put the city's own back first.
   Then `python3 tools/race/track-woods.py vantaa` (the woods' floor) and `node tools/track-heights.mjs helsinki` (the garage's card).
4. `kerb.py`, `granite.py`: two pictures, painted once from ambientCG's concrete and rock (CC0).
5. `blender/things.py [small] [houses]`, `blender/rocks.py` with a Python that has `bpy` 5.3 -> `public/data/hel/bake/vantaa*.bin`. The
   rocks stand on the ground of step 3.

## In the game
| file | what |
|---|---|
| `src/world/hel/vantaa.js` | the place: tarmac's exact edges, paint, copies of the Blender units, the rock wall, the tall grass |
| `vantaatrack.js` | the course as numbers: nearest point, borders |
| `vantaakerbs.js` | 18 kerbs, smooth or ribbed, 5.5 and 7.8 cm: what is drawn is what lifts a wheel (`world.addBump`) |
| `vantaatyres.js` | 2,475 stacks of tyres in 180 walls, which give some 0.3 m to a car at 54 km/h and stand up again after the garage |
| `vantaalines.js`, `vantaasides.js` | white lines, grid, cracks, the honeycomb pavers; boards, fences, the red and white barrier |
| `src/race/vantaarules.js` | the lap: all four wheels past a line cost 2 s, over 1.2 m 5 s, two checkpoints, a cut or 50 m the wrong way ends it |
| `src/race/vantaalap.js`, `driftscore.js` | the drift score, KART's own code with this course; its board is Helsinki's |
| `src/race/vantaalock.js` | Rapla's steering lock (60, 70, 85 degrees by the car) and its 70 degrees a second against a wide slide, on the whole track, easing out past it |

The ground picture has grass under the last two metres of any tarmac and one grey under the course (`paint.py`): the ground's program lays
its tufts over a tarmac's edge in the picture's colours, and lets a fifth of the picture through the tarmac.

A thing of many copies is seen only near (`userData.within`), everything is built in the queue behind the loading bar, and a lap
builds and sends nothing: its map squares and its sharp ground are kept while lapping (`RX_FAR` in `src/main.js`, as Tapa's).

## Checks (a dev server on 5198)
- `node tools/vantaa-test.mjs` (15 minutes with software drawing; `part=course|ways|laps`): the edges, kerbs, walls and lock; every way in and
  out; robot laps, penalties, the drift score, and that nothing of them is kept while it is a practice track.
- `node tools/tapa-cuts-test.mjs track=vantaa`, `node tools/drift-score-test.mjs`: the rules and the score by themselves (no page).
- `node tools/rapla-sm-board-test.mjs city=helsinki` (a minute), and on the built game `node tools/drift-board-test.mjs city=helsinki`
  (4 minutes): a lap and a drift score onto Helsinki's boards, once it is a timed track again; `node tools/start-way-test.mjs city=vantaa`: a bus
  before the line.
- `node tools/freeze-profile.cjs route=vantaa step=0.4 "q=fin=1&city=helsinki"` (and `touch`): 24 Dec 2026, a computer nothing over 16 ms,
  a phone one stretch of 21.
- `node tools/drawn-lap.cjs route=vantaa "q=fin=1&city=helsinki" n=230 step=6` (and `touch`): 24 Dec 2026, 0 programs and 0 pictures inside a
  drawing on either.
- `node tools/phone-lap-memory.cjs track=vantaa laps=1`: 276 MB at DRIVE, 333 at most.
- `node tools/vantaa-shots.mjs <dir> [names or metres]`: pictures, `t300` straight down at 300 m.
