"""Kadriorg palace from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try
to locate the exact door locations and if possible floor plan etc."), over the kit of Tartu's halls (tools/tartu/blender/halls.py, insides.py). Its outside
is kadriorg.py's, whose middle doors on both sides stand open.

What is known of it (kadriorumuuseum.ekm.ee, its history and its guide): one comes in from the low side by the porch and goes up to the main floor, which
lies level with the flower garden on the other side; the great hall stands in the middle of that floor, two storeys high, white with stucco and a painted
ceiling of Diana and Actaeon, a fireplace at each end; the banqueting hall towards the garden was built on for the head of state in the 1930s; the rest is
the art museum's rooms. The two doors, the storeys' heights, every window and the size of the main block and of the banqueting hall are the outside's own,
which is measured. Made up: the stairs, which are a slope that turns once in the south half; which walls stand where between the rooms beside the great
hall; the ways between them, wide enough for a car, and what hangs on the walls. Both doors are 4.2 m wide for the car, twice what they are.

  <python with bpy> tools/tln/blender/kadriorgin.py    # public/data/tln/bake/halls/kadriorg(in).bin, src/world/tln/halls/kadriorg.json

Frame: the palace garden's own (kadrimesh.js): u out along the garden's axis, v south, heights the map's."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402

O, YAW = (-3105.1, 2775.7), -0.3159
F, M, C0 = 10.36, 14.3, 13.95                                              # (the ground floor, the main floor, the ceiling under it)
UW, UE, VN, VS, BE = -21.2, -8.0, -18.2, 18.2, -0.55                       # (the main block from inside, the banqueting hall's garden wall)
OUT = [(-25.5, -5.2), (-21.94, -5.2), (-21.94, -5.45), (-21.6, -5.45), (-21.6, -18.65), (-7.45, -18.65), (-7.45, -12.6), (-0.15, -12.6)]
OUT += [(u, -v) for u, v in reversed(OUT)]
begin('kadriorg', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, C0, 13.24, 26.6, city='tln'); H.level = True
WHITE_, WARM, STUC, PINK, OCHRE, GREEN, WINE, GILT, OAK_, MARB, SKY, FLOOR_ = 0xf3eee4, 0xefe4cf, 0xfaf7f0, 0xe9cdbd, 0xeedaa6, 0x7f9482, 0x9a5a52, 0xcaa04a, 0xa87c52, 0xcfc8bd, 0xbcd0dc, 0xb7ada0
k = kit('in')
front_ = door('porch', (-25.5, 0), 4.3, far=3.2)
with level(M, 18.55, 17.4): back_ = door('garden', (-0.15, 0), 4.2, far=2.0, g=14.28)


def windowed(l, y0, y1, W, col, part='lit render', o=0.0, deep=0.34, size=2.2, solid=True, top=None, low=None, foot=True, trim=STUC, rows=(1.4, 2.8)):
    """A wall seen from l.n with windows one looks out of: W [(its middle, how wide, foot, head) ...], those over one another as wide as each other."""
    x = 0.0; S_ = {}
    for s, w, a, b in W: S_.setdefault((round(s - w / 2, 2), round(s + w / 2, 2)), []).append((a, b))
    for (s0, s1), H_ in [*sorted(S_.items()), ((l.L, l.L), [])]:
        inner(k, l, x, s0, y0, y1, part, col, size, rows, o)
        if foot and s0 - x > 0.05: l.block(k, 'lit render', x, s0, o, o + 0.04, y0, y0 + 0.18, trim, 'azbi')
        y = y0
        for a, b in [*sorted(H_), (y1, y1)] if s1 > s0 else []:
            if a - y > 0.02: inner(k, l, s0, s1, y, a, part, col, size, (), o)
            if b > a:
                for p, q, n in (((s0, a), (s0, b), l.E), ((s1, a), (s1, b), l.W), ((s0, a), (s1, a), (0, 0, 1)), ((s0, b), (s1, b), (0, 0, -1))): k.face(part, [l.P(p[0], o, p[1]), l.P(q[0], o, q[1]), l.P(q[0], o - deep, q[1]), l.P(p[0], o - deep, p[1])], trim, n)
                kit('near').face('clear', [l.P(s0, o - deep + 0.05, a), l.P(s1, o - deep + 0.05, a), l.P(s1, o - deep + 0.05, b), l.P(s0, o - deep + 0.05, b)], 0x5a6f74, l.N); m = (s0 + s1) / 2; n = max(2, round((b - a) / 0.55))
                l.block(k, 'lit render', m - 0.035, m + 0.035, o - deep + 0.03, o - deep + 0.09, a, b, trim, 'tbi'); [l.block(k, 'lit render', s0, s1, o - deep + 0.03, o - deep + 0.08, a + (b - a) * i / n - 0.018, a + (b - a) * i / n + 0.018, trim, 'azi') for i in range(1, n)]
                for q0, q1, z0, z1 in ((s0 - 0.14, s0, a - 0.1, b + 0.14), (s1, s1 + 0.14, a - 0.1, b + 0.14), (s0, s1, b, b + 0.14), (s0, s1, a - 0.1, a)): l.block(k, 'lit render', q0, q1, o, o + 0.06, z0, z1, trim, 'i')
            y = b
        x = s1
    if solid: both(l.p(0), l.p(l.L), l.n, y1 if top is None else top, low)
    return l


def cove(u0, v0, u1, v1, y0, y1, d, col, edge=GILT, n=4, step=1.8):
    """The rounded foot of a ceiling round a room, from the walls at y0 to the flat field at y1, d in from them; a gilded line at each end of it."""
    q = lambda t: (d * (1 - math.cos(t)), y0 + (y1 - y0) * math.sin(t))
    for a, b, p in (((u0, v0), (u1, v0), (0, 1)), ((u1, v0), (u1, v1), (-1, 0)), ((u1, v1), (u0, v1), (0, -1)), ((u0, v1), (u0, v0), (1, 0))):
        l = Line(a, b, p); m = max(1, round(l.L / step))
        for i in range(n):
            (o0, z0), (o1, z1) = q(math.pi / 2 * i / n), q(math.pi / 2 * (i + 1) / n)
            for j in range(m): s = lambda e, o: o + (l.L - 2 * o) * e / m; k.face('lit render', [l.P(s(j, o0), o0, z0), l.P(s(j + 1, o0), o0, z0), l.P(s(j + 1, o1), o1, z1), l.P(s(j, o1), o1, z1)], col, (l.n[0] * 0.6, l.n[1] * 0.6, -0.8))
        l.block(k, 'lit render', 0, l.L, 0, 0.16, y0 - 0.2, y0 - 0.05, STUC, 'azi'); l.block(k, 'lit render', 0, l.L, 0, 0.1, y0 - 0.05, y0 + 0.03, edge, 'azi'); l.block(k, 'lit render', d, l.L - d, d - 0.03, d + 0.05, y1 - 0.05, y1, edge, 'azt')


def pil_(l, s, y0, y1, w=0.62, col=STUC, cap=GILT):
    """A flat pillar on a wall: its foot, its field, its capital with a gilded scroll each side."""
    l.block(k, 'lit render', s - w / 2 - 0.05, s + w / 2 + 0.05, 0, 0.16, y0, y0 + 0.36, col, 'bi')
    for a, b in ((y0 + 0.36, (y0 + y1) / 2), ((y0 + y1) / 2, y1 - 0.42)): l.block(k, 'lit render', s - w / 2, s + w / 2, 0, 0.11, a, b, col, 'tbi')
    l.block(k, 'lit render', s - w / 2 - 0.05, s + w / 2 + 0.05, 0, 0.17, y1 - 0.42, y1 - 0.12, cap, 'i'); l.block(k, 'lit render', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.22, y1 - 0.12, y1, col, 'i')
def panel(l, s0, s1, y0, y1, col, edge=GILT, o=0.02, w=0.06):
    l.sheet(k, 'lit render', s0, s1, y0, y1, col, o)
    for q0, q1, z0, z1 in ((s0 - w, s0, y0 - w, y1 + w), (s1, s1 + w, y0 - w, y1 + w), (s0, s1, y0 - w, y0), (s0, s1, y1, y1 + w)): l.block(k, 'lit render', q0, q1, 0, o + 0.05, z0, z1, edge, 'i')
def garland(l, s, y, w, h=0.4, col=STUC, n=9):
    """A swag of stucco leaves between two bows."""
    for i in range(n):
        t = i / (n - 1); p = l.P(s - w / 2 + w * t, 0.1, y - h * 4 * t * (1 - t)); r = 0.1 + 0.07 * math.sin(math.pi * t); k.lathe('lit render', p[0], p[1], [(0.0, p[2] - r), (r, p[2]), (0.0, p[2] + r)], col, 6, cap=False)
def shut_door(l, s, y0, w, h, col=STUC, edge=GILT):
    """Two closed leaves in their frame, a picture's field over them."""
    l.block(k, 'lit render', s - w / 2 - 0.16, s + w / 2 + 0.16, 0, 0.12, y0, y0 + h + 0.16, col, 'bi')
    for g in (-1, 1):
        a, b = sorted((s + g * 0.03, s + g * w / 2)); l.block(k, 'lit wood', a, b, 0.1, 0.14, y0 + 0.02, y0 + h, dim(col, 0.96), 'bi')
        for i in range(3): panel(Line(l.p(0, 0.14), l.p(l.L, 0.14), l.n), a + 0.16, b - 0.16, y0 + 0.25 + i * h / 3.1, y0 + (i + 0.78) * h / 3.1 + 0.1, dim(col, 0.99), edge, 0.01, 0.03)
def hearth(l, s, y0, w=2.0, h=1.5):
    """A fireplace of white marble with the fire's glow in it and a mirror in a gilded frame over it."""
    for g in (-1, 1): l.block(k, 'lit render', *sorted((s + g * w / 2, s + g * (w / 2 - 0.36))), 0, 0.42, y0, y0 + h - 0.24, MARB, 'bi')
    l.block(k, 'lit render', s - w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.52, y0 + h - 0.24, y0 + h, STUC, 'i'); l.sheet(k, 'lit render', s - w / 2 + 0.3, s + w / 2 - 0.3, y0, y0 + h - 0.2, 0x3a302c, 0.05); l.sheet(k, 'lamp', s - 0.42, s + 0.42, y0 + 0.06, y0 + 0.42, 0xf0924a, 0.1, True)
    panel(l, s - w / 2 + 0.12, s + w / 2 - 0.12, y0 + h + 0.2, y0 + h + 2.4, lambda u, v, y: mixed(0xb9c6cc, 0xe9e2d8, min(1, max(0, (y - y0 - h) / 2.6))), GILT, 0.05, 0.12); c = l.p(s, 0.26); post(*c, w / 2 + 0.1, 0.3, y0 + h, l.d)
def sconce(l, s, y, power=9.0):
    c = l.P(s, 0.22, y); l.block(k, 'lit metal', s - 0.05, s + 0.05, 0, 0.22, y - 0.2, y - 0.1, GILT, 'i')
    for g in (-0.12, 0.12): p = l.P(s + g, 0.22, y); k.box('lamp', p[0] - 0.04, p[0] + 0.04, p[1] - 0.04, p[1] + 0.04, y - 0.1, y + 0.16, 0xffe9c0, 'b')
    H.lamps.append((*l.p(s, 0.45), y + 0.1, power))
def stove(u, v, l, h=3.3):
    """A stove of white and blue tiles in a corner."""
    for a, b, w in ((M, M + 0.4, 0.62), (M + 0.4, M + h - 0.3, 0.54), (M + h - 0.3, M + h, 0.62)): k.box('lit render', u - w, u + w, v - w, v + w, a, b, 0xf2f1ee, 'b')
    for q in sides([(u - 0.55, v - 0.55), (u + 0.55, v - 0.55), (u + 0.55, v + 0.55), (u - 0.55, v + 0.55)]):
        for i in range(3):
            for j in range(7): q.sheet(k, 'lit render', 0.16 + i * 0.3, 0.34 + i * 0.3, M + 0.58 + j * 0.34, M + 0.76 + j * 0.34, 0x6f8fb8, 0.012)
    post(u, v, 0.62, 0.62, M + h)


# ================================================================ the ways: floors and ceilings
V0, V1, RS, RM, T1 = -6.0, 5.0, 3.2, 12.2, 12.5                           # (the vestibule; the first slope from RS to RM, the landing at T1, the second back to V1)
UM = -14.35                                                               # (the wall between the two slopes)
up1 = lambda u, v: F + (T1 - F) * min(1, max(0, (v - RS) / (RM - RS))); up2 = lambda u, v: M + (T1 - M) * (v - V1) / (RM - V1)
line1 = lambda u, v: F + (T1 - F) * (v - RS) / (RM - RS)
chess = lambda a, b, n=5: (lambda u, v, y: mixed(a, b, ((int(math.floor(u / 1.3)) * 7 + int(math.floor(v / 1.3)) * 13) % n) / n))
H.base = [([(-25.5, -5.0), (-21.0, -5.0), (-21.0, V0), (UE, V0), (UE, RS), (-21.0, RS), (-21.0, 5.0), (-25.5, 5.0)], F, C0)]
hall(R(UM + 0.15, RS, UE, RM), 'lit slabs', FLOOR_, None, 1.3, plane=line1, first=True)
hall(R(UW, V1, UM - 0.15, RM), 'lit slabs', FLOOR_, None, 1.3, plane=up2)
with level(T1, 22.2): hall(R(UW, RM, UE, VS), 'lit slabs', FLOOR_, None, 1.3)
hall(R(UW, V0, UE, V1), None, 0, WHITE_, csize=1.7); tiles(k, 'lit slabs', R(UW, V0, UE, RS).union(R(UW, RS, UM + 0.15, V1)), F, 1.3, lambda i, j: mixed(0xc9c0b2, 0x9d8f86, 0.75 if (i + j) % 2 else 0.1), 1)
hall(R(-25.5, -5.0, UW, 5.0), 'lit slabs', 0xb4aea3, None, 1.4); H.halls[-1].update(cam=True, y=13.6)
with level(M, 22.2): hall(R(UW, V1, UE, VS), None, 0, STUC, csize=2.0)
with level(M, 22.3):
    P0 = R(UW, V0 + 0.8, UE, V1 - 0.3); hall(P0, None, 0, None); H.halls[-1].update(cam=True); tiles(k, 'lit boards', R(UW, -5.5, UE, V1), M, 1.1, lambda i, j: mixed(OAK_, 0xc79a6a, 0.8 if (i + j) % 2 else 0.05), 1)
with level(M, 18.4): hall(R(UW, VN, UE, -5.5), None, 0, STUC, csize=1.9); tiles(k, 'lit boards', R(UW, VN, UE, -5.5), M, 1.3, 0x9a6f4b, 1)
with level(M, 18.5): hall(R(UE + 0.5, -12.2, BE, 12.2), None, 0, STUC, csize=1.8); tiles(k, 'lit boards', R(UE, -12.2, BE + 0.4, 12.2), M, 1.1, lambda i, j: mixed(0xb98a5c, 0xcfa06d, 0.8 if (i + j) % 2 else 0.1), 1)
H.decks.append(dict(p=[(-21.6, -18.65), (-7.5, -18.65), (-7.5, V1), (-21.6, V1)], y=M))

# ================================================================ the vestibule, under the great hall
WR = ('lit render',)
l = Line((UW, V0), (UW, V1), (1, 0)); c = -V0
arched(l, F, C0, [(c - 2.1, c + 2.1, 12.86, 0.5)], 'lit render', WARM, 0.5, foot=(0.2, MARB), top=C0 - 0.05)
for v in (-3.5, 3.5): shut_door(l, c + v, F, 1.5, 2.5, 0x8b9caa, 0xb7c3cc)
leaf_open(k, l, c - 2.1, 1.0, F + 0.02, 12.8, 0x8b9caa, 'lit render', -1); leaf_open(k, l, c + 2.1, 1.0, F + 0.02, 12.8, 0x8b9caa, 'lit render', -1)
l = run((UE, V0), (UE, RS), (-1, 0), F, C0, 'lit render', WARM, top=C0 - 0.05, skirt=MARB); panel(l, 3.6, 8.4, F + 0.75, C0 - 0.45, lambda u, v, y: mixed(0x8f9f78, SKY, min(1, max(0, (y - F - 1.0) / 1.3))), GILT, 0.05, 0.1)
l = run((UW, V0), (UE, V0), (0, 1), F, C0, 'lit render', WARM, top=C0 - 0.05, skirt=MARB); counter(k, Line((UW + 1.5, V0 + 1.0), (UW + 6.2, V0 + 1.0), (0, 1)), 0, 4.7, 0x8a6446, MARB, solid=True); rack(k, UE - 2.6, V0 + 0.7, (1, 0), 3.6); letters(k, l, 3.9, C0 - 1.05, 'KASSA', 0.3, GILT, 0.05, 'lamp', 0, BOLD, True)
run((UW, V1), (UM + 0.15, V1), (0, -1), F, C0, 'lit render', WARM, top=C0 - 0.05, skirt=MARB)
l = Line((UW, V1), (UM, V1), (0, -1)); picture(k, l, 3.4, F + 0.95, 3.0, 1.7, (0x6d7a58, 0xa8b48c, 0xd9c8a8, 0xb9cddb))
for v in (-3.45, 3.0):
    column(k, -15.4, v, 0.3, STUC, y1=C0 - 0.3); k.box('lit render', -15.4 - 0.42, -15.4 + 0.42, v - 0.42, v + 0.42, C0 - 0.3, C0 - 0.12, GILT, ''); k.box('lit render', -15.4 - 0.4, -15.4 + 0.4, v - 0.4, v + 0.4, F, F + 0.25, MARB, 'b')
    k.box('lit render', UW, UE, v - 0.24, v + 0.24, C0 - 0.16, C0, STUC, 't')
k.box('lit render', -15.64, -15.16, V0, V1, C0 - 0.16, C0, STUC, 't')
for u, v in ((-18.4, -0.2), (-11.6, -0.2), (-18.4, -4.6), (-11.4, -4.4), (-18.4, 4.0)): k.lathe('lamp', u, v, [(0.0, C0 - 0.62), (0.2, C0 - 0.5), (0.24, C0 - 0.34), (0.1, C0 - 0.24)], 0xffe9c8, 10, cap=False); k.bar('lit metal', (u, v, C0 - 0.26), (u, v, C0), 0.05, 0.05, GILT, 'az'); lamp_at(u, v, C0 - 0.8, 17.0)

# ================================================================ the stairs' hall: two slopes and a landing under one high ceiling
SY = 22.2; ST = OCHRE
WINS = lambda vs, rows: [(v, 1.18, a, b) for v in vs for a, b in rows]
l = Line((UW, V1), (UW, VS), (1, 0)); windowed(l, T1 - 0.6, SY, WINS([v - V1 for v in (6.86, 9.68, 13.46, 16.28)], ((15.22, 17.45), (19.72, 21.42))), ST, top=21.5, foot=False, rows=(4.0, 6.0, 8.0))
l = run((UE, RS), (UE, VS), (-1, 0), F, SY, 'lit render', ST, top=21.5, skirt=MARB, rows=(1.4, 2.8, 4.6, 6.5, 8.5, 10.2))
for s, w, y, h, cols in ((V1 - RS + 3.6, 2.6, 14.2, 3.4, (0x5a5b46, 0x8d8a5e, 0xd4b488, 0xa9bccb)), (V1 - RS + 9.6, 3.4, 15.0, 2.5, (0x51606c, 0x8aa0a8, 0xdcc6a8, 0xc7a9a0)), (V1 - RS + 6.6, 1.6, 14.9, 2.0, (0x4b3a34, 0x8a5548, 0xd9b592))): picture(k, l, s, y, w, h, cols)
l = run((UW, VS), (UE, VS), (0, -1), T1, SY, 'lit render', ST, top=21.5, skirt=MARB, rows=(1.4, 2.8, 5, 7.2)); picture(k, l, 6.6, T1 + 1.6, 5.2, 3.4, (0x57624a, 0x9aa27a, 0xe0c9a6, 0xb7cad6, 0x9fb4c8)); [sconce(l, s, T1 + 2.9) for s in (2.6, 10.6)]
AW, AS, AR = 4.9, 16.7, 1.6                                                # (the arch into the great hall)
l = Line((UW, V1), (UM - 0.15, V1), (0, 1)); m = l.L / 2; arched(l, M, SY, [(m - AW / 2, m + AW / 2, AS, AR)], 'lit render', ST, 0.35, rows=(2.4, 4.6, 6.6), top=21.5, soffit=STUC)
l = Line((UM - 0.15, V1), (UE, V1), (0, 1)); inner(k, l, 0, l.L, C0 - 0.0, SY, 'lit render', ST, 2.2, (5.2, 7.2, 9.2)); both(l.a, l.b, l.n, 21.5, C0 - 0.5); picture(k, l, l.L / 2, 15.6, 3.2, 2.6, (0x6b5a48, 0xa98a68, 0xe3cfae, 0xb9c9d6))
k.face('lit render', [(UM + 0.15, V1, C0), (UE, V1, C0), (UE, V1 - 0.3, C0), (UM + 0.15, V1 - 0.3, C0)], STUC, (0, 0, -1))
# (the wall between the slopes: it goes up with the second one, a balustrade on it)
n = 6
for i in range(n):
    a, b = V1 + (RM - V1) * i / n, V1 + (RM - V1) * (i + 1) / n
    for u, w in ((UM + 0.15, 1), (UM - 0.15, -1)): y_ = (lambda v: line1(0, v)) if w > 0 else (lambda v: up2(0, v)); k.face('lit render', [(u, a, y_(a)), (u, b, y_(b)), (u, b, up2(0, b) + 0.22), (u, a, up2(0, a) + 0.22)], WARM, (w, 0, 0))
    k.face('lit render', [(UM - 0.15, a, up2(0, a) + 0.22), (UM + 0.15, a, up2(0, a) + 0.22), (UM + 0.15, b, up2(0, b) + 0.22), (UM - 0.15, b, up2(0, b) + 0.22)], STUC, (0, 0, 1))
    for j in range(5):
        v = a + (b - a) * (j + 0.5) / 5; y = up2(0, v) + 0.2; k.lathe('lit render', UM, v, [(0.06, y), (0.1, y + 0.24), (0.045, y + 0.5), (0.07, y + 0.64)], STUC, 6, cap=False)
k.bar('lit render', (UM, V1, up2(0, V1) + 0.88), (UM, RM, up2(0, RM) + 0.88), 0.3, 0.14, STUC)
for v in (V1 + 0.15, RM): k.box('lit render', UM - 0.22, UM + 0.22, v - 0.22, v + 0.22, line1(0, v) - 0.3 if v > 6 else F, up2(0, v) + 1.05, STUC, 'b'); ball(k, UM, v, up2(0, v) + 1.28, 0.23, GILT)
both((UM + 0.15, V1), (UM + 0.15, RM + 0.2), (1, 0), M + 1.1); both((UM - 0.15, V1), (UM - 0.15, RM + 0.2), (1, 0), M + 1.1); post(UM, RM, 0.24, 0.24, T1 + 1.4)
cove(UW, V1, UE, VS, 21.6, SY, 0.7, STUC); chandelier(k, UM, 10.4, 18.6, 0.95, SY, 2, GILT, 210.0, 12); lamp_at(UM, 15.6, 19.0, 60); [sconce(Line((UE, RS), (UE, VS), (-1, 0)), s, F + 4.6 + t, 12) for s, t in ((4.2, 0.0), (13.4, 1.4))]

# ================================================================ the great hall: white stucco, two rows of windows, the painted ceiling
GY = 22.3; TOP = 21.6
l = Line((UW, -5.2), (UW, V1 - 0.3), (1, 0)); c = 5.2; windowed(l, M, GY, WINS((c - 3.27, c + 3.27), ((15.22, 17.45), (19.72, 21.42))), WHITE_, top=TOP, trim=STUC, rows=(1.4, 3.4, 5.4)); shut_door(l, c, M, 1.7, 3.0); panel(l, c - 0.9, c + 0.9, 19.4, 21.0, PINK)
for s in (1.0, c - 1.75, c + 1.75, l.L - 0.75): pil_(l, s, M, 21.5)
[sconce(l, s, M + 2.2, 10) for s in (c - 1.75, c + 1.75)]
DW = 4.6; l = Line((UE, V1 - 0.3), (UE, -5.2), (-1, 0)); c = V1 - 0.3; arched(l, M, GY, [(c - DW / 2, c + DW / 2, 16.5, 1.4)], 'lit render', WHITE_, 0.62, foot=(0.18, STUC), top=TOP, soffit=STUC, rows=(1.4, 3.6, 5.6))
for s in (0.55, c - DW / 2 - 0.5, c + DW / 2 + 0.5, l.L - 0.55): pil_(l, s, M, 21.5)
panel(l, c - 1.7, c + 1.7, 18.9, 20.9, lambda u, v, y: mixed(0x9fae86, 0xcfdbe2, min(1, max(0, (y - 19.0) / 1.7)))); garland(l, c, 21.35, 3.0); [panel(l, s - 0.55, s + 0.55, M + 0.9, M + 3.4, PINK) for s in (1.45, l.L - 1.5)]
l = Line((UE, -5.2), (UW, -5.2), (0, 1)); nq = (4.4, 4.4)                  # (north: the arch into the pictures' rooms, a hearth beside it)
arched(l, M, GY, [(7.0, 11.4, 16.5, 1.4)], 'lit render', WHITE_, 0.3, foot=(0.18, STUC), top=TOP, soffit=STUC, rows=(1.4, 3.6, 5.6)); hearth(l, 3.2, M)
for s in (0.5, 1.5, 4.9, 6.3, 12.1, l.L - 0.35): pil_(l, s, M, 21.5, 0.5)
panel(l, 7.8, 10.6, 18.8, 20.9, PINK); garland(l, 9.2, 20.6, 2.4); panel(l, 2.1, 4.3, 18.8, 20.9, PINK); garland(l, 3.2, 20.6, 1.9)
l = Line((UW, V1 - 0.3), (UE, V1 - 0.3), (0, -1)); m = (UM - 0.15 - UW) / 2; arched(l, M, GY, [(m - AW / 2, m + AW / 2, AS, AR)], 'lit render', WHITE_, 0.0, foot=(0.18, STUC), top=TOP, rows=(1.4, 3.6, 5.6)); hearth(l, 10.4, M)
for s in (0.4, 6.55, 8.6, 12.2, l.L - 0.4): pil_(l, s, M, 21.5, 0.5)
panel(l, m - 1.5, m + 1.5, 19.1, 21.0, PINK); garland(l, m, 20.7, 2.5); panel(l, 9.3, 11.5, 18.8, 20.9, PINK); garland(l, 10.4, 20.6, 1.9)
cove(UW, -5.2, UE, V1 - 0.3, 21.6, GY, 1.0, PINK, n=4)
q0, q1, w0, w1 = UW + 1.0, UE - 1.0, -4.2, V1 - 1.3; tiles(k, 'lit render', R(q0, w0, q1, w1), GY, 1.8, STUC, -1)
import numpy as np                                                         # noqa: E402
rn = np.random.default_rng(1718); E_ = lambda t, r=1.0: ((q0 + q1) / 2 + 3.7 * r * math.cos(t), (w0 + w1) / 2 + 2.7 * r * math.sin(t)); N_ = 32
for i in range(N_):                                                        # (Diana and Actaeon: a sky, clouds, trees round its foot, figures as light and dark masses)
    a, b = 2 * math.pi * i / N_, 2 * math.pi * (i + 1) / N_
    for j, (r0, r1) in enumerate(((0.0, 0.3), (0.3, 0.55), (0.55, 0.8), (0.8, 1.0))):
        s_ = math.sin((a + b) / 2); c_ = [mixed(0xaec6d8, 0xf0dcc0, rn.random() * 0.7), mixed(0xa9c0d2, 0xeac6ac, rn.random()), mixed(0x9fb4b4, 0xd8a98a, rn.random()) if s_ < 0.2 else mixed(0x7d8a5e, 0xa99a6c, rn.random()), mixed(0x8aa2b0, 0xc9b9a0, rn.random()) if s_ < -0.1 else mixed(0x4f5c40, 0x7a7048, rn.random())][j]
        k.face('lit render', [(*E_(a, r0), GY - 0.03), (*E_(b, r0), GY - 0.03), (*E_(b, r1), GY - 0.03), (*E_(a, r1), GY - 0.03)] if r0 else [(*E_(0, 0), GY - 0.03), (*E_(a, r1), GY - 0.03), (*E_(b, r1), GY - 0.03)], c_, (0, 0, -1))
    k.bar('lit render', (*E_(a, 1.03), GY - 0.06), (*E_(b, 1.03), GY - 0.06), 0.24, 0.12, GILT, 'az')
for dx, dy, c_, r in ((-1.1, 0.5, 0xe9c3a4, 0.42), (-0.5, 0.75, 0xf0d0b0, 0.36), (0.1, 0.55, 0xc8504a, 0.4), (0.9, 0.7, 0xead0b4, 0.36), (1.9, 0.35, 0x6e5440, 0.46), (2.3, 0.0, 0x8a6a4c, 0.3)):
    x, y = (q0 + q1) / 2 + dx, (w0 + w1) / 2 + dy; k.face('lit render', [(x + r * math.cos(t), y + r * 1.35 * math.sin(t), GY - 0.045) for t in [math.pi * 2 * i / 9 for i in range(9)]], c_, (0, 0, -1))
for g in (-1, 1):
    for h in (-1, 1): x, y = (q0 + q1) / 2 + g * 4.6, (w0 + w1) / 2 + h * 3.2; dome(k, 'lit render', (x, y), lambda r: GY - 0.12 + 0.1 * r / 0.7, (0.0, 0.35, 0.7), 14, lambda i, j: GILT if j else STUC)
chandelier(k, (UW + UE) / 2, -0.25, 18.3, 1.15, GY, 2, GILT, 250.0, 14); [lamp_at(u, v, 20.2, 24) for u in (-18.4, -10.8) for v in (-2.8, 2.3)]
for u, v, w in ((-20.55, 1.85, (0, 1)), (-20.55, -1.85, (0, 1))): bench(k, u, v, w, 0.9, 0xb98a5c)

# ================================================================ the pictures' room, north of it
PY = 18.4; l = Line((UW, VN), (UW, -5.5), (1, 0)); windowed(l, M, PY, WINS([v - VN for v in (-16.28, -13.46, -9.68, -6.86)], ((15.22, 17.45),)), GREEN, top=PY - 0.1)
l = run((UW, VN), (UE, VN), (0, 1), M, PY, 'lit render', GREEN, top=PY - 0.1, skirt=STUC)
for s, w, h, cols in ((1.9, 1.7, 1.2, (0x4a4a3a, 0x8b8a62, 0xd8c39e, 0xa5b6c2)), (4.5, 2.3, 1.7, (0x5b4636, 0x9c7a58, 0xe0c9a4, 0xb3c3cc)), (7.3, 1.5, 1.9, (0x3a322e, 0x7c4f42, 0xd9ab88, 0x6b5a50)), (10.2, 2.8, 1.7, (0x44564f, 0x86a08c, 0xe5d2b2, 0xa9bccb))): picture(k, l, s, M + 1.15, w, h, cols, GILT)
l = Line((UE, -5.5), (UE, VN), (-1, 0)); arched(l, M, PY, [(1.7, 6.1, 16.4, 1.1)], 'lit render', GREEN, 0.62, foot=(0.18, STUC), top=PY - 0.1, soffit=STUC); [picture(k, l, s, M + 1.2, w, 1.6, cols, GILT) for s, w, cols in ((8.0, 2.0, (0x5a4b3c, 0xa58863, 0xe6d0ae, 0x9fb2c0)), (10.9, 1.7, (0x35322f, 0x6a5148, 0xcfa080, 0x584a44)))]
l = Line((UW, -5.5), (UE, -5.5), (0, -1)); w_ = l.L; arched(l, M, PY, [(w_ - 11.4, w_ - 7.0, 16.5, 1.4)], 'lit render', GREEN, 0.0, foot=(0.18, STUC), top=PY - 0.1); [picture(k, l, s, M + 1.2, w, h, cols, GILT) for s, w, h, cols in ((8.0, 1.4, 1.7, (0x3d3530, 0x7d5a4a, 0xdab694, 0x5b4d47)), (10.9, 2.4, 1.6, (0x4d5a44, 0x93a077, 0xe3cfa9, 0xadc0cd)))]
cove(UW, VN, UE, -5.5, 17.85, PY, 0.5, STUC, 0xd9c8a2, 3); stove(UE - 0.75, VN + 0.75, None)
for u in (-18.0, -11.2): strip(k, (u, VN + 1.4), (u, -6.9), PY - 0.02, 0.14, 7.0)
u, v = UW + 1.3, VN + 1.4; k.lathe('lit render', u, v, [(0.5, M), (0.5, M + 0.12), (0.36, M + 0.2), (0.33, M + 0.95), (0.44, M + 1.05)], MARB, 14); k.lathe('lit render', u, v, [(0.24, M + 1.05), (0.17, M + 1.3), (0.24, M + 1.65), (0.28, M + 1.85), (0.1, M + 1.98), (0.09, M + 2.06), (0.16, M + 2.2), (0.15, M + 2.36), (0.0, M + 2.48)], STUC, 14, cap=False); post(u, v, 0.55, 0.55, M + 2.2)

# ================================================================ the banqueting hall, along the garden
BY = 18.5; l = Line((BE, 12.2), (BE, -12.2), (-1, 0)); c = 12.2; GW = [(c - b, 1.42, 15.15 if d else 14.9, 17.0) for b, d in ((10.35, 1), (7.05, 1), (3.75, 1), (-3.75, 1), (-7.05, 1), (-10.35, 1))]
a_ = Line((BE, 12.2), (BE, 2.62), (-1, 0)); windowed(a_, M, BY, [w for w in GW if w[0] < 9.6], WARM, top=BY - 0.1); b_ = Line((BE, -2.62), (BE, -12.2), (-1, 0)); windowed(b_, M, BY, [(w[0] - 14.82, *w[1:]) for w in GW if w[0] > 14.8], WARM, top=BY - 0.1)
g_ = Line((BE, 2.62), (BE, -2.62), (-1, 0)); arched(g_, M, BY, [(0.52, 4.72, 16.43, 1.5)], 'lit render', WARM, 0.4, foot=(0.18, STUC), top=BY - 0.1, soffit=STUC)
for s in (0.52, 4.72): leaf_open(k, g_, s, 1.0, M + 0.02, 16.4, 0xa9b7c0, 'lit render', -1)
for s in (0.35, 3.5, 6.8, 9.35, 15.05, 17.6, 20.9, l.L - 0.35): pil_(l, s, M, 18.0, 0.5)
l = Line((UE + 0.6, -12.2), (UE + 0.6, 12.2), (1, 0)); c = 12.2; ga = -5.5 - 1.7 + 12.2; arched(l, M, BY, [(ga - 4.4, ga, 16.4, 1.1), (c - DW / 2, c + DW / 2, 16.5, 1.4)], 'lit render', WARM, 0.0, foot=(0.18, STUC), top=BY - 0.1)
for s in (0.3, ga + 0.45, c - DW / 2 - 0.5, c + DW / 2 + 0.5, 18.2, 21.6, l.L - 0.3): pil_(l, s, M, 18.0, 0.5)
for s in (16.4, 19.9, 23.0): panel(l, s - 0.95, s + 0.95, M + 0.9, M + 3.1, lambda u, v, y: mixed(0xc3cdd0, 0xf0e6d6, min(1, max(0, (y - M - 0.9) / 2.2))), GILT, 0.04, 0.09)
for v, w in ((-12.2, 1), (12.2, -1)): l = run((UE + 0.6, v), (BE, v), (0, w), M, BY, 'lit render', WARM, top=BY - 0.1, skirt=STUC); shut_door(l, l.L / 2, M, 1.6, 2.7); [sconce(l, s, M + 2.1, 8) for s in (1.6, l.L - 1.6)]
for v in (-8.6, -5.2, -1.9, 1.9, 5.2, 8.6): k.box('lit render', UE + 0.6, BE, v - 0.2, v + 0.2, BY - 0.28, BY, STUC, 't'); k.box('lit render', UE + 0.6, BE, v - 0.23, v + 0.23, BY - 0.3, BY - 0.26, GILT, 'tns')
for v in (-7.0, 0.0, 7.0): chandelier(k, -4.0, v, 16.75, 0.75, BY, 1, GILT, 95.0, 10)
t0, t1, tu = 7.0, 11.0, -4.0; k.box('lit render', tu - 0.65, tu + 0.65, t0, t1, M + 0.05, M + 0.76, STUC, 'b'); post(tu, (t0 + t1) / 2, 1.1, 2.1, M + 1.0)      # (a laid table at its south end)
for i in range(5):
    v = t0 + 0.5 + i * 0.75; [chair(k, tu + g * 0.95, v, (0, g), 0x9c4a44, M) for g in (-1, 1)]; [k.lathe('lit render', tu + g * 0.42, v, [(0.0, M + 0.775), (0.15, M + 0.78)], 0xe4e2de, 10, cap=False) for g in (-1, 1)]; k.lathe('lit metal', tu, v + 0.3, [(0.05, M + 0.76), (0.02, M + 1.0), (0.0, M + 1.02)], GILT, 6, cap=False)

# ================================================================ from outside: the warm rooms behind the two doors, seen from afar; the roofs one can land on
far = kit('far')
for l, y0, sp, rs, o in ((Line((-21.94, -2.1), (-21.94, 2.1), (-1, 0)), F, 12.86, 0.45, 0.62), (Line((-0.15, 2.1), (-0.15, -2.1), (1, 0)), M, 16.43, 1.5, 0.5)):
    A = [(2.1 - 2.1 * math.cos(math.pi * i / 8), sp + rs * math.sin(math.pi * i / 8)) for i in range(9)]; g = lambda u, v, y, y0=y0: dim(0xf0c896, 0.5 if y < y0 + 0.9 else 0.72); l.sheet(far, 'lamp', 0, 4.2, y0, sp, g, -o, True)
    for (a, ya), (b, yb) in zip(A, A[1:]): far.face('lamp', [l.P(a, -o, sp), l.P(b, -o, sp), l.P(b, -o, yb), l.P(a, -o, ya)], dim(0xf0c896, 0.72), l.N, True)
hip_ = 0.4855; MU = -14.525
H.roofs = [dict(p=[(-25.5, -5.2), (-21.6, -5.2), (-21.6, 5.2), (-25.5, 5.2)], y=14.32), dict(p=[(-7.45, -12.6), (-0.15, -12.6), (-0.15, 12.6), (-7.45, 12.6)], y=19.16),
           dict(p=[(-21.65, -18.65), (MU, -11.75), (MU, 11.75), (-21.65, 18.65)], y=lambda u, v: 23.33 + hip_ * (u + 21.2)), dict(p=[(-7.45, -18.65), (-7.45, 18.65), (MU, 11.75), (MU, -11.75)], y=lambda u, v: 23.33 + hip_ * (-7.85 - u)),
           dict(p=[(-21.65, -18.65), (-7.45, -18.65), (MU, -11.75)], y=lambda u, v: 23.33 + 0.47 * (v + 18.25)), dict(p=[(-21.65, 18.65), (-7.45, 18.65), (MU, 11.75)], y=lambda u, v: 23.33 + 0.47 * (18.25 - v))]
# (the great hall's walls stand over the vestibule: a car down there drives under them)
for w in H.walls:
    if len(w) == 5 and w[4] > 15 and max(w[1], w[3]) < 5.01 and min(w[1], w[3]) > -5.3 and max(w[0], w[2]) < -7.9: w.append(M - 0.5)
for q in [q for q in H.posts if q[4] > M and -21.6 < q[0] < -7.9 and -5.5 < q[1] < 5.0]: H.posts.remove(q); block_at(*q[:4], q[4], M - 0.5, tuple(q[5:]))
H.hide = Polygon(OUT).buffer(0.3, join_style=2)
if __name__ == '__main__': finish(ground=10.05, power=0.36, zones={'a': (-11, 0, 15.5, 22)}, free=Polygon(OUT).buffer(0.3, join_style=2))
