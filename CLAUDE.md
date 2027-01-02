# LINNARING: rules for every change

## Build it light from the start (Martin, 16 Dec 2026)
"is it possible to make sure that everything that is built in the future in this project does it already in as optimized
way as possible?" Every new thing (a place, a street, a car, a track, an effect, a city) is built the way the passes of
20 Nov to 15 Dec ended up, from its first commit, not fixed after a player feels it. Go down this list before the first
line and again before the PR. The sections under it say why and how; this is what to do.
- `node tools/light-lint.mjs` (a few seconds, nothing installed) before every PR; it also runs by itself on every pull
  request (`.github/workflows/light-lint.yml`) and in the perf check. It fails on new code that: builds a place in one
  frame, sends a picture behind the warmer's back (`renderer.initTexture`), compiles in a frame (`renderer.compile`), sizes a
  canvas with a fixed number of 1024 or more, sizes the picture from `innerWidth`, grows a frame or physics function
  past 58 KB of bytecode, leaves a ground photo or a big picture without its KTX2, grows a model's pictures, or adds a
  track to the perf check without its budget lines. Old code passes as it stood on 16 Dec (`tools/light-lint-baseline.json`);
  `--update` only with the reason in the commit, as for a budget.
- No world falls back to the simple look to be lighter (Martin, 30 Dec 2026: "no world should revert pack to the simple look when potimizing things"). Whatever a page leaves out for a weak computer, an old phone, GRAPHICS LOW or
  after a crash, it keeps its world's own sky, moon or sun, northern lights, haze and light, by a cheap form of them; what goes is how finely things are drawn. Weigh the cheap form beside what it replaces: as light or
  lighter. `src/sky/plainsky.js` does it for the sky out of the city's own style ("The look on slower machines"); `node tools/plain-start-test.mjs` holds it.
- `node --import ./tools/draw-nothing.mjs tools/cities-open-test.mjs` (dev server, some two minutes) before every PR that touches code more than one city runs, also when the change is "for Riga alone": it opens all
  seven cities' pages. On 30 Dec 2026 a change to Riga's sky stopped every Estonian city from starting, for all players, for the better part of an hour (their first sky style had no `great` list of its own).
- Built while somebody drives: a generator in the work queue (`jobs.add(function* () {...}, 'name')`), the `built` flag
  set before `jobs.add`, `if (jobs.late()) yield;` in long loops, `yield 'frame'` before a long step, `yield 'wait'` while
  waiting on something async, hot loops in plain functions the generator calls. Added inside a place's `update`, the queue
  or `warm.scope(...)`, so the warmer makes its programs and sends its pictures ahead. Whole car models in the car worker.
  And a build that waits on anything (a picture, a font, a bake) and then reads the ground says which ground: `jobs.add(fn, name, there)`, `there()` true while its
  map squares are in (Martin, 26 Dec 2026, of Ahvenisto: "drift marks layer floating in space"). The car may be put across the map meanwhile; without it the rest is laid on the coarse
  far ground, up to metres off, for the whole visit. A lap longer than the map loaded round the car takes its far heights from a file of its own (`y` of `tallGrass`; Biķernieki's
  grass stood a metre in the air, 29 Dec). `node tools/ground-wait-test.mjs` (dev server): a new track gets a line in its `PAGES`.
  And never `yield 'wait'` on map squares without `there` (28 Dec 2026, Martin: "clicked continue and it started loading again. just for a quick trip to the garage"): with the car elsewhere they never come, and
  the loading bars wait for the queue, 15 s each time. CONTINUE on the spot one left opens at once whatever is queued (`sameRoad` in `src/main.js`); `node --import ./tools/draw-nothing.mjs tools/garage-map-test.mjs only=trip`.
- Seen only near: `userData.within` (m), or a distance like the parked cars' `VIEW`; seen from far: a simple far form or
  a limit that follows the graphics level. Nothing off a lap builds or loads while lapping (`busy`, `keep`). A far-away
  hand-made area builds when the car comes near, never at start.
- A group of hundreds of pieces with `userData.within` is a `nearby(group)` (`src/still.js`; `?nearby=0`), not a `still` one: while the
  frame is drawn it holds only the pieces the camera may be near (looked for again every 6 m), so nothing asks after the rest. Ahvenisto's
  2,079 plants, rails and litter pieces were asked twice a frame, in the town 2 km away too: a computer's work a frame 8.1 to 6.6 ms, a
  phone's in the town 6.5 to 4.0 (22 Dec 2026, Martin: "a thorough performance, hitch, smoothness, memory etc optimization in each city").
  `nearby(group, true)` leaves out its pieces without a `within` too, where the haze's own rule could not draw them from here whichever way the
  camera looks: the same picture to the pixel. For single pieces that lie still, no copies. A city's water and far ground go so since 25 Dec
  2026 (`?nearby=1` without): 700 to 1,000 pieces, a third to half of all that three.js went over in a frame, 40 to 100 asked after now; the
  scene drawn in 9 % less of the page's time in Tallinn, 7 in Helsinki, 4 in Tartu, 13 on a phone in Tallinn (`node tools/fewer-pieces-test.mjs`).
  The same night, for every city: a shape seen only now and then is made when it is about to be drawn (`userData.fill`, its bounds there from the
  start: the far ground's tiles, 10 MB of a phone's page in Hämeenlinna); an outline asked "inside?" every frame or step goes through
  `ringIndex(ring)` (`src/world/ringindex.js`, a lake's shore 17 to 0.4 microseconds); the map's area outlines are lists of numbers, not a
  list a point (`src/world/rings.js`: a phone's scripts 68 to 47 MB there; `ringBox`, `ringPath`, `ringPoints` read both kinds).
- What is behind is drawn last (`src/world/backdrop.js`; `?backdrop=0`): the solid things first, then the sharp ground, the far ground at the
  picture's far end, the sky: their programs are the heaviest of a frame and were worked out under every house and tree. Some 5 % of a frame on the
  software card in Hämeenlinna (0 to 14 by the view; a tenth in Pärnu's old town), the same picture to the pixel. So a solid thing that
  writes no depth would be painted over by them: a flat mark on the ground is see-through (`transparent: true`), as they all are.
- The sharp ground is drawn in as few triangles as the eye can tell apart (`src/world/groundlod.js`; `?groundlod=0`; the same night, every
  city): a tile's list of triangles is written again as the camera goes, squares of 16 m in blocks of 1 to 8 cells, the largest that stays
  within about a pixel; near the car all of it, the points untouched. A half to nine tenths of what the ground drew went (Hämeenlinna's
  centre 354 to 114 thousand, Rapla 156 to 47). A list goes to the card whole, so a tile's is good for 45 m of way (`AHEAD`; 10 until 26 Dec 2026: on the
  Thunder lap, where a map square is one tile, one frame in five wrote 0.6 to 2 MB of them, on Toomemägi's two in five some 0.3; one in twelve and one in ten
  now, a sixth of the bytes, `lod.info()`). A place that cuts a hole in a tile's own list calls `world.plainTile(tile)` first and marks
  the shape `userData.ownIndex` (the velodrome's tunnels): that tile stays whole. What lies ON the ground needs nothing: the ground is
  pushed back by what a pixel's error can bring it forward (`pushBack`).
- A city's code is on that city's pages alone (`src/cities/<city>.js`, `src/start.js`; the same night): one file of 7 MB held every city's hand-made
  places, 2.5 MB to download, read and hold; a page has 1.2 (Hämeenlinna) to 1.7 MB (Tartu) now. A new place gets its `export` line in its city's
  file and its name in that city's list at the top of `src/main.js`, never an `import` in main.js or in a file every city reads; what two cities have
  goes in both files and comes by `parts[CITY]`. A shared module that wants a city's list or function reads it from `parts` (`src/cities/parts.js`)
  when it is called, not when it loads (`allSpots` in `src/world/parked.js`: a new place's parked cars are a line in `src/cities/<city>-cars.js`).
  On another city's page such a name is undefined: ask the city's flag first.
- A computer has a lap's surroundings before its first metre (`lapAhead` in `src/main.js`; `?lapahead=0`; Martin, 23 Dec 2026: "For circuits and
  tracks it would make sense to load some ahead? If the player turns somewhere else, off the track, drop some parts?"): standing at the start of
  Toomemägi, Audru or Ahvenisto, its map squares and sharp ground come under DRIVE's bar or GETTING READY, are kept while lapping and two minutes
  after, and let go once the car is 300 m from the lap. Toomemägi kept nothing before: every lap built 581 pieces again and sent 24 megapixels; 89
  and 0 now. Not a phone (its memory), not a long loop (Pirita's ground is 290 MB more).
- Work over the trees round the car goes over plain lists sorted by cells of 8 m and the nearest first, stopping at what is kept (`gather` in
  `src/world/sunrays.js`): the sun rays were a fifth of an old computer's busy time on the Ahvenisto lap (23 Dec 2026), each tree within 130 m
  worked through in a Map of small lists for the nearest 240 beams; the same beams now in under half the time. A new search of that kind goes the same way.
- A big merged piece that is seen in parts (a lap's lines, kerbs) is cut in squares of ground that share its lists (`cutSquares`,
  `src/world/cutsquares.js`): one upload, only the squares in view drawn.
- The player's own car casts its shadow from light stand-ins (`src/cars/carshadow.js`; `?carshadow=0`): it was nine tenths of a phone's
  shadow pass. A piece that only the shadow pass is to draw says `userData.shadowOnly = true` (`src/still.js`).
- A city's vectors.json goes to a player's page packed (`vectors.kvv`: points as steps in tenths of a metre, `src/world/vecpack.js`;
  `?vecpack=0`): 2.5 to 1.0 MB over the wire in Hämeenlinna, 3.1 to 1.7 in Tallinn, 1.5 to 0.8 in Tartu, and no list a point made on the
  way. The build and the dev server make it from the JSON (`tools/vite-vectors.mjs`): nothing to do after a bake, and it is not in the repository.
- The ground's program reads a picture only where its weight is over nothing (the edges' noises, the cracks, the blades, the wood's and the
  driven masks: up to 9 of a phone's 39 reads a pixel). A new line there asks for its weight first, and its branch's edge is where that
  weight comes to nothing (inside a branch no mipmap level is sure at the edge).
  And one read says whether the rest are wanted (25 Dec 2026, Martin, of what the new clouds and rays cost a phone: "anything that could be done to optimize hits?"): the
  road's picture some 2.4 m across (`rB`) comes first, and where that is road alone or no road at all the four reads that smooth an edge are the one at the head (`eFlat`), and the whole
  of `EDGES` is left out; the photo's own noises are not read well inside a tarmac road (`gIn`), where the stones cover them. A tenth
  of the ground's weight, the same picture to the eye in every city. (Half way down an edge the wide read and the one at the head agree too: that is no flat ground.) To compare two texts of the ground's program: draw each of a frame's ground pieces with both and count the pixels, never two stills (leaves and clouds move).
- Pictures: painted canvases sized by `paintScale()` (and less again where `tightPhone` asks), shared atlases, never one
  canvas a wall, never painted again once shown. An atlas of painted pages built in the queue packs for the card,
  a phone's too (`packPage`, `src/world/packfront.js`). A photo or a big picture file ships as KTX2 beside its JPG/PNG
  (`tools/bake/ortho-ktx2.mjs`). A model's pictures: one 2048 body picture and small ones (the car skill), the body's packed
  beside the GLB (`node tools/bake/car-ktx2.mjs public/models/<car>.glb`; light-lint fails a GLB without it or changed since).
- Geometry: one merged piece or one piece of copies for many things (`Parts`, `p.box(...)`, InstancedMesh), never a mesh
  each; `still(new THREE.Group())` for what never moves; a fine shape only near the car with its shadow from a simple one
  (`shadowTwin`, `thinned`); `haze.inAside(it, false)` for what the car's mirror needs not see. Shared materials and
  geometry, disposed when removed; a material all cars share is marked `userData.shared` and never disposed with one car.
- Thin lines on the ground (a painted line, a pitch's or a bay's lines, a tyre mark: anything under 0.3 m wide) fade out
  with distance (Martin, 20 Dec 2026, of lines that blinked on his phone: "this should be a general thing for all tracks
  and places"; `src/world/thinfade.js`, `?thinfade=0`, `?thinfade=20,50` other metres): a phone draws with no edge
  smoothing and fewer pixels than its screen, so such a line is under a pixel a few metres off and blinks as the car
  moves. A phone fades them over 20 to 50 m, a computer 70 to 150. `flatPaint`'s strips under `THIN_W` and the multiply
  marks' tyre marks and crack seals do it by themselves; a line of a place's own goes in a mesh of its own with
  `thinFade(material)` (one program for all of them, made ready behind the first bar), or reads `THIN` in its own program.
- Shaders: no new program inside a drawing. A line put into three.js's shared chunks for one kind of device or one look
  goes in only where it can run (a phone has no fog shadows and no surfaces' low clouds: `SURF_LOW`, `isTouch` round
  their chunks in `src/main.js`; the ground's dapple a computer's): behind a uniform it is still compiled into every
  program and holds the card's registers (the night of 17 Dec 2026: a phone's plain program 27 KB of source after its
  defines, 21 without them). Things made see-through and two-sided at run time call `oneGo(material)`
  (`src/still.js`; the velodrome car change of 3 Dec). A setting that gives many surfaces a new program waits for the garage
  or GETTING READY on phones (`gate`). A new look is lines in three.js's own chunks behind the shared hooks (glass.js,
  carwet.js, reflect.js), not a material of its own; a screen effect is lines in the finish's one pass. Check with
  `node tools/drawn-lap.cjs` (0 programs, 0 pictures inside a drawing).
- Code that runs every frame or every physics step: a function of its own (not more lines in `frame` or `substep`), no
  new arrays, closures, spreads or `.entries()` a frame, no small object literals whose first property names another may
  begin with (`{ nx, nz, ... }`); read fields of a big object of its own or a typed list. HTML that changes while driving
  keeps its rows and rewrites only what changed, and never reads a size (`scrollHeight`, `getBoundingClientRect`) right
  after writing (the 60-player list of 24 Nov).
  A figure written every frame (the lap clock, the speed, the gear) goes through `setText` (`src/settext.js`): the text
  node's own data, only when it differs, never `textContent`, which throws the node away and makes one each time. And a
  rule asked every frame or step that goes over a list of corners reads them by index (`poly[a][0]`), not by
  `const [x, z] = poly[a]` (the night of 19 Dec 2026, a phone's driven lap of Rapla: the track limits' `inside` made
  18.6 KB of garbage a frame that way, none since; its relaxed regions are asked only inside their own boxes). A search
  over all a lap's points for each of many things (`inOpen` in `src/world/rpl/kart.js`, 5.9 ms a frame on a slow
  computer while the start built) keeps the points in a grid of cells made once.
- Each graphics level weighed (the night of 19 Dec 2026: a frame at Rapla on the software card 827 ms on HIGH, 659 on
  MEDIUM, 266 on LOW; the scratch tool behind `driven-lap.cjs weigh`, standing, with `kvissuroam.gfx` set). On LOW the
  tracks' tall grass was a tenth of the frame, as thick as on HIGH: it follows the level now (`GRASS_FX` in
  `src/world/rpl/grassfx.js`, set in `applyFx`: 0.8 and 0.55 of the tufts on a computer's lower rungs, each a little
  wider; 26 to 15 ms on LOW, the picture the same to the eye). Something new drawn as many small pieces or copies says
  in `applyFx` what a lower rung keeps of it. And the ground's program reads the gravel picture only where gravel, earth
  or an edge's spilt sand shows (two reads fewer a pixel elsewhere, the picture the same to the bit).
- A landmark's list of triangles goes with its corners (`cardOnlyIndex`), and a picture that comes with its own smaller copies as numbers through `cardOnlyLevels` (27 Dec 2026: 11 and 9 MB of a phone's page
  in Helsinki's centre held for nothing; all in `src/world/cardonly.js`).
- Every live buffer on a phone's page, by who made it (the same night; an iPhone-like page after 1.2 km through
  Tartu's centre: the scripts' own objects 94 MB, typed lists 250 to 320 MB, of which the scene's shapes only 60). The
  typed lists' makers were counted by wrapping their constructors, the workers' messages, `getImageData` and `slice`
  with the call's stack and a `FinalizationRegistry` (scratch; `Runtime.queryObjects` gives no buffers). What it found
  held twice for nothing: the roadside props' merged pieces (24 MB: a knocked prop moves corners only, so a phone lets
  the normals, colours and picture places go once sent, `cardOnlyAttrs` in `src/world/cardonly.js`) and the trees'
  pictures (12.6 MB of `DataTexture`s, `cardOnlyData`). 26 MB less. A model or picture made as numbers on the page that
  is never written or read again goes through `cardOnly`, `cardOnlyAttrs` or `cardOnlyData`. The hand-built areas' kit
  (`finishSteps` in `src/world/streetkit.js`) and the town hall square's merged pieces go whole through `cardOnly` too
  (16 MB more). Still held: other places' own `Parts` pieces (a place that never reads its piece back can say
  `cardOnly(m.geometry)` where it makes it), and about half of the typed lists, which none of those wraps saw.
  The scripts' own objects were counted by the sampling heap profiler started before the page loads (what is still
  alive, by the function that made it): every Tallinn page held 40 MB for `lay` in `src/world/tln/pirita.js`, a grid of
  every road of the city (and each walked every 3 m at the start) that is only ever asked on or beside the Pirita-Kose
  lap. It keeps the roads within 400 m of the lap's box now: the page's scripts 185 to 139 MB, the lap built the same
  to the triangle (`pirita-audit`: 711 pieces, the rails, tape and kerbs alike). A grid or list made at the start for
  one place takes only what lies near that place.
- A place's wall check that runs every frame of a lap (`collide` in `src/race/valli.js`, `src/race/veski.js`) reads the
  car's corners and the walls by index and keeps each wall's road side once worked out: a list of eight pairs made
  anew, each wall taken apart and `track.nearest`'s answer object made 32 KB of garbage a frame on a Toomemägi lap.
- Phones: a phone keeps less of whatever it keeps near (`tightPhone`), builds no car models in its first seconds after
  DRIVE (`hold` in `src/world/parked.js`), and is checked with the phone tools of its city (memory, first minutes). A computer's extra is
  fine where the phone's is held.
- What an iPhone holds (Martin, 24 Dec 2026, an iPhone 13's page gone "during the air phase (or landing) of the erm jump. with the bumps": "see
  what you can fin in terms of optimizations in memory"). Every browser on an iPhone is Safari's engine, and that one was asked here (WebKitGTK,
  same page, a real 2.3 km jump): 732 MB in the middle of the flight, 456 since. For every city:
  - A worker that is asked something now and then ends with its job there (the car worker: `REST` in `src/cars/models/index.js`; `?carrest=ms`, 0
    never). That engine clears a worker's garbage only when its heap has about doubled or stood idle for 15 s: 240 of those 732 MB. It starts
    again out of the browser's own store: built files are kept there for a year (`public/_headers`), an answer that one is gone never (`worker/index.js`).
    iPhones and iPads alone (`IOS` in `src/iphone.js`): Chrome's engine clears its own, and a worker anew for every car made a phone's first minute
    less even there (21 % of the time for 10), so elsewhere it goes after 20 s of nothing. What helps one engine is weighed in the other.
  - What a phone can do without in the air asks `flying(car)` (`src/flying.js`): no parked car's model is built on a flight nor in the 4 s after it,
    and on a `tightPhone` the ground behind goes 150 m past the loaded circle, not 500 (`keepR` in `src/main.js`; `?flykeep=500`).
  - A sound's long tail is made when it is first heard (`farTail` in `src/audio-space.js`: 10 MB for a view most never use).
  - A material's own function (`onBeforeCompile`) keeps every list of the function it was written in for the rest of the visit: the big ones are
    set to null at the end (`px` in `src/world/rpl/tallgrass.js`). A picture that is only read comes by `fetch` and `createImageBitmap(blob)`:
    that engine keeps an Image element's unpacked picture.
  - A picture file of which several pieces are wanted is unpacked once and the pieces are cut out of that (26 Dec 2026, the same phone again, after a jump of 1,100 m; `leafPicture` in
    `src/world/leafpic.js`, for any picture of leaves with its own smaller copies under it). `createImageBitmap(file, x, y, w, h)` unpacks the whole file for each piece, and that engine
    keeps every one of those as long as the piece is there: the towns' plants were 60 MB of such a page from its first drive away from a lap, for the 1.7 it draws. light-lint fails
    another. A phone has a file without the largest copy (`-s.webp`): after a new bake of `greens`, `plants` or `creeper` run `python3 tools/bake/leaf-small.py`.
  - A packed file is opened by `await unzipped(buf)` (`src/unzip.js`; 2 Jan 2027, Martin: "iphone 13 chroem refresh when going to old town in riga"): one after another, each piece let go at once. That engine frees a list of
    numbers only when it next clears up, some hundreds of MB later, and the short way (`new Response(stream).arrayBuffer()`) has each file there four times over: 130 of the 325 MB that a jump into the Old Town put on the page.
    A list nobody wants any more and nothing else looks into goes at once by `drop(buf)`. A Blender place's file stays packed until its build is near (`openBake` in `src/world/tln/bake.js`), so a new place needs nothing for it. light-lint
    fails another `DecompressionStream`.
  - A picture a phone draws smaller is a file of that size (`-s.webp`; the same day): `createImageBitmap(blob, { resizeWidth })` unpacks the whole of it there first, 29 MB for Riga's trams and trains in the middle of that
    jump. After a new paint of a city's trams or trains `python3 tools/bake/leaf-small.py` too (light-lint says so).
  - What a worker draws on a canvas of the page waits for the page's word before its next picture (the line of the loading screen, `index.html`; the same day, #2973): that engine hands each one over as a whole copy, which stays until
    the page has a moment for it. 1,483 MB at most in a start for two days, in every city, 1,088 since.
  - No sheet as big as the screen lies over the 3D view: it is 10 MB there, two or three times over while it changes. Each thing on `#hud` and
    `#touch` has a small one of its own (`src/style.css`, iPhones and iPads alone), and those two have none.
  - What the screen has said and is sent only later is kept in the browser until the server has answered it, and what a page did not live to send the next one sends (the same
    day; `keepJump`, `sendKeptJump` in `src/net/multiplayer.js`): a jump goes to its board some 20 s after its metres are shown, and that player's page was gone before.
  - What draws there is a process of its own that holds the 3D's pictures, lists and programs and the page's own layers together, and iOS ends it at some 300 MB, whatever the page itself holds ("card" in `dth`;
    [measured on an iPhone 13](https://andersonmancini.dev/blog/endurance-racing-iphone-gpu-memory); 28 Dec 2026). So a program's two texts go once it is made (`src/shadertexts.js`): three.js leaves them hanging on it for
    good, 10 MB of text on the page and 15 MB of Chrome's graphics process for the 159 programs of a drive in Tartu. The dev server and `?shadercheck=1` keep them.
  - A place made of hundreds of small pieces puts their lists on shared ones on phones (30 Dec 2026, Martin: "iphone 13 restarts in riga"; `createShelf(group, on)` in `src/world/shelf.js`; `?shelf=0`): `on.add(piece)` in the place of
    `group.add`, `yield* on.flush()` between a build's parts. Each list is an object of its own to an iPhone's card, with room round it: Biķernieki had 6,760 of them where Tartu's centre has 1,800, and has 2,900 since, the picture the same.
    The Thunder circuit (4,800 to 3,300 on its lap, 23 MB less room), Ahvenisto (2,900 to 2,300) and every track's fine litter go so too since that day ("Check similar memory things in other places with new effects like finland"). What moves,
    dents or is written again keeps to `on.real`, the plain group (thrown cones, tyres, a swan, a dented cloth).
    Only for what stands as long as the page does and is never written again. A phone packs such a place's own opaque pictures too, on the page: `yield* packedPhoto(map)` in `src/world/packfront.js`.
  - `node tools/phone-flight-memory.cjs` (dev server, a minute and a half; a part of the perf check) flies that jump and counts the workers too.
  - Another page of the game takes this one's place there, in a process of its own: `goPage(url)`, `loadAgain()` (`src/iphone.js`), never `location.href = ...` nor `location.reload()` (30 Dec 2026, Martin: "iphone 13,
    speedway, with chrome crashed unfortunately"; the place alone since 28 Dec). In that engine what a page held stays in the tab's process as garbage while the next city is unpacked on top, and iOS ends such a page at some
    2,000 MB: Riga's speedway, Tallinn, loaded again, Helsinki, the speedway in one tab held 1,066, 1,542, 1,513, 1,654 and 1,580 MB at most, now 1,002 to 1,282. What starts a new process is an answer whose
    `Cross-Origin-Opener-Policy` differs from the last page's, so the game stands at two addresses, `/` and `/play` (the same file; `public/_headers`, `tools/vite-second.mjs`; `turned.html` and `/turned2` likewise), and each change
    of page goes to the other one, a page loaded again too (the first script of `index.html`). The next page's first scripts run before the old one's `pagehide`: a mark that says "a page of the game is open here" is taken away
    by `onLeave(f)` as well. One left by hand (loaded again, an address typed in) takes nothing away in time, and counted as a death for three days, at the cost of a graphics level (2 Jan 2027): each page holds a lock of its
    name, and `lastPage()` in `src/start.js` asks for the last one's before the game is loaded, so nothing loaded before it may read such a mark.
    `node --import ./tools/draw-nothing.mjs tools/second-page-test.mjs only=city|again|died|old|turned|other` (dev server, a minute a part). `dth` says `n2` and on for a page after others, `c` behind it for one
    in a process of its own.
  - A level picked by hand gives way to AUTO there after a page that surely died on it (`gaveWay` in `src/quality.js`): the guard's cap holds AUTO alone, and one iPhone 13 died on HIGH five times in a morning.
  - The built scripts are plain ASCII (`tools/vite-ascii.mjs`, a step of the build; the same day): with one letter past that in a script (a č, a dash, a ▶) that engine holds its whole text a second time beside the file.
    Some 7 MB of such a page in Tartu. Nothing to do for it in new code but no `String.raw`.
  - One paint for many pieces, never a paint a piece (the same day): three.js keeps a copy of its own of all a paint's values for each it has drawn, 80 to 148 of them, 10 to 17 KB, whether they share a program or not. Tallinn's 675
    pieces of water had one each, for good; now a piece wears its kind's and gets one of its own only while its square's banks are read (`shoreAt` in `src/world/scenery.js`). And streets near a place are asked of `roadBoxes`
    (`src/world/roadnear.js`), never of a grid of one's own of all the city's streets, nor is anything cut or worked out for a whole city at the start that a map square can work out as it is built (`passed` in
    `src/world/tln/centremarks.js`). A Tallinn page's own objects in that engine 155 to 124 MB with these three.
- The start on an older iPhone (the same day; Martin: "review the start as well, the chrome crashe issues on iPhone 13"). Of the 41 pages of that size that
  died in Chrome in a week 27 went in their first minute, most on the lowest level, which has nothing left to give up. In that engine, with 8 others
  near, the browser held 1,930 MB 10 s after DRIVE, 1,290 since. For every city:
  - A phone's parked cars come as files (`public/data/parked/<kind>.bin`, 30 to 60 KB each packed; `src/world/parkedfar.js`; `?parkedfiles=0`) and stand there at
    once: each kind was built whole in the car worker, some 100 MB for a second, to be thinned to 3,200 triangles. After a change to a parked car's model
    `node tools/bake/parked-lods.mjs` (dev server; light-lint says so). A whole one is built only for a car within 26 m, on an older iPhone from 20 s after
    the road opens and under 40 km/h.
  - `smallPhone` in `src/main.js` (an older iPhone or a phone of under 6 GB, no tablet; `?smallphone=1`, `0`): the trees' pictures and the far ground's photo
    are half as fine there. A painted canvas of a sign, a board or a hologram is sized by `paintScale()` like a wall; a `shadowBlur` is in the canvas's own pixels.
  - Other players' cars are drawn whole there from 12 s after the road opens, two kinds within 60 m in the first minute, then as on every phone (`wholeCars`).
  - A page that finds its last one dead within 75 s, or its graphics taken from it that early, starts lighter by a step, two at most, until it has been driven
    for 5 minutes (`src/early.js`; `?early=1`, `2`; `node tools/early-test.mjs`). What an iPhone's page was at a second before it died is on /stats (`dth`, in the
    card "Pages that died on screen"): read that before guessing. There only this tab's own mark, or graphics taken away, is a crash (28 Dec 2026): a mark found in a new tab came with
    3 or 4 visits in 100 whatever memory the phone has, a browser closed by hand, and lowers nothing any more (`tab` in both lists).
- A phone asks for its graphics programs two at a time (25 Dec 2026, Martin's Android phone at Riga's loading bar: "The browser has turned 3D graphics off for this
  page"). All a browser's tabs and its own screen share one graphics process, and the start asked for 26 programs inside the first warm-up drawing and 43 more in one go after it,
  in every city. Now `calmStart` (`src/warm.js`, `calmFrame` in `src/main.js`; `?calmstart=0`) asks for two, waits by a marker until the browser is past them, and only
  then for the next, before anything is drawn. So whatever is to make many programs on a phone goes through it, never one `renderer.compile` of everything. A phone that lost its
  graphics in the first 75 s starts lighter the next time (`src/early.js`, all phones now), and the screen that says they are off tells where the last page stopped
  (`lastStop` in `src/gfxloss.js`: ask a player for that line) and opens by itself when they are back. `node tools/calm-start-test.mjs [q=]` (dev server, half a minute).
  And none is made for a shape without normals, which three.js shades flat by a program of its own (26 Dec 2026). The far ground's tiles, empty until they are first seen, had every start in
  every city, a computer's too, build the ground's program, the longest there is, twice; and a map square's trees, let go while they waited for their turn, asked for one that does not even
  compile. So a shape that is filled later (`userData.fill`) says from the start that it has normals (`NOTHING` in `src/world/terrain.js`), and the list passes by what has gone. The same test.
- And its first drawings bring a little each (`src/careful.js`; `?careful=0`; the same morning, the same phone, with all its programs made: "It goes black for a sec and comes back w the
  error", the browser's graphics process dead in the first real drawing of the city): 2 megapixels of pictures and 6 programs a warm-up frame, whatever else is new waits for the next. After a
  page that lost its graphics so (`?careful=1`) every new thing is drawn and waited for by itself, a pixel read back; the one the card dies of is named in the small print with how long the card
  was at it, kept in the browser for a week (`kvissuroam.notdrawn`), and there a car's or another lit surface is drawn with a plain paint, anything else and what stops it again is left out; the
  garage says so in small print. So a phone that stops at one thing opens without it: ask the player for that line, mend the thing, then set `MENDED` to that day.
  A thing drawn at the start has a `name` that says what it is. `node tools/careful-test.mjs [q=] [kill=<program>] [car=]` (dev server, a minute).
- And when neither is enough it opens all the same (`src/lighter.js`; the same day, "drawing something seen before, up to murcielago_glb": his own car's paint): graphics lost three times in a
  day in a page's first 75 s take the newest parts out of the page's address (`newlook=0&taa=0`), four times the Blender city and the richer look too (`blender=0&rich=0`), for a day, with a
  button back to the whole look in the garage. So those switches must go on working in every city, each a page that opens and drives.
  iPhones and iPads since 26 Dec 2026: there every page counts that the browser threw out on screen, however long it had been open (`thrownOut`, by the crash guard's
  mark in that tab), as it goes for what it holds and loads again without a word. But never the plain page there since 28 Dec 2026 (Martin: "lets not perhaps drop back to plain look? moreover if the
  plain look is crashing too", as it was): the first step alone, and what weighs is made lighter for all such phones. On /stats `dth` says `l1`, `l2` for such a page.
  The car's own paint is the longest program a phone draws and handed over 15 values a corner, all a phone's card has room for: 12 now, the other cars' number. A new one there goes into
  the free part of a vec4 that is there (`vCarNY`, `vCarAO`), never as a `varying` of its own.
  The far trees' program had 17 of them till the night it went live in Estonia, 12 since, packed (`HANDED` in `src/trees/views.js`): `calm-start-test.mjs` holds that no program of a
  phone's start hands over more than 14 (`tools/varyings.mjs` counts them out of a program's two texts; Estonia's cities stand at 12, the houses of Finland's and Riga at 14).
- Nuance, light (Martin, 16 Dec: "if somethign is painted, then the initial versions are sometimes plain (liek big patch
  of one color without texture and nuance) ... every new build tries to add the nuance BUT still maksing sure that its built
  light"). No big surface is one flat colour. Where the code paints its own picture the nuance is in the paint: `painter`
  and `paintWall` in houseskin.js (`P.weather` for streaks and dirt at the foot, planks, bricks by `pixelSheet` /
  `paintBricks`), a darker base, a lighter top edge, stains where water runs. Where a shape is only a colour (a `Parts`
  box, a wall, a slab, a pole, a barrier) it gets a shared grain picture: `grainy(material, kind)` and `metreUV(geometry,
  kind)` from `src/world/grain.js` ('plaster', 'concrete', 'metal', 'wood', 'stone'; 128 px each, painted once for the
  whole game, the colour kept). The ground, the tarmac and the trees take theirs from noise in their own programs (the
  ground's noise sheet, `RICH_SHEEN`), no picture. Never a bigger canvas or a picture a wall for nuance. light-lint warns
  of a new file with three or more plain colour materials and no grain.
- Measure what it touched, only that (Martin, 14 Dec: a change in one place runs that place's parts of the check): the
  tool of the place (the freeze route, the phone memory tool, `pirita-audit lap=`, `drawn-lap q=`, `fast-code q=`), the
  figures in the PR. The whole perf check for a heavy or cross-city change, alone on the machine. On Martin's Mac a
  screen recording judges smoothness, not the card's timer (15 Dec).
- Tartu's pass (23 Dec 2026; Martin: "a thorough performance, hitch, smoothness, memory etc optimization in each city"), for every city:
  - A shape made on the page is as small as its figures ask (`src/world/slim.js`): a normal is four signed bytes, a colour 16 bits a
    figure in steps of four (`bytes3` in cardonly.js for bytes; never three alone: Apple's cards), and an index where corners repeat.
    `slimNormals`, `slimColours` on a shape that is done; code that reads `attributes.normal.array` as floats does not take them, and
    outside Tartu a colour stays floats until the pastel pass has softened it. A phone drops the page's copy once the card has it
    (`cardOnly`; `cardOnlyLater` where a build still reads it first).
  - A `Parts` piece in a queued build is `yield* p.meshSteps(material)`, a kit's `yield* K.finishSteps()` (streetkit.js, handbuilt.js:
    `areaKit`, `cellKit`), a painted page `yield* canvasPage(cv)` (packfront.js: packed for the card on a computer, sides rounded up
    to 64): never `p.mesh()` or `finish()` there, one step of 10 to 40 ms each. A plain `build()` is for the garage alone.
  - What changes the ground's own heights as a square comes (a lap's shoulders, a bank) is `world.onSectorGround(f)`: done in steps before
    the square counts as ready. `onSector` is for what only reads it.
  - Every frame and every step without throwaway numbers: `Math.sqrt(x * x + z * z)`, not `Math.hypot`; `track.nearest(x, z, hint, maxD,
    out)` with an answer object of one's own; typed lists of a known size, not `push`. A Toomemägi lap made 3.2 GB of them, 2.0 since.
  - What the places queue is done before the car is put across the map (`jobs.finishPlaces()` in `place`), while their ground is there.
    Inside `warmer.scope`, as every step of the queue's own: outside it, while driving, neither the warmer nor `sendAhead` knows of it, and its shader is made in the drawing that first shows it.
  - The warmer sends the pictures in a shader material's uniforms ahead too (`texturesOf` in `src/warm.js`; only the material's own fields
    before: the hologram on Küüni sent 2 megapixels in the drawing that first showed it). A thing shown later is put in the scene when it is
    built, through `warm.scope`, never kept there hidden and switched on.
  - To compare a pass like this shape by shape: visit every place on the old tree and the new, and hash each mesh's corners.
- Tallinn's pass (23 Dec 2026, the same ask), for every city:
  - Painted house fronts, shop signs and a place's own painted pages are not drawn on the page while somebody drives: the painters draw as
    ever, but on a sheet that notes the strokes down (`Paper`, `src/world/paper.js`; `paperPage`, `packPage`, `cutPage`, `canvasPage` in
    packfront.js), and the packing worker paints it and packs it for the card (`?paper=0` on the page). It knows the canvas calls the
    painters use and says so of one it does not; a small canvas used as a pattern that is not painted again says `cv.keptTile = true`, or the page paints the sheet itself. `node tools/paper-test.mjs`
    (dev server, `city=` one or more) holds that both ways paint the same.
  - A shape that is only arithmetic is made by the other core: `askShape({ kind, ... })` (`src/world/shapework.js`, `shapes.worker.js`;
    `?shapework=0`), its code a file without three.js that the page runs itself where there is no worker (`src/world/tln/pavetile.js`, the
    pavements: 5 to 40 ms of a frame's time each before).
  - A list of the whole city that a wheel asks about (bridges, raised shapes, ledges, ponds) goes through `overSquares(list)`
    (`src/world/oversquares.js`): the ones over a 128 m square, in the list's order. A thing's box is right before it goes on the list,
    or `.again()` is said.
  - What asks for a roof every frame asks `world.roofSoon(x, z)` (undefined: not known yet) or makes them ahead, `yield* world.roofSteps(x, z, r)`:
    the first `roofAt` in an Old Town square made its table at once, 60 to 90 ms. The roofs a car can stand on are made as it comes within 60 m.
  - A shape whose maker knows its box says so (`geometry.userData.boxed = true`, with `boundingBox` and `boundingSphere`): the hidden-things
    check (`src/occlude.js`) goes over every corner of any other when it first sees it and each time its points change. A square's street
    furniture was gone over each time a lamp took its Blender form, 90 times in 1.3 km, up to 44 ms in one frame.
- What came of Martin's pick of the ten ideas of 23 Dec 2026 ("Do 1 2 3 5 6 7 8 9 10"), for every city:
  - Copies that stand still (trees, bushes, plants, ferns) are laid with `copies(room)` (`src/world/packcopies.js`; `?packcopies=0`):
    `all.put(x, y, z, turn, wide, high, r, g, b, leanX, leanZ, deep)`, then `all.mesh(shape, material, { shadows, own })`. A copy's place, turn, size and
    tint are 16 bytes for 76, worked out by the card; the program goes on reading `instanceMatrix`, `instanceColor` and `modelMatrix` as if they were
    there, one twin material a material. `im.userData.sphere` is where the piece stands on the map, `im.userData.copies` how many it holds (a
    thinner floor sets `im.count` from it); there are no matrices to read back or write again. Ahvenisto's copies 11 to 3.5 MB on the card. Something written
    again as the car goes (a pool, the parts near the car) keeps its matrices.
  - The pastel pass works a colour out in plain numbers (`soften`, `softList` in `src/world/pastel.js`), 14 times as quick and with no Map of all
    colours seen: a list of colours a place makes in a queued build costs next to nothing now.
  - The woods' long shadows as one picture (`clearshade.js`) are Ahvenisto's too (0.4 m a pixel over 800 m; `?treepic=0`), phones with them: a map square's
    trees are drawn over what is there as it comes, all of them in one drawing. Another lap wants `TREE_PIC`, its middle, width and pixels in main.js, and a
    place among the ground program's 16 pictures (it takes the driven picture's).
  - Photos small first, then sharp: the far ground starts with `overview-s.jpg` (a megapixel, 120 to 300 KB where the JPG was 1 to 4 MB; `?farsmall=0`), which is
    all a phone needs, and a computer gets the packed 4096 one once its loading bar is done (`farPhoto` in `src/world/terrain.js`), 2 MB a step: `yield* packedSteps(renderer, tex)` in
    `src/ktx2.js`, for any packed picture of more than that a queued job sends; 72 ms in one go, 12 steps of 1 ms). After any change to a city's
    `overview.jpg`: `python3 tools/bake/overview-small.py`. The coarse ground's heights go packed too (`coarse.kvc`, made by the build as `vectors.kvv`: nothing to do).
    On a slow line (a photo asked for and not there after 0.9 s) a tile near the car is drawn with its own roads, kerbs and grass over the far photo and takes its
    photo when it comes (`early`; `?earlyground=0`), and GETTING READY and DRIVE's bar do not wait for it.
  - The ground's program asks nothing a pixel is too big to show (`farFade(m)`, `gM` there; `?farground=0`): a read whose grains all fall into one pixel gives the
    picture's mean, so the mean stands there. The fine reads on tarmac (6, 16 a metre) go some 10 m from the car. A new fine read there goes inside
    `if (w > 0.0) v = mix(mean, read, w)` with `w = farFade(a quarter of its period)`. What few pixels need is asked at the corners first (`vCloud`: whether a cloud's
    shadow may be near). The ground is a sixth lighter for the card at Ahvenisto and Toomemägi, the same picture (under 0.15 of 255 in every city).
  - What a place makes late is drawn a little less sharp from just before it the next time round (`src/spotsharp.js`; `?spotsharp=0`): 40 m of ground at a
    time, a fifth of its frames late, and the next pass goes down to 90 or 85 % two seconds before it (75 at least), judged by what it bought and given back
    for good where it bought nothing. `src/dynres.js` alone answers a bend after it: a simulated lap with one heavy bend, six times round, 549 late
    frames, 91 with this. It asks nothing of a place's code; a change of the graphics level forgets it all. `node tools/spotsharp-test.mjs`.
  - A phone that tires is eased before it is warm (`src/cool.js`; AUTO on a phone alone; `?cool=0`): no browser says how warm a phone is, so a phone that kept
    its rate and after 150 s of driving loses it for most of 40 s is noted in the browser (`kvissuroam.tired`), and once two visits have said it, from six tenths of
    that time on the frame is 90 % sharp at most, no level is climbed (`gfx.spare`) and the steady rate steps in sooner. It is only a rule about frames: a
    simulated phone that warms up (`node tools/cool-test.mjs`) has fewer late ones with it, no real phone has been tried yet.
  - A circuit saved ready-built was weighed and not made: building Ahvenisto's is some 2 s of the 25 s an old computer is busy after the start, and
    its shapes would be several MB to fetch. What a build asks thousands of times (`near` in `src/world/hml/tarmac.js`) goes over plain typed lists instead.
- A file that does not come is asked for again (`src/surefetch.js`; `?surefetch=0`; 29 Dec 2026, Martin, in Helsinki: "parts of the city it seems were never built, also car sound was from build 1"). Each file was asked for
  once and what failed stayed away for the visit: ten lost seconds were a start without a house. The page's own `fetch`, `new Image()` and three.js's loaders ask again by themselves now, for two minutes, so new code needs nothing for it; a
  worker that fetches imports that file first, a sound's worklet comes by `sureModule`. A 404 stays an answer. `node tools/lost-files-test.mjs [q=city=...]` (dev server, a minute).
- Not yet done, the next for whoever is near them: 8 places still build
  in one frame (the `one-frame-build` list of the baseline: give one the queue when you are in its file); per-frame
  garbage in `rpl/kit.js` `createSites.update` and `prn/roadfronts.js` `update`; the tall grass's `places` (76 KB) are
  sent inside a drawing.

## Performance comes first (Martin, 20 Nov 2026)
Every new addition (a street, a house, props, a car, an effect) must be light. Phones are the limit:
an iPhone 13 reloads the page when it runs out of memory, and one morning of new painted streets was
enough to make that happen at DRIVE.

- Before merging anything that adds pictures, models or many objects, or that is built while the car
  is moving, run `node tools/perf-budget.cjs` and keep it inside `tools/perf-budget.json`. Raise a
  budget figure only with a reason in the commit. It measures a phone's memory (the iPhone 13 crashes)
  and drives 4.5 km through the centre counting how often and how long the game stands still (the
  freeze frames), and counts what the lowest graphics level draws at the Riia and Turu junction (old
  laptops at 10 to 18 FPS, 21 Nov), and along the Raadi stage at the lowest and the top level (24 Nov). It also drives a lap of the race track and counts the short hitches
  (the page busy for over 25 ms, frames over 33 ms) and the pictures sent to the graphics card (the slight
  microfreezes on a MacBook Pro M3 after a night of new house fronts along the track, 22 Nov), and a full run
  of the Raadi rally stage (`?raadi=1`: in as the stage builds itself, the start clock, the stage to past the
  finish) with the lap's budgets for short hitches, and a phone's memory along that stage, and what a frame sends to
  the graphics card as new kinds of car arrive in a crowd of 60 (stutters with 85 to 95 online, 25 Nov), five laps of the velodrome,
  a lap of the Audru circuit and of its rallycross and the drag strip there and back, each as a desktop and a phone, for the lap's
  short hitches (Martin, 10 Dec: "all the tracks"; a new track gets a line in `TRACK_DRIVES` of `tools/perf-budget.cjs` and its two budget
  lines, `<name>` and `<name>Phone`, under `drive` in `tools/perf-budget.json`: without them the check stops in its summary after
  an hour and a half of driving, 12 Dec), and a new phone's first
  minutes on AUTO at the lap's start (an iPhone 15 Pro Max, 29 Nov: 34 hitches in 65 s), and Tallinn (`?tln=1`): a lap of the
  Pirita-Kose circuit and a jump to three map spots with what each sends inside one drawing after GETTING READY (Martin's
  Mac, 29 Nov: 817 ms right after a jump to the song festival grounds; `node tools/tln-spots-sweep.cjs` sweeps all ten); the stage run fails if the stage cancels it, so a new stage rule
  that the straight drive along the stage's line breaks needs `route=stage` in `tools/freeze-profile.cjs` updated.
  It takes about 11 minutes, so it is not run after every merge: if any thread ran it in the last 2 hours
  it only prints that result (the last run is noted in the project's shared folder). Use `--force` when
  Martin asks, or when the change is likely to weigh a lot (a new painted street, a car model, hundreds
  of objects, a new place that builds itself on approach). Put the figures in the PR when you ran it.
  When a player meets a new kind of slowness, add a part to the check that would have caught it.
- Short hitches count too (22 Nov: a fast computer notices a step of 15 ms). In a queued job, `yield 'frame'`
  before a step that is long by its nature (a big wall to paint) gives it a frame of its own, and a step
  that sends a picture with `jobs.upload` is that frame's last. House fronts along the track are painted at
  18 pixels a metre, not the default 26 (`ppm` in the `skinHouses` options), and get a `label` there so the
  test drive can say which place painted how much.
- Painted canvases (house fronts, signs, walls, adverts): size them with `paintScale()` from
  `src/world/paintscale.js` (0.6 on phones and weak desktops), and share atlases instead of one canvas
  per wall. A 2048x2048 canvas is 16 MB in the browser and again on the graphics card.
- On phones the painted pictures of places the car has left behind rest (`src/world/phonetex.js`, 21 Nov:
  a phone held 553 MB at DRIVE and over 1000 MB after 2 km through the centre). Over 650 m away the
  card keeps only a small stand-in, and the full picture comes back from a packed copy within 420 m.
  Nothing to do for it in new code, but do not repaint a canvas after it has been shown, and mark a
  texture `userData.keepImage` only when its own code frees and sends it again. A model that never changes once built and that
  nothing reads back (no clicks on it, no copies made of it, not disposed and shown again) can go through `cardOnly`
  (`src/world/cardonly.js`): on phones the page drops its own copy once the graphics card has it (10 Dec: an iPhone 13
  on the Toomemägi lap held 930 to 970 MB, 840 since; `node tools/phone-lap-memory.cjs track=toome`). An iPhone, an iPad
  or a phone with under 6 GB (`tightPhone` in `src/main.js`) is given more room than other phones everywhere, because its
  browser reloads the page at a limit nobody is told and the check's count is less than a real one holds (11 Dec: the
  same iPhone 13 reloading "in quite a bit of different places" of Tartu, after the ERM and H back to the centre):
  house fronts at 0.45, sharp ground to 300 m, pictures resting nearer, no lap hold, a ground photo's unpacked copy let
  go once sent (`cardOnlyPhoto`). `node tools/phone-jump-memory.cjs` drives that trip (centre, map jump to the ERM, H
  back: 702 MB at most, 773 before; a part of the perf check). An older iPhone (not `NEW_IPHONE`) keeps half the look's haze
  reach, HAZE TO and FAR TREES KEPT TO (`HAZE_K` in `src/main.js`; Martin, 20 Dec 2026; `?hazek=1` whole): the map loads
  half as far, the ERM's hall and far form as before. That trip: 696 MB at most, 758 with the whole haze. Something new that a phone keeps while it is near
  should ask `tightPhone` for less. After the car is put
  somewhere (`place` in main.js) GETTING READY shows while that spot's pictures and map come back.
- Build far-away hand-made areas only when the car comes near, not at start (look at how
  `vanemuise.js` and the other `build()` functions wait to be needed).
- Nothing heavy in one frame while somebody is driving (the freeze frames of 20 Nov: smooth, then
  standing still for 0.1 to 1 s as a place built itself). A `build()` that takes more than a few
  milliseconds goes through the work queue as a generator, `jobs.add(function* () { ...; yield; ... },
  'name')` from `src/jobs.js`, with a `yield` between its parts and the `built` flag set before the
  call (see `baeristreet.js`, `kaluri.js`). Set the flag before `jobs.add` in every case: a place that
  sets it inside its build is queued again each frame until the job starts and then builds itself
  several times over (the test drives count this as "building work queued twice", limit 0). In a long
  loop, `if (jobs.late()) yield;` stops only when the step has taken its 5 ms (less where the frame has less left, `src/buildroom.js`), so a fast device does
  not wait a frame for nothing. Whole car models are built in the car worker
  (`buildCarInWorker`, `buildParkedInWorker`), not on the page.
- Less work before a frame is drawn (`src/still.js`, 21 Nov: on an old laptop the page's own part of
  drawing was 15 to 27 ms a frame). A group whose things never move is made with
  `still(new THREE.Group())`, so their places are worked out once; to move one later set its position
  and call `stir(it)`. See-through surfaces that show both sides are drawn in one go (flat sheets look
  the same): a closed see-through shape that needs its far side first gets
  `material.userData.twoPass = true`.
- New things are let into the picture gradually by `src/warm.js` (shaders compiled and pictures sent
  ahead, unseen) when they are added inside a place's `update`, the work queue or `warm.scope(...)`.
  What must show at once (smoke, broken glass) is added outside those. Do not add big things to the
  scene from a timer or a promise without `warm.scope`.
  What the warmer lets in comes out of the haze over 0.35 s (Martin, 16 Dec 2026: "appear with a very short fade ...
  but only if it does not cost anything"; `FADE_MS` in `src/warm.js`, `?fadein=0` off): drawn in the haze's colour, then
  its own, by a uniform in three.js's own fog lines that no material knows of (0, nothing, unless the thing's own
  drawing sets it), so no program, picture or memory more. Only opaque things with fog and no `onBeforeRender` of their
  own, 40 at once at most. A near form that takes a far one's place must ask `warm.holding(near)` (as `parked.js` does),
  or it would flash haze where the far one stood. A see-through fade was weighed and is not free (another program each,
  or a `discard` in every program, which costs every opaque pixel its early depth test).
  A thing drawn only near (`userData.within`) or a piece of copies sends its buffers (the copies' places and colours
  too) as the warmer lets it in, about 1.5 MB a frame with the rest (`aheadOf`, 16 Dec 2026 night): before, they went to
  the card in the drawing that first showed it, out on the lap (Rapla's KART drawn lap: 11.6 MB inside drawings, the
  tall grass 3.9 of it; 6.4 and 0 after). Nothing to do for it in new code. It was 3 MB a frame on a computer until 26 Dec
  2026 (`modelMB` in `warm.init`; `?modelmb=3`), a phone's half of that since the night of 17 Dec; and hardly any of it goes in a
  frame in which the queue has sent a big picture. A map square of Helsinki is one piece of ground of 2.7 MB with pictures of up to 4 MB.
- Many small rectangles on a canvas (bricks, grains, pebbles): `pixelSheet` / `paintBricks` in
  `src/world/houseskin.js`, not thousands of `fillRect`. Boxes into a `Parts`: `p.box(w, h, d, hex, x,
  y, z, yaw)`. Ground textures: `groundTextures()` in `arhitekti.js`, shared by all places.
- `node tools/freeze-profile.cjs route=centre` (dev server on 5198) shows where a drive stands still
  and what ran there; add a route to `tools/freeze-routes.cjs` for a new part of the map.
  With `touch` (a phone) it is driven off as a player does it since 26 Dec 2026 (Martin: "Start as a player does"): DRIVE once the garage is
  there, away when the road opens. Before, it pressed DRIVE 2 s into the page's start and counted what the loading bars build as hitches of
  the first seconds (Biķernieki 17 to 22 over 25 ms on a slow hour, 2 or 3 now). A phone drive's figures from before that day do not compare.
- Old computers (two processor cores, Intel graphics) get the extra low setup (`xlow` in `src/main.js`:
  the phone's ground, no edge smoothing, the bottom rung of `LADDER` in `src/quality.js` with a 1.5 km
  view). Something new that is seen from far away needs a simple far form or a distance limit that
  follows the level, or the lowest level grows heavier again. `node tools/freeze-profile.cjs
  route=centre slow=5` drives as such a computer (processor 5 times slower, 15 frames a second) and
  also shows how long built things waited to get into the picture.
  A laptop with an old graphics chip gets that setup from its first visit since 24 Dec 2026 (next section).
- Other players' cars (25 Nov: stutters with 85 to 95 online that the frame times did not show): a kind of car is
  made ready once, with its scanned body on, and goes to the graphics card ahead of its first drawing, a picture or
  about 1.5 MB of buffers a frame (`toCard` in `src/main.js`); until then such a car is its far stand-in. Whatever a
  car model gains (a part, a picture, work done on the page when its scan arrives) must go the same way: steps in
  the work queue (`useGlbBody` runs `onLoad` as a generator), nothing in one piece when the car is first seen.
- The cars are made of few KINDS of material, all made ready behind the first loading bar (`src/cars/carkinds.js`;
  `?carkinds=0` without; Martin, 22 Dec 2026, his Xiaomi in a race at Ahvenisto: "Check hitches in ahvenisto", 933, 725 and
  641 ms of "building (warmer: first use of 1 shader)"). three.js makes a program for every kind of material, a car's are
  the longest of all, and each scanned car brought kinds of its own (a body with a lamp picture or without, a plate without
  the clear coat, colours with an alpha): in every city the first car of a kind to come near made 2 to 5 programs out on
  the road, and the same ones again see-through at a race's start or on a hotlap. Now a scan's surfaces are brought to four
  kinds (`scanKind`), a phone draws a see-through car by the solid one's programs (`solidKind`: `NoBlending` on what is
  solid, the same picture), a never-drawn probe a kind is made ready with the scene's shaders (`carKindProbes`, some 2 to
  15 programs more under the bar), and a stand-in's parts that a scan hides are left out (`userData.under`). A race start
  driven as a slow phone, an F40 coming near: 14 programs on the road and the page stopped for 2.4 s before, 0 and never
  after. A new car surface is one of those kinds or gets a line in `carKindProbes`; `node tools/car-kinds-test.mjs` (dev
  server, a minute; a part of the perf check) brings every car to a page and allows 0 programs. And the warmer asks a new
  program nothing while somebody drives until all built before it are done (`builtSoFar` in `src/warm.js`, a WebGL
  marker): on a phone one such question waited for the whole row.
- A crowd of other players' cars (Martin, 17 Dec 2026: "10 cars going at it from start line in tartu and through the shiny
  buildings", "also 20-30 car race just to be extra sure", then of five ideas "i think you can perhaps do all?"; at the
  Toomemägi start with `?rich=1`, 10 cars doubled the frame's triangles, 556 to 1033 thousand, and the sun's shadow pass's,
  64 to 262). Their shadows come from their stand-ins' shapes (`nears` in `farCars`, `src/net/multiplayer.js`: a piece of
  copies a kind that draws nothing in the frame and the nearest cars' boxes in the shadow pass alone, in the shadow cache's
  `MOVING`), never from the whole model (shadow pass 262 to 74 thousand). In the car's look round and the water's true
  mirror they are those stand-ins too (`mp.simple`, around `haze.aside`). Past 25 m (`LOD_D`) a scanned body's pieces are
  drawn from a quarter to half their triangles (`carLod` in `src/cars/models/index.js`, thinned in the car worker once a
  kind is warmed; the parts a kit car is drawn from are flat triangles that do not thin and stay whole). In the hold
  (`HOLD`), last, six whole cars not ten (`mp.fewer`). A name over a car is written only when it moved a whole pixel, and
  in a crowd the farther names every other frame. A new part of a car model is drawn by its stand-in in those places.
- A phone's first minutes (29 Nov: a friend's iPhone 15 Pro Max, 34 hitches in its first 65 s; `node tools/phone-first-minutes.cjs`
  on a dev server drives them as an iPhone-like phone on AUTO). Nothing may give many surfaces a new shader program while
  somebody drives: the rung that switches the sun's shadow on waits on phones for the garage or GETTING READY (`gate` in
  `src/quality.js`), and a new setting of that kind must wait the same way. A picture goes to the graphics card through
  `sendTex` in `src/main.js` (`jobs.upload`, the warmer), never `renderer.initTexture` by itself: on a phone that skips its small
  copy. What is built while nobody drives (the menu, a jump) is in the scene at once, and its pictures are sent ahead a few a
  frame by `ahead` in `src/world/phonetex.js` (those the camera may turn to next, not all: a phone's card has no room for all); a hidden version shown later (a near form swapped in) still sends its own in
  that frame, so keep such pictures small or send them first. The picture's size on the page comes from `fitView` in
  `src/main.js` (its own box, watched): do not size the renderer or the camera from `innerWidth` elsewhere.
- A jump across the map (a map tap, a named spot: `dropAt` in `src/main.js`) builds the spot's part of the map at once,
  unseen by the warmer, so `sendAhead` sends its shaders, pictures and big models to the card a few frames' worth at a
  time while the map and GETTING READY are up, and the map loads round where the car goes (`dropTo`) meanwhile. GETTING
  READY stays over the first three frames drawn at a new spot. A new way of putting the car far away goes the same way.
- Tallinn's two laps hotlapped (Martin, 1 Dec 2026: "there should not be things built or loaded ... which is not actually
  visible, or more far away"; `node tools/pirita-audit.cjs` on a dev server: two timed laps of the Pirita-Kose lap and of
  the velodrome, what each lap builds, loads and sends, with the file that did it and how near the lap it is; `touch` drives
  it as a phone). What the first Pirita-Kose lap loaded stays while lapping (`piritaHold` in `src/main.js`: map squares and
  the worn line; on phones too since 2 Dec, when the squares rebuilt each lap gave a phone a graphics card hitch every few
  seconds through the Kloostrimetsa woods), so the second lap builds nothing and sends only the sharp ground's pictures.
  Something seen only from near but built as one big piece (a tyre wall of hundreds of stacks) gets `userData.within` (m;
  `src/still.js` leaves it out of the picture past that). A new place near the laps: what is seen from the lap may build as
  the car comes, but what only matters up close or off the lap (a playground, the TV tower's jump) waits until no lap or
  race runs (`busy` as `teletorn.js` gets it) or the car is near; anything that lets go of itself as the car leaves (a
  distance drop) must keep it while lapping (`keep` as `src/race/lapline.js`). The perf check judges both laps.
  Pärnu's Audru circuit (and a rallycross lap inside it) has the same hold since 9 Dec 2026 (`lap=audru` in the audit, a
  part of the perf check): a change to the hold or to what a lap keeps goes for Pirita's and Audru's laps alike.
- Pärnu's tracks and town (Martin, 9 Dec 2026: "do some extensive perf, stutter and memory tests on the pärnu tracks and the
  city"). The Audru circuit keeps its sharp ground while lapping (`groundKept` in `src/main.js`: the circuit folds back on
  itself, and 66 ground pictures came back on every lap; a phone keeps those within 300 m of the line): a new track as
  compact gets the same, a long loop does not (Pirita's ground kept was 290 MB more). Its tools, on a dev server:
  `node tools/pirita-audit.cjs lap=audru` and `lap=rx` (what later laps build and send; the perf check judges Audru's),
  `node tools/prn-phone-memory.cjs` (a phone at DRIVE, round both tracks and through 18 km of town in one go: 486 and
  609 MB that day, 646 at any stop), `node tools/prn-draw.cjs` (pieces and triangles a frame at the lowest and top
  levels: 288 / 538 thousand and 538 / 1.9 million at most), the `prn...` routes of `tools/freeze-routes.cjs` with
  `q=audru=1&city=parnu`, and `city=parnu` for `tools/crowd-hitch.cjs`, `tools/phone-first-minutes.cjs` and
  `tools/tln-spots-sweep.cjs`. A new Pärnu place gets a route there, or a point on one.
  The perf check holds a phone's memory in Pärnu too (Martin, 9 Dec: "yes add"; `part=check` of `tools/prn-phone-memory.cjs`:
  DRIVE at Audru, round both tracks, then 2 km through the centre south of the bridge on the same page: 385, 460 and 590 MB).
  And in Helsinki, Hämeenlinna and Riga since 29 Dec 2026 (`part=centre city=hel|hml|riga`: DRIVE, then the centre), with a drive through each centre as a phone (routes `helcity`, `hmltown`, `rigacity`). Not
  Rapla's town (he: "can be skipped").
- GRAPHICS HIGH draws every refresh of a fast screen only while the device holds it (`src/highpace.js`, `node
  tools/highpace-test.mjs`; Martin's Xiaomi 17T on HIGH, 29 Nov: "frame rate uneven 75% of the time") Which refreshes are drawn on a fast
  screen goes by the clock (`skipRefresh`), not by counting them: counted, one refresh the browser did not hand over
  left a picture up three refreshes instead of two, one in twenty at 120 Hz with one refresh in forty missed.
- The garage and the menus at some 30 pictures a second on a computer (`menuEvery` in `src/main.js`; `?menu30=0` every
  refresh; Martin, 17 Dec 2026, of the night's ideas: "menus 30 fps"): only while nothing is queued, sent ahead
  (`cardQueue`) or made ready, so the start's work behind the garage keeps the full rate; the graphics level does not
  judge those frames. Driving is untouched.
- A steady frame rate (`src/pace.js`, FRAME RATE in the options: AUTO, FULL, 50, 40, 30; Martin, 15 Dec 2026; 50 since 19 Dec: "make it configurable 30, 40, 50", and a 50 or 40 the screen cannot give in whole refreshes is a cap by the clock, `gapMs` and `capMs` in `skipRefresh`): pictures held
  for the same number of refreshes read smoother than a higher rate that jumps. AUTO gives every picture one refresh
  more (60 to 30 at 60 Hz, 60 to 40 and 30 at 120 Hz, never under 28) after ten seconds of driving with frames missing
  and no change of graphics level, and tries the faster rate again when the frames show room (longer waits after each
  try that misses, three and it stays; a computer's rules are the next point). Only a picture that really came late counts:
  from 19 to 24 Dec 2026 a card past its refresh by its timer did too, after Rapla with a crowd ("seems a bit hitchy"; `node
  tools/crowd-hitch.cjs city=rapla draw count` says what the cars give the card), and that was wrong. While held, the detail's governor judges frames as at the faster rate and climbs
  nothing, but an Android phone's (`brisk` in `createGovernor`, src/quality.js; Martin, 19 Dec 2026, his Xiaomi held at
  level 4 of 8: "would like android graphics to come higher on auto more quicker ... if I choose full it runs fine") climbs
  while the held frames keep 57 a second, as FULL's would, and leaves a rung whose held frames then miss; Android also
  climbs a rung per 12 s (other phones 30), its card hitches bar a rung for a minute, never for the visit, and a step down
  for them that bought nothing is given back (`node tools/quality-test.mjs`). On a screen of 100 Hz and more whose card
  cannot be timed, an Android phone keeps its detail for a steady 40 (`FORTY`; Martin, the same day: "40-50 is something
  that is already fairly fine ... make the high graphics a bit more prio even if you have to force to 40 fps"): a rung
  goes down only when the frames do not keep 36 a second, and held to 40 it climbs while they keep 38; held to 30, or on a
  60 Hz screen, as before. Test runs never steady themselves (`?gfx=auto` lets them). `node tools/pace-test.mjs` holds the rules.
- On a computer 60 a second comes first (Martin, 24 Dec 2026, his Mac on half a Toomemägi lap: "the auto frame rate dropped me to
  30fps, however when switching to full it was actually fine. but it was so smoother to be honest. perhaps in more higher perf
  machines we could prioritize higher fps aswell? ... cannot come on the cost on hitchiness of course"). The players' driving time at
  60 and more had gone from 72 to 40 % in the nine days of the steady rate. Some of that is the richer look's weight, but two reasons
  were AUTO's own:
  - A Mac's card timer reads longer than there is time for (21.5 ms a picture at a true 60 a second, 51 at 30), so the hold, the
    sharpness steps and AUTO saw a card that was late whatever was given up. `src/cardtrust.js` holds what it reads against the time
    there was and leaves it out of account for the visit once it is a tenth over that twice in a row. So what goes by the card's
    time asks `cardNow()` (null then), never `gpuTimer.ms` by itself.
    Why it does (31 Dec 2026, from the source of what Chrome draws with there, not measured on his): a frame goes to that card in batches of 16 passes, worked on side by side, and the timer says the sum of their times; 23 passes
    at Biķernieki, 11 in a Tartu street. So a pass more can cost far more there than it is worth. What is SHOWN is put right by how much too long it has been found to read (`cardTrust.fair`; `node tools/card-fair-test.mjs`), what
    steers is not: a new line that shows the card's time goes through it.
    The hold's first steps, the car's and the water's mirrors drawn in fewer frames, are taken then and stay for the visit (28 Dec 2026, Martin's Mac round the Kaubamaja and Raekoja plats: "some stutters"; the
    timer was out of account, so the hold gave up nothing while two frames in three were at the card's limit). So a step goes before the first one without `mirror` in its name in `HOLD` only if nobody can see it.
  - One heavy stretch was for good. A card with time to spare slows its own clock and reads some four fifths busy whatever it
    has to do, so the "room" for a way back never came. Now the full rate is tried again after 20 s, then after 1, 3 and 10
    minutes (`judgePc` in `src/pace.js`), a try that misses is over in two or three seconds, and a step of sharpness comes back
    after 15 calm windows whatever the timer says (`judgePc` in `src/dynres.js`).
  - Late frames take the sharpness first and the rate 16 s later at most (`easier`); the steady rate begins at full sharpness, the
    full one where it was left (`paced`). On a fast screen a computer goes by the screen's own refresh (`perCall` in `frame`): a
    busy card's calls come 17 and 25 ms apart and read as a slower screen's. An Android phone keeps its rules: the graphics come first there.
  - `node tools/rates-test.mjs` (2 s; `log`, `seed=<n>`) drives the four together on 21 made-up computers and holds the rate and the
    share of uneven pictures of each (and six iPhones; `old`: by the phones' rules); `node tools/rates-page-test.mjs` (dev server, a minute) does two of them on the real page.
    Run both after any change to `pace.js`, `dynres.js`, `hold.js`, `cardtrust.js` or `ratesFrame` in `src/main.js`.
- An Android phone goes by its screen's own refresh, and gives up a graphics level before it goes from 40 pictures a second to 30 (27 Dec 2026; Martin, his Xiaomi at
  Ahvenisto on level 8 of 8, 30 a second, the frame 75 % as sharp: "Finished a drift lap in Xiaomi and started lagging"). Its pictures were counted by the mean of the browser's calls,
  which a busy phone misses, so a screen of 120 Hz passed for one of 60 and back; and at 30 the level judged nothing any more (`lighter` in `src/pace.js`). Ten made-up minutes
  each in `node tools/rates-test.mjs only=Android` (`old`: before): a light street 42 to 60 a second, a heavy lap 31 to 45. Run it after any change to `pace.js` or `quality.js`.
- What a big screen's frame is drawn at (`builtK`, `FRAME_MP` in `src/look.js`; the same night, of all that Finland's launch brought; `?framemp=0` as before): the picture built up over several
  frames is whole from fewer pixels a frame, so a canvas over 1.6 megapixels is drawn 1.1 (1080p) to 1.5 times (4K) smaller each way: 19 to 56 % fewer pixels, some 5 % of the finest detail.
  On the player's own car that showed (1 Jan 2027, Martin: "have perhaps any changes in the past week or so reduced car sharpness? ... i mean my own car": a seventh of its fine detail at 1440p), so the finish sharpens that car alone by as
  much as the frame is smaller (`OWN_CRISP` in `src/look.js`, found by the frame's depths in the car's own box, `own` in `src/temporal.js`; `?owncrisp=0`): no pixel more, some 1 % of a frame, the detail of before.
  And where the card has the time the frame grows to the canvas's own size (the same day; "would like full quality on max perf machines, but would like mac like things to be good too"; `src/wholeframe.js`; `?wholeframe=0` never, `1`
  always): computers whose timer can be believed, never a Mac, on AUTO and HIGH; the first late frames take it back, and what held is kept in the browser for the card. `node tools/wholeframe-test.mjs`.
- A dither that a pass's steps begin by never stands still on the screen (the same day; Martin, of the car's rear panel: "these diagonal lines. I have seen those in quite a few other places too"): three.js's usual noise has streaks up to
  the right, and what is kept over the frames draws them. `pattern` of `src/pattern.js` lays them another of four ways each frame (`?turnpattern=0`); the corner shade, the lamps' light, the sun's rays, the wet mirror, the built up picture
  and the sun's soft shadow edges take it. A new pass of that kind does too.
  And what is kept over the frames begins with a fifth of its first frame, never the whole (2 Jan 2027, Martin: "some diagnoal lines?"): one frame's few looks stood as slanted rows of dark dots on a car's panels for a
  second after every start, jump or change of view (`add` in `src/corner.js`).
- three.js's own way of sending matrices and vectors made a quarter of all short-lived memory; `src/uniformcache.js` has functions of one kind each for it (`?plainuniforms=0`).
- What the card and three.js did for nothing (27 Dec 2026, Martin: "brainstorm 20 more performance enhancements ... with roughly 0 cost on visbility"; the players' own account said seven to nine short
  hitches in ten were "graphics card or browser" with nothing new). For every city, the same pictures:
  - A program that is linked is not ready: a Mac, an iPhone and many Android phones finish it in the first drawing with each sort of lists and blending, Windows makes the corner program once more for a list of
    whole numbers read as plain ones. So each new kind of thing is drawn once ahead by a stand-in that covers no pixel (`src/firstdraw.js`; `?firstdraw=0`): behind the bars all of them, on the road one at a time
    before the warmer lets the thing in. New code needs nothing for it but the warmer. Whole numbers go to a program as whole numbers (`attribute ivec4`, `gpuType = THREE.IntType`, as in `packcopies.js`) or normalised.
    `tools/gl-states.cjs` counts both kinds from the calls alone, in `drawn-lap.cjs`'s last lines (`raw=<file>` all of it).
    What a stand-in is to be is all that the thing will be (29 Dec 2026; Martin's Mac at Biķernieki; laps flown in five cities had 1 to 4 left each, none since): a way of blending that changes with the page is set by the
    material's own `onBeforeRender`, never the mesh's (a stand-in has none of the mesh's); see-through things get a second one as the car's look round draws them (`ALPHA` there); a material swapped onto a tile is made ready with
    each shape that will wear it (`ready` in `src/world/terrain.js`). And the lights are counted before the first frame (`countLights` in `src/warm.js`), or every shadow program is made twice.
  - Nothing is drawn to send a list (`sendBuffer` in `src/main.js`; `?senddraw=1` as before): three.js hands a shape's lists over with nothing of it drawn. Any piece of over 60 KB goes ahead that way (`aheadOf`), so a
    lap of Tartu has 2.6 MB inside its drawings for 11.2.
  - And what was sent so leaves the card with its shape (`src/cardfree.js`; `?freeahead=0`; found while testing Riga, for every city): three.js frees a shape's lists only once it has drawn it, and much of a street is
    taken down again before the camera turned to it, so after a round of Riga 88 of the 118 MB of shapes on a phone's card were nobody's (Tartu 18, Helsinki 9), there until the browser's garbage collector came by. Who hands a
    shape's lists to the card before the scene has drawn it says `sentAhead(it)` (`sendBuffer` does by itself, given whose list it is). `node tools/card-free-test.mjs [q=]` (dev server, two minutes).
  - A place out of the picture is asked about once, not piece by piece (`src/groupcull.js`; `?groupcull=0`): a ball round each group that stands in the scene and round each thing in it. 1,535 asks a frame to 977 in Tartu,
    1,029 to 662 on a phone in Helsinki. It hides nothing three.js would have drawn: `node tools/group-cull-test.mjs q=city=... [touch]` (dev server, a minute or two) compares the two, piece by piece. A group whose
    pieces are put where they stand by hand in the drawing itself says `userData.noGroupCull`.
  - What a thing is drawn BY never changes with speed, level or the order of drawing (29 Dec 2026; Martin, on Ahvenisto's rallycross with his M3 Mac: "perhaps also abit hitchy"): to a Mac's card each change of blending, target or
    program is a new kind of drawing, made in the frame that first has it. Every see-through thing's alpha factors flipped as the lens blur went with speed (`kept` in `src/look.js`), and three.js's one shadow material took
    a program by whatever cast before it (`src/evendepth.js`; `?evendepth=0`). Kinds first met on a lap there: 17, up to 7 in a frame, and 4, never over 1, since: `drawn-lap.cjs` counts them (`first met on the way`).
  - Lists of matrices and vectors are sent when they differ (`sendList` in `uniformcache.js`): 114 of 117 shadow matrices a frame were the ones the program had.
  - The canvas has no depths of its own under the finish (`?canvasdepth=1`), the sun's shadow no colour picture (`bare` in `src/shadowcache.js`, 16 MB of a computer's card and 4 of a phone's; `?shadowcolour=1`), and a look's
    or the water mirror's depths are thrown away once it is drawn (`src/nodepths.js`): a phone's card wrote each of them out. A new picture drawn into and read for its colours alone calls `noDepths(renderer)` at its end.
  - A program is asked for its error texts in testing alone (`?shadercheck=1`): three questions each that wait for everything before them, some 150 programs a start.
  - `frustumCulled = false` draws a thing from anywhere in the city, its shadow too: the limes of Toomemägi's start straight and Majoraadi's line were in every frame of Tartu, the kart track's bundles in Rapla's town. Copies
    that stand still, or are pushed a few metres, say `roundAll(im, metres)` (`src/still.js`) once they are placed; only what goes along with the camera stays without bounds.
    A list written again as the car goes (parts and lamps near it, light on the ground, steam) says `roundPlaces(it, list, step, n, metres)` (the same file) at each filling. And what a place near a lap lets
    go behind the car asks `keep()` first (`src/world/roadwear.js`, `fin/nature.js`), or every lap builds it again: 107 pieces a lap at Pirita-Kose until the night of 27 Dec 2026.
  - What moves every frame over the picture lies on a small sheet of its own and is only turned or moved (`transform`, `will-change`): the rev counter's needle sat in the dial's drawing, so the whole dial, its figures
    and their soft shadows were painted anew in every frame. A clock that runs goes through `clockDue(el, running)` (`src/settext.js`): some 30 times a second, at once when it stops.
  - The marker that says how far the card is behind (`lag.mark`) sends the card off with half a frame: one frame in twelve while driving, each one only while the start waits for it.
  - A value handed over as `flat` is the same at a triangle's first corner as at its last (28 Dec 2026; a recipe house's kind, a part's colour, a window's room). WebGL takes the last one's, an iPhone's and a Mac's
    card knows the first alone, so the browser there wrote such a thing's whole list of triangles anew before each drawing: 12 to 23 times a frame on an iPhone 13 in Tartu. The page asks for the first where it can
    (`WEBGL_provoking_vertex` in `src/main.js`; `?firstcorner=0`). Android, Linux and the test machine go on taking the last, so a value that differs looks right here and wrong there: after a new one
    `node tools/flat-corner-test.mjs [city=...] [touch]` (dev server, a minute a city).
  - Weighed and left alone: an opaque canvas (dearer on some cards), shared uniforms sent once a program, garbage in many small places.
- Even steps and named hitches (28 Dec 2026; Martin, of five general ideas: "do 3 and 4"), every city:
  - The game's time goes in whole refreshes (`src/evenclock.js`; `?evendt=0`; `node tools/evenclock-test.mjs`): Safari and Firefox say a frame's time in whole milliseconds, 16, 17, 17. `rawDt` in `frame` stays what really went by, for
    whatever judges frames.
  - A hitch "graphics card or browser" says what the card had been given in the three frames before it (`aft` in `src/hitches.js`; on /stats too): three quarters of a computer's hitches were that, with nothing known of them. Work of a new
    kind for the card gets a bit in `lastFrame.did` and a line in `AFTER` there. Read that row before guessing.
- Ten changes that may cost the eye up to 5 % (28 Dec 2026; Martin: "for as many machines and cities as possible", then "do all"), every city:
  - A tree's shadow sheet is cut close round what is on it (`outline` in `src/trees/shade.js`; `?sheetcut=0`): half of each sheet was empty, read and thrown away dot by dot. A redraw of the kept shadow in Tartu is nine tenths
    those sheets: a fifth lighter, the same shade. A new sheet of leaves with much air round it is cut the same way.
  - The first half minute after the road opens is kept calm (`src/calmin.js`; `?calmin=0`; `node tools/calmin-test.mjs`): the water's and the car's mirrors are drawn half as often, half as long after a jump across the map. 43 in 100
    of the hitches players had came then. What else can wait or be drawn less often then asks `calmIn`.
  - The ground's program is whole only within 30 m of the eye, and that way is drawn in from 70 km/h to nothing at 110 (`fineStep` in `src/main.js`, `gFine` in `src/world/terrain.js`; `?finefar=100000`): the office laptops' light form past
    it, about a fifth of the ground's weight at speed, some 2 of 255 from the picture before. So a new second or third read there asks `G_FINE`; what the corners judged, or what shows far off (water's mirror), asks `uFine > 0.5`. Not Riga's.
  - Weighed and left out: small far things left out at any speed. In four cities 1 to 4 of 120 to 270 pieces a frame were that small.
  - The sky's soft reads name their own level (`sizeOf` in `src/sky/realsky.js`): a blurred `texture2D` with a bias is still read along its slant 8 times, `textureLod` once. Some 40 % of the sky's weight, 0.04 to 0.25 of 255 from the
    picture before. A soft read of a new layer there goes the same way.
  - The glow's six small pictures and the lens's one pixel are not made where nothing shows them: a look without glow or halo whose sun has been out of the view for 3 s (`GLOW_REST` in `src/look.js`; `?glowrest=0`; not Finland's, whose
    lamps have their halo). A new use of those pictures goes into `others` there, or it reads old ones.
  - At speed, from 70 km/h to 110, the lens blur goes (its two passes with it) and the sun's rays are looked for in six tenths of the steps (`fastPut` in `src/main.js`; `?fastlook=0`): that pass a third lighter. What else is not seen at speed goes in there.
  - A quarter fewer of the scraps of cloud at the treetops (`count` in `src/sky/scud.js`).
  - On a phone all small things near the car are drawn a fifth less far: house parts, fences, street furniture's fine forms, borders and shrubs (`NEAR_REACH` in `src/world/nearreach.js`; `?nearreach=1`). A new kind of copies near the car multiplies its reach by it.
- Far trees near first, and a card that reads far over its time (29 Dec 2026; Martin, two laps at Biķernieki on his Mac: "not quite fully smooth"; that forest was 35 % of a frame, Ahvenisto's 19), every city:
  - A square's far trees are put in order as the camera goes (`src/trees/hull.js`; `?treeorder=0`), so a crown that is hidden is not worked out, and their sheets are cut close round each kind (`?treehull=0`): the heaviest such piece
    143 to 77 ms on the software card, all trees a quarter less, the same picture. A new big piece of cut-out copies that stand one behind another goes the same way: `keepOrder(im)`, `dropOrder(im)` as it goes.
  - Where a Mac's timer is out of account but reads over 1.4 times the time there is, AUTO's frame is 90 % sharp, 85 at the least, given back where the work gets light or where it bought nothing (`src/strain.js`; `?strain=0`; the options
    line says so). Not tried on a real card. `node tools/rates-test.mjs`.
- An iPhone plays as evenly as it can hold (26 Dec 2026; Martin, of an iPhone 13's player: "Crashes seem to be a lot better. However a bit of stutteriness or
  kaktkendlikkus is reported"). Driven in Safari's engine here along Toomemägi, as that phone; no real one was tried:
  - Work of the queue stood before the drawing, so the picture was handed over late in its refresh: over 12 ms into it 1.45 times a second, 0.06 with the building after it
    (`BUILD_LAST` in `src/main.js`, phones too now). Nothing of a street comes noticeably later, and the page holds no more.
  - An iPhone and an iPad go by a computer's rules for the rate and the sharpness (`SIXTY`): their screen has nothing between 60 and 30, and by the phones' rules one
    busy square was a minute at 30 at the least. A made-up one on a lap with a heavy stretch: 59 a second for 44.
  - /stats counts phones by kind (the fold "iPhones and other phones": older and newer iPhones, iPads, Android): hitches and what each was, the share of the time that was
    uneven, the share held at a lower rate. Read it before guessing; until that day iPhones were in one sum with everybody.
  - Weighed and not done: the garbage collector's stops there are 6 to 10 ms every two seconds, a full one 12 to 25 every quarter of a minute; what makes the garbage is many
    small things (the largest a tenth, a front's walls gathered as it is built), none worth a change by itself. The sun's kept shadow in more parts on an older iPhone buys the page nothing.
- The game keeps its own account of short hitches while driving and what each was (`src/hitches.js`: the options
  window's last five minutes, `__game.hitches`, and the "Short hitches while driving" card on /stats, per 10
  minutes alone and in a crowd). When a player reports stutter, read that card before guessing. The options window's line ends with the three
  longest hitches and what each was in particular (Martin, 18 Dec 2026, his Xiaomi: "longest 650 ms (12 building, 8
  drawing ...)"): a building one by the queue's job label of its longest step (or a car to the card, the warmer, pictures
  ahead), a drawing one by its new shaders or pictures. And a move of over 400 m while driving (START, H, a track's button
  from across the town) keeps GETTING READY over the building the new spot queued, 6 s at most, and draws the scene round
  the car at its end, phones too (`place` in `src/main.js`): its map squares were built for 3 s after it had gone. A frame rate that hops all the time (four or more
  of the last 120 frames late) is shown as an uneven frame rate, not as hitches (26 Nov: a phone on HIGH read 5364
  hitches in 5 minutes), with the frames of 29 ms and more dropped meanwhile counted and named beside it (26 Nov: a Mac at 60 Hz
  felt constant short hitches while the line said "uneven 41% · no hitches"); `node tools/hitches-test.mjs` holds the rule. A change of
  rate on purpose (AUTO from 60 to 30) is no hitch and drops nothing (it read as 87 dropped frames until 24 Dec 2026). Work done on the
  page outside the frame (a message handler, a worker's answer) is timed with `outside.note(what, t0)`.
- Frames the graphics card had no time for (Martin, 15 Dec 2026, his Mac at GRAPHICS HIGH in Rapla: "when coming to the
  computer, refreshing the page and starting new laps, there are some stutters during the first lap or so ... once I have
  driven a bit then it is fine and even the next refresh it is fine"). In his screen recording the screen showed a frame
  twice 257 times in 92 s, each for one refresh more and never longer, in bursts of every other frame, while the options
  window beside it read "late frames 0/2 s, longest 18 ms" and graphics card 12.1 to 16.7 of 16.7 ms: the page hands
  every frame over on time and the card finishes some after the screen's refresh. The hitch account does not see those
  (it knows when the page was asked for a frame) and the card's time in the options window is an average. So the card's
  time of every frame is kept while driving (`src/cardframes.js`, from the card timer of `src/quality.js`; Chrome and
  Edge on a computer), with what the frame did: the step of the car's look round, a picture or model sent, a first
  drawing. The options window's line and `__game.card` say how many of the last 600 frames were at the card's limit (over
  94 % of a refresh), the card's mean for each of the look round's six frames, and the mean and the count for each minute
  of driving since the page started (the first lap against later ones). `node tools/card-frames-test.mjs` holds the
  account. When a player on a computer reports stutter that the hitch line does not show, ask for that line first. A
  recording is read the same way: `ffmpeg` to small grey frames, a frame equal to the one before it is a repeat.
  Something new that makes one frame in a few heavier for the card than its neighbours (a second drawing of the scene, a
  pass every nth frame) shows in that line as a step of the round or as plain frames at the limit.
- What each effect costs a real card is weighed on it (`src/weigh.js`, `?weigh=1`; Martin, 20 Dec 2026, after two outside
  reviews guessed at the effects' costs from their shaders: "the test for me on my mac"): on a computer whose card can be
  timed, standing still in DRIVE for 3 s, each effect is switched off and on again four times in short windows, off-on then
  on-off (a look's value to 0, the car's or the water's mirror not drawn, the glow's passes or the sun's shadow pass left
  out: never a program made anew), its cost the rounds' mean of on less off with how much they disagree (his first run,
  each effect weighed once against its neighbours, read clouds drifting across the view as costs of -14 ms), and the table (card ms each, heaviest first) is on the
  screen with COPY, in the console and in `__game.weigh`. The car moving breaks it off, all back on. While it runs nothing
  else judges the card. A new effect with a value or a switch of its own gets a line in `WEIGH_LOOK` / `weighList` in
  `src/main.js`. `node tools/weigh-test.mjs` holds the arithmetic.
  And quietly on players' computers (`quietWeigh` in `src/main.js`; `?weigh=0` never, `?weigh=quiet` every visit): one
  visit in three of a computer whose card can be timed weighs two effects picked at random behind its loading bar once
  the start has settled (some 3 s more under the bar, 10 at most; DRIVE under the bar breaks it off), and /stats sums
  them by system and rung (`wgt`, the card "Effect costs on players' cards"). Read that card before guessing what an
  effect costs a real card.
- One heavy thing for the card a frame (an outside review, 20 Dec 2026): the kept shadow's half-second redraw of its
  still part waits for a frame that sends nothing to the card (a second at most; a step of its box, the sun turning and
  things that moved are drawn at once), and the car's look round and the water's true mirror give way to a frame that
  drew it (`shadowCache.did`, as they give way to a frame that sent something). The card's line names such frames: the
  shadow drawn whole and the water's mirror, their mean ms and how many were at the limit (`SHADOW`, `WATER` in
  `src/cardframes.js`). Something new that draws the scene again in a frame gives way the same way.
- The card's timer does not see every late frame (the same day, his Mac in fullscreen, 2554 by 1438: with the looks
  drawn and nothing written the line read "11.5 11.6 11.0 11.7 11.7 11.0 ms", 0 of 600 frames at the limit, and a
  recording of that very run showed a frame twice 320 times in 36 s, two, four and six frames apart; three rewrites of
  the mirror's writing steered by the timer's figures bought nothing). A fence after each frame's last command, looked
  at when the next frames began, was tried as a second measure for an afternoon and read the same for smooth runs and
  hitchy ones on his Mac, so it went (it flushed the card's commands every frame). A recording stays the judge: in
  fullscreen his Mac showed about four repeated frames a second with the plain look (`?rich=0`) and varies from run to
  run at the same settings, so one run's verdict is noise.
- Never write into a picture the frame reads: the mirror's sixth frame (15 Dec 2026, the line above read on his Mac
  after each of three laps: "the mirror's six frames 10.7 10.9 10.1 11.2 10.9 25.9 ms", 38.7 for the sixth by the third
  lap). The look round's sixth frame wrote every level of the environment the paint reads, 36 small drawings, and took
  the card two refreshes and more, ten times a second. Shared out over the round's frames it read "17.7 17.9 16.9 17.3
  11.9 18.1": each frame that wrote anything into the environment, one level of a few thousand pixels or a plain copy,
  cost the card six milliseconds, and the one frame that wrote half a million pixels into a picture no material reads
  cost nothing. So on his card the price is for writing into a picture the frame itself has read, whatever the amount.
  Now there are two pictures of the environment's kind (`stage` in `src/reflect.js`; 17 MB more on a computer's card, 5
  on a phone's): the round is written into the hidden one, a look's face in the frame after its look and the blurred
  levels in the sixth, and at the round's end the two change places on the card (`change`: the scene's one texture is
  given the other's picture, as three.js keeps it; no material, program or uniform knows, nothing is copied). The way
  straight down, the sky's dark floor, is written into each when the look's `mirror` changes. With two pictures his
  line read "10.5 16.7 16.7 17.2 16.9 22.9" (and in fullscreen "11.0 19.4 18.8 19.4 20.6 25.6", with stutter): the frame
  that only looked was free, and each that wrote into the hidden picture, which had been the shown one two frames
  before, still cost six milliseconds. The card works a frame or two behind the page, so that picture was still being
  read. A computer has three now (`rest`), taken in turn, so the one written was last read a whole round ago (34 MB
  more than one; a phone has three too since 18 Dec 2026, for the fade, about 4 MB more on its card, but
  the third and the look round itself only while its level has looks: `keep` in `src/reflect.js`, 28 Dec 2026). `?mirrorspread=2` is two, `?mirrorspread=0` the
  old way. `node tools/mirror-levels-test.mjs` (dev server, 4 minutes) holds that both ways show the same picture. What
  it bought on a real card is read in that line, not here. A new picture that is kept up while somebody drives and read
  by the frame is made the same way: written where nothing reads it, then put in place.
- One small thing a frame, evenly spread, beats less work in fewer frames (Martin, 26 Dec 2026, driving round Helsinki on his Mac: "perhaps a
  bit of stutteriness aswell when driving around"). His line read 15.3 ms of 16.7 for the card, 322 of 600 frames at its limit, 238 of them with "the shadow
  drawn whole", and "the mirror's six frames 17.0 19.9 20.7 20.1 20.9 27.9 ms". Weighed piece by piece against the day before (which the night had put
  mist, leaves, lit rooms and lamplight into) a frame was no heavier; what stood out was the work that only some frames had. For every city:
  - The shadow's box steps seldom (`src/sunbox.js`; `?sunbox=0` its steps of 6 m): the box is 140 m wide, what shows of it 120, and that goes along with the car
    evenly, frame by frame, inside a box that stands. At 130 km/h 6 frames of 60 draw a share of the kept shadow, 46 to 51 before. What asks how near the
    shadow's edge is reads `sunWinIn` (its own lines in three's shadow chunk), never the picture's edge. `node tools/sunbox-test.mjs` (a second, no page).
  - The car's look round does one small thing a frame (`STEPS` in `src/reflect.js`; `?mirrorapart=0` its six frames): a look, or one look written
    down, or a blurred level or two, 15 frames a round on a computer (10 on a phone) and as many rounds a second as before. A look and a writing in one
    frame were the dear ones on his card; either alone hardly shows. `reflect.did` says which a frame was, and the card's line has a mean for each.
    Together again where the card has no room even for one of them (27 Dec 2026, his race on the Thunder circuit: a frame without the mirror's work 14.7 ms, with a look, a
    writing or a blurred level 21 to 23 of 16.7, so fifteen frames of a round were late where six do): `reflect.packed`, the hold's first step, judged as
    the others by what the card did after it. The same rounds and the same picture. A small thing's cost on a real card is not its size: read that line first.
  - What goes to the card is cut the same way (`modelMB`, above), and what is written again as the car goes is made good for longer first (the ground's lists of
    triangles, `AHEAD` in `src/world/groundlod.js`). Something new that is done every so many frames is cut into as many equal parts as it has
    frames, and gives way to a frame that has one of these.
- Holding the screen's refresh (`src/hold.js`; `?hold=0` off; Martin, the same morning: "optimizing on the real life fps
  for the player and not just what game sends, but what player eventually sees"). The graphics level goes by the frame
  rate and the card's usual time, and a card at 86 % of a refresh with one frame in twenty over it is neither slow nor
  busy to it. So on a computer whose card can be timed, while frames keep landing at the card's limit (3 in 100 for
  three seconds, or 1 in 10 at once), the game gives up what is least seen, a step at a time (`HOLD` in `src/main.js`):
  the car's mirror at five looks a second for ten, then the frame drawn 8 % and 15 % less sharp and stretched by the
  finish (`look.shrink`, as phones' `up`). On every level, HIGH too. Each step is judged by what the card did after it:
  two in a row that bought nothing are given back (but for the first three, which nobody sees: those stay while the card is late, 30 Dec 2026, his
  Mac at Ahvenisto) and nothing is tried for five minutes, longer each time, and the
  options window says the cause is outside the game. A step is given back after eight seconds in which no frame would
  have been at the limit without it; one that could not be held waits longer. Frames that sent something or drew a
  thing for the first time are not judged. The options window says what is held and what it bought; `__game.hold`.
  `node tools/hold-test.mjs` holds the rules, and `tools/look-test.mjs` draws the less sharp frame. A new thing a player
  does not see when it is halved goes into `HOLD` before the sharpness, with its giving up and its taking back; where
  there is no finish and no mirror (every city but Rapla and Audru's trial) there is nothing to give up yet.
  Before the sharpness, the effects' cheaper ways (Martin, 20 Dec 2026, after his weigh table: no slider's value changes):
  the fog's shadows from four shells, not eight, and the low and medium mist with seven tenths of their patches
  (`fxHoldPut` in `src/main.js`). A step whose effect is off (its look's value at 0: FOG SHADOWS at 0 in every city's look since 20 Dec 2026, Martin: "drop fog shadows every where", FOG DARKNESS 0.1 up in compensation) is gone past at once (the fourth of its `HOLD` line, `idle` in `createHold`), not spent as a step that bought nothing. While the hold still has such a step to take, the sharpness's own steps
  (`src/dynres.js`) wait (`sharpWaits`), unless the hold found the card late whatever it gives up or is resting, or a frame
  really came late and not only the card's time said so (24 Dec 2026).
- The frame's sharpness in small steps where the card's pixels are the limit (`src/dynres.js`; `?dynres=0` off; Martin,
  15 Dec 2026, the fifth general win: old laptops with built-in graphics, 4K screens, phones). Wherever the finish runs,
  a phone and a computer whose card cannot be timed too: 5 % of the width at a time down to 70 % (`look.scale`, beside
  the hold's `shrink`, which keeps only the mirror's step while this is on), each step judged by what it bought (a card
  late whatever the frame's size is given its sharpness back and left alone five minutes, doubled each time), given
  back after four calm seconds when the sharper frame's pixels fit (a computer's steps are judged otherwise, see "60 a second
  comes first" above). Both it and AUTO's steady frame rate (`src/pace.js`) read each frame's own card time (`cardNow` in `src/main.js`), not
  the card's running average, which never read a beat of one late frame in six as late (an outside review, 20 Dec 2026); a
  cap by the clock's longer gaps are no late frames to it. The governor climbs no rung while it holds the frame
  less sharp. The finish stretches a smaller frame through a Catmull-Rom curve kept inside the four nearest pixels'
  range, with a touch of sharpening (nine reads, only while stretched). `node tools/dynres-test.mjs` holds the rules,
  `tools/look-test.mjs` draws the 75 % frame.
  And a size that comes back is taken up again, not made anew (`src/sized.js`; `?sizekeep=0`; 30 Dec 2026, Martin's Xiaomi round Biķernieki, a 200 ms stop as "the sharpness changed"): each step had thrown away and made
  14 pictures and 13 framebuffers in one frame, and a lap goes up and down the same few sizes. Whatever is as big as the frame, or a share of it, calls `sizeTo(target, w, h)`, never `target.setSize`. A phone's first
  three lower sizes are drawn once under the cover (`sizesAhead` in `src/main.js`); an iPhone keeps none, for its memory. `node tools/sized-test.mjs` (dev server, seconds).
- Plants are never green boxes, balls or cones (Martin, 1 Dec 2026: "make always added shrubbery look like real plants").
  Hedges, shrub beds and clumps on the ground go into `PLANTED` with `hedge`/`bed`/`round`/`shrub` from
  `src/world/plantings.js` when the module loads (the map's own leafy lumps, 12 triangles each, built with the map
  square, no cost in the place's build). A single garden bush, a thuja or a plant raised in a planter uses the leafy
  bush (`leafyPlants` in streetkit.js; `hedge`, `bushes`, `thuja` in handbuilt.js's areaKit). Grass is `GRASS.hex` or
  `grassTex()` from streetkit.js. A plain shape is only the `?trees=old` fallback.
- What happens at a thing's first DRAWING (Martin, 14 Dec 2026, Rapla on his desktop at the top level: "3 hitches in the
  last 2 min of driving, longest 116 ms (3 graphics card or browser)"). The test drives do not draw, so they never see
  it. `node tools/drawn-lap.cjs` (dev server; `q=` another city's page, `touch` a phone) flies a lap with the drawing on
  and says what was linked or sent INSIDE a drawing, and by which piece: shader programs (0 allowed), pictures (0), big
  buffers (shown). Its clock is faked, because this machine's software frames of a second each read to the game as a
  page that crawls (`crawl` in `src/main.js`), which stops the work queue sending ahead and makes every reading the
  test's own. What it found: the sun's shadow pass has programs of its own, one for each new KIND of shadow caster
  (copies or not, a picture with a cut-out or none, which side, which of the shape's lists), made by three.js when such
  a thing is first drawn there, and `renderer.compile` never makes them. `shadowPrograms` in `src/warm.js` makes them
  ahead with everything else the warmer holds, at a jump (`sendAhead`) and when the shadows come on (`src/quality.js`):
  nothing to do for it in new code, but a material with its own `customDepthMaterial`, or a thing added to the scene
  outside the warmer, is checked with that tool.
  The perf check flies that lap too (15 Dec: Rapla's KART lap as a computer at 6 m a frame, about 12 minutes; `drawn`
  in `tools/perf-budget.json`: 0 shader programs and 0 megapixels of pictures inside a drawing). Another track's
  drawn lap is a call of `drawnLap` with its page's `q` and a line in the checks.
- A lap DRIVEN with the drawing on, and each kind of piece weighed (Martin, 19 Dec 2026, of two days of spray, mist, drift
  score and halos at Rapla: "make an assumption that the tracks are a bit hitchy and heavy on memory ... do some novel
  checks"). `drawn-lap.cjs` flies the camera along the line, so nothing the car's own driving sets off ever ran in a
  test. `node tools/driven-lap.cjs` (dev server; `q=`, `route=sm` Rapla's SUPERMOTO, `touch`, `slow=4` a processor four
  times slower, `secs=`, `weigh`; a minute of the game's clock is half an hour here) drives the game's own frame and
  physics by a robot on the keys that slides out of the bends, the software card's time taken out of the clock, and
  says: the game's own time a frame and what the longest did; programs, pictures and buffers sent inside a drawing; the
  processor's time by function; memory made a frame and by whom; layouts and style recalculations a frame; and with
  `weigh` the software card's time for each kind of piece (a pixel read back before and after each drawing: `gl.finish`
  returns at once here). No card's real time, but what is heavy for this one is pixels and reads, as for any. That
  night at Rapla (KART, 60 s, 505 m, 18 s of it sliding): 0 programs and 0 pictures inside a drawing, the game's code
  5 ms a frame, and of the card's frame the ground's program 36 %, the trees 19 %, the mist, clouds, rays and spray
  together 5 %. So the ground's program is where a card's time goes, and a line added there is paid by every pixel
  of ground: tarmac's own work (its history, the mirror's stones and patches) is inside `if (paved > 0.0)` and the
  like, the setts' inside `if (stone > 0.0)`, the dapple's four shadow reads inside its 58 m, a tenth of the ground's
  weight for the same picture to the pixel. A branch's edge must be where its weight comes to nothing (a read inside a
  branch has no sure mipmap level at the edge). Reads by explicit slopes (`textureGrad`), which would let Windows'
  compiler really skip a branch (it runs both sides of an `if` with a plain read in it), drew the same picture and
  weighed three times as much here: not done; try it only with a real Windows card to measure on.
- The sun's shadow pass draws the scene again, and three.js gives it every copy of a piece of copies, however far from
  the shadow's box (70 m to each side of the car, about 160 m along the sun's line). So the leafy trees of the pool
  (`treePools` in `src/world/scenery.js`) are pieces by the way they stand from the car, eight ways, each with its own
  bounds, so the frame leaves out those behind the camera, and those pieces cast nothing: a species' trees inside the
  shadow's box are written once more into one piece that holds no tree in the frame itself (count 0) and its trees in
  the shadow pass alone (`onBeforeShadow` sets its count, `treeShadowBox` in `main.js` says where the box is), so the
  shadow pass draws a piece a species as it did. A phone's trees are one piece as before (no tree shadows there). A
  new piece of many copies that casts shadows and reaches past 100 m wants the same, or shadows only from a simple
  shape. Counted in the other cities at the top level: 5 to 12 % fewer triangles in the Pirita woods, along Majoraadi
  and on Toomemägi, 10 to 20 more pieces in a frame.
- The shadow of what stands still is kept (`src/shadowcache.js`; `?shadowcache=0` the old way; Martin, 17 Dec 2026, of
  the night's ideas: "keep the tree and house shadows still and only redraw what moves"; computers). The sun's shadow
  pass drew the whole scene again every frame. Now it is drawn whole only when its box moves (`src/sunbox.js`, some 16 m at a
  time and more along the sun's way; 6 m until 26 Dec 2026), the sun turns, or every half second, and kept in a depth buffer
  of its own; every other frame that buffer is copied back into the shadow's picture (a blit, no drawing) and only what
  moves is drawn over it, inside three's own shadow pass (so its depth materials and programs: none more). What moves:
  our car, the other players' (`userData.remoteCar`), what a place puts in `MOVING`, and anything the cache sees move
  on its own (its matrix, its copies' version or count, shown or not), which is drawn with them until it has rested
  2 s and then goes back into the kept part. A piece filled again now and then that should not count as moving (the
  trees' shadow piece) says `userData.shadowStill`: true, and its change is drawn with the box's next step, half a second later at most;
  'now', at once (tyres that a car shoves). A thing gone for good from the kept shadow, a lamp knocked over, says `userData.shadowNow = true` once. Only the frame's own drawing (`arm` before `drawScene`): the look
  round and the water's mirror use the shadow as it stands, as before. A Tartu page with `?rich=1`: draws a frame 369
  to 251 standing, 561 to 434 driving, the picture the same to the bit as the old way's.
  And what moves far from its box is nobody's business there (`away`, 30 Dec 2026): Helsinki's SkyWheel, 400 m from the Senate Square, had all of the square's still shadow drawn again twice in eight seconds. A parked car drawn whole casts
  from its far form (`?parkedshade=0`), an eighth of its triangles: seven of them were a third of such a redraw.
- What stands wholly behind something is not drawn (`src/occlude.js`, `occlude(mesh)`; `?occlude=0` off, `?occlude=1` on a
  page without the richer look; Martin, 17 Dec 2026, the night's pass: "make sure things are not loaded or bringing
  excessive weight if they are behind something"). Asked of the card on the Toomemägi lap with `?rich=1`, six in ten of
  the triangles drawn showed no pixel (the sharp ground's tiles behind houses and crests, the wood floor's ferns up the
  bank, 92 % of theirs), and a box round each piece said so for 85 % of them. So a watched piece has such a box, drawn
  last among the solid things in the frame's own drawing with nothing written, in an occlusion query; three answers of
  no pixel and the piece is left out of that drawing (still.js), never of its shadow, a look or a mirror, and drawn from
  the first answer that any pixel came through. An answer counts for four frames and only while the camera is within
  the box's widening (what it goes in four frames) of where it was asked; a box off the view is not asked and counts
  as seen; within 8 m of its box a piece is always drawn. Watched: the sharp ground's tiles (the coarse ground lies
  under them, so a tile a frame late shows that; their raised pavements go with them, `occlude(km, tile)`, a bridge's
  span has a box of its own) and the wood floor's pieces, and since the same night every big solid thing that stands
  still, found by itself (a few hundred of the scene's things looked at a frame: a mesh of 5000 triangles and more, not
  see-through, no copies, no drawing hook of its own, at the same place two looks 2 s apart; its box taken again when it
  moves and, one a frame in turn, when its shape changes in place). And a self-check: one frame in 90 a piece left out
  is drawn and asks for itself, and one that shows twice while its box says hidden is never left out again. Toomemägi,
  six settled views: 683k triangles in the frame, 603k with the tiles and the floor, 557k with the rest. Flown laps (Toomemägi as a computer and a phone,
  Pirita-Kose): under 1 % of the pieces left out were in fact in view, all ground tiles. A new big piece seen from near and often behind things (a
  place's merged houses) can be watched the same way. Pieces of copies (the trees) were tried the same night, their box
  taken again at each fill: 557 to 559k, nothing, so they are not watched; nor the far ferns' simpler form (no gain
  over their boxes).
- Fine shapes only near the car, and their shadows from a simple one (`src/world/rpl/wraps.js`): Rapla's wrapped wall
  drew all its 71 blocks at 2080 triangles each in the frame and again in the shadow pass, a fifth of all a frame
  drew. The 22 nearest ahead of the car are fine now, the rest that shape thinned to 480 (`thinned`: the fine shape's
  own points, NORMALS, shade and colour, so the light on a far block is the near one's; a shape made anew from few
  points stood pale beside them), and what casts the fine ones' shadows is the simple shape in a twin that writes
  nothing into the frame (`shadowTwin`, count 0 there). A near form's colours are copied from the far form's as they stand: the
  pastel pass (`src/world/pastel.js`) softens a piece's colours once when it is added, and a colour written later
  from the constant is the strong one. Triangles a frame at the top level, mean of six views round the track:
  1.40 million before, 0.98 after (the shadow pass 0.47 to 0.28), pieces 162 and 170.
- The scene round the start drawn once each way behind the loading bar (`drawRound` in `src/main.js`; `?drawround=0`;
  Martin, 17 Dec 2026, Tallinn at GRAPHICS HIGH: "spawned in tallinn and drove to velodrome, a few stutters", eight hitches
  of up to 334 ms in the first 30 s, seven of them "graphics card or browser", then "so to load before the car spawns is
  always ok behind the loading screen. better this than stutters"). What the garage's view did not show was drawn for the
  first time out on the road: its program made there if nothing had warmed it, its buffers sent in that drawing (the
  drive off Tallinn's pad into the velodrome: 10 MB, 6.5 of it one piece), and, on a card that readies its drawing for
  each kind of picture drawn into (Chrome on a Mac, under Metal), that work too, which the page never sees. When the start
  has settled (or DRIVE is pressed under the bar, or a city's arrival is revealed) four views round the car are drawn
  into the frame's own picture and into the water's true mirror (`waterMirror.warm`); the look round draws all six ways
  in the garage already. Computers only. A new way of putting the car somewhere behind a screen calls it too.
  `node tools/drawn-lap.cjs q=tln=1&city=tallinn&rich=1 route=velo` flies that drive.
- DRIVE has a loading bar of its own (`driveBar` in `src/main.js`; `?drivebar=0` the old way; Martin, 17 Dec 2026, his Xiaomi
  at Tallinn's velodrome with `?rich=1`: 14 hitches in the first 23 s after DRIVE, then "make all loading happen during
  loading bar ... when clicking drive, make sure to load as much as needed during drive loading bar"). Where DRIVE sets
  work in motion (a track picked in the garage moves the car, a phone's pictures on their way, the queue, the warmer, the
  ground's squares), the garage stays up and DRIVE itself is the bar (`driveHold`: the town switch's `#drive.going`, LOADING pulsing
  and the button filling, the rest dimmed; a computer's last garage frame kept over the road as `#garageshot`, a phone's
  still picture; never the game's loading screen; Martin, that night: "clicking drive should not result in the main game
  loading screen", then "use that one still and once the road is ready open the game to the car") stays until all of it is in and the frames are even, the scene
  round the car is drawn once each way (`drawRound`, phones too here), 15 s at most; a computer's plain start shows none.
  The garage itself waits behind the first bar until every shader of the scene is ready (and a phone's warm-up frames),
  so its DRIVE works at once ("the garage buttons should only be shown when they can actually be used"). A new way
  into driving that moves the car goes through it The same evening (his Xiaomi on GRAPHICS HIGH, still hitches on a
  Toomemägi lap and the velodrome: "If something needs to be loaded when clicking drive, it should use the drive
  progress bar loading approach"): any DRIVE with work left shows it, a computer's plain one too; the queue is hurried
  under it; its frames are no hitches in the account (they read as the first 30 s' hitches); an Android phone's parked
  car models are built under it, up to 6 s of them (an iPhone keeps its 8 s hold; `?parkbar=0`); the cars going to the
  card (`cardQueue`) are waited for. At the cap the console says what it still waited for.
- No cover over the road goes before all is in and half a second more has passed with nothing to bring (`startBusy`, `calmFor` in `src/main.js`; 29 Dec 2026; Martin, from Riga's garage to the Thunder circuit: "loads the items fairky
  slowly when already on the track ... add a 0.5 safety delay"): DRIVE, the city button and the way from another city's garage (`arriveReveal`), which had opened at the warmer's first empty moment, with 14 jobs left and houses
  coming in 76 m away. Something new that a start has to wait for goes into `startBusy`, never into one of the three.
  And no cover gives up while things are still coming in (30 Dec 2026; Martin's Xiaomi, Helsinki: "car was ... only wheels and walls were not there yet. Perhaps lose a bit more before?"): its cap runs on, 45 s at most, as long as what is
  left has changed in the last 5 s (`capFor` in `src/main.js`), and the player's own scan is waited for (`carWhole`). What was built under one never had its programs made there, in any city, for a slip in `src/warm.js`; now they are. A material
  first worn by something that comes later on the road says so as its city starts, `warm.soon(material, { shadows, bare, copies })`. `node tools/arrive-test.cjs [city=...]` (dev server, a minute) holds both on a slow phone.
  What counts or judges driving frames asks `barOrGhost()` and counts from `openT` (`src/main.js`; 31 Dec 2026): until then the frames under another city's cover were in the hitch line and the steady rate as driving.
  After any change to a cover run it both ways, the city button's and `garage` (30 Dec 2026: every DRIVE into another city stood at LOADING for good, for a constant taken out and used once
  more). A name defined nowhere fails on every pull request since (`tools/undefined-names.config.mjs`), and a start that stops shows TRY AGAIN.
- What stands in the scene when a page starts (15 Dec 2026, the same pass at Rapla). What is built while the garage is
  up is in the scene at once, as at a jump, and on a computer a picture or a model of it that the garage's view never
  showed went to the graphics card in the drawing that first showed it, out on the road: at Rapla the bus shelters'
  sheet of posters (a megapixel, first drawn half way round the first lap at a shelter that comes out of the haze) and
  14 MB of the ground's and the track's models, a piece at a time. `cardAhead` in `src/main.js` sends those within
  800 m ahead, once, when the garage's scene has stood for a third of a second with nothing loading or queued (or at
  DRIVE if that comes first): one picture or about 1.5 MB of a model a frame through the queue another player's car goes
  to the card by (`cardQueue`), so nothing waits for it. A phone sends its own ahead (`phonetex.js`). In every city
  since 17 Dec 2026, outside Rapla only within 400 m of the start, nearest first (`START_R`; a Toomemägi lap drawn with
  `?rich=1`: 4.4 megapixels of pictures inside its drawings before, 0.4 after); `?startahead=0` without. Before that (a Tartu page has about 200 pictures, 60 megapixels, and
  60 MB of models waiting this way within 800 m of the home driveway: the full perf check and a look at the card's
  memory before it goes on there). Nothing to do for
  it in new code; a thing added to the scene at the page's start whose picture is made later than that is checked with
  `node tools/drawn-lap.cjs` (pictures inside a drawing: 0).
- Rapla's lap has its sharp ground before the first lap on a computer (`lapAhead` in `src/main.js`; `?lapahead=0`). A
  computer's sharp ground reaches 560 m from the camera and the track lies inside 300 m, so tiles at the rim came into
  reach as the car went round: nine pictures of a megapixel to the card in the middle of the first lap, none after it
  (the lap's hold keeps them). They are fetched as soon as the car is at the track now, the same tiles the hold kept
  from the first lap on, so the card holds what it held on a second lap. A new track as compact, on a computer, gets
  the same; a long loop does not (see the Audru circuit and Pirita above).
- The car's look round waits a frame when the frame has sent a picture or a piece of a model to the card
  (`reflect.frame`'s `busy`, two frames at most): a look is a second drawing of the scene, and a frame has one long
  thing. Something new that draws the scene again in a frame gives way the same way.
- The page's busiest code must stay in the browser's fast code (15 Dec 2026, the same pass: a lap of Rapla made 104 KB
  of new memory a frame, for the collector to clear away every few seconds, with every frame time clean; 42 KB after).
  `node tools/fast-code.cjs` (dev server, a minute; a part of the perf check, `code` in `tools/perf-budget.json`) flies
  a lap with V8 saying what it compiles and throws out, and holds two things, both of which were wrong in every city:
  - No function that runs often is over 58 KB of bytecode. Chrome's V8 gives a function of over 60 KB to none but its
    simpler compilers, however often it runs. The physics' `substep` (`src/cars/physics.js`) had grown to 64.5 KB (over
    since about 5 Dec): a frame's physics took 46 millionths of a second where 7 do. Its second half is a function of
    its own now (`moved`; the figures it needs go over in `STEP`, a typed list, so nothing is made for the call), the
    same lines in the same order: old against new alike to the last bit over 448,000 steps in three cities. The game's
    `frame` in `src/main.js` was 55 KB on the evening of 15 Dec; the camera's work while driving is a function of its own
    now (`driveCam`), and `frame` is 34 KB. Do not add a block of lines to `frame` or to `substep`: a new
    thing is a function of its own that they call. When the tool says a function is at the limit, a whole section of
    it moves out (and a move in the physics is checked bit for bit: the old file beside the new one on a page, the
    same seeded drives through both).
  - No function is thrown out of its compiled code over and over. The car's check against the tyre walls
    (`wallContacts`, `src/cars/tyrewall.js`) was, 7,175 times a lap, and made half of that memory: it read a wall's grid
    from a small object `{ nx, nz, start, items }`, and V8 keeps one shape for every object written with the same first
    names, so a house front's `{ nx, nz, d, tris }` with fractions in it, made after a wall, undid the compiled code at
    each read. What a function that runs every frame or every physics step reads is a field of a big object of its
    own or a typed list, not a small object written with names another may begin with (`{ x, z, ... }`, `{ nx, nz,
    ... }`). The tool names the function and V8's reason.
- Reuse geometry and materials (instancing, merged meshes); dispose what is removed from the scene.
- The ground photos go to the card packed (KTX2, Basis ETC1S; Martin, 15 Dec 2026, the first general performance win):
  a 1024 px tile is 0.7 to 1.4 MB on the card with its mipmaps where the JPG was 5.6, nothing is unpacked on the page
  and the card makes no mipmaps. `node tools/bake/ortho-ktx2.mjs <ortho dir>` (Basis Universal's `basisu`, built from
  its source, see the tool's head) encodes every tile beside its JPG, y-flipped, and sets `ortho.ktx2` in the city's
  meta.json; run it after any new ortho bake. The JPGs stay as the fallback (`?ktx2=0`, and a page whose card or worker
  cannot take them). The perf check counts a packed picture at its true size since 23 Dec 2026 (at 4 bytes a pixel before, so its memory
  figures of older nights read higher and do not compare).
  The far ground's `overview.jpg` too, on a computer (`overview.ktx2`, square in a power of two, made by the same tool;
  Tartu's 69 MB on the card is 22; `?ktxov=0` the JPG). A phone keeps the JPG: its page shrinks it to a small copy.
- The scanned cars' body pictures packed (`<car>.body.ktx2` beside each GLB, ETC1S at quality 255, made by
  `tools/bake/car-ktx2.mjs`, the picture's hash in `public/models/body-ktx2.json`; Martin, 17 Dec 2026, of the night's
  ideas): a body's 2048 JPG was 22 MB on the card with its mipmaps for every kind of car on the page (the player's, the
  parked ones', other players'), packed it is 5.6 (BC7) or 2.8 (BC1, ETC), the file about the JPG's size, the picture 41 dB
  in brightness from the JPG and the same to the eye on the car. `glbbody.js` loads it beside the GLB through the page's
  one KTX2 loader (`src/ktx2.js`, shared with the ground photos) and puts it in the JPG's place; `?carktx=0` the JPG. A
  new or changed GLB runs the tool (light-lint says so).
- The house fronts' and shop signs' pages packed for the card on a computer (`src/world/packfront.js`, BC1 in sRGB made
  in a worker by `src/world/bc1.js`, its mipmaps averaged in linear light; Martin, 15 Dec 2026: "make the picture less
  heavy with almost same look"): a Tartu page at the start of a drive held 338 MB of canvases on the page and the same
  again on the card; packed, those pages are an eighth on the card and their canvases are let go (190 MB of canvases
  left, the card's pictures 498 to 347 MB as the check counts them, which takes every picture at 4 bytes a pixel, so
  the card's true saving is more). A page is read off its canvas a strip a step, packed while the walls' shapes are
  made, and waited for with `yield 'wait'`; its height is rounded to 64 so its mipmaps go down (a compressed level is
  a multiple of 4 on both sides). A phone's card reads no BC1, so its pages are ETC2 since 23 Dec 2026
  (`src/world/etc2.js`; 27 MB less on its card in Pärnu's old town, and nothing of them has to rest). A machine that reads both takes BC1:
  `?packkind=etc2` shows what a phone gets. Both kinds hand the colour a block misses on to its neighbours, or smooth plaster, whose
  shades are finer than five bits a colour, comes out in pink and blue patches a metre wide. `?packfront=0` the canvases. Another atlas of painted pages built in the queue can go the same way (`packPage`).
- New shader variants: warm them (`renderer.compileAsync`) rather than compiling on the first frame.
  A program once made is kept for the page's life (`pinPrograms` in `src/main.js`, `?pinprogs=0`; the night of 17 Dec
  2026, Martin's Xiaomi: "12 building" hitches in the first 30 s after a start): three.js let a program go with the last
  material that used it, and a phone that DRIVEs off to a lap let the garage's map squares go and made the ground's
  program, the heaviest, again 2 s into the drive.
  The common kinds of plain material (Lambert and Basic: a picture or none, colours on the corners, see-through, cut out,
  both sides, copies) are made ready behind the first bar as small never-drawn probes (`src/warmkinds.js`, `?warmkinds=0`;
  Martin, 17 Dec 2026: a Toomemägi lap with `?rich=1` had 10 hitches over 25 ms, 8 of the kinds first used out on the lap;
  1 after, 14 programs more at the start). A place that brings a new plain kind gets a line in `KINDS` there.
- The sun's shadow rests, it does not go (`rest` in `src/quality.js`; `?shadowrest=0` the old way; 22 Dec 2026, Martin: "a thorough
  performance, hitch, smoothness ... optimization in each city"). The players' own figures of four days: a computer froze for 1 s or more
  46 times in 100 visits at Rapla and 13 to 16 elsewhere, and half of all those freezes came at the two levels between which AUTO
  takes the sun's shadow off or puts it on. Off was the worse way: it comes to a machine that is already too slow, out on the road,
  and gave every surface in sight a new program (86 at the kart track's start, 5.2 s on a page whose programs are built one after
  another). Now a page that has the shadow in its programs keeps them: under the rung that has it the shadow's pass is not drawn and
  its strength is 0, on which three's own lines leave at once (`shadowIntensity`, a line at the head of `getShadow` in `src/main.js`): 0
  programs, 25 ms either way. And it is put on for the first time only in the garage or under GETTING READY, on computers too, as phones
  have it since 29 Nov (a computer that had room for it for half a minute starts its next visit with it). So whatever reads the sun's
  shadow picture asks `sunShade()` in `src/main.js`, not `renderer.shadowMap.enabled`: while the shadow rests its picture is an old one.
  `node tools/shadow-rest-test.mjs` (dev server, 40 s; `q=`, `touch`) holds 0 programs both ways, on a page whose graphics process is
  played by the test: each program takes its time and a question about one waits for the whole row, as on the computers that froze.
- Nothing asks for a program that is still being built (26 Dec 2026; the players' figures two days after the new look went live: 10 of Rapla's 18 freezes of a second and more
  on computers were "first use of shader physical", 3 to 10 s each, all on Windows, half a minute after DRIVE). Windows takes seconds over a long program, beside the page, and whoever
  asks about it before it is done, or draws with it, waits that long. So the warmer asks the browser first (`isBuilt` in `src/warm.js`), and what wears an unbuilt one waits unseen
  while the rest comes in, behind the bars and at a jump too; the own car keeps its simple body until the scan's programs are done (`glbbody.js`). For new code: a thing that takes
  another's place asks `warm.holding`; a long program that only some places have is made behind the first bar (`addKindProbe` in `src/warmkinds.js`, as the recipe houses'); a small one of
  a pass's own is made where the pass is made, not at its first drawing (`src/rays/canopy.js`), or it stands in the queue behind the long ones.
  `node tools/first-use-test.mjs [q=city=...] [jump=<spot>] [glb=1000]` (dev server, a minute) plays such a computer and allows no stop.
- Upright bars in a railing are one sheet, not shapes, in every city (29 Dec 2026, Martin, of Riga's windows: "some flickering"): bars of 14 mm a hand apart stand a pixel from one another as one looks along the
  street, so each frame hit others and dark stripes ran over them. `BARS` in `src/world/partkit.js` says where a unit's bars stand; the program goes over to their mean as they close up. A new railing in a house kit gets its line there.
- What a lower level keeps of the tracks' small pieces (`PIECE_FX` in `src/world/rpl/grassfx.js`, set in `applyFx`; the same day): LOW drew
  473 thousand triangles at KART's start where HIGH draws 592. The wood floor's ferns, bilberry and scrub at every city's laps are
  seven tenths and under half of themselves on the lower rungs (`thin` in `woodfloor.js`: a piece's plants stand in a mixed order,
  so fewer of them is a thinner floor, not a bare patch), as many fewer of the wrapped bundles and blocks are drawn fine
  (`wraps.js`), and a phone's tall grass thins too. A piece of copies that spans a whole place gets its own `boundingSphere`
  and `userData.within`, never `frustumCulled = false`: the wrapped wall was drawn, shadow and all, with the car 3 km away in the town.
  And a computer's bottom rungs draw fewer, bigger pieces (`WHOLE_FX`, the same file; 24 Dec 2026): no sun's shadow and no mirror there to draw a
  stretch of a street again, so a square's houses and lamps and the forged bridges and fences go whole, not by their parts in view, and
  the Blender street furniture stands within half its reach. Majoraadi's start on the lowest level: 174 pieces to 155.
- What each long freeze was, in the game's own words (Martin, 23 Dec 2026, of ten ideas: "2"; `frw` in `src/stats.js`, the card "What each
  long freeze was" on /stats): a freeze of 1 s and more says what the page was in (building and the job's name, drawing new shaders,
  the page outside the game, the graphics card) and what had happened in the 3 s before it. What may cause one and is not told yet
  says so with `stats.mark('in a few words')`, at most a handful of kinds. `node tools/freeze-names-test.mjs` (dev server) holds it.
- A full grid starts a little less sharp where the card has no room (the same list; `ahead` in `src/dynres.js`, `gridSharp` in
  `src/main.js`): 6, 12 or 20 others on the grid while it still stands, on a card already past six tenths of a refresh, and the frame goes to 90, 85 or 80 %
  before the lights, not in the first bend. The sharpness steps give it back as ever.
- The trees' long shadows round Rapla's two laps are one picture made once (the same list; `src/world/treeshade.js` what reads it,
  `src/world/rpl/clearshade.js` what makes it; `?treepic=0`): every tree's flat sheet looked at along the sun's way, 2048 px over 512 m (a phone's
  1024, 1.4 MB), behind the bar. A phone and the levels without the sun's shadow have the evening's shade on the track, the grass and the cars, and a computer
  past the 70 m of its shadow's box, with the dapple's contrast (the shade by itself hardly shows under that sky). Where the shadow is on and the trees cast into it
  the picture is silent. The ground's program has all of a card's 16 pictures in use: it took the place of the heat map's, which Rapla
  has none of. Another lap as compact in a wood can have it (its own middle and width in `createClearShade`) once a picture there is freed.
- The sharp ground's photos come no further than the place's haze shows them, in every city with a haze of its own (the same list; `setReach` in
  `src/world/terrain.js`; `?groundreach=0`): a computer fetched and held them to 560 m where Rapla's haze ends at 380 m and the towns' at 330. A tile
  whose nearest point is past nine tenths of it stays the far ground's picture. And a tile under the woods is packed at half size
  (`python3 tools/bake/wood-tiles.py <city folder> <laps>`, then `ortho-ktx2.mjs <ortho> --half`; `ortho.half` in the city's meta.json, Rapla's ten
  so far): crowns from above, a quarter of the file and of the card. Rapla's ground at the start and round a lap 13.5 to 9.5 MB.
- Far woods as one painted band were weighed and not built (the same list, "4"; 23 Dec 2026): with every far tree behind the third row taken away
  a Rapla frame lost 2 %, because the deepest rows are left out already. What the far trees cost is reading their pictures, so a view of a far tree with
  under a twentieth of a share is not read, and which way the leaves face only where there are leaves (`src/world/impostor.js`): 174 to 110 ms of a
  1,350 ms frame on the software card, every city.
- The tracks' tall grass ends at 32 m (a phone's 26), sinks into the ground over the last quarter of that and thins from 5 m (`THIN`, `END` in
  `src/world/rpl/tallgrass.js`; the same list, "7"): 58 to 42 ms of that frame, and nothing painted in its place, as the ground there looks the same. A tuft is
  16 bytes (`packcopies.js`): 9.8 to 2.1 MB at Rapla, 8.7 to 1.8 at Audru.
- A list of rows on the screen that comes or changes whole while somebody drives (`putRows` in `src/race/racemode.js`): rows that change side by side are
  written in one go, and nothing of it is measured in the frame that wrote it, `scrollTop` neither; a ResizeObserver told to look again (`unobserve`, `observe`)
  answers once the browser has laid the page out, before it paints (`seeOwn`). Thirty cars onto Rapla's grid: the page held for 21 ms before, 4 after.
  `node tools/crowd-hitch.cjs city=rapla n=30 secs=50 arrive=1 draw dry slowLink=40` (a minute and a half) has 30 drivers arrive one a second and their race
  start, and the perf check runs it (`arrival` in `tools/perf-budget.json`; the same list, "10").
- The other cities' garage pictures (0.7 MB) are fetched once the garage is up, not in the middle of the loading bar (`quietly` in
  `src/main.js`): what the start does not need waits for `#loading`'s end the same way.
- Graphics quality follows the frame rate (`src/quality.js`); new effects should follow the level
  (see `applyFx` in `src/main.js`). A computer gives up sharpness first (Martin, 15 Dec 2026: "whatever we can do to
  improve performance on older machines"): under its sharpest rung at full sharpness come the same at 92 and 85 %, and
  every rung under those is drawn at 85 % at most (`deviceLadder(caps, { soft: true })`). So an effect follows the
  rung's own `fx` (1, 0.6, 0.35), never its `dpr`. A phone's ladder is the one of before. The car's mirror on a computer
  stays on the rungs with the lighter shadow and none, at a half and a quarter of its rounds (`mirrorLite`). A change to
  the rungs carries the saved levels over (`softLevel`, the `/soft` ladder id; `node tools/quality-test.mjs`).
  A level picked by hand that ran well (20 s of driving with the frames keeping up and the card with room, `proof`) is
  where AUTO starts when it is picked after it, and AUTO leaves it only for slow frames, a busy card or card hitches,
  not for being a sharpest rung (`proven` in `createGovernor`; Martin, 19 Dec 2026: "switching to auto should reduce it
  only when some actual problems"). On a level picked by hand the governor is pinned and only judges.
  What lowers AUTO, reviewed with him the same evening ("Do 1 to 4"): the level the next visit starts on is lowered only
  when two visits in a row were held under it for two minutes (`keepLevel`); a card timed near its limit counts as slow
  only while the frames also miss (`gpuBusy`: the mirror and the sharpness steps answer a card at its limit with frames
  on time); a sharpest rung is held while the card stays under 75 % (`SHARP_HOLD`, 55 before); a rung that failed is
  barred 1, 4, then 15 minutes at most, never for the visit (`BAR_MAX`).

The check also runs at night when main changed in the last 24 h; results go to the `perf-reports` branch.

For the nightly run (and anyone reading its result):
- The JSON's `checks` list has every figure with its budget, in order: the history table is that list.
  Worth a line in the summary: the phone total at DRIVE and at the Raadi stage, and for both drives the times the game was busy
  for over 0.1 s and the longest such stretch, for the lap and the Raadi stage the times over 25 ms and the
  longest, and for the lap the megapixels sent to the graphics card. A figure with no budget ("not judged") is only shown.
- A memory figure over: the script lists the biggest canvas makers. A drive figure over: it lists what
  the page was busy with in those stretches, with file and function names (`node tools/freeze-profile.cjs
  route=centre` on a dev server gives the whole list). The drive figures vary from run to run (the
  longest stretch by 20 or 30 ms): when one is over by a little, run the check once more with `--force`
  before blaming a commit, and say so if the second run is inside.
- Run the check alone, with no other work going in the same session (a dev server, tests, a second check side by
  side): its timing figures and the phone's memory through the centre read higher on a busy machine (25 Nov: main
  read over on eight figures beside other work and inside on all of them alone). The check watches the rest of
  the machine and prints THE MACHINE WAS BUSY when other work took the processor meanwhile; such a run is no
  reason to blame a commit or to start a hunt: run it again alone with `--force`.
- The lap boards get a look the same night (26 Nov: two records driven in a car whose figures had been changed in
  the browser stood until a player wrote in). After the check, run `node tools/board-audit.mjs` (a few seconds; it
  only reads the live site): every record's drive through the car check again, a Raadi record through the stage's
  rules, the last three days' split times against the rest of that car's laps, what the server refused in the
  last 24 hours, and how much of the server's leeways (the lap clock, the race finish) ordinary play used. Put its `BOARDS` lines in the summary (one for each city's room since Tallinn's launch, 1 Dec), and each line under them when there are any. It decides
  nothing by itself: a lap it points at is for Martin to look at (`hold = 2` takes a lap off the board).
- Do not change `tools/perf-budget.cjs` or `tools/perf-budget.json` to make a figure pass. If the check
  itself seems to measure wrongly, say so and leave the decision to Martin.

## Ordinary office laptops (24 Dec 2026)
Martin: "A lot of people have regular work laptops. they might be older t440s lenovo even up to newer dells and HP's ... find 20 items that could be
optimized to increase the smoothness there, however also while thinkg of as much as the nice graphics as possible. However smooth playin gis nr 1
priority." Such a laptop has no graphics card, only a small chip inside its processor, and three kinds of it stand on office desks (`src/chips.js`; `?chip=old`,
`office` or `newer` makes a page think it has one): old (T440s, T450: two cores, at 1 GHz in a T440s once the chip draws too), office (T480, Latitude 7490, EliteBook 840 G5: UHD 620, twice
that), newer (Iris Xe, Ryzen: six times). On all of them the page's own work a frame is as short as the chip: three quarters of it is preparing the 200 to 700 pieces
drawn, whatever each holds. For every city:
- Fewer pieces, and nothing prepared that did not change, the same picture. A piece of copies that holds none now is left out by itself (`src/still.js`; `?empties=1`), and
  a thing whose place in the world is the last frame's sends no matrix (`?samespot=0`). Solid things are drawn program by program (`src/draworder.js`; `?draworder=0`): a
  change of program is what costs, so a new material is of a kind that is there already. Far parked cars are copies, one piece a kind (`?parkedcopies=0`); what a lower
  level keeps of the whole ones is `parked.detail` in `applyFx`. After a change to any of it: `node tools/fewer-pieces-test.mjs` (dev server).
- The first visit begins on a level the chip can hold (`firstRung`), not at the top; an old chip gets the lighter page at once (`OLD_CHIP` in `src/city.js`) unless this browser
  has held a level with the richer look, and MEDIUM or HIGH picked by hand is always given. What the name cannot say (battery, heat, one memory module) four views round
  the car say, drawn some twelve times more behind the bar with the card's timer on (`src/startweigh.js`; `?startweigh=0`, `=1`; not on a Mac). The level held
  is what the next visit starts on, after one visit.
- HIGH picked by hand is given whatever is known of the computer (30 Dec 2026; Martin: "force high does not put the game into the rich look"; `plainWhy` in `src/city.js`), and one that did badly (under 36 a second for a third of its
  driving, graphics lost, page dead) opens on AUTO the next time (`src/highword.js`; computers alone). The look comes with a page loaded anew, by LOAD THE FULL LOOK in the options, never by itself while somebody drives. A new rule
  that makes a page plainer or lighter lets HIGH by. `node tools/high-word-test.mjs`, `node tools/high-page-test.mjs`.
- A battery-saving browser (Chrome's Energy Saver, Edge's efficiency mode) hands out 20 to 30 frames a second whatever is drawn: `src/saver.js` finds that in the calm
  garage and AUTO gives up no graphics for it (`?saver=0`; `node tools/saver-test.mjs`). In a small chip's first minute AUTO asks for more room before it climbs: its boost is short.
- A laptop whose screen can be touched is a computer (`src/touch.js`, the one place that says so: `isTouch`, `TOUCH`; `?touch=1`, `0`; `node tools/touch-test.mjs`). Never tell a phone from a
  computer by `'ontouchstart' in window` or `maxTouchPoints` anywhere else.
- What a small chip reads less of, the picture the same to the eye: the ground's light form (`lightGround` in `src/world/terrain.js`; `?lightground=0`, `1`; a new line in the ground's program says
  whether the light form has it), and pictures read along a slant 2 or 4 times, not 8 (`ANISO` in `src/main.js`; `?aniso=N`). GRAPHICS HIGH has all of both. Under full
  sharpness the built-up picture sharpens more (`?lowcrisp=0`), at no cost.
- Building is a task of its own after the frame has handed its picture over (`buildStep`, `src/buildroom.js`; `?buildlast=0`; phones too since 26 Dec 2026), and takes what is left of the frame until the next, so
  `jobs.late()` comes earlier on a busy one: a queued build must stop in all its long loops, not count on 5 ms. What a build may still not do in one go: hand a long list to
  `world.addSolids` (`yield* world.addSolidsSteps(list)`), drape a long line (`drapeSteps`), lay a wall's or a bend's rows (`wallSteps`, `bentSteps`). Ground without its
  kerbs is `world.bareAt(x, z)` in a hot loop: `heightAt` less `kerbAt` looks every kerb up twice. A build that ran on past the next refresh is told with the frame it made
  late (`createOwed`), so a stop has its true name; what wants a frame's whole work reads `__game.lastFrame.all`. `node tools/buildroom-test.mjs`.
  And what draws the scene once more in a frame (the car's look round, the water's mirror) waits for a frame with room for it, 20 and 8 frames at most (`createTurn` there,
  `mirrorRoom` in `src/main.js`; `?mirrorroom=0`): a look is 8 ms on such a page and was in two of five late frames. Something new of that kind takes a turn the same way.
- A map square's roads and mask are painted by the worker on the lighter page too (`SQUARE_WORKER`).
- What the player's own car still needs once its scan is there (its contact shading, its wheel wells) is worked out while its programs are being built, before the scan is shown (`put` in `src/cars/models/glbbody.js`; 30 Dec 2026, Martin's
  T440s in Toomemägi's first corner: "a few very long hitches", 133 and 100 ms of "scanned car body"): Windows builds them for longer than DRIVE's bar waits, and whatever comes after that wait is done on the road.
  The garage says in small words over DRIVE that the graphics are turned well down there (`src/garagemap/lownote.js`; `?lownote=1`): computers alone, never for LOW picked by hand.
- /stats tells computers apart by the kind of chip (never its name): the fold "Office laptops and other computers". Read it before guessing what such a laptop does.
- Checks: `node tools/freeze-profile.cjs route=centre laptop` (an office chip's page, 30 frames a second, every frame prepared whole; a part of the perf check,
  `laptop` in its budgets) and `slow=5` (the old one). 4.5 km through Tartu's centre before all this and after, three pairs as the test machine slowed down through that day: busy for
  over 33 ms 390 times and 45 (the mean of two), 533 and 118, 829 and 117; over 50 ms 23 and 4, 47 and 8, 69 and 9. The old one over 50 ms 174 and 2, the longest 143 and 57 ms. So compare two versions
  side by side, never with a figure of another hour.
  Since 25 Dec 2026 the page is slowed to one laptop's pace, not by a fixed 2.5 (`tools/pace.cjs`: a fixed piece of work beside the drive says how fast the rented test machine is just
  then; the same game was over 33 ms 128 to 1,696 times within an hour before, 31 to 111 since), and the perf check drives it a second time before it says over. `TARGET` there belongs
  to the drive's limits: after a change to either, `node tools/pace-test.cjs` (dev server, alone on the machine, some 10 minutes) holds that today's game is inside, on a slower machine
  too, and that a slower game is over.
- Weighed and not done: the finish's passes one by one (none stands out), the HUD's repaints, shared materials (a program's change costs, not a material's), the sound graph.

## The look on slower machines (28 Dec 2026)
Martin: "try to think of 10 things on slower machines. iphones 13, older office laptops, weaker android phones. which would make the rich look realism come into effect in lower levels too?", "they could not take more
resources, even better if they take less"; of the ten "i think all are good ideas. only is it possible to elave out riga currenlty". So none of this in Riga until he says so (`!RIGA`, one word to take out each time).
- An office laptop, an old chip, two cores or LOW saved get the look's light form (`LEAN` in `src/city.js`; `?lean=0` the plain page; `?chip=office&realplain=1` with `kvissuroam.gfx` low tries it in a test browser),
  not the wholly plain page: its colours, haze, sky, evening light, real-looking crowns and stony tarmac, for what the plain page cost (six cities, 0.9 to 1.1 of it). The page that lost its graphics or has 4 GB stays plain.
  A new part of the look is left out there unless it costs nothing: what is under `RICH_LOOK` alone comes along by itself, so weigh it with `?chip=office` first and write `!LEAN` where it is dear.
- There the finish is a short program of its own (`leanM` in `src/look.js`: grade and haze, no glow, no edge smoothing), the trees do their tone by one line (`TONE_LEAN` in `realtrees.js`), and the tarmac's stones and wear are one picture mixed
  ahead (`tarmac()` in `src/world/asphalt.js`, `uTar` in terrain.js; `?tar=0`): one read in the place of the noise's.
- Its leafy trees (the painted ones: that page has none of the new kinds, nor what is done for them) take their light at the leaves' corners and read their picture plainly (`LEAF_LIGHT` in `src/world/realtrees.js`; `?leaflight=0`;
  29 Dec 2026, Martin: "some novel ideas to keep almost the same look but with nice savings"): 14 to 18 % of a frame under Tartu's park trees, less in an open street, the same picture but for slightly softer leaves. Weighed there and left out: the picture
  built up over several frames (15 % for half the road's fine detail while driving), the own car drawn first, leafy trees nearer, trees in fewer pieces (nothing). The ground and other pictures read plainly would be another tenth, but blur at a slant.
- That light form has the shade of its trees and houses on the ground, the cars and the grass (`LEAN_SHADE` in `src/city.js`, `src/cities/leanshade.js`; `?leanshade=0`): the crowns' one picture of the new sun rays
  (`src/rays/canopy.js`), without rays in the air, for 1 to 3 % of a frame. Before, a page without the sun's own shadow stood in full sun under its trees.
- A phone's bottom rungs take the ground's light form too (`FINE` in `applyFx`): 5 to 14 % of a frame there, the same picture. Not Riga's.

- Where no round of the car's look round is drawn (every phone's low rungs, that light form) the paint mirrors what stands round the car all the same (`src/skyline.js`; `?skyline=0`): how high trees and roofs reach in 48
  ways is asked every 20 m, a few ways a frame, and the environment's levels are written anew from it, one a frame, faded in. No drawing of the scene; 12 MB on an office laptop's card, nothing more held on a phone.
- And there the damp picture of Rapla's laps and Audru's is painted into the light ground (`LEAN_DAMP` in terrain.js; `?leandamp=0`): puddles and damp tarmac that mirror that same environment, no measurable cost. No other city has it.
- Where the corner shade's pass and the lamps' own light (`src/lamplight.js`) are not drawn, the houses' program does a little of both (`src/world/lowlight.js`; `?lowcorner=0`, `?lowlamps=0`): a broad shade at a wall's foot, on
  the ground beside it out of the ground's mask, and the nearest six lamps on the recipe houses' walls. No measurable cost, no picture, program or drawing. It shows under the northern lights, hardly in Estonia's bright evenings.
- Every page without the new look's sky has its own world's by its colours alone (`src/sky/plainsky.js`; `?plainsky=0`; 30 Dec 2026; before, a light page in Finland stood under Estonia's pink evening): lines in the one sky's
  program, worked out from the style in the city's `SKY_FIRST`, no picture, for what the old sky cost. What changes slowly over it is worked out at the sphere's corners: in the pixel it was twice as dear. A new city whose sky is
  not Estonia's hands over `plainSky` beside `SKY_FIRST` and gets its line in `OWN` of `plain-start-test.mjs`.
- Weighed and not built: one painted sky (the sky is 2 % of a frame), far streets as one piece (houses 3 to 6 %), sheets of sun rays on the laptops' page (they stood as torn patches before the crowns; phones have the real rays on every level).
  To judge an on and off pair here, wait 4 s after the switch: the picture built up over several frames still shows the one before.

## The richer look, tried in Rapla (14 Dec 2026)
Martin, after a browser demo of a foggy mountain road that ran smoothly on his iPhone 13: "some parts perhaps worth trying
in rapla, especially the ones which actually might have some positive effect as things are not that well visible far away".
Four things, in Rapla only until he says where next; `?rich=0` shows a page without all of it, each has its own switch.
The same afternoon, after an hour with it ("yes it already looks nicer! ... can the effects be even made stronger? ... in
a tunnel there is also quite a bit of reflection on the road ... is there also motion blur, and would it help?"): the
finish stronger, the haze nearer, the streaks of speed, the dry tarmac's gloss, and sliders to try all of it with.
- The picture's finish (`src/look.js`; `?look=0`, and `?look=1` tries it in any city): a soft glow and a colour grade in one
  pass over the screen. The frame is drawn into a picture of its own and that pass puts it on the screen; the glow is five
  passes over pictures of a sixteenth of the screen and less. Rules that keep it free of hitches:
  - That picture is marked `isXRRenderTarget`, so three.js draws into it with the very programs made ready for the screen.
    Never draw the scene into a plain render target while somebody drives: every material would get a second program at
    its first drawing there, a hitch each. `renderer.info.programs` with the finish on is the count without it plus six (the fifth is the lens's one pixel, below, the sixth the light added worked out small).
  - This machine never draws as his computers do: it draws in software, and the game gives software drawing no edge
    smoothing. Minutes after the finish went out his desktop showed the HUD over a black frame ("whoopsie, black
    screen"): with edge smoothing the frame's picture had a buffer of one format and a texture of another, which a
    graphics card refuses to resolve (`frame.texture.internalFormat = 'RGBA8'` holds them alike). After any change to
    the finish, to a render target or to how the scene reaches the screen: `node tools/look-test.mjs` (dev server, 5
    minutes), which draws each path (`?aatest` gives this machine edge smoothing; plain; a phone; another city; the
    sliders) and looks at what came out.
  - The scene goes to the screen through `drawScene()` in `src/main.js`, also for a still picture taken of it.
  - A frame of over 2.6 megapixels (a 1440p or 4K screen in fullscreen) has two samples of edge smoothing, not four
    (`BIG_FRAME` in `src/look.js`; `?aa4=1` four): at 2560 x 1440 the four held 117 MB on the card and were all read back
    each frame to be brought together, for steps a pixel of a fine screen wide.
  - The finish smooths the edges the frame's own edge smoothing leaves stepped (`smoothEdge` in `src/look.js`, FXAA 3.11's
    way; Martin, 17 Dec 2026, of the cars' mirrors, roof rails and roofs against the ground: "a bit less stepped"; `?fxaa=0`
    without, `__game.look.aa` to compare): a phone has no samples, a frame over `BIG_FRAME` two, and a stretched frame
    (`dynres`, the hold, a phone's `up`) its steps stretched. Five reads a pixel where nothing jumps, up to some 25 on an
    edge (a tenth of a frame at Rapla); on an edge the smoothed read stands, not the stretch's sharpening. No program more.
  - A new screen effect is a few lines in the finish's one pass (`FINISH`), not a pass of its own, and it follows the
    graphics level in `applyFx` as the glow does (off under 0.9 of full sharpness; the grade stays, or the colours would
    jump as the level changes).
  - The grade keeps the pastel evening (a gentle curve, shadows to violet, lights to peach, the leaves' raw green calmed):
    a place's own grade is a line in `LOOKS`, tried in the console with `__game.look.set({ glow: 0.8 })`.
  - The streaks of speed are such lines (`blur` in `LOOKS`, `lookFlow` in `src/main.js`): what is near the screen's
    edges is drawn out along the line it moves on, away from the point the picture streams out of, the car kept sharp.
    Six more reads of the frame where there is a streak and none standing still; nothing is known of how far a thing
    is (a picture of depths would be a second drawing of the scene), so the streaks are only for a camera that goes
    the way it looks: none from the side views, from high over the car (the C view), while the view comes down to the
    car or under GETTING READY, and a quarter at the level of the horizon, where what is seen is far. At the screen's
    left and right edges what passes is mostly near, so there the horizon's level keeps seven tenths and the streak
    grows with speed, 1.9 times at 100 km/h and 2.4 from 130 (`uFlowSide`; Martin, 19 Dec 2026: "increase the effect
    on the near objects on the left and right that pass by quickly at higher speed. a general change"). They go with the
    glow's rungs. What they cost a phone's card is not known either: `?set=blur:0` is the page without.
  - The lens blur (the look's `dof`, LENS BLUR, 0 as it stands; `?dofshow=1` shows the distances; Martin, 15 Dec 2026:
    "car in focus (perhaps just slightly getting blurry reaching the front of the car), and then more farther away out
    of focus and on edges"): how near each surface is goes into the frame's alpha through three.js's own fog lines in
    every material that is not see-through (`DOF` in `src/look.js`, one shared plain object as `FOG_PATCH` is: a
    THREE.Vector2 would be copied into each material), only while the frame is drawn with the blur on; the sky writes
    0 and the frame is cleared to 0. Near is the high end, so a material without fog only ever reads nearer and sharper.
    What is blended over the frame (the lamps' rays, glows, haze sheets) leaves the alpha as the surface behind wrote it,
    so the wood behind a lamp's ray blurs as the wood beside it (he, 16 Dec: "if light is falling, then it blocks the
    blur of the background"): while the frame is drawn with the blur on, `state.setMaterial` is wrapped in `createLook`
    and gives a blended material alpha factors 0 and 1 for that call (blending is state, no program). The ground reads
    nearer than it is past the car (the look's `droad`, ROAD KEPT SHARPER, 2: `DOF.z` 1 + it, `DOF.w` the metres in
    focus; `DOF_GROUND` in the ground's program), so the road and its line ahead stay sharper than the trees at their
    distance (he: "the road in front ... should get less blur, as it indeed hinders the track and ideal line look"). The finish blends towards a quarter and an eighth soft copy (two
    small passes, only with the slider over 0) by how far a pixel stands behind the car, so a wall beside the car stays
    sharp. Nothing else may write or read the frame's alpha. No program is added; it goes with the glow's rungs.
    Its character (he, 16 Dec: famous lenses' blur "with its own character"): `lenstype` 0 creamy, 1 the Helios 44's
    swirl (the soft copies read along circles round the frame's middle), 2 the Trioplan's soap bubbles (the glow's
    bright parts read on a ring as wide as the blur, eight reads); `btone` BLUR DARKER (as an apodization lens; no
    milky side, he: "not needed"); its shape round the car (he, 19 Dec 2026, with LENS BLUR at 2: "a fairly strong horizontal
    line in the horizon where it changes ... remove the effect abit from ahead of the car (with a very sublte arc type
    transition) ... on letf and right and a bit behind ... emphasize it more"): an arch of the frame over the car and the road
    ahead takes `dahead` AHEAD KEPT SHARPER (0.6) off the blur over a wide soft edge, and outside it, below the horizon,
    `dside` SIDES BLURRED MORE (0.5) adds to it (`arch` in the finish; no read more); `bgrain` BLUR GRAIN (grain where it blurs: "add a bit of ... grain back to it"; in cells of 3 and 7 pixels since
    16 Dec, he: "can the grain be a bit coarser?").
  - The sun's shafts through the trees and a lens's streak across the brightest lights are such lines too (`shaft`,
    `lens` in `LOOKS`; `lookSun` in `src/main.js` says where the sun is in the frame): ten reads of the glow's small
    picture along the line to the sun, and ten to the sides, none of the frame itself; only for a camera facing the
    sun, not over the car, and with the glow's rungs. An even pattern sets the reads off, the same in every frame
    (a changing one sparkled).
    Since 20 Dec 2026 the light the shafts, the streak and the fog round the sun add is worked out once in a pass of its
    own at a quarter of the frame's width and height (`LIGHT` in `src/look.js`, only while one of them is on; an outside
    review: twenty reads at every pixel of small pictures) and the finish reads it once (`LIGHT_SMALL`); kept as the square
    root of a quarter of the light, so faint light keeps its steps in eight bits. `?lightpass=0` the old way. A new light
    of that kind read from the glow's pictures goes in that pass.
    What sets the reads off there is four beginnings over 2 x 2 pixels, which the finish brings together whole with four
    reads half a pixel apart (Martin, 23 Dec 2026, of the KART start on a big screen: "it has this honeycomb or fish skin
    features/look"): the pattern of before, made for a pass at the frame's own size, was dark spots of four pixels in a
    slanted lattice once stretched, plain on a dark arch or a rear window. So a pass drawn smaller than the frame never
    takes such a pattern without its whole tile being averaged where it is read.
  - The lens shuts down for an open sun (`LENS`, `tLens`; he, 15 Dec: "when the sun is fully in front then the through
    the woods effect is awesome. however if there is no obstruction, perhaps try to tone it down", then "in some sort
    of a transition as well like a camera lens would react ... less light is being let in"): one pass more over ONE
    pixel, which reads the bright parts' picture at five places round the sun (how much of the disc is open) and moves
    a kept value towards it at an even pace, shut in 1.2 s and open again in 2.5. The finish reads that pixel: the
    shafts a fifth, the fog's light round the sun a third and the glow a little over half while shut, and the whole
    frame as a camera's exposure goes (he, an hour on: "it can light up as it would like a real camera shutter and then
    transition to darker ... when driving toward it, the roundness is fairly pronounced"): up to a fifth brighter while
    the open sun is in the frame and the lens has not yet shut (the pixel's green keeps how far it is to shut), a sixth
    darker once it has (a fifth for a frame full of light), shut in 1.5 s. The fog's light round the sun is wider and flatter, and the shafts no longer
    stop in a ring round the car (half of them over it, fading in over its width twice and more). What shuts it is
    how much light the camera takes in, not the open disc alone (he, that afternoon: "when full on and sides have
    forest, then the sun is still very bright. however in the start of rapla ... it darkens it too much as the sun is
    not that bright there"): the shafts the finish will add from what is bright in a wider ring round the sun (by the
    look's `shaft` and `mist`, cut as the open disc cuts them) and a little of the bright parts over the whole frame,
    25 reads of the small picture. The open disc by itself (the pixel's blue) takes the shafts down to a fifth and the
    glow and the fog's light round it by seven tenths of the shut amounts, without darkening the frame, so a sun through
    the crowns keeps its shafts under a darker frame and a low open sun leaves the frame as it is. An open sun low in
    the frame, in the haze at a street's end, shuts it a third of the way (he: the town's streets towards the sun "just
    a tad darker", the start straight's sun over the trees as it was). An open sun over a frame bright all over (open ground and sky, nothing before
    them: the Audru start straight) shuts it four fifths of the way, eased in the pixel's alpha, and the frame under the sun
    (the road, the car, the walls) loses two thirds of the glow and the light added there (he, 15 Dec: "come down with the
    shutter a bit more? let it not affect all the lower areas", then "this change should be general"; the lens stood a fifth
    shut there). What says so is the sky's band across the frame's top, four reads: bright all across only where nothing stands before an open
    sky (Audru 0.53; Rapla's grid 0.39 under its gantry, its hairpin 0.33). The whole frame's mean said so at first and shut
    Rapla's grid a third, where he wants it no darker. A fifth program, made
    ready with the rest. No slider yet. A value that is to change over time in the finish is kept this way, in a
    pixel, never read back to the page.
  - A phone draws the frame a quarter less sharp than its level asks and the finish stretches it (`canvasDpr` in
    `src/main.js`; `?lookdown=1` the frame as sharp as the level): the scene's drawing saved is about what the pass costs.
    No frame rate can be measured without a graphics card: what the pass costs a real phone is read in the options
    window's card time, with `?look=0` and without.
- A place's own haze (`HAZE` in `src/main.js`; `?haze=0`): 12 to 420 m at the kart track in its clearing, 120 m to 1.4 km in
  the town (since 15 Dec the town has the track's own, `HAZE.town`; `?townhaze=0` the long one), thinner for a camera high over the ground (the menu's drone). The map loads no further than the haze's end
  (`loadR`), and what lies wholly behind it is not drawn. A new place with long views keeps the game's own haze; one
  shut in by woods or walls gets its own, and `HAZE` becomes a list then.
- Fuller crowns (`RICH` in `src/world/realtrees.js`; `?crowns=0`): the same tree models and pictures, shaded by the height
  in the tree, each tree its own green from where it stands, the low sun coming through gold. Nothing built or held. And a
  crown is boughs with air between them: gaps the sky shows through and shade round each gap, from three sines of the
  place in the tree in the trees' own program (no picture, no new program), and the leaves near the stem darker.
  A far tree's flat picture also keeps how near each bough stood to the eye that took it, in the half of its cover
  that nothing used (0.5 the far side, 1 the near side: `snapshot`), and the flat tree is shaded by it, so a far
  crown has a body at no memory.
  The pine there is painted as a pine (`pineBough`; he: "can the trees really be a level up"): on a card of 3 m a
  needle is five pixels, so its boughs fork twice and carry small round bursts of short needles, and its crown is
  fewer cards in plates with the orange limbs showing (fewer triangles than before). The gaps in a crown are finer,
  and lit leaves stand out from shaded ones (`lift` a species). Looked at in `tools/treelab.html` one species at a time.
  The spruce the same way (`spruceSpray`; `?spray=0` the old bough): twigs that hang from the bough like a curtain,
  each forking once, with needles of two or three pixels over a dark body, where it was a feather of long needles.
  The free photo sets looked at for this (ambientcg, CC0) hold single leaves and bark, no whole boughs: a leaf is
  five pixels on a card, so a photographed leaf shows nothing a painted one does not. A bough's photo would.
  And the crowns' light (he, that evening: "if moving towards the edges more light comes through the tree. Also more
  inside there might be some parts or patches with less leaves ... a touch of late summer early autumn where the
  leaves are starting to catch just a touch of colour"): the gaps open wider towards a crown's edge and in a few
  broad thin patches, the sun through the leaves is stronger at the edge, and the broadleaves have the first gold in
  patches, more on one tree than on its neighbour (`autumn` a species, none on the conifers; `?autumn=0`). Lines in
  the trees' own program, as the gaps are.
- Spruces grown in a wood and far trees lit from every side (Martin, 15 Dec 2026, the greenery proposal: "extra light, but
  extra realistic", "lets go for 1-4 in batches"). `WOOD_GROWN` in `src/world/realtrees.js` (`?woodform=0`): a spruce's
  green starts by how deep in the wood it stands (its tier: the edge rows two in five green to the ground, the rest from
  a fifth of their height, deeper ones from a third), with dry stubs under it and moss at every stem's foot; one model,
  its whorls and stubs marked in a `wood` attribute, the tree program hides what a tree of that depth lacks. And
  `IMPOSTORS` (`src/world/impostor.js`; `?imp=0` the flat pictures; computers on every page with the richer look since 17 Dec
  2026, the night's ideas: a Tartu page 10 to 18 % fewer triangles a frame at Toomemägi, Raadi and a park street, the
  picture the same to the eye): each species is baked at the
  page's start into 8 x 8 views (colour 768 px, normals 384, about 4 MB a species on the card), and a far tree is one
  quad showing the three views nearest the camera's way, the nearest leading, lit by the sun from the normals; the
  leafy trees give way at 90 m (`IMP_LEAFY`, `?impleafy=` to try another), the deepest rows drawn as far as before.
  The views' tone under the haze differs from the flat pictures' by the sun's side (lit side paler, the far side darker).
  And the spruce's four cards are photographed sprays (`photoSpray`, `?photo=0` the painted ones): ambientCG's LeafSet019
  (CC0, `public/data/rpl/spruce-sprays.webp`) loaded with the module and laid along the cards in the same 1024 x 512
  picture if it is there when the pictures are painted at the start, else the painted sprays; never painted again.
- The track's woods as a wood is (`woodTree` in `src/world/scenery.js`; `?woods=0`): the bake made those trees up
  with crowns a third as wide as such trees have, which squeezed every model to a column and made two in five
  broadleaves a poplar. Each record gets the width its kind has for its height and an Estonian wood's mix (pine and
  spruce half and half; birch, a full round crown, a few oaks), changed in place when its map square's trees are made,
  so the leafy tree, its flat picture and its stem agree. No new models or pictures; 2 to 5 % more triangles in a
  frame. A new wood of made-up trees (`SYNTH_TREES` in the bake) wants the same, or better widths in
  `tools/bake/synth_trees.py` before its bake.
- Undergrowth round the track (`src/world/rpl/undergrowth.js`; `?undergrowth=0`): shrubs at the feet of the trees within
  75 m of the lap, one model (the map's leafy lump, 12 triangles) drawn as copies in one piece, and young spruces and
  birches between the stems within 55 m (526 of them: a species' flat picture as two crossed sheets, 6 triangles,
  `sapling` in `src/world/realtrees.js`). A new track in a wood gets
  the same from that file, not plants of its own.
  Since 16 Dec the shrubs are a wood's floor (`src/world/rpl/woodfloor.js`; `?woodfloor=0` the shrubs; Martin: "it
  also should not be an even look over 100m ... real life randomness and variety", then "make a review before
  implementing regarding the real-lifeness of the plants"): within 75 m of either lap (55 on a phone, a plant every
  2.2 m there for 1.3), communities from three noises (what grows, whether it grows, long stretches with a handful):
  bilberry as sprigs of stems and small leaves (three crossed sheets and one over them, 8 triangles), ferns of eight
  fronds arching from a bare stalk (64), scrub with its first yellows (the leafy bush), fallen logs (24). One piece a
  kind a 64 m square with `userData.within` (60 to 120 m, a phone's two thirds of that), out of the mirror's looks,
  in their own colours (the pastel pass took the logs to white). And the floor under them in the ground's program
  (`WOOD` in `src/world/terrain.js`): needle litter, a few leaves, frayed moss and twigs, 512 px over 4 m, in the
  litter's own colours at the air photo's shade (the photo under the crowns is violet-blue, and multiplied by it the
  litter read lilac), fading out by 95 m. The review's pictures are in the project's greenery-proposal folder.
  And the floor goes on over the open ground out to the track (Martin, 16 Dec 2026: "any chance this could be extended all
  the way to the track? just the bottom part and everything that sits ontop of it except plants and bushes and larger
  items? taking into account all the real shade"): the mask's green, worked out when the floor is built, is the litter
  over the open ground within the plants' reach of the lap, whole at the wood's edge and half by the track, the grass's
  own colour showing through more there (at Pirita only within 30 m of a wood, `openNear`: the lap runs past gardens);
  the tarmac, the gravel and a deck keep none, the blades stand over it. The look's `wfloor` (FLOOR TO THE TRACK, 1; 0
  the floor in the woods alone). A uniform and the mask's second channel: no picture or program more.
  And the edges between grass, gravel and tarmac blended, every page with the richer look (`EDGES` in `src/world/terrain.js`;
  `?edges=0`; Martin, 17 Dec 2026, at Pirita-Kose: grass feeding into the tarmac "a touch longer", the litter on it "without
  the grass itself", the grass reaching onto the gravel, "sand and stones fall over the tarmac line and get less and less",
  and no grass "between the gravel and tarmac"): one read of the road picture at a mipmap level some 2.4 m across, one at
  1.2 m, and for points near gravel the slope of the second and two reads of the picture itself, one towards the tarmac and
  one away: tarmac one way and gravel the other is a gap (gravel laid there), gravel towards the tarmac and grass the other
  way is tarmac outside a strip of gravel (gravel there too, no gloss). Then tufts of the grass's side over the gravel's
  edge with the wood floor's litter, sand drifts and the gravel picture's own stones over the tarmac thinning into it, and
  on tarmac with no gravel by it the grass and the litter over its last half metre. Nothing past 95 m or along a kerbed
  street. Lines in the ground's program behind a define: no program, picture or piece more. Screen-space differences
  (`dFdx`) of the blurred read were tried for the side and drew blocks the size of its texels.
  Hämeenlinna has sharp edges instead (`SHARP_EDGE`; `?sharpedge=0`; Martin, 26 Dec 2026, of Ahvenisto: "some fuzzyness near the road edges"): the tufts take the air
  photo's colour, and where that is pale old tarmac or concrete beside a track they are a pale mist a metre wide. A new track on such ground wants it too.
  Majoraadi's start is the exception (he, the same day: "make an exceptiont majoraadi start on the gravel to asphalt
  thing ... make this part a bit less severe"): its tarmac is a strip of some 3 m with gravel paths on both sides, so the
  2.4 m read was gravel across all of it and sand covered the whole road; round the stage's points 0 to 35 the spill is
  read from the 1.2 m level and kept to a third (`EDGE_CALM` in `src/world/terrain.js`, a constant of the one program on a
  Tartu page). A narrow road between gravel elsewhere wants the same.
- The air photo's own tree shadows lifted round the tracks (`python3 tools/race/rapla-shadows.py`, once, in the tiles; he,
  16 Dec 2026: "the bottom layer picture has the tree shades as dark patches on the ground ... fairly pronounced"): the
  photo was flown at midday, so the woods threw dark bands north of every edge onto the clearing, the paddock and the
  gravel, and the game's own sun casts its shadows another way. Within 220 m of either lap, open ground (told from the
  crowns by the photo's roughness) darker and bluer than the lit ground round it is given back nine tenths of the sun's
  light it lacks, one figure a channel read across the shadows' own edges on grass (lit over shade 3.6, 3.2, 1.4:
  taking the colours round a place mixed lit tarmac with shaded grass and the grass went grey; lifting each shadow by
  its own colour went teal). Nothing at run time; then `ortho-ktx2.mjs` packs the 15 tiles again (the same 4 MB) and
  `rapla-grass-colours.py` takes the blades' colours from the lifted ground. It notes itself in meta.json (`deshadow`)
  and refuses a second run. After a re-fetch of the ortho: after `tone_blocks.py` and `rapla-grass.py`.
- The dry tarmac's gloss (`SHEEN` in `src/world/terrain.js`; `?sheen=0`): he wants the roads dry, and dry tarmac seen
  flat along it still throws light back. More of the sky's sheen than every city has, and the low sun's streak down
  the road towards it, cut by the trees' shadows (the sun's light that arrived is read back from what the surface was
  lit with: no second look into the shadow's picture). Lines in the ground's own program behind a define, so a page
  has one ground program as before. No mirror pictures of the surroundings in the road: that is a wet road's.
- The car's paint and glass mirror the place (`src/reflect.js`; `?reflect=0` the sky alone, `?reflect=1` on any rung at
  full sharpness; he, of the demo: "noticed also that the car has reflections too. however they are made to update with lower fps
  than the actual world"). A look round from the car, five pictures of 512 pixels, one a frame, written over the sky's
  picture in the one environment every material reads; six frames a round, ten a second (he: "10 on computer ... 6 on phones"; since 26 Dec 2026 15 frames a round, one small thing each: "One small thing a frame" above). Since 15 Dec a computer goes four rounds a second, its looks drawn at half size (a quarter of the pixels; `?mirrorfull=1` the sharp ones, half size only over 80 km/h; he: "even in full mode it does not need to be that good"), and the paint and the standing water fade from the round before to the new one over each round (`ENV_FADE` in `src/reflect.js`: the picture shown before the last change is the third picture, `rest`, untouched for a round; the programs read both, nothing is written for it; `?mirrorfade=0` ten rounds and no fade; every part of a car fades whatever its roughness, the soft light read from the environment's last level too, and the parked cars, Audru's kerbs and the puddles' soft level with it: he, 16 Dec, "some parts of the car mirror (in enyaq case the front part of the roof) does not have the fade"; a material with a hook of its own that reads the environment calls `fadeInto`), and the look straight up is drawn every third round (`lazyUp`, `?lazyup=0`): his Mac in fullscreen stuttered with the far trees, the mirror and the wet ground on, smooth with all three off. Desktops on the levels with the full
  shadow (`fxReflect` in `applyFx`); phones since the same evening (he: "Car reflections on phone?") a lighter one,
  `REFLECT_PHONE`: pictures of 256 pixels, three looks in five frames, a thinner scene (`REFLECT_THIN_PHONE`), on the
  rungs with the phone's shadow, which a phone only climbs to in the garage or under GETTING READY. What keeps it free of hitches and light:
  - On a rung without the look round the paint keeps its gloss (Martin, 17 Dec 2026: "is it possible to at least give
    full glossy look on all levels? ... as soon as it goes of it is somewhat matte again"; `offGloss` in
    `src/reflect.js`, `?offgloss=0` the old way): the sky's picture is written with the same `mirror` as the look round's
    levels (it was 1, half as strong), with a made-up ragged line of woods over its horizon and lit ground under it,
    softer in each blurred level, the last level (the scene's soft light) the sky's own. Written once when the mirror
    goes off and when `mirror` changes: no program, picture or drawing a frame more.
    And on a rung without the sun's shadow the clear coat mirrors 1.7 times as much and the sun's own light on coated
    paint is a third less (he, the same day: "yep, the boost would help"; `CAR_LIFT` in `src/reflect.js`, set in
    `applyFx`, read in carFacing's lines; `?carlift=0` without, `?carlift=1.4` another figure): with no shadow the car
    stands in full sun everywhere, which lit dark paint warm brown over its mirror. One shared uniform, no program more.
  - The looks' stepped edges are evened as they are written down (`evened`, `calmed` in `src/reflect.js`; `?mirroreven=0`; Martin,
    23 Dec 2026, of the start gantry's light tubes in the Murcielago's lid: "anything to be doen with this sawtooth ligth
    mirror?"): a look has no edge smoothing, and a flat lid shows one of its pixels some ten of the screen's wide. Each face
    is written once more at its own 256 pixels, averaged along its edges and hardly across them, and the two sharp levels are read from that: a
    round's writes 84 to 102 ms on the software card, where a frame is some 800 and a round takes 15 frames or more; no program and no
    drawing of the scene more, 1.5 MB on a computer's card. Never in the paint's own program, which every pixel of a car
    runs. A look's sky is a hole and its colours come times their cover, so whatever averages a look's pixels counts each by its cover: squared without it,
    every cloud and crown had white crumbs along its edge (2 Jan 2027, Martin: "check also the edges of the clouds"). Not a phone: its sharp levels are half as fine, and the teeth there are those levels' own pixels.
  - A car that stands still begins no new round until it has gone 0.3 m, or two seconds have passed (16 Dec 2026, the
    night's optimizations: `STILL_EVERY` in `src/reflect.js`): at the grid, the garage's door or a stop the round's
    drawings went on four times a second for the same picture.
  - The pictures are marked as the frame's own is, and a look draws only what the frame itself has drawn before
    (`userData.seen`, set by `src/still.js` while `haze.marks` is on): a thing first drawn in a look would get its
    program made there.
  - A look is thinned (`haze.aside`, `REFLECT_THIN` in `src/main.js`): every tree its flat picture, the sharp ground
    within 25 m, nothing with `userData.within`, nothing small from there. About 115 thousand triangles in 40 to 50
    pieces. Something new of many triangles round a track says what it is in a look: `haze.inAside(it, false)` leaves
    it out (the undergrowth, the tyre piles, the skid marks), and a simple stand-in sharing its places is shown there
    alone with `haze.inAside(standIn, true)` (`standIn` in `src/world/rpl/wraps.js`: the wrapped wall, 60 triangles a
    block for 1680).
  - How strongly the paint shows it is the look's `mirror` (2; a clear coat gives back a twenty-fifth of what is
    before it, and at 1 the wood could hardly be told). The clear coat is to be sharp (he: "a matte/blurred element
    currently to it ... more pristine surface"): three.js reads a coat of roughness 0.05 half way between the
    environment's first two levels, so those two are the look round and its half-size copy unblurred, the pictures
    are 512 pixels on a page with reflections (256 elsewhere and on phones; about 30 MB on the card), and `mirror`
    is given whole to those two levels only, under half to the blurred ones. How much of it a surface takes goes by the way
    it faces on the car (`carFacing` in `src/reflect.js`, lines in three.js's own chunks behind PHYSICAL, no new
    program; `?facing=0` all alike; Martin, 14 Dec: the side windows "around 75% of the roof", the boot lid and tail
    lamps "quite a bit more"): the leaning flanks above the waist 0.75, what faces back 3 times. The rear window, seen nearly head on from the chase camera
    where a clear coat gives back least, 1.667 times more on top (5 times in all with the back's 3) (he, the next morning: "the rear glass ... does not reflect
    much? the side ones seem to have a more drastic effect"; 8 at first, and the Subaru's window then read as its blue paint:
    "reduce on all cars the rear window mirroring to at least half", then 3.5, "around 30% more", and that evening "between 3 and 7 ... make it 5x"), and the back's bottom 30 cm three tenths, fading to all of it
    above (he: "remove a bit the mirror reflectioning from the rear bumpers ... bottom 30cm or so"). And some kinds take half of
    all that on their whole back end, the rear window with it (`CAR_BACK` in `src/cars/carback.js`: the Passat, Mazda 6, CR-V,
    RAV4, Carrera GT and Enyaq; he: "a 0.5x rear boot and lid and trunk (so the whole back end) mirror multiplier to some
    of the cars"): a uniform of the material's own, set by the one hook every physical material shares, so no program
    more; a kit material all cars share is given a copy of the kind's own. `?carback=0` every car alike. `mirror` stays the one
    slider over all of it. `node tools/look-test.mjs` holds that the looks go on a
    Rapla page (a phone's the lighter ones) and nowhere else.
    And the road in the car's back (`CAR_ROAD` in `src/reflect.js`; `?carroad=0` none of it; Martin, 18 Dec 2026, of the
    boot lid and bumper: "bring the reflection of the actual tarmac or grass or gravel from the road more prominent", then
    "1 2 4"): a ray from a car's surface going down is followed to the ground under the car and the picture read from
    where it was taken towards that spot, the fade's older picture from its own (`?roadpar=0` without; within some 20 m
    of the camera, none while the paint holds the sky alone); what a surface on the back sees of the road is the look's
    `rroad` times as strong (REAR ROAD MIRROR, 2.5; 1 as before); and what the coat gives back over its own share is
    taken from the paint's colour under it, so the road reads as a picture in the paint, not a grey veil
    (`?rroadcut=0` without). Lines in the paint's own chunks: no program more (a Tartu page 128 and 128). A physical
    material that is not a car says `userData.notCar` (the clear water, whose own parallax replaces the fade's read).
    And the same for the rest of the car (Martin, the same day: "what would it take to broaden this to othe rbody parts?",
    then "lets do it yes ... the boot lid and roof and sloping rear window - any ideas how to make trees and sky ... a bit
    stronger?"): `CAR_ROAD.k` is four gains, the back's road (`rroad`), the sides' below the waist (`sroad`, SIDE ROAD
    MIRROR, 2), the front's (`froad`, FRONT ROAD MIRROR, 2), and the trees and sky a surface facing up sees on a ray going
    up (`topsky`, TOP SKY MIRROR, 1.6: boot lid, roof, sloping glass, bonnet), each taken from the paint under it by the
    cut. Same lines, no program more (128 and 128).
- The track's grass blades lit as the ground under them (`src/world/rpl/tallgrass.js`; `?grasslit=0`; he: the grass
  "a very large part of the view"): they stood unlit, bright in the trees' shade and dull in the sun. Every blade
  takes the light as flat ground does whichever way it faces, the shadows fall on it, a tip glows with the low sun
  behind it, and the blades sway from the clock on the graphics card. One program, the same blades.
  The supermoto loop's gravel has the same blades along both borders (`SM_GRASS` in `src/world/rpl/kart.js`;
  `?smgrass=0`; he: "use all the other tricks around the gravel track too (new nice grass etc)"): the same call and
  program, six tenths as thick (`thin`), from 0.4 m past the gravel. Their colours come from the same picture, whose
  frame now begins at x -114 (`tools/race/rapla-grass-colours.py`, which needs scipy; the gravel is filled from the
  ground beside it, so no blade is gravel-brown).
- The kart track's worn racing line and tyre marks (`src/world/rpl/kartline.js`; `?pline=0`; he, of the painted lilac
  tarmac: "perhaps it is possible to add more character there aswell"): baked from the drives logged there, as
  Audru's (`CITY=rapla node tools/race/lap-lines.mjs fetch`, then `python3 tools/race/lap-line-bake.py rapla bake`;
  59 drives on 14 Dec, 85 KB packed), each stretch kept once built. Bake it again when the track has seen more laps.
- The tarmac's own history (lines behind `RICH_SHEEN` in the ground's program, `src/world/terrain.js`): stretches
  of older and newer tarmac, darker mended patches with straight edges, fine cracks near the camera and pale dusty
  edges, all from the ground's one sheet of noise read at more sizes (its values run 0.5 to 1, and a broad shape
  wants its texels drawn out to metres: `vWxz * 0.0002`, not `* 0.03`). No picture, no new program.
  The mended patches lie along the street or straight across it since 24 Dec 2026 (Martin, with a picture of patches that lay
  across a road and joined into zigzags: "regarding such squarey patches in tarmac"; `mend` in `src/world/terrain.js`; `?mends=0`):
  one at most in a square of 10 m, faint. A street's way is in the tone picture (`MENDS` in `src/world/roadtex.js`: 48 steps in the
  blue as 1 to 12, or 13 to 24 where the stones are small, and the red's last two bits), read at one texel at the patch's own middle; where it says none there is no patch.
  So something new painted into the tone under blue 25 on tarmac is read as a way. Nothing square goes on the map's own grid.
- Tarmac is small sharp stones, every city with the richer look (`GRIT` in `src/world/terrain.js`, `src/world/asphalt.js`; `?grit=0`; Martin, 24 Dec 2026:
  "a more small-stone'y, grainy and more sharp look? Currently it is more blurry"): the noise sheet's finest read was under a pixel from the car, so what showed
  were soft blotches of a hand's width. The gravel's picture is a pile of three now (`sampler2DArray`: gravel, stones, wear; read it by `GRAVEL_READ` and
  `GRIT_READ`), so no sampler more, and three reads stand for six of the sheet's. Each stone has its own grey and leans its own way: the low sun lights them one by
  one, the road's thin mirror and the sun's streak lie on their tops. Each read goes to its mean before its marks are under a pixel.
  And the shine lies on them (`glint` in `src/world/asphalt.js`, `GLINT` in `src/world/terrain.js`; `?glint=0`; Martin, 24 Dec 2026, of the sun's glow on the road beside
  a photo of a wet street: "uses also a similar small-stoney structure, so it has some darker small bits in it between the stones"): the sun's streak and the glow at its
  mirror point, both smooth past some 6 m where a stone is under a pixel. A glint is far brighter than what lies round it, so the stones' picture is read at the size
  that makes a stone about two pixels wherever it is seen, two sizes going over into one another: two reads, only where the glow is, no picture or program more. No dark spot in it is much wider
  than a stone's gaps (he, the same night: "take out most of the very largest of the darker spots"; `HOLE` in `asphalt.js`, only what the shine reads). In the shine a stone is
  a fifth smaller than the road's own (`GLINT_FINE`; 25 Dec: "a little bit more fine grained ... dark spots less stand out. 20% less both"), which takes that much off its dark gaps too. A new light on the
  tarmac is multiplied by `gShine` and leans by `gTip`, or it lies on it like a smooth sheet.
  A rule that leaves work out is to be seen false somewhere: this one never was until 27 Dec 2026 (it added a sine to a cosine, never under 1), so the shine's two reads were made on every road in sight, 6 to 14 % of what the ground costs a card
  wherever the camera does not look towards the light. To weigh such a thing: the program with the block taken out beside the one with it, on the same drawings, several copies of each, the quickest of each copy.
  And streets are of different years (`YEARS` in `src/world/roadtex.js`; `?years=0`; "in some parts the tarmac is a bit fresher and darker"): by a street's name a
  fifth laid anew, a sixth old and pale, on a third of the pieces a stretch or one lane opened since. It is painted in the tone: blue 60 to 80 (68) is new tarmac, 44
  old, red how light, and a place that knows better paints the same with `vectors.toneOver`. A circuit keeps its own tone but for a stretch or two (Audru, KART); Ahvenisto
  and Vantaa have none.
  And about half of a city's streets are one even shade from end to end (`EVEN`, the same file; `?evenroads=0`; he, the same day: "make the color more unified in
  some city parts. A bit less patchiness on some streets. Also try a bit smaller stone size in some cases?"): a piece of street had the mean of the air photo
  under it, parked cars and the shade of trees with it, a sixth apart from the next piece of the same street. In parts of some 600 m nearly every street is even
  now, elsewhere three in ten by their name; the rest keep years and stretches, their photo's shades drawn half way together. Its blue says so to the ground's
  program, which leaves its ages, wear, cracks, mended patches and the thin mirror's patches off there but for a little: 34 even, 28 even and small stones, 25
  small stones alone. Small ones, two thirds as big, lie on most narrow streets, on all new tarmac and on both kart tracks.
- A gravel road's own life, every gravel and earth road of a page with the richer look (`GRAVEL_GLSL` in
  `src/world/terrain.js`; the look's `gpatch` GRAVEL CHARACTER, 1 in the towns, 0 at Rapla and Audru, whose gravel has
  its damp picture; Martin, 17 Dec 2026, of Majoraadi: "a bit like in rapla gravel, but not real ponds"): darker packed
  patches with a faint sheen, pale sandy stretches, drifts of loose stones and a berm of them at the edges (the road
  picture read at 2.4 m, as `EDGES` does), holes filled with fines, a mottle. A smooth value noise of the place in the
  ground's program (the detail sheet's coarse octave drew squares at metres' size), the patches multiplying the gravel's
  colour so its stones stay. No washboard: its ripples need the way along the road, which the road picture gives only
  texel by texel. No picture or program more.
- Damp patches off the racing line and puddles in the grass (`DAMP` in `src/world/terrain.js`; `?damp=0`; the look's
  `damp`; he, softening his "dry roads" with a drone still of a damp day: "some wet patches and dampness that could
  be used as reflections in strategic off the main line areas ... afew puddles seen between the grass straws"): one
  picture of 512 pixels over the track (31 KB; `python3 tools/race/rapla-damp.py`, from where the logged drives do not
  go, so the line is dry; run it with the line's bake), read in the ground's own program: darker, glossier, the
  sun's streak stronger. A look only: the grip is the dry road's. And in grades (he, an hour on, with stills of a wet
  forest road: "very uniform ... patches or grades of going almost full mirror in some drops ... the puddles in grass
  can be i think full mirror"): where the damp is deepest water stands in pools, broken up by the noise sheet, and a
  pool or a puddle mirrors the one environment the cars' paint mirrors (`DAMP.env`: the sky, and the trees where the
  car's look round is kept up; one read of it where there is a pool, nothing drawn for it).
- The standing water at Audru mirrors the place without its lights (he, 15 Dec: "remove reflections of the led lamps and
  track arrow leds from the tracks puddles and grass puddles. leave it on full on car surfaces"; at Rapla they came
  back that evening, "now that performance has been made better, perhaps lets bring back on rapla track the
  reflections of the led lights on the ground": `POOL_NO_LAMPS` in `src/world/terrain.js`, `?poollamps=0`). Water and paint read
  the one environment, so the look round's sharp level says in its cover (alpha, 1 everywhere else) where it shows a
  light of its own, which is what is brighter there than anything the evening sun lights (`lamp` in the levels'
  program, `src/reflect.js`), and the ground's program takes the blurred fourth level there instead (`uPoolSoft`
  brings it level: `poolGain` in `src/main.js`). The paint reads the colour alone, as before. A new light meant for
  the cars' paint needs nothing; a bright lit thing that should stay in the water must stay under that brightness.
- A thin film over all the tarmac and dew on the grass (the look's `film` 0.3 and `dew` 0.5, `DAMP.film` and
  `DAMP.dew`; he: "a realy thin layer of mirroring to the whole tarmac part. different from the puddles slider" and
  the grass "a bit damp like in the evening"): the film is the pools' own read of the environment given to all the
  tarmac as glass gives it back (a twentieth from above, nearly all seen flat), one read a pixel for pool and film
  together; the dew is the sky's sheen in beads on the lawn and on the blades' tips with a glint of the sun, no read
  of anything. The lawn's first try at 0.9 of the sky turned it to snow: 0.16.
  An hour on he wanted the parts apart ("a slider that will give some texture to the tarmac mirroring ... a slider
  where i can change the amount of mirroring between the main line and ... the rest ... differentiate the grass
  puddles and tarmac puddle slider", and of the dew "a very bright sheen. perhaps more of bigger grass parts making a
  more unified mirrory effect"): `rough` breaks the tarmac's mirror by its stones and by blotches of a hand's width
  (the noise sheet at four more sizes, where there is a mirror), `line` is the film on the racing line against 1 for
  the rest (the damp picture's red is where the drives do not go), `puddle` is the grass's puddles and `damp` the
  tarmac's alone, and the dew is the lawn wet in broad patches that mirror faintly, one read with the pools'.
  And `patch` (0 as it stands; he, later: "a slider for general tarmac mirror patchiness ... not an even flat mirror,
  but with some texture and character to it") breaks the film into broad patches of a few metres, gone in some and
  half again as strong in others (the noise sheet at two more sizes).
  The supermoto loop's gravel is damp too (the picture's blue, the look's `gravel` 0.8; he: "for the gravel part,
  perhaps also add some dampness to it to get a nice mirroring"): broad darker patches between the gravel's borders
  and muddy water standing in a few dozen hollows, a mirror as the grass's puddles are, none on the bridge. The
  picture begins at x -110 for it. Run `rapla-damp.py` again after the loop's course changes (`raplasm.json`).
- Water thrown up by the wheels where it stands (`src/world/rpl/splash.js`; `?splash=0`; he: "when going through
  puddles, make sophisticated and real looking however cheap splashing. depending on the amount of water standing
  (most likely more splash on grass especially when cutting a corner"): the page keeps a copy of the damp picture
  (1 MB, a quarter on a phone) and asks it under each wheel with the ground's own thresholds and the look's values, so
  a puddle the sliders take away throws nothing: a puddle in the grass or a hollow of the gravel most, a pool on the
  tarmac six tenths, damp tarmac a fine mist at speed, from 11 km/h up and a burst as a wheel enters. One piece of 900
  points (300 on a phone), always in the scene and hidden while nothing flies: a drop is written once, where it left
  the tyre and how fast, and the graphics card flies it from the clock (drops drawn out along their way, torn sheets
  of water low beside the wheel, mist behind). A point of the drops' kind is a handful of fine drops, not one (he, the next
  morning: "the drops of water thrown do not look that realistic": they were single pale beads): the point's own
  program cuts it into cells along its way, each with a fine streaked drop of its own size and glint, fewer as the
  handful parts, the air slows them, and fewer points are thrown than before. A driven wheel that spins in water throws a tail of it back from
  under itself, with earth in it on grass and gravel, standing still too (he: "if wheelspin, something needs to be
  thrown out under the wheels as well? so rwd cars from rear"; the axle's `slipVF` / `slipVR`). Fewer on the lower rungs (`applyFx`), the player's own car only, not in
  the looks the paint mirrors. Another track's standing water gets its splashes from that file with its own `depth`. The lawn's wet patches (the look's
  `dew`) throw half a puddle's water and a mist (he, 16 Dec: "the damp grass looks like puddles in many cases, possible to
  bring the splash effect up there too?"): the page keeps the ground's detail sheet's values (`detailAt` in
  `src/world/terrain.js`) and reads it as the ground's program does.
  And a misty spray that chases the car (he, 16 Dec 2026, with a recording and photos of spray behind cars on a wet
  motorway: "a chasing misty spray that grows with speed ... chases the rear boot and below a bit? when going sideways then
  followng the side ... when on gravel, add some slight dirt"): soft billows of the same points (kind 3) from every wheel
  on wet ground at speed, the rear ones most, leaving with 0.84 to 0.94 of the car's speed and let go by the air over a
  second, so they hang behind the boot and fall back as they swell; their velocity is the car's, so a slide puts them
  along the trailing side at the tyres. A tyre keeps throwing for a moment after the water (`tyreWet`). Brown off the
  gravel's water and a puddle in the grass. A billow is drawn at the depth of its near side and held up by its swelling,
  or the road before its middle cut it in a hard line (the mist kind takes the same depth). And on gravel, wet or dry,
  handfuls of sand and stones (kind 4): a few rolling at speed, many spinning or sliding, thrown back by a spinning wheel
  and out with a slide. Since 17 Dec most of the spray is the car's own wake, not the wheels' (he: "general mist following
  the cars back and sides and not specifically coming from the wheels. as any mist will stay in the wake of the car"):
  the tyres' wetness together (`wakeWet`) sends billows from across the whole back and along the rear quarters, the
  trailing side most in a slide, at 0.88 to 0.97 of the car's speed (`bodyWake`, `WAKE`), and a tyre itself keeps
  `WHEEL_SHARE` of its own (0.3 for an afternoon, whole again since he: "as rapla is fairly low speed, make the wake mist more dramatic. also you can add back the tire mist"; the wake is whole from some 45 km/h and starts at 7, `WAKE` 140). The one program as before (Rapla's programs 101 before and after drawing all kinds), 0.01 to
  0.03 ms of the page a frame, the same pool of points.
  The spray has the light of the place (31 Dec 2026; he, of a long zoomed drone shot: "the rear mist that kicks up is awfully white"; `SPRAY_LIT` in splash.js; `?spraylight=0`): the low mists' colour made greyer,
  with their sun and shade (`mistlight.js`), and thinner from past 10 m along the car's way, where the whole trail adds up in one line. So what is thrown into the air never gets a pale tint of its own.
  And a tyre leaves its wake in the water (he, 17 Dec 2026: "when goinf through a pudde ... there should be some elemtn
  of the tire leaving amark in the puddle? it can close back up of course after a sec or two and get still again"): each
  wheel's place now and every 0.3 s for 2 s (20 points, `DAMP.wake`, a uniform list, and the box round them, `DAMP.wbox`)
  go to the ground's program, which only in its pools and puddles and only inside that box cuts a trough along each
  line (the mirror gone, the wet ground under it, closing in about a second) with a low ridge running out each side and
  fine ripples between, which bend what the water mirrors and catch a little light, still within two. The drops near
  enough to show their shape are little lenses (dimmer middle, bright rim, a point of the sky's light), a sheet tears
  and its rim breaks into a string of drops, a wheel hitting water throws up a crown, and a third of the drops fly up
  and back off the tread ("can these be perhaps a bit more sophisticated aswell"). No program more (102 before and
  after on a Rapla page), the page's part as before.
- The player's car wet and dirty as it drives (`src/cars/carwet.js`; `?carwet=0`; Martin, 15 Dec 2026: "some drops on
  the back and even sth on the roof ... accoun tthe gravel track to the same scenario", "dirty only on gravel, lets keep
  the tarmac part wet but not dirty"): four zones (the back, climbing the boot as it gets wetter; the roof; the lower
  sides, more towards the back; the bottoms of everything), each with its wetness and dirt, from what the splashes'
  `depth` says is under the wheels, the evening's damp (the look's `film`) and the supermoto gravel (dust dry, mud
  where its water stands; a puddle off the gravel washes the sides a little). The garage and another car clean it.
  Drawn in every physical material's own program (lines in three.js's chunks, made at start as carFacing's; the
  material hook wrapped, so the programs are the ones they were: 88 before and after on a Rapla page): the car's frame
  (`WET.inv`, set as the scene is drawn) says where on the car a surface is, so nothing outside the player's car's box
  changes; drops in cells of 3 cm bend the surface the mirror is read by and give way to a wet film where a drop would
  be under a pixel; the dirt is a splatter of noise. No picture, nothing drawn. `__game.carwet().set({ wet: [rear, top,
  side, low], dirt: [...], mud })` to try a state.
  Round two the same evening (he: "the first specs seemes like some feeckles o white dirt ... the later larger drops
  were perhaps too big or fela bit blistery", and "the wheels did not get dirty and also not the exhaust pipe ... the
  pattern on the side should perhaps follow the tires and spray"): a drop is drawn only from about two pixels of radius
  (smaller, it is the wet sheen), beads in two sizes, flat on top and bent at the edge, a satin mist on the clear coat
  and a milky veil on the glass between them; the lines are in every STANDARD material (the wheels, lamps, exhausts
  and trim too: the standard materials' shared hook is wrapped as well), and the sides take each tyre's fan of spray
  from the arch backwards (`WET.wheel`: half the wheelbase and the wheel's radius). Dirt builds at 0.6 of the first rate.
  The side's edge then as he drew it on the 190E (a yellow line): at the front arch's top, rising behind the front
  wheel to the door's middle, down towards the sill just ahead of the rear wheel, up the rear arch and level along the
  rear quarter, in wheel radii and half wheelbases so every car takes it to its own size.
- The fog's own look (the look's `fdark` and `fgrain`; he: "add a grain and darkness slider to it ... more coarser
  grain perhaps and configure the brightness"): `fdark` darkens the fog's colour (`fogPut` in `src/main.js`), and
  `fgrain` is a coarse grain in the finish's one pass where the frame is near the fog's colour (nothing is known of
  depth there, so a thing of the fog's own colour grains too). And `fsat` (FOG COLOUR, 1 as it stands; he: "reduce the color to more of
  a grey fog") draws the fog's colour towards its own brightness, 0 grey, up to 1.5 more coloured (`FOG_SAT`, `fogPut`).
- Patchy fog (the look's `fpatch`, 15 and 16 Dec 2026) went on the night of 16 Dec (Martin: "i have turned it down
  everywhere and it can be fully removed"): 70 noise reads a fogged pixel in every material, for nothing he kept.
  `FOG_PATCH` stays as the shared uniform whose `z` (metres driven along the heading) the fog shadows' shells and the
  sky's rays read.
- The trees' shadows through the fog (the look's `fshadow`, FOG SHADOWS, 1 as it stands; `FOG_SHADE` in `src/main.js`;
  `?fogshade=0`; he, 16 Dec 2026, of foggy Toomemägi: "cast shadows not only to the road but through the fog, giving it
  some nice depth as you move through it ... without cost", then "everywhere, all cities and places under rich=1"): along
  the way to each pixel six reads of the sun's shadow picture the frame already has, from the camera to as far as the
  shadow's box reaches (70 m), set off by a pattern fixed on the screen; the fog in the shade darker, and towards the sun
  the lit air between the shadows a touch brighter. Lines in three.js's own fog and shadow chunks (`FOG_SHADE_OK` is said
  inside the shadow's own block, the camera's place in the shadow's picture is worked out in the vertex where its matrix
  is), so no program is added; on a computer's rungs with the sun's shadow and the effects (`applyFx`), never a phone's.
  A forest in the low sun's shade reads darker and deeper; the slider is what it costs (six reads a fogged pixel).
  The six reads stand on planes fixed in the world, 12 m apart across the camera's level heading and moved back by the
  metres driven (`fogPatch.z`, as the patchy fog's), each pixel of a 2 x 2 block 3 m after its neighbour, the four
  averaged by the card's own differences between them (`dFdx`, `dFdy`): 24 planes' worth (he, 16 Dec: "some diagonal lines
  seen best on very bright parts", from one pattern of offsets for every pixel, and "it sort of changes in front very
  quickly", from steps that slid over the shadows as the car went). The patchy fog's clouds and the low clouds take the
  shade and the rays by how much of their way lies within the shadow's reach (he: "the fog effect i was looking for for
  the patchy fog part and basically for all fog").
  And the lit air between the shadows adds the sun's light of its own, whatever the haze's thickness there (he, the
  same morning: "the more clear rays are seen the better"; the haze within 70 m of the camera was too thin to show them):
  by how much of the way within the shadow's reach is lit, mostly towards the sun, warm, so a gap between the crowns
  stands as a ray in front of what is behind it (`fsAdd` in `fog_fragment`; slider to 3). And the look's `sunh` (SUN
  HEIGHT, 26 degrees as it has been, 10 to 70; `sunHeight` in `src/main.js`) raises the light that lights things and
  casts the shadows, not the sky's evening sun at 5.5: a higher light shortens the shadows but takes the rays out of
  a level view, so 26 shows them best.
  Rays from contrast (he, that afternoon: "if i crank the shadows up, then through the trees it is nice, however if i
  get out of the trees it makes for ultra bright elements"): the added light and the lit fog's brightening go by how
  much shade lies along the way (the six reads' least lit, averaged over the 2 x 2 block), a tenth of it where the way is
  lit all along, so an open road keeps its plain haze; both ease into a soft ceiling (the added light towards 0.4 a
  channel, the brightening to two thirds more), so no slider burns a frame white; and the lit share is drawn a little
  harder ("the rays ... a very touch sharper"). No read more.
  Whole rays, not patches (he, the same afternoon, with a picture from Pirita's start: "the path the light takes currently has
  darker and lighter parts ... if it gets through the tree branches and leaves, then it goes until the next obstacle or
  tarmac. currently something is perhaps creating some cuts in the path"): the leaves' dapple is a few centimetres in the
  shadow's picture, and 24 point reads of it along 70 m came out lit for one pixel and not its neighbour, in blobs. Each
  read is set to the side across the sun's way now, a disc of some 0.8 m turned a step at a time, so a block's 24 reads
  average a gap between crowns; along the sun's way the light is one value in that picture, so a ray stays whole. The
  contrast that lets the rays add light goes by the mean's shade, smoothly (the least lit of the six reads was all or
  nothing pixel by pixel and cut rays off), and the patchy fog's clouds lift the rays a third of what they did. A pass
  over the screen that smears light along the sun's way was weighed and not built: it needs the fog's light alone in a
  picture, which is a second drawing of the scene.
  The sky has the same rays (`FSKY` in `src/world/sky.js`, `skyRaysPut` in `src/main.js`; `?skyrays=0`; he, the same
  evening, with a recording of Pirita's woods: "the rays seem to be cut"): the six reads were only in the fog before a
  surface, so a ray stopped at every gap of sky between the trunks. The sky's program reads the sun's shadow picture
  through uniforms of its own (the program is made once at the start, no program more), adds light only where shade lies
  along its way (an open sky lit all along stays as it is) and by the haze's share within the reach. And the shadow's box
  moves with the car by whole texels of its picture (`src/sunbox.js`): it slid by fractions of one, and every
  leaf's dapple shimmered from frame to frame on the ground and in the fog ("a stuttery fog").
  The reads stand on shells round the camera since the same evening, not on planes across its heading (he, with a
  recording: "if i turn the car there is lot of movement of the patchy look and it seems random. however if i point it at
  just the right angle, I can see the rays!"): a plane's step along a way to the side moved as the heading turned, so a
  turn swept every read over the shadows; a shell gives each way out of the camera the same reads whichever way it looks,
  moved back by the metres driven as the planes were. Eight shells 9 m apart (24 to 32 pixels' worth with the 2 x 2
  block), and the side disc 2 m, a gap between crowns' width. Two reads more a fogged pixel.
  On the middle graphics levels (under full effects) four shells 18 m apart do it, half the reads (the night's ideas, Martin
  17 Dec 2026: "fewer fog-shadow shells mid rungs"; `FOG_PATCH.x`, `?fogshells=8` the eight): a Tartu wood 1.2 of 255
  from the eight. The metres driven (`FOG_PATCH.z`) are kept under 72, a whole number of every step that reads them:
  under 24 the 9 m shells jumped 6 m each 24 m driven.
- (These sheets and their cloud beams are the pages' without the new rays now, `&newrays=0`: "The look built for Helsinki" below has what stands in their place.)
  Sun rays through the woods as placed sheets of light (`src/world/sunrays.js`; the look's `srays` SUN RAYS, 1; `?sunrays=0`;
  Martin, 16 Dec 2026, after the fog shadows' rays read from the shadow picture came out as blobs on the ground: "lets start
  with option 2 indeed"): a beam from a gap at a crown's edge down to the ground along the light that casts the shadows,
  a sheet turning about the beam to face the camera, at trees that stand in a wood, picked by each tree's own place; the
  nearest 240 (a phone 120, twice as bright: its woods have no shade) gathered in the work queue every 15 m driven, faded
  in at the far end before they can show. Brightest towards the sun and in thicker haze, gone within a few metres of the
  camera. One program, one piece of quads, no picture; every page with the richer look, phones too. The fog shadows keep
  their shade and a third of their own light (the look's `fslit` FOG SHADOW LIGHT, 0.3 with the rays on, 1 without):
  the rays are the sheets'. A screen pass that reads the shadow picture along the sun's way on the screen is the next
  idea if the staged rays fall short.
  The beams go on some 16 m past the crowns towards the sun, fading in over their first 14 m (he, that evening: "would it
  be possible that the rays would extend higher? ... currently they just stop"), and the sky's sun stands at 20 degrees on
  a page with the richer look (`SUN_UP` in `src/world/sky.js`, 8 before, 13 for an hour; he, of `?sunup=20`: "looks good, change
  it anywhere to default"; he: "move the actual sun a bit higher ... otherwise
  looks too fabricated", with SUN HEIGHT at 20 to 23).
  A ray shows only where shade lies on both sides of it (he, the same evening: rays "just in the air" beside a row of trees,
  "a bit artificial" on lone trees, and drawn down across the face of their own tree, "let the ray start from the left
  edge of the tree"): a beam begins where its light leaves its own crown on the side away from the sun (the crown taken
  as a body round the tree's upper two thirds) and comes in over 4 m; it goes on past the crowns towards the sun only in
  a wood and only as far as another crown stands that way along it (in over 14 m then); and its strength goes by the
  trees within 12 m of its tree, a row's or a lone tree's a third, a wood's whole. All at the gathering, nothing a frame.
- Low clouds over the trees (`src/lowcloud.js`; the look's `lowc` LOW CLOUDS 0.6, `lowh` CLOUD HEIGHT 24 m, `lowt` CLOUD
  SEE-THROUGH 0.6; `?lowclouds=0`; Martin, 16 Dec 2026, with pictures of cloud hanging along wooded hillsides: "lower clouds
  ... uneven ... on different heights a bit (lowest even reaching some trees?) ... different see throughness ... a slider
  for the amount"): one field of drifting noise over the ground (about 170, 65 and 25 m), its floor wandering from a
  seventh of CLOUD HEIGHT (into the crowns, in about a third of the land) to 1.4 times it, the top following the cover,
  and broad patches mostly air. Read with the same lines (`LOW_GLSL`) in three.js's own fog lines, for what stands before
  a surface (in their own paler colour, `LOW_COL`, the haze's before `fdark`, carrying the fog shadows' shade and
  rays), and in the sky's program before the sky (lilac grey to peach towards the sun). Six steps on level planes fixed
  over the ground, closer low down; the ground under them is the camera's eased over twenty seconds (`lowCloudPut`). No
  program, picture or drawing added; the surfaces' part on a computer's rungs with the effects, a phone the sky's alone.
  On flat land a cloud stands before a surface only where its floor dips under the treetops: most of what shows is
  the ceiling over the road and the banks along the horizon.
  Fluffier since the same afternoon, with a layer higher up (he: "more fluffy and go more up? so i could add them both to
  between trees and then higher up too. also color is very grey"): billows of some 12 and 5 m read along a slant with the
  height (a body without a 3D noise) break the cover's edge and the tops, and a second field of fewer, broader heaps 3
  to 6 times CLOUD HEIGHT up (the look's `highc`, HIGH CLOUDS 0.6; four planes more). Their colour leans to the sky's:
  in the sky half the sky's own colour round them, before surfaces the haze's a third more coloured and a quarter
  towards rose lilac.
  The look's `lowsat` (CLOUD COLOUR, 1 as it was, 0 grey of the same brightness, to 2.5; `LOW_SAT`) scales that colour in
  the sky and before surfaces (he, 16 Dec: "perhaps give an option to slide the saturation amount"). The ground the
  layer stands on follows a road up within some 6 s and the camera is never over 5 m above it (down a slope still 20 s),
  and the floor is soft over 13 m: up a hill the car drove into the floor seen edge on, "the very thin line all of a
  sudden".
  Bodies of cloud on a computer since 16 Dec (`src/cloudvol.js`; `?cloud3d=0` the layer above; he: "could they be 3
  dimensional ... blowing out from each other ... bring them lower ... really varied shapes"): a pass of their own in
  the finish at a quarter of the frame's width and height, marched (40 steps, 28 under the top rungs, stopping in clear
  air) through a 64-point 3D noise picture of Perlin-Worley billows and finer Worley that eats their edges (made in the
  work queue behind the loading bar, about 0.2 to 0.6 s; 0.6 MB on the card), shaped by a weather map read from the same
  picture (torn banks from 3 m up in the treetops, heaps with flat bases and rounded tops from half CLOUD HEIGHT, the
  higher heaps of HIGH CLOUDS), lit by the scene's own sun and sky light through themselves (four reads towards the sun:
  dark bellies, lit tops, a silver edge), the haze between as three.js's fog has it. The frame's depths are kept in a
  picture beside the clouds' own, how far each pixel's cloud stands (the mean of what shows), smoothed in one small pass,
  and the scene lays it in as one sheet over the frame drawn after everything solid and before everything see-through,
  which writes each cloud's own distance as its depth: the card's depth test keeps the cloud behind whatever is nearer
  at the frame's own sharpness, and see-through things (the pills, glass, rays) are drawn over it as over the sky. No
  cloud within some 60 m of the camera. Where it draws, LOW_AT.z is 2 and the surfaces' and the sky's lines leave theirs
  out. Three programs more, made in `look.warm`. (Martin, 16 Dec, of the clouds laid over the finished frame by its
  depths: "the start finish should remain fully visible as the clouds are not that low. also the pirita pills are
  cropped by the clouds. also the edges of trees are very problematic"; and of the HIGH CLOUDS "the clouds are coarse,
  perhaps remove the high clouds option": gone, its slider with it, and the low ones "more milky": the fine noise eats
  less of their edges and the smoothing reads twice as wide.)
  The sheet lays a cloud in a fifth and 25 m behind the mean of what shows (Martin, 17 Dec 2026: "the tree tops are cut
  more off by the clouds"), so a crown in a bank's nearer half stands whole before it; standing still the frames
  before are kept longer (0.95 for 0.85) in a box a fifth wider than the nine reads, and the clouds' pictures are half
  floats where the card draws into them ("some flicker when standing still": crown tops flipping in and out, and the
  soft shading stuck on 8-bit steps in rings).
  And it is three sheets of the one program, a third of the cover each, at 0.8 of the mean, 1.2 and 25 m past it and
  1.5 and 60 m past it (`LAYERS` in cloudvol.js; Martin, the same morning: "still flickering around trees. check the
  drone angle in pirita lap"): a crown about as far as its cloud was cut whole or not at all by one sheet, and the cut
  flipped as the camera moved; now it is veiled in steps by the share of the cloud before it. The distance is kept
  over more frames than the colour (0.93 at least). Five sheets since the same morning (he: "potentially more layers
  would add smoother transitions"), a fifth each, at 0.8, 1.0 and 12 m, 1.2 and 25, 1.35 and 42, 1.5 and 60; and the
  quarter picture and its distances are stretched to the frame by a cubic B-spline (four blended reads each; he: "clouds
  sometimes a touch squaery": read plainly each of its pixels showed as a square of four, in the soft sky and along the
  cut at a crown). The look's `lowsat` (CLOUD COLOUR) draws the clouds' own light towards grey or away from it in the
  march (`uSat`); the trees' veil (`tfit`) takes the clouds' colour at 1 whatever it is (he: "the cloud color seems to be
  impacting something else on the sliders").
  CLOUD HEIGHT is metres over the eased ground, and no floor stands under it less 26 m (`max(..., H - 26)` in both the
  march's weather and the layer's lines): up to some 30 m the lowest banks reach into the treetops as before, higher the
  whole layer stands over them (Martin, 17 Dec 2026: "cloud height 60 still seems to be before the trees": the banks'
  floor was an eighth of it, 7 m).
  The march's pattern moves on each frame and the smoothing keeps the frames before, read where each pixel's way stood
  in them and held inside what the nine pixels round it show now (two small pictures taken in turn; none after a jump of
  40 m; Martin, 16 Dec: "clouds seem fairly grainy ... large coarse grain"; one still pattern stretched four times).
  Half the clouds' pixels are marched a frame (Martin, 17 Dec 2026, of the night's ideas: "clouds checkerboard"): a
  checkerboard of 2 x 2 squares that changes sides each frame, the other half read from the last frame's march where
  its cloud stood then; two march pictures taken in turn. Squares of the card's own 2 x 2 blocks: single pixels left out
  took the noise reads' differences from their neighbours and the clouds came out another shape. Standing, turning at
  180 degrees a second and driving at 40 m/s the frame is within 0.35 of 255 of marching them all. `?cloudcheck=0` all.
  The values are the same sliders. `tools/cloudlab.html` on the dev server draws the clouds alone over a flat ground
  (`?pitch=&yaw=&h=&ff=`, `slice=20` the noise picture, `debug=1` the light, `2` the density): shapes are tuned there.
  A phone keeps the sky's layer (no depths kept there, and the march would be its card's whole frame).
  Since 17 Dec 2026 the low clouds are drifting sheets instead, the low mist's way (`src/world/skyclouds.js`;
  `?skyclouds=0` the bodies of cloud and the layer above; Martin, with four clips of rolling smoke: "scratch the existing
  clouds and build them based on these examples ... different depths and shapes moving around"): one piece of copies of a
  sheet that faces the camera, 96 in a box of up to 1.5 km anchored in the world (a phone 40), heaps, wind-sheared streaks
  and wide banks, drifting at 3 m/s; hashed noise in the pixel (no picture), lit from the sun's side by one more coarse read,
  coloured by `LOW_COL` (CLOUD COLOUR) and into the haze by distance, sorted far to near on the page (3 KB a frame). The same
  sliders: LOW CLOUDS, CLOUD HEIGHT (the floor as before), CLOUD SEE-THROUGH, CLOUD COLOUR. LOW_AT.z is 2 while they
  draw. One program (Rapla 101 in all, the volume's 3 gone; drawn lap 0 inside a drawing); in software drawing the clouds
  cost a frame 60 to 180 ms where the volume's cost 300 to 600. `tools/skycloudlab.html` draws them alone (`black=1`
  over black as his clips, `phone=1`, `set=lowc:1.5`). A sheet must be nothing at its own borders whatever the noise.
  The sheets stay where they are in the world (Martin, the same afternoon, with a recording of the ERM jump at speed: "they
  start moving around rapidly"): a sheet's place is a share of its box, and the box followed the haze's end, which changes
  with the camera's height and way, so every cloud slid as the car climbed and flew; and they stood on the low layer's
  eased ground, which keeps within 5 m of the camera. Now the box is kept (set again only when the haze's end stays a third
  off for 4 s), what lies past the haze is faded, and the clouds' ground is their own, eased over 30 s either way. A test
  flying 90 m/s and climbing with the haze's end wobbling: 10 m a frame on average before, the wind's 0.06 after.
- Low mist drifting over the ground (`src/world/groundmist.js`; the look's `gmist` LOW MIST 0.45 and `gmsize` LOW MIST SIZE 1 (taller and a little wider) and `gmwide` LOW MIST WIDTH 1 (wider alone, 0.3 to 4);
  `?gmist=0`; Martin, 17 Dec 2026, with two clips of ground fog: "lower level hazy-misty-cloud-like formations above the
  ground. moving around ... great detail but totally cheap ... from like a smaller car to half a bus ... let the fog or haze
  color existing slider impact this"): every page with the richer look, phones too. One piece of copies of an upright
  sheet turned to the camera, 100 patches in a box of 90 m round it (a phone 36 in 64 m), drifting with the wind; the
  page works out their places (the ground's height each, a few asked a frame whether they stand in a house) and sends
  1 KB a frame; the billows are hashed noise in the pixel (no picture), the colour `scene.fog.color` itself, so FOG
  DARKNESS, FOG COLOUR and the sky's warmth reach it. Gone near the box's faces, within a few metres of the camera and
  seen from high above; out of the mirror's looks. One program, made with the rest (Rapla's drawn lap: 0 inside a drawing).
  The sheet is five columns, each standing on the ground under it (`aFoot`, the higher of its ground and half way to the
  next), so up and down a slope it lies along the road (he, the same day: "let the low mist be attached to the road/bottom
  layer. currently if i drive up or down it gets a bit off"); the ground is asked only for patches that show. Driving
  through, a patch thins from some 14 m (a big one sooner) and per pixel within 11 m of the camera ("if i drive through
  them make them disappear more"). And a medium mist (he: "add medium mist? so the floor of that one is higher"): the
  same module again, its floor `lift` 4 m up and patches 1.8 times as wide (`midMist` in `src/main.js`; the look's
  `gmmid` MEDIUM MIST 0.3, `gmmidh` MEDIUM MIST FLOOR, `gmmidsz` MEDIUM MIST SIZE; `?gmmid=0`), one piece more and the
  same program. Its patches each float at a height of their own round that floor, a fifth of it to about twice it,
  rising and sinking slowly (`spread`, the look's `gmmidv` MEDIUM MIST HEIGHT MIX 0.6; he: "some patches a bit more higher
  and some lower") Both mists' colour has two sliders of its own (Martin, 18 Dec 2026: "mist darnkess and ... mist color ... separately
  from the fog darkness and cloud color"): the look's `mdark` MIST DARKNESS and `msat` MIST COLOUR (0 grey), on the haze's
  colour warmed and cooled as the fog's is (`MIST_COL` in `fogPut`); FOG DARKNESS, FOG COLOUR and CLOUD COLOUR no longer
  reach it. Each look's line carries the values that keep its mists as they were.
  And the sun's rays light the low mist, the medium mist and the low clouds (`src/world/mistlight.js`; Martin, 17 Dec 2026:
  "do they react somewhat with the new sun rays aswell? if not then should they perhaps in some smooth and non-heavy
  way?"): where a sheet stands, four reads of the sun's shadow picture the frame already has (0.6 m apart, so the leaves'
  dapple is a soft patch): in a tree's shade darker and cooler, where light comes through a gap warm light added, most
  towards the sun. By the look's `srays` (SUN RAYS; 0 the mists as before). Shared uniforms set by `mistLightPut` in
  `src/main.js`; outside the shadow's box, on phones and with no shadow, only the warm glow towards the sun. No program
  more (Rapla's drawn lap 101, 0 inside a drawing).
  And the clouds throw rays as the trees do (Martin, the same afternoon, a Rapla still with the sun behind clouds: "there
  is opportunity for the sun rays to work on clouds in the same way as it works on trees? ... clouds in the way the sun
  comes, but no rays", then "also medium mist could get it"): beams of the trees' own sheet hang under the clouds whose
  way from the camera lies nearest the sun's, three narrow ones across each cloud's underside, down along the light,
  thinning towards the ground, by a slider of their own since 18 Dec 2026 (the look's `crays` CLOUD SUN RAYS, `cloudAmount`,
  `uCAmt` picked in the program by the beam's kind; SUN RAYS is the trees' and the rest's; Martin: "separate sun rays for
  clouds and then everything else (trees etc)") (`cloudBeams` in `src/world/sunrays.js`: 24 slots after the trees' in the same piece, a
  phone's 10, put again each frame as the clouds drift, only that part sent; a beam coming in over 20 m and more is a
  cloud's and has no tree's reach), so towards the sun they fan out from it. Each cloud's beams ease in over some 2 s and out over
  1.5, growing from the cloud down to the ground as they come (he, with a recording: "currently they pop up very fast";
  a `glow` a cloud, by `ids` from skyclouds.js). And a cloud or a medium mist patch before
  the sun is seen against the light (`mistBack` in `src/world/mistlight.js`, per pixel: the sheets are wide): its
  thick body a quarter darker and more solid, its thin edge a warm rim; off since an hour on (he: "lets try how it
  looks without the rim lightness and mid darkening"; `mlBack`, `?mistback=1` brings it back). All by SUN RAYS. No program or piece more
  (Rapla's drawn lap 101, 0 inside a drawing).
  The clouds' beams have the first slots of the piece and the trees' come after them: after the trees', a new
  gathering moved them, and a gathering's whole upload was cut to the clouds' part in a frame they both wrote (he, with a
  recording: "there is some flicker every now and then": every ray, trees' and clouds', gone for one frame). A cloud's
  beams never stop at once: no more clouds glow than there is room for, a new one waits for room, and one still near
  the top stays. And a lone cloud gives a third of the beams, one in a bank all of them, by how much cloud stands round
  and behind it as the camera sees it (`backOf`), and a cloud seen from above a fifth (he: "lonesome cloud, which does not
  have anything in the background ... no ray upwards to the sun ... a bit artificial").
  And the sun's light where it lands (`DAPPLE` in `src/world/terrain.js`, `dapplePut` in `src/main.js`, by SUN RAYS;
  `?dapple=0` without; he, with a photo of a forest road in dappled light: "should they leave distinct contrasty patterns
  on the road / surface too where they reach to?", and "lets try"): on a computer with the sun's shadow the ground reads
  the shadow picture four times 2.5 m round each pixel, and a lit fleck with shade round it takes more of the sun, warmer,
  and the shade there less of the sky; nothing on open ground lit all round. It fades in from the shadow box's edge and
  from 58 to 28 m off (he, at Pirita at speed: "could use a bit of a fade in ... currently comes with patches"). And the low clouds' shadows, phones too: the
  12 clouds nearest whose shadow falls within 420 m (`shadows` in skyclouds.js, along the light that casts the shadows)
  as soft broken spots on the ground, drifting with them. The look's `dapple` SUN DAPPLE and `cshade` CLOUD SHADOWS
  (1 as it stands, 0 off) scale each. Lines in the ground's program, no program more.
  And the same dapple on the cars' paint by a slider of its own (the look's `cdapple` CAR SUN DAPPLE, 0 as it was; Martin,
  18 Dec 2026: "separate sun dapple on the car and everywhere else with two separate sliders?"; `CAR_DAPPLE` in
  `src/reflect.js`, carFacing's `dapple`, a computer's alone, `?cdapple=0` without the lines): its four reads count only
  what stands over 2 m above the point towards the sun, so the car's own body is no shade round itself.
- A darker scene (the look's `dusk`, 0 as it stands; he: "perhaps darkening the whole scene brings the fog,
  reflections etc a bit more pop?"): the sun's and the sky's light on things lowered (`lookPut` in `src/main.js`),
  while the sky, what glows and what is mirrored stay.
- A band of evening clouds low in the sky (`CLOUDS` in the sky's program, `src/world/sky.js`; `?clouds=0`; the look's
  `cloud`): three steps of noise drawn out along the horizon, lit peach towards the sun and violet away from it, in
  the sky's own drawing and in the picture the cars mirror. It stays on every graphics level (a sky that changed with
  the level would jump).
- A warmer sky (the look's `amber`, 0.35; `uAmber` in the sky's program, 0 in every other city; he: "the pink/lilac
  dusk/sky tone, could just be a touch more warmed up / made more amber"): the horizon more gold, the pink towards
  amber, the violet over it towards rose, the cloud band and the haze's own colour with it (`amberPut` in
  `src/main.js`). The picture the cars mirror takes it as the page starts, as it takes `cloud`.
- A glow drawn by adding its light (the corner boards' chevrons, the start's posts of light: additive blending) fades
  into the haze towards black, not towards the fog's colour (`fogBlack` in `src/fogblack.js`, pages with the richer
  look only): three.js's fog added the haze's colour over the glow's whole rectangle, a pale box round every arrow.
  A new additive glow on such a page goes through it.
  And added light keeps the frame's alpha as it is (`keepAlpha` in the same file; Martin, 16 Dec 2026, with the lens blur
  on: "squares around lamps"): the lens blur reads each pixel's distance from that alpha, and three.js's additive blending
  added the glow's own alpha there, so a lamp's rectangle read as right at the camera and stood sharp in the blurred haze.
  `fogBlack` does it for an additive material it is given; the lamps' rays (`src/world/lightrays.js`) call it themselves.
  What glows of its own is three times as bright in the car's look round at Rapla as in the frame (`LED_LOOK` in the same
  file, set by `lookRound` in `src/main.js`; `?ledlook=1` as before; he: "bring up the intensity of the leds in mirroring
  scenarios like track, puddles and car"): the kart track's neon tubes (`ledMat`) and every `fogBlack` glow, so the paint,
  the pools and the tarmac's film, which all read that picture, show them brighter. A uniform, no program more.
- The street lamps in the haze (`LAMP_HAZE` in `src/world/props.js`; `?lamphaze=0`; he, that evening: "could street
  lights play a bit with the haze as well?"): round each lit head a soft glow facing the camera and under it rays of
  light to the ground (an hour on: "make the more directional so that light up as a gradient to more far away as a ray
  of light, like sun shafts"; `src/world/lightrays.js`: a sheet turning about the upright, bright at the head and
  fading down, cut into rays parting from a point over the lamp), stronger where the haze round the lamp is thicker
  and gone where it hides the lamp; one piece of quads a map square, shaped on the graphics card, one program, pages
  with the richer look only. The sheet is drawn from both sides (`DoubleSide`): turned to the camera its triangles
  face away half the time, and the first cone of that evening never showed. Their pools of light on the ground go
  through `fogBlack` there. The kart track's neon tubes throw the same rays in their own pastel (`?lamprays=0`). A lamp with others within 45 m of it in
  its piece fades out from 50 to 240 m away, wholly from three neighbours on, a lone one stays (he, of a street's row piling
  up at its end: "they all combine and look to be like the sun ... some lonely ones would be fine to keep"; `crowd`). All of it softer since 16 Dec 2026 (he: "reduce the lamp
  rays effects globally"): the rays a half, the glow round a head three quarters, the kart track's tubes' rays at 0.6
  where they were 1.2 ("you can reduce the light rays effect in the kart track"). The street lamps' rays reach a tenth of the way down
  and their glow is 0.6 since that evening (he: "decrease street light glow ... no large rays from them ... the ray length
  can be like 10% what it is now"; `addRay` in `props.js`).
- Neon lamp posts round the kart track (`src/world/rpl/lamps.js`; `?lamps=0`; he: "add some neony lamp posts in some
  places around the track, so it would enhance the mirroring from the car's roof. currently if i drive under the start
  line, there is just the exactly nice effect"): a dark post every 60 m, inside the bends and in turn along the
  straights, 3.6 m clear of the tarmac, its arm's end over the track's edge, and under the arm a level tube of unlit
  pink or cyan, 6.6 m up (its box of soft light went on the evening of 15 Dec: in the near haze it showed as a pale
  block, he: "the led lights and also the turn arrows have a bit of a background to them"; the finish's glow lights it). A tube ran down each post too for a night; he, the next morning: "the
  current lights, remove the vertical parts and leave only the horizontal lighty parts and then perhaps catenary", and
  when the posts had gone with them: "actually the posts can remain, just do not add vertical lamps". From each tube
  to the next hangs a thin dark wire, sagging as a hung chain does (2.5 m at most, its lowest point 4 m over the
  ground), crossing the track where the lights change sides (none over the gravel loop). It carried small bulbs for
  an hour ("you can remove the lights on the wire"), and went itself that evening ("also you can remove the
  wires/cables/ropes"; `?catenary=1` hangs it again). Two pieces of copies for all of it, no
  light of their own; the posts stop a car. A post is left
  out where another stretch of the track or the gravel loop is within reach.
- The track's things mirror the place too (`SHINE` in `src/world/rpl/wraps.js`; `?shine=0`; he: "review all the other
  elements as well, like the wrapped and non wrapped tires, the barriers ... have some mirror reflections"): on a
  computer the stretch film of the wrapped stacks and blocks, the black tyres and the lamp posts are materials that
  read the one environment the cars' paint mirrors (the film glossy, the rubber dull, the posts painted steel). Two
  programs more on such a page, nothing drawn for it; a phone keeps the plain ones.
- Dust in the low sun and drifting leaves (`src/world/rpl/motes.js`; `?dust=0`; the look's `dust`, `speck` and
  `leaves`): one piece of 420 points (166 on a phone) in a box of 26 m that goes with the camera, moved by the graphics
  card from the clock, nothing worked out on the page; only within 450 m of the kart track, half of them under full
  sharpness and none on the bottom rungs (`applyFx`), and not in the looks the car's paint mirrors. He, an hour on: the
  dust "a lot smaller specks" (`speck` 0.35), and the leaves "fairly one dimensional": those are now sixty sheets of
  two triangles in a leaf's outline that tumble over two axes as they fall, lit by the side the sun is on (`leaves`
  1, under 1 fewer of them). They fall only where trees stand (he: "make the falling leaves happen only near trees"): a
  picture of 64 pixels over 384 m round the track with a soft spot of 9 m at every tree, made once in the work queue
  when the leaves are wanted, read where each leaf is.
- A fog that is all round (the look's `mist`, 0 as it stands; he: "is the haze really the fog? what if there was some
  general fog around"): the haze only begins some way off, so near things are clear; `mist` puts its beginning behind
  the camera (`placeHaze`), no new drawing. He, with the fog at 0.1 ("the fog is cool, make sure that when light is coming onto
  it, it is shown in the fog to. so if you go behind a tree a building then the ligth effects drops ... the car should
  remian fairly cripst"): the finish lights the fog round the sun by what the glow's picture shows at the sun's own
  place, so the light goes when a tree or a house stands before it (`uMist`; the shafts grow with the fog too), and
  three.js's fog lines are changed once so that a fog beginning behind the camera is at two fifths right before it and
  whole from 30 m (`fog_fragment` in `src/main.js`; a page without `mist` draws as before). His fourth line (17:51,
  "and once again new defaults") is option 2 now.
- Far things kept in a near haze (the look's `haze2`, FAR TREES KEPT TO, 0 as it stands; `HAZE.keep`; he, of HAZE TO:
  "i would like to bring it as in as possible, to get some of the light rays go through, but i dont like that the
  scenery gets totally cut a bit far away ... the haze starts stronger from the beginning and then if the meters are
  close, you'd still keep some of the trees for longer distance"): with `haze2` past `haze1` the haze rises fast to
  two thirds by `haze1` (four fifths until the evening of 15 Dec, he: "the far away trees ... are very light, a bit
  ghost-like") and the rest takes till `haze2`, and the far rows are held at the haze of the rows before them, never paler and never darker (the look's `ftone`, FAR ROWS HELD, 0.55: the share of the last third of the haze left out past `haze1`, which is the fog's beginning's fraction as `haze1` is its end's; the plain haze, `haze2` under `haze1`, holds at 0.7 of its end, `?plaintone=0` not; he, that night: "no farther rows of trees are darker than the ones before it (potentially maximally the same)", after a darker colour of the haze had made the last rows the darkest), so the far wood stays as
  shapes. The map loads
  and draws to `haze2` then, which is what it costs. No value reaches the programs for it: on a page with a place's
  haze the fog's end is whole metres and what stands after its point is `haze1` as a share of it (`fitFar`, and the
  fog's lines in `src/main.js`), so nothing may set `scene.fog.far` there but `fitFar`. The shafts reach further
  across the frame since then and their slider goes to 5 (he: "try add more effect to the sun shafts").
- The haze with the sun at the camera's back (`HAZE_BACK`, `COOL_FOG` in `src/main.js`; `?hazeback=0`; he, 15 Dec, with a
  picture towards the sun and one away from it: "if the sun shines fully from the back, then i should see no lit up
  fog/haze at all?", and of a thinner, cooler haze that way "a touch more yep"): by how much the camera looks away
  from the sun (`lookSun`), the haze's colour goes two fifths towards blue-violet, the fog that is all round is half
  of itself and the thick part's end a quarter further where far things are kept past it. The whole frame's haze by
  the camera's way: three.js's own fog values, nothing new in any program, and the map loads no further.
  Two hours on ("the lilac transformation is a bit too much. also would be cool to still get some fogginess and haze
  to appear, but tuning the sliders makes it not look good when the sun is from the side or the front"): that way has
  values of its own now, the look's `bhaze` (BACK-SUN HAZE, 0.9: 1 the haze as towards the sun, the fog all round and
  the thick part's end both follow it) and `bcool` (BACK-SUN HAZE COOL, 0.12 of the way to blue-violet, was 0.4).
- Coarser ground under the haze (`setLodHaze` in `src/world/terrain.js`; `?groundlod=0`): a ground square is drawn in
  blocks of 2 from 0.72 of the haze's end and of 4 from 1.1 of it (300 and 460 m at the kart track, 600 and 1100 as
  everywhere in the town): 130 to 150 thousand triangles fewer in a frame at the track.
- Trying values (`lookGet` and `lookPut` in `src/main.js`): the address takes them by name,
  `?set=glow:1.2,blur:1,haze1:350,streak:1.5`, and `?tune=1` puts sliders for them on the screen (`src/tune.js`, loaded
  only then; a phone's fold away at the bottom's middle) with COPY for that same line. What he sends back goes into the
  defaults by hand (`LOOKS`, `HAZE`, `SHEEN`). A new value of the look gets a name there and a row in the sliders.
  The sliders lie in six groups that fold, under a search box (26 Dec 2026; Martin: "put them into roughly 5-6 collapsale logical groups for
  eassier navigation with a searchbox on top"): a new row goes into the part it belongs to in `GROUPS` (`src/tune.js`), with the other words
  somebody may look for it by after its figures. `node tools/tune-test.mjs` (a few seconds, no dev server). And whatever listens for a key
  before the page does (`capture`) leaves it alone while somebody types: `e.target.closest('input, textarea, ...')`.
  A line he wants kept beside the defaults is an option (`LOOK_OPTS` in `src/main.js`; the same afternoon, with his
  sliders' line: "lets try this as option2"): `?opt=2` starts a page with it (`__game.lookOpt(2)` in place; the panel's buttons 1 to 4 for
  them went on 25 Dec 2026, he: "you can remove the number 1 to 4 near copy button as these are not used"). At 16:37 he sent a second line ("save these settings now under
  option 2 and make 2 default that appears"): a Rapla page opens with option 2 (`LOOK_START`), and option 1, the
  values as the code has them, is `?opt=1`. The line
  stands again in `tools/look-test.mjs` (`OPT2`).
- RICH · ON / OFF (`src/richflip.js`, shown while driving only: in the garage it stood over the city list; Martin, 16 Dec 2026: "a toggle under rich 1 from where I could quickly compare with
  prerich looks"): a pill at the screen's left on a page whose address names `rich`, which reloads the same address with
  `rich` turned over and the car put back where it stood (`here=x,z,yaw`, `hereDrop` in `src/main.js` at the first
  DRIVE); the sliders' line waits as `rset` on the plain page and comes back as `set`. The looks are made when a page
  starts, so a switch in place would be every program made again.
- `node tools/rapla-look-shots.mjs <dir>` (dev server) takes the views round the track with what each draws;
  `q=rich=0` the same without, `phone` as a phone.

- The look carried to the Audru circuit (Martin, 14 Dec 2026, late: "taking all the current features in rapla and also
  settings of the sliders and implementing them in some other track, perhaps starting from audru racetrack ... perhaps
  add a separate key to test it out?"; then "implement it all behind a key and test thoroughly"). Pärnu is live, so a
  Pärnu page had it only with `?rich=1` until 20 Dec 2026, every Pärnu page's look since (Martin: "launch rich look to
  pärnu"; `?rich=0` without, a weak computer plain by `PLAIN_WHY` as in the other cities) (`RICH_LOOK`, `RICH_AUDRU` in `src/city.js`; every module asks those, not
  `RAPLA`). What is Rapla's own stays Rapla's: the kart track's woods (`woodTree`), the undergrowth, the sun's place.
  Audru's own parts, each with its switch as in Rapla: its haze (`HAZE` in `src/main.js`, 0 to 1.3 km: open fields, the
  lap's far side 750 m from the line), its damp picture (`public/data/prn/audru-damp.png`, 1024 px over 800 m,
  `python3 tools/race/audru-damp.py` from the logged drives in `/mnt/project-files/audru-lines`; `DAMP_PIC` gives the
  frame), the lit tall grass (`tallGrass` with `pic` and `tone`; colours `python3 tools/race/audru-grass-colours.py`), and
  `SHINE` in `src/world/prn/audru.js` (tyre walls, belts, rails, pit wall, boards, the banners' vinyl). The start line
  is Rapla's option 2 with four values softer (`LOOK_OPTS` in `src/main.js`: the dew, damp and sun's shafts were too
  much on wide open verges facing the sun); since 15 Dec his line of that morning ("new defaults. also do the
  implementation now in audru too") with the haze thick by 500 m and far things kept to 1.3 km (his 270 and 450 hid the
  lap's far side); his sun shafts 3.8 since the lens shuts down for an open sun (2.4 before it). The splashes (`splash.js` asks the
  damp picture of the page, `DAMP_PIC`) and the leaves (`motes.js`, a tree picture of 128 px over 900 m) go there too. The rallycross's
  gravel is damp too, in the picture's blue (Martin, 15 Dec evening: "one thing more to add to audru would also be the
  gravel dampness for the rallycross track"; `audru-damp.py` from `audrurx.json`'s borders), and the car gets wet and
  dirty there as at Rapla (`carwet.js`): that gravel is the map's grass with `world.gravelAt` over it, so the water and
  the dirt ask `groundOf` in `splash.js`, as the tyre marks and the physics do. Pärnu's sun sets over the sea as at the end of August, at 280 degrees, where the other cities have 310 (`SUN_AZIMUTH`
  in `src/world/sky.js`; Martin, 15 Dec: "move the sunset in pärnu to somewhere around here? like end of august sunsetish"). No lamp posts there (Martin, 15 Dec: "light poles can be removed in
  audru"); Rapla keeps its own. `node tools/audru-look-shots.mjs <dir>` takes the views (`q=rich=0`
  without). A new track for the look follows Audru: its own haze, damp picture and grass colours.

- The look's light part tried in Tartu (Martin, 15 Dec 2026: rolling the look out to other cities "perhaps with some
  modifications on the slider per each city", "Let's go with tartu yep", then "i would like one city to stick to one look
  ... still create some different looks for me to pick. dampness actually is out of the question ... also perhaps autumn").
  Tartu is live, so it was only with `?rich=1` until 18 Dec 2026, when it became every Tartu page's look (Martin: "i think
  we're there. launch the rich look in trt and tln"; `?rich=0` the page as it was) (a computer with two cores or 4 GB or less, the extra low setup, or a card lost while on screen or refused keeps the plain look: `PLAIN_WHY` in `src/city.js`, 19 Dec 2026, an older laptop that could no longer start; `?rich=1` or GRAPHICS HIGH gives it back) (`RICH_TARTU` in `src/city.js`; `LIGHT_LOOK` in `src/main.js` is what a Tartu
  page takes: the finish, a town's haze, the sky's clouds and warmth, the fog's values, the fuller crowns). Nothing of
  the tracks' heavier parts (mirror, damp, gloss, dust, wet car) and no damp in any of its looks. Its looks to pick
  one from are `LOOK_OPTS` 2 to 5 (golden evening, clear day, overcast, autumn); when he picks,
  that one becomes `LOOK_START` and the others go. Every look keeps the haze thick by 650 m at most and far things
  kept to 900, so a computer draws to 1 km where it drew 5.2 (pieces in a frame a third fewer at seven views, triangles
  a fifth); a phone loads 520 m anyway, so its memory does not drop (iPhone trip across town 740 / 717 MB at most,
  Toomemägi lap 787 / 794): a phone saves memory only from a haze ending under about 440 m. The look's `autumn` and
  `bare` (`TREE_LOOK` in `src/world/realtrees.js`, two values every tree program reads, 1 and 0 as before) turn the
  broadleaves gold and thin the crowns. `node tools/tartu-look-shots.mjs <dir>` (dev server) takes Tartu's views with
  what each draws; `q=rich=0` without, `q=opt=5` a look.
  Then, one at a time (he, that evening: "i think mirroring would be the next major step?", "next up road gloss. perhaps
  we dont even need dampness here ... build one by one and test"): the cars' paint mirrors the streets as at the tracks
  (`REFLECT_ON` follows `LIGHT_LOOK`; 5 to 25 % more pieces a frame at four town views, the iPhone's memory unchanged:
  720 MB across town, 783 on the lap), and the dry tarmac's gloss and the sun's streak (`SHEEN_ON`; `WET_ON` keeps the
  film, the dew and the damp the tracks' own, `DAMP.film` and `.dew` 0 on a Tartu page). The gloss is less on the
  Toomemägi lap's worn line by the look's `lgloss` (he: "on the track the ideal line less glossyness slider"): a
  picture of the line's wear, `public/data/toome-gloss.png` (1024 px over 1300 m, red where nothing is worn, as the
  damp picture's red; `python3 tools/race/toome-gloss.py` after the line's bake), read through `DAMP_PIC` at a
  strength of 0, so nothing of it is damp. `lgloss` works on the tracks' damp pictures too (1 as before).
  His one look since 15 Dec late (he: "tartu defaults." with his line; the golden evening, clear day, overcast and autumn
  looks went): `LOOK_OPTS[2]`, the haze thick by 240 m and far things kept to 330, so the map loads to 410 m and a phone
  holds less (iPhone trip across town 709 MB at most, Toomemägi lap 756). And the road mirrors (he: "i would like to bring
  the mirroring to the road too ... tarmac mirror (thin), mirror on the racing line, mirror patchiness (broad)"): the
  tracks' `film`, `line`, `rough` and `patch` on a Tartu page (`FILM_ON`), a dry road's mirror with no damp, dew or
  puddles; `line` only on the Toomemägi lap, where its gloss picture is.
- Tallinn has Tartu's look (Martin, 15 Dec 2026 late: "in the way we have added the new look in tartu, add everything in the
  same way to tallinn too, with same parameters, etc. track specific stuff both for velodrome and pirita kose"). Tallinn is
  live, so only with `?rich=1` until 18 Dec 2026, every Tallinn page's look since, as Tartu's (`?rich=0` without) (`RICH_TALLINN` in `src/city.js`; code that is the same for both towns asks `RICH_TOWN`):
  Tartu's values at first, its own line since 16 Dec (`LOOK_OPTS[2]` under `RICH_TALLINN`; he: "could you save this for tallinn"), its haze, mirror, dry gloss and the road's thin mirror.
  The racing line's picture is both laps' in one, `public/data/tln/pirita-gloss.png` (2048 by 1024 px over 2432 by 1216 m,
  the lap and the velodrome inside it; the velodrome's straights, which its bake hardly wears, carry the line's middle at full as the bends do (Martin, 16 Dec: "the ideal line less mirroring to work on the straights as well"); `python3 tools/race/pirita-gloss.py` after either line's bake; `DAMP_PIC.asp` is its
  height to its width, read by the ground as `DAMP.asp`). The velodrome's banked track is a model of its own, not the
  ground, so the gloss, the sun's streak, the thin mirror in patches and the line's less of them are lines in its own
  program (`src/world/tln/velosheen.js`; the tunnels' floors keep the plain one). `node tools/tallinn-look-shots.mjs <dir>`
  takes the lap's and the velodrome's views (`q=rich=0` without); `tools/look-test.mjs` has a Tallinn case.

  The houses' windows mirror the street (`src/glass.js`, `GLASS_ON` in `src/main.js`; the look's `glass`, WINDOW MIRRORS;
  `?glass=0`; he, 16 Dec 2026: "tartu windows and glass to mirror as well?"): nothing marks a painted pixel as glass, so
  a plain (Lambert) material takes the environment where its colour is a dark blue or violet on an upright surface,
  within 220 m, by lines behind a define the kind's shared hook sets (`MeshLambertMaterial.prototype.onBeforeCompile`:
  no program more; a material with a hook of its own is left plain). A dark blue-grey pole mirrors too, by its own slider
  (the look's `glasso`, OTHER GLASSY PARTS; he: "some house fronts and barriers have moved to glassy ... configure the reflection rate
  of the non-window parts"): a window is a pane darker than the painted front round it (the picture's coarse level there,
  one read more where glass's colour is), and a surface with no picture or a front of that colour all over is the rest. A pane
  bluer than the front round it counts too, and a pale sky-blue pane is glass (he: "on some building the windows are not
  mirrored, but some parts around it are": Playtech's pale panes were too light for glass, and the darker blue-grey
  tiles round them read as darker than the front's coarse level there, a halo round each window); only a pixel blue
  itself is a window (b/(r+g) from 0.68: the hand-built houses' grey-blue panes are 0.75 to 0.86), so a wall beside a
  warm lit window is not. Teal and grey glass count as glass too, and a hand-built glass wall with no picture (Orident's
  curtain wall) says it is windows by `userData.glassWin` on its material (a uniform, no program more; he: "the special
  build house windows are not mirroring"). And the
  street lamps in the haze (`LAMP_HAZE`), `fogBlack` and the trees' shadows from their flat pictures (`FLAT_SHADE`) are
  the towns' looks' too (`RICH_TOWN`, Tartu and Tallinn): two programs more.
  And Rapla's greenery at Tallinn's two laps (Martin, 16 Dec 2026: "the nice rapla grass to velodrome and new trees and
  undergrowth to the forest parts of the race track", then "possible to preload when city is being loaded ... waiting 2 sec
  more behind the loading bar is better than issue later on"): the velodrome's inner field has the track's lit tall grass
  along its edge (`tallGrass` with `colourAt` from the field's own lawn, `bandOk`, `lift`; `?tallgrass=0`), and the woods
  along the Pirita-Kose lap have Rapla's wood floor and young trees (`src/world/trackwoods.js`; `?woodfloor=0`). Where
  the wood is comes from the map's own trees, the houses and the roads: `python3 tools/race/track-woods.py pirita` (a 4 m grid,
  `public/data/tln/pirita-woods.png` with the ground's heights in it, and the stems near the wood in `pirita-woods.json`;
  run it after a new bake of the lap's squares). Pirita's own big trees are as they were. Both are built while the garage
  is up (about a third of a second here) and their pictures sent with `sendTex` (a job's `jobs.upload` sends nothing
  while nobody drives: `buildWoodFloor`'s `send`), so a lap builds and sends nothing for them. A tight phone has the
  floor's look and the young trees, no plants on it. iPhone 13 lap: 506 MB at DRIVE (486 without), 600 at most (556).
  The same floor at the other cities' laps (Martin, 16 Dec 2026, that evening: "could you add the beautiful undergrowth
  layer that we added to rapla and pirita kose, also to: tartu toomemägi and majoraadi and ülenurma sides and ends of
  airstrip. tallinn velodrome. pärnu both tracks aswell"): `AREAS` in `src/world/trackwoods.js` (Tallinn: Pirita-Kose and
  the velodrome in one area; Tartu: Toomemägi and Majoraadi, whose park woods count at 3 stems in 20 by 20 m and 8 to 10 m
  from a house; Pärnu: the Audru circuit and its rallycross), each baked by `python3 tools/race/track-woods.py <area>`,
  all built in the garage; the ground reads one mask, so the area the car is in puts its own there (a uniform's value).
  The drag strip's area (`drag`) has no wood: only the field litter below. A new lap gets a line in both.
  And the open fields near every lap have a floor of their own (Martin, 17 Dec 2026: "ülenurma and some audru parts did
  not get the littering ... is there some other nice litter types that could exist also on open grass fields?", then
  "add them also to velodrom inside and also to the tracksides where ever it makes sense ... photorealistic, but still
  fitting into the surrounding"): the floor mask's blue (within 160 m of a lap, a phone's 110, no wood; 80 and 64 until he
  asked "does it cost much to extend more out": it costs no frame, the garage's build a little, the areas' boxes 170 m
  past their laps) and `fieldLitter`
  (`FIELD_GLSL` in `src/world/terrain.js`, in the ground's program): broad stretches of pale thatch, deeper clover and
  fresher sward from the noise sheet, bare worn earth here and there, molehills (one or none in a 9 m square, where
  moles are), seed heads and the last flowers near the camera in some stretches, and the field's own picture near the
  camera (`meadowTexture` in woodfloor.js: blades over dark gaps, small lain-over tufts of thatch, clover, moss, a few
  leaves and stones; 512 px over 3 m, a phone's 256, its alpha the seed heads), at the photo's shade. A field of grass
  laid by hand gets it with `fieldLitterOn(material)` and an `aField` weight on its geometry (the velodrome's field round
  the pitch; on the pitch a kept field's, `aField` under 0: no bare earth, molehills or flowers; one program for all such). The look's `mfloor` (FIELD LITTER, 1). Rapla's
  floor has it too. No piece, model or drawing more.
  And round the big map's named spots that no lap's area covers (Martin, 17 Dec 2026: "adding the nice grass with litter
  to the grass around all the spawn spot on every map"): each is an area of its own round one point (`SPOTS` in
  trackwoods.js and in `tools/race/track-woods.py`, `spots` bakes them all, 2 to 3 KB each), its floor's mask alone and no
  plants; Rapla's town spots too, with the kart's floor (undergrowth.js `own`) one of the masks the ground is given. A new
  map spot gets a line in both lists.
  And the grass of the squares players drive most (Martin, 17 Dec 2026: "consult the heatmap. check the most driven roads
  and at least make the edges of these roads get the nice grass?", then "extend nice grass behind the tv tower"): `python3
  tools/race/driven-mask.py` reads the live /stats heat map (250 m squares, all days) and writes each city's `driven.png`
  (a few KB, two pixels a square: red how much litter, green how wild) with the map spots' grass whole out to 350 m; the
  ground reads it beside the area's mask (`WOOD.drive`, `WOOD.drect`, loaded in trackwoods.js), the field litter on grass
  alone, half of it and no bare earth, molehills or flowers towards the town centre (a kept lawn). Tartu, Tallinn and
  Pärnu (Rapla has no heat map). One sampler more in the ground's program, no program. Bake it again now and then.
  And the ERM jump's landing ground (Martin, 17 Dec 2026: "the whole erm jump landing area ... could use the undergrowth and
  nice grass"): an area `ermland` of its own, three lines west of the roof out over the pit and up its banks
  (`src/race/ermland.json`, `python3 tools/race/track-woods.py ermland`), plants and all, built in the garage with the laps'.

- Nothing in the woods changes in one frame (Martin, 17 Dec 2026, with a recording of the Toomemägi lap: "the tree shades
  etc and trees changing is failry quick ... a bit too sudden steps", then of five ideas "do em all?"): a tree turns
  between its leafy and its far form by a screen pattern over a band a tenth of its distance wide, at a distance of its
  own (`src/world/treefade.js`, `?treefade=0`; the deep trees left out far off too); the leafy distance slides to a new
  one at 14 m a second, not in the speed cut's steps (`easeLeafy` in scenery.js), and the small far things the cut leaves
  out go a share at a time (`speedCutStep` in main.js); the far views' tone is each species' leafy one (`IMP_TONE` in
  realtrees.js, measured side by side 85 m off; `?imptone=0`); the sun's shadow fades out over the last 14 m of what shows of
  its box (`?shadowedge=0`; `src/sunbox.js`); a tree's sun ray comes in over 1.2 s and goes over 1 s (`life` in sunrays.js). No program more. And
  every tree in the shadow's box casts, not only the leafy pool's (`BOX_CAST` in scenery.js, `?boxcast=0`; his second
  recording: a tree deep in a wood cast only within 18 to 25 m and the rest within the leafy distance, so its shadow came
  onto the road whole at a fill): flat pictures, 390 to 640 of them at Toomemägi for 140 to 240, drawn into the kept shadow. A
  new thing that switches form or is gathered anew as the car goes fades the same way.
- The towns' near trees and bushes made to fit in (Martin, 16 Dec 2026, of Tartu's bushes and trees and Pirita-Kose's:
  "very contrasty and prominent and not that well fitting in ... more see-through parts ... the tree fix went to other
  cities as well, where the green part starts from higher up? ... toned down a bit from color and contrast wise"). The
  spruces grown in a wood (`WOOD_GROWN`) are the towns' too (`RICH_TOWN`; the moss stays Rapla's), so a spruce in the
  Kloostrimetsa woods or a park's stand is bare below and a lone one by a street green from the ground or a fifth up.
  And three values of the look in `TREE_LOOK` (`src/world/realtrees.js`), read by the one tree program every tree, bush
  and hedge is drawn with: `tcon` TREE CONTRAST (the leaves' lights and darks drawn together round a leaf's usual
  brightness, a power of it, and the side away from the sun given some light through the crown), `tsat` TREE COLOUR,
  `tfit` TREES IN THE AIR (a veil of the haze's undarkened colour, `uAir` from `fogPut`, two fifths of it on the
  nearest leaves and whole from 60 m). 1, 1 and 0 as before; the towns' line 0.6, 0.8, 0.25 (my picks, from pictures).
  No program, picture or piece more.
  Every other plant takes them too (he, that afternoon: "review each kind of bush and other greenery ... all the new
  undergrowth seems to be lacking it"): the hedges, the map's bushes, the hand-built places' bushes and thujas
  (`leafyPlants`, areaKit), the wood floor's scrub and the young trees are drawn with the trees' own program already; the
  wood floor's ferns and bilberry and Rapla's far trees' views get the same lines from `treeTone(material)` (one kind
  key for all plants, so the ferns and the bilberry still share one program: a Tallinn page 91 programs with and
  without). A new plant material on a page with the richer look goes through `treeTone`. The grass blades and the logs
  do not.
- Clear mirror water, every city behind `?water=1` (Martin, 15 Dec 2026: "the vaporwave water was one of the main
  highlights initially, but perhaps this would be a great option to add immersion and realism as it is essentially a
  mirror"; `clearWater` in `src/world/scenery.js`): water's index and no metal where the vaporwave water was half metal,
  ponds nearly glassy, the river a fine ripple, the sea and big lakes a light chop (a second read of the one ripple
  picture, turned), the ripples calming with distance. It reads the one environment the paint reads, and where the car's
  look round is kept up it reads it as seen from where that round was taken (`envAt`, `reflect.at`), so the banks stand
  about where they are. Without the look round it mirrors the sky alone.
  Round two the same evening (he, at a Tartu bridge: "any structures in the water (liek the bridge and the parts it is
  sitting on) should also be mirrored ... this kind of woven look to it? like squares ... they should be less even in
  places and some parts are really still", then "add all the tweaks directly under rich=1, no water tags needed"): every
  page with the richer look has it (`WATER_CLEAR` in `src/main.js`; `?water=1` elsewhere). The ripple picture of clear
  water is swirls of warped noise (`swirlTexture`, 256 px), its alpha the stillness: broad still stretches where the
  ripples go to a twentieth. The water reads the cube at 1/`mirror` (`WATER_GAIN`, as the pools' `DAMP.gain`). And a
  true mirror on computers (`src/world/watermirror.js`; `?watermirror=0` the cube alone): the scene drawn once more,
  thinned (`WATER_THIN`, through `haze.aside`), from under the plane of the nearest level water in view within 600 m,
  into a picture of half the frame (about 4 MB at 1080p), read projectively by the water with the swirls bending it;
  the cube stays where it has no picture. It gives way to a frame that sent something, and is a `HOLD` step after the
  car's mirror. No program more (Tartu 89/89 with and without); about 100 more pieces a frame while water is in view.
  GOTCHA: a material's `onBeforeCompile` sees `#include <...>` lines unexpanded, so a replace inside a chunk's text
  does nothing unless the include is expanded first (`waterHook` does, and warns of a line it did not find): the first
  round's parallax, second ripple and calming never ran.
  The water's cube fades as the paint does, and the picture it fades from was taken at another spot: it is read with that
  spot's own parallax (`reflect.wasAt`, `uWaterWas`), or the mirrored banks jumped at every change of the round (he, 16
  Dec, with a recording on the Emajõgi: "somewhat jumpy"; a jump every half second in the river's mirror of the far bank).
  The true mirror is six pictures a second, not one a frame (he, the same morning: "optimize the true mirror as much as
  possible ... as low rate as possible with fades between"): two fifths of the frame's size (a sixth of its pixels),
  drawn in a frame where the car's look round draws nothing (three frames' wait at most), three pictures in turn as the
  look round's are, and the water fades from the picture before to the new one, each read through its own matrix; the
  hold's step is two a second, no longer off. About 8 MB on the card at 1080p for the three.
  Drawn only for water the frame showed (16 Dec 2026, the night's optimizations; Martin: "make sure they are not
  loaded or bringing excessive weight if they are behind something"): each piece of water asks the card while the frame
  draws it whether any pixel of it came through (an occlusion query, `watch` and `seeing` in watermirror.js), and water
  behind houses, under a deck or past the haze's end (`reach`) gets no mirror. The river and the sea are cut in squares
  of 320 m (`waterTiles` in scenery.js; the Emajõgi was one piece 22 km across, in view from anywhere), and the mirror
  draws only the box of the frame where the seen water stands, its camera's projection cut to it (`boxOf`; the water
  fades to the look round past it, `uWaterRect`). A Toomemägi lap: 18 mirror drawings in 150 frames before, 2 after.

## The garage of three countries, live with Finland (26 Dec 2026)
Martin picked it out of clickable drafts ("yep i think we have a winner"): TRACKS, FREE ROAM and MAP over a row of cars and DRIVE. `GARAGE_MAP` in `src/city.js` is the one switch (`&garage=0` the garage of before, which is
what an older test that clicks `#cards` or `#carlist` wants in its address); `src/garagemap/` has it all, `index.js` the page, `data.js` what it knows.
- A new track, place or city is a line in `data.js` (its type, its shade within the country's colour, its places for people who do not race, the main one first), its outline in `shapes.json` (a line in `tools/garage-shapes.mjs`, which draws it from the lap's own course; run it again after a course changes) and its pictures in `public/garage/`
  (a track's twice: `<id>.jpg`, 1280 wide, and `m-<id>.jpg`, 800, which is what a phone short of memory shows);
  a new city also gets its landmark in `MARK` there, the last card among its tracks (27 Dec: "in every city one free roam landmark"), no lap and no clock. `public/data/garage/<city>.json` is the neon road map. A city or country behind a key of its own shows nowhere without it, its name neither.
- Laid out anew on 27 Dec 2026 (he: "a combo of the current and the previous layout", then "you can switch this live already"; `row.css`): one city's tracks in a row with the picked one larger, at the right the open country's
  cities as pictures, two a row, its panel ending level with that row; at the foot the picked car large, the others in two rows, DRIVE over SUPPORT, each as high as the row of cars beside it. All of it keeps to three columns (`--l`, `--w`, what is left).
- The page keeps no pick of its own: a press goes through `pick` in `src/main.js`, the track cards of before still say what DRIVE does, and a place picked in another city goes along in the address (`at`).
- While somebody drives it rests (`rest` there, `menuGone` in `src/main.js`; 28 Dec 2026, an iPhone 13's crashes just after DRIVE): Safari's engine keeps every `<img>` unpacked for the whole visit, seen or not, 25 MB
  of the garage's. So its two maps go, and on a phone short of memory (`smallPhone`) each picture gives its address away until the garage opens again (`open`): a new `<img>` there needs nothing for it. And nothing is
  loaded to lie behind it: a city's still picture (`STILL_PIC`) is the garage of before's alone.
- On an iPhone, an iPad and a phone short of memory it lies still (`calm`: the end of `row.css`, `light.js`; the same day; per 100 iPhone visits 3 pages had died in the garage before this one, 4 to 9 since): the part of an
  iPhone that draws the 3D holds what a page shows too, as pictures, and is ended at some 300 MB. Whatever fades, blurs or is painted in each frame is one more there, as big as what it lies on: a track picked was 70 MB of
  them for half a second and is 27, and the page was painted 55 times a second with nobody touching it. So nothing new there fades or moves by itself on such a phone, unless a script moves a small thing of its own:
  `only=still` of the test below.
- A card says "Race on" while one is on there (the picked one in its lower right corner), its city's picture the same under how many are online, and neither anything else ever (29 Dec 2026, Martin; `src/race/racelive.js`, read by the page and by the rooms' `/api/online` alike). Which track a city's online races are on is `raceGid` there: a city whose races
  move, or a new one, gets its word in it. `only=race` of the test below.
- Buttons have no borders and no yellow; two sizes of phone, 844x390 and 800x304, lying down. `node --import ./tools/draw-nothing.mjs tools/garage-map-test.mjs only=<part>` (dev server, a minute or two a part, side by side).

## Buttons and full screen on phones (26 Dec 2026)
Martin: "some buttons like options etc some times do not react on iPhone. Also check full screen thing". A browser sends no click at all for a tap while another finger is on the glass (GAS held), nor for one that slides.
- `src/taps.js` makes the click itself as the finger goes up, for whatever listens for `click`: a new button needs nothing. A new list that a finger scrolls goes into `SCROLLS` there, or a drag in it scrolls nothing.
  Something held down, not tapped, is a `[data-ctl]` (`src/input.js`).
- Heights on the screen are `var(--vh)` and widths while driving `var(--vw)` (`src/style.css`, its head), never `vh` and `vw`: an iPhone counts those as if the browser's bars and the notch were not there, and the HUD ran over
  itself. `node tools/iphone-bars-test.mjs` after a new thing on the driving screen.
- A phone whose screen will not turn (auto-rotate off, Facebook's own browser) plays the game lying on its side in a frame (`src/turn.js`, `public/turned.html`; 28 Dec 2026, Martin, of a player's picture of the turn-your-phone screen: "yep improve"):
  by TURN IT FOR ME, or by itself after two seconds on its side. In the frame every size, media query and finger is a phone's held sideways, so new code needs nothing for it, but full screen is the outer page's (`TURNED`) and `window.top` is not the
  game. A link out is always `_blank`. /stats counts `turned`. `node tools/turn-test.mjs only=screen|held|button|wait` (dev server, half a minute each).
  An iPhone held upright does not start the game until it lies on its side (`onItsSide` there; 30 Dec 2026, Martin's picture of a blown-up strip of that screen in Chrome): its browser waits for the page to lay itself out
  anew as the screen turns, and a start in full swing holds it for seconds. So a test that opens an iPhone's page upright turns it first.
- An iPhone lets no page go to full screen. FULL shows a card there (`src/iphonefull.js`): a swipe up sends the bars away, Add to Home Screen does it for good; /stats counts whether the swipe did (`barsAway`, `barsKept`). For the swipe the page is
  tall behind a fixed body, so nothing may count on `scrollY` being 0. `node tools/tap-test.mjs`, `node tools/iphone-full-test.mjs` (dev server, under a minute each).

## The drone one flies (29 Dec 2026)
Martin: "drone flight ... pressing D makes the cam go up ... the controls control the drone", desktop only, every city; 1 and 2 are up and down, 3 and 4 left and right without turning. `src/drone.js`; the C view from high up is still `drone` in the code, OVERHEAD to players.
- While it flies `drone.body` stands in for the car at the ground under it (`FD` in `frame`): the map, places, plants, the sun's shadow and the dial map go round that. So something new that goes along with the view takes
  `WV || FD || car`, and something that is the car's own (its lamps, its mirror, its sound) stays with `car`. It reaches 500 m from the car and 80 m up: the map round the car is kept (300 m), and past the haze nothing is loaded.
- Its keys are caught before the car's (a listener on the way down): a new key that means something in the air goes there, or it still acts for the car. Back from far off the view stays dark until what stands near the
  car is laid again (`settle`, some 0.6 to 3 s: parked cars, fences and litter came in before one's eyes for a second), and a lap's map is kept meanwhile (`groundHold`). The wheel is its lens, 0.6 to 50 times (`lens`), and a long one
  has a blur of its own, sharp at what stands in the picture's middle (`tele`, `sight`; `look.focus(d, t)`), whatever the look's LENS BLUR. It lands by `drone.land(true)` for whatever takes the car or the view
  (a jump, the garage, a race's grid), and does not go up where the car is somebody's (`droneMay` in `src/main.js`): a new race, lift or ride gets its line there.
- 7 sends it up and 8 fixes its shot (30 Dec 2026; Martin: "fix the cam in its place with a button and take over the controls of the car", "have an option for drone shot and dron fix toggle to be near each other"; `hang` in `src/drone.js`):
  the drone goes along with the car from where it hung, over or nearer past a house between them, and the car is driven, so `body` is null and `drone.flying` false while `drone.on` is true: what asks whether the car's keys are its own
  asks `flying`. O is the options, P the drag strip's practice, as before the drone.
- 9 leaves its camera standing where it hangs and the car is driven, in the picture or far out of it (the same day; Martin: "the drone shots stays where i put it"; `drone.stays`): `body` is then a point some way before the camera and never
  moves, so what is laid finely stays with the picture, and the map comes in round the car too (`too` of `world.update`). A new hand-made place needs nothing for it (`placesByCar`); something laid near the view that follows it goes into
  `NEAR_VIEW` there. What is the car's own on the screen (gauges, dial map) asks `drone.stays` before it takes `FD`. D is 7's twin where the arrows drive, RESET in its line puts it where it began.
- One's own car is heard from where that camera is (the same day; Martin: "a nice long low shot and the car coming toward or going awa"; `src/audio-ear.js`; `?dronesound=0`): level, air, the time sound takes and so the falling note,
  its side, a house between, more of the street's ringing the further off; past 30 m it fades more slowly than in life (1 Jan 2027, he: "turn abit the volume up when the car gets more far away"; `SHORT` there). It is put in between only while the drone has the view (`drone.ears`), so the car's own views sound as they did; a new sound of our car needs nothing for it as long as it goes
  into the car's bus or `space.burst`, never straight to `master`. `node tools/drone-sound-test.mjs` (no page, seconds); to hear it `tools/engine-space-demo.mjs <dir> cgt --by=260`.
- 0 finds a shot for itself and leaves the camera standing as 9 does (31 Dec 2026; Martin: "some very picturuesque stunning shot. moreoften thsat not try to find a long shot with high zooml far away, that gives some nice foregroudn and
  background"; `src/scenic.js`). It knows no place by name: squares of 3 m round the car say where it could stand and what is before and behind the car, and the best few are really drawn, 192 by 108 dots, in the dark. So a new place needs nothing for it;
  what makes a picture good is the two lines of `score`, and a change there is judged by pictures in several cities, never by the figures.
- Through its long lens a car is as near as it looks (1 Jan 2027; Martin: "make the cars have theyr correct look earlier instead of the boxy one. but only in this drone look", "shift focus to car being in ther frame. even if it is
  not my own"; `src/longlens.js`; `?longlens=0`): what picks a car's form by how far off it is asks `asSeen(x, y, z, d)`, which every other view answers with `d`; a new kind of car form does too. It is sharp at a driven car in the
  picture, anybody's (`sharpen` in `src/drone.js`). And a solid car's paint tells the lens blur where it stands by an opacity a hair over 1 (`SOLID` in `src/cars/carkinds.js`): without it every car was soft there, in focus or not.
  The low and the medium mist lie round what that lens looks at, not round the camera (2 Jan 2027; he: "allow for some amount of low and medium mist to be shown there"; `lensMist` there, `least` and `under` in `src/world/groundmist.js`;
  `?lensmist=0`), at least a little of each whatever the city's own sliders say, the medium one low enough to be in the picture. Something new that lies only near the camera and would show in such a shot goes by `lensMist` too.
  `node tools/long-lens-test.mjs [city=] [shots=<dir>]` (dev server, two minutes).
- `node --import ./tools/draw-nothing.mjs tools/drone-test.mjs only=fly|walls|ways|fix|spot|scene|reset|phone [q=city=...]` (dev server, a minute a part).

## Moving between cities, rooms and tracks (29 Nov 2026)
A player can leave any place by any way out: the track buttons, H, R, a map jump, the garage's DRIVE with any
track picked, another car, watching somebody, the city button (a new page: the other city is its own map and its
own room). `node tools/switch-test.mjs` (after `npm run build`; about an hour, `only=inplace,race,finish,city,rounds`
runs its parts one by one) takes one player through every place by every way out with a second player looking on,
through the two cities there and back, and through many rounds of all of it on one page counting what the page
holds. Run the part a change touches when it adds a place to be in (a new track, stage, mode) or a way out of one,
and give the new place a line in the test's `setup` and the new way a line in its `ways`.
Pärnu, the third city (`?audru=1`, 8 Dec 2026), has the same in `node tools/parnu-city-test.mjs` (after `npm run build`;
about 45 minutes, `only=flag,garage,trips,places,race,board,lap,stats`): the flag off, every trip between the three
cities, every place at Audru by every way out, a race, the boards, a lap to Pärnu's room, /stats. A new place or way
in Pärnu gets its line there. Run it from a copy that nothing edits (`git worktree add`): `wrangler dev` builds again
and restarts the rooms when a source file changes under it.
Rapla, the fourth city (12 Dec 2026: the EST1 Karting kart track at Ridaküla first, the town after it; behind `?rapla=1`
until its launch on 19 Dec 2026, `?rapla=0` the off switch since), has `node tools/rapla-city-test.mjs` (after `npm run
build`; about 5 minutes): the off switch, four cities on a plain page, a Rapla page's own room, lap, stats and browser
keys, the trips by the city buttons and through the garage. Its pages and its room go to /stats under the row's `rpl`
(KART under the laps' keys, SUPERMOTO as `tl` rx:...), and `tools/board-audit.mjs` reads its room. Tests about three
cities pin `?rapla=0` (parnu-city-test, record-note-test, full-room-test, drag-pick-test, city-row-test's three-city part).
- What stands on a track for one of its laps alone stands there for the lap that is watched (31 Dec 2026, Martin: "if i watch the RX replay there are RX props shown"): it asks `seenTrack()` in `src/main.js`, which says
  whose drive it is and a replay's own track, and has a `look` beside its `tick` (that one never runs while watching) which leaves every wall of it off, as our own car may stand parked in it. A new track's rows, tapes and
  glowing edges go the same way (`trackHalos`). `node --import ./tools/draw-nothing.mjs tools/replay-props-test.mjs city=...` (dev server, a minute a city).
- What passes between cities must know every city in `CITIES` (`src/city.js`), not "the other one": the record pill
  (`src/recnote.js`), the full room's offer (`src/fullnote.js`), a drag challenge (`worker/drag.js` carries the
  city it came from and goes to), the other cities' counts, names and boards. `node tools/record-note-test.mjs`,
  `node tools/full-room-test.mjs` and `node tools/drag-pick-test.mjs` each have a three-city part.
- With two other cities their buttons are a row of their own under the track buttons (Martin 9 Dec 2026; one row ran
  under the lap clock). A new track button or anything put right under the rows: `node tools/city-row-test.mjs` (dev
  server) checks phones at 844x390 and 800x304 and a computer at 1280x720 in each city.
- Many cities in several countries, live with Finland (26 Dec 2026; Martin: "ONLINE TOTAL 50 TARTU 10 and then max 3 cities more", on phones without the three and
  "group the countries and cities to the upper line"; `src/citybar.js`, `CITY_BAR` in `src/city.js`; `?citybar=0`): a new city or country is on it by itself, out of `CITIES`, so nothing is ever listed there by
  hand and the line grows no longer. A phone has your name and those that fit between that line and GAS under it (the same night: "add my username back and in cases there is room, others too"), more by a press on it. After a new button or line near either: `node tools/city-bar-test.mjs` (dev server, a minute).
- What a page leaves in the browser for the next one belongs to one city unless it is the player's own (name, car,
  options): a key for a map's things or a room's laps carries the city (`streetlap.knocked.tallinn`,
  `kvissuroam.pendingLaps.tallinn`; Tartu's keep their old names). Both cities number their map squares and their
  things the same way, and each room has its own lap tickets.
- A way out puts the player out of whatever they were in first (`raceMode.out`, `stage.teleported`, `watch.stop`,
  the drag strip's `cancel` through `place`), then moves the car: the page still has a racer racing until the
  server answers, so a rule that asks "is this player free?" refuses the move it was called for.
- What a place puts on the screen (its lights, its list, its slip) goes when the car is put elsewhere, and a mark
  it sets on `body` goes when the connection does.
- A parked car never blocks a lap's start (Martin, 22 Dec 2026, of a bus before the SUPERMOTO gantry): a car put on a spawn
  passes through the others all the way to the line (`src/race/startlane.js`, the way to a second track's line too), and one
  standing in the last 80 m before a line is passed through by whoever drives there (`startGates` in `src/main.js`,
  `src/race/gatezone.js`). A new lap gets its line in both and a way in `node tools/start-way-test.mjs city=...` (two
  browsers, 4 minutes a city).

## Hämeenlinna and the Ahvenisto circuit, live since 26 Dec 2026 (20 Dec 2026)
Martin: "Let's go and start building ahvenisto and hämeenlinna ... the circuit deserves exceptional attention to detail ...
Keep the new city hidden under fin=1 perhaps until we are satisfied with it." The fifth city (`hameenlinna`, `HML` and
`FIN_FLAG` in `src/city.js`, map `public/data/hml/`, room `hameenlinna`, lap id `toome` as every city's), the first
outside Estonia. His brief for it (the project's `Linnaring-Finland-Start.md`): no launch, no live record changes, no
outreach or purchases, nothing from Google Street View or videos, the source pack and reference photographs never in the
build, no relaxed budgets. `tools/fin/README.md` has the data, the frame, the tools in order and the rules.
- Live for everyone since the evening of 26 Dec 2026 with Helsinki, `EE_MORE`, the city line and the city map garage (Martin: "switch all FIN=1 additions and
  the two finland cities live! ... clear best scores/times for finland"): `?fin=0` is a page without all of it, `FIN_FLAG` in `src/city.js` the one switch (the "Riga, behind
  `?riga=1`" section's city stays hidden). What stood in the two rooms until then went once (`cleanup-fin-launch` in `worker/index.js`). /stats counts them
  from that day as `hml` and `hel`, the nightly board audit reads both rooms. Tests about four cities or fewer pin `?fin=0`. A comment that says "behind `?fin=1`" is older than this.
- The lap crosses itself, the upper road on a deck over the lower one. What looks for the car's place on the lap by
  distance alone finds either road there: look only a little behind and ahead of the last place (as the test's robot),
  and keep checkpoints and gates away from the crossing (`tools/fin/ahvenisto-lap.py` picks them 70 m clear).
- `node tools/ahvenisto-test.mjs` (dev server, 3 minutes) holds the key, the ground against the measured heights, a
  bend's tilt, both levels of the crossing, the exact edges and two robot laps through the lap's clock;
  `node tools/ahvenisto-shots.mjs <dir>` takes the views. The perf check drives the lap as `ahvenisto`.
- Built since (21 Dec 2026, all hidden): kerbs, rails, the paddock's buildings, the tunnel, the city row by country, the
  map to Martin's outline of the city (37.5 km2), the façades round the square and main streets, and the roads' widths,
  Finnish lines (yellow between opposing traffic), zebras from street photos and the stone streets by the square
  and the lit tall grass along the lap in the ground photo's own colours (`tools/fin/ahvenisto-grass.py`), and since the realism run steel rails in the woods, the fence's mesh, lamp posts on the pit straight and the forest floor (`track-woods.py ahvenisto`)
  (`tools/fin/README.md` has each step). Not built yet: the worn line (after laps are
  logged), stats and the nightly board audit for its room.
- The drift layout beside the lap (23 Dec 2026; Martin: "open the barrier to allow for the drift layout too be driven in parallel"):
  the Drift Masters' course of July 2026 round the paddock's loop, from the air photo (`tools/fin/ahvenisto-drift.py`, run after a bake
  between the aprons and the photo; `src/world/hml/drift.js`). The timed lap knows nothing of it but that a car gone off round the loop
  ends its lap without a penalty called out (`src/race/ahvdrift.js`); nothing solid of it stands within 3 m of the lap.
  Its ground is the 2026 scan's alone (`tools/fin/ahvenisto-drift-ground.py`, after every bake; 24 Dec, Martin: "The drift track has some waves in
  it"): a bake through two scans makes waves wherever something was rebuilt between them. The lap's own heights stay to the last centimetre.
  In the stadium area the wheels have Rapla's lock against a slide, elsewhere in the city the town's 50 degrees (`src/race/ahvlock.js`):
  by the car's place at each step, never switched by an event, so H, a jump or a new way in needs nothing. `node tools/ahvenisto-lock-test.mjs`.
  And there alone the wheels turn against a slide at 90 degrees a second on keys (`QUICK` in `src/main.js`), not some 22: that and not the lock is what
  loses a fast slide on a keyboard (`node tools/keys-drift.mjs m3 gravel 85/0 85/90`: a driver with on and off keys, any lock and speed).
- The drift day there (25 Dec 2026; Martin: "ad all the detail of the ddirft track additions. so that both drift and track are dirvable at the same time. add clipping zones ... and
  the best scoring system"; `tools/fin/README.md`, "The drift day"): nine zones, points with a combo as the score and the judges' 100 beside it, both worked out from the
  drive alone by one file the page and the server read (`src/race/ahvdriftrun.js`; raise `RUN_V` with any figure), the points at stake until the slide ends in a straight car (a
  crash, a spin or the whole car over 1 m past the white line loses them; nothing ends a run but its finish), a board of its own in Hämeenlinna's room
  (`worker/driftruns.js`). The timed lap knows nothing of a run, nor a run of the lap. The event's things are lists in `src/world/hml/driftday.js` and Blender units, its cars
  the parked ones. The black of the slides on the road is a picture baked along the course (`tools/fin/ahvenisto-drift-rubber.py`, after `ahvenisto-drift.py`; `driftrubber.js`),
  always there, and its edges, the sign over the fork and the lit zones (`drifthalo.js`, `forksign.js`, `src/race/driftzonelights.js`) are light alone: what they show when is told in
  one place, the end of `update` in `src/race/ahvdriftlap.js`. And walls that give a little (`world.softWalls`, `src/cars/softwall.js`), there alone and never on a timed lap: another place that wants them says so by
  that one switch. A Rocket may use THRUST on a run and earns nothing while it blows (27 Dec; the sample's own flag, read by page and server alike). `node tools/ahvenisto-run-test.mjs`.
- Its tyre walls under cloth give and keep the dent until the garage (26 Dec 2026; Martin: "make bumping into these kinds of walls soft and make them transform"; `src/world/hml/softcovers.js`;
  `?softcovers=0`), on timed laps too: `soft` of `addTyreWall` (`src/cars/tyrewall.js`), any wall's that says how far each of its points may go. It takes speed as long as a car leans on it, more than the
  road costs: a wall made soft anywhere else is searched for a quicker way along it first. `node tools/soft-wall-test.mjs` (no page, some seconds).
- Its rails and hard walls take a car's speed for as long as it leans on them (26 Dec 2026; Martin: "do cheating and edge case and innovative approaches checks"; `SCRUB` in `src/world/hml/seen.js`,
  Helsinki Thunder's way): along one bend's rail an M3 was 1.3 s quicker than on the road. `node tools/soft-wall-test.mjs`. Only on the outsides where riding could win time since 27 Dec (`OUTER` there; he: "leave stickyness only to the places where potential time win and
  even there use some spin animation"), half as much elsewhere, and a hard hit throws the car off and round (`world.wallSwing`): a bend, rail or wall that moves is searched again. And the server holds a lap in both cities to the places it saw the car at, its time,
  car and name (`worker/seenline.js`, `node tools/lap-cheat-test.mjs`): a new city's room gets its name in `LINE_ROOMS`.
- The rallycross there, and three tracks on one start line (25 Dec 2026; Martin: "start whichever trac you want going over the start line and thien yiyu have options where
  turn by your won. without separate modes per se"; `tools/fin/README.md`, "The rallycross"): circuit, drift course and rallycross (`rx` of Hämeenlinna's room) share the main straight, and the
  turn taken says which it is (`src/race/ahvrxway.js`, `ahvtracks.js`). The ground it shares with the drift loop is gravel to whoever came by the gravel and tarmac to the others. So nothing there
  asks for a mode, and nothing solid may stand in its `open` ring: a list of things beside the lap goes through `rxground.js` (`inOpen`, `boxBlocks`, `clearRuns`). Its shape is
  from a model under CC BY 4.0: the maker's name over its lap times and in the garage stays. `node --import ./tools/draw-nothing.mjs tools/ahvenisto-rx-test.mjs`.
  Ground beside it that costs nothing is `src/race/ahvrxrelax.js` (26 Dec; Martin's green lines); after a change there `node tools/tapa-cuts-test.mjs track=ahvenisto` says whether a short cut pays.
  Both clocks run from the line, one alone is on the screen (the circuit's until the gravel), and the one whose road is not taken goes; the drift score beside them goes without being kept where the car stays on the circuit or takes the gravel (26 Dec, Martin's own
  table of cases, at the head of `ahvtracks.js`; `ahvturns.js`). What only the rallycross has on tarmac that it shares (tyres and tapes that push its way to the outside, a curved
  tyre wall) comes up out of the road for whoever is on its way and goes down again (`RX_THERE.up`, `W.off` of a tyre wall): nobody on the circuit meets it.
- The whole city's houses and kerbs (22 Dec 2026; Martin: "go all in on the city aswell and start doing the whole city, use
  blender for immersion", "city kerbs also should actually impact car so that it drives actually over them"): every house
  is a recipe (`tools/fin/houses.py`: its roof from the laser scan, its kind from the register, its colour from street
  photos where they show it), drawn by one program (`src/world/hml/houses.js`) with 16 shared Blender parts as copies near
  the car (`houseparts.js`); never a model a house. Kerbs and walks are one file of lines (`walks.bin`, `walks.js`): what is
  drawn is what `world.addBump` lifts the wheels by, so a change goes into `tools/fin/walks.py`, not a mesh of its own. After
  either: `node tools/hml-walks-test.mjs`, `freeze-profile route=hmltown` (and `touch`), `drawn-lap route=hmltown`.
  Lamps, poles, letter boxes, bins and benches stand where street photographs show them (`tools/fin/furniture.py` into
  `props.json`, the game's own props, so the car knocks them over).
- Its houses built since 1990 (23 Dec 2026; Martin, of Tartu's new districts: "same approach could be done for other cities as well?"; `tools/fin/README.md`):
  as street photographs show them (`tools/fin/looks.txt`), else as their district's building guide asks (`plans.txt`), else as a photographed house of the same
  years and walls (the building register has both for every house). A house that looks wrong is a line in `looks.txt` or `plans.txt` and `houses.py` again
  (half a minute, the city's squares written anew, the ground in them untouched), never a colour or a kind in the game.
- The lap's ground photo is a colour guide, not a picture (22 Dec 2026; Martin: "remove the darkess from the map layer", "use the
  ortophoto more of an indication of what is there, but add some more realistic layering on it", "the asphalt is running
  down the hill"): after every bake of the city, `ahvenisto-aprons.py` and `ahvenisto-photo.py`, then the KTX2 and
  `ahvenisto-grass.py` (`tools/fin/README.md`); and the ground's program draws tussocks over it out to 300 m (`FIN_SWARD`,
  the field's own picture read again at 17 and 29 m; `?sward=0`).
- The circuit's life (22 Dec 2026; Martin: "list the 10 things that would make the whole track experience more life-like, with
  still including a bit of artsy film like look ... implement them"; `tools/fin/README.md` has all ten and their switches):
  tents, vans, flags, swans and birds are one file of Blender units (`tools/fin/blender/life.py`) laid by rule in
  `src/world/hml/life.js`, merged by squares of ground and moved by one program from the clock and the car's place: nothing on
  the page a frame. A new thing of the kind is a unit in that file and a line there, not a mesh of its own; nothing with a
  real name or sponsor. No people at Ahvenisto (Martin, 23 Dec 2026: "remove people over all ahvenisto"): none come back.
  The film look's `halo` and `print` are 0 outside Finland.
- What lies on its tarmac beside the line, and what a car does to it (26 Dec 2026; Martin: "away from the ideal line, there is perhaps a bit of dust, some rubber bits, fine a nd a
  few coarser. driving over them kicks up the dust and throws the rubber?", then "1, 2, 3 and perhaps a not so dramatci 5 too ... make everything in belnder"; `?litter=0`):
  `src/race/litter.js` is a kit that knows no track. Its bits are Blender's (`tools/race/blender/litter.py` -> `public/data/litter/`), copies near the car written anew every 6 m, and one that is
  hit is flown by the graphics card from sixteen figures; the fine ones are strips on the road (`litterfine.js`), the dust a pool of puffs. Three programs, all made with the place. What lies at
  which metre is the place's own (`src/world/hml/tracklitter.js`: rubber out of the bends off the worn line, stones where cars run wide, earth and turf where they cut in, needles by the
  woods, two faint powder streaks). Another track gives its own list and, for its own things, a file of units and a kind's figures; never a mesh of its own. Only for the eye: no grip,
  no lap knows of it. Loose rubber and every far form leave no depth (`flat` there; `?bitdepth=1` as before; 2 Jan 2027, Martin: "marbles still are doing it to some extent"): what is under a pixel and has a
  depth of its own is lit by itself by all that works out of the frame's depths (the cars' lamps), and blinks. A new kind of small dark bits on the road says `flat: true`. The dust never makes the road paler: what lies fine is as dark as the tarmac, only what is thrown up is lighter.
  Since 29 Dec 2026 (Martin: "the main asphalt road is failry dusty ... reduce it on the asphalt circuit everywhere. add it however to the rallycross parts") a wheel raises an eighth of that dust at
  most on the circuit's tarmac (`airy`), and the rallycross's gravel has a cloud and small stones of its own (`BED`, `bed` of `createLitter`; `gravelUnder` in `rallycross.js`: on the stretch it shares
  with the drift loop only for whoever sees gravel there), out of the same pool of puffs. A place with loose gravel off its lap says `bed` the same way; how strong it is anywhere is `BED`.
  Rubber lies as one uneven ridge just outside the line in a turn, thinner on out to the edge, none on the inside, and the dust a wheel raises grows with the way from the line, a tenth by it,
  whole from some 5 m (the same day; he, with pictures: "it usually happens in the outer sides of the ideal line in a turn ... but can be a lot less dramatic", "less intense near the ideal
  line"): both are read off the worn line itself (`low`, `high`, `heap`, `airy` in `tracklitter.js`; `HEAP` how much rubber), so another track with a worn line gets them the same way.
- What the real lap has beside it (23 Dec 2026; Martin, of 35 things found in his two recordings: "do all except for 18 , 23, 33, 34";
  `tools/fin/README.md`, last section): the banks' bare earth and the mown strips are in the ground photo (`ahvenisto-earth.py`, a list of
  stretches; bare ground is gravel to a wheel), read by colour in the ground's program (`FIN_EARTH`), its crumbs, roots and needles up close
  a relief of its own (`src/world/earthrelief.js`; a picture there is read only where its dots are about a pixel, never drawn out over metres near the car); the rails stand where the recordings
  have one; everything else is a line in the lists of `src/world/hml/seen.js` by metres along the lap. A recording is for looking at only:
  no frame of it in the repository or the build. The lap's bridge stands on the scans' own ground (`tools/fin/ahvenisto-bridge.py`, then `life.py`'s
  bake); what is put beside one road there asks `clear` (`seen.js`), or it lands on the other (24 Dec 2026: "some tires under the bridge").
- Ground beside its lap that costs nothing (26 Dec 2026; Martin drew 22 lines on a picture from above: "extend some zones which will not give you a track limits penalty right away"):
  `src/race/ahvrelax.js`, a line each from one place on the white line to another, the seconds counted from it outwards. The page, the server, the races and the hidden gates all read
  that list, so a zone is changed there alone; then `node tools/ahvenisto-limits-test.mjs` (`page` for the page's lap timer too) says whether a short cut over it pays, and
  `node tools/race/pace-geometric.mjs ahvenisto` is run again whenever a gate comes or goes, or a racer who lost the connection is not found again.
- Pärnu's optimization (22 Dec 2026; Martin: "a thorough performance, hitch, smoothness, memory etc optimization in each city"), for
  every city with the recipe houses, the Blender parts and the bushes:
  - A square's houses (`src/world/tartu/houses.js`, Hämeenlinna's `hml/houses.js`) are one shape seen from afar and 160 m cells of the
    same buffers near the car (`src/world/housecells.js`: `cellBounds`, `nearer`; `?housecells=0`), so the shadow pass and the mirror's looks draw what stands beside them only. A
    piece whose buffers and program are on the card already is added with `warm.outside(fn)`, or the warmer hides it first.
  - Copies near the car (`src/world/partkit.js`, `prn/greens.js`) are sorted by distance, and the shadow pass draws those within
    105 m (80 m) alone: `onBeforeShadow` lowers the count, `onAfterShadow` puts back the one it found.
  - What a program works out for a pattern too fine to see (boards, plaster, a brick's joints) goes to its mean by the pixel's size
    in metres (`hFar`), and a heavy function is called once behind the branches, not in each.
  - A list of three bytes a corner steps by four (`bytes3(list)` in `src/world/cardonly.js`): Apple's cards take no other step, so
    the browser wrote such a list again in the first drawing that used it.
  - A picture a job makes goes to the card (`jobs.upload`, `yield`) before anything else is told of it: each square's ground mask
    was handed to the water first and went up inside its drawing. The sharp ground's tiles and the roadside props are `ahead`.
  - A loop over thousands of things written inside a generator runs slow for its first times (the browser speeds plain functions up,
    a generator's own body late), so every queued build's hot loop is a function it calls: the ground's tiles and masks, the
    woods' depth, the props' lists. `freeze-profile` over 16 ms on the drive through Mai: 15 stretches before, 1 after.
  - The hidden-things check (`src/occlude.js`) takes one new piece's box a frame, straight off its list; a mesh that draws a part of
    lists it shares gives its own box in `geometry.userData.box` (a house square's cells: the rows behind the street are left out).
  - Something read off a car's body picture on the page takes `map.userData.small` (512 px, kept on computers; `glbbody.js`): the
    picture itself is packed for the card, and from 17 to 22 Dec no parked M3 or Carrera GT was built because of it.
  And of ten ideas after it (Martin, 23 Dec 2026: "Do 1 2 3 4 5 6 7 8 10"):
  - A compact place off in a corner of the map goes with its group once the car is 2 km off and comes back at 1.6 (`src/world/farplace.js`,
    phones; `?farplace=0`): the Audru circuit, 25 MB of a phone's memory in the town. Its physics stay; `cardOnly`'s let-go lists are
    kept packed aside (`keepAside`) so the shapes can be sent again.
  - Your own car on phones and on a computer's lower rungs is drawn from a third of its triangles (`src/cars/carlight.js`; `?carlight=0`/`1`; the M3
    53 to 15 thousand), as other players' past 25 m are and every car's shadow. All by `lighten` (`src/cars/lighten.js`), which thins a shape
    whose corners each stand alone (a kit's flat triangles), keeping points, normals and pictures: the way to make any far form.
  - A square's props are in the order of 160 m cells and drawn so near the car (`props.js` through `housecells.js`), and a forged piece of over 6
    thousand triangles is cut in parts of 4 thousand, under 45 m, sharing its lists (`cutUp` in `src/world/forge.js`; `?forgecut=0`): what is behind
    the car or a house is left out.
  - The house parts' heavy units have a far form past 80 m, a phone's 45 (`tools/tartu/partsfar.mjs` after every bake of `houseparts`, Hämeenlinna's
    too: `<that>-far.bin`, which is left alone if it was made from another bake; `?farparts=0`).
  - On the lowest level a frame in Pärnu draws a fifth to a quarter fewer triangles for it (293 to 226 thousand in the old town, 250 to 188 in Mai).
- A thing of many MB that the queue lets in while driving says `userData.ahead = true` so the warmer sends its buffers
  first (`aheadOf` in `src/warm.js`): the town's house squares put 11 MB into drawings on a 1.4 km drive without it, 0.7 in all with it.

## The look built for Helsinki: real clouds, sun rays and real trees (24 Dec 2026)
Martin: "Research tree types and bushes ... Rays coming trhough small gaps between the leaves and painting the shadows ion the ground ...
revamp to the low clouds ... actually cloudy like real clouds ... medium clouds based on actual cloud type and heigths ... Priority again smooth
and hitch free". In every city that has the richer look since 25 Dec 2026: `FIN_LOOK` in `src/city.js`; `&newlook=0` without (a live city's page of the day before), `&newsky=0`,
`&newrays=0` and `&newtrees=0` without one of them. `tools/sky/README.md` and `tools/trees/README.md` say how each is made. All of it is one file of the built page
(`src/cities/newlook.js`) that `src/start.js` puts beside the city's own on such a page alone: what main.js and the modules want of it they read from `parts[CITY]`.
- Estonia's four cities have the clouds and the sun's rays for everyone since that day (Martin: "switch live the new clouds adn sun rays look in current live worlds, like tartu, tallinn and
  rapla") and the trees since the night after it (`NEW_TREES`; shown the live views with both kinds: "trees ok yes to put live"). The painted trees are what stands there with `&newtrees=0`, or when a
  file of the new ones has not come 20 s after the map (`treesBy`; `node tools/trees/late-test.mjs`): each gets the eight pictures the rays ask of a kind (`shadePainted` in `src/trees/index.js`: the leafy model itself as the sun sees it), so a new kind of
  painted tree gets its line in `PAINTED` there. Its sky keeps its colours ("sky color remains the same in estonia"). `SKY_KEPT` in `src/city.js`: the
  gradient, the stars, the slit sun and the evening band's colours are `src/world/sky.js`'s own (`SKY_GRADIENT` and the rest, the same text in both programs, so a
  change of that sky is one change), the haze and the light stay, no styles and no SKY pill; the clouds take rosier tones over `OLD` in `styles.js`.
  The low scraps hang at the town's own CLOUD HEIGHT. A tree's height is never touched there: a trunk's girth is worked out from it, and the laps' records with it.
- No tree's shade lies painted in the ground under them (the same day; Martin: "if i recall some parta have the shadows painted down?"): the air photo's midday shadows
  and crowns are lifted by the laps too with the new trees (`CALM_LAP` in `src/world/terrain.js`; `&calmlap=0`): the Pirita-Kose lap's ground as the rest of Tallinn's
  (`PHOTO_CALM`), its woods and Rapla's a floor of needles and moss, by Audru only what lies in cold shade, the circuit's grass untouched. Toomemägi and Ahvenisto had theirs
  cleared before. To see what a photo still holds: a picture from above with the copies hidden (their `layers.mask` 0) and the sun's shadow at strength 0.
- The sky (`src/sky/`): 24 clouds grown as volumes with the light walked through them, one piece of sheets at their true places 2 to 29 km off; altocumulus
  3.6 km up and cirrus 8.5 km up as two layers in the sky's program; the scraps at the treetops are the low clouds' own sheets with another skin. All
  read from pictures: nothing is worked out by noise in a pixel, so nothing grains or flickers. A new cloud is a shape in `tools/sky/clouds.py`. A cloud's flat foot has half the bright
  line its head has (Martin, 25 Dec 2026: "reduce just a touch the bottom white parts/frame of the clouds"; `foot` in `src/sky/realclouds.js`).
- Its colours are one list, `src/sky/styles.js` (Martin, the same morning: "couold perhaps the old sky colors be borught back to some extent? you can think of some
  totally new artsy styles aswell"): EVENING with the old sky's gold, pink, violet and stars mixed in (`&skyold=` 0 to 1, 0.6 as it stands), PEARL, COPPER, EMBER,
  NEON, RED SUN, AURORA (`&sky=copper`, the SKY pill while driving, both with `&tune=1` alone: no player picks a sky). A colour the sky, a cloud, a scrap, the haze or a light takes there is a name in that list, never
  a figure in a program: another style is then only a line, comes in over a second and a half and makes no program. Which one a city's pages open with is
  `SKY_FIRST` in its `src/cities/<city>.js` (Hämeenlinna's AURORA since the same day: "for ahjvenisto lets go for aurora default on now"), else the evening.
  Helsinki has Ahvenisto's whole look since 25 Dec 2026 (Martin: "Let's try adding ahvenisto northern lights look over all Finland, so Helsinki too"): that sky, its clouds, the film
  finish and the trees' colours, one block for both in `LOOK_OPTS` (`HML || HEL`). What keeps a colour of its own there is to be looked at under that light too: it has little red, so
  a fresh green stands emerald in it (`BLADE_TONE` in `src/world/rpl/grassfx.js`, set by `skyTonePut`, takes it off the tracks' blades).
- The great clouds (`src/sky/greatclouds.js`, `tools/sky/wonders.py`; Martin, the same morning: "research some of the most beautiful and stunning kinds of clouds and
  cloud formations and try to put them into the game"): storm with an anvil, supercell, roll, breaking waves, jellyfish, mares' tails, mother of pearl; and in the
  sky's program a hole punched in the altocumulus and the ring with two false suns. One piece, one program, a picture of their own that comes last. Which a sky has is a
  figure each in its style (`great`), never all of them at once; a new formation is a shape in `wonders.py`, a cell and a line in `LIST`, at its true height and distance.
  No smooth saucers one over another: the lens clouds went the same evening (he, with a picture: "lets remove this kind of clouds in general"), and no style has the supercell.
  And before northern lights what nothing lights is a black blot (he, of the scraps at the treetops: "whats the dark clouds in the pic? ... more light/white clouds seem to
  fit here better"): those are pale in such a style, the third figure of its `fxD`.
- The trees (`src/trees/`): ten kinds, their leaves lit by Blender, their crowns grown twig by twig; a map says the kind with 16 + its number in the tree's
  record (`src/trees/kinds.js`), else the tree's own place picks one. How much of the sun reaches each corner is in the shape for five ways of the sun: no
  shadow is read for a crown. Near and far form share the lines of `light.js`, so a change of a tree's colour goes there, never into one of them.
  A map square's far trees are one piece whatever their kinds (`oneFar`: a kind's views are a layer of one pile of pictures, its colours a row of one list,
  the kind a byte of the copy: `PK_KINDS` in `src/world/packcopies.js`): a phone's frame at Ahvenisto 269 pieces to 213, the same picture. A new kind is a layer there.
- A tree's shadow is one sheet with eight pictures of the tree as the sun sees it, taken at the start, with the round flecks of sun in them (`shade.js`). The size of a
  fleck is the sun's own image from the crown's height: smaller ones are lost in the shadow's picture.
- And its edge is leaves, twigs and needles, not a blur (`src/world/leafedge.js`, `LEAF_EDGE`; `&leafedge=0`; Martin, 26 Dec 2026: "instead of a quick blur transition, thre are leaf like transiitoins more complex"):
  one tiling picture of four kinds of leaf, a layer of the ground's gravel pile, says from how much of a crown on a leaf lies there. The sun's shadow picture keeps half of that and half a fixed pattern of 4 x 4 dots,
  out of which the ground works the leaf out again, so what reads that picture under trees takes four dots each way or sees the pattern, and its box moves by a multiple of four dots. A new kind of tree gets its line in `leavesOf`
  (`src/trees/kinds.js`). `tools/trees/README.md`, "The edges of their shade".
  What lies ON the ground as a piece of its own (a pavement, a kerb, tram track, paving, a crossing, a painted line) has the same leaves, on phones too, where it stood in full sun inside a tree's shade before (`src/world/leaftop.js`;
  `?leaftop=0`): by itself where its material is a plain Lambert with `polygonOffset` and it lies flat; one with lines of its own in its program, or see-through, says `underLeaves(material)`. Nothing of the trees' shade is ever painted in.
  A read of the sun's shadow in any program is `shadowRead(map, at)` (`src/shadowread.js`; the same day, Martin: "decrease the cost on graphics card?"), and any other read inside an `if` says its own level (`textureLod`): Windows takes a plain one out
  of the `if` and does it for every pixel of the screen. On Martin's Mac one drew thin dotted lines along the `if`'s edge, on both sides
  of every road, which no picture made here shows (26 Dec 2026, told from his picture and imitated: `rLod` in `src/world/terrain.js`).
- About half of the limes, birches, oaks and maples stand open (Martin, 24 Dec 2026: "could there be some which shows more branches under the leaves? ... nice shadows
  as it lets more sun gom through"; `openOf` in `src/trees/index.js`; `&opentrees=0`): the same leaves on a tree with bare boughs and sky between its clumps, a file of 25 to 90 KB
  and no picture of its own. The sun's patches on the ground there stand out by the look's `dapple`, 1.3 with these trees (0.25 in the towns, picked over the old flat sheets).
  And a third of the pines and half the spruces have more leaves close before their stems, the most of them high up (`FULL` there, `mantle` in `tools/trees/crown.py`; Martin, 25 Dec 2026:
  "occasionally from more far away however you might see the tre trunk from bottom all the way to the top"), each by its own place, so one stands among others.
  The spruces cut short beside the Pirita-Kose road are all of that form: their stem stood in the driver's view as a line to the top.
  In Riga the other pines have a lighter form of it, `pine-half` in the plain pine's own place (30 Dec 2026, Martin, at Biķernieki: "just afew more branches and leaves covering the trun from half way up"): no kind or picture more on the card.
- The sun's rays made anew (`NEW_RAYS` in `src/city.js`, `src/rays/`; `&newrays=0` the sheets of light of `src/world/sunrays.js`, whose CLOUD SUN RAYS and own strength on the mists do
  nothing here; the same day, Martin, of a yard in Helsinki whose rays began over a tree and ended half way down it: "feel free to have Creative freedom and revamp the sun rays as a whole ... when I drive under
  trees or near them I would like to see beautiful rays everywhere with nice shades too if possible on the ground ... start not from thin air", "Make sure that sun angle and sun location in
  sky are same"). One sun: the disc in the sky, the light, the shadows and the rays stand one way, and SUN HEIGHT moves them all (`sunTo` in `src/world/sky.js`). One picture of the crowns as that sun
  sees them goes along with the car (`canopy.js`), one pattern of gaps for all of them (`gaps.js`), the houses in it too. The ground, the cars, the mists and the sun's own shadow of a tree
  read it, and the finish's light pass asks it along each pixel's way (`light.js`): so a ray, the gap it comes through and the patch of sun it ends on are one thing. What is to throw shade there is drawn into that
  picture; nothing gets rays of its own. A ray near by that sweeps over the picture quicker than the eye follows it is an even light as strong (`uRaySweep`; 26 Dec: "perhaps the sunrays a touch flickering"; `node tools/trees/rays-sweep.mjs`). The ground's program has all of a card's 16 pictures with it (the test machine takes 32 and says nothing: `tools/look-test.mjs` counts them), so a new one there
  wants another's place. three.js hands every Lambert material the scene's environment by itself: the pools read that one (`envMap`), and a second name for it had cost the driven roads' grass its place.
  How it is tuned: `tools/trees/README.md`.
- A phone and the lower levels take the `-s` files; an iPhone short of memory far views of 64 px (`tight`).
- Before a change here is merged: `node tools/drawn-lap.cjs "q=city=hameenlinna" n=120 step=8` (0 programs, 0 pictures in a drawing) and `prn-phone-memory.cjs city=hml`.

## The Toomemägi and Tartu remaster, live since 24 Dec 2026 (22 Dec 2026)
Martin: "check 2291 and create new thread for non-live toomemägi improevments". PR 2291 is ChatGPT's plan (`agents/from-chatgpt.md`,
"Toomemägi visual remaster behind fin=1 with identical physics"): the lap's surroundings made better a piece at a time where
only a Tartu page with `?fin=1` showed it, until he said (24 Dec 2026) "lets move this whoel tartu new revamp to live! include Rõngu then aswell".
`TOOME_PREVIEW` in `src/city.js` is the one switch (`&toome=0` the city as it was with the engine's ideas kept, `&blender=0` all as it was); every new
piece of it asks that. What is merged here everybody drives in now.
- Nothing physical changes, or the lap's records mean another road: no wall, kerb, prop, tree, ledge, solid, deck or gate added
  or moved, nothing of the look asked by the world. `node tools/toome-parity.mjs` (dev server) holds that: the page of before
  (`?blender=0`) against everybody's, the world 16 m to each side of every 2 m of the lap, and three drives of 2.5 s through the game's own
  physics from every 80 m, Orident's glass, the props, shelters and fences with them. Run it before every merge of the
  remaster, the whole lap (three parts side by side, some 5 minutes). `prove=1` adds a 4 cm post to the second page and must
  find it. A place that builds only when several squares of the map are loaded together (Kroonuaia) comes at another moment
  on each page: the tool goes round its stretch once before it compares.
- Depth on the painted house fronts (`src/world/relief.js`): the painters (`painter` in houseskin.js, `facade` in vallistreet.js)
  note each window and belt they paint within 45 m of the lap. Every device gets shade in the same pictures (the head and
  the reveal on the glass, under the sills and the eaves, the wall's foot): no picture more or bigger, a phone holds what it
  held. A computer gets the casings, sills, heads, belts, eaves with gutters and rain pipes as shapes too, one merged piece a
  48 m of street, seen within 95 m, one Lambert material of a kind the page has. Under 2.3 m nothing stands out more than 4 cm.
  GOTCHA: a front's picture lies on the map's own wall triangles, which step in and out by up to 0.3 m, and is drawn out
  downwards where the wall goes deeper into the ground than the picture (up to a metre at the ground floor): what is put on a
  painted front asks `layOf` where the paint really is. A window painted over later (a vine, a panel) gets no shapes
  (`covers`), nor does a glass house, whose panes `src/glass.js` mirrors.
- The ground under the trees (Martin, 22 Dec, of the near-black banks by Vallikraavi and Baeri: "yep go aehad, nice"): the
  summer air photo has the crowns there, pale tops with black gaps, drawn out down every bank. Where it does (46 % of the lap's
  box; `public/data/toome-cover.png`, 4 m a pixel, in the alpha of the floor's mask, so no picture more on the card) the
  ground's program lays a park floor (`TOOME_FLOOR` in `src/world/terrain.js`): grass, leaves and earth in stretches, on a bank
  the litter laid from the side, a path up it trodden earth. `python3 tools/race/toome-cover.py` after `track-woods.py toome` or
  a new bake or photo of the lap's squares. A raised pavement's top carries a bridge top's u (`gSpan`): such an effect takes it in and leaves
  out only `gDeck` and the water.
- The steps at the first right bend are drawn by `src/race/vallisteps.js` there: granite courses, a coping, one straight
  handrail. The wall the car meets and the treads' heights are `valli.js`'s own, as they were.
- Orident (Jakobi 40) keeps its breaking glass as it is: `src/world/orident.js` is not part of the remaster.
- Everything made by hand goes through Blender (Martin, 22 Dec 2026: "also review all the elements that have been created by hand
  earlier, and use blender to convert these. essentially all of it. start with the toomemägi lap and then continue over all tartu
  map"), hidden with the rest. Headless `bpy` 5.3.1 in a venv of its own; the scripts are in `tools/tartu/blender/`, what they
  write in `public/data/tartu/bake/` (never a GLB: light-lint takes each for a car body). What a car meets stays the plain
  shapes' in every case; Blender's are what is drawn. Three ways:
  - Street furniture (`street.py` -> `street.bin`, `src/world/streetforms.js`): 21 kinds (lamps, poles, signs, benches, bins,
    bollards, signals ...) as copies within 80 m of the car (a phone 42), the plain ones in the map square's piece put 50 m down
    meanwhile; shadows and the paint's mirror take the plain shape. A new kind: a unit in `street.py`, a line in `UNITS`.
    `tools/streetlab.html` shows them alone.
  - Shared pieces of hand-made places (`kit.py` -> `kit.bin`, `src/world/blenderkit.js`): the bus shelters, white where the game
    gives the colour (`tinted`). The file is asked for with the page and there before a place builds, so `kitNow()` is asked at
    once. `tools/kitlab.html`.
    The two writers on Vallikraavi are a unit of it (`writers`): a figure is a field of distances (`figures.py`: limbs, cloth, hats
    melted into one another, surface nets, thinned to 2600 triangles); another statue is a few lines there.
  - Landmarks (`landmarks.py` -> `lm-<file>.bin`, a file each; `src/world/tartu/landmarks.js`): the house by the start line
    (Küüni 7), the concert house, St Mary's church, Playtech, SEB with the white house beside it, the stone wall up Vanemuise. Modelled from street photographs in a frame of their own (u along the front, y
    up, v out to the street; `Face`, `mould`, `archwin`, `rough` and the rest are there for the next), one mesh a kind of surface,
    within 480 to 700 m. What the car drives on and meets there stays the place's own file's, which builds the old look only
    should the landmark's file not come. Before one: the ground's heights along its walls (the church's old model stood a metre and
    more in the ground, its door half hidden). `tools/landmarklab.html?file=maarja` shows one alone. The place's remaining `Parts`
    piece is another one after that: dump and forge it again.
    A house whose windows are to stand deep in it has its map walls left out of the drawing (`BARE` in `src/world/tartu/bare.js`, read by the
    recipe houses' `wallOf`; the car meets them as ever), and its place's old painted fronts are built only if the file did not come (`came`).
    The stone wall down Vanemuise (`vanemuise.py`; Martin, 23 Dec 2026, with street pictures: "just some tweaks to the left hand side barrier coming
    down vanemuine") stands on the map's own line from end to end, measured on the laser scan. A wall of loose stones is made as it is there: stones
    thrown big to small and cut half way to their neighbours (`cells`), round within `fine` metres of the car and flat past that (`nearAndFar`).
    The Catholic church and the villa behind it (`katoliku.py`, `veski5.py`; `src/world/katoliku2.js` keeps the plain look) are two
    more, the church measured on the laser scan first: the one by hand was 17 m too low and had a transept it lacks.
    Tüümian's house, Lai 34's columns and pediments and the white house at the end of Veski (`tyymian.py`, `lai34.py`, `kuperjanovi5.py`; Martin,
    23 Dec 2026: "i think the next house got teh tüümian look?", as it had: the photographs had been read one house too far along Lai) are three more.
    A front's u is 0 at the MIDDLE of its a to b, and a unit's corners reach 16 m from its own `at`: a longer front is cut in several.
  - The song festival grounds (Martin, 23 Dec 2026: "revamp it. It is hollow under the laulukaar etc"; `laululava.py`, `laululavaplan.json`,
    `src/world/tartu/laululava.js`; loaded only under the switch): measured on the 2024 laser flight and the slanted air photos, the map's three houses there hidden. The recipe says what
    is drawn, what is driven on (slabs, so there is a way under each) and every wall (`wall`: a ledge with a top, and a foot where a car may pass
    under it; never `addSolids` there, whose boxes stand on whatever floor the car is on). A change goes into the recipe; then
    `node tools/tartu/laululava-test.mjs` (a minute, alone) and `freeze-profile route=laululava`. Its bake is read by Tallinn's `tln/bake.js` (`'tartu/bake/laululava'`: any city's).
  - Delta (Martin, 26 Dec 2026: "open up all the entrances to the inside of it so you can drive through it"; `delta.py`, `deltaplan.json`, `src/world/delta.js`;
    `tools/tartu/README.md`): a house with halls to drive through is floor slab, ceiling, `addFree` and ledges out of the recipe's own numbers, its halls' light
    Blender's picture as the malls' (`lit <kind>` parts of a bake), its glass a `clear` part. Another such house takes the same way; then a test like `node tools/tartu/delta-test.mjs`.
  - The ERM's west end (Martin, 26 Dec 2026: "it actual is not flat from the frotn ... also maek it possible to go in the main doors"; `erm.py`, `ermplan.json`,
    `src/world/ermfront.js`; `tools/tartu/README.md`): a deep funnel to the doors and a hall to drive round in, all of it UNDER the roof. The roof, its edges and the ground a jump
    lands on (`erm.js`'s slab, `ermroof.js`) are the jump board's and stay as they are to the last figure: `node tools/tartu/erm-test.mjs` holds the jumps against `?blender=0`,
    with the drives and walls; `node tools/ermjump-test.mjs` and `toome-parity.mjs lap=erm` too. The far form (`ermfar.js`) has the funnel by its own few corners.
  - What runs along the lap (Martin, 22 Dec 2026: "you can now cover the visual side of the hand built stuff also in toomemägi
    lap. for instace the emajõe inside turn barrier to kroonuaia. if the shape stays the same then just remake them in blender to
    look good"): walls, railings, arches, slat fences, gate piers and the yellow and black islands are units of one bay
    (`rows.py` -> `rows.bin`) laid as copies along the old lines by `src/world/tartu/rows.js`, a simple `far` form past 46 to 60 m (a phone 25)
    and for the shadow. The solids, the pieces a car breaks (`fine` twins in `src/world/breakfence.js`) and every height are
    the old ones'. A new one is a unit there and a `single` or a row at its place; `tools/rowslab.html?row=isle` shows one.
    A wall whose top goes with the street takes its bays leaned along it, one line from end to end (the botanical garden's on Lai, whose ivy
    hangs over it in places); one that is stepped in life has a level panel between its posts (Vallikraavi's granite blocks, no metal).
  - A river bridge (`src/world/decks.js`, `ASHORE` and `FOOTWAY`; the same evening: "lai end bridge has some gaps when going onto it"): the street is drawn
    eased up to the deck and its end closed with walls, the slab's front follows the road's own dip (straight across it stood 12 cm over the
    middle of the road, a dark strip), and pavers lie along the railings, where the air photo gave the deck the river's black. Only drawn: the
    wheels go by the deck and the ground as they did.
  - Kerbs, islands, lanes and pavement strips along the lap (`src/race/kerblook.js`): the same lines, drawn as metre stones with
    joints, pavers, setts and tarmac from the shared tiling pictures (`src/world/tiles.js`), each kerb one indexed skin. The pictures
    are waited for under the loading bar (`kerbPictures`); without them the flat colours stay. Never a kerb's height or line here.
    The lap's own kerbs (`src/race/kerbs.json`) step by 20 cm every 2 m: what is drawn of them runs even (`evened` in
    `src/race/trackkerbs.js`, 11 cm at most to a side), what a wheel feels is the old line to the last figure (`feltAt`).
    GOTCHA: a strip laid by `buildKerb` (`src/race/trackside.js`) is felt on the pavement's side of its line; until 24 Dec 2026 the
    old look (`?blender=0`, weak computers) drew it on the road's.
  - Painted fronts within some metres of the camera have their plaster's, boards' or bricks' grain too
    (Pärnu's `src/world/prn/wallgrain.js`, one program for all fronts).
  - All other pieces built with `Parts` (`forge.py`, `src/world/forge.js`; `?forge=0` without): `tools/tartu/forge-dump.mjs` writes
    each place's boxes and tubes down from the running game with the ground and the houses' walls round them; `forge.py` eases
    the edges where that is a pixel from the street, leaves out faces nobody sees, bakes 0.8 m of contact shade into the
    corners and writes a file a piece. The game builds the place as it did, knows the piece by its corners' count and sums and
    swaps the shape once the warmer has sent it; a phone's page lets its own copy go then (`cardOnly`, 15 MB along the lap). All 148 such places of the Tartu map: 430 to 955 thousand triangles, 46 to 31
    MB. After a change to such a place's code its piece shows plain until both tools ran again for it (`at=places`, then
    `--only <key>`); nothing breaks. Orident is left out. What a box stands for is told in `refine.py` by its shape, colour and
    what it stands on: cap stones, copings with joints, railing points, pickets, posts, flower lumps as blossoms, a tier of
    the Christmas tree as boughs; and which grain it takes on a computer (brick, plaster, stone, concrete, wood: shared
    128 px pictures, one material a grain for all places). Steel stays plain (the metal grain is rivets and rust: on a white
    window trim they read as a fault). A place can build itself before every map square under it is in, and then stands on
    the coarse ground there, metres off (the Kaubamaja, Pepleri): such a piece takes Blender's once the real ground is in.
    The dump writes a piece down only with all squares under it loaded, or its heights are wrong for good. It hands Blender the map's walls
    that are DRAWN: a house the place has hidden counted as walls round the piece in the first dumps, so whole panes and walls inside it were
    left out as never seen and one looked through the house (40 pieces, made again on 23 Dec 2026).
  A byte colour in `bpy` reads back linear (`enc`); a long pole wants rings near its ends or the shade runs up it.
  The parity test runs on a copy of the tree served on a port of its own (`port=5199 at=780,968`): an edit under a dev server
  reloads the page being tested. three.js draws four random numbers for each new object's id, which moved the test's seeded dice.
- All of Tartu's houses, 31,800 (`HOUSE_SQUARES` in `src/city.js`; `tools/tartu/README.md` has the tools in
  order; Martin, 22 Dec: "perhaps try the city centre streets and houses lika küüni, rüütli magasiini and all the
  neghbourhood, also do karlova aswell", then "tartu looks also absolutely amazing. totally next level look. feel free to tackle all
  the rest of the city too"): each house a recipe drawn by one program (`src/world/tartu/houses.js`), 28 Blender
  parts as copies near the car (`houseparts.js` on `src/world/partkit.js`), never a model a house. A wall a place has painted by hand
  (`skinHouses`) keeps its paint and gets no parts (`frontAt`), only depth (`relief.js`); in these squares a computer draws its
  painted windows and doors again as shapes over the paint (`sash`, `doorShape`: 4 cm a pixel was a blur from the pavement),
  a window with a painted surround under a Blender one (`kitFronts`). The painters' `P.win` and `P.door` do it by themselves.
  A step of a few centimetres on a part leans its narrow faces to the front (`soften.py`), or it draws a row of dark dashes.
  A painted house's sides that nobody has described are the recipe's, in the paint's kind and colours (`painted.txt`: run
  `node tools/tartu/painted.mjs` after such a place's houses change, then `houses.py` for the square). A front hung higher than the map's
  roof edge (vallistreet.js, baeristreet.js) gets no eaves behind it: `houses.py` prints which, `TALL` in baeristreet.js. A front guessed
  for want of a photograph goes when one is found: the house gets its line in `looks.txt` (`GUESSED` in baeristreet.js).
  A garden porch is solid, so no house within 50 m of a lap (Toomemägi, Majoraadi, the drag strip) has one (`byLap` in
  houseparts.js): the parity test found nine. A house's kind and colour outside the first eleven squares (`FIRST` in
  `tools/tartu/frame.py`) are two letters in `kinds.txt`, or the street photographs' own wall colours (`seen.json`), or `tartu_rule`
  in `houses.py`: a wrong one is mended there and its square made again, never in the game.
- Its new houses look as the city's detail plans ask (23 Dec 2026; Martin, of Kvissentali: "more funk style. can you check perhaps
  detailplaneerings ofr tartu areas and let that guide the architecture?"; `tools/tartu/README.md`, "New houses"): how old a house is comes from the old maps
  (`ages.json.gz`), its kind from its street's plan (`plans.txt`), its colours, windows and panels from its own walls on the slanted air photos
  (`slant.json.gz`) where they were read, else composed (`funkis.py`, kind 14: a front of plates, not of window rows). A style that is wrong is a line in
  `plans.txt` or `looks.txt` and its square made again (`houses.py`), never a change in the game. No old carved timber on a house newer than 1950
  unless a photograph shows it.
- Its kerbs and pavements are measured from the Land Board's low laser flight of 2024 ("real life pavement, kerbs, with correct
  heights etc. do not change any kerbs in the track"): `public/data/tartu/walks/`, drawn and felt by `src/world/hml/walks.js` as
  Hämeenlinna's, 366 km of pavement in the whole town, a file a map square (`squares` in the tool) that comes with the square and
  goes with it (`world.onSectorAsk`: a square is not ready before its kerbs are). None within 45 m of the lap, Majoraadi, the drag strip or the ERM jump's
  landing: `node tools/tartu/walks-test.mjs`. A change goes into `tools/tartu/walks.py`,
  not a mesh of its own; after a new bake of its squares `houses.py` and `walks.py` run again. `walks.js` keeps the points
  as bytes and 16-bit steps: what it hands on (`kerbLines(square)`) says its own scales. Something new that a whole city has and only
  matters near the car comes with the map squares the same way: all of Tartu's kerbs at once were 7 MB on a phone that has 8 to spare.
  And the air photo's blue and black shadow blots between the houses, and its yards burnt out to white, read as lawn or hard ground here too (`PHOTO_CALM`,
  `PALE_CALM` in terrain.js, not in the lap's box).
- The whole map has it, villages out to Äksi and Külitse too (24 Dec 2026; Martin: "Would it be possible to add the blender look with correct facades to everywhere
  in the map in tartu"; `tools/tartu/README.md`, 7 and "New houses"). Every house's paint is off the slanted air photos (`paint.json.gz`): a colour that is wrong is a
  line in `looks.txt`, never a change in the game. Its garden fences and hedges are the laser flight's, what grows is by the land's kinds, all set by Pärnu's
  `yards.js` and `greens.js` (`TOWN` in `src/world/townfine.js`), a file a map square: a new hand-made place runs `yards.py write` again, or a measured fence stands in it
  (`tools/tartu/handmade.py`: nothing within 1.5 m of its pieces, nor within 50 m of the four laps, whose records mean the road as it was). A street
  has a kerb where the flight measured one, and no line painted along its edges for one any more (`src/world/tartu/bareedges.js`, not by the laps).
- The checks of a change here: `walks-test`, `toome-parity.mjs` (the lap; `lap=raadi`, `lap=drag`, `lap=erm` the other three), `freeze-profile
  route=karlova | oldtown | tammelinn | annelinn` with `q=city=tartu`, plain and `touch`.

## Tartu's shopping centres and halls one drives into, live (26 Dec 2026)
Martin: "make it possible to drive into kaubamaja, kvartal, tasku, ahhaa keskus, aura center and lõunakeskus in tartu". Each is a recipe in `tools/tartu/blender/` over one kit
(`halls.py`: fronts of glass with open doors, ways between shops, galleries, escalators, roofs, the light inside baked into the corners), which writes the shapes and what a car meets
(`src/world/tartu/<name>plan.json`); `src/world/tartu/malls.js` is the list, `halls.js` sets one down. `tools/tartu/README.md` has the rest.
- A wrong wall, door or height is mended in the recipe, never in the game. A door is 6 m wide and 3.2 m high at least, a way between shops 8 m, and nothing stands before a door.
- A house the survey shares with its neighbours goes only inside the plan's outline (`hollow.js`); something new of that kind uses it instead of hiding the whole house.
- The Kaubamaja's glass railing upstairs breaks and a car drops into the food hall (29 Dec 2026, Martin: "could i drive through the glass here and jump down?"): `H.glass` in its recipe, `glassRails` in `halls.js`. Another such railing: leave it
  out of the bake, a wall under it that holds only whoever comes from below, and nothing standing where one lands.
- The halls come within 230 m (a phone's 130, let go past 640) and are drawn within 60 m (25); before that a lit sheet behind each pane stands for them.
- Kvissentali's Magaziin is the seventh (27 Dec 2026; `magaziin.py`): a shop's own strong colours are `parts.hold(0.3)` in its recipe, not a paler hex.
- The sights' insides go the same way (27 Dec 2026; Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into"): a recipe over `inside.py` beside the one that draws the
  outside, whose doorways then stand open; a line without `houses` in `malls.js`. St John's church (`jaanihall.py`) is the first.
- Pärnu's seven and Rapla's five (27 Dec 2026; `src/world/prn/halls.js`, `src/world/rpl/halls.js`) keep the outside they had: a recipe over `sights.py` says `kept()`, and its doorways are cut into whatever draws
  the walls there (`doorway` in `src/world/tartu/hollow.js`). So something new that draws a wall of such a house asks `doorsIn` or `inDoorway` there, or the door is painted shut. Rooms are made up; doors are the real ones, wider.
- Its insides, Delta's and the ERM's go by real photographs and plans since 27 Dec 2026 (Martin: "a realism update to all the insides"; the kit is `real.py`): the README's table says of each what is known and
  what is guessed. No photograph or plan in the repository. What stands on a floor hugs a wall: a bench in the middle of a way stops a car's turn.
- The light in all of them, every city's, is worked out by Blender's own renderer into one small picture a hall (27 Dec 2026; Martin: "a realism update to all the insides"; `lightmap.py`, `src/world/halllight.js`;
  the README, "The light inside, and real floors"): a recipe hands over lamps, windows and polished floors (`shine`), never a real light. A full bake is 1 to 8 minutes, one at a time; `QUICK=1` is a draft, never merged.
- After any change: `node tools/tartu/malls-test.mjs <name>` (`only=drives`, `walls`, `roofs` side by side), then the README's checks.
- A car in any of them has the room's light (28 Dec 2026; Martin: "some simple mirroring on the car when driving inside. some regular warm light from above and lets it just transition nicely when going in and
  coming out"; `src/cars/roomlight.js`; `?roomlight=0`): warm from above, no sun or evening sky, and rows of lamps gliding over its paint, worked out from the ray a surface sends up: no picture, lamp or program. It goes by
  `world.roomOver(x, y, z)` at the nose and the tail, so by the hall's own `world.addCeiling`: one with `lit` has it by itself, another room says `indoor: true` (Delta, the ERM); a gateway or a bridge says neither.
- A hall waits while the car is on a lap, never because a lap is still counted (27 Dec 2026, Martin's picture from inside the town hall, all of it air: a lap goes on for 300 m beside the track): `hallsWait` in
  `src/main.js`, every city's; a car in a doorway always gets its hall. `node tools/tartu/halls-lap-test.mjs [city=]`. Whatever else one can drive into says the same.
- An old house shows its own front until a car comes near (28 Dec 2026, Martin, the town hall as a tryout: "show the original facade from far with a small icon to it"; `src/world/closedfront.js`, `?fronts=0`): the
  opening is always there for the wheels, the real door in it is a small bake that dissolves, never a wall or a second model of the house. Malls and really open fronts have none. `node tools/closed-front-test.mjs`.
  Fifteen houses have one since 30 Dec (Martin: "if at all the car fits through the house then have it stay open", "addb the onramp when coming near"): `front: [doors]` of a hall's line, its doors in the table of
  `tools/tartu/blender/closedfronts.py` (seconds). A hall's own ramp before a shut door comes with the opening by itself. A house whose real doorway lets a car through gets none.
- From afar an open door or a shop window shows a rough picture of its own inside (the same day; "have the rough inside look painted into the far view blank colour"; `src/world/tartu/farview.js`; `?farviews=0`): one small
  picture a hall, 2 to 27 KB, on the sheets that stood there anyway. After a bake of a hall or of its house, or for a new one: `node tools/tartu/farviews.mjs port=5198 city=<city> <hall>` (dev server, seconds).
- Two surfaces in one place flicker (28 Dec 2026, Martin, coming out of the Old Prison beside Häme Castle: "flickering here ... have seen some flickering in other insides too"): the house outside and the hall
  inside had both drawn the doorway's sides, a shop's sign lay in its wall. A hall's own surfaces are drawn 8 mm nearer now (`NEARER` in `src/world/halllight.js`), so whatever else is set in a doorway stands 2 cm
  or more off them. After every bake of a hall or of its house: `node --import ./tools/draw-nothing.mjs tools/same-place.mjs city=<city> <hall> mend` (dev server, a minute; it puts the bake's own file right, no light baked anew).

## Five sights of Tartu, live (26 Dec 2026)
Martin: "add a few tartu POI's and detail them in high detail, with blender if possible. Pick 5 spots". The cathedral ruins on Toomemägi, Raekoja plats, St John's church, the Snail
Tower and the railway station with its platforms, each a recipe in `tools/tartu/blender/` over Helsinki's kit (`hel.py`) and a star on the big map (`SIGHTS` in `src/world/spots.js`).
`tools/tartu/README.md` has the rest.
- A wrong wall, height or door is mended in the recipe, never in the game: what a car meets of it is `src/world/tartu/plan.json`, which houses of the map it stands in for `remaster.json`.
- A one-sided wall (`S.wall`) holds whoever comes from one side of its line alone; beside a floor less than a metre up (a platform) its `top` is 0.2 m over that floor, and drive at it from below: with
  the points the wrong way round a car climbs up onto the platform and nothing else shows it.
- After a new bake of squares 1_6 and 2_6 `python3 tools/tartu/tracks.py`, or the ground stands up through the station's ramps and rails.
- Checks: `CITY=tartu node tools/hel/marks-test.mjs`, `freeze-profile route=sights`, and `toome-parity.mjs`: the ruins stand 150 m from the lap.
- Five more since 27 Dec 2026 (Martin: "research how kaarsild looks and buidl it in ... also check how lodjakoda looks and ... a few more"): Kaarsild, Lodjakoda with its hall to drive through, St Paul's, the
  botanical garden's palm house (by the lap: only drawn) and the Upside Down House; `freeze-profile route=kaarsild`. Kaarsild's humped deck is a record in `vectors.json` that a new bake of decks loses.
- Tamme staadion since 31 Dec 2026 (Martin: "in pristine quality and realism ... blender ... to the football pitch and everything around it"): stand, pitch, track, courts and houses are four recipes (`tamme*.py`; the README's
  last section). Its lines are worked out in the pixel (`src/world/tartu/tammeground.js`), never a painted canvas; a paint of a place's own that lies flat or is a net goes into `NO_SHADOW` in `src/world/tln/bake.js`, or a
  net throws a black wall of shade. `freeze-profile route=tamme`.
  Its fences, rails, nets and boards break a length at a time (1 Jan 2027; Martin: "let al the fencings be breakable"): a length is a line in the recipe's `bays` (`bay`, or `solid=`, `loose=` of `wire`, `rail`, `barfence`), never
  an `S.wall`. After ANY bake of them `node tools/loose/fences.mjs tartu`, or they stand firm again; then `node --import ./tools/draw-nothing.mjs tools/loose/fence-test.mjs city=tartu`. What guards a drop (stand, terrace, ramps) stays firm.

## The local heroes in Blender, live (26 Dec 2026)
Martin: "remake the local heroes. lifter and his equipment, his bmw 320d touring. runners in äksi and the houses aeround them. the disc golf family with their drinks and
discs. do it all in blender". `tools/heroes/README.md` (people, their things), `tools/cars/f31/README.md` (the car). `?heroes=0` the plain figures.
- A person is a recipe in `tools/heroes/blender/people.py` and one file with one picture (`src/world/figure.js`: a skinned mesh, one program for all of them); where they stand,
  what they do by the clock and how a car keeps off them stays in the place's own file, whose plain figure also gives the pose. A new person is a recipe there, not shapes in code.
- After a change to a file in `public/data/heroes` raise `MADE` in `figure.js`. A person's shadow and far form are thinner lists over the same points: no second model.
- Nobody on foot is ever touched by a car: `node tools/boys-clear-test.mjs <port>`; then `freeze-profile` routes `janese`, `sireli`, `aksi`, `karkna`, plain and `touch`.
- The twelve houses round the runners in Äksi are recipes too (`tools/heroes/blender/aksi/`, measured on the slanted air photos; the README's last part): a wrong wall is mended there, a plant or a solid in
  `src/world/aksigardens.js`. No unit of a landmark's file reaches over 16 m from its own `at`: what does is pushed in to that without a word in the game (the bake says `!!`).
- A car made whole in Blender is two files and a reader (`src/cars/models/legends/baked.js`), named in `legends.js`: it comes only to a page that shows one. `BUILDERS` in
  `src/cars/models/index.js` is for the cars the kit draws.

## The new looks go live city by city (23 Dec 2026)
Martin: "lets staert rolling out the belnderized cities one by one, which have been under fin = 1 so far. As Pärnu and Rapla are done, lets
switch those new looks live to all!" `LAUNCHED` in `src/city.js` is the list; `NEW_LOOK` there is on for every page of a city in it and, in the
others, Riga's with its key. Tartu with Rõngu and Tallinn with Tapa came the night after. Another city is its name in that list and
its own switch asking `NEW_LOOK`.
- `?blender=0` shows a launched city as it was, the engine's ideas from Strada (below) off with it; its name out of the list does that for everyone.
- A computer that cannot carry the richer look (`PLAIN_WHY`) keeps the page of before there, which is the lighter one; but a town at the end of
  the city's road it has too (`OPENED`), with the plain page's houses: the others in its room drive there. A phone has all but the picture built up
  over several frames (`BUILT_UP`; with it the corner shade and the light between trees), which nobody has driven on a real phone: `?taa=1` there.
- Tallinn since 24 Dec 2026 ("launch tallinn new blendered look (under fin=1 until now) and launch also the tapa extension!"), with Tapa at the end of its road (`?tapa=0` leaves the town out). Finland since 26 Dec.
- Copies near the car that are laid again as it goes (`streetforms.js`, `partkit.js`) are laid when something comes into reach, not each 8 m: a filling
  works out how far the car may go before that (`gap`, `free`). A lap in a field had 684 such jobs for a few farms and lamps; a new kind of near copies
  does the same.
- A tool that says "the plain page" of a launched city means `?blender=0` (`toome-parity.mjs`, `walks-test.mjs` know it), and "behind
  `?fin=1`" in the code of those four is `NEW_LOOK` now; Tallinn's tests (`tools/tln-*-test.mjs`, `tln-parity.mjs`) the same.

## The Pärnu remaster in Blender, live since 23 Dec 2026 (22 Dec 2026)
Martin: "start pärnu blender realism revamp aswell. put behind fin=1 ... in pärnu tackle all the track side boxesd and whatever
else was hand built. then move on to the city, starting from POI points and then moving to all other areas too. house fronts,
real color, texture, 3d depth etc etc. pavement: type, high kerbs, sidewalks. greenery aswell, make it rich. use blender in all
steps". `PRN_PREVIEW` in `src/city.js` is the one switch (`&prnrev=0` the town as it was, `&blender=0` all of it); every new piece
asks that, and a page without it asks for none of its files.
- Nothing a car meets changes on the Audru circuit, its rallycross or beside them (their records): walls, solids, kerbs, tyre
  walls and garage doors are the old ones, only what is drawn over them is new. `node tools/toome-parity.mjs lap=audru` and
  `lap=rx` (dev server; `from= to=` a part) compare the page of before (`?blender=0`) and everybody's; run both before a merge that touches
  Audru, and `node tools/audru-garage-test.mjs` where the garages change.
- How it is made: `tools/prn/blender/<page>.py` (`kit.py` the paints and the bake, `house.py` a house's walls, windows, cornices
  and roofs) writes one page a place: `public/data/prn/bake/<page>.bin` (shapes), one 2048 colour picture and one of relief and
  gloss, packed, with the shade of the models' own corners baked in. The game takes a page with `askPage` / `bakedPage`
  (`src/world/prn/blend.js`) in a queued job and sets its units down with `createLay` (`stretch` along a line, `put` one),
  merged a stretch at a time. `dress.js` lays bays, corners and cornices round a map block's walls, `plates.js` raised walks and
  lawns (one raster the car is lifted by, `world.addBump`) with their kerbs and borders. A page that did not come leaves the
  plain build standing.
- Painted house fronts (`skinHouses`, some 40 places) get Blender's windows, sashes, casings, sills, doors with their steps, shop windows, belts,
  cornices, gutters and pipes (`tools/prn/blender/fronts.py`, the page `fronts`; `src/world/prn/frontfine.js`): what the painter paints is noted
  (`relief.js`: `wins`, `doors`, `shops`, `belts`, its bars and colours), so a front built after a photo keeps the photo's windows. A new front needs
  nothing for it but the painter's own `win`, `door`, `boards`, `brick`; a shop pane drawn by hand is pushed to `relief.shops`. A part laid to another
  size keeps its edges (`fit`). Up close the wall itself is its boards, bricks, stones or plaster at the painter's own pitch
  (`src/world/prn/wallgrain.js`, the four channels of one 256 px picture made from `public/data/tiles`; one program for all fronts).
  Phones have the parts' simple forms within 70 m.
  Arched and round openings are told from the painter's half circles and discs (`openingsOf`), and a pane drawn with a plain stroke instead of
  `win` from its blue-grey colour and its height (`panesOf`): both get sashes too. A painted bay repeated along a wall (`cellKit`) gives its
  notes for each piece (`fine` in handbuilt.js; a place of smooth walls says `belts: false`).
- Every other hand-built piece (squares, bridges, the beach, the quay, villas, fuel stations, shops: 65) is made again by the forge of the
  Toomemägi remaster below, in Pärnu's own folder: `node tools/tartu/forge-dump.mjs <dir> city=parnu at=x,z`, then `CITY=parnu <venv python>
  tools/tartu/blender/forge.py <dir> --only <key>` (`public/data/prn/bake/forge`). The street furniture and the bus shelters are Tartu's.
- Landmarks with a page of their own: Endla (`endla.py`, `endlafine.js`), the Concert Hall and Tallinn Gate (`marks.py`, `marksfine.js`),
  measured on street photos and the Land Board's slanted ones, laid round the map's block: `cut` in the block's colour entry takes the walls
  that are Blender's out. An entry counts only where it is the nearest with its base: the colour survey's own may be nearer, so a cut gets an
  entry at each wall it takes. A block the laser put at the wrong height (the hall's walk, at its roof) is hidden.
- A merged piece of `createLay` says `userData.noOcc`: the hidden-things check took its box again whenever it came into the scene (40 ms at once in the
  old town).
- A place that is not on a lap may change what a car meets (the Mud Baths' garden is a raised walk with high kerbs).
- No Porsche name, crest or lettering at Audru.
- The city's houses are drawn as Tartu's old centre is, one recipe a house and one program for all (`src/world/tartu/houses.js`, every square
  of the map: `HOUSE_SQUARES`; files in `public/data/prn/town`, made by the tools of `tools/tartu` with `CITY=parnu`, its README's last
  section): 16,000 of them, 934 with the kind and colours read off street photographs (`tools/prn/looks.txt`: a line there and
  `houses.py` again, never a colour in the game). The four within 45 m of an Audru lap stay the map's. A long block of flats has its
  stairs on one side, a door every 14 m (`further` in houses.js, `hTwo` in its program), and its balconies on the other. The made-up fronts
  along the main roads (`roadfronts.js`) are not built under them.
  Its new houses go by their streets' detail plans (`tools/prn/plans.txt`) and every house by the building register and its own paint off the slanted
  air photos (23 Dec 2026; Martin, of Tartu's: "same approach could be done for other cities as well?"; `tools/tartu/README.md`, "New houses").
  Kerbs and pavements are measured from the 2023 laser flight (`town/walks/`, a file a map square) and lift a car by what is drawn, from Papsaare to the end of
  Raeküla; none within 350 m of Audru's laps: `node tools/tartu/walks-test.mjs city=parnu`. A place whose kerbs are made by hand is a circle in
  `HAND` of `tools/tartu/frame.py`.
- The air photo's blue and black shadow blots between the houses are read as lawn or hard ground (`PHOTO_CALM` in
  `src/world/terrain.js`, Hämeenlinna's block; pale sand and stone kept; not round Audru, `CALM_BOX`; `?calm=0`). No picture or program more.
- What grows (`src/world/prn/greens.js`; `?greens=0`): 20 plants made leaf by leaf in Blender (`tools/prn/blender/greens.py`, one picture
  `bake/greens.webp` with its own smaller copies under it), as three pieces of copies near the car filled again in the queue every 7 m: borders and
  low hedges along the houses' own walls, shrubs in the yards, the gardens' measured hedges, reeds, dunes, meadows by the land's kinds
  (4 m a cell, `tools/prn/greens_zones.py`), petunias on the old town's lamp posts. Only for the eye, nothing of it is met. A new
  kind of plant is a cell there and a line in `PLANT`; a flower is painted `KEY` magenta and gets its colour a copy. The beach is sand in the
  ground's program (`gSand`), and a lawn only faintly green in the photo is lawn where the map has grass.
- The gardens' fences and hedges stand where and as high as the Land Board's low laser flight has them (`tools/prn/yards.py`,
  124 km of fences and 64 of hedges; `src/world/prn/yards.js`; `?yards=0`): the flight says place, height and gates, never what a fence is made of, so that is
  picked a garden at a time in the tool. The panels and posts are Blender's (`tools/prn/blender/fences.py`) as copies near the car; netting and
  thin bars are one sheet with the wires in the program (`WEAVE` in partkit.js), or they would blink. A car knocks a panel over; only a road's guard rail holds
  it. A fence built by hand after a photo gets its line in `BYHAND` there. Both tools' whole-town files stay in `tools/prn/town/`;
  `tools/prn/greensquares.py` cuts them into a file a map square (`public/data/{prn,rpl}/green/`, `s.green` by Tallinn's `greenfile.js`), 8 MB less
  on a phone: run it after either. `node tools/prn/yards-test.mjs`.
- A whole house of today goes by Helsinki's landmark kit (30 Dec 2026, Martin: "revamp pärnu wasa in blender"): `tools/prn/blender/wasa.py` with `MARKS=prn` (4 s) writes the shapes, which map houses give way (`src/world/prn/remaster.json`)
  and what a car meets beside them (`plan.json`); `src/world/prn/marksplan.js` sets them down. Another is a recipe like it, its drives in `tools/prn/drives/` (`CITY=parnu node tools/hel/marks-test.mjs`). A wrong wall is mended in the recipe.
- Pictures: `node tools/prn/blend-shots.mjs <dir> [q=blender=0] [phone] [views]`; `tools/prn/airview.py` an air photo with the game's
  own grid over it, `tools/prn/oblique.py` the slanted ones. `node tools/prn/blendlab.mjs` shows a unit by itself.

## The Tallinn remaster in Blender, live since 24 Dec 2026 (22 Dec 2026)
Martin: "start blender revamp also in tallinn. first up - focus on the velodrome and its elements. then the spawn area. then
... all the POI points and all what has been created by hand previously. then ... the facades and real life location of and
shape and size and visuals of sidewalk kerbs and streets. do not touch the pirita kose circuit as of yet in order to maintain
lap time continuity", then "put tallinn revamp also behind fin=1". `TLN_PREVIEW` in `src/city.js` is the one switch,
every Tallinn page's since Martin's "launch tallinn new blendered look ... and launch also the tapa extension!" (`?blender=0` the city as it was); every piece of it asks that, and such a page asks for none
of its files. How each tool works: `tools/tln/README.md`.
- Nothing a car meets changes where laps are timed: the velodrome and the Pirita-Kose lap. `node tools/tln-parity.mjs` (dev
  server, a minute a part: `area=velo`, `area=lap from= to=`) compares the page of before (`?blender=0`) and everybody's, the world and drives
  through the game's own physics; `prove=1` adds a post and must find it. Run all of the lap before a merge that touches
  anything near it. What the remaster sets down anew off both laps is a line in `NEW` there and in `START_NEW`.
- Models: `tools/tln/blender/*.py` write `public/data/tln/bake/<name>.bin` (corners, their shade and colour baked in, no
  pictures of their own); the game reads them with `bakedModels(name)` in a queued job (`src/world/tln/bake.js`) and sets them
  down as one mesh a part or as copies. `things.py` has the furniture many places share. Stone, brick, boards and paving are
  eleven tiling pictures all of Tallinn shares (`public/data/tiles/`, `tiled(material, kind)` in `src/world/tiles.js`): a new
  wall takes one of those, never a picture of its own. `tools/bakelab.html` (dev server) shows a model by itself.
- The solids a place had stay as they were beside a new shape, or its laps and jumps mean another place.
- A place's houses: a front is a recipe measured on street photos (`tools/tln/elevation.py` draws a photo square on with a metre
  grid; the photos never in the repo), baked over the map's own walls and roofs (`tools/tln/blender/{fronts,mapdata,place}.py`, the
  Old Town in `oldtown.py`), and `src/world/tln/remaster.js` takes the map's plain walls away under them (`remaster.json`).
- Kadriorg is measured (laser scan, slanted air photos): `tools/tln/blender/kadriorg.py` writes the models and the numbers a car
  meets (`kadriplan.json`), `src/world/tln/kadriblend.js` sets both down; a change to a wall or a stair goes into the recipe, then
  `node tools/tln-kadri-test.mjs`. The song festival grounds the same way (`laulu.py`, `lauluplan.json`, `laulublend.js`,
  `node tools/tln-laulu-test.mjs`). Vabaduse väljak the same way (Martin,
  22 Dec: "add some detail and blender wizardry to vabaduse väljak"; `vabaduse.py`, `vabaplan.json`, `vabaduseblend.js`, `node tools/tln-vabaduse-test.mjs`), its houses and St John's church a place's houses
  (`vabafronts.py`). The airport the same way (`airport.py`, `airportplan.json`, `airportblend.js`, `node tools/airport-test.mjs`), Linnahall (`linnahall.py`, `linnahallplan.json`, `linnahallblend.js`, `node tools/tln-linnahall-test.mjs`), and the seaplane harbour (`lennusadam.py` the hangar, `harbour.py` the ships, quay, pier and square, `harbourplan.json`, `lennusadamblend.js`, `node tools/tln-harbour-test.mjs`: a place that levels a map square writes the square's own steps, `(y - offset) / scale`, not metres), and the TV tower (`tvtower.py`, `teletornblend.js`: only what is drawn, never on a lap, `node tools/tower-glass-test.mjs`). The glass towers on Tartu maantee and Rävala, SKYON with them (newer than the map: `Place.block` gives the car its walls and roof), are `citytowers.py`, on the map houses' own outlines (`walls`, `roofs` there), their glass a program that mirrors
  the sky, the clouds and the houses across the street (`src/world/curtain.js`, a bake's part `curtain <kind>`; 24 Dec 2026); a new tower is a function there. The houses at that
  junction are `tartumnt.py` (Stockmann, OlyBet, the Marsh corner ...); a long house of the map wants `reach` in `Place.house`, or its far end stands out of the new one. The kart track by Harku lake is `fk.py`, `fkplan.json`, `fkblend.js`. The two ferries at the passenger port (25 Dec 2026) are `ferries.py`, the quay and
  the ramp up to the Megastar's bow `dquay.py`, `ferryplan.json`, `ferries.js` (`&ferries=0` without), `node tools/tln-ferries-test.mjs`: 700 m, never on a lap. A wall that is to stop a car from both sides is a box with `tall` (`world.addSolids`), a ledge stops from one side only. Street furniture near the car is Tartu's Blender kinds (`streetforms.js`), plain by the lap.
- The old town's wall, 17 of its towers and Toompea castle's old walls (`citywall.py`, 13 `muur-` areas in `remaster.json`) are drawn over what a car met there
  before: a height or an arch is a figure in its tables, never a wall in the game. Pikk jalg's gate tower is open (`addFree` in `citywalls.js`): `node tools/tln-wall-test.mjs`.
- Every house of the city and the villages round it is a recipe, as Tartu's old centre (`src/world/tartu/houses.js`, 84,000 houses,
  `public/data/tln/town/houses`, along the Pirita-Kose lap too since 27 Dec 2026, but without solid porches there): its kind from the map's tags and the part of the city,
  its colour from street photos (`tools/tln/README.md`). A house a photo shows otherwise: a line in `tools/tln/looks.txt`, never a
  model. How old it is and what its walls are finished with is the building register's word (`ehr.json.gz`, 67,000 houses), a new one's style
  its part of the city's plan (`plans.txt`) and its own walls on the slanted air photos where they were read, as in Tartu (23 Dec 2026): a
  style that is wrong is a line there and its square made again. Every hand-made place's boxes and tubes are Blender's (`src/world/forge.js`, Tartu's forge with `city=tallinn`): after a
  change to such a place's code its piece shows plain until the dump and the bake ran again for it.
- The Pirita-Kose lap in Blender (27 Dec 2026; Martin: "add blendered look to all houses and objects around the pirita kose kloostrimetsa track now aswell ... redo all in blender, make sure that tha track
  drives the same in terms of lap times"; `LAP_BLEND` in `src/city.js`, `&lapblend=0` the lap's things as before; `tools/tln/README.md`): a height, a solid, a tyre wall's rows and a kerb's line are the old
  ones, only what is drawn over them is new, and it stays so: `tln-parity.mjs area=lap` whole, `area=velo`, and the lap's tests before a merge there. A thing laid along the lap is a shape in
  `tools/tln/blender/pirita.py`, asked for by `lapShapes()`; a wall of hundreds of tyres keeps its light form and draws the few nearest stacks fine (`fineStacks` in `tyredraw.js`).
- Pavements and kerbs are the city's own base map's, exact in place, shape and what each is laid of (`tools/tln/pave.py`: all
  1,500 km of them, none within 1.2 km of the two laps nor where a hand-made place lays its own ground, `handground.json`;
  `src/world/tln/pave.js`: one mesh a 160 m tile, the wheels lifted by its own triangles, laid on the ground as the page draws it: a phone's in triangles of 4 m, `stride`), and streets laid in stone show setts in
  rows across the street (`TLN_STONE` in `src/world/terrain.js`, the way each runs in the tone picture's green). Never kerbs drawn
  by hand beside them: a place with ground of its own runs `tools/tln/handground.mjs` and `.py` for its spot and `pave.py` again, then
  `node tools/tln-pave-test.mjs`, `freeze-profile route=tlnold` and `phone-lap-memory.cjs track=tlnold` with `q=city=tallinn`.
- Its fences, hedges, flower beds and what grows between them are the base map's too (`tools/tln/green.py`, a file a map square on it as
  `s.green`; `src/world/tln/greenfile.js`), set and planted by Pärnu's `yards.js` and `greens.js` (`TOWN.cityMap` its own rules): a change there is a change in
  Pärnu and Rapla as well. None within 1.2 km of the two laps nor in a hand-made place.
- What each metre of ground is comes from that map too (`tools/tln/cover.py`, `src/world/tln/coverfile.js`, a file a map square; `&cover=0`), for the
  eye and for the wheels: lawns are lawn whatever the air photo's colour, yards tarmac, paving stones, gravel or earth, painted into the square's
  road picture by their real outlines (`roadtex.js`). Never a yard's ground laid by hand beside it; a place with ground of its own goes into
  `handground.json` and the tool runs again.
- Its trams drive (26 Dec 2026; Martin: "add trams (tallinn specific) etc to tallinn aswell?"; `src/world/tln/lines.js`; `&lines=0`, `&rails=0` the tracks and wires too): 56 on T1 to T6, by the clock all
  players share, as Riga's; made in Blender with Helsinki's kit. What runs again after a bake, and in which order, is in `tools/tln/README.md`, "The trams". Whatever is set down in the city keeps
  off their tracks (`rails.json`): a post, a shelter, a tree or a wall there is driven through, `node tools/riga/lines-clear.mjs city=tln` finds them. Nothing of them is fetched
  until the car is within 1.4 km of a line (`tramsNear`), so never on the two laps.
  And its orange trains on the railway (the same day; `tools/tln/README.md`, "The railway and its orange trains"): 250 km of track, 34 platforms, three ways out of the main station. A train that
  ends there goes out again as a train of the line back (`first` in `src/world/riga/timetable.js`). A wrong bridge or wire is mended in `rails.py`, never in the game.

## The Rapla town in Blender, live since 23 Dec 2026 (22 Dec 2026)
Martin: "do the blender look for rapla city aswell", and "rapla actually track wise is currently pretty fine ... currently focus
only on rapla city". `RPL_PREVIEW` in `src/city.js` (`&rplrev=0` the town as it was, `&blender=0` all of it); a page without it asks for none of its files.
`tools/rpl/README.md` has each tool and file.
- The town: no house, kerb or plant of it within 320 m of the kart track, and neither lap may meet anything else than on the page of before.
  `node tools/toome-parity.mjs lap=kart` and `lap=sm` (dev server, some minutes) before a merge that touches the town or what stands round the laps.
- The word RAPLA on anything in the map is in one lettering (Martin, 25 Dec 2026: "use the RAPHA font to write RAPLA", the cycling brand's uppercase
  one): `raplaWord` (`src/world/rpl/lettering.js`) on a canvas, `font=RAPLA` in Blender, both from `tools/rpl/lettering.py`. By the track the flags have it by hand, as that brand's other logo is
  written, and the benches' barrier in turn with the other (the same day; `raplaHand`, `font=RAPLA_HAND`). Shops' own names, menus and road signs keep theirs.
- The houses, kerbs, fences, plants and the forge are Pärnu's and Tartu's own code with Rapla's files (`TOWN_FINE`, `TOWN_DIR`): a change
  there is a change here too, and Rapla has no recipe house within 50 m of its laps to be told apart.
- Landmarks: the church (`tools/rpl/blender/landmarks.py`), and in `places.py` the culture centre, the central square, the stone bridge and
  the station, laid by Tallinn's `remaster.js` from `src/world/rpl/remaster.json`. A recipe changed is run again (5 s each); a hand-made
  place's code changed is dumped and forged again, or its piece shows plain.
- Its 3,900 houses follow, in this order, what street photographs show, their own walls on the Land Board's slanted air photographs, the building
  register, their street's detail plan (23 Dec 2026; `tools/rpl/README.md`, "How a house gets its look"): a house that looks wrong is a line in
  `tools/rpl/looks.txt` and its square made again, never a change in the game.
- What stands round the two laps too since 23 Dec 2026 (Martin's picks of a list of ideas, "with one caveat - do not add people
  anywhere": no mechanic, spectator, marshal or photographer): `tools/rpl/blender/tracks.py` writes the paddock, the pit lane, the gantries, bikes,
  bales, stones and the bridge's fittings, `src/world/rpl/trackblend.js` sets them down. What a lap was driven with is as it was; the 30
  new solids are the paddock's, 16 m and more from either lap (`trackplan.json`, which `toome-parity.mjs` reads to tell the new from the changed). A fine form
  near the camera, the plain piece past it and in the paint's mirror (`setPit`'s `NEAR`). A new thing there is a unit in `tracks.py`.

## Rõngu at the end of Valga maantee: a town set down beside a city, live since 24 Dec 2026 (23 Dec 2026)
Martin: "currently the tartu map drives out ... via valga maantee towards rõngu. then the map ends. would it be possible to create a
"portal" ... it can essentially just be dropped in the tartu map right next to tartu? ... build rõngu, with the realism from all land
board pics etc ... slider setting etc same as tartu and no new POIs needed". `&rongu=0` leaves the town out, `&portal=0` the portal.
- Nobody is moved by the portal: the town's ground lies right behind it, shifted by whole metres and not turned, joined where both
  pieces of highway have the same bearing. So other players, physics, the map and the room are Tartu's own. `ATTACHED` in `src/city.js`
  is the one switch; a page without it asks for none of the town's files (`node tools/attach/files-test.mjs`).
- Another town takes the same way: `tools/attach/README.md` has the steps, a line in `TOWN_OF` (`src/city.js`) and one in `JOIN`
  (`src/world/attached.js`) bring it and its portal (`src/world/portal.js`: one piece of quads, one program, four uniforms a frame).
- The town's houses, kerbs, fences and plants are the shared tools' with `CITY=rongu` (`tools/rongu/looks.txt`: a house that looks wrong is
  a line there and `houses.py` again). Church, castle ruins, song stage, the Coop's front and KEVILI's grain terminal are Blender's: `tools/rongu/blender/landmarks.py`,
  `src/world/rongu/marks.js`. It has no map star and no place in the garage (the bakery had both until 27 Dec 2026; Martin: "remove rõngu bakery from tartu poi"); the
  portal is a neon line across the road on both maps (`portalLine` there).
- Houses of it after Martin's own pictures (the same evening: "houses / parts of rõngu which are important to be with good detail", then "just a few
  streetview pics too ... use of course blender as previously"): whole houses in Blender by the kit `tools/rongu/blender/homes.py`, a file a neighbourhood
  (`tools/attach/README.md`, 11), measured off the laser flight, the slanted air photos and the pictures; the pictures are never in the repository, and
  nothing of who lives there is written down. The gardens are lists in `src/world/rongu/gardens.js`. A survey's lamp or pole that stands in such a house's
  own copy is left out by `ronguSkip` (`marks.js`); a hedge set by hand on paving or under an eave says `sure: true` (`greens.js` drops it otherwise).
- A highway in the national map is as wide as its gravel shoulders and bus bays, so the game painted four lanes on two (Martin: "is two wide not
  four wide"). `tools/attach/highways.py` reads the painted lines off the straightened photo into `<town>-highways.json` and writes the tarmac, the
  shoulders and every stroke of paint into the squares; a wrong line is mended in that list, never in the game. The laser's kerbs along open
  country were gravel edges and ditches (`flat` in the list): no painted kerb there, only the measured stones.
- The Land Board's lists end where a sheet does: the single trees stopped half way through the town (`laser_trees.py` fills them), and the
  spring photo's black shadows and white yards were cleared (`ground.py`). Look at each list drawn over the map before a bake is believed.

## Helsinki, the sixth city, live since 26 Dec 2026 (24 Dec 2026)
Martin: "Start also work on a totalyl new city in finland: Helsinki. Under fin=1 ... Build a realistic city in blender, real kerbs, pavement types, house facades,
greenery, gardens, barriers, street funriture etc. Correct house heights ... Focus extra on main sightseeing places and of course city center ... We are looking for
a similar look as in EE. Somthign between tartu and rapla ... Priority again smooth and hitch free". `?city=helsinki`, 824 map squares with a part of Vantaa;
`HEL`, `HEL_PREVIEW` in `src/city.js` (`&blender=0` the plain map). `tools/hel/README.md` has the frame, every source and all tools in order. No other page lists it.
- It is made of the cities' own registers, so a fault is mended in a tool or its list and the squares made again, never in the game: a house's look is a line in
  `looks.txt`, a street's kerbs and paving `pave.py`, the ground `cover.py`. After any new bake of squares the later steps run again (README, 5 to 9 and 11), and the
  tracks' own tools for theirs (Thunder: 2_14, 3_13, 3_14, 4_13; Vantaa: 0_-13, 1_-13, 0_-12, 1_-12).
- Bridges (24 Dec 2026, Martin: "some helsinki bridges seem to have grass on top"): the registers call many a street a bridge and give a strip for each carriageway. `flat.py`
  and `slabs.py` make real ones of them, whole from edge to edge; the ground's program draws every top as tarmac by itself (`gDeck`), so no top is ever painted.
- Its bridges and underpasses were gone over once more the same day (Martin: "Do in the new cities the usual underpass and overpass audit. Aero photo painted belo bridge etc."): `mend.py` (heights,
  mounds, missing bridges, railings across a street; `underways.json` the underpasses no register has) and `under.py` (what lies UNDER a bridge, painted there in place of its top) run once, last, on what
  the steps before them wrote (README, 12). A wrong bridge is a line there, never a change in the game. `node tools/overpass-test.mjs city=hel` (any folder of `public/data`; `box=`) drives over and under all of them.
- Every street runs smoothly onto each bridge and off again (24 Dec 2026, Martin: "also roads going smoothly onto bridge and back"), in Helsinki, Hämeenlinna, Pärnu, Rapla, Tapa and Rõngu, since 25 Dec in Tartu and Tallinn: after any
  bake of a city's squares or bridges `sh tools/bake/bridges.sh <folder of public/data>` (`tools/hel/README.md`, 13), then
  `node tools/bridge-ends-test.mjs city=...` (step, kink and tilt at every end, and a bank or a trench across a street beside one). A lap's ground is kept by a line in `KEEP` of `bridge_ends.py`: a new track gets one. In a new city (`BORN_NEW` in `src/city.js`)
  a wheel stands on the bridge as it is drawn (`onWhole` in `src/world/data.js`: each piece ended in a lip of up to 10 cm); in the older cities on those that say `wh: 1` (`lids.py`: Tartu's and Tallinn's, but for
  the ones by a lap, which stay as it was driven).
- No street there has a bump the real one has not (26 Dec 2026, Martin, by the Kanavakatu bridge: "some bumps/jumps in helsinki"): the ground model has walls, quays and other levels right beside a carriageway, and
  the 2 m grid drew them half over it. After any new bake of squares or bridges `python3 tools/bake/street_bumps.py city=hel` (README, 15; a minute and a half, last of all, a lap's ground kept), then
  `node tools/street-bumps-test.mjs` (no page, half a minute). Every city had them, so it is the last of each city's bakes: `city=<folder of public/data>`, the test with `city=`; something set down at a height of its own there
  (a landmark in code, a rail) is held by a circle in `PLACED` or moved along, or it floats. What lies on the ground and lifts a wheel (a quay's stones, a pavement) is measured from the drawn ground, `world.rawAt`, never from a height of its own beside it.
- Its 14 road tunnels are open (the same audit; `tools/hel/tunnels.py` -> `src/world/hel/tunnels.json`, `src/world/hel/tunnels.js`): the map's ground stays the hill, and whatever is in a tube asks `world.at(x, y, z)`
  (`around(car)` in `src/main.js`), whose floor, walls and surface are the tube's own; so something new that asks a height where a car is asks that, not `world.heightAt`. A mouth's step up the hill is cut clean by
  `world.groundCuts` (`src/world/groundcut.js`), the kerbs before it by `pavecut.py`. A street close beside an open cutting gets its wall by itself (`sides` in the tool). A new bake or `pave.py` there runs `tunnels.py` once more, on fresh files. `node tools/hel/tunnels-test.mjs [only=]` (dev server) drives each both ways.
- The laser flight is of 2008 and the ground model of 2021: what was built since is wrong in both (the Crown Bridges, `crown.py`): look at new street photographs first.
- Its trams, commuter trains and metro are Blender's with Riga's own way of drawing them (26 Dec 2026; Martin, of Riga's: "can all the trams etc be revamped in finland aswell?"): shapes `tools/hel/blender/railcars.py`,
  paint and baked shade `railpaint.py`, which kinds stand where `src/world/hel/lines.js`, what draws them and lights their rooms `src/world/lines.js` for both cities. A wrong colour or line is mended in the
  paint and run again. They stand still but for the metro (`METRO` in `hel/metro.js`, by the clock all players share); one that is to drive wants Riga's ways and times (`tools/riga/lines.py`).
- Landmarks are recipes in `tools/hel/blender/` (the kit is `hel.py`), what a car meets of them `src/world/hel/plan.json`; `node tools/hel/marks-test.mjs [only=]` drives at
  every stair, wall and doorway, and a new landmark gets its lines there. A house that a recipe hides is still met by a car: `S.free(...)`.
- The Olympic Stadium's tower has a car lift and a board to jump off (28 Dec 2026; Martin: "yes create a lift there, with jumpg off etc"): Tallinn's TV tower's, made into a kit for any tower
  (`src/world/towersite.js`, `towerlift.js`, `towerjump.js`; `tools/hel/README.md`). A change there is a change in both cities: `tools/tower-lift-test.mjs`, `tower-jump-test.mjs`, `tools/hel/stadiontower-test.mjs`.
- The SkyWheel by the Allas pools turns and takes a car once round (28 Dec 2026; `src/world/hel/skywheel.js`; the README's last section): something else that carries a car goes the same way, a vehicle's
  top under it (`world.setTops`), `before` and `after` round the car's step, no message over the net. `node --import ./tools/draw-nothing.mjs tools/hel/skywheel-test.mjs only=ride`.
- Checks of a change: `marks-test`, `freeze-profile route=heltown` and `helcentre` (and `touch`), `drawn-lap route=helbridge` (0 programs, 0 pictures inside a drawing),
  `prn-phone-memory.cjs city=hel`, all with `q=city=helsinki`. No people, no screenshots or street photographs in the repository.

## Tallinn's landmarks one drives into, live (27 Dec 2026)
Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into ... like linnahalln in tallin". Linnahall with its ice hall, the seaplane hangar, the airport from the street to
the apron, Alexander Nevsky, Kadriorg palace, St Olaf's, the Baltic station and KUMU: recipes `tools/tln/blender/` (`linnahallin`, `lennusadamin`, `airportin`, `nevski`, `kadriorgin`, `oleviste`, `baltijaam`, `paviljon` the domed hall beside it, `kumu`) over Tartu's
halls, `src/world/tln/halls.js` the list. `tools/tln/README.md`, "Landmarks one drives into", says what of each is real and what is guessed.
- Realism there comes from photographs and plans (Martin: "a realism update to all the insides"): a place's own icons, floors and stained glass are one painted picture (`<place>art.py` over `artkit.py`), its real colours are kept by `parts.hold(0.1)`, its light set by looking.
- The map's ground stands up through a floor beside a buried wall, and not where one looks for it: it is drawn as two triangles a square, on a phone in triangles of 4 m, neither of them the height a wheel feels.
  `H.level = True` in a recipe brings the nodes down and cuts what is left out of a phone's ground; `tools/tln/groundcheck.py <name>`, with `PHONE=1` too, says 0 before a bake is believed.
- A wall over a floor one drives on says how high its foot is (`low`), or it stops the car underneath; of the walls of such a house the one a car is deepest in counts (`room`, `src/world/data.js`).
- After any change: `node tools/tartu/malls-test.mjs city=tallinn <name>` (`only=drives|walls|roofs`), `freeze-profile` routes `tlninside`, `tlninside2`, `3`, `4` with `q=city=tallinn`, plain and `touch`. None of them builds on a lap.

## Finland's sights one drives into, live (27 Dec 2026)
Martin: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try to locate the exact door locations and if possible floor plan". Tartu's kit for halls with another city's
name in it, and `tools/tartu/blender/naves.py` for vaults, domes, pews and altars; `tools/hel/README.md` (Helsinki's eight) and `tools/fin/README.md` (Hämeenlinna's six), "Sights one drives into", have the tables, what is
known and what is guessed of each.
- The inside is a recipe (`tools/hel/blender/in_<name>.py`), its outside the sight's own, whose doorways stand open: a wrong wall or door is mended there, never in the game. Another one is a line in `src/world/<map>/halls.js`.
- What the map's survey has of the house is met by a car whatever is drawn: `S.free` over all of it, longer than the model if the survey is, or somebody stands before a wall nobody sees.
- A house that stands on a slope or a knoll says `H.cut`, or the map's ground lies in a wedge along its walls inside.
- Their insides go by photographs since that evening (Martin: "a realism update to all the insides"); the README says of each what is known and what is guessed.
- Every city: the outdoors stops at the door. `world.litRoom(x, y, z)` says whether a point is in a hall whose light is baked; there the frame's own corner shade is a quarter as strong, no sun's ray falls through the
  roof and no mist drifts in (`roomPut` in `src/main.js`, `groundmist.js`). A new thing that hangs in the air, or that shades out of the frame's depths, asks the same.
- Häme Castle stands in a moat with seven bridges: after a bake of its square run `castle-moat.py`, then `linnanvalli.py` (`tools/fin/README.md`, "The castle's moat"); a wrong bank or bridge is mended there.
- After any change: `node --import ./tools/draw-nothing.mjs tools/tartu/malls-test.mjs city=helsinki <name>` (`only=drives`, `walls`, `touch` side by side), a minute.

## Under the northern lights: Helsinki and Hämeenlinna, live since 26 Dec 2026 (26 Dec 2026)
Martin, of what would bring those two cities' northern lights up "by a mile": the lights in the water and on the town, "use the same moon location though", mist off the water, steam ("i especially like 5
(if we have info on the drains and street sewage top caps opoenings etc)"), rails that "can mirror the sky anyway even if not that damp", lamplight through the trees, "use blender. add also to the racetracks which might
apply". `NORTH` in `src/city.js`, the code in `src/north/`, the table of parts, switches and sliders in `tools/sky/README.md`, "Under the northern lights". For whoever builds there next:
- One sky: whatever is to show, mirror or breathe with the curtains asks the one small picture of the sky as it stands (`src/north/livesky.js`, `shared.js`) or `north.glow.breath`, never a second set of
  curtains. Their light on the town is one `LightProbe` in the scene from the start; what lies flat takes their violet, not their green ("reduce just a touch the greenness in the world (but leave it in the sky etc)").
- A street lamp that is to light things is a head in `props.heads`, nothing more: `src/lamplight.js` lights walls, road and cars round the nearest twelve from the frame's own depths, with the trees' leaves
  in between, where the frame is built up (`src/temporal.js`). A new lamp gets no light and no painted pool of its own within 62 m. Computers with the effects; a phone keeps the painted pools.
- Every car that is driven there has its lamps lit, phones too (the same day; Martin: "perhaps for finland darkness build also back and front lights to be working on all cars? nothing dramatic";
  `src/cars/carlights.js`; `?carlights=0`; the look's `clights` CAR LIGHTS): ours, other players' and a replay's, brighter on the brakes, white in reverse; a parked car's are off. No light of three.js's, no
  picture: what they light is worked out from the frame's depths in the pass that builds the picture up (`CARLIT` in `src/temporal.js`), the lamps are one piece of quads for all cars. A new car wants
  its line in `LAMPS`, measured square on from both ends; another dark city one `export` line in its `src/cities/<city>.js`. Any other light that goes along with a car is laid on there the same way (on
  the frame's own part, what is kept brought from last frame's light to this one's), or it trails behind the car.
  Two soft beams stand before each car, one from each head lamp (he, that evening, with two pictures: "show some kind of a double valgusvihk from the front lights when looking from the sides, and
  looking Back? and for other cars you shoudl see them too ... a bit from the chase aswell but less dramatic"): dark between the two, down to the road, which has two bands of light near
  the car under them; for an eye behind the car a fifth as strong, and their light on the road three tenths (`seen` there; 27 Dec, of the chase and
  close views: "reduce front lights chase and close look intensity by 60%", "angle the front ligths abit more down( on any view)", that evening "angle them down more, and reduce intensity when looking from back by 30%"), none before a bright evening. The rays of that afternoon had been too much ("do not let the front lamps rays be such noticable visible and
  wide"): they were looked for step by step along a pixel's way, with a pattern in them. A beam is worked out whole now (`lampBeam` of `CAR_AIR` there): what a straight way goes through of a cone has an
  answer in a few figures, so there is no step or grain.
  Since the night after they open into a fan as wide as they do in life, their under side on the road some 3 m ahead (`WIDER`, `DOWN`, `FLAT`), with a touch of rays (`rayIn`: soft lines out from the lamp by
  the one figure that is the same all along such a line, so they cost nothing and stand still; he: "fan out a bit more and then fade out into the road ... just a touch or ray-ness"). And as the car nods,
  leans and turns the white goes over to blue and lilac, as a xenon's lens has it at its edge (`flash`, `S.hue`; he: "changed to blue and lilac in some logical lighty way"): by how far the body stands off from the
  last second's mean, so a hill or a car at rest is white; an eye on the edge of another car's beam sees its glass flash. And where something hangs in the air ("some more unifortm glow if driving through fog and dust and leaves") one soft even glow before the
  nose and a red one behind the tail (`?carrays=0` neither; the look's `clrays` CAR LIGHT BEAMS). How thick it is at a place says `thickAt(x, y, z)` (`src/thickair.js`): the mists, the steam, tyre
  smoke, dust and whirled up leaves each answer for themselves (`thickens`), and so does whatever else is to drift over a road there. All of it is lines in the pass that works out the sun's rays small
  (`LIGHT` in `src/look.js`, handed over as `carAir`), which runs there on every level already: no pass, program or picture more. A new small light in the air goes in there too, has no
  hard edges, stays off other cars' paint, and is never thinner than half a pixel of that pass (a quarter of the frame), or it is a row of dots far off.
  How others see them: `node tools/car-lights-mp-test.mjs` (after `npm run build`; two players in the real room, a computer's and a phone's picture). `only=crowd,crowdPhone n=10,25` fills the street with lit cars. Sixty lit cars are 0.08 ms of a frame and one drawing.
  And they give less where there is light already ("a bit of less intensity wehn other light mirroring or strong light is available around"): a car a quarter less under a row of street lamps, each spot
  the less the brighter it is without them (`shyOf` in `src/temporal.js`). A new light meant for the road ahead of a car is held back by the same line.
  And in LED white, with each car's own lamps behind (he, that afternoon: "more led color, an perhaps abit of a neony blue and purple touchj, very subtle ... throw a little less light ... stoney
  look for the ligth it throws on the tarmac ... some back light on all the time, but of course a lot less intense as the brake lights. do no tlet braek lights and regular rear ligths go over the
  corner signal lights"). A new car's line in `LAMPS` has its red (`tail`), its brakes (`stop`) and its reverse (`back`) apart, each where that car has it, never on its amber; a scan whose own lamp picture lights
  the amber gets its boxes in `tools/bake/car-signals.py` (the Audi 200's and the LFA's, in every city). A white that is to look electric there is written far bluer than it is to be and never up to
  the picture's top, where the film finish makes it cream; a red over some 0.8 comes out orange. So a brake is hardly redder than the red that is always on ("Perhaps more strength to the rear always on
  lights too"): it is told from it by its glow, and the two are raised together (`S` there). The light lies on the road's own stones (`stoneAt`; `?carstone=0`; the look's `clstone` STONES IN CAR LIGHT), fewer of them the
  further off: a stone is two pixels wide at any distance, and a stronger light makes grain of that (30 Dec). A city that hands over
  `createCarLights` without `CAR_BEAMS` and `CAR_AIR` has the lit lamps alone, and says how dark it is by `night`.
- Its steam has a look of its own in three kinds (`src/world/steamrise.js`; `rise` of `src/world/steam.js`, Riga's is the file's own): the three about as often, one cover in
  ten strong and the rest anything less (`share`). What reads the small mist noise up a
  column goes askew through it, or the same tuft stands over itself.
- Steam rises where a cover, a drain or a chimney is (`public/data/{hel,hml}/covers`, `tools/riga/covers.py`, from open street photographs), never at random: a place by hand is a row in `src/north/helair.js` or
  `hmlair.js`. None on the tracks' own tarmac but the Thunder circuit's own lids (`python3 tools/north/covers-clear.py` after a new survey or a changed lap). Nothing of it is met or felt by a car.
  In all seven cities only on paved streets and squares since 27 Dec 2026 (Martin: "reduce the amount of the steaming manholes outside of the city and parks ... noting needed to be removed from city center"): none on gravel, grass or
  park paths, a few on open roads, the towns' middles as they were (`tools/north/covers-paved.py`, a minute; last after a new survey or a bake of a city's ground).
- What hangs in the air there multiplies its light by the breath and takes its colour from the haze: a grey of its own reads as smoke before that sky.
- Its shade is drawn from the frame's own depths, never painted (Martin: "more shady on edges where road meets wall etc", then "reduce the dirtyness effect by a bit. also reduce the bottom ogf the houses going
  that dark"): the broad shade at every foot, nook and kerb and the worn edges are `deep` of `src/corner.js` (`&deep=0`; the look's `deep`, `edges`), the streets' dimmer foot is `fall`, the moon's shadow soft
  far off is `SOFT_FAR` (`&softfar=0`; `soft`). So a new wall, step or barrier there gets no dark foot of its own. What is to throw a lamp's shadow is found by `lampStands` in `src/main.js`
  (`&lampshade=0`): a prop, a parked car, a solid beside the road; a solid's `high` (m) says how tall where it is not what it looks.

## Where car people meet, in Helsinki and Hämeenlinna, live since 26 Dec 2026 (24 Dec 2026)
Martin: "research up to 20 (total for two cities) car culture hot spots and gathering places, underground things, some car club things etc. Detail them in Helsinki
and hämeenlinna. Add some performance and local legend cars parking here and there and other viby parts." Twenty-four places in Helsinki and Vantaa, ten in
Hämeenlinna; `tools/hel/README.md`, "Where car people meet", has the table, the tools and the limits.
- A place is a recipe, `tools/hel/blender/cars_<place>.py`, over `carlife.py` (stages, kiosks, neon, trailers, burnt rubber, chairs, cars): it writes the model, what a car
  meets of it and which cars park there (`src/world/{hel,hml}/{remaster,plan,meets}.json`). Never a mesh or a list in the game. After one changes: `tools/hel/cars.py tidy`
  or `tools/fin/cars.py` (the street cars keep clear of it) and its line in `tools/hel/marks-test.mjs` (`only=cars:`, `city=hameenlinna`).
- The 17 legends (`src/cars/models/legends.js`: Datsun 100A, Escort Mk2, Saab 96 and 900, Volvo 240, AE86, Bel Air ...) are parked cars only: no badge or maker's name, plates that begin with a 0 as
  no real one does. Their far form is a file on computers too (`tools/bake/parked-lods.mjs` after a change), the whole one built only when the player is near.
- The tuners, drifters and night garages (he, the same evening: "In addition to US stuff, what about tuner and performance and drift scene"): ten more in Helsinki and Vantaa, four in Hämeenlinna, on
  `tunerlife.py`, with 13 tuned kinds of car (`tuned.js`: 200SX, RX-7, E36, Volvo 940, Supra ...), parked only. Vermo's car park and Malmi's runway are drift pads (`src/race/driftpads.js`): Rapla's lock
  by place alone, no time taken. Another pad is an outline there and a line in `marks-test.mjs`.
- Real places and events, invented signs: no club's logo, no person, nobody's address. Nothing solid within a lap or on a street's own lanes.
- A place past the map's edge cannot be driven to however well it stands in a picture (the Vanaja works; `tools/fin/open.py` took the edge round them): drive it before it counts.
- Checks: `freeze-profile route=helshore | helmalmi` with `q=city=helsinki`, `route=hmlcars` with `q=city=hameenlinna`, plain and `touch`; the tuners' `heltuner`,
  `helpasila`, `helwest` and `hmltuner` the same way.

## The drag strip at Ülenurme in Blender, live since 28 Dec 2026 (28 Dec 2026)
Martin: "perhaps revamp ülenurma drag strip tarmac its lines and other items with blender and make it a notch nicer". `RUNWAY_FINE` in `src/world/runwayfine.js` (`?runway=0` as before).
- The runway is three pictures made by `tools/tartu/blender/runway.py` (its stones, its cracks, seams and worn paint, the launches' rubber), read by one text of a program for the tarmac and for all paint on
  it: a new line or number there is a strip in `runwayPaint`, never a canvas laid over it. The rubber is many thin soft streaks and ends before the finish, where he wants none.
- Arch, tree, cones, fence, flags, tents and the finish's posts are units of `tools/tartu/blender/dragstrip.py` (seconds to bake), set down by `src/race/dragthings.js`. Where each stands, what a car meets and
  the lamps stay `src/race/dragstrip.js`'s, whose plain shapes stand should a file not come: the strip has real times, so `toome-parity.mjs lap=drag` after any change.
- No dark blue or violet on cloth, boards or lettering in any city: `src/glass.js` takes such a colour on an upright plain surface for a window, and the banners mirrored the sky in patches.

## The drag race on Malmi's runway, live since 26 Dec 2026 (26 Dec 2026)
Martin, of the old airfield in Helsinki: "a slightly simplified drag race here? ... just showing the last races history in some way ... if there is room extend the track to 1/8 mile", "some halo on the
ground on either of the start places you are given an option to wait for others, challenge someone or practice run. multiple races can happen simultaneously like in ülenurme. rematch option"; and that evening "actually add then to the lap times part the malmi drag too". One game with two strips: Ülenurme's
code (`src/race/drag.js`, `worker/drag.js`), and what differs is in two places alone, never an `if` on a city elsewhere.
- What the server judges by is a strip in `src/race/dragrules.js` (`ULENURME`, `MALMI`: line, way, length, lanes, the floor each car's time has; `key` this browser's own bests, `any: true` two who wait in one lane race too, the newer put over).
  What the page needs is `COURSE` in `src/race/dragcourse.js` (names, marks, the replay's cameras, `choose: true` the three buttons). A third strip is a line in each, a file for its own things (`src/race/malmistrip.js`:
  lamps, halos, boards) and its exports in `src/cities/<city>.js`.
- Its best times are a tab of LAP TIMES in its own city and seen from the others: name, distance and words are the city's line in `DRAG_CARDS` (`src/race/trackpick.js`), by which every list of strips goes. A page with a
  switch that changes how the car drives (`LAPS_STAY`) sends its run with `nb`: judged, in the history, on no board. `node --import ./tools/draw-nothing.mjs tools/drag-board-test.mjs`, two minutes.
- A driver on either strip can challenge one in any other city: the yes is a page change onto that strip's line (`dch` in the address), where nothing is chosen while the challenge waits for its answer (`expectCall`).
  A page that does not know the asking city says no by itself. `node --import ./tools/draw-nothing.mjs tools/drag-cities-test.mjs`, four minutes.
- Whoever asked is kept for the one who said yes (28 Dec 2026; Martin, come over from Tartu: "went there and was not placed with the person. when i clicked wait for others, i was put together with the inital
  requestor": the asker had been paired with somebody who pulled in meanwhile, and nothing was said). `promised` in `worker/drag.js`: nobody else is put opposite them, so every new way of pairing asks it.
  Where one of the two is on a run all the same they race next by themselves (`due`, `settle`; the page's `st.next`), and a challenge that comes to nothing always says why. All cases: `drag-scenarios-test`
  (N1 on), with real pages `node --import ./tools/draw-nothing.mjs tools/drag-next-test.mjs only=<part>` (a minute and a half each, two at once at most: a page is some 2 GB).
- The other car of a race of two is drawn by `src/race/dragfollow.js` (the same day; "other car in drag can be hitchy"): how far it really got between its page's messages, not the speed it says, as a slow page
  drives in slow motion. On a real page it went back 145 times in one run before, once since. `node tools/drag-follow-test.mjs` (a second) after any change to the feed or to it.
- Whoever stands on a line and still chooses is in no pair and not known to the server: others see them, `crowded` in drag.js leaves them out where they stand in one's own place.
  While somebody waits there the panel has that race and a practice run alone, no choosing of others (Martin, the same evening); a button that moves there takes no click for its first 0.4 s (`showThree`). `node --import ./tools/draw-nothing.mjs tools/drag-choose-test.mjs`, a minute.
- The rubber worn into both lanes at the start (`src/race/malmirubber.js`; `?dragrubber=0`; Martin, the same night: "I like the" Ahvenisto "drift marks perhaps use that approach") is one grey picture that darkens the runway, made
  by `python3 tools/hel/malmi-rubber.py`; for the eye alone, no grip. Never a second layer of marks over it, nor strokes in the recipe there.
- The runway, gates, boards and what stands beside them are `tools/hel/blender/cars_malmi.py`; nothing of it within 8.6 m of the strip's middle. The drift course begins 57 m behind the line, so R goes back to the line only from the strip itself.
- Checks: `node tools/drag-malmi-test.mjs` (the rules and the server, seconds), `node tools/drag-launch-test.mjs none limits eighth`, and for both strips `drag-desk-test`, `drag-scenarios-test`, `drag-series-test`, `draglive-test`.
- Its tests with real pages (`drag-challenge-test`, `drag-replay-test`, `drag-pick-test` and the rest) want `node --import ./tools/draw-nothing.mjs tools/<test>.mjs` on a machine without a graphics card, any test
  of rules between several players does: with the picture drawn three pages stand still for minutes and the test never ends (26 Dec 2026); without it each takes one to four.

## Lit rooms, shops, neon and worn walls, Helsinki and Hämeenlinna, live since 26 Dec 2026 (26 Dec 2026)
Martin, of ten and ten ideas for the northern lights there: "8 definitely, not too dramatic with the gold and red" (warm windows and lanterns), life behind the windows, old shop signs and neon,
weathered walls; "Start builing, use blender. add also to the racetracks which might apply". `ROOMS` in `src/world/rooms.js` (`&rooms=0` none of it, `&alive=0` without the light on the
ground and the neon; the look's `rooms` LIT WINDOWS and `wear` WORN WALLS). `tools/hel/README.md`, "Lit rooms ...", has the tools and what runs again after a bake.
- A room is a tile of one picture read in the window's own pixel, along the eye's way: no shape, piece or program more for a window, whichever it is. A new kind of house or glass asks
  `roomBehind`; which window is lit, and when it goes on or off, is worked out from its number and the clock (`roomLit`), the same in the wall's program, the light on the ground and the script.
- No glass in the plane of another face (26 Dec 2026, Martin: "some windows flickering"): each pane has its own room, so two in one plane flicker. After a landmark's bake, any city's: `node
  tools/coplanar.mjs public/data/<city>/bake [name]`, a few seconds. The parts set on houses (`timber`, `houseparts`) keep a corner in steps of 5 mm: what lies on another
  face there stands 5 mm off it at least (30 Dec: the wooden houses' doors, their panes 2 mm off, flickered). And a window keeps its light for 10 to 40 minutes, or a long house blinks.
- Light on the ground is never a real light: sheets laid on what is there (`src/world/alive.js`), one shape for all of them, filled in the queue as the car goes. What throws some says so in a list
  (`GLOW` among a house's parts, `LIT_PLACES` for a landmark's shops and a wall's lamp), never by a mesh of its own. A home's pane is dim, a shop's warm: his "not too dramatic".
- Colours of light are given as the screen shows them and blended there (the frame is 8 bits a colour as shown), so a figure worked out in linear light comes out pale.
- Shop signs that hang there by the city's register are the only real names; every neon sign and old board is invented.
- And the houses made by hand, all seven cities (27 Dec 2026, Martin: "go over all the hand built houses in all cities but yes especially tartu and tallinn. make sure the toomemäe lap houses get them too, this addsa
  lot of reality"; `src/world/frontrooms.js`): a sheet of glass a finger before each painted window, which falls together to nothing at its corners while the window is dark. Where the windows are it takes from what the
  painter notes down (`relief.js`, `bareRelief()` for a wall that has no shapes), from the upright panes of glass colour among a place's plain boxes (`PANES` in `src/race/landmarks.js`; only one in a house's wall, by the
  roof behind it), and from a landmark's `glass` part (`landrooms.js`). So a new front needs nothing for it but the painter's own `win`, `shop` and `door`; one where nobody lives says `rooms: false` in its spec, a landmark goes
  into `NONE`, whatever is named a church is left dark by itself. One piece a 48 m of street, one program for all, made behind the bar. Orident's breaking glass has none.

## Helsinki Thunder, the street circuit of 1997, live since 26 Dec 2026 (24 Dec 2026)
Martin: "Helsinki Thunder circuit. This was a city track used in 1995-1997. Lets use the 1997 verison ... use the same streets and barriers and logos etc and
buidl them on the current houses/facades ... Go frame by frame and pick up again as many details as possible". `?city=helsinki`, the lap `toome` of
Helsinki's room (`LAP_MIN.helsinki`); `tools/hel/thunder/README.md` has the frame, the tools in order and the checks.
- 3,045 m between concrete walls on today's streets, which stay open to the city's traffic: the wall has gaps where they cross (`GAPS`), and a hot lap that leaves
  by one is caught by the limits and a hidden gate every 10 m. Everything beside and on the road is a line in `src/world/hel/thunderplan.js`, by station (2 m).
- Map squares 2_14, 3_13, 3_14 and 4_13 hold the course's own ground: a new bake of the city runs `ground.py` again, and a tool that writes them anew leaves these four.
- The recording is for looking at only: no frame of it in the repository or the build, and no people beside the track. The beer's boards of 1997 are the Anderson's,
  printed on pale cloth, never their neon on black, the name black and on every other one teal (`inTurn` in `thunderplan.js`; Martin, 24 and 25 Dec 2026), and a tap on one opens their page (`src/world/hel/thunderads.js`; a board of theirs gets its size in `FACE` there).
  That they can be pressed they say themselves (30 Dec 2026, Martin, out of five drafts: a drop with its rings, "the loose corner", lower left on the long boards and upper left on the small, with TAP and an arrow, on a computer a mouse pointer that clicks (`TOUCH`); `src/world/hel/thundertap.js`; `?adtap=0`): lines in the program they were drawn with
  already, no shape, picture or drawing more, told by two bytes a corner which board it is. A drop every 8 s, the corner up for 5 s of 16, by the spawn 2 s up and 1 s shut, over and over. A new board of theirs needs only its line in `FACE`; a new size of it in `boards.py` also its place in the picture there.
- The houses beside it are recipes after Martin's street photographs (`tools/hel/blender/thunder_*.py`, the street's things in `thunder_things.py`), and the tarmac's fresh, old and
  mended stretches are a list by station (`TARMAC` in `thunderplan.js`): a wrong one is mended there, never by a mesh laid over the road.
- Its wear (26 Dec 2026; Martin: "do 1, 2, 3, 4 in blender of course and just a touch of 4 in some parts of the track"): covers and grates that clunk softly under our wheels, leaves and litter at the walls' foot that
  swirl up behind a car, scrapes and car paint on the concrete, a few old markings painted over. Where each lies is `src/world/hel/thunderwear.js`, by station; what it looks like `tools/hel/thunder/blender/marks.py`
  and `tools/race/blender/street.py` (then `marks-pack.sh`). For the eye and the ear alone: nothing of it is felt by a car. Loose things anywhere else go through the same engine, `src/race/litter.js`.
  And the rubber beside its line (the same day; he: "add marbles to thunder track, feel free ot be generous with them"; `src/world/hel/thundermarbles.js`; `?marbles=0`): over a hundred thousand bits, so `litter.js` looks
  up only the squares of ground round the car, the nearest first. What lays that many goes station by station in plain functions, and a phone's share is laid, not thrown away again (`phone`): laid in the generator they
  put 95 MB on a phone's peak, nothing now. In a dark city such bits are partly grey (`pale`), or nobody sees them. The big ones stay near black
  (30 Dec, he: "looka bit liek stones"): the cars' lamps light whatever is pale. After `line.py` run `gloss.py`: the road mirrors less on the worn line.
- The metro's viaduct, Kalasatama station and the train are this thread's too (`src/world/hel/metro.js`): the city's own line stops at x 1257 and x 1858.
- Its walls run as straights and even arcs (Martin, 24 Dec 2026: "review all the barrier placements. in some parts it is somewhat wavy"): `lap.py` sets the drawn edges out anew, so a wave is mended in
  `course.json`, never in the game, and the lap's neon edge lies on that line whatever stands beside it (`fixed` in `src/race/race.js`). What the ground beside it is of is `tools/hel/thunder/patches.py`:
  the city's register says nothing for most of it, and the game takes that for tarmac.
- Its walls take a car's speed for as long as it leans on them (26 Dec 2026; Martin: "review scenarios of riding the walls fro quicker corner speed"): `SCRUB` in `thunderplan.js`, `wallScrub`
  in `src/cars/physics.js`. A box of `world.addSolids` or a pier says `scrub`; one that does not is as it was, to the last figure. Without it a bend taken flat out along the wall was 1.5 to 2 s
  quicker than on the road, and the first records there were driven so (the Focus 9 s of a lap at the walls, the GT3 RS 19). Another lap between walls wants it from its first day. A hit takes more than a touch, or a slow car's quickest brake is the tyres.
  Since that evening so much only along the outside of the turns (`OUTER` there, `scrubAt(side, station)`; he: "reduce the stickyness of the walls ... in the places it will not gain much time. leave the
  stickyness to to the outer edges of turns"): the other walls, three fifths, take half of it (`SCRUB_LIGHT`). A changed bend moves its line in that list; `thunder-limits-test.mjs` finds an outside left out.
  And a hard hit there does not stop a car dead (the same night; he: "Make it bounce or spin so the speed drop is not so severe"): `world.wallSwing` throws it off, turns it round and takes the rest in the
  next second; its rows of tyres are bodies that spring back (`spring`, `home` of `addTyreWall`; `src/world/hel/thundertyres.js`). Another lap that wants either says so by those; with a figure changed, search the bends again.
  And no wall holds a car as if it were glued there (30 Dec 2026; he: "reduce the potential cheating places stickyness by quite a lot, but try to solve it by spinning the car", "take like 10cm of the wall out abruptly"): there, at
  Ahvenisto and on the speedway `SCRUB` is 0.2 (0.7 until then), and where riding could win a block stands 10 cm out of the wall every 12 m: `addSnags(world, snagsAlong(boxes, 12))` (`src/cars/snag.js`). What is seen
  there is the regular barrier with one length of it a little out of line, nothing added: no straps, tape, planks or rust (Martin, the same night: "take againb the regular barrier, and bend it out a touch from the junction", "do not add any wood etc to it"), made in Blender: `railcrash` in Ahvenisto's rail (`tools/fin/blender/build.py`),
  four fence sections on the speedway, slabs come forward in concrete (`src/world/snagblocks.js`); every bump has one, at its very place. It spins whoever slides along the wall; slowly, or a hand off it, nobody meets it. Another wall that could be ridden gets the same two, never more `scrub`.
- One opening leads to ground that costs nothing (the same day; he, of the limits drawn on a picture from above: "looks good! added one run off allowance"): `src/race/thunderrelax.js`, as
  Ahvenisto's `ahvrelax.js`. After any change to the course, the walls, the limits or that line: `node tools/thunder-limits-test.mjs` (no page, seconds), and `node tools/race/pace-geometric.mjs thunder`.

## Tapa at the end of Tallinn's Narva maantee, live since 24 Dec 2026 (23 Dec 2026)
Martin: "Lets do the same for Tapa ... an extension to Tallinn. Driving out from the tallinn narva maantee". Rõngu's way, moved to Tallinn's map
(`tools/tapa/README.md` has the frame, the tools in order and the checks); `?tapa=0` leaves the town out, `&army=0` the vehicles on the big yards.
- What stands there is data and recipes, never code a house: a house that looks wrong is a line in `tools/tapa/looks.txt`, a wrong roof is
  `tools/attach/roofs.py` (any attached town: the 3D houses held against the laser flight), a hand-made place a recipe in `tools/tapa/blender`.
- The army base stays generic: real shapes of houses, roads and courts from the public air photo, plain vehicles without a make set out by a rule
  (`tools/tapa/yards.py`). No word on what a building is for, nothing of bunkers, gates, fences or guarding, no other source looked up.
- Squares 21_6 and 22_6 are the autocross track's: a tool that writes the town's squares anew skips them.

## Tapa's autocross lap, live with the town since 24 Dec 2026 (23 Dec 2026)
Martin: "create a timed lap on the autocross tracks ... recreate the 2023 autokross tapa etapp track, its layout, the look and feel of the
whole track with all the details (similar as in ahvenisto) and modeled in blender ... do not add people". `?city=tallinn`, the TAPA button (`&tapa=0` without the town);
`tools/tapa/cross/README.md` has the frame, the tools in order and the checks.
- A second track of Tallinn's room (`rx`, as Pärnu's rallycross), its course `src/race/tapacross.json`, its rules `src/race/taparules.js`: 1,415 m of clay,
  the big outer ring of the in-car recordings. The club writes 1,100 m; he, told so: "not worth shortening".
- For practice, for now (24 Dec 2026; he: "keep the timing, but show that it is practice mode and do not save lap times as of yet"): `TAPA_PRACTICE` in
  `src/race/tapapractice.js`. No garage card, no TAPA tab, no lap posted or kept, by the page or by Tallinn's room; the README says what to do when it ends.
- Its limits go by the wheels (`src/race/rxwheels.js`; he: "4 wheels over edge + 50cm ... the gates and reverse blocks"): +2 s past half a metre, +5 s past 1.5,
  hidden gates every 10 m, 50 m the wrong way ends the lap. Another gravel lap takes the same by `wheels: { free, step }` in its `rxRules`; Audru's rallycross and
  SUPERMOTO judge the car's middle as their boards were driven. After any change to the course or the rules: `node tools/tapa-cuts-test.mjs`.
- A track on no road of the map is drawn on both maps by itself (`strokeTapa` in `src/main.js`).
- Its clay (30 Dec 2026, Martin, of drafts: "implement ... just check the tread marks the tyres leave behind, screenshot has more tractor-y ones"; `src/world/tln/tapaclay.js`, `tools/tapa/cross/worn.py`; `&tapaclay=0`): the speedway's way, a
  mesh of its own over the ground with one baked picture, for the eye alone: no height, grip or lap knows of it. What a car leaves there is `LOOK.SHALE` with small staggered blocks (`treadOf` in `src/skidmarks.js`, under `CLAY`), never lugs.
  The other unpaved tracks keep the look they have until he says so ("on hold for other tracks").
- The two map squares under it (21_6, 22_6) are the track's own work: ground picture, heights, trees, plants. A new bake of them runs `paint.py`,
  `ground.py`, `green.py` and `track-woods.py tapacross` again, and a town's tool that writes a folder anew leaves these two files.
- Everything beside the clay is a line in the lists of `src/world/tln/tapacross.js` and `tapatyres.js`, by metres along the lap and metres off its middle.
  The tyres are bodies a car shoves (`addTyreWall`): one that lies over a border costs lap time, `node tools/tapa-cross-test.mjs` holds that none does.
- His recordings, stills and the slanted photos are for looking at only; no people, no real firm's name; nothing is said or looked up about the training
  ground beside it.
- Plants that are to stay a fresh green on a Tallinn page pass the pastel pass by (`own: true` in `tallGrass` and `copies().mesh`): softened,
  the blades came out frosty white in this light.

## Vantaa's kart track in Helsinki, live since 26 Dec 2026 (24 Dec 2026)
Martin: "Vantaa kart track ... right beside the airport. It's a bit longer than rapla, but perhaps more twistier ... Build again everything
in blender. Also add drift to Vantaa kart with same approach as in rapla. Rapca steering angles and quickness for the whole kart track
too." `?city=helsinki`, its star on the big map; `tools/hel/vantaa/README.md` has the frame, the tools in order and the checks.
- A practice track for now (26 Dec 2026; he: "keep the POI ... keep the timing and even show result for like 5 sec, but it is not saved ... remove vantaa track
  from the list of tracks in the garage and lap times board etc."): `VANTAA_PRACTICE` in `src/race/vantaapractice.js`. No card, button, board, drift board or record
  of it anywhere, nothing kept or sent, by the page or by Helsinki's room; the README says what to do when it ends.
- Track `rx` of Helsinki's room (as Pärnu's rallycross), 1,286 m of tarmac; course `src/race/vantaa.json`, rules `src/race/vantaarules.js`,
  the place `src/world/hel/vantaa*.js`. The city's own tools keep out of x -450..550, z -8800..-8000.
- After a new bake of the map squares 1_-12, 0_-12, 0_-13 or 1_-13: `tidy.py`, `ground.py`, `paint.py` there, or the lap is flat and the
  city's plain blocks stand on it.
- What stands beside it is a list in `tools/hel/vantaa/things.json` (by eye, over the photo) and a unit in `tools/hel/vantaa/blender/`,
  never a mesh of its own. No people, no real firm's name; his recording is for looking at only.
- `RX_FAR` in `src/main.js` is what a second track by itself in a corner of its city's map has (Tapa's, this one): its hold while
  lapping, its ground before the first metre on a computer, its line on both maps, H. A third such track joins it there.
- The drift score is KART's code with a course handed over (`src/race/driftscore.js`), its board the room's own once it is no practice track; the steering is
  Rapla's by place (`src/race/vantaalock.js`), as Ahvenisto's stadium has its own.
- `node tools/vantaa-test.mjs` (dev server, 5 minutes) after any change to the course, the walls, the kerbs or a way in or out.

## Nature under the northern lights in Hämeenlinna and Helsinki, live since 26 Dec 2026 (26 Dec 2026)
Martin, of ideas for the northern lights look: "seeing a lot of leaves here and then which play when you drive thorugh them and swirl around", reeds and creeper "also perfect", moss in the cracks, birds, visible wind;
"Start builing, use blender. add also to the racetracks which might apply". `tools/fin/README.md`, "Nature under the northern lights", has each part, its file and its switch (`&nature=0` all of it).
- All of it is worked out near the car from what the map has there (trees, kerbs, walls, shores), in the work queue, for the eye alone: no list to keep, nothing to run after a bake. Calm colours, no fire red.
- Loose things that a car throws up are `src/race/litter.js` everywhere: a new kind is a line of figures, never an engine of its own. `room` is for what comes and goes by squares.
- One wind a page (`src/world/wind.js`): what sways asks `gustAt` where it stands, in the corners' program; never a sine of its own beside it. A city that wants it is a name in `WINDY`.
- Trees bow in that wind near and far alike (`BOW` in `src/trees/skin.js`); their kept shadow stands. The oldest park trees are kinds 17 to 19 (`tools/trees/oldwood.py`, `OLD_TREES`; `&oldtrees=0`), told by a tree's height and width in the scan, never by a list.
  Their bark is one picture for all of them, modelled in Blender (`oldbark.py`), its furrows followed by the eye; the 28 greatest (kinds 22, 23) are picked out of the map by `greats.py`: run it after a new bake of either city.
- Birds (`src/world/birds.js`) are any city's: a list of places, and `scare` for what else puts them up. Creeper takes any wall that is told to it (`creeper.say`).

## Finland's and Riga's effects in Estonia, live since 26 Dec 2026 (26 Dec 2026)
Martin, picking 24 of the 40 rows of a table of effects by city: "add the estinia additions currently under fin=1. we can then make a combo launch for new EE features + full finland launch at some point. once
added, try to make everything more optimized aswell". `EE_MORE` in `src/city.js` is the one switch (`&eemore=0` the live page beside it); a page without it asks for none of the code or files. For whoever adds the next:
- All of it is one file of the build, `src/cities/estonia.js`, put into `parts[CITY]` beside the city's own; what is Estonia's alone is in `src/world/ee/`. Nothing there is a second copy: Finland's or Riga's own
  code is asked with other places and values. Their skies stay, their streets stay dry, and every value is calmer than in the dark cities, whose light it was made for (lamps 0.35, shade 0.6, worn walls 0.35).
- What lies where comes from tools, never from a list written in the game: steam and lids `tools/riga/covers.py` (none by a lap: `tools/north/covers-clear.py`), signs, lines of lights and gateways
  `CITY=tartu tools/tartu/lanes.py`. Landmarks lit from below are lines in `src/world/ee/floods.js`, their heights measured on what stands there. Run the tools again after a bake of a city's houses.
- Loose rubber and stones on the laps (`src/world/ee/lapbits.js`; `&lapbits=0`) go into the leaves' one engine and are laid by the worn line's own picture (`LINES` in `src/race/lapline.js`), so another lap with a
  worn line needs its label there and nothing else. No lap knows of any of it: `toome-parity.mjs` with `on=city=<city>` holds that.
  How much lies on which lap is `MUCH` there (27 Dec 2026; Martin: "a greatful amount of marbling to pärnu ... different size marbles. but nnot larger than current ones", "a bit more to rapla", then Pirita-Kose and
  Toomemägi with "Ahvenisto amount ... some with smaller grain size"): bits a metre, how many small grains among them, how far a ridge runs on after a bend. No bit is larger than `BIG`. A phone is laid two fifths of them
  from the start (`PHONE`), never all and most thrown away; the most that are ever round a car are `caps`, so a denser lap costs its shapes there and nothing else.
  Biķernieki's circuit and rallycross have it too (30 Dec 2026; Martin: "lets add marbles to autocross and bikernieki track too"; `src/world/riga/bikmarbles.js`), near black as Rapla's (`SOOT`), hardly any on the pale bed. Tapa's
  autocross is driven on gravel tyres, so loose clods lie there instead (`src/world/tln/tapaclods.js`; `?tapaclods=0`). What lies on a mesh that is itself drawn nearer than the ground (that clay) needs a `polygonOffset` of its own, or it is under it.
  At Audru the ridge is painted on the road ahead too (29 Dec 2026, Martin: "teh marbkles appear when you are very close to them, so the road ahead seems without marbles"; `src/world/ee/farbits.js`): from where the
  models thin out to 230 m, strips with one tiling picture multiplied over the tarmac, bits twice as large and a lumpy shade coming in with distance, as a real bit is under a pixel from 25 m. Another lap has it by `far: true` in `MUCH`.
- Working car lamps are lit in all four cities, but they light the road in Rapla alone (Martin: "head ligths that light the road only rapla, all other car lights in all EE"), and there alone the air shows
  them, the two beams before each car as in Finland (27 Dec: "add the same lights also to rapla"), a little weaker (`DARK`, the last lines of `src/cities/estonia.js`), and since
  30 Dec that light goes on to walls, signs and trees as in Riga (`src/cars/worldlamps.js`), a third as strong.
- Phones: the very old trees take the far views and the shadow of their own kind (`as` in `src/trees/kinds.js`); what needs the picture built up over several frames (lamp light, wide shade, lit landmarks' stone) is a
  computer's (`BUILT_UP` in `src/city.js`; Finland's and Riga's pages have it on phones too).
- A light worked out from the frame's depths asks first whether its pixel can have any (the same day): the lit landmarks are held to their boxes on the screen (`uFloodOn` in `src/floodlight.js`), the lamps' light to one smooth
  read of its small picture (`lampAt` in `src/temporal.js`), the worn walls to the strip under an eave or a sill (`src/world/rooms.js`). By Tallinn's Viru gate the lit landmarks went from 21 to 8 ms of a frame on the software card, the same
  picture; what is left of all 24 effects there is some 8 % of a frame, 12 in Pärnu's Rüütli. To weigh a part, hold the sharpness (`&dynres=0&hold=0&gfx=high`), a browser a page, and count pieces and passes: whole frames differ by a third from run to run.

## Walls that are not one flat tone from end to end, all seven cities (26 Dec 2026)
Martin: "also invlude the shading of buildings that seem quite flat from one end ot the other". `src/world/alongwall.js` (`?alongwall=0`; the look's `along` WALLS NOT FLAT). For whoever makes a wall next:
- A flat wall has one normal, so sun and sky light all of it alike. Now light lies in soft pools some 20 m wide by the place on the map, so it goes round a corner and on to the next house without a seam; a recipe's long
  wall is lighter at its end nearer the sun; paint is bleached here and there; and seen flat along it a wall takes a little of the haze's colour. A new wall needs nothing for it: the recipes call `wAlong`, every plain Lambert
  material has it by the kind's one hook. Only a material with a hook of its own that does not call the kind's is left out.
- No picture or program. A recipe's wall works its pools out at its corners (`ALONG_VERTEX`: four figures along it, 6 bits each, in the free part of a value the corner handed over already) and a pixel only goes from one to
  the next; a noise in every pixel was most of the cost (the same evening, Martin: "anything that could be done to the 3 to 4 % to reduce it?"). Only a plain material's wall, which does not know its own ends, asks the noise. It is laid on after the lines that know a window by its colour (`src/glass.js`): a grey wall in a pool of shade is as blue as a pane.

## Paving stones that stand up out of their joints, all seven cities (26 Dec 2026)
Martin, with a finger on the stones of a Helsinki avenue: "perhaps the tiled pavement, to be also a bit 3d so the top of the tiles are just a touch higher than in between etc?" `src/world/stone3d.js`
(`&stone3d=0` flat; `&stone3d=1` tries it in a live Estonian city; the look's `stone` STONE DEPTH). Setts, slabs, blocks, a yard's paving and the trams' track. For whoever lays stones next:
- Only the eye's way through the picture is followed, some 1 to 3 cm down: no shape, piece, program or physics more. Near the eye alone (17 m, a phone's 10), let out to nothing before a joint is under a pixel.
  At speed they lie flat (let out from 45 km/h, gone at 85) and on the bottom graphics levels too (`stoneAt`, `stoneDepth.on`): a frame full of setts is some 7 % heavier with them.
- A picture of stones says how high it stands in a channel nothing used: the Blender ones out of the same models (`tools/tln/blender/tiles.py heights`, run it again after a change to one of the four), a painted
  one as it is painted. A material takes it by `stoneTop(sh, {...})`. The ground's own setts and yards are worked out from the same rule as their colour (`settHigh`, `paverHigh`): a change to one is a change to
  the other, or a joint's colour lies on a stone's top. That program reads all of a card's 16 pictures already: nothing there may ask for one.
- How finely that way is followed goes by the frame's own dots (`gDots`; the same evening, Martin: "anything to be done perhaps with the 2-10% uptick of heaviness?"): a stone's top is met at the first or second look, only
  a joint that shows gets the steps, and nothing is asked where all of it would move under half a dot. A third to six tenths of what the depth cost went, the same picture to the eye. How a street's stone leans is worked out from its
  shape (`sN` in setts.js), not by looking twice more; a stone of a street is worked out only where one is seen (some 15 to 20 m); and the eight covers' dips are asked all at once first: one after another they were a tenth of a street's drawing.
  Such a cut is judged moving too (the same frames 12 mm apart, how much each pixel jumps): a whole number of steps flickered where it went from three to four, and a slope that did not ease off as a pixel grows as wide as the edge sparkled.
- Its depth is lighter in every city since 30 Dec 2026, a fifth off all that the Senate Square's paving costs (measured there alone; Martin, in Helsinki's Senate Square: "some hitches in helsinki square"; then "see if the paving making lighter fix can go everywhere else"): a pavement's picture is read one smaller copy at a time
  (a whole `lod`), never again where the eye's way meets the stone, and once towards the sun for how it leans (Riga's wet mirror wants both ways). It is all in `stoneTop`, so what goes through that or `standUp` has it. What a program's change costs,
  its text beside the old one on the same drawings: `node tools/program-cost.cjs name= has= v= city= pos=` (dev server, alone on the machine, a minute or two); whole frames differ by a third from run to run.
- What flat stones had painted on for light (`0.8 * dot(sSl, ...)` in terrain.js) goes down where they stand up, or every edge is lit twice.
- A kind of yard has to be hard ground in the cover picture too, or its stones never show (`UNDER` in roadtex.js: Helsinki's 3,000 stone forecourts and park paths were plain tarmac until then).
- No two streets of stone are laid or worn alike there (the same day; Martin, with three street photographs: "some more depth and variance. different gaps. different levels of worness", wheel tracks, repaired
  patches, "a very few stones missing", "a bit of a domed shape", "a few very new ones", then of eight more ideas "you can do all! not too dramatic with some of them but what makes a nice balance!"). How old a street
  is comes from its name (`settKind`, `src/world/settkinds.js`; the few told by hand are `KNOWN` there): a street that looks wrong is a line in that list. The tone picture carries it, `src/world/setts.js` draws
  it: gaps, colours, wheel tracks polished dark, patches of other stones and of tarmac, moss where nobody drives, arcs, sunken spots with a little water round covers. `tools/settlab.html` (dev server) shows
  every kind side by side without a city. Trams' strips have the same wear and long blocks along the rails (`src/world/hel/rails.js`; which streets: `tools/hel/tramstreets.py`).
  - Counting stones by the ten thousand, a card's `sin()` says the same for all of them: 10 km from the map's middle every stone was one blue grey, while the lab near its middle showed them mixed. A hash of a
    stone's number goes round in 1024 (`sHash`), and a new pattern is looked at in a real street far out, not in the lab alone.
  - What lies flat ON the lit ground wants its dapple too (`dappleTop` in terrain.js), or it stands as if in the shade beside a road in the moon's light: the tram strips did.
  - Domed streets are real ground (`src/world/crown.js`, 6 to 11 cm; `?crown=0`), never by a lap, under rails or on a phone, whose ground is triangles of 4 m. The rumble of old stones (`src/world/settfeel.js`,
    `car.setts`; `?rumble=0`) is the body drawn and the sound alone: no wheel, grip or lap knows of it.
- Estonia's four cities have all of it with the rest of `EE_MORE` (`src/city.js`; Martin, the same day: "could this be added to trt and tln and pärnu too? also to tartu racetrack after first corner etc. but make sure it
  does not cost much"), but for the domed streets: hand-made places and laps stand on the measured ground there. What came of it for every city:
  - A street's rows lie along few ways (`settWay` in `settkinds.js`: pieces of a street within 5 degrees of each other take the longest one's). By each piece's own way a bend drawn in ten points was ten fans of sliced stones.
  - Paving laid by hand (a painted or Blender picture on a strip: Küüni, Raekoja plats, islands, cobbled gutters) stands up too: `noteHigh(map, [the joint's colour])` once the canvas is painted writes how high its stones
    stand into the picture's own alpha, and `standUp(material, metres)` reads it; `tiled(material, 'slabs' | 'pavers' | 'setts' | 'flags')` does both by itself. One text for all of them, no picture more. Its uv has to lie flat on the ground.
  - The picture at the end of the eye's way is read once, plainly, after the branch, never by slopes of one's own (`textureGrad`): with the pictures' slant smoothing that one read was four fifths of what the depth cost. A
    square full of laid stones (Raekoja plats) was two fifths heavier for the software card with it, a sixteenth since, the same picture; Finland, Riga and Tallinn's pavements too.
  - Tartu's Raekoja plats is the ground's own stones since 28 Dec 2026 (Martin: "could raekoja plats also have the sophisticated stones?"; `raekodaVectors` in `src/world/raekoda.js`): one tone over the square through
    `toneOver`, `markSkip` for the streets' middle lines, and no sheet laid over it but its slab bands. Another square of setts goes the same way, never as a painted picture on a sheet.
- A street's single stones are seen to some 25 m (29 Dec 2026; Martin, of a line across the setts beside the car: "possible to extend ahead for like 10 more m or so the detailed part?"; `settLook` in setts.js). A course is under
  a pixel high past 14 m, so there two courses are drawn as one, whole stone by whole stone (`sZ`): no finer lines than the picture has dots, so nothing flickers. A frame costs the same: a read near the car that nobody saw went for it.
- Dry paving has the tarmac's thin mirror too (29 Dec 2026; Martin: "just lsightly without wetness ... add the same mirroring to the new nice pavement aswell? just a touvh of mirror"; `paveFilm` in
  `stone3d.js`; the look's `pfilm` PAVING MIRROR, 0 none): whatever goes through `stoneTop` or `standUp` has it by itself, on the stones' tops, no program or picture more, under 2 % of a frame in a square full of
  it. It goes with the road's `film` and patches, a little softer than the car's paint sees them, or it reads as wet. Not Riga's, whose paving is wet.

## Worn streets: Helsinki, Hämeenlinna and Riga (26 Dec 2026)
Martin: "regular roads in new cities and countries ... some heavy used street lanes have more of a double track look, also a bit perhaps worn into lower than the other part of the
street ... creating some waviness. any other ideas?", then of eight ideas "do all except 4, with maybe more focus on 3, 5 and 7 (7 with even blender if possible? ...). also for
riga whichs is wet you can use 4": 3 stopping zones, 4 water in the tracks, 5 rubbed paint, 7 broken edges. `src/world/roadwear.js` (`?roadwear=0` none of it; the sliders `rwear`,
`rpaint`, `rwater`), its shapes, looks and paint in `src/world/wear/`. For whoever does a street next:
- What is worn where is a file a map square (`public/data/{hel,hml,riga}/wear/`), out of traffic counts, lights, bus stops and the kerbs: `python3 -I tools/bake/roadwear.py city=...`
  after a new bake of a city's streets or kerbs, or the tracks lie beside the lanes. A wrong one is mended there, never in the game. Another city is its name there and the three exports in its
  `src/cities/<city>.js`.
- Nothing of it by a timed lap (`off_laps` in the tool: a new track gets its line there), on a bridge, in a tunnel, on stone or on a street laid anew: the wheels feel it (ruts of 12 mm, ripples of 4 mm
  before a light, `world.addBump`), and records were driven on the road as it was.
- All of it multiplies or lies over the road that is there, as see-through pieces near the car (135 m, a phone 90): the ground's program has none of it, its 16 pictures are all in use. The tarmac's
  own pile of pictures (`gravelPile` in `src/world/terrain.js`) is what tracks, water and paint are broken up by.
- A square's painted lines go through `world.wornLines` there (`src/world/wear/paint.js`): each knows its place in its lane, so a new painted line needs nothing for it. Elsewhere `roads.js` draws them as ever.
- Water in the tracks says how wet it is in the frame's alpha (the lesser of two, `MinEquation`), so the wet street's own mirror does the rest; where that pass is not, it mirrors the sky itself.
- Cracks and broken edges are one picture made in Blender (`tools/bake/blender/roadwear.py`), the loose pieces beside them go through `src/race/litter.js`.
- Tartu (Rõngu), Tallinn (Tapa), Pärnu and Rapla have the broken edges and their loose pieces alone, live with the rest of `EE_MORE` (the same day; Martin: "The coarse
  tarmac edges are amazing. I think is Def one thing for other worlds too", then "add the estinia additions currently under fin=1"): some 3,300 km of edges, wherever drawn tarmac ends without a
  kerb, none within 60 m of a timed lap, and nothing of it felt by a wheel. `EDGES` in `roadwear.js`; after a new bake of a city's streets, kerbs or hand-made ground
  `node tools/roadside-dump.mjs <city> <dump>` and `python3 -I tools/bake/roadwear.py city=tartu|tln|prn|rpl dump=<dump>`. Two things gave way there: the pale line painted for a kerb where a
  street has none (`src/world/wear/bare.js`; Tartu's went before) and the pale mist of the photo at the tarmac's edge (`SHARP_EDGE`, the laps too).
- What Estonia's four get of the Finnish cities' and Riga's richer things asks `EE_MORE` (`src/city.js`; `&eemore=0`) and is exported in `src/cities/estonia.js`, a file that only such a page loads,
  so the live pages stay as light as they are until Martin says launch.

## Riga, the seventh city and Latvia's first, behind `?riga=1` (24 Dec 2026)
Martin: "lets broaden the map. Lets build Riga! New country and new city. Lets put it under riga=1. go for full realism with blender in terms again of facades, colors,
shapes, greenery, pavement ttypes, kerbstones and sidewalks, signage, etc. Main gas stations stores. Add 5 POI points and detail them highly. Lets gor for a bit of an
artsy vaporwave look ... llight falling through the trees in a dramatic way ... Not too dark. Still keep realism", and (his "player" was a slip for it) "make sure that plaster is not too dirty looking".
`?riga=1&city=riga`, 514 map squares inside his outline; `RIGA`, `RIGA_FLAG` in `src/city.js` (`&blender=0` the plain map). `tools/riga/README.md` has the frame, every source
and all tools in order, `tools/riga/parts/` each part's. A key of its own: `?fin=1` does not show it, and no other page lists it.
- Its pages send nothing to /stats while it is hidden, but an iPhone's page of it that died leaves its one line there (30 Dec 2026; `dtx` in `/api/stats?days=N`, shown nowhere): as `dth`, but what was being built is `t3`
  at the speedway, `t2` the rallycross, `t1` the circuit, `t0` elsewhere, then the graphics level (`hiddenAt` in `src/main.js`), and `h` with a number where the browser gave
  that page no process of its own: how many changes of page the one it is in has seen since it was new (2 Jan 2027).
- Made as Helsinki was, of the city's own open data (laser scan, 3D houses, land register, OpenStreetMap), so a fault is mended in a tool or its list and the squares made
  again, never in the game: a house's look is a line in `tools/riga/looks.txt`, a street's width and kerb height `widths.py`, a brook on a slope `BROOKS` in `ground.py`.
- Its five points are the House of the Blackheads, the Freedom Monument, the Central Market, the National Library and Alberta iela (stars in `PLACES` in `src/world/riga/world.js`):
  recipes in `tools/riga/blender/`, what a car meets of them `src/world/riga/plan.json`; `CITY=riga node tools/hel/marks-test.mjs [only=]` drives at them (`tools/riga/drives/`).
- The Biķernieki circuit's squares and what lies inside `tools/riga/track.json` are that track's own (next section): the city sets nothing down there.
- Its first sky was a style of its own, ROSE (`src/sky/styles.js`), lighter than the others, its fog thin and its colours fresh (the `RIGA` line of `LOOK_OPTS`); its plaster is
  clean, an even fine nuance and hardly any blotches or streaks of rain (`RIGA_CLEAN` in `src/world/tartu/houses.js`, `render` for `plaster` in `tln/bake.js`): Martin asked for both.
- It has skies of its own beside AFTER RAIN (Martin, 30 Dec 2026, of the 18 there were by then: "leave only after rain, teal orange, stardrift, storm heart and nebula. delete other riga presets", and the galaxy
  "lets build on it further"): TEAL AND ORANGE, STARDRIFT, STORM HEART, NEBULA, MILKY WAY, STAR SILK, on the SKY pill, on a slider of their own over the others of `?tune=1` (RIGA THEME) and by `&sky=after+rain`. A theme is a sky style whose
  `look` holds a few of the sliders' values (`src/sky/themes.js`): they come in with the sky and the page's own come back with the next one, so a theme makes no program, picture or
  drawing of its own and never touches how far the haze reaches (a phone would load more). `own: 'riga'` keeps it off other cities' pills; which ones a city goes through is
  `SKY_THEMES` in its `src/cities/<city>.js`. The page opens with STAR SILK (Martin, 30 Dec 2026: "super beautiful, lets put that one as default"; AFTER RAIN before). The wet streets are the look's `rain` (`RAIN_GLSL` in `src/world/terrain.js`, in the place of the
  tracks' damp picture, so the ground's program is a picture short of the card's 16 there; `wettop.js` the stone streets, pavements and tram strips), for the eye alone:
  the grip is the dry road's. `lamps` is how strongly the street lamps shine, in every city.
  STAR SILK's own are his line of 2 Jan 2027 ("new riga defaults ( not bikernieki)"): a new line for the city goes into that style's `look`, one for the circuit into `biklook.js`.
  AFTER RAIN's own values are Martin's line of 28 Dec 2026 ("lets try new latvia defaults"): what differs from the page's own stands in that style's `look`, a phone's car mirror as it was.
  Their clouds no weather makes come as three files, each with its one piece, only to a page under a sky that has them (`dream`, `vision`, `galaxy` in a style; `src/sky/dreamclouds.js`; `tools/sky/README.md`, "The dream clouds"): a new
  formation goes into one of those, never into the live cities' great clouds. The galaxy's are lit in Blender with the sun behind them (`tools/sky/blendclouds.py`: a thin natural edge of silver, which our own light drew broad), move in
  themselves (`GALAXY_GLSL` in `greatclouds.js`), and stand round the evening's slit sun in white.
  STAR SILK's stars gather in bright clouds (the same day; he: "some brighter aroudn them when they gather more to one place", "star formations brightening and dimming"; `src/sky/starclouds.js`, `tools/sky/stars.py`, two pictures
  of Blender's, only under a galaxy sky): any style has them by `fxA`'s first figure over 2. What stands before them asks `starGlow` how much of their light comes through it. And a cloud before a dark sky gets no bright line all
  round ("rough white edges"): silver only where the sun is behind it, elsewhere its edge is frayed by torn wisps (`STARLIT` in `greatclouds.js`).
  A sky's picture is drawn out several times on a wide screen (the same day; he: "make all it (so basically hole sky) sharper, with better reso"): what is to be sharp there is worked out in the pixel (each star, `starGrid`) or
  drawn finer by the tile of threads, and only computers with a card of their own take the clouds twice as fine (`galaxy-l.bin`, `fine` in `src/sky/index.js`; `?skyfine=0`). Never a larger picture for a phone.
  And AFTER RAIN made as wet as a street is (the same evening; Martin, of a narrow street of the old town: "just a very touch darker scene ... bring out some street lights to make use of the wet look ...
  10 different ways how to make it more immersive ... Which natural elements would pop more"). Riga's page alone, each with a slider in `?tune=1`:
  - What is wet writes how much into the frame's alpha (`src/wetalpha.js`), and two things lie on it by that: the street mirrored (`src/wetmirror.js`, a computer with the effects; `?wetmirror=0`; the
    look's `wetk`), found in the frame itself by its depths, drawn out downwards as wet stone does; and under each lamp a long streak towards the eye (`src/world/wetstreaks.js`, phones too;
    `?streaks=0`; `wets`). What a dot's way meets counts only where it stands over the ground (`over`; 30 Dec, his recording: "some flickering"): seen flat, the paving itself was met now and then, and the foot of far walls blinked. Something see-through laid ON the wet ground keeps that alpha (`keepWet` in `wettop.js`). The lens blur wants the same alpha: on a wet page the mirror's last pass writes each pixel's
    distance there once the wetness is used up (27 Dec 2026; Martin: "lens blu 0.00 and 0.05 have two ttoally different tarmac mirroring colors"), so the slider no longer changes the road. Where that
    mirror is not (a phone, the lower rungs) a wet page has no lens blur at all, whatever the slider says: it would take the lamps' streaks away (`blurs` in `src/look.js`).
  - Puddles, their edges round the stones that stand out of them, and the limes' leaves (`wleaf`) are the same lines for the ground and for what lies on it (`src/world/wetground.js`): change them there alone.
  - Lamps in more rooms and shops (`litwin`, `hWindow` in `src/world/hml/houses.js`), a rainbow across from the sun (`bow`, `src/sky/rainbow.js`; `?bow=0`), beads on the whole car and a veil of water
    behind it (`rain` in `src/world/rpl/splash.js`, `RAINED` in `src/cars/carwet.js`). `node tools/look-test.mjs only=rain,rainPhone` after a change to any of it.
  - Dried round Biķernieki (27 Dec 2026; Martin, with a line drawn on the map: "have some part of riga more dried up ... bikernieki circuit would be driven as dry. it can have some damp patches on tarmac, but
    mainly dry driven ideal line, but still some mirroring on the road (except not much on ideal trajectory). grass is still wet and there is the mist and everything"): `src/world/riga/dry.js` has his line and the 850 m
    over which the wet streets dry; how damp is left is one rule, `dampAt` and `poolLess` in `wetground.js`, read by the ground, what lies on it, the ruts' water, the spray and the drops on the car. Whatever is to be
    wet there next asks it too. The driven line is the fourth channel of the circuit's floor mask: no picture more. Only a look: every wheel in Riga has the dry road's grip, on every device.
    The circuit has Rapla's kind of road since that night (he: "introduce Rapla style solution here for the dry main line, then damp patches and other mirroring stone and patches effects. Only to the racetrack"):
    `lapWet`, `lapDamp`, `lapPool` in `wetground.js` within 13 m of the driven line, read by the ground and the spray alike; Riga's streets keep their own rule. And the fallen leaves lay in rows on his phone: whatever is
    strewn by cells there takes `wetHash`, never a sine (a phone's knows few values 8 km from the map's middle), in nets turned askew to the map's axes. Where the line runs on the start straight is his, `HELD` in
    `tools/riga/bikernieki/line.py` (metres along the lap, side, metres from that edge; any made-up line takes them): a wish about a line is a figure there, then `dryline.py`.
    The low and the creeping mist lie by the same figures (2 Jan 2027, Martin: less "on the ideal line", "a touch more above the puddles"; `dried.mist` in `dry.js`; `?linemist=0`): asked on the page a spot at a time and handed over in
    an empty channel of a picture that is read already, so it costs the card nothing. Another mist there that is to keep off the line asks it too.
  - A square's stone made by hand lies ON the city's own pavement there (27 Dec 2026; Martin, driving onto Doma laukums on his phone: "In Riga city dampness layer disappears at some points"): on phones it had no wet
    surface at all, and the pavement, wet, came up through it in jagged patches, on computers too from some way off. What is laid underfoot is wet by `wetTop` on every device now (never `rainDark` alone), is drawn a little before
    the pavement (`OVER_PAVING` in `src/world/tln/bake.js`), and a phone lifts it with the coarser ground it draws (`liftLow` in `src/world/tln/remasterkit.js`). After every bake of a square there or a run of `pave.py`:
    `python3 tools/riga/overpave.py` lifts its stone over the kerbs' height. To find such a thing: hide one layer at a time and look, before thinking about it.
  - What is underfoot there AND makes walls (concrete, stone, panels, brick, boards: the National Library's chequered terrace, steps, monument bases, quay copings) is wet on what faces up alone (`wetPaving(material, true)` in `wettop.js`,
    `TOPS` in `src/world/tln/bake.js`; 29 Dec 2026, Martin: "the checkers tiles should have their own mirror? Check other places too around city"); a material laid only on the ground takes `wetPaving(material)`. So a new kind of floor goes into one of those
    two lists, or it stands pale and dry in the wet city.
  - What goes along with a car at speed over the wet road left dark bands and steps of red behind it (the same day, his picture at 130 km/h): the street air's kept picture was read as if the road under the car went with it.
    Near a car it is read by the car's own way now (`uWasCar` in `src/streetair.js`), and the wet mirror's walk goes in steps of a hand's breadth through a car's box, or its lamps lie on the road as a cut-off strip.
    And water or road that reads the picture round the car is evened by the strength that picture was made with (`reflect.strength`), not by the slider's ("i think car mirroring also changed some parts of the orad mirrors").
  And on a page without the new look, an old phone's by `src/lighter.js` (27 Dec 2026; Martin: "something can be added to the plain look there for old phones like iphone 13? rainbow for instance"): the colours, haze and light of the sky its pages
  open with (`src/sky/plainsky.js`, every city's since 30 Dec; under AFTER RAIN heaps of cloud and the rainbow too): no picture, no memory, the same frame time. What else such a page is to get costs as little, or it is what the phone died of. Its streets stay dry.
- What drifts, steams and shines there (26 Dec 2026; Martin, of twenty things "that would add ambience, richness, fullness, interest, stunningness to the city": "Do, 1 2 3 4 5 8 9 ... 17 (BIG YES, try to add ato as
  many places as possible)", and of his picture of a narrow street after rain: "some kind of a dampness, mist flowing or haning around? Think of 5 ways"). One file makes it all, asks it once a frame and
  knows its sliders by name (`src/world/riga/ambience.js`; `?ambience=0`, `?air=0` without the street's air); AFTER RAIN has all of it, the other themes less (`look` in `src/sky/styles.js`):
  - The damp air of a street (`src/streetair.js`, a computer with the effects; `creep`, `airdeep`, `airlight`, `carmist`, `roofmist`): mist along the wet stones, a street in layers, light round lamps and before
    lit shops, the car parting it, scarves over the roofs. One pass at half the frame each way, out of the frame's depths and one small 3D noise (`src/mistnoise.js`), kept over the frames, and laid on by a second pass
    that keeps the frame's alpha (the wet street's). It costs nothing where all five are 0 and nothing is floodlit.
    Where a pixel's steps begin there is four beginnings over 2 x 2 pixels, whose mean the frame reads (27 Dec 2026, Martin, at speed: "some diagonal lines in the mist in latvia"): the usual noise for it
    (`fract(52.98 * fract(...))`) has streaks up to the right, and what is kept over the frames holds them still on the road beside a driving car. A new small pass of soft, wide shapes takes the four, not that noise.
  - Steam (`src/world/steam.js`, `steamplaces.js`; `steam`) out of 180,000 covers and drains, where street photographs show them and by rule elsewhere (`tools/riga/covers.py`), chimneys, kitchen vents, the
    market's halls and stalls: 34 % at most of the nearest pool's copies for one kind, so no kind starves another. A new place adds its own with `steamAt([[x, y, z, 'stall', k]])`. The covers' irons: `irons.js`. It has Finland's three forms since
    27 Dec 2026 (`steamrise.js`; Martin: "the riga manhole cover steams do not look so nice"), stronger for its lighter streets (`STEAM` in `ambience.js`). What hangs over a wet street and hides it takes its share
    of the frame's alpha too (`onBeforeRender` in `steam.js`), or the stones' mirror is laid over it in bands.
  - Mist on the water (`src/world/hangmist.js`; `river`): a pool of banks round the camera; any city hands it a function that says where water is.
  - Landmarks lit from below (`src/floodlight.js`; `flood`): no lamp in the scene. What of the frame lies inside a landmark's own bounds is lit by what it is, in the street air's last pass; six at most, those
    greatest in the view. A phone has their glow in the air alone. A landmark is a line in `src/world/riga/floods.js`, its heights measured on its model.
  - The street lamps' light on what stands round them, through the crowns, leaf shadows with it (`src/lamplight.js`, Finland's own; the look's `leafy`): 0.55 after rain, where the wet stones mirror the lamps already, 0.35 in its
    bright evenings, where a lamp as strong as at night hid the joints between the stones and paled the walls.
  - The cars' head lamps (29 Dec 2026; Martin: "in riga lets try a new sort of front lights ... lghts that interact with the world, create mirrorings on other places"; `src/cars/worldlamps.js`; `?worldlamps=0`
    Finland's lamps there; the look's `clworld` LAMPS ON THE WORLD). The beams are `carlights.js`'s; where their light goes on to is one pass at half the frame out of its depths, before the wet street's mirror, which
    reads it: up off the wet road onto walls and crowns, back from a street's windows, two shadows a post or parked car, the lamps in dark glass, signs and reflectors that answer. Which walls, posts and signs is asked
    of the world some seven times a second (`gather`, `meet`), so a new house, lamp or sign needs nothing for it. Riga's evening is bright, so its light is 2.4 times the northern cities' (`lift`, below).
    In Helsinki, Hämeenlinna and Rapla too since 30 Dec 2026 (Martin: "they look a m a z i n g", then "add these to other ones as well with headlights. tone it a bit down perhaps for helsinki and rapla"): the same light as they
    are dark. Their frame's alpha is not wetness, so only a wet city's program reads it (`WET`).
    Rapla's head lamps are half as strong in all of it since that afternoon (`front`, below; he: "reduce the intensity of the lights anyway by 50% in rapla"); the red behind is not.
    And a pass at half the frame reads the frame's depths by whole dots (`texelFetch` at twice its own pixel), never by shares of the screen: where the frame's height is odd the middle row looked right between two rows,
    which a real card takes for one, and a bright line lay flickering across the road before the car (the same day; `spotAt` there, `spot` in `src/lamplight.js`). No picture made on the test machine shows it. Some 1 % of a frame in each on the software card, Riga the same.
    And at an edge (a leaf, a trunk or a wire before the sky) a pixel is two things, each lit by the light where it stands (30 Dec; he: "a lot of flickering in riga and finland ... when they shine on for insgtance rtrees";
    `rim` in `src/temporal.js`): lit as one, the pale sky in it was lit as strongly as the leaf, a white rim that came and went. Any light laid on out of the frame's depths wants the same, and never asks leaves which way they face
    (`rough` in `worldlamps.js`): that is another way in every frame. In a wood by Biķernieki a fifth of the pixels that jumped do now, as bright as before.
    And for whoever stands before the car they burn (30 Dec; he: "have them show that they are working when looking form the front too"; `burns` in `carlights.js`): a small white light in
    each lamp and a glow that swells as the eye comes into its beam.
    All of these lamps go by one base since 30 Dec 2026 (Martin: "lets think of abaseline value that is universal for all ... just a few parameters change here and there"): `src/cars/lampbase.js`, with `S` in `carlights.js`. A city says
    in `CAR_LAMPS` of its `src/cities/<city>.js` only how `dark` it is, how much the light is to be raised to show there (`lift`: Riga 2.4, Finland 1, Rapla 0.8, 0 lit lamps alone), how strong its head lamps are (`front`: Rapla 0.5)
    and whether it is `wet`. A wish for one city is one of those four figures; a wish for the look of the lamps is the base, and all cities get it. Never a fifth figure or an `if` on a city.
  - One wind (`src/world/wind.js`, Finland's own): the mist, the steam, and cloth in the places made in Blender (`src/world/blown.js`: a `sheet` part beside a pole is a flag, a hanging one a banner, a roof
    of cloth an awning, a small one a leaf; four bytes a corner, one program). The shops' awnings and hanging signs along all streets move by the same wind in the house parts' own program (`SWAY` in
    `src/world/partkit.js`: a line by the unit's name).
- Its trams, trains and boats move (26 Dec 2026, Martin, of twenty ideas for the city: "Do, 1 2 3 4 5 8 ..."; `src/world/lines.js`, `riga/lines.js`, `&lines=0`; `tools/riga/parts/rails.md`, "Trams,
  trains and boats that move"): 129 trams and trains on the city's own rails and 32 boats, each where the clock all players share says it is (`timetable.js`: no message, no list of
  them anywhere), so what changes a way, a speed or a stop goes into the tools and `node tools/riga/lines-test.mjs` holds that no two ever meet. They stop for nothing: a car in
  the way is shoved off the rails and drives on (`tick`, each page for its own car). A sound, a bell or a person is not theirs (he did not pick the sounds; no people in Riga). Whatever wants to know
  where one is near the camera reads `railLines.close`. Something new that moves by the clock is a `Line` in a JSON file and a unit beside theirs: one material, one program for all of it.
  On a phone none of it is fetched while the car is by Biķernieki's three tracks, out of sight of any rail (`tramsNear` in `src/world/riga/lines.js`; 30 Dec 2026): 1.7 MB of files, 6 of such a page's start. The rails, wires and
  standing trolleybuses are there as ever.
  And its trams made anew in Blender the same day (Martin: "trams could use perhaps some more detail and blendered look? with shades etc"; `tools/riga/blender/trams.py`, `trampaint.py`): one picture for
  both kinds with the shade, joints and dirt baked in (`public/data/riga/bake/trams.webp`), three forms by distance, the parked ones too; a wrong colour is mended in the paint, never in the game. Its two
  trains the same way since (`trains.py`, `trainpaint.py`, `trains.webp`; the kit is Helsinki's, `tools/hel/blender/carkit.py`), those that stand at the platforms with them.
- Its pigeons, crows and gulls (the same day, his fourth pick: "Gulls and pigeons that lift off the squares"; `src/world/riga/birds.js`, `&birds=0`): every city's birds (`src/world/birds.js`)
  at Riga's own places, a line each: the squares, the market, the park lawns, the quay's granite posts, rounds over the river; elsewhere the map's rule of Finland's (`flocks.js`). A car or a tram puts
  them up (`scare`: `railLines.passing`). A new place is a circle all paving or lawn, with no roof over it and no driven rail in it. No cries (he did not pick the sounds).
- The Old Town dressed (26 Dec 2026, Martin, of twenty ideas for the city's ambience: "Do, 1 2 3 4 5 8 9 10 11 12 ..."; `tools/riga/parts/oldtown.md`; `&oldtown=0`): the Cat House, the Three Brothers and the
  Swedish Gate (a car drives through its arch) are recipes; iron signs, neon, lines of lights, window boxes, ivy and gateways hang where a rule puts them (`tools/riga/oldtown.py`, 3 s, from the map's cafés
  and the recipe houses' own walls), so a wrong one is mended in the rule, never in its JSON, and it runs again after `houses.py` for an Old Town square. A gateway is a flat arch whose program looks
  into a lit courtyard made of nine Blender pictures (`lookIn` in `src/world/riga/oldtown.js`): one drawing for all of them, no room behind it. Nothing of it is solid or on a carriageway.
- Its wooden houses, its flower market and what blooms (26 Dec 2026, Martin, of the same twenty ideas: "Do, 1 2 3 4 5 8 ... 13 14 15 16 17"; `tools/riga/parts/flowers.md`): the carving of the 4,000 timber
  houses is units laid by rule over the recipe houses' own windows and gables (`src/world/riga/timber.js`), never a mesh a house; the flower market on Tērbatas and the Kalnciema quarter are recipes
  (`ziedi.py`, `kalnciema.py`). Horse chestnuts and lilacs in flower are tree kinds 20 and 21 (`src/trees/kinds.js`, on Riga's pages alone), put into the squares by `tools/riga/bloom.py`, which runs
  again after a new bake of them. Their petals (`src/world/riga/petals.js`; `?petals=0`) are worked out near the car from where those trees stand, go with the page's one wind and
  need no list. A petal in the air is drawn larger than life, or the picture built up over several frames takes it away. For the eye alone: no grip knows of them.
- The kit "Basis Universal" was allowed by Martin for Riga's ground photos alone (`public/data/riga/ortho`), not for other pictures or cities.
- Its bridges (Martin, the same day: "Do in the new cities the usual underpass and overpass audit", "also roads going smoothly onto bridge and back"): every street is laid over and under
  each of them by `lower.py`, `ends.py` (with `spans`, `through`, `joints`, `feet`) and `clear.py`, the photo and what stands below by `underdecks.py`, whose `roads` ALWAYS runs last after anything
  that writes `vectors.json` (`tools/riga/parts/rails.md`). A lip, a hump or a wall at a bridge is mended there. `node tools/overpass-test.mjs city=riga --drive` and `--onoff [x z radius]` (no
  browser; any city) say what is left; then the river's bridges and `bastejkalns` are baked again.
- No pits in its paving (29 Dec 2026, Martin: "some flickering in riga"): the height scan looks down the stairs of underpasses, and the paving sank into them by up to 3 m, dark patches that came and went before a car.
  After a new bake of its squares or `pave.py`: `python3 tools/riga/pits.py` (a minute), then `street_bumps.py city=riga`.
- Where car people meet (he: "Oh and car underground culture hotspots too"): ten places, recipes `tools/riga/blender/cars_*.py` over `meetkit.py` and `carkit.py`, and four cars of Riga's own past
  (`raf977`, `raf2203`, `raf2203a`, `volga`), parked only. Real places and invented words: no club's name, no person, no maker's badge.
- Driven through for bumps, walls and holes on 27 Dec 2026 (Martin: "do extensive testing on all latvia"): `node tools/street-drive-test.mjs city=<folder>` (any city, no page, minutes) takes the 190E along every street both ways
  and tells where it is stopped, thrown up or jolted; `node --import ./tools/draw-nothing.mjs tools/riga-city-test.mjs` (after `npm run build`; `only=city|race`) the key, the room, the trips between cities, two players' laps and race.
  A bank that reaches into a lane is a line in `tools/bake/lane_banks.py`. Riga's room holds laps to the seen line as Finland's do.
- Eight of its landmarks are open to a car (27 Dec 2026; Martin: "find 5-10 places ... in every city ... and make them possible to drive into"): the cathedral, St Peter's, the Blackheads, the Opera, the market's five
  halls, the Nativity Cathedral, the library and the station, on Tartu's halls kit (`tools/riga/README.md`, "Landmarks one drives into", says of each what is known and what guessed). A wrong wall, door or floor is mended in
  its recipe, `tools/riga/blender/<name>in.py`, never in the game; then `node tools/tartu/malls-test.mjs city=riga <name>`. The map's ground is lowered under every hall there, or it stands up through the floor.
  Their insides go by photographs and plans since that evening (his "realism update to all the insides"), the light by Blender's renderer as every hall's. Icons, ornament, goods and signs are cells of two
  painted pictures all eight share (`art.py`): a cell added or moved wants EVERY recipe baked again.
- Checks of a change: `freeze-profile route=rigacentre`, `rigatown` and `rigacars` (and `touch`), `drawn-lap` (0 programs, 0 pictures inside a drawing), `prn-phone-memory.cjs city=riga`,
  all with `q=city=riga&riga=1`; `look-test.mjs only=riga,rigaPhone` counts the ground program's pictures: 16, all a card takes, so none may be added.

## Biķernieki, the circuit in Riga's forest, behind `?riga=1` (24 Dec 2026)
Martin: "also create the bikernieki racing track. attaching two inboard videos, go frame by frame to add all the details in blender, as much as you can see,
implement everything without asking". `?riga=1&city=riga`, the BIKERNIEKI button, the lap `toome` of Riga's room; `tools/riga/bikernieki/README.md` has the frame,
the sources, the tools in order and the checks.
- The High Speed Ring, 3,654 m, clockwise, as both recordings drive it; its edges, heights and tilts are the laser flight's (6.5 % in the long rights by the forest).
  They lie in map squares 12_-3, 12_-2, 13_-3, 13_-2, 13_-1: a new bake of those runs `ground.py`, `track-woods.py bikernieki` and `paint.py` again.
- Ground beside the lap that costs nothing, mostly out to behind the fences (30 Dec 2026, Martin's yellow lines on a picture from above): `src/race/bikrelax.js`, read by the page, the races, the server and the hidden gates as Ahvenisto's
  `ahvrelax.js`. All four wheels 0.3 m past it cost there, on the rallycross two are enough (his word, the same day; `two` in `bikrxrules.js`).
  A line is changed there alone, then `node tools/bikernieki-limits-test.mjs` (`page` for the page's lap timer) and `node tools/race/pace-geometric.mjs bikernieki`.
  Where he drew none, running up to 8 m past the limit inside a bend costs the seconds and not the lap, at Ahvenisto's circuit too (1 Jan 2027; "5s already is quite a hefty fine"; `WIDE_IN` in `src/race/lapgates.js`), and a real short cut is told where it is made (`leftOut` there).
- What stands beside it is the survey (`survey/sec*.json`, by metres along the lap and metres off its middle) and a unit of `blender/*.py`; `plan.py` makes the game's
  list and a car's boxes of them. A wrong wall, thing or kerb is mended there, never in `src/world/riga/`. Bushes are lines in `plants.json`.
- What stands beside both tracks is worn and painted by one picture made in Blender (30 Dec 2026; Martin: "aim for the same realism as was with th erx inner corner tires and grass"; `blender/gear.py`, laid on
  by `dress.py`): a new thing takes the usual paints and has it by itself, no picture of its own. And it falls by its weight in `src/world/riga/bikloose.js`; one with boxes in the plan names them in `FEET` there.
- The forest is the laser's trees one by one. Something that stands up by itself (a mast, a stand) reads as a tree there: `plan.py` says where none may stand.
- The houses, containers and yards on the left after the spawn are one recipe, `tools/riga/blender/bikyard.py` (2 Jan 2027, Martin; its README, "The houses on the left after the spawn"); what the laser took for trees on their roofs is left out there (`fell`, and `BARE` in `tools/race/track-woods.py`).
- The recordings and street photographs are for looking at only; no people, no real firm's name, the graffiti all invented.
- Its beds of loose sand and pebbles hold a car back and lie in soft waves it nods and leans over (30 Dec 2026, Martin; `src/world/riga/biksand.js`; `?biksand=0`), since 31 Dec so hard that no car gathers speed there (the drag grows with speed): by each wheel's own place (`world.verge`), on every device alike, and the ground's
  program lights the same waves, so a figure is changed there alone. A new bed is a `gravel` or `sand` area of the plan. Not the rallycross's fields nor the speedway. `node tools/bik-sand-test.mjs` (no page, seconds).
- All of Riga steers as Rapla does, lock and quickness against a wide slide (`raplas` in `src/main.js`; Martin, 29 Dec 2026, his pick after simulated laps on both tracks). But from 20 m past the gate with the portals to the start
  line the wheels are as quick as in Ahvenisto's stadium area, on timed laps too (2 Jan 2027, he; `src/race/bikdriftsteer.js`): by the way the car came, never a mode; off over any of the three tracks' lines and after any jump. `node tools/bik-drift-steer-test.mjs`.
- Its start is 702 m before the line, before a gate of light whose sides lead to the speedway and the rallycross with the speed the car has, and a portal beside it to the Old Town (2 Jan 2027, Martin; `src/world/riga/bikgate.js`;
  `?bikgate=0`). Another portal that keeps the speed goes through `gateGo` in `src/main.js`. `node --import ./tools/draw-nothing.mjs tools/bik-gate-test.mjs`.
- `node tools/bikernieki-test.mjs` (dev server; `only=road|walls|laps`) and `node tools/bikernieki-limits-test.mjs` (no page) after any change to the course, the walls
  or the kerbs; `node tools/bikernieki-shots.mjs <dir>` takes the views.
- Its free stacks of tyres, 401 of them, are heavy bodies that hop, rock and come apart (27 Dec 2026; Martin: "make tyre stacks bounce around, but make them fairly heavy"; `src/world/riga/biktyres.js`): `free` of
  `addTyreWall`, for any wall that asks; how heavy and how lively is `bikstack.js` beside it. `plan.py` gives them no boxes; the rows under a belt stand firm. `node tools/bik-tyres-test.mjs` (no page, a second).
- Its three tracks' glowing edges are SUPERMOTO's thin ones (30 Dec 2026, Martin; `THIN` in `src/race/race.js`, `SMALL` in `src/cities/riga.js`; `?smallhalo=0`): 0.45 m wide just inside the white line, 3 cm over the ground.
  After a change to a border or the ground there: `node --import ./tools/draw-nothing.mjs tools/bik-halo-test.mjs` (dev server, two minutes) says how far over the drawn ground they lie. `createRxHalo` builds nothing until its `update` is called.
- It has a look of its own inside Riga's (29 Dec 2026; Martin, with a line of sliders: "new defaults to bikernieki race track and a few hundred meters to each side of it ... leav rest of riga as is"): his line stands in
  `src/world/riga/biklook.js`, whole on all three tracks and 300 m round them, gone by 600 (`FULL`, `NONE`), under STAR SILK, and under AFTER RAIN but for what is that sky's own (`RAIN_KEEPS`;
  `src/placelook.js`; `?placelook=0`). A new line from him goes there, never into the theme. A
  value is put only where it differs from the city's, by the place of the view, so another place's own look is a file like it; nothing that makes a program may be in one. `node tools/bik-look-test.mjs`.

## Biķernieki's rallycross track, behind `?riga=1`, and Riga's races on it (27 Dec 2026)
Martin: "build also the bikernieki rx track. joker not needed. go frame by frame in the videos and build everythign with high detail in blender. also shift the race part of bikernieki to this smaller track", and of its
pale part: "still some kind of gravel. something very flat and firm it seems". 1,313 m inside the circuit, track `rx` of Riga's room; `tools/riga/bikernieki/README.md`, "The rallycross track".
- A timed lap of the circuit starts on a clean road (29 Dec 2026, Martin; Audru too): `sweepTyres` in `src/cars/tyrewall.js` takes loose tyres and shoved stacks off it as the clock starts. Another circuit that shares
  its road with a rallycross says so where main.js calls it.
- What stands beside it is `rx/survey.py`, its course `rx/course.py` (both in `tools/riga/bikernieki/`), its shapes `blender/rx*.py`: a wrong thing is mended there and `rx/plan.py` run, never in `src/world/riga/`.
- Its limit runs behind the barriers all the way round, with his run-off areas (30 Dec 2026, Martin: "move the line behind the fence/barrier everywhere"): `src/race/bikrxrelax.js`. With a barrier moved its line moves too; then
  `node tools/tapa-cuts-test.mjs track=bikrx part=1/4` to `4/4` side by side (a minute): no short cut over it pays.
- It crosses the circuit's start line the other way, so nothing asks which track is meant: the way the car looks says it (`bikRxWay` in `src/race/bikrxrules.js`). Nothing solid of it may stand on the circuit's road.
- Online races in Riga are one lap of it (30 Dec 2026, Martin) (`src/race/bikrxrace.js`, read by page and server alike); the circuit has timed laps alone.
- Its tyre banks and the tyre walls outside its bends give under a car (29 Dec 2026; Martin: "soft so they compress a little", "a bit like the ahvenisto soft walls but perhaps not that
  much"; `src/world/riga/bikbays.js`, drawn by `bikgive.js`): how far is said there and in `rx/plan.py` alike, then `node tools/bik-gives-test.mjs` (seconds): leaning on one is no quicker than the road.
  They let a car go again since 30 Dec 2026 (he: "some very sticky prts"): a black rubber post in the middle of a bay takes the speed of whoever rides them and bends (`run.poles`, `sway` in `bikgive.js`; `take`, `spin` of `addSnags`), never at a joint, where a car jammed.
  How they hold a car is `RUB` in `bikbays.js`, a third of what it was ("bring back a third of the friction"): from about 1.3 on a car stands still on them again.
- Its pale bed is gravel by `world.gravelAt` with a share (0.6), not a surface of its own, its grip apart from that (0.88 of tarmac's; Martin, 29 Dec 2026; `GRIP` in `src/race/bikrxgrip.js`); a place whose cars are to draw a cloud of dust gives `world.dustAt` (`src/smoke.js`).
- Tyres rub off on that bed, they do not dig (29 Dec 2026; Martin: "fain black rubber tire marks + then some tracks ... the landing of the jump"): what is worn in is `rx/marks.py`, a car's own marks `LOOK.FIRM`
  (`src/skidmarks.js`) where a world says `firmBed`. Another firm bed says the same and brings the picture (`bikrxmarks.js`).
  A car's own marks go from the bed's dust brown to black with how hard the tyre slides and how much rubber is worn in there (the same evening; `firmOf`, by `world.rubberAt`).

## Biķernieki's drift course, behind `?riga=1` (1 Jan 2027)
Martin: "review the dirft masters 2026 layout and check would it be possible to add also drift track here ... the drift track shoudl be open by defaul ... creativity needed on how to and when change the track
frunitture to be event specific". The Riga round's course of July 2026, 476 m, six zones, a run board of Riga's room's own; `tools/riga/bikernieki/README.md`, "The drift course", has the tools in order.
- The corner by the loop is one place for circuit, rallycross and drift (2 Jan 2027; Martin: "Do a whole full detailed audit ... Make sure there is a logical possibility to do both the Rx and the drift"): where a kerb, wall or line
  there really is stands in `tools/riga/bikernieki/corner.py` alone, which all three tracks' tools read; its README, "The shared corner", says which of them run after a change, and what stands for whom.
- Walls that belong to one of its tracks come up or go down by the way one drives (`src/world/riga/bikswitch.js`), never by a mode: a run of bays with a `set` in `bikplan.js`. Nothing solid of it may stand on another track's road.
  Whoever is put on the rallycross with the nose its way (its spawn, the portal, a grid) is on it in that very frame, and the drift's outlines and black are gone there (2 Jan 2027, Martin: "when I am on RX spawn and lap"; `faces` in `bikrxrise.js`).
  What stands for everybody but the rallycross is the set `norx` (the same day; he, with three more recordings of its first bend: "review and chekc if it looks right now"): the west side there is lawn in a rallycross, its printed wall goes
  on over it. What of a set falls when hit (`bikloose.js`) is a `world.giveWay` list whose `off` says it is away.
  A wall that comes and goes has a `low` side in its boxes (the switch gives it) or says `removable`: without either `addSolids` writes it into the map's field of distances for good, and an unseen wall stays on the road once it is
  down (the same day; he, stopped on the start straight on a hot lap: "invisibel barrier here"). And a set on its way up that finds a car beside it goes down again, it never waits half way.
  Its edge lights are on all round from its spawn, the circuit's off then, and twice as wide where the road turns into the loop (`inBend` in `src/cities/riga.js`; the same day, he: "implement 3 too").
- Every wall of strapped tyres there, its white blocks and the three belted rows by the circuit's last corner give from all sides and spring back but for some two fifths of the dent, until the garage (2 Jan 2027, Martin: "bie drift. soften the
  tire stacks"; `src/world/riga/bikpacks.js`, a survey's row by `"soft":1`): the plan hands over no boxes for such a wall but a firm core (`SOFT` in `drift/plan.py`, the same figures). After a change `node tools/bik-gives-test.mjs` (no page, seconds).
- The loop's long concrete wall (2 Jan 2027, Martin, with five stills: "there is no fence inside the concrete barrier long clip zone. however on top of the concrete barrier there is a fence", "quite a bit of tire marks and
  rubber laying inthe corner"): which block is how black, where the fence stands on it, where rubber is heaped and where the clipping zone's sprayed line runs are metres along `LOOP` (`corner.py`, `drift/plan.py`), what each looks like is
  Blender's (`blender/loop.py`, `loopmarks.py`): a wish is a figure or a row there. For the rallycross all of it but the bare blocks goes, the sprayed line too. And a glowing edge of a course that is no lap says `open`
  (`createRxHalo`) and ends where it joins a road ("drift track halos extend to the main track and go over it to the grass"): `node --import ./tools/draw-nothing.mjs tools/bik-halo-test.mjs`.
- A drift course is figures over one judge, one box and one set of lights, every city's (`src/race/driftrun.js`, `driftlap.js`, `driftzonelights.js`; its worn lines `src/world/driftrubber.js`): Ahvenisto's rules live there too
  and real records stand on them, so a wish for one course is a figure it hands over, never a change in those files. After any change there `tools/ahvenisto-run-test.mjs` and `tools/bikernieki-drift-test.mjs`.
  A tail that brushes a wall in the slide costs no points on either (2 Jan 2027, Martin: "not to delete the points if you brush the wall a bit"; `BRUSH` there), and Ahvenisto's long right barrier on the drift course has no bumps and lets a
  sliding tail along it freely (`TAIL_SOFT` in `src/world/hml/seen.js`, `tailSlides` in `src/cars/softwall.js`): a nose into it is held as by any wall.
  Here a run, its box and its outlines end where the grass between loop and circuit begins, for whoever has not turned in (`goneOn` in `src/race/bikdriftlap.js`, handed over as `past`; the same day, he: "perhaps cancel drift earlier, as
  soon as i have not turned to the dirft bend"), and on a run the rallycross's panel keeps quiet, as the loop is driven against that track's way (`hidden` and `onrx` in `src/main.js`): `bikernieki-drift-test.mjs only=ways`.
  H after a drift goes to the drift's start whatever way the car looks by then (`lastDrift` in `src/main.js`; the same day, he: "if i finish a drift and click H then it puts me on rallycross"), until the car is 45 m from the
  course, on a rallycross lap or put elsewhere. And a zone along a border is one even strip (`even_strip` in `drift/course.py`), its corners softened by `round` in the rules: never each edge drawn by itself.
  The gold edge beside that strip lies on the strip's own outer side (the same day, he: "align the right yellow line also w the blue edge"; `driftEdges` in `src/world/riga/bikdrifthalo.js`). And where the scoring begins and ends a plain bar of light lies
  across the road ("show drift finish line aswell"; `lines` of the rules, read by `driftzonelights.js`): a course that hands over none, as Ahvenisto, draws what it drew.

## The Biķernieki speedway, behind `?riga=1` (27 Dec 2026)
Martin, with two recordings: "build also the speedway track. go frame by frame and all in blender". The shale oval beside the circuit's start straight, 383 m, track `speed` of Riga's room: laps and
a board of its own, no races. `tools/riga/speedway/README.md` has the sources, the tools in order and the checks.
- A track of the rallycross's kind on a name of its own: what `main.js` does for it is gathered in `src/race/speedlap.js`, what the server does goes by `isCourse(track)` (`worker/index.js`). Another small track in a
  city that has `rx` already takes the same way.
- Its two map squares and two photo tiles are shared with the circuit: after a new bake or the circuit's `again.sh` run `ground.py` and `paint.py` there, then `tools/riga/between`'s. Nothing of the circuit's lap changes.
- Banking is the rebuilt track's (3 and 7 %, off the organisers' picture he sent), not the older laser flight's.
- Its worn line, tyre tracks and loose shale (29 Dec 2026; Martin: "add speedway worn ideal line and gravel and sand thron out of the csar tracks"; `&swworn=0`): one field of heights by
  `blender/worn.py`, lit whole in Blender and read by the shale's own mesh (`wornShale` in `src/world/riga/speedway.js`), so no picture goes into the ground's program there. Its loose stones lie where that same
  field has its ridges (`speedloose.js`, over `src/race/litter.js`). A line or a ridge that is wrong is mended in the tool, which then runs twice (`worn.py`, `worn.py fine`):
  computers get the same tracks four times as fine across, once all else stands (`sharpen`). Its ruts are felt
  too, some 5 cm in all and soft (the same night; `src/world/riga/speedruts.js`, `&swruts=0`): heights and a gentle push down their sides, on every device alike, never a grip.
- Its white line is in the shale's own program and the shale runs on inside it as a rim (30 Dec 2026), never a strip laid on top; the long flag over two stands is cloth that Blender let fall on their seats
  (`blender/flag.py`): with a stand changed or moved it runs again.
- What a car leaves there looks like those worn tracks (the same night; `LOOK.SHALE` in `src/skidmarks.js`, where a world says `shaleAt`), for the eye alone: laps stay alike. The two share their
  colours and light, so one is not changed without the other.
- Its two ambulances are `blender/ambulance.py` (1 Jan 2027): what is painted on such a body is cut into its skin, never laid over it. Another van starts there.
- `node --import ./tools/draw-nothing.mjs tools/speedway-test.mjs` after any change to the ground, the fence or the lap.
- Between it and the circuit (1 Jan 2027; Martin: "open up the barriers so you can drive between the events more freely"; `src/world/riga/between.js`, `tools/riga/between/README.md`): an apron of old slabs, fence, hut and yard, the riders' gate and the
  service road's mouth open. `tools/riga/between/ground.py` and `paint.py` write the two shared squares and tiles LAST of all tools there, after the rallycross's; what stands there is a line in its `plan.py`, nothing in either opening. Then
  `node --import ./tools/draw-nothing.mjs tools/between-test.mjs`.

## Ideas from Strada Passo Sera, live with each city's new look (22 Dec 2026)
Martin, of the review of that game: "Do 1 2 5 6 7 8 ... under fin=1 so we could skip all these new updates to all cities plus the
new all together once we feel it is ripe enough". They go with `NEW_LOOK` (`src/city.js`): Pärnu and Rapla since 23 Dec 2026, Tartu and Tallinn since 24 Dec, Finland since 26 Dec. Each has a
switch of its own beside it, and a page without `NEW_LOOK` draws as it did.
- The picture built up over several frames (`src/temporal.js`, `BUILT_UP` in `src/city.js`; `&taa=0`): each frame is drawn a
  fraction of a pixel to the side and laid into a picture kept from the frames before, moved to where each point stands now by the
  frame's own depths. Edges, leaves, wires and thin lines are smooth and stand still, and a phone's canvas is half as sharp again
  as what it draws (at most 1.2 megapixels, an older iPhone's 0.8). Four samples of edge smoothing and the finish's FXAA go for it.
  What it asks of new things: a see-through thing up in the air with sharp marks on it (a sign, a pill of text) writes its depth
  (`depthWrite`, and `signOver` in `src/world/neonpill.js` where it is to lie over what stands before it), or it is moved with
  what is behind it and its letters smear; a thing that moves by itself and is looked at closely gets a box in `moversPut`
  (`src/main.js`, four at most; it takes every other car from `mp.bodies()`, a replay's too, whose paint came out in blotches while it was
  left out: Martin, 25 Dec 2026, "rapla focus replay looking like this"; `node tools/replay-mover-test.mjs`). Never a second camera's drawing between `begin` and `end`. A pass that works something out of a frame's depths (the corner shade, the rays' light) keeps its
  result over the frames as the picture is kept (`RAYS_KEPT` in `src/rays/light.js`): what one frame's depths say at a leaf's edge is gone in the next, and it blinks (24 Dec 2026, Martin: "perhaps a touch flickery"). `__game.look.taa = false` compares in place.
  And what is kept evens out only what differs from frame to frame: a pass that goes along a way in steps begins them at another spot in each (`uRayStart` there), or a narrow ray far off, met by one pixel and stepped over by the
  next, stands as small squares of light for good (25 Dec 2026).
  Pictures on things are read half a step sharper there (`sharperPictures`, `&sharper=0`).
  And what corrects the kept picture by its own mean takes that mean over half a pixel of it, never wider (27 Dec 2026, Martin, of an Ahvenisto replay: "just a touch of
  flcikering on some elements. for instance some plants"): a wider one sharpens the finest stripes anew each frame, and the road round a driving car was a weave (`by` in `src/temporal.js`).
  What a noisy pass knows of a place that has just come into view is one frame's guess: the corner shade begins at none there, or black specks blink round every leaf and post.
  And light that is laid on out of the frame's depths (the street lamps') goes on the frame's own part and widens what bounds the kept part, as the cars' lamps do, never on
  the whole at the end: there the one point a frame looks at says how bright the pixel is, and a fallen leaf or a kerb's edge blinks between two lights (the same day, "mainly leaves but for instance the kerb").
  And where the view stands still, a bit smaller than a pixel (a blade, loose rubber) stays in the kept picture though a frame missed it (`CALM` in `src/temporal.js`; `&calmstill=0`; 2 Jan 2027, Martin, standing at Biķernieki: "a bit of
  desktop flickering too. greass, marbles mainly"): told by the kept picture's mean there being the frame's. A wider bound for what is kept without asking that leaves a trail behind whatever goes by.
  And whatever corrects what is kept (`by`: a car's shade, its mirror in a wet street) believes a difference only where the kept mean over the frame's own pixels has it too (`byW`; the same day, Martin:
  "flickering in riga"): without that a tram's rails and wet stones in its mirror were a weave of dots. To see it follow a driving tram (`railLines().at` is its clock).
  And where two surfaces meet without a step in depth (a wall and the pavement, a kerb, a sill) each is lit by itself (`meets` in `src/temporal.js`, `beamsApart`; the same day, Martin: "just a otuch remaining on the transomation form wall
  to pavement"): told by the plane the point lies on, never by how far off it is. A way of facing worked out of a frame's depths goes to the side that runs on straight over two dots, or the last row of a pavement faces as its wall does.
- Corner shade and the light between trees (`src/corner.js`; `&corner=0`; the look's `corner` CORNER SHADE and `airsun` LIGHT
  BETWEEN TREES): one pass at half the frame each way, out of the depths the frame leaves and the sun's shadow picture, a few
  reads a frame laid into a picture kept over the frames. On the rungs with the effects; the light on a computer with the sun's
  shadow alone. A car that drives shades only itself in it (`goes` in `moversPut`, `src/main.js`; Martin, 23 Dec 2026, with a picture at
  153 km/h: "car shadows look a touch odd"): what is kept lies on the road, and the car's shade went on behind it as a trail of dots. Its box
  there holds the whole model (`BOX_L`, `BOX_W`): a new car whose bumper reaches over 0.4 m past its `halfLen` wants more. Something else
  big that moves by itself close to the ground leaves the same trail, and goes in there too. What is kept says in its last bit whether a
  driving car stood there (`carGet`), and the road takes nothing from such a pixel, in this pass or the picture's own (`carThere`; he, the same
  evening, at Ahvenisto: "they trail behind the car in a patchy way"): a tyre's foot is as far off as the road that comes out from behind it, so
  no rule of distances told them apart, and its shade stayed behind as pairs of dark squares, the car's outline faint round them.
  A standing car shows none of this: look at it with the car's speed set and the frame stepped by a clock of the test's own.
  So that pass runs wherever a car drives, also on the levels that draw no corner shade (`uMark` in `src/corner.js`: the cars' places alone, no points looked at), and a step of the sharpness reads the frame before's as it stands
  (31 Dec 2026; Martin, in Helsinki: "a bit of a halo or "ghost car" appearing"): without it the car's outline stayed on the road as thin lines beside its tyres. To see it: `&set=corner:0` on a page of 1280 x 720.
  On stairs the steps beside a car stand out of the road's plane under it and passed for the car's own, without shade, a pale frame round it (30 Dec 2026, Martin, Helsinki's cathedral steps). Where the
  ground under it is steeper than any street (`STAIRS` in `src/main.js`, 17 %) what is low and outside body and tyres is the ground's (`besideCar` in `src/temporal.js`); elsewhere nothing of that runs.
  And what lies on the road is the road's however a car leans (24 Dec 2026; he, of a Murciélago at 83 km/h in a Toomemägi bend: "Stepped shadows on
  higher speeds"): a car's box leans with it and held a strip of the road, which was moved along with the car and stayed behind as darker patches
  with straight edges, one a frame's way long. The road under each car is a plane of its own now (`roadUnder` in `src/main.js`, `uCarRoad`). And
  the car's soft shade stayed on tarmac for some frames, a step for each, because its stones differ as much as a soft shade does and what bounds the
  kept picture let it through: round a car that drives the kept picture is brought to the mean it has now first (`shadeBy` in `src/temporal.js`). So a new
  light or shade that goes along with something over the ground wants its place in `shadeBy`. To judge such a thing: the drive's last frame
  beside the same moment held still for some 14 frames, both blurred a little and their contrast drawn out.
  What counts as a shade there goes by how gritty the road looks just there, not by one fixed bound (29 Dec 2026; Martin, at 200 km/h on Malmi: "a bit blocky and not smooth", "a touch
  of diagonals": under the moon a car's whole shadow is a smaller step than the stones by day). So whatever is judged by how much it differs is looked at in Finland's light too.
- Soft shade on the road under every car (`src/cars/carshade.js`, `CAR_SHADE`; `&undercar=0`; the look's `cshadow` SHADE UNDER
  CARS): one piece of quads for all cars, worked out in the pixel from each car's box and its height over the ground. No picture.
  Each tyre has a dark foot of its own in it (Martin, 23 Dec 2026, of the M3 at Ahvenisto: "the tire looks as if it is somewhat in the
  air?"; it stood on the road to within 6 mm, but nothing dark lay where the two meet, and wide rear tyres reach out past the
  box): from the wheels as they are drawn and `spec.tyreWidth`, turned with the steering, gone as the car leaves the ground, so a new car
  needs nothing. The quad lies a hand's breadth nearer than the road, so where the camera sees a rim there it draws nothing (`behind`),
  and it is brought nearer by one share for all its corners: a share each laid the shade beside the wheels on a slope.
- Where things meet the ground (`src/world/feet.js`, `GROUND_FEET`; `&feet=0`; the look's `feet` SHADE AT THINGS' FEET): how far the
  nearest stem, hedge, fence, lamp or sign stands is in the ground mask's fourth channel (nothing used it), as the walls' distance is
  in its second, and the ground's program lays shade, old leaves and grass no mower reaches there, and dirt along a wall on paving.
  No picture, sampler, program or drawing more. A list of things that comes by a file of its own says where they stand with
  `feetBy((sector, line) => ...)`, and `feetCame` with the same function when the file is in; the car meets nothing of it. A wood's own floor keeps its litter (`gLitter`).
- The sun's kept shadow (`src/shadowcache.js`, `CALM_SHADOW`; `&calmshadow=0`) drawn a share a frame: when its box moves, a second
  kept buffer takes the still casters in three frames (`&shadowparts=`; an older iPhone one) while the old one stays on
  the screen, then the two change places; every two seconds, not twice a second, while nothing is built or moves. Phones keep theirs
  too. By Tartu's concert house: 377 thousand triangles in the frame that drew it whole, 191 at most now (20 on the frames
  between, as before), the same picture. Shares are told apart by layers 28 to 30 on the sun's shadow camera: nothing else may use those.
- A map square's roads and ground mask are painted by a worker while somebody drives (`src/world/groundfar.js`, `groundworker.js`,
  `SQUARE_WORKER`; `&bgsquares=0`): roadtex.js runs as it did, on a list that notes its strokes (`strokes.js`) where a canvas was, and
  the worker paints that list and does the mask's passes (`groundmask.js`, plain functions both use). So a new thing painted in roadtex.js
  uses only the canvas calls `Strokes` knows (it throws at another), and a new pass of the mask goes into `groundmask.js` and into
  both `maskSteps` and `wholeMask`. Behind a loading bar, and in a browser whose workers cannot paint, the page does it itself.
  `node tools/ground-worker-test.mjs` (dev server, a minute a city) holds that both ways paint the same pictures.
- `node tools/look-test.mjs only=builtUp,builtUpPhone` draws both ways after a change to the finish.

## Rapla's two laps: KART and SUPERMOTO (14 Dec 2026)
Martin: "lets kall the mnain circuit just KART and the graverl one SUPERMOTO ... please create a bridge - the part in pink -
to make it as a logical lap. the surface of the bridge is then gravel. the bridge should just about clear the bus on the
ideal line". The kart track is KART to the players (its id stays `toome`), and the supermoto gravel loop west of it is a
second timed lap, SUPERMOTO: Rapla's room's track `rx`, as the rallycross is Pärnu's, with the rallycross's lap and rules
given another course (`rxRules(course, options)` in `src/race/rxrules.js`; Rapla's are `src/race/smrules.js`, the lap
`createRxLap({ rules, names, key, own })`, the server's check `rxChecker(rules)` in `worker/rxcheck.js`).
- The course is `src/race/raplasm.json`, written by `python3 tools/race/rapla-supermoto.py` (the loop's middle line read
  off the lidar's relief and the air photo, the bridge's line and heights over the map's ground: run it again after a new
  bake of square 1_1 or `tools/race/rapla-ground.py`). A bridge wants its ground looked at first: the loop's last tabletop
  stands 3 m over the paddock, so the bridge starts from its brow and climbs under a metre.
- The bridge (`src/world/rpl/supermoto.js`) is a deck the place adds and draws itself (`world.decks`, `own`), with its
  railings in the deck's `rail`, ledges along its closed low ends (a car on the ground within 1.1 m under a deck's top is
  lifted onto it otherwise), trestles through `world.addPiers`, and gravel under the wheels by a wrap of
  `world.surfaceAt` (a deck is tarmac to the map). Its underside is 3.4 m or more over the track's
  right-hand half (a bus is 3.3 m) and comes down from the track's middle on. Nothing of it stands on the tarmac: one span
  over the pit lane, the grid's strip and the track.
- Where two laps share ground, each lap's panel and H go by whose own ground the car is on (`smOwn`: the gravel from 3 m
  past the kart track's edge, or up on the deck by the car's height), and the gravel's paint and feel stop at the kart
  track's own edge (only the map's grass turns to gravel; the kart tarmac is painted again over the gravel's shape).
- The gravel's ground is the lidar's (Martin, the same day: "review the lidar data to get the actual angles of the grvael
  track etc ... there is quite a heavy banking in the first transtiiotn"). The loop is no road to the map, so nothing
  levelled it, but the 1 m terrain model read at the map's 2 m nodes had lost its shapes: 14 cm off the lidar's ground
  points across the gravel, 95 cm at the sharpest hump, the banked bends nearly flat. `python3
  tools/race/rapla-sm-ground.py` fits the 2 m nodes within 11 m of the gravel to the lidar's points (5 cm after; the
  first bend off the tarmac banked 4 % on average and 11 % at most, the right hander in the wood 4.5 and 8.5 %, six jumps
  of 0.4 to 1.6 m) and prints each bend and jump before and after. Run it once after `rapla-ground.py`, then
  `rapla-supermoto.py`. The hump before the last hairpin (course point 191) is 1.5 m with a face of one in two: a car
  at 45 km/h flies 2.4 m and lands in the wood, so the tests' bots lift for it. A track of earth shapes a few metres
  long wants its nodes fitted, not only read, from the lidar.
- A jump can be wider than the course (Martin, of that hump's picture: "should this be wider perhaps? check the data"):
  the lidar has it 5 m across its top and 8 m from foot to foot, standing 1.3 m to the left of the line first drawn, so
  the 6 m of gravel left a metre of it out on one side and ran a metre onto flat ground on the other. The course's line
  goes over its middle now and the gravel is 7.9 m wide there (`WIDE` in `tools/race/rapla-supermoto.py`). Each jump's
  cross-section is read from the lidar before its width is taken as the course's.
  The same review of all six ("coudl you review the whole supermoto part for such inconsistencies? and perhaps just even
  out a touch the unnevenness"): the first tabletop's gravel lay 1 m to the left of the line, the low second jump 1.5 m
  to the left, the fifth 1 m to the right (`SHIFT` moves the line there and nowhere else), the third and the last
  tabletop reach 1 and 1.5 m past the right border (`WIDE`; the last keeps the line the bridge leaves it by). The bends
  were right: a pale worn strip in the air photo is where the bikes ride, not the track's middle, so the lidar's banks
  decide. And the fitted ground is evened a touch (`EVEN` 0.5 in `rapla-sm-ground.py`: each node half way to the mean of
  the nodes round it): the hump 1.50 to 1.34 m and its face from 1 in 2 to 1 in 3, the bends' banking within half a
  percent of what it was. That tool can be run again as it is; then `rapla-supermoto.py`.
- Its look: the ground's own plain gravel between the borders, and lorry tyres laid flat inside the bends and beside the
  jumps' tops, which give way as the kart track's do. A strip of trodden earth with long ruts lay over the gravel for an
  afternoon (his 16 stills of Rapla Supermoto 2025: "more rough in places, especially the start part with pikirööpad");
  he, that evening: "the new look of the pikirööpad does not wuite work, pehas at this point revert to original gravel".
  It is gone; do not bring ruts back as a picture laid over the gravel.
- The real track shows in the air photo as pale sand, and the painted gravel must cover it (the same evening, of pale
  patches beside the gravel: "these werenot correct? whatis the correct lin ether"): from the first bend's end over the
  first tabletop into the second bend the sand lay 2.5 to 3.5 m to the left of the course (`SLIDE` in
  `tools/race/rapla-supermoto.py` moves the line by knots). Out in the open the sand is the track; under trees only a
  strip of it shows, and there the lidar's banks and jumps decide. The wide sand field outside the first bend is real
  and stays as the photo has it. A course drawn on a real track is checked against the photo's sand at every point
  (scratch: sand = bright and not green, read across the line) before it ships.
- The second bend's apex and the tyres' place (Martin, an hour on, a line drawn round the bend's inside on a screenshot:
  "perhaps add the initial apex pack, move the tires everywhere one meter away from the road (except jumps)"): the
  gravel is 3.2 m wider on the inside from the tabletop's foot round the bend (`WIDE`; the ground there is flat within
  10 cm in the lidar), and the bends' tyres lie a metre clear of the gravel's edge, the jumps' at it (`put(i, side, 1)`
  in `supermoto.js`). And "Move the tires aswell in the apex": a tyre set out from its own course point lay on the
  gravel another point's width had put there, and the photo's own sand runs 1.5 m past the paint inside that bend, so
  a bend's tyres are now moved to a metre from the border wherever it runs, counted from the gravel as it is seen
  (`SOFT`, the paint's fade; a bend's fifth figure in `BENDS` is more for the photo's sand), and the low second jump's
  inside tyre is the bend's.
- The second bend's inside as he drew it, and ski pyramids there (Martin, 15 Dec, a red line on a picture over the bend:
  "make the grass/gravel line as specified in red, also move the tires accordingly inside the line. also, leave only
  the middle tire in the apex and replace the other tires with the crosscountry ski pyramids that we have in audru
  rallycross, this time make them in a lighter neony color"): `EDGE_LINE` in `tools/race/rapla-supermoto.py` is that
  line on the ground (read off his picture through the tyres' known places), laid evenly along points 73 to 121 as the
  border less the paint's fade; the bend keeps one tyre, at its apex, and a row of the rallycross's ridges stands just
  past the edge (`RIDGES` in `supermoto.js`, `createRidges` from `src/race/rxridges.js` loaded only when built, now with
  `colours` and `glow`: pastel neon pink with a violet word and a cyan sun, a little of it shining unlit). Pushed or
  driven over as at Audru; H and the garage stand them up (`rplSm.ridges`, `resetRidges` in `src/main.js`).
  The same afternoon ("use the same ski pyramids and one tire in the center approach for two other turns aswell. also,
  you can convert the lone tire to a stacked tyres in wrapping. use the already created item that used on main
  track"): the right hander in the wood and the last hairpin have rows of them too (`RIDGE_BENDS`), and each of the
  three bends' one apex item is the KART track's wrapped bundle (`APEX` in `supermoto.js`, given to kart.js's `WRAP`
  list as `SM_WRAPS`, so the kart track's build, shoving and mending carry them). The first bend keeps its tyre row.
- The bridge starts later and the gravel is tidied (Martin, late the same evening, a red line drawn from the paddock's
  ground up to the deck and an outline at its far foot: "add tarmac when coming down the bridge to the light blue area.
  convert the bridge gravel to act as gravel. make the transition from gravel to the bridge ... smoooth, the pridge is
  horizontal with its edge ... make the ends meet. the gravel track, make it more smoother regardin the bumps on the
  track and also on the edges. however do keep all the banking. and is it possible to start the bridge later (following
  the red line)? so there would be more jumps"). The course now comes down the last tabletop's far face to the paddock
  and the deck begins on the ground 19.5 m further along its line (`DECK_START`), climbing 16 % to its full height
  3.5 m before the track's west edge: the bus still passes on the track's right-hand half (3.43 m), over the pit lane
  it is a car's and a van's height (2.5 to 3.3 m). The kart track's tyre row by the pit lane leaves its stacks out
  under the low ramp (`smDeckLow`): a stack under a deck under about 3 m stops a car up on it. The ground
  (`rapla-sm-ground.py`, its tidy step): at each point of the course a parabola fitted to the fitted ground between the
  borders, evened along the course over a metre or two, easing out over 3.5 m past the borders, the tilt going to none
  at the deck's foot; banking within 0.3 % of what it was, the jumps nine tenths of their height. Fit between the
  borders only: half a metre more took a third off a bend's banking, because a berm falls away past its crest. A second
  run of that tool still moves a few nodes: once after `rapla-ground.py`. The far foot's ground to the hairpin's inside
  edge is tarmac (`APRON` in `supermoto.js`: paint, the grid and the wrap of `world.surfaceAt`). And a deck that is
  gravel is gravel for the tyre marks too (`src/skidmarks.js` asks the surface with the car's height), and no tyre
  smoke comes off a car whose ground is gravel (`src/smoke.js`): both read the map under the deck before. After the
  course changes: `rapla-supermoto.py`, `rapla-sm-ground.py`, `rapla-supermoto.py` again, `rapla-damp.py`.
- The bridge's look (Martin, the same evening: "created/painted with plain colors ... no depth, details and grain etc.
  perhaps convert it to a more virtual cool looking bridge"): still one merged mesh of flat faces in their own colours,
  now multiplied by a grain picture of four tiles (`grainAtlas` in `supermoto.js`, 256 pixels, 128 on a phone: steel
  plate with rain streaks, rust and rivets, concrete, the kick plate's slanted stripes, a ribbed sheet for the
  underside; a face takes a piece as long and as high as it is in metres). For depth: the edge girder's flanges along
  the slab, a bowstring arch each side over the long span with hangers and braces 4 m and more over the deck, a
  concrete foot under each trestle leg. And a thin unlit tube along each arch rib and top rail, pastel pink on one side
  and cyan on the other, which the picture's finish lets glow. Nothing of it is solid or lower than the slab's
  underside: the deck, its railing range and the trestles' places are as they were. A hand-built thing of flat colours
  gets its grain this way, one small shared picture, not a picture a part.
- The bridge is a floating white one since 15 Dec 2026 (Martin: "any ideas how to convert the bridge to something more
  sci-fi looking?", "perhaps some sort of 1&2 combined?", and of two drafts drawn in the game the white one): clean
  painted panels with no grain, glass sides on slim posts, lines of light along the deck's edges and under it (pink on
  its left, cyan on its right, unlit tubes the finish lets glow), slim leaning pylons in matte white where the trestles
  stood (the piers a car meets under the deck are where they were), and added light on the ground under the deck
  (`SCIFI`, `sciFi`, `underGlow` in `supermoto.js`). `?smbridge=0` is the steel arch bridge, `?smbridge=2` the draft
  in dark graphite.
- Nothing solid stands under the bridge or within 1.5 m of its edges (Martin, the same evening: "bridge has some
  invisible wall in the middle"): a box of `world.addSolids` has no height of its own, it stands on whatever floor the
  car asking is on, so two parked karts under the deck's edge stopped a car up on the deck. The lap's bot drove the
  middle and passed; the test now drives the deck 2 m to each side as well. A new deck over a place: look for that
  place's solids under it.
- KART's track limits (Martin, 14 Dec: "is it possible to make the 2s penalty be that all four wheels of that specific
  part are over the white line? lets have like 20cm that you can beyond the white line. and then if more far than more
  seconds"; `src/race/raplalimits.js`, shared by the page's lap and the server's check of its replay): all four wheels
  over 0.2 m past a white line, the one nearest the track counting, +2 s, over 1.2 m +5 s, either side, a kerb past the
  line as the grass is, once a lap for each bend with the halves of the straights beside it; the right side by the pit
  lane is free. The server counts from the replay's places and headings with 0.4 m of leeway. `node
  tools/rapla-limits-test.mjs` (dev server, 1 minute) holds it. The lap's drift score stops at the same line (`src/race/driftscore.js`,
  `DRIFT_V` 3), not at the car's middle a metre past the track's width. A race at Rapla charges none yet: the race's follower
  keeps no headings.
- KART's tarmac grips by the racing line (Martin, 18 Dec 2026: "make the ideal line part as a 4-5m wide strip which is with
  100% grip and then make it fade away 1m = 1% until 90% and never go below it"; `src/race/linegrip.js`, in `world.verge` of
  `src/world/rpl/kart.js`, each wheel its own): whole within 2.25 m of the line, a hundredth less a metre past that, 0.9 at
  least (the track is 8 to 11 m wide, so its edges are 92.5 to 97 %); the kerbs as tarmac, the pit lane and paddock whole.
  The line is the worn band's middle (`node tools/race/rapla-line-grip.mjs` -> `src/race/raplaline.json`; run it after a
  new bake of the worn line). `?linegrip=0` whole everywhere. `node tools/rapla-line-grip-test.mjs` (dev server) holds it.
- The wheels turn quicker against a WIDE slide alone, on keys, buttons and a pad (`WIDE` 70 degrees a second and `WIDE_FROM` 20 in
  `src/main.js`: from 20 degrees of slide on, whole from 40; `?opprate=0` the game's own, `?opprate=N`, `?oppfrom=N`). All of Rapla had
  Ahvenisto's 90 from the first degrees for half an hour on 23 Dec 2026, and Martin: "if it has impact on current lap times, then leave it",
  then "perhaps yes for bigger slides only? ... do not add that quick of a steering as ahvenisto". Simulated KART laps on keys were 1 to 4 s
  slower with that one in powerful cars and are as quick as before with this. KART's records are driven with the tail out for half to three
  quarters of the lap, so whatever changes how a slide steers changes lap times and drift scores both: simulate it before it goes live.
- The bridge's railing scrubs and its glass cracks (Martin, 19 Dec 2026: "if i hit it then let it crack, but not fully break.
  make sure that a bit of speed is scrubbed of if a player wants to ride rthe railing for a quick corner"): a deck's `scrub`
  (0.3 here, `RAIL_SCRUB`; `world.railPush` hands it on, `moved` in physics.js takes that share of the speed into the
  railing off the speed along it; no other deck has one), and the physics notes the speed into it in `car.railV`.
  `glassCracks` in `supermoto.js` reads that each frame: from 2 m/s a crack star on the glass there (one piece of 24
  quads, one picture of two stars, 128 px), a hit beside a crack widens it, the oldest is used again; H and the garage
  mend them. Our own car's hits only. The railing itself holds as before.
- `node tools/rapla-sm-test.mjs` (dev server, 3 minutes) holds the buttons, the surfaces, the bus's clearance, a car under
  the bridge, the railing, the closed ends, a trestle, a bot's laps and the server's check of them;
  `node tools/rapla-sm-board-test.mjs` the laps into Rapla's room and its board. The perf check drives the lap as
  `raplasm` (route `rplsm`).

## A step from pixel to pixel is held to what the place allows (2 Jan 2027)
Martin, his Xiaomi 17T in Tapa: "Quite a bit of flickering": dark dashes two pixels high along the edges of the ground's triangles, others in every frame. That phone's card gives a `dFdx` many times too long there, and the road was
read from its smallest copy. So a program of the ground, or of what lies on it, that works out a level for `textureLod` itself holds its steps first: `heldStep(a, b, FOOT_STEP, FOOT_FLAT)` (`src/world/footstep.js`; `?heldstep=0`),
`uPixel` among its uniforms. The card's own level (a plain read) needs nothing. The test machine never shows it: make the steps a thousand times too long in some blocks of 2 x 2 pixels to see it.

## Nothing stands on a road (25 Dec 2026)
Martin, with a picture of a bench and two signs in the mouth of a street in Tartu: "you can check perhaps other cities too for stuff on road?" Some 15,800 lamps,
signs, benches, bins and posts and 300 bus shelters of all seven cities went to the side of their road, 3,000 with no place beside it are left out: each survey and tool had held them
against one idea of where the road is (a middle line at its width, or a carriageway's outline), and what is drawn is wider.
- After a new survey, a new bake of a city's streets, or a tool that writes its furniture, bus stops or tram wires: `node tools/roadside-dump.mjs <city> /tmp/c.json` (dev server), then
  `python3 tools/bake/roadside.py city=<city> /tmp/c.json` (`check` writes nothing; under a minute each). It moves things in the data; nothing is moved while the game runs (`roadprops.js` is gone).
- A thing's number in `props.json` is its name in the game (`clear` lists, a place's own `cleared` ids): never take one out of the middle of a list. One left out has kind -1, a bus stop a length of 0; code that goes
  over those lists passes them by.
- It leaves what stands within 20 m of a timed lap and tells how many (41 in Tartu): the records were driven with them.

## Posts and street things that give way, Riga and Helsinki (30 Dec 2026)
Martin, beside a wire pole in Riga: "a few fairly heavy posts that dont move in riga ... make more of the road furniture and posts break and or move ... in helsinki as well". The trams' and trolleybuses' wire poles
along the streets, Biķernieki's lamps, flags, signs, cabinets and crowd bars, and some 880 free-standing posts and small boxes at the two cities' Blender places fall now, as heavy as they are.
- Whatever is drawn by a file of its own (a merged bake, copies) falls by `world.giveWay(key, list)` (`attach.guests` in `src/world/props.js`): where it stands, its box, its weight, and `make` and `hide`, which hand over its own
  shape and take it out of what is drawn (`cutOut` in `src/world/loosecut.js` for a piece of merged lists). It is an ordinary prop from then on. So a new pole, lamp or sign gets a line there, never `addSolids` or `addPosts`.
  Overhead wires stay up, and what holds a roof, a gate or a car on a lift stays firm, as do the railway's own masts and all things by the Thunder lap.
- At a Blender place what may fall is worked out from its shapes: after ANY bake in Riga or Helsinki `node tools/loose/plan.mjs riga|hel` (seconds; `show` tells what it took), or that place's things stand firm again. One that
  is to stay is a line in `STAY` there. At Biķernieki it is a weight by name in `src/world/riga/bikloose.js`; what has none is a wall to `tools/bikernieki-test.mjs`.
- `node --import ./tools/draw-nothing.mjs tools/loose/drive-test.mjs city=riga|helsinki [at=x,z] [touch]` (dev server, a minute for two spots) drives at each: it falls, comes to rest lying, and lies there still after the car was away.

## Nothing hangs over the ground (30 Dec 2026)
Martin, with four pictures from Helsinki: "Some fences barriers and bollards low poles hanging in the air".
- A height asked once for a whole ring, row or fence hangs where the ground falls away from it: each post asks `M.ground` at its own place. The laser saw a statue's own base as ground, so never take a square's height at its statue. A wall's list of
  heights is as long as its list of points, or its last stretch is left out while the railing on it stays. `granite_wall` draws its own back down to the ground now. So too its open ends (the same day,
  of Uspenski's: "this part seems in the air"); better still, a wall on a hill goes on until it meets something. Pavement the registers have where a bank stands today is cut by a line in `tools/hel/pavestray.py`.
- After a bake of any place: `<venv python> tools/bake/floating.py hel|hml|riga|tln|tartu|rpl <place>` (some seconds; numpy and bpy). It names what ends in the air or has no back, with a view for `tools/hel/shots.mjs`: look before mending, as most
  of what it names in a whole city hangs in life too or stands on a floor the camera is under.

## Tyre tracks on grass, every city (29 Dec 2026)
Martin, with six photographs: "rethink tracks on grass. have a lot of variety which is natural if the car is a bit more light, if it bounces down, if it is sideways, if it is straight. make it different avery x meters, fade
them together". `src/skidmarks.js`: `turfOf` works out what each wheel did there (its weight in a bend, under brakes and over a hop, spin or sideways slide, a landing with its rebound, how soft and dry the ground is just there),
`turfMark` draws that out of one picture (`tools/race/turfmarks.py` -> `public/data/litter/turf.webp`, a phone's `-s`). Something new that marks grass goes in as one of those four figures, never as a look or a picture of its own.
- A mark multiplies the ground under it, so its soil is a share of the grass's own brightness: under some 0.4 it is black on a dark lawn. Look at it on a pale field, a dark lawn and under the northern lights.
- Nothing remembers a mark but the 0.2 m squares in `turfOf`, or two over one another are a black cross. For the eye alone: no grip knows of it. `node tools/skid-shots.mjs <dir> lawn:-240,10980,0,30,all` (dev server, port 5173).
- How green the ground is there comes from `world.greenAt(x, z)` (`src/world/groundtone.js`; the same evening, Martin: "take also into account the color the ground is at that point. the grey parts are perhaps more dry"; -1 not known
  yet): the card draws a tile's photo once in dots of 2.5 m as a wheel first stands on its grass, and the page reads that back some frames later. Grey ground is scuffed pale, hardly opened. Its rule is the ground program's own for a
  lawn (`PHOTO_CALM`): a change there is a change here. A packed photo keeps one colour for 4 by 4 dots in every smaller copy too, so a colour is read off the photo itself, never off a small copy.

## What lies under the streets on the big map (28 Dec 2026)
Martin: "a very simplified underlay in the map when you open the large one", then of three drafts "houses + woods looks great", with fainter greens, and "make sure map functions über msoothly and quick".
`src/mapunder.js` draws it, `under.bin` in each city's data folder holds it (`?mapunder=0` without).
- After a bake that changes a city's houses or trees: `python3 tools/bake/map_under.py <tartu|tln|prn|rpl|hml|hel|riga>` (seconds; numpy and OpenCV). A new city runs it once, or its big map has streets alone.
- It is painted into the map's tiles as they are made, never on the way of a drag. What a tile draws is picked by lists of numbers (`roadsIn`, `ponds` in `src/bigmap.js`) before any street or pond is touched, and a
  bend or a house too small to see is left out: with the houses a tile takes a third of the page's time it took without them. Something new on that map goes the same way, then `node tools/map-pan-test.mjs city=tallinn line=1` (`q=mapunder=0`).

## The Vanamõisa ringrada in Tartu (2 Jan 2027)
Martin, with two films of the races and his research: "this would be a new track in Tartu ... soem parts of teh roads are gone and we need to build it onto the current map ... it is not important to keep the contemporary roads
as is ... still leave the surroundigs of today as much as possible". The road circuit of 1959 to 1965, 4.34 km, track `rx` of Tartu's room; `?vanamoisa=0` without it. `tools/tartu/vanamoisa/README.md` has the course metre by
metre, where each stretch comes from, what is guessed, and the tools in order.
- A practice track for now (the same day; he: "don't put the track on the maps and leaderboards yet, just practice mode"): `VANAMOISA_PRACTICE` in `src/race/vanamoisapractice.js`. No garage card, star, line on either map,
  board or record of it, nothing kept or sent, by the page or by Tartu's room; no button either ("It should not be promoted yet") but on a page with
  `?vanamoisa=1`; else one drives out there, and H there goes back to its line.
- A wish about the line is a knot in `course.py`, about its ground `ground.py`, about a thing beside it a line in `side.py` or a shape in `tools/tartu/blender/vanamoisa.py`: never a mesh or a height in the game. After a new bake
  of Tartu's squares 11_6 to 15_8 all of them run again, or today's road, fences and trees stand on the lap.
- Its tarmac is painted by the road picture over whatever the air photo has there; the photo itself is untouched.
- It is Tartu's fifth lap in `src/world/tartu/laps.js` and `tools/bake/roadwear.py`: a new thing that keeps off the laps asks those. The four others are as they were (`toome-parity.mjs`).
- The films, their frames and the research are for looking at only; no people beside it. After a change to the course, the limits or a barrier: `node tools/tapa-cuts-test.mjs track=vanamoisa part=1/4` to `4/4` side by side.

## A new track's ground: its real tilt (13 Dec 2026)
A real track is tilted into its corners, and the map's bake takes that away: it levels every road from side to side
(`tools/bake/terrain.py` grade_roads), so a track the map data has as a road comes out flat across, with its edges up to
17 cm (Rapla's kart track) or 36 cm (a third of the Audru circuit) off the real ground. Martin, 5 Dec: "make sure the
track yes has its actual banking and angles in the corners"; 13 Dec, at Rapla: "is there some realistic measured
tilt/camber in the corners?" and "if you put the real tilt, then also make sure to tilt the surface so it looks good".
For every new track, before it is dressed:
- Measure it. The Land Board's lidar ground points across the track at each point of the lap say how much each corner
  falls to its inside (Rapla: 1.0 to 2.3 % on average, 3.6 % at most; Audru's long left hander 10.5 %). The 1 m terrain
  model is fine enough: three flights and the model agreed within 0.2 % at Rapla. `python3 tools/race/rapla-ground.py
  check` prints each corner's tilt in the lidar and in the map; for a new track copy it (the lap's json, the map's
  folder, the lidar sheets) and tell Martin the figures.
- Put the real ground into the track's map squares with that tool, never at run time: the track and 2 m past each edge
  in the track's own fitted surface, the lidar's own ground beyond, fading into the map. The 2 m past the edge are for
  the look: the tarmac's edge and the kerbs then lie in one plane with the track, where a crease right under the edge
  would zigzag on the map's 2 m grid. Run the tool again after any new bake of those squares, and say so in the bake's
  notes.
- Nothing levels the lap at run time after that: `levelTrackShoulders` (`src/main.js`) lays each edge level with the
  lap's middle, which fights the real tilt (Martin at Audru, 5 Dec: "big waves in the tarmac still - see both of the
  edges"). It is off in Pärnu and Rapla, and a new city with such a track joins them. It is right only for a street the
  map has levelled (Tartu, Tallinn).
- What lies on the track takes each point's own ground height: the kerbs, tyres and glowing edges do, the painted
  tarmac and lines are the ground's own paint, and the chequered band at the line tilts with the road by itself
  (`src/race/decor.js`). A new flat thing laid across a track (a band, a grid, a pit box) does the same, or one end
  floats and the other sinks.
- Check it as it will be seen: the car set down in the tightest corner leans by that corner's tilt (`__game.car.roll`,
  2.0 degrees in Rapla's north-west hairpin), and pictures low along the inside kerbs show no waves at the edges and no
  kerb under or over the ground.

## A new track: each wheel on its own ground (14 Dec 2026)
Martin, 13 Dec, at Rapla: "every wheel has its own grip level depending on if it is on tarmac or on grass?", and when
told that only Audru had it: "yes it should be like audru, make this a default for future tracks too".
- The car's physics reads the ground under each of the four wheels and shares an axle's grip, drag and shake between its
  two wheels as their load is, the outer wheel of a bend counting for more (`world.wheelGround`, `src/cars/physics.js`).
  It is on in every city but Tartu and Tallinn by one line in `src/main.js`, so a new city's tracks have it without
  anything being done. Tartu and Tallinn keep each axle's middle speaking for both its wheels, as their boards were
  driven: a new track there, or moving those cities over, is Martin's to decide.
- What each wheel feels is exact at the tarmac's edge (Martin, 14 Dec, when told that a wheel found grass about 0.8 m
  past the white line: "if you couod make it exact indeed on the edge of the track"). The map's grid of surfaces is 1 m
  squares: trimmed to the painted lines (`surfaceArea` in `src/world/rpl/kart.js`: grass from the line out, tarmac
  between the lines, the kerbs tarmac) it keeps a margin, because a square under a line may never be grass, and the
  tarmac's feel ended anywhere from the line to 1.3 m past it. So the track answers from its own shapes (`trackEdge` in
  `src/race/trackedge.js`, wrapped round `world.surfaceAt` in `kart.js`): tarmac to the painted line's outer side and on
  a kerb to its far side, grass from there, and the map's own answer where a pit lane or a paddock joins the track. A
  new track gets both, the grid trimmed for whatever reads the grid, and its exact edge. `node
  tools/rapla-edge-test.mjs` (dev server) holds it across the track at every lap point: grass from 0.15 m past the
  line, from a kerb's far side within a centimetre, and a read of the ground at the edge 0.4 microseconds.
- The extra of the Audru circuit (the grass behind its kerbs more slippery in patches, with dips; `world.verge`,
  `src/race/audruverge.js`) is that circuit's own, built when he asked for it. A new track gets it only if he asks.
- `node tools/wheel-ground-test.mjs` (20 s, no page) holds the rule on a skidpad and under brakes: by the axle a pair
  of wheels on grass costs nothing, with each wheel on its own ground it does (brakes from 100 km/h with the left pair
  on grass: 46 m against 40 for the 190E, 44 against 36 for the LFA), the same to the last figure as Audru's way, and
  nothing changes with all four on one ground. A change to how a wheel's ground reaches the physics runs it, and
  `node tools/audru-verge-test.mjs`.

## A car's contact shading and its paint in shade (20 Dec 2026)
Martin: "lets do this ... could this be on a slider?" (baked contact darkness on the cars), then of the paint's mirror and
sky light in a tree's or a bridge's shade: "give it a separate slider and default should be that nothing is changed"; then
his sliders as defaults and "disable them perhaps on other cars seen at all? just to make sure not much cost", and the low
parts on a slider of their own. `src/cars/carao.js`: the player's OWN car alone is baked (`ownCarAO` from setCar in
`src/main.js`, about 60 ms in the garage; a scanned body in the queue as it goes on, `car.ownAO` in `glbbody.js`, at 0.6,
on this car's own copies of the body's materials): a grid of 3.5 cm cells of its shapes, wheels and the ground, 24 rays of
50 cm from each corner, one byte a corner (`carAO`). Its materials carry `userData.carAO` (a copy keeps it; three.js's
standard copy() sets defines anew) and get a few lines after three.js's own ambient occlusion, with a word more in the
program's key; the lines work only inside the own car's box (`CAR_AO_BOX`, its frame set each drawing), so a kit
material other cars share does nothing on them. Other players' and parked cars are never baked: no program, memory or
work more for them. The look's `carao` CAR SHADING (0.7), `carlow` CAR SHADING LOW PARTS (2, a multiplier for the
bumpers, sills and arches' foot, up to some 0.6 m; the Focus takes 0.3 of it, `LOW_KIND`) and `carshade` CAR SHADE DIM (0.35: four reads of the shadow picture
2 m deep, only while over 0). `?carao=0` without. A new part put on the car after its build goes through `aoFill`.
A Rapla page has as many programs with it as without (94).

How sharply paint mirrors is its roughness, not the mirror's picture (2 Jan 2027, Martin: "more flat/hazy still"; `src/cars/paintshine.js`; `?paintshine=0`): rough paint read the small blurred copies of what
stands round the car. All driven cars' is smooth now, the same reads and programs; a stronger lacquer on the scans made mirrors of their black bumpers; a new car needs nothing for it. A sharper sky picture or whole looks (`?mirrorfull=1`) showed nothing.

## A diesel's sound off a recording (31 Dec 2026)
Martin, with recordings of a 530d and a 1.9 TDI: "try to emulate the game engine sounds as closely as possible to the clips". The two diesels have a layer of their own in the engine synthesiser (`real` in `src/engine-sounds.js`,
class `Real` in `public/engine-worklet.js`): tones and rattle by revs as measured, over the pipe every car has, which keeps the low end that a phone's recording cuts.
- What a recording has as steady noise at revs is a hiss in the game: the rattle is tied to the firings there (`bind`), and the turbo's own air kept low (`whistleAir`). A note whose firings are all alike is "too digital" (`climb`).
- Another car's config never changes by it: render all of them with main's worklet and the new one, the same to the bit. `node tools/engine-sound-test.mjs <dir> <cars>`. He hears clips, now and then new, before a sound goes in.

## A car's model: what turns and what does not (16 Dec 2026)
Martin, of the GT3 RS: "brake calipers move with the car, should be stationary (this actually might be regular mistake -
review others and add as build guidance fo future cars)". Five cars had them in the spinning wheel (LFA, M3, Carrera GT,
Focus, Impreza), the GT3 RS the sixth; only the Murciélago's stood still.
- A brake caliper is bolted to the upright: it steers with the wheel and never turns with it. `tyreAndRim(..., { caliper })`
  keeps it apart as `soup.caliper`, and `assembleCar` hangs it on the wheel's `steer` node, behind the axle at the front
  and ahead of it at the rear (or hand it over as `wheel.fixed`). Never `s.add` a caliper, or anything else that stands
  still on a real car (a mud flap, a brake duct, an arch liner), into the wheel's soup: that soup is the `spin` node.
- Lettering and badges on a scanned body are checked on both sides as read from outside: a scan often has one side a
  mirror copy of the other (the GT3 RS's left "GT3 RS" read backwards). The fix is in the body picture, flipped in place
  along the car's length, not a mirrored copy of the other side.
- Glass on a scanned body is a dark area of the body picture: grey bits left in it (the scan's interior painted through)
  show as patches in the windscreen. Look at the glass from above and in front before the car ships.
- A part given a narrow strip of its own in the body picture keeps its own colour for 32 pixels round it (26 Dec 2026, Martin: "audi bumper has a strip in
  another color"): a car seen from behind is read off that picture's smaller copies, where a strip 16 pixels wide beside the tail lamps took their red. The
  Audi's bumper reads the scan's own bumper now, by its corners' places in the picture alone; the other scans have none.
- A car made in Blender that only stands parked (the open 356 at Kvissentali tee 10, 25 Dec 2026; Martin: "a new take on the 356 porsche model ... more
  relaistic. cabrio"; `tools/cars/p356/README.md`): its shapes and one small picture are files the car worker fetches (`readyP356`), half the car and one
  wheel, on four materials other parked cars wear already, so no program more. Its place is a line in a `..._CARS` list as any parked car's, never a
  shape in a place's own `Parts`; a tyre much narrower or wider than today's says so in `TYRES` (`src/world/parked.js`), or the shade at its foot has a hole.
- Every car stands equally far before CHASE and CLOSE, measured from its own back end (30 Dec 2026, Martin, the Subaru the benchmark; `src/cars/viewdist.js`, where both views' distances by speed are too). A new or
  longer car gets its line in `REAR` there; `node tools/view-dist-test.mjs page` (dev server, half a minute) says the figure.
- The GT3 RS's back has a finer picture on the player's own car, computers alone (2 Jan 2027, Martin: "any options for fully sharp car from the near chase visible parts"; `rearOf` in `src/cars/models/glbbody.js`; `?rearfine=0`): the scan's has some
  170 dots a metre there where that view shows 450. `tools/cars/gt3rs/rear.py` draws one of 1024 a metre with the seams set anew, and says which triangles wear it, over the same corners: a picture, a drawing, no program. After a change to
  the GLB's body run it again (light-lint says so). The other scans have one too (he, the same day; the 530d's own is as fine already): a recipe a car in `tools/cars/rear/cars.py`
  over `kit.py`, then `pack.sh`, and `rear: true`; lamps that glow in the scan's picture go along as `<car>.rearglow.ktx2`. Edges are drawn sharp out of the scan itself; plates and badges are set anew by hand. A thin line drawn there has to be deep with a bright lip, or the paint's mirror takes it away.
