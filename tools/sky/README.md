# The sky of the new look (24 Dec 2026)

Martin, for Helsinki: "You can make a revamp to the low clouds we are using. They could also be more photorealistic and stunning, actually cloudy
like real clouds. You can research cloud types and in addition to the low clouds add medium clouds based on actual cloud type and heigths they are
seen. Also high clouds can be revamped." Drawn in every city with the richer look since 25 Dec 2026 (`FIN_LOOK`, `NEW_SKY` in `src/city.js`; `&newsky=0` without; Martin: "switch live the
new clouds adn sun rays look in current live worlds"), in Estonia's before the sky those cities have (`SKY_KEPT`: he, "sky color remains the same in estonia").

Heights as the WMO's cloud atlas has them (https://cloudatlas.wmo.int/en/some-useful-concepts-levels.html: low to 2 km, middle 2 to 7, high 5 to 13):

| what | where | made by | drawn by |
|---|---|---|---|
| cumulus from fair weather heaps to towers, stratocumulus banks | bases 1.0 to 1.5 km, 2 to 29 km away | `clouds.py` | `src/sky/realclouds.js`, one piece, 93 sheets (a phone 59) |
| torn scraps at the treetops (stratus fractus) | the look's CLOUD HEIGHT | `clouds.py` (`shred`) | `src/sky/scud.js`, a skin for `src/world/skyclouds.js` |
| altocumulus | 3.6 km | `layers.py` | `src/sky/realsky.js` |
| cirrus | 8.5 km | `layers.py` | `src/sky/realsky.js` |

A cloud is grown as a volume of water and the light walked through it from five sides (`volume.py`); the game only adds the five up by where the
sun stands. So nothing is worked out by noise in a pixel: no grain, no flicker, no squares, and less work for the card than the sheets before.

    python3 -m venv /tmp/bv && /tmp/bv/bin/pip install numpy scipy numba pillow
    /tmp/bv/bin/python tools/sky/clouds.py            # half an hour; --draft to look, --only heap0,shred1, --sheet out.png
    /tmp/bv/bin/python tools/sky/layers.py            # some minutes; --sheet out.png
    python3 tools/sky/moon.py <light map> <height map>   # some seconds; the moon's face, out of NASA's CGI Moon Kit (its head says how)

Out: `public/data/sky/*.bin` (`pack.py`: grey WebP pictures one after another), `-s` half the size for phones. The page fetches and unpacks them in a
worker and packs them for the card there (`src/sky/rgpack.js`: BC5 on a computer, EAC on a phone).

Sliders: `ccum` CUMULUS, `calto` ALTOCUMULUS, `ccir` CIRRUS (`src/tune.js`), and the low clouds' own as before. The haze takes the new sky's colour by the way one looks
(`src/sky/haze.js`). `tools/skylab.html` on the dev server shows the sky alone.

## The great clouds

Martin, the same morning: "research some of the most beautiful and stunning kinds of clouds and cloud formations and try to put them into the game
(low medium high etc)". `wonders.py` grows them the same way, `src/sky/greatclouds.js` sets them up where such a cloud stands in life (one piece of 28
sheets, one program), and a style says which it has (`great` in `src/sky/styles.js`; the evening a storm far off, one row of waves, mares' tails):

| height | formation | what makes it | style that has it whole | slider |
|---|---|---|---|---|
| low | roll cloud (volutus) | cool air pushing under warm, turning about its own length | EMBER | `g_roll` |
| low to high | storm with its anvil and pouches under it ([mamma](https://cloudatlas.wmo.int/en/clouds-supplementary-features-mamma.html)) | the tower stops at the top of the weather, 12 km, and spreads | EMBER | `g_storm` |
| low to high | supercell, the "mothership" | a storm that turns as a whole | none (a pile of plates too) | `g_mother` |
| medium | breaking waves ([fluctus](https://cloudatlas.wmo.int/en/clouds-supplementary-features-fluctus.html), Kelvin-Helmholtz) | wind faster over the layer than in it | RED SUN | `g_wave` |
| medium | jellyfish clouds (floccus virga) | small heads whose snow never comes down | COPPER, NEON | `g_jelly` |
| medium | a hole punched in the layer ([cavum](https://cloudatlas.wmo.int/en/clouds-supplementary-features-cavum.html)) | its drops froze at once and fell out of it | COPPER | in `realsky.js` (`fxD.y`) |
| high | mares' tails (cirrus uncinus) | ice falling out of its hooks through the wind | RED SUN | `g_mares` |
| high | the ring 22 degrees round the sun and its two false suns | thin ice before the sun | PEARL | in `realsky.js` (`fxD.x`) |
| highest | mother of pearl (nacreous, 15 to 25 km; [seen in Finland in winter](https://yle.fi/a/74-20137877)) | crystals all of one size | PEARL | `g_nacre` |

    /tmp/bv/bin/python tools/sky/wonders.py           # a quarter of an hour; --draft --only wave --sheet out.png to look; --pack packs what was traced

No lens clouds (altocumulus lenticularis): Martin, the same evening, with a picture of a pile of them, "lets remove this kind of clouds in general". Nothing of smooth
plates one over another comes back, and no style has the supercell since.

They are asked for last, once the rest of the sky is up, and come in over five seconds (`great.bin`; a phone `great-s.bin`). Heights and widths are true ones, so a
place in `LIST` is kilometres: a storm stands 36 km off and does not move as one drives.

Colours: `src/sky/styles.js` has all of them, one set a style (`&sky=pearl`, `copper`, `ember`, `neon`, `red+sun`, `aurora`; the SKY pill while driving; the pill and `&sky=` only with `&tune=1` beside them, or on the dev server; `&skyold=`
how much of the old sky's colours the evening has). A city's pages open with its `SKY_FIRST` (`src/cities/<city>.js`: Hämeenlinna and Helsinki AURORA, Riga STAR SILK), else EVENING. `skylab.html?sky=2` shows one, `__sky('sky', 3)` in its console the next.
A style may bring values of the look with it (`look: { sunh: 20, ... }`, the names of the sliders of `?tune=1`; `src/sky/themes.js` puts them on and gives the page's own back) and
belong to one city (`own: 'riga'`; Riga's, picked by its `SKY_THEMES`): then it is a theme, and other cities' SKY pills go past it.

## The dream clouds (Riga, 29 and 30 Dec 2026)

Martin: "for riga, draw some alternative stunningly beautiful, ethereal and a bit out of this world cloud formations and sky color theme", then "try a few more" with eleven
pictures (for looking at only), and of the twelve: "leave only after rain, teal orange, stardrift, storm heart and nebula. delete other riga presets". Formations no weather
makes, or real ones at their greatest, three sets, each a file and a piece of its own that only a page under a sky which has some asks for (`dream`, `vision`, `galaxy` in
`src/sky/styles.js`: how much of each). `src/sky/dreamclouds.js` says where they stand, `greatclouds.js` draws them all, what one set alone needs behind a `#ifdef`.

- `dreams.py` -> `dream.bin` (0.3 MB): NEBULA's pillars.
- `visions.py` -> `vision.bin` (0.9 MB; a phone 0.4): TEAL AND ORANGE's towers, STARDRIFT's wisps over a low range, STORM HEART's towers lit from inside and its bolts.
- `galaxies.py` -> `galaxy.bin`: MILKY WAY and STAR SILK, below.

      /tmp/bv/bin/python tools/sky/dreams.py --pack                                        # packs what was grown (/tmp/sky/parts); --only <cloud> grows one, a minute or four
      /tmp/bv/bin/python tools/sky/visions.py --draft --only massif --sheet /tmp/d.png     # 20 s
      node tools/sky/riga-shots.mjs <dir> milky+way views=skyline,quay                     # over the Old Town's roofs, in the game (dev server)

- A place is by how high its middle is to stand over the roofs: a driver sees the lowest 20 degrees, and what stands higher only from an open square.
- A foot under the ground is right for columns: the horizon cuts them, not the picture's own edge.
- Away from the sun a sky needs its own formations, or half the streets have none.

### The galaxy (30 Dec 2026)

Martin, with two pictures: "galaxy looks nuts. lets build on it further. lets add the vaporwave sun to the sky ... white-ish with shades that suit the theme. change up the
clouds. have some movement within the cloud formations, let them do cloudy stuff. use blender even perhaps". MILKY WAY is his first picture, STAR SILK a look of its own out of both.

- The wall and the bank are lit in Blender (`blendclouds.py`: the grown volume in Cycles, a sun of its own colour from each of six sides, light going on inside the cloud 12 times):
  a sun behind gives a thin edge of silver, which our own walk of the light drew broad and even. 4 to 8 minutes a cloud, `--draft` one.
- Nothing is thinned at a picture's edges before the light is worked out, or the thinned edge glows: its cover fades after it.
- They move in themselves: each pixel's picture is carried along a flow for half a minute and goes over into the same begun anew, each spot in its own time (`GALAXY_GLSL`).
  Silk's flow is in its picture (the way its threads run, where the others keep the light from behind). Six reads for three, no piece or program more.
- STAR SILK's star clouds (Martin, the same day: "enhance the stars", "star formations brightening and dimming"): `stars.py` -> `stars.bin`, `stars-s.bin` (a phone's), a minute and a quarter in Blender (`--draft` some seconds,
  never merged). One picture of the whole sky says where the gas glows and in which turn each place breathes, one tile has fine glowing threads and the torn wisps that fray the clouds' edges; `src/sky/starclouds.js` reads
  them in the sky's own program, the gas alone for what the cars mirror. A new star cloud is a line in `clouds` in that tool.
- Sharp at the screen's own size (Martin, the same day, of a screen 2,252 wide: "make all it (so basically hole sky) sharper, with better reso"). A picture over 80 degrees of sky is drawn out there, so: no star is in a picture,
  each is worked out in the pixel (`starGrid`: four scatters, never smaller than a dot, a big one a small disc with a sharp edge, only the cells whose star can reach the dot asked, a star anywhere in its cell: kept near the cells' middles they stood in rows); the gas and the Milky Way get their fine drawing from the tile of threads; and computers with a card of their own take
  `galaxy-l.bin`, the same clouds twice as fine each way (`galaxies.py --large`; 50 MB on the card for 17; `?skyfine=0`, `1`), phones, small chips and the lighter page what they had. In return `great.bin` comes only
  to a sky that has great clouds, which this one has not. A new cloud there is baked both ways.
- And no finer pictures than that (Martin, the same evening, of the wall before the Milky Way: "cloud edge seems still a bit off. also is it possibel t have higher reso on the cloud too?"): they have as many dots
  as the screen already, what is soft in them is Blender's own grain, and twice as fine would be 200 MB on the card. So the heaps are read askew through the torn wisps, which breaks their edges and folds up at the
  screen's own size, an edge is firm at a head and thins out between, and a cloud before the Milky Way has some of its rose light, most at its edge (`uBand` in `greatclouds.js`). Phones too; no picture or memory more,
  the clouds' own drawing a fifth heavier, under 1 % of a frame on the software card.
- The white sun is the evening's own with slits (`fxA`'s second figure: over 1 it is that much larger). Its rim and slits are one dot of the picture wide, the slits straight across the disc (`SHARP`, Riga's skies alone). Its colours, white to rose, are `WHITE_SUN` in `realsky.js`,
  not the style's `discL` and `discH`: any sky with a sun over 1 in Riga has them.

- A cloud lit through its whole body looks flat: `carved` draws its heads out from how far off each stands. A summit keeps clear of its cell's top edge, or it is cut straight.
- The lightning swells over seconds and a bolt fades in and out: never a hard flash.
- A tower's foot is brought down to the horizon by its width; hung higher it reads as a cut-out.
- `fxA[0]` 2 is a sky full of stars without northern lights, `fxC[0]` -1 a sky with no sun or moon in it.

## Under the northern lights (Helsinki and Hämeenlinna, 26 Dec 2026)

Martin, of ten elements "that would bring the jaw dropping eye bleach level up by a mile in the nrothern light settings of hämeenlinna and helsinki": the lights in
the water, the lights on the town, stars and a moon ("use the same moon location though"), mist off the water, steam out of drains and chimneys, rails that mirror the
sky "even if not that damp", lamplight through trees, on the race tracks too. All behind `?fin=1` with those cities. `src/north/` is made for the two of them (`NORTH` in
`src/city.js`); every other city's sky, water and picture are what they were.

| what | where | switch | slider (`?tune=1`) |
|---|---|---|---|
| the curtains as figures the page can ask too | `src/north/curtains.js` | `&north=0` for all of these | |
| the sky as it stands now, in one small picture | `livesky.js`, `shared.js` | | |
| the light the curtains throw on roofs, walls, streets and cars, breathing with them | `glow.js` | | `nglow` |
| the curtains, stars and the moon's path in the water | `water.js`, `clearWater` in `src/world/scenery.js` | | `nwater` |
| the colour of the moon's shine on the road: six to pick from, it opens with the first | `moonshine.js`, `SHINE` in `src/world/terrain.js` | | `moonc` |
| tram and railway rails that mirror the sky | `rails.js`, `src/world/hel/rails.js` | | `nrails` |
| stars in their magnitudes and the moon with its halo and moon dogs | `stars.js`, `src/sky/realsky.js` | | |
| the moon's own face: its seas, highlands and craters as they are (`moon.py`) | `src/sky/realsky.js` (`tN`, `uFace`), asked for in `src/sky/index.js` | | `moonf` |
| the curtains before the moon: its disc takes their colour, strongest a way up and out to nothing at a curtain's foot, whose own edge was a hard line on it (Martin, 26 Dec 2026: "should the northern lights be somewhat before the moon?", then "a fade from top down of the aurora end") | `src/sky/realsky.js` (`uFace.z`), `northVeil` in `src/north/curtains.js` | | `moonn` |
| the street lamps' light through leaves, computers | `src/lamplight.js`, laid on in `src/temporal.js` | `&lamplight=0` | `leafy` |
| wide soft shade in the corners, worn edges | `src/corner.js` (`deep`), laid on in `src/temporal.js` | `&deep=0` | `corner`, `deep`, `edges` |
| streets a little darker towards the bottom | `wFall` in `src/world/rooms.js` | `&rooms=0` | `fall`, `wear` |
| a wall not one flat tone from end to end | `src/world/alongwall.js` | `&alongwall=0` | `along` |
| lamps that throw shadows of posts, signs, bins, parked cars, barriers, computers | `stand` in `src/lamplight.js` | `&lampshade=0` | `leafy` |
| the window bars' shadow in the light on the pavement | `src/world/alive.js` | `&alive=0` | `rooms` |
| the moon's shadows sharp near and soft far, the tram wires' too, computers | `SOFT_FAR` in `src/main.js`, `wireShade` in `src/world/hel/rails.js` | `&softfar=0` | `soft` |
| steam, iron lids, mist on the water | `air.js`, `helair.js`, `hmlair.js` | `&ambience=0` | `steam`, `river` |
| the lamps of every car that is driven, and what they light | `src/cars/carlights.js`, laid on in `src/temporal.js` (`CARLIT`) | `&carlights=0`, `&carstone=0` (their light smooth on the road) | `clights` |
| what shows of the cars' light in the air: two soft beams before each car, a touch of rays in them, blue and lilac as the car nods, leans and turns, an even glow in mist, steam, smoke, dust and whirled up leaves | `CAR_AIR` in `src/cars/carlights.js`, worked out in the light's small pass (`src/look.js`); how thick the air is: `src/thickair.js` | `&carrays=0` | `clrays` |

- The town's light is one `LightProbe`: nine colours a page, in the scene from the start (put in later it would give every lit surface another program). Half of the sky's
  even light goes for it, so nothing is lighter for it but goes with the curtains. No bright green lies on the ground: what lies flat takes the curtains' violet and blue,
  walls the teal of their feet (Martin, 24 Dec: "reduce just a touch the greenness in the world (but leave it in the sky etc)").
- The lamps' light is worked out from the frame's own depths at half its size: the 12 nearest lamps, for each the three trees that stand most in its way (crown and
  stem as simple bodies, the leaves one picture, `python3 tools/north/leafshade.py`), and the cars that drive. It is laid on where the frame is built up, never on the frame
  itself, or what is kept over the frames would be lit again and again; what is brighter than a painted surface can be (a lamp, the moon's path) takes little of it.
- Light and shade in the corners (Martin, 26 Dec: "play more with the light and shade too? like more shady on edges where road meets wall etc? ... just somethign logical, but which would
  increase complexity in the view?", then of nine ways and a trial picture "do all 1-9 but reduce the dirtyness effect by a bit. also reduce the bottom ogf the houses going that dark").
  Nothing of it is painted on anything or known of a thing: it comes out of the frame's depths, so a new wall, kerb, step or barrier has it by itself. `src/corner.js` looks at as many
  points as before; every other one looks 4 m round for the broad shade where a floor meets a wall (half as much on the wall as on the ground before it, or a house's foot is black), the
  rest close by, and none counts what stands out of a wall by a few centimetres: that halo round each casing was the dirt he saw. An edge that stands out is worn lighter within 24 m.
  WORN WALLS went from 1 to 0.7 with it. A foot shade of its own for a new thing would be there twice.
- What stands in a lamp's way is asked of what is there (`lampStands` in `src/main.js`: the props' posts, the parked cars, the solids beside the road under 2.3 m, or as `high` says), four
  posts and three boxes a lamp, one lamp a quarter of a second. A wall of a track that is drawn higher or lower than the car meets it says `high` on its solid.
- The moon's shadow (`SOFT_FAR`): two reads some way along the light ask how far off what stands in it is, and the five reads three.js has go as wide as that asks. The pattern turns each
  frame and is only even in the picture built up over several, so it is off without that one. Lines cast nothing in three.js: the tram wires are thin strips in the shadow pass alone.
- Covers and drains: `tools/riga/covers.py` for either city (its head and `tools/north/covers-clear.py` say how), from open street photographs: 34,000 seen in
  Helsinki, 1,400 in Hämeenlinna, the streets nobody photographed by the city's own habit. `src/world/steamplaces.js` says where steam rises, for any city; a thing by hand
  is a row of `own` in `helair.js` or `hmlair.js`. The lids are the Thunder circuit's own, from Blender (`src/world/lids.js`).
- Low mist comes ashore: `air.js` puts the page's low mist's thicker spot at the nearest bank of mist on the water, or in a hollow (`HOLLOWS`: Vantaa's kart track).
- The cars' lamps (Martin, 26 Dec: "build also back and front lights to be working on all cars? nothing dramatic"): no light of three.js's, no picture, no second drawing. What
  they light is worked out in the pass that lays the street lamps' light on, but by itself: a pixel's depth says where it stands before our car and the two others nearest the
  camera (one on a phone and the middle rungs, on the bottom ones ours alone), and a low beam, a breath of red and the white of the reverse are a few figures of that place
  (`beam`). It goes along with the cars, so it lies on the frame's own part, and what is kept is brought from the light it was kept in to the light of now (`turned`): laid on at
  the end, as the street lamps' is, it trailed. A pixel asks only the cars whose light can reach its depth (`uBeamZ`). The lamps themselves are one piece of quads for all cars, by
  each kind's line in `LAMPS`; their strengths are one list (`S`). How strong the whole is goes by the sky style's haze (`night`).
  He, that afternoon: "make them more led color, an perhaps abit of a neony blue and purple touchj, very subtle. make the fron lights throw a little less light. also use the same or dimilar
  stoney look for the ligth it throws on the tarmac if it makes sense? review all rear ligths. check logical places for the rear and back lights to work. also have some back light on all the time, but
  of course a lot less intense as the brake lights. do no tlet braek lights and regular rear ligths go over the corner signal lights". So:
  - The glass is an LED's white with violet at its edges, their light on the road a fifth less. The film finish turns a plain white cream (its warm print, its warm bloom over what reaches the top of
    the picture), so the white is written far bluer than it shows and never up to the top (`TINT`, and `LED`, `LED_SCAN` for a model's own lamps, before the tone curve).
  - On tarmac and stone the light is broken up by the ground's own stones, at the very spots where the moon's shine shows them (`stoneAt`, read out of the ground's pile of pictures), one probe a
    read at a level said outright: along the slant, as the ground itself reads them, they weighed more than all else in that pass together. Before our car alone they are 12 ms now and all its light 27 of a
    frame of 1,400 on the software card, with two more cars' light on the road 28 and 60.
  - All 19 kinds were looked at square on from behind with a grid over them: what is red all the time, what the brakes light and where the reverse is are three places in each car's line. The red all
    the time is an eighth of the brakes'. A red over some 0.8 comes out of the tone curve orange, so the brakes stay under it. The scans of the Audi 200 and the LFA had their amber signals in the lit
    picture of their lamps: `python3 tools/bake/car-signals.py` took the light out there (in every city; `check` counts what is left).
- What hangs in the air (steam, mist) takes a little of the curtains' colour and breathes with them.
- The steam there is a look of its own, Finland's alone (`src/world/steamrise.js`, handed to `src/world/steam.js` as `rise`; Riga keeps the file's own), in three kinds (Martin, 26 Dec: "a
  bit perhaps copy paste and repeating some elementss? ... a prgression ... more milky parts and longer flowing lines? ... 2-3 alternatives"): RISE (jets out of the lid's holes, milk, long
  lines, gone), SILK (long lines that wind round each other), MILK (a soft low body). One program for all three, by how much of each part stands at the foot, half way and at the head
  (`FORM`). He, the same day: "every 10th manhole cover has the current amount and all others less with varied degrees", then "all three types of steam with almost similar
  frequncey. but keep the varied amount": `share` there gives each cover and drain its own by where it lies: one in ten as strong as before, the rest anything from a breath to half, the
  three kinds nearly as often; chimneys and vents are RISE as they were. Never read the mist's noise straight up a column: that picture comes round every metre or so and the same
  tuft stood over itself. `tools/steamlab.html` (dev server) shows them alone: `form=0` to `2`, `form=street&each=40` as a street has them, `t=` the second, `chim`, `phone`, `old` the first one.
