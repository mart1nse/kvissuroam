# The sky of the new look (24 Dec 2026)

Martin, for Helsinki: "You can make a revamp to the low clouds we are using. They could also be more photorealistic and stunning, actually cloudy
like real clouds. You can research cloud types and in addition to the low clouds add medium clouds based on actual cloud type and heigths they are
seen. Also high clouds can be revamped." Drawn in Finland's cities behind `?fin=1` (`FIN_LOOK`, `NEW_SKY` in `src/city.js`; `&newsky=0` without).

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

Colours: `src/sky/styles.js` has all of them, one set a style (`&sky=pearl`, `copper`, `ember`, `neon`, `red+sun`, `aurora`; the SKY pill while driving; `&skyold=`
how much of the old sky's colours the evening has). `skylab.html?sky=2` shows one, `__sky('sky', 3)` in its console the next.
