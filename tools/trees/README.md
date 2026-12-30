# The trees and bushes of the new look (24 Dec 2026)

Martin, for Helsinki: "Research tree types and bushes, feel fre to reinvent them to make it phtoorealistic. Rays coming trhough small gaps between
the leaves and painting the shadows ion the ground." Drawn in Finland's cities and Riga behind their keys, and in Estonia's for everyone since 26 Dec 2026 (`FIN_LOOK`, `NEW_TREES` in `src/city.js`; `&newtrees=0` the painted ones).
In Tallinn a spruce by the Pirita-Kose lap whose boughs would reach over the road is the spruce without its lowest boughs, the rest short on the road's side (`byRoad` in `src/trees/index.js`).
A page asks for the files as it starts (2.3 MB on a phone, 6.6 on a computer, packed as they are) and waits for them behind its loading bar, 20 s more than for the map at most (`treesBy`): then, or when a file is refused, the painted
trees stand there. `node tools/trees/late-test.mjs [q=city=tartu]` (dev server, a minute) holds that.

Kinds, by the city's own tree statistics (https://www.hel.fi/static/hkr/julkaisut/2007/puutilasto2007.pdf). A map says a kind in a tree's record with
**16 + its number** (`src/trees/kinds.js`):

| 0 | 1 | 2 | 3 | 4 | 5 | 7 | 8 | 9 | 10 |
|---|---|---|---|---|---|---|---|---|---|
| lime | silver birch | oak | aspen | spruce | pine | Norway maple | rowan, whitebeam | wych elm | ash |

11 to 14 are the **open forms** of the lime, the birch, the oak and the maple (Martin, 24 Dec 2026: "could there be some which shows more branches under the
leaves? To get more texture and also to get nice shadows as it lets more sun gom through"): the same leaves and bark (`leaves: id` in `kinds.js`, so their file is the
tree alone, 25 to 90 KB, and no picture more on the card) on a tree grown another way. Boughs bare to where the light is and as thick as what they carry, clumps of
leaves at their ends, sky between them. No map says them: `openOf` in `src/trees/index.js` stands about half of a kind's trees open, by their place, neighbours
alike more often than not. `&opentrees=0` without them. An open lime shades 36 % of its ground where the full one shades 62.

15 and 16 are the **fuller forms** of the pine and the spruce (Martin, 25 Dec 2026: "the less leaves look of the trees is super. occasionally from more far away however you
might see the tre trunk from bottom all the way to the top, perhaps a for a few trees every now and then add more leaves in front of the trunk, mor on the upperside too
perhaps?"): the same leaves and bark with sprays close round the stem on every side, more of them the higher up (`mantle` in `crown.py`; the spruce has twigs hanging across
before its stem at every whorl). A third of the pines and half the spruces, each by its own place (`FULL` in `src/trees/index.js`), so one stands among others. 26 to 81 KB a file. The spruces right
beside the Pirita-Kose road, whose boughs are cut short towards it (`byRoad`), are all made of the fuller one: their short side is the one a driver looks at.
In Riga the plain pine itself is `pine-half` (24 in `kinds.js`; 30 Dec 2026, Martin, of the wood by Biķernieki: "just afew more branches and leaves covering the trun from half way up"): its own crown, 46 sprays close
before the stem from 0.47 of the height (a phone 26) and a stem that thins inside the green (`slim`). It takes the plain one's place (`index.js`), so its far views and shadow follow by themselves and nothing more is on the card.

17 to 19 are the **old ones** of the lime, the oak and the maple (Martin, 26 Dec 2026, of ideas for Hämeenlinna and Helsinki: "big old park trees"): the same leaves again on a tree a hundred years older, and
its own wood. `oldwood.py` makes that in Blender: one skin over the stem, roots that run out over the ground, ribs up from them, burls, a hollow or two where a bough once was, the cracks of the
bark cut deeper, and in each corner how dark its corner is and how much moss and lichen it has (roots, hollows, the side away from the sun). `skin.js` (`GROWN`) grows those over the bark: no picture more.
4,600 triangles a tree (1,900 on a phone) and 58 to 135 KB a file. `oldOf` in `src/trees/index.js` says which: of the limes, elms, oaks and maples the laser saw high and wide, four in five, none within a wood; its crown is
wider then than the scan has it, up to 15 m, so over an avenue they meet. In Finland's cities alone (`OLD_TREES` in `kinds.js`; `&oldtrees=0`). The stem a car meets goes by the height, as before.
`build.py --mesh lime-old` makes one again in 15 s; `tools/leaflab.html?sp=17` shows it.
Their **bark** is a picture of its own since that day (Martin, with a photograph of an old bark: "some inspiration for a few perhaps larger and older trees?"): `/tmp/bv/bin/python tools/trees/oldbark.py`
models it in Blender (deep furrows between plates, crusts of pale lichen, sage-green lobes, cushions of moss shoot by shoot; some 4 minutes, `--draft` one) and bakes `old-bark{,-s}.bin`: how high, how
bright, and in which order lichen and moss come. How much of them a spot of a stem has is the mesh's own figure (`oldwood.py`), so one bark serves all old trees; `skin.js` follows the eye's way down into
the furrows within 16 m (a phone's 9). Its colours are lines there, for a light with little red.
22 and 23 are the **greatest**, `lime-great` and `oak-great`: 1.7 m through, 23 to 26 m high, with a broken bough or two; 18 in Helsinki, 10 in Hämeenlinna, none within 90 m of a timed lap. Which trees:
`python3 tools/trees/greats.py` picks them out of the map's own (`src/trees/greats.json`; run it after a new bake of either city's squares). They have the very old ones' crown, far views and shadow (`as`),
so a kind like them costs a stem's file (60 to 130 KB) and nothing else. A car meets as thick a stem as is drawn (`trunksNear` in `src/world/data.js`).

20 and 21 are the two **in bloom**, on Riga's pages alone (Martin, 25 Dec 2026, of twenty ideas for Riga: "Do ... 16"): a horse chestnut with its white candles and a lilac, a bush of 3 to 5 m. Their
flowers are cards of their own, upright at the twigs' ends (`blooms` in `sprays.py`), coloured by the kind's `dots`; `bloom: true` in `kinds.js` keeps the top fifth of the far views' scale for them
(`APART_BLOOM` in `views.js`: lines a page has only where such a kind is). Which trees they are: `tools/riga/bloom.py`; the petals under them: `src/world/riga/petals.js`.

A tree with an old number (0 to 6: broad or needle, from a laser scan) is given a kind by its place (`kindOf` in `src/trees/index.js`), and a crown thinner than
its kind grows is widened there.

1. `sprays.py` sets a species' leaves one by one on the last two metres of its branches, Blender lights them (`light.py`), four sprays a kind:
   two full ones and, in a broadleaf's file, two airy ones (twigs seen bare, leaves only at their ends), which `crown.py` picks by a kind's `airy`. `bark.py` its bark.
2. `crown.py` grows the stem and limbs towards the light, sets the sprays at the twigs' ends and works out how much of the sun reaches each corner from four sides and from
   above. The game picks among them by where the sun is: a lit side, a dark inside, bright gaps, and no shadow looked up.
3. `build.py` writes `public/data/trees/<kind>.bin` and `-s.bin` (phones and the lower levels: half the picture, two fifths of the triangles).

        /tmp/bv/bin/pip install bpy==5.3.1 numpy scipy pillow
        /tmp/bv/bin/python tools/trees/build.py lime oak      # some two minutes a kind; --draft to look; --mesh the crowns alone

In the game (`src/trees/`): `skin.js` and `light.js` the tree near the car; `views.js` its far form, 64 views taken as the page starts, two triangles (a kind's views are a layer of one pile of
pictures and its colours a row of one list, so a map square's far trees of all kinds are one drawing); `shade.js` its shadow, eight pictures of it as the
sun sees it, with the round flecks a low sun throws through small gaps; `bushes.js` hedges, bushes and garden shrubs from the same leaves; `grain.js` leaves over a far view near by.
An old one: `<kind>-old` with `old=dict(...)` in `crown.py` (girth, roots, burls, hollows, moss) and `aged(id, file, { sway })` in `kinds.js`.
A fuller form the same way: `<kind>-full` and `full(id, file)`.
An open form: a line `<kind>-open` in `crown.py` (`open` how far out its leaves start, `lobe` how big a clump is) and `open(id, file)` in `kinds.js`; `build.py` finds the kind's leaves by the name.
A new kind: its spray in `sprays.py`, its habit in `crown.py`, a line in `KINDS`. `tools/leaflab.html` on the dev server shows them alone (`sp=13&cam=0,1.8,17,-3,8,0&back=1` an open oak against the sun, `fleck=` how much sun its shadow lets through).

Where one wind blows over the page (`WINDY` in `src/world/wind.js`: Finland's cities and Riga; `&wind=0`) a tree bows in the very gust that lays the grass and lifts the leaves there, near and far form alike (`BOW` in
`skin.js`, in the corners' program alone), by its kind's `sway`. Its shadow stands still: the kept shadow is drawn anew every two seconds only, and would jump. Elsewhere trees sway as they did.
How far the leaves have turned is the look's `autumn` (2.5 in Finland) and what they turn to a list a city may have of its own (`kinds.js`, `HML || HEL`: straw, pale apricot, dull brown; no gold, no fire red).

## The edges of their shade (`src/world/leafedge.js`, 26 Dec 2026)

Martin, with a picture of the flecks of sun at Ahvenisto, one from another game and ten of real trees' shadows: "i like the contrast of the tree shadows on the floor. however, could this edges be more textureed so instead of a
quick blur transition, thre are leaf like transiitoins more complex ... more or less be fitting to thatr tree but you can have artistic freedome aswell to make it textured and stunning and immersive". Every city with the new
rays (`LEAF_EDGE` in `src/city.js`; `&leafedge=0` the soft edges of before).

How: one small tiling picture of sprays laid over one another, 8 m a side, in four kinds: broad leaves, small ones on thin twigs, spruce, pine (`leavesOf` in `src/trees/kinds.js` says which a tree has). A point of it says how
much of a crown has to be there before a leaf lies on that point, so where a crown thins out it is a few leaves less and not a paler grey. Every figure is as common as the next, or the shade would grow darker or lighter
(`node tools/trees/leafedge.mjs out.png` draws it and counts them). It is the fourth layer of the ground's gravel pile: that program has all of a card's 16 pictures.

- The sun's own shadow (a computer near the car; `LEAFY` in `src/trees/shade.js`) has dots of 7 cm, too coarse for a leaf and black or white only. So half of what a dot says is the leaf there and half a fixed pattern of 4 x 4
  dots: four reads over 4 x 4 of them give back how much of a crown there was, and the ground cuts the leaf anew at its own fineness (`LEAVES_LIGHTS` in `src/world/treeshade.js`). Leaves alone in the shadow's picture came
  out as torn paper. The shadow's box moves by a multiple of four dots (`dots` in `src/sunbox.js`), or the pattern would crawl.
- A phone, the lower levels and what lies past the shadow's box: the crowns' picture (`canopy.js` below) against the same leaves. Its fourth channel says which kind. That picture has
  a point each 25 cm and its crowns were made hard-edged for the rays, so the leaves are asked of three looks at it together, its own, a metre's and the five metres' one that is read there anyway, and a phone's crowns keep more of
  their thin places (`uFull` in `canopy.js`).
- The gaps all crowns have in common are read over an arm's length for it (`arms` in `gaps.js`): from a hole's own narrow rim there is no room for a leaf.
- Leaves are larger than life (`LARGE`) and lie flat, not across the sun's way (`LEAF_FLAT`): a low sun would draw them out to three times their length. Not on a bank the sun only grazes: they became lines like a map's.
- `LEAF_FAINT`: a little of the sun comes through a thick crown too, in the same leaves, so a wood's road is no flat dark.
- Whatever else throws a shadow keeps its edge.
- What lies ON the ground as a piece of its own has the same leaves (`src/world/leaftop.js`; `&leaftop=0` without; the same day, Martin: "how much of the shadows are built into the floor/track/pavement etc? ... does it take into
  account the latest leave changes"): raised pavements and their kerbs, the trams' track, paved squares, the laps' kerbs, crossings and painted lines. Until then a computer drew the shadow's plain soft edge there and a phone, which has
  no shadow picture, none of a tree's shade at all, so a kerb, a crossing or a whole pavement stood in full sun inside a dark street. The lines are the ground's own (`leafLights`, `treeShadeGround`, `dappleTop`), at the piece's own place in
  the world. Whatever is plain, drawn a little before the ground (`polygonOffset`) and lies flat gets them by itself as it is put into a group (`layUnderLeaves`); a material with lines of its own, or a see-through one, says
  `underLeaves(material)`. House walls, cars and roofs keep the soft blotches.
- Nothing of the trees' shade is painted into the ground: its pictures are made as the page starts and go along with the car. What is baked is Blender's corner shade in what was modelled there, and what is left of the air photo's own midday
  shadows (`PHOTO_CALM`, `CALM_LAP` in `src/world/terrain.js`).

What they cost the card (the same day; Martin: "any optimization can be done to decrease the cost on graphics card?"), on the software card, the picture as it was (0.02 to 0.1 of 255 in the same frame):

- The leaves stand before the lights in the ground's program (`leafLights` in `treeshade.js`): where a leaf has the whole word its four reads of the sun's shadow are the only ones, three.js's own five to seven are not done.
  Before, both were. The leaves' picture is read where there is an edge to cut and nowhere else, two reads along the slant where the card's own way took up to eight. Over a road all under trees they were some 9 % of its weight and are 2 (10 and 5 of all the ground in that view).
- The sheets in the sun's shadow pass (`LEAFY` in `shade.js`) had become 3.6 times as heavy as before the leaves, and are 1.5: most of a sheet is air, and one read of its own mean says so first.
- A phone's road under trees: 5 % for the leaves, 4 now. Its crowns' three looks made into one read were weighed: no gain, and the leaves changed.
- What the leaves ask of the crowns' picture is asked only where a leaf can show (the evening after; he, of the pavements: "optimization opportunities here aswell?"): the near look where the sun's own shadow has the word or no house has
  the sun already (`leafNear` in `treeshade.js`), the rest of the picture not at all where only houses stand inside the shadow's box. The road and what lies on it read the same lines. On a phone's page in Tallinn the leaves on the pavements
  weigh half of what they did (8.8 to 4.6 ms of a 540 ms frame), the road 5 % less, the picture the same to the bit; a computer's page, whose shadow box has the word nearly everywhere, is as it was.
- Every read inside an `if` there says its own level (`textureLod`), and the sun's shadow is read by `shadowRead` (`src/shadowread.js`): Windows takes a read that asks its neighbours out of the `if` and does it for every pixel. That goes for
  every program of the game that reads the sun's shadow, in every city: a new one takes `shadowRead` too. `?shadowread=1` shows on any machine what Windows gets.

## The sun's rays through them (`src/rays/`, 24 Dec 2026)

Martin, with a picture from a yard in Helsinki: "in some occasions the tree shadows come into view already upwards of the trees ... Also in this pic they end halfway down ... revamp the sun rays as a whole ... I would like to
see beautiful rays everywhere with nice shades too if possible on the ground. Emphasis then that they would be in more or less logical places when i see them, start not from thin air if I see them. Only enable in nonlive
maps like Finland and Riga", then "They can fully extend from the sun itself as well if possible at all. Make sure that sun angle and sun location in sky are same." And on 25 Dec: "switch live the new clouds adn sun rays look in
current live worlds, like tartu, tallinn and rapla". So in every city now (`NEW_RAYS` in `src/city.js`; `&newrays=0` the sheets of light of `src/world/sunrays.js`, `&sunrays=0` none). A square's trees are all they ask of a map.

Why the sheets could not do it: each was hung at one tree's edge, so its light began where no gap was, its end was a length and not the ground, and the sun in the sky stood a degree from the light, more once SUN HEIGHT moved the one and not the other.

What they ask of a kind of tree is the eight pictures of it as the sun sees it (`shade.js`). Estonia's painted trees (`src/world/realtrees.js`, with `&newtrees=0`) get theirs from their own leafy models at the
start (`shadePainted` in `src/trees/index.js`, a line a kind in `PAINTED`), and with them the new trees' own shadow on the ground in place of the flat picture's.

1. `gaps.js`: where the crowns let the sun through, one pattern across the sun's way for all of them (96 m, 512 px, one byte). Holes of a tree's own close each other two trees deep. Thin places 9 m apart (`NET`), so nearly every
   crown has one; 13 % of it is open. The sun's own shadow of a tree reads the same pattern (`src/trees/shade.js`), so the patch of sun is there on a computer too.
2. `canopy.js`: the crowns as the sun sees them, 384 x 256 m round the car (a phone 256 x 160), how much they take, how high they stand and how high the houses do. Cells of 32 m, each with one place in the picture wherever the car
   goes; four are drawn a frame at most, into the one of two pictures that nobody reads.
3. `light.js`: along each pixel's way (32 steps at most, a phone 24, over a quarter of the frame's width and height) the picture is asked whether the sun comes through a gap to that spot. What each line of it is for stands at its head.
   A way's steps go by the root of its length, 5 at least, and begin where a gap first counts (`uDepth.w`): most of a picture is the road and the trees near by, whose short ways add little light. How wide a step is read goes by the most
   there are. Under half the reads of 22 on every way, the same rays (25 Dec, Martin, of what the clouds and rays cost a phone: "anything that could be done to optimize hits?").
   The one that mattered most: a spot counts by what comes through there less what comes through round it, and "round it" is as wide as a third of how far it lies across the sun's way. With one width for all an opening by a near tree
   was a pale blade over half the picture.
4. On a car's paint and glass the edge of a fleck of sun is nine even reads of the sun's shadow picture (`carsoft` in `src/main.js`; `&carsoft=0`): three.js turns its five by a pattern of the screen, and in the clear coat,
   where the sun's own spark is many times brighter than white, that pattern stood as fine dots round every fleck.
5. That light is kept over the frames (`RAYS_KEPT` in `light.js`, a second small pass whose result the finish reads; Martin, with a recording from his phone at Ahvenisto: "Perhaps a touch flickery"). The built-up picture draws each frame a
   fraction of a pixel aside, so what stands at a leaf's edge is near in one frame and far in the next, and the light over the wood behind it blinked with that: soft spots all over the trees, the car standing. A frame gives a tenth
   now and the rest is the light of the frames before, moved to where it stands (its alpha says how far off it is on the whole), three tenths where it moves quickly. Standing, on a phone's page: the light goes back and forth by a
   seventeenth of what it did, the picture as little as with no rays at all. `node tools/look-test.mjs only=rays,raysPhone` holds it.
   And each frame begins its steps at another spot (`uRayStart`, 25 Dec): begun at the same spot every time, a narrow ray far off was met by one pixel's way and stepped over by its neighbour's in every frame alike, and stood
   as small squares of light before a wood. What is kept over the frames evens out only what differs from one to the next.
6. What sweeps is an even light (`uRaySweep` in `light.js`, 26 Dec; Martin, with a recording of a slow drive at Toomemägi: "perhaps the sunrays a touch flickering"). A gap goes over a pixel as quickly as the eye drives across the sun's way,
   wherever it is: far off that is a thin ray among others and the eye follows it, near by it is a band as wide as a tree, and a dark spruce beside the road went from light to dark and back some twice a second at 20 km/h. So from
   6 m across the sun's way and 3 more for each m/s (46 at most) inwards, less and less of a gap is a ray and the rest what such rays come to on the whole: the crowns 5 m round are asked how much they let through, in the same read as
   before. Its strength (0.4) is what leaves the picture as light as it was. Standing, every ray is there as before. Fading the near rays alone was tried: as calm, but a third of the light went at 50 km/h; a coarser read of the
   crowns too, which left no rays. `node tools/trees/rays-sweep.mjs` drives that stretch and says how much the light swings.

What to look at after a change: rows of trees with the sun beside the street, a lone tree, a park, a street the sun looks straight down (few rays there: they run along the row, hidden by its crowns), a yard behind houses (none, but for what
the houses let by), the same from a phone. Ahvenisto's AURORA takes its colour from the style (`air` in `src/sky/styles.js`).
