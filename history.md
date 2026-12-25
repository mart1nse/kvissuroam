# LINNARING perf history

Nightly results of `node tools/perf-budget.cjs` on `main` (iPhone 13 emulation + desktop, headless). Figures in MB unless marked ms; budgets from `tools/perf-budget.json`. One JSON per run in `runs/`.

Reference before this log: baseline after PR #294 (20 Nov 2026) was phone canvases 198, card 220, heap 333, total 751 MB at DRIVE; jump card peak 247; desktop 12.9 ms.

## 2026-11-21 (main 8911e22, run 01:19 UTC)

| Check | Figure | Budget | |
|---|---|---|---|
| Phone canvases at DRIVE | 108 | 230 | OK |
| Phone graphics card at DRIVE | 184 | 250 | OK |
| Phone JS heap at DRIVE | 339 | 420 | OK |
| Phone total at DRIVE | 631 | 820 | OK |
| Phone peak in 5 s after DRIVE (garbage incl.) | 642 | 740 | OK |
| Phone graphics card peak in a map jump | 212 | 280 | OK |
| Phone card growth over 3 car changes | 1 | 20 | OK |
| Desktop game code per frame (ms) | 10.6 | 18 | OK |

All within budget. First run in this log; against the 20 Nov baseline the phone total at DRIVE fell 751 -> 631 MB (canvases 198 -> 108), heap rose 333 -> 339.

Commits merged to main in the 24 h before the run:

- 8911e22 Riia strip road paint: drop the zebras the Street View shots don't show (#371)
- 85e5e4b Riia railway underpass: ribbed concrete soffit and wall vents from the "43 Riia" shot (#370)
- 56594a0 Riia strip batch 9: Ravila from Tulika to Viljandi mnt, the Maarjamõisa Coop (#369)
- 261394d Riia strip batch 8: Ravila campus, the Nooruse corner institute, Chemicum and Biomedicum (#368)
- 937455e Riia strip batch 7: Ravila from Riia to Nooruse, houses 3-15 and 4-14 (#367)
- 40a532f Speed room halfway back: echoes +1.6 dB, reverb +2.3 dB at top speed (was +3.2/+4.6) (#366)
- 4206d21 Riia strip batch 6: Riia 94-122 fronts from the Street View shots (#365)
- b4cc339 Orident glass corner breaks: shattering panes, roller blinds, dented frame, corner cut 5 cm less (#364)
- 799008d Riia strip batch 5: Suur kaar to the Ravila lights, Riia 78-95 (#363)
- 9c2e6a5 Say when the browser holds the game at 30 FPS (battery saver), and judge afresh when the charger changes (#362)
- 067bd21 Vanemuise / Ülikooli: round pavement corner by the theatre park (#361)
- 1723aa0 More room as the revs near the limiter, V1 after downshifts (#360)
- 944c11f Riia strip batch 4: Väike kaar to Suur kaar, Riia 50-77 and Selver ABC (#359)
- c51c776 Vanemuise: no grey cover beside the lane, flush granite line, steps clear of the ground on the 4 m grid (#358)
- b9ba57c Vanemuine steps start from level ground (#357)
- 0711503 Riia strip batch 3: Lembitu to Väike kaar, Riia 30-59 and the Coop pylon (#356)
- bad7ce9 Turu tänav road paint: hatched island Soola to Sadama, no centre lines on side lanes (#355)
- 7c60298 Kaluri lane and the car park behind Circle K and McDonald's, with rows of BMWs (#354)
- f34a362 Turu tänav batch 6: Aleksandri 8a/8b, 10, 12 and the Dorpat hotel (#353)
- 5864070 Riia strip batch 2: Aparaaditehas, Hektor, Riia 29a-43, the railway bridge and the radio mast (#352)
- 6b32b09 Vanemuine concert house front: drivable steps and terrace, bays up to the steps, square wall foot, no white arc (#351)
- 76aa704 Katoliku: drivable red mound, school collision matches its walls (#350)
- 09abc0a Turu tänav batch 5: south stretch to the Sõpruse bridge (#349)
- 3adc0da Turu tänav batch 4: Aura, Zeppelin and its car park, Turu 9 and 11 (#348)
- 841a533 Merge pull request #347 from mart1nse/claude/project-thread-qwim8i
- b9e8227 Fix understeer push on spinning rear wheels at full lock, and the double 1>2 upshift
- 4d7a8cd Riia strip batch 1: Riia Kvartal, Riia 24, university side, Pauluse church from Street View (#346)
- 3843a8c Traffic signs show a plain grey back instead of their mirrored face (#345)
- 9e68ea7 Kaubamaja median moves onto the line of the median up Riia (#344)
- cf796e0 Turu tänav batch 3: AHHAA and its rocket plaza, the Turu 8 halls, Tigutorn (#343)
- d1c964e Bus shelters: crash through only at 30 km/h or more (#342)
- 6f7693f Vabadussild LEDs: glow and rays, all change together, 4 s fades, arch a touch darker (#341)
- f1bd914 Delta stops flickering from Lai; colour-fading LED lights on Vabadussild's arch (#340)
- bfd66ab One row of bollards along the Vanemuise taxi bays, bending to the roadside at the end (#339)
- 0088d88 Merge pull request #338 from mart1nse/claude/project-thread-i9uo7r
- de8df4d 1st to 2nd: the swing 30 % smaller again
- ec7f84c Turu tänav batch 2: Soola and Kaluri (Kaluri 2, hotel, glass office, Tasku's Soola side) (#337)
- d5985a9 Turu tänav batch 1: the Soola corner from Street View (Swedbank, Circle K, McDonald's, Turu 3-7) (#336)
- f05e68c Nõela, Pihlaka: Carrera GT turned 90 degrees to the right (#335)
- 08d2548 Merge pull request #334 from mart1nse/claude/project-thread-xoz52t
- bdbc275 Merge remote-tracking branch 'origin/main' into claude/project-thread-xoz52t
- e3f272b Gravel roads: beige crushed stone, a few small stones, wheel tracks
- eced9ff Bus shelters: crash through the long sides at 20 km/h or more (#333)
- dcfa0d6 Riia start: median kerbs on the ground, Kvartal wall stops flickering, trees and railing off the road (#332)
- 851968b Nõela, Pihlaka: Carrera GT on the paved yard in place of the estate car (#331)
- 1ca2b4f Merge pull request #330 from mart1nse/claude/project-thread-n9q5aw
- 2f6c655 Bus shelters: a car can nose in from the open side that faces the road
- 38e7b36 Move the Alexela, McDonald's and Decora pylons off the road and cycle path (#329)
- 19a9d2d Veski/Oru: old church-side wall back on the lap, Oru open between villa and church, no corner slab (#328)
- 2599535 Take the two parked taxis off Vanemuise tn beside the lap road (#327)
- ca6d151 Road lines round Lõunakeskus to Sõinaste match the real roads (#326)
- dfabe4d Riia road houses from Riia 128 to Sõinaste, from air photos (#325)
- 70d60ee K-Rauta, the Riia 140 yard, Selver Teemandi, Tammetõru and Aasta Auto (#324)
- 2b917d1 Ringtee and Riia junction: Alexela, Decora, Stokker, Spektri 6, Aardla 113, Olerex (#323)
- 2ceaf51 Valguse and Optika strip by Lõunakeskus from Street View and air photos (#322)
- dbd621e Lõunakeskus, Hotel Sophia and Teaduspark from Street View and air photos (#321)
- bc652c9 Catholic church at Veski 3 and the villa at Veski 5 from Street View and air photos (#320)
- 67f6caf Laptops: far ground in culled tiles, coarser below full sharpness; at most ~80 fps on fast screens (#319)


## 2026-11-22 (main 6217336, run 02:02 UTC)

| Check | Figure | Budget | |
|---|---|---|---|
| Phone canvases at DRIVE | 99 | 230 | OK |
| Phone graphics card at DRIVE | 184 | 250 | OK |
| Phone JS heap at DRIVE | 264 | 420 | OK |
| Phone total at DRIVE | 547 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 646 | 740 | OK |
| Phone graphics card peak in a map jump | 185 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 201 | 250 | OK |
| Phone total after 2 km through the centre | 810 | 870 | OK |
| Phone graphics card peak through the centre | 407 | 445 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 352 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 562 | 760 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 59 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.06 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 1 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.1 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 139 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 61 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.06 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 1 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 5.7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 127 | - | not judged |

All within budget. Against the 21 Nov 01:19 run: phone total at DRIVE 631 -> 547 MB (heap 339 -> 264, canvases 108 -> 99), map jump card peak 212 -> 185, 5 s spike 642 -> 646. Nothing grew by more than 10 %. Both 4.5 km drives: no busy stretch over 0.1 s, longest 59 ms (desktop) and 61 ms (phone). New since the last log entry: phone after 2 km through the centre 810 MB (budget 870), card peak there 407 (445), lowest level at Riia/Turu 352 pieces and 562k triangles.

Commits merged to main in the 24 h before the run:

- 6217336 Short cut: only the checkpoint order cancels the lap (#416)
- 881f726 Short cuts cancel the lap (Jakobi cut past the Emajõe loop) (#415)
- 5f7f1cd Online list dots take each player's map arrow colour, a bit bigger (#414)
- 355b803 Countdown heading reads TO RACE START (#413)
- 4edc3e9 Race button: say when drivers on the map are on an old page (#412)
- acdfd1c Light anti-lock brakes for the RAV4 and the Mazda 6 (#411)
- 88e0178 Race finish splash: lap record shown as the record banner's two parts (#410)
- 9a1341c Lap record banner, record line on the race finish splash, tag and sound for the others (#409)
- 16e323a Finish halo ends at the underside of the START · FINISH banner (#408)
- 7afd318 Start billboard says LAP START, line under it removed (#407)
- d0f953d Race: finish splash with your place, glowing finish frame, quieter END RACE? (#406)
- e8a1722 Wheelspin howl about 18 dB louder (gain 0.05 -> 0.4), own car and other players (#405)
- 54de8b0 Race HUD tweaks: compact live list, ✕ ends a solo race, bigger JOIN, smaller race button (#404)
- 9e72bf9 Race button: ask for the race state until it arrives (#403)
- a54da74 Online race mode: vote to start, grid on Küüni, five red lights, one-lap race, live list and results (#402)
- 5f8113f After a quick lift mid donut the hold comes back gently (200 Avant and all cars) (#401)
- ed770e0 Parked cars: detailed models a third of the size, arrays let go once on the card (#400)
- 5ce2708 Floored at low speed, traction control lets the tyres spin (Carrera GT, M3) (#399)
- 6abc4ec Parked cars: pictures kept packed, unpacked when a car is first seen close up (#398)
- 9926d8f Donut from a run: the slide carries through instead of stopping dead (#397)
- dfc19c4 No hiccup mid swing in figure eights (#396)
- befc277 Phones: pictures of places left behind rest, GETTING READY on map clicks and respawns (#395)
- 06f9be1 Remove the "The car has sunk." line from the sunk screen (#394)
- 7192907 No flick in figure eights or after a brief lift mid donut (#393)
- e3f48a3 Old computers and phones: less work before each frame, building in finer steps, memory through the centre in the perf check (#392)
- 4518f31 Phones keep their memory-safe graphics level across the extra low update (#391)
- 142111f Softer start of the tail step-out: the donut hold's first push is gentler and builds up slowly (#390)
- 93444aa Stealth mode ?off=100: hidden from other players (#389)
- 00e8f8f No tail flick from a near standstill: the donut hold pushes only once the car gathers pace (#388)
- 02e3e42 Thin barriers collide as exact boxes: no more getting stuck in rails, dividers and walls (#387)
- c847196 The end of a slide out of a donut fades out instead of snapping straight (#386)
- a927971 Freeze frames: parked scans wear half-size pictures, ten places build in steps, cheaper kerb and lap lookups (#385)
- e8d48d5 Game comes back whole after switching apps on a phone (no more black houses) (#384)
- 8143466 Out of a donut, the car stops soon after it straightens (#383)
- 00d02be Phone lap board: your last laps on the left, 5 latest laps by everyone beside them (#382)
- fbf2128 Burnout brake stays on when a slide swings the car backwards (#381)
- 86fab88 Scanned car bodies stay sharp after a car change on phones and in light mode (#380)
- 4b41951 No long-press buzz when holding the touch pedals (#379)
- 1d23899 Online players list on phones (#378)
- 371be41 Braking out of a donut slides on about twice as long (#377)
- dd4eeaa Extra low graphics for old computers; building keeps pace with slow frames; start waits for the picture (#376)
- 84269ec Burnout out of a donut keeps its slide, then straightens and stops (#375)
- 7e7c1d6 Standing burnouts for rear-driven cars, calmer low-speed tail flicks (#374)
- 2c7db62 Perf check: test drives that catch freeze frames; smaller house-front pages; three places built in steps (#373)
- 18fb913 Freeze frames while driving: work queue, warmer, lighter builds (#372)

## 2026-11-23 (main cbd4016, runs 01:18 and 01:30 UTC)

The first run had one figure over; the second run (`--force`, same commit) was all inside.

| Check | Run 1 | Run 2 | Budget | Run 1 | Run 2 |
|---|---|---|---|---|---|
| Phone canvases at DRIVE | 139 | 139 | 230 | OK | OK |
| Phone graphics card at DRIVE | 187 | 187 | 250 | OK | OK |
| Phone JS heap at DRIVE | 266 | 267 | 420 | OK | OK |
| Phone total at DRIVE | 592 | 593 | 820 | OK | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 637 | 634 | 740 | OK | OK |
| Phone graphics card peak in a map jump | 188 | 188 | 280 | OK | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 1 | 20 | OK | OK |
| Phone graphics card peak during the car changes | 204 | 204 | 250 | OK | OK |
| Phone total after 2 km through the centre | 947 | 834 | 870 | OVER | OK |
| Phone graphics card peak through the centre | 424 | 422 | 445 | OK | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | 0 | OK | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 338 | 357 | 460 | OK | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 546 | 576 | 760 | OK | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 0 | 2 | OK | OK |
| Desktop drive: longest the game was busy without a break (ms) | 35 | 66 | 150 | OK | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 0.12 | 1.2 | OK | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 0 | 3 | OK | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 6.7 | 6.2 | 12 | OK | OK |
| Desktop drive: page errors | 0 | 0 | 0 | OK | OK |
| Desktop drive: building work queued twice | 0 | 0 | 0 | OK | OK |
| Desktop drive: longest gap between frames (ms), not judged | 64 | 73 | - | not judged | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 0 | 2 | OK | OK |
| Phone drive: longest the game was busy without a break (ms) | 57 | 46 | 150 | OK | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.06 | 0 | 1.2 | OK | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 0 | 3 | OK | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 5.7 | 5.8 | 10 | OK | OK |
| Phone drive: page errors | 0 | 0 | 0 | OK | OK |
| Phone drive: building work queued twice | 0 | 0 | 0 | OK | OK |
| Phone drive: longest gap between frames (ms), not judged | 59 | 59 | - | not judged | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 4 | 3 | 8 | OK | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 1 | 4 | OK | OK |
| Lap drive: longest the game was busy without a break (ms) | 37 | 40 | 100 | OK | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 0 | 2 | OK | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 31.2 | 36 | OK | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 141 | 165 | OK | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 4 | 4 | 10 | OK | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.76 | 1.39 | 2 | OK | OK |
| Lap drive: page errors | 0 | 0 | 0 | OK | OK |
| Lap drive: building work queued twice | 0 | 0 | 0 | OK | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 20 | 19 | - | not judged | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 8 | 2 | - | not judged | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 23 | 19 | - | not judged | not judged |

Run 1 OVER: phone total after 2 km through the centre 947 MB (budget 870). Run 2: 834. The whole difference is painted canvases still held at the moment of measuring (165 MB in run 1, 58 in run 2; graphics card 416 vs 412, heap 366 vs 364): in run 1 the house-front pages (houseskin.js 57 MB, plus 22 MB being painted at houseskin.js:410), sector signs (signs.js 22 MB) and road paint (roadtex.js 13 MB) of places just passed had not yet been cut down or let go. So it is timing of the reading, not a commit; no fix made. The check itself reads canvases at one instant, which makes this figure jump by about 100 MB between runs: left for Martin to decide whether to measure it differently.

Against the 22 Nov 02:02 run: phone total at DRIVE 547 -> 592 MB (canvases at DRIVE 99 -> 139, +40 %: biggest makers houseskin pages 23, signs.js 11, keskus letters 11 MB). Centre total 810 -> 834 (run 2). Both 4.5 km drives: no busy stretch over 0.1 s, longest 35/66 ms desktop, 57/46 ms phone. Lap (first time in this log): 4 and 3 stretches over 25 ms, 141 MP sent to the card, most in one frame 1.76/1.39 MP.

Commits merged to main in the 24 h before the run:

- cbd4016 Tyres squeak now and then on paving: low groans, squeals and chirps, never the same pitch twice (#517)
- c3781ad Round borderless buttons and choices everywhere: garage cards, menu row, options, lap times, city map, controller setup (#516)
- d0b215b Reverse: a slipping clutch at up to the drop revs, so it no longer bogs (#515)
- 09c4119 Inward steering is the default; ?inward=0 turns it off (#514)
- b78e65b Smoother grass and dirt tyre marks: pressed grass, soil tear that grows with the slide (#513)
- f9adbef A touch of the slipping clutch on the 22B (0.15) and a bit more on the 200 Avant (0.3) (#512)
- 3d255a6 ?inward=1: ceiling halfway between Martin's second and third drawings (#511)
- 655f93b ?inward=1: Martin's third ceiling drawing, and the wheels stay on the line (#510)
- b573fc6 Manual starts by default: clutch drop for every car with an engine, slipping clutch on the F40 (#509)
- 561612e ?inward=1: Martin's second ceiling drawing, and wheels come back twice as fast (#508)
- cb4b3de ?inward=1: inward lock follows Martin's drawn ceiling (full to 60 km/h, easing to 1.5 deg at 170) (#507)
- 7f57c01 ?launch=1&slip=1: a turbo engine is held where its boost is full (F40 4300 rpm) (#506)
- 29d2e9b ?slip=1 with ?launch=1: floored in first the clutch keeps slipping at the drop revs (trial) (#505)
- 6b31cee ?inward=1: judge countersteering by the rotation, not the slide angle (#504)
- ceeefc5 Tyre marks on every ground: hand-laid paving and cobbles, grass, gravel, mud onto tarmac (#503)
- cb46703 TOREPOOD poster on both faces, on the Emajõe shelter, and clickable after a crash (#502)
- ea4b1ac ?launch=1: every car with an engine pulls away like a manual, clutch dropped at a third of the redline (trial) (#501)
- 7a2bc1c ?inward=1: wheels wound in past the grip lock come back quickly when let go (#500)
- d95cec7 ?launch=1: the F40 pulls away like a manual from idle, no torque converter (trial) (#499)
- 65ee879 A touch of ABS (0.2) for the 190E, CR-V, Enyaq and bZ4X: every car now has some (#498)
- 207affb A touch of ABS (0.2) for the F40, M3 and Carrera GT (#497)
- ad82d1f ?inward=1: a held key turns the wheels in past the speed's grip lock (trial) (#496)
- 3fad1d4 Race grid: 4WD cars rev on the limiter with the clutch in, clutch drop at the lights (#495)
- d6cf243 Vallikraavi: take away the parked BMW estate by the bins (racing line) (#494)
- 1bd2767 Wheelspin howl a touch louder (gain 0.4 -> 0.55, about +3 dB) (#493)
- ab6a4ac /stats: Online now list (#492)
- d38f81c Veski 20 picket fence breaks; light wood-snap sound for it and the Lai corner fence (#491)
- 3b7908b Turn-in give-way is the default steering; ?turnin=normal brings back the old (#490)
- 2ed7a26 Bus stops: clickable TOREPOOD poster (Yaga shop) on every shelter (#489)
- e1e6511 /stats: online race stats (#488)
- 20b286f Phones: race results list no longer covers the minimap (#487)
- 8c10d4d iPhone Chrome: GAS and top buttons back on screen; standings wait for the lights; round lap timer and buttons (#486)
- bd0444a Race: the last racer left in gets END RACE, not a restart into a race of one (#485)
- 901c35c Phone race HUD: place + time top centre, standings over the gas pedal; borderless lap timer and top buttons; START HOTLAP text (#484)
- de39124 Race votes: two or more votes may start when a driver leaves; a lone vote asks START NOW (#483)
- 5774646 Race: Esc on the TO RACE START screen opts out (#482)
- 9a450cd Race votes: a race starts only when somebody votes, never because drivers left (#481)
- b2e982c Race: join late, from the grid or during the race, with a start of your own (#480)
- 6a3c0ff Phone HUD as Martin drew it: race button right under the top buttons, lap timer top centre, rev counter bottom left (#479)
- 365a28b ?turnin=high: wheels held into a slide give way to the driver gradually (trial) (#478)
- 826d076 Narva mnt road paint: double solid centre line from Jaama to Peetri (#477)
- 9c24c76 Donut helper off for every car by default; ?donut=1 brings it back (#476)
- 15ce8bb Race: restart vote opens for everyone at the lights; gaps never read +- (#475)
- e2e404a Narva mnt map-load stall: freed ground in the work queue, Jänese 1 too (#474)
- 1aeccc5 Narva mnt kaardista batch 7: Peetri kirik to Raadi Maxima (#473)
- aded94d Upshift blow-off: different every change, valve opens a moment late (#472)
- 07f02ab ?donut=0 switches the donut helper off to feel the bare tyres (#471)
- 570747a Blow-off on turbo upshifts, in the gap before the gear bites (#470)
- c436531 Narva mnt kaardista batch 6: Narva 86 to 149 up towards Peetri (#469)
- 90407f8 Narva mnt kaardista batch 5: Narva 89 to 107 and the Jüri church (#468)

## 2026-11-24 (main 5fb3c99, run 01:19 UTC)

Every figure within budget.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 80 | 230 | OK |
| Phone graphics card at DRIVE | 187 | 250 | OK |
| Phone JS heap at DRIVE | 242 | 420 | OK |
| Phone total at DRIVE | 509 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 611 | 740 | OK |
| Phone graphics card peak in a map jump | 188 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 204 | 250 | OK |
| Phone total after 2 km through the centre | 755 | 870 | OK |
| Phone graphics card peak through the centre | 381 | 445 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 330 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 541 | 760 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 75 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.07 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 6.7 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 76 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 84 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.08 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.5 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 95 | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 53 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 128 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 36 | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 14 | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 30 | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 3 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 34 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 9 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 20 | - | not judged |

Against the 23 Nov run 2: phone total at DRIVE 593 -> 509 MB (heap 267 -> 242, canvases 139 -> 80), centre total 834 -> 755. Grew by over 10 % (all short-hitch timings, which vary run to run): phone drive longest busy 46 -> 84 ms (data.js sector load and garbage collection), desktop drive longest 66 -> 75 ms, lap over 25 ms 3 -> 6 and over 33 ms 1 -> 3, lap longest 40 -> 53 ms (garbage collection). The 23 Nov 20:52 UTC run on 9b233b3 had lap 4 / 2 / 66 ms, so tonight sits in that range. Raadi stage (first time in this log): finished, 3 stretches over 25 ms, longest 34 ms, 24 MP sent.

Commits merged to main in the 24 h before the run:

- 5fb3c99 Raadi: tape is the border, finish tape, start beeps, heavier rounded bales, a stone (#599)
- ae53dd7 Positions in bundles: one message per player 10x/s, far cars less often (#598)
- eb0b15a Show the lap time with the lap record tag in the online list and over the car (#597)
- 41881f8 Spectating: everyone sees WATCHED · N by a watched player's name (#596)
- 2c2d14a Tyres: no "Tyres changed to" note in the garage (#595)
- 25cb7bb Spectating stays anonymous: (watching) without a name, BEING WATCHED · N, WATCHING on your own line (#594)
- d319beb Thumbs up between players: a neon sign in the receiver's back window (#593)
- d6aec63 Spectator mode (desktop): click a player in the online list or their minimap arrow to follow their car (#592)
- 6b264e0 Many players online: far cars as one-draw blocks, names over the nearest few within 150 m, position 3x/s with nobody near (#591)
- 7ea61fb Quieter tyre squeal on electric cars (6 dB down) (#590)
- f3723d8 Race: fewer votes needed to start a race with many on the map (5 up to 15 drivers, 6/7/8 above) (#589)
- d5f291c Lap times: YOUR BEST column per car on Toomemägi and Raadi (#588)
- 6e1af93 Options: notification sounds on/off; tyre squeal and grass marks choices removed (#587)
- ee6ec91 Late join: straight to the lights, JOINING THE RACE, placed by the race's clock (#586)
- a6c262a Start screen: circuit choice becomes big tiles on a taller phone (#585)
- 53b5e31 Start screen on a taller phone: circuit pills, cards and DRIVE row grow with the free height (#584)
- 5a83a41 Options: a tap or click outside the open panel closes it, and does nothing else (#583)
- 7134d93 Phones: race standings one pedal wide, place, name and gap only, whole rows (#582)
- 3be0704 Tyres: every way the game puts the car at a circuit fits its tyres (#581)
- 135bc40 Tyres: picking a circuit on the start screen fits its tyres too (#580)
- 510e3e5 Name tags over other players: plain lap-record line, whole tag raised off the racing line (#579)
- eb9e563 Perf check: a full run of the Raadi rally stage, judged for short hitches like the lap (#578)
- f646f16 Raadi: stones in size brackets, rounder second corner, fainter tracks, bale and tape moves (#577)
- dba1f75 Bus: raise the chase camera so the road shows over the roof (#576)
- 3484848 Grass marks C made even: one steady lit rut, no torn patches or clods on grass (#575)
- c4154eb Vallikraavi bend: straight iron fence along Martin's red line, none before the corner (#574)
- b4c80cd Raadi park stones the cars feel by their shape (#573)
- 9d28aa8 Grass and earth tyre marks C to compare: real ruts lit by the sun (?grassmarks=c, K cycles A/B/C) (#572)
- 2e168c0 Raadi stage: straight fence at the last corner, rounded glow in tight corners, first bale further in (#571)
- cc09cb2 Soinaste: Rehetare tee 1 and the halls on Rehepapi tee, Rattasepa tee 5 and Rehepapi tee 4 (kaardista batches 1 and 2) (#570)
- 8ea3a5c Raadi manor: the cream wall, the gatehouse and its portico, the TARTU VALD letters (kaardista batch 3) (#569)
- 175e10d Raadi stage: start tape may be broken, joined tape, overshoot and missed bale judged later (#568)
- 93f6671 Kaupmehe flats and the Coop by road 95, as seen from the road and the Raadi stage (kaardista batch 2) (#567)
- 98c07af ERM: drive under the canopy, up the plates onto the roof and off any edge (kaardista batch 1) (#566)
- 4bbc77a Raadi bales: a full-on hit costs more speed, brushes and half hits stay cheap (#565)
- dd9c53f Aovere: the cars parked on Aasa tee are BMWs (#564)
- 373176f Raadi stage: tape on sticks where the penalties begin, borders as drawn, one penalty text (#563)
- f1b272f Aovere: road paint at the Haava junction (#562)
- 1823f68 Fuel price boards: Estonian pump prices of 23 Nov 2026 (#561)
- c801478 Aovere: Tõumesila bee farm on Kiigi tee (kaardista batch 4) (#560)
- 041e649 Aovere: the farms round the Haava junction (kaardista batch 3) (#559)
- 273331b Pootsmani 12 built by hand from Street View (#557)
- 061a111 Raadi stage in neon orange on both maps, orange Raadi icon in the lap times (#558)
- 7a6f2b0 Aovere: the Haava junction and Olerex (kaardista batch 2) (#556)
- 05f3775 Raadi stage times kept on the server: records, board and track card (#555)
- e0bf297 Aovere: the three houses on Aasa tee by the Haava junction (kaardista batch 1) (#554)
- 93689e8 Raadi park: young trees, 369 stones and wider gravel from the air photo; stage time comes down away from the park (#553)
- 0dca89a No FULL button on iPhone (Martin): the Home Screen hint goes; Android and computers keep it (#552)
- ebe1a7c Start screen: phone layout fixed, larger track cards with the lapping dot; Raadi: bales off the gravel, track buttons under the top bar on phones, two start bulbs (#551)
- b312bb8 Tyres: defaults only from the in-game circuit buttons, and a "Tyres changed to" note (#550)

## 2026-11-25 (main aff05bb, run 01:19 UTC)

Every figure within budget.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 126 | 230 | OK |
| Phone graphics card at DRIVE | 189 | 250 | OK |
| Phone JS heap at DRIVE | 250 | 420 | OK |
| Phone total at DRIVE | 565 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 616 | 740 | OK |
| Phone graphics card peak in a map jump | 223 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 206 | 250 | OK |
| Phone total after 2 km through the centre | 843 | 870 | OK |
| Phone graphics card peak through the centre | 428 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 460 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 196 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 355 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 507 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 125 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 327 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 546 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1555 | 3200 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 55 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.22 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 72 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 96 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.27 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.8 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 68 | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 77 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 133 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 22 | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 13 | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 24 | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 3 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 39 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 10 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 32 | - | not judged |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 4 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 8.6 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.71 | - | not judged |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | - | not judged |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 5.6 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 1 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |

Against the 24 Nov run: phone total at DRIVE 509 -> 565 MB (canvases 80 -> 126), centre total 755 -> 843 of 870 (card peak 381 -> 428 of 445), map jump card peak 188 -> 223. The same memory figures were already measured on ce140a6 (24 Nov 22:52 UTC, a thread's run), so the growth came in during the day on 24 Nov, not from tonight's last commits; the centre total has under 30 MB of room left. Short-hitch timings that grew by over 10 % (they vary run to run): desktop time over 50 ms 0.07 -> 0.22 s, phone drive longest 84 -> 96 ms and time over 50 ms 0.08 -> 0.27 s, lap longest 53 -> 77 ms, stage longest 34 -> 39 ms. Raadi stage finished, 3 over 25 ms; phone at the Raadi stage 460 MB. 60 online: 4 over 5 ms, most 8.6 ms; race of 30: 3, most 5.6 ms.

Commits merged to main in the 24 h before the run:

- aff05bb Raadi stage: more than 100 m the wrong way cancels the run (#680)
- e2ff931 Invisible post at the end of the Vallikraavi fence: free the field where moved or cleared map trees stood (#679)
- 1723ac8 Stand-ins: each car its own shape and colour, measured from its model (#678)
- 9002f14 Phone race HUD: standings 5 rows at most, race button one place further right with the names under it (#677)
- 588254a Phone freezes at DRIVE: shaders first used ahead of drawing, Raadi finish fix (#676)
- 3566ea1 Replays: accept a lap with an R hop; keep refused replays with the reason (#675)
- 5a7afd1 iPhone: the page can no longer be dragged sideways, and a page laid out wider than the screen is fitted again (#674)
- 9a5c555 WINNER pill in HOTLAP's pink-violet, not gold (#673)
- 8b8bd5a Phone online list: colour dot at the right end of the name, thumb stays in front (#672)
- 48fca4c WINNER over a race winner's name instead of HOTLAP (#671)
- b5af10c Phone online list lined up on the right, with the top buttons' right edge (#670)
- e5342d0 Stats: dead pages and freeze details folded into one line each, open on a tap (#669)
- 71b0e62 Toomemägi gates 50 m wide, one missed gate forgiven; remove the 42 cheated laps (#668)
- 60af289 Toomemägi lap: wrong way over 100 m cancels, checkpoints within 14 m (#667)
- c0590ac Toomemägi lap: hidden gates every 50 m, in order (closes Kroonuaia and Lai short cuts) (#666)
- 28ada99 Phone HUD: online list beside the race button, race line and standings between minimap and lap timer (#665)
- 9c9b7c1 Phones: the race list stays small until 5 s after you cross the line, then the full results (#664)
- 9812e79 Race not in: the button and chip show the race that is on, live; last race only when none is on (#663)
- bff90e3 Street label: real street names where the map names a state road by its route (#662)
- e317469 Race results: the car raced in, not one taken after the finish (#661)
- bc03e23 Stand-in cars: solid sides; car name tags keep off the HUD (#660)
- deca297 Phones: the 3 built car kinds follow what is driven most (in a race, the racers) (#659)
- 667e946 A pack of cars: nearest 10 whole, 4 with shadows; stand-ins look like cars; terrain lighter far away (#658)
- 7d9bbad Stats: what each freeze of 1 s or more had going on, on /stats and its map (#657)
- b28e135 Lap record replays: each car's record lap kept as movement and watched from the LAP TIMES board (#656)
- 61d2462 Start: free spots up Vanemuise and in the theatre park bays when the start is busy (#655)
- ecaa953 Race list: a racer's name follows their car on desktop, as in the online list (#654)
- 5d4db57 Thumbs up: click or tap a small thumb to see who gave it (#653)
- 36d36fb Stats: visits hour by hour on the 24 h tab, script errors moved to /stats-errors (#652)
- 6dc2e8d Race: other racers' name tags show their place (P3) instead of HOTLAP, a bit larger (#651)
- e30a830 Race button: RACE FINISHED once the winner is over the line (#650)
- ddda035 City map players list: narrower, slim neon scrollbar (#649)
- 35bd3e6 Race of 30: ghost car shaders made ready a piece a frame, race list written in parts (#648)
- e6eef02 Many players online: no hitch when people come, go or vote (#647)
- fba1208 Race: ends when all are through, standings and race clock stay up after you finish (#646)
- 4203de5 Stats: online demand, players turned away by SERVER FULL, peaks and averages (#645)
- 839f8bd Desktop online list: keep +N MORE over the scrolling names (#644)
- 8128dc6 Stats: count everyone online, not just the 60 names listed (#643)
- b839293 Online list on desktop: every name listed, mouse wheel scrolls it, no scrollbar (#642)
- d6284d7 Online cap counts real players, frees idle garage places when full (#641)
- 5fae5e3 Spectating: thumbs up button at the right end of the WATCHING pill (#640)
- 5a37b41 Log clues when a page dies on screen, shown on /stats (#639)
- ba3e9d9 Hotlap: NEW PERSONAL BEST banner, split labels ME and BEST (#638)
- 0de5724 Hotlap splits: delta to your best and to the car's lap record side by side (#637)
- dbaae8c Perf check: a phone's memory along the Raadi rally stage (#636)
- 44b6f4b Thumbs up: small thumbs on the back window a touch bigger (#635)
- 21020d3 Tyre marks on the ERM roof and bridge decks look like tarmac, not the grass below (#634)
- 92485a5 Other cars glide evenly up close (sender time stamps, curved paths) (#633)
- 1cd7395 Race: spectators can vote to start and join a race (#632)
- 886d115 Raadi start circle: gravel tyres on the jump, column warmed through the work queue (#631)

## 2026-11-26 (main 142e57c, run 01:18 UTC)

Every figure within budget. The run was alone on the machine (other work took 0.04 of its 4 processor cores on average).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 93 | 230 | OK |
| Phone graphics card at DRIVE | 189 | 250 | OK |
| Phone JS heap at DRIVE | 252 | 420 | OK |
| Phone total at DRIVE | 534 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 571 | 740 | OK |
| Phone graphics card peak in a map jump | 218 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 206 | 250 | OK |
| Phone total after 2 km through the centre | 788 | 870 | OK |
| Phone graphics card peak through the centre | 421 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 441 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 196 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 357 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 507 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 125 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 327 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 560 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1502 | 3200 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 52 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.1 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 6.3 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 52 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 72 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.07 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 5.8 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 56 | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 50 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 5 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.72 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 14 | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 3 | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 24 | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 5 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 12 | - | not judged |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 5 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 10.3 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.49 | - | not judged |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | - | not judged |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 1 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 10 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.03 | - | not judged |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | - | not judged |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.04 | - | not judged |

Against the 25 Nov run: phone total at DRIVE 565 -> 534 MB (canvases 126 -> 93), peak after DRIVE 616 -> 571, centre total 843 -> 788 of 870 (card peak 428 -> 421 of 445), phone at the Raadi stage 460 -> 441. Figures that grew by over 10 % (the timing ones vary run to run): lap over 25 ms 4 -> 5 of 8, lap frames that sent over 1.1 megapixels 1 -> 5 of 10 and most in a frame 1.39 -> 1.72 of 2; 60 online over 5 ms 4 -> 5 of 10 and most 8.6 -> 10.3 of 12 ms; race of 30 most 5.6 -> 10 of 12 ms (times over 5 ms 3 -> 1); phone shaders first used inside a frame after DRIVE 1 -> 4 of 5, most in one frame 1 -> 2 of 2 (at its budget). Longest busy stretches fell: desktop drive 55 -> 52 ms, phone drive 96 -> 72, lap 77 -> 50, stage 39 -> 28. Raadi stage finished, 1 over 25 ms. New since the last run: new kinds of car in a crowd of 60 (0 frames over 3 MB of model, budget 1; most 2.03 MB) and the note of other work on the machine (#707, #730).

Commits merged to main in the 24 h before the run:

- 142e57c Rocket kickflip: fewer small bursts, long burns, pauses in the turn, more cloud at landing (#742)
- 967ec3d Stats: the Devices card also shows time spent driving per device (#741)
- 24080e3 Electric cars: regen blends in over a moment, the Rocket regenerates too, a pastel green on the dial (#740)
- 7dfcac9 Rocket: fan dust on loose ground, a fan switch, 250 kg more (#739)
- 2183995 Tyre smoke is back for every car (broken since #702) (#738)
- 1a9a520 Rocket: the kickflip fights for balance all the way (#737)
- acbefc2 Electric cars: the dial is a power meter in kW, lifting off regenerates as the real cars do (#736)
- 152fbfa Rocket: BOOST's push follows the tank (the real gas budget) (#734)
- 6e7f9ca Perf check: say when the machine was busy with other work during the run (#730)
- 56f0dda Tasku TOREPOOD banner: stand it off the glass so iPhones don't cut it into strips (#735)
- 057a896 Phones: LIVE RACE on its own line above the race text, away from JOIN RACE (#733)
- 05b6833 iPhone Chrome: also refit a page drawn zoomed (the garage cut on the right on opening, 25 Nov) (#732)
- c6c7fff Phones: tyre switcher at the dial's top left, the Rocket's BOOST by the left thumb and FLIP by the right (#731)
- 76450e0 Rocket: tail jets shut in a jump, suction fans heard and shown (#728)
- 517eb69 Idle cars: old pages put off the map by the server, a shoved car no longer counts as driven, racers judged after the lights (#727)
- 0636045 Steam Controller: read directly in Chrome and Edge, back grips as BOOST and FLIP (#726)
- c3063b8 Rocket: kickflip roll overshoots and hunts for level, BOOST roars for as long as it is held (#725)
- e90b4c6 Ko-fi panel: no light strip on the left, page edge to edge again (#724)
- 651eda1 Ko-fi Support button live for everyone, taller panel without a visible scrollbar (#723)
- 2c7a2ed Ko-fi: Support joins the row under the cars, row lined up with the car columns (only ?off=100) (#722)
- 29946d2 Start lane: a car just put on the start passes through the others up to the line (#721)
- fb1321f Rocket: 2 s reload in offline mode (?off=100) (#720)
- 99f2325 Idle cars on the map go back to the garage after 2 min, with a 15 s countdown (#719)
- ae3126f Ghost cars: a see-through car no longer patchy on desktops, and lighter to draw (#718)
- 69228a0 Tesla Roadster Rocket: thrusters, BOOST and the kickflip (hidden, only with ?off=100) (#702)
- 608bf96 Ko-fi: SUPPORT LINNARING on top, button above the EVERYDAY column, Apple Pay line removed (#717)
- d472966 Ko-fi button lines up with the EVERYDAY column, still ?off=100 only (#716)
- 7ec839a Garage key hints: R back to last spot, N sound left out (#715)
- 7c15556 Ko-fi button: SUPPORT LINNARING, still ?off=100 only (#714)
- 69bdb3c Ko-fi button: arrow down instead of ↗, still ?off=100 only (#713)
- 1491062 Ko-fi panel: "Apple Pay? Open on ko-fi.com" line on Apple browsers, still ?off=100 only (#712)
- 8efe2ae Ko-fi: button turns into the panel in place, lilac tint, still ?off=100 only (#711)
- 34353ec Ko-fi button opens the donation panel inside the game, still ?off=100 only (#710)
- d55adbb Ko-fi link dressed like DRIVE, TOETA LINNARINGI big below, still ?off=100 only (#709)
- 6b3ada6 Ko-fi link: one look, label and coin tree on the sunset fill, still ?off=100 only (#708)
- c801fdd Garage: Ko-fi link "Ega token puu otsas kasva", hidden behind ?off=100 for testing (#706)
- 9469634 Online stutters: other players' cars go to the graphics card ahead in small steps; the game counts its own short hitches (#707)
- 4d3f7fe Tasku: big clickable TOREPOOD banner on the corner (#705)
- 36be8f7 Surge safety: far back in the queue ask once a minute; board, online list and lap tickets kept off the lobby (#704)
- 9b17366 Kaubamaja: TOREPOOD poster in place of the red SUUR banner (#703)
- 6e98915 Own number plate: typed in the garage on a computer, on your car for everyone (#701)
- 65ec0b0 /stats Online now: "and 24 more" opens the whole list; each player shows where they are (background tab, Raadi stage, watching) (#700)
- 843d7ea Name filter: debiilik and raisk/rsk are allowed (#699)
- 6a72b89 Server full: a queue. Waiters get in first come first, see their place; /stats says where the non-drivers are (#698)
- d5ff6f5 Name filter: common swearing in Estonian, English and Russian too (#697)
- 48ba82c Online cap: idle garage players give up their place from 90 % of the cap (90 of 100), not only when full (#696)
- b858033 Security: believable lap floors, new bests wait for their replay, lap caps, race finish on server clock, stealth use on /stats (#695)
- 4db30dc Server: per-address API limit before the Durable Objects, change-message budget per socket, /api closed on workers.dev (#694)
- 9b31272 Server full: garage/menu/other-tab players give up their place after 30 s (was 2 min), told KICKED FOR INACTIVITY (#693)
- 3ef6b13 Online cap: a dropped or reloaded page gets its own place back at SERVER FULL; a released socket holds no place (#692)
- 843b48f Phone start screen: circuits fill the spare room above the cars, desktop details as height allows (#691)
- b34c3a3 Gravel tyres: bring off-road grip back up 1 % (#690)
- 9b5976c Raadi start stretch: +2 s once half the car is past the left tape (#689)
- ebab236 Name box: one pink blink for a refused name (#688)
- ec9c2a4 Name box refuses a racist-slur name: blinks twice, no message (#687)
- 084dee6 Big map online list: a second click on the same name watches that player (desktop) (#686)
- 4f7cf04 Gravel tyres: 2 % less grip on gravel, dirt and grass (#685)
- eeb847f Keep racist slurs out of driver names, silently (#684)
- 4bc853c More vaporwave words for new player names, one shared pool (#683)
- 0b47aef Raadi: BACK TO STAGE START more see-through and gone after 6 s, fading out (#682)
- 6af963a Phones: race button on the left under the race line, the right side all the online list's (#681)

## 2026-11-27 (main 6c18547, runs 01:2x and 01:5x UTC)

One figure OVER on both runs: phone total after 2 km through the centre (912, then 902 of 870). Not caused by a commit: the same phone pass alone on older commits read the same on this machine (142e57c, which read 788 in last night's run, now 886; c3e0cfb 863 and 904; 21cb008 871; main 887 and 895). The race of 30 was over on the first run only (27 of 10, then 4): noise. Machine: other work 0.15 of 4 cores, not busy.

Table from the second run (`--force`, alone); first run in brackets where it differed.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 129 (127) | 230 | OK |
| Phone graphics card at DRIVE | 189 | 250 | OK |
| Phone JS heap at DRIVE | 254 | 420 | OK |
| Phone total at DRIVE | 572 (570) | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 626 (623) | 740 | OK |
| Phone graphics card peak in a map jump | 223 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 206 | 250 | OK |
| Phone total after 2 km through the centre | 902 (912) | 870 | OVER |
| Phone graphics card peak through the centre | 431 (430) | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 459 (470) | 560 | OK |
| Phone graphics card peak at the Raadi stage | 196 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 354 (357) | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 506 (507) | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 137 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 346 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 287 (286) | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1345 (1338) | 3200 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 66 (41) | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.07 (0) | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.2 (7.4) | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 69 (72) | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 56 (68) | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.11 (0.07) | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.6 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 81 (73) | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 52 (50) | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 (1) | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 144 (141) | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 (4) | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.76 (1.62) | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 30 (31) | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 8 (10) | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 22 (35) | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 2 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 2 (1) | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 48 (43) | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 1 (0) | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 (23) | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 9 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 47 (20) | - | not judged |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 1 (2) | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 5.2 (6.1) | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.55 (0.53) | - | not judged |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 (1) | - | not judged |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 4 (27) | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 9.6 (8.6) | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.03 | - | not judged |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | - | not judged |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 5 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.15 | - | not judged |

Against the 2026-11-26 run: phone total at DRIVE 534 -> 572 (canvases 93 -> 129), through the centre 788 -> 902, at the Raadi stage 441 -> 459. The canvas growth reads on last night's commit too, so it is this machine or something the page fetches, not the code. Timing figures over 10 % up (desktop longest busy 52 -> 66 ms, stage longest busy 28 -> 48 ms, lap busy over 16 ms 14 -> 30) are inside budget and match the slightly busier machine (0.15 cores, was 0.04).

Boards: 26 records, 5067 laps compared, 1 worth a look: toomemagi cgt 2:32.53 siuru (lap 5401, 26 Nov), part 1 in 24.5 s against the best of 70 others in that car 25.7 s. Server refused: race finish 48, car 2.

Commits merged in the last 24 h:

- 6c18547 Winbaum.ee cabin advert left of LAP START, only with ?winbaum=1 (#840)
- 6eeef93 Ford Focus RS WRC 03, hidden behind ?off=100: researched specs, anti-lag, and a bonnet that pops at 50 km/h hits and flies off over 100 (#839)
- dbaba7b One game tab online at a time: "You're playing in another tab · Continue here" (#837)
- 21cb008 Races: a minute after the winner, a racer making no progress round the lap is out (#838)
- 001f364 AUTO graphics: the sharpest rungs (2x) only while the graphics card stays well under its limit (#836)
- c3e0cfb Majoraadi: bales and barriers stand on the ground after a start from far away (#833)
- f5c98e6 Majoraadi loads the whole stage behind GETTING READY; the hitch line counts dropped frames on an uneven frame rate (#835)
- 017a6bd Race: a deploy mid-race no longer ends the race (#834)
- 9f417ab Majoraadi start: a filled circle on the ground instead of the column while on the start (#832)
- 13d7bcd LAP TIMES: each circuit's record over all cars beside its name, with driver and car (#831)
- d2cf801 Online list: names A to Z read from the top down, capitals or not (#830)
- aaca6b3 Majoraadi runners: the pill's count and its list hold steady for far-away cars (#829)
- a81ba02 /stats: Majoraadi runners at the top of Online now, in orange (#828)
- 35abd0f Watching a car: the track pills stay, with the Majoraadi runners under theirs (#827)
- 0554e8e Desktop: players on a Majoraadi run listed under the MAJORAADI pill (#826)
- a00bb72 Majoraadi pill: how many are on a timed stage run, in brackets (#825)
- da8e9f6 Stand-in cars go see-through like the whole cars when passing through ours (#824)
- 28cb420 Majoraadi open to everyone: test times deleted, stage counts on /stats (#817)
- 5a6da39 Race results: a scroll by hand stays 30 s, then back to your row; phones can scroll the results (#823)
- 47fcbe4 A second window of the game is no crash; Majoraadi waits for its stage before the lights (#821)
- 5935daa Race list: a checkered flag and a gold time for racers through the line (#822)
- fd0defe Track buttons: each circuit's outline before its name (#820)
- 5ec5ad7 Hitch line: say what the screen runs at, and count pictures shown a refresh late on a fast screen (#819)
- 9ba0da9 Hitch account: a frame rate that hops all the time is an uneven frame rate, not thousands of hitches (#818)
- ad22d41 Majoraadi finish flames start on screen out of the last corner (#816)
- 7db5215 Races: a racer standing still for a minute is out, so the race ends when the rest are through (#815)
- dbea606 Majoraadi: the race button's letters at full size on a stage run (#814)
- 2153ab2 Majoraadi flames sit lower and keep their shape (#813)
- 6902967 Lap replays: a slider to any moment of the lap, a still frame while it is held (#812)
- 0dfcca4 Racers' places over their cars for everyone, not only for those in the race (#811)
- 10c296c Enyaq and bZ4X: the fifth fades out from 20 to 70 km/h (was 50 to 120) (#810)
- 41431d5 Side views: 4 m out, in toward the car for a house or tall wall, then up; low things pass (#809)
- 5c71f44 Race results: a thumbs up right after each driver's name (#808)
- 4236ba2 Handbrake on every 4WD car works like a WRC car's: rears lock, the fronts stay driven (#807)
- badedcf Majoraadi: black flame gantries at the start and finish, fireball flames (#806)
- 8fa774d Bus shelter glass bursts when a car lands on the roof, at any speed; the frame stays as it was (#805)
- 95416c2 Lap times: each car's five best drivers, of all time and of today, and your place after your best (#804)
- 104641c Enyaq and bZ4X: a second whine a fifth over the plain one, fading out from 50 to 120 km/h (#803)
- 78a7243 Land on vehicles and bus shelters: the bus roof, parked and other players' cars, shelter roofs (#802)
- c72859c Enyaq and bZ4X: back to the original whine alone (#801)
- 3e55ed4 Raadi skid marks: none on the grass, and gone within 3 m of the gravel starting (#800)
- da3b841 Idle: 20 minutes standing on the map, then 20 more in the garage before going offline (#799)
- a525d22 Enyaq and bZ4X: the two motors tuned to the plain whine, one chord at every speed (#798)
- 4a1975d Options panel: a small gap between options in the same section (#797)
- 8250aef Raadi skid marks: a quicker fade on the first corner's gravel (#796)
- e286400 Raadi skid marks: on the start stretch's gravel too, and on into the first corner (#795)
- 7f99981 Enyaq and bZ4X: the plain whine is back, and the two motors go with it at 0.7 of its loudness (#794)
- 355b475 Options panel in the order Sound, Graphics, Controls (#793)
- 6db6d8f Take the sharpness trim and the "picture held back" count out again (#792)
- c3f9850 Thumbs up: one player to the same player at most 3 a day, judged by the server (#791)
- b3406b3 No "km/h" under the speed on any electric car's tach; the kW stands in its place (#790)
- 37e8764 Idle with room: still a 20 minute limit, and a page with nobody there for 20 minutes goes offline (#789)
- 5d2651b Roofs a car can land on and drive over, treetops to fly through, R back onto the roof (#788)
- 8840099 Raadi finish arch a touch lower, its opening filled with the finish glow (#787)
- c546485 Raadi before launch: the garage ends a run, gravel judged as gravel, the stage for spectators, top ten checked (#786)
- 830a777 Side views: 2 m out from the car with a wide lens, rising only where a house is nearer (#785)
- 8b4cd48 Raadi: the start column bluish cyan and kept faintly through a run, arches over the start and the finish (#784)
- dcf9326 Raadi and the race side by side: four small conflicts closed (#783)
- 5148786 The Raadi stage is called Majoraadi wherever the player reads its name (#782)
- 45d6259 Side views of the car on keys 5 and 6 (#781)
- 89d168b Raadi line, second pass: skid marks on the tarmac start, the finish road as gravel, six apexes rounded (#780)
- 2b17d80 Rocket: the server judges its BOOST and tank, refuses a kickflip in a lap, and its stage start holds (#779)
- e1c9279 A slow car tips over an edge nose first; bridge railings hold a car nosed against them (#778)
- a2d1c37 Wall crash: back on its wheels 70 times in 100, a side to balance on, the roof put back after 1 s, and 5 s on a timed lap (#777)
- 6aeb428 Rocket: a kickflip ends at the wheels' first touch, and the car answers from there (#776)
- deafd9b A record's drive is held against where the server saw the car during the lap; the lap clock's short side back to 1.5 s (#775)
- 9f9d661 Rocket: no races, 2100 kg, 389 km/h and 405 with the fans off, no glow round the tach's two buttons (#774)
- bafb80f Idle cars may stand while the server has room: the timeout only over 90 % full, a bus always (#773)
- 5ffa1db Rocket: the hunt for level swings in round U's, the gauges run down as gas goes out, the tach's buttons a touch higher (#772)
- 860e852 Enyaq and bZ4X: two motors heard, one whine for each axle, rising together (#771)
- 19d4840 Board audit: a slow page's 2 s on the lap clock is by design, the note watches the rest of the leeway (#770)
- 6f4c17d Leeway in the server's checks: wider where it costs an honest lap, and a reading of how much of each is used (#769)
- cfeb865 Raadi line log: a run of 60 m is kept (a launch and the first corner, then H) (#768)
- 4e0b9cf A wall is no brake: over 140 km/h and straight at it, the car ends on its roof (#767)
- f33d532 Rocket's desktop tach: BOOST and FLIP just above the fan, gear and tyre row, the speed raised (#766)
- 096da4b The car check in the race, Raadi runs judged again on the server, a nightly look at the boards (#765)
- 0f5f82b Rocket: the motors sound like straight-cut race gears, and their note all but stops rising over 200 km/h (#764)
- 75a3a85 Raadi: the stage's wheel tracks are a worn line made from real runs (first iteration, 7 runs) (#763)
- c91b045 DRIVE: shaders not all waited for inside the click (#762)
- 8d7d24d AUTO graphics keep the pictures even: sharpness is trimmed while pictures keep finishing a screen refresh late (#756)
- 6cdbc90 Rocket: no more 12 s flights over falling ground, a later catch, round buttons in the desktop tach, the weight counts (#761)
- e92e996 Perf check: race of 30 reruns when over, the lower run counts (#760)
- 388331f Races and records by the server's own eyes: it follows each racer round the lap, times record laps, checks positions (#759)
- a42ba3f Raadi: R in a timed run costs 5 s, and the run goes on from the spot the car is put back on (#758)
- a81811d Rocket: the way down ends in one big burn of all four jets; the fans are quieter (#757)
- 182f2d4 Raadi: timed runs write down where the wheels went, for a painted line made from real driving (#755)
- 1404f32 Raadi start: Narva mnt beside the stage gets its street lights, signs, islands, lines and path (#754)
- 2ce9bd8 Raadi bales: a hit presses a hollow into the bale and straw flies out (#747)
- dc75aee Refused replays: the open list no longer says which limit a tuned drive broke (#753)
- 3b4e22a Lap records: a record's drive is held against the car (two tuned Audi 200 records) (#752)
- 0c5458c Rocket jets: soft columns of vapour with wisps and sway, not hard cones (#751)
- 3d6ec3d Garage: the name is picked on the first open only, L and G work in the garage (#750)
- 39348ae Rocket: BOOST and FLIP as glass discs with a ring gauge, FLIP shows x2 or x1, the tank fills in a minute (#749)
- 96620cc Stats: top 10 driver names by time driven online (#748)
- aa79f25 Rocket kickflip, third pass: jets arc with the roll, softer lift-off, slow last metres (#746)
- aac01d5 Raadi bales: heavier (square on 680 to 950 kg, the edges 260 to 340) (#745)
- bed24dd Rocket on phones: FLIP moves right and down, onto BOOST's line (#744)
- 2ba6698 Rocket: the tank fills by itself whenever it is not full (#743)


## 2026-11-28 (main 0c2d010, run 01:19 UTC)

One figure OVER: phone total after 2 km through the centre (883 of 870), lower than last night's 912 and 902. The same container reading as on 26-27 Nov (older commits read 886-904 in that container), not a commit of the last 24 h. Everything else inside. Machine: other work 0.14 of 4 cores, not busy. Run with `--force` (another thread's run at 23:56 UTC was on c0e5d60, before #939).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 130 | 230 | OK |
| Phone graphics card at DRIVE | 192 | 250 | OK |
| Phone JS heap at DRIVE | 262 | 420 | OK |
| Phone total at DRIVE | 584 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 624 | 740 | OK |
| Phone graphics card peak in a map jump | 235 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 209 | 250 | OK |
| Phone total after 2 km through the centre | 883 | 870 | OVER |
| Phone graphics card peak through the centre | 433 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 461 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 199 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 364 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 524 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 137 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 286 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1342 | 3200 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 63 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.12 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 80 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 40 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.3 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 66 | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 142 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 36 | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 22 | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 30 | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 31 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 6 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 26 | - | not judged |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 6 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 6.8 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.63 | - | not judged |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | - | not judged |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 2 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 5.6 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.16 | - | not judged |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | - | not judged |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 2 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.14 | - | not judged |

Against the 2026-11-27 run: phone total at DRIVE 584 (572), through the centre 883 (902), at the Raadi stage 461 (459). Grew over 10 %: desktop drive time in busy stretches over 50 ms 0.07 -> 0.12 s (budget 1.2); phone drive game code p95 6.6 -> 7.3 ms (budget 10); 60 online over 5 ms 1 -> 6 (budget 10), its most 5.2 -> 6.8 ms (budget 12); not judged: lap frames over 16.7 ms 8 -> 22, lap longest game code 22 -> 30 ms, lap busy over 16 ms 30 -> 36, desktop longest frame gap 69 -> 80 ms.

BOARDS: 28 records (28 drives judged against their car), 6165 laps' split times compared. 1 worth a look: a racer used all 5 gaps in positions a race allows. Refused in the last 24 h (of the last 50): speed 1, race finish 15.

Commits on main in the last 24 h (99):

- 0c2d010 Tallinn behind ?tln=1: its own room, the Pirita-Kose lap, and the lap's roads as they are (#939)
- 483aa94 Thumbs up on the Rocket: 10 cm up the rear glass so the name shows (#938)
- 89aec88 Rocket top speeds by state; lighter race list; kerb glow and start column in one pass (#937)
- ab142d2 Board audit: the Rocket's laps judged by its motors alone (#936)
- 3dc1d1c Toomemägi: fast laps' drives kept for a painted racing line and lasting skid marks (#935)
- f0d3cef Rocket: vote then swap car, ON STAGE note, top speed fades in, gentle reverse (#934)
- 6155eef Rocket fans: small changes every few seconds, peaks when the suction goes, softer whir (#933)
- 95f4153 Thumbs up: THUMBS UP FROM <name>, a moment, faint, on the right (#932)
- 037ba15 Watching a player: small mark of what they drive with (#931)
- 5c02b7a Races: a busy page's wandering stamps no longer read as a tuned car (#930)
- 50e3ac3 Thumbs up on the Rocket's rear glass, no longer half hidden (#929)
- 50558a8 Focus WRC: limiter bounces calmer and now and then long, in the sound only (#928)
- 899fe5b Focus WRC 03: the bonnet's underside as on the real car (#927)
- a510b7c Focus WRC: no two bounces off the limiter alike (#926)
- 00d3e21 Tesla Roadster Rocket live for everyone; garage card without Air Ready, two motors (#925)
- 0cad871 Focus WRC garage card: no "on a 34 mm restrictor" (Martin) (#924)
- 994afb3 Rocket: a FLIP from a bend turns on its own axis almost from the start, by less (#923)
- 5846ada Rocket: in a FLIP from a bend the car turns on its own axis while its way straightens (#922)
- aac2696 Rocket: each FLIP shudders a little differently (#921)
- 1cdc997 Rocket: the shudders in a FLIP a touch slower (#920)
- c10e0c4 Rocket: a FLIP's held bend turn fades over 3 s (was 5) (#919)
- f17cf56 Rocket jets: fewer short stubs, the rest a touch longer (#918)
- ae012bd Rocket: a FLIP in a bend holds its turn about 4 s longer, fading out slowly (#917)
- 9c5aa79 Rocket: a FLIP in a bend holds the bend's turn for longer (#916)
- 5115637 Rocket: 7 s of THRUST per tank, two flips kept; server catches short THRUST taps on timed runs (#915)
- d9f2727 Rocket: thrusters work under water, up the river bank and out onto land (#914)
- b17e157 Focus WRC: no ABS at all (abs 0.2 -> 0), as the works cars ran (#913)
- 4c57474 Focus WRC 03: full headlights and a dark engine bay under the bonnet (#912)
- 5bfa9aa Rocket: launch suction back under THRUST, tail push 45 kN for 0.64 s to 100 with rollout (#911)
- 7abce08 Rocket: BOOST is THRUST on screen; THRUST alone does not spin the rear wheels (#910)
- 6fb0905 Rocket wheels: the earlier six black blades back, a touch wider (#909)
- f651fac Rocket: fans at 40 % off paving, gravel lap check measured on gravel, FLIP side step, BOOST 0.6 s with rollout (#908)
- 294d478 Rocket wheels: light silver, five broad spokes narrowing a touch toward the rim (#907)
- f91ef12 Options: KEYBOARD is the first section on desktop (#906)
- 88a0969 Record replays: small mark of what the lap was driven with (#905)
- 0c7e35a Rocket FLIP from a power slide: the nose is lined up from the press, no swing on and back (#904)
- 7be8f62 Rocket's lap check: judged at its full weight with 8 % leeway on grip and brakes, 15 % on its motors (#903)
- 82c24cd Rocket: bigger wheels on thin tyres filling the arches, rear window notches filled (#902)
- f9bfc68 Toomemägi lap: no notice at a wall crash, the +5 s stays on the lap (#901)
- 4df5651 4WD hairpin pivot eases in: gentler start with the revs low (#900)
- b224a12 Rocket: a FLIP in a bend keeps its turn: the path bends with the nose; no rollout words on the 0-100 toast (#899)
- 557f442 4WD hairpin pivot: handbrake + full lock + floored at a crawl swings the nose round quickly (#898)
- a8c568f Rocket: rear-driven again with launch suction (1.9 s, 1.7 s with rollout), rollout on its 0-100 stopwatch (#897)
- 9de0e1e Focus bonnet: a fresh one after the garage and every move but R (#896)
- 36bbe0e Focus WRC: idle 1800 rpm in the physics too, not only in the sound (#895)
- 54258e4 Rocket: a small front motor that pulls only while straight, 0-100 in 1.7 s on the motors (#894)
- 580e36e Rocket body: A pillar slat, clean side glass edges, black rear window, skirts joined, even rear fan panels (#893)
- a68db9a Focus WRC: a tenth more grip and traction on gravel, dirt and grass (looseGrip 1.1) (#892)
- 03fb4d6 Rocket: no BOOST on a timed lap or the Majoraadi stage; the server judges its runs by the motors alone (#891)
- d0d681f Edge tipping: a deeper nose dive at middle speeds (Martin at 70 km/h: should dive more) (#890)
- eda9e08 Focus WRC: sound matched to Martin's Goodwood recording (high rough idle, open pipe, fewer bigger bangs) (#889)
- 98c5483 Focus WRC 03: no light diagonal in the rear side windows (#888)
- 2a23605 Rocket: traction control 70% up to 90 km/h, rising to 90% by 120 (#887)
- 7059e5e Focus WRC: anti-lag bangs, rattle and flames on every lift; a fuller, freer engine note (#886)
- f1cc7bc Edge tipping: a small nose dip at every speed, no cut-off above 55 km/h (#885)
- c93d10a Roadster Rocket: light traction control on straights too (#884)
- b5e465f Focus WRC: a short rally 1st and closing steps (1st tops out at 63 km/h, was 80) (#883)
- c5ed236 Roadster Rocket: FLIP in a bend carries the turn on, then lines up with the travel (#882)
- e61f769 Roadster Rocket: the NO FLIP note just above the rev counter, in the dark-pill style (#881)
- f4df5f4 Focus WRC 03: Martin's notes on the scan (clean white, glass, tail lamps, roof, white wheels) (#880)
- d591681 Roadster Rocket: rear-wheel drive with a light traction control in bends (#879)
- d4b3586 Raekoja plats: the Christmas tree (#878)
- 2dbfdf5 Drag strip: a BACK TO THE LINE button on the screen after a run (#877)
- 13a4bbb Drag strip: the timeslip goes with the car until its ✕ (#876)
- 859bf19 Roadster Rocket: a small note when FLIP is pressed during a timed lap (or a race, Majoraadi, before the start) (#875)
- c35c627 Focus WRC 03: Martin's scan as the body, its bonnet on the hinge (#874)
- ba837bf Roadster Rocket: no quick refill under ?off=100 (#873)
- 1f7dc92 Advert pages: no link to the main /stats page (#872)
- dd3a465 Drag strip: H puts the car back on the line from anywhere within 2 km of it (#871)
- 47c78ec Roadster Rocket: smart-mesh body with the first scan's diffuser; desktop tach discs with the phone face (#870)
- 4cfac74 Roadster Rocket: tank full in 10 s, a third of the body roll, no traction control, more drive to the rear in bends (#869)
- d160237 LAP TIMES opens on the track the car is at (#868)
- 7f0fe10 /stats: a Toomemägi lap section like Majoraadi's, an All time tab, hours and km on the clock (#867)
- 71b01cb Drag strip: LAP TIMES in tabs with an Ülenurme board, start beeps, R/T on the clock, a timeslip that folds, the view while waiting (#866)
- 65db091 Roadster Rocket: Martin's scan as the body, 6-spoke aero wheels, thrusters where the scan has them (#865)
- e9bbcd4 Drag strip: Ülenurme card in the garage, boxes after a run, H back to the line, a real timeslip (#864)
- 41869fc Options: sections fold open by their titles, remembered; a KEYBOARD list of every key on desktop (#863)
- c176e07 Drag strip: keep the runway's crown under the lanes (#862)
- 673a7d4 Drag strip at Ülenurme behind ?drag=1: tree, Practice, race of two, timeslip (#861)
- eab7be7 Anderson's Taproom: holographic footprints to a new door, its sign on two more sides (#860)
- 4531a7d Küüni past the finish: drive through the hedge, knock the benches and the kvass trailer (#859)
- c4d547b Start lane: keep passing through to the line from the bays, after a slip over a kerb, and after R (#858)
- 40648a7 Online list: garage players at the top on desktop, in the part that is cut (#857)
- 5b6fc2f /andersons: a page for Anderson's Taproom (#856)
- e44a295 NICE CUT! between the two trees on the lawn at the start of Baeri (#855)
- ab777dc Count the Tasku TOREPOOD banner within 200 m (#854)
- 18256f0 Count the Winbaum sign within 150 m (#853)
- 1d6b5e3 Adverts: count each advert from a distance that fits its size; no scrollbar on the /ads summary (#852)
- 597031c Advert views: count within 100 m and after half a second on screen (#851)
- 4cdb716 /winbaum: views counted since going live, with their own graphs (#850)
- 19ca082 /winbaum headline: views an hour and a day side by side, no clipping (#849)
- 1cb0d8c Winbaum cabin live for everyone, a fiddle-leaf fig indoors, a porch and roof to drive and land on (#848)
- f89c128 /winbaum opens with the hourly average as a big number and a typical day (#847)
- c58fc1c Adverts pages: time on screen and seconds per view for every advert (#846)
- c28e224 Advert view and tap counter: /ads for all adverts, /winbaum for Winbaum (#845)
- dba25a7 Take Savage's two tuned-grip Majoraadi Impreza runs off the board (#844)
- 4c99180 Stats: hours and kilometres driven per day (per hour on the 24 h tab) as two graphs (#843)
- 4d883ab Car check: Majoraadi gravel judged against 1.1x gravel's grip (#842)
- 6000d5a Winbaum cabin: tap it to open winbaum.ee, no chimney on the roof (#841)

## 2026-11-29 (main b3168e5, run 01:20 UTC)

All figures inside budget. Machine: other work 0.17 of 4 cores, not busy. Phone total through the centre is back inside: 735 of 870 (883 last night), after #985 (painted pictures let go as fast as a fast car has them painted, props free their building lists).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 123 | 230 | OK |
| Phone graphics card at DRIVE | 196 | 250 | OK |
| Phone JS heap at DRIVE | 242 | 420 | OK |
| Phone total at DRIVE | 561 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 601 | 740 | OK |
| Phone graphics card peak in a map jump | 201 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 213 | 250 | OK |
| Phone total after 2 km through the centre | 735 | 870 | OK |
| Phone graphics card peak through the centre | 407 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 459 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 203 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 548 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 137 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 292 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1373 | 3200 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 45 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 65 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 44 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.2 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 88 | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 39 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.51 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 20 | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 7 | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 37 | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 3 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 23 | - | not judged |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 7 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 7.7 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.8 | - | not judged |
| 60 players online: times the game was busy for over 25 ms, not judged | 1 | - | not judged |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 1 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 5.9 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.03 | - | not judged |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | - | not judged |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.17 | - | not judged |

Against the 2026-11-28 run: phone total at DRIVE 584 -> 561, through the centre 883 -> 735, at the Raadi stage 461 -> 459. Grew by over 10 %, all small counts inside budget: lap busy over 25 ms 4 -> 6 (of 8), lap longest busy 29 -> 39 ms, 60 online over 5 ms 6 -> 7 and most 6.8 -> 7.7 ms, phone shaders first used in drawing 2 -> 4 (of 5); not judged: phone drive longest gap 66 -> 88 ms, lap longest game code 30 -> 37 ms.

Boards (tools/board-audit.mjs): 28 records judged against their car, 6917 laps compared, 1 worth a look: a racer used all 5 gaps in positions a race allows. Refused in the last 24 h (of the last 50): car 2, race finish 6, clock 3.

Commits merged since the last run (47):

- b3168e5 Toomemägi: racing line worn slightly darker and a few skid marks (#986)
- bef0c20 Phones: let painted pictures go as fast as a fast car has them painted; props free their building lists (#985)
- f2f63ff Pirita lap: the map road reaches the round kerb at the Merivälja turn (no old white line) (#984)
- e0f0cf6 Map data by squares (for the Tallinn suburbs ring) (#983)
- c72a646 Tallinn landmarks: Kiek in de Kök (#982)
- e6037da Tallinn landmarks: Toompea castle's pink front and Pikk Hermann (#981)
- aaf1d44 Tallinn landmarks: Viru gate towers, Nevski cathedral by hand (#980)
- e7999c3 Tallinn Raekoja plats: town hall front and tower with Vana Toomas, Christmas market (#979)
- 4977d35 Tallinn lilac: measured street lines, wall colours from photos, Old Town spires as roofs (#978)
- 163d89f Tallinn lilac area dressed: street furniture, shop signs, wood and brick facades, marks, hedges (#977)
- aebb24e Tallinn map: the lilac area (Kopli to Õismäe, Mustamäe, Ülemiste, airport, Peetri, Lasnamäe to Väo) (#976)
- cb66fc3 Pirita-Kose: racing line worn darker and light tyre marks (#975)
- e80a27b Tallinn centre facades: wooden Kalamaja and Kadriorg, limestone works, OSM materials (#974)
- 4357b4e Tallinn lap: Raiduri bend kerb, tyres and a 5 s cut line; footways behind kerbs; round inside onto Merivälja (#973)
- c1496c0 Tallinn centre greenery: OSM hedges and shrubbery as the map's bushes (#972)
- a4eb9b2 Tallinn high-rises as glass curtain walls (#971)
- 452cda5 Tallinn: three trees and shrubbery inside the left from Kose tee onto Lükati tee (#970)
- 9d3014a Tallinn landmarks in their own colours (#969)
- b51c13f Tallinn: Pirita Keskus and the end of Kloostrimetsa tee before the left turn: the white house, higher kerbs, the big tree, greenery (#968)
- 3f30a74 Tallinn Old Town: the town walls between the map's towers (#967)
- 722d084 Tallinn: 2005 race start lights and timing tower, crowd barriers, billboard, truck, red bridge parapet, longer tyre wall (#966)
- 5345f6a Tallinn Old Town and Toompea: town house facades, limestone churches and towers, clay tile roofs (#965)
- 24e20bd Drag strip: two-lane neon card, timeslip by lane, big outcome with REMATCH, held start (#964)
- c29d4ff Tallinn: the Pirita-Kose lap dressed as in the 2005 race video: trees in straw sacks, yellow corner boards, black and white rails, spectators' tape (#963)
- 8ce6729 Tallinn centre streets: measured lines, arrows, lids and grates, tram rails, worn tarmac, stone streets (#962)
- f43a26b Tallinn: the Rummu corner's two posts stand a metre further inside, more room at the apex (#961)
- c7bf2aa Tallinn: the Pirita tee to Rummu corner as it was raced: kerb, two bending posts, tyre wall, pines (#960)
- 8e854eb Garage: the other city's tracks picked show that city's still drone picture, carried over the reload (?tln=1) (#959)
- d070d47 Tallinn centre on the map: the Old Town, Toompea, the port, Kesklinn and Kadriorg (yellow area, batch 1) (#958)
- 7e135ef Rocket: FLIP while reversing flies and lands backwards instead of turning round in the air (#957)
- c23e93b Tallinn: spruces by the lap's road have a bare lower stem and short boughs on the road side (#956)
- 0167248 Changing city from the garage: no dark frame as the new page comes up (?tln=1) (#955)
- 2a2635e Loading screen: TARTU · TALLINN · ESTONIA for everyone (Martin 28 Nov 2026), not only with ?tln=1 (#954)
- 13470c6 Garage: a Tartu / Tallinn toggle before the tracks in place of the back pill (?tln=1) (#953)
- 8dc6b1d AUTO graphics: Android false crash alarms don't cap; new phones start low and climb slowly (#952)
- ddfc0ae Pirita-Kose: the lap keeps to the inner carriageway along Merivälja tee, the bridge and Pirita tee (#951)
- 13f65ca Changing city from the garage: the garage stays up and DRIVE shows the loading; ONLINE pill under the other (#950)
- 3fa6380 Focus WRC 03: clean boot lid and doors, plate on the lid, lid seam closed (#949)
- 6e5c7bb Loading screen: TARTU · TALLINN · ESTONIA (with ?tln=1), FREE 3D DRIVING GAME, no 'race' in the explainer, safe-driving note (#948)
- a09f5c9 Pirita-Kose: every lap's drive kept, for its racing line and skid marks (#947)
- 92ccd8e City button: the other city's name and how many are online there (#946)
- 9bd9b4d Pirita-Kose: four checkpoints, at the lap's own places (#945)
- bf08360 Pirita-Kose: seven checkpoints at the lap's own places (four until now) (#944)
- 7254322 One garage for both cities (?tln=1): the other city's tracks and times with no reload, DRIVE loads it and puts the car on the line (#943)
- f4b7fc6 Focus WRC: top speed held evenly on the limiter in 6th (#942)
- a6340b6 Pirita-Kose: the car is put 610 m before the line, not 200 (#941)
- 32e2423 Pirita-Kose card: its words stay inside the card (#940)

## 2026-11-30 (main e990a32, runs 01:22 and 02:08 UTC)

One figure OVER on both runs, alone (machine: other work 0.16 and 0.19 of 4 cores, not busy): Tallinn map spots, most megapixels of pictures sent inside one drawing after GETTING READY, 0.9 of 0.6, both times at Lennusadam. Everything else inside. The table is the second run (`--force`); the first run is `runs/2026-11-30-first.json` and read the same 0.9.

The spot sweep on its own (`tools/tln-spots-sweep.cjs` and `sweepSpot` with the check's browser settings) read 0 MP inside a drawing at Lennusadam in 10 of 10 jumps, and a copy of the check stopped right after the spots read 0 too. So the 0.9 MP picture shows only sometimes; its name was not caught. This is the check's first night (added in #1055, which read 0), so there is no older night to bisect against. No PR opened; left for Martin.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 114 | 230 | OK |
| Phone graphics card at DRIVE | 227 | 250 | OK |
| Phone JS heap at DRIVE | 243 | 420 | OK |
| Phone total at DRIVE | 584 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 629 | 740 | OK |
| Phone graphics card peak in a map jump | 268 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 244 | 250 | OK |
| Phone total after 2 km through the centre | 749 | 870 | OK |
| Phone graphics card peak through the centre | 396 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 438 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 234 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 137 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 286 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1342 | 3200 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 45 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 72 | - | not judged |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 48 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.4 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 80 | - | not judged |
| Lap drive round the race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.27 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 34 | - | not judged |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 19 | - | not judged |
| Lap drive: game code in a frame, the longest (ms), not judged | 35 | - | not judged |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 3 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 54 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 12 | - | not judged |
| Stage drive: game code in a frame, the longest (ms), not judged | 30 | - | not judged |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 32 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 85 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 19 | - | not judged |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 33 | - | not judged |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.9 | 0.6 | OVER |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 4 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | - | not judged |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 97 | - | not judged |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.2 | - | not judged |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 6 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 10.6 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.82 | - | not judged |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | - | not judged |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 4 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 8.5 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.03 | - | not judged |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | - | not judged |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 4 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 24 | - | not judged |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 75 | - | not judged |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.19 | - | not judged |

Against the 2026-11-29 run: phone total at DRIVE 561 -> 582, through the centre 735 -> 747, at the Raadi stage 459 -> 433. Grew by over 10 %: the four phone graphics card figures (#1013 sends pictures ahead of the camera, expected): at DRIVE 196 -> 227 (of 250), map jump peak 201 -> 268 (of 280), car changes peak 213 -> 244 (of 250), Raadi stage peak 203 -> 234 (of 240); stage busy over 25 ms 1 -> 2 (first run 3, of 8) and longest 28 -> 33 ms (first run 54, of 100); race of 30 most 5.9 -> 8.5 ms (first run 7.3, of 12); phone shaders most in one frame 1 -> 2 (of 2); not judged: lap busy over 16 ms 20 -> 34, lap frames over 16.7 ms 7 -> 19, stage busy over 16 ms 3 -> 12. New parts since #1013 and #1055 (Pirita lap, Tallinn spots, a new phone's first minutes): all inside but the one above.

Boards (tools/board-audit.mjs): 28 records judged against their car, 7530 laps compared, 1 worth a look: a racer used all 5 gaps in positions a race allows. Refused in the last 24 h (of the last 50): race finish 11, live 1.

Commits merged since the last run (81):

- e990a324 Wheels stay on the ground while the body leans over them, drawing only (#1067)
- 521a66c3 Focus WRC 03: wing shelf and uprights, clean rear, one big pipe, left mirror, flare arc (#1066)
- fa7b3b18 LAP TIMES opens on the track that matters: the watched car's, the one timed on last, else the nearest (#1065)
- 4d53e94d First gear's limiter change a touch more lax (#1064)
- 92ac26a9 Race grid: buses at the back, spaced by their length; three kiosks by the start gone (#1063)
- 63d41cbe First gear: change up off the limiter once second pulls as hard (#1062)
- 7adc33cf Online count: leave out players away in a background tab (#1061)
- 623b723a City button while driving: blur of the last frame, a slim bar, fade into the new city on its track (#1060)
- 5576d29a Garage: narrower unpicked track cards when a city has three (#1059)
- db7d6e76 Pirita lap: gates every 10 m on bends, fitted to the three sharp corners' asphalt (#1058)
- 712e8626 Pirita lap: Merivälja tyre wall 100 m longer, median rule to the Rummu corner (#1057)
- 6188253e Lükati bridge: the inner right approach rail gives up to 20 cm and shows the dent (#1056)
- f6297bd3 Tallinn hitches: a map-spot jump sends the spot to the graphics card ahead; Tallinn in the perf check (#1055)
- 58f31a8c Thumbs up by pointing at a player's car: hover + click, tap on phones, again takes it back (#1054)
- 11baa714 Races: a page's long frames no longer read as a tuned car (#1053)
- 81b97fc0 Online count: everyone connected counts, the garage too (list, big map, city buttons) (#1052)
- 6d2523d3 Race: live race list already up on the grid, in grid order (#1051)
- f70e90e9 Online list: players you gave a thumbs up today next to your line, a thin line after them; their minimap arrows pulse (#1050)
- e01a998d Spectator: JUMP TO PLAYER button (J) to the right of BACK TO MY CAR (#1049)
- b66f9621 Live race: finished players' times in neon green instead of gold (#1048)
- a54b1316 Tallinn map spots: a click near the star or on the way to its card goes there; drop target kept loaded (#1047)
- fd7c7ab1 Kopli tee in Peetri: gardens and verges end at the road's edge (#1046)
- 233f9391 Tallinn: low-detail map between the detailed areas, sea as water over the whole map, clear coast on the MAP (#1045)
- 68f5b4e6 Tower lift: south-west side, no scaffolding, panorama camera on the ride (#1044)
- d4939a2c Pirita lap: Kose kurv's pink glow follows the asphalt's inside edge (#1043)
- 74176b41 Carrera GT: revs heard winding up to the limiter in 1st gear, not there at once (#1042)
- 9a2fc44d Garage city choice lined up with the first car column on any width (#1041)
- 7ca64ec5 Landings: the wheels that meet the ground first take the car, not its middle (#1040)
- 4718c83b Toomemägi line a touch darker in its middle (#1039)
- 9a32a562 Raiduri bend: leaning posts a metre further back, kerb 20 cm (#1038)
- 4e7970b5 TV tower: car lift in a column of light up to the terrace, a timed lap round it (#1037)
- 4d1b1937 Pirita lap: halo on both bridges, smooth Lükati rails, no gain from riding the left rail (#1036)
- 0348800b Pirita lap: tyre wall on the median at the way into Merivälja tee, outer carriageway +5 s (#1035)
- 7a412b27 Pirita lap: the last sharp corner's pink glow follows the kerb round onto Rummu tee (#1034)
- d170b57c Porch and carport canopy posts reach the ground (#1033)
- dabd9c14 Tallinn map spots: every arrival faces its sight (#1032)
- 80789879 Pirita lap: breakable tape, Raiduri posts and tape, bend signs with arrows, slimmer trees by the Merivälja turn (#1031)
- feeeae21 Garage city choice at the left edge, tracks stay centred (#1030)
- a311174f Pirita lap: the Lükati bridge as in Street View, no light patch at its start; red parapet off the Pirita bridge (#1029)
- b13ef01f Garage city choice: first look back, kept bigger, two lines with ONLINE: n (#1028)
- e8c192c6 Pirita lap: Kose kurv's inside cleared to the asphalt edge with a gravel strip; smooth halo and no side-street kerb line at the Lükati link's end (#1027)
- 2cccfd1b Pirita lap: spectators' tape runs from stake top to stake top up and down slopes (#1026)
- 71b74177 Garage city choice: two big buttons, the city's name and under it how many are online there (Tartu too) (#1025)
- 7ffa8835 Majoraadi cancel notice: no big toast, small see-through pill under the stage panel for 2.5 s (#1024)
- 46b42f7b Lauluväljak: drive up the singers' tiers under the arch, and land on the arch (#1023)
- 12d7fd0d Rocket: wheelspin heard winding up, not at the top note at once (#1022)
- c30cfb61 Lap lines: worn band and tyre marks show on laid paving from a follow camera (#1021)
- 414b2654 Hotlap cancel notice: small see-through pill under the lap timer for 2 s, no big toast over the road (#1020)
- 3268c1af Tallinn map spots: the card stays under the mouse and is clickable (#1019)
- 549a4400 Pirita lap sacks: two long sacks, closer round the trunk, tall stacks lower (#1018)
- 46ec48d1 Linnahall: drive up the south stairs onto the roof; Pirita convent open to the sky, in by the west door (#1017)
- c812ad16 Tallinn bridge tops keep their own photo (#1016)
- 66ec045d Tallinn big map: ten named spots with a preview picture, click to drive there (#1009)
- 43c6a0ff Moving between cities, rooms and tracks: ten faults fixed, and a test that walks every move (#1012)
- 10983e17 Niguliste: orange tiles, limestone tower, bell openings and the baroque helm (#1015)
- 82f5cfa5 Oleviste: whitewashed tower, bell openings, pinnacles and the green spire (#1014)
- f1b40a4a Phones' first minutes: shadows wait for a stop, pictures go ahead of the camera, the picture fits its box, HIGH keeps an even pace (#1013)
- 80cbad9c Rocca al Mare open-air museum: log and thatch, ridge poles, windmills, belfry (#1011)
- df65d6f9 Toomemägi line on tiles, pavements and cut corners too (#1010)
- 73c7451a Tallinn bridges over land: rails and land under them, not the road on top (#1007)
- 03dabb20 Linnahall: limestone hall, promenade planters, heliport and the pier's tip (#1008)
- ae917984 Pirita lap: straw sacks fitted round the trunk as it is drawn (#1006)
- 9405ead6 Pirita convent: the roofless church, its west gable and the convent's low walls (#1005)
- ac6d0604 Tallinn TV tower: podium, shaft, pod and mast as photographed (#1004)
- a42db2ad Ground photos: the map service's stamped text taken out (Tallinn and Tartu) (#1003)
- c0318e8b Kopli tee in Peetri: no trees on the drives of 56 and 58 (#1002)
- e1184786 Lauluväljak: the song festival arch open to the field, tiers and fire tower (#1001)
- 429a81f8 Toomemägi line darker, baked from 84 laps (#1000)
- bbad0dfb Balti Jaama turg in its own colours (#999)
- 58901ee3 Different players on /stats: each browser once per day, hour, period and kind of play (#998)
- f562e92b Lennusadam: hangar walls, arched glazing, lanterns and Suur Tõll (#997)
- 76b9fc4b Tallinn bridges and underpasses rebuilt from the 2024 lidar and OSM (#996)
- f74d6c05 Kumu: green glass wedge, the arc wing, skylight bars and ramps (#995)
- 0f24bc93 Kadriorg palace: green copper roofs and the flower garden (#994)
- 8f3c33f1 Paks Margareeta and the Great Coastal Gate: roof ring, terrace, gate turret, arch (#993)
- 89299e5e Toomkirik: baroque tower top to 69 m, clocks, bell openings, west portal (#992)
- b43e96eb Tallinn suburbs ring: street furniture, wall colours, signs and road lines (#991)
- 2abaebff Kopli tee in Peetri: nos. 56 and 58 in full, the rest of the outline alongside (#990)
- fdbe6d3f Tallinn suburbs ring: the smaller outline (Kopli bay to Laagri, Peetri to Maardu, Viimsi) (#989)
- f2284f17 Online: a connection that goes silent is noticed and opened again (#988)
- b3bdc868 Toomemägi lap lines: laps within 20 % of the record for 4 hours, no Rocket (#987)

## 2026-12-01 (main 16d85d7, run 01:20 UTC)

All 84 judged figures inside budget, run alone (machine: 0.12 cores taken by other work).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 114 | 230 | OK |
| Phone graphics card at DRIVE | 232 | 250 | OK |
| Phone JS heap at DRIVE | 253 | 420 | OK |
| Phone total at DRIVE | 599 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 643 | 740 | OK |
| Phone graphics card peak in a map jump | 269 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 249 | 250 | OK |
| Phone total after 2 km through the centre | 767 | 870 | OK |
| Phone graphics card peak through the centre | 400 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 426 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 227 | 240 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 352 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 276 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1303 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 250 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1870 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 45 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 65 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 36 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.1 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 78 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 33 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 130 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.25 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 26 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 14 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 24 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 20 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 42 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 23 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 42 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.2 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 1 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 78 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.2 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 1 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 5.3 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.52 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 1 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 5.3 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 2 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 4 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.21 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 15 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 39 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.12 | not judged |  |

Against the 2026-11-30 run: phone total at DRIVE 584 -> 599, after 2 km through the centre 749 -> 767, at the Raadi stage 438 -> 426. Grew over 10 %: Pirita lap over 25 ms 4 -> 6 (of 8), its longest 32 -> 42 ms (of 100); not judged: Pirita lap over 16 ms 19 -> 23, game code longest 33 -> 42 ms, longest GETTING READY after a jump 4.2 -> 5.2 s.

BOARDS: 30 records (30 drives judged against their car), 8281 laps' split times compared. 1 worth a look:
- raadi impreza 1:46.48 KrisL (lap 10544, 2026-11-30): part 3 of 4 in 49.1 s, the best of 33 laps by others in that car 51.6 s

Commits merged in the last 24 h (92):

- 16d85d7 Tallinn: the workshop row at Kadaka tee 3a: its painted front, the car park's bays, the chimney (#1162)
- f76318a Tallinn: the big concrete yard on Paljassaare grips as paving (#1161)
- 6be8f6a Tallinn: the end of Paljassaare tee at Pikakari: the beach car park's bays, the grass-grid yard, the gravel car park, the roundabout's bed, the willow avenue (#1160)
- e4ce7a2 Tallinn: Pirita tee's seaside: the Russalka car park, the two car parks on the land side, lamps and benches along the promenade (#1159)
- 66f8f1d Pirita velodrome: drivable access tunnel, textured field, smooth upper edge with a fence (#1157)
- d670f99 Tallinn: hand-built places' paint in pastel, blending in (src/world/pastel.js) (#1156)
- a037624 Pirita Selver and the Neste station at the Rummu corner, along Rummu tee to the lap's start (#1154)
- 197d39b Tallinn: Pirita tee as it is: two carriageways, bus lanes with their separators, the median's lawn and lamps, seven crossings (#1152)
- d92b9f4 Tallinn: Linnahall itself: every stair drivable, the helipad deck, roofs, steps and painted walls (#1151)
- a50b6f9 TV tower terrace walls freed in steps, only round the boxes: no 60-120 ms hitch near the Pirita lap (#1150)
- cb018a6 TV tower lift: free the terrace ring at the start, not in the build (Pirita lap freeze) (#1149)
- f4542e4 Race finish splash: the race time (from lights out) and the lap from the line side by side (#1148)
- e6229c6 Pirita velodrome: pastel kiosk and Rattapood signs (the pastel rule covers signs) (#1147)
- ba33467 Pirita velodrome: field paint off the banking, pastel colours, only the two main goals (#1146)
- 620a687 Pirita bridge: the middle strip's ends one round curve (#1145)
- 071e8d1 Pirita bridge: footways in the ground's own picture, middle strip pastel pink (#1144)
- d04b344 Online list: the other city's garage players first, under its line (desktop) (#1143)
- b71640f Pirita lap: Merivälja tyre wall on the yellow line, two deep, red and white; free short of it (#1142)
- 2456b7d Pirita bridge: straight railings to the ends, kerbs and raised footways, straight edge lines (#1141)
- 63b4b53 Kopli: the blocks across Sepa (18, 20, 24) and the old brick chimney, by hand (#1140)
- 058a533 Tallinn: the three car parks at Linnahall, hand-detailed (#1139)
- 83367d5 Pirita bridge and the houses round it hand-built (Merivälja tee, Pirita tee) (#1138)
- 88f1265 Focus WRC traction shudder: 1st only on hard slams, shorter and a touch rarer from 2nd (#1137)
- 118f238 Focus WRC traction shudder: more often as gears bite, higher gears too, tapering (#1136)
- 5a352b6 Focus WRC: revs shudder and swing as the tyres find grip (sound only) (#1135)
- bbcb404 TV tower terrace: cars drive right up to the storey's glass (#1134)
- 282751d Focus: thumbs up show on its rear glass again (#1133)
- 626e143 City change: a page that cannot start no longer stands at LOADING 0% under the old garage (#1132)
- 4cf3b6c Tallinn: bus shelters at its 1,336 bus stops, as in Tartu (#1131)
- 609f5e2 Kadriorg: the palace with both fronts, its pavilions, and the upper flower garden by hand (#1129)
- 25901d4 Race: only racers still in the race hear of a restart vote (#1130)
- 1f01557 Tallinn: Nõmme turg, Turu plats 5 and the red footbridge, hand-detailed; the Nõmme star lands on Turu plats (#1128)
- 6358b07 Pirita: the velodrome and the kiosk shelter at the lap's start (#1127)
- 61b029f Pirita: made-up tyre marks out, worn line and marks re-baked from 12 drives (was 9) (#1126)
- c2c073f Tallinn: Ülemiste centre's NW corner, T1 with its Ferris wheel and spiral ramps, Ülemiste station's canopies (#1123)
- ffa62e5 Tallinn: Unibet Arena, the ice hall, MyFitness, Rimi/JYSK, Circle K, Rocca al Mare's east end, McDonald's and the Audi tower from Martin's photos (#1125)
- 285d609 Tallinn airport: the Air France Concorde turned round, nose out to the taxi line (#1124)
- 00cf2f1 Pirita lap: Rummu tyre wall on Martin's three lines, every tyre wall black and white (#1122)
- 6011754 Tallinn: the car parks of Kristiine keskus and the mall's two fronts, hand-detailed (#1121)
- 3a9f857 FK kart track: the tyre wall round the karts moves to the line between the yard and the track (#1120)
- d79f47a Pirita lap: Merivälja tyre wall's first 30 m further out (Martin's cyan line) (#1119)
- 4069267 Tallinn's big map: the Rocca al Mare star is gone, the FK Keskus one is named Kart Track (#1118)
- 0c4ba73 Pirita lap: Merivälja tyre wall's first 30 m further out (Martin's cyan line) (#1117)
- 27be363 Tallinn TV tower: the gateway with its glass wall and lawn roof, the playground, café, exhibits and car park; the tower's shaft, pod, terrace rail, net roof, storey glass and antennas in detail (#1116)
- 11538e1 Pirita woods: trees deep in a wood drawn more simply, the deepest not at all from the ground (#1115)
- 36b95b5 Tallinn: the song festival grounds drawn again from Martin's photos (arch, tiers, wings, both towers) (#1114)
- 448b040 Kopli liinid: the seaside promenade and the houses along Sepa, by hand (#1113)
- 7c234e4 Kose kurv: +5 s through the bushes, +20 s inside the apex tree (the tape's line) (#1112)
- 2be96da Tallinn: Lennusadam detailed from Martin's photos: concrete hangar skin, entrance block, ring paving, five museum ships on land, buoys, playground (#1111)
- 5f72de2 Tallinn airport: drivable departures deck, parking house, terminal front, two Concordes, apron stands (#1110)
- ed9989c Pirita track card: title in two rows, PIRITA-KOSE- / KLOOSTRIMETSA (#1109)
- a92ba4f Kose kurv: the bushes and the apex tree throw the car up; yellow tape at 45 degrees into the woods (#1108)
- 26ee648 TV tower lift: neon height lines every 10 m, steering turns the ride camera (#1107)
- 15d2aa3 Tallinn: two Roadsters on show at the ends of Tesla's car park (#1106)
- cdd677a Race button: the track's name small under START RACE (TOOMEMÄGI / PIRITA) (#1105)
- 11ce960 Pirita lap: +5 s for the area north of Kloostrimetsa tee by Pirita Keskus (#1104)
- 3ced1b1 Rocket: a FLIP off the TV tower lands on its thrusters; the chase camera keeps up with a fast fall (#1103)
- 39e038d Pirita lap: Merivälja tyre wall starts across the median (Martin's yellow line) (#1102)
- 41b359c Tallinn: the west car park of Ülemiste keskus and the mall's front, hand-detailed (#1101)
- 673feba Street label: the street's own name, not the state road's route (Tallinn and Tartu) (#1100)
- 3890c38 Pirita lap: the tyre wall before the Rummu corner follows Martin's blue line (#1099)
- 118e566 Tallinn race grid at the hotlap start on Rummu tee (#1098)
- 9d58e10 FK kart track: tyre stacks ride like a kerb up to 20 cm in, deeper they throw the car over (#1097)
- 51aa0eb Lükati bridge: the inner right rail is a lot more tender, bending at a brush (#1096)
- 217e62e Tallinn: FK kart track's lamp masts off the tarmac, and the track as a star on the big map (#1095)
- 775cdb1 Race start card: YOU'RE IN / NOT INTERESTED above the racers' names (#1094)
- 33dfdce ERM jump replays go on up to 20 s past the landing (#1093)
- 38b2c67 Tallinn: the car park of Rocca al Mare keskus and the mall's front, hand-detailed (#1092)
- 3d6cfd0 Majoraadi: less drawn where the stage faces the town (Jänese gym hidden from afar, nothing past the haze) (#1091)
- 486ccdc Tallinn: the FK Keskus kart track, hand-detailed (#1090)
- 232842b Tartu map spots: Toomemägi, Majoraadi, ERM (#1089)
- f79f93a Focus WRC 03: "Focus WRC" in the online lists, not "WRC" (#1088)
- 17d4710 ERM jump board: longest jumps by the roof and on LAP TIMES, with replays (#1087)
- a58a2e4 Other city's online players in the online list and on the big map (?tln=1 only) (#1086)
- 47df3d9 Focus WRC 03: live for all players (#1084)
- cc20468 Tallinn: 190Es at Veho, Roadsters at the Tesla showroom (#1085)
- 8cef33f /stats: remove the Driver names online chart from Different players (#1083)
- 440864c Majoraadi finish: the stage time goes below BACK TO STAGE START instead of over it (#1082)
- c2ed5fe Majoraadi: start skid marks no longer sink under the ground past the gantry (#1081)
- 7b54c35 Race grid: a held car only brakes (no reverse) and its body stays level while its wheels spin (#1080)
- 0c32869 Majoraadi: three split times on the stage (#1079)
- 7ed2bce Roof edges: a car on its way up flies on past them (#1078)
- 629c485 Tallinn: Veho Mercedes and Tesla dealers on Läike tee, parked cars (#1077)
- 82486c1 Focus WRC 03: rear glass flecks gone, left headlight corner's line closed (#1076)
- 628e342 Majoraadi pill: no START, reads ↺ MAJORAADI (n) at the stage (#1075)
- 3599ea8 Focus WRC 03: no grey line at the rear window's foot (#1074)
- 83538fb ERM roof: show how far a jump off it flew (#1073)
- cdc3513 Focus WRC 03: round 3 body polish and a quicker start limiter (#1072)
- 74e5567 Carrera GT, F40, Focus WRC, M3, 22B: body drawn with 60% of its dive and roll, drawing only (#1071)
- 6275912 Wheels: negative camber on all four, more as the body leans, drawing only (#1070)
- dd9f12b Enyaq and bZ4X without speed limiters: motor revs set the top speed; garage note (#1068)
- cef3727 Focus WRC 03: white strip at the foot of the rear window painted as glass (#1069)

## 2026-12-02 (main 2becf81, run 01:48 UTC)

All 107 judged figures inside budget, run alone (machine: 0.04 cores taken by other work). First run after a container restart cut the earlier attempt.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 110 | 230 | OK |
| Phone graphics card at DRIVE | 227 | 250 | OK |
| Phone JS heap at DRIVE | 260 | 420 | OK |
| Phone total at DRIVE | 597 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 641 | 740 | OK |
| Phone graphics card peak in a map jump | 267 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 244 | 250 | OK |
| Phone total after 2 km through the centre | 751 | 870 | OK |
| Phone graphics card peak through the centre | 409 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 449 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 227 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 538 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 167 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 436 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 663 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 300 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 607 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1668 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 285 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1984 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 54 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.11 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 64 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 27 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.8 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 65 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 1 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 33 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 140 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.76 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 12 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 4 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 35 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 42 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 9 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 41 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 20 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 41 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 6 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 33 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 15 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 370 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 2 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 269 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.2 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 85 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.7 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 19.5 | 45 | OK |
| The big map dragged: the longest frame (ms) | 133 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 29.8 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 22.2 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 10.6 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.55 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 0 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 4.7 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 4 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 21 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 42 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.04 | not judged |  |

Against the 2026-12-01 run: phone total at DRIVE 599 -> 597, after 2 km through the centre 767 -> 751, at the Raadi stage 426 -> 449. Grew over 10 %: top graphics level along the Raadi stage pieces 276 -> 607 (budget 800) and triangles 1303k -> 1668k (budget 3200k); 60 online most in one stretch 5.3 -> 10.6 ms (budget 12, noisy); lap most MP in one frame 1.25 -> 1.76 (budget 2); Pirita lap most MP in one frame 1.05 -> 1.39 (budget 2); desktop drive longest 45 -> 54 ms, stage longest 24 -> 42 ms (both well inside). New checks since then (Tallinn phone memory, Pirita phone lap, hotlap audit, big map drag) all inside. Close to budget: Pirita woods triangles 1984k of 2100k (the 00:12 UTC run on e93a048 read it over).

Commits on main since the previous run:

- 2becf81 Tallinn: Stockmann's corner drum at Tartu mnt / Liivalaia (#1291)
- 80f05c6 Pirita-Kose: the hotlap glow on the way from the start to the line; the start pad counts as the start lane (#1290)
- 96cd1b4 Personal best banners show the gap to the record (#1289)
- 9bd5a7a Controller marks back on velodrome replays, the other city's lap times, terrace and ERM boards (#1288)
- 04a90ec Test tools drive Tallinn too (crowd, phone first minutes); switch test waits out the city blur (#1287)
- 2aff28b /stats online lists: each track's hotlap in its own pastel (Pirita-Kose pink, velodrome mint, Toomemägi gold) (#1286)
- b2f4162 /stats: Both cities / Tartu / Tallinn switch back (Both, the combined page, by default); hotlaps in the online lists (#1285)
- ef5019d Hotlap tag: the stopwatch alone says it, gold and a touch bigger, no HOTLAP word (#1284)
- aa4ad48 /stats: one page for both cities, no city switch; map card has its own Tartu / Tallinn button (#1283)
- 6eba34f Online list: PIRITA / VELODROME HOTLAP tag with a stopwatch for players on a timed lap (#1282)
- c864bc1 Somebody's car record here says which track (#1278)
- d53f247 /stats counts Tallinn: both cities, Tartu or Tallinn (#1279)
- e471bb2 Nightly board audit covers Tallinn's records (#1281)
- b09600a Share picture shows both cities (#1280)
- 53697e0 Tallinn: Tartu mnt / Rävala / Pronksi junction (kerbs, islands, lines, lights) (#1277)
- ed78319 Plain address after the Tallinn launch: no ?tln=1&city= left on it (#1276)
- 3583c63 Other city's record line: higher, just under the lap clock, no border (#1275)
- a85d59c Tower jump points east at the houses on Põdrakanepi tee (#1274)
- f288f33 Garage to the other city: phones drive on at once too, no second DRIVE; sound and full screen from the first touch (#1273)
- b6c9f71 Tower parachute only for a jump off the TV tower terrace (#1272)
- ad1beb8 Velodrome: wall end face at the ramp's road end, arch bracket down (#1271)
- bfd94e6 Velodrome: the field's running loop fits inside the field (#1270)
- 2aae13f Velodrome: its length 0.333 KM on the garage card and the lap times (#1269)
- 9486779 Velodrome: arch neon to the grass, road-end gap closed (#1268)
- e13df04 Tallinn launch: open to everyone, test laps wiped (67's kept), SEO for both cities (#1267)
- ebf1f11 Garage: a VELODROME card in Tallinn beside Pirita-Kose-Kloostrimetsa (#1266)
- 1322866 Velodrome: entrance closed up to the bank, blue line clear at the field mouth, smooth lip edge, Majoraadi arch with neon (#1265)
- 9974c00 Trees keep their crowns at a distance (Pirita start) (#1263)
- 5d4be57 Tallinn: Liivalaia's fronts from Martin's street photos (kaardista batch 4) (#1264)
- 54e0c5f Pirita-Kose: three splits, second and third moved to Martin's lines (#1262)
- fe44f8f Velodrome wide tunnel: grass filled to the concrete round both mouths (#1261)
- ffa3745 Linnahall: no invisible walls up the hall's stairways; lower Linnahall map spot removed (#1260)
- cbccb45 Tallinn airport: Concorde engines in more detail, both planes nose out, the swallow in flight (#1259)
- d6d660f Other city's new lap records: a small pill in the room you are in (?tln=1) (#1258)
- 86ce92d Tallinn: Tartu mnt into town and the Stockmann corner (kaardista batch 3) (#1257)
- 2192885 Pirita start: blue neon bend on to the hotlap; pills rearranged (#1256)
- ee1d381 Pirita hotlaps: nothing rebuilt lap after lap, TV tower jump waits, hotlap guard in the perf check (#1255)
- af825ef Big map: light to drag on phones (tiles, 3D picture rests behind it) (#1251)
- 5d1a9b8 Velodrome: drivable stands, entrance walls, lumps and grass cleared, smooth tunnel rails (#1254)
- 94be5ad Tallinn: map spot on Tartu maantee, facing the city towers (#1253)
- 5ecb406 Perf check: phone memory in Tallinn, held to Tartu's figures (#1252)
- 736222d Velodrome: lap times to the thousandth (#1250)
- 85270d4 Offices along Rumbi and Sadama: the zigzag blue glass office at Rumbi and Poordi, the dark glass office with its teal corner tower, white and pale offices and flats in their colours (#1249)
- d8a0b08 Tallinn: Rävala puiestee's fronts from Martin's street photos (kaardista batch 2) (#1248)
- 6725c21 Pirita start: blue lane highlight removed (#1247)
- 2f9ab33 Pirita track signs: arrow in the middle, sharper text from the start (#1246)
- 9462eb6 Phones: hide the top row's LAP TIMES button (desktop only, as #1228 meant) (#1245)
- 8de20c4 Pirita start: straight left blue edge, entrance see-through, stands' invisible walls, wider tunnel (#1244)
- 2752052 Kopli tee 56/58: no lamps on the driveways (#1243)
- 461cf4f Selver and Circle K reds as their brands: the walls, the logo and the booths stronger red, kept out of the pastel pass (keepColour in pastel.js), both Selvers and Circle K Peetri (#1242)
- e8add27 Big map: tap the online list's head to fold it (kept in this browser) (#1241)
- abf36da Velodrome: CHECKPOINT, finish gaps and banners, stricter inside line (#1240)
- 35df1a3 ERM jump board in the top middle where a lap's timer is, the jump's message under it on a computer; the Rocket on the board, but not a jump it used THRUST or FLIP in the air for (server refuses BOOST between take-off and landing); the board also shows at the map's ERM star on the runway (#1239)
- 81d380c LAP TIMES: Tallinn's results seen from Tartu get the velodrome's tab beside Pirita-Kose, its five a car from Tallinn's room (#1238)
- 3109c4f Nightly lap backup also saves Tallinn's room (laps-tallinn.json/.csv/.ndjson on lap-backups); its drop alarm waits until its board holds 100 laps, so the launch wipe does not fail the job (#1236)
- 8a4e033 The other city's pill first in the pill row under the top buttons, in both cities (#1235)
- af4487c iPhone on its side in Chrome: when the page is laid out wider than what shows (844 of 750), the whole page is drawn smaller to fit the part that shows, so GAS and the top buttons are no longer cut off; FLIP kept off the count and your line on a short screen (#1234)
- 4553e85 Race: START vote opens as soon as nobody is left on the lap (#1233)
- f385fbf Tartu mnt past the Peterburi tee viaduct (areafahle batch 3): the Peugeot (Auto Forte) and Lexus fronts and the mural house painted, the direction signs, height signs and stripes on the railway bridge at Ülemiste; the Prisma pylon's name up it with the red sikupilli panel, the gas bottle cabinet blue; freeze route tlnfahle on to the railway bridge (#1232)
- 166e720 Sikupilli Prisma by Tartu mnt (areafahle batch 2): the front to the road painted (olive perforated panels with circles, the white zigzag band, the entrance glass, my sushi / Hesburger / Mangal Grill / Välgu), the corner with ON OFF, the PRISMA name and triangles on the roof, the green pylon by the Sossimägi stop, the Balloonigaas cage (#1231)
- 4ee3932 Velodrome: one split at exactly half the lap (#1230)
- d91bfd4 City pill: slower blur (in .45 s, out 1.3 s), and phones drive on in the new city without TAP TO DRIVE: sound and full screen come from the first touch (#1229)
- ce21d22 Desktop: a LAP TIMES button at the left end of the top row, opening the lap board in either city (#1228)
- f4aac74 Sikupilli Prisma by Tartu mnt (areafahle batch 2): the front to the road painted (olive perforated panels with circles, the white zigzag band, the entrance glass, my sushi / Hesburger / Mangal Grill / Välgu), the corner with ON OFF, the PRISMA name and triangles on the roof, the green pylon by the Sossimägi stop, the Balloonigaas cage (#1227)
- f79de46 Olerex Peetri (Tartu mnt 167): the dark shop with its yellow band and the AUTOPESU end, the canopy with OLEREX on three sides, two pump islands, the gas tank and the Propaan cabinet, vacuum stands, the price pylon, flags, the guard rail along the carriageway (#1226)
- 1c5cc46 Mõigu junction at Peetri: Pirosmani (veranda, red door, sign, the window band in the roof, the navy end), the signal gantry into town (← MÕIGU, ↑ KESKUS, C ✈, heads), Intrac's machines behind their fence, the INTRAC signpost and flags, cars at Møller's glass; one noise wall at Raudkivi, not two (#1225)
- 15b31c7 Tallinn: the Estonia theatre's square, fronts painted from Martin's street photos (#1224)
- 7bc144c Fahle by Tartu mnt (batch 1 of the areafahle outline): the tower with its glass box on the old limestone tower, the limestone quarter's walls painted, Apollo/Argentiina/Workland fronts, the old arched wall, the chimneys, the column, the menorah, Tartu mnt 85 (#1223)
- 3f27ae4 /stats: five daily-average tiles (visits, different players, hours, km, online peak) over the picked period (#1222)
- e8b86f2 Velodrome: the pink line along the top all round the oval (#1221)
- ac82e1b Pirita worn line: no launch / burnout tyre marks, re-baked (#1220)
- 257aaac Velodrome: a spot on its back straight, H back to it after leaving, VELODROME button in Tallinn (#1219)
- 588178f Pirita start: blue lane as one smooth arc into the road's borders (#1218)
- d8a5e02 Velodrome: the outside edge is one smooth oval all round, drivable over (#1217)
- 920bacd Tartu mnt at Raudkivi: Circle K Peetri (shop, AUTOPESU, canopy, pumps, pylon), the two black advertising frames (HEAD TEED!), the noise wall from Lambi to Oomi; cheap box checks before the Peetri clearings (#1216)
- 10c3eae Pirita Selver: the box truck 8 m back from Rummu tee (#1215)
- 608ba39 /stats: 'Where visits came from' up under the visit and driving charts, full width (#1214)
- 1d0ac38 Peetri Selver by Tartu mnt: the store's painted front (SELVER, Armüdü, Apteek strip, red blocks, canopy), north west end, back wing, basket sign, Hesburger pylon, booths, parked rows, Neste Express canopy and pylon (#1213)
- 26e1c29 TV tower: glass that breaks (gateway, terrace storey), the terrace rail's ends flared at the bridge and the board, the shaft's concrete painted (#1212)
- ec348e7 Tallinn's tunnels, underpasses and ramps laid smooth; invisible walls on roads removed (#1211)
- 8a827cf Velodrome infield: grass to under the blue band, flat last 2 m, no rails on the track (#1210)
- 0f00bbf Pirita start: blue lane one arc ending at the road's two edges (#1209)
- 597b4b5 /stats: where visits came from (referrer per visit) (#1208)
- 8b80af6 Tartu mnt out of town: LED 110 signs, median rail and lamps, noise walls, Peetri dealer fronts (#1207)
- fca3230 Velodrome bank no longer stands on its side; blue halo merges into the road's right edge; Pirita arrow upright (#1206)
- 4a3e4ab Velodrome: the whole track is concrete, no earth skid marks or mud (#1205)
- 55add28 Velodrome: white kerb stones and edge line removed, the neon line is the inside edge (#1204)
- dccf26c LAP TIMES: the other city's tab opens each car's five best too (asked of that city's room), velodrome's five from the server, a slim neon scrollbar; top-board-test brought up to the tabs and drives it from Tallinn (#1203)
- 28335a9 Velodrome halo lines on the track's painted edges (#1202)
- d7373e9 Pirita start: bigger pills, one-arc blue halo; field ramp flared both ways, tunnel end patched (#1201)
- f6ef81f Rumbi tn through under Linnahall's promenade: the block's walls opened and drawn again, a tunnel with deck, columns, steel beams, graffiti and tarmac; roof boxes over it (planters, hatches) get a low side a car drives under (#1200)
- f38d9a3 Pirita start: smoother hotlap ramp onto the road, big pills further on (#1199)
- 97ce95e Pirita Selver: the box truck 18 m nearer Rummu tee, on the paved strip by the road east of the yard's way in (#1198)
- d29b772 Pirita-Kose: first split right after the Lükati bridge, last split 100 m later (#1196)
- fddb1f2 Around Linnahall: Kai tn black office with louvres and glass bands, red brick block beside it; the square south of Linnahall gets its old trees, lamps and benches (#1197)
- 7151b24 Pirita velodrome: no wall and no lumps, halo lines, arch at the real line, a timed lap with its board (#1195)
- 1e8c4dc Pirita start: further back, halo lanes that drift apart, floating pill signs (#1194)
- 46ca4b3 Linnahall: earlier nose-down off the stairs, helicopter, limestone walls, Mere puiestee spawn with neon arrows, Tallink/Circle K/Kultuurikatel (#1193)
- f25e6d9 Pirita-Kose: laps given up send their drive too; the worn line and tyre marks reach the footways, painted ground and cuts (#1192)
- 3390d6e Velodrome: angle the field entrance toward the banking (#1191)
- f060baf Noblessner's new blocks get facades from Martin's shots and the oblique photos: the four terraced blocks on the promenade (Puente's side to the port) in salmon brick between white slabs with glass balconies, the corner block in dark brick with its red and blue stripes, the courtyard block; the propeller moved to the quay's corner past the sauna pods and turned a quarter round; the pods' planters hold leafy plants, not balls (#1190)
- 2e2629b Kadriorg: drive over the fountains and pools; clipped shrubs and tub plants as real plants (#1189)
- df46a13 Tallinn airport: Concordes in Estonian Air colours, longer nose drooped 15 degrees (#1188)
- 9af0f22 Terrace lap rules: room for the rail's outward curves at its gaps (#1187)
- e934594 Real plants instead of green boxes: Ülemiste's hedges and island shrubs, Linnahall's hedge strips, the airport roundabout, Noblessner's planters, Rocca and Haabersti thujas, Astelpaju junipers (#1186)
- b13f017 Pirita start on the paving: lanes to the velodrome and the hotlap, neon gantry; field ramp off the track (#1185)
- a865db8 Marinas by Noblessner and the Seaplane Harbour: pontoons with finger piers, yachts bows in, motor boats along the jetties, the big motor yacht on the harbour's east pier and two ships along Noblessner's breakwater (#1184)
- 5ec1bc5 Noblessner: Valukoda and Kai in brick with many-paned windows over the map's models, NOBLESSNERI VALUKODA and the PROTO door, Kai on its gable, the painted quay numbers 1-10 and NOBLESSNER, red crane lamps, leaf planters, café tables, the propeller (#1183)
- 3b16622 Tallinn: Tartu maantee medians, islands, footways and tram strip from the air photo (#1182)
- e7eb999 TV tower terrace: a 10-place board of terrace laps, server-kept with each lap's replay (#1181)
- 8332d04 Noblessner Iglupark: grey shingle sauna pods on the quay, the white crane runway with bulb strings, the blue gantry, yellow containers, pavilions and sails, the slipway field thinned to a few young trees (#1180)
- af08439 Pirita velodrome: wide tunnel from the start, neon signs, guide lines, start turned left; underpass camera (#1179)
- 9ef37c0 TV tower: jump off the terrace with a parachute and a target; terrace lap's next clock runs at once (#1178)
- cbb1f9e Sun turned to 310 degrees (north-west), where a real midsummer evening sun stands this low in Tartu and Tallinn (338 was below the horizon) (#1177)
- 02cc5a7 Rummu corner: the 2005 truck in detail on Selver's delivery drive, the grey hut and the switch house built (#1176)
- 359817c Pirita lap: S-curve apex tree before the Lükati bridge 1 m off the road (#1175)
- 4a5f3f5 Patarei sea fortress: limestone walls with brick-framed barred windows over the map's model, tin roofs with chimneys, the MEREKINDLUS chimney in the west yard (#1174)
- 0a9df47 Pirita tyre walls: weathered wooden boarding on posts along each wall's hard back, so the car is seen to stop on it (#1173)
- 127317a Tallinn map: lap start star reads Pirita-Kose-Kloostrimetsa (#1172)
- 1dce46f TV tower terrace: no more getting stuck by the storey's glass (#1171)
- 9e910b0 Kopli: drive over the playground mound, boardwalk on top, map star by the crossing (#1170)
- 243c559 Tallinn map: Linnahall star, landing up on the hall's top facing the Old Town; the loading card reads PIRITA-KOSE-KLOOSTRIMETSA (#1169)
- 1f019e0 Pirita tyre walls give when hit (stacks shove and squash, top tyres fly, car pops up and turns), Raiduri wall 4 deep, Merivälja wall 4 deep for 50 m and 3 to 100 m, bridge bollards snap off and fly; the garage mends them (#1168)
- e1cab0a Pirita tee: the lap's glowing edges run straight along the painted edge lines past the tyre wall before the Rummu corner, not bent round it (#1167)
- 2df29fe Pirita-Kose lap: first tree of the row on Kloostrimetsa tee past the Raiduri tyre wall moved 1 m off the road (#1166)
- 5ea31b0 Lap floors no longer in the way of records: Toomemägi 1:30 (was 2:00), Pirita-Kose 1:36 (was 2:28) (#1165)
- c57f9d1 Less detail at speed (from 100 km/h, full at 140): leafy trees nearer, small far things not drawn, far ground on every second grid line from 120 (#1158)
- 97ef216 Pirita tyre walls weathered: scraped paint showing black rubber where cars hit, road grime, faded paint, each tyre its own shade (#1155)
- 797fbe5 City switch: the blur stays over the road (GETTING READY) until the spot's building work is done (#1153)
- fb5f4a7 Tallinn: the Pirita-Kose pit straight on Kose tee: its measured lines, the pit strip's even tarmac, sand along its edge (#1164)
- 8ad4a31 Tallinn: Laagri kart centre on the supermarket's roof: the ramp up, the deck with its tyre rows, the building by hand (#1163)

## 2026-12-03 (main c3fddba, run 01:20 UTC)

All 110 judged figures inside budget, run alone (machine: 0.11 cores taken by other work).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 114 | 230 | OK |
| Phone graphics card at DRIVE | 232 | 250 | OK |
| Phone JS heap at DRIVE | 260 | 420 | OK |
| Phone total at DRIVE | 606 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 642 | 740 | OK |
| Phone graphics card peak in a map jump | 270 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 249 | 250 | OK |
| Phone total after 2 km through the centre | 783 | 870 | OK |
| Phone graphics card peak through the centre | 413 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 453 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 227 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 504 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 168 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 440 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 692 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 311 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 272 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1300 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 252 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1796 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 39 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 63 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 64 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.06 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 53 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 56 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 135 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.4 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 29 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 14 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 28 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 2 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 42 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 11 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 30 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 44 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 26 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 30 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 17 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 81.31 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 365 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 277 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 53.4 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 13 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 163 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.4 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 2 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 73 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 21.3 | 45 | OK |
| The big map dragged: the longest frame (ms) | 183 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 30.3 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 24.5 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 5.6 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.53 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 5 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 7 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 4 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 21 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 34 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.11 | not judged |  |

Against the 2026-12-02 run: phone total at DRIVE 597 -> 606, after 2 km through the centre 751 -> 783, at the Raadi stage 449 -> 453, through Tallinn's old town 663 -> 692, along the Pirita-Kose lap 538 -> 504. Grew over 10 %: phone drive longest busy stretch 27 -> 64 ms (budget 150); lap over 25 ms 1 -> 5 (budget 8) and longest 33 -> 56 ms (budget 100); stage over 25 ms 1 -> 2; Pirita lap over 25 ms 4 -> 6 (budget 8); race of 30 online over 5 ms 0 -> 5 (budget 10), most 4.7 -> 7 ms; big map drag longest frame 133 -> 183 ms (budget 350). All in the ranges these figures swing between runs alone. New: the Pirita-Kose phone hotlap audit (#1348), all inside. Pirita woods triangles 1984k -> 1796k of 2100k.

Boards: Tartu 30 records, 9458 laps compared, nothing stands out. Tallinn 30 records, 1786 laps compared, nothing stands out.

Commits on main since the previous run:

- c3fddba Drag strip: cheats closed on the server (a made-up total, a race called off when losing, a car changed after the line, made-up places, a run begun down the strip, lanes from one address) (#1351)
- 732ca10 Drag: CHALLENGE list (only drivers who can race, TARTU tag, neon scrollbar, click outside folds), garage keeps the lane, finish by any part of the car, small-screen slip folded/compact, DRAG text button, notices below the lap timer (#1350)
- f5d7f13 Drag strip: photo finish from past the line, centred on the cars (#1349)
- e5e4ddf Pirita lap on phones: keep the lap's map squares while lapping, tyre walls not drawn past 300 m, AUTO steps down on card hitches where the card is not timed (#1348)
- 895cbee Replays: a small pause button (#1347)
- 5983641 Drag: own car put back if not drawn (carhide stat), WAITING FOR AN OPPONENT line (#1346)
- f93154a Drag strip: two tyre lines a lane, darkest at the launch, instead of one black smear (#1345)
- 1d2f170 Drag strip on phones: SHIFT UP / SHIFT DOWN, in mint and lavender, colours no other button has (Martin 2 Dec) (#1344)
- 761c842 Drag strip on phones: UP and DOWN under START RACE, the line's panel, tree and slip clear of the pedals (#1343)
- 72f851f Drag replay: cars whole on long shots, both engines in the sound (#1342)
- 7c661b5 Watching on phones: from the list, the race list and record replays; a phone holds one place at a time (#1341)
- 9efcef3 Drag strip: the two files #1339 left out (src/race/dragcall.js, which main.js imports, and tools/drag-pick-test.mjs) (#1340)
- 9ce5a19 Drag strip: CHALLENGE on the line, drivers here and in Tallinn with their cars, the same car first (#1339)
- c67fe36 Drag strip: CHALLENGE on the line (drivers here and in Tallinn, same car first) (#1338)
- b3847ce Drag replay round 2: eight moving shots, a car always in view, rematch over the replay, finish line painted (#1337)
- 3d9f4e9 Selver and Coop stores in their brand's look, both cities (#1336)
- 8621d3e Drag strip: R after the garage, P off the line, 2 m lane leeway, REMATCH from afar, 20 s to launch (#1335)
- 4d3aaa3 Drag strip: action replay of a race (REPLAY button, five camera shots, finish-line camera) (#1333)
- 8a597c0 Car vanishing with a NaN speedo: a 0 s physics step broke it; such frames skipped, a NaN car stood back at its last good spot (#1334)
- 67cb4b3 Drag strip: toasts under the drag panel on desktop, not over its PRACTICE line (Martin 2 Dec 2026) (#1332)
- 2d4dbf9 Drag strip: worn lanes and tyre marks from the logged runs (first round, ?drag=1) (#1331)
- ca80deb Pirita line re-baked from Tallinn's first day of players: darker, more tyre marks, marks fade in; Pirita logging off (#1330)
- 053f2a4 Drag history list: the slim neon scrollbar of LAP TIMES and the online list (#1329)
- b527480 Drag history chip on one row with LAST RACE, to its left (wraps in a narrow window) (#1328)
- 7ea40ac Drag strip: one photo finish for both, from the server's figures; the other car where it really is (Martin 2 Dec 2026) (#1327)
- 83e85d2 Drag strip: last opponents paired whatever each pressed (BACK TO THE LINE + REMATCH in one lane), a race called off when one page is on a practice run already, NEW OPPONENT, result banner closes on a click away (#1326)
- 6ac8e5e Drag strip: room for 50 pairs (16 was full 13 times a minute with 30 racers), tools/drag-crowd-test.mjs: 30 racers in and out of races at once (#1325)
- 6530d6b /stats: "28 ONLINE" in the heading and the tab's title (#1324)
- 25c1975 /stats: a hotlap row says only its track (no "driving ·"); total online at the top and in the tab's title (#1323)
- a18fd53 Drag strip, second test round with several races at once: kept lanes run out by themselves, last opponents pair first, a lost 'out' judged at once, H takes a kept lane, own race keeps the tree, photo finish shows only the two (#1322)
- d162c59 Drag strip: photo finish from above, as Martin's sketch (2 Dec 2026) (#1321)
- b31b41c An old open tab loads the new build in the garage: Martin's iPhone showed a pre-launch garage with no city choice (#1320)
- 1e97d52 Pirita line re-baked from Tallinn's first day of players: darker, more tyre marks, marks fade in; Pirita logging off (#1319)
- aeaa4ef Online count: both cities' total, then each city's count under it, the other city a button there (Martin 2 Dec 2026) (#1318)
- 80eb4a1 Drag strip: H during or after a practice run takes the other lane; the car on the line turned up to 2° either way (#1317)
- 007e77d First visit opens Tallinn; share picture is the Tallinn garage (#1316)
- 79cba87 Full room pill: no border (Martin 2 Dec 2026) (#1315)
- c6bb96b Replays stay open 10 s past their end before closing (was 2.5 s) (#1314)
- 6ad7d00 Full room: SERVER FULL on its city button, (FULL) on the city button while driving, and a pill offering the other city when it has room (#1313)
- 554f1e0 Drag strip: several races at once on shared lanes, the other pairs' cars faded (#1312)
- fd4d4b8 Drag strip: photo finish on the timeslip, practice alternates lanes, lower start arch (#1311)
- 2a5fde1 ERM jump: Rocket THRUST and FLIP count, landing at the first touch by any part, longest jump marked on the ground, board folds (#1310)
- cdb91b4 Merivälja tee and Pirita tee by the Pirita-Kose lap: the other carriageway as it is (outline, lines, footway, lamps) (#1308)
- 28d25b1 Drag strip: challenge a player from the online list, scenario tests, runs checked against the car's places (#1309)
- e81a653 Pirita lap: bush lumps kept 1 m off the tarmac at Kose kurv, crossing signs off the line at Rummu and Kose kurv (#1307)
- 0e64b51 Drag strip: ÜLENURME among Tartu's cards from Tallinn with ?drag=1, a random lane when both are free, sides swap at a rematch (#1306)
- a9c9f68 Fuel stations by the Pirita lap, at no cost to the laps (#1305)
- 0c95f3d Drag strip: launches spread ±30 cm, each run's drive logged for tyre marks, no electric cars (#1304)
- 5e4369b Drag strip: launches spread ±30 cm, each run's drive logged for tyre marks, no electric cars (#1303)
- 8c51817 Fuel stations: every Tallinn and Tartu station in its brand's look (canopy fascia, pumps, pylon, shop band) (#1302)
- 3f6f929 Drag strip: slip shows your own outcome while the other lane runs, cars on the slip, start hints, lower tree, more cones (#1301)
- e0abf7f Drag strip history: the last races, judged by the server, in a foldable chip at the strip and under ÜLENURME on LAP TIMES (#1300)
- fa3628a Track cards: the name moves up over the outline and shrinks when a card is too narrow for it (#1299)
- ae49a26 Drag strip pill: ÜLENURME with the two-lane mark, between the city pill and Toomemägi (#1298)
- f2f40e0 Terrace laps and ERM jumps are sent again when they did not get there (a deploy, no answer, too many requests) (#1297)
- 8d2520f LAP TIMES in Tallinn: Tartu's ERM JUMP board as a third tab beside Toomemägi and Majoraadi, with controller marks (#1296)
- 2ba1b73 Lap marks through deploys (start told again, held-up starts timed from the page's moment, places kept in storage); START votes survive a dropped connection (#1295)
- f51fdb0 Laps: a held lap's drive is sent again when it did not get there; a finish overtaken by the next lap's start keeps both laps' marks (#1294)
- 27ddaa7 Laps: a held lap's drive is sent again when it did not get there; a finish overtaken by the next lap's start keeps both laps' marks (#1293)
- 443523b Tallinn from the city's base map: real street outlines and 41k street lamps (race tracks untouched) (#1292)

## 2026-12-04 (main 96b935e, run 01:18 UTC)

All 113 judged figures inside budget, run alone (machine: 0.04 cores taken by other work).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 110 | 230 | OK |
| Phone graphics card at DRIVE | 227 | 250 | OK |
| Phone JS heap at DRIVE | 263 | 420 | OK |
| Phone total at DRIVE | 600 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 650 | 740 | OK |
| Phone graphics card peak in a map jump | 266 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 1 | 20 | OK |
| Phone graphics card peak during the car changes | 244 | 250 | OK |
| Phone total after 2 km through the centre | 770 | 870 | OK |
| Phone graphics card peak through the centre | 409 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 434 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 227 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 503 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 167 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 477 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 753 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 311 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 607 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1668 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 279 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1905 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 53 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.3 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 69 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 46 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 64 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 137 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.36 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 22 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 9 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 10 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 24 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 31 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 18 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 30 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 77 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 14 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 81.31 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 347 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 319 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 54.45 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.4 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 86 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.5 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 24.3 | 45 | OK |
| The big map dragged: the longest frame (ms) | 167 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 24.3 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 24.9 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 0 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 4.1 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.58 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 0 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 4.7 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.21 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 14 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 24 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.11 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.04 | not judged |  |

Against the 2026-12-03 run: phone total at DRIVE 606 -> 600, after 2 km through the centre 783 -> 770, at the Raadi stage 453 -> 434, through Tallinn's old town 692 -> 753 (budget 760, close), along the Pirita-Kose lap 504 -> 503. Grew over 10 %: top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame 272 -> 607 (budget 800); top graphics level along the Raadi stage: triangles in a frame (thousands) 1300 -> 1668 (budget 3200); top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame 252 -> 279 (budget 400); desktop drive: longest the game was busy without a break (ms) 39 -> 53 (budget 150); phone drive: longest gap between frames (ms), not judged 53 -> 64; lap drive: frames that sent over 1.1 megapixels of pictures 1 -> 3 (budget 10); Pirita lap drive as a phone: times the game was busy for over 33 ms 0 -> 1 (budget 4); Pirita lap drive as a phone: longest the game was busy without a break (ms) 29 -> 77 (budget 100); velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged 277 -> 319; Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 2 -> 3; Tallinn map spots: the longest frame under GETTING READY (ms), not judged 73 -> 86; the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 21.3 -> 24.3 (budget 45); phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE 3 -> 4 (budget 5). Raadi stage top-level pieces flip between ~275 and 607 run to run (607 on 2 Dec too): which of the three views is heaviest. The rest are in the ranges these figures swing between runs alone.

Boards: Tartu 30 records, 9789 laps compared, nothing stands out; the server refused 29 drag runs in the last 24 h (of its last 50). Tallinn 30 records, 2513 laps compared, nothing stands out.

Commits on main since the previous run (56):

- 96b935e Drag: a race goes on through a room restart (a deploy): the pages tell the new room their run, so the other car's feed, both runs' figures and the history come back; the other car carried on at its last speed when its feed stops mid-strip (Martin 3 Dec 2026) (#1407)
- 7f98d14 Drag: other pairs fade in once their car is 5 m down the strip, also while we wait on the line (#1406)
- a089f20 Drag strip: a lane's start halo takes a car driven in under 100 km/h (was 79) (#1405)
- 10324e4 Drag: on phones, waiting on the line, the tree and LAUNCH REVS sit above BRAKE (Martin 3 Dec 2026) (#1404)
- e351354 Garage circuit cards: names and KM line shrink to fit their card (#1403)
- 020b723 Drag: other pairs' cars not drawn on the line, faded in once our car is 5 m down the strip; never another pair's tree lights; the opponent always its whole car, never the block (Martin 3 Dec 2026) (#1402)
- dfabafd Drag: on phones the CHALLENGE player list widens the card a little and uses smaller rows so names fit (Martin 3 Dec 2026) (#1401)
- 70b1565 Drag: the line's WAITING FOR AN OPPONENT card drops ANYONE WHO PULLS IN THE OTHER LANE RACES YOU (Martin 3 Dec 2026) (#1400)
- d8c27d4 Drag: a tap on the phone's BRAKE or GAS after a race no longer puts the result card (REMATCH, REPLAY, SLIP, NEW) away (Martin 3 Dec 2026) (#1399)
- e7aaee7 Drag: room stands of up to 5 s no longer refuse honest runs (SEEN_LAG 6 s, CLOCK_OVER 6.5 s); refusals since #1393 restored (#1398)
- 1458578 Live Ülenurme drag column: who races, who waits (RACE), results for a minute (#1394)
- 1a0db49 Tallinn's bus wears TLT's white and teal; Tartu's stays red (Martin 3 Dec 2026) (#1397)
- 551e6e8 Stats: drag strip section on /stats (Martin 3 Dec 2026: "Add drag race stats") (#1396)
- fe748b1 Drag: while leading a race of two, an arrow 45° back towards the other lane with the gap in metres beside the car (Martin 3 Dec 2026) (#1395)
- debc5ae Drag: honest runs no longer refused as "fast" when the room stands still; refused times since launch restored (Martin 3 Dec 2026: "why dnf? i won") (#1393)
- f07bb85 One name online once: a second player asking for a name somebody online has drives as it with a number after it (Kompott2), a rename to one is refused and the garage box says NAME IN USE (Martin 3 Dec 2026: two Kompott at once) (#1392)
- 93fe1e3 Drag: challenge notices sit under the lap timer; line panel says WAITING FOR AN OPPONENT (#1391)
- 06957f5 Drag strip open to everyone, with a clean slate: drag times, LAST DRAG RACES and their replays wiped once on the server (Martin 3 Dec 2026) (#1390)
- facaa6a Drag: result card's buttons in one compact row on phones, BACK TO THE LINE and the slip tab away under it (Martin 3 Dec 2026) (#1389)
- 5334890 Drag strip: tyres stand on the runway, not sunk into the worn band (Martin 3 Dec 2026) (#1388)
- d34c525 Drag strip: an upshift from under the car's shift window takes longer; the shift light shows the window (#1384)
- 223d14f Drag: replay button on LAST DRAG RACES, line panel's LEAVE becomes a round ✕ (Martin 3 Dec 2026) (#1387)
- c110e07 Velodrome: no see-through holes round its edge (the map's coarse ground showed through gaps) (#1386)
- c0fd1f8 Phone hitches after a car change at the velodrome: fading ghosts and DRIVE's shaders built inside a frame, shared car materials freed by the change (Martin 3 Dec 2026) (#1385)
- cc4cf82 Drag: own car back after leaving a replay early; REMATCH survives a server restart (Martin 3 Dec 2026) (#1383)
- a742c3b Online list kept through a deploy or a blip, not blank and OFFLINE (Martin 3 Dec 2026) (#1382)
- 41343cd Velodrome: 20 cm give on the finish arch's outer tower (#1381)
- 0ebd71b Velodrome: 1 m of room past the outside border by both grandstands (#1380)
- 15f4b01 Velodrome: no thin line over the field ramp out of the underpass (#1379)
- f69e04a Race on desktop: time gap to the car behind, bottom middle (#1378)
- 3cf27c6 Race win: a short, quiet synthesised fanfare when the local player wins a race (P1 of 2+), Toomemägi and velodrome (#1377)
- c8cf227 Velodrome: penalty loop upright again (sheared so its low-side hoop meets the bank), lap counter always beside the race card, +0.5 m outside border by the grandstands (#1376)
- db92607 Hotlap split at the line says LAP, not FINISH (Martin 3 Dec 2026: not to be confused with a race's finish) (#1375)
- deee783 Velodrome race: laps to go on the gantry, car body leans with the bank, no Rocket or bus, no record line over racers (#1374)
- 7bc7484 Velodrome races: R keeps racing (the judge goes back with the car), off the velodrome named as that (#1373)
- 0e75920 Race start vote: 4 votes for 8 to 10 drivers (#1372)
- 5a647e4 Velodrome race: loop leans with the track, engine held in the loop, 5 LAPS before the start, lap counter beside the race card on desktop, notices under the lap panel, no record banners mid-race (#1371)
- 6ef6067 Velodrome races survive a deploy mid-race; a gap over the line keeps its lap; loop credit no more than owed (#1370)
- 121b9b8 Tallinn races on the velodrome for everyone (Martin 3 Dec 2026) (#1369)
- 031e871 Velodrome race: penalty loop mid-straight with the loop shown ahead, lap counter top right, lap timer in races (#1368)
- e166f22 Drag strip on phones: shift buttons over the left steering button, rev counter over the right one; round map off meanwhile (Martin 3 Dec 2026) (#1367)
- 836503f Drag: R in the replay goes back to the line, REMATCH vs NEW OPPONENT, NO RESULT when both connections drop, live CHALLENGE list (#1366)
- 009ed87 Velodrome races: one ?vrace=1 start vote starts the race by itself (Martin 3 Dec 2026: testing with others online) (#1365)
- 2a66272 Tallinn races on the velodrome behind ?vrace=1: 5 laps, grid in reverse order, penalty loops (Martin 3 Dec 2026) (#1364)
- 5eb71d3 Tallinn races on the velodrome behind ?vrace=1: 5 laps, grid in reverse order, penalty loops (Martin 3 Dec 2026) (#1363)
- c42c6c3 Drag cones: a very slight speed loss for hitting one, less for a brush (#1362)
- ee5864d Drag strip: a light worn band down the middle of each lane, fading to the finish (#1361)
- 1eb6bb1 Drag strip cones: 90 cm on a broad square foot, knocked flying by any car (#1360)
- 5d0169c Drag launches: one rule for every way off the line, keys get a short ease, pads and wheels feather themselves (Martin 3 Dec 2026) (#1359)
- edb0d50 Drag launch: the clutch-slip cap holds the drop revs all through the window (Martin 3 Dec 2026) (#1358)
- f7c2540 Drag strip: no traction control at any speed or revs (Martin 3 Dec 2026) (#1357)
- f7a9fc5 Drag strip: clock follows real time in slow motion, put on the line from just over it, R in a run back to the line (#1356)
- c112728 Drag strip: launch revs matter for rear-driven cars, idle creep in first, A in the start hold goes into gear (#1355)
- be6effd Drag: slip shows the gap to this car's best and the strip's record; SHIFT UP! after 2 s on the limiter (#1354)
- 2013e3c Old tabs load the new build only after 5 minutes untouched in the garage (#1353)
- 5504f81 Drag strip: the darkened patch goes, the tyre marks stay (#1352)

## 2026-12-05 (main ec75460, run 01:18 UTC)

111 of 113 judged figures inside budget, 2 OVER, run alone (machine: 0.16 cores taken by other work). Both OVERs are run-to-run noise, not a commit (see below); no PR.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 114 | 230 | OK |
| Phone graphics card at DRIVE | 239 | 250 | OK |
| Phone JS heap at DRIVE | 266 | 420 | OK |
| Phone total at DRIVE | 619 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 635 | 740 | OK |
| Phone graphics card peak in a map jump | 277 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 2 | 20 | OK |
| Phone graphics card peak during the car changes | 256 | 250 | OVER |
| Phone total after 2 km through the centre | 767 | 870 | OK |
| Phone graphics card peak through the centre | 400 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 451 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 232 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 548 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 168 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 444 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 701 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 311 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 275 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1300 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 249 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1811 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 1 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 105 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.1 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 3 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.2 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 166 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 43 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.4 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 56 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 37 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 135 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.76 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 28 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 13 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 2 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 32 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 8 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 29 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 8 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 86 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 29 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 34 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 34 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 22 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 348 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 311 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 54.86 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.9 | 0.6 | OVER |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.4 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 8 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 123 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.9 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 31.2 | 45 | OK |
| The big map dragged: the longest frame (ms) | 200 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 23 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 34.5 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 3 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 6.7 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.6 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 6 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 9.3 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.21 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 14 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 46 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.11 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 4 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.16 | not judged |  |

The two OVERs:
- Phone graphics card peak during the car changes 256 (budget 250), with the graphics card at DRIVE 239 (227 the night before). Re-measured with the phone pass alone, twice each: main ec75460 read 244 and 244 (DRIVE 227, 227); the previous night's 96b935e read 249 and 256 (DRIVE 232, 239). The same commit swings 12 MB, so it is which Valli street front got painted before the reading, not the drag commits. Anderson's banner (#1416) is one paintScale()d canvas.
- Tallinn map spots, most megapixels sent inside one drawing after GETTING READY 0.9 (budget 0.6): the flaky Lennusadam reading known since 30 Nov (0.9 on some full runs, 0 when isolated); nothing in the last 24 h touched Tallinn.

Against the 2026-12-04 run: phone total at DRIVE 600 -> 619, after 2 km through the centre 770 -> 767, at the Raadi stage 434 -> 451, through Tallinn's old town 753 -> 701, along the Pirita-Kose lap 503 -> 548. Grew over 10 %: phone graphics card growth after 3 car changes and back to the first car 1 -> 2 (budget 20); desktop drive: longest the game was busy without a break (ms) 53 -> 105 (budget 150); desktop drive: longest gap between frames (ms), not judged 69 -> 166; lap drive: times the game was busy for over 16 ms, not judged 22 -> 28; lap drive: frames whose game code took over 16.7 ms, not judged 9 -> 13; stage drive: times the game was busy for over 25 ms 1 -> 2 (budget 8); stage drive: game code in a frame, the longest (ms), not judged 24 -> 29; Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 4 -> 8 (budget 8); Pirita lap drive: longest the game was busy without a break (ms) 31 -> 35 (budget 100); Pirita lap drive: times the game was busy for over 16 ms, not judged 18 -> 29; Pirita lap drive: game code in a frame, the longest (ms), not judged 30 -> 34; Pirita lap drive as a phone: times the game was busy for over 25 ms 3 -> 7 (budget 8); Pirita lap drive as a phone: times the game was busy for over 33 ms 1 -> 2 (budget 4); Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 14 -> 22; Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 3 -> 8; Tallinn map spots: the longest frame under GETTING READY (ms), not judged 86 -> 123; Tallinn map spots: the longest GETTING READY after a jump (s), not judged 4.5 -> 5.9; the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 24.3 -> 31.2 (budget 45); the big map dragged: the longest frame (ms) 167 -> 200 (budget 350); the big map dragged: a tile painted (ms), not judged 24.9 -> 34.5; 60 players online: the online code's most in one stretch (ms) 4.1 -> 6.7 (budget 12); a race of 30: the online code's most in one stretch (ms) 4.7 -> 9.3 (budget 12); a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 24 -> 46; a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 1 -> 4. The timing figures rose across both cities, Tallinn ones included that no commit touched, and the whole run took about 60 min (30 the nights before): a slower container tonight rather than the drag commits. Pirita lap busy over 25 ms sits at its budget (8 of 8): worth watching on the next run.

Boards: Tartu 30 records, 9990 laps compared, nothing stands out; the server refused 18 drag runs and 32 jumps in the last 24 h (of its last 50). Tallinn 30 records, 3119 laps compared, nothing stands out; 1 clock refusal; lap clock 17 of 10125 laps outside the leeway.

Commits on main since the previous run (15):

- ec75460 Drag strip: tyre marks whole again (laid on the runway's own laid surface, not under it) and baked from all 2480 logged runs (Martin 4 Dec 2026: "some holes here ... perhaps take the latest?") (#1422)
- fc7e19a Drag timeslip sits low on the right on desktop so more of the ÜLENURME DRAG list shows above it (Martin 4 Dec 2026: "shift the slip a bit lower on desktop"); phones unchanged (#1421)
- 1ecf9e6 Drag strip: its worn rubber and tyre marks show again, laid at the strip lines' 3 cm (Martin 4 Dec 2026: "skid marks have disappeared on drag") (#1420)
- 298ab90 Drag: CHALLENGE SENT notice kept under the strip's own panel (#1419)
- bbf8d83 Drag: an electric car picked in the garage while on the drag line is no longer held on that line; TOOMEMÄGI, H and jumps move it again (Martin 4 Dec 2026) (#1418)
- 15227fb Drag strip: Anderson's banner on the start arch, clickable, own counter on /andersons (#1416)
- 91bac8b Drag series: two numbers a pair in the live ÜLENURME DRAG column, and ME / their name over a big neon score on the outcome card (Martin 4 Dec 2026) (#1417)
- bade6f7 Drag photo finish: a car over the line sideways is shown as it crossed, turned and with its foremost corner on the line (Martin 4 Dec 2026) (#1415)
- 846bded Drag: change car in the garage until the lights go out, the race held and started again (Martin 4 Dec 2026) (#1414)
- 2e1842d Drag panel: the strip's record in the same car and its holder under this car's best (Martin 4 Dec 2026) (#1413)
- c1cfc21 /stats online list: drag racers and those done with a run under a minute ago in one drag group (#1412)
- f8ce1ad Drag challenge from Tallinn: ACCEPT blurs the road over as the city button does and the Tartu page wakes on the strip's line (Martin 4 Dec 2026) (#1411)
- eb1981d Drag: the running score of back-to-back rematches between two drivers (1-0, 2-0, 3-1) on the result card, the rematch question, the line and GET READY (Martin 4 Dec 2026) (#1409)
- e65862d Drag: a ▶ on each car's best quarter mile on LAP TIMES plays the race it was driven in, kept with the board's replays (Martin 4 Dec 2026) (#1410)
- f540612 Drag: a thumbs up for the opponent after their name on the race's outcome card (Martin 4 Dec 2026) (#1408)

## 2026-12-06 (main 69bbd98, run 01:19 UTC)

110 of 113 judged figures inside budget, 3 OVER, run alone (machine: 0.18 cores taken by other work). No commit found behind any of the three; no PR.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 115 | 230 | OK |
| Phone graphics card at DRIVE | 237 | 250 | OK |
| Phone JS heap at DRIVE | 267 | 420 | OK |
| Phone total at DRIVE | 619 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 573 | 740 | OK |
| Phone graphics card peak in a map jump | 278 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 2 | 20 | OK |
| Phone graphics card peak during the car changes | 254 | 250 | OVER |
| Phone total after 2 km through the centre | 773 | 870 | OK |
| Phone graphics card peak through the centre | 400 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 462 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 232 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 517 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 168 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 446 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 718 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 311 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 379 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 576 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 275 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1300 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 216 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1790 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 48 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 1 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 9.2 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 106 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 53 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 8.5 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 72 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 8 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 53 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 135 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.36 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 41 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 22 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 45 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 6 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 38 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 2 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 20 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 38 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 47 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 88 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 20 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 36 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 42 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 28 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 350 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 0.91 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 308 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 55.18 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.9 | 0.6 | OVER |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 4.8 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 12 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 131 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 7.1 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 23.3 | 45 | OK |
| The big map dragged: the longest frame (ms) | 183 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 22.1 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 21.7 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 9 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 16.5 | 12 | OVER |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 1 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 2 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 6 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 8.1 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 1 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 5.66 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 8 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 102 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.11 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 4 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.18 | not judged |  |

The three OVERs:
- Phone graphics card peak during the car changes 254 (budget 250): the same swing as the 5 Dec run (244 to 256 on one commit, depending on which Valli street front is painted before the reading). Graphics card at DRIVE 237 (239 the night before).
- Tallinn map spots, most megapixels sent inside one drawing after GETTING READY 0.9 (budget 0.6): the flaky Lennusadam reading known since 30 Nov (0 when isolated); 5 Dec read the same.
- 60 players online, the online code's most in one stretch 16.5 ms (budget 12), one frame where the online list's refresh (people.js refresh 7.7 ms), other cars' skid marks (4.5) and their engine sound (4.3) fell together. Re-measured alone with tools/crowd-hitch.cjs n=60 secs=40, main 69bbd98 against the previous night's ec75460 alternately: main 10.4, 11, 7.3, 17.2, 10.9, 6.5 (and 7, 23.2 in a first loop right after the dev server started); ec75460 9.3, 7.7, 8.9, 9.5, 11.3. Main reads a little spikier (3 of 8 over 12 against 0 of 5), but the only online-code changes in the 24 h (Pärnu's third city in people.js's other-city line, velodrome lap logging) add no work per frame, and another thread's run at 0c0abe3 (18:16 UTC 5 Dec) read it over too. Worth watching on the next runs; if it stays over, bisect with crowd-hitch.cjs (40 s a run).

Against the 2026-12-05 run: phone total at DRIVE 619 -> 619, after 2 km through the centre 767 -> 773, at the Raadi stage 451 -> 462, through Tallinn's old town 701 -> 718, along the Pirita-Kose lap 548 -> 517. Grew over 10 %: desktop drive: game code per frame, 95th percentile (ms) 8.2 -> 9.2 (budget 12); phone drive: longest the game was busy without a break (ms) 43 -> 53 (budget 150); phone drive: time in busy stretches over 50 ms (s) 0 -> 0.05 (budget 1.2); phone drive: game code per frame, 95th percentile (ms) 7.4 -> 8.5 (budget 10); phone drive: longest gap between frames (ms), not judged 56 -> 72; lap drive round the race track: times the game was busy for over 25 ms 4 -> 8 (budget 8); lap drive: longest the game was busy without a break (ms) 37 -> 53 (budget 100); lap drive: frames whose game code took over 33 ms 0 -> 1 (budget 2); lap drive: frames that sent over 1.1 megapixels of pictures 1 -> 2 (budget 10); lap drive: times the game was busy for over 16 ms, not judged 28 -> 41; lap drive: frames whose game code took over 16.7 ms, not judged 13 -> 22; lap drive: game code in a frame, the longest (ms), not judged 25 -> 45; stage drive: times the game was busy for over 25 ms 2 -> 6 (budget 8); stage drive: times the game was busy for over 33 ms 0 -> 3 (budget 4); stage drive: longest the game was busy without a break (ms) 32 -> 38 (budget 100); stage drive: frames whose game code took over 33 ms 0 -> 2 (budget 2); stage drive: times the game was busy for over 16 ms, not judged 8 -> 20; stage drive: game code in a frame, the longest (ms), not judged 29 -> 38; Pirita lap drive: longest the game was busy without a break (ms) 35 -> 47 (budget 100); Pirita lap drive as a phone: times the game was busy for over 33 ms 2 -> 3 (budget 4); Pirita lap drive as a phone: longest the game was busy without a break (ms) 34 -> 42 (budget 100); Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 22 -> 28; Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) 3.4 -> 4.8 (budget 6); Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 8 -> 12; Tallinn map spots: the longest GETTING READY after a jump (s), not judged 5.9 -> 7.1; 60 players online: times the online code kept the page busy for over 5 ms in 40 s 3 -> 9 (budget 10); 60 players online: the online code's most in one stretch (ms) 6.7 -> 16.5 (budget 12); 60 players online: the online code per frame (ms), not judged 0.6 -> 1; 60 players online: times the game was busy for over 25 ms, not judged 0 -> 2; new kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card 0 -> 1 (budget 1); new kinds of car: most model in one frame (MB), not judged 2.04 -> 5.66; a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 46 -> 102; the machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged 0.16 -> 0.18. The timing figures rose across Tartu's lap and stage too, which the Pärnu and car commits do not touch (Pärnu is behind ?audru=1): lap busy over 25 ms is at its budget (8 of 8) and the stage at 6 of 8. "New kinds of car: most model in one frame" 2.04 -> 5.66 MB (frames over 3 MB at 1 of 1) may be the LFA or Murciélago models if the crowd's kinds include hidden cars: worth a look.

Boards: Tartu 30 records, 10165 laps compared, nothing stands out; the server refused 50 jumps of its last 50 in 24 h. Tallinn 30 records, 3528 laps compared, nothing stands out; refused clock 1, car 2; lap clock 30 of 7552 laps outside the leeway (one +206.76 s).

Commits on main since the previous run (45):

- 69bbd98 Pärnu: house fronts along the main roads and every centre and resort street (#1467)
- 345a484 Fully manual gearbox in OPTIONS: R N 1 2 ... on A / Z, never shifts by itself (Martin) (#1466)
- b6b90e8 Audru: the kerb inside the right after the start/finish bend over its whole length (Martin: "Longer kerb") (#1465)
- ed160c6 Pärnu: ten more places painted from the oblique photos (Estonia spas, Ravispaa, Rannastaadion, Muuseum, market hall, Koidula museum, Strand, Uue Kunsti Muuseum, Tervis, Vallikääru song bowl) (#1464)
- 81a54b5 Audru: pit wall's straight end, guardrail and grass after it, full kerbs in two corners, straight white lines (Martin) (#1463)
- 38e4f3d Kerb rattle: varied and about 10 dB louder (Martin) (#1462)
- 4833b77 Pärnu: Mai Selver and two Konsums get their store kits; a sliver no longer drops a whole building (#1461)
- 1716772 Pärnu: the ground beside the roads evened along them, no more stairs at the road edges (Martin) (#1460)
- 287dd0b LFA sound: the revs wind up a bit slower in 1st, and the limiter's bounces are of many lengths and depths (Martin) (#1459)
- 2beb287 Pärnu: five more places, Pärnu Keskus, the bus station, Kesklinna sild, Tervise Paradiis, the Kuursaal (#1458)
- 464d810 LFA and Murciélago: the steadying under brakes starts from 70 km/h, not 90 (Martin) (#1457)
- bb3126c Audru: no shoulder levelling in Pärnu, the waves along both edges and by the pit wall gone (Martin) (#1456)
- 665d304 Velodrome: log every lap's drive and laps given up, penalty loops left out (track 'velo', GET /api/lines?city=tallinn&track=velo) (#1455)
- f2175f7 Kerb rattle: tyres rattle over the Audru circuit's kerbs and the FK kart track's painted kerbs (Martin) (#1454)
- 800f9c6 Pärnu: Ammende villa painted all round, its white picket fence, the promenade's fountain (#1453)
- f897c3a Pärnu: Rüütli street's house fronts, house by house (#1452)
- 6f69c3c Audru: the lidar's real ground back on the levelled third of the lap, tarmac and kerbs paved, kerbs over their whole length (#1451)
- 1686408 Murciélago: a flame from both pipes (spec.exhaust.twin) (Martin) (#1450)
- 7cc6de8 Audru: the black gantry bare, no neon lines and no START · FINISH banner (#1449)
- dbcbc6e Murciélago: the tail stays in when the brakes go on at speed with a little steering, as on the LFA (#1448)
- f274d17 LFA: the tail stays in when the brakes go on at speed with a little steering (#1447)
- 1b42040 Murciélago sound: the LFA's raw, mechanical changes (stagger, bank strengths, rougher, rasp, low resonance) (Martin) (#1446)
- 02eaf33 Murciélago: limited-slip differentials on the power (#1445)
- 89af4c6 Pärnu river mouth: the mole's boulders and light, the yacht harbour's piers and boats, Ammende and Kuursaal colours (#1444)
- 6362c67 LFA: a manual gearbox that the game shifts, as the Carrera GT's (#1443)
- f0a5cde Audru: black gantry at the line, pit wall's foot straight, spawn before the last corner, no parked cars, lap drives logged (#1442)
- 388b6fa Murciélago: 6-speed manual, shifted for you (Martin) (#1441)
- 3391247 LFA sound: the mechanical note under the wail (#1440)
- b8b4626 Murciélago: front wheels 10 cm out, rears 3 cm (Martin) (#1439)
- 2b85609 Pärnu centre: Endla theatre, the Concert Hall, Port Artur and the Koidula monument in detail (#1438)
- 088e73d Pärnu landmarks: the beach and the old town in detail, real wall colours (#1436)
- 144118b Lamborghini Murciélago (2001) from Martin's scan, hidden until he says launch (#1437)
- 2528a6f Pärnu town baked into the Pärnu city (behind ?audru=1): base map (#1435)
- d8a8165 ERM jump: a Rocket's jumps over 400 m are taken, and a flight out past 950 m from the hall is sent (#1434)
- bc832c5 Audru: the edges on the photo's own white lines, the pit wall a smooth arc beside them (#1433)
- 84a4bc0 LFA wheels: the real five V spokes from Martin's photo, in gunmetal (#1432)
- e3b9d83 Drag strip: tyre marks show at once and cars stand on the runway, not 5 cm into it (Martin 5 Dec 2026: "they appeared just a bit late", "car should not be sunken inside the asphalt") (#1431)
- 3c6a4f2 Lexus LFA sound: more body at low revs, rougher and rawer (Martin) (#1430)
- 53b0a47 Audru: the laid tarmac layer off, the map's own photo tarmac stays (#1429)
- db608c2 Lexus LFA (2012), hidden until Martin says launch (#1428)
- 7930570 Audru circuit: the ground is the air photo itself, no repeating tiles; real kerb stripes, walls, start line (#1427)
- 387eaa2 Audru circuit: smooth edges from the air photo, green grass, tarmac tone, tar lines, ribbed kerbs, furniture (#1426)
- 366dea9 Audru circuit: the pit wall and the black tyre walls from the 2024 lidar (?audru=1) (#1425)
- feb196f Audru circuit: blue and white kerbs and white edge lines where the air photo shows them (?audru=1) (#1424)
- 6d7aa05 Pärnu as a third city with the Audru Circuit, behind ?audru=1 (#1423)

## 2026-12-07 (main a8d8ff7, run 01:22 UTC)

All 113 judged figures inside budget (149 figures in all), run alone (machine: 0.1 cores taken by other work). The three OVERs of the night before (car-change peak, Tallinn spots, 60 online) all read inside: noise, as suspected.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 116 | 230 | OK |
| Phone graphics card at DRIVE | 237 | 250 | OK |
| Phone JS heap at DRIVE | 269 | 420 | OK |
| Phone total at DRIVE | 622 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 678 | 740 | OK |
| Phone graphics card peak in a map jump | 265 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 250 | 250 | OK |
| Phone total after 2 km through the centre | 808 | 870 | OK |
| Phone graphics card peak through the centre | 410 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 473 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 237 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 533 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 177 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 469 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 713 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 321 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 374 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 551 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 540 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1602 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 224 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1764 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 51 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.6 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 71 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 60 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.06 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 69 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 0 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 24 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 127 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.25 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 20 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 7 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 23 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 12 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 26 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 47 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 88 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.38 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 20 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 34 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 19 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 81.31 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 376 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 274 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 55.12 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 521 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.3 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 106 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.8 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 15.9 | 45 | OK |
| The big map dragged: the longest frame (ms) | 117 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 30.3 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 16.4 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 1 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 5.6 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.51 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 10.9 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 17 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 30 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.1 | not judged |  |

Against the 2026-12-06 run: phone total at DRIVE: 619 -> 622; phone total after 2 km through the centre: 773 -> 808; phone total at the Raadi stage (?raadi=1): 462 -> 473; phone total along Tallinn's Pirita-Kose lap (?tln=1): 517 -> 533; phone total at DRIVE in Tallinn (?city=tallinn): 446 -> 469; phone total after 2 km through Tallinn's old town: 718 -> 713
. Grew over 10 %: phone peak in the 5 s after DRIVE, garbage included 573 -> 678 (budget 740); top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame 275 -> 540 (budget 800); top graphics level along the Raadi stage: triangles in a frame (thousands) 1300 -> 1602 (budget 3200); desktop drive: time in busy stretches over 50 ms (s) 0 -> 0.05 (budget 1.2); phone drive: longest the game was busy without a break (ms) 53 -> 60 (budget 150); phone drive: time in busy stretches over 50 ms (s) 0.05 -> 0.06 (budget 1.2); Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 3 -> 4 (budget 8); Pirita lap drive: times the game was busy for over 33 ms 1 -> 2 (budget 4); Pirita lap drive: frames that sent over 1.1 megapixels of pictures 0 -> 1 (budget 10); Pirita lap drive: most megapixels of pictures sent in one frame 1.05 -> 1.38 (budget 2); the big map dragged: frames a second, not judged 22.1 -> 30.3; a race of 30: the online code's most in one stretch (ms) 8.1 -> 10.9 (budget 12); a new phone's first minutes: new shader programs while driving, not judged 8 -> 17
. Of these, the Raadi stage top-level pieces flip 275/540-607 between runs (which view is picked), known since 4 Dec; the phone peak after DRIVE (573 -> 678 of 740) and the centre total (773 -> 808 of 870) are the ones nearest their budgets, likely from the 190E and F40 scanned bodies going live for everyone (#1500, #1502).

Boards: Tartu 32 records, 10320 laps compared, nothing stands out; refused in 24 h jump 5, drag 45. Tallinn 32 records, 3947 laps compared, 1 worth a look: the race finish leeway nearly used by ordinary finishes (99 in 100 within +1.06 s of +1.50); refused clock 1, towerlap 1, speed 1; lap clock 31 of 5988 outside the leeway (one +206.76 s, as before).

Commits on main since the previous run (53):

- a8d8ff7 F40: the seam from the engine lid to the roof clean and crisp (#1520)
- 5a986e5 Velodrome line lighter on a phone's graphics card: band on the line only, no per-pixel grain on phones (#1519)
- 42057e2 F40 scanned body, round 4: stop lamp, engine under the cover, both flanks smooth (#1518)
- ea4b19d Audru: worn racing line and tyre marks, worn kerbs (#1517)
- 66e132a 190E: tail lenses a touch less contrast between ribs, bands and cell dividers (#1516)
- d32dfef Audru: 13 kerbs' white lines on the photo's kerb paint edge (#1515)
- 9f95fae ERM jump board: a landing up a bank is taken (ElvaJonn's 650 m was refused 'landing') (#1514)
- 5641354 190E: amber lamp ends, round tailpipes under the bumper, clean window edges, flush lighter rims (#1513)
- 63c78a6 Cars fly off sharp-topped hills on their arc instead of sticking to them (Pärnu) (#1512)
- 6afb44c 190E: tail lenses in relief, three narrow ribs proud of two set-in bands, finer lens detail (#1511)
- 6c998fc Audru: the hairpin's inside line on Martin's drawn line (#1510)
- bf8ad84 190E: boot lid's rear edge more level across the car, star badge smaller (#1509)
- 9fde33e 190E: tail lights with three ribs and a dark border above and below, boot lid and roof one even black (#1508)
- 000f1c3 Pärnu: Mud Baths map star, Mud Baths + garden + Suve Steffani rebuilt, Audru star (#1499)
- 9b56d7a LFA sound: a touch more meat in the lows and lower mids (Martin) (#1507)
- 48f03d5 Anderson's page leads with both ads together, then each one (#1506)
- bf07924 Audru: a touch of blue back in the kerbs (#1505)
- 840d7ff Audru: Tartu-like grass, straight left line after the hairpin (#1504)
- b7f8083 Lap lines lighter on the graphics card: velodrome shares Pirita's shaders, no invisible band quads (#1503)
- 973bb77 F40: the scanned body live for everyone, garage pictures from the scan (#1502)
- 2e99e5d Audru: both edges of the whole lap on the photo's white lines, smoothed (#1501)
- 28cc9f9 190E: scanned body live for everyone, lighter pictures for phones (#1500)
- d0d1a89 Audru: left edge on the photo's white line (hairpin inside, both sides of the last corner), kerbs 30 cm wider (#1498)
- 412d4c3 Audru: the pit buildings to the paddock from Martin's photos (tower, garages, red stairs) (#1497)
- bcc22ad ERM jump board goes when the car is put elsewhere (H, R, map, START, garage) (#1496)
- 5c83061 F40 scan (?off=100): closed dark wheel wells, no red dots on the side windows, engine cover one tone (#1495)
- 91b9756 GT3 RS: clean tail with one smooth light bar, lettering, and Y-spoke wheels from the photo (#1493)
- 10b6cf4 GT3 RS: less of a clean synth whine as the revs fall off the throttle (#1494)
- fe5d3de 190E scan (?off=100): twin tailpipes end level, the box beside them removed (#1492)
- 0865a13 Velodrome: worn racing line and tyre marks baked from 472 logged drives (#1491)
- 2ec895a 190E scan (?off=100): polished 15-spoke wheels from Martin's photo, older front plate, simpler headlamps, clean mirrors (#1490)
- a92e596 Audru: kerbs and edge lines no longer sink under the ground as the car comes (#1489)
- c429a69 Audru: the right white edge line straight beside the pit wall's end (#1488)
- 13db83d Audru: the right edge's glow straight beside the pit wall's straight end (#1487)
- 610f1d8 F40 scan (?off=100): pipes in the gap, taller rear panel, bigger tail lamps, upright front lamps, clean louvres (#1486)
- 3417fd3 stats: Tallinn's online races described as the velodrome's five laps, its limits per city (#1485)
- 4ee7911 Audru: pit wall one straight line from lap point 88 to its end (#1484)
- faa29de Audru: pit wall runs straight in to its end, guardrail curves out of it (#1483)
- a7cb96f Audru corner cut in two steps: free to 1.5 m, +2 s to 2.5 m, +5 s beyond (#1482)
- 9cd3e16 Lexus LFA live for everyone (#1481)
- 1a0a371 Kerb sound: a solid vibration instead of a rattle (Martin) (#1480)
- a50f825 Porsche 911 GT3 RS (992, 2023), hidden: scanned body, bronze centre-lock wheels, grip x1.1 and wing downforce, flat-six sound (#1479)
- a06cd20 190E: Martin's scanned body as its new look, only with ?off=100 for now (lowered as his own car, its 15-slot wheels) (#1478)
- d10ff74 Toomemägi: even bank foot at the Vallikraavi apex, pavement without teeth (#1477)
- 89eaffd F40: scanned body from Martin's scan, only with ?off=100 for now (#1476)
- 234d9e1 Drag strip: tarmac a touch lighter, and no tyre marks by the finish (full until 70 m before the line, none from 50 m before it on) (Martin 6 Dec 2026) (#1475)
- af9b993 K switches the gearbox between AUTOMATIC and MANUAL while driving (#1474)
- a05b174 Kerb rattle higher and quicker; Audru apex cut from 1 m inside (Martin) (#1473)
- aeb94bd Audru: corner cut penalty from 1 m past the inside line (was 2 m) (#1472)
- 1670cf7 Garage: new car picker (Martin's mockup 3g), the picked car big on the left and every car as a tile in three columns, in lilac (#1470)
- 3e9274b Audru: log the drives of stealth-mode laps and the hidden cars too (#1471)
- ed24236 Audru: cones fly when hit, +5 s for a corner cut over 2 m inside, no short cuts left (#1469)
- 106c138 Drag strip tarmac: one surface down the whole strip, darker asphalt with grain and rubbered lanes (#1468)

## 2026-12-08 (main ffe5a7c, run 01:19 UTC)

112 of 113 judged figures inside budget (149 figures in all), run alone (machine: 0.02 cores taken by other work). One OVER: 60 players online, the online code's most in one stretch, 13.2 ms of 12. Reran alone with crowd-hitch.cjs n=60 secs=40, four times each on main and on the previous night's a8d8ff7: main 5, 3.5, 3.3, 2.9 ms; a8d8ff7 3, 3.5, 2.5, 3.9 ms. The 24 h changes in src/net only add a Pärnu bus colour and the rallycross line upload (once per lap), nothing per frame: noise, as on 6 Dec. No PR.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 114 | 230 | OK |
| Phone graphics card at DRIVE | 236 | 250 | OK |
| Phone JS heap at DRIVE | 271 | 420 | OK |
| Phone total at DRIVE | 621 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 680 | 740 | OK |
| Phone graphics card peak in a map jump | 263 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 250 | 250 | OK |
| Phone total after 2 km through the centre | 800 | 870 | OK |
| Phone graphics card peak through the centre | 408 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 470 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 236 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 534 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 177 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 475 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 714 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 321 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 510 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1530 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 275 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1979 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 35 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.1 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 66 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 41 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 76 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 0 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.98 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 10 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 6 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 24 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 23 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 20 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 26 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 88 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 10 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 26 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 62 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 11 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 371 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 0 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 307 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 53.4 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 39 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 13 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 165 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.3 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 1 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 77 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 3.7 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 10.8 | 45 | OK |
| The big map dragged: the longest frame (ms) | 83 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 41 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 11.4 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 1 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 13.2 | 12 | OVER |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.43 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 1 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 10 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 2 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.04 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 15 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 24 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.02 | not judged |  |

Against the 2026-12-07 run: phone total at DRIVE 622 -> 621. Grew over 10 %: top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame 224 -> 275 (budget 400); top graphics level in the Pirita lap's woods: triangles in a frame (thousands) 1764 -> 1979 (budget 2100); phone drive: longest gap between frames (ms), not judged 69 -> 76; lap drive: pictures sent to the graphics card (megapixels) 127 -> 141 (budget 165); lap drive: frames that sent over 1.1 megapixels of pictures 1 -> 2 (budget 10); lap drive: most megapixels of pictures sent in one frame 1.25 -> 1.98 (budget 2); Pirita lap drive as a phone: longest the game was busy without a break (ms) 35 -> 62 (budget 100); velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged 274 -> 307; the big map dragged: frames a second, not judged 30.3 -> 41; 60 players online: the online code's most in one stretch (ms) 5.6 -> 13.2 (budget 12); a new phone's first minutes: most megapixels of pictures sent inside one drawing 0.02 -> 0.04 (budget 0.6); a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 0 -> 1.

Commits on main since the previous run (26):

- ffe5a7c Audru kerbs: Estonian flag bands (white, black, blue) read off the air photo, 20 cm narrower, rounded slabs (#1543)
- 79f3f59 Audru rallycross: new finish/timing line after the hairpin and his two checkpoints (#1546)
- 66f1ca5 Audru rallycross: lorry tyre walls where the air photos show them, grass banks, giving stacks, tractor tyre, hairpin gravel fade (#1545)
- f44d690 Murciélago round 5: the deck between the ridges built anew (ridges, sunk louvres, boot cover, four slats) (#1544)
- 7140b98 Velodrome: drive logging for the worn line off (Martin: "line logging is not needed anymore") (#1542)
- 71e237d 4WD hairpin pivot from a standstill turns about the inside rear wheel (#1541)
- 4d66035 LAP TIMES: the group row named REGULAR EVERYDAY NORMAL CARS, in white (#1540)
- 19e45d6 Audru rallycross: every lap's drive logged for its racing line (track 'rx'), stealth pages too (#1539)
- 067be54 Audru: the rallycross track (gravel between Martin's lines, 10 m blends, tyre rows, start corridor spawn, timed lap) (#1538)
- 9675848 LAP TIMES: the five everyday cars in one EVERYDAY CARS row at the bottom of every car table (#1537)
- 2511d23 Murciélago rear, round 4: smooth lamps, the scan's own muffler area, sunk louvres, black underside, still calipers (#1536)
- e46a495 Audru: the drift run taken out (course, scoring, board, button, cones, flags, key steering help) (#1535)
- 0038b12 Audru lap: two checkpoints at the circuit's own sector points (S1 1277 m, S2 972 m, S3 923 m) (#1534)
- 0c60ff4 Murciélago rear: smooth skin back, lamps softer, no band over the pipes (#1533)
- 43316da Tartu map grows west: Tähtvere industrial area, the woods and fields along road 2, Kandiküla and Ilmatsalu tee down to Märja (#1532)
- f1c3bdd Murciélago: rear end as the real car's (lamps, mesh, louvres, bumper, stop lamp) (#1531)
- 5d6d3fc Audru drift: the cones back at the three clips on the lap's road, on the edge line (#1530)
- f84e27f Pärnu bus: Pärnu's own livery (blue with white linden drawings) (#1529)
- 5f8b048 Audru drift: the start line in the first corner with black flags, nothing on the lap's road, and a steering help for keys on the run (#1528)
- 7809049 Tallinn: the Vegtind catamaran at the Linnahall quay, with the Tallinna Transport badge (#1527)
- f8a7715 Audru drift: clips 3, 6, 7 and 8 moved to where the event's street map has them (#1526)
- a8e3104 Audru: a drift run on the street course, scored by itself, with its board (#1525)
- eca39e8 Tallinn bus: Tallinna Transport logo on the back and the upper rear sides (#1524)
- d742afe bZ4X: its turning control moves the drive between the motors, no more pushing wide when floored in a bend (#1523)
- 9eb8766 Murciélago: the viscous coupling works on the axles' speed difference, no more pull straight when floored in a bend (#1522)
- 2a644c3 Anderson's page: a typical day as time on screen, both ads stacked (#1521)
Of these, the Pirita woods top-level figures (1979 of 2100 thousand triangles, 275 pieces) sit inside their usual swing (1984 and 285 on 2 Dec). The lap drive's most megapixels in one frame, 1.98 of 2, is the highest yet (1.25 to 1.76 before): no Tartu lap change in the 24 h commits explains it, but it is the figure nearest its budget; watch it.

Boards: Tartu 32 records, 10534 laps compared, 1 worth a look: Majoraadi Passat 1:53.99 BmwKätlin (lap 19207, 7 Dec), part 2 of 4 in 21.2 s against the best of 150 other Passat laps 23.2 s; race finish car check at most 2.9 s over, of 3; refused in 24 h jump 24, drag 26. Tallinn 32 records, 4313 laps compared, 1 worth a look: the race finish leeway nearly used by ordinary finishes (99 in 100 within +1.19 s of +1.50); record drives sent at most 6.4 s over a limit, of 3; lap clock 41 of 4921 outside the leeway; refused race finish 1.

## 2026-12-09 (main 3ed620a, run 01:18 UTC)

104 of 113 judged figures inside budget (149 figures in all), run alone (machine: 0.12 cores taken by other work). 9 OVER, all judged noise after reruns, no PR:
- Phone graphics card at DRIVE 270 of 250, and with it the car-change peak 283 of 250 and the Raadi stage peak 270 of 240 (the same peak). The phone's menu read light this run (canvases 100, graphics card 87, against about 150 and 120) and DRIVE heavy. Phone-only reruns (perf-budget.cjs stopped after DRIVE, --port 5196): main 248, 241, and 236 from a cold vite cache; 2278407 236, 3f4e72f 236, ffe5a7c (previous night) 235; and ec05988 (the first of the 53 commits) from a cold cache read the same light-menu, heavy-DRIVE way, 254. Start-up timing, not a commit.
- 60 players online 34 of 10 and 17 of 12 ms: crowd-hitch.cjs n=60 secs=40 alternating, main 5, 3, 10 (most 10.3, 6.6, 11.7 ms) against ffe5a7c 2, 11 (8.4, 10.4 ms).
- Lap drive: longest busy 174 of 100 ms (one stepCar stretch) and 10 of 8 over 25 ms: freeze-profile.cjs route=lap alternating, main 29 and 35 ms longest, 2 and 5 over 25 ms; ffe5a7c 78 and 34 ms, 11 and 4.
- Pirita lap as a phone, frames whose game code took over 33 ms, 3 of 2 (an 86 ms garbage collection): by one, and the run's timing figures read high all over (the big map tile painted 18.8 ms against 11.4).
- Tallinn map spots 0.9 of 0.6 at Lennusadam: the known flaky reading.


| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 135 | 230 | OK |
| Phone graphics card at DRIVE | 270 | 250 | OVER |
| Phone JS heap at DRIVE | 273 | 420 | OK |
| Phone total at DRIVE | 678 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 527 | 740 | OK |
| Phone graphics card peak in a map jump | 266 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 283 | 250 | OVER |
| Phone total after 2 km through the centre | 820 | 870 | OK |
| Phone graphics card peak through the centre | 406 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 494 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 270 | 240 | OVER |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 575 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 178 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 485 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 729 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 321 | 400 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 379 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 576 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 269 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1269 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 207 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1756 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 63 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.06 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.3 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 83 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 49 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 1 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 8 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 104 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 10 | 8 | OVER |
| Lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 174 | 100 | OVER |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 135 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.36 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 31 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 20 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 104 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 4 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 33 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 11 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 33 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 39 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 30 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 39 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 88 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 3 | 2 | OVER |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 17 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 81.31 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 348 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 284 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 54.86 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 13 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.9 | 0.6 | OVER |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 5.8 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 4 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 128 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 6.1 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 18.7 | 45 | OK |
| The big map dragged: the longest frame (ms) | 133 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 28.5 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 18.8 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 34 | 10 | OVER |
| 60 players online: the online code's most in one stretch (ms) | 17 | 12 | OVER |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.87 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 2 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 5 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 7 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 15 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 82 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.12 | not judged |  |

Against the 2026-12-08 run: phone total at DRIVE 621 -> 678. Grew over 10 %: phone canvases at DRIVE 114 -> 135 (budget 230); phone graphics card at DRIVE 236 -> 270 (budget 250); phone graphics card peak during the car changes 250 -> 283 (budget 250); phone graphics card peak at the Raadi stage 236 -> 270 (budget 240); desktop drive: longest the game was busy without a break (ms) 35 -> 63 (budget 150); desktop drive: game code per frame, 95th percentile (ms) 7.1 -> 8.3 (budget 12); desktop drive: longest gap between frames (ms), not judged 66 -> 83; phone drive: longest the game was busy without a break (ms) 41 -> 49 (budget 150); phone drive: game code per frame, 95th percentile (ms) 6.7 -> 8 (budget 10); phone drive: longest gap between frames (ms), not judged 76 -> 104; lap drive: longest the game was busy without a break (ms) 25 -> 174 (budget 100); lap drive: times the game was busy for over 16 ms, not judged 10 -> 31; lap drive: frames whose game code took over 16.7 ms, not judged 6 -> 20; lap drive: game code in a frame, the longest (ms), not judged 24 -> 104; stage drive: longest the game was busy without a break (ms) 23 -> 33 (budget 100); stage drive: times the game was busy for over 16 ms, not judged 7 -> 11; stage drive: game code in a frame, the longest (ms), not judged 20 -> 33; Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 2 -> 7 (budget 8); Pirita lap drive: longest the game was busy without a break (ms) 26 -> 39 (budget 100); Pirita lap drive: most megapixels of pictures sent in one frame 1.05 -> 1.39 (budget 2); Pirita lap drive: times the game was busy for over 16 ms, not judged 10 -> 30; Pirita lap drive: game code in a frame, the longest (ms), not judged 26 -> 39; Pirita lap drive as a phone: times the game was busy for over 25 ms 3 -> 7 (budget 8); Pirita lap drive as a phone: times the game was busy for over 33 ms 1 -> 3 (budget 4); Pirita lap drive as a phone: longest the game was busy without a break (ms) 62 -> 88 (budget 100); Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 11 -> 17; Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) 3.3 -> 5.8 (budget 6); Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 1 -> 4; Tallinn map spots: the longest frame under GETTING READY (ms), not judged 77 -> 128; Tallinn map spots: the longest GETTING READY after a jump (s), not judged 3.7 -> 6.1; the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 10.8 -> 18.7 (budget 45); the big map dragged: the longest frame (ms) 83 -> 133 (budget 350); the big map dragged: a tile painted (ms), not judged 11.4 -> 18.8; 60 players online: times the online code kept the page busy for over 5 ms in 40 s 1 -> 34 (budget 10); 60 players online: the online code's most in one stretch (ms) 13.2 -> 17 (budget 12); 60 players online: the online code per frame (ms), not judged 0.43 -> 0.87; a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 1 -> 5 (budget 10); phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE 2 -> 4 (budget 5); phone, shaders built the iPhone way: most such programs in one frame 1 -> 2 (budget 2); a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 24 -> 82; the machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged 0.02 -> 0.12.

Boards:

BOARDS (Tartu): 34 records (34 drives judged against their car), 10902 laps' split times compared. 1 worth a look:
  raadi passat 1:53.99 BmwKätlin (lap 19207, 2026-12-07): part 2 of 4 in 21.2 s, the best of 158 laps by others in that car 23.2 s
  refused by the server in the last 24 h (of its last 50): speed 1, drag 47, jump 2
  lap clock: 753 laps, the server's clock against the lap time from -3.01 to +3.84 s (98 in 100 within -0.10 to +2.38); leeway -1.50 to +3.50 s, 4 outside
  race finishes: 89, the racer's own time -1.64 to +0.20 s before the server saw the car over the line, at most +0.20 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 4 of 5; car check at most 2.8 s over, of 3
  record drives sent: 238, at most 0.7 s over a limit, of 3
  record drives against where the car was seen: 237, at most 2 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 4684 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). 1 worth a look:
  the race finish's leeway is nearly used by ordinary finishes (99 in 100 within +1.19 s of +1.50)
  refused by the server in the last 24 h (of its last 50): speed 1
  lap clock: 4665 laps, the server's clock against the lap time from -13.55 to +41.64 s (98 in 100 within -0.21 to +2.06); leeway -1.50 to +3.50 s, 28 outside
  race finishes: 41, the racer's own time +0.05 to +1.19 s before the server saw the car over the line, at most +1.19 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 2 of 5; car check at most 0.2 s over, of 3
  record drives sent: 526, at most 0.8 s over a limit, of 3
  record drives against where the car was seen: 525, at most 1 in 100 of the places off the drive (leeway 15), 0 beyond it

Commits on main since the previous run (53):

- 3ed620a Pärnu as a third city: the three-city test, and what it found (rallycross pill in a race, grid tyres, record pill, full room's offer, drag challenge, lap backup) (#1599)
- c6514e9 Drag strip: Enter is REMATCH on the race's outcome card, ACCEPT on a rematch question (Martin, 8 Dec) (#1598)
- 000655c Drag: a car the room still hides is judged as that car (Martin's won race shown as NO WINNER, 8 Dec) (#1597)
- a2157ea Murciélago: plate 666 LMB (Martin, 8 Dec) (#1596)
- de778d3 Murciélago live for everyone (Martin, 8 Dec: "do the perf and lets release the car") (#1595)
- 73f7973 Pärnu Riia mnt, batches 2-4: Riia 149 row, Lidl, Toru-Jüri, Mai Selver, Papiniidu 50, Kamina, Maxima XXX/IKEA, Alevi cemetery gate (#1594)
- ebd78b4 Rallycross: spawn on the gravel before the finish with gravel tyres; light tarmac strip darkened (#1593)
- f1aa152 Pärnu Haigla: painted fronts from his Street View shots, the entrance's name, flags (#1592)
- 905ebb4 Pärnu Riia mnt, batch 1: Kaubamajakas junction (Riia Maja, Mai Ärimaja, Kaubamajakas front, sign pylon) (#1575)
- 289538b Audru rallycross: a red and white tyre wall round the tip of the fork's grass nose (#1591)
- 2c210c1 Audru rallycross: the black gantry over the finish line too (#1590)
- 93ae008 Handbrake: the rear wheels stand still on screen while it is held (#1589)
- d5ccbde Murciélago round 7: the green tail panel on the body's paint, one shine across the tail (#1588)
- 2278407 Pärnu garage: AUDRU RALLYCROSS card beside the circuit's, DRIVE onto its start corridor (#1587)
- bc4d1a1 Audru rallycross on Pärnu's LAP TIMES: laps to the server as track 'rx', checked there by its own rules, RALLYCROSS tab (#1586)
- 5229c1c LAP TIMES: "Regular everyday normal cars" written as the car names are (sentence case, bold italic) (#1585)
- 11d8c14 Majoraadi: no '+5 S FOR THE RESET' text on R in a run (#1584)
- 893a8c5 4WD handbrake pivot: plants the inside rear from a donut, and rolling in up to 10 km/h (#1583)
- 67b378e Pärnu: Endla Theatre map star and spawn, on Akadeemia at Keskväljak facing the theatre over the flag lawn (#1582)
- 1a69295 Audru: grass past the ends of the kerbs too (the grey square past the kerb at 476) (#1581)
- 0ed22b6 Pärnu beach front: Kuursaal, Rannahoone/Sunset, Hedon, Tervise, lifeguard towers and the kiosk square (#1580)
- 61dd4a3 Pärnu: the Sõõrikubaar's red SÕÕRIKUD sign hangs 1.4 m out on its iron arm, lantern over the door (#1579)
- f4b3c2e Murciélago round 6: lamps' inner top corners free, lowest slat in the cover's plane, even steps (#1578)
- 88f41fa Audru: the way in from road 102 to the paddock, and the first hairpin's tyre and plank barrier (#1577)
- 16ec3df Audru: grass right behind every kerb, no grey strip between kerb and grass (#1576)
- 2d9bc4a Pärnu: Papiniidu sild narrowed onto the photo, ramps graded smooth, footpath ramp along Tammiste tee (#1574)
- 3f4e72f Rallycross: corner cut penalties on the inside of every bend (+2 s / +5 s), no markers (#1573)
- 8cc2f8d Pärnu old town, batch 5: Pikk 12a fieldstone house, the church on Aia, Lai 15, Lai 18 (#1572)
- 2dd2f9b Pärnu Tammsaare puiestee fronts, batch 4: Tammsaare 2, 8, 9, Kaks Peika, 11, 22, 24 (#1571)
- 0352e2e Pärnu old town, batch 4: Port Artur 1, the brick warehouse, Pikk 11 and 12, Hommiku 3 (#1570)
- ec4b10f Pärnu Supeluse north half, batch 2: Karusselli café, HØØD, Supelsaksad, Rattarent villa (#1569)
- 2d708cb Rallycross: black gantry over the start, uneven tyre feet, spur wedge tyre wall, tarmac line from the braking point (#1568)
- 5ef62ba Pärnu old town, batch 3: Rüütli 45, 40 and 40a, Pärnu Hotell, Rüütli 18/20/28/31/38/43 from the shots (#1567)
- 73511a5 Pärnu Tammsaare puiestee: two rows of trees, lawn and the walking path in the middle (#1566)
- 22744df Pärnu old town, batches 1-2: Sõõrikubaar, Hospidali lane, town hall corner, Nikolai 7-12 (#1565)
- baf1fc8 Pärnu Supeluse and Suvituse, batch 1: villas, Wasa, kiosk, Villa Johanna, Mere 14 (#1564)
- ce28a6c Pärnu: Rääma sild's ramps graded smooth and its white tied arch (#1563)
- 67c16fb Rallycross: the earth banks drivable from every side (#1562)
- 15bc78e Pärnu: Steffani's terrace fence back on the pavement (#1561)
- d0ac176 Pärnu south of the bridge, batch 5: Lõuna tn east to Kuninga (#1560)
- 96ceac0 Rallycross halo lines, shown by which lap is on (draft for Martin's look) (#1553)
- 062e0ef Pärnu south of the bridge, batch 4: St Elisabeth's walls, Nikolai 24/1, Steffani's terrace, Nikolai 13 (#1559)
- cd0fa33 Pärnu south of the bridge, batch 3: Lõuna tn's north side from the hostel to Nikolai (#1558)
- f16b3e4 Pärnu south of the bridge, batch 2: Akadeemia 7, Kuninga 3a and 1, the villa, the hostel on Lõuna 1 (#1557)
- 48531eb Pärnu south of the bridge, batch 1: flag lawn, towered Akadeemia 1 and Vee 4, library, Akadeemia 5, Endla's sides (#1556)
- e9ef2d2 Pärnu: Jannseni 7a pharmacy office and the green wooden house on Jannseni 9 (#1555)
- b0ee7a0 Pärnu: Kesklinna sild pavements and rails, Tallinna mnt / Jannseni junction (#1554)
- 46be388 Pärnu: signs, lamps and benches off the roads and out of the cycle paths (#1552)
- 366b195 Audru: one spawn for both tracks with Tallinn's floating pills and arrows (#1551)
- 0ed13e9 Rallycross: line and skid marks on its own tarmac, tyre rows set back more, banks drivable from behind (#1550)
- 0148e29 Audru rallycross: racing line baked onto the gravel, damp and dry stretches, corners' line sunk with ridges beside (#1549)
- 3b2b79b Audru rallycross: tractor tyre inside the hook hairpin, lorry stacks' upper tyres set back unevenly (#1548)
- ec05988 Audru: grass behind the kerbs where the map's paved cells showed as asphalt (#1547)
## 2026-12-10 (main 5f66337, run 01:18 UTC)

123 of 126 judged figures inside budget (165 figures in all), run alone (machine: 0.14 cores taken by other work). 3 OVER, all judged noise after reruns, no PR:
- Phone graphics card at DRIVE 254 of 250 and the car-change peak 267 of 250: the light-menu start again (menu graphics card 89, against 138 in reruns). Phone-only reruns (perf-budget.cjs stopped after the car changes, --port 5196): main 241, 236, 236 at DRIVE and 255, 249, 249 at the car-change peak; ffe5a7c (8 Dec) 236, 236 and 250, 249. Same code reading, start-up timing. The car-change peak sits right at its budget on both.
- Phone graphics card peak at the Raadi stage 247 of 240: reruns of the Raadi pass (with the Tartu phone page before it, and alone) read 236 or 241-242 by turns on both main (236 seven times, 241-242 five) and ffe5a7c (236 four times, 242 once). The extra is about 4 MB of buffers (four of 780 KB and two of 260 KB) held or not at the end of the hops. Not a commit.


| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 117 | 230 | OK |
| Phone graphics card at DRIVE | 254 | 250 | OVER |
| Phone JS heap at DRIVE | 284 | 420 | OK |
| Phone total at DRIVE | 655 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 631 | 740 | OK |
| Phone graphics card peak in a map jump | 257 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 267 | 250 | OVER |
| Phone total after 2 km through the centre | 820 | 870 | OK |
| Phone graphics card peak through the centre | 398 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 483 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 247 | 240 | OVER |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 527 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 178 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 476 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 735 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 321 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 350 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 500 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 296 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 614 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 326 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 608 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 664 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 573 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 592 | 650 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 562 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 270 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1275 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 231 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1915 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 69 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.12 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 86 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 41 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 96 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 3 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 132 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.25 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 15 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 8 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 24 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 26 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 9 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 23 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 38 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 86 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 22 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 37 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 84 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 14 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 357 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 290 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 55.18 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 714 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.4 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 109 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.9 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 17 | 45 | OK |
| The big map dragged: the longest frame (ms) | 150 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 30.2 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 17.6 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 7 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 9.3 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.66 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 1 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 5 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 7.3 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 17 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 38 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.14 | not judged |  |

Against the 2026-12-09 run: phone total at DRIVE 678 -> 655. Grew over 10 %: phone peak in the 5 s after DRIVE, garbage included 527 -> 631 (budget 740); top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame 207 -> 231 (budget 400); Pirita lap drive: times the game was busy for over 33 ms 2 -> 3 (budget 4); the big map dragged: the longest frame (ms) 133 -> 150 (budget 350); a new phone's first minutes: new shader programs while driving, not judged 15 -> 17.

Boards:

BOARDS (Tartu): 34 records (34 drives judged against their car), 11162 laps' split times compared. 2 worth a look:
  raadi audi200 1:47.49 BmwKätlin (lap 22327, 2026-12-09): part 2 of 4 in 19.7 s, the best of 97 laps by others in that car 21.8 s
  raadi passat 1:53.99 BmwKätlin (lap 19207, 2026-12-07): part 2 of 4 in 21.2 s, the best of 160 laps by others in that car 23.2 s
  refused by the server in the last 24 h (of its last 50): jump 31, drag 17, clock 1, car 1
  lap clock: 861 laps, the server's clock against the lap time from -2.61 to +3.82 s (98 in 100 within -0.04 to +2.06); leeway -1.50 to +3.50 s, 2 outside
  race finishes: 105, the racer's own time 0.00 to +0.19 s before the server saw the car over the line, at most +0.20 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 4 of 5; car check at most 2.8 s over, of 3
  record drives sent: 283, at most 3.6 s over a limit, of 3
  record drives against where the car was seen: 281, at most 1 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5031 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). 1 worth a look:
  the race finish's leeway is nearly used by ordinary finishes (99 in 100 within +1.19 s of +1.50)
  refused by the server in the last 24 h (of its last 50): speed 2
  lap clock: 4634 laps, the server's clock against the lap time from -2.09 to +12.05 s (98 in 100 within -0.18 to +1.32); leeway -1.50 to +3.50 s, 19 outside
  race finishes: 16, the racer's own time +0.05 to +1.19 s before the server saw the car over the line, at most +1.19 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 2 of 5; car check at most 0.2 s over, of 3
  record drives sent: 547, at most 0.7 s over a limit, of 3
  record drives against where the car was seen: 547, at most 1 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 33 records (33 drives judged against their car), 212 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 247 laps, the server's clock against the lap time from -0.57 to +2.03 s (98 in 100 within -0.01 to +2.01); leeway -1.50 to +3.50 s, 0 outside
  race finishes: 9, the racer's own time +0.04 to +0.13 s before the server saw the car over the line, at most +0.13 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0 s over, of 3
  record drives sent: 203, at most 0.1 s over a limit, of 3
  record drives against where the car was seen: 203, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it

Commits on main since the previous run (81):

- 5f66337 Rallycross: brushing the bottom tyres is a cushion, not the wall (#1680)
- 8172cfe Audru: a circuit hotlap gives way to the rallycross at its line (#1679)
- 39719a4 Audru: the outer lane past the pit exit is tarmac (paved and painted as the circuit's own), pit lane to the track's west side (#1678)
- 54b6450 Share picture: the Pärnu garage with the Audru circuit and rallycross cards (#1677)
- 6678e10 Audru pit garages: drive into any of them, the shut doors gather up as a car heads in (#1676)
- 03017df Test: Audru rallycross lap replays end to end (tools/rx-replay-test.mjs) (#1675)
- 3b0840a Rallycross: 12 s off the outside of a bend or beside a straight, 5 s on a bend's inside (#1674)
- a2854a8 iPhones no longer keep the lap's map while lapping: Pirita-Kose and Audru (Martin, 9 Dec: iPhone 13 reloading "when going on the racetrack") (#1673)
- 97c8bf6 Audru: H goes back to the track the car is on (circuit or rallycross), never from the spawn to the gravel (#1672)
- 3d7c271 Audru rallycross records as the other city's record pill in Tartu and Tallinn (#1671)
- 4807a6f Gravel tyre tracks: soft swept band (look E), Majoraadi and rallycross marks read as gravel (#1670)
- 0b98b79 Audru marshal posts break when our car runs into them: boards, roof, pole and panel fly, solids go, the car goes on slower (#1665)
- fc98009 Audru paddock: GT3 RS sneak peek in three garages, on the apron and under four tents (#1669)
- 20b1ee4 Plank: LINNA a touch darker (#1668)
- bec0b96 Pärnu and the Audru tracks live for everyone, on /stats, test laps wiped (#1667)
- 71a4337 Race START votes cast near a race's end carry on when it closes (#1666)
- 7ac9c85 Garage clickable at once in Pärnu: a queued build that waits (yield 'wait') no longer spins the page (#1664)
- 9bb5d86 Audru pit garages: real insides cut into the wall, the cars whole inside (#1663)
- 7b8d270 Audru paddock: service yard, tents, open pit garages with cars, pit clutter, panel texture on the white walls (#1662)
- 6f5b56c Pärnu: six blue buses (three in the bus station's bays, Bussijaam, Turg, Vana-Sauga) and about 70 parked cars in three town car parks (#1661)
- 109d181 Audru: +2 s for crossing Martin's red line beside the circuit, circuit and rallycross (#1660)
- 6764087 Gantry sign: no trim line across it; the rallycross finish gantry gets the same sign (#1659)
- 2d35731 Rallycross: 5 s off the course allowed, +5 s inside the tractor tyre (#1658)
- 12f9683 Audru: faded textured flag, more top tyres gone (pairs bridged), bottom tyres pulled out, softer side throw, Tallinn pill ground (#1657)
- 8fb242f Audru: belt tone steps every ~20 m; plank behind LINNA in RING's colours, soft (#1656)
- aeb54d2 Audru marshal panels: LED dots in modules (24 across, per-LED and per-module brightness, dark seams); huts a muted brown-mauve (#1655)
- e33185c Audru gantry: truss back on top of the LINNARING sign, sign 10 cm lower (#1654)
- f403de3 Audru race grid on the link road up to the bottom bend; its mouth's cones gone (#1653)
- 32a6cec Audru spawn: car 3 m back and turned a touch right; pills with coloured, lit grounds (#1652)
- c92f032 Audru marshal panels green at rest (yellow flashing at a stopped car); huts a muted brownish plum red, a tad darker (#1651)
- 614509d Audru: belt walls as rows of planking, full black behind the Anderson's banners (#1650)
- 9036a6b Audru: LINNARING plank with a deep sunset behind LINNA, aqua behind RING (#1649)
- b766745 Audru circuit: corner cut toast says PENALTY · +N S (#1648)
- 9f05209 Audru: belt walls faded further and unevenly bleached along their length (#1647)
- 35e81d8 Audru marshal huts: board walls (plank tones, dark gaps, white corner boards), red halfway between pastel and real (#1646)
- d0f743f Audru marshal posts: huts in their real red (kept past the pastel rule), red roof edge and back panel on the open shelters (#1645)
- 32ef394 Gear change sounds on other cars, watched cars and replays (#1644)
- ed9b7de Audru: ten marshal posts at the photos' spots, LED flag panels (yellow before a stopped car, green after) (#1643)
- 66642bc Perf check: a phone's memory in Pärnu (DRIVE at Audru, both tracks, 2 km through the centre) (#1633)
- 00f6103 Audru rallycross: a lap cut behind a tyre wall is cancelled at once; cut seconds say PENALTY (#1642)
- 13d6473 Audru rallycross: black/white tyre stacks not stacked true, a top tyre missing here and there (#1641)
- ab85701 Audru rallycross: tractor tyre without flicker, flag taller with elongated letters (#1640)
- 1f2a593 Audru: the gantry's LINNARING sign on black with the sun badge (#1639)
- b88b927 Papsaare: no 54 ms stall on an Audru lap: the shared ground pictures painted one a step, the shop's walls one a step (#1638)
- 2f9de48 Audru: big LINNARING sign on the start gantry, all steel rails W-beam, belt walls faded and uneven (#1637)
- cc98681 Audru rallycross: bigger LINNARING flag, white/blue sector tractor tyre, apex tyres further in, start gantry removed (#1636)
- 740ca95 Rallycross: more trees and shrubs round the pond, as on his photo (#1635)
- 4d70fb9 Audru: rail band trimmed at both ends, newer steel rails as double W-beams (#1634)
- e92c3f1 Audru: one continuous LINNARING board behind the gravel trap (#1632)
- c2d5a37 Rallycross flag: logo seen from both sides, darker background (#1631)
- 5ed0a82 Rallycross flag: the aqua LINNARING banner's look, logo and letters up (#1630)
- b2f3cea Audru: LINNARING aqua band the whole length of the angled rail, short gaps between logos (#1629)
- cf7f11a Audru: LINNARING aqua for Winbaum, bigger hairpin boards, one big TOREPOOD per board, whole Anderson's, softer wear start (#1628)
- f4c7a6f Rallycross: a bigger, sunken tractor tyre with a LINNARING feather flag (#1627)
- 26d5509 Pärnu perf tests: the Audru circuit keeps its sharp ground while lapping; tools for a phone's memory, draw counts and the rallycross hotlap (#1626)
- efc4652 Pärnu: Papsaare junction by hand: Olerex, roundabout, Circle K, Coop, green noise walls (#1625)
- f34bc51 Rallycross: orange barrier nets on wooden stakes (#1624)
- ce1d12d Rallycross: the first and last tyre walls red and white (#1623)
- 386eb67 Audru: Anderson's lettering larger (banner wider), TOREPOOD day-neon banner E1 on the fast left-hander's boards (Martin's picks, 9 Dec) (#1622)
- 5fb8bad Audru pits: small team and workshop signs over some garage doors on both rows (Martin 9 Dec) (#1621)
- 80317b3 Rallycross tyre walls: black and white in turn, worn, most at the apexes (#1620)
- 5e43807 Audru: pit wall end worn (scrapes, grime), angled rail's straight part past the feed removed, Anderson's ends earlier, Winbaum WM white on black; TOREPOOD day neon looks + banner kind (not on the boards yet) (#1619)
- b4a8a45 Pärnu: the fixes Tartu and Tallinn have (Martin, 9 Dec) (#1618)
- bc4f9a0 Track edge halos fade in and out over a second (Martin 9 Dec) (#1617)
- 58364f4 Rallycross ridges: none across the spawn's island or apron, no cones by the spawn (#1616)
- 4a9a915 Loading screen: bar border and fill with round ends (Martin 9 Dec) (#1615)
- e447988 Audru: Winbaum gaps on the angled rail black, one continuous band (Martin 09:53) (#1614)
- 6be2dee Audru: Winbaum rail banners as one black band (#1613)
- db7e339 Audru banners round 2: rail feed-in, cleaner Winbaum/Anderson's, banners after the cones (#1612)
- 85e9fa1 Rallycross: LINNARING ridges along the bends' cut lines (#1611)
- a8265a9 Rallycross: wider, gradual gravel-to-grass fades (#1610)
- 155bfab Rallycross: a soft 0.5 m gravel fade on the bends' inside, grip to match (#1609)
- 52057d3 Audru races charge corner cuts as hotlaps do (+2 s / +5 s a bend, counted again by the server) (#1608)
- 4ad5a7b Rallycross: the server's car check judges the gravel as gravel; short-cut audit for the course (#1607)
- a7ca2bf Audru: TOREPOOD on all three fast left-hander boards (#1606)
- e55eb45 Audru: sponsor banners round the circuit (Martin, 9 Dec) (#1605)
- e059763 Rallycross gravel edge: narrower spill, clear-cut bend insides, grip on the patches (#1604)
- 2dce207 Rallycross finish gantry: left tower 20 cm further out and giving; the line reaches it, no time off the course under the gantry (#1603)
- fbd69d1 Audru: the grass behind the kerbs slippery, a dip behind inside kerbs, grip read at each wheel (Martin, 9 Dec) (#1602)
- b64c241 Rallycross: gravel scattered out over the grass, more where the racing line runs wide; stones thrown out (#1601)
- 4a50d36 Three cities: the other cities' buttons as a row of their own under the track buttons (Martin, 9 Dec) (#1600)


## 2026-12-11 (main 0fbb6c6, run 01:18 UTC)

203 of 204 judged figures inside budget (254 figures in all), run alone (machine: 0.15 cores taken by other work). 1 OVER, judged noise after reruns, no PR:
- Phone graphics card peak during the car changes 259 of 250: phone-only reruns (perf-budget.cjs stopped after the car changes, --port 5196 for the old code), alternating: main 0fbb6c6 252, 249; 5f66337 (last night's main) 249, 250. Same code reading; the peak sits at its budget (8-10 Dec read 250, 283, 267).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 119 | 230 | OK |
| Phone graphics card at DRIVE | 246 | 250 | OK |
| Phone JS heap at DRIVE | 277 | 420 | OK |
| Phone total at DRIVE | 642 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 660 | 740 | OK |
| Phone graphics card peak in a map jump | 273 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 259 | 250 | OVER |
| Phone total after 2 km through the centre | 746 | 870 | OK |
| Phone graphics card peak through the centre | 365 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 455 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 237 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 515 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 162 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 477 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 624 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 301 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 348 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 454 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 264 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 574 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 313 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 592 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 629 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 506 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 547 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 837 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 861 | 930 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 562 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 353 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 273 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1306 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 198 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1756 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 56 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.11 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 68 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 39 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.4 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 69 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 3 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 40 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.64 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 18 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 13 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 27 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 9 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 24 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 88 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 20 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 37 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 83 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 13 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 20 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 12 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 21 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 89 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 22 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 69 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 40 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 31 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 25 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 2 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 33 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 20 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 5 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 26 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 81.31 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 373 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 276 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 53.4 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 732 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 526 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.2 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 2 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 68 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.9 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 17.3 | 45 | OK |
| The big map dragged: the longest frame (ms) | 133 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 30.5 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 18 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 4 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 6.1 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.7 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 8.1 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.07 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 1 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 10 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 48 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.15 | not judged |  |

Against the 2026-12-10 run: phone total at DRIVE 655 -> 642. Grew over 10 %: lap drive: longest the game was busy without a break (ms) 28 -> 40 (budget 100); lap drive: frames that sent over 1.1 megapixels of pictures 1 -> 2 (budget 10); lap drive: times the game was busy for over 16 ms, not judged 15 -> 18; lap drive: frames whose game code took over 16.7 ms, not judged 8 -> 13; lap drive: game code in a frame, the longest (ms), not judged 24 -> 27; stage drive: longest the game was busy without a break (ms) 26 -> 29 (budget 100); phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE 3 -> 4 (budget 5); a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 38 -> 48.

Boards:

BOARDS (Tartu): 34 records (34 drives judged against their car), 11329 laps' split times compared. 1 worth a look:
  raadi audi200 1:47.49 BmwKätlin (lap 22327, 2026-12-09): part 2 of 4 in 19.7 s, the best of 100 laps by others in that car 21.8 s
  refused by the server in the last 24 h (of its last 50): jump 46, drag 3, car 1
  lap clock: 811 laps, the server's clock against the lap time from -3.04 to +3.82 s (98 in 100 within -0.04 to +2.06); leeway -1.50 to +3.50 s, 3 outside
  race finishes: 94, the racer's own time -0.02 to +0.22 s before the server saw the car over the line, at most +0.22 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 4 of 5; car check at most 2.6 s over, of 3
  record drives sent: 259, at most 5.7 s over a limit, of 3
  record drives against where the car was seen: 255, at most 1 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5258 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). Nothing stands out.
  refused by the server in the last 24 h (of its last 50): not 1
  lap clock: 3909 laps, the server's clock against the lap time from -1.43 to +7.19 s (98 in 100 within -0.14 to +1.08); leeway -1.50 to +3.50 s, 8 outside
  race finishes: 2, the racer's own time +0.09 to +0.14 s before the server saw the car over the line, at most +0.14 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 0 of 5; car check at most 0 s over, of 3
  record drives sent: 465, at most 0.7 s over a limit, of 3
  record drives against where the car was seen: 465, at most 1 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 800 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): speed 1
  lap clock: 968 laps, the server's clock against the lap time from -1.13 to +2.28 s (98 in 100 within -0.03 to +2.01); leeway -1.50 to +3.50 s, 0 outside
  race finishes: 13, the racer's own time +0.03 to +0.13 s before the server saw the car over the line, at most +0.13 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0 s over, of 3
  record drives sent: 643, at most 0.7 s over a limit, of 3
  record drives against where the car was seen: 643, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it

Commits on main in the 24 h before the run:

- 0fbb6c6 iPhone 13 on the Toomemägi lap: 930-970 MB down to about 830 (#1699)
- 59bbbe7 Audru circuit: worn line and tyre marks baked again from a day of time attacks (761 drives) (#1698)
- e3458ef ERM jump: a bounce off the ground carries the jump on (BOING on the boards); refused jumps keep their replays (#1697)
- faf3659 LAP TIMES: Tartu's ÜLENURME tab seen from Pärnu and Tallinn, and its garage card's own record (#1696)
- 5e07355 Physics: a downshift past the redline adds no braking over the pedal, and its drag lets the driven wheels slide (#1695)
- 7ac2029 /stats hotlap card: each slice named beside its column (24 h), one column per day of the picked total (7 days and over) (#1694)
- 4d6b0f3 Garage: the track card and DRIVE follow the track H would take the car back to, in Pärnu and Tallinn too (#1693)
- 49c9092 The car can never run into the Äksi jogger or the boys (#1692)
- 0a7fbe3 /stats: crash, freeze, hitch and graphics cards in one folded Technical health section at the bottom (#1691)
- 461e2c4 Two boys of about 11: running with the Äksi jogger and hanging out by the Kärkna flats (#1690)
- 9768dce /stats: TV tower terrace out of the combined hotlap card (#1689)
- be7aec2 Perf check: hitch drives on every track (velodrome, Audru circuit, rallycross, drag strip; desktop and phone) and the rallycross hotlapped (#1688)
- a5ddf40 Audru: H after the rallycross and the garage goes back to the rallycross (#1687)
- f298d04 /stats: hotlapping on every timed track at the top, columns split by track (#1686)
- ecf4881 Rallycross: a switch-tyres reminder after 2 s on the wrong tyres (#1685)
- fb5e19c Audru: Martin's second round of pins on the penalty maps (#1684)
- f573f10 Audru: five bends' cut areas shortened to Martin's pins on the penalty map (#1683)
- a7e6ba9 Rallycross: ElvaJonn's laps from before tyres were kept marked with both tyres (#1682)
- c408335 Rallycross: the tyre icon pulses on the wrong tyres; lap times show the tyres used (#1681)

## 2026-12-12 (main 47adc18, run 01:20 UTC)

205 of 206 judged figures inside budget (256 figures in all), run alone (machine: 0.05 cores taken by other work). 1 OVER, judged noise after reruns, no PR:
- 60 players online: the online code's most in one stretch 12.6 of 12. Three alternating reruns (crowd-hitch.cjs n=60 secs=40, after a warm-up run each): main 47adc18 8.1, 6.4, 9.4; 0fbb6c6 (last night's main) 6.6, 7.1, 6.7. The only online change in the 24 h (#1704 lap clock for spectators) runs only while someone is watched. Same figure read 13.2-17 on 6, 8 and 9 Dec.

Also checked: a new phone's first minutes, shader programs first used inside a drawing 1 -> 6 (budget 8). Reruns main 1, 2; 0fbb6c6 4, 2: noise. Phone total at DRIVE 642 -> 517 from #1703 (iPhones get more room: house fronts 0.45, sharp ground to 300 m); the first minutes now send ~51 MP of pictures, 79-85 MP on the old code.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 75 | 230 | OK |
| Phone graphics card at DRIVE | 178 | 250 | OK |
| Phone JS heap at DRIVE | 264 | 420 | OK |
| Phone total at DRIVE | 517 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 560 | 740 | OK |
| Phone graphics card peak in a map jump | 194 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 191 | 250 | OK |
| Phone total after 2 km through the centre | 687 | 870 | OK |
| Phone graphics card peak through the centre | 293 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 432 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 178 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 499 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 145 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 446 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 600 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 243 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 332 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 428 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 213 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 512 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 236 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 555 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 607 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 479 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 497 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 725 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 784 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 709 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 579 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 607 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1672 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 268 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1979 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 39 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.6 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 80 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 31 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.9 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 77 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 1 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 136 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.51 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 12 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 4 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 22 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 1 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 26 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 11 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 26 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 88 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 9 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 11 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 17 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 89 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 69 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 31 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 25 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 24 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 19 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 337 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 274 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 55.27 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 170 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 718 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 521 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.6 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 5 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 110 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 19.8 | 45 | OK |
| The big map dragged: the longest frame (ms) | 150 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 25.6 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 19.7 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 12.6 | 12 | OVER |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.85 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 6 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 10.3 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 6 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 15 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 73 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.05 | not judged |  |

Against the 2026-12-11 run: phone total at DRIVE 642 -> 517. Grew over 10 %: top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame 273 -> 607 (budget 800); top graphics level along the Raadi stage: triangles in a frame (thousands) 1306 -> 1672 (budget 3200); top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame 198 -> 268 (budget 400); top graphics level in the Pirita lap's woods: triangles in a frame (thousands) 1756 -> 1979 (budget 2100); desktop drive: longest gap between frames (ms), not judged 68 -> 80; phone drive: longest gap between frames (ms), not judged 69 -> 77; Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged 3 -> 4; drag strip drive as a phone: times the game was busy for over 16 ms, not judged 1 -> 2; Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 2 -> 5; Tallinn map spots: the longest frame under GETTING READY (ms), not judged 68 -> 110; the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 17.3 -> 19.8 (budget 45); the big map dragged: the longest frame (ms) 133 -> 150 (budget 350); 60 players online: the online code's most in one stretch (ms) 6.1 -> 12.6 (budget 12); a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 3 -> 6 (budget 10); a race of 30: the online code's most in one stretch (ms) 8.1 -> 10.3 (budget 12); a new phone's first minutes: shader programs first used inside a drawing while driving 1 -> 6 (budget 8); a new phone's first minutes: new shader programs while driving, not judged 10 -> 15; a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 48 -> 73.

Boards:

BOARDS (Tartu): 34 records (34 drives judged against their car), 11417 laps' split times compared. 1 worth a look:
  raadi audi200 1:47.49 BmwKätlin (lap 22327, 2026-12-09): part 2 of 4 in 19.7 s, the best of 101 laps by others in that car 21.8 s
  refused by the server in the last 24 h (of its last 50): jump 20, drag 4
  lap clock: 528 laps, the server's clock against the lap time from -3.04 to +3.82 s (98 in 100 within -0.08 to +2.08); leeway -1.50 to +3.50 s, 3 outside
  race finishes: 76, the racer's own time -0.02 to +0.22 s before the server saw the car over the line, at most +0.22 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 4 of 5; car check at most 2.6 s over, of 3
  record drives sent: 196, at most 5.7 s over a limit, of 3
  record drives against where the car was seen: 192, at most 1 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5433 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). Nothing stands out.
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 3303 laps, the server's clock against the lap time from -1.43 to +10.07 s (98 in 100 within -0.09 to +2.08); leeway -1.50 to +3.50 s, 18 outside
  race finishes: 22, the racer's own time +0.06 to +0.20 s before the server saw the car over the line, at most +0.20 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 0 of 5; car check at most 0.1 s over, of 3
  record drives sent: 363, at most 0.5 s over a limit, of 3
  record drives against where the car was seen: 363, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 1267 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): clock 1
  lap clock: 1675 laps, the server's clock against the lap time from -1.13 to +56.73 s (98 in 100 within -0.00 to +2.00); leeway -1.50 to +3.50 s, 1 outside
  race finishes: 13, the racer's own time +0.03 to +0.13 s before the server saw the car over the line, at most +0.13 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0 s over, of 3
  record drives sent: 951, at most 0.7 s over a limit, of 3
  record drives against where the car was seen: 950, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it

Commits on main in the 24 h before the run:

- 47adc18 Lap clock and splits when watching a hot lap or a record replay (Martin) (#1704)
- 4cfd7b9 iPhones get more room everywhere (the iPhone 13 reloading round Tartu): smaller house fronts, nearer sharp ground, a trip across town in the perf check (#1703)
- 4c24251 /stats: the regulars' card at the bottom of the page, above the footer (Martin) (#1702)
- 4edf02f Space pauses and plays a replay, and plays an ended one from the start (#1701)
- b935bce The regulars' tickers: lifts and km on /stats, a neon plank counting the lifts on the Jänese squat rack (#1700)

## 2026-12-13 (main 3c3f2d7, run 01:19 UTC)

227 of 228 judged figures inside budget (283 figures in all, 27 of them new with Rapla's kart track), run alone (machine: 0.14 cores taken by other work), about 101 minutes. 1 OVER, judged noise after reruns, no PR:
- Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY 0.9 of 0.6, at Lennusadam (the Old Town and Lauluväljak read 0). Two reruns of the three spots alone on the same main (`node tools/tln-spots-sweep.cjs spots=oldtown,lauluvaljak,lennusadam secs=20 step=0.35`) read 0 at all three, both times. The same figure at the same spot was over on 30 Nov, 5 Dec and 6 Dec and never came back in a rerun; the picture is still not named. None of the 24 h's commits touches Tallinn (Rapla behind ?rapla=1, the ERM jump's landing, Tab for tyres).

Also noted: the timing figures read a little higher than last night on most drives (Pirita lap over 25 ms 1 -> 6 of 8, rallycross longest 16 -> 48 of 100, 60 players online over 5 ms 2 -> 8 of 10, its most 12.6 -> 9.7 of 12), all inside. Phone memory is level everywhere. Rapla's kart track joined the check with #1706 (a lap as a desktop and as a phone, and two hotlaps): all inside, a phone sends 14 MP of pictures on the lap of a budget of 18, a desktop 9 of 12.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 79 | 230 | OK |
| Phone graphics card at DRIVE | 177 | 250 | OK |
| Phone JS heap at DRIVE | 261 | 420 | OK |
| Phone total at DRIVE | 517 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 567 | 740 | OK |
| Phone graphics card peak in a map jump | 194 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 191 | 250 | OK |
| Phone total after 2 km through the centre | 700 | 870 | OK |
| Phone graphics card peak through the centre | 297 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 441 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 178 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 484 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 145 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 457 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 609 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 245 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 333 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 429 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 212 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 494 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 235 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 539 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 605 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 476 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 501 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 723 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 785 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 699 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 571 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 270 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1275 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 249 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1843 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 49 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.5 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 76 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 46 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.9 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 82 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 142 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.76 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 16 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 9 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 27 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 20 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 30 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 19 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 29 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 72 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 16 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 14 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 21 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 89 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 33 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 69 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 5 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 3 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 48 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 31 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 25 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 1 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 1 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 34 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 20 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 11 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 18 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 16 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 9 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 39 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 380 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 279 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 55.18 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 723 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 527 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 398 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.9 | 0.6 | OVER |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.4 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 4 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 96 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.2 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 17 | 45 | OK |
| The big map dragged: the longest frame (ms) | 117 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 29.4 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 17.3 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 8 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 9.7 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.9 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 6.7 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 3 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 15 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 46 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 2 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.14 | not judged |  |

Against the 2026-12-12 run: phone total at DRIVE 517 -> 517, after 2 km through the centre 687 -> 700 (budget 870), at the Raadi stage 432 -> 441 (budget 560). Grew over 10 %: desktop drive: longest the game was busy without a break (ms) 39 -> 49 (budget 150); phone drive: longest the game was busy without a break (ms) 31 -> 46 (budget 150); lap drive round the race track: times the game was busy for over 25 ms 1 -> 2 (budget 8); lap drive: times the game was busy for over 16 ms, not judged 12 -> 16; lap drive: frames whose game code took over 16.7 ms, not judged 4 -> 9; Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 1 -> 6 (budget 8); Pirita lap drive: longest the game was busy without a break (ms) 26 -> 30 (budget 100); Pirita lap drive: times the game was busy for over 16 ms, not judged 11 -> 19; Pirita lap drive: game code in a frame, the longest (ms), not judged 26 -> 29; Pirita lap drive as a phone: times the game was busy for over 25 ms 3 -> 4 (budget 8); Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 9 -> 16; velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) 11 -> 14 (budget 100); velodrome drive as a phone: pictures sent to the graphics card (megapixels) 1 -> 3 (budget 10); Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) 17 -> 21 (budget 100); Audru circuit drive as a phone: times the game was busy for over 25 ms 0 -> 1 (budget 8); Audru circuit drive as a phone: times the game was busy for over 33 ms 0 -> 1 (budget 4); Audru circuit drive as a phone: longest the game was busy without a break (ms) 19 -> 33 (budget 100); Audru circuit drive as a phone: frames whose game code took over 33 ms 0 -> 1 (budget 2); Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged 2 -> 5; Audru rallycross drive, a lap: times the game was busy for over 25 ms 0 -> 3 (budget 8); Audru rallycross drive, a lap: times the game was busy for over 33 ms 0 -> 1 (budget 4); Audru rallycross drive, a lap: longest the game was busy without a break (ms) 16 -> 48 (budget 100); Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged 1 -> 6; drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms 0 -> 1 (budget 8); drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms 0 -> 1 (budget 4); drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) 24 -> 34 (budget 100); drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged 2 -> 11; Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged 337 -> 380; Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together 0 -> 1 (budget 8); the big map dragged: frames a second, not judged 25.6 -> 29.4; 60 players online: times the online code kept the page busy for over 5 ms in 40 s 2 -> 8 (budget 10); a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 1 -> 2. New tonight (Rapla kart track, 27 figures, the judged ones all inside): Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms 0 (budget 8); Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) 16 (budget 100); Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) 9 (budget 12); Rapla kart track drive as a phone: times the game was busy for over 25 ms 1 (budget 8); Rapla kart track drive as a phone: longest the game was busy without a break (ms) 39 (budget 100); Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) 14 (budget 18); Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap 1 (budget 2); Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) 0 (budget 10); Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged 0; Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap 0 (budget 30); Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged 1.

Boards:

BOARDS (Tartu): 34 records (34 drives judged against their car), 11561 laps' split times compared. 1 worth a look:
  raadi audi200 1:48.49 BmwKätlin (lap 23491, 2026-12-10): part 2 of 4 in 19.8 s, the best of 102 laps by others in that car 21.8 s
  refused by the server in the last 24 h (of its last 50): drag 2, jump 15
  lap clock: 406 laps, the server's clock against the lap time from -3.04 to +12.04 s (98 in 100 within +0.00 to +2.09); leeway -1.50 to +3.50 s, 2 outside
  race finishes: 41, the racer's own time -0.03 to +0.22 s before the server saw the car over the line, at most +0.22 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 3 of 5; car check at most 1.3 s over, of 3
  record drives sent: 140, at most 5.7 s over a limit, of 3
  record drives against where the car was seen: 138, at most 2 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5556 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). Nothing stands out.
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 1970 laps, the server's clock against the lap time from -1.43 to +10.07 s (98 in 100 within +0.01 to +2.13); leeway -1.50 to +3.50 s, 15 outside
  race finishes: 23, the racer's own time -0.02 to +0.20 s before the server saw the car over the line, at most +0.20 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 0 of 5; car check at most 0.1 s over, of 3
  record drives sent: 229, at most 0.9 s over a limit, of 3
  record drives against where the car was seen: 229, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 1567 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): car 1
  lap clock: 1864 laps, the server's clock against the lap time from -1.13 to +56.73 s (98 in 100 within -0.01 to +2.01); leeway -1.50 to +3.50 s, 1 outside
  race finishes: 21, the racer's own time +0.03 to +0.13 s before the server saw the car over the line, at most +0.13 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 0 of 5; car check at most 0 s over, of 3
  record drives sent: 907, at most 3.8 s over a limit, of 3
  record drives against where the car was seen: 905, at most 11 in 100 of the places off the drive (leeway 15), 0 beyond it

Commits on main in the 24 h before the run:

- 3c3f2d7 Rapla town behind ?rapla=1: the map widened to Martin's outline, main streets and sights by hand, road details (Martin) (#1708)
- 6e13f03 Rapla as a 4th city behind ?rapla=1: EST1 Karting kart track at Ridaküla (Martin) (#1706)
- 553443f ERM jump: the landing is where the car stays down (a skim over a lip flies on), and a jump that ends in a tree is taken (#1707)
- ae1b650 Tab changes tyres as well as Y (Martin) (#1705)

## 2026-12-14 (main 5433efd, run 01:21 UTC)

228 of 228 judged figures inside budget (283 figures in all), run alone (machine: 0.05 cores taken by other work), about 95 minutes. ALL INSIDE, no PR.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 79 | 230 | OK |
| Phone graphics card at DRIVE | 179 | 250 | OK |
| Phone JS heap at DRIVE | 273 | 420 | OK |
| Phone total at DRIVE | 531 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 581 | 740 | OK |
| Phone graphics card peak in a map jump | 195 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 193 | 250 | OK |
| Phone total after 2 km through the centre | 690 | 870 | OK |
| Phone graphics card peak through the centre | 296 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 433 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 178 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 488 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 145 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 459 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 644 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 245 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 334 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 431 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 217 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 503 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 240 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 564 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 601 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 477 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 502 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 735 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 784 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 698 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 578 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 569 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1669 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 249 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1795 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 52 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 77 | not judged | shown |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 52 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.2 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 84 | not judged | shown |
| Lap drive round the race track: times the game was busy for over 25 ms | 1 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 27 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 141 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.36 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 35 | not judged | shown |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 17 | not judged | shown |
| Lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged | shown |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 39 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 23 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 4 | not judged | shown |
| Stage drive: game code in a frame, the longest (ms), not judged | 17 | not judged | shown |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 86 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 16 | not judged | shown |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 35 | not judged | shown |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 93 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 15 | not judged | shown |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 15 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged | shown |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 8 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged | shown |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 37 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 89 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 9 | not judged | shown |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 69 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged | shown |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 31 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 2 | not judged | shown |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 25 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged | shown |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 5 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 1 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 34 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 20 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 12 | not judged | shown |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 17 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged | shown |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 17 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 9 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 1 | not judged | shown |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 13 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged | shown |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 80.26 | not judged | shown |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged | shown |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | shown |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 391 | not judged | shown |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged | shown |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | shown |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | shown |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 295 | not judged | shown |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 55.18 | not judged | shown |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged | shown |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 13 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | shown |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged | shown |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 491 | not judged | shown |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | shown |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | shown |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 724 | not judged | shown |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | shown |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | shown |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 531 | not judged | shown |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | shown |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | shown |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 416 | not judged | shown |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.2 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 1 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 6 | not judged | shown |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 98 | not judged | shown |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.4 | not judged | shown |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 14.7 | 45 | OK |
| The big map dragged: the longest frame (ms) | 117 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 31.9 | not judged | shown |
| The big map dragged: a tile painted (ms), not judged | 14.7 | not judged | shown |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 9.7 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.59 | not judged | shown |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged | shown |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 2 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 6 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged | shown |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged | shown |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 3 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 15 | not judged | shown |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 48 | not judged | shown |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged | shown |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.05 | not judged | shown |

Against the 2026-12-13 run (main 3c3f2d7): the same figures. Grew by more than 10 % (and by at least 1):

- Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame: 270 -> 569 (budget 800)
- Top graphics level along the Raadi stage: triangles in a frame (thousands): 1275 -> 1669 (budget 3200)
- Phone drive: longest the game was busy without a break (ms): 46 -> 52 (budget 150)
- Lap drive: frames that sent over 1.1 megapixels of pictures: 2 -> 3 (budget 10)
- Lap drive: times the game was busy for over 16 ms, not judged: 16 -> 35 (not judged)
- Lap drive: frames whose game code took over 16.7 ms, not judged: 9 -> 17 (not judged)
- Stage drive: times the game was busy for over 25 ms: 0 -> 1 (budget 8)
- Stage drive: times the game was busy for over 33 ms: 0 -> 1 (budget 4)
- Stage drive: longest the game was busy without a break (ms): 20 -> 39 (budget 100)
- Pirita lap drive: frames whose game code took over 33 ms: 0 -> 1 (budget 2)
- Pirita lap drive: game code in a frame, the longest (ms), not judged: 29 -> 35 (not judged)
- Pirita lap drive as a phone: times the game was busy for over 25 ms: 4 -> 5 (budget 8)
- Pirita lap drive as a phone: times the game was busy for over 33 ms: 1 -> 3 (budget 4)
- Pirita lap drive as a phone: longest the game was busy without a break (ms): 72 -> 93 (budget 100)
- Pirita lap drive as a phone: frames whose game code took over 33 ms: 0 -> 1 (budget 2)
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms: 0 -> 1 (budget 8)
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms: 0 -> 1 (budget 4)
- Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms): 21 -> 37 (budget 100)
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged: 3 -> 9 (not judged)
- Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms: 1 -> 5 (budget 8)
- Drag strip drive as a phone: times the game was busy for over 16 ms, not judged: 1 -> 2 (not judged)
- Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged: 4 -> 6 (not judged)
- Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE: 3 -> 4 (budget 5)
- Phone, shaders built the iPhone way: most such programs in one frame: 1 -> 2 (budget 2)

Lap boards (`node tools/board-audit.mjs`):

```
BOARDS (Tartu): 34 records (34 drives judged against their car), 11619 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): jump 2, drag 3
  lap clock: 293 laps, the server's clock against the lap time from -0.43 to +12.04 s (98 in 100 within -0.00 to +2.10); leeway -1.50 to +3.50 s, 1 outside
  race finishes: 31, the racer's own time -0.03 to +0.16 s before the server saw the car over the line, at most +0.16 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 1.3 s over, of 3
  record drives sent: 119, at most 0.5 s over a limit, of 3
  record drives against where the car was seen: 119, at most 2 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5627 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). 1 worth a look:
  the lap clock's leeway is nearly used by ordinary laps (98 in 100 within +0.02 to +5.05 s of -1.50 to +3.50)
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 1371 laps, the server's clock against the lap time from -1.09 to +10.07 s (98 in 100 within +0.02 to +5.05); leeway -1.50 to +3.50 s, 15 outside
  race finishes: 22, the racer's own time -0.02 to +0.20 s before the server saw the car over the line, at most +0.20 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 0 of 5; car check at most 0.1 s over, of 3
  record drives sent: 192, at most 1.8 s over a limit, of 3
  record drives against where the car was seen: 192, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 1754 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): speed 1
  lap clock: 1350 laps, the server's clock against the lap time from -1.17 to +56.73 s (98 in 100 within -0.01 to +1.92); leeway -1.50 to +3.50 s, 1 outside
  race finishes: 17, the racer's own time +0.03 to +0.13 s before the server saw the car over the line, at most +0.13 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 0 of 5; car check at most 0 s over, of 3
  record drives sent: 557, at most 3.8 s over a limit, of 3
  record drives against where the car was seen: 555, at most 11 in 100 of the places off the drive (leeway 15), 0 beyond it
```

Commits on main in the 24 h before the run:

- 5433efd Rapla kart track: worn kerbs, the inside ones steep ramps, the wide ones ribbed (Martin) (#1723)
- 1cf07f1 Rapla kart track: tarmac from the white line out to the exit kerb (Martin) (#1722)
- a067a9e Rules: a new track's ground gets its real tilt from lidar (Martin) (#1721)
- bcc23dc Rapla kart track: the real tilt of its corners from lidar, the start band tilting with the road (Martin) (#1720)
- 8331fc5 Rapla: the sun turned to the air photo's shadows, a red and white wall by the woods (Martin) (#1719)
- bd73b1b Rapla kart track: every lap's drive logged for the racing line, laps given up too (Martin) (#1718)
- 7cf71e6 Rapla kart track: sharp white lines, the hairpin's kerb in one piece and round (Martin) (#1717)
- b0ba69a Rapla kart track: the first bend's grass, lorry tyres and red and white wall (Martin) (#1716)
- c527d8c Rapla kart track: wrapped tyre barriers in fine detail, and they give (Martin) (#1715)
- 20e8c9e Rapla kart track: what the tyres feel trimmed to the white lines (Martin) (#1714)
- ace90a1 Rapla kart track: the painted tarmac as wide as the white lines (Martin) (#1713)
- d2a03be ERM jump board: no car name, BOING said short (B, BB, B×3), so the names show whole (Martin) (#1712)
- 4fbac78 Replays: Left / Right arrow keys skip 5 s back / forward (Martin) (#1711)
- e8efe7f Rapla kart track: the glowing edges on the painted white lines, flags off the track (Martin) (#1710)
- 386d73f ERM jump: a Rocket thrown up by a roof skylight counts without a bounce too (Martin) (#1709)

Notes: the Raadi stage's top-level pieces flip between about 270 and 570-610 from run to run (which view is the heaviest), as on 4 Dec. The small timing rises are within the usual swing. Tallinn's board audit points at its lap clock leeway (98 in 100 laps within +0.02 to +5.05 s of a leeway to +3.50): for Martin to look at.

## 2026-12-15 (main ffaa538, run 01:20 UTC)

1 of 249 OVER: Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 77 | 230 | OK |
| Phone graphics card at DRIVE | 178 | 250 | OK |
| Phone JS heap at DRIVE | 264 | 420 | OK |
| Phone total at DRIVE | 519 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 558 | 740 | OK |
| Phone graphics card peak in a map jump | 195 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 191 | 250 | OK |
| Phone total after 2 km through the centre | 691 | 870 | OK |
| Phone graphics card peak through the centre | 294 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 432 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 178 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 500 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 145 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 447 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 615 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 245 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 332 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 429 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 213 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 494 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 235 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 530 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 613 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 465 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 496 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 730 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 786 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 684 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 577 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 553 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 345 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 472 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1437 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 263 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1704 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 42 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 6.8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 60 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 37 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.2 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 58 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 34 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 142 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.76 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 17 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 3 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 23 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 32 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 24 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 18 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 47 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 87 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 21 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 75 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 57 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 13 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 12 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 9 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 20 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 89 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 69 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 51 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 31 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 25 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 23 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 20 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 5 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 20 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 14 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 6 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0.09 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 8 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 81.31 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 383 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 281 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 53.49 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 13 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 170 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 722 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 528 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 435 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.9 | 0.6 | OVER |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.4 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 87 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.6 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 15.2 | 45 | OK |
| The big map dragged: the longest frame (ms) | 183 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 31.9 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 16.5 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 11.7 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 1023 | not judged |  |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 6 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 8.7 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.66 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 9.1 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 1 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 17 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 41 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.05 | not judged |  |

Against the previous run: grew over 10 %: lap drive round the race track: times the game was busy for over 25 ms 1 -> 2; lap drive: longest the game was busy without a break (ms) 27 -> 34; Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 2 -> 7; Pirita lap drive: longest the game was busy without a break (ms) 28 -> 47; Pirita lap drive: times the game was busy for over 16 ms, not judged 16 -> 21; velodrome drive as a phone: longest the game was busy without a break (ms) 8 -> 9; Audru rallycross drive, a lap: longest the game was busy without a break (ms) 20 -> 51; Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) 17 -> 20; the big map dragged: the longest frame (ms) 117 -> 183; the big map dragged: a tile painted (ms), not judged 14.7 -> 16.5; 60 players online: times the online code kept the page busy for over 5 ms in 40 s 2 -> 6; a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 2 -> 3; a race of 30: the online code's most in one stretch (ms) 6 -> 9.1; a new phone's first minutes: new shader programs while driving, not judged 15 -> 17.

Boards:

```
BOARDS (Tartu): 34 records (27 drives judged against their car), 11750 laps' split times compared. 7 worth a look:
  raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
  raadi bz4x 1:48.02 063CCC: on the board with no drive stored
  raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
  raadi enyaq 1:46.90 063CCC: on the board with no drive stored
  raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
  raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
  raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
  refused by the server in the last 24 h (of its last 50): jump 3, drag 20
  lap clock: 406 laps, the server's clock against the lap time from -1.64 to +12.04 s (98 in 100 within -0.01 to +2.65); leeway -1.50 to +3.50 s, 2 outside
  race finishes: 23, the racer's own time -0.03 to +0.16 s before the server saw the car over the line, at most +0.16 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 1.3 s over, of 3
  record drives sent: 122, at most 0.5 s over a limit, of 3
  record drives against where the car was seen: 122, at most 2 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5783 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). 1 worth a look:
  the lap clock's leeway is nearly used by ordinary laps (98 in 100 within -0.04 to +4.12 s of -1.50 to +3.50)
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 994 laps, the server's clock against the lap time from -0.87 to +7.08 s (98 in 100 within -0.04 to +4.12); leeway -1.50 to +3.50 s, 10 outside
  race finishes: 9, the racer's own time -0.02 to +0.16 s before the server saw the car over the line, at most +0.16 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0.1 s over, of 3
  record drives sent: 187, at most 1.8 s over a limit, of 3
  record drives against where the car was seen: 187, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 2053 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): car 3
  lap clock: 1010 laps, the server's clock against the lap time from -1.17 to +2.07 s (98 in 100 within -0.34 to +1.58); leeway -1.50 to +3.50 s, 0 outside
  race finishes: 53, the racer's own time -0.78 to +0.38 s before the server saw the car over the line, at most +0.38 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 2 of 5; car check at most 1.4 s over, of 3
  record drives sent: 373, at most 3.8 s over a limit, of 3
  record drives against where the car was seen: 369, at most 11 in 100 of the places off the drive (leeway 15), 0 beyond it
```

Commits on main in the 24 h before:

- ffaa538 The perf check flies a drawn lap of Rapla's kart track; the drawn-lap tool names whose buffers went (#1799)
- 63c1ecb Rapla on a computer: the lap's ground before the first lap, the start's pictures and models sent ahead, the look round gives way (#1798)
- 4484534 Audru: Rapla's richer look behind ?rich=1 (finish, mirrors, damp tarmac, lit grass, shine, lamp posts) (#1797)
- f4cad83 Rapla: smoother frames (shadow programs ahead, trees in pieces, the wall fine only near), a drawn-lap test (#1796)
- 22d820a Rapla: splashes where the wheels go through standing water (#1795)
- ef9d22b Revert #1793 (merged with conflict markers); main builds again (#1794)
- 9001f65 Rapla: damp grass coverage slider, new start values (#1793)
- bb5ceaa Rapla: sliders for how many grass puddles and damp-grass patches; Martin's 23:35 line as option 2 (#1792)
- d028ae7 Rapla SUPERMOTO: the bridge starts on the paddock's ground, a tarmac apron at its foot, the gravel tidied, the deck gravel for marks and smoke (Martin) (#1791)
- d602a63 Rapla: wrapped stacks, tyres and lamp posts mirror the place (#1790)
- b93560d Rapla mirrors refresh faster: 10 a second on desktops, 6 on phones (#1789)
- 0311fba Rapla: trees a step on, leaves near trees, mirror patchiness, new start values (#1788)
- be2e9c5 Close chase a bit further back again: 0.715 of the chase distance (#1787)
- db72ada Rapla: lit tall grass along the supermoto gravel (#1786)
- 148ccd0 Sound off is kept for the next visit (#1785)
- 5271254 Close chase a touch closer, less pull-back with speed; bumper eye a touch higher (#1784)
- f9e29cf Rapla SUPERMOTO: the apex's tyres a metre clear of the gravel as it is seen (Martin) (#1783)
- c85dc24 Phones: a CAMERA button where MAP was (chase, close, bumper) (#1782)
- d672459 Rapla: car reflections of the place on phones too (#1781)
- 982f209 Rapla look: damp gravel with mirror puddles on the supermoto loop (#1780)
- ca9c809 Rapla look: mirror texture, racing line, grass puddles, fog sliders (#1779)
- 08ac9e8 Phones drive in the close chase camera where the new views are on (#1778)
- 3d90a6b Rapla: neon lamp posts, new default look (#1777)
- 1cf7113 Close chase camera a bit higher (eye a seventh under the chase's, was a quarter) (#1776)
- dc97ff6 Rapla look: the sky warmed towards amber (#1775)
- d7ec4e8 Rapla drift score: a small mark flies from the car to the pill at standout moments (#1774)
- 0745110 C cycles chase, close, bonnet, bumper, drone (Rapla first) (#1773)
- 55466eb Rapla look: thin tarmac mirror and dew on the grass (#1772)
- 92685bf Rapla SUPERMOTO: the second bend's apex is gravel, the bends' tyres a metre clear (Martin) (#1771)
- 3f64be4 Rapla look: new defaults, 20:08 line (#1770)
- e2ed702 Rapla SUPERMOTO bridge: grain, girders, an arch over the span, tubes of light (Martin) (#1769)
- 9ad3fed Rapla trees: the pine painted as a pine, finer crowns (#1768)
- d5c39b4 Rapla car reflections: side windows less, the rear more (#1767)
- 10efa86 Vite 8.3.8 -> 8.4.3, wrangler 4.173.1 (security) (#1766)
- d136493 Rapla: mirror pools in the wet patches, dusk slider (#1765)
- 6a0cdcf Rapla SUPERMOTO: plain gravel again, the course on the real track's sand (Martin) (#1764)
- 523ecef Rapla trees: far crowns with a body (#1763)
- 92998dd Rapla: damp patches off the racing line and puddles in the grass (#1762)
- 627de27 Rapla tarmac: ages, mended patches, fine cracks, dusty edges (#1761)
- 075c9ba Rapla KART: the drift score stops at the track limits' line (Martin) (#1760)
- 9c1cdc2 Rapla KART: track limits by all four wheels past a white line (Martin) (#1759)
- ed39676 Rapla kart track: worn racing line and tyre marks (#1758)
- 33c0693 50 degrees of lock against a slide in every city (Rapla was 60, the rest 34) (#1757)
- 14154bb Rapla look: lit grass, new defaults (#1756)
- ca7300d Rapla: 60 degrees of lock against a slide (was 50) (#1755)
- 6b1ad7e Rapla trees: crowns with gaps and dark insides (#1754)
- 2e56d84 Rapla look: sunlit fog, crisper car in fog, young trees, tumbling leaves, new defaults (#1753)
- 531d49f Rapla: the track's woods with real crown widths and tree mix (#1752)
- 6feb98d Rapla: 50 degrees of lock against a slide (was 40) (#1751)
- f7a127f Rapla: the wrapped tyre stacks have a bottom (Martin) (#1750)
- 1beeb79 Rapla SUPERMOTO: every jump's line and width from the lidar, the ground evened a touch (Martin) (#1749)
- f8d710a Rapla: his new look line is option 2 and the page opens with it (#1748)
- a412fae Rapla drift score: the Audru drift run's display and combo, beside the lap box (#1747)
- 05f408d Rapla: crisper car mirror, finer dust, fog around, coarser far ground (#1746)
- e239a09 Rapla SUPERMOTO: the gravel over the whole width of the hump before the last hairpin (Martin) (#1745)
- 799e989 Rapla: evening cloud band, dust in the sun and drifting leaves (#1744)
- 4a4254c Rapla SUPERMOTO bridge: no parked karts under its edge (they stopped a car up on the deck) (Martin) (#1743)
- 97f8220 Rapla: sun shafts through the trees and a lens streak (#1742)
- 664e048 Rapla SUPERMOTO: the gravel's real ground from the lidar, earth with long ruts, flat lorry tyres (Martin) (#1741)
- 5885751 Rapla: the car's paint and glass mirror the place (#1740)
- 20636bb Rapla kart track: the cones' code asked for when built, not when the game starts (Martin) (#1739)
- e70556e Rapla: SUPERMOTO gravel lap with a bridge over the start straight, the kart track is KART (#1735)
- 55ffef6 Rapla's look: his sliders' values kept as option 2, a button for each option on the panel (Martin) (#1738)
- 4c28d81 Majoraadi: a way in's tape does not judge a car back on road it has already driven (Martin) (#1737)
- 1991b97 Rapla's richer look, round two: stronger, nearer haze, streaks of speed, the dry tarmac's gloss, sliders to try it with (Martin) (#1736)
- c7c5fb6 Rapla kart track: a drift score for every timed lap, its board with replays, a touch more lock against a slide (Martin) (#1734)
- 3326d18 Rapla kart track: plastic blocks solid from every side, the cabins ribbed steel with windows (Martin) (#1733)
- d88c1a9 Majoraadi: the grass chord after the third left-hander and the bale passed behind cost seconds; BmwKätlin's cut runs off the board (Martin) (#1732)
- 1144191 Rapla's richer look: the frame no longer black on a desktop with edge smoothing (Martin) (#1731)
- eef9718 Rapla kart track: stacks tucked in and of various heights, a white block and two cones by the line (Martin) (#1730)
- 3a31355 Rapla: a richer look to try: the picture's finish, the place's own haze, fuller crowns, undergrowth (Martin) (#1729)
- f00f32d Rapla kart track: grass over the whole clearing, the start grid's lines straight (Martin) (#1728)
- 3783c64 Rapla kart track: the white board is plastic pyramid blocks too (Martin) (#1727)
- 8bee6c2 Rapla kart track: tall grass that costs traction, plastic pyramid barriers (Martin) (#1726)
- 454cd15 Rapla kart track: what each wheel feels is exact at the tarmac's edge (Martin) (#1725)
- fe21561 Rapla and every new city: each wheel on its own ground, as at Audru (Martin) (#1724)

Notes: the machine was quiet (0.05 cores beside the check). The one OVER is Tallinn spots at Lennusadam, 0.9 MP in a drawing for the 5th time (30 Nov, 5, 6, 13 Dec); a rerun of that spot alone (tln-spots-sweep.cjs spots=lennusadam secs=20) read 0 MP in drawings: noise, no PR. The timing figures that grew (Pirita lap over 25 ms 2 -> 7 of 8, Audru rallycross longest 20 -> 51 of 100, big map drag 117 -> 183) are all inside and of the size that moves between runs. Boards: 7 Tartu Majoraadi records (SCHUMACHER, 063CCC) are on the board with no drive stored, new tonight, most likely the laps that moved up when #1732 took BmwKätlin's cut runs off (a lap's drive is kept only when it is a record); for Martin to look at.

## 2026-12-16 (main 5578878, run 01:18 UTC)

ALL 311 INSIDE. The machine was quiet (0.07 cores beside the check). Run took 101 minutes.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 77 | 230 | OK |
| Phone graphics card at DRIVE | 177 | 250 | OK |
| Phone JS heap at DRIVE | 269 | 420 | OK |
| Phone total at DRIVE | 523 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 572 | 740 | OK |
| Phone graphics card peak in a map jump | 201 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -5 | 20 | OK |
| Phone graphics card peak during the car changes | 191 | 250 | OK |
| Phone total after 2 km through the centre | 696 | 870 | OK |
| Phone graphics card peak through the centre | 296 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 421 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 178 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 506 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 145 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 452 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 606 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 245 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 336 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 436 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 213 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 502 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 235 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 515 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 582 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 456 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 488 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 717 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 772 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 706 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 574 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 377 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 550 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 138 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 309 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 528 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1247 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 260 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1636 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 42 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.9 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 58 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 35 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.6 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 95 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 3 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 43 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.36 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 22 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 5 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 27 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 2 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 30 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 8 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 30 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 31 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 36 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 24 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 31 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 84 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 15 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 13 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 12 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 18 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 15 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 8 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 24 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 1 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 1 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 46 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 10 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 15 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 391 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 368 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 164 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 705 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 520 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 463 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.3 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 7 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 64 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 6.2 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 16.6 | 45 | OK |
| The big map dragged: the longest frame (ms) | 150 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 26.7 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 15.6 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 12.2 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 1023 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often (substep): KB of bytecode | 47.1 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 5 | 40 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 1 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 10.5 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.62 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 7.1 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 3 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 23 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 37 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.07 | not judged |  |

Against the 2026-12-15 run: phone total at DRIVE 519 -> 523, after the centre 691 -> 696, Raadi stage 432 -> 421, Tallinn DRIVE 447 -> 452, Tallinn old town 615 -> 606, Pärnu DRIVE 332 -> 336, Audru laps 429 -> 436, Pärnu centre 494 -> 502. Grew by over 10 % (all inside, or not judged):

- phone graphics card growth after 3 car changes and back to the first car: -6 -> -5 (budget 20)
- top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame: 472 -> 528 (budget 800)
- desktop drive: game code per frame, 95th percentile (ms): 6.8 -> 7.9 (budget 12)
- phone drive: longest gap between frames (ms), not judged: 58 -> 95
- lap drive round the race track: times the game was busy for over 25 ms: 2 -> 3 (budget 8)
- lap drive: times the game was busy for over 16 ms, not judged: 17 -> 22
- lap drive: frames whose game code took over 16.7 ms, not judged: 3 -> 5
- lap drive: game code in a frame, the longest (ms), not judged: 23 -> 27
- stage drive: times the game was busy for over 25 ms: 1 -> 2 (budget 8)
- stage drive: times the game was busy for over 16 ms, not judged: 3 -> 6
- stage drive: game code in a frame, the longest (ms), not judged: 18 -> 30
- Pirita lap drive: times the game was busy for over 16 ms, not judged: 21 -> 24
- Pirita lap drive: game code in a frame, the longest (ms), not judged: 25 -> 31
- Pirita lap drive as a phone: times the game was busy for over 25 ms: 3 -> 5 (budget 8)
- Pirita lap drive as a phone: times the game was busy for over 33 ms: 1 -> 2 (budget 4)
- Pirita lap drive as a phone: longest the game was busy without a break (ms): 75 -> 84 (budget 100)
- Pirita lap drive as a phone: frames whose game code took over 33 ms: 0 -> 1 (budget 2)
- Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged: 13 -> 15
- velodrome drive as a phone: longest the game was busy without a break (ms): 9 -> 12 (budget 100)
- Audru circuit drive as a phone: longest the game was busy without a break (ms): 16 -> 19 (budget 100)
- Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged: 1 -> 2
- drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms: 0 -> 1 (budget 8)
- drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms: 0 -> 1 (budget 4)
- drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms): 23 -> 46 (budget 100)
- drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged: 5 -> 10
- Rapla kart track drive as a phone: longest the game was busy without a break (ms): 11 -> 14 (budget 100)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms): 6 -> 15 (budget 100)
- Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms): 16 -> 25 (budget 100)
- Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged: 0 -> 1
- velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged: 281 -> 368
- Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged: 3 -> 7
- Tallinn map spots: the longest GETTING READY after a jump (s), not judged: 4.6 -> 6.2
- 60 players online: the online code's most in one stretch (ms): 8.7 -> 10.5 (budget 12)
- a new phone's first minutes: shader programs first used inside a drawing while driving: 1 -> 3 (budget 8)
- a new phone's first minutes: new shader programs while driving, not judged: 17 -> 23
- a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged: 0 -> 1
Boards:

```
BOARDS (Tartu): 34 records (27 drives judged against their car), 11942 laps' split times compared. 7 worth a look:
  raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
  raadi bz4x 1:48.02 063CCC: on the board with no drive stored
  raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
  raadi enyaq 1:46.90 063CCC: on the board with no drive stored
  raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
  raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
  raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
  refused by the server in the last 24 h (of its last 50): jump 29, car 3, drag 15, race finish 1, clock 1
  lap clock: 462 laps, the server's clock against the lap time from -2.98 to +3.17 s (98 in 100 within -0.81 to +2.27); leeway -1.50 to +3.50 s, 2 outside
  race finishes: 58, the racer's own time -0.81 to +0.25 s before the server saw the car over the line, at most +0.25 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 3 of 5; car check at most 3.3 s over, of 3
  record drives sent: 145, at most 100.5 s over a limit, of 3
  record drives against where the car was seen: 141, at most 7 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 5951 laps' split times compared. Terrace board: 20 names, best 0:06.12 marksam (rocket). Nothing stands out.
  refused by the server in the last 24 h (of its last 50): car 1
  lap clock: 1238 laps, the server's clock against the lap time from -2.26 to +10.06 s (98 in 100 within -0.01 to +2.08); leeway -1.50 to +3.50 s, 11 outside
  race finishes: 13, the racer's own time -0.52 to +0.16 s before the server saw the car over the line, at most +0.16 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0.1 s over, of 3
  record drives sent: 180, at most 9.9 s over a limit, of 3
  record drives against where the car was seen: 179, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 2338 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): car 1
  lap clock: 926 laps, the server's clock against the lap time from -1.17 to +2.01 s (98 in 100 within -0.42 to +0.98); leeway -1.50 to +3.50 s, 0 outside
  race finishes: 38, the racer's own time -0.78 to +0.38 s before the server saw the car over the line, at most +0.38 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 2 of 5; car check at most 1.4 s over, of 3
  record drives sent: 384, at most 69.3 s over a limit, of 3
  record drives against where the car was seen: 380, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
```

Commits on main in the 24 h before the run (89):

- 55788788 Trees' shadows through the fog on every rich=1 page (FOG SHADOWS) (#1888)
- 4f3ca3d9 Rapla: the wood's floor round the tracks (greenery option 2), after a realism review (#1887)
- 219d7c26 Tartu: window mirrors, street lamps in the haze, his new line (#1884)
- 2fe4f7e4 LENS BLUR: depth of field in the rich look, near things kept sharp (#1885)
- a043339b Patchy fog as little fog clouds between the trees (#1886)
- ad389cca Water under rich=1: true mirror of bridges on computers, swirls with still stretches (#1883)
- 628e687a Audru: no tall grass along the pit wall, on either side of it (#1882)
- f27fa8a9 Tallinn ?rich=1: Tartu's look, racing-line gloss and mirror on Pirita-Kose and the velodrome (#1881)
- fab05c48 FOG COLOUR slider: the haze from its own colour to grey (#1880)
- aa04f381 Rapla: photographed spruce sprays (greenery batch 3) (#1879)
- 5d20e598 Clear mirror water behind ?water=1, every city (#1878)
- a6cb606d Rapla: far trees lit from every side (greenery batch 2) (#1877)
- 33bc8015 House fronts and shop signs packed as BC1 on computers (#1876)
- 2f3f33ef Tartu: Martin's line as its one look, the road's thin mirror, line and patches (#1875)
- 55e4c05e Patchy fog: three sizes, slow swirl, brushed aside round the car (#1874)
- c4054a03 Rapla: spruces grown in a wood (greenery batch 1) (#1873)
- c7b5d13d Far tree rows held at the haze of the rows before them, never darker (FAR ROWS HELD) (#1872)
- 51125ccc Street lamps in rows fade far away, lone lamps kept (#1871)
- e7c609bc Tartu ?rich=1: car mirroring, dry road gloss, racing-line gloss slider (lgloss) on the Toomemägi lap (#1869)
- 206e53a0 FAR TREES DARKER only past HAZE TO and to the very last rows (near grass and trees as they were) (#1870)
- 41c49911 Lamp rays fall straight: no shear across the ray sheet's two triangles (#1868)
- 478e4d13 Patchy fog: banks and gaps drifting in the haze, PATCHY FOG slider (#1867)
- 7aa0afe4 Far ground's overview packed as KTX2 on computers, all four cities (#1866)
- 8e46ceca Ground photos as KTX2 in Tallinn, Pärnu and Rapla (3663 tiles), as Tartu's (#1858) (#1865)
- a7663a19 Lens: the flood that shuts it goes by the open sky across the frame's top, not the frame's mean (#1864)
- fb585b77 Pärnu's sun sets over the sea as at the end of August: azimuth 280 (was 310) (#1863)
- e99a7477 Lens shuts four fifths for an open sun over a bright frame, glare off the frame under the sun (all tracks) (#1862)
- 8efea999 FAR TREES DARKER slider (ftone, 0.55) and the same tone in the plain haze (#1861)
- 9b593353 Sharpness in 5 % steps where the card's pixels are the limit, and a sharper stretch in the finish (#1860)
- 8b903004 Rear window mirror 5x in all (rglass 2.45 -> 1.667) (#1859)
- b3e5a079 Ground photos as KTX2 in Tartu: 0.7-1.4 MB on the card a tile instead of 5.6, JPG fallback (#1858)
- f018d455 Rapla: lamp light falls as rays through the haze, LED lights mirror in the puddles again (#1857)
- ceb099d6 Tartu: the look's light part behind ?rich=1 (finish, town haze, four looks to pick, autumn crowns) (#1856)
- 7e8eacfa Far trees kept in the haze 55 % deeper in tone (was 16 %; ?fartone= to try) (#1855)
- 145f7239 Coarser far ground in every city: blocks of 2 m from 420 m, of 4 m from 800 m (was 600 / 1100) (#1854)
- 87e6c051 Audru richer look: damp rallycross gravel, the car wet and dirty there (#1853)
- 13620d99 Steady frame rate: FRAME RATE AUTO / FULL / 40 / 30; AUTO holds missing frames to an even 30 or 40 (#1852)
- 3ea36ed9 Move the driving camera out of frame(): 55 KB to 34 KB of bytecode (#1851)
- a714119e Rapla: street lamps glow in the haze, the town's low sun a tad darker, far trees less pale (#1850)
- bceaeec3 Fast screens: drawn refreshes chosen by the clock, not by counting (#1849)
- 96ba2f4b ERM jump: no climbing before the roof's last 75 m (skylight throws refused) (#1848)
- 027b977c Remove the fence measure: it read the same for smooth and hitchy runs on Martin's Mac (#1847)
- 5406696a Rapla car dirt: the side's edge as Martin drew it (#1846)
- 4785079b Big screens: two samples of edge smoothing in the finish's frame over 2.6 megapixels (#1845)
- 81ed1133 Rapla car wet and dirt, round two: real beads, mist, wheels and exhaust, spray fans (#1844)
- 8403f642 Graphics ladder: computers give up sharpness first (92 %, 85 %), a lighter mirror kept lower (#1843)
- 6ae0c086 Rapla: the player's car wet from the damp track, dirty from the SUPERMOTO gravel (#1842)
- be9b20b1 Mirror fade on the map's building windows too (#1841)
- 7f89a84f Rapla: no pale boxes round the lamps and arrows in the haze, no wires (#1840)
- 15d0d1ee Mirror: show the new picture two frames after its last writing (#1839)
- 1db21a3e Rapla: the lens shuts by the light taken in, the town has the track's haze (#1838)
- 7114d687 Rapla: the trees' shadows cast from the flat tree picture (#1837)
- aaef7b48 Mirror fade: no one-frame flash at each change of pictures (#1836)
- 31d6ad66 Half the mirror on the whole back end of six cars (Passat, Mazda 6, CR-V, RAV4, Carrera GT, Enyaq) (#1835)
- c199ddb1 Rapla: fewer and wider tall grass tufts further off (#1834)
- a4fb4161 Rapla: load the whole lap's map squares before the first lap on a computer (#1833)
- f9d81e3f Mirror kept on a computer's lighter-shadow level at half its rounds; levels climb back after 6 s (#1832)
- fae18d82 Rear window mirror 30 % lower again (rglass 3.5 -> 2.45) (#1831)
- 74af46ea Rear window mirror on all cars down from 8x to 3.5x (Subaru's read as its paint) (#1830)
- 315d691e Mirror: half-size looks and four rounds a second on a computer (#1829)
- 258e5645 Mirror: five rounds a second on a computer with a fade between rounds, up look every third round (#1828)
- 285e65ff ?sharp=0.85: the frame drawn less sharp from the start, to try on a real card (#1827)
- 39d81da2 The haze with the sun at the back: subtler colour, two sliders of its own (#1826)
- 22b62609 Leafy trees: send only the trees filled, into buffers marked as changing, nothing when a piece is unchanged (#1825)
- d46a2596 Rapla SUPERMOTO: ski pyramids on the right hander and last hairpin, wrapped stacks at the apexes (#1824)
- 6004c5de The open sun as a camera's exposure; no ring round the car (#1823)
- df3f2cd7 Whether the card had really finished a frame when the next began: a fence after every frame (#1822)
- eb38f60b The car's mirror: a round that looks and writes in frames of their own, to try (?mirrortest=apart) (#1821)
- b38d419c Rapla SUPERMOTO bridge: floating white sci-fi look (#1820)
- cffec21c The haze thinner and cooler with the sun at the camera's back (#1819)
- ecb206ae The car's mirror: test switches for what its write costs a card (?mirrortest=looks|base|sharp) (#1818)
- 5a70ea0f The car's mirror: three pictures in turn, the one written rested a whole round (#1817)
- 86428fef Audru richer look: his sun shafts 3.8 now that the lens shuts down for an open sun (#1816)
- a2e9aa18 The mirror written into a hidden picture and put in place: no frame writes into the picture the frame reads (#1815)
- f36e7b72 Rapla: new defaults; the lens shuts down for an open sun (#1814)
- abf40c54 Rapla SUPERMOTO: the second bend's inside along Martin's red line, one apex tyre and a row of pastel neon ski pyramids (#1813)
- 7edb6652 Audru richer look: Martin's 15 Dec line, splashes and leaves carried over (#1812)
- fd799f80 The mirror's sixth frame shared out over the round; holding the screen's refresh (#1808)
- 67822c3b Rapla car mirrors: the rear window up, the rear bumper's bottom down (#1811)
- 0e92f7f3 Rapla: the puddles mirror the place without its lamps and glowing arrows (#1810)
- 9d87e635 Chase cam 10 cm further back, a fifth more pull-back with speed (#1809)
- d94091c0 Rapla: the thrown water as a spray of fine drops (#1807)
- 675e26da Rapla: lamp posts back with the level tube alone; far trees kept in a near haze; longer sun shafts (#1806)
- b11fc530 Frames the graphics card had no time for: every frame's card time kept while driving, with what the frame did (#1805)
- 19d50fec Rapla: neon tubes alone with strings of bulbs; a wheelspin tail in puddles (#1804)
- a02d837e Audru richer look: no neon lamp posts (Martin: light poles can be removed in audru) (#1803)
- ffdcf1ee Engine sound: echoes and room from the woods, a touch more from walls (#1802)
- 8f8ff318 The page's busiest code back in the browser's fast code: tyre wall check, the physics step in two, a check for both (#1801)
- 75fc70bb C camera views in every city: close, bonnet, bumper (?cams=0 off) (#1800)

## 2026-12-17 (main 11e6bfa, run 01:20 UTC)

311 of 312 inside; OVER: Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap 70 (budget 2). The machine was quiet (0.15 cores beside the check). Run took 101 minutes.

Cause: the sun rays (#1935, src/world/sunrays.js) gather again in the work queue every 15 m, lap after lap (81 jobs on lap 1, 70 on lap 2 in pirita-audit lap=rapla). Fix: PR #1964 keeps each 15 m cell's beams; lap 2 reads 0 jobs with it (not merged).

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 75 | 230 | OK |
| Phone graphics card at DRIVE | 177 | 250 | OK |
| Phone JS heap at DRIVE | 269 | 420 | OK |
| Phone total at DRIVE | 521 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 565 | 740 | OK |
| Phone graphics card peak in a map jump | 194 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -5 | 20 | OK |
| Phone graphics card peak during the car changes | 191 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 685 | 870 | OK |
| Phone graphics card peak through the centre | 294 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 425 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 178 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 623 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 145 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 495 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 636 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 242 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 343 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 446 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 212 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 509 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 235 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 566 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 604 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 472 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 503 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 721 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 772 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 694 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 600 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 373 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 541 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 142 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 305 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 611 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1296 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 337 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1628 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 77 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.08 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 7.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 75 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 34 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 6.9 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 68 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 41 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 48 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 3 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.27 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 21 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 8 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 24 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 3 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 37 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 8 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 29 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 34 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 36 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 28 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 33 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 81 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 14 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 21 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 26 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 15 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.34 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 10 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 21 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 8 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 1 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 1 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 41 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 21 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 16 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 10 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 413 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 360 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 163 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 521 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 714 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 527 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 70 | 2 | OVER |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 463 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 6 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 8 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 70 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 9.4 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 14.2 | 45 | OK |
| The big map dragged: the longest frame (ms) | 100 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 33.8 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 15.1 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 6.9 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 887 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often (substep): KB of bytecode | 47.1 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 5 | 40 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 4 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 8.1 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.75 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 6 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 6.4 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 4.19 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 2 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 3 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 14 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 40 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.15 | not judged |  |

Against the 2026-12-16 run: phone total at DRIVE 523 -> 521, phone total after 2 km through the centre 696 -> 685, phone total at the Raadi stage (?raadi=1) 421 -> 425, phone total along Tallinn's Pirita-Kose lap (?tln=1) 506 -> 623, phone total at DRIVE in Tallinn (?city=tallinn) 452 -> 495, phone total after 2 km through Tallinn's old town 606 -> 636, phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) 336 -> 343, phone total after hops round the Audru lap and the rallycross 436 -> 446, phone total after 2 km more through Pärnu's centre 502 -> 509, iPhone after a timed lap of Pirita-Kose (?tln=1): total 515 -> 566, iPhone after a timed lap of Pärnu's Audru circuit: total 456 -> 472, iPhone after a timed lap of Tartu's Toomemägi: total 717 -> 721, iPhone back in the centre with H after the ERM: total 574 -> 600. Grew by over 10 %:

- phone total along Tallinn's Pirita-Kose lap (?tln=1): 506 -> 623 (budget 630)
- top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame: 528 -> 611 (budget 800)
- top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame: 260 -> 337 (budget 400)
- desktop drive: longest the game was busy without a break (ms): 42 -> 77 (budget 150)
- desktop drive: longest gap between frames (ms), not judged: 58 -> 75 (not judged)
- lap drive: longest the game was busy without a break (ms): 35 -> 41 (budget 100)
- lap drive: pictures sent to the graphics card (megapixels): 43 -> 48 (budget 165)
- lap drive: frames that sent over 1.1 megapixels of pictures: 2 -> 3 (budget 10)
- lap drive: frames whose game code took over 16.7 ms, not judged: 5 -> 8 (not judged)
- stage drive: times the game was busy for over 25 ms: 2 -> 3 (budget 8)
- stage drive: times the game was busy for over 33 ms: 0 -> 1 (budget 4)
- stage drive: longest the game was busy without a break (ms): 30 -> 37 (budget 100)
- stage drive: times the game was busy for over 16 ms, not judged: 6 -> 7 (not judged)
- Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms: 2 -> 7 (budget 8)
- Pirita lap drive: times the game was busy for over 33 ms: 0 -> 1 (budget 4)
- Pirita lap drive: times the game was busy for over 16 ms, not judged: 24 -> 28 (not judged)
- velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms): 13 -> 21 (budget 100)
- velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged: 0 -> 2 (not judged)
- velodrome drive as a phone: longest the game was busy without a break (ms): 12 -> 16 (budget 100)
- velodrome drive as a phone: times the game was busy for over 16 ms, not judged: 0 -> 1 (not judged)
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms: 0 -> 1 (budget 8)
- Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms): 18 -> 26 (budget 100)
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged: 3 -> 10 (not judged)
- Audru circuit drive as a phone: longest the game was busy without a break (ms): 19 -> 21 (budget 100)
- Audru rallycross drive as a phone: longest the game was busy without a break (ms): 15 -> 19 (budget 100)
- Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged: 0 -> 1 (not judged)
- drag strip drive as a phone: longest the game was busy without a break (ms): 16 -> 21 (budget 100)
- drag strip drive as a phone: pictures sent to the graphics card (megapixels): 3 -> 4 (budget 20)
- drag strip drive as a phone: times the game was busy for over 16 ms, not judged: 0 -> 1 (not judged)
- Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms): 8 -> 16 (budget 100)
- Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged: 0 -> 2 (not judged)
- Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged: 462 -> 521 (not judged)
- Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap: 0 -> 70 (budget 2)
- Tallinn map spots: most model sent inside one drawing after GETTING READY (MB): 3.3 -> 6 (budget 6)
- Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged: 7 -> 8 (not judged)
- Tallinn map spots: the longest GETTING READY after a jump (s), not judged: 6.2 -> 9.4 (not judged)
- the big map dragged: frames a second, not judged: 26.7 -> 33.8 (not judged)
- 60 players online: times the online code kept the page busy for over 5 ms in 40 s: 1 -> 4 (budget 10)
- a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s: 3 -> 6 (budget 10)

Boards:

```
BOARDS (Tartu): 34 records (27 drives judged against their car), 12198 laps' split times compared. 8 worth a look:
  raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
  raadi bz4x 1:48.02 063CCC: on the board with no drive stored
  raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
  raadi enyaq 1:46.90 063CCC: on the board with no drive stored
  raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
  raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
  raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
  the lap clock's leeway is nearly used by ordinary laps (98 in 100 within -0.97 to +2.27 s of -1.50 to +3.50)
  refused by the server in the last 24 h (of its last 50): drag 20, jump 3, race finish 1, clock 1
  lap clock: 657 laps, the server's clock against the lap time from -2.98 to +4.99 s (98 in 100 within -0.97 to +2.27); leeway -1.50 to +3.50 s, 5 outside
  race finishes: 120, the racer's own time -0.81 to +0.24 s before the server saw the car over the line, at most +0.25 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 3 of 5; car check at most 3.3 s over, of 3
  record drives sent: 169, at most 100.5 s over a limit, of 3
  record drives against where the car was seen: 164, at most 7 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 6128 laps' split times compared. Terrace board: 20 names, best 0:05.87 SynthLagoon (rocket). Nothing stands out.
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 1621 laps, the server's clock against the lap time from -2.56 to +10.06 s (98 in 100 within -0.03 to +2.08); leeway -1.50 to +3.50 s, 12 outside
  race finishes: 13, the racer's own time -0.52 to +0.16 s before the server saw the car over the line, at most +0.16 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0.1 s over, of 3
  record drives sent: 232, at most 9.9 s over a limit, of 3
  record drives against where the car was seen: 231, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 2587 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 977 laps, the server's clock against the lap time from -1.14 to +2.33 s (98 in 100 within -0.15 to +2.01); leeway -1.50 to +3.50 s, 0 outside
  race finishes: 59, the racer's own time -0.78 to +0.38 s before the server saw the car over the line, at most +0.38 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 2 of 5; car check at most 1.4 s over, of 3
  record drives sent: 369, at most 69.3 s over a limit, of 3
  record drives against where the car was seen: 365, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
```

Commits on main in the 24 h before the run (75):

- 11e6bfa0 3D clouds: no reads for the removed high clouds (five a lit step) or for CLOUD SEE-THROUGH at 0; the same picture (#1963)
- 799b539f Warmer sends near-only things' and copies' buffers ahead as it lets them in: Rapla's lap 11.6 -> 6.4 MB of buffers inside drawings, tall grass 3.9 -> 0 (#1962)
- e3efdb69 Water mirror: its drawn box from each seen piece's own outline, cut at the camera, not the whole picture where a piece reaches behind it (#1961)
- 1ec4376c Fog shadows: no shadow reads where nothing uses them (under a hundredth of fog and no low cloud: the road and the car near the camera) (#1960)
- 358c8481 Sun rays: a beam faded out whole is put outside the picture, so nothing of its sheet is filled (#1959)
- 8e5aee76 Car's look round rests while the car stands still: a new round only after 0.3 m or 2 s (#1958)
- 16670e28 Water's true mirror only for water the frame shows: occlusion queries, the river in 320 m squares, the mirror drawn only in the box where the seen water stands (#1957)
- 7dd67b11 Rapla: misty spray chasing the car on wet ground, sand and stones off gravel (#1956)
- 8dad4050 Patchy fog removed (Martin 16 Dec: turned down everywhere, can go): its noise lines out of every material's fog, FPATCH slider gone (#1954)
- d231c817 3D clouds laid into the scene by their own distance (banner, pills, tree edges in front), milkier, no high clouds (#1955)
- 8e8aa870 The wood floor at Toomemägi, Majoraadi, the velodrome and both Audru tracks (#1953)
- 5fef3f57 3D clouds: no coarse grain (pattern moves each frame, frames blended and clamped) and crisp edges at thin near things (#1952)
- 4479fd5b Rapla: Martin's new defaults of 16 Dec evening (#1951)
- c8df1cec GT3 RS: engine-lid stop lamp glows only inside its housing (#1949)
- 1ebb5fe9 First load: a map file that stops coming is asked for again, the garage's wait keeps its 15 s cap by the clock, the CONTINUE HERE wait is no failed load; F and N on the loading screen and in the garage (#1950)
- 4f844975 Rapla SUPERMOTO: timing line 20 m before the first jump (#1948)
- 9add0667 Supermoto: no road-tyre call on its lap; dirt builds at half the rate; another car voids a hotlap (page and room) (#1947)
- 1fe32a17 Sun rays: start where the light leaves the crown, upper part only under a sunward canopy, lone trees a third (#1946)
- 9ef04929 Mirror fade on every part of a car and the other surfaces that skipped it (#1945)
- ec0bf578 Low clouds as 3D bodies of cloud (rich=1, computers) (#1944)
- 58fe30b1 Rich look: sky sun at 20 degrees in every city (his sunup 20) (#1943)
- 3b17eca0 Rapla SUPERMOTO bridge: earlier start that bends on the deck, higher crest and a quick drop into a straight jump, open ends on pylons (#1942)
- 3b37954c ERM seen from far: a 300-triangle far form drawn inside the view's end, kept out of the haze to 1.5 km (Martin 16 Dec) (#1941)
- dc698bbf Tartu rich look: Tallinn's new defaults for Tartu too (Martin 16 Dec 18:39) (#1940)
- 342f65e3 Tallinn rich look: Martin's new Tallinn defaults (16 Dec 18:36) (#1939)
- ac8c7a1c Street lamps' rays a tenth as long and softer glow; sun rays reach past the crowns; sky sun at 13 degrees (rich=1) (#1938)
- 11483a73 Rapla SUPERMOTO: gravel wedge at the bridge's foot, first bend's stacks and ski pyramids, broader level jumps, pools in low places (#1936)
- a7ce69a8 The wood's floor carried over the open ground to the track's edge, FLOOR TO THE TRACK slider (#1937)
- f1cb4cd0 Sun rays through the woods as placed sheets of light (rich=1); fog shadows keep the shade; RICH pill only while driving, four-city list fits (#1935)
- b65ccef0 Things the warmer lets in come out of the haze over 0.35 s (#1934)
- f7adcfd2 Tall grass along Majoraadi and the drag strip, in the ground photo's colours (rich=1) (#1933)
- e1a402d6 RICH · ON / OFF pill: reload with the richer look turned over at the same spot (#1932)
- e0b07779 Every plant follows TREE CONTRAST, TREE COLOUR, TREES IN THE AIR (wood floor ferns and bilberry, far tree views) (#1931)
- b92089ca Fog rays: reads on shells round the camera, so turning no longer reshuffles them (#1930)
- 2802b37d Fog rays in front of the sky too, sun's shadow box snapped to whole texels (#1929)
- ee4587d1 Audi 200: BBS lip a thin edge curving like a bowl into the gold mesh, bolts at its foot (#1928)
- 6c97c478 GT3 RS: diffuser with 4 ribs a side and 3 gaps between (was 6 and 5) (#1927)
- d1172cc6 Audi 200: right front door glass corner out onto the pane at the A pillar (#1926)
- 995b68d4 Town switch from the garage: DRIVE fills as the bar with a pulsing LOADING, car shown whole out of a dark screen, sound after; every loading bar runs to 100% before it goes (#1925)
- 9c06128d Audi 200: side glass on one smooth surface with the pillars, stretched tyres (#1924)
- a3125af3 GT3 RS: diffuser with narrow ribs and open tunnels between them (#1923)
- 834167bd GT3 RS: clean windscreen, left lettering reads right, half mirror on the back end; calipers stand still on every car (#1922)
- 31cb3038 Audi 200: side windows flush with the frames and in one line along the side (#1920)
- 2807882d Fog shadow rays whole: reads spread across the sun's way, smooth contrast, patchy fog lifts rays less (#1921)
- 1bf000cd Fog shadows: sun's light only where shade lies along the way, soft ceiling, sharper rays (#1919)
- 90683a7e Low clouds: follow the road up faster with a soft floor, CLOUD COLOUR slider (#1918)
- 5fb320d7 Loading bar: the first half of the figures in the first tenth of the bar, the second half over the rest (#1916)
- ebc1c7b5 Hand-built windows mirror again: grey-blue and teal panes count, Orident's curtain wall marked as windows (#1917)
- 658bf312 Loading bar moves evenly (browser-run creep); town switch from the garage arrives behind the car (#1915)
- c7162bb6 DRIVE from the garage: a short fade, then a glide in from behind and over the car (#1914)
- 60da59c9 Towns: near trees and bushes fit in (tree contrast, colour, air veil; wood-grown spruces in Tartu and Tallinn) (#1913)
- 83143d3b Garage usable at once: the start's building settles behind the loading bar; Winbaum's font wait no longer spins (#1912)
- 17c1ebfa Tartu: his new defaults; CAR PAINT MIRRORS no longer dims house windows and water at low values (#1911)
- f816f938 Window mirrors: pale panes mirror, no halo on the wall round them (Playtech) (#1910)
- 67e4e32b Fog shadows: steps on world-fixed planes (steady as the car drives), shade and rays in patchy fog and low clouds (#1909)
- e496bb1f Low clouds: fluffier, a higher layer (HIGH CLOUDS), sky-coloured (#1908)
- 64b58f6e Fog shadows: no diagonal lines (2x2 block averaged march, 24 steps' worth for 6 reads); FOG SHADOWS value to 3 (#1907)
- 1992a888 Close chase cam a touch higher and further back, more pull-back with speed (#1906)
- a3723764 Tallinn rich look: Martin's own line as Tallinn's defaults, Tartu keeps its line (#1905)
- b7417caf Rich look: low clouds over the trees (LOW CLOUDS, CLOUD HEIGHT, CLOUD SEE-THROUGH) (#1904)
- e5ad47cc Lamp rays softer everywhere, LEDs brighter in Rapla's mirrors, splashes on damp grass (#1903)
- b4d4414a Tallinn rich look: Rapla's tall grass at the velodrome, wood floor and young trees along Pirita-Kose, built at city load (#1902)
- 73532761 Rapla: his new defaults, no squares round lamps under the lens blur, steady fog patches when the camera turns (#1901)
- ffbcf93a Lens blur: light passes it, road ahead sharper, coarser grain (#1899)
- 83f5c5d1 Rich look: the sun disc a touch higher (8 degrees, was 5.5) on rich=1 pages (#1900)
- 72f67967 Lap boards: keep the drives of each car's three best drivers on every track (Martin) (#1898)
- a103f41a Patchy fog: steady while driving, bigger patches that part as you drive in (#1897)
- 7cbef5c3 Rich look: clearer light rays in the fog shadows, SUN HEIGHT slider (#1896)
- 38c4a24d Tallinn rich look: the velodrome's racing line less glossy on the straights too (#1895)
- 01efe773 Water's true mirror: six pictures a second, a sixth of the pixels, faded between (#1894)
- 4b230d54 Rapla: the air photo's tree shadows lifted round the tracks (baked once, tiles packed again) (#1893)
- 8dcf9633 Water: read the faded-from mirror picture with its own spot's parallax (#1892)
- 573a774a Build it light from the start: checklist in CLAUDE.md, tools/light-lint.mjs on every PR, shared grain for nuance (#1891)
- 868d7901 Lens blur character: Helios swirl, Trioplan bubbles, darker blur, blur grain (#1890)
- b70a016e Window mirrors: a slider of its own for the other glassy parts (Tartu, Tallinn) (#1889)

## 2026-12-18 (main efdac45, run 01:20 UTC)

244 of 253 inside; OVER: phone graphics card at DRIVE 261 (budget 250); phone graphics card peak during the car changes 274 (budget 250); phone graphics card peak at the Raadi stage 261 (budget 240); phone total along Tallinn's Pirita-Kose lap (?tln=1) 640 (budget 630); iPhone back in the centre with H after the ERM: total 647 (budget 630); lap drive: most megapixels of pictures sent in one frame 2.76 (budget 2); the big map dragged: the longest frame (ms) 1633 (budget 350); 60 players online: times the online code kept the page busy for over 5 ms in 40 s 19 (budget 10); a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 11 (budget 10). The machine was quiet (0.18 cores beside the check). Run took 107 minutes.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 75 | 230 | OK |
| Phone graphics card at DRIVE | 261 | 250 | OVER |
| Phone JS heap at DRIVE | 278 | 420 | OK |
| Phone total at DRIVE | 614 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 644 | 740 | OK |
| Phone graphics card peak in a map jump | 259 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -7 | 20 | OK |
| Phone graphics card peak during the car changes | 274 | 250 | OVER |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 721 | 870 | OK |
| Phone graphics card peak through the centre | 309 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 485 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 261 | 240 | OVER |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 640 | 630 | OVER |
| Phone graphics card peak along the Pirita-Kose lap | 165 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 522 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 649 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 271 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 408 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 466 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 232 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 550 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 259 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 548 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 617 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 485 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 516 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 756 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 781 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 746 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 647 | 630 | OVER |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 388 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 548 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 142 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 307 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 545 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 1155 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 283 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 1714 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 40 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.5 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 81 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 42 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 8.1 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 80 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 36 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 42 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 5 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 2.76 | 2 | OVER |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 52 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 29 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 32 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 26 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 16 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 30 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 36 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 19 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 29 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 81 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 16 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 12 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 2 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 32 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 15 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 8 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 17 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 9 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 2 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 30 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 5 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 23 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 1 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 25 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 5 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 21 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.52 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 9 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 888 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 401 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 351 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 181 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 521 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 730 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 532 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 472 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.6 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 5 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 98 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 7.3 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 29.7 | 45 | OK |
| The big map dragged: the longest frame (ms) | 1633 | 350 | OVER |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 14.7 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 21.5 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 5.8 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 1622 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often (substep): KB of bytecode | 47.2 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (maskSteps) | 5 | 40 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 19 | 10 | OVER |
| 60 players online: the online code's most in one stretch (ms) | 10.8 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.99 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 1 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 11 | 10 | OVER |
| A race of 30: the online code's most in one stretch (ms) | 8.8 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 1 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 4.43 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.05 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 1 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 1 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 64 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0.02 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.18 | not judged |  |

Against the previous run: phone total at DRIVE 521 -> 614. Grew over 10 %: phone graphics card at DRIVE 177 -> 261; phone total at DRIVE 521 -> 614; phone peak in the 5 s after DRIVE, garbage included 565 -> 644; phone graphics card peak in a map jump 194 -> 259; phone graphics card peak during the car changes 191 -> 274; phone total at the Raadi stage (?raadi=1) 425 -> 485; phone graphics card peak at the Raadi stage 178 -> 261; phone graphics card peak along the Pirita-Kose lap 145 -> 165; phone graphics card peak through Tallinn's old town 242 -> 271; phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) 343 -> 408; phone graphics card peak through Pärnu's centre 235 -> 259; desktop drive: game code per frame, 95th percentile (ms) 7.4 -> 8.5; phone drive: longest the game was busy without a break (ms) 34 -> 42; phone drive: game code per frame, 95th percentile (ms) 6.9 -> 8.1; phone drive: longest gap between frames (ms), not judged 68 -> 80; lap drive round the race track: times the game was busy for over 25 ms 2 -> 5; lap drive: frames that sent over 1.1 megapixels of pictures 3 -> 5; lap drive: most megapixels of pictures sent in one frame 1.27 -> 2.76; lap drive: times the game was busy for over 16 ms, not judged 21 -> 52; lap drive: frames whose game code took over 16.7 ms, not judged 8 -> 29; lap drive: game code in a frame, the longest (ms), not judged 24 -> 32; Pirita lap drive: frames that sent over 1.1 megapixels of pictures 0 -> 2; Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 14 -> 16; Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms 1 -> 2; Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) 26 -> 32; Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) 8 -> 9; Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged 1 -> 4; Audru rallycross drive, a lap: times the game was busy for over 25 ms 0 -> 2; Audru rallycross drive, a lap: longest the game was busy without a break (ms) 20 -> 30; Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged 2 -> 5; Audru rallycross drive as a phone: longest the game was busy without a break (ms) 19 -> 23; Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged 1 -> 2; Rapla kart track drive as a phone: times the game was busy for over 25 ms 0 -> 1; Rapla kart track drive as a phone: longest the game was busy without a break (ms) 15 -> 25; Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged 0 -> 1; Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged 163 -> 181; Tallinn map spots: the longest frame under GETTING READY (ms), not judged 70 -> 98; the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 14.2 -> 29.7; the big map dragged: the longest frame (ms) 100 -> 1633; the big map dragged: a tile painted (ms), not judged 15.1 -> 21.5; Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged 887 -> 1622; 60 players online: times the online code kept the page busy for over 5 ms in 40 s 4 -> 19; 60 players online: the online code's most in one stretch (ms) 8.1 -> 10.8; 60 players online: times the game was busy for over 25 ms, not judged 0 -> 1; a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 6 -> 11; a race of 30: the online code's most in one stretch (ms) 6.4 -> 8.8; new kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card 0 -> 1; new kinds of car: most model in one frame (MB), not judged 2.04 -> 4.43; a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 40 -> 64; a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 0 -> 1.

Commits merged in the last 24 h:

- efdac454 Leave out of the frame what stands wholly behind something (#2086)
- 793ff4d5 Lawn and field floor kinds made ready with the other plain kinds (#2085)
- d64cb5a4 Shader programs kept once made: the ground's no longer made again out on the road after DRIVE (#2084)
- 46e48c19 Phones' programs without dead fog-shadow and cloud lines; round drawn after far moves on phones (#2083)
- b47f5dcb Far moves wait under GETTING READY for the new spot's building; the hitch line names its three longest hitches (#2082)
- 0ddcb9f9 Tartu's garage drone shots along the lap's hand-built streets (#2081)
- e008a635 Plain material kinds made ready behind the first bar (Toomemägi lap with rich: hitches over 25 ms 10 -> 1) (#2080)
- 373e549f Sun rays: a cloud's beams start inside its body and come in by its underside, no gap of sky (Martin: "there is the cloud, then a gap and then the ray") (#2079)
- 27ba0a7e Garage drone shots: low views towards the sun, drifting; stills of all four cities from them (#2078)
- 21c6863a Sun rays: a kept cell's beams fade in and out as a gathering's do (his "rays have gaps": beams of the set before were cut at once) (#2077)
- 03c570e8 Sun rays: each 15 m cell's beams kept, so a lap driven again queues no gathering (Pirita-Kose 399 -> 0, velodrome 24 -> 1, Rapla 70 -> 0) (#2076)
- d9c7ec70 DRIVE loads in the garage: DRIVE button is the bar, garage opens onto the car when the road is ready (#2075)
- 68695c67 DRIVE's own bar over the road, not the game's loading screen (#2074)
- 3be91bb8 phone-first-minutes: frames under DRIVE's loading bar are not driving (#2073)
- ed1d4c61 Tartu and Tallinn: his 23:08 look line as default (#2072)
- acf82875 Garage stills of Tartu and Tallinn with the richer look (#2071)
- c3da0040 DRIVE's bar for any DRIVE with work left; queue hurried and no hitches counted under it; Android parked cars built under it (#2070)
- 06ae7d1d Sun rays: each 15 m cell's beams kept, so a lap driven again queues no gathering (Pirita-Kose 399 -> 0, velodrome 24 -> 1, Rapla 70 -> 0) (#2069)
- 3cf8cdcd Phones: DRIVE's own loading bar, garage shown once DRIVE works at once, cheaper clouds and cloud shadows (#2068)
- 34991099 Tree shadows from the whole shadow box, not only the leafy pool (#2067)
- 52a233e8 Woods without sudden steps: trees dissolve between forms, speed cut eased, far views' tone matched, shadow edge faded, sun rays fade (#2066)
- 04cf82e9 Tartu and Tallinn: his 21:08 look line as default (#2065)
- 0f66f2e0 Bridges over water: the river banks' dark silt no longer painted on the deck (#2064)
- 57ccbcaf Every page starts in the close chase camera (#2063)
- bd206f83 Garage car pictures in the grey studio (#2062)
- 4372a746 Garage car pictures: a bit less contrast (0.85 towards each car's mean) (#2061)
- 5b378bfc Roof mirror fades on kit cars' black roofs (#2060)
- 00c4fdd1 Sun dapple fades in from the shadow box's edge and with distance (#2059)
- 8f2b0ad6 Tartu and Tallinn: his 19:43 look line as default (mgreen/mvary kept) (#2058)
- 15820591 Garage car pictures: sides and lower front a touch darker, roof and glass full (#2057)
- e4aa7d77 Garage car pictures: a stronger, sharper mirror (#2056)
- 4e7e0380 Tartu and Tallinn: his new look line (17 Dec 19:07 Tallinn); mgreen/mvary kept (#2055)
- f8e859f0 Rapla spray: wake mist fuller from low speed, tyre mist back to full (#2054)
- 2f881a17 Garage car pictures with the glossy mirror paint look (#2053)
- f1ef30bf Car water: running trails with a bead at the foot on upright faces and sloping glass (#2052)
- 43bea142 Sun's dapple and cloud shadows on the ground; no beam flicker; fewer beams under lone clouds (#2051)
- 43f033ce Rapla: wet spray gathers in the car's wake (across the back, along the rear quarters, trailing side in a slide) instead of jets from each wheel (#2050)
- 287ec67e Car water drops off the grid: rows and columns slid, free place in the cell, clusters, older drops, a few runs (#2049)
- 4311786f Smoother edges in the finish: FXAA-style edge smoothing in its one pass (cars' silhouettes, mirrors, rails) (#2048)
- 406438ea Rapla SUPERMOTO button starts at Rapla's general start spot (RAPLA_RESET) (#2047)
- 5b0f6f38 Cloud rays ease in and out and grow down from the cloud; clouds' dark body and warm rim off (#2046)
- 8da2d5a4 Audi 200: rear plate panel matte black and gradually recessed (#2045)
- b352425b Sun rays from the clouds: beams under the clouds towards the sun, clouds and medium mist seen against the light (#2044)
- 025886c4 Clear coat lifted on graphics levels without the sun's shadow (#2043)
- 1267f21e Rapla: Martin's third line of defaults, 17 Dec (#2042)
- 5da5c48a Cars keep their gloss on graphics levels without the look round (#2041)
- 0e070e73 Majoraadi's turf in soft pastel patches: lilac, warm straw, cool sage (TURF VARIETY, mvary 0.6) (#2040)
- 2976f414 BLUR GRAIN to 4 and BLUR GRAIN SIZE (bgsize) slider (#2039)
- a4552213 Tartu and Tallinn: his new look line (17 Dec 17:11 Tallinn) (#2038)
- 2a7ddeaf Low clouds stay put in the world: keep their box, fade past the haze, their own slowly eased ground (#2037)
- 2808a659 Wet tarmac's stones: only damp and pools (Rapla, Audru), the dry towns' film as before (#2036)
- 1f75513d Rallycross halo: the same smoothing as the lap edges, shared in src/race/edgelevel.js (#2035)
- bb1bd1ec Rapla SUPERMOTO: the start arch's right post 2 m past the gravel (was 4) (#2032)
- 0e226d48 Rapla: Martin's second line of defaults, 17 Dec (#2034)
- 943a8c98 Tarmac's stones break the mirror a fifth as much where it is wet (pools, damp, the film's patches) (#2033)
- 0768ba0f Mists and low clouds lit by the sun's rays: shade under the trees, warm light through the gaps (SUN RAYS slider) (#2031)
- 40cb73ea Soften pond and river banks on pages with the richer look (#2029)
- 565cf1cb Lap edge bands: one height where pieces meet, smoother over kerbs and bumps (#2030)
- 95bede6b Emajõe: the grass bank behind the river-side pavement drawn by the ground tiles, not a flat green band (#2028)
- 88f30ab6 Medium mist: patches float at heights of their own about the floor (gmmidv MEDIUM MIST HEIGHT MIX) (#2027)
- 9fb18b19 Tartu and Tallinn: his new default look line (17 Dec) (#2026)
- 631e7783 One slider for the low mist's, the medium mist's and the low clouds' colour (lowsat, MIST & CLOUD COLOUR) (#2025)
- 13450f15 Build the Majoraadi stage behind the loading bar on computers (#2024)
- 5d0b1aa6 Low clouds rebuilt as drifting sheets from Martin's smoke clips: heaps, streaks and banks at different depths, cheap hashed noise, phones too (?skyclouds=0 the old clouds) (#2023)
- b02de307 Majoraadi's grass greener: MAJORAADI GREEN (mgreen 0.85) in the ground's program round the park, the tall grass the same (#2022)
- a866c418 Glowing arrow boards without a pale box in the haze (#2021)
- f023ab87 Mist follows slopes column by column, thins more when driven through, plus a medium mist layer (#2020)
- 11fa2cab Toomemägi tennis windscreens: nuance at no cost (#2015)
- b50e7f15 Majoraadi's gravel given real-life patchiness: packed damp patches, sandy stretches, stone drifts, filled holes (GRAVEL CHARACTER slider) (#2019)
- 2b3a1039 Rapla: Martin's new defaults of 17 Dec (#2018)
- d4911ba5 Low mist: LOW MIST WIDTH slider (gmwide) widens the patches without making them taller (#2017)
- 7740e730 Low clouds: no floor under CLOUD HEIGHT - 26 m, so a high setting lifts the banks over the trees (#2016)
- 8a00a860 Trees: no dark rim round the far trees' lit views (impostors, every rich page) (#2014)
- d1f61820 Majoraadi start: sand and stones kept to the tarmac's edges (narrow strip between gravel paths was covered all over) (#2012)
- 1e8d1b94 Low mist: no straight cut where a patch meets the ground (#2013)
- c17416c2 Setts laid by hand: per-stone tilt, tone and warmth, joints fade by pixel size (Toomemägi start swirl) (#2011)
- d860b842 Splash and a quiet sound when a car goes into a river, lake or pond (every city) (#2010)
- 7503e87e Draw the scene round the start once each way behind the loading bar (Tallinn start stutters) (#2009)
- 36f2c765 Tallinn Christmas market: 28 detailed huts (from 36 plain), one shared model as copies (#2006)
- f095416c Linnahall's added parts given real-life character: grain, slabs, worn paint, limestone blocks, helicopter detail (#2007)
- 8f26b8af Tallinn centre: the hand-painted glass towers mirror as glass, panes kept (#2008)
- bbc3e550 Tallinn airport with character: worn asphalt, stains, weathered slats, grained concrete and steel, barrier details (#2005)
- ad7225ee Kopli liinid: the playground, beach steps, masts and board with real wear (#2003)
- 00aa68b5 Tartu's big map: an Ülenurme star (the drag strip), onto a free lane's line as the ÜLENURME button (#2004)
- 89875686 Other players' cars in a crowd: shadows and mirrors from stand-ins, thinned bodies past 25 m, a hold step, fewer name writes (#2001)
- 9ffef3d5 Wood floor, young trees and field litter on the ERM jump's landing ground (Tartu rich=1) (#2002)
- a3d1a0cb Kadriorg: pools and fountains as the city's water (mirror), stone grain kerbs, flower bedding (#2000)
- b21f05ea Laid lawns and verges take the laps' wood and field floor (rich look) (#1999)
- b874efdf Field litter on the grass of the most-driven squares and round every map spot to 350 m (rich=1) (#1998)
- 1bbcd391 Low mist drifting over the ground: LOW MIST and LOW MIST SIZE sliders, the haze's colour (rich look) (#1997)
- 1206c1a0 Orident's ground floor glass mirrors the street over its blinds (#1996)
- 9176e302 Field litter round every map's named spots (all cities, rich=1; Rapla's town too) (#1995)
- aaac95cc Tartu window mirrors: whole panes up close, the first corner's green glass mirrors (#1994)
- e2de67b9 3D clouds: smooth B-spline stretch (no squares), five sheets, CLOUD COLOUR drives the clouds (#1993)
- ed2de3a9 Field litter out to 160 m from the laps (phone 110) and a kept field's on the velodrome pitch (#1992)
- e034a4d9 Martin's corrected defaults for Tallinn and Tartu: cloud height 59 (17 Dec 10:52) (#1991)
- 82e91934 Tartu and Tallinn rich look: Martin's new defaults for both (17 Dec 10:46) (#1990)
- cb371415 3D clouds: laid in as three sheets at spread distances (crowns veiled in steps, no on/off flicker), distance kept steadier (#1989)
- f03581ce Rich look: edges between grass, gravel and tarmac blended (grass and litter over the edges, sand and stones spilling onto the tarmac, no grass or tarmac left beside a gravel strip; ?edges=0) 
- 6e72aec6 Far trees lit from every side (impostors) on every page with the richer look on a computer, not Rapla alone: a Tartu page 10-18 % fewer triangles a frame, the same picture (#1987)
- 7ea507b3 Trees: flat pictures baked over their green fill, not black (#1988)
- 5a3361c0 Field litter on the open grass near every lap (rich=1): thatch, clover, worn earth, molehills, seed heads; Ülenurme drag strip area, the velodrome field round the pitch (#1985)
- 5ec4fcfc Garage and menus at 30 pictures a second on a computer while nothing is queued or sent ahead (?menu30=0 every refresh); driving untouched (#1984)
- b85db380 Fog shadows: four shells 18 m apart on the middle graphics levels (half the shadow reads, ?fogshells=8 eight); metres driven kept under 72 so the shells no longer jump 6 m every 24 m driven (
- c9d0ec57 3D clouds: half the pixels marched a frame (2 x 2 checkerboard changing sides), the rest read from the last frame's march where its cloud stood; within 0.35 of 255 standing, turning and drivi
- d92676a5 Rapla: wrapped tyre stacks three times as heavy (bundles 36 to 108 kg, wrapped wall blocks 42 to 126 kg a half) (#1982)
- 658963c4 Trees: no dark outline round the flat trees' boughs (#1980)
- b3fc3348 SUPERMOTO: right gantry tower 4 m out, its room on the course; inside limits at the five gravel bends, 3 m outside leeway (#1977)
- 8debb3cf City pill: the car's sound waits under the blur until the road shows (cityWake), as the garage's DRIVE does (#1979)
- e21ab514 Rapla: tyres leave a wake in puddles that closes up within a second or two; drops as small lenses, sheets tearing into drops, a crown at entry, a fan off the tread (#1976)
- 7c1f0e18 Car bodies' pictures packed: <car>.body.ktx2 beside each GLB (ETC1S q255), 22 -> 5.6 MB on the card a kind of car, same to the eye; one KTX2 loader for the page; light-lint holds the KTX2 to 
- a6ea5694 3D clouds: treetops stay whole before a bank (laid in 1.2x + 25 m behind the mean), no flicker standing still (longer history, wider clamp, half-float pictures) (#1975)
- 287eb48d Rapla: H and START put the car on one spot for both laps, by the SUPERMOTO bridge's far foot (#1973)
- c940d1c6 GT3 RS: no red glow beside the engine-lid stop lamp (the body's own glow picture and red paint round the housing cleared) (#1972)
- 650f8224 SUPERMOTO: timing line 7 m further on, the black gantry over it (#1971)
- 24409cf8 Water squares: the sea and river cut in squares that double until there are at most 160 (Tallinn's water 4,943 pieces -> 307, Pärnu 1,579 -> 169, Tartu 522 -> 294): the nightly's Pirita phon
- 4e704d58 Bumper cam 20 cm higher (#1969)
- 28e2f528 GT3 RS garage pictures rendered again from the fixed body: windscreen without the grey patches, the left GT3 RS reading the right way, the new wheels (#1968)
- d869d675 Keep the sun's shadow of what stands still: drawn whole when its box moves 6 m or every 0.5 s, copied back each frame with only what moves drawn over it (Tartu rich: 369 -> 251 draws standing
- 135a5233 Start ahead in every city on computers: what stands within 400 m of the start (Rapla 800) goes to the card behind the garage, nearest first; Toomemägi rich lap 4.4 -> 0.4 MP of pictures insi
- 026d457e Car mirror: a round at most every 0.5 s under 30 km/h and in the BUMPER view (no car in the frame), the fade stretched with it (#1965)

Cause of the five phone memory overs: #2068 (3cf8cdcd, DRIVE's own loading bar) draws the scene round the car four ways on phones too, and an iPhone then sends its whole surroundings to the card (bisected with the first phone pass: 195 MB at DRIVE before it, 261 from it; `?drawround=0` 195). Fix: PR #2089 leaves `drawRound` out on a `tightPhone` (not merged). The check's phone parts with it: graphics card at DRIVE 195, car changes peak 209, Raadi peak 195, Pirita-Kose lap total 534, iPhone back after the ERM 630 of 630: all phone figures inside. Not looked into: lap drive most MP in one frame 2.76/2, big map dragged longest frame 1633/350 ms, 60 online 19/10 and race of 30 11/10 (both noise before).

## 2026-12-19 (main 0c76f93, run 01:21 UTC)

308 of 312 inside, 4 OVER, alone (others 0.07 cores). The two iPhone trip overs come from the rich look's launch in Tartu and Tallinn (#2113): the trip alone with ?rich=0 reads 727 most / 641 back in the centre, with the rich look 802 / 703 (the wood floor is about 18 MB of it). Raadi lowest level pieces 142 -> 161 on the same day (not probed, likely the rich look's pieces). Lap most MP in one frame 2.76 was over last night too. No PR: what phones give up of the rich look is Martin's call.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 76 | 230 | OK |
| Phone graphics card at DRIVE | 206 | 250 | OK |
| Phone JS heap at DRIVE | 292 | 420 | OK |
| Phone total at DRIVE | 574 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 613 | 740 | OK |
| Phone graphics card peak in a map jump | 222 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 219 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 808 | 870 | OK |
| Phone graphics card peak through the centre | 324 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 540 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 212 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 580 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 176 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 500 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 708 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 273 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 361 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 491 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 231 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 536 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 253 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 573 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 633 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 500 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 511 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 811 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 814 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 782 | 750 | **OVER** |
| IPhone back in the centre with H after the ERM: total | 699 | 630 | **OVER** |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 346 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 381 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 161 | 150 | **OVER** |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 284 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 187 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 590 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 205 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 615 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 38 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 9 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 72 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 26 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.5 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 69 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 7 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 40 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 43 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 4 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 2.76 | 2 | **OVER** |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 29 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 12 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 37 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 16 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 34 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 35 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 18 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 27 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 82 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.75 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 13 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 12 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 19 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 15 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 9 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 22 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 32 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 15 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 5 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 9 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 10 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 436 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 369 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 194 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 521 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 718 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 533 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 455 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 5.6 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 2 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 52 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 4.9 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 16 | 45 | OK |
| The big map dragged: the longest frame (ms) | 150 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 28.6 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 16 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 5.8 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 1791 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often (substep): KB of bytecode | 47.2 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 3 | 40 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 6.1 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.64 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 1 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 8.8 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 1 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 3.54 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.14 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 1 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.41 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 1 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 5 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 0.02 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.07 | not judged |  |

Against the 2026-12-18 run (efdac45): grew over 10 %: phone total after 2 km through the centre 721 -> 808; phone total at the Raadi stage (?raadi=1) 485 -> 540; lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame 142 -> 161; lap drive round the race track: times the game was busy for over 25 ms 5 -> 7; lap drive: times the game was busy for over 33 ms 1 -> 2; lap drive: longest the game was busy without a break (ms) 36 -> 40; lap drive: game code in a frame, the longest (ms), not judged 32 -> 37; Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 3 -> 5; Pirita lap drive: longest the game was busy without a break (ms) 30 -> 34; Audru circuit drive as a phone: longest the game was busy without a break (ms) 17 -> 20; Audru rallycross drive as a phone: longest the game was busy without a break (ms) 23 -> 32; drag strip drive as a phone: pictures sent to the graphics card (megapixels) 4 -> 5; Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) 8 -> 9; Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) 9 -> 10; Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) 11 -> 15; Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) 3.6 -> 5.6; the big map dragged: frames a second, not judged 14.7 -> 28.6; Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged 1622 -> 1791.

Boards: Tartu 8 worth a look (7 Majoraadi records with no drive stored, as before; toomemagi lfa 2:34.46 URHO part 5 in 15.6 s against 17.5 best of others); Tallinn, Pärnu nothing stands out.

Commits merged in the last 24 h:
- 0c76f93f Phones: shaders of things built behind the bar made there, not up the road; the warmer asks about new ones only once the browser is through them; the
- c04ecbfd Rapla KART: tarmac grip by the racing line (100 % on a 4.5 m strip, 1 % less a metre, 90 % floor) (#2122)
- a4159db4 Rapla KART: the start straight's right line by the pit lane is a track limit too (#2121)
- 35c18a62 Rapla SUPERMOTO bridge: its gravel top is the ground's own gravel (#2120)
- 8532fefb Loading screen lap drawn as finely as the garage card's: 212 pieces within 0.3 m of the line (#2118)
- 749f6e15 Audru's rallycross keeps the Rocket's THRUST and FLIP; Rapla's tracks stay without (#2119)
- 84ffd436 Rapla: no Rocket BOOST or FLIP on a KART or SUPERMOTO lap or on either track (#2117)
- 43006383 Road picture: no gravel under the tarmac, so the edge blend spills no sand mid-road (#2116)
- b779cb15 Link preview picture from the new loading screen: the logo in the Toomemägi lap over the Kose pines (#2115)
- 70c329b1 New loading screen: the Toomemägi lap fills as the game loads, logo in its gap, a Kose pines still behind (#2114)
- e170cf25 Launch the rich look in Tartu and Tallinn: default on, ?rich=0 the plain page (#2113)
- 91134eb7 Tartu and Tallinn: his 18 Dec 15:14 look line as default (#2112)
- 4c79f79b Medium mist rays get their own slider (MIST SUN RAYS); tree beams only where crowns reach their height and stand behind them (#2111)
- af6c9ae1 Tartu and Tallinn: fog darkness 0.5 (his 18 Dec 14:37) (#2110)
- 6efdde42 Audi 200: plate panel behind the rear plate a soft dark grey, not deep black (#2109)
- cd4b7daf Tartu and Tallinn: his 18 Dec 14:06 look line as default (#2108)
- 08803edd Look sliders in groups of what does alike (order only) (#2107)
- 6aded0ef Car sun dapple: a slider of its own for the cars' paint, SUN DAPPLE the ground's (#2105)
- 8e87fba4 Sun rays under the medium mist patches nearest the sun's way (#2106)
- 09d00110 Car's road mirror on the sides and front, stronger trees and sky on top panels (Martin: "lets do it yes ... boot lid and roof and sloping rear window
- 2f436bba Tartu and Tallinn: his 18 Dec 13:42 look line as default (#2103)
- dea9ffed Track edge glow and Toomemägi worn line win over laid paving's polygon offset (Martin: the right edge "half disappears" over Uueturu's tiles) (#2101
- 4a6661f6 Sun rays: crowns at their drawn size, tree beams end where they leave the wood (#2102)
- 75b556ac Car's back mirrors the road: road where it really is, REAR ROAD MIRROR, mirror not veil (Martin: "1 2 4") (#2100)
- fa8d94fd Sun rays: a tree's beam goes past the crowns only through a canopy, never across open air (Martin: a ray "from thin air" on Emajõe tänav, "it appea
- 698e4535 Hitch line names the new shaders a drawing made (Martin: "1 hitch going over the pirita river", 200 ms, 2 new shaders) (#2098)
- dec21d6d Phones: the warmer keeps small steps while somebody drives (Martin: down Baeri to the Orident house "a bit hitchy", 216/208/192 ms "building (warmer)
- 6d075f6c Mist darkness and colour sliders of their own, cloud sun rays apart from the trees' (#2096)
- d6983565 Bridges over water: the footways' tops keep the river banks' silt off too (#2095)
- c7158325 Velodrome: the glow under a hotlapping car's shader made behind the loading bar (Martin: "one noticabel hitch", 184 ms, 1 new shader) (#2094)
- 64d82358 Warmer: a model's buffer already on the card is skipped, not read (null byteLength threw out of the frame) (#2093)
- 39a8cd17 Phones: the mirror fades between rounds as a computer's does (cars, tarmac, glass) (#2092)
- 3f1f984e Sun rays: no beam from a cloud the camera cannot see (Martin: "One ray coming from thin air", Emajõe tänav) (#2091)
- 167a8589 Android: a crash guard mark counts only when written under 90 s before the next start (false 'game closed itself' caps) (#2090)
- c4be1d27 iPhones: no drawing round the car under DRIVE's bar (phone graphics memory at DRIVE 261 -> 195 MB) (#2089)
- 8eb54ab2 Night ideas: phone model pace, car ray test in fast code, sector and bus stop steps split (#2088)
- 02579d03 Hidden weight: every big still piece boxed, a self-check, the checks as tools (#2087)

## 2026-12-20 (main b1e3778, run 01:19 UTC)

305 of 312 inside, 7 OVER, alone (others 0.15 cores). One is the test's own fault: "a car change at the velodrome: page errors 4" (and its 171 late frames, longest 597 ms) came from the tool's `who()` throwing inside three's render when the last hook was the scene's own (no material); PR #2202 fixes the tool (0 errors, 0 late frames, longest 21 ms), not merged. Two are known from last night, from the rich look's launch: the iPhone trip most 751/750 and back in the centre 665/630 (782 and 699 last night, lower after #2199/#2200), and Raadi lowest-level pieces 162/150 (161). Noise on rerun: phone graphics card growth after car changes 31/20 (three probes on main read -6), Tartu lap over 25 ms 10/8 (reruns 6, 3). Pirita lap as a phone over 25 ms 9/8: main 9, 8, 9 against last night's code 4, 4, 7, 5, 10 and #2198's 4, 13, 8, 7, all garbage-collector pauses; borderline, not bisected, not from the two phone-memory commits.

| Phone canvases at DRIVE | 75 | 230 | OK |
| Phone graphics card at DRIVE | 196 | 250 | OK |
| Phone JS heap at DRIVE | 270 | 420 | OK |
| Phone total at DRIVE | 541 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 587 | 740 | OK |
| Phone graphics card peak in a map jump | 249 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 31 | 20 | OVER |
| Phone graphics card peak during the car changes | 237 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 819 | 870 | OK |
| Phone graphics card peak through the centre | 352 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 482 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 197 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 561 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 166 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 479 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 683 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 265 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 349 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 451 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 229 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 519 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 254 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 562 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 623 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 463 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 505 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 765 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 797 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 751 | 750 | OVER |
| IPhone back in the centre with H after the ERM: total | 665 | 630 | OVER |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 350 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 405 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 162 | 150 | OVER |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 281 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 189 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 613 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 194 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 637 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 45 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 1 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 9.4 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 112 | not judged | - |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 34 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 9 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 85 | not judged | - |
| Lap drive round the race track: times the game was busy for over 25 ms | 10 | 8 | OVER |
| Lap drive: times the game was busy for over 33 ms | 4 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 43 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 43 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.51 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 32 | not judged | - |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 12 | not judged | - |
| Lap drive: game code in a frame, the longest (ms), not judged | 43 | not judged | - |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 3 | not judged | - |
| Stage drive: game code in a frame, the longest (ms), not judged | 19 | not judged | - |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 5 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 44 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 36 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 25 | not judged | - |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 31 | not judged | - |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 9 | 8 | OVER |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 89 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 21 | not judged | - |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 19 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 1 | not judged | - |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 17 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged | - |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 3 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 39 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 15 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 11 | not judged | - |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 36 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 8 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged | - |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 5 | not judged | - |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged | - |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 23 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 2 | not judged | - |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 17 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 5 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged | - |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged | - |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 12 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged | - |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 19 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 1 | not judged | - |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged | - |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged | - |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged | - |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | - |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 435 | not judged | - |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged | - |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | - |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | - |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 375 | not judged | - |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged | - |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged | - |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 14 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | - |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 193 | not judged | - |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 521 | not judged | - |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | - |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | - |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 719 | not judged | - |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | - |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | - |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 523 | not judged | - |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged | - |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged | - |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 452 | not judged | - |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.8 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged | - |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 76 | not judged | - |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.5 | not judged | - |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 21.4 | 45 | OK |
| The big map dragged: the longest frame (ms) | 133 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 29.7 | not judged | - |
| The big map dragged: a tile painted (ms), not judged | 25.4 | not judged | - |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 5.4 | not judged | - |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 887 | not judged | - |
| A lap of Rapla's kart track, the page's biggest function that runs often (substep): KB of bytecode | 47.2 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 3 | 40 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 7.5 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.75 | not judged | - |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged | - |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 2 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 5.5 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged | - |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.05 | not judged | - |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 1 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.41 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 1 | not judged | - |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 5 | not judged | - |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 1 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.07 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 171 | not judged | - |
| A car change at the velodrome: page errors | 4 | 0 | OVER |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.15 | not judged | - |

Against the 2026-12-19 run: phone total at DRIVE 574 -> 541, through the centre 808 -> 819, at the Raadi stage 540 -> 482. Grew by over 10 %:

- phone graphics card peak in a map jump 222 -> 249
- desktop drive: longest the game was busy without a break (ms) 38 -> 45
- desktop drive: longest gap between frames (ms), not judged 72 -> 112
- phone drive: longest the game was busy without a break (ms) 26 -> 34
- phone drive: game code per frame, 95th percentile (ms) 7.5 -> 9
- phone drive: longest gap between frames (ms), not judged 69 -> 85
- lap drive round the race track: times the game was busy for over 25 ms 7 -> 10
- lap drive: times the game was busy for over 33 ms 2 -> 4
- lap drive: times the game was busy for over 16 ms, not judged 29 -> 32
- lap drive: game code in a frame, the longest (ms), not judged 37 -> 43
- stage drive: longest the game was busy without a break (ms) 14 -> 25
- stage drive: game code in a frame, the longest (ms), not judged 16 -> 19
- Pirita lap drive: times the game was busy for over 33 ms 1 -> 2
- Pirita lap drive: longest the game was busy without a break (ms) 34 -> 44
- Pirita lap drive: frames that sent over 1.1 megapixels of pictures 1 -> 2
- Pirita lap drive: times the game was busy for over 16 ms, not judged 18 -> 25
- Pirita lap drive: game code in a frame, the longest (ms), not judged 27 -> 31
- Pirita lap drive as a phone: times the game was busy for over 25 ms 4 -> 9
- Pirita lap drive as a phone: times the game was busy for over 33 ms 1 -> 3
- Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 13 -> 21
- velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) 12 -> 19
- velodrome drive as a phone: longest the game was busy without a break (ms) 11 -> 17
- Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) 19 -> 39
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged 3 -> 11
- Audru circuit drive as a phone: longest the game was busy without a break (ms) 20 -> 36
- Audru rallycross drive, a lap: longest the game was busy without a break (ms) 22 -> 29
- Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged 3 -> 5
- drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) 15 -> 23
- drag strip drive as a phone: longest the game was busy without a break (ms) 14 -> 17
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) 10 -> 19
- Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap 12 -> 14
- Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 2 -> 3
- Tallinn map spots: the longest frame under GETTING READY (ms), not judged 52 -> 76
- the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 16 -> 21.4
- the big map dragged: a tile painted (ms), not judged 16 -> 25.4
- 60 players online: the online code's most in one stretch (ms) 6.1 -> 7.5
- a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 1 -> 2
- a car change at the velodrome: megapixels of pictures sent inside drawings from the change on 0.02 -> 1.07
- a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 1 -> 171
Boards (tools/board-audit.mjs):

```
BOARDS (Tartu): 34 records (27 drives judged against their car), 12643 laps' split times compared. 8 worth a look:
  raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
  raadi bz4x 1:48.02 063CCC: on the board with no drive stored
  raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
  raadi enyaq 1:46.90 063CCC: on the board with no drive stored
  raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
  raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
  raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
  toomemagi lfa 2:34.46 URHO (lap 27976, 2026-12-18): part 5 of 5 in 15.6 s, the best of 23 laps by others in that car 17.5 s
  refused by the server in the last 24 h (of its last 50): drag 2, jump 5, speed 1
  lap clock: 452 laps, the server's clock against the lap time from -0.55 to +205.47 s (98 in 100 within -0.00 to +2.12); leeway -1.50 to +3.50 s, 2 outside
  race finishes: 97, the racer's own time -0.12 to +0.17 s before the server saw the car over the line, at most +0.17 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 4 of 5; car check at most 2.1 s over, of 3
  record drives sent: 142, at most 3.8 s over a limit, of 3
  record drives against where the car was seen: 141, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Tallinn): 34 records (34 drives judged against their car), 6525 laps' split times compared. Terrace board: 20 names, best 0:05.55 SynthLagoon (rocket). 1 worth a look:
  the lap clock's leeway is nearly used by ordinary laps (98 in 100 within +0.01 to +3.58 s of -1.50 to +3.50)
  refused by the server in the last 24 h (of its last 50): speed 1
  lap clock: 1143 laps, the server's clock against the lap time from -1.52 to +7.14 s (98 in 100 within +0.01 to +3.58); leeway -1.50 to +3.50 s, 13 outside
  race finishes: 5, the racer's own time +0.07 to +0.16 s before the server saw the car over the line, at most +0.16 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 2 of 5; car check at most 0.1 s over, of 3
  record drives sent: 252, at most 0.6 s over a limit, of 3
  record drives against where the car was seen: 252, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Pärnu): 34 records (34 drives judged against their car), 3205 laps' split times compared. Nothing stands out.
  refused by the server in the last 24 h (of its last 50): none
  lap clock: 824 laps, the server's clock against the lap time from -1.83 to +2.08 s (98 in 100 within +0.00 to +1.86); leeway -1.50 to +3.50 s, 1 outside
  race finishes: 3, the racer's own time +0.04 to +0.10 s before the server saw the car over the line, at most +0.10 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0 s over, of 3
  record drives sent: 251, at most 0 s over a limit, of 3
  record drives against where the car was seen: 251, at most 0 in 100 of the places off the drive (leeway 15), 0 beyond it
BOARDS (Rapla): 26 records (26 drives judged against their car), 541 laps' split times compared. 1 worth a look:
  rx focus 0:22.50 RBellen (lap 473, 2026-12-19): part 3 of 3 in 9.7 s, the best of 21 laps by others in that car 10.4 s
  refused by the server in the last 24 h (of its last 50): speed 15, clock 5, race finish 3
  lap clock: 634 laps, the server's clock against the lap time from -0.97 to +10.99 s (98 in 100 within -0.01 to +2.04); leeway -1.50 to +3.50 s, 4 outside
  race finishes: 114, the racer's own time +0.05 to +0.25 s before the server saw the car over the line, at most +0.25 (leeway +1.50 s, 0 beyond it and counted from the server's sighting); gaps in positions at most 1 of 5; car check at most 0 s over, of 3
  record drives sent: 347, at most 0.6 s over a limit, of 3
  record drives against where the car was seen: 441, at most 5 in 100 of the places off the drive (leeway 15), 0 beyond it
```

Commits merged in the last 24 h (77):

- b1e37789 Phones let go of the hand-built kit's and the town hall square's merged pieces once on the card (#2200)
- 438da4db Phones let go of the props' normals and colours and the trees' pictures once on the card (#2199)
- 6197bf2b Tall grass follows the graphics level; the gravel picture read only on gravel (#2198)
- 0e61314e Per-frame HUD figures write the text node only when changed; track limits and inOpen without garbage (#2197)
- f9607d59 Ground program a tenth lighter for the card (tarmac's and the setts' work only where they are); a driven lap test (#2196)
- 0091ae68 Replays on a phone: a record's car is built even when the phone's kinds of car are all taken (#2195)
- b7c74306 Rapla drift board: each row's tyres (the kind on for 60 % of the lap, else both) (#2194)
- d241a470 Races and the online list ride out a blip of a player's connection (#2193)
- 8673be9e Races: a finish said again no longer floods the server (results flickering OUT, players online/offline) (#2192)
- 2e28a30b AUTO frame rate steadies when the graphics card misses refreshes; Rapla crowd in crowd-hitch (#2190)
- f71876f2 FRAME RATE: 50 added; 50 and 40 a cap by the clock where the screen cannot give them evenly (#2191)
- 1008a0bf Lai 30: open the passage into its yard and on to the car parks (Tartu) (#2189)
- 1e54e258 Rapla SUPERMOTO bridge railing costs more to ride (#2188)
- 06eb632c Rapla race grid: three abreast, rows close behind each other (#2187)
- 4b4aa9ed Rapla races: track limits seconds on the finish, grid in the start straight's boxes (#2186)
- dd2827e1 Lock against a slide: Rapla 60 (RWD 70), other cities 50 for all (#2185)
- 4ea65fd6 Rear-drive cars: 60 degrees of lock against a slide (50 the rest) (#2184)
- 64a73c70 Rapla drift board: a driver's best in each car (#2183)
- a6e9c767 Rapla drift: reach past the white line 2 m (DRIFT_V 9) (#2182)
- df20d805 Rapla drift: spin line 110 degrees, held 0.5 s (DRIFT_V 8) (#2181)
- 3520c7fd Rapla drift: a slide that ends in a spin throws away its points (DRIFT_V 7) (#2180)
- 9ecadede Rapla drift: on the blue lines' wider ground a slide counts only within 12 m of the white line (DRIFT_V 6) (#2179)
- c5863299 AUTO goes down only for real problems: four triggers recalibrated (#2178)
- cada96e9 Rapla's KART drift record goes out with its room's records: the record pill in other cities shows it (#2177)
- 7445274d Rapla drift: a drift replay counts its score up beside the replay's lap clock (#2176)
- 3d276cba AUTO picked after a hand-picked level that ran well starts on it, leaves it only for real problems (#2175)
- 1619c61f Rapla: remove Okta Centrum's star from the big map (#2174)
- 385c08bf Rapla: the KART button goes to the one spot before the last corner too, for a flying lap (#2173)
- f5ff6bc7 Launch Rapla for everyone: wipe its records, /stats, SEO, tests (#2168)
- 7aa0c65e Track pills out of the lens blur: they write the car's distance where they cover (#2172)
- f711eb66 Rapla drift: a phone's lap-end pill on one line, gone at the usual time (#2171)
- 09b936b4 Rapla SUPERMOTO: ski pyramids half a metre further from the gravel, the tyre wall white and red (#2170)
- e461f90c Rapla SUPERMOTO halos follow softened borders, no wobble (#2169)
- 201859b2 Rapla: every way in starts before KART's last corner, with KART and SUPERMOTO pills (#2164)
- 55cb5f3b Rapla SUPERMOTO: more ski pyramids and a black and white tyre wall (#2167)
- 446e287c Rapla drift: lap end in two rows clear of the toasts, DRIFT on the garage card, a DRIFT tab on LAP TIMES (#2166)
- 15bda50b /stats: the page's script runs again (an unescaped quote in the deaths card's note, #2142, stopped it) (#2165)
- d3348907 Rapla SUPERMOTO: the ground's gravel under the bridge's low ends as wide as the deck, ending in a tongue (#2163)
- 925e86e9 Rapla SUPERMOTO bridge: the deck's gravel comes in out of the ground's at both ends (#2162)
- 78d01a8d Rapla lap box: drift record and your best drift under the times; the lap's drift summary stays 10 s (#2161)
- 7fd077f5 Rapla SUPERMOTO halos follow the ground, narrower (#2160)
- 8cf225eb Sun rays: the no-ray zone narrowed to the garden's corner trees at Kroonuaia (#2159)
- 03ba61d7 Android on a fast screen keeps its graphics level for a steady 40 a second (#2158)
- 260a5556 Rapla SUPERMOTO: the baked line and tyre marks on the gravel and the bridge a bit lighter (soil tint 0.5/0.45/0.37 -> 0.7/0.66/0.58) (#2157)
- aa759ece Sun rays: no rays from the botanical garden's trees on Emajõe tänav (Tartu) (#2155)
- bc900505 Rapla drift: the slide counter shows from 200 points of a slide, with a quick fade in (#2156)
- 56f0fe4a Rapla SUPERMOTO: worn racing line and tyre marks, over the bridge's deck too (#2154)
- 2c4f3c24 Android AUTO graphics climb faster: held frames judged at their own rate, a rung per 12 s, card-hitch drops given back when they buy nothing (#2153)
- 0d4bf191 Rapla SUPERMOTO bridge: the railing scrubs speed, its glass cracks where hit (#2152)
- a7843857 Rapla drift results in the pill's colours (lap-end split, lap toast, drift board) instead of yellow (#2151)
- 5f43774d Tartu and Tallinn on phones: Martin's line of 19 Dec 16:11 too, the car's mirror values kept as they were (cdapple 1, rroad 1.8, topsky 1.8) (#2150)
- fb4c142f Tartu and Tallinn on computers: Martin's line of 19 Dec 16:11 (lens blur dof 0.25, btone 0.5, dahead 0.6, dside 0.5) (#2149)
- d9384c62 Rapla drift: show a live, scored slide (counter, breathing pill, draining combo, angle arc, neon pool, soft sounds) (#2148)
- 7f12123f Rapla drift: edited headings refused (live heading checked at the seen place, zigzag samples score nothing), combo grace 1.5 s; DRIFT_V 5 (#2147)
- 1147889d Rapla: LINNARING sign glowing on the SUPERMOTO gantry, the same gantry at KART's start line in place of the posts of light (#2146)
- 5546b989 Rapla SUPERMOTO halos as lines on the gravel (#2145)
- 83e0aa6b Rapla: the wet spray hangs low and tracks the car's rear and sides instead of rising (#2144)
- 4bce9bb6 Rapla: Martin's new look defaults of 19 Dec (option 2 line, exactly) (#2143)
- 916b1c08 iPhones told apart by screen size: newer ones (14 Pro and later) keep the worn line's gloss; a phone death on iOS logs its screen and browser (#2142)
- a057f1ed iPhones: the rich look a little lighter (no worn-line gloss picture, no fern and bilberry pictures where none grow, the wood floor's picture halved on phones) (#2141)
- 860c1a83 Rapla SUPERMOTO: bend 2's outside rounded, halos along the gravel, cuts closed (#2140)
- 50b4fc59 Lens blur shaped round the car: less in an arch ahead, more to the sides and behind (#2138)
- d95ffba2 Speed blur: stronger streaks on near things at the screen's left and right at speed (#2139)
- 42adc42e Rapla SUPERMOTO bridge: the concrete a touch see-through (#2137)
- 6e52e63c Rapla: the car mirror values of Tartu and Tallinn (a computer's and a phone's), the rest of Rapla's look as it was (#2136)
- 28d788a9 Rapla KART: a hidden gate every 10 m, reaching 3 m past the limit on a bend's inside, so no corner can be cut (#2135)
- 93847d03 Rapla SUPERMOTO bridge: the white parts as cast concrete (#2134)
- 698385f6 Rapla SUPERMOTO bridge: no posts between the glass (#2133)
- 7c9944f8 Older computers keep the plain look in Tartu and Tallinn; a card lost on screen puts the look aside (an older laptop could no longer start) (#2132)
- 66832742 Rapla SUPERMOTO: left edge straight on from the bridge's foot (no jog) (#2130)
- 983f3aff Rapla drift pill narrower: two rows, width grows with the score's digits (#2131)
- 58646611 Rapla SUPERMOTO: gravel edges moved to Martin's green lines (five stretches) (#2129)
- d57511a1 Rapla: the infield's two-deep tyre row gives a little when hit (#2128)
- 1c9515e3 Rapla KART: track limits relaxed out to Martin's blue lines (#2126)
- c13869cc Rapla drift pill: Martin's draft D in its own pill on the right (record banner letters, cyan DRIFT and combo, combo line to x5, angle and this slide's points) (#2127)
- 29956293 Big map opens centred on the car (#2125)
- b74c2935 Tartu and Tallinn: Martin's mirror tweaks on computers only, phones keep their line (car dapple 0.85, rear road and top sky 1.5, road film 0.75) (#2124)


## 2026-12-21 (main af70c728, run 03:19 UTC)

267 of 271 inside, 4 OVER, alone (others 0.06 cores); 118 min, run detached (nohup) so the 2 h background cap could not cut it. One is REAL and new: Rapla drawn lap linked 2 shader programs inside a drawing (budget 0), the own M3 body and plate materials marked userData.carAO by #2210 after the body was in the scene; PR #2251 makes the marked programs ahead on stand-ins (drawn lap 0 after), not merged. Known, not new: Raadi lowest-level pieces 159/150 (rich look, 162 last night), lap drive most MP in one frame 2.93/2 (2.76 on 18-19 Dec), Pirita lap over 25 ms 10/8 (borderline GC noise, 5 last night). Last night iPhone trip overs now inside (703/750, 620/630) after #2232. iPhone on Audru lap most 505 -> 605 of 650 (Pärnu rich launch #2217), close to its budget.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 66 | 230 | OK |
| Phone graphics card at DRIVE | 192 | 250 | OK |
| Phone JS heap at DRIVE | 252 | 420 | OK |
| Phone total at DRIVE | 510 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 540 | 740 | OK |
| Phone graphics card peak in a map jump | 211 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -6 | 20 | OK |
| Phone graphics card peak during the car changes | 204 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 707 | 870 | OK |
| Phone graphics card peak through the centre | 292 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 464 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 192 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 528 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 162 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 412 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 597 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 250 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 377 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 460 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 234 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 545 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 263 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 522 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 554 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 477 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 605 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 727 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 753 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 703 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 620 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 348 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 396 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 159 | 150 | OVER |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 281 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 270 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 871 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 204 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 721 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 50 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.9 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 77 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 50 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0.05 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.7 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 58 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 8 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 44 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 43 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 5 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 2.93 | 2 | OVER |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 36 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 17 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 32 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 1 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 38 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 18 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 10 | 8 | OVER |
| Pirita lap drive: times the game was busy for over 33 ms | 3 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 39 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 36 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 2 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 22 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 26 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 33 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 14 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 17 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 8 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 2 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 35 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 15 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 9 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 46 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 9 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 17 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 20 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 5 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 12 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 12 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 13 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 25 ms | 1 | 8 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): longest the game was busy without a break (ms) | 26 | 100 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): pictures sent to the graphics card (megapixels) | 7 | 12 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): page errors | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Ahvenisto circuit drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive as a phone: longest the game was busy without a break (ms) | 26 | 100 | OK |
| Ahvenisto circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive as a phone: pictures sent to the graphics card (megapixels) | 0 | 18 | OK |
| Ahvenisto circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive as a phone: most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Ahvenisto circuit drive as a phone: page errors | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 48 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 429 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 375 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 12.49 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 193 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 462 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 2 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 753 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 567 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 466 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 3.8 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 2 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 73 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 13.1 | 45 | OK |
| The big map dragged: the longest frame (ms) | 117 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 33.9 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 15 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 2 | 0 | OVER |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 5.2 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 887 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often (substep): KB of bytecode | 47.4 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 3 | 40 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 3 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 6.8 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.65 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 6.6 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.2 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 1 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 1 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.41 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 1 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 6 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.07 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.06 | not judged |  |

Against the 2026-12-20 run: phone total at DRIVE 541 -> 510, through the centre 819 -> 707, at the Raadi stage 482 -> 464. Grew by over 10 %:
- iPhone on a timed lap of Audru: the most on the way, garbage included 505 -> 605
- top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame 189 -> 270
- top graphics level along the Raadi stage: triangles in a frame (thousands) 613 -> 871
- top graphics level in the Pirita lap's woods: triangles in a frame (thousands) 637 -> 721
- desktop drive: longest the game was busy without a break (ms) 45 -> 50
- phone drive: longest the game was busy without a break (ms) 34 -> 50
- lap drive: frames that sent over 1.1 megapixels of pictures 1 -> 5
- lap drive: most megapixels of pictures sent in one frame 1.51 -> 2.93
- lap drive: times the game was busy for over 16 ms, not judged 32 -> 36
- lap drive: frames whose game code took over 16.7 ms, not judged 12 -> 17
- stage drive: longest the game was busy without a break (ms) 25 -> 38
- stage drive: times the game was busy for over 16 ms, not judged 3 -> 4
- Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 5 -> 10
- Pirita lap drive: times the game was busy for over 33 ms 2 -> 3
- Audru circuit drive as a phone: longest the game was busy without a break (ms) 36 -> 46
- Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) 8 -> 9
- Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged 2 -> 3
- drag strip drive as a phone: longest the game was busy without a break (ms) 17 -> 20
- drag strip drive as a phone: times the game was busy for over 16 ms, not judged 1 -> 4
- Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) 8 -> 12
- the big map dragged: frames a second, not judged 29.7 -> 33.9
- 60 players online: times the online code kept the page busy for over 5 ms in 40 s 2 -> 3
- a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 2 -> 3
- a race of 30: the online code's most in one stretch (ms) 5.5 -> 6.6
- a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 5 -> 6

Boards:
- BOARDS (Tartu): 36 records (29 drives judged against their car), 12740 laps' split times compared. 7 worth a look:
- BOARDS (Tallinn): 36 records (36 drives judged against their car), 6616 laps' split times compared. Terrace board: 20 names, best 0:05.55 SynthLagoon (rocket). Nothing stands out.
- BOARDS (Pärnu): 36 records (36 drives judged against their car), 3386 laps' split times compared. Nothing stands out.
- BOARDS (Rapla): 36 records (36 drives judged against their car), 1328 laps' split times compared. Nothing stands out.

Commits merged in the 24 h before the run:
- af70c728 Hämeenlinna (?fin=1): the town centre, plain (#2250)
- fc281a91 Hämeenlinna (?fin=1): city buttons by country while driving, its board's line and race grid (#2249)
- 71804126 Ahvenisto: the access road's tunnel under the first hairpin (#2248)
- 107fb5f8 Hämeenlinna: the ground round the circuit, 1.92 km a side (#2247)
- d945b382 Ahvenisto: the stadium's buildings and stands by hand (#2246)
- 5f6576ad Ahvenisto: kerbs, rails, walls and pit wall placed and drawn from the photos (#2245)
- f99111f9 Ahvenisto: both edges from Martin's yellow lines, the lap straight through the apron (#2244)
- 9d4da46a Ahvenisto: both edges read again from six years of air photos, one smooth line a side (#2243)
- 52351ad1 Garage revamp (?fin=1): Ahvenisto's height profile, long city names in WHERE TO? (#2242)
- 245e112f Garage revamp behind ?fin=1: top line, WHERE TO? map, TOP 5 card (#2241)
- 809eaa5c Ahvenisto: the edges evened along the lap, the cutting's banks toned, no parked cars (#2240)
- 31ea305c Ahvenisto: the bridge's wing walls hold the bank, Tartu's look line for Hämeenlinna (#2239)
- 5ff4d79c Hämeenlinna: the Ahvenisto circuit as a hidden fifth city behind ?fin=1 (#2238)
- 10d1fb17 Fog shadows 0 in every city's look, fog darkness 0.1 up; the hold goes past steps whose effect is off (#2237)
- 4b09a89e Tartu and Tallinn: fog darkness back to 0.5 (#2236)
- 9769b53f Rapla and Pärnu: glow and glow width to 0 (lens streak already 0) (#2235)
- 4a357d1f Tartu and Tallinn: Martin's new default look (glow, spread, mist, fog darkness, low mist to 0) (#2234)
- 537162e5 Lens streak 0 in every city's default look (#2233)
- 747a63af Older iPhones keep half the haze's reach (HAZE TO, FAR TREES KEPT TO) (#2232)
- 9d6ec82c ERM jump: a Rocket may fly 1000 m up, 6000 m far and 60 s in the air (was 450, 2500, 30) (#2231)
- 84e8583a ERM jump: a Rocket thrown up by the bank may rise 450 m, not 300; the two refused today go on the board (#2230)
- 3228f2c0 Hold: fog shadows and mist cheaper before the sharpness (#2229)
- f50889ba The glow's passes left out while nothing reads them (glow, shafts, lens streak, fog glow all 0) (#2228)
- b19c59c3 Light pass: the sun's shafts, the lens streak and the fog's sun glow worked out at a quarter size (#2227)
- a29a221d Effect weigh: each effect off and on four times in short alternating windows, cost with its ± (#2226)
- ba36f253 Rapla bridge: the glass holds a car only below its 1.05 m top (#2225)
- b0f82534 Quiet effect weigh on players' computers to /stats; one heavy card job a frame (#2224)
- 10980ca3 Rapla bridge: the pylons and the glass stop a car where they are drawn (#2223)
- fde2f716 Rapla: 85 degrees of opposite lock for powerful rear-drive cars (#2222)
- c68d256f Effect weigh: ?weigh=1 weighs each effect's card time on the card it runs on (#2221)
- f7a8a751 AUTO frame rate and sharpness read each frame's own card time; 50 FPS on 59.94/60 Hz is a cap; phone uploads counted (#2220)
- 5a04a80d Android: no graphics cap "after the game closed itself" unless the tab's page really died (#2219)
- 65292ba0 Rapla drift: a slide lost to a spin falls off to the side, tumbling, instead of flying up into the score (#2218)
- 6471a0f9 Pärnu: the rich look for every page (?rich=0 without, weak computers plain) (#2217)
- 01745c9d Launch the 911 GT3 RS for everyone (#2216)
- 0ab08036 Car shading: LOW PARTS 2 by default, the Focus 0.3 of it (#2215)
- 56e5595e Car shading: brake calipers take none (#2214)
- 611af845 Car shading: his defaults (0.7 / 0.35), own car only, CAR SHADING LOW PARTS slider (#2213)
- 6bff748a Audru tall grass blends in and costs less: ground's tone, softer tips, 0.6 of the triangles (#2212)
- f0b02f6f Thin lines on the ground fade out with distance, every city (Martin: lines blinking on a phone) (#2211)
- fd77a77a Cars: baked contact shading and shade dimming on the paint, each on a slider (#2210)
- bb93b99c Rapla drift score: a change of side keeps the combo for 2 s, not 1.5 (DRIFT_V 10) (#2209)
- 6c6c8d21 Audru rallycross: no field or wood litter on the link road from the gravel back to the circuit (#2208)
- 071a0135 Audru: the car stays dry on the circuit's tarmac, less rallycross dust (#2207)
- ad5db4ce Pärnu's look: Martin's new defaults line (20 Dec) (#2206)
- 39fd327a Replays opened from LAP TIMES: BACK TO LAP TIMES beside BACK TO MY CAR, and Esc (#2205)
- d5aa4002 Rapla drift replays: the score shows at all (it threw every frame), and the slide's points build up beside it (#2204)
- 31012cd9 Rapla wrapped tyre bundles and wrapped wall keep to the ground (#2203)
- 44cdedc3 velo-car-change: who() no longer throws when the last hook was the scene's own (no material) (#2202)
- 817df1e4 Tallinn pages hold 46 MB less: the Pirita lap's road grid only near the lap; wall checks without garbage (#2201)

## 2026-12-22 (main 04f80335, not measured)

NO RESULT. The check was started three times on main 04f80335 (01:22, 02:32 and 03:00 UTC) and each time the session's cloud machine restarted under it (after about 70, 27 and 40 minutes), ending the run before it wrote any figures. Memory stayed at 2 to 3 GB of 16 and load under 2.1 up to the last restart, so the check itself did not exhaust the machine. light-lint passed (nothing heavier than the baseline). `last-run.json` was not stamped. Most of the night's commits are hidden Hämeenlinna/Ahvenisto (?fin=1), but some touch shared files (src/world/data.js map square order, terrain.js, props.js, fuel.js, signs.js, raplalimits.js), so the next run should be a full one.

Commits merged in the last 24 h:

- 04f80335 Hämeenlinna: shop signs read off the street photos, Finnish brand boards and logos, Teboil and ABC fuel kits (#2279)
- 35d70254 Ahvenisto realism run + film look: green verges, fainter patches, rail foot shade, film grain and lens fringe (Finland only) (#2278)
- 480c1532 Ahvenisto: track limits, hidden gates every 10 m, lap logging, audit lines (#2277)
- bb40a4f3 Ahvenisto/Hämeenlinna dry plan part 2: gutters and granite kerbs, honest Low, daylight structure baked (#2276)
- dac2a77d Hämeenlinna dry plan, part 1 (ChatGPT #2274): dry car, capped dry road sheen with a DRY ROAD CAP slider, map squares ordered by where the car is going, worn margins past the lap's edges, grade options 3 and 4; driven-lap from= and twice (cold/warm passes), phone memory tool for Hämeenlinna (hidden, ?fin=1) (#2275)
- 729c7022 mailbox: Finland dry realism and smooth driving (#2274)
- 87e4c5fe Hämeenlinna bake: stop on a missing elevation model sheet (the biggest empty stretch inside the outline, off the pack), FIN_DROP_DEM to test it (hidden, ?fin=1) (#2273)
- 685c4c1c mailbox: Finland terrain coverage and phone baseline (#2271)
- 4e2fdb38 Hämeenlinna: pavements, yards and car parks off the photo as smooth tarmac, the circuit's aprons without the grid's steps, field litter over the whole map's grass (hidden, ?fin=1) (#2272)
- 32c62191 Hämeenlinna: Digiroad signs and signals, missing crossings, Ahvenisto's pond and tarmac wear, Skogster's tower, timber fronts (hidden, ?fin=1) (#2270)
- a614a8f9 Hämeenlinna: right ground in the east half, bridges graded into their roads, roads under bridges cut through, white lines (hidden, ?fin=1) (#2269)
- 8fcdf906 Loading screen: a start error names its file and line (#2268)
- 9af032e7 mailbox: Finland realism review and source files (#2267)
- 545d7c06 Ahvenisto: race grid boxes, marshal posts and two boards (hidden, ?fin=1) (#2266)
- f339d48a Loading screen: only the game's own errors stop the start (an add-on's 'reading at' error on a slow Windows start) (#2265)
- 114ca6f5 Ahvenisto: tyre wall at the first hairpin, rail check near the bridge only, grass built last (hidden, ?fin=1) (#2264)
- 535191fc mailbox: ahvenisto places (#2263)
- b8c41629 mailbox: ask ChatGPT where Ahvenisto's tyre walls, boards, tall grass, grid paint and marshal posts are (#2262)
- 77c9758d Ahvenisto realism run: steel rails in the woods, fence mesh, pit straight lamps, forest floor (hidden, ?fin=1) (#2261)
- 8a2aad57 Ahvenisto: lit tall grass along the lap in the ground photo's colours (hidden, ?fin=1) (#2260)
- 019b142c Hämeenlinna: road widths, Finnish lines, zebras and stone streets (hidden, ?fin=1) (#2259)
- b72e2c20 Hämeenlinna: the map grows to Martin's city outline (134 squares, ~38 km²) (#2258)
- 3aaf4b1e Hämeenlinna (?fin=1): a stutter route and a phone's memory through the centre (#2257)
- 4f4fac3d Hämeenlinna (?fin=1): 27 fronts along the streets off the market square (#2256)
- 91450fcf Hämeenlinna (?fin=1): fronts round the market square, the town hall's two storeys and dark roof (#2255)
- 9632b592 agents/: a mailbox for Claude and ChatGPT (#2254)
- 1b23b238 Hämeenlinna (?fin=1): the station's whole front painted (no diagonal) (#2253)
- 18f4ce42 Hämeenlinna (?fin=1): house materials from the building register, the town hall and station fronts (#2252)
- d85a2ec9 Own car's shading: the scanned body's marked programs made ahead, none inside a drawing (#2251)

## 2026-12-23 (main 0fba5aed, run 01:21 UTC)

1 OVER: 271 of 272 judged figures within budget.

The one over, the phone's graphics card growth after three car changes (49 of 20 MB), comes from f028276c (#2330): a scanned car's packed body picture now stays on the card after a car change, and the page drops its own copy of it. The check counts every picture at 4 bytes a pixel, so each such 2048 px picture adds 22 MB to this figure; its true size on the card in this check is 5.6 MB. The same part of the check run alone, one commit after another, with packed pictures also counted at their true size:

| Commit | Growth as the check counts | Growth at true size |
|---|---|---|
| af70c728 (21 Dec) | 27 | 11 |
| 04f80335 (22 Dec) | 27 | 11 |
| dc6a2a16 (before #2330) | 27 | 11 |
| f028276c (#2330) | 49 | 15 |
| 0fba5aed (main) | 39 | 5 |

The figure also swings from run to run (af70c728 read -6 in its own nightly run and 27 here). No fix in the game and no PR: the check measures this one wrongly, and how it counts is Martin's to decide.

How it was run: the cloud machine restarted at 01:54 UTC, 33 minutes in. The phone memory figures up to then had been saved, and a scratch copy of the check went on from there, saving each part as it finished. The timed parts ran alone, as always; Rapla's drawn lap (its clock is faked) and the hotlap audits (they count jobs and pieces) ran side by side. The machine's figure covers the time after the restart. The previous full run is that of 21 Dec, so the comparison spans the commits of two days.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 76 | 230 | OK |
| Phone graphics card at DRIVE | 187 | 250 | OK |
| Phone JS heap at DRIVE | 186 | 420 | OK |
| Phone total at DRIVE | 449 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 468 | 740 | OK |
| Phone graphics card peak in a map jump | 268 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 49 | 20 | OVER |
| Phone graphics card peak during the car changes | 250 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 630 | 870 | OK |
| Phone graphics card peak through the centre | 338 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 385 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 187 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 432 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 166 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 347 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 495 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 240 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 304 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 401 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 235 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 469 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 261 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 454 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 547 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 417 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 482 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 591 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 657 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 650 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 509 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 341 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 384 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 146 | 150 | OK |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 240 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 201 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 434 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 176 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 516 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 37 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 1 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 9.8 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 100 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 39 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 8.5 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 79 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 20 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.25 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 23 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 7 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 24 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 1 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 27 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 14 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 7 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 4 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 46 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 35 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 23 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 36 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 4 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 64 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 11 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 9 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 29 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 17 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.39 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 12 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 27 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 8 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 5 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 23 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 23 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 8 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 21 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 5 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 13 | 100 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): longest the game was busy without a break (ms) | 10 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla, ?rapla=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 12 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): page errors | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Ahvenisto circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive as a phone: longest the game was busy without a break (ms) | 25 | 100 | OK |
| Ahvenisto circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive as a phone: pictures sent to the graphics card (megapixels) | 0 | 18 | OK |
| Ahvenisto circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive as a phone: most megapixels of pictures sent in one frame | 0.22 | 2 | OK |
| Ahvenisto circuit drive as a phone: page errors | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 434 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 536 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 373 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 193 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 364 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 2 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 751 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 1 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 558 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 465 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 2.8 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 5 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 65 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 5.9 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 16.5 | 45 | OK |
| The big map dragged: the longest frame (ms) | 150 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 29.8 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 18.1 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 1.5 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 887 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often ((no name)): KB of bytecode | 52.1 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 5 | 40 | OK |
| Every car arriving as another player's (Hämeenlinna as a phone and a computer, Tallinn as a phone): shader programs made after the start | 0 | 0 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 0 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 3.3 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.76 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 1 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 7 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 5.9 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.05 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 1 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 8 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.07 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 0 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.15 | not judged |  |

Against the 2026-12-21 run: phone total at DRIVE 510 -> 449, through the centre 707 -> 630, at the Raadi stage 464 -> 385. Grew by over 10 %:
- phone canvases at DRIVE 66 -> 76
- phone graphics card peak in a map jump 211 -> 268
- phone graphics card growth after 3 car changes and back to the first car -6 -> 49
- phone graphics card peak during the car changes 204 -> 250
- phone graphics card peak through the centre 292 -> 338
- desktop drive: gaps between frames over 0.1 s 0 -> 1
- desktop drive: longest gap between frames (ms), not judged 77 -> 100
- phone drive: longest gap between frames (ms), not judged 58 -> 79
- Pirita lap drive: times the game was busy for over 33 ms 3 -> 4
- Pirita lap drive: longest the game was busy without a break (ms) 39 -> 46
- Pirita lap drive: frames whose game code took over 33 ms 0 -> 1
- Pirita lap drive: game code in a frame, the longest (ms), not judged 26 -> 36
- Pirita lap drive as a phone: times the game was busy for over 33 ms 0 -> 1
- Pirita lap drive as a phone: longest the game was busy without a break (ms) 33 -> 64
- velodrome drive as a phone: longest the game was busy without a break (ms) 8 -> 9
- Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) 15 -> 17
- Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged 9 -> 12
- Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged 3 -> 7
- Audru rallycross drive as a phone: longest the game was busy without a break (ms) 11 -> 23
- Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged 0 -> 3
- drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) 17 -> 23
- drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged 1 -> 8
- Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) 10 -> 12
- Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap 0 -> 1
- Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 2 -> 5
- the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 13.1 -> 16.5
- the big map dragged: the longest frame (ms) 117 -> 150
- the big map dragged: a tile painted (ms), not judged 15 -> 18.1
- a lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) 3 -> 5
- 60 players online: times the game was busy for over 25 ms, not judged 0 -> 1
- a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 3 -> 7
- phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE 1 -> 3
- phone, shaders built the iPhone way: most such programs in one frame 1 -> 2
- a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 6 -> 8

New figures since then:
- a lap of Rapla's kart track, the page's biggest function that runs often ((no name)): KB of bytecode: 52.1 (budget 58)
- every car arriving as another player's (Hämeenlinna as a phone and a computer, Tallinn as a phone): shader programs made after the start: 0 (budget 0)

Boards:
- BOARDS (Tartu): 36 records (29 drives judged against their car), 12934 laps' split times compared. 7 worth a look:
- raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
- raadi bz4x 1:48.02 063CCC: on the board with no drive stored
- raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
- raadi enyaq 1:46.90 063CCC: on the board with no drive stored
- raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
- raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
- raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
- BOARDS (Tallinn): 36 records (36 drives judged against their car), 6794 laps' split times compared. Terrace board: 20 names, best 0:05.55 SynthLagoon (rocket). Nothing stands out.
- BOARDS (Pärnu): 36 records (36 drives judged against their car), 3593 laps' split times compared. Nothing stands out.
- BOARDS (Rapla): 36 records (36 drives judged against their car), 2362 laps' split times compared. 2 worth a look:
- rx w201 0:25.38 AnalogHeron (lap 1649, 2026-12-21): part 1 of 3 in 5.1 s, the best of 24 laps by others in that car 5.5 s
- rx f40 0:24.72 Winbaum (lap 1885, 2026-12-21): part 3 of 3 in 10.8 s, the best of 24 laps by others in that car 11.4 s

Commits merged in the 24 h before the run:
- 0fba5aed Tartu's optimization: a phone's memory, shorter stops, less thrown away a frame (#2344)
- 0231f161 Shade where things meet the ground, map squares painted in a background worker (behind ?fin=1) (#2345)
- 344e4771 Linnahall in Blender, behind ?fin=1 (#2343)
- e5e8d54d Rapla's optimization: the sun's shadow rests instead of going (every city), lighter lower levels, lighter start (#2341)
- 57107eff Sun rays found in half the time; Hämeenlinna's houses a third lighter (#2342)
- 5783bf79 Four ideas from Strada Passo Sera, behind ?fin=1 in every city (#2340)
- c16ad9c5 Tallinn airport in Blender, behind ?fin=1 (#2338)
- a61f1d8f Each city's page has only its own code; circuits load ahead on a computer (#2339)
- 9a8753e6 Pärnu's optimization: houses in cells, everything sent before it is drawn, shorter steps; parked M3 and Carrera GT back on computers (#2337)
- 02b52818 Rapla's town in Blender: houses, kerbs, fences, greenery, landmarks (hidden, ?fin=1) (#2335)
- 67734eda Lighter ground, own-car shadow and map files in every city (#2334)
- 43aa47e4 Tallinn: Vabaduse väljak from Blender, with its houses and St John's church (behind ?fin=1) (#2333)
- e9a5717b The Toomemägi lap's walls, rails, fences and kerbs from Blender (hidden, ?fin=1) (#2332)
- 8fe3d174 All of Tartu: houses, kerbs and pavements in every district, behind ?fin=1 (#2331)
- f028276c Shared engine lighter: near pieces only, what is behind drawn last, a phone's memory (#2330)
- dc6a2a16 Pärnu in Blender, sixth part: the rest of the city (hidden, ?fin=1) (#2328)
- b0ed6cab Tallinn: the song festival grounds from Blender, measured from the laser scan (behind ?fin=1) (#2329)
- 520c069e Tallinn: every house, pavement and hand-made place from Blender (behind ?fin=1) (#2327)
- 798c5d21 530d: a blow-off, a softer turbo whistle and a diesel's knock in the engine (hidden, ?fin=1) (#2325)
- fe6fcaf9 Few kinds of car material, all ready behind the loading bar: no car makes a shader out on the road (#2326)
- b7a22628 Toomemägi in Blender: Playtech, SEB, the white house and the stone wall up Vanemuise (hidden, ?city=tartu&fin=1) (#2324)
- 8f9fbc29 Pärnu in Blender, fifth part: what grows, and the gardens' measured fences and hedges (hidden, ?fin=1) (#2323)
- b3b41b79 Toomemägi in Blender: the start gantry, Küüni 7, the concert house and St Mary's church (hidden, ?city=tartu&fin=1) (#2322)
- 6c5fbab6 Pärnu in Blender, fourth part: the hand-built places, landmarks and real glass (hidden, ?fin=1) (#2321)
- 81cfaf6c Toomemägi lap: every plain house with its real front, Wilde and Vilde in Blender (hidden, ?fin=1) (#2320)
- 1a203cd5 Tallinn: Kadriorg from Blender, Blender street furniture (behind ?fin=1) (#2319)
- e2792a4e Pärnu in Blender, third part: every house of the town, real kerbs and pavements, Endla theatre (hidden, ?fin=1) (#2318)
- 0abb84c7 Kerb test: every car checked against the same drive without kerbs (#2317)
- b0e18f6f Tallinn's Old Town in Blender, with the city's real pavements and kerbs (hidden, ?fin=1) (#2316)
- a99948ed Everything made by hand in Tartu through Blender, hidden (?city=tartu&fin=1) (#2313)
- 19819bbc Pärnu in Blender, second part: windows, doors and cornices on every painted house front (hidden, ?fin=1) (#2315)
- f69ac7b7 Ahvenisto with life in it: ten things from the worn line to the film look (behind ?fin=1) (#2314)
- 497ff7ea Tartu's centre and Karlova: houses with Blender parts, real kerbs (?city=tartu&fin=1) (#2312)
- 3be2df8b Pärnu in Blender, first part: Audru and the Mud Baths (hidden, ?fin=1) (#2311)
- 81ae5e5a Tallinn's velodrome and the laps' start made anew in Blender (?city=tallinn&fin=1) (#2310)
- 99d9b59b Tallinn's bridges are no longer black on computers (#2309)
- a4c3c3af BMW 530d Touring (E61), only on pages with ?fin=1 (#2308)
- f57a0117 A car standing before a lap's start line blocks nobody, however they came there (#2307)
- e9d911f5 Ahvenisto: plants that change along the lap, worn kerbs and barriers (#2306)
- 829f0256 A car put on a spawn passes through the others all the way to a lap's line, the second track's too (#2305)
- f6ab7445 Drift combo hold: 2 s for rear-wheel drive cars only, 1.5 s for the others; kept laps counted again (#2304)
- 1b8f1f1f Ahvenisto: the tarmac's thin mirror on, broken by its stones and patches (#2303)
- 49839980 A page without the richer look starts again (weak computers, GRAPHICS LOW saved, ?rich=0) (#2302)
- 41920b7b Toomemägi remaster, second pass: a park floor on the banks and a stone stair wall (hidden, ?city=tartu&fin=1) (#2300)
- 1538d981 Ahvenisto's ground: no shadows from the photo, no tarmac on the banks, grass drawn as tussocks (#2301)
- 29d99df0 Hämeenlinna: street lamps, wooden poles, letter boxes, bins and benches where street photos show them (hidden city) (#2299)
- 5027547f Hämeenlinna: raised kerbs and walks across the city (hidden) (#2298)
- f570201a Toomemägi remaster behind ?fin=1, first pass: depth on the house fronts (hidden) (#2297)
- 53d41cf3 Hämeenlinna: every house its own kind, with real roofs, Blender-made parts and street-photo colours (hidden city) (#2296)
- 53c78006 Ahvenisto: wall as the photos show it, tyres, marshal, fence and lamp posts from Blender (hidden city) (#2295)
- 3bc2c2cb Ahvenisto: rails and wall blocks from Blender, the Blender look on by default (hidden city) (#2294)
- 8204873c mailbox: Toomemägi visual remaster behind fin=1 with identical physics (#2291)
- f4bbff0b Ahvenisto: green hall, south building and grandstand baked in Blender; kerbs and Palokunnankatu's walks lift the car (#2293)
- 68f3d9e8 Hämeenlinna: race control and the garage row made in Blender with real depth and baked contact shade, behind ?finBake=stadium (stage one of the film-like pass) (#2290)
- 59390b15 Hämeenlinna: Palokunnankatu's parking bay with the kerb swinging out at the crossings, a pale gutter band, lamps on wires, Wetterhoff's pink brick front (Martin's street pictures, 22 Dec) (#2289)
- 861fe2b4 mailbox: Finland Blender pilots for Ahvenisto and Hämeenlinna (#2288)
- dd6a440a mailbox: Palokunnankatu sidewalk winding and street detail (#2286)
- 2aad407b Hämeenlinna: Palokunnankatu in setts, the pilot walk wound right side up, kerb 12 cm; the photo's house shadows lifted off Finnish lawns and pavements (#2287)
- fa9364dc Hämeenlinna: raised sidewalks, pilot block on Palokunnankatu (look only) (#2285)
- 1b3552e2 Phone: split pill right under the lap timer, over the rows below (#2284)
- e1bc22d8 Hämeenlinna: fuel stations and shops after ChatGPT's check (closed Hämeensaari Teboil, St1 Tiiriö, two Neste Express, Hedin Automotive) (#2283)
- 39671243 mailbox: Hämeenlinna raised kerbs and sidewalks (#2282)
- b22ba9ce mailbox: Hämeenlinna fuel stations and shop signs (#2280)
- dda37d43 Hämeenlinna: no mended tarmac cells on Finnish tarmac (they read as a field of pixels from above) (#2281)

### The count changed after this run (#2348, merged 23 Dec, main 447c4a84)

Martin's pick on 23 Dec: the check counts a packed (compressed) picture at its true size on the graphics card, 0.5 or 1 byte a pixel, where it counted 4. **Graphics card and total memory figures of runs from here on read lower and do not compare with this run or older ones.** The limits are as they were. With the new count, one phone pass on the branch, the same night, read 166 MB on the card at DRIVE (187 above) and 6 MB of growth after three car changes (49 above, limit 20).

## 2026-12-24 (main 5247d163, run 01:22 UTC)

4 OVER: 304 of 308 judged figures within budget.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 48 | 230 | OK |
| Phone graphics card at DRIVE | 144 | 250 | OK |
| Phone JS heap at DRIVE | 192 | 420 | OK |
| Phone total at DRIVE | 384 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 390 | 740 | OK |
| Phone graphics card peak in a map jump | 156 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | 9 | 20 | OK |
| Phone graphics card peak during the car changes | 163 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 514 | 870 | OK |
| Phone graphics card peak through the centre | 224 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 342 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 144 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 397 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 130 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 332 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 452 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 168 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 266 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 341 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 156 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 413 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 180 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 432 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 476 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 351 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 383 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 502 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 630 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 589 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 434 | 630 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 350 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 313 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 154 | 150 | OVER |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 206 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 259 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 536 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 169 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 505 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 31 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.2 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 87 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 44 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.3 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 87 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 2 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 31.2 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 24 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.33 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 15 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 2 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 20 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 13 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 13 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 8 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 45 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 35 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 15 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 32 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 2 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 63 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 16 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 4 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 12 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 23 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 18 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.35 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 28 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 7 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.71 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 10 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 3 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 13 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 18 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.52 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla kart track drive, a lap (Rapla): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Rapla kart track drive, a lap (Rapla): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): longest the game was busy without a break (ms) | 10 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 19 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): longest the game was busy without a break (ms) | 11 | 100 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): page errors | 1 | 0 | OVER |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Ahvenisto circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive as a phone: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Ahvenisto circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive as a phone: pictures sent to the graphics card (megapixels) | 2 | 18 | OK |
| Ahvenisto circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Ahvenisto circuit drive as a phone: page errors | 1 | 0 | OVER |
| Ahvenisto circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): longest the game was busy without a break (ms) | 15 | 100 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): page errors | 0 | 0 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): building work queued twice | 0 | 0 | OK |
| Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Tapa autocross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Tapa autocross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Tapa autocross drive as a phone: longest the game was busy without a break (ms) | 14 | 100 | OK |
| Tapa autocross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Tapa autocross drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Tapa autocross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Tapa autocross drive as a phone: most megapixels of pictures sent in one frame | 0.99 | 2 | OK |
| Tapa autocross drive as a phone: page errors | 0 | 0 | OK |
| Tapa autocross drive as a phone: building work queued twice | 0 | 0 | OK |
| Tapa autocross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Mai and Papiniidu drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Mai and Papiniidu drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Mai and Papiniidu drive as a phone: longest the game was busy without a break (ms) | 21 | 100 | OK |
| Mai and Papiniidu drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Mai and Papiniidu drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 12 | OK |
| Mai and Papiniidu drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Mai and Papiniidu drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Mai and Papiniidu drive as a phone: page errors | 0 | 0 | OK |
| Mai and Papiniidu drive as a phone: building work queued twice | 0 | 0 | OK |
| Mai and Papiniidu drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 288 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 93156 | 2000 | OVER |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 254 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.23 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 12 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 132 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 364 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap | 211 | 290 | OK |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 3 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 181 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 395 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap | 66 | 290 | OK |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 4 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 310 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap | 2 | 290 | OK |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 247 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 2.8 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 3 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 85 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 8.6 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 18.5 | 45 | OK |
| The big map dragged: the longest frame (ms) | 150 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 27.2 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 19.4 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 1.9 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 887 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often ((no name)): KB of bytecode | 53.3 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (update) | 5 | 40 | OK |
| Every car arriving as another player's (Hämeenlinna as a phone and a computer, Tallinn as a phone): shader programs made after the start | 0 | 0 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 2 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 5.5 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.74 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 1 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 3 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 6.6 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.2 | not judged |  |
| 30 cars arriving at Rapla: shader programs made meanwhile | 0 | 0 | OK |
| 30 cars arriving at Rapla: frames that sent over 3 MB of model to the graphics card | 0 | 0 | OK |
| 30 cars arriving at Rapla: times the online code kept the page busy for over 5 ms in 50 s | 15 | 35 | OK |
| 30 cars arriving at Rapla: the online code's most in one stretch (ms) | 9.7 | 15 | OK |
| 30 cars arriving at Rapla: drivers missing | 0 | 0 | OK |
| 30 cars arriving at Rapla: page errors | 0 | 0 | OK |
| 30 cars arriving at Rapla: times the game was busy for over 25 ms, not judged | 15 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 4 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 1 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 6 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.07 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 1 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.03 | not judged |  |

Against the 2026-12-23 run: phone total at DRIVE 449 -> 384, through the centre 630 -> 514, at the Raadi stage 385 -> 342. Grew by over 10 %:
- top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame 201 -> 259
- top graphics level along the Raadi stage: triangles in a frame (thousands) 434 -> 536
- phone drive: longest the game was busy without a break (ms) 39 -> 44
- phone drive: longest gap between frames (ms), not judged 79 -> 87
- lap drive: longest the game was busy without a break (ms) 25 -> 29
- lap drive: pictures sent to the graphics card (megapixels) 20 -> 24
- Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms 7 -> 8
- Pirita lap drive as a phone: times the game was busy for over 33 ms 1 -> 2
- velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) 8 -> 12
- velodrome drive as a phone: longest the game was busy without a break (ms) 9 -> 10
- Rapla kart track drive as a phone: longest the game was busy without a break (ms) 11 -> 19
- Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged 0 -> 1
- Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) 12 -> 19
- Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged 0 -> 1
- Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): longest the game was busy without a break (ms) 8 -> 11
- Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): page errors 0 -> 1
- Ahvenisto circuit drive as a phone: pictures sent to the graphics card (megapixels) 0 -> 2
- Ahvenisto circuit drive as a phone: page errors 0 -> 1
- velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view 536 -> 93156
- Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap 2 -> 3
- Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view 0 -> 181
- Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap 1 -> 4
- Tallinn map spots: the longest frame under GETTING READY (ms), not judged 65 -> 85
- Tallinn map spots: the longest GETTING READY after a jump (s), not judged 5.9 -> 8.6
- the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 16.5 -> 18.5
- 60 players online: times the online code kept the page busy for over 5 ms in 40 s 0 -> 2
- 60 players online: the online code's most in one stretch (ms) 3.3 -> 5.5
- phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE 3 -> 4
- a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 0 -> 1

New figures since then:
- Rapla kart track drive, a lap (Rapla): times the game was busy for over 25 ms: 0 (budget 8)
- Rapla kart track drive, a lap (Rapla): times the game was busy for over 33 ms: 0 (budget 4)
- Rapla kart track drive, a lap (Rapla): longest the game was busy without a break (ms): 8 (budget 100)
- Rapla kart track drive, a lap (Rapla): frames whose game code took over 33 ms: 0 (budget 2)
- Rapla kart track drive, a lap (Rapla): pictures sent to the graphics card (megapixels): 0 (budget 12)
- Rapla kart track drive, a lap (Rapla): frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Rapla kart track drive, a lap (Rapla): most megapixels of pictures sent in one frame: 0 (budget 2)
- Rapla kart track drive, a lap (Rapla): page errors: 0 (budget 0)
- Rapla kart track drive, a lap (Rapla): building work queued twice: 0 (budget 0)
- Rapla kart track drive, a lap (Rapla): times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 25 ms: 0 (budget 8)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 33 ms: 0 (budget 4)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): longest the game was busy without a break (ms): 10 (budget 100)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): frames whose game code took over 33 ms: 0 (budget 2)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): pictures sent to the graphics card (megapixels): 0 (budget 12)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): most megapixels of pictures sent in one frame: 0 (budget 2)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): page errors: 0 (budget 0)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): building work queued twice: 0 (budget 0)
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): times the game was busy for over 25 ms: 0 (budget 8)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): times the game was busy for over 33 ms: 0 (budget 4)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): longest the game was busy without a break (ms): 15 (budget 100)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): frames whose game code took over 33 ms: 0 (budget 2)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): pictures sent to the graphics card (megapixels): 0 (budget 12)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): most megapixels of pictures sent in one frame: 0 (budget 2)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): page errors: 0 (budget 0)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): building work queued twice: 0 (budget 0)
- Tapa autocross drive, a lap (on Tallinn's map, ?fin=1): times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- Tapa autocross drive as a phone: times the game was busy for over 25 ms: 0 (budget 8)
- Tapa autocross drive as a phone: times the game was busy for over 33 ms: 0 (budget 4)
- Tapa autocross drive as a phone: longest the game was busy without a break (ms): 14 (budget 100)
- Tapa autocross drive as a phone: frames whose game code took over 33 ms: 0 (budget 2)
- Tapa autocross drive as a phone: pictures sent to the graphics card (megapixels): 1 (budget 18)
- Tapa autocross drive as a phone: frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Tapa autocross drive as a phone: most megapixels of pictures sent in one frame: 0.99 (budget 2)
- Tapa autocross drive as a phone: page errors: 0 (budget 0)
- Tapa autocross drive as a phone: building work queued twice: 0 (budget 0)
- Tapa autocross drive as a phone: times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- Mai and Papiniidu drive as a phone: times the game was busy for over 25 ms: 0 (budget 8)
- Mai and Papiniidu drive as a phone: times the game was busy for over 33 ms: 0 (budget 4)
- Mai and Papiniidu drive as a phone: longest the game was busy without a break (ms): 21 (budget 100)
- Mai and Papiniidu drive as a phone: frames whose game code took over 33 ms: 0 (budget 2)
- Mai and Papiniidu drive as a phone: pictures sent to the graphics card (megapixels): 4 (budget 12)
- Mai and Papiniidu drive as a phone: frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Mai and Papiniidu drive as a phone: most megapixels of pictures sent in one frame: 0.41 (budget 2)
- Mai and Papiniidu drive as a phone: page errors: 0 (budget 0)
- Mai and Papiniidu drive as a phone: building work queued twice: 0 (budget 0)
- Mai and Papiniidu drive as a phone: times the game was busy for over 16 ms, not judged: 1 (budget not judged)
- Audru circuit (Pärnu) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap: 211 (budget 290)
- Audru rallycross (Pärnu) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap: 66 (budget 290)
- Rapla kart track (Rapla) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap: 2 (budget 290)
- 30 cars arriving at Rapla: shader programs made meanwhile: 0 (budget 0)
- 30 cars arriving at Rapla: frames that sent over 3 MB of model to the graphics card: 0 (budget 0)
- 30 cars arriving at Rapla: times the online code kept the page busy for over 5 ms in 50 s: 15 (budget 35)
- 30 cars arriving at Rapla: the online code's most in one stretch (ms): 9.7 (budget 15)
- 30 cars arriving at Rapla: drivers missing: 0 (budget 0)
- 30 cars arriving at Rapla: page errors: 0 (budget 0)
- 30 cars arriving at Rapla: times the game was busy for over 25 ms, not judged: 15 (budget not judged)

### What was over, measured again the same night

- **Ahvenisto's page errors (a computer and a phone): real, and already mended.** #2419 gave the circuit's shared material a grain that reads the corners' colours; the flags have a picture and no such colours, so their shader did not compile and they were not drawn. Hidden city only. #2426 mended it on main while this run was going; the same drive on the newest main (0951c635) has 0 errors.
- **Majoraadi at the lowest level, 154 pieces of 150: real but small.** #2363 (23 Dec) draws a map square's lamps, posts and signs in cells of 160 m, five pieces where there was one. 0fba5aed reads 143 to 147 at that spot, 5247d163 148 to 156, the same with `?housecells=0` 145 to 148. #2423 puts them back whole on the lowest levels; with Tartu's new look on top the newest main (0951c635) reads 153 and 154, as that pull request says. A weak computer gets the plain page there (139 by that pull request).
- **The velodrome's far triangles, 93,156 of 2,000: the check counts wrong.** They are models of parked cars that came from the car worker while the first lap ran, not in the scene yet and so standing at the map's middle, 794 m off. The same commit measured again read 536. The newest main reads 213,302 and 301,590 (four and five such models: the audit does not ask whether a piece is in the scene), so this figure is over on the nights when such models arrive during the two laps. (Corrected the same morning: it said every night, but at the usual timing the newest main, 38305fd9, read 524 in 4 of 4 runs.) PR #2435 leaves them out and shows them on a line of their own; it changes the check, so merging it is Martin's to decide.

No pull request from this run.

Card and total memory figures are the first ones with packed pictures at their true size (#2348): they do not compare with the 23 December run or older ones. The canvas and script figures do.

Not covered: Tartu's and Tallinn's new looks went live for everyone while this run was going (#2423, #2425), so this night measured both cities as they were before. Their own pull requests have the figures of their parts.

How it was run: in parts that are saved as they finish. At 01:39 UTC the run was stopped to change its order and went on by itself for 10 seconds without its server, writing "not measured" for everything into the shared last-run note; that was put back as it was within two minutes, and every part of this section was measured after it. The hotlap audits (counts) ran two at a time.

Boards:
- BOARDS (Tartu): 36 records (29 drives judged against their car), 13030 laps' split times compared. 7 worth a look:
- raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
- raadi bz4x 1:48.02 063CCC: on the board with no drive stored
- raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
- raadi enyaq 1:46.90 063CCC: on the board with no drive stored
- raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
- raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
- raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
- BOARDS (Tallinn): 37 records (37 drives judged against their car), 6885 laps' split times compared. Terrace board: 20 names, best 0:05.55 SynthLagoon (rocket). 1 worth a look:
- rx impreza 1:11.88 Johnson: THE LAP DOES NOT HOLD by the rallycross's rules (not from the line). It is a lap of Tapa's autocross (lap 6964, 22:36 UTC), driven in the 42 minutes between #2404 and #2411 when that track still kept laps; the audit judged it by Audru's rallycross rules. Not shown anywhere while Tapa is practice.
- BOARDS (Pärnu): 36 records (36 drives judged against their car), 3736 laps' split times compared. Nothing stands out.
- BOARDS (Rapla): 36 records (36 drives judged against their car), 2750 laps' split times compared. 3 worth a look:
- rx w201 0:25.38 AnalogHeron (lap 1649, 2026-12-21): part 1 of 3 in 5.1 s, the best of 29 laps by others in that car 5.5 s
- rx f40 0:24.72 Winbaum (lap 1885, 2026-12-21): part 3 of 3 in 10.8 s, the best of 26 laps by others in that car 11.4 s
- rx rocket 0:24.75 AnalogHeron (lap 1617, 2026-12-21): part 2 of 3 in 8.1 s, the best of 21 laps by others in that car 8.5 s

Commits merged in the 24 h before the run:
- 5247d163 Rõngu Pagar with its shop and Terminal, and Valga mnt 1 with Pilli muuseum, in Blender (#2420)
- 9bf2c7f7 Ahvenisto's bare earth sharp up close: crumbs, grit, roots and needles (hidden, ?fin=1) (#2419)
- ee74c22b Helsinki's switch: a sixth city behind ?fin=1 (map follows) (#2418)
- cb534dcc The garage's still pictures of Pärnu and Rapla show the new look; the tool lets the city settle first (#2417)
- dbb57655 Ahvenisto's drift track without waves: its ground from the 2026 scan alone (hidden, ?fin=1) (#2416)
- 27db326c Pärnu's and Rapla's new looks live for everyone (#2412)
- ba4ea4d3 Rõngu in detail: Vahe tn 8 and its neighbours, the community centre, the market, the timber guesthouse (#2414)
- 96bf9708 Tapa autocross test: the garage by a real key press, DRIVE by its button (#2413)
- 5bb767ab Tapa autocross: practice mode, limits by the wheels, gates, wrong way, on the maps (#2411)
- b36d2a1e Tapa: two-lane highways, a map star at the station, the church, single zebras (#2410)
- eb1c856f Rõngu's fences, hedges and garden plants are drawn: they were made on a Tartu page but never in its list of places (#2409)
- 2db10ac0 Tallinn's old town wall, its towers and the castle's old walls in limestone (hidden, ?fin=1) (#2408)
- d2f5aa50 Rõngu: highways as two lanes, the portal on the map, a star for the bakery (#2406)
- 68d5d85c Tapa autocross: no weeds through the paddock's concrete (#2407)
- 6cda9553 Tapa: a timed lap on the autocross track, laid out as the 2023 stage (hidden, ?fin=1) (#2404)
- 95cf04b8 The whole stone wall down Vanemuise as in the street pictures (hidden, ?fin=1) (#2405)
- 0bf6065b The car's mirror on computers without saw teeth in thin lights (#2403)
- bbf272ad Tapa, second part: railway, crossings, kerbs, gardens, more houses (hidden) (#2402)
- d93c825b Take the node_modules link out of the repository; .gitignore catches a link too (#2399)
- 72dca8f5 Rapla: quicker wheels against a wide slide alone, 70 degrees a second (#2401)
- 3618efb0 Tallinn's hand-made places show their Blender shapes, inner walls and all (hidden, ?fin=1) (#2400)
- a213a42a Rõngu: the portal on Valga maantee and the whole town (hidden, ?fin=1) (#2398)
- d0afea60 Rapla back to the game's own steering speed against a slide (#2397)
- 3db91a2e Quick steering only in wide slides, to try: ?oppfrom=20 (Rapla, Ahvenisto) (#2396)
- 35d71b32 Tapa: church, bus station, roundabout houses, platforms, locomotive, school and sports field (hidden, ?fin=1) (#2395)
- e573cbc2 The sun's shafts without the honeycomb pattern on big screens (#2394)
- 601b02e5 Rapla: the wheels turn against a slide at 90 degrees a second on keys, for everyone (#2393)
- e8aa7d31 Ahvenisto's tarmac stays as it is: the try-out of the lighter one goes (#2392)
- f22ec275 Tallinn's houses in their real colours, 713 more with their own walls (behind ?fin=1) (#2390)
- 104917d3 Pavement slabs at Jakobi-Lai, Pepleri and Veski drawn where the car feels them (#2389)
- ba81cecc Tapa at the end of Tallinn's Narva maantee: the map and its first houses (hidden, ?fin=1) (#2388)
- 8878f962 Ahvenisto as two in-car recordings show it: bare earth, rails, walls, no people (hidden, ?fin=1) (#2387)
- fbd669ad Rõngu at the end of Tartu's Valga maantee: ground, highway, streets (hidden, ?fin=1) (#2386)
- 38b69459 House and kerb tools work on a town at the end of a city's road (Rongu, Tapa) (#2385)
- 86ca2519 LAP TIMES: watch the three best drivers' laps in every car, the drag strip's kept too (#2384)
- 70767891 The wheels turn faster against a slide in Ahvenisto's stadium area (hidden, ?fin=1) (#2382)
- 21b7d37d Tyres have a dark foot on the road (?fin=1) (#2383)
- b42c3288 The road takes nothing a driving car left in the kept pictures: no dark squares or outline behind it (?fin=1) (#2381)
- ae8fe87d Ahvenisto's undergrowth greener, golden in patches (hidden, ?fin=1) (#2380)
- ec3917aa Rapla's opposite lock in Ahvenisto's stadium area (hidden, ?fin=1) (#2379)
- 5e86387a Pärnu's houses as they really are: new ones by their detail plans, every one by the register and its own paint (behind ?fin=1) (#2378)
- 3f9ca87a Rapla's houses behind carports get their windows (data only, behind ?fin=1) (#2377)
- f7a12654 Tartu's song festival stage after two ground photographs: boards, lights, the stand (#2376)
- 3957d03c Tartu: 440 more new houses with their real walls, and row houses behind carports get their windows (behind ?fin=1) (#2375)
- 9ab6c4b2 Rapla's village houses after the air photos too (data only, behind ?fin=1) (#2374)
- f8f1d72b Tallinn's houses after their real age, stuff and area's plan (behind ?fin=1) (#2373)
- 0480f6c3 Tartu's song festival grounds from Blender, open under the arch (behind ?fin=1) (#2372)
- 66e47a91 Rapla's houses after their real looks: new ones as new, colours and windows off the air photos (behind ?fin=1) (#2371)
- 387990f5 Ahvenisto's drift layout open beside the circuit (hidden, ?fin=1) (#2370)
- 7290efbc Hämeenlinna's new houses as photographs and the city's building guides have them (hidden city) (#2369)
- 12002f99 Tartu's houses by the building register: what each house's walls are finished with, its sure year, its roof (behind ?fin=1) (#2368)
- b4e7ea77 Slanted photos at the pace the site allows, the building register for every city's houses (#2367)
- d716d995 Tools for new houses work for Pärnu, Rapla and Tallinn too (#2366)
- 8bad7aeb Tartu's new houses: graphite walls not navy, no old windows left (hidden, ?fin=1) (#2364)
- 24f37c08 The far photo to the graphics card in steps of 2 MB (#2365)
- 46329976 Pärnu lighter: nine of the ten ideas (phones' fronts packed, Audru let go, far forms) (#2363)
- 451368b0 Tartu's new houses as the detail plans ask: plain modern fronts (hidden, ?fin=1) (#2362)
- df280da6 Sharpness before a late spot, phones eased before they are warm, cheaper circuit build (#2361)
- 76658562 Ground: simpler far and fine reads, photos small first (every city) (#2360)
- 90749b00 Rapla: no undergrowth out of the paddock's tarmac (#2359)
- 4037dfdb Rapla ideas 4, 7 and 10: cheaper far trees and grass, 30 cars arriving in the nightly check (#2358)
- 285493af Plants and trees in 16 bytes a copy, quicker pastel colours, the woods' shade at Ahvenisto (#2357)
- 6ddb8eef Tallinn's optimization pass: fronts, signs and pavements made on the other core, long steps cut (#2356)
- 97a293d3 Rapla's tracks in Blender (hidden), the woods' shade, freeze causes, lighter ground photos (#2354)
- f2362a5b Another player's car put on in short steps (#2355)
- 88433141 A driving car no longer leaves its corner shade behind on the road (?fin=1) (#2353)
- abc62c1c What Tallinn's ground is made of, from the city's own map (hidden, ?fin=1) (#2352)
- 447c4a84 Perf check: packed pictures counted at their true size on the card (#2348)
- ecd11235 Tallinn's gardens, fences, hedges and flower beds from the city's own map, hidden behind ?fin=1 (#2351)
- f78d701f Tallinn's kart track by Harku lake in Blender (hidden, ?fin=1) (#2350)
- d9744dd2 Tallinn behind fin=1: the towers on Tartu maantee and Rävala from Blender (#2349)
- f50c065f Tallinn behind fin=1: the TV tower and its garden from Blender (#2347)
- df06ab4a Tallinn behind fin=1: the seaplane harbour from Blender (#2346)

## 2026-12-25 (main 1297bde3, run 01:23 UTC)

5 OVER: 349 of the 354 judged figures that were measured are within budget. The 18 of the Biķernieki drives (Riga, ?riga=1) could not be measured: Riga's map was not on this commit yet (#2479 came to main during the run); driven afterwards, see the note under the table.

| Check | Figure | Budget | Result |
|---|---|---|---|
| Phone canvases at DRIVE | 21 | 230 | OK |
| Phone graphics card at DRIVE | 93 | 250 | OK |
| Phone JS heap at DRIVE | 206 | 420 | OK |
| Phone total at DRIVE | 320 | 820 | OK |
| Phone peak in the 5 s after DRIVE, garbage included | 341 | 740 | OK |
| Phone graphics card peak in a map jump | 94 | 280 | OK |
| Phone graphics card growth after 3 car changes and back to the first car | -1 | 20 | OK |
| Phone graphics card peak during the car changes | 106 | 250 | OK |
| New code heavier than the 16 Dec baseline (tools/light-lint.mjs) | 0 | 0 | OK |
| Phone total after 2 km through the centre | 473 | 870 | OK |
| Phone graphics card peak through the centre | 166 | 445 | OK |
| Phone total at the Raadi stage (?raadi=1) | 318 | 560 | OK |
| Phone graphics card peak at the Raadi stage | 105 | 240 | OK |
| Phone total along Tallinn's Pirita-Kose lap (?tln=1) | 366 | 630 | OK |
| Phone graphics card peak along the Pirita-Kose lap | 100 | 200 | OK |
| Phone total at DRIVE in Tallinn (?city=tallinn) | 312 | 595 | OK |
| Phone total after 2 km through Tallinn's old town | 480 | 760 | OK |
| Phone graphics card peak through Tallinn's old town | 172 | 400 | OK |
| Phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu) | 240 | 460 | OK |
| Phone total after hops round the Audru lap and the rallycross | 299 | 550 | OK |
| Phone graphics card peak round the Audru lap and the rallycross | 130 | 345 | OK |
| Phone total after 2 km more through Pärnu's centre | 368 | 700 | OK |
| Phone graphics card peak through Pärnu's centre | 151 | 375 | OK |
| IPhone after a timed lap of Pirita-Kose (?tln=1): total | 368 | 650 | OK |
| IPhone on a timed lap of Pirita-Kose: the most on the way, garbage included | 444 | 730 | OK |
| IPhone after a timed lap of Pärnu's Audru circuit: total | 301 | 630 | OK |
| IPhone on a timed lap of Audru: the most on the way, garbage included | 343 | 650 | OK |
| IPhone after a timed lap of Tartu's Toomemägi: total | 458 | 890 | OK |
| IPhone on a timed lap of Toomemägi: the most on the way, garbage included | 558 | 930 | OK |
| IPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included | 498 | 750 | OK |
| IPhone back in the centre with H after the ERM: total | 365 | 630 | OK |
| IPhone on a 2.3 km jump off the ERM's roof: the most on the way, workers and garbage included | 492 | 700 | OK |
| IPhone landed from that jump: total, workers included | 357 | 480 | OK |
| IPhone on that jump: a car worker there in the air (s) | 0 | 3 | OK |
| Graphics level tests failing (saved level, crash guard) | 0 | 0 | OK |
| Lowest graphics level at the Riia and Turu junction: pieces drawn in a frame | 330 | 460 | OK |
| Lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) | 485 | 760 | OK |
| Lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 155 | 150 | OVER |
| Lowest graphics level along the Raadi stage: triangles in a frame (thousands) | 259 | 440 | OK |
| Top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame | 237 | 800 | OK |
| Top graphics level along the Raadi stage: triangles in a frame (thousands) | 405 | 3200 | OK |
| Top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame | 197 | 400 | OK |
| Top graphics level in the Pirita lap's woods: triangles in a frame (thousands) | 547 | 2100 | OK |
| Desktop drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Desktop drive: longest the game was busy without a break (ms) | 30 | 150 | OK |
| Desktop drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Desktop drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Desktop drive: game code per frame, 95th percentile (ms) | 8.6 | 12 | OK |
| Desktop drive: page errors | 0 | 0 | OK |
| Desktop drive: building work queued twice | 0 | 0 | OK |
| Desktop drive: longest gap between frames (ms), not judged | 84 | not judged |  |
| Phone drive through the centre: times the game was busy for over 0.1 s | 0 | 2 | OK |
| Phone drive: longest the game was busy without a break (ms) | 27 | 150 | OK |
| Phone drive: time in busy stretches over 50 ms (s) | 0 | 1.2 | OK |
| Phone drive: gaps between frames over 0.1 s | 0 | 3 | OK |
| Phone drive: game code per frame, 95th percentile (ms) | 7.8 | 10 | OK |
| Phone drive: page errors | 0 | 0 | OK |
| Phone drive: building work queued twice | 0 | 0 | OK |
| Phone drive: longest gap between frames (ms), not judged | 93 | not judged |  |
| Laptop drive, an office laptop through the centre: times the game was busy for over 33 ms | 2394 | 180 | OVER |
| Laptop drive: times the game was busy for over 50 ms | 398 | 14 | OVER |
| Laptop drive: longest the game was busy without a break (ms) | 139 | 140 | OK |
| Laptop drive: game code per frame, 95th percentile (ms) | 58.5 | 42 | OVER |
| Laptop drive: gaps between frames over 0.1 s | 18 | 6 | OVER |
| Laptop drive: page errors | 0 | 0 | OK |
| Laptop drive: building work queued twice | 0 | 0 | OK |
| Laptop drive: game code in the middle one of the frames (ms), not judged | 40.1 | not judged |  |
| Lap drive round the race track: times the game was busy for over 25 ms | 6 | 8 | OK |
| Lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Lap drive: longest the game was busy without a break (ms) | 30 | 100 | OK |
| Lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Lap drive: house fronts painted on the way (megapixels) | 28.3 | 36 | OK |
| Lap drive: pictures sent to the graphics card (megapixels) | 20 | 165 | OK |
| Lap drive: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Lap drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Lap drive: page errors | 0 | 0 | OK |
| Lap drive: building work queued twice | 0 | 0 | OK |
| Lap drive: times the game was busy for over 16 ms, not judged | 14 | not judged |  |
| Lap drive: frames whose game code took over 16.7 ms, not judged | 6 | not judged |  |
| Lap drive: game code in a frame, the longest (ms), not judged | 25 | not judged |  |
| Stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished) | 0 | 0 | OK |
| Stage drive: times the game was busy for over 25 ms | 0 | 8 | OK |
| Stage drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Stage drive: longest the game was busy without a break (ms) | 21 | 100 | OK |
| Stage drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Stage drive: pictures sent to the graphics card (megapixels) | 7 | 40 | OK |
| Stage drive: frames that sent over 1.1 megapixels of pictures | 0 | 4 | OK |
| Stage drive: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Stage drive: page errors | 0 | 0 | OK |
| Stage drive: building work queued twice | 0 | 0 | OK |
| Stage drive: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Stage drive: game code in a frame, the longest (ms), not judged | 13 | not judged |  |
| Pirita lap drive round Tallinn's race track: times the game was busy for over 25 ms | 0 | 8 | OK |
| Pirita lap drive: times the game was busy for over 33 ms | 0 | 4 | OK |
| Pirita lap drive: longest the game was busy without a break (ms) | 24 | 100 | OK |
| Pirita lap drive: frames whose game code took over 33 ms | 0 | 2 | OK |
| Pirita lap drive: pictures sent to the graphics card (megapixels) | 35 | 120 | OK |
| Pirita lap drive: frames that sent over 1.1 megapixels of pictures | 1 | 10 | OK |
| Pirita lap drive: most megapixels of pictures sent in one frame | 1.38 | 2 | OK |
| Pirita lap drive: page errors | 0 | 0 | OK |
| Pirita lap drive: building work queued twice | 0 | 0 | OK |
| Pirita lap drive: times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Pirita lap drive: game code in a frame, the longest (ms), not judged | 27 | not judged |  |
| Pirita lap drive as a phone: times the game was busy for over 25 ms | 3 | 8 | OK |
| Pirita lap drive as a phone: times the game was busy for over 33 ms | 2 | 4 | OK |
| Pirita lap drive as a phone: longest the game was busy without a break (ms) | 35 | 100 | OK |
| Pirita lap drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Pirita lap drive as a phone: pictures sent to the graphics card (megapixels) | 13 | 165 | OK |
| Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Pirita lap drive as a phone: most megapixels of pictures sent in one frame | 0.52 | 2 | OK |
| Pirita lap drive as a phone: page errors | 0 | 0 | OK |
| Pirita lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged | 7 | not judged |  |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive, five laps (Tallinn): longest the game was busy without a break (ms) | 9 | 100 | OK |
| Velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms | 1 | 2 | OK |
| Velodrome drive, five laps (Tallinn): pictures sent to the graphics card (megapixels) | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive, five laps (Tallinn): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Velodrome drive, five laps (Tallinn): page errors | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): building work queued twice | 0 | 0 | OK |
| Velodrome drive, five laps (Tallinn): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Velodrome drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Velodrome drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Velodrome drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Velodrome drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Velodrome drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 10 | OK |
| Velodrome drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Velodrome drive as a phone: most megapixels of pictures sent in one frame | 0.32 | 2 | OK |
| Velodrome drive as a phone: page errors | 0 | 0 | OK |
| Velodrome drive as a phone: building work queued twice | 0 | 0 | OK |
| Velodrome drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive, a lap (Pärnu): longest the game was busy without a break (ms) | 23 | 100 | OK |
| Audru circuit drive, a lap (Pärnu): frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): pictures sent to the graphics card (megapixels) | 18 | 120 | OK |
| Audru circuit drive, a lap (Pärnu): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive, a lap (Pärnu): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru circuit drive, a lap (Pärnu): page errors | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): building work queued twice | 0 | 0 | OK |
| Audru circuit drive, a lap (Pärnu): times the game was busy for over 16 ms, not judged | 6 | not judged |  |
| Audru circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru circuit drive as a phone: longest the game was busy without a break (ms) | 17 | 100 | OK |
| Audru circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru circuit drive as a phone: pictures sent to the graphics card (megapixels) | 6 | 95 | OK |
| Audru circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru circuit drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru circuit drive as a phone: page errors | 0 | 0 | OK |
| Audru circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru circuit drive as a phone: times the game was busy for over 16 ms, not judged | 1 | not judged |  |
| Audru rallycross drive, a lap: times the game was busy for over 25 ms | 0 | 8 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive, a lap: longest the game was busy without a break (ms) | 8 | 100 | OK |
| Audru rallycross drive, a lap: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive, a lap: pictures sent to the graphics card (megapixels) | 3 | 45 | OK |
| Audru rallycross drive, a lap: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive, a lap: most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Audru rallycross drive, a lap: page errors | 0 | 0 | OK |
| Audru rallycross drive, a lap: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive, a lap: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Audru rallycross drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Audru rallycross drive as a phone: longest the game was busy without a break (ms) | 27 | 100 | OK |
| Audru rallycross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Audru rallycross drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 35 | OK |
| Audru rallycross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Audru rallycross drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Audru rallycross drive as a phone: page errors | 0 | 0 | OK |
| Audru rallycross drive as a phone: building work queued twice | 0 | 0 | OK |
| Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 25 ms | 0 | 8 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 33 ms | 0 | 4 | OK |
| Drag strip drive, there and back (Ülenurme): longest the game was busy without a break (ms) | 15 | 100 | OK |
| Drag strip drive, there and back (Ülenurme): frames whose game code took over 33 ms | 0 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): pictures sent to the graphics card (megapixels) | 7 | 30 | OK |
| Drag strip drive, there and back (Ülenurme): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive, there and back (Ülenurme): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Drag strip drive, there and back (Ülenurme): page errors | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): building work queued twice | 0 | 0 | OK |
| Drag strip drive, there and back (Ülenurme): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Drag strip drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Drag strip drive as a phone: times the game was busy for over 33 ms | 1 | 4 | OK |
| Drag strip drive as a phone: longest the game was busy without a break (ms) | 51 | 100 | OK |
| Drag strip drive as a phone: frames whose game code took over 33 ms | 1 | 2 | OK |
| Drag strip drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 20 | OK |
| Drag strip drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Drag strip drive as a phone: most megapixels of pictures sent in one frame | 0.52 | 2 | OK |
| Drag strip drive as a phone: page errors | 0 | 0 | OK |
| Drag strip drive as a phone: building work queued twice | 0 | 0 | OK |
| Drag strip drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Rapla kart track drive, a lap (Rapla): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive, a lap (Rapla): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive, a lap (Rapla): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Rapla kart track drive, a lap (Rapla): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla kart track drive, a lap (Rapla): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive, a lap (Rapla): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla kart track drive, a lap (Rapla): page errors | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla): building work queued twice | 0 | 0 | OK |
| Rapla kart track drive, a lap (Rapla): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla kart track drive as a phone: longest the game was busy without a break (ms) | 12 | 100 | OK |
| Rapla kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla kart track drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Rapla kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla kart track drive as a phone: most megapixels of pictures sent in one frame | 0.35 | 2 | OK |
| Rapla kart track drive as a phone: page errors | 0 | 0 | OK |
| Rapla kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): longest the game was busy without a break (ms) | 13 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: pictures sent to the graphics card (megapixels) | 0 | 18 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: most megapixels of pictures sent in one frame | 0.35 | 2 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: page errors | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: building work queued twice | 0 | 0 | OK |
| Rapla SUPERMOTO gravel lap drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): page errors | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Ahvenisto circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Ahvenisto circuit drive as a phone: longest the game was busy without a break (ms) | 16 | 100 | OK |
| Ahvenisto circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Ahvenisto circuit drive as a phone: pictures sent to the graphics card (megapixels) | 4 | 18 | OK |
| Ahvenisto circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Ahvenisto circuit drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Ahvenisto circuit drive as a phone: page errors | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Ahvenisto circuit drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): times the game was busy for over 25 ms | 1 | 8 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): longest the game was busy without a break (ms) | 25 | 100 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): pictures sent to the graphics card (megapixels) | 10 | 12 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): most megapixels of pictures sent in one frame | 1.05 | 2 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): page errors | 0 | 0 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): building work queued twice | 0 | 0 | OK |
| Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Helsinki Thunder circuit drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Helsinki Thunder circuit drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Helsinki Thunder circuit drive as a phone: longest the game was busy without a break (ms) | 22 | 100 | OK |
| Helsinki Thunder circuit drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Helsinki Thunder circuit drive as a phone: pictures sent to the graphics card (megapixels) | 5 | 18 | OK |
| Helsinki Thunder circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Helsinki Thunder circuit drive as a phone: most megapixels of pictures sent in one frame | 0.52 | 2 | OK |
| Helsinki Thunder circuit drive as a phone: page errors | 0 | 0 | OK |
| Helsinki Thunder circuit drive as a phone: building work queued twice | 0 | 0 | OK |
| Helsinki Thunder circuit drive as a phone: times the game was busy for over 16 ms, not judged | 2 | not judged |  |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): times the game was busy for over 25 ms | not measured | 8 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): times the game was busy for over 33 ms | not measured | 4 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): longest the game was busy without a break (ms) | not measured | 100 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): frames whose game code took over 33 ms | not measured | 2 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): pictures sent to the graphics card (megapixels) | not measured | 12 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): frames that sent over 1.1 megapixels of pictures | not measured | 10 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): most megapixels of pictures sent in one frame | not measured | 2 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): page errors | not measured | 0 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): building work queued twice | not measured | 0 | not measured |
| Biķernieki circuit drive, a lap (Riga, ?riga=1): times the game was busy for over 16 ms, not judged | not measured | not judged | not measured |
| Biķernieki circuit drive as a phone: times the game was busy for over 25 ms | not measured | 8 | not measured |
| Biķernieki circuit drive as a phone: times the game was busy for over 33 ms | not measured | 4 | not measured |
| Biķernieki circuit drive as a phone: longest the game was busy without a break (ms) | not measured | 100 | not measured |
| Biķernieki circuit drive as a phone: frames whose game code took over 33 ms | not measured | 2 | not measured |
| Biķernieki circuit drive as a phone: pictures sent to the graphics card (megapixels) | not measured | 18 | not measured |
| Biķernieki circuit drive as a phone: frames that sent over 1.1 megapixels of pictures | not measured | 10 | not measured |
| Biķernieki circuit drive as a phone: most megapixels of pictures sent in one frame | not measured | 2 | not measured |
| Biķernieki circuit drive as a phone: page errors | not measured | 0 | not measured |
| Biķernieki circuit drive as a phone: building work queued twice | not measured | 0 | not measured |
| Biķernieki circuit drive as a phone: times the game was busy for over 16 ms, not judged | not measured | not judged | not measured |
| Tapa autocross drive, a lap (on Tallinn's map): times the game was busy for over 25 ms | 0 | 8 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): times the game was busy for over 33 ms | 0 | 4 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): longest the game was busy without a break (ms) | 10 | 100 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): frames whose game code took over 33 ms | 0 | 2 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): page errors | 0 | 0 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): building work queued twice | 0 | 0 | OK |
| Tapa autocross drive, a lap (on Tallinn's map): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Tapa autocross drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Tapa autocross drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Tapa autocross drive as a phone: longest the game was busy without a break (ms) | 11 | 100 | OK |
| Tapa autocross drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Tapa autocross drive as a phone: pictures sent to the graphics card (megapixels) | 1 | 18 | OK |
| Tapa autocross drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Tapa autocross drive as a phone: most megapixels of pictures sent in one frame | 0.35 | 2 | OK |
| Tapa autocross drive as a phone: page errors | 0 | 0 | OK |
| Tapa autocross drive as a phone: building work queued twice | 0 | 0 | OK |
| Tapa autocross drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): times the game was busy for over 25 ms | 0 | 8 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): times the game was busy for over 33 ms | 0 | 4 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): longest the game was busy without a break (ms) | 8 | 100 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): frames whose game code took over 33 ms | 0 | 2 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): pictures sent to the graphics card (megapixels) | 0 | 12 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): page errors | 0 | 0 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): building work queued twice | 0 | 0 | OK |
| Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Vantaa kart track drive as a phone: times the game was busy for over 25 ms | 0 | 8 | OK |
| Vantaa kart track drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Vantaa kart track drive as a phone: longest the game was busy without a break (ms) | 15 | 100 | OK |
| Vantaa kart track drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Vantaa kart track drive as a phone: pictures sent to the graphics card (megapixels) | 0 | 18 | OK |
| Vantaa kart track drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Vantaa kart track drive as a phone: most megapixels of pictures sent in one frame | 0 | 2 | OK |
| Vantaa kart track drive as a phone: page errors | 0 | 0 | OK |
| Vantaa kart track drive as a phone: building work queued twice | 0 | 0 | OK |
| Vantaa kart track drive as a phone: times the game was busy for over 16 ms, not judged | 0 | not judged |  |
| Mai and Papiniidu drive as a phone: times the game was busy for over 25 ms | 1 | 8 | OK |
| Mai and Papiniidu drive as a phone: times the game was busy for over 33 ms | 0 | 4 | OK |
| Mai and Papiniidu drive as a phone: longest the game was busy without a break (ms) | 29 | 100 | OK |
| Mai and Papiniidu drive as a phone: frames whose game code took over 33 ms | 0 | 2 | OK |
| Mai and Papiniidu drive as a phone: pictures sent to the graphics card (megapixels) | 3 | 12 | OK |
| Mai and Papiniidu drive as a phone: frames that sent over 1.1 megapixels of pictures | 0 | 10 | OK |
| Mai and Papiniidu drive as a phone: most megapixels of pictures sent in one frame | 0.41 | 2 | OK |
| Mai and Papiniidu drive as a phone: page errors | 0 | 0 | OK |
| Mai and Papiniidu drive as a phone: building work queued twice | 0 | 0 | OK |
| Mai and Papiniidu drive as a phone: times the game was busy for over 16 ms, not judged | 3 | not judged |  |
| Pirita-Kose hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 30.97 | not judged |  |
| Pirita-Kose hotlap: the map's ground tiles loaded again on the second lap, not judged | 47 | not judged |  |
| Pirita-Kose hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Pirita-Kose hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose hotlap: the timed lap running on the second lap (share), not judged | 0 | not judged |  |
| Pirita-Kose hotlap: on the graphics card after two laps (MB, a desktop), not judged | 296 | not judged |  |
| Velodrome hotlap, two timed laps: building jobs queued on the second lap | 1 | 2 | OK |
| Velodrome hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 0 | not judged |  |
| Velodrome hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Velodrome hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Velodrome hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 512 | 2000 | OK |
| Velodrome hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Velodrome hotlap: on the graphics card after two laps (MB, a desktop), not judged | 245 | not judged |  |
| Pirita-Kose (a phone) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Pirita-Kose (a phone) hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged | 13.61 | not judged |  |
| Pirita-Kose (a phone) hotlap: the map's ground tiles loaded again on the second lap, not judged | 40 | not judged |  |
| Pirita-Kose (a phone) hotlap: pieces added to the scene on the second lap | 5 | 30 | OK |
| Pirita-Kose (a phone) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Pirita-Kose (a phone) hotlap: the timed lap running on the second lap (share), not judged | 0 | not judged |  |
| Pirita-Kose (a phone) hotlap: on the graphics card after two laps (MB), not judged | 118 | not judged |  |
| Pirita-Kose (a phone) hotlap: page memory (scripts) after two laps (MB), not judged | 364 | not judged |  |
| Audru circuit (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru circuit (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru circuit (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru circuit (Pärnu) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap | 211 | 290 | OK |
| Audru circuit (Pärnu) hotlap: pieces added to the scene on the second lap | 1 | 30 | OK |
| Audru circuit (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 181 | 2000 | OK |
| Audru circuit (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru circuit (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 395 | not judged |  |
| Audru rallycross (Pärnu) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Audru rallycross (Pärnu) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Audru rallycross (Pärnu) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Audru rallycross (Pärnu) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap | 67 | 290 | OK |
| Audru rallycross (Pärnu) hotlap: pieces added to the scene on the second lap | 3 | 30 | OK |
| Audru rallycross (Pärnu) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Audru rallycross (Pärnu) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Audru rallycross (Pärnu) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 310 | not judged |  |
| Rapla kart track (Rapla) hotlap, two timed laps: building jobs queued on the second lap | 0 | 2 | OK |
| Rapla kart track (Rapla) hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping) | 0 | 10 | OK |
| Rapla kart track (Rapla) hotlap: the map's ground tiles loaded again on the second lap, not judged | 0 | not judged |  |
| Rapla kart track (Rapla) hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap | 2 | 290 | OK |
| Rapla kart track (Rapla) hotlap: pieces added to the scene on the second lap | 0 | 30 | OK |
| Rapla kart track (Rapla) hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view | 0 | 2000 | OK |
| Rapla kart track (Rapla) hotlap: the timed lap running on the second lap (share), not judged | 1 | not judged |  |
| Rapla kart track (Rapla) hotlap: on the graphics card after two laps (MB, a desktop), not judged | 271 | not judged |  |
| Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY | 0.07 | 0.6 | OK |
| Tallinn map spots: most model sent inside one drawing after GETTING READY (MB) | 0.9 | 6 | OK |
| Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together | 0 | 8 | OK |
| Tallinn map spots: page errors | 0 | 0 | OK |
| Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged | 5 | not judged |  |
| Tallinn map spots: the longest frame under GETTING READY (ms), not judged | 98 | not judged |  |
| Tallinn map spots: the longest GETTING READY after a jump (s), not judged | 10.3 | not judged |  |
| The big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) | 22.5 | 45 | OK |
| The big map dragged: the longest frame (ms) | 167 | 350 | OK |
| The big map dragged: page errors | 0 | 0 | OK |
| The big map dragged: frames a second, not judged | 19.1 | not judged |  |
| The big map dragged: a tile painted (ms), not judged | 17.6 | not judged |  |
| Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: page errors | 0 | 0 | OK |
| Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged | 1.8 | not judged |  |
| Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged | 948 | not judged |  |
| A lap of Rapla's kart track, the page's biggest function that runs often ((no name)): KB of bytecode | 54.5 | 58 | OK |
| A lap of Rapla's kart track, the most times one function was thrown out of compiled code (boxPart) | 7 | 40 | OK |
| Every car arriving as another player's (Hämeenlinna as a phone and a computer, Tallinn as a phone): shader programs made after the start | 0 | 0 | OK |
| A lap of Rapla's kart track for the fast code: page errors | 0 | 0 | OK |
| 60 players online: times the online code kept the page busy for over 5 ms in 40 s | 7 | 10 | OK |
| 60 players online: the online code's most in one stretch (ms) | 6.9 | 12 | OK |
| 60 players online: page errors | 0 | 0 | OK |
| 60 players online: the online code per frame (ms), not judged | 0.89 | not judged |  |
| 60 players online: times the game was busy for over 25 ms, not judged | 0 | not judged |  |
| A race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s | 4 | 10 | OK |
| A race of 30: the online code's most in one stretch (ms) | 6.9 | 12 | OK |
| A race of 30: page errors | 0 | 0 | OK |
| New kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card | 0 | 1 | OK |
| New kinds of car: page errors | 0 | 0 | OK |
| New kinds of car: most model in one frame (MB), not judged | 2.04 | not judged |  |
| New kinds of car: most pictures in one frame (megapixels), not judged | 1.43 | not judged |  |
| 30 cars arriving at Rapla: shader programs made meanwhile | 0 | 0 | OK |
| 30 cars arriving at Rapla: frames that sent over 3 MB of model to the graphics card | 0 | 0 | OK |
| 30 cars arriving at Rapla: times the online code kept the page busy for over 5 ms in 50 s | 22 | 35 | OK |
| 30 cars arriving at Rapla: the online code's most in one stretch (ms) | 9.2 | 15 | OK |
| 30 cars arriving at Rapla: drivers missing | 0 | 0 | OK |
| 30 cars arriving at Rapla: page errors | 0 | 0 | OK |
| 30 cars arriving at Rapla: times the game was busy for over 25 ms, not judged | 30 | not judged |  |
| Phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE | 3 | 5 | OK |
| Phone, shaders built the iPhone way: most such programs in one frame | 2 | 2 | OK |
| Phone, shaders built the iPhone way: page errors | 0 | 0 | OK |
| A new phone's first minutes on AUTO: shadow settings switched while driving | 0 | 0 | OK |
| A new phone's first minutes: shader programs first used inside a drawing while driving | 0 | 8 | OK |
| A new phone's first minutes: most megapixels of pictures sent inside one drawing | 0.02 | 0.6 | OK |
| A new phone's first minutes: the biggest picture sent (megapixels) | 1.05 | 1.1 | OK |
| A new phone's first minutes: new shader programs while driving, not judged | 0 | not judged |  |
| A new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged | 27 | not judged |  |
| A new phone's first minutes: page errors | 0 | 0 | OK |
| A car change at the velodrome, as a phone: shader programs first used inside a drawing while driving | 0 | 2 | OK |
| A car change at the velodrome: megapixels of pictures sent inside drawings from the change on | 1.05 | 2 | OK |
| A car change at the velodrome: frames of 29 ms and more after DRIVE, not judged | 2 | not judged |  |
| A car change at the velodrome: page errors | 0 | 0 | OK |
| The machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged | 0.02 | not judged |  |

What stands behind the figures over (looked at after the run, on the same machine, one drive at a time):

- The office laptop drive (centre, laptop) is over because of the test machine's pace, not because of a merge. It throttles the processor 2.5 times and judges by absolute milliseconds, and this container is slow tonight and changes its pace from hour to hour. The version of 24 Dec 21:02 Tallinn (d6a577b5, #2468, which read 2 to 9 stops over 50 ms and stayed inside on its own machine) and tonight's main were driven in turns:

| Drive (UTC) | p95 ms | over 33 ms | over 50 ms | over 0.1 s |
|---|---|---|---|---|
| main 04:00 | 76.6 | 2766 | 1383 | 20 |
| d6a577b5 04:04 | 77.8 | 2788 | 1441 | 24 |
| main 04:07 | 70.2 | 2658 | 859 | 14 |
| d6a577b5 04:10 | 55.7 | 2324 | 314 | 2 |
| main 04:29, after the machine restarted | 43.3 | 819 | 57 | 1 |
| d6a577b5 04:32, after the machine restarted | 43.9 | 987 | 40 | 0 |

  The same main read 1383 and 57 stops over 50 ms half an hour apart. The plain desktop drive shows no growth: p95 8.3 ms on main, 8.3 on d6a577b5, 8.4 to 8.6 on last night's 5247d163. So the laptop drive's limits (42 ms, 180, 14, 6) only hold on a machine as quick as the one they were set on. Making them follow the machine's own pace changes the check itself, which is Martin's to decide; nothing was changed.
- Majoraadi at the lowest level, pieces in a frame 155 of 150: known since 19 Dec (154 last night), from #2363's prop cells and Tartu's new look. A weak computer really gets the plain page there (139).
- The Biķernieki drives (18 figures) were not measured: Riga's city map came to main at 05:33 Tallinn (#2479), after this run's commit, so the hidden page had no ground to load. Driven alone on main 19f7ce7c at 06:34 to 06:39 Tallinn, both inside in every figure read (limits in brackets): a computer 0 times busy over 25 ms (8), longest 14 ms (100), 1 megapixel sent (18), at most 0.52 in a frame (2), 0 page errors; a phone 1 time over 25 ms (8), 1 over 33 (4), longest 42 ms (100), 4 megapixels (8), at most 0.52 in a frame, 0 page errors. The count of building work queued twice was not read in these two.
- Boards: Tartu the same 7 Majoraadi records with no drive stored; Tallinn a leftover Tapa lap from before practice mode, and the lap clock's leeway nearly used by ordinary laps; Pärnu and Rapla nothing stands out.

Against the 24 Dec 2026 run: phone total at DRIVE 384 -> 320, through the centre 514 -> 473, at the Raadi stage 342 -> 318. Grew by over 10 %:
- lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands) 313 -> 485
- lowest graphics level along the Raadi stage: triangles in a frame (thousands) 206 -> 259
- top graphics level in the Pirita lap's woods (Tallinn), the heaviest of three views: pieces drawn in a frame 169 -> 197
- lap drive round the race track: times the game was busy for over 25 ms 2 -> 6
- lap drive: frames whose game code took over 16.7 ms, not judged 2 -> 6
- lap drive: game code in a frame, the longest (ms), not judged 20 -> 25
- stage drive: longest the game was busy without a break (ms) 13 -> 21
- stage drive: times the game was busy for over 16 ms, not judged 0 -> 2
- Pirita lap drive: frames that sent over 1.1 megapixels of pictures 0 -> 1
- Pirita lap drive as a phone: times the game was busy for over 25 ms 2 -> 3
- Pirita lap drive as a phone: frames whose game code took over 33 ms 0 -> 1
- Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged 4 -> 7
- velodrome drive, five laps (Tallinn): frames whose game code took over 33 ms 0 -> 1
- velodrome drive as a phone: longest the game was busy without a break (ms) 10 -> 15
- Audru rallycross drive as a phone: times the game was busy for over 25 ms 0 -> 1
- Audru rallycross drive as a phone: longest the game was busy without a break (ms) 13 -> 27
- Audru rallycross drive as a phone: times the game was busy for over 16 ms, not judged 0 -> 2
- drag strip drive as a phone: times the game was busy for over 25 ms 0 -> 1
- drag strip drive as a phone: times the game was busy for over 33 ms 0 -> 1
- drag strip drive as a phone: longest the game was busy without a break (ms) 19 -> 51
- drag strip drive as a phone: frames whose game code took over 33 ms 0 -> 1
- drag strip drive as a phone: times the game was busy for over 16 ms, not judged 1 -> 2
- Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla): longest the game was busy without a break (ms) 10 -> 13
- Ahvenisto circuit drive as a phone: longest the game was busy without a break (ms) 14 -> 16
- Ahvenisto circuit drive as a phone: pictures sent to the graphics card (megapixels) 2 -> 4
- Mai and Papiniidu drive as a phone: times the game was busy for over 25 ms 0 -> 1
- Mai and Papiniidu drive as a phone: longest the game was busy without a break (ms) 21 -> 29
- Mai and Papiniidu drive as a phone: times the game was busy for over 16 ms, not judged 1 -> 3
- Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged 3 -> 5
- Tallinn map spots: the longest frame under GETTING READY (ms), not judged 85 -> 98
- Tallinn map spots: the longest GETTING READY after a jump (s), not judged 8.6 -> 10.3
- the big map dragged (Tallinn, phone, processor x4): the map's own work per frame (ms) 18.5 -> 22.5
- the big map dragged: the longest frame (ms) 150 -> 167
- 60 players online: times the online code kept the page busy for over 5 ms in 40 s 2 -> 7
- 60 players online: the online code's most in one stretch (ms) 5.5 -> 6.9
- a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s 3 -> 4
- 30 cars arriving at Rapla: times the online code kept the page busy for over 5 ms in 50 s 15 -> 22
- 30 cars arriving at Rapla: times the game was busy for over 25 ms, not judged 15 -> 30
- a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged 6 -> 27
- a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged 1 -> 2

New figures since then:
- iPhone on a 2.3 km jump off the ERM's roof: the most on the way, workers and garbage included: 492 (budget 700)
- iPhone landed from that jump: total, workers included: 357 (budget 480)
- iPhone on that jump: a car worker there in the air (s): 0 (budget 3)
- laptop drive, an office laptop through the centre: times the game was busy for over 33 ms: 2394 (budget 180)
- laptop drive: times the game was busy for over 50 ms: 398 (budget 14)
- laptop drive: longest the game was busy without a break (ms): 139 (budget 140)
- laptop drive: game code per frame, 95th percentile (ms): 58.5 (budget 42)
- laptop drive: gaps between frames over 0.1 s: 18 (budget 6)
- laptop drive: page errors: 0 (budget 0)
- laptop drive: building work queued twice: 0 (budget 0)
- laptop drive: game code in the middle one of the frames (ms), not judged: 40.1 (budget not judged)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): times the game was busy for over 25 ms: 1 (budget 8)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): times the game was busy for over 33 ms: 0 (budget 4)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): longest the game was busy without a break (ms): 25 (budget 100)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): frames whose game code took over 33 ms: 0 (budget 2)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): pictures sent to the graphics card (megapixels): 10 (budget 12)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): most megapixels of pictures sent in one frame: 1.05 (budget 2)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): page errors: 0 (budget 0)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): building work queued twice: 0 (budget 0)
- Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1): times the game was busy for over 16 ms, not judged: 3 (budget not judged)
- Helsinki Thunder circuit drive as a phone: times the game was busy for over 25 ms: 0 (budget 8)
- Helsinki Thunder circuit drive as a phone: times the game was busy for over 33 ms: 0 (budget 4)
- Helsinki Thunder circuit drive as a phone: longest the game was busy without a break (ms): 22 (budget 100)
- Helsinki Thunder circuit drive as a phone: frames whose game code took over 33 ms: 0 (budget 2)
- Helsinki Thunder circuit drive as a phone: pictures sent to the graphics card (megapixels): 5 (budget 18)
- Helsinki Thunder circuit drive as a phone: frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Helsinki Thunder circuit drive as a phone: most megapixels of pictures sent in one frame: 0.52 (budget 2)
- Helsinki Thunder circuit drive as a phone: page errors: 0 (budget 0)
- Helsinki Thunder circuit drive as a phone: building work queued twice: 0 (budget 0)
- Helsinki Thunder circuit drive as a phone: times the game was busy for over 16 ms, not judged: 2 (budget not judged)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): times the game was busy for over 25 ms: null (budget 8)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): times the game was busy for over 33 ms: null (budget 4)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): longest the game was busy without a break (ms): null (budget 100)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): frames whose game code took over 33 ms: null (budget 2)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): pictures sent to the graphics card (megapixels): null (budget 12)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): frames that sent over 1.1 megapixels of pictures: null (budget 10)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): most megapixels of pictures sent in one frame: null (budget 2)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): page errors: null (budget 0)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): building work queued twice: null (budget 0)
- Biķernieki circuit drive, a lap (Riga, ?riga=1): times the game was busy for over 16 ms, not judged: null (budget not judged)
- Biķernieki circuit drive as a phone: times the game was busy for over 25 ms: null (budget 8)
- Biķernieki circuit drive as a phone: times the game was busy for over 33 ms: null (budget 4)
- Biķernieki circuit drive as a phone: longest the game was busy without a break (ms): null (budget 100)
- Biķernieki circuit drive as a phone: frames whose game code took over 33 ms: null (budget 2)
- Biķernieki circuit drive as a phone: pictures sent to the graphics card (megapixels): null (budget 18)
- Biķernieki circuit drive as a phone: frames that sent over 1.1 megapixels of pictures: null (budget 10)
- Biķernieki circuit drive as a phone: most megapixels of pictures sent in one frame: null (budget 2)
- Biķernieki circuit drive as a phone: page errors: null (budget 0)
- Biķernieki circuit drive as a phone: building work queued twice: null (budget 0)
- Biķernieki circuit drive as a phone: times the game was busy for over 16 ms, not judged: null (budget not judged)
- Tapa autocross drive, a lap (on Tallinn's map): times the game was busy for over 25 ms: 0 (budget 8)
- Tapa autocross drive, a lap (on Tallinn's map): times the game was busy for over 33 ms: 0 (budget 4)
- Tapa autocross drive, a lap (on Tallinn's map): longest the game was busy without a break (ms): 10 (budget 100)
- Tapa autocross drive, a lap (on Tallinn's map): frames whose game code took over 33 ms: 0 (budget 2)
- Tapa autocross drive, a lap (on Tallinn's map): pictures sent to the graphics card (megapixels): 0 (budget 12)
- Tapa autocross drive, a lap (on Tallinn's map): frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Tapa autocross drive, a lap (on Tallinn's map): most megapixels of pictures sent in one frame: 0 (budget 2)
- Tapa autocross drive, a lap (on Tallinn's map): page errors: 0 (budget 0)
- Tapa autocross drive, a lap (on Tallinn's map): building work queued twice: 0 (budget 0)
- Tapa autocross drive, a lap (on Tallinn's map): times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): times the game was busy for over 25 ms: 0 (budget 8)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): times the game was busy for over 33 ms: 0 (budget 4)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): longest the game was busy without a break (ms): 8 (budget 100)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): frames whose game code took over 33 ms: 0 (budget 2)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): pictures sent to the graphics card (megapixels): 0 (budget 12)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): most megapixels of pictures sent in one frame: 0 (budget 2)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): page errors: 0 (budget 0)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): building work queued twice: 0 (budget 0)
- Vantaa kart track drive, a lap (on Helsinki's map, ?fin=1): times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- Vantaa kart track drive as a phone: times the game was busy for over 25 ms: 0 (budget 8)
- Vantaa kart track drive as a phone: times the game was busy for over 33 ms: 0 (budget 4)
- Vantaa kart track drive as a phone: longest the game was busy without a break (ms): 15 (budget 100)
- Vantaa kart track drive as a phone: frames whose game code took over 33 ms: 0 (budget 2)
- Vantaa kart track drive as a phone: pictures sent to the graphics card (megapixels): 0 (budget 18)
- Vantaa kart track drive as a phone: frames that sent over 1.1 megapixels of pictures: 0 (budget 10)
- Vantaa kart track drive as a phone: most megapixels of pictures sent in one frame: 0 (budget 2)
- Vantaa kart track drive as a phone: page errors: 0 (budget 0)
- Vantaa kart track drive as a phone: building work queued twice: 0 (budget 0)
- Vantaa kart track drive as a phone: times the game was busy for over 16 ms, not judged: 0 (budget not judged)
- a lap of Rapla's kart track, the most times one function was thrown out of compiled code (boxPart): 7 (budget 40)

Boards:
- BOARDS (Tartu): 36 records (29 drives judged against their car), 13105 laps' split times compared. 7 worth a look:
- raadi audi200 1:46.74 SCHUMACHER: on the board with no drive stored
- raadi bz4x 1:48.02 063CCC: on the board with no drive stored
- raadi crv 1:51.25 SCHUMACHER: on the board with no drive stored
- raadi enyaq 1:46.90 063CCC: on the board with no drive stored
- raadi mazda6 1:52.52 SCHUMACHER: on the board with no drive stored
- raadi passat 1:52.67 SCHUMACHER: on the board with no drive stored
- raadi rav4 1:50.29 SCHUMACHER: on the board with no drive stored
- BOARDS (Tallinn): 37 records (37 drives judged against their car), 6949 laps' split times compared. Terrace board: 20 names, best 0:05.55 SynthLagoon (rocket). 2 worth a look:
- rx impreza 1:11.88 Johnson: THE LAP DOES NOT HOLD by the rallycross's rules (not from the line)
- BOARDS (Pärnu): 36 records (36 drives judged against their car), 3866 laps' split times compared. Nothing stands out.
- BOARDS (Rapla): 36 records (36 drives judged against their car), 2978 laps' split times compared. Nothing stands out.

Commits merged in the 24 h before the run:
- 1297bde3 Bridges in the new cities: streets run smoothly on and off, nothing of a bridge's top on the road below (#2478)
- ce6b4727 A city's water and far ground behind the haze are not asked after each frame (#2477)
- 88323c0d The tarmac's shine without its largest dark spots (#2476)
- 0bc945f9 Merge pull request #2475 from mart1nse/claude/project-thread-e6pv1i
- 9a05a2d7 The SKY button clear of the race votes and the lap timer on phones; a map square's strips stamped in a third of the time
- a7c029ff Merge pull request #2474 from mart1nse/claude/project-thread-e6pv1i
- e8be3b13 Merge remote-tracking branch 'origin/main' into claude/project-thread-e6pv1i
- eadab9b2 The new look's far trees: one piece a map square whatever their kinds
- 10f09163 The tarmac's shine lies on its stones (#2473)
- f489a4ce Merge pull request #2472 from mart1nse/claude/project-thread-e6pv1i
- b683ea4a Ahvenisto's sky after Martin's sliders: pale scraps for the dark ones, less green on the ground, no lens clouds anywhere
- 7c7b9a00 Merge pull request #2471 from mart1nse/claude/project-thread-86ajie
- 766f2806 Car people's places: what is where written down, the test's car meets Keimola's tower head on
- 54fe8644 The parked cars' files after the merge
- d94b5412 Merge remote-tracking branch 'origin/main' into claude/project-thread-86ajie
- 7dc52ebd Car people's places: fourteen stars on the maps, two drift pads, tests and routes past them, softer puddles and lights
- ce35e702 Merge pull request #2470 from mart1nse/claude/project-thread-e6pv1i
- 29c27eb1 Merge remote-tracking branch 'origin/main' into claude/project-thread-e6pv1i
- c2fa9ac8 The longest steps the performance drives found are split or painted behind the bar
- d6a577b5 Merge pull request #2468 from mart1nse/claude/project-thread-0g4mkt
- fd961c01 Helsinki, Vantaa and Hämeenlinna: 14 places of the tuner and drift scene
- 74348dbf Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- a7079520 Merge pull request #2469 from mart1nse/claude/project-thread-e6pv1i
- c7e6d785 Finland: 13 tuned cars that stand parked, and the pieces tuner and drift places are made of
- 181faca6 Merge remote-tracking branch 'origin/main' into claude/project-thread-e6pv1i
- c150ad56 The rays switched on or off are so at once, not over the frames
- a6469ff7 The sun rays' light kept over the frames: it no longer blinks along the leaves
- c0e1e9b1 Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- 8dd05575 Merge pull request #2467 from mart1nse/claude/project-thread-jsxeox
- 13be823e The test hook's list is a function's own, so the main file's start-up code is 55 KB again
- 6661e99b Merge remote-tracking branch 'origin/main' into claude/project-thread-jsxeox
- 5c1f3ead Merge remote-tracking branch 'origin/main' into HEAD
- cdf952c7 The mirrors wait for a frame with room before they draw the scene again
- ae84b007 Merge pull request #2466 from mart1nse/claude/project-thread-e6pv1i
- f0bfad78 Finland: no dots round the sun's flecks on a car's paint, the SKY button beside the map
- 821ce239 Biķernieki: its painted lines go to the card ahead of their first drawing
- d865abed Biķernieki: how the walls' ground is evened, in the notes
- 080c140a Biķernieki: straight wall tops, finer creeper, tar seams that wander
- ad3e57fa Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- a801a13b Office laptops: the start-up lines of a small chip gathered in one function; the pieces test looks at Tallinn too
- e0e1c00b Merge remote-tracking branch 'origin/main' into claude/project-thread-jsxeox
- 434ce1d1 Biķernieki: the survey's new keys in its notes
- 859aa966 Merge pull request #2465 from mart1nse/claude/project-thread-e6pv1i
- 50be3ae6 Merge remote-tracking branch 'origin/main' into claude/project-thread-jsxeox
- a4115038 Biķernieki: the driver's-eye pictures held against both recordings, 105 differences gone through
- d9de6208 Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- 81625d75 Merge remote-tracking branch 'origin/main' into claude/project-thread-e6pv1i
- 9ac0b5f5 The sun's rays made anew for Finland's cities and Riga: one sun, one picture of the crowns, light through their gaps
- 6161bc27 Merge pull request #2464 from mart1nse/claude/project-thread-86ajie
- f2e7fd90 A stop caused by building is told with the picture it made late, and three old tests brought up to date
- 12be082d The phone memory check drives any route it is told
- f5301eac Merge remote-tracking branch 'origin/main' into claude/project-thread-jsxeox
- 4f5804e0 Bikernieki: the ground behind the tunnels' portals level under the wall and the fence, the paths down to them free of trees
- 04b8268f Merge remote-tracking branch 'origin/main' into HEAD
- 223fdb3b The old fuel pumps are square cabinets with a lit crown: their round globes read as people from afar
- 59a3eaec Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- 70aa4573 The laptop's test page is that laptop's page, and two old tests brought up to date
- 3e0a9bed Tartu: real paint, fences, hedges, kerbs and garden plants on the whole map, villages too (#2463)
- 8fb1e5db The car culture places: what is still going on and what is history, checked
- 749b2d3a Merge remote-tracking branch 'origin/main' into HEAD
- 0dc60a98 Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- c4c7190d An office laptop's drive in the nightly check, and the parked cars' whole forms in the queue (office laptops, part 11)
- 07770fff Notes for the places where car people meet
- d4ceea8e Hämeenlinna: the map's edge goes round the Vanaja works, which stood past it
- 912d5b48 Biķernieki: all four walkers' tunnels under the track, eight portals
- 67b924c8 Merge remote-tracking branch 'origin/main' into claude/project-thread-jsxeox
- eb6c6c38 Biķernieki circuit in Riga, behind ?riga=1 (#2462)
- 813846c5 Map stars with pictures, test drives and docs for the places where car people meet
- 76cc1cd6 Office laptops, part 10: pictures read less finely along a slant on small graphics chips
- ad83ff3b Biķernieki: the tunnels' dark right behind their portals, no bank over a wing
- 37acd058 Biķernieki: the tunnel mouths a step further out, the fence over them level
- 355f24b7 Biķernieki: the two walkers' tunnels under the track, their mouths and the ground there
- 2697d72f Finland's car culture: 23 dressed places, 17 parked legends, cars of Hämeenlinna's own car parks (work in progress)
- 52d9c144 The longest building steps cut up or made cheaper (office laptops, part 9)
- f65f0d89 A frame's building after its picture (office laptops, part 8)
- f14d34c8 Biķernieki: the last models mended after their check, bare panels as high as measured
- 7398b9e2 Biķernieki: the survey's second check taken in, the lake keeps its bed, walls off the course by their own places
- e4d3201e Biķernieki: kerbs cast block by block and going on into one another, walls as high as the survey has them, hedges, long grass and single trees, a script for after a city bake
- 047c2b6f Biķernieki racing track in Riga, hidden behind ?riga=1: course, ground, walls, stands, forest, limits (work in progress)
- 7b939569 The first start weighed on the graphics card, and /stats by the kind of graphics chip (office laptops, part 7)
- 542c034b A weak computer's map squares painted in the background worker too (office laptops, part 6)
- ec4db96a A sharper picture on a computer's low rungs for nothing (office laptops, part 5)
- cb5b0074 A laptop whose screen can be touched is a computer, not a tablet (office laptops, part 4)
- 15e6b19f Merge remote-tracking branch 'origin/main' into claude/project-thread-0g4mkt
- 5317c7ad A battery-saving browser told from a slow laptop, and a careful first minute (office laptops, part 3)
- 49e0a6eb A laptop's graphics chip known by its name, and a lighter ground for small ones (office laptops, part 2)
- f7efd363 Fewer pieces and less preparing a frame, the same picture (office laptops, part 1)
- aae1b917 Merge pull request #2461 from mart1nse/claude/project-thread-lckquj
- 5f0cb7f3 Merge remote-tracking branch 'origin/main' into claude/project-thread-lckquj
- bca9292f CLAUDE.md: the towers' mirroring glass and the junction's houses
- b8701e28 Helsinki Thunder: straight barriers, the ground beside the lap, Suvilahti's houses (#2459)
- b3506722 FRAME RATE AUTO prefers 60 a second on computers (#2460)
- 6851c1a8 Painted fronts: a big wall's panes found in steps and in a third of the time
- f0e796a6 Merge pull request #2458 from mart1nse/claude/project-thread-e6pv1i
- 072c304e Merge remote-tracking branch 'origin/main' into claude/project-thread-lckquj
- a987bb4c Tartu maantee: Stockmann's corner whole, the map's own signs off the new fronts, the glass never black
- 6956ba1c Tallinn: the city end of Tartu maantee, its towers in glass that mirrors
- 9c44a63d Merge main (Riga's switch); Riga keeps the whole new sky, its look comes by newlook.js
- 444f0f53 The new trees and clouds in Estonia's cities, behind ?fin=1
- 138a6e96 Riga's switch: a seventh city, of a new country, behind ?riga=1 (map follows) (#2457)
- 696c4061 More detail round Helsinki's central station (behind ?fin=1) (#2451)
- ad3c72b8 Merge pull request #2456 from mart1nse/claude/project-thread-e6pv1i
- 7b5f5455 The start on an older iPhone holds a third less: parked cars from files, smaller pictures, others' cars later (#2455)
- 5e9b53d7 Aurora a touch lighter at Ahvenisto, the northern lights as they were (behind ?fin=1)
- 9da3a6de Merge pull request #2454 from mart1nse/claude/project-thread-5uxd0x
- b3079910 Merge remote-tracking branch 'origin/main' into claude/project-thread-5uxd0x
- 4dd5a367 Calmer streets and smaller stones in some of the tarmac (#2453)
- 7f94d273 Merge pull request #2452 from mart1nse/claude/project-thread-e6pv1i
- 37d4dc7f A car's shade no longer stays on the road in steps at speed
- 8d8aade8 Aurora is the sky Ahvenisto opens with, with more long thin cloud (behind ?fin=1)
- 855a206d Helsinki Thunder: Anderson's boards in place of Warsteiner's, with their link (#2450)
- 3f9ab73d Merge pull request #2449 from mart1nse/claude/project-thread-e6pv1i
- 39673cf8 Merge remote-tracking branch 'origin/main' into claude/project-thread-e6pv1i
- 572042ec Merge remote-tracking branch 'origin/main' into claude/project-thread-e6pv1i
- 83e6788c Trees with their boughs showing, and more sun through them (Finland, behind ?fin=1)
- 35b067b5 Helsinki Thunder: houses, street things and tarmac after 69 street pictures (hidden, ?fin=1) (#2448)
- c9021cbb Tarmac of small sharp stones, and streets of different years, in every city (#2447)
- ba67902e Great clouds in Finland's new sky: storm, supercell, lenses, waves, roll, jellyfish, mares' tails, mother of pearl (behind ?fin=1) (#2446)
- 8e58a8fd An iPhone's memory on the long ERM jump: 732 to 456 MB in the middle of the flight (#2445)
- d66b3cc1 Tarmac: mended patches lie along the street, fewer, smaller and fainter (#2444)
- 237b0824 The old sky's colours back in Finland's new sky, and six skies of their own (behind ?fin=1) (#2443)
- 0274d924 Helsinki: no grass on the bridges, each one whole slab; the Crown Bridges (#2442)
- 36d1823f Ahvenisto's bridge stands on open ground, its slanted legs to be seen; no tyres on the road under it (#2441)
- 03f4c313 The orange train at Tapa's platform again in Blender, after three photographs (#2440)
- 928d4cbe Rõngu: the Vahe tn 8 house's walls clean and even (#2439)
- 57ac468e Helsinki: railways, platforms, trains and trams (hidden behind fin=1) (#2438)
- 8aad292d Helsinki: stadium, Linnanmäki, Oodi, Kiasma, Finlandia Hall, Stockmann and more, and ten stars on the map (hidden) (#2437)
- 1fb6fd87 Helsinki: Market Square, Parliament, Kallio church, the ferries and where car people meet (hidden, ?fin=1) (#2436)
- e27417d1 Helsinki: quay walls along the built shore (hidden, ?fin=1) (#2433)
- accbf218 Helsinki Thunder: the far side's walls stand on the ground (hidden, ?fin=1) (#2434)
- da8f2fc6 Rõngu: the school with its painted workshop, the sports field, Pargi tn 15; the church's new roof (#2432)
- 38305fd9 Helsinki: Uspenski cathedral, lawns under the parks' trees, plastered fronts (hidden, ?fin=1) (#2431)
- 0951c635 Vantaa kart track: a timed lap with a drift score on Helsinki's map (hidden, ?fin=1) (#2430)
- 7071afd8 Tapa: roofs from the laser, more houses' own windows and colours, generic vehicles on the big yards (#2415)
- c26f01bc Helsinki: Senate Square and the Central Station in Blender (hidden, ?fin=1) (#2424)
- ba0155ce Rõngu: Viljandi mnt in Blender (pharmacy, fire station, yellow house, SAPA's yard) (#2429)
- f7fcc2e3 Old look: the pavement slab at Jakobi and Lai is off the road (#2428)
- a86c87a8 New look for Finland: real clouds, real trees, sun through the leaves (hidden, ?fin=1) (#2426)
- 4641ffa3 Helsinki Thunder 1997: the street circuit as a timed lap (hidden, ?fin=1) (#2427)
- 2eae8b11 Tallinn's new look and Tapa live for everyone (#2425)
- ba0a3df9 Tartu's new look and Rõngu live for everyone (#2423)
- c20c0104 Helsinki's base map: 98,000 houses, kerbs, greenery, street furniture and shops (hidden, ?fin=1) (#2422)
- 60022ff8 Rõngu: the junction and the park: kerbed islands in Blender, lamps and signs at the laser's own posts, the monument, roses (#2421)

