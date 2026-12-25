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

Colours: `src/sky/styles.js` has all of them, one set a style (`&sky=pearl`, `copper`, `ember`, `neon`, `red+sun`, `aurora`; the SKY pill while driving; `&skyold=`
how much of the old sky's colours the evening has). A city's pages open with its `SKY_FIRST` (`src/cities/<city>.js`: Hämeenlinna and Helsinki AURORA, Riga ROSE), else EVENING. `skylab.html?sky=2` shows one, `__sky('sky', 3)` in its console the next.
A style may bring values of the look with it (`look: { sunh: 20, ... }`, the names of the sliders of `?tune=1`; `src/sky/themes.js` puts them on and gives the page's own back) and
belong to one city (`own: 'riga'`; Riga's five themes, picked by its `SKY_THEMES`): then it is a theme, and other cities' SKY pills go past it.
