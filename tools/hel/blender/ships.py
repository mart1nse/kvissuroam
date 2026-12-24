"""The big ships in Helsinki's harbours, each where the city's air photo has it at its quay (tools/hel/blender/boats.py): Tallink's two shuttles to Tallinn at the West
Harbour's piers, the ship to Tallinn at Katajanokka, the one to Stockholm at the Olympia quay, the icebreakers' summer berth on Katajanokka's north side.
Lengths and beams are the real ships'. Drawn only: nothing of them is met.

    /tmp/bv/bin/python tools/hel/blender/ships.py [name ...]
"""
import sys

from boats import breaker, letters, liner, patch
from hel import WHITE, Kit, Site

NAVY, SKY, TEAL, RED = 0x17386e, 0x4fa3d8, 0x3fb0a0, 0xc2343a
want = sys.argv[1:]


def ship(name, at, deg, L, W, spec, paint):
    if want and name not in want: return
    S = Site(name, at, 0.0); k, f = Kit(0.0), Kit(0.0); T = S.turn(k, S.o, deg, f); liner(T, L, W, spec); paint(T, W / 2)
    k.shade(2.4, 14, 0.5, others=[f]); S.save({'main': k, 'fine': f})


# ---------------------------------------------------------------- Tallink: 212 m by 30.6, white over a blue foot, the bright shapes along the side
def shuttle(name, at, deg, text, low, a, b):
    row = (2.7, 1.25, 1.05, 0.95); wide = (5.0, 3.9, 1.7, 0.6)
    spec = dict(hull=11.5, bands=[(0.07, 0x7c2d2f), (0.3, low), (0.36, a)], deck=0x6f8f9c, rake=8.0, bow=0.2, nose=3.4,
                decks=[(-106, 72, 11.5, 2.9, row, 1.0), (-106, 70, 14.4, 2.9, wide, 1.0), (-104, 68, 17.3, 3.1, wide, 1.0), (-101, 65, 20.4, 2.9, row, 0.93), (-97, 62, 23.3, 2.9, row, 0.93)], bridge=(63.5, 26.3),
                funnels=[dict(u=-52, L=15, W=9.0, y0=26.2, y1=41.5, col=low, band=(0.3, 0.72, WHITE))], boats=((-60, -34, -8, 18), 20.6), houses=[(-90, -66, 26.2, 29.4, 18, WHITE), (-38, 30, 26.2, 29.6, 17, WHITE)])
    def paint(T, h):
        for i, (u, w, c) in enumerate(((-104, 16, a), (-84, 9, b), (-72, 5, low), (30, 7, a), (40, 12, b), (54, 6, low))): patch(T, [(u, 4.2), (u + w, 4.2), (u + w + 7.5, 11.4), (u + 7.5, 11.4)], h, c)
        letters(T, 'TALLINK', -18, 4.6, h, 5.6, low, 0.14, 1.12); letters(T, text, 17, 6.0, h, 2.9, low, 0.14)
    ship(name, at, deg, 212.0, 30.6, spec, paint)


shuttle('mystar', (-1553.5, 11958.2), -60.5, 'MyStar', NAVY, SKY, TEAL)
shuttle('megastar', (-1738.5, 12214.5), -58.7, 'Megastar', 0x1f5fa6, 0x79c4e6, 0x9ccf6a)


# ---------------------------------------------------------------- the ship to Tallinn at Katajanokka: red hull, white house
row = (2.6, 1.15, 1.0, 1.0); wide = (4.6, 3.5, 1.6, 0.65)
ship('viking', (1035.4, 10531.2), -144.8, 185.0, 27.7, dict(hull=10.8, bands=[(0.06, 0x4d2325), (0.98, RED)], deck=0x35589c, rake=8.0, bow=0.21, nose=3.0, door=RED,
     decks=[(-92.5, 60, 10.8, 2.8, row, 1.0), (-92.5, 58, 13.6, 3.0, wide, 1.0), (-90, 56, 16.6, 2.8, row, 1.0), (-86, 54, 19.4, 2.8, row, 0.92)], bridge=(55.5, 22.3), funnels=[dict(u=-50, L=13, W=8.0, y0=22.2, y1=36.0, col=RED, band=(0.25, 0.7, 0xb52f36))],
     boats=((-58, -34, -10, 14), 19.5), houses=[(-84, -62, 22.2, 25.2, 15, WHITE), (-34, 24, 22.2, 25.0, 14, WHITE)]),
     lambda T, h: (letters(T, 'VIKING XPRS', -14, 3.4, h, 5.0, 0xf4f1ea, 0.14, 1.08), letters(T, 'VIKING LINE', 44, 11.2, h, 1.5, RED, 0.2)))

# ---------------------------------------------------------------- the ship to Stockholm at the Olympia quay: eleven decks round a glazed street
bal = (2.75, 1.2, 1.0, 0.95)
ship('silja', (713.0, 10806.5), 50.07, 203.0, 31.5, dict(hull=11.0, bands=[(0.07, 0x7c2d2f), (0.11, 0x1c3c74)], deck=0x4f9a86, rake=9.0, bow=0.22, nose=4.6,
     decks=[(-101.5, 66, 11.0, 2.8, bal, 1.0), (-101.5, 65, 13.8, 2.9, wide, 1.0), (-100, 64, 16.7, 2.9, wide, 1.0), (-97, 62, 19.6, 2.8, bal, 0.94), (-95, 60, 22.4, 2.8, bal, 0.94), (-93, 58, 25.2, 2.8, bal, 0.94), (-91, 56, 28.0, 2.8, bal, 0.94)], bridge=(57.5, 30.9),
     funnels=[dict(u=-45, L=18, W=11.0, y0=30.8, y1=45.0, col=WHITE, band=(0.35, 0.8, 0x1f4c94), lean=3.0)], boats=((-56, -44, -10, 2, 14), 19.4), houses=[(-84, -58, 30.8, 34.2, 19, WHITE), (-30, -8, 30.8, 34.6, 16, 0xdfe9ec), (8, 36, 30.8, 34.0, 15, WHITE)]),
     lambda T, h: (letters(T, 'SILJA LINE', -20, 4.4, h, 4.8, 0x1c3c74, 0.14, 1.1), letters(T, 'Silja Serenade', 44, 11.4, h, 1.6, 0x1c3c74, 0.2), patch(T, [(-101, 2.0), (56, 2.0), (56, 2.7), (-101, 2.7)], h, 0x3a73b8)))

# ---------------------------------------------------------------- the icebreakers in their summer berth
if not want or 'breakers' in want:
    S = Site('breakers', (1535.0, 9960.0), 0.0); k, f = Kit(0.0), Kit(0.0)
    for x, z, deg, L, W, n in ((1514.7, 9934.6, 155.0, 105, 22.5, 'SISU'), (1522.3, 9957.0, 155.7, 99, 24, 'OTSO'), (1532.2, 9980.4, 156.0, 99, 24, 'KONTIO'), (1620.2, 9910.1, -26.2, 105, 22.5, 'URHO'), (1630.1, 9934.0, -27.0, 116, 25, 'FENNICA'), (1440.0, 10026.8, 156.6, 83, 19, 'VOIMA')):
        t = S.turn(k, (x, z), deg, f); breaker(t, L, W); letters(t, n, L * 0.02, 3.4, W / 2 * 0.95, 1.8, 0xf0eee8, 0.3)
    k.shade(2.2, 12, 0.5, others=[f]); S.save({'main': k, 'fine': f})
