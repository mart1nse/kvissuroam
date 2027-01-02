// Memory and freeze-frame budget check: node tools/perf-budget.cjs [--force] [--json out.json] [--port 5197]
//
// It takes about eleven minutes, so it does not run after every merge: when any thread (or the nightly
// run) ran it less than 2 hours ago, it prints that result and stops (Martin, 20 Nov 2026). --force
// runs it anyway: when Martin asks, or for a change that is likely to weigh (new painted streets, car
// models, many objects, anything built while driving). The last run is kept in the project's shared
// folder (perf/last-run.json); a skipped run with --json writes that last run's figures there.
//
// Starts the game (vite) and measures it in headless Chromium. Each part is there because of something
// that went wrong for a player; when a new kind of trouble turns up, add a part that would have caught it.
//   phone memory (iPhone 13 emulation: light mode, small pictures): at the menu, the peak in the first 5 s
//            after DRIVE (garbage not yet collected included), 15 s after DRIVE, after three car changes and
//            back to the first car, and the peak during a map jump to Kvissentali: live canvases, textures and buffers on the
//            graphics card, JS heap.
//            Why: an iPhone 13 reloads the page when it runs out of memory (Martin's son's phone, 20 Nov
//            2026, after one morning of new hand-painted streets; again 1-2 s after DRIVE while parked car
//            models were being built).
//            Then 2 km through the centre in hops, and what the phone holds at the end: a phone that
//            starts fine and reloads some minutes into a drive (21 Nov 2026). That day's cause was the
//            saved graphics cap of the crash guard, dropped by an update: tools/quality-test.mjs is run
//            here too, and a failing test in it is over budget.
//            And a fresh page at the Raadi rally stage (?raadi=1): in along Narva mnt as the stage builds itself and
//            along the whole stage in hops, what the phone holds at the end and the card's peak (Martin, 24 Nov
//            2026: what the stage weighs on a phone before it leaves its flag).
//            And a fresh page in Tallinn (?city=tallinn): DRIVE, then 2 km of hops through its old town, held to Tartu's
//            figures of 1 Dec 2026 or lower (Martin, before Tallinn opens to everyone).
//            And a fresh page in Pärnu (?audru=1&city=parnu, tools/prn-phone-memory.cjs part=check): DRIVE at the Audru
//            circuit, hops round its lap and round the rallycross, then 2.1 km of hops on through the town's centre
//            south of the bridge, all on one page (Martin, 9 Dec 2026, after that day's tests of Pärnu read fine by
//            hand: "yes add"). What the phone holds after each and the card's peaks.
//            And a fresh page each in Helsinki, Hämeenlinna and Riga (the same tool, part=centre): DRIVE at the circuit, then 1
//            to 2 km of hops through the centre (Martin, 29 Dec 2026: "yes add memory in all citties").
//            And an iPhone on a timed lap (tools/phone-lap-memory.cjs, about 7 minutes): a fresh page at Tallinn's
//            Pirita-Kose lap and one at Pärnu's Audru circuit, DRIVE, then the car round the lap from before the line so
//            that the game times it, and what the phone holds after the lap and the most on the way (Martin, 9 Dec
//            2026: his son's iPhone 13 reloaded the page "when going on the racetrack", both tracks; the passes above
//            hop the car round with no lap running, so what the game keeps only while somebody laps was never measured).
//            Tartu's Toomemägi lap the same since 10 Dec 2026 (the same iPhone reloading there: the lap folds round the
//            centre, so the pictures, ground and map it passes all stayed; 930 to 970 MB after a lap, 840 since).
//            And an iPhone put across town and back (tools/phone-jump-memory.cjs, about 6 minutes): through Tartu's
//            centre, a map jump out to the ERM, about it, H back to the centre and on, one page (Martin, 11 Dec 2026:
//            "I think it was in ERM and then respawned in city center and it crashed"). The most on the way and what
//            it holds back in the centre.
//            And an iPhone on a 2.3 km jump off the ERM's roof (tools/phone-flight-memory.cjs, a minute and a half): a real
//            jump's path at its own pace, the page's workers counted too (Martin, 24 Dec 2026: an iPhone 13 gone "during the
//            air phase (or landing) of the erm jump. with the bumps"). The most on the way, what it holds once landed, and
//            for how long a car worker was there in the air (none should be: it was a third of all such a page held).
//   test drive (tools/freeze-profile.cjs, once as a desktop and once as a phone): 4.5 km through the
//            centre at 48 m/s. Judged: the stretches in which the page itself was busy without a break
//            (how many over 0.1 s, the longest, the time in those over 50 ms), the gaps between frames
//            over 0.1 s, the game code's time per frame, page errors. The longest gap between frames is
//            shown and not judged: without a graphics card the software drawing process now and then
//            stalls for 0.2 to 0.5 s while the page sits idle (about one drive in four).
//            Why: freeze frames while driving (Martin's Xiaomi, 20 Nov 2026: smooth at 60 to 120 FPS and
//            then standing still for 0.1 to 1 s): places, painted house fronts and map squares built in one
//            go as the car came near. Before the fix (PR #372) the game was busy for over 0.1 s 12 times
//            on this drive, the longest 379 ms; after it, not once (longest about 70 ms).
//   an ordinary office laptop through the centre (the same drive, `laptop` in tools/freeze-profile.cjs): four cores and the
//            small graphics chip inside them (Intel UHD 620, as in a ThinkPad T480 or a Dell Latitude 7490), the processor
//            slowed to one laptop's pace, 30 frames a second, GRAPHICS MEDIUM, every frame made ready piece by piece as in play and
//            only the card's own drawing left out. Judged: how often the page was busy for over 33 ms without a break (at 30 frames a
//            second a picture that comes late) and for over 50, the longest, the game's own time a frame, the gaps over 0.1 s.
//            Why: Martin, 24 Dec 2026: "A lot of people have regular work laptops. they might be older t440s lenovo even up to
//            newer dells and HP's ... smooth playing is nr 1 priority". The other drives leave out the preparing of a frame,
//            which is three quarters of what such a laptop's processor does, so nothing here saw what one more piece costs it.
//            One laptop's pace, whatever the machine under the check does (25 Dec 2026): 2.5 times slower than a machine that is itself
//            up to twice as slow from one hour to the next had the same game over 33 ms 128 and 1,696 times within an hour. A fixed piece
//            of work in a browser of its own says how much slower the page has to be made (tools/pace.cjs, where the pace is written
//            down). With any figure over its limit it is driven once more at the end of the check, and a figure is over when it is over
//            both times (a neighbour's burst does not come twice, a slower game does: tools/pace-test.cjs). A drive in which the machine
//            was too slow for that laptop even with nothing slowed can never say over by itself; if both were, the figures are
//            shown, not judged, and the printout, the last-run note and the figures' names say so.
//   a lap of the race track (the same test drive, as a desktop, along the track's own line): the short
//            hitches. Judged: the stretches in which the page was busy for over 25 and over 33 ms, the longest,
//            the frames whose game code took over 33 ms, the megapixels of house fronts painted on the way,
//            and what went to the graphics card: megapixels of pictures in all, the frames that sent over
//            1.1 megapixels, the most in one frame.
//            Why: on a MacBook Pro M3 the lap had been "totally smooth" and after a night of new house fronts
//            along the track came "ever so slight microfreezes", as coming down Vanemuise (Martin, 22 Nov
//            2026). Nothing in the centre drive's figures had moved: they count stops of 0.1 s. The lap sent
//            a quarter more picture to the card than the day before (123 to 154 megapixels, the fronts' pages
//            a megapixel each, a map square's three pictures in one frame) and painted half again as many
//            walls. A fast computer is about twice as fast as this check's, so 25 ms here is a late frame there.
//   a run of the Raadi rally stage (?raadi=1, as a desktop: tools/freeze-profile.cjs route=stage): in along Narva
//            mnt from 740 m out while the stage builds itself (its bales, barriers, tape, start kit, wheel tracks,
//            the park's stones), the start clock, and the whole 1.73 km from the line past the finish. Judged as
//            the lap: the busy stretches over 25 and 33 ms, the longest, the frames over 33 ms, what went to the
//            graphics card; and that the stage counted the run as finished (a run it cancels on the way is not
//            the whole stage measured: then the drive needs to follow the stage's new rules).
//            Why: the stage is driven flat out, one try after another, and a hitch there costs a time (Martin,
//            23 Nov 2026: "add raadi to the nightly check too").
//   the other tracks (tools/freeze-profile.cjs routes velo, lap with ?audru=1&city=parnu, prnrx and drag; TRACK_DRIVES):
//            five laps of the Pirita velodrome (a race), a lap of the Audru circuit, a lap of the Audru rallycross and the
//            Ülenurme drag strip there and back, each as a desktop and as a phone at about its racing speed. Judged as
//            the lap: the busy stretches over 25 and 33 ms, the longest, the frames over 33 ms, what went to the card.
//            And the rallycross hotlapped as the Audru circuit is (pirita-audit.cjs lap=rx, see below).
//            Rapla's kart track (the fourth city, behind ?rapla=1) joined on 12 Dec 2026, driven and hotlapped
//            the same way (lap with ?rapla=1&city=rapla, pirita-audit.cjs lap=rapla).
//            And a drive through Mai and Papiniidu in Pärnu (route prnmai), as a phone alone: the blocks of flats with
//            every house a recipe, their balconies, fences and plants near the car, which no track passes (the tenth of
//            ten ideas after Pärnu's optimization; Martin, 23 Dec 2026: "Do 1 2 3 4 5 6 7 8 10").
//            And the centres of Helsinki, Hämeenlinna and Riga (routes helcity, hmltown, rigacity), as a phone alone too
//            (Martin, 29 Dec 2026: "yes add memory in all citties and driving thourhg the new towns, but do not go overboard").
//            Why: Martin, 10 Dec 2026, "add the hitch check to all the tracks that don't have it as nightly": only
//            Toomemägi, the Raadi stage and Pirita-Kose were driven for hitches.
//   an old computer (light mode, the extra low setup, GRAPHICS LOW): the pieces drawn and the triangles in
//            one frame at the Riia and Turu junction.
//            Why: a ThinkPad T440s and a 2019 MacBook Air (two processor cores, Intel graphics) ran at 10
//            to 18 FPS on the lowest level (Martin, 21 Nov 2026). The lowest level then drew 461 pieces
//            and 957 thousand triangles at this junction; with the extra low level 383 and 577 thousand
//            (this check's own view of it reads 386 and 634). New things
//            must not make the lowest level heavier again (far-away things, things without a simple far
//            form, shadows that ignore the level).
//            The same along the Raadi stage (three views, the heaviest counts), and there also at a desktop's top
//            level: the open park shows much of the map's ground at once (Martin, 24 Nov 2026).
//   many players online (tools/crowd-hitch.cjs, as a desktop, drawing off): 60 made-up players, a pack around our
//            standing car and the rest round the lap, positions in bundles ten times a second as the server sends
//            them, someone coming or going every 4 s, changing car, stepping into the garage, a race vote filling up,
//            the pack sliding now and then; 40 s with a CPU profile. Judged: how often the online code (the player
//            list, the other cars, their sounds and tyre marks) kept the page busy for over 5 ms in one go, and its most.
//            Why: with 55 to 78 online the picture hitched now and then on a fast desktop (Martin, 24 Nov 2026: 59
//            FPS, late frames 1 in 2 s, longest 67 ms). The player list was made anew, sixty rows, whenever anybody
//            came, went, changed car or voted, and read back at once: 5 to 15 ms each time, 56 times in 40 s.
//            Then 30 s of a race of 30 under way with us in it (Martin, 24 Nov: "almost 30 in the race"): each kind of
//            car's see-through ghost shaders were made ready in one go when it first came close, 13 to 30 ms.
//            The "online code" counts src/race/racemode.js (the live race list) too.
//   new kinds of car in a crowd (tools/crowd-hitch.cjs kinds=1 dry, as a desktop, 60 online): everybody starts in
//            one kind of car, and every 4 s a driver of the pack around us changes to a kind not met before; 40 s.
//            Everything is made ready and sent to the graphics card as in play, only the draw calls do nothing (so
//            the frames come 60 a second without a card). Judged: the frames that sent over 3 MB of model buffers.
//            Why: Martin, 25 Nov 2026, 85 to 95 online on a fast desktop: stutters now and then that the frame times
//            on his screen did not show. A kind of car's whole model (4 to 6 MB with a scanned body) went to the
//            card in the frame that first drew such a car, each kind once, whenever one first came near.
//   30 cars arriving at Rapla's KART (tools/crowd-hitch.cjs arrive=1 draw dry, as a desktop at the top level): alone on the
//            grid at first, then 30 drivers of every kind of car come onto it a second apart, and three seconds after the
//            last their race starts, us in it; 50 s. Judged: shader programs made meanwhile (0), the frames that sent over
//            3 MB of model, and the online code's times over 5 ms and its most in one go (run again when over, the lower
//            counts, as the race of 30). Why: a group of friends on the track at once is how a race at Rapla begins, and
//            most of the long freezes on /stats there had others online (Martin, 23 Dec 2026, his pick of ten ideas). Its first
//            runs found the race list: 21 ms in one go as the grid formed, 4 since.
//   shaders the iPhone way (tools/crowd-hitch.cjs, as a phone, drawing on, 60 online): the menu's warm-up frames,
//            DRIVE, 25 s standing where the game puts the car, with a graphics driver made to behave like an iPhone's:
//            no KHR_parallel_shader_compile, and the first question about each new shader program waits 150 ms for it
//            to be built. Judged: how many programs were first used inside the drawing of a frame after DRIVE (each a
//            wait there), and the most in one frame. Why: on 24 Nov 2026 /stats showed 41 in 100 phone drivers with a
//            freeze of 1 s or more, 172 of 235 of them drawing new shaders, 80% iPhones, mostly at the busy start in
//            the first minutes (src/stats.js freeze()). Before the fix 9 programs, 4 in one frame (the start boards);
//            after it 2, never two in one frame (src/warm.js firstUse, the scene's shaders behind the menu).
//   a car change at the velodrome (tools/velo-car-change.cjs, as a phone on AUTO in Tallinn with the iPhone-like driver
//            above, five others round the velodrome): VELODROME, a timed lap's worth round it (the others fade as
//            ghosts), the garage, the 22B to the F40, DRIVE, 20 s more. Judged: shader programs first used inside a
//            drawing while driving, and the megapixels of pictures sent inside drawings from the car change on. Why:
//            Martin's Xiaomi, 3 Dec 2026, 21 hitches in 54 s after that path, the longest 724 ms. Before the fix 8
//            programs (6 in one 300 ms stop as a ghost faded, 2 in the first frame after DRIVE) and 4.1 MP (the 22B's
//            scanned body freed by the change and sent again while others drove one); after it 0 and 1.1.
//   a new phone's first minutes (tools/phone-first-minutes.cjs, as a phone on AUTO, 18 online, an iPhone-like
//            driver that waits 40 ms for each new shader program, draw calls that do nothing): DRIVE at the lap's
//            start, 75 s round the lap, START pressed, 10 s more. Judged, while driving (not under GETTING READY):
//            shadow settings switched, shader programs first used inside a drawing, the most megapixels of
//            pictures sent inside one drawing, and the biggest picture sent. Why: a friend's iPhone 15 Pro Max,
//            29 Nov 2026, 34 hitches in its first 65 s of driving, the longest 727 ms, 14 of them "drawing". A new
//            phone starts on its 4th rung and climbs one in 30 s (since 28 Nov), so it met the rung that switches
//            the shadows on a minute into its first drive: 79 new shader programs there and then. And what was
//            built behind the menu went to the card as the camera first faced it: 117 pictures in one drawing.
//   Tallinn (?tln=1, as a desktop), added 29 Nov 2026 when Martin got a hitch of 817 ms right after a jump to a map spot
//            (the song festival grounds) and asked for all of Tallinn to be checked, the race track above all:
//            a lap of the Pirita-Kose circuit (the same drive as the lap, judged by the lap's budgets, its pictures by
//            its own), and a jump to three map spots (tools/tln-spots-sweep.cjs: the Old Town, Lauluväljak, Lennusadam,
//            each a fresh page, the spot's star clicked, 20 s of driving on). Judged after GETTING READY: the most
//            megapixels of pictures and MB of model sent inside one drawing, and the shader programs first used inside
//            one. Why: what the spot's part of the map built as it loaded was in the scene at once and all went to the
//            card in the first drawing there, just after GETTING READY: in the Old Town 29 megapixels of shop-sign pages
//            and 35 MB of houses, 0.35 s in this check. Now it is sent ahead under GETTING READY (main.js sendAhead).
//   A lap with the drawing on (tools/drawn-lap.cjs, about 12 minutes), added 15 Dec 2026 after Martin's desktop read "3
//            hitches in the last 2 min of driving, longest 116 ms (3 graphics card or browser)" at Rapla, level 9 of 9,
//            with the page's own work clean: every other drive here has the drawing off, so what a thing's FIRST
//            DRAWING costs was seen by none of them. Rapla's kart track flown at 6 m a frame at the top level with a
//            faked clock (this machine's software frames of a second each would read as a page that crawls, which
//            stops the work queue sending ahead). Judged: shader programs linked inside a drawing (three were, all in
//            the sun's shadow pass, which has programs of its own that renderer.compile never makes; src/warm.js
//            shadowPrograms makes them ahead since), and the megapixels of pictures sent inside a drawing (one was, a
//            megapixel: the bus shelters' posters, built at the page's start and first drawn half way round the lap;
//            main.js cardAhead sends such ahead on a computer since). The models sent inside drawings are shown.
//   The page's busiest code in the browser's fast code (tools/fast-code.cjs, a minute), added 15 Dec 2026 when a lap
//            of Rapla made 104 KB of new memory a frame with every frame time clean. Chrome's V8 gives a function
//            of over 60 KB of its bytecode to none but its simpler compilers, and the physics' `substep` had grown to
//            64.5 KB (over since about 5 Dec: a frame's physics six times as slow as it need be) with nothing to say so;
//            and the car's check against the tyre walls was compiled and thrown out 7,175 times a lap, because
//            another object written with the same first names changed its grid's shape. Judged over a lap of
//            Rapla's kart track: the biggest function that runs often, in KB (the game's `frame` read 54.6 that
//            day), and the most times one function was thrown out of compiled code.
//   Tallinn's two laps hotlapped (tools/pirita-audit.cjs, as a desktop, drawing off; the Pirita-Kose lap also as a phone
//   since 2 Dec 2026, Pärnu's Audru circuit since 9 Dec 2026, lap=audru), added 1 Dec 2026 when Martin asked
//            that nothing new near Pirita build, load or hold memory that the laps cannot see ("like some parts of the tv
//            tower and to the other side aswell"): two timed laps of the Pirita-Kose lap and two of the velodrome. Judged:
//            the building jobs queued on the second lap (it should need nothing new: before the fix each lap rebuilt some 30
//            map squares and the lap's worn line, 160 jobs; since, a desktop keeps what the first lap loaded, main.js
//            piritaHold; the sharp ground's pictures still come back each lap, about 80 megapixels, shown apart), the
//            pieces added on it, and the triangles of places' pieces
//            built on a lap over 600 m from it and under 2% of the view from there (the TV tower's jump board, canopy and
//            target went up mid-lap, 1.1 km off). And the Pirita-Kose lap driven as a phone (the lap's budgets, as
//            Toomemägi), and a phone's memory along it: a fresh ?tln=1 page, DRIVE, hops of 150 m round the lap.
//   every car arriving as another player's, solid and see-through (tools/car-kinds-test.mjs, a minute): the shader
//            programs made after the start, 0 allowed. Why: Martin, 22 Dec 2026, his Xiaomi in a race at Ahvenisto stood
//            still up to 0.9 s as another player's car came near (src/cars/carkinds.js).
//   the big map dragged (tools/map-pan-test.mjs, Tallinn, as a phone 844x390 with the processor 4 times slower): 6 s of
//            swipes across it, three screens and more, then a zoom in and out with the wheel. Judged: the map's own work
//            per frame (ms) and the longest frame. Why: Martin, 1 Dec 2026, "If i open the map, then it is fairly laggy
//            when moving it around (at least in mobile)": every move painted all of Tallinn's sea, 3000 ponds and its
//            streets again (about 700 ms a frame here) and the game's 3D picture went on being drawn behind the map:
//            2.3 frames a second. Now in tiles, painted a few a frame, and the 3D picture rests (src/bigmap.js).
// Each figure is compared with tools/perf-budget.json; the script exits 1 when one is over, and then lists
// the biggest canvas makers (memory) or what the page was busy with in those stretches (drive), so the cause
// is easy to find. The figures are also written as a list (`checks` in the JSON) for the nightly's table.
//
// Run it alone. The timing figures (the drives, the online parts) and the phone's memory through the centre
// (pictures left behind rest as time passes) read higher when the machine is busy with something else: on
// 25 Nov 2026 main read over on eight figures in a thread that had other work going beside the check (lap over
// 25 ms 13, 60 online 21 times over 5 ms, a race of 30 16 times) and inside on all of them an hour later, alone
// (2, 3, 0); the race of 30 alone read 0 and 3 times over 5 ms, two of them side by side 5 and 7, and with three
// busy processes beside it 23, most 29.7 ms. So the check watches what the rest of the machine is doing while it
// runs (otherCpu below) and says so, loudly, when other work took over half a processor core on average or over
// a whole core for a minute: such a run is not a reason to blame a commit. It changes no figure and no verdict.
//
// What it cannot see: headless draws without a graphics card (SwiftShader), so real frame rates and the
// graphics card's own time are not measured (what is sent to it on the lap is counted, not how long a
// real card takes over it), the phone is Chromium dressed as an
// iPhone and not Safari's engine, and the other players are a made-up crowd (no real server, no drawing).
// The check runs every night after a day with changes (a scheduled task); its history is kept on the
// perf-reports branch.
const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');
const { chromium, devices } = require('playwright');
const { firstMinutes } = require('./phone-first-minutes.cjs');
const { carChange } = require('./velo-car-change.cjs');
const { sweepSpot } = require('./tln-spots-sweep.cjs');
const { audit: hotlapAudit, judge: hotlapJudge } = require('./pirita-audit.cjs');
const { measure: prnMemory } = require('./prn-phone-memory.cjs');
const { lapMemory } = require('./phone-lap-memory.cjs');
const { drawnLap } = require('./drawn-lap.cjs');
const { fastCode } = require('./fast-code.cjs');
const { jumpMemory } = require('./phone-jump-memory.cjs');
const { flightMemory } = require('./phone-flight-memory.cjs');
const { drive, summarise, report } = require('./freeze-profile.cjs');
const laptop = require('./pace.cjs');
// The tracks driven for short hitches besides Toomemägi's lap, the Raadi stage and Pirita-Kose: [name in the JSON, route of
// tools/freeze-profile.cjs, the page's address, metres a frame, name in the printout, 'phone' where only a phone drives it] (10 Dec 2026)
const TRACK_DRIVES = [
  ['velo', 'velo', 'tln=1&city=tallinn', 0.45, 'velodrome drive, five laps (Tallinn)'],
  ['audru', 'lap', 'audru=1&city=parnu', 0.8, 'Audru circuit drive, a lap (Pärnu)'],
  ['rx', 'prnrx', 'audru=1&city=parnu', 0.5, 'Audru rallycross drive, a lap'],
  ['drag', 'drag', '', 0.8, 'drag strip drive, there and back (Ülenurme)'],
  ['rapla', 'lap', 'rapla=1&city=rapla', 0.4, 'Rapla kart track drive, a lap (Rapla)'],
  ['raplasm', 'rplsm', 'rapla=1&city=rapla', 0.4, 'Rapla SUPERMOTO gravel lap drive, a lap and its bridge (Rapla)'],
  ['ahvenisto', 'lap', 'fin=1&city=hameenlinna', 0.8, 'Ahvenisto circuit drive, a lap (Hämeenlinna, ?fin=1)'],
  ['ahvrx', 'ahvrx', 'fin=1&city=hameenlinna', 0.4, 'Ahvenisto rallycross drive, two laps (Hämeenlinna, ?fin=1)'],
  ['thunder', 'lap', 'fin=1&city=helsinki', 0.8, 'Helsinki Thunder circuit drive, a lap (Helsinki, ?fin=1)'],
  ['bikernieki', 'lap', 'riga=1&city=riga', 0.8, 'Biķernieki circuit drive, a lap (Riga, ?riga=1)'],
  ['bikrx', 'bikrx', 'riga=1&city=riga', 0.4, 'Biķernieki rallycross drive, two laps (Riga, ?riga=1)'],
  ['speedway', 'speedway', 'riga=1&city=riga', 0.35, 'Biķernieki speedway drive, four laps of the oval (Riga, ?riga=1)'],
  ['vanamoisa', 'vanamoisa', 'city=tartu', 0.5, 'Vanamõisa ringrada drive, a lap and a quarter (on Tartu\'s map)'],
  ['tapacross', 'tapax', 'city=tallinn', 0.4, 'Tapa autocross drive, a lap (on Tallinn\'s map)'],
  ['vantaa', 'vantaa', 'fin=1&city=helsinki', 0.4, 'Vantaa kart track drive, a lap (on Helsinki\'s map, ?fin=1)'],
  ['prnmai', 'prnmai', 'city=parnu', 0.8, 'Mai and Papiniidu drive, 2 km among the flats (Pärnu)', 'phone'],
  ['helcity', 'helcity', 'city=helsinki', 0.8, 'Helsinki centre drive, 2 km', 'phone'],
  ['hmlcity', 'hmltown', 'city=hameenlinna', 0.8, 'Hämeenlinna centre drive, 1.1 km', 'phone'],
  ['rigacity', 'rigacity', 'riga=1&city=riga', 0.8, 'Riga centre drive, 2 km (?riga=1)', 'phone'],
];
const byDevice = ([who, , , , , only]) => [[who, ''], [who + 'Phone', ' as a phone']].filter(([, as]) => as || only !== 'phone');
const { crowd, summarise: crowdSummary, report: crowdReport } = require('./crowd-hitch.cjs');

const args = process.argv.slice(2);
const opt = (k, d) => { const i = args.indexOf(k); return i >= 0 ? args[i + 1] : d; };
const PORT = +opt('--port', 5197);
const ROOT = path.resolve(__dirname, '..');
const FORCE = args.includes('--force');
const SHARED = '/mnt/project-files';
const STAMP = fs.existsSync(SHARED) ? path.join(SHARED, 'perf', 'last-run.json') : path.join(ROOT, '.perf-last-run.json');
const EVERY_MS = 2 * 3600e3;
// ---- built light from the start (tools/light-lint.mjs, a few seconds, no browser; 16 Dec 2026): what the source shows
// before anything runs (a place built in one frame, a picture sent behind the warmer, a big fixed canvas, a frame function
// near V8's limit, a ground photo without its KTX2). Run every time, also when the rest is skipped below.
let lintOver = null;
try {
  const l = require('child_process').spawnSync(process.execPath, [path.join(__dirname, 'light-lint.mjs')], { cwd: ROOT, encoding: 'utf8', timeout: 120000 });
  console.log((l.stdout || '').trim());
  lintOver = l.status === 0 ? 0 : 1;
} catch (e) { console.warn('light-lint did not run:', e.message); }
if (!FORCE) {
  try {
    const last = JSON.parse(fs.readFileSync(STAMP, 'utf8'));
    const ago = Date.now() - Date.parse(last.when);
    if (ago >= 0 && ago < EVERY_MS) {
      if (opt('--json') && last.full) fs.writeFileSync(opt('--json'), JSON.stringify(last.full, null, 1));
      console.log(`perf check skipped: last run ${Math.round(ago / 60000)} min ago at commit ${last.commit}, ${last.over?.length ? 'OVER: ' + last.over.join(', ') : 'all within budget'}${last.total ? ` (phone total at DRIVE ${last.total} MB)` : ''}${last.full?.laptopTooSlow ? '; the office laptop\'s drive was not judged, the machine was too slow for it' : ''}${last.busy ? '; THE MACHINE WAS BUSY WITH OTHER WORK during that run, so its timing figures read high: run again alone with --force' : ''}. Runs again after 2 h; --force runs it now.`);
      process.exit(last.over?.length || lintOver ? 1 : 0);
    }
  } catch { /* never run, or unreadable: run */ }
}
const budget = JSON.parse(fs.readFileSync(path.join(__dirname, 'perf-budget.json'), 'utf8'));

// counts what the page holds: canvases (CPU pictures), texture and buffer bytes on the graphics card
const tracker = () => {
  const sizes = new WeakMap(); let tex = 0, buf = 0, peak = 0;
  // bytes a pixel of a picture's kind on the card: a packed one (KTX2, BC1 and the like: ETC1 / ETC2 RGB, BC1, BC4 half a byte,
  // BC3, BC5, BC6, BC7, ETC2 with alpha, ASTC 4x4 one), every other kind 4
  const HALF = new Set([0x83F0, 0x83F1, 0x8C4C, 0x8C4D, 0x8DBB, 0x8DBC, 0x8D64, 0x9270, 0x9271, 0x9274, 0x9275, 0x9276, 0x9277]);
  const ONE = new Set([0x83F2, 0x83F3, 0x8C4E, 0x8C4F, 0x8DBD, 0x8DBE, 0x8E8C, 0x8E8D, 0x8E8E, 0x8E8F, 0x9272, 0x9273, 0x9278, 0x9279, 0x93B0, 0x93D0]);
  const perPixel = (fmt) => (HALF.has(fmt) ? 0.5 : ONE.has(fmt) ? 1 : 4);
  const note = () => { peak = Math.max(peak, tex + buf); };
  const P = WebGL2RenderingContext.prototype;
  const tI = P.texImage2D, tS = P.texStorage2D, bD = P.bufferData, dT = P.deleteTexture, dB = P.deleteBuffer;
  P.texImage2D = function (...a) {
    const t = this.getParameter(this.TEXTURE_BINDING_2D);
    let w, h;
    if (a.length >= 8) { w = a[3]; h = a[4]; } else { const s = a[5]; w = s?.width || s?.videoWidth || 0; h = s?.height || s?.videoHeight || 0; }
    if (t && a[1] === 0) { tex -= sizes.get(t) || 0; const n = w * h * 4 * 1.33; sizes.set(t, n); tex += n; note(); }
    return tI.apply(this, a);
  };
  P.texStorage2D = function (target, levels, fmt, w, h) {
    const t = this.getParameter(this.TEXTURE_BINDING_2D);
    if (t) { tex -= sizes.get(t) || 0; const n = w * h * perPixel(fmt) * (levels > 1 ? 1.33 : 1); sizes.set(t, n); tex += n; note(); }
    return tS.apply(this, arguments);
  };
  // (a pile of pictures: the stones of the ground, the far trees' views; every layer of it counts. Not counted before 24 Dec 2026)
  const tI3 = P.texImage3D, tS3 = P.texStorage3D;
  const pile = function (gl, target, n) { const t = gl.getParameter(target === gl.TEXTURE_3D ? gl.TEXTURE_BINDING_3D : gl.TEXTURE_BINDING_2D_ARRAY); if (t) { tex -= sizes.get(t) || 0; sizes.set(t, n); tex += n; note(); } };
  P.texImage3D = function (target, level, fmt, w, h, d) { if (level === 0) pile(this, target, w * h * d * 4 * 1.33); return tI3.apply(this, arguments); };
  P.texStorage3D = function (target, levels, fmt, w, h, d) { pile(this, target, w * h * d * perPixel(fmt) * (levels > 1 ? 1.33 : 1)); return tS3.apply(this, arguments); };
  P.bufferData = function (target, data) {
    const b = this.getParameter(target === this.ELEMENT_ARRAY_BUFFER ? this.ELEMENT_ARRAY_BUFFER_BINDING : this.ARRAY_BUFFER_BINDING);
    const n = typeof data === 'number' ? data : data?.byteLength || 0;
    if (b) { buf -= sizes.get(b) || 0; sizes.set(b, n); buf += n; note(); }
    return bD.apply(this, arguments);
  };
  P.deleteTexture = function (t) { if (t) { tex -= sizes.get(t) || 0; sizes.delete(t); } return dT.apply(this, arguments); };
  P.deleteBuffer = function (b) { if (b) { buf -= sizes.get(b) || 0; sizes.delete(b); } return dB.apply(this, arguments); };
  const cvs = []; const cE = Document.prototype.createElement;
  Document.prototype.createElement = function (n, ...r) {
    const e = cE.call(this, n, ...r);
    if (String(n).toLowerCase() === 'canvas') {
      const st = (new Error().stack || '').split('\n').slice(2, 4).map((l) => l.trim().replace(/^at /, '').replace(/https?:\/\/[^/]+\//, '').replace(/\?[^:)]*/, '').replace(/:\d+\)?$/, '')).join(' < ');
      cvs.push([new WeakRef(e), st]);
    }
    return e;
  };
  const MB = (n) => Math.round(n / 1e6);
  window.__perf = () => {
    let c = 0; for (const [r] of cvs) { const e = r.deref(); if (e) c += e.width * e.height * 4; }
    return { canvas: MB(c), gl: MB(tex + buf), tex: MB(tex), buf: MB(buf), heap: MB(performance.memory.usedJSHeapSize), glPeak: MB(peak) };
  };
  window.__perfPeak = () => { peak = tex + buf; };
  window.__perfCanvases = () => {
    const by = new Map();
    for (const [r, st] of cvs) { const e = r.deref(); if (e) by.set(st, (by.get(st) || 0) + e.width * e.height * 4); }
    return [...by].sort((a, b) => b[1] - a[1]).slice(0, 12).map(([k, v]) => `${String(MB(v)).padStart(5)} MB  ${k}`);
  };
};

// What the rest of the machine is doing while the check runs (Linux: /proc), in processor cores: all the work
// done on the machine less this check's own (this process and everything it started: the game server, the
// browsers and their helpers). Counted once a second on a thread of its own, so it goes on while the check
// waits for a child (the graphics level tests). Each process is followed by itself from one count to the next,
// and one that was the check's stays the check's after its parent has gone: a browser's helpers outlive it for
// a moment, and their time must not turn up as somebody else's.
function otherCpu() {
  const os = require('os');
  let Worker;
  try { ({ Worker } = require('worker_threads')); fs.readFileSync('/proc/stat'); } catch { return { stop: async () => null }; }
  const code = `
    const fs = require('fs'), { parentPort, workerData } = require('worker_threads');
    const ROOT = workerData.pid, HZ = 100;
    const mine = new Map();              // 'pid:start time' -> processor ticks at the last count
    const samples = [];
    let lastAll = null, lastAt = 0;
    const count = () => {
      let all;
      try {
        const cpu = fs.readFileSync('/proc/stat', 'utf8').split('\\n')[0].trim().split(/\\s+/).slice(1).map(Number);
        all = cpu[0] + cpu[1] + cpu[2] + cpu[5] + cpu[6] + cpu[7];      // user, nice, system, irq, softirq, steal
      } catch { return; }
      const procs = new Map();
      for (const d of fs.readdirSync('/proc')) {
        if (d.charCodeAt(0) < 48 || d.charCodeAt(0) > 57) continue;
        try {
          const st = fs.readFileSync('/proc/' + d + '/stat', 'utf8'), f = st.slice(st.lastIndexOf(')') + 2).split(' ');
          procs.set(+d, { ppid: +f[1], t: +f[11] + +f[12], key: d + ':' + f[19] });   // utime + stime; start time
        } catch { /* gone meanwhile */ }
      }
      let own = 0;
      const seen = new Set();
      for (const [pid, q] of procs) {
        let ours = mine.has(q.key);
        for (let k = pid, n = 0; !ours && k > 1 && n < 64; n++) { const a = procs.get(k); if (k === ROOT || (a && mine.has(a.key))) ours = true; k = a ? a.ppid : 0; }
        if (!ours) continue;
        own += q.t - (mine.get(q.key) || 0);
        mine.set(q.key, q.t); seen.add(q.key);
      }
      for (const k of mine.keys()) if (!seen.has(k)) mine.delete(k);
      const at = Date.now();
      if (lastAll != null) { const s = (at - lastAt) / 1000; if (s > 0.2) samples.push([s, Math.max(0, all - lastAll - own) / HZ / s]); }
      lastAll = all; lastAt = at;
    };
    count();
    const timer = setInterval(count, 1000);
    parentPort.on('message', () => { clearInterval(timer); count(); parentPort.postMessage(samples); });
  `;
  let w;
  try { w = new Worker(code, { eval: true, workerData: { pid: process.pid } }); w.unref(); w.on('error', () => {}); } catch { return { stop: async () => null }; }
  return {
    async stop() {
      const samples = await new Promise((res) => { w.once('message', res); w.once('error', () => res([])); w.once('exit', () => res([])); w.postMessage('stop'); setTimeout(() => res([]), 5000).unref(); });
      w.terminate();
      const secs = samples.reduce((a, x) => a + x[0], 0);
      if (!secs) return null;
      const avg = samples.reduce((a, x) => a + x[1] * x[0], 0) / secs;
      const busySecs = samples.filter((x) => x[1] > 1).reduce((a, x) => a + x[0], 0);
      return { cores: os.cpus().length, othersAvg: +avg.toFixed(2), othersMost: +Math.max(...samples.map((x) => x[1])).toFixed(2), busySecs: Math.round(busySecs), busy: avg > 0.5 || busySecs >= 60 };
    },
  };
}

async function waitForServer(url, ms) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) {
    try { const r = await fetch(url); if (r.ok) return; } catch {}
    await new Promise((r) => setTimeout(r, 500));
  }
  throw new Error(`no game server at ${url}`);
}

(async () => {
  const vite = spawn(process.execPath, [path.join(ROOT, 'node_modules/vite/bin/vite.js'), '--port', String(PORT), '--strictPort'], { cwd: ROOT, env: { ...process.env, NO_HMR: '1' }, stdio: 'ignore' });
  const url = `http://localhost:${PORT}/`;
  const out = { when: new Date().toISOString(), commit: '', phone: {}, drive: {}, driveReport: {}, checks: [], over: [] };
  try { out.commit = require('child_process').execSync('git rev-parse --short HEAD', { cwd: ROOT }).toString().trim(); } catch {}
  let browser;
  const watch = otherCpu();
  try {
    await waitForServer(url, 60000);
    browser = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--enable-precise-memory-info', '--js-flags=--expose-gc'] });

    // ---- phone
    const ctx = await browser.newContext({ ...devices['iPhone 13 landscape'] });
    await ctx.addInitScript(tracker);
    const p = await ctx.newPage();
    const errors = [];
    p.on('pageerror', (e) => errors.push(e.message));
    const take = async () => { await p.evaluate(() => window.gc && gc()); return p.evaluate(() => __perf()); };
    await p.goto(`${url}?gfx=auto`, { timeout: 180000 });
    await p.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
    await p.waitForTimeout(8000);
    out.phone.menu = await take();
    // the first 5 s after DRIVE, sampled every 50 ms without collecting garbage: the iPhone 13 reloaded
    // the page 1-2 s after DRIVE while the figures 15 s later were fine (parked car models being built)
    await p.evaluate(() => {
      __perfPeak(); window.__spike = 0;
      const t0 = performance.now();
      const id = setInterval(() => {
        const f = __perf(); __spike = Math.max(__spike, f.canvas + f.glPeak + f.heap);
        if (performance.now() - t0 > 5000) clearInterval(id);
      }, 50);
      __game.startDriving();
    });
    await p.waitForTimeout(5500);
    out.phone.driveSpike = await p.evaluate(() => __spike);
    await p.waitForTimeout(9500);
    out.phone.drive = await take();
    out.phone.canvases = await p.evaluate(() => __perfCanvases());
    // three other cars and back to the first: what is still held then was not given back. (Read right after
    // the third change, as it was until 21 Nov, the figure was 1 MB or 17 MB by chance: the Audi's scanned
    // body arrives a few seconds after the car. It is waited for here, and counted in the peak.)
    const firstCar = await p.evaluate(() => __game.car.spec.id);
    await p.evaluate(() => __perfPeak());
    for (const [id, ms] of [['f40', 2500], ['enyaq', 2500], ['audi200', 8000], [firstCar, 6000]]) { await p.evaluate((i) => __game.setCar(i, true), id); await p.waitForTimeout(ms); }
    out.phone.cars = await take();
    await p.evaluate(() => __perfPeak());
    await p.evaluate(() => __game.dropAt(70, 0));                 // Kvissentali, across the city
    await p.waitForTimeout(15000);
    out.phone.jump = await take();
    // through the centre, the part of the map with the most painted houses: 2 km of the test drive's route
    // in hops of about 120 m, 4 s at each for the places there to build themselves and for what was left
    // behind to be let go. What the page holds at the end is what a phone holds some minutes into a drive
    // ("can drive for a bit, then crash", Martin's son's iPhone 13, 21 Nov 2026: the figures at DRIVE were
    // fine that day, and nothing here looked further than the start).
    try {
      const R = require('./freeze-routes.cjs').centre, hops = [];
      for (let i = 1, far = 0; i < R.length && far < 2000; i++) {
        const [x0, z0] = R[i - 1], [x1, z1] = R[i], d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d / 120);
        for (let k = 1; k <= n; k++) hops.push([x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n, Math.atan2(x1 - x0, -(z1 - z0))]);
        far += d;
      }
      await p.evaluate(() => __perfPeak());
      for (const [x, z, yaw] of hops) {
        await p.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, [x, z, yaw]);
        await p.waitForTimeout(4000);
      }
      out.phone.centre = await take();
      out.phone.centreCanvases = await p.evaluate(() => __perfCanvases());
    } catch (e) { out.phone.centre = null; console.warn('the phone pass through the centre failed:', e.message); }
    out.phone.errors = errors;
    await ctx.close();

    // ---- the phone at the Raadi rally stage (?raadi=1): a fresh page, DRIVE, then in along Narva mnt as the
    // stage builds itself (bales, barriers, tape, signs, start kit, the light column, the park's stones) and in
    // hops of about 120 m along the whole stage, 4 s at each. What the phone holds at the end, and the peak on
    // the graphics card on the way. Why: before the stage leaves its flag for everyone, its weight on an
    // iPhone 13 was not known (Martin, 24 Nov 2026: "please do test the memory part"). Judged against the same
    // limits as the drive through the centre: what the phone can hold.
    try {
      const rc = await browser.newContext({ ...devices['iPhone 13 landscape'] });
      await rc.addInitScript(tracker);
      const r = await rc.newPage();
      r.on('pageerror', (e) => errors.push('raadi: ' + e.message));
      await r.goto(`${url}?gfx=auto&raadi=1`, { timeout: 180000 });
      await r.waitForFunction(() => window.__game?.car && __game.stage?.(), null, { timeout: 180000 });
      await r.waitForTimeout(8000);
      await r.evaluate(() => __game.startDriving());
      await r.waitForTimeout(15000);
      const R = require('./freeze-routes.cjs').stageIn, hops = [];
      for (let i = 1; i < R.length; i++) {
        const [x0, z0] = R[i - 1], [x1, z1] = R[i], n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 120);
        for (let k = 1; k <= n; k++) hops.push([x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n, Math.atan2(x1 - x0, -(z1 - z0))]);
      }
      hops.push(...(await r.evaluate(() => {
        const P = __game.stage().data.pts, out = [];
        for (let i = 60; i < P.length; i += 60) { const j = Math.min(i + 3, P.length - 1); out.push([P[i][0], P[i][1], Math.atan2(P[j][0] - P[i][0], -(P[j][1] - P[i][1]))]); }
        return out;
      })));
      await r.evaluate(() => __perfPeak());
      for (const [x, z, yaw] of hops) {
        await r.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, [x, z, yaw]);
        await r.waitForTimeout(4000);
      }
      out.phone.raadi = await r.evaluate(() => window.gc && gc()).then(() => r.evaluate(() => __perf()));
      out.phone.raadi.built = await r.evaluate(() => !!__game.stage().bales?.built);
      out.phone.raadiCanvases = await r.evaluate(() => __perfCanvases());
      await rc.close();
    } catch (e) { out.phone.raadi = null; console.warn('the phone pass at the Raadi stage failed:', e.message); }

    // ---- the phone along Tallinn's Pirita-Kose lap (?tln=1): a fresh page, DRIVE at the lap's start, then hops of about
    // 150 m round the whole lap, 4 s at each. What the phone holds at the end and the card's peak on the way (1 Dec 2026,
    // before Tallinn opens to everyone: its weight on an iPhone 13 along the lap, no more than Tartu's)
    try {
      const pc = await browser.newContext({ ...devices['iPhone 13 landscape'] });
      await pc.addInitScript(tracker);
      const r = await pc.newPage();
      r.on('pageerror', (e) => errors.push('pirita: ' + e.message));
      await r.goto(`${url}?gfx=auto&tln=1&city=tallinn`, { timeout: 180000 });
      await r.waitForFunction(() => window.__game?.car && __game.race?.()?.track, null, { timeout: 180000 });
      await r.waitForTimeout(8000);
      await r.evaluate(() => __game.startDriving());
      await r.waitForTimeout(15000);
      const hops = await r.evaluate(() => {
        const P = __game.race().track.P, out = [];
        for (let i = 0, d = 0; i < P.length - 3; i++) {
          if (i) d += Math.hypot(P[i][0] - P[i - 1][0], P[i][1] - P[i - 1][1]);
          if (d >= 150) { d = 0; out.push([P[i][0], P[i][1], Math.atan2(P[i + 3][0] - P[i][0], -(P[i + 3][1] - P[i][1]))]); }
        }
        return out;
      });
      await r.evaluate(() => __perfPeak());
      for (const [x, z, yaw] of hops) {
        await r.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, [x, z, yaw]);
        await r.waitForTimeout(4000);
      }
      out.phone.pirita = await r.evaluate(() => window.gc && gc()).then(() => r.evaluate(() => __perf()));
      out.phone.piritaCanvases = await r.evaluate(() => __perfCanvases());
      await pc.close();
    } catch (e) { out.phone.pirita = null; console.warn('the phone pass along the Pirita lap failed:', e.message); }
    // ---- the phone in Tallinn (?city=tallinn): a fresh page, DRIVE at the Pirita-Kose start, then 2 km of hops of
    // about 120 m through the old town on the tlncentre route (Viru, Raekoja plats, Toompea), 4 s at each. Martin,
    // 1 Dec 2026, before Tallinn opens to everyone: its memory held to Tartu's (Toomemägi) figures or lower. The first
    // reading, on main 8de20c4: 434 MB at DRIVE (Tartu 595 that day), 658 after the old town with 289 on the card at
    // its peak (Tartu's centre 760 and 399). The limits are Tartu's own figures of that day, not its limits.
    try {
      const tc = await browser.newContext({ ...devices['iPhone 13 landscape'] });
      await tc.addInitScript(tracker);
      const t = await tc.newPage();
      t.on('pageerror', (e) => errors.push('tallinn: ' + e.message));
      const takeT = async () => { await t.evaluate(() => window.gc && gc()); return t.evaluate(() => __perf()); };
      await t.goto(`${url}?gfx=auto&tln=1&city=tallinn`, { timeout: 180000 });
      await t.waitForFunction(() => window.__game?.car, null, { timeout: 180000 });
      await t.waitForTimeout(8000);
      await t.evaluate(() => __game.startDriving());
      await t.waitForTimeout(15000);
      out.phone.tln = await takeT();
      // (from Narva mnt by Viru, index 23 of the route: the part through the old town and up Toompea)
      const R = require('./freeze-routes.cjs').tlncentre.slice(23), hops = [];
      for (let i = 1, far = 0; i < R.length && far < 2000; i++) {
        const [x0, z0] = R[i - 1], [x1, z1] = R[i], d = Math.hypot(x1 - x0, z1 - z0), n = Math.ceil(d / 120);
        for (let k = 1; k <= n; k++) hops.push([x0 + (x1 - x0) * k / n, z0 + (z1 - z0) * k / n, Math.atan2(x1 - x0, -(z1 - z0))]);
        far += d;
      }
      await t.evaluate(() => __perfPeak());
      for (const [x, z, yaw] of hops) {
        await t.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 260); __game.place({ x, z, yaw }); }, [x, z, yaw]);
        await t.waitForTimeout(4000);
      }
      out.phone.tlnOldTown = await takeT();
      out.phone.tlnCanvases = await t.evaluate(() => __perfCanvases());
      await tc.close();
    } catch (e) { out.phone.tln = out.phone.tln || null; out.phone.tlnOldTown = null; console.warn('the phone pass in Tallinn failed:', e.message); }
    // ---- the phone in Pärnu (?audru=1&city=parnu; tools/prn-phone-memory.cjs part=check, see the top): one fresh page,
    // DRIVE at the Audru circuit, hops of 150 m round the lap and the rallycross, then 2.1 km of hops of 120 m through
    // the centre south of the Kesklinna bridge, 4 s at each. Martin, 9 Dec 2026: "yes add" (the first readings in
    // tools/perf-budget.json, _parnuPhone)
    try {
      const m = await prnMemory({ port: PORT, part: 'check', log: () => {} });
      for (const e of m.errors) errors.push('parnu: ' + e);
      out.phone.parnu = { drive: m.read.drive || null, driveSpike: m.driveSpike, lap: m.read.lap || null, rx: m.read.rx || null, tracksGlPeak: m.tracksGlPeak, centre: m.read.centre || null };
      out.phone.parnuCanvases = m.canvasesCentre || m.canvasesTracks;
    } catch (e) { out.phone.parnu = null; console.warn('the phone pass in Pärnu failed:', e.message); }
    // ---- the phone in Helsinki, Hämeenlinna and Riga (part=centre of the same tool, 2 to 3 minutes a city): a fresh page, DRIVE at
    // the city's circuit, then hops of 120 m along the 2 km of the centre that its town drive takes (Martin, 29 Dec 2026; _newCitiesPhone)
    for (const city of ['hel', 'hml', 'riga']) {
      try {
        const m = await prnMemory({ port: PORT, part: 'centre', city, log: () => {} });
        for (const e of m.errors) errors.push(city + ': ' + e);
        out.phone[city] = { drive: m.read.drive || null, driveSpike: m.driveSpike, centre: m.read.centre || null };
        out.phone[city + 'Canvases'] = m.canvasesCentre;
      } catch (e) { out.phone[city] = null; console.warn(`the phone pass in ${city} failed:`, e.message); }
    }
    // ---- an iPhone on a timed lap of each city's race track (tools/phone-lap-memory.cjs, see the top): what it holds
    // after the lap and the most on the way, garbage included (Martin, 9 Dec 2026: the iPhone 13 reloading "when going
    // on the racetrack", Pirita-Kose and Audru; the first readings in tools/perf-budget.json, _lapPhone)
    out.phone.lap = {};
    for (const track of ['kose', 'audru', 'toome']) {
      try {
        const m = await lapMemory({ port: PORT, track });
        for (const e of m.errors) errors.push(`${track} lap: ${e}`);
        out.phone.lap[track] = { total: m.laps[0]?.total ?? null, most: m.most, glPeak: m.glPeak, running: m.laps[0]?.running ?? null };
      } catch (e) { out.phone.lap[track] = null; console.warn(`the iPhone's timed lap (${track}) failed:`, e.message); }
    }
    // ---- an iPhone put across town and back (tools/phone-jump-memory.cjs, about 6 minutes): through Tartu's centre, a map
    // jump out to the ERM, about it, H back to the centre and on, all on one page (Martin, 11 Dec 2026: the iPhone 13
    // "in ERM and then respawned in city center and it crashed"; no other phone pass comes back to a place it left)
    try {
      const m = await jumpMemory({ port: PORT });
      for (const e of m.errors) errors.push('phone across town: ' + e);
      out.phone.across = { most: m.most, back: m.parts['H back to the centre']?.total ?? null, on: m.parts['600 m on through the centre']?.total ?? null, erm: m.parts['about the ERM']?.total ?? null };
    } catch (e) { out.phone.across = null; console.warn("the iPhone's trip across town failed:", e.message); }
    // ---- an iPhone on a 2.3 km jump off the ERM's roof (tools/phone-flight-memory.cjs, a minute and a half, see the top)
    try {
      const m = await flightMemory({ port: PORT });
      for (const e of m.errors) errors.push('phone in the air: ' + e);
      out.phone.flight = { most: m.most?.total ?? null, landed: m.landed.total, workersMost: m.workersMost, carWorkerS: m.carWorkerS };
    } catch (e) { out.phone.flight = null; console.warn("the iPhone's jump off the ERM failed:", e.message); }

    // ---- an old computer: what the lowest graphics level asks to be drawn
    // (light mode + the extra low setup + GRAPHICS LOW, standing at the Riia and Turu junction, the heaviest
    // view of the centre: pieces drawn and triangles in one frame. No frame rate can be measured without
    // a graphics card, but these two are what an old laptop's chip pays for.)
    // And the same along the Raadi rally stage (?raadi=1), at this level and at a desktop's top level: three
    // views along the stage, the heaviest counts (Martin, 24 Nov 2026: "Raadi additional nightly checks yes").
    // The park is open ground, so far more of the map's ground is in view than in the centre; new scenery
    // there must not quietly make the stage heavier to draw.
    const settle = async (q) => {
      // until nothing more is being built or let into the picture
      let same = 0, last = '';
      for (let k = 0; k < 30 && same < 3; k++) {
        await q.waitForTimeout(2000);
        const st = await q.evaluate(() => [__game.jobs.pending, __game.renderer.info.render.calls, __game.renderer.info.memory.geometries].join('|'));
        same = st === last ? same + 1 : 0; last = st;
      }
      return q.evaluate(() => { const i = __game.renderer.info, l = __game.gfx.levels[__game.gfx.level]; return { calls: i.render.calls, ktris: Math.round(i.render.triangles / 1000), level: __game.gfx.level, dpr: l.dpr, far: __game.camera.far }; });
    };
    const stageViews = async (q) => {
      // the start line, a third and two thirds along (facing the way the stage goes), and the two corners where the
      // camera turns to face the town across the park (a player, 30 Nov 2026: the stage juddered there every lap;
      // the man at his squat rack on Jänese, 120-odd parts 1.2 km off, and the town past the haze were drawn there,
      // 750 pieces): the heaviest of them
      const spots = await q.evaluate(() => {
        const s = __game.stage().data, P = s.pts, N = P.length;
        return [s.start, Math.floor(N * 0.35), 360, 530, Math.floor(N * 0.7)].map((i) => { const j = Math.min(i + 3, N - 1); return [P[i][0], P[i][1], Math.atan2(P[j][0] - P[i][0], -(P[j][1] - P[i][1]))]; });
      });
      let worst = null;
      for (const [x, z, yaw] of spots) {
        await q.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
        const r = await settle(q);
        r.at = [Math.round(x), Math.round(z)];
        if (!worst || r.calls > worst.calls) worst = { ...r, ktris: Math.max(r.ktris, worst?.ktris || 0) };
        else worst.ktris = Math.max(worst.ktris, r.ktris);
      }
      return worst;
    };
    try {
      const old = await browser.newContext({ viewport: { width: 1366, height: 700 } });
      await old.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'low'); });
      const q = await old.newPage();
      await q.goto(`${url}?lite&xlow&raadi=1`, { timeout: 180000 });
      await q.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
      await q.evaluate(() => __game.startDriving());
      await q.waitForTimeout(6000);
      await q.evaluate(async () => { await __game.world.loadAround(1930, 3160, 260); __game.place({ x: 1930, z: 3160, yaw: Math.atan2(-50, 50) }); });
      out.lowest = await settle(q);
      try { out.lowestStage = await stageViews(q); } catch (e) { out.lowestStage = null; console.warn('the lowest level at Raadi failed:', e.message); }
      await old.close();
      // a desktop at its top level along the stage
      try {
        const top = await browser.newContext({ viewport: { width: 1366, height: 700 } });
        await top.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'high'); });
        const t = await top.newPage();
        await t.goto(`${url}?raadi=1`, { timeout: 180000 });
        await t.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
        await t.evaluate(() => __game.startDriving());
        await t.waitForTimeout(6000);
        out.topStage = await stageViews(t);
        await top.close();
      } catch (e) { out.topStage = null; console.warn('the top level at Raadi failed:', e.message); }
      // and the woods of Tallinn's lap (?tln=1, the Pirita-Kose circuit) at the top level: three views in its pine woods,
      // the heaviest counts (Martin, 30 Nov 2026: "when going full beans on the foresty parts of the pirita circuit,
      // there is a lot of trees to paint"; 1,200 leafy trees and 2.4 million triangles in a frame there before the trees
      // deep in a wood were drawn more simply: scenery.js treeDepths)
      try {
        const top = await browser.newContext({ viewport: { width: 1366, height: 700 } });
        await top.addInitScript(() => { localStorage.setItem('kvissuroam.car', 'm3'); localStorage.setItem('kvissuroam.gfx', 'high'); });
        const t = await top.newPage();
        await t.goto(`${url}?tln=1&city=tallinn`, { timeout: 180000 });
        await t.waitForFunction(() => window.__game?.car && __game.world?.ready(__game.car.x, __game.car.z), null, { timeout: 180000 });
        await t.evaluate(() => __game.startDriving());
        await t.waitForTimeout(6000);
        const spots = await t.evaluate(() => {
          const P = __game.race().track.P;
          return [1200, 1600, 1950].map((i) => { const j = Math.min(i + 4, P.length - 1); return [P[i][0], P[i][1], Math.atan2(P[j][0] - P[i][0], -(P[j][1] - P[i][1]))]; });
        });
        let worst = null;
        for (const [x, z, yaw] of spots) {
          await t.evaluate(async ([x, z, yaw]) => { await __game.world.loadAround(x, z, 300); __game.place({ x, z, yaw }); }, [x, z, yaw]);
          const r = await settle(t);
          r.at = [Math.round(x), Math.round(z)];
          if (!worst || r.ktris > worst.ktris) worst = { ...r, calls: Math.max(r.calls, worst?.calls || 0) };
          else worst.calls = Math.max(worst.calls, r.calls);
        }
        out.topPirita = worst;
        await top.close();
      } catch (e) { out.topPirita = null; console.warn('the top level in the Pirita woods failed:', e.message); }
    } catch (e) { out.lowest = null; console.warn('the lowest level pass failed:', e.message); }

    await browser.close(); browser = null;

    // ---- the test drive: does the game stand still on the way through the centre?
    // (tools/freeze-profile.cjs: the car is moved 4.5 km through the centre at 48 m/s with drawing switched
    // off, so frames run at 60 a second without a graphics card; once with a desktop's settings and once
    // with a phone's. What the graphics card itself does with new things is not seen here.)
    // (pirita: Tallinn's lap, the Pirita-Kose circuit, the race track of the second city: tools/freeze-profile.cjs takes
    // the lap from the game's own track there, ?tln=1)
    // (and the other tracks, added 10 Dec 2026 when Martin asked for "the hitch check to all the tracks that don't have it":
    // five laps of the velodrome, a lap of the Audru circuit and of the rallycross inside it, and the drag strip there and
    // back, each as a desktop and as a phone, at about their racing speeds: `step` metres a frame at 60 a second)
    // (laptop: an ordinary office laptop's page and processor, added 24 Dec 2026, see the top)
    for (const [who, touch, route, extra, step] of [['desktop', false, 'centre'], ['phone', true, 'centre'], ['laptop', false, 'centre'], ['lap', false, 'lap'], ['stage', false, 'stage'], ['pirita', false, 'lap', 'tln=1&city=tallinn'], ['piritaPhone', true, 'lap', 'tln=1&city=tallinn'],
      ...TRACK_DRIVES.flatMap((T) => byDevice(T).map(([k, as]) => [k, !!as, T[1], T[2], T[3]]))]) {
      try {
        // (a drive whose profile came without idle samples cannot tell busy from waiting: once more, and
        // if that one is the same, the frames' game code time stands in, which the printout says)
        const how = { port: PORT, route, touch, extra, step, laptop: who === 'laptop' };
        let r = await drive(how);
        if (summarise(r).busyFrom !== 'profile') r = await drive(how);
        out.drive[who] = { ...summarise(r), errors: r.errs.slice(0, 5), slow: r.slow, doubles: r.doubles || 0, ...(r.run ? { run: r.run } : {}), ...(r.start ? { start: r.start } : {}), ...(r.pace ? { pace: r.pace } : {}) };
        out.driveReport[who] = report(r, 12).slice(3);
      } catch (e) { out.drive[who] = null; out.driveReport[who] = [`the ${who} drive failed: ${e.message}`]; }
    }
    // ---- Tallinn's map spots (tools/tln-spots-sweep.cjs, see the top): a jump to three of them and 20 s on from each
    try {
      const b = await chromium.launch({ args: ['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--autoplay-policy=no-user-gesture-required'] });
      const spots = [];
      try { for (const id of ['oldtown', 'lauluvaljak', 'lennusadam']) spots.push(await sweepSpot(b, id, { port: PORT, secs: 20, step: 0.35 })); } finally { await b.close(); }
      const most = (k) => +Math.max(0, ...spots.map((r) => r[k])).toFixed(2), sum = (k) => +spots.reduce((a, r) => a + r[k], 0).toFixed(2);
      out.tlnSpots = { mostMPInDrawing: most('mostMPInDrawing'), mostMBInDrawing: most('mostMBInDrawing'), programsInDrawing: sum('programsInDrawing'), over25: sum('over25'), longest: most('longest'),
        readyLongest: most('readyS'), grLongest: +Math.max(0, ...spots.map((r) => r.gr.longest)).toFixed(0), errors: spots.flatMap((r) => r.errs).slice(0, 5),
        each: spots.map((r) => ({ id: r.id, readyS: r.readyS, mostMPInDrawing: r.mostMPInDrawing, mostMBInDrawing: r.mostMBInDrawing, programsInDrawing: r.programsInDrawing, over25: r.over25, longest: r.longest, gr: r.gr })) };
    } catch (e) { out.tlnSpots = null; console.warn(`the Tallinn map spots run failed: ${e.message}`); }
    // ---- Tallinn's two laps hotlapped (tools/pirita-audit.cjs, see the top): what the second lap builds and sends, and
    // what places build on a lap that is too far and small to be seen from it
    out.hotlap = {};
    for (const lap of ['kose', 'velo']) {
      try { out.hotlap[lap] = hotlapJudge(await hotlapAudit({ port: PORT, lap, laps: 2, step: lap === 'velo' ? 0.5 : 0.8 })); }
      catch (e) { out.hotlap[lap] = null; console.warn(`the ${lap} hotlap audit failed: ${e.message}`); }
    }
    // (and the Pirita-Kose lap as a phone, added 2 Dec 2026: Martin's phone hitched through the Kloostrimetsa woods while
    // each lap built some 21 map squares again there, which only desktops kept)
    try { out.hotlap.kosePhone = hotlapJudge(await hotlapAudit({ port: PORT, lap: 'kose', laps: 2, step: 0.8, touch: true })); }
    catch (e) { out.hotlap.kosePhone = null; console.warn(`the phone's kose hotlap audit failed: ${e.message}`); }
    // (and Pärnu's Audru circuit, added 9 Dec 2026 when its laps got the same hold as Pirita's: before it each lap after the
    // first built the squares round the circuit again, 39 pieces and 6 jobs, a Circle K and bus shelters 400 to 1100 m off)
    try { out.hotlap.audru = hotlapJudge(await hotlapAudit({ port: PORT, lap: 'audru', laps: 2, step: 0.8 })); }
    catch (e) { out.hotlap.audru = null; console.warn(`the audru hotlap audit failed: ${e.message}`); }
    // (and the rallycross inside it, added 10 Dec 2026 with the other tracks' drives: its laps keep the same hold)
    try { out.hotlap.rx = hotlapJudge(await hotlapAudit({ port: PORT, lap: 'rx', laps: 2, step: 0.4 })); }
    catch (e) { out.hotlap.rx = null; console.warn(`the rx hotlap audit failed: ${e.message}`); }
    // (and Rapla's kart track, the fourth city behind ?rapla=1, added 12 Dec 2026 with the track: a lap of 1 km inside 250 m,
    // its sharp ground kept as Audru's is, so a second lap builds and sends nothing)
    try { out.hotlap.rapla = hotlapJudge(await hotlapAudit({ port: PORT, lap: 'rapla', laps: 2, step: 0.4 })); }
    catch (e) { out.hotlap.rapla = null; console.warn(`the rapla hotlap audit failed: ${e.message}`); }
    // ---- a lap with the drawing on (tools/drawn-lap.cjs, see the top): what goes to the graphics card inside a drawing.
    // Every other drive of this check has the drawing off, so none of them sees what a thing's first drawing costs
    try { out.drawn = { rapla: await drawnLap({ port: PORT, q: 'audru=1&rapla=1&city=rapla', step: 6 }) }; }
    catch (e) { out.drawn = null; console.warn(`the drawn lap failed: ${e.message}`); }
    // ---- the busiest code in the browser's fast code: sizes and what is thrown out (tools/fast-code.cjs, see the top)
    try { out.code = await fastCode({ port: PORT, q: 'audru=1&rapla=1&city=rapla' }); }
    catch (e) { out.code = null; console.warn(`the fast code reading failed: ${e.message}`); }
    // ---- every car arriving as another player's (tools/car-kinds-test.mjs, see the top)
    try {
      const t = require('child_process').spawnSync(process.execPath, [path.join(__dirname, 'car-kinds-test.mjs'), `port=${PORT}`, 'json=1'], { cwd: ROOT, encoding: 'utf8', timeout: 400000 });
      const m = (t.stdout || '').match(/^JSON (.*)$/m);
      out.carKinds = m ? JSON.parse(m[1]) : null;
      if (!m) console.warn(`the arriving cars run failed: ${(t.stderr || t.stdout || '').trim().split('\n').slice(-1)[0]}`);
    } catch (e) { out.carKinds = null; console.warn(`the arriving cars run failed: ${e.message}`); }
    // ---- the big map dragged about (tools/map-pan-test.mjs, see the top)
    try {
      const t = require('child_process').spawnSync(process.execPath, [path.join(__dirname, 'map-pan-test.mjs'), `port=${PORT}`, 'city=tallinn', 'line=1', 'json=1'], { cwd: ROOT, encoding: 'utf8', timeout: 400000 });
      const m = (t.stdout || '').match(/^JSON (.*)$/m);
      out.mapPan = m ? JSON.parse(m[1]) : null;
      if (!m) console.warn(`the map drag run failed: ${(t.stderr || t.stdout || '').slice(-300)}`);
    } catch (e) { out.mapPan = null; console.warn(`the map drag run failed: ${e.message}`); }
    // ---- many players online (tools/crowd-hitch.cjs): 60 made-up players around a standing car for 40 s
    try {
      const r = await crowd({ port: PORT, n: 60, secs: 40 });
      out.crowd = { ...crowdSummary(r), errors: r.errs.slice(0, 5) };
      out.crowdReport = crowdReport(r, 8);
    } catch (e) { out.crowd = null; out.crowdReport = `the many-players run failed: ${e.message}`; }
    // ---- and a race of 30 of them under way, us in it (ghost cars, the live race list)
    try {
      // (Martin 2026-11-26: signal, not noise. Its longest stretch swung from 4 to 40 ms between runs of one commit:
      // the test computer now and then holds the page still in whatever runs, and a probe of fixed work jumped 4 to
      // 13 ms the same way. So a first run over budget is run again and the lower run counts: a real hitch is in both.)
      let r = await crowd({ port: PORT, n: 60, secs: 30, race: 30 });
      let S = crowdSummary(r);
      const errs = [...r.errs];
      if (S.onlineMax > budget.crowd.onlineLongestMs || S.online5 > budget.crowd.onlineOver5ms) {
        const r2 = await crowd({ port: PORT, n: 60, secs: 30, race: 30 });
        const S2 = crowdSummary(r2), first = S.onlineMax;
        errs.push(...r2.errs);
        if (S2.onlineMax < S.onlineMax) { r = r2; S = S2; }
        S.runs = [first, S2.onlineMax];
      }
      out.crowdRace = { ...S, errors: errs.slice(0, 5) };
      out.crowdRaceReport = crowdReport(r, 8);
    } catch (e) { out.crowdRace = null; out.crowdRaceReport = `the race of 30 failed: ${e.message}`; }
    // ---- new kinds of car arriving in the pack (see the top): what a frame sends to the graphics card
    try {
      const r = await crowd({ port: PORT, n: 60, secs: 40, churn: 1, draw: true, dry: true, kinds: 1 });
      const mb = (r.gl || []).map((g) => g[2]);
      out.newCars = { framesOver3MB: mb.filter((x) => x > 3).length, mostMBInAFrame: +Math.max(0, ...mb).toFixed(2), sentMB: +mb.reduce((a, x) => a + x, 0).toFixed(1), mostMPInAFrame: +Math.max(0, ...(r.gl || []).map((g) => g[1])).toFixed(2), errors: r.errs.slice(0, 5) };
    } catch (e) { out.newCars = null; console.warn(`the new-kinds-of-car run failed: ${e.message}`); }
    // ---- 30 cars arriving at Rapla's KART and their race starting (see the top)
    try {
      const go = async () => {
        const r = await crowd({ port: PORT, city: 'rapla', n: 30, secs: 50, arrive: 1, draw: true, dry: true, slowLink: 40 });
        const S = crowdSummary(r), gl = r.gl || [], mb = gl.map((g) => g[2]);
        return { r, S: { came: r.online, online5: S.online5, onlineMax: S.onlineMax, busy25: S.busy25, busyLongest: S.busyLongest, programs: gl.reduce((a, g) => a + g[3], 0), framesOver3MB: mb.filter((x) => x > 3).length,
          mostMBInAFrame: +Math.max(0, ...mb).toFixed(2), sentMB: +mb.reduce((a, x) => a + x, 0).toFixed(1), sentMP: +gl.reduce((a, g) => a + g[1], 0).toFixed(1), errors: r.errs.slice(0, 5) } };
      };
      let a = await go();
      const B = budget.arrival;
      if (a.S.onlineMax > B.onlineLongestMs || a.S.online5 > B.onlineOver5ms) {
        const b = await go(), runs = [a.S.onlineMax, b.S.onlineMax], errors = [...a.S.errors, ...b.S.errors];
        if (b.S.onlineMax < a.S.onlineMax) a = b;
        Object.assign(a.S, { runs, errors });
      }
      out.arrival = a.S;
      out.arrivalReport = crowdReport(a.r, 8);
    } catch (e) { out.arrival = null; console.warn(`the 30 cars arriving at Rapla failed: ${e.message}`); }
    // ---- shaders the iPhone way (see the top): programs first used in the drawing of a frame after DRIVE
    try {
      const r = await crowd({ port: PORT, n: 60, secs: 25, touch: true, draw: true, slowLink: 150, menu: true });
      const d = (r.waits || []).filter((w) => w[0] >= r.t0 && w[1] === 'draw').map((w) => w[0]);
      let most = 0;
      for (let i = 0, j = 0; i < d.length; i++) { while (d[i] - d[j] > 200) j++; most = Math.max(most, i - j + 1); }
      out.shaders = { inDrawing: d.length, mostInOneFrame: most, ahead: (r.waits || []).filter((w) => w[0] >= r.t0 && w[1] === 'ahead').length, errors: r.errs.slice(0, 5) };
    } catch (e) { out.shaders = null; console.warn(`the iPhone shaders run failed: ${e.message}`); }
    // ---- a new phone's first minutes on AUTO (see the top)
    try {
      const r = await firstMinutes({ port: PORT });
      out.firstMinutes = { shadowSwitchesDriving: r.shadowSwitchesDriving, programsInDrawing: r.programsInDrawing, programs: r.programs, mostMPInOneDrawing: r.mostMPInOneDrawing, inDrawingMP: r.inDrawingMP, sentMP: r.sentMP, biggestMP: r.biggestMP,
        lateFrames: r.lateFrames, drivingS: r.drivingS, moves: r.moves, tookShadows: r.tookShadows, readyS: r.readyS, errors: r.errs.slice(0, 5) };
    } catch (e) { out.firstMinutes = null; console.warn(`the new phone's first minutes failed: ${e.message}`); }
    // ---- a car change at the velodrome with others about, as a phone (see the top)
    try {
      const r = await carChange({ port: PORT });
      out.carChange = { programsInDrawing: r.programsInDrawing, programsWhere: r.programsWhere, changeMPInDrawing: r.changeMPInDrawing, lateAfter: r.lateAfter, longestAfter: r.longestAfter, errors: r.errs.slice(0, 5) };
    } catch (e) { out.carChange = null; console.warn(`the car change at the velodrome failed: ${e.message}`); }
    // ---- the office laptop once more, where a figure of its first drive is over or the machine was too slow for it (see the top)
    const first = out.drive.laptop;
    if (!laptop.counts(first) || laptop.overIn([first], budget.drive.laptop).length) {
      try {
        const go = () => drive({ port: PORT, route: 'centre', laptop: true });
        let r = await go();
        if (summarise(r).busyFrom !== 'profile') r = await go();
        const next = { ...summarise(r), errors: r.errs.slice(0, 5), slow: r.slow, doubles: r.doubles || 0, pace: r.pace };
        // (the one that counts is the drive shown everywhere, the other goes beside it; a first drive that broke off is a page error)
        if (laptop.counts(first) || (first && !laptop.counts(next))) first.again = next;
        else {
          if (first) next.again = first; else next.errors.push(out.driveReport.laptop[0]);
          out.drive.laptop = next; out.driveReport.laptop = report(r, 12).slice(3);
        }
      } catch (e) { console.warn(`the second laptop drive failed: ${e.message}`); }
    }
  } finally {
    await browser?.close();
    vite.kill();
  }

  // ---- compare with the budget
  const checks = [
    ['phone canvases at DRIVE', out.phone.drive?.canvas, budget.phone.driveCanvasMB],
    ['phone graphics card at DRIVE', out.phone.drive?.gl, budget.phone.driveGlMB],
    ['phone JS heap at DRIVE', out.phone.drive?.heap, budget.phone.driveHeapMB],
    ['phone total at DRIVE', out.phone.drive && out.phone.drive.canvas + out.phone.drive.gl + out.phone.drive.heap, budget.phone.driveTotalMB],
    ['phone peak in the 5 s after DRIVE, garbage included', out.phone.driveSpike, budget.phone.driveSpikeMB],
    ['phone graphics card peak in a map jump', out.phone.jump?.glPeak, budget.phone.jumpGlPeakMB],
    ['phone graphics card growth after 3 car changes and back to the first car', out.phone.cars && out.phone.cars.gl - out.phone.drive.gl, budget.phone.carChangeGrowthMB],
    ['phone graphics card peak during the car changes', out.phone.cars?.glPeak, budget.phone.carChangeGlPeakMB],
  ];
  // (tools/quality-test.mjs: the level a device held and the crash guard's cap must still be there on the
  // next visit. The iPhone 13 of 21 Nov crashed again and again because an update had dropped the saved cap.)
  let lost = null;
  try {
    const t = require('child_process').spawnSync(process.execPath, [path.join(__dirname, 'quality-test.mjs')], { cwd: ROOT, encoding: 'utf8', timeout: 120000 });
    if (/^ok /m.test(t.stdout || '')) { lost = (t.stdout.match(/^FAIL.*$/gm) || []); out.levelTests = lost; lost = lost.length + (t.status && !lost.length ? 1 : 0); }
  } catch { /* stays not measured */ }
  checks.push(['new code heavier than the 16 Dec baseline (tools/light-lint.mjs)', lintOver, 0]);
  checks.push(
    ['phone total after 2 km through the centre', out.phone.centre && out.phone.centre.canvas + out.phone.centre.gl + out.phone.centre.heap, budget.phone.centreTotalMB],
    ['phone graphics card peak through the centre', out.phone.centre?.glPeak, budget.phone.centreGlPeakMB],
    ['phone total at the Raadi stage (?raadi=1)', out.phone.raadi && out.phone.raadi.canvas + out.phone.raadi.gl + out.phone.raadi.heap, budget.phone.raadiTotalMB],
    ['phone graphics card peak at the Raadi stage', out.phone.raadi?.glPeak, budget.phone.raadiGlPeakMB],
    ['phone total along Tallinn\'s Pirita-Kose lap (?tln=1)', out.phone.pirita && out.phone.pirita.canvas + out.phone.pirita.gl + out.phone.pirita.heap, budget.phone.piritaTotalMB],
    ['phone graphics card peak along the Pirita-Kose lap', out.phone.pirita?.glPeak, budget.phone.piritaGlPeakMB],
    ['phone total at DRIVE in Tallinn (?city=tallinn)', out.phone.tln && out.phone.tln.canvas + out.phone.tln.gl + out.phone.tln.heap, budget.phone.tlnDriveTotalMB],
    ["phone total after 2 km through Tallinn's old town", out.phone.tlnOldTown && out.phone.tlnOldTown.canvas + out.phone.tlnOldTown.gl + out.phone.tlnOldTown.heap, budget.phone.tlnOldTownTotalMB],
    ["phone graphics card peak through Tallinn's old town", out.phone.tlnOldTown?.glPeak, budget.phone.tlnOldTownGlPeakMB],
    ["phone total at DRIVE at Pärnu's Audru circuit (?audru=1&city=parnu)", out.phone.parnu?.drive?.total, budget.phone.prnDriveTotalMB],
    ['phone total after hops round the Audru lap and the rallycross', out.phone.parnu?.rx?.total, budget.phone.prnTracksTotalMB],
    ['phone graphics card peak round the Audru lap and the rallycross', out.phone.parnu?.tracksGlPeak, budget.phone.prnTracksGlPeakMB],
    ["phone total after 2 km more through Pärnu's centre", out.phone.parnu?.centre?.total, budget.phone.prnCentreTotalMB],
    ["phone graphics card peak through Pärnu's centre", out.phone.parnu?.centre?.glPeak, budget.phone.prnCentreGlPeakMB],
    ...[['hel', 'Helsinki'], ['hml', 'Hämeenlinna'], ['riga', 'Riga (?riga=1)']].flatMap(([c, name]) => [
      [`phone total at DRIVE in ${name}`, out.phone[c]?.drive?.total, budget.phone[c + 'DriveTotalMB']],
      [`phone total through the centre of ${name}`, out.phone[c]?.centre?.total, budget.phone[c + 'CentreTotalMB']],
      [`phone graphics card peak through the centre of ${name}`, out.phone[c]?.centre?.glPeak, budget.phone[c + 'CentreGlPeakMB']],
    ]),
    ['iPhone after a timed lap of Pirita-Kose (?tln=1): total', out.phone.lap?.kose?.total, budget.phone.koseLapTotalMB],
    ['iPhone on a timed lap of Pirita-Kose: the most on the way, garbage included', out.phone.lap?.kose?.most, budget.phone.koseLapMostMB],
    ["iPhone after a timed lap of Pärnu's Audru circuit: total", out.phone.lap?.audru?.total, budget.phone.audruLapTotalMB],
    ['iPhone on a timed lap of Audru: the most on the way, garbage included', out.phone.lap?.audru?.most, budget.phone.audruLapMostMB],
    ["iPhone after a timed lap of Tartu's Toomemägi: total", out.phone.lap?.toome?.total, budget.phone.toomeLapTotalMB],
    ['iPhone on a timed lap of Toomemägi: the most on the way, garbage included', out.phone.lap?.toome?.most, budget.phone.toomeLapMostMB],
    ["iPhone through Tartu's centre, out to the ERM and back with H: the most on the way, garbage included", out.phone.across?.most, budget.phone.jumpMostMB],
    ['iPhone back in the centre with H after the ERM: total', out.phone.across?.back, budget.phone.jumpBackTotalMB],
    ["iPhone on a 2.3 km jump off the ERM's roof: the most on the way, workers and garbage included", out.phone.flight?.most, budget.phone.flightMostMB],
    ['iPhone landed from that jump: total, workers included', out.phone.flight?.landed, budget.phone.flightLandedMB],
    ['iPhone on that jump: a car worker there in the air (s)', out.phone.flight?.carWorkerS, budget.phone.flightCarWorkerS],
    ['graphics level tests failing (saved level, crash guard)', lost, 0],
  );
  checks.push(
    ['lowest graphics level at the Riia and Turu junction: pieces drawn in a frame', out.lowest?.calls, budget.lowest.calls],
    ['lowest graphics level at the Riia and Turu junction: triangles in a frame (thousands)', out.lowest?.ktris, budget.lowest.kTriangles],
    ['lowest graphics level along the Raadi stage, the heaviest of three views: pieces drawn in a frame', out.lowestStage?.calls, budget.stageDraw.lowestCalls],
    ['lowest graphics level along the Raadi stage: triangles in a frame (thousands)', out.lowestStage?.ktris, budget.stageDraw.lowestKTriangles],
    ['top graphics level (desktop) along the Raadi stage, the heaviest of three views: pieces drawn in a frame', out.topStage?.calls, budget.stageDraw.topCalls],
    ['top graphics level along the Raadi stage: triangles in a frame (thousands)', out.topStage?.ktris, budget.stageDraw.topKTriangles],
    ['top graphics level in the Pirita lap\'s woods (Tallinn), the heaviest of three views: pieces drawn in a frame', out.topPirita?.calls, budget.piritaDraw.topCalls],
    ['top graphics level in the Pirita lap\'s woods: triangles in a frame (thousands)', out.topPirita?.ktris, budget.piritaDraw.topKTriangles],
  );
  for (const who of ['desktop', 'phone']) {
    const D = out.drive[who], B = budget.drive[who];
    checks.push(
      [`${who} drive through the centre: times the game was busy for over 0.1 s`, D?.busy100, B.busyOver100ms],
      [`${who} drive: longest the game was busy without a break (ms)`, D?.busyLongest, B.busyLongestMs],
      [`${who} drive: time in busy stretches over 50 ms (s)`, D?.busyS, B.busyS],
      [`${who} drive: gaps between frames over 0.1 s`, D?.pauses100, B.gapsOver100ms],
      [`${who} drive: game code per frame, 95th percentile (ms)`, D?.jsP95, B.jsP95Ms],
      [`${who} drive: page errors`, D ? D.errors.length : null, 0],
      // (a place queued again while its build still waited: its `built` flag is set too late, and where the
      // queue is slow to reach it the place is built several times over. Katoliku, Delta and Pepleri, 21 Nov 2026)
      [`${who} drive: building work queued twice`, D ? D.doubles : null, 0],
      // shown, not judged (budget null): see the note on the software drawing process at the top
      [`${who} drive: longest gap between frames (ms), not judged`, D?.longest, null],
    );
  }
  {
    // an ordinary office laptop through the centre (see the top)
    // (the lower of two drives; where neither counts, the figures without a limit)
    const D = out.drive.laptop, both = [D, D?.again].filter(Boolean), B = budget.drive.laptop, slow = !!D && !both.some(laptop.counts), why = slow ? ' (not judged: the machine was too slow for that laptop)' : '';
    out.laptopTooSlow = slow;
    const fig = (k) => (D ? Math.min(...both.map((x) => x[k])) : undefined), max = (k) => (slow ? null : B[laptop.FIGURES[k]]);
    checks.push(
      ['laptop drive, an office laptop through the centre: times the game was busy for over 33 ms' + why, fig('busy33'), max('busy33')],
      ['laptop drive: times the game was busy for over 50 ms' + why, fig('busy50'), max('busy50')],
      ['laptop drive: longest the game was busy without a break (ms)' + why, fig('busyLongest'), max('busyLongest')],
      ['laptop drive: game code per frame, 95th percentile (ms)' + why, fig('jsP95'), max('jsP95')],
      ['laptop drive: gaps between frames over 0.1 s' + why, fig('pauses100'), max('pauses100')],
      ['laptop drive: page errors', D ? both.reduce((a, x) => a + x.errors.length, 0) : null, 0],
      ['laptop drive: building work queued twice', D ? Math.max(...both.map((x) => x.doubles)) : null, 0],
      ['laptop drive: game code in the middle one of the frames (ms), not judged', D?.jsMedian, null],
      // (1 is a machine only as fast as that laptop: the figure goes down as the machine slows)
      ['laptop drive: how many times slower the machine was made to stand for that laptop, not judged', D?.pace?.rate, null],
    );
  }
  {
    // the lap of the race track: the short hitches and what went to the graphics card (see the top)
    const D = out.drive.lap, B = budget.drive.lap;
    checks.push(
      ['lap drive round the race track: times the game was busy for over 25 ms', D?.busy25, B.busyOver25ms],
      ['lap drive: times the game was busy for over 33 ms', D?.busy33, B.busyOver33ms],
      ['lap drive: longest the game was busy without a break (ms)', D?.busyLongest, B.busyLongestMs],
      ['lap drive: frames whose game code took over 33 ms', D?.js33, B.framesOver33ms],
      ['lap drive: house fronts painted on the way (megapixels)', D?.frontsMP, B.frontsMP],
      ['lap drive: pictures sent to the graphics card (megapixels)', D?.sentMP, B.sentMP],
      ['lap drive: frames that sent over 1.1 megapixels of pictures', D?.sent11, B.framesOver1MP],
      ['lap drive: most megapixels of pictures sent in one frame', D?.sentMax, B.mostMPInAFrame],
      ['lap drive: page errors', D ? D.errors.length : null, 0],
      ['lap drive: building work queued twice', D ? D.doubles : null, 0],
      // shown, not judged: these two move by a third from one drive to the next
      ['lap drive: times the game was busy for over 16 ms, not judged', D?.busy16, null],
      ['lap drive: frames whose game code took over 16.7 ms, not judged', D?.js17, null],
      ['lap drive: game code in a frame, the longest (ms), not judged', D?.jsMax, null],
    );
  }
  {
    // the Raadi rally stage, from the way in to past the finish (see the top)
    const D = out.drive.stage, B = budget.drive.stage;
    checks.push(
      ['stage drive, a run of the Raadi rally stage: the stage counted the run as finished (runs not finished)', D ? (D.run?.finished ? 0 : 1) : null, 0],
      ['stage drive: times the game was busy for over 25 ms', D?.busy25, B.busyOver25ms],
      ['stage drive: times the game was busy for over 33 ms', D?.busy33, B.busyOver33ms],
      ['stage drive: longest the game was busy without a break (ms)', D?.busyLongest, B.busyLongestMs],
      ['stage drive: frames whose game code took over 33 ms', D?.js33, B.framesOver33ms],
      ['stage drive: pictures sent to the graphics card (megapixels)', D?.sentMP, B.sentMP],
      ['stage drive: frames that sent over 1.1 megapixels of pictures', D?.sent11, B.framesOver1MP],
      ['stage drive: most megapixels of pictures sent in one frame', D?.sentMax, B.mostMPInAFrame],
      ['stage drive: page errors', D ? D.errors.length : null, 0],
      ['stage drive: building work queued twice', D ? D.doubles : null, 0],
      ['stage drive: times the game was busy for over 16 ms, not judged', D?.busy16, null],
      ['stage drive: game code in a frame, the longest (ms), not judged', D?.jsMax, null],
    );
  }
  {
    // Tallinn's lap (see the top): the lap's own budgets, the pictures by Pirita's own
    const D = out.drive.pirita, B = budget.drive.pirita;
    checks.push(
      ['Pirita lap drive round Tallinn\'s race track: times the game was busy for over 25 ms', D?.busy25, B.busyOver25ms],
      ['Pirita lap drive: times the game was busy for over 33 ms', D?.busy33, B.busyOver33ms],
      ['Pirita lap drive: longest the game was busy without a break (ms)', D?.busyLongest, B.busyLongestMs],
      ['Pirita lap drive: frames whose game code took over 33 ms', D?.js33, B.framesOver33ms],
      ['Pirita lap drive: pictures sent to the graphics card (megapixels)', D?.sentMP, B.sentMP],
      ['Pirita lap drive: frames that sent over 1.1 megapixels of pictures', D?.sent11, B.framesOver1MP],
      ['Pirita lap drive: most megapixels of pictures sent in one frame', D?.sentMax, B.mostMPInAFrame],
      ['Pirita lap drive: page errors', D ? D.errors.length : null, 0],
      ['Pirita lap drive: building work queued twice', D ? D.doubles : null, 0],
      ['Pirita lap drive: times the game was busy for over 16 ms, not judged', D?.busy16, null],
      ['Pirita lap drive: game code in a frame, the longest (ms), not judged', D?.jsMax, null],
    );
    {
      // the same lap driven as a phone (light mode, small pictures), by the lap's budgets as Toomemägi's
      const D = out.drive.piritaPhone, B = budget.drive.piritaPhone;
      checks.push(
        ['Pirita lap drive as a phone: times the game was busy for over 25 ms', D?.busy25, B.busyOver25ms],
        ['Pirita lap drive as a phone: times the game was busy for over 33 ms', D?.busy33, B.busyOver33ms],
        ['Pirita lap drive as a phone: longest the game was busy without a break (ms)', D?.busyLongest, B.busyLongestMs],
        ['Pirita lap drive as a phone: frames whose game code took over 33 ms', D?.js33, B.framesOver33ms],
        ['Pirita lap drive as a phone: pictures sent to the graphics card (megapixels)', D?.sentMP, B.sentMP],
        ['Pirita lap drive as a phone: frames that sent over 1.1 megapixels of pictures', D?.sent11, B.framesOver1MP],
        ['Pirita lap drive as a phone: most megapixels of pictures sent in one frame', D?.sentMax, B.mostMPInAFrame],
        ['Pirita lap drive as a phone: page errors', D ? D.errors.length : null, 0],
        ['Pirita lap drive as a phone: building work queued twice', D ? D.doubles : null, 0],
        ['Pirita lap drive as a phone: times the game was busy for over 16 ms, not judged', D?.busy16, null],
      );
    }
    for (const T of TRACK_DRIVES) {
      const name = T[4];
      // the other tracks (see TRACK_DRIVES), as a desktop and as a phone, by the lap's budgets
      for (const [k, as] of byDevice(T)) {
        const D = out.drive[k], B = budget.drive[k], n = as ? name.replace(/ drive.*/, ' drive') + as : name;
        checks.push(
          [`${n}: times the game was busy for over 25 ms`, D?.busy25, B.busyOver25ms],
          [`${n}: times the game was busy for over 33 ms`, D?.busy33, B.busyOver33ms],
          [`${n}: longest the game was busy without a break (ms)`, D?.busyLongest, B.busyLongestMs],
          [`${n}: frames whose game code took over 33 ms`, D?.js33, B.framesOver33ms],
          [`${n}: pictures sent to the graphics card (megapixels)`, D?.sentMP, B.sentMP],
          [`${n}: frames that sent over 1.1 megapixels of pictures`, D?.sent11, B.framesOver1MP],
          [`${n}: most megapixels of pictures sent in one frame`, D?.sentMax, B.mostMPInAFrame],
          [`${n}: page errors`, D ? D.errors.length : null, 0],
          [`${n}: building work queued twice`, D ? D.doubles : null, 0],
          [`${n}: times the game was busy for over 16 ms, not judged`, D?.busy16, null],
        );
      }
    }
    for (const [lap, name] of [['kose', 'Pirita-Kose'], ['velo', 'velodrome'], ['kosePhone', 'Pirita-Kose (a phone)'], ['audru', 'Audru circuit (Pärnu)'], ['rx', 'Audru rallycross (Pärnu)'], ['rapla', 'Rapla kart track (Rapla)']]) {
      // Tallinn's laps hotlapped (see the top)
      const H = out.hotlap?.[lap], B = budget.hotlap;
      checks.push(
        [`${name} hotlap, two timed laps: building jobs queued on the second lap`, H?.laterJobs, B.laterJobs],
        // (the Audru circuit's sharp ground is kept while lapping, main.js groundKept, 9 Dec 2026: 80 megapixels came back on
        // each lap before; judged, so that the hold going is seen)
        lap === 'audru' || lap === 'rx' || lap === 'rapla' ? [`${name} hotlap: megapixels of pictures sent to the graphics card on the second lap (its sharp ground is kept while lapping)`, H?.laterMP, budget.hotlapAudru.laterMP]
          : [`${name} hotlap: megapixels of pictures sent to the graphics card on the second lap (the map's sharp ground comes back each lap), not judged`, H?.laterMP, null],
        [`${name} hotlap: the map's ground tiles loaded again on the second lap, not judged`, H?.laterGround, null],
        ...(lap === 'audru' || lap === 'rx' || lap === 'rapla' ? [[`${name} hotlap: the copies near the car (street furniture, houses' parts) laid again on the second lap`, H?.laterNear, budget.hotlapAudru.laterNear]] : []),
        [`${name} hotlap: lists of leaves, steam and the like near the car written again on the second lap, not judged`, H?.laterRefills, null],
        [`${name} hotlap: those lists' time on the second lap (ms), not judged`, H?.laterRefillMs, null],
        [`${name} hotlap: those lists' longest step (ms), not judged`, H?.laterRefillMost, null],
        [`${name} hotlap: pieces added to the scene on the second lap`, H?.laterAdds, B.laterAdds],
        [`${name} hotlap: triangles of places' pieces built on a lap over 600 m from it and under 2% of the view`, H?.farTris, B.farTris],
        [`${name} hotlap: triangles of models made on a lap and never put in the scene (parked cars' models on their way), not judged`, H?.unplacedTris, null],
        [`${name} hotlap: the timed lap running on the second lap (share), not judged`, H?.running?.[1], null],
        [`${name} hotlap: on the graphics card after two laps (MB${lap === 'kosePhone' ? '' : ', a desktop'}), not judged`, H?.card?.[1]?.MB, null],
        ...(lap === 'kosePhone' ? [[`${name} hotlap: page memory (scripts) after two laps (MB), not judged`, H?.card?.[1]?.heapMB, null]] : []),
      );
    }
    const T = out.tlnSpots, C = budget.tlnSpots;
    checks.push(
      ['Tallinn map spots, a jump to three and 20 s on: most megapixels of pictures sent inside one drawing after GETTING READY', T?.mostMPInDrawing, C.mostMPInDrawing],
      ['Tallinn map spots: most model sent inside one drawing after GETTING READY (MB)', T?.mostMBInDrawing, C.mostMBInDrawing],
      ['Tallinn map spots: shader programs first used inside a drawing after GETTING READY, the three together', T?.programsInDrawing, C.programsInDrawing],
      ['Tallinn map spots: page errors', T ? T.errors.length : null, 0],
      ['Tallinn map spots: frames whose game code took over 25 ms after GETTING READY, not judged', T?.over25, null],
      ['Tallinn map spots: the longest frame under GETTING READY (ms), not judged', T?.grLongest, null],
      ['Tallinn map spots: the longest GETTING READY after a jump (s), not judged', T?.readyLongest, null],
    );
    const M = out.mapPan, P = budget.mapPan;
    checks.push(
      ['the big map dragged (Tallinn, phone, processor x4): the map\'s own work per frame (ms)', M?.mapMs, P.mapMsPerFrame],
      ['the big map dragged: the longest frame (ms)', M?.worst, P.longestFrameMs],
      ['the big map dragged: page errors', M ? M.errors : null, 0],
      ['the big map dragged: frames a second, not judged', M?.fps, null],
      ['the big map dragged: a tile painted (ms), not judged', M?.tileMs, null],
    );
  }
  {
    // a lap with the drawing on (see the top)
    const D = out.drawn?.rapla, B = budget.drawn;
    checks.push(
      ['Rapla kart track, a lap with the drawing on: shader programs linked inside a drawing', D?.programsInDrawing, B.programsInDrawing],
      ['Rapla kart track, a lap with the drawing on: megapixels of pictures sent inside a drawing', D?.picturesInDrawingMP, B.picturesInDrawingMP],
      ['Rapla kart track, a lap with the drawing on: page errors', D ? D.pageErrors : null, 0],
      ['Rapla kart track, a lap with the drawing on: models sent inside drawings (MB), not judged', D?.buffersInDrawingMB, null],
      ['Rapla kart track, a lap with the drawing on: the most of them in one frame (KB), not judged', D?.buffersMostInAFrameKB, null],
    );
  }
  // the busiest code in the browser's fast code (see the top): V8's best compiler takes no function over 60 KB of bytecode
  checks.push(
    [`a lap of Rapla's kart track, the page's biggest function that runs often${out.code?.biggest ? ` (${out.code.biggest})` : ''}: KB of bytecode`, out.code?.biggestKB, budget.code.biggestFunctionKB],
    [`a lap of Rapla's kart track, the most times one function was thrown out of compiled code${out.code?.mostThrownOutName ? ` (${out.code.mostThrownOutName})` : ''}`, out.code?.mostThrownOut, budget.code.mostThrownOut],
    [`every car arriving as another player's (Hämeenlinna as a phone and a computer, Tallinn as a phone): shader programs made after the start${out.carKinds?.who.length ? ` (${out.carKinds.who.join(', ')})` : ''}`, out.carKinds?.cars ? out.carKinds.made : null, budget.carKinds.programs],
    ['a lap of Rapla\'s kart track for the fast code: page errors', out.code ? out.code.pageErrors : null, 0],
  );
  {
    // many players online (see the top)
    const D = out.crowd, B = budget.crowd;
    checks.push(
      ['60 players online: times the online code kept the page busy for over 5 ms in 40 s', D?.online5, B.onlineOver5ms],
      ['60 players online: the online code\'s most in one stretch (ms)', D?.onlineMax, B.onlineLongestMs],
      ['60 players online: page errors', D ? D.errors.length : null, 0],
      ['60 players online: the online code per frame (ms), not judged', D?.onlineMsPerFrame, null],
      ['60 players online: times the game was busy for over 25 ms, not judged', D?.busy25, null],
    );
    const R = out.crowdRace;
    checks.push(
      ['a race of 30, 60 online: times the online code kept the page busy for over 5 ms in 30 s', R?.online5, B.onlineOver5ms],
      ['a race of 30: the online code\'s most in one stretch (ms)', R?.onlineMax, B.onlineLongestMs],
      ['a race of 30: page errors', R ? R.errors.length : null, 0],
    );
  }
  {
    // new kinds of car in a crowd (see the top)
    const D = out.newCars, B = budget.newCars;
    checks.push(
      ['new kinds of car, 60 online: frames that sent over 3 MB of model to the graphics card', D?.framesOver3MB, B.framesOver3MB],
      ['new kinds of car: page errors', D ? D.errors.length : null, 0],
      ['new kinds of car: most model in one frame (MB), not judged', D?.mostMBInAFrame, null],
      ['new kinds of car: most pictures in one frame (megapixels), not judged', D?.mostMPInAFrame, null],
    );
  }
  {
    // 30 cars arriving at Rapla's KART (see the top)
    const D = out.arrival, B = budget.arrival;
    checks.push(
      ['30 cars arriving at Rapla: shader programs made meanwhile', D?.programs, B.programs],
      ['30 cars arriving at Rapla: frames that sent over 3 MB of model to the graphics card', D?.framesOver3MB, B.framesOver3MB],
      ['30 cars arriving at Rapla: times the online code kept the page busy for over 5 ms in 50 s', D?.online5, B.onlineOver5ms],
      ['30 cars arriving at Rapla: the online code\'s most in one stretch (ms)', D?.onlineMax, B.onlineLongestMs],
      ['30 cars arriving at Rapla: drivers missing', D ? 30 - D.came : null, 0],
      ['30 cars arriving at Rapla: page errors', D ? D.errors.length : null, 0],
      ['30 cars arriving at Rapla: times the game was busy for over 25 ms, not judged', D?.busy25, null],
    );
  }
  {
    // shaders the iPhone way (see the top)
    const S = out.shaders, B = budget.shaders;
    checks.push(
      ['phone, shaders built the iPhone way: programs first used inside the drawing of a frame after DRIVE', S?.inDrawing, B.inDrawing],
      ['phone, shaders built the iPhone way: most such programs in one frame', S?.mostInOneFrame, B.mostInOneFrame],
      ['phone, shaders built the iPhone way: page errors', S ? S.errors.length : null, 0],
    );
  }
  {
    // a new phone's first minutes on AUTO (see the top)
    const F = out.firstMinutes, B = budget.firstMinutes;
    checks.push(
      ["a new phone's first minutes on AUTO: shadow settings switched while driving", F?.shadowSwitchesDriving, B.shadowSwitchesDriving],
      ["a new phone's first minutes: shader programs first used inside a drawing while driving", F?.programsInDrawing, B.programsInDrawing],
      ["a new phone's first minutes: most megapixels of pictures sent inside one drawing", F?.mostMPInOneDrawing, B.mostMPInOneDrawing],
      ["a new phone's first minutes: the biggest picture sent (megapixels)", F?.biggestMP, B.biggestMP],
      ["a new phone's first minutes: new shader programs while driving, not judged", F?.programs, null],
      ["a new phone's first minutes: frames of 29 ms and more while driving (each new program waits 40 ms), not judged", F?.lateFrames, null],
      ["a new phone's first minutes: page errors", F ? F.errors.length : null, 0],
    );
  }
  {
    // a car change at the velodrome with others about, as a phone (see the top)
    const C = out.carChange, B = budget.carChange;
    checks.push(
      ['a car change at the velodrome, as a phone: shader programs first used inside a drawing while driving', C?.programsInDrawing, B.programsInDrawing],
      ['a car change at the velodrome: megapixels of pictures sent inside drawings from the change on', C?.changeMPInDrawing, B.changeMPInDrawing],
      ['a car change at the velodrome: frames of 29 ms and more after DRIVE, not judged', C?.lateAfter, null],
      ['a car change at the velodrome: page errors', C ? C.errors.length : null, 0],
    );
  }
  out.machine = await watch.stop();
  if (out.machine) checks.push(['the machine: processor cores taken by other work during the check, on average (over 0.5: run it again alone), not judged', out.machine.othersAvg, null]);
  console.log(`perf budget, commit ${out.commit}, ${out.when}`);
  for (const [name, v, max] of checks) {
    const bad = v == null || (max != null && v > max);
    if (bad) out.over.push(name);
    out.checks.push({ name, figure: v ?? null, budget: max, ok: !bad });
    console.log(`${bad ? 'OVER' : max == null ? 'info' : 'ok  '} ${name}: ${v ?? 'not measured'}${max == null ? '' : ` (budget ${max})`}`);
  }
  if (out.tlnSpots) console.log(`Tallinn map spots ${JSON.stringify(out.tlnSpots.each)}`);
  if (out.hotlap) console.log(`Tallinn, Audru and Rapla hotlaps ${JSON.stringify(out.hotlap)}`);
  if (out.drawn?.rapla) console.log(out.drawn.rapla.lines.join('\n'));
  if (out.code) console.log(out.code.lines.join('\n'));
  for (const who of ['desktop', 'phone', 'laptop', 'lap', 'stage', 'pirita', 'piritaPhone', ...TRACK_DRIVES.flatMap((T) => byDevice(T).map(([k]) => k))]) {
    const D = out.drive[who];
    if (D) console.log(`${who} drive ${JSON.stringify({ km: D.km, seconds: D.seconds, frames: D.frames, jsMedian: D.jsMedian, jsP95: D.jsP95, jsP99: D.jsP99, busy50: D.busy50, busy100: D.busy100, busyLongest: D.busyLongest, busyS: D.busyS, busyFrom: D.busyFrom, busy16: D.busy16, busy25: D.busy25, busy33: D.busy33, js17: D.js17, js33: D.js33, jsMax: D.jsMax, sentMP: D.sentMP, sent11: D.sent11, sent22: D.sent22, sentMax: D.sentMax, frontsMP: D.frontsMP, ...(D.run ? { run: D.run } : {}), ...(D.pace ? { pace: D.pace } : {}), gaps50: D.pauses50, gaps100: D.pauses100, longestGap: D.longest, gapsS: D.frozen })}`);
    if (D?.errors.length) console.log(`${who} drive errors: ${D.errors.join(' | ')}`);
    // what ran in the busy stretches, when a drive figure is over (or the drive failed)
    const track = TRACK_DRIVES.find(([w]) => who === w || who === w + 'Phone'), phone = who.endsWith('Phone');
    const said = track ? track[4].replace(/ drive.*/, ' drive') : who.startsWith('pirita') ? 'Pirita lap drive' : who + ' drive';
    if (out.over.some((n) => n.startsWith(said) && ((who !== 'pirita' && !track) || n.includes('as a phone') === phone)) && out.driveReport[who]) console.log(`what the page was busy with on the ${who} drive:\n` + out.driveReport[who].join('\n'));
  }
  if (out.machine) console.log(`the machine ${JSON.stringify(out.machine)}`);
  if (out.machine?.busy) console.log(`THE MACHINE WAS BUSY WITH OTHER WORK DURING THIS RUN: ${out.machine.othersAvg} of its ${out.machine.cores} processor cores on average, over one core for ${out.machine.busySecs} s. The timing figures (the drives, the online parts) and the phone's memory through the centre read higher than they are. Run the check again alone (--force) before blaming a commit.`);
  if (out.drive.laptop?.again) {
    const A = out.drive.laptop.again;
    console.log(`the laptop's other drive (a figure is over when it is over both times) ${JSON.stringify({ ...Object.fromEntries(Object.keys(laptop.FIGURES).map((k) => [k, A[k]])), busyFrom: A.busyFrom, pace: A.pace, errors: A.errors })}`);
  }
  if (out.laptopTooSlow) console.log('THE MACHINE WAS TOO SLOW TO STAND FOR AN OFFICE LAPTOP: the laptop drive\'s figures are shown and not judged. Drive it again at another hour (node tools/freeze-profile.cjs route=centre laptop).');
  if (out.crowd) console.log(`60 players online ${JSON.stringify(out.crowd)}`);
  if (out.crowdRace) console.log(`a race of 30 ${JSON.stringify(out.crowdRace)}`);
  if (out.newCars) console.log(`new kinds of car in a crowd ${JSON.stringify(out.newCars)}`);
  if (out.arrival) console.log(`30 cars arriving at Rapla ${JSON.stringify(out.arrival)}`);
  if (out.firstMinutes) console.log(`a new phone's first minutes ${JSON.stringify(out.firstMinutes)}`);
  if (out.carChange) console.log(`a car change at the velodrome ${JSON.stringify(out.carChange)}`);
  if (out.over.some((n) => n.startsWith('a race of 30')) && out.crowdRaceReport) console.log(`what the page was busy with, a race of 30:\n${out.crowdRaceReport}`);
  if (out.over.some((n) => n.startsWith('30 cars')) && out.arrivalReport) console.log(`what the page was busy with, 30 cars arriving at Rapla:\n${out.arrivalReport}`);
  if (out.over.some((n) => n.startsWith('60 players')) && out.crowdReport) console.log(`what the page was busy with, 60 players online:\n${out.crowdReport}`);
  if (out.phone.errors?.length) console.log('page errors:', out.phone.errors.slice(0, 5).join(' | '));
  console.log('lowest level', JSON.stringify(out.lowest));
  console.log('Raadi stage drawn', JSON.stringify({ lowest: out.lowestStage, top: out.topStage }));
  console.log('Pirita woods drawn', JSON.stringify(out.topPirita));
  console.log('phone', JSON.stringify({ menu: out.phone.menu, driveSpike: out.phone.driveSpike, drive: out.phone.drive, cars: out.phone.cars, jump: out.phone.jump, across: out.phone.across, flight: out.phone.flight, raadi: out.phone.raadi, tallinn: out.phone.tln, tallinnOldTown: out.phone.tlnOldTown, parnu: out.phone.parnu }));
  if (out.over.some((n) => n.startsWith('phone ') && !n.startsWith('phone drive'))) console.log('biggest canvas makers at DRIVE:\n' + (out.phone.canvases || []).join('\n'));
  if (out.over.some((n) => n.includes('through the centre'))) console.log('biggest canvas makers after the centre:\n' + (out.phone.centreCanvases || []).join('\n'));
  if (out.over.some((n) => n.includes('Tallinn'))) console.log("biggest canvas makers after Tallinn's old town:\n" + (out.phone.tlnCanvases || []).join('\n'));
  if (out.over.some((n) => n.startsWith('phone') && (n.includes('Pärnu') || n.includes('Audru')))) console.log("biggest canvas makers after Pärnu's centre:\n" + (out.phone.parnuCanvases || []).join('\n'));
  for (const [c, name] of [['hel', 'Helsinki'], ['hml', 'Hämeenlinna'], ['riga', 'Riga']]) if (out.over.some((n) => n.startsWith('phone') && n.includes(name))) console.log(`biggest canvas makers after the centre of ${name}:\n` + (out.phone[c + 'Canvases'] || []).join('\n'));
  if (out.over.some((n) => n.includes('Raadi stage') && n.includes('phone'))) console.log('biggest canvas makers at the Raadi stage:\n' + (out.phone.raadiCanvases || []).join('\n'));
  if (out.over.some((n) => n.startsWith('phone') && n.includes('Pirita'))) console.log('biggest canvas makers along the Pirita lap:\n' + (out.phone.piritaCanvases || []).join('\n'));
  if (out.levelTests?.length) console.log(out.levelTests.join('\n'));
  try {
    fs.mkdirSync(path.dirname(STAMP), { recursive: true });
    const d = out.phone.drive;
    fs.writeFileSync(STAMP, JSON.stringify({ when: out.when, commit: out.commit, over: out.over, busy: !!out.machine?.busy, total: d ? d.canvas + d.gl + d.heap : null, full: out }, null, 1));
  } catch (e) { console.warn('could not save the last-run note:', e.message); }
  const json = opt('--json');
  if (json) fs.writeFileSync(json, JSON.stringify(out, null, 1));
  process.exit(out.over.length ? 1 : 0);
})().catch((e) => { console.error(e); process.exit(2); });
