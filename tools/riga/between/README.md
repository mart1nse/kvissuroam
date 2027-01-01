# Between Biķernieki's circuit and the speedway

Martin, 1 Jan 2027, with a slanted photograph of the place and a recording of his own drive: "open up the barriers so you can drive between the events more freely. also the area between the track and
the speedway ... detail everything in between with high quality in blender. also add the tarmac part as with much reality as possible". The photograph and the recording were looked at only; neither is in
the repository. No people, no real firm's name.

`between.py` holds the place's outlines in the game's metres and its own frame: `a` along the apron from its north end, `c` across it towards the oval. All tools run with the usual Blender venv
(numpy, scipy, shapely, pillow, bpy).

1. `ground.py`: what a wheel is on (tarmac, gravel, grass) in the map squares 13_-2 and 13_-1, the saplings on the paving and three plain blocks gone. No height changes: they are the laser's to 10 cm.
2. `paint.py`: the air photo's two tiles there, a calm ground for the tarmac's own program; then their KTX2 (`rm` the two `.ktx2`, `BASISU=... node tools/bake/ortho-ktx2.mjs public/data/riga/ortho`).
3. `blender/apron.py [draft]`: the slabs' joints, mends, cracks, tyre marks and faded paint as one picture (`bake/between-apron.webp`; four times as fine for good computers, `between-apron-fine.bin`) and where weeds
   come up through it (`tufts.json`). `blender/things.py`: the fence, its creeper, the hut, containers, kerbs, stones, weeds (`bake/between.bin`; look at them in `tools/bakelab.html?riga=1&city=riga&name=between`).
4. `plan.py`: what stands where (`src/world/riga/between-plan.json`), set down by `src/world/riga/between.js`, which also says what falls and how heavy it is.

**1 and 2 run last** of all that writes those two squares or tiles: after the circuit's, the speedway's and the rallycross's own `ground.py` and `paint.py`. All are safe to run again.

The two openings are other tools' own: the riders' gate (`OPEN`, `FLARE` in `tools/riga/speedway/plan.py`) and the service road's mouth on the start straight, 20 m at the lap's metres 3579 to 3599
(`tools/riga/bikernieki/survey/sec6.json`). Neither track's limits, gates or line changed.
