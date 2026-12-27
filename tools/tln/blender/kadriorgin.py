"""Kadriorg palace from inside (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into. try
to locate the exact door locations and if possible floor plan etc.", then "a realism update to all the insides ... use whatever tools needed to get photos or
layouts"), over the kit of Tartu's halls (tools/tartu/blender/halls.py, insides.py). Its outside is kadriorg.py's, whose middle doors on both sides stand open.

After the plan of the main floor in the museum's own guide (kadriorumuuseum.ekm.ee) and some forty photographs of the rooms (Wikimedia Commons; for looking at
only): the great hall in the middle, two storeys high, a fireplace in each side wall, over it the Empress's initials on blue between two winged figures, on its
ceiling Diana and Actaeon in white stucco; the banqueting hall along the garden (1930s), its ends open to a room in each link; the front rooms one behind
another beside the great hall, their doors in one line; a stairs' hall on each side. One drives round the north half as one walks it: banqueting hall, great
hall, the two front rooms, the room behind them, the link, the banqueting hall again.
Made up: where stairs go up in the south half a slope does, round the corner of the stairs' hall into the link room; the doors on the round are 3.4 m wide where
they are 1.4 m; both ways in are 4.2 m, twice what they are; which picture hangs where; the shop on the low floor. Left out: the bathers of the ceiling's
painting, the north stairs behind their closed door, the upper floor's rooms.

  python3 tools/tln/blender/kadriorgart.py             # its painted pieces: public/data/tln/bake/halls/kadriorgart.webp
  <python with bpy> tools/tln/blender/kadriorgin.py    # public/data/tln/bake/halls/kadriorg(in).bin, src/world/tln/halls/kadriorg.json

Frame: the palace garden's own (kadrimesh.js): u out along the garden's axis, v south, heights the map's."""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from insides import *                                                     # noqa: F401,F403,E402
import naves as nv                                                        # noqa: E402
import kadriorgart as pic                                                 # noqa: E402

O, YAW = (-3105.1, 2775.7), -0.3159
F, M, C0, TL = 10.36, 14.3, 13.95, 13.7                                    # (the low floor, the main floor, the ceiling under it, the slope's landing)
UW, UG, UB, BE, LE = -21.2, -8.7, -7.87, -0.55, -2.3                       # (the front wall, the great hall's garden end, the banqueting hall's back, its garden wall, the links' garden wall)
VN, VS, GN, GS, BV, LV = -18.2, 18.2, -4.45, 4.25, 12.1, 12.75             # (the main block's ends, the great hall's sides, the banqueting hall's ends, the links' inner side)
P0_, P1_ = -14.9, -14.25                                                   # (the wall between the front rooms and what lies behind them)
OUT = [(-25.5, -5.2), (-21.94, -5.2), (-21.94, -5.45), (-21.6, -5.45), (-21.6, -18.65), (-7.45, -18.65), (-7.45, -17.9), (-1.9, -17.9), (-1.9, -12.6), (-0.15, -12.6)]
OUT += [(u, -v) for u, v in reversed(OUT)]
begin('kadriorg', O, (O[0] + math.cos(YAW), O[1] - math.sin(YAW)), OUT, F, C0, 13.24, 26.6, city='tln'); H.level = True; H.bright = 0.66
parts.hold(0.12); art('kadriorg'); Z = pic.R
WHITE_, STUC, GILT, MARB, BLUEG, CREAM, PALEG, NIGHT, ROSE, OAK_, SKIRT, BRASS = 0xf1ede4, 0xf3efe7, 0xc79c46, 0xc4c1ba, 0xcbd4da, 0xefe6d0, 0xd3dcc6, 0x39455c, 0xe4cfc0, 0x9c6b3e, 0x6b4a34, 0xd6c79c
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
def shut_door(l, s, y0, w, h, col=STUC, edge=GILT):
    """Two closed leaves in their frame, a picture's field over them."""
    l.block(k, 'lit render', s - w / 2 - 0.16, s + w / 2 + 0.16, 0, 0.12, y0, y0 + h + 0.16, col, 'bi')
    for g in (-1, 1):
        a, b = sorted((s + g * 0.03, s + g * w / 2)); l.block(k, 'lit render', a, b, 0.1, 0.14, y0 + 0.02, y0 + h, dim(col, 0.96), 'bi')
        for i in range(3): panel(Line(l.p(0, 0.14), l.p(l.L, 0.14), l.n), a + 0.16, b - 0.16, y0 + 0.25 + i * h / 3.1, y0 + (i + 0.78) * h / 3.1 + 0.1, dim(col, 0.99), edge, 0.01, 0.03)
def shut_glass(l, s, y0, w, h, n=6, col=STUC):
    """A closed double door glazed in small panes."""
    l.block(k, 'lit render', s - w / 2 - 0.13, s + w / 2 + 0.13, 0, 0.1, y0, y0 + h + 0.13, col, 'bi'); l.sheet(k, 'lit polished', s - w / 2, s + w / 2, y0 + 0.5, y0 + h, 0x7f929c, 0.105)
    l.block(k, 'lit wood', s - w / 2, s + w / 2, 0.1, 0.14, y0, y0 + 0.5, col, 'bi'); [l.block(k, 'lit wood', x - 0.03, x + 0.03, 0.1, 0.14, y0 + 0.5, y0 + h, col, 'tbi') for x in (s - w / 2 + 0.03, s, s + w / 2 - 0.03)]
    [l.block(k, 'lit wood', s - w / 2, s + w / 2, 0.1, 0.13, y0 + 0.5 + (h - 0.5) * i / n - 0.015, y0 + 0.5 + (h - 0.5) * i / n + 0.015, col, 'azi') for i in range(1, n + 1)]
def cased(l, s0, s1, y0, h, col=STUC, w=0.2, o=0.09):
    """The white frame round a way through a wall, a small cornice over it."""
    for a, b in ((s0 - w, s0), (s1, s1 + w)): l.block(k, 'lit render', a, b, 0, o, y0, y0 + h + w, col, 'bi')
    l.block(k, 'lit render', s0, s1, 0, o, y0 + h, y0 + h + w, col, 'i'); l.block(k, 'lit render', s0 - w - 0.08, s1 + w + 0.08, 0, o + 0.12, y0 + h + w + 0.14, y0 + h + w + 0.24, col, 'i'); l.block(k, 'lit render', s0 - w, s1 + w, 0, o * 0.6, y0 + h + w, y0 + h + w + 0.14, col, 'bti')
def moulded(l, y, h=0.34, o=0.2, s0=0.0, s1=None, eggs=False):
    """A cornice of stucco leaves (eggs: smaller, of eggs) along a wall."""
    s1 = l.L if s1 is None else s1; l.block(k, 'lit render', s0, s1, 0, o, y, y + h * 0.26, STUC, 'tiaz'); l.block(k, 'lit render', s0, s1, 0, o * 0.62, y + h * 0.26, y + h, STUC, 'tbiaz'); l.block(k, 'lit render', s0, s1, 0, o * 1.35, y + h, y + h * 1.22, STUC, 'iaz')
    r = Z['eggs'] if eggs else Z['leaves']; paint(l, s0, s1, y + h * 0.3, y + h * 0.98, r, o * 0.62 + 0.012, h * 0.68 * r[2] / r[3], step=4.0)
def pillar(l, s, y0, y1, w=0.6, col=STUC):
    """A flat pillar with a leafy capital."""
    l.block(k, 'lit render', s - w / 2 - 0.05, s + w / 2 + 0.05, 0, 0.17, y0, y0 + 0.42, col, 'bi'); l.block(k, 'lit render', s - w / 2, s + w / 2, 0, 0.12, y0 + 0.42, y1 - 0.62, col, 'tbi'); l.block(k, 'lit render', s - w / 2 - 0.02, s + w / 2 + 0.02, 0, 0.13, y1 - 0.62, y1, col, 'bi'); paint(l, s - w / 2 - 0.07, s + w / 2 + 0.07, y1 - 0.64, y1, Z['cap'], 0.15)
def shaped(l, s, y, w, h, r, o=0.05, n=20, back=None):
    """An oval piece of the picture on a wall, y its foot."""
    paint_shape(l, s, y, w, h, r, [(0.5, 0.5)] + [(0.5 + 0.5 * math.cos(2 * math.pi * i / n), 0.5 + 0.5 * math.sin(2 * math.pi * i / n)) for i in range(n + 1)], o, back=back)
def hung(l, s, y, w, h, r, o=0.04, col=GILT):
    """A picture in its gilt frame, on two rods from a brass rail."""
    l.block(k, 'lit metal', s - w / 2 - 0.1, s + w / 2 + 0.1, 0, o + 0.03, y - 0.1, y + h + 0.1, col, 'i'); paint(l, s - w / 2, s + w / 2, y, y + h, Z[r], o + 0.04, step=4.0)
def rail_(l, s0, s1, y): l.block(k, 'lit metal', s0, s1, 0.03, 0.06, y, y + 0.03, GILT, 'iaz')
def stove(l, s, y0, h=3.3, w=0.95):
    """A tall stove of patterned tiles, narrower towards its head."""
    for a, b, q in ((0.0, 0.34, w + 0.1), (0.34, h * 0.56, w), (h * 0.56, h * 0.62, w + 0.12), (h * 0.62, h - 0.22, w * 0.82), (h - 0.22, h, w * 0.94)):
        big = b - a > 0.5; l.block(k, 'lit render', s - q / 2, s + q / 2, 0, q * 0.62, y0 + a, y0 + b, 0xe9e4d6, 'i' if a else 'bi')
        if big:
            paint(l, s - q / 2, s + q / 2, y0 + a, y0 + b, Z['tile'], q * 0.62 + 0.006, q / 3, q / 3, step=4.0)
            for g in (-1, 1): m = Line(l.p(s + g * q / 2, 0.0), l.p(s + g * q / 2, q * 0.62), (l.d[0] * g, l.d[1] * g)); paint(m, 0, m.L, y0 + a, y0 + b, Z['tile'], 0.006, q * 0.62 / 2, q / 3, step=4.0)
    l.block(k, 'lit metal', s - 0.16, s + 0.16, w * 0.62, w * 0.62 + 0.02, y0 + 0.5, y0 + 0.78, 0x4a4038, 'i'); c = l.p(s, w * 0.31); post(*c, w / 2 + 0.06, w * 0.34, y0 + h, l.d)
def fireplace(l, s, y0, w=2.3, h=1.55, deep=0.62, arms=None):
    """The great hall's fireplace of grey stone, a mirror in carved leaves over it, an urn of flowers at each side."""
    for a, b in ((s - w / 2, s - w / 2 + 0.36), (s + w / 2 - 0.36, s + w / 2)): l.block(k, 'lit marble', a, b, 0, deep, y0, y0 + h - 0.14, MARB, 'bi')
    l.block(k, 'lit marble', s - w / 2 + 0.36, s + w / 2 - 0.36, 0, deep, y0 + h - 0.52, y0 + h - 0.14, MARB, 'i'); l.block(k, 'lit marble', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, deep + 0.12, y0 + h - 0.14, y0 + h, 0xd9d6cf, 'i'); l.block(k, 'lit marble', s - w / 2 - 0.2, s + w / 2 + 0.2, 0, deep + 0.45, y0, y0 + 0.06, MARB, 'bi')
    paint(l, s - w / 2, s + w / 2, y0 + 0.06, y0 + h - 0.14, Z['hearth'], deep + 0.012); l.sheet(k, 'lamp', s - 0.34, s + 0.34, y0 + 0.14, y0 + 0.3, 0xd9783a, deep + 0.02, True); H.lamps.append((*l.p(s, deep + 0.7), y0 + 0.5, 5.0))
    shaped(l, s, y0 + h + 0.12, 1.45, 2.5, Z['glass'], 0.1, 24, (STUC, 0.09))
    for g in (-1, 1): c = l.p(s + g * (w / 2 - 0.16), 0.34); k.lathe('lit render', *c, [(0.13, y0 + h), (0.08, y0 + h + 0.1), (0.17, y0 + h + 0.28), (0.13, y0 + h + 0.42)], STUC, 10, cap=False); [ball(k, c[0] + 0.1 * math.cos(a), c[1] + 0.1 * math.sin(a), y0 + h + 0.5 + 0.07 * (i % 2), 0.075, (0xd98c86, 0xe9d9c4, 0xe3b45c, 0x7f9a5c)[i % 4]) for i, a in enumerate(np.linspace(0, 5.0, 5))]
    post(*l.p(s, deep / 2 + 0.1), w / 2 + 0.12, deep / 2 + 0.16, y0 + h, l.d)
def lamp2(l, s, y, power=8.0):
    """Two candles' lamps on brass arms."""
    l.block(k, 'lit metal', s - 0.06, s + 0.06, 0, 0.03, y - 0.28, y + 0.06, GILT, 'i')
    for g in (-1, 1): k.tube('lit metal', [l.P(s, 0.03, y - 0.12), l.P(s + g * 0.12, 0.16, y - 0.2), l.P(s + g * 0.17, 0.2, y)], 0.014, GILT, 5); c = l.p(s + g * 0.17, 0.2); k.lathe('lamp', *c, [(0.05, y), (0.07, y + 0.05), (0.045, y + 0.17), (0.0, y + 0.19)], 0xffe6bc, 7, cap=False)
    H.lamps.append((*l.p(s, 0.5), y + 0.1, power))
def statue(u, v, y, h=1.9, plinth=0.9, col=0xeae7e0, a=0.0):
    """A white figure in long cloth on a dark plinth."""
    k.box('lit marble', u - 0.36, u + 0.36, v - 0.36, v + 0.36, y, y + plinth, 0x4d4a4c, 'b'); z = y + plinth; q = h / 1.9; c, s = math.cos(a), math.sin(a)
    k.lathe('lit render', u, v, [(0.3 * q, z), (0.27 * q, z + 0.3 * q), (0.22 * q, z + 0.85 * q), (0.16 * q, z + 1.1 * q), (0.21 * q, z + 1.4 * q), (0.17 * q, z + 1.52 * q), (0.06 * q, z + 1.58 * q), (0.055 * q, z + 1.65 * q)], col, 11, cap=False); ball(k, u, v, z + 1.77 * q, 0.125 * q, col)
    for g, T in ((1, [(0.2, 1.46), (0.34, 1.2), (0.24, 0.98)]), (-1, [(0.2, 1.46), (0.31, 1.26), (0.3, 1.62)])): k.tube('lit render', [(u + g * d * q * c, v + g * d * q * s, z + e * q) for d, e in T], 0.05 * q, col, 6)
    post(u, v, 0.38, 0.38, y + plinth + h)
def case(u, v, way, w=1.5, col=0x3b2f3a, y=M):
    """A glass case with cups and plates in it."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); l.block(k, 'lit wood', 0, w, -0.3, 0.3, y, y + 0.85, col, 'b'); l.block(k, 'lamp', 0.05, w - 0.05, -0.25, 0.25, y + 0.85, y + 0.86, 0xfff0d8, 'bazio', lit=True)
    for i in range(round(w / 0.3)): c = l.p(0.2 + i * 0.3, 0.1 * (-1) ** i); k.lathe('lit render', *c, [(0.05, y + 0.87), (0.09, y + 1.0), (0.05, y + 1.1), (0.07, y + 1.16)], (0xe9e6de, 0x5f7ea8, 0xd9a89a, 0xe3cf9a)[i % 4], 8, cap=False)
    for n_, a_, b_ in ((l.N, 0.3, 1), (l.I, -0.3, 1)): kit('near').face('clear', [l.P(0, a_, y + 0.85), l.P(w, a_, y + 0.85), l.P(w, a_, y + 1.6), l.P(0, a_, y + 1.6)], 0x5a6f74, n_)
    [l.block(k, 'lit metal', s - 0.015, s + 0.015, o - 0.015, o + 0.015, y + 0.85, y + 1.6, col, 'tb') for s in (0.015, w - 0.015) for o in (-0.3, 0.3)]; l.block(k, 'lit wood', -0.02, w + 0.02, -0.32, 0.32, y + 1.6, y + 1.66, col); post(u, v, w / 2 + 0.04, 0.36, y + 1.6, way)
def track(a, b, y, n, aim, power=5.0):
    """Museum spots on a rail under the ceiling, turned to a wall."""
    l = Line(a, b, aim); l.block(k, 'lit metal', 0, l.L, -0.02, 0.02, y - 0.05, y, STUC, 't')
    for i in range(n): c = l.p(l.L * (i + 0.5) / n, 0.05); k.bar('lit metal', (*c, y - 0.06), (c[0] + aim[0] * 0.14, c[1] + aim[1] * 0.14, y - 0.24), 0.09, 0.09, STUC); k.face('lamp', [(c[0] + aim[0] * 0.16 + 0.05 * math.cos(t), c[1] + aim[1] * 0.16 + 0.05 * math.sin(t), y - 0.262) for t in (0.4, 1.97, 3.54, 5.11)], 0xfff3df, (aim[0] * 0.5, aim[1] * 0.5, -0.8), lit=True); H.lamps.append((c[0] + aim[0] * 0.5, c[1] + aim[1] * 0.5, y - 0.5, power))


# ================================================================ the ways: floors and ceilings
WINS = lambda vs, rows, w=1.18: [(v, w, a, b) for v in vs for a, b in rows]
LO, HI = (15.22, 17.45), (19.72, 21.42)                                    # (the front's two rows of windows)
RU0, RU1, RV, RT = -14.55, -8.9, 1.2, 12.1                                 # (the slope: between these, from here to its landing; the second one from Q0 to Q1 along the link)
Q0, Q1 = -9.6, -6.9
line1 = lambda u, v: F + (TL - F) * (v - RV) / (RT - RV); line2 = lambda u, v: TL + (M - TL) * (u - Q0) / (Q1 - Q0)
SHOP = -9.4                                                                # (the low hall reaches back to here, past its columns)
H.base = [([(-25.5, SHOP), (RU1, SHOP), (RU1, RT), (-25.5, RT)], F, C0), ([(BE, -2.1), (BE + 0.45, -2.1), (BE + 0.45, 2.1), (BE, 2.1)], M, 18.55)]          # (the low hall's; the garden door's sill)
hall(R(RU0, RV, RU1, RT), 'lit slabs', 0xc3bcae, None, 1.3, plane=line1, first=True)
with level(TL, 18.5): hall(R(P1_, RT, Q0, VS - 0.65), 'lit slabs', 0xc3bcae, None, 1.3)
hall(R(Q0, LV - 0.65, Q1, VS - 0.65), 'lit slabs', 0xc3bcae, None, 1.3, plane=line2)
low_ = R(UW, SHOP, RU1, GS).difference(R(RU0, RV, RU1, GS)); hall(low_, None, 0, None); tiles(k, 'lit limestone', low_, F, 1.6, 0xcfc8b8, 1)
hall(R(-25.5, -5.0, UW, 5.0), 'lit slabs', 0xb4aea3, None, 1.4); H.halls[-1].update(cam=True, y=13.6)
GREAT = R(UW, GN, UG, GS)
with level(M, 23.3): hall(GREAT, None, 0, None); H.halls[-1].update(cam=True); tiles(k, 'lit wood', R(UW, GN, UB, GS), M, 0.58, lambda i, j: 0x8a5f3c if (i + j) % 2 else 0xc79f70, 1)
with level(M, 18.5):
    hall(R(UG, -2.4, UB, 2.4), None, 0, None); H.halls[-1].update(cam=True)
    for g in (-1, 1):                                                      # (the front rooms, the doors between them)
        v0, v1 = sorted((g * 5.1, g * BV)); q0, q1 = sorted((g * LV, g * VS)); a, b = sorted((g * abs(GN if g < 0 else GS), g * VS))
        hall(R(UW, v0, P0_, v1), None, 0, STUC, csize=2.2); hall(R(UW, q0, P0_, q1), None, 0, STUC if g < 0 else 0x8d6238, csize=2.2, cpart='lit render' if g < 0 else 'lit wood')
        hall(R(UW, a, P0_, b), None, 0, None); tiles(k, 'lit parquet', R(UW, a, P0_, b), M, 1.6, 0xb8946c, 1)
    north = R(P0_, VN, UB, -LV).union(R(UB, -17.5, LE, -LV)); hall(R(P1_, VN, -8.6, -LV), None, 0, STUC, csize=2.2); hall(R(UB, -17.5, LE, -LV), None, 0, STUC, csize=2.2); hall(north, None, 0, None); H.halls[-1].update(cam=True); tiles(k, 'lit parquet', north, M, 1.6, 0xb08a62, 1)
    hall(R(P1_, LV, LE, 17.5), None, 0, STUC, csize=2.2); tiles(k, 'lit parquet', R(Q1, LV, LE, 17.5), M, 1.6, 0xb8946c, 1)
    bh = R(UB, -BV, BE, BV); hall(bh, None, 0, None); H.halls[-1].update(cam=True); ends = R(-7.0, -LV, -3.0, -BV).union(R(-6.6, BV, -2.2, LV)); [hall(e, None, 0, STUC, csize=2.2) for e in ends.geoms]
    tiles(k, 'lit strips', bh.union(ends).union(R(BE, -2.1, BE + 0.4, 2.1)), M, 1.4, 0xb98d5e, 1)
H.decks.append(dict(p=[(-21.6, -18.65), (P0_, -18.65), (P0_, -5.0), (-8.2, -5.0), (-8.2, 5.0), (-21.6, 5.0)], y=M))

# ================================================================ the low hall: white round columns, a ceiling of flat vaults between its beams, figures on dark plinths
CW = 0xefeae0; l = Line((UW, SHOP), (UW, GS), (1, 0)); c = -SHOP
arched(l, F, C0, [(c - 2.1, c + 2.1, 12.86, 0.5)], 'lit render', CW, 0.5, foot=(0.2, MARB), top=C0 - 0.05); shut_glass(l, c - 3.35, F, 1.35, 2.5, 5, 0x8b9caa); shut_glass(l, c + 3.3, F, 1.35, 2.5, 5, 0x8b9caa)
leaf_open(k, l, c - 2.1, 1.0, F + 0.02, 12.8, 0x8b9caa, 'lit render', -1); leaf_open(k, l, c + 2.1, 1.0, F + 0.02, 12.8, 0x8b9caa, 'lit render', -1)
run((RU1, SHOP), (RU1, RV), (-1, 0), F, C0, 'lit render', CW, top=C0 - 0.05, skirt=MARB); run((UW, GS), (RU0, GS), (0, -1), F, C0, 'lit render', CW, top=C0 - 0.05, skirt=MARB)
l = run((UW, SHOP), (RU1, SHOP), (0, 1), F, C0, 'lit render', CW, top=C0 - 0.05, skirt=MARB)
for s in (2.2, 6.15, 10.1): l.block(k, 'lit wood', s - 1.5, s + 1.5, 0, 0.36, F, F + 2.3, 0x8d6238, 'bi'); [goods(k, l, s - 1.4, s + 1.4, 0.38, F + 0.35 + 0.62 * i, 0.4, 0.26, (0xe9d9c4, 0x5f7ea8, 0xc9574e, 0xe3b45c, 0x7f9a5c)) for i in range(3)]; post(*l.p(s, 0.25), 1.5, 0.25, F + 2.3, l.d)
counter(k, Line((-19.6, -7.3), (-14.6, -7.3), (0, 1)), 0, 5.0, 0x8a6446, MARB, solid=True); letters(k, Line((UW, SHOP + 0.4), (RU1, SHOP + 0.4), (0, 1)), 2.9, F + 2.5, 'KASSA', 0.3, GILT, 0.05, 'lamp', 0, BOLD, True)
xs = (UW, -18.1, -15.0, -11.95, RU1)
for u in xs[1:-1]:
    for v in (GN - 0.05,): k.lathe('lit render', u, v, [(0.36, F), (0.36, F + 0.12), (0.3, F + 0.2), (0.29, F + 1.4), (0.25, C0 - 0.72), (0.3, C0 - 0.68), (0.34, C0 - 0.56), (0.36, C0 - 0.5)], STUC, 16, cap=False); k.box('lit render', u - 0.38, u + 0.38, v - 0.38, v + 0.38, C0 - 0.5, C0 - 0.4, STUC, ''); post(u, v, 0.3, 0.3, C0 - 0.6)
    k.box('lit render', u - 0.22, u + 0.22, SHOP, GS, C0 - 0.4, C0 - 0.02, STUC, 't')
k.box('lit render', UW, RU1, GN - 0.28, GN + 0.18, C0 - 0.4, C0 - 0.02, STUC, 't')
for u0, u1 in zip(xs, xs[1:]):                                             # (the flat vaults)
    for v0, v1 in ((SHOP, GN - 0.28), (GN + 0.18, GS)):
        n = 6
        for i in range(n): a, b = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n; z = lambda t: C0 - 0.36 + 0.34 * math.sqrt(max(0.0, 1 - (2 * (t - u0) / (u1 - u0) - 1) ** 2)); k.face('lit render', [(a, v0, z(a)), (b, v0, z(b)), (b, v1, z(b)), (a, v1, z(a))], WHITE_, ((u0 + u1) / 2 - (a + b) / 2, 0, -2.0))
        u, v = (u0 + u1) / 2, (v0 + v1) / 2; k.lathe('lamp', u, v, [(0.0, C0 - 0.34), (0.15, C0 - 0.28), (0.18, C0 - 0.16), (0.08, C0 - 0.06)], 0xffe9c8, 10, cap=False); lamp_at(u, v, C0 - 0.55, 13.0)
statue(-15.35, 2.6, F, 1.75, 0.8, a=0.4); statue(-20.5, 3.5, F, 1.75, 0.8, a=2.2); statue(-9.6, -3.2, F, 1.75, 0.8, a=1.2)

# ================================================================ the south stairs' hall: a slope where its stairs are, a landing in the link room, a second slope up
SY, ST = 22.0, 0xe9dfc6
run((RU1, RV), (RU1, GS), (-1, 0), F, C0, 'lit render', ST, top=C0 - 0.05, foot=False); l = Line((RU1, GS), (RU1, RT), (-1, 0)); windowed(l, F, SY, [(10.6 - GS, 1.12, 19.75, 21.35)], ST, top=21.5, foot=False); hung(l, 6.6 + RV - GS, 15.4, 3.3, 2.2, 'sea'); hung(l, 9.4 + RV - GS, 15.6, 1.3, 1.5, 'flowers')
l = Line((RU0, GS), (RU0, RT), (1, 0)); inner(k, l, 0, l.L, F, SY, 'lit render', ST); both(l.a, l.b, l.n, 21.5); hung(l, 4.2, 15.2, 3.0, 2.0, 'farm'); hung(l, 6.9, 15.4, 1.2, 1.5, 'flowers')
l = Line((RU0, 5.1), (RU1, 5.1), (0, 1)); inner(k, l, 0, l.L, C0, SY, 'lit render', ST); both(l.a, l.b, l.n, 21.5, C0 - 0.4); hung(l, l.L / 2, 15.9, 1.3, 1.6, 'flowers'); k.face('lit render', [(RU0, GS, C0), (RU1, GS, C0), (RU1, 5.1, C0), (RU0, 5.1, C0)], STUC, (0, 0, -1))
OP = 17.2                                                                  # (how high the ways between the rooms are, from the main floor's 14.3)
l = Line((RU0, RT), (RU1, RT), (0, -1)); w_ = Q0 - RU0; run(l.a, l.b, (0, -1), TL, SY, 'lit render', ST, [(0.3, w_, OP)], top=21.5, foot=False); cased(l, 0.3, w_, TL + 0.0, OP - TL)
for q in (RU0 + 0.3, Q0): k.face('lit render', [(q, RT, TL - 0.4), (q, LV, TL - 0.4), (q, LV, OP), (q, RT, OP)], STUC, (1 if q < -12 else -1, 0, 0))
k.face('lit render', [(RU0, RT, OP), (Q0, RT, OP), (Q0, LV, OP), (RU0, LV, OP)], STUC, (0, 0, -1)); cove(RU0, 5.1, RU1, RT, 21.5, SY, 0.5, STUC, STUC); tiles(k, 'lit render', R(RU0 + 0.5, 5.6, RU1 - 0.5, RT - 0.5), SY, 2.0, STUC, -1)
for v0, v1, side in ((GS, RT, 1),):                                        # (a railing with turned balusters along the slope's walls)
    for u, w in ((RU0 + 0.1, 1), (RU1 - 0.1, -1)): k.bar('lit wood', (u, v0, line1(0, v0) + 0.95), (u, v1, line1(0, v1) + 0.95), 0.08, 0.07, OAK_); [k.bar('lit metal', (u, v, line1(0, v) + 0.95), (u - w * 0.1, v, line1(0, v) + 0.86), 0.03, 0.03, GILT) for v in np.arange(v0 + 0.5, v1, 1.6)]
n = 4                                                                      # (its side down in the low hall)
for i in range(n): a, b = RV + (GS - RV) * i / n, RV + (GS - RV) * (i + 1) / n; k.face('lit render', [(RU0, a, F), (RU0, b, F), (RU0, b, line1(0, b)), (RU0, a, line1(0, a) + 0.001)], MARB, (-1, 0, 0))
nv.lustre(k, (RU0 + RU1) / 2, 8.6, 18.2, 0.8, SY, 10, BRASS, 34.0); lamp_at((RU0 + RU1) / 2, 6.5, 15.2, 14.0)

# ================================================================ the south link room, over the second slope
RY = 18.5
l = Line((P1_, 17.5), (LE, 17.5), (0, -1)); run(l.a, l.b, (0, -1), TL, RY, 'lit render', ROSE, top=RY - 0.1, foot=False); moulded(l, RY - 0.36, 0.28, 0.14); rail_(l, 1.0, 11.4, 17.7); hung(l, 3.0, 15.5, 2.1, 1.5, 'farm'); hung(l, 5.9, 15.5, 1.35, 1.2, 'ship'); hung(l, 8.8, 15.7, 2.1, 1.5, 'sea')
l = Line((P1_, LV), (P1_, 17.5), (1, 0)); run(l.a, l.b, (1, 0), TL, RY, 'lit render', ROSE, top=RY - 0.1, foot=False); moulded(l, RY - 0.36, 0.28, 0.14); shut_door(l, 2.5, M, 1.4, 2.7, STUC, STUC)
l = Line((LE, LV), (LE, 17.5), (-1, 0)); windowed(l, M, RY, [(14.03 - LV, 1.8, 14.62, 17.95), (16.47 - LV, 1.8, 14.62, 17.95)], ROSE, top=RY - 0.1)
l = Line((P1_, LV), (LE, LV), (0, 1)); x0, x1 = -6.6 - P1_, -2.35 - P1_; xw = Q0 - P1_
inner(k, l, 0, 0.0, TL, RY, 'lit render', ROSE); inner(k, l, 0, xw, OP, RY, 'lit render', ROSE); inner(k, l, xw, x0, TL, RY, 'lit render', ROSE); inner(k, l, x0, x1, OP, RY, 'lit render', ROSE); both(l.p(xw), l.p(x0), l.n, RY - 0.1); both((Q0 + 0.02, RT), (Q0 + 0.02, LV), (1, 0), RY - 0.1); moulded(l, RY - 0.36, 0.28, 0.14); cased(l, x0, x1, M, OP - M); cased(l, 0.02, xw, TL, OP - TL); hung(l, 6.4, 15.6, 1.2, 1.5, 'flowers')
track((-12.6, 15.1), (-3.4, 15.1), RY - 0.02, 6, (0, 1), 5.5); track((-12.6, 14.9), (-3.4, 14.9), RY - 0.02, 4, (0, -1), 4.5)

# ================================================================ the great hall
SP, CY, VY = 18.75, 21.55, 23.25                                           # (its middle cornice, where the vault begins, how high it is)
DW = 4.6; N0, N1 = -20.9, -17.2                                            # (the ways into the front rooms)
gw = Line((UW, GN), (UW, GS), (1, 0)); c = -GN; windowed(gw, M, SP, [(c - 3.27, 1.18, *LO), (c, 1.6, 14.42, 17.4), (c + 3.27, 1.18, *LO)], STUC, top=CY); windowed(gw, SP, CY, [(c - 3.27, 1.18, *HI), (c + 3.27, 1.18, *HI)], STUC, solid=False, foot=False); shaped(gw, c, 20.35 - 1.12, 1.9, 2.24, Z['wreath'], 0.05, 26)
ge = Line((UG, GN), (UG, GS), (-1, 0)); arched(ge, M, SP, [(c - DW / 2, c + DW / 2, 17.1, 1.3)], 'lit render', STUC, 0.83, top=CY, soffit=STUC, n=14)
windowed(ge, SP, CY, [(c - 3.0, 1.12, 19.75, 21.35), (c + 3.0, 1.12, 19.75, 21.35)], STUC, solid=False, foot=False); shaped(ge, c, 20.62 - 1.12, 1.9, 2.24, Z['wreath'], 0.05, 26)
paint_shape(ge, c, 17.1, DW, 1.3, Z['fan'], [(0.5, 0.0)] + [(0.5 - 0.5 * math.cos(math.pi * i / 16), math.sin(math.pi * i / 16)) for i in range(17)], -0.4); ge.block(k, 'lit wood', c - DW / 2, c + DW / 2, -0.46, -0.34, 17.0, 17.12, STUC, 'az')
g_ = Line((UB, GN), (UB, GS), (1, 0)); paint_shape(g_, c, 17.1, DW, 1.3, Z['fan'], [(0.5, 0.0)] + [(0.5 - 0.5 * math.cos(math.pi * i / 16), math.sin(math.pi * i / 16)) for i in range(17)], -0.37)
for g in (-1, 1): leaf_open(k, ge, c + g * DW / 2, 1.1, M + 0.02, 17.0, STUC, 'lit render', -1); shut_glass(ge, c + g * 3.32, M, 0.92, 2.5); shaped(ge, c + g * 3.32, 17.35, 1.1, 1.1, Z['medal'], 0.06, 20, (STUC, 0.05)); lamp2(ge, c + g * 2.58, 16.35, 2.0)
ge.block(k, 'lit render', c - DW / 2 - 0.2, c - DW / 2, 0, 0.1, M, 17.1, STUC, 'bi'); ge.block(k, 'lit render', c + DW / 2, c + DW / 2 + 0.2, 0, 0.1, M, 17.1, STUC, 'bi')
for g in (-1, 1):                                                          # (its two sides)
    v = GN if g < 0 else GS; l = Line((UW, v), (UG, v), (0, -g)); o0, o1 = N0 - UW, N1 - UW; H_ = -14.55 - UW
    run(l.a, l.b, (0, -g), M, SP, 'lit render', STUC, [(o0, o1, OP)], top=CY, foot=False); inner(k, l, 0, l.L, SP, CY, 'lit render', STUC); l.block(k, 'lit render', o1 + 0.2, l.L, 0, 0.05, M, M + 0.24, STUC, 'azbi'); both(l.p(o0), l.p(o1), l.n, CY, OP + 0.1)
    cased(l, o0, o1, M, OP - M); [pillar(l, s, M, SP) for s in (o1 + 0.62, H_ - 1.85, H_ + 1.85, l.L - 2.42, l.L - 0.36)]; fireplace(l, H_, M); shut_door(l, l.L - 1.36, M, 1.15, 2.6, STUC, STUC); shaped(l, l.L - 1.36, 17.25, 1.0, 1.0, Z['medal'], 0.06, 20, (STUC, 0.05))
    panel(l, H_ - 1.42, H_ + 1.42, M + 0.35, SP - 0.4, BLUEG, STUC, 0.035, 0.09); paint(l, H_ - 2.45, H_ + 2.45, SP + 0.36, CY - 0.02, Z['arms'] if g < 0 else Z['arms2'], 0.05, step=2.5)
    for a, b in ((0.25, H_ - 2.75), (H_ + 2.75, l.L - 0.25)): panel(l, a + 0.1, b - 0.1, SP + 0.6, CY - 0.3, BLUEG, STUC, 0.035, 0.09)
    m = (H_ + 2.75 + l.L - 0.25) / 2; paint(l, m - 0.45, m + 0.45, SP + 0.7, CY - 0.4, Z['tendril'], 0.03); m = (0.25 + H_ - 2.75) / 2; [paint(l, m + x - 0.45, m + x + 0.45, SP + 0.7, CY - 0.4, Z['tendril'], 0.03) for x in (-0.72, 0.72)]
    [lamp2(l, s, 16.35) for s in (H_ - 1.85, H_ + 1.85)]
for l in (gw, ge, Line((UW, GN), (UG, GN), (0, 1)), Line((UW, GS), (UG, GS), (0, -1))): moulded(l, SP, 0.42, 0.3); moulded(l, CY - 0.05, 0.22, 0.14, eggs=True)
[pillar(gw, s, M, SP, 0.5) for s in (0.32, c - 1.55, c + 1.55, GS - GN - 0.32)]
D_ = 2.05; q = lambda t: (D_ * (1 - math.cos(t)), CY + 0.2 + (VY - CY - 0.2) * math.sin(t)); m0, m1, w0, w1 = UW + D_, UG - D_, GN + D_, GS - D_       # (the vault: a deep cove round the painting, its fields and ropes)
for l, r_ in ((Line((UW, GN), (UG, GN), (0, 1)), 3), (Line((UG, GN), (UG, GS), (-1, 0)), 1), (Line((UG, GS), (UW, GS), (0, -1)), 3), (Line((UW, GS), (UW, GN), (1, 0)), 1)):
    n = 7; S = lambda e, o: o + (l.L - 2 * o) * e
    for i in range(n):
        (oa, za), (ob, zb) = q(math.pi / 2 * i / n), q(math.pi / 2 * (i + 1) / n); m = 4
        for j in range(m): k.face('lit render', [l.P(S(j / m, oa), oa, za), l.P(S((j + 1) / m, oa), oa, za), l.P(S((j + 1) / m, ob), ob, zb), l.P(S(j / m, ob), ob, zb)], STUC, (l.n[0] * 0.6, l.n[1] * 0.6, -0.8))
    CV = lambda e, b, o=0.03: (lambda t: l.P(S(e, q(t)[0]), q(t)[0] + o * 0.6, q(t)[1] - o))(math.pi / 2 * (0.06 + 0.86 * b))
    F_ = [(0.5 - 1.55 / l.L, 0.5 + 1.55 / l.L)] if r_ == 1 else [(0.5 - 1.7 / l.L, 0.5 + 1.7 / l.L), (0.13, 0.32), (0.68, 0.87)]
    for e0, e1 in F_:                                                      # (a grey field in ropes of stucco: a small dark painting in the middle ones, leaves in the others)
        em = (e0 + e1) / 2; big = e1 - e0 > 0.21 or r_ == 1; wd = (0.42 if big else 0.36) / l.L
        X = [(em + x * 1.12 / l.L - wd, em + x * 1.12 / l.L + wd, 0.08, 0.92) for x in ((-1, 1) if big else (0,))] + ([(em - 0.525 / l.L, em + 0.525 / l.L, 0.2, 0.8)] if big else [])
        es = sorted({e0, e1} | {round(e, 6) for q_ in X for e in q_[:2] if e0 < e < e1}); bs = (0.0, 0.08, 0.2, 0.5, 0.8, 0.92, 1.0)
        for ea, eb in zip(es, es[1:]):                                     # (none of it behind what lies on it: its light would be dark beside that)
            for ba, bb in zip(bs, bs[1:]):
                if eb - ea > 0.002 and not any(q_[0] < (ea + eb) / 2 < q_[1] and q_[2] < (ba + bb) / 2 < q_[3] for q_ in X): k.face('lit render', [CV(ea, ba, 0.06), CV(eb, ba, 0.06), CV(eb, bb, 0.06), CV(ea, bb, 0.06)], 0xc6ccd0, (l.n[0] * 0.6, l.n[1] * 0.6, -0.8))
        for e in (e0, e1): k.tube('lit render', [CV(e, i / 6, 0.08) for i in range(7)], 0.065, STUC, 6)
        for b in (0.0, 1.0): k.tube('lit render', [CV(e0 + (e1 - e0) * i / 2, b, 0.08) for i in range(3)], 0.065, STUC, 6)
        if big: lay(lambda a, b: CV(em + (a - 0.5) * 1.05 / l.L, 0.2 + 0.6 * b, 0.1), Z['sheaf'], 1.0, 1.3, step=0.5, out=(l.n[0] * 0.6, l.n[1] * 0.6, -0.8)); [k.tube('lit metal', [CV(em + x * 0.53 / l.L, 0.2 + 0.1 * i, 0.11) for i in range(7)], 0.045, STUC, 6) for x in (-1, 1)]; [k.tube('lit metal', [CV(em + x * 0.53 / l.L, b, 0.11) for x in (-1, 0, 1)], 0.045, STUC, 6) for b in (0.2, 0.8)]
        for x in ((-1, 1) if big else (0,)): e = em + x * 1.12 / l.L; lay(lambda a, b: CV(e + (a - 0.5) * 2 * wd, 0.08 + 0.84 * b, 0.095), Z['tendril'], 0.8, 1.8, step=0.5, out=(l.n[0] * 0.6, l.n[1] * 0.6, -0.8))
    k.tube('lit render', [CV(0.0, i / 6, 0.05) for i in range(7)], 0.09, STUC, 6)
tiles(k, 'lit render', R(m0, w0, m1, w1), VY, 2.0, STUC, -1); cu, cv = (m0 + m1) / 2, (w0 + w1) / 2; PW, PH = 7.1, 3.7            # (the painting: a rectangle, half a round at each end)
at_ = lambda a, b, y=VY - 0.05: (cu + (a - 0.5) * PW, cv - (b - 0.5) * PH, y); E_ = [(0.5 + 0.5 * x, 0.5 + 0.5 * y_) for x, y_ in [(0.66, 1.0), (-0.66, 1.0), (-0.66, 0.84)] + [(-0.66 - 0.34 * math.sin(t), 0.84 * math.cos(t)) for t in np.linspace(0.35, math.pi - 0.35, 7)] + [(-0.66, -0.84), (-0.66, -1.0), (0.66, -1.0), (0.66, -0.84)] + [(0.66 + 0.34 * math.sin(t), -0.84 * math.cos(t)) for t in np.linspace(0.35, math.pi - 0.35, 7)] + [(0.66, 0.84)]]
r = Z['ceil']; t_ = lambda a, b: ((r[0] + r[2] * a) / 1024, (r[1] + r[3] * (1 - b)) / 1024)
for a, b in zip(E_, E_[1:] + E_[:1]): k.face(PART[0], [at_(0.5, 0.5), at_(*a), at_(*b)], parts.PAINT, (0, 0, -1), uv=[t_(0.5, 0.5), t_(*a), t_(*b)]); k.bar('lit render', at_(*a, VY - 0.07), at_(*b, VY - 0.07), 0.2, 0.14, STUC, 'az')
for g in (-1, 1):
    for h in (-1, 1): x, y_ = cu + g * (PW / 2 - 0.2), cv + h * (PH / 2 - 0.0); r = Z['rosette']; k.face(PART[0], [(x - 0.5, y_ - 0.5, VY - 0.04), (x + 0.5, y_ - 0.5, VY - 0.04), (x + 0.5, y_ + 0.5, VY - 0.04), (x - 0.5, y_ + 0.5, VY - 0.04)], parts.PAINT, (0, 0, -1), uv=[(r[0] / 1024, r[1] / 1024), ((r[0] + r[2]) / 1024, r[1] / 1024), ((r[0] + r[2]) / 1024, (r[1] + r[3]) / 1024), (r[0] / 1024, (r[1] + r[3]) / 1024)])
for u in (-18.6, -15.0, -11.3): lamp_at(u, -0.1, 19.6, 26.0)
lamp_at(cu, cv, 20.9, 30.0)
P = [(-20.75, -0.72), (-19.55, -0.72), (-19.35, -0.5), (-19.45, -0.1), (-19.85, 0.25), (-20.0, 0.62), (-20.3, 0.76), (-20.75, 0.6)]; A = Polygon(P)      # (a white grand piano before the balcony's door)
tiles(k, 'lit polished', A, M + 1.0, 1.0, 0xf2efe8, 1); tiles(k, 'lit render', A, M + 0.62, 1.0, 0xbdb8ae, -1); [s_.block(k, 'lit render', 0, s_.L, -0.03, 0, M + 0.62, M + 1.0, 0xf2efe8, 'tbiaz') for s_ in sides(P)]; k.box('lit render', -20.6, -19.7, -1.0, -0.7, M + 0.62, M + 0.74, 0xf2efe8, ''); k.box('lit render', -20.55, -19.75, -0.98, -0.8, M + 0.74, M + 0.76, 0x2b2b2e, 'b')
k.bar('lit render', (-20.72, -0.6, M + 1.02), (-20.95, -0.0, M + 1.75), 0.04, 0.04, 0xf2efe8); k.face('lit render', [(-20.76, -0.7, M + 1.02), (-20.76, 0.6, M + 1.02), (-20.4, 0.55, M + 1.8), (-20.1, -0.7, M + 1.8)], 0xf2efe8, (1, 0, -0.6)); [k.lathe('lit render', a, b, [(0.06, M + 0.62), (0.045, M + 0.3), (0.03, M + 0.02)], 0xf2efe8, 7, cap=False) for a, b in ((-20.55, -0.5), (-19.65, -0.5), (-20.45, 0.45))]
post(-20.1, -0.05, 0.75, 0.9, M + 1.2)
with level(M, 23.3): [bench(k, -11.0, g * 3.85 - 0.1, (1, 0), 1.5, 0x8d9a8c) for g in (-1, 1)]

# ================================================================ the rooms beside it: north, one drives through them; south, a room of pictures and the library
def wainscot(l, col=STUC, s0=0.0, s1=None, y=M): l.block(k, 'lit render', s0, l.L if s1 is None else s1, 0, 0.05, y, y + 0.22, col, 'azbi')
for g in (-1, 1):
    A_, B_ = (GN - 0.65, -BV), (-LV, VN); A_ = A_ if g < 0 else (GS + 0.85, BV); B_ = B_ if g < 0 else (LV, VS); ca, cb = (CREAM, WHITE_) if g < 0 else (NIGHT, OAK_); pb = 'lit render' if g < 0 else 'lit wood'; o0, o1 = N0 - UW, N1 - UW
    for q, (v0, v1), wv, col, part, sk in ((0, A_, (6.86, 9.68), ca, 'lit render', STUC if g < 0 else SKIRT), (1, B_, (13.46, 16.28), cb, pb, STUC if g < 0 else 0x7d5230)):
        l = Line((UW, v0), (UW, v1), (1, 0)); windowed(l, M, RY, [(abs(v0 - g * v), 1.18, *LO) for v in wv], col, part, top=RY - 0.1, trim=STUC if part != 'lit wood' else 0xb98450)
        near_ = Line((UW, v0), (P0_, v0), (0, g)); far_ = Line((UW, v1), (P0_, v1), (0, -g)); back = Line((P0_, v0), (P0_, v1), (-1, 0))
        run(near_.a, near_.b, near_.n, M, RY, part, col, [(o0, o1, OP)], top=RY - 0.1, foot=False); cased(near_, o0, o1, M, OP - M, STUC if part != 'lit wood' else 0xb98450); wainscot(near_, sk, o1 + 0.2)
        if q == 0: run(far_.a, far_.b, far_.n, M, RY, part, col, [(o0, o1, OP)], top=RY - 0.1, foot=False); cased(far_, o0, o1, M, OP - M); wainscot(far_, sk, o1 + 0.2)
        else: run(far_.a, far_.b, far_.n, M, RY, part, col, top=RY - 0.1, skirt=sk)
        if q == 1 and g < 0: a = abs(-17.6 - v0); b = abs(-13.4 - v0); run(back.a, back.b, back.n, M, RY, part, col, [(b, a, OP)], top=RY - 0.1, foot=False); cased(back, b, a, M, OP - M); wainscot(back, sk, a + 0.2); wainscot(back, sk, 0, b - 0.2)
        else: run(back.a, back.b, back.n, M, RY, part, col, top=RY - 0.1, skirt=sk)
        if part != 'lit wood': [moulded(z, RY - 0.4, 0.32, 0.16) for z in (l, near_, far_, back)]
        if (g, q) == (-1, 0): stove(back, 6.1, M); rail_(back, 0.4, 5.3, 17.6); hung(back, 1.5, 15.45, 1.2, 1.6, 'lady'); hung(back, 3.7, 15.6, 1.95, 1.3, 'farm'); hung(near_, 5.2, 15.5, 1.35, 1.2, 'ship'); hung(far_, 5.2, 15.5, 1.15, 1.45, 'flowers'); case(-16.0, -8.2, (0, 1), 1.6)
        if (g, q) == (1, 0): stove(back, 6.3, M); rail_(back, 0.4, 5.5, 17.6); hung(back, 1.4, 15.45, 1.2, 1.6, 'lord'); hung(back, 3.8, 15.55, 2.1, 1.4, 'sea'); hung(near_, 5.2, 15.5, 1.15, 1.45, 'flowers'); hung(far_, 5.2, 15.5, 1.35, 1.2, 'ship')
        if (g, q) == (-1, 1): hung(far_, 1.7, 15.5, 1.95, 1.3, 'sea'); hung(far_, 4.4, 15.45, 1.2, 1.6, 'lady'); case(-19.6, -17.55, (1, 0), 1.6)
        if (g, q) == (1, 1):                                               # (the library: carved oak, old houses in inlaid wood over its cases, a white and yellow fireplace, a ceiling of oak squares)
            for z, S_ in ((far_, (0.95, 2.45, 4.0, 5.4)), (back, (0.85, 4.55))):
                for s in S_: z.block(k, 'lit wood', s - 0.68, s + 0.68, 0, 0.42, M, M + 0.95, 0xa87443, 'bi'); z.sheet(k, 'lit polished', s - 0.58, s + 0.58, M + 1.0, M + 2.7, 0x332a3c, 0.3); [z.block(k, 'lit wood', x - 0.05, x + 0.05, 0, 0.36, M + 0.95, M + 2.8, 0xb98450, 'bi') for x in (s - 0.63, s + 0.63)]; z.block(k, 'lit wood', s - 0.72, s + 0.72, 0, 0.44, M + 2.8, M + 2.95, 0xb98450, 'i'); goods(k, z, s - 0.52, s + 0.52, 0.31, M + 1.05, 0.3, 0.07, (0x8d5a3a, 0xc9a25e, 0x5f7a5a, 0x9a4a3f)); goods(k, z, s - 0.52, s + 0.52, 0.31, M + 1.85, 0.32, 0.07, (0x6b5a78, 0x8d5a3a, 0xd9c8a4)); paint(z, s - 0.62, s + 0.62, M + 0.1, M + 0.85, Z['wood'], 0.435, 0.62, 0.75, step=4.0)
                paint(z, 0.1, z.L - 0.1, M + 3.05, M + 3.5, Z['frieze'], 0.03, 3.6, step=4.0); post(*z.p(z.L / 2, 0.22), z.L / 2 if z is far_ else 0.1, 0.24, M + 2.9, z.d) if z is far_ else [post(*z.p(s, 0.22), 0.72, 0.24, M + 2.9, z.d) for s in S_]
            s = 2.7; back.block(k, 'lit marble', s - 0.9, s + 0.9, 0, 0.34, M, M + 1.2, 0xe6dcc0, 'bi'); paint(back, s - 0.85, s + 0.85, M + 0.02, M + 1.1, Z['hearth'], 0.355); back.block(k, 'lit marble', s - 1.0, s + 1.0, 0, 0.46, M + 1.2, M + 1.3, 0xf0eadb, 'i'); panel(back, s - 0.6, s + 0.6, M + 1.55, M + 2.85, 0x9fb0b8, 0xb98450, 0.03, 0.1); post(*back.p(s, 0.2), 1.0, 0.25, M + 1.3, back.d)
            for u in np.linspace(UW, P0_, 6): k.box('lit wood', u - 0.09, u + 0.09, LV, VS, RY - 0.24, RY, 0xa87443, 't')
            for v in np.linspace(LV, VS, 6): k.box('lit wood', UW, P0_, v - 0.09, v + 0.09, RY - 0.22, RY, 0xa87443, 't')
            for u in np.linspace(UW, P0_, 6)[:-1] + 0.63:
                for v in np.linspace(LV, VS, 6)[:-1] + 0.545: k.face('lamp', [(u + 0.06 * math.cos(t), v + 0.06 * math.sin(t), RY - 0.02) for t in (0.4, 1.97, 3.54, 5.11)], 0xffe6bc, (0, 0, -1), lit=True)
            [lamp_at(u, v, RY - 0.4, 6.0) for u in (-19.6, -16.4) for v in (14.0, 16.9)]
    vm = g * 8.5; track((-19.9, vm + 1.2), (-16.3, vm + 1.2), RY - 0.02, 3, (1, 0), 6.0); track((-19.9, vm - 1.2), (-16.3, vm - 1.2), RY - 0.02, 3, (0, -g), 6.0)
    if g < 0: track((-20.0, -15.5), (-16.0, -15.5), RY - 0.02, 4, (0, -1), 6.0)
    w0_, w1_ = sorted((GN, GN - 0.65) if g < 0 else (GS, GS + 0.85)); y0_, y1_ = sorted((g * BV, g * LV))
    for a, b in ((w0_, w1_), (y0_, y1_)): k.face('lit render', [(N0, a, OP), (N1, a, OP), (N1, b, OP), (N0, b, OP)], STUC, (0, 0, -1)); [k.face('lit render', [(q, a, M), (q, b, M), (q, b, OP), (q, a, OP)], STUC, (1 if q == N0 else -1, 0, 0)) for q in (N0, N1)]
# the room behind them, dark blue, and the link with its two tall windows
q0, q1 = -17.6, -13.4
for u0, u1 in ((P0_, P1_), (-8.6, UB)): k.face('lit render', [(u0, q0, OP), (u1, q0, OP), (u1, q1, OP), (u0, q1, OP)], STUC, (0, 0, -1)); [k.face('lit render', [(u0, v, M), (u1, v, M), (u1, v, OP), (u0, v, OP)], STUC, (0, 1 if v == q0 else -1, 0)) for v in (q0, q1)]
l = Line((P1_, VN), (P1_, -LV), (1, 0)); run(l.a, l.b, l.n, M, RY, 'lit render', NIGHT, [(0.6, 4.8, OP)], top=RY - 0.1, foot=False); cased(l, 0.6, 4.8, M, OP - M); moulded(l, RY - 0.4, 0.32, 0.16)
l = Line((-8.6, VN), (-8.6, -LV), (-1, 0)); run(l.a, l.b, l.n, M, RY, 'lit render', NIGHT, [(0.6, 4.8, OP)], top=RY - 0.1, foot=False); cased(l, 0.6, 4.8, M, OP - M); moulded(l, RY - 0.4, 0.32, 0.16)
l = Line((P1_, VN), (-8.6, VN), (0, 1)); run(l.a, l.b, l.n, M, RY, 'lit render', NIGHT, top=RY - 0.1, skirt=SKIRT); moulded(l, RY - 0.4, 0.32, 0.16); rail_(l, 0.4, l.L - 0.4, 17.6); hung(l, 1.3, 15.45, 1.2, 1.6, 'lord'); hung(l, 3.2, 15.4, 1.35, 1.7, 'flowers'); hung(l, 4.9, 15.45, 1.0, 0.9, 'ship')
l = Line((P1_, -LV), (-8.6, -LV), (0, -1)); run(l.a, l.b, l.n, M, RY, 'lit render', NIGHT, top=RY - 0.1, skirt=SKIRT); moulded(l, RY - 0.4, 0.32, 0.16); shut_door(l, 4.6, M, 1.2, 2.6, STUC, STUC); hung(l, 1.8, 15.5, 2.25, 1.5, 'farm')
track((-13.3, -15.7), (-9.5, -15.7), RY - 0.02, 4, (0, -1), 7.5); track((-13.3, -15.4), (-9.5, -15.4), RY - 0.02, 3, (0, 1), 6.5)
l = Line((LE, -17.5), (LE, -LV), (-1, 0)); windowed(l, M, RY, [(17.5 - 16.47, 1.8, 14.62, 17.95), (17.5 - 14.03, 1.8, 14.62, 17.95)], WHITE_, top=RY - 0.1)
l = Line((UB, -17.5), (LE, -17.5), (0, 1)); run(l.a, l.b, l.n, M, RY, 'lit render', WHITE_, top=RY - 0.1, skirt=STUC); hung(l, 2.7, 15.5, 2.1, 1.4, 'sea'); moulded(l, RY - 0.4, 0.32, 0.16); statue(-2.95, -16.9, M, 1.7, 0.7, a=0.8)
l = Line((UB, -17.5), (UB, -LV), (1, 0)); run(l.a, l.b, l.n, M, RY, 'lit render', WHITE_, [(0.0, 4.1, OP)], top=RY - 0.1, foot=False); cased(l, 0.0, 4.1, M, OP - M); moulded(l, RY - 0.4, 0.32, 0.16)
l = Line((UB, -LV), (LE, -LV), (0, -1)); run(l.a, l.b, l.n, M, RY, 'lit render', WHITE_, [(-7.0 - UB, -3.0 - UB, OP)], top=RY - 0.1, foot=False); cased(l, -7.0 - UB, -3.0 - UB, M, OP - M); moulded(l, RY - 0.4, 0.32, 0.16); lamp_at(-5.0, -15.2, 17.6, 16.0); nv.lustre(k, -5.0, -15.2, 17.0, 0.5, RY, 8, BRASS, 10.0, 1)

# ================================================================ the banqueting hall along the garden: pale green, white doors and pillars, crystal
BY = 18.5; l = Line((BE, -BV), (BE, BV), (-1, 0)); c = BV; GW = [(c + b, 1.42, 15.15 if abs(b) != 7.05 else 14.4, 17.0) for b in (-10.35, -7.05, -3.75, 3.75, 7.05, 10.35)]
a_ = Line((BE, -BV), (BE, -2.62), (-1, 0)); windowed(a_, M, BY, [w for w in GW if w[0] < 9.6], PALEG, top=BY - 0.1); b_ = Line((BE, 2.62), (BE, BV), (-1, 0)); windowed(b_, M, BY, [(w[0] - c - 2.62, *w[1:]) for w in GW if w[0] > 14.6], PALEG, top=BY - 0.1)
g_ = Line((BE, -2.62), (BE, 2.62), (-1, 0)); arched(g_, M, BY, [(0.52, 4.72, 16.43, 1.5)], 'lit render', PALEG, 0.4, foot=(0.18, STUC), top=BY - 0.1, soffit=STUC)
for s in (0.52, 4.72): leaf_open(k, g_, s, 1.0, M + 0.02, 16.4, 0xa9b7c0, 'lit render', -1)
for b in (0.3, 1.85, 5.4, 8.7): [pillar(l, c + g * (BV - b if b < 1 else {1.85: 2.78, 5.4: 5.4, 8.7: 8.7}[b]), M, 18.0, 0.46) for g in (-1, 1)]
w = Line((UB, -BV), (UB, BV), (1, 0)); arched(w, M, BY, [(c - DW / 2, c + DW / 2, 17.1, 1.3)], 'lit render', PALEG, 0.0, foot=(0.18, STUC), top=BY - 0.1, n=14)
for b in (2.72, 5.4, 8.7, BV - 0.3): [pillar(w, c + g * b, M, 18.0, 0.46) for g in (-1, 1)]
for g in (-1, 1): shut_door(w, c + g * 4.06, M, 1.25, 2.6, STUC, STUC); paint(w, c + g * 4.06 - 0.7, c + g * 4.06 + 0.7, 17.35, 17.85, Z['swag'], 0.03); [(panel(w, c + g * x - 1.15, c + g * x + 1.15, M + 0.95, M + 3.15, 0xe6ebdd, STUC, 0.02, 0.08), paint(w, c + g * x - 0.8, c + g * x + 0.8, 17.0, 17.4, Z['swag'], 0.035)) for x in (7.05, 10.25)]; [lamp2(w, c + g * x, 16.2, 6.0) for x in (5.4, 8.7)]
for v, n_, (g0, g1) in ((-BV, 1, (-7.0, -3.0)), (BV, -1, (-6.6, -2.35))):
    l = Line((UB, v), (BE, v), (0, n_)); run(l.a, l.b, l.n, M, BY, 'lit render', PALEG, [(g0 - UB, g1 - UB, OP)], top=BY - 0.1, foot=False); cased(l, g0 - UB, g1 - UB, M, OP - M); moulded(l, 18.02, 0.34, 0.2); q0, q1 = sorted((v, math.copysign(LV, v)))
    k.face('lit render', [(g0, q0, OP), (g1, q0, OP), (g1, q1, OP), (g0, q1, OP)], STUC, (0, 0, -1)); [k.face('lit render', [(q, q0, M), (q, q1, M), (q, q1, OP), (q, q0, OP)], STUC, (1 if q == g0 else -1, 0, 0)) for q in (g0, g1)]
moulded(w, 18.02, 0.34, 0.2); moulded(Line((BE, -BV), (BE, BV), (-1, 0)), 18.02, 0.34, 0.2)
tiles(k, 'lit render', R(UB, -BV, BE, BV), BY, 2.2, STUC, -1); [k.box('lit render', UB, BE, v - 0.16, v + 0.16, BY - 0.2, BY, STUC, 't') for v in (-8.7, -5.4, -2.75, 2.75, 5.4, 8.7)]
for v in (-7.05, 0.0, 7.05):
    nv.lustre(k, -4.2, v, 17.05, 0.72, BY, 12, BRASS, 17.0)
    for t in range(3): r_ = 0.62 - 0.17 * t; [k.lathe('lit polished', -4.2 + r_ * math.cos(a), v + r_ * math.sin(a), [(0.0, 16.8 - 0.12 * t), (0.055, 16.93 - 0.12 * t), (0.0, 17.08 - 0.12 * t)], 0xeef2f4, 5, cap=False) for a in np.linspace(0, 6.283, 18 - 5 * t, endpoint=False)]
    r = Z['rosette']; k.face(PART[0], [(-4.2 + a * 0.7, v + b * 0.7, BY - 0.02) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], parts.PAINT, (0, 0, -1), uv=[((r[0] + r[2] * a) / 1024, (r[1] + r[3] * b) / 1024) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))])
with level(M, 18.5): [bench(k, UB + 0.45, v, (0, 1), 1.6, 0x8d9a8c) for v in (-10.3, 7.05, 10.3)]

shine((UW - 0.2, GN - 0.3, UG + 0.9, GS + 0.3), 21.5, M, 0.4, 6); shine((UB - 0.2, -BV, BE + 0.5, BV), 18.4, M, 0.42, 6); shine((UW - 0.2, -BV - 0.4, P0_ + 0.1, GN), 18.3, M, 0.4, 6); shine((UW - 0.2, VN, P0_ + 0.1, -BV - 0.2), 18.3, M, 0.4, 6); shine((P0_, VN, -8.2, -LV + 0.1), 18.3, M, 0.45, 6); shine((UW, SHOP, RU1, GS), C0 - 0.3, F, 0.4, 6, (-17.0, -1.2))

# ================================================================ from outside: the warm rooms behind the two doors, seen from afar; the roofs one can land on
far = kit('far')
for l, y0, sp, rs, o in ((Line((-21.94, -2.1), (-21.94, 2.1), (-1, 0)), F, 12.86, 0.45, 0.62), (Line((-0.15, 2.1), (-0.15, -2.1), (1, 0)), M, 16.43, 1.5, 0.5)):
    A = [(2.1 - 2.1 * math.cos(math.pi * i / 8), sp + rs * math.sin(math.pi * i / 8)) for i in range(9)]; g = lambda u, v, y, y0=y0: dim(0xf0c896, 0.5 if y < y0 + 0.9 else 0.72); l.sheet(far, 'lamp', 0, 4.2, y0, sp, g, -o, True)
    for (a, ya), (b, yb) in zip(A, A[1:]): far.face('lamp', [l.P(a, -o, sp), l.P(b, -o, sp), l.P(b, -o, yb), l.P(a, -o, ya)], dim(0xf0c896, 0.72), l.N, True)
hip_ = 0.4855; MU = -14.525
H.roofs = [dict(p=[(-25.5, -5.2), (-21.6, -5.2), (-21.6, 5.2), (-25.5, 5.2)], y=14.32), dict(p=[(-7.45, -12.6), (-0.15, -12.6), (-0.15, 12.6), (-7.45, 12.6)], y=19.16),
           dict(p=[(-21.65, -18.65), (MU, -11.75), (MU, 11.75), (-21.65, 18.65)], y=lambda u, v: 23.33 + hip_ * (u + 21.2)), dict(p=[(-7.45, -18.65), (-7.45, 18.65), (MU, 11.75), (MU, -11.75)], y=lambda u, v: 23.33 + hip_ * (-7.85 - u)),
           dict(p=[(-21.65, -18.65), (-7.45, -18.65), (MU, -11.75)], y=lambda u, v: 23.33 + 0.47 * (v + 18.25)), dict(p=[(-21.65, 18.65), (-7.45, 18.65), (MU, 11.75)], y=lambda u, v: 23.33 + 0.47 * (18.25 - v)),
           *[dict(p=[(-7.45, g * 12.6), (-1.9, g * 12.6), (-1.9, g * 17.9), (-7.45, g * 17.9)], y=19.16) for g in (-1, 1)]]
FR = R(UW - 0.3, SHOP - 0.3, RU1 + 0.3, 5.3)                                 # (what stands on the main floor over the low hall: a car down there drives under it)
inside_ = lambda *q: all(FR.contains(Point(p)) for p in q)
for w in H.walls:
    if len(w) == 5 and w[4] > 15 and inside_(w[:2], w[2:4]) and not (abs(w[0] - RU1) < 0.02 and abs(w[2] - RU1) < 0.02): w.append(M - 0.5)
    elif len(w) == 5 and w[4] > 15 and abs(w[1] - w[3]) > 0.5 and max(w[0], w[2]) < -9.5 and min(w[1], w[3]) < SHOP < max(w[1], w[3]) or len(w) == 5 and w[4] > 15 and abs(w[0] - UW) < 0.02 and min(w[1], w[3]) < -5: w.append(M - 0.5)
for q in [q for q in H.posts if q[4] > M + 0.3 and inside_(q[:2])]: H.posts.remove(q); block_at(*q[:4], q[4], M - 0.5, tuple(q[5:]))
H.hide = Polygon(OUT).buffer(0.3, join_style=2)
if __name__ == '__main__': finish(ground=10.05, power=0.36, zones={'a': (-11, 0, 15.5, 22)}, free=Polygon(OUT).buffer(0.3, join_style=2))
