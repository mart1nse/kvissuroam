"""Tallinn airport's terminal from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive
into. try to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls (tools/tartu/blender/halls.py, insides.py).
Its outside is airport.py's, which has the ways in open.

What is known of it (airport.ee, its technical data; visitestonia.com on what is where): one floor has both arrivals and departures, on a level with the
deck before it; 27 check-in desks and 7 machines, 4 lanes of security, 3 belts for the luggage, cafes and shops past security, a walk a floor up for those
who come from outside Schengen; the library by gate 1, a bookshop some metres from it, table tennis by the gate of the sports museum, a corner for
children, each gate a design of its own. The three street doors, the arrivals' and departures' ends of the front, the shape of the roof, the pier, its
gates and the glass room at its end stand where the survey and the photographs have them. Made up: every wall inside, so how the hall, the belts, security and
the shops lie to one another, what stands where, and the way down to the apron out of the glass room.

  <python with bpy> tools/tln/blender/airportin.py    # public/data/tln/bake/halls/airport(in).bin, src/world/tln/halls/airport.json

Frame: u metres east, v metres south of (-2620, 5230), heights the map's own."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
import airport as AP                                                     # noqa: E402

O = (-2620.0, 5230.0); F, C, HEAD = AP.DECK + 0.03, 48.0, AP.HEAD
OUT = [(-21.9, -108.5), (-21.9, -45.7), (-17.4, -45.7), (-17.4, 63.0), (-21.9, 63.0), (-21.9, 96.8), (32.5, 96.8), (32.5, 15.2), (222.9, 15.2), (222.9, 9.9), (244.4, 6.6), (244.4, -6.6), (222.9, -10.1), (222.9, -15.8), (32.5, -15.8), (32.5, -108.5)]
begin('airport', O, (O[0] + 1, O[1]), OUT, F, C, HEAD, 49.6, city='tln')
STONE, STONED, WOOD, CLAY, MOSS, NIGHT, SKYA, SKYB = 0xcfc9be, 0xb9b2a6, 0xc49a68, 0xd0562a, 0x7f9a62, 0x343a44, 0xe9b7a8, 0xb7b9dc
DOORS = [z - O[1] for z in AP.DOORS]; FRONT = next(l for l in H.G if abs(l.L - 108.7) < 0.1)
for n, v in zip(('north', 'middle', 'south'), DOORS): door(n, (-17.4, v), 5.8, far=4.6, head=HEAD, line=FRONT, g=F)
END = next(l for l in H.G if abs(l.L - 13.2) < 0.1); door('apron', (244.4, 0.0), AP.ENDW, far=AP.ENDL, head=AP.ENDH, line=END)

NA, NB, V0, V1 = -11.8, 17.0, -45.6, 62.9                                  # (the tall nave across the hall, the hall's ends)
W_ = lambda u, v=0: 49.2 + 0.6543 * (u - NA)
E_ = lambda u, v=0: 53.7 - 0.418 * (u - 6.0)
TOP = lambda u, v=0: W_(u) if u < 4.4 else W_(4.4) + (E_(6.0) - W_(4.4)) * (u - 4.4) / 1.6 if u < 6 else E_(u)
RV, EA, RI = -0.3, 47.9, 54.9                                              # (the pier's ridge, its ceiling's foot and its top)
P_ = lambda v: min(RI, EA + (15.2 - abs(v - RV)) * 0.5303)
stone = lambda i, j: dim(STONE, 0.95 + 0.08 * ((i * 7 + j * 13) % 5) / 4)


def glassy(k, a, b, in_, sill, head, top, gaps=(), step=3.0, col=WHITE, solid=False):
    """An outer wall seen from inside: a sill, glass one looks out of, a band over it. in_: into the room; gaps [(from, to)] left open."""
    l = Line(a, b, in_); x = 0.0
    for s0, s1 in [*sorted(gaps), (l.L, l.L)]:
        if s0 - x > 0.1:
            inner(k, l, x, s0, F, sill, 'lit render', col, 2.6, ()); inner(k, l, x, s0, head, top, 'lit render', col, 2.6, ()) if top - head > 0.05 else None
            l.block(k, 'lit render', x, s0, 0, 0.14, sill - 0.05, sill, STONED, 'azbi'); n = max(1, round((s0 - x) / step))
            for i in range(n + 1): s = x + (s0 - x) * i / n; l.block(k, 'lit render', max(x, s - 0.05), min(s0, s + 0.05), -0.12, 0.05, sill, head, STEEL, 'tb')
            kit('near').face('clear', [l.P(x, -0.05, sill), l.P(s0, -0.05, sill), l.P(s0, -0.05, head), l.P(x, -0.05, head)], 0x5a6f74, l.N)
            if solid: both(l.p(x), l.p(s0), l.n, top)
        x = s1
    return l


def seats(k, u, v, way, n=6, col=0x4a5262, twin=True):
    """A row of seats, back to back with another."""
    l = Line((u - way[0] * n * 0.29, v - way[1] * n * 0.29), (u + way[0] * n * 0.29, v + way[1] * n * 0.29), (-way[1], way[0]))
    for g in (1, -1) if twin else (1,):
        for i in range(n): a = i * 0.58 + 0.03; l.block(k, 'lit render', a, a + 0.52, *sorted((g * 0.1, g * 0.62)), F + 0.38, F + 0.45, col, 'b'); l.block(k, 'lit render', a, a + 0.52, *sorted((g * 0.04, g * 0.11)), F + 0.45, F + 0.86, dim(col, 0.9), 'b')
    l.block(k, 'lit render', 0.1, l.L - 0.1, -0.05, 0.05, F + 0.28, F + 0.36, STEEL); [l.block(k, 'lit render', s, s + 0.07, -0.4 if twin else 0, 0.4, F, F + 0.3, STEEL, 'tb') for s in (0.5, l.L - 0.57)]; post(u, v, l.L / 2, 0.64 if twin else 0.4, F + 1.0, way)


def armchair(k, u, v, t, col):
    c, s = math.cos(t), math.sin(t); l = Line((u - c * 0.38, v - s * 0.38), (u + c * 0.38, v + s * 0.38), (-s, c))
    l.block(k, 'lit render', 0, 0.76, -0.38, 0.38, F + 0.1, F + 0.42, col, 'b'); l.block(k, 'lit render', 0, 0.76, 0.26, 0.4, F + 0.42, F + 0.95, dim(col, 0.93), 'b'); [l.block(k, 'lit render', a, a + 0.12, -0.38, 0.3, F + 0.42, F + 0.6, dim(col, 0.96), 'b') for a in (0.0, 0.64)]; post(u, v, 0.42, 0.42, F + 1.0, (c, s))


def sign(k, u, v, y, text, h, col, ink=0xffffff, way=(0, 1), up=None):
    """A lit board hung across a way, read from both sides."""
    w = width(text, h, BOLD) + 0.7
    for g in (1, -1): l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (way[1] * g, -way[0] * g)); l.block(k, 'lit render', 0, w, 0, 0.07, y, y + h * 1.8, col, 'i'); letters(k, l, w / 2, y + h * 0.4, text, h, ink, 0.09, 'lamp', 0, BOLD, True)
    for a in (-0.42, 0.42): p = (u + way[0] * w * a, v + way[1] * w * a); k.bar('lit render', (*p, y + h * 1.8), (*p, up or C), 0.03, 0.03, STEEL, 'az')


CASES = (0x35404f, 0x8d3f3a, 0x2c2e36, 0x55708f, 0xb8653f, 0x6e8c6c, 0xc9b28f, 0x7b5f86)
def case(k, u, v, y, t):
    c, s = math.cos(t), math.sin(t); w, d, h = rnd.choice(((0.62, 0.3, 0.42), (0.72, 0.42, 0.32), (0.5, 0.26, 0.36))); l = Line((u - c * w / 2, v - s * w / 2), (u + c * w / 2, v + s * w / 2), (-s, c)); l.block(k, 'lit render', 0, w, -d / 2, d / 2, y, y + h, rnd.choice(CASES), 'b')


# ================================================================ the hall: check-in, security, the shops
with zone('a'):
    k = kit('in')
    hall(R(-17.3, V0, NA, V1), 'lit slabs', stone, 0xeceae4, 2.0, csize=2.6)
    hall(R(NA, V0, 4.4, V1), 'lit slabs', stone, 0xcaa06c, 2.0, csize=2.4, cpart='lit wood', cy=lambda u, v: W_(u))
    hall(R(6.0, V0, NB, V1), 'lit slabs', stone, 0xcaa06c, 2.0, csize=2.4, cpart='lit wood', cy=lambda u, v: E_(u))
    hall(R(4.4, V0, 6.0, V1), 'lit slabs', stone, 0xf1eee6, 2.0, cy=60.1)
    hall(R(NB, 14.2, 32.4, V1).union(R(24.0, 1.2, 32.4, 14.2)).union(R(NB, -8.6, 32.4, 1.2)), 'lit slabs', stone, 0xeceae4, 2.0, csize=2.6)
    hall(R(-22.1, -45.7, -17.4, 63.0), None, ceil=None)                      # (the arcade before the doors)
    # the light that comes in at the ridge: a long window to the east under it, white frames across the nave
    n = 36; L = V1 - V0
    for i in range(n):
        a, b = V0 + L * i / n, V0 + L * (i + 1) / n
        k.face('lamp', [(5.98, a, E_(6) + 0.1), (5.98, b, E_(6) + 0.1), (5.98, b, 59.9), (5.98, a, 59.9)], lambda u, v, y: dim(mixed(SKYA, SKYB, (y - 53.8) / 6), 0.92), (-1, 0, 0), lit=True)
        if i % 3 == 0: H.lamps.append((5.2, (a + b) / 2 + 1, 56.5, 34))
    for i in range(13):
        v = V0 + 0.12 + (L - 0.24) * i / 12
        for p, q in (((NA, 49.02), (4.4, W_(4.4) - 0.2)), ((6.0, E_(6) - 0.2), (NB, 48.9))): k.bar('lit render', (p[0], v, p[1]), (q[0], v, q[1]), 0.22, 0.42, WHITE, 'az')
        k.box('lit render', 5.9, 6.02, v - 0.1, v + 0.1, E_(6), 60.0, WHITE, 'be')
    for u, y, g in ((NA, 49.2, 1), (NB, 49.1, -1)):
        l = Line((u, V0), (u, V1), (g, 0)); inner(k, l, 0, l.L, C, y, 'lit render', WHITE, 2.6, ()); l.block(k, 'lit render', 0, l.L, -0.16, 0.14, C - 0.22, C, WHITE, 'ab')
    for v in np.arange(V0 + 4.5, V1, 9.06):
        ring(k, -2.0, v, 52.2, 1.7, up=W_(-2.0) - 0.05); lamp_at(-2.0, v, 51.8, 62); lamp_at(11.0, v, 49.6, 20)
        strip(k, (-14.6, v - 2.6), (-14.6, v + 2.6), power=1.9)
    # the street front from inside, the ends
    glassy(k, (-17.3, V0), (-17.3, V1), (1, 0), F + 0.35, 47.2, C, gaps=[(v - V0 - 3.0, v - V0 + 3.0) for v in DOORS] + [(0, 0.02)])
    for v in DOORS:
        Line((-17.3, v - 3), (-17.3, v + 3), (1, 0)).sheet(k, 'lit render', 0, 6, HEAD, C, WHITE); sign(k, -15.0, v, 47.2, 'VÄLJA  EXIT', 0.24, 0x2f6a4a, up=C)
    run((-17.3, V1), (NA, V1), (0, -1), F, C, 'lit render', WHITE, k=k); run((-17.3, V0), (NA, V0), (0, 1), F, C, 'lit render', WHITE, k=k)
    run((NA, V1), (NB, V1), (0, -1), F, lambda u, v: TOP(u), 'lit render', WHITE, k=k, top=C); run((NB, V1), (32.4, V1), (0, -1), F, C, 'lit render', WHITE, k=k)
    WAYS = [(1.8, 10.6), (18.4, 27.2)]                                      # (to the belts: along the nave's north end)
    run((NA, V0), (NB, V0), (0, 1), F, lambda u, v: TOP(u), 'lit render', WHITE, k=k, gaps=[(a, b, 47.4) for a, b in WAYS], top=C)
    l = Line((NA, V0), (NB, V0), (0, 1)); letters(k, l, 14.5, 49.6, 'TERE TULEMAST', 0.85, 0xfff0d6, 0.05, 'lamp', 0, BOLD, True); letters(k, l, 14.5, 48.3, 'Pagas  ·  Baggage claim', 0.42, 0xffd9a0, 0.05, 'lamp', 0, BOLD, True)
    l = Line((NA, V1), (NB, V1), (0, -1)); letters(k, l, 14.4, 51.6, 'TALLINN', 2.1, 0xfff0d6, 0.05, 'lamp', 0, BOLD, True)
    # the runway's side
    glassy(k, (32.4, 13.0), (32.4, V1), (-1, 0), F + 0.35, 47.75, C)
    # the wall between the hall and what lies behind it: the shops to the north, the way out of the pier, security's opening
    arcade(((NB, V0 + 0.1), (NB, -8.7)), ((24.6, V0 + 0.1), (24.6, -8.7)), [(8.5, 'cafe', 'KOHVIK', 0x7a4a34), (10, 'books', 'R-KIOSK', 0x2f5fa8), (7.5, 'desk', 'AUTORENT', 0x3c6a50), (10.5, 'food', 'KALEV', 0x5b2f4e)], ends=('plain', 'plain'))
    Shop([(23.9, 1.3), (23.9, 14.1), (NB + 0.15, 14.1), (NB + 0.15, 1.3)], 'beauty', 'DUTY FREE', 0x3a2f4c, looks=('shop', 'plain', 'plain', 'plain'), size=0.55)
    S0, S1 = 15.0, 58.0; run((NB, S1), (NB, V1), (-1, 0), F, C, 'lit render', WHITE, k=k, two=0.3); run((NB, 14.15), (NB, S0), (-1, 0), F, C, 'lit render', WHITE, k=k, two=0.3)
    l = Line((NB, S0), (NB, S1), (-1, 0)); inner(k, l, 0, S1 - S0, 47.5, C, 'lit render', NIGHT, 2.6, (), 0.15); inner(k, Line((NB, S0), (NB, S1), (1, 0)), 0, S1 - S0, 47.5, C, 'lit render', WHITE, 2.6, (), 0.15); k.face('lit render', [(NB - .15, S0, 47.5), (NB + .15, S0, 47.5), (NB + .15, S1, 47.5), (NB - .15, S1, 47.5)], NIGHT, (0, 0, -1))
    for s in (12.0, 33.0): letters(k, l, s, 47.58, 'TURVAKONTROLL  ·  SECURITY', 0.32, 0xffe6bd, 0.17, 'lamp', 0, BOLD, True)
    # four lanes of security, a wide way through between them
    for i, v in enumerate((18.6, 25.4, 43.6, 50.4)):
        k.box('lit render', 18.4, 25.6, v - 0.42, v + 0.42, F + 0.55, F + 0.78, 0x3a3f48, 'b'); [k.box('lit render', u, u + 0.1, v - 0.36, v + 0.36, F, F + 0.55, STEEL, 'tb') for u in (18.6, 20.0, 23.6, 25.2)]
        k.box('lit render', 20.6, 22.9, v - 0.66, v + 0.66, F + 0.1, F + 1.55, 0xdfe3e6, 'b'); k.box('lit render', 20.9, 22.6, v - 0.68, v + 0.68, F + 0.95, F + 1.3, 0x3f6f96, 'tb')
        for u in (18.9, 19.6, 23.4, 24.3, 25.0): k.box('lit render', u, u + 0.5, v - 0.26, v + 0.26, F + 0.78, F + 0.93, (0x8f979f, 0xb9bfc4)[int(u) % 2], 'b')
        a = v + 1.75; k.box('lit render', 21.2, 21.8, a - 0.62, a - 0.45, F, F + 2.25, 0xeceff1, 'b'); k.box('lit render', 21.2, 21.8, a + 0.45, a + 0.62, F, F + 2.25, 0xeceff1, 'b'); k.box('lit render', 21.2, 21.8, a - 0.62, a + 0.62, F + 2.1, F + 2.35, 0xd5dadd, '')
        k.box('lamp', 21.18, 21.2, a - 0.4, a + 0.4, F + 2.16, F + 2.28, 0x7fe0a0, 'be', True); post(22.0, v, 3.6, 0.68, F + 1.8); post(21.5, a, 0.35, 0.66, F + 2.3); strip(k, (18.4, v + 0.9), (25.6, v + 0.9), power=1.5)
        for c in (-0.3, 0.3): letters(k, Line((17.6, v - 1), (17.6, v + 1), (-1, 0)), 1.0, F + 2.35, str(i + 1), 0.3, 0xffd9a0, 0.03, 'lamp', 0, BOLD, True) if c > 0 else k.bar('lit render', (17.62, v, F + 2.7), (17.62, v, C), 0.03, 0.03, STEEL, 'az')
    for v in (30.0, 39.0): k.box('lit render', 18.4, 25.6, v - 0.04, v + 0.04, F, F + 1.05, 0xb9c4c6, 'b'); post(22.0, v, 3.6, 0.1, F + 1.2)
    for v in np.arange(3.5, V1, 5.4): strip(k, (28.6, v), (28.6, min(V1 - 0.5, v + 3.6)), power=1.9)
    for u in (20.5, 27.5): strip(k, (u, -7.2), (u, -0.2), power=1.8)
    # 27 desks: two islands with a belt down the middle of each, seven more along the south wall
    num = [0]
    def desk(u, v, g, way=0):
        num[0] += 1; k.box('lit wood', u - 0.75, u + 0.35, min(v, v + g * 0.55), max(v, v + g * 0.55), F, F + 1.08, 0xb98a5c, 'b'); k.box('lit render', u - 0.8, u + 0.4, min(v - g * 0.04, v + g * 0.62), max(v - g * 0.04, v + g * 0.62), F + 1.08, F + 1.13, WHITE)
        k.box('lit render', u - 0.4, u - 0.0, v - 0.03 + g * 0.2, v + 0.03 + g * 0.2, F + 1.2, F + 1.5, 0x2c2e36, 'b'); k.box('lit render', u + 0.42, u + 0.92, min(v - g * 1.1, v + g * 0.7), max(v - g * 1.1, v + g * 0.7), F + 0.2, F + 0.34, 0x33373f, 'b')
        l = Line((u - 0.8, v), (u + 0.9, v), (0, g)); l.block(k, 'lit render', 0.05, 1.6, 0.1, 0.2, 47.05, 47.6, 0x2a3550, ''); letters(k, l, 0.45, 47.16, str(num[0]), 0.34, 0xffe6bd, 0.215, 'lamp', 0, BOLD, True); l.sheet(k, 'lamp', 0.85, 1.5, 47.14, 47.5, 0x8fc3e0, 0.215, True)
    for v0 in (12.0, 46.0):
        for g in (1, -1):
            for i in range(5): desk(-3.6 + 2.05 * i, v0 + g * 1.9, g)
            k.box('lit render', -4.6, 5.8, *sorted((v0 + g * 1.9 + g * 0.1, v0 + g * 1.9 + g * 0.16)), 46.98, 47.68, 0x2a3550, '')
        k.box('lit render', -4.8, 7.6, v0 - 0.5, v0 + 0.5, F + 0.2, F + 0.42, 0x2f333b, 'b'); k.box('lit render', 5.9, 7.9, v0 - 0.75, v0 + 0.75, F, F + 1.3, 0xd9dcdf, 'b')
        for u in (-4.75, 5.75):
            for g in (1, -1): k.box('lit render', u - 0.07, u + 0.07, v0 + g * 1.95 - 0.07, v0 + g * 1.95 + 0.07, F, 47.0, STEEL, 'tb')
        for i in range(4): case(k, -3.4 + 2.3 * i, v0, F + 0.42, 0.2 * i)
        post(1.6, v0, 6.4, 2.7, F + 2.8)
    for i in range(7): desk(-8.6 + 2.05 * i, V1 - 1.6, -1)
    k.box('lit render', -9.6, 5.0, V1 - 1.76, V1 - 1.7, 46.98, 47.68, 0x2a3550, ''); post(-2.3, V1 - 1.4, 7.4, 1.4, F + 2.8)
    for i in range(7):                                                     # the machines one checks in at
        v = 2.0 + 2.2 * i; k.box('lit render', -13.6, -13.2, v - 0.3, v + 0.3, F, F + 1.0, 0x2a3550, 'b'); k.box('lit render', -13.62, -13.3, v - 0.32, v + 0.32, F + 1.0, F + 1.75, 0x343f5c, 'b'); k.box('lamp', -13.29, -13.27, v - 0.24, v + 0.24, F + 1.12, F + 1.62, 0xbfe0f0, 'bew'[:1], True); post(-13.4, v, 0.24, 0.34, F + 1.8)
    # the board of flights, over the way out of the pier
    l = Line((NB, 1.4), (NB, 14.0), (-1, 0)); l.block(k, 'lit render', 1.0, 11.4, 0.02, 0.2, F + 0.9, F + 3.0, 0x1f232b, 'i')
    TO = ('HELSINKI', 'RIGA', 'STOCKHOLM', 'WARSAW', 'FRANKFURT', 'OSLO', 'LONDON', 'KURESSAARE')
    for i, t in enumerate(TO): y = F + 2.68 - i * 0.235; letters(k, l, 5.6, y, f'{8 + i:02d}:{(i * 25) % 60:02d}   {t}', 0.13, 0xffc56a, 0.21, 'lamp', 0, BOLD, True); l.sheet(k, 'lamp', 9.6, 10.0, y, y + 0.13, (0x7fe0a0, 0xffc56a, 0xe9edf0)[i % 3], 0.21, True)
    sign(k, 16.6, -3.7, 47.05, 'SAABUMISED  ·  ARRIVALS', 0.3, 0x2a3550, up=C - 0.2)
    for u, v in ((-14.2, -20.5), (-14.2, 21.0), (-14.2, 38.5), (12.8, 1.0), (12.8, 31.0), (12.0, 58.0), (-9.0, -42.5), (14.0, -11.5)): plant(k, u, v, 2.0, 0.42)
    for v in (-27.0, -20.5): sofa(k, 0.5, v, (0, 1), 2.6, 0xc96f4a); cafe(k, 11.6, v - 4, 0xd9c7a8)
    for u, v in ((8.6, -38.0), (12.0, -36.4), (9.4, -14.8)): cafe(k, u, v, 0xd9c7a8)
    seats(k, -2.0, 30.0 - 0.6, (1, 0), 6) if False else seats(k, -13.2, -23.6, (0, 1), 7); seats(k, -13.2, 45.5, (0, 1), 7); seats(k, -13.2, 53.5, (0, 1), 7)
    for i, v in enumerate((20.0, 48.0, 55.0)): seats(k, 30.6, v, (0, 1), 7, twin=False)

# ================================================================ the belts
with zone('c'):
    k = kit('in'); B0, B1 = -88.0, -46.2; b = R(-21.5, B0, 32.3, B1)
    hall(b, 'lit slabs', lambda i, j: dim(stone(i, j), 0.9), 0xd9d8d4, 2.2, csize=2.8); hall(R(-10, -46.3, NB, -45.5), 'lit slabs', stone, None)
    glassy(k, (-21.5, B1), (-21.5, B0), (1, 0), F + 0.35, 47.7, C); run((-21.5, B0), (32.3, B0), (0, 1), F, C, 'lit render', 0xe4dfd6, k=k, solid=True, size=2.8)
    l = Line((32.3, B0), (32.3, B1), (-1, 0)); inner(k, l, 0, l.L, F, C, 'lit render', 0xe4dfd6, 2.8)
    for s in (6.0, 20.0, 34.0): l.block(k, 'lit metal', s - 2, s + 2, 0, 0.08, F, F + 2.6, 0x8d959c, 'b'); [l.block(k, 'lit metal', s - 2, s + 2, 0.08, 0.11, F + 0.3 * j, F + 0.3 * j + 0.05, 0x6d757c, 'azbi') for j in range(1, 9)]
    run((-21.5, B1), (32.3, B1), (0, -1), F, C, 'lit render', 0xe4dfd6, k=k, gaps=[(a - 11.8 + 21.5, b_ - 11.8 + 21.5, 47.4) for a, b_ in WAYS], size=2.8)
    for a, b_ in WAYS:
        for u, w in ((a - 11.8, 1), (b_ - 11.8, -1)): k.face('lit render', [(u, -46.2, F), (u, V0, F), (u, V0, 47.4), (u, -46.2, 47.4)], WHITE, (w, 0, 0)); wall((u, -46.2), (u, V0), (w, 0), C)
        k.face('lit render', [(a - 11.8, -46.2, 47.4), (b_ - 11.8, -46.2, 47.4), (b_ - 11.8, V0, 47.4), (a - 11.8, V0, 47.4)], WHITE, (0, 0, -1))
    for i, u in enumerate((-10.6, 5.4, 21.4)):
        w, v0, v1 = 2.1, -80.0, -56.0; ringp = lambda r: [(u + r * math.cos(t), v1 - 2.1 + r * math.sin(t)) for t in np.linspace(0, math.pi, 7)] + [(u + r * math.cos(t), v0 + 2.1 + r * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 7)]
        A, D, E = ringp(2.1), ringp(1.15), ringp(1.1)
        for j in range(14):
            q = (j + 1) % 14; m = ((A[j][0] + A[q][0]) / 2 - u, 0.0) if j in (6, 13) else (A[j][0] + A[q][0] - 2 * u, A[j][1] + A[q][1] - 2 * (v1 - 2.1 if j < 7 else v0 + 2.1)); cut = [0, 1] if math.dist(A[j], A[q]) < 4 else [t / 8 for t in range(9)]
            for t0, t1 in zip(cut, cut[1:]):
                X = lambda K, t: (K[j][0] + (K[q][0] - K[j][0]) * t, K[j][1] + (K[q][1] - K[j][1]) * t)
                k.face('lit metal', [(*X(A, t0), F), (*X(A, t1), F), (*X(A, t1), F + 0.42), (*X(A, t0), F + 0.42)], 0xb9bfc4, (*m, 0)); k.face('lit render', [(*X(A, t0), F + 0.42), (*X(A, t1), F + 0.42), (*X(D, t1), F + 0.56), (*X(D, t0), F + 0.56)], 0x2f333b, (0, 0, 1))
                k.face('lit metal', [(*X(D, t0), F + 0.56), (*X(D, t1), F + 0.56), (*X(D, t1), F + 0.95), (*X(D, t0), F + 0.95)], 0xd5d9dc, (*m, 0))
        k.box('lit metal', u - 1.15, u + 1.15, v0 + 2, v1 - 2, F + 0.95, F + 1.0, 0xe4e7e9, 'bnsew')
        for g in (1, -1):
            for v in np.arange(v0 + 3, v1 - 3, 2.9): case(k, u + g * 1.6, v + rnd.random() * 1.4, F + 0.47, math.pi / 2 + 0.5 * (rnd.random() - 0.5)) if rnd.random() < 0.75 else None
        post(u, (v0 + v1) / 2, 2.15, (v1 - v0) / 2, F + 1.4); sign(k, u, (v0 + v1) / 2, 46.7, str(i + 1), 0.6, 0x2a3550, 0xffd34f, way=(1, 0), up=C)
        for v in (-77.0, -69.0, -61.0): strip(k, (u - 5.2, v), (u + 5.2, v), power=2.0)
    for u in (-18.5, 13.4, 29.5): strip(k, (u, -86), (u, -50), power=1.0)
    l = Line((-21.5, B0), (32.3, B0), (0, 1)); letters(k, l, 27.0, F + 1.3, 'TALLINN', 1.35, 0xfff0d6, 0.05, 'lamp', 0, BOLD, True)
    for s, c in ((8.0, (0x3a4a6a, 0xc98a7a, 0xf0c79a)), (45.5, (0x2f4a4c, 0x7fa39a, 0xe9d9b8))): picture(k, l, s, F + 0.5, 9.0, 2.2, c, 0xcfcac0)
    for v in (-84.0, -51.5): plant(k, -19.0, v, 1.9, 0.42)

# ================================================================ the pier: gates, the library, table tennis, a corner for children
GATES = [(*g, i) for i, g in enumerate(((97.5, -1, 3), (137.5, -1, 4), (177.5, -1, 5), (217.5, -1, 6), (97.5, 1, 7), (137.5, 1, 8), (177.5, 1, 9), (217.5, 1, 10), (58.0, 1, 2)))]
HUES = (0x7f9a62, 0xc96f4a, 0x4f7f96, 0xc9a04e, 0x8d6a94, 0x3f7f72, 0xb8505a, 0x5f7690, 0xa8764a)
with zone('b'):
    k = kit('in'); U0, U1, VN, VS = 32.7, 222.6, -15.4, 14.8
    carpet = lambda i, j: dim(0x9aa0a4 if (j * 2.2 > 5.5 or j * 2.2 < -7) else 0xc8bfae, 0.95 + 0.07 * ((i * 5 + j * 11) % 4) / 3)
    hall(R(U0, RV - 2, U1, RV + 2), 'lit slabs', carpet, 0xf1eee6, 2.2, csize=2.8, cy=RI)
    hall(R(U0, RV + 2, U1, VS), 'lit slabs', carpet, 0xcaa06c, 2.2, csize=2.8, cpart='lit wood', cy=lambda u, v: RI - (v - RV - 2) * 0.5303); hall(R(U0, VN, U1, RV - 2), 'lit slabs', carpet, 0xcaa06c, 2.2, csize=2.8, cpart='lit wood', cy=lambda u, v: RI + (v - RV + 2) * 0.5303)
    hall(R(32.3, -8.6, 32.8, 12.6), 'lit slabs', stone, None)
    for g, v in ((-1, VN), (1, VS)):
        mine = sorted((u - U0 - 2.4, u - U0 + 2.4) for u, s, *_ in GATES if s == g); glassy(k, (U0, v), (U1, v), (0, -g), F + 0.4, 47.7, P_(v), gaps=mine, step=3.2)
    pf = lambda u, v: P_(v)
    run((U0, VN), (U0, VS), (1, 0), F, pf, 'lit render', WHITE, k=k, gaps=[(6.8, 28.0, 47.5)], top=C); run((32.4, -8.6), (32.4, 12.6), (-1, 0), 47.5, C, 'lit render', WHITE, k=k, foot=False, solid=False); k.face('lit render', [(32.4, -8.6, 47.5), (32.7, -8.6, 47.5), (32.7, 12.6, 47.5), (32.4, 12.6, 47.5)], WHITE, (0, 0, -1))
    for v, w in ((-8.6, 1), (12.6, -1)): k.face('lit render', [(32.4, v, F), (32.7, v, F), (32.7, v, 47.5), (32.4, v, 47.5)], WHITE, (0, w, 0))
    run((U1, VN), (U1, VS), (-1, 0), F, pf, 'lit render', WHITE, k=k, gaps=[(8.0, 22.4, 49.3)], top=49.6)
    # white frames, the green skylights over the joints, the lines of light over the lane
    for u in np.arange(U0 + 6.0, U1, 9.4):
        for g in (1, -1): k.bar('lit render', (u, RV + g * 15.0, 47.75), (u, RV + g * 2.0, RI - 0.18), 0.2, 0.36, WHITE, 'az')
        k.bar('lit render', (u, RV - 2, RI - 0.18), (u, RV + 2, RI - 0.18), 0.2, 0.36, WHITE, 'az')
    for x in AP.JOINT:
        u = x + 2620
        for g in (1, -1):
            for i in range(5): a, b = 2.2 + 2.4 * i, 2.2 + 2.4 * (i + 1) - 0.12; k.face('lamp', [(u - 0.75, RV + g * a, P_(RV + g * a) - 0.03), (u + 0.75, RV + g * a, P_(RV + g * a) - 0.03), (u + 0.75, RV + g * b, P_(RV + g * b) - 0.03), (u - 0.75, RV + g * b, P_(RV + g * b) - 0.03)], lambda p, q, y: mixed(SKYA, SKYB, (y - 48) / 7), (0, -g * 0.4, -1), lit=True)
            lamp_at(u, RV + g * 6, P_(RV + 6) - 0.5, 16)
    for v in (4.6, -4.9):
        for u in np.arange(U0 + 1.5, U1 - 5, 7.6): k.box('lamp', u, u + 6.4, v - 0.07, v + 0.07, 50.3, 50.36, 0xfff0d6, 't', True); k.box('lit render', u, u + 6.4, v - 0.09, v + 0.09, 50.36, 50.46, STEEL, 'b'); [k.bar('lit render', (u + a, v, 50.4), (u + a, v, P_(v)), 0.02, 0.02, STEEL, 'az') for a in (0.8, 5.6)]; [lamp_at(u + a, v, 50.2, 13) for a in (1.4, 5.0)]
    for u in np.arange(U0 + 5, U1, 9.4): lamp_at(u, VS - 2.2, 47.4, 5.5); lamp_at(u, VN + 2.2, 47.4, 5.5)
    # the walk a floor up, for those who land from outside Schengen: a glass way on posts
    t0, t1, wa, wb = 34.0, 221.0, -9.1, -6.5; tiles(k, 'lit render', R(t0, wa, t1, wb), 48.3, 2.8, WHITE, -1); tiles(k, 'lit render', R(t0, wa, t1, wb), 50.95, 5.2, 0xdedcd6, 1)
    for v, g in ((wa, -1), (wb, 1)):
        for i, u in enumerate(np.arange(t0, t1 - 1, 5.2)): b = min(t1, u + 5.2); k.face('lit render', [(u, v, 48.3), (b, v, 48.3), (b, v, 48.62), (u, v, 48.62)], WHITE, (0, g, 0)); k.face('lit render', [(u, v, 50.75), (b, v, 50.75), (b, v, 50.95), (u, v, 50.95)], WHITE, (0, g, 0)); kit('near').face('clear', [(u, v, 48.62), (b, v, 48.62), (b, v, 50.75), (u, v, 50.75)], 0x5a6f74, (0, g, 0)); k.box('lit render', u - 0.05, u + 0.05, v - 0.05, v + 0.05, 48.6, 50.8, STEEL, 'tb')
    for u in np.arange(t0 + 5.3, t1, 14.1): k.lathe('lit render', u, (wa + wb) / 2, [(0.24, F), (0.24, F + 1.4), (0.24, 48.3)], 0xe9e5dc, 12, cap=False); post(u, (wa + wb) / 2, 0.24, 0.24, 48.2)
    # the gates: each a colour of its own round its door, a desk, a lit number over the edge of the lane
    for u, g, no, i in GATES:
        v = VS if g > 0 else VN; l = Line((u - 2.4, v), (u + 2.4, v), (0, -g)); hue = HUES[i]; ins = -g
        inner(k, l, 0, 1.3, F, 47.9, 'lit boards', hue, 1.6); inner(k, l, 3.5, 4.8, F, 47.9, 'lit boards', hue, 1.6); inner(k, l, 1.3, 3.5, F + 2.3, 47.9, 'lit boards', hue, 1.6, ()); l.sheet(k, 'lamp', 1.3, 3.5, F, F + 2.3, lambda p, q, y: dim(mixed(0xffe2b8, 0x9fa9b4, (y - F) / 2.3), 0.85), -0.25, True); l.block(k, 'lit render', 2.36, 2.44, -0.24, 0.02, F, F + 2.3, STEEL, 'tb')
        letters(k, l, 2.4, F + 2.42, f'{no}', 0.5, 0xffe6bd, 0.05, 'lamp', 0, BOLD, True); sign(k, u, 6.0 if g > 0 else -5.6, 47.3 if g > 0 else 46.9, f'{no}', 0.62, dim(hue, 0.55), 0xffe6bd, way=(0, 1), up=P_(6.0) if g > 0 else 48.35)
        d = Line((u + 2.6, v + ins * 2.6), (u + 4.4, v + ins * 2.6), (0, ins)); counter(k, d, 0, 1.8, hue, WHITE, h=1.1, solid=True)
        for a in (-9.0, 9.4) if no != 2 else (-9.0,):
            if no == 7 and a < 0 or no == 4 and a > 0 or u + a > 220: continue
            for q in (3.0, 5.7): seats(k, u + a, v + ins * q, (1, 0), 7, dim(hue, 0.8) if q < 4 else 0x4a5262)
            plant(k, u + a * 1.42 if abs(a * 1.42 + u) < 219 else u + a * 0.5, v + ins * 2.0, 1.8, 0.4)
    # gate 1: the library, run on trust, and the bookshop beside it
    l = Line((36.0, VN), (52.5, VN), (0, 1)); shelf(k, l, 0.3, 16.0, 'books', 0.36, 6, step=0.4, back=0xc49a68); letters(k, l, 8.0, F + 2.72, 'RAAMATUKOGU  ·  LIBRARY', 0.2, 0xffe6bd, 0.1, 'lamp', 0, BOLD, True); post(44.2, VN + 0.2, 8.2, 0.25, F + 2.5)
    for j, (u, v, t) in enumerate(((38.0, -13.0, 2.6), (40.0, -12.4, 3.6), (45.0, -13.0, 2.9), (47.2, -12.5, 3.7), (50.6, -12.8, 2.8))): armchair(k, u, v, t, (0xc96f4a, 0x4f7f96, 0xc9a04e)[j % 3])
    for u in (42.4, 48.9): plant(k, u, -13.6, 1.7, 0.36)
    k.box('lit render', 36.6, 51.6, -14.6, -10.6, F + 0.005, F + 0.02, 0x8d4a3f, 'bnsew')
    Shop([(57.0, -10.4), (70.0, -10.4), (70.0, VN + 0.05), (57.0, VN + 0.05)], 'books', 'APOLLO', 0xb8323a, looks=('shop', 'plain', 'plain', 'plain'), size=0.42)
    Shop([(47.0, 8.2), (35.2, 8.2), (35.2, VS - 0.05), (47.0, VS - 0.05)], 'food', 'NÄMM KOHVIK', 0x5a3f34, looks=('shop', 'plain', 'plain', 'plain'), size=0.42)
    for u in (49.4, 51.8): cafe(k, u, 9.6, 0xd9c7a8); cafe(k, u + 0.7, 12.4, 0xd9c7a8)
    Shop([(84.0, 8.2), (66.0, 8.2), (66.0, VS - 0.05), (84.0, VS - 0.05)], 'clothes', 'EESTI KÄSITÖÖ', 0x3f5a72, looks=('shop', 'plain', 'plain', 'plain'), size=0.42)
    # the sports museum's gate: two tables one plays at while one waits
    for u in (113.0, 120.5):
        k.box('lit render', u - 1.37, u + 1.37, 10.4 - 0.76, 10.4 + 0.76, F + 0.72, F + 0.77, 0x2f6a8c, ''); k.box('lit render', u - 1.37, u + 1.37, 10.38, 10.42, F + 0.772, F + 0.78, 0xffffff, 'bnsew'); k.box('lit render', u - 0.01, u + 0.01, 9.5, 11.3, F + 0.77, F + 0.92, 0xdfe6ea, 'b'); [k.box('lit render', u + a - 0.04, u + a + 0.04, 10.4 + b - 0.04, 10.4 + b + 0.04, F, F + 0.72, STEEL, 'tb') for a in (-1.1, 1.1) for b in (-0.55, 0.55)]; post(u, 10.4, 1.42, 0.8, F + 1.1)
    k.box('lit render', 109.0, 124.6, 6.9, 13.9, F + 0.005, F + 0.02, 0x9a4638, 'bnsew'); l = Line((109.0, VS), (124.0, VS), (0, -1)); letters(k, l, 7.5, 47.55 - 0.0, 'SPORDIMUUSEUM', 0.24, 0xffe6bd, 0.07, 'lamp', 0, BOLD, True)
    # the children's corner: small painted houses, a slide, balls
    k.box('lit render', 151.0, 165.0, -14.8, -10.2, F + 0.005, F + 0.02, 0x7fae6a, 'bnsew')
    for u, c, r in ((153.6, 0xe9c65c, 0xb8505a), (158.0, 0xf0ead9, 0x4f7f96), (162.4, 0xe59a7a, 0x3f7f72)):
        k.box('lit render', u - 1.1, u + 1.1, -14.6, -12.8, F, F + 1.7, c, 'b'); k.box('lit render', u - 0.35, u + 0.35, -12.82, -12.77, F, F + 1.2, 0x4a3a34, 'bn')
        for g in (1, -1): k.face('lit render', [(u + g * 1.35, -14.8, F + 1.55), (u + g * 1.35, -12.6, F + 1.55), (u, -12.6, F + 2.75), (u, -14.8, F + 2.75)], r, (g, 0, 1))
        k.face('lit render', [(u - 1.1, -12.8, F + 1.7), (u + 1.1, -12.8, F + 1.7), (u, -12.8, F + 2.7)], c, (0, 1, 0)); post(u, -13.7, 1.2, 0.95, F + 2.6)
    for i in range(14): ball(k, 152 + rnd.random() * 12, -11.9 + rnd.random() * 1.4, F + 0.19, 0.17, rnd.choice((0xe9c65c, 0xb8505a, 0x4f7f96, 0x7fae6a, 0xe59a7a)), 6, 4)
    for u, g in ((76.0, -1), (118.0, -1), (197.5, 1), (197.5, -1), (157.5, 1)): v = VS if g > 0 else VN; planter(k, Line((u - 3, v - g * 1.1), (u + 3, v - g * 1.1), (0, -g)), 0, 6, 0.9, 0.55, tall=1.3); sofa(k, u, v - g * 3.0, (g, 0), 3.0, 0xb98a5c)

    # ---- the glass room at the end, its doors open on the way down to the apron
    G = [(222.6, -9.9), (244.2, -6.3), (244.2, 6.4), (222.6, 9.7)]; rc = 49.7
    hall(Polygon(G), 'lit slabs', stone, 0xeceae4, 2.0, csize=2.6, cy=rc)
    for i in range(3): glassy(k, G[i], G[i + 1], ((1, 0) and (0.16, 1) if i == 0 else (-1, 0) if i == 1 else (0.16, -1)), F + 0.35, rc - 0.4, rc, gaps=[(12.7 / 2 - AP.ENDW / 2 - 0.05, 12.7 / 2 + AP.ENDW / 2 - 0.05)] if i == 1 else (), step=2.6)
    Line((244.2, -6.3), (244.2, 6.4), (-1, 0)).sheet(k, 'lit render', 2.8, 9.8, AP.ENDH, rc, WHITE)
    for u in (227.0, 233.0, 239.0): strip(k, (u, -5.0), (u, 5.0), rc - 0.02, power=2.2)
    for u, v, t in ((229.0, -7.2, 0.1), (232.0, -6.8, 0.1), (229.0, 7.1, 3.2), (232.0, 6.7, 3.0)): armchair(k, u, v, t, 0xc96f4a)
    for u, v in ((226.0, -7.8), (226.0, 7.7), (242.6, -5.0), (242.6, 5.0)): plant(k, u, v, 1.8, 0.4)

# from afar: a lit sheet in each way in, till the hall itself is there
far = kit('far')
for v in DOORS: Line((-19.05, v - 2.9), (-19.05, v + 2.9), (-1, 0)).sheet(far, 'lamp', 0, 5.8, F, HEAD, lambda a, b, y: dim(mixed(0xffe2b4, 0x8a8078, 0.55 if y < F + 1.4 else 0.2), 0.85), 0, True)
Line((244.3, -AP.ENDW / 2), (244.3, AP.ENDW / 2), (1, 0)).sheet(far, 'lamp', 0, AP.ENDW, F, AP.ENDH, lambda a, b, y: dim(mixed(0xffe2b4, 0x8a8078, 0.5 if y < F + 1.4 else 0.2), 0.8), 0, True)

# what stands along the arcade: the columns, the bollards between the ways in, the ends' glass
for z in AP.RIB:
    if AP.WAY0 + 1 < z + 4.5 < AP.WAY1 - 1: post(AP.FX + 0.6 - O[0], z + 4.5 - O[1], 0.35, 0.45, C)
at = -45.7
for v in (*DOORS, 66.6): both((-22.0, at), (-22.0, v - 3.5), (-1, 0), F + 0.9); at = v + 3.5
for v in (-45.7, 63.0): both((-21.9, v), (-17.4, v), (0, 1), C)

# ---------------------------------------------------------------- the roofs, as the survey has them
P = lambda u0, u1, v0, v1, y: H.roofs.append(dict(p=[(u0, v0), (u1, v0), (u1, v1), (u0, v1)], y=y))
WO, EO = lambda u, v: 50.0 + 0.6543 * (u - NA), lambda u, v: 54.5 - 0.418 * (u - 6.0)
P(-22.2, 25.1, -108.8, 97.1, 49.6); P(25.1, 32.8, -108.8, 97.1, 49.2); P(NA, 4.4, -90.5, 63, WO); P(4.4, 6.0, -90.5, 63, 63.7); P(6.0, NB, -90.5, 63, EO)
for a, b in ((-108.5, -90.5), (63, 90)): P(NA, -6.07, a, b, WO); P(-6.07, 7.8, a, b, 53.75); P(7.8, NB, a, b, EO)
for g in (1, -1):
    for (d0, y0), (d1, y1) in zip(AP.PROF, AP.PROF[1:]): a, b = sorted((RV + g * d0, RV + g * d1)); P(32.5, 222.9, a, b, lambda u, v, g=g, d0=d0, y0=y0, s=(y1 - y0) / (d1 - d0): y0 + (g * (v - RV) - d0) * s)
H.roofs.append(dict(p=[(222.9, -10.3), (244.7, -6.8), (244.7, 6.8), (222.9, 10.5)], y=lambda u, v: 52.32 - (u - 222.9) * 1.25 / 21.5))
H.hide = Polygon(OUT).buffer(0.5, join_style=2)
if __name__ == '__main__': finish(ground=40.0, zones={'a': (5, 8, 49, 66), 'b': (138, 0, 48, 109), 'c': (5, -67, 47, 36)}, free=unary_union([Polygon(OUT).buffer(0.4, join_style=2), R(-22.4, -45.7, -17, 63.0)]))
