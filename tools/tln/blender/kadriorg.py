"""Kadriorg palace, its two gatehouses and the forecourt between them, in Blender (Martin, 22 Dec 2026: "go over all the POI points
and all what has been created by hand previously").

Measured in the palace garden's own frame (src/world/tln/kadrimesh.js: a out along the garden's axis, east; b south; y the map's
height) from the Land Board's low laser flights of 2022 and 2023 (35 points a square metre: every wall's line, eave, ridge, chimney,
stair and coping below is read from them) and from its slanted air photos of May 2024; what the fronts carry from street photos
(Mapillary, May 2020). None of those are in the repo.

  <python with bpy> tools/tln/blender/kadriorg.py           # public/data/tln/bake/kadriorg.bin, src/world/tln/kadriplan.json

The plan holds what the game needs beside the shapes: the runs of balusters (one shared shape, copies), where the benches, lamps
and banners stand, and the forecourt's levels (its terraces and stairs, which src/world/tln/kadriblend.js lifts the car by)."""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import parts
from fronts import Front, arc
from parts import Kit, ROOT, dim, mixed, write

parts.hold(0.3)                                                          # (the palace is known by its red)
RED, RED2, CREAM, WHITE, WHITE2, GOLD = 0xbe4a33, 0xa63d2a, 0xf0dcab, 0xf4efe5, 0xe4ddcf, 0xdcae3c
COPPER, COPPER2, PIPE, FRAME, STONE, COPING, FLASH = 0x5cab8c, 0x489478, 0x2f6e55, 0x98a7b5, 0xa9a297, 0xcbc4b7, 0x4b6a5e
IRON, STEP, GRIT, SLATE = 0x25272b, 0xb4aea3, 0xb7a79b, 0x3c4a5a
Y0 = 10.0
FA, BA, HB = -21.6, -7.45, 18.65                                         # the main block: its front, its garden side, half its length
WA, WE, WB = -15.2, -1.55, 23.65                                         # the wings: front, garden end, outer side
HA, HHB, LA, LB = -0.15, 12.6, -1.9, 17.9                                # the great hall: garden front, half its length; the links beside it
G1, STR, MF, UF, FRZ, EAVE, HALL = 14.02, 14.35, 15.2, 18.8, 22.05, 23.15, 19.1
GARDEN = 13.35
WAY, WAYH, WAYS, WAYR = 4.2, 13.36, 17.98, 1.55                          # (its two middle doors stand open, wide enough for a car: how wide, the porch's head, the garden's and how much of that is bow)

K = {}                                                                   # the models: one a side of the place, and its fine things apart
def kit(name): return K.setdefault(name, Kit(Y0, 31 + len(K)))
RUNS, THINGS = {}, {}


class on:
    """What a front draws inside this goes into another kit (the things seen only from near)."""
    def __init__(self, f, k): self.f, self.k = f, k
    def __enter__(self): self.was = self.f.k; self.f.k = self.k
    def __exit__(self, *_): self.f.k = self.was


class Pal(Front):
    """A front of the palace: its bars, gold and small balusters go into the fine kit."""
    def __init__(self, k, fine, a, b, top, y0, col, **o):
        super().__init__(k, a, b, top, y0, col, proud=0.0, foot=0.9, **o); self.fine = fine

    def bars(self, *a, **o):
        with on(self, self.fine): super().bars(*a, **o)

    def glaze(self, o, d, tone=None, lit=None, curtain=None, y0=None, y1=None):
        super().glaze(o, d, tone, lit, False, y0, y1)
        with on(self, self.fine):
            if curtain is not False and o['w'] < 2.6:
                w = o['w'] * 0.17; lo, hi = o['y0'] if y0 is None else y0, o['y1'] if y1 is None else y1
                for a, b in ((o['s0'], o['s0'] + w), (o['s1'] - w, o['s1'])): self.pane(o, a, b, lo, hi, d - 0.012, 0x9a958c, 'plaster')

    def box(self, part, s0, s1, o0, o1, y0, y1, col, skip='b', lit=False):
        if y1 - y0 < 1.3: return super().box(part, s0, s1, o0, o1, y0, y1, col, skip, lit)
        for a, b, q in ((y0, y0 + 0.3, 't'), (y0 + 0.3, y1 - 0.3, 'tb'), (y1 - 0.3, y1, 'b')):      # (a ring near each end: the corners' shade stays there)
            super().box(part, s0, s1, o0, o1, a, b, col, ''.join({*q, *(c for c in skip if c not in 'tb' or c in q or (c == 'b' and a == y0) or (c == 't' and b == y1))}), lit)

    def arched(self, s0, s1, y0, y1, o, d, col=WHITE):
        """A flat frame, o out, round a round-headed opening d (what `cut` gave)."""
        N = self.dirs()[0]; self.box('plaster', s0, d['s0'], 0, o, y0, y1, col, 'b'); self.box('plaster', d['s1'], s1, 0, o, y0, y1, col, 'b')
        for (a, ya), (b, yb) in zip(d['arc'], d['arc'][1:]):
            self.quad('plaster', [(a, o, ya), (b, o, yb), (b, o, y1), (a, o, y1)], col, N); self.quad('plaster', [(a, 0, ya), (b, 0, yb), (b, o, yb), (a, o, ya)], dim(col, 0.9), (0, 0, -1))
        self.quad('plaster', [(d['s0'], 0, y1), (d['s1'], 0, y1), (d['s1'], o, y1), (d['s0'], o, y1)], col, (0, 0, 1))

    def porthole(self, s0, s1, y0, y1, o, s, y, r, col=WHITE, n=24):
        """A flat field, o out, with a round hole in it."""
        N = self.dirs()[0]; T = sorted({*[2 * math.pi * i / n - math.pi for i in range(n)], *[math.atan2(b - y, a - s) for a in (s0, s1) for b in (y0, y1)]}); T.append(T[0] + 2 * math.pi)
        def edge(t):
            c, q = math.cos(t), math.sin(t); k = min((((s1 if c > 0 else s0) - s) / c) if abs(c) > 1e-9 else 1e9, (((y1 if q > 0 else y0) - y) / q) if abs(q) > 1e-9 else 1e9); return s + c * k, y + q * k
        for a, b in zip(T, T[1:]):
            p, q = edge(a), edge(b); self.quad('plaster', [(s + r * math.cos(a), o, y + r * math.sin(a)), (p[0], o, p[1]), (q[0], o, q[1]), (s + r * math.cos(b), o, y + r * math.sin(b))], col, N)
        self.box('plaster', s0, s1, 0, o, y0, y1, col, 'w')

    def shell(self, s, y, r, o=0.0, col=GOLD):
        """A gilded scallop: ribs that fan out from its foot, each bowed, on a scrolled base."""
        N = self.dirs()[0]; n = 9; foot = (s, o + r * 0.3, y - r * 0.55)
        with on(self, self.fine):
            pts = []
            for i in range(n + 1):
                t = math.pi * (-0.12 + 1.24 * i / n); q = r * (0.92 + 0.08 * math.sin(math.pi * i / n)); pts.append((s + math.cos(t) * q, y + math.sin(t) * q * 0.95))
            for i, (p, q) in enumerate(zip(pts, pts[1:])):
                m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); d = r * 0.26
                mid = (s + (m[0] - s) * 1.05, o + d, y + (m[1] - y) * 1.05)
                self.quad('plaster', [foot, (p[0], o + 0.01, p[1]), mid], dim(col, 0.8), N); self.quad('plaster', [foot, mid, (q[0], o + 0.01, q[1])], col, N)
            for sg in (-1, 1): self.box('plaster', *sorted((s + sg * r * 0.05, s + sg * r * 0.62)), o, o + r * 0.34, y - r * 0.85, y - r * 0.5, dim(col, 0.92), '')

    def plate(self, pts, o, col, part='plaster', edge=True):
        """A flat relief on the wall: pts [(s, y)...] round it, a fan from its first; o out."""
        N = self.dirs()[0]
        for i in range(1, len(pts) - 1): self.quad(part, [(pts[0][0], o, pts[0][1]), (pts[i][0], o, pts[i][1]), (pts[i + 1][0], o, pts[i + 1][1])], col, N)
        if edge:
            m = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts))
            for p, q in zip(pts, pts[1:] + pts[:1]):
                if math.hypot(q[0] - p[0], q[1] - p[1]) < 1e-4: continue
                nx, ny = q[1] - p[1], p[0] - q[0]
                if nx * ((p[0] + q[0]) / 2 - m[0]) + ny * ((p[1] + q[1]) / 2 - m[1]) < 0: nx, ny = -nx, -ny
                self.quad(part, [(p[0], 0, p[1]), (q[0], 0, q[1]), (q[0], o, q[1]), (p[0], o, p[1])], col, (nx * self.d[0], nx * self.d[1], ny))

    def archhood(self, s, w, y, rise, cream=True):
        """The bowed hood of a main window: a white field with its gilded shell under a white moulding, the copper on it; on the
        cream a red band runs round it."""
        A = [(s + x, y + q) for x, q in arc(w, rise, 'seg')]; B = [(s + x * 1.17, y - 0.02 + q * 1.42 + 0.1) for x, q in arc(w, rise, 'seg')]
        if cream: self.plate([(B[0][0], y - 0.42), *[(B[-1][0], y - 0.42)], *B[::-1]], 0.02, RED)
        self.plate([(s - w / 2, y - 0.02), (s + w / 2, y - 0.02), *A[::-1]], 0.075, WHITE)
        for (a, ya), (b, yb) in zip(A, A[1:]):
            self.slope('plaster', a, ya, b, yb, 0.13, 0.2, WHITE)
            self.slope('plaster', a, ya + 0.125, b, yb + 0.125, 0.035, 0.24, FLASH)
        self.shell(s, y + rise * 0.42, 0.21, 0.075)

    def ears(self, o, case, h=0.36, w=0.1, p=0.065, col=WHITE, foot=False):
        """The ears of a casing: it steps out at its head (and its foot)."""
        for sg, s in ((-1, o['s0'] - case), (1, o['s1'] + case)):
            self.box('plaster', *sorted((s, s + sg * w)), 0, p, o['y1'] + case - h, o['y1'] + case, col, 'b' if False else '')
            if foot: self.box('plaster', *sorted((s, s + sg * w)), 0, p, o['y0'], o['y0'] + 0.24, col, '')

    def rails(self, s, w, y0, y1, n=5, back=RED2):
        """The small balustrade under a main window: a white frame with turned balusters before the red."""
        self.box('plaster', s - w / 2, s + w / 2, 0, 0.12, y0, y0 + 0.1, WHITE, ''); self.box('plaster', s - w / 2, s + w / 2, 0, 0.14, y1 - 0.1, y1, WHITE, '')
        for q in (s - w / 2, s + w / 2 - 0.12): self.box('plaster', q, q + 0.12, 0, 0.12, y0 + 0.1, y1 - 0.1, WHITE, 'tb')
        with on(self, self.fine):
            h = y1 - y0 - 0.2
            for i in range(n):
                q = s - w / 2 + 0.12 + (w - 0.24) * (i + 0.5) / n; c = self.P(q, 0.06, 0)
                self.k.lathe('plaster', c[0], c[1], [(0.035, y0 + 0.1), (0.065, y0 + 0.1 + h * 0.36), (0.03, y0 + 0.1 + h * 0.72), (0.05, y1 - 0.1)], WHITE, 5, cap=False)

    # ---- the storeys' bays
    def mainbay(self, s, what, cream=True):
        w, y0, y1 = 1.18, MF + 0.02, 17.45; c = 0.13
        if what == 'door': o = self.door(s, 1.3, 14.4, y1, col=0x7f929d, leaves=2, light=0.62, frame=FRAME, depth=0.3, case=c, cc=WHITE, cp=0.07)
        elif what == 'blind':
            o = self.cut(s, w, y0, y1, depth=0.1); self.pane(o, o['s0'], o['s1'], y0, y1, 0.1, mixed(CREAM, 0xd9c08a, 0.35) if cream else RED2, 'plaster'); self.casing(o, c, WHITE, 0.07, bottom=True)
        else: o = self.win(s, w, y0, y1, panes=(2, 5), frame=FRAME, case=c, cc=WHITE, cp=0.07, sill=None, depth=0.26, mull=0.1)
        self.ears(o, c, 0.5, 0.09, 0.075)
        self.archhood(s, w + 0.52, y1 + 0.16, 0.42, cream)
        if what != 'door': self.rails(s, 1.42, STR + 0.06, MF - 0.08)

    def upperbay(self, s, what, cream=True, y0=19.72, y1=21.42):
        w, c = 1.1, 0.13; A = RED if cream else RED2
        # the red apron under it, bowed at its foot
        P = [(s - 0.72, y0 - 0.1), (s - 0.72, y0 - 0.44), (s - 0.5, y0 - 0.62), (s - 0.24, y0 - 0.6), (s, y0 - 0.72), (s + 0.24, y0 - 0.6), (s + 0.5, y0 - 0.62), (s + 0.72, y0 - 0.44), (s + 0.72, y0 - 0.1)]
        self.plate([(s, y0 - 0.1), *P], 0.045, A)
        if what == 'blind':
            o = self.cut(s, w, y0, y1, depth=0.1); self.pane(o, o['s0'], o['s1'], y0, y1, 0.1, mixed(CREAM, 0xd9c08a, 0.35) if cream else RED2, 'plaster'); self.casing(o, c, WHITE, 0.06, bottom=True)
        else: o = self.win(s, w, y0, y1, panes=(2, 4), frame=FRAME, case=c, cc=WHITE, cp=0.06, sill=None, depth=0.24, mull=0.1)
        self.box('plaster', s - 0.76, s + 0.76, 0, 0.12, y0 - 0.13, y0, WHITE, ''); self.ears(o, c, 0.3, 0.1)
        self.mould(s - 0.78, s + 0.78, y1 + c + 0.05, [(0, 0), (0.05, 0.02), (0.13, 0.09), (0.13, 0.13), (0, 0.16)], WHITE)
        self.box('plaster', s - 0.7, s + 0.7, 0, 0.03, y1 + c + 0.2, y1 + c + 0.29, A, '')

    def groundwin(self, s, yb=10.55, y1=12.85):
        o = self.win(s, 1.16, yb, y1, panes=(2, 5), frame=0x8fa3b2, case=0.17, cc=WHITE, cp=0.07, sill=0xc9c2b6, depth=0.3, mull=0.09); self.ears(o, 0.17, 0.5, 0.12, 0.08)
        self.box('plaster', s - 0.16, s + 0.16, 0, 0.12, y1 + 0.1, y1 + 0.34, WHITE, '')

    # ---- the giant order
    def giant(self, s0, s1, p=0.2, o=0.0, y0=STR, y1=FRZ, strip=None):
        m, w = (s0 + s1) / 2, s1 - s0
        self.box('plaster', s0 - 0.05, s1 + 0.05, o, o + p + 0.06, y0, MF - 0.06, WHITE, 'b'); self.mould(s0 - 0.07, s1 + 0.07, MF - 0.12, [(o + p + 0.04, 0), (o + p + 0.12, 0.05), (o + p + 0.12, 0.1), (o + p, 0.16)], WHITE)
        self.box('plaster', s0, s1, o, o + p, MF - 0.06, y1 - 0.62, WHITE, 'bt')
        self.box('plaster', s0 - 0.04, s1 + 0.04, o, o + p + 0.05, MF + 0.02, MF + 0.2, WHITE, '')
        # its capital: a neck, gilded volutes, the square slab
        self.box('plaster', s0 - 0.02, s1 + 0.02, o, o + p + 0.03, y1 - 0.66, y1 - 0.58, WHITE2, ''); self.box('plaster', s0, s1, o, o + p, y1 - 0.62, y1 - 0.12, WHITE, 'bt')
        self.box('plaster', s0 - 0.1, s1 + 0.1, o, o + p + 0.12, y1 - 0.13, y1, WHITE, '')
        with on(self, self.fine):
            for sg, q in ((-1, s0 + 0.06), (1, s1 - 0.06)): self.disc(q, y1 - 0.25, 0.14, o + p, 0.08, WHITE2)
            self.box('plaster', s0 + 0.2, s1 - 0.2, o + p, o + p + 0.05, y1 - 0.24, y1 - 0.16, WHITE2, '')
        self.shell(m, y1 - 0.4, min(0.17, w * 0.24), o + p)
        if strip:                                                       # (the ground floor's flat strip under it: cream in a white frame, its shell)
            y2, y3 = strip; self.box('plaster', s0 - 0.02, s1 + 0.02, o, o + 0.1, y2, y3, WHITE, 'b')
            self.box('plaster', s0 + 0.13, s1 - 0.13, o + 0.1, o + 0.115, y2 + 0.35, y3 - 0.15, CREAM, ''); self.shell(m, y3 - 0.55, 0.24, o + 0.115)

    def disc(self, s, y, r, o, h, col, n=8, part='plaster'):
        P = [(s + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]; N = self.dirs()[0]
        self.quad(part, [(p[0], o + h, p[1]) for p in P[:4]], col, N); self.quad(part, [(p[0], o + h, p[1]) for p in (P[0], P[3], P[4], P[7])], col, N); self.quad(part, [(p[0], o + h, p[1]) for p in P[4:]], col, N)
        for p, q in zip(P, P[1:] + P[:1]): self.quad(part, [(p[0], o, p[1]), (q[0], o, q[1]), (q[0], o + h, q[1]), (p[0], o + h, p[1])], dim(col, 0.9), ((p[0] + q[0] - 2 * s) * self.d[0], (p[0] + q[0] - 2 * s) * self.d[1], p[1] + q[1] - 2 * y))

    def crown(self, s0, s1, o=0.0, y=FRZ, ends=0.55, eave=EAVE):
        """Frieze, cornice, and the copper that falls from the attic's foot to its edge."""
        h = eave - y; self.box('plaster', s0 - 0.08, s1 + 0.08, 0, o + 0.12, y, y + h * 0.42, WHITE, 'b'); self.string(s0 - 0.1, s1 + 0.1, y, WHITE, 0.12, o + 0.2)
        self.mould(s0 - ends * 0.9, s1 + ends * 0.9, y + h * 0.4, [(o + 0.12, 0), (o + 0.2, 0.05), (o + 0.22, h * 0.14), (o + ends * 0.72, h * 0.3), (o + ends * 0.8, h * 0.34), (o + ends * 0.8, h * 0.46), (o + ends * 0.95, h * 0.55), (0.0, h * 0.56)], WHITE)
        N = self.dirs()[0]; q = o + ends + 0.05; n = max(1, round((s1 - s0) / 4))
        for i in range(n):
            a, b = s0 - ends + (s1 - s0 + 2 * ends) * i / n, s0 - ends + (s1 - s0 + 2 * ends) * (i + 1) / n
            self.quad('plaster', [(a, q, eave - 0.06), (b, q, eave - 0.06), (b, q, eave + 0.02), (a, q, eave + 0.02)], COPPER2, N)
            self.quad('plaster', [(a, q, eave + 0.02), (b, q, eave + 0.02), (b, -0.3, eave + 0.16), (a, -0.3, eave + 0.16)], COPPER, (self.n[0], self.n[1], 6))


# ---------------------------------------------------------------- balustrades: plinth, rail and posts here, the balusters copies in the game
def rail(k, side, p0, p1, y, h=1.1, every=2.7, posts='both', col=WHITE, y1=None, caps=True):
    """From p0 to p1 ((a, b) each), its foot at y (y1 at its end): `h` high."""
    y1 = y if y1 is None else y1; L = math.hypot(p1[0] - p0[0], p1[1] - p0[1]); n = max(1, round(L / every)); at = lambda t: (p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t, y + (y1 - y) * t)
    up = lambda q, dy: (q[0], q[1], q[2] + dy)
    for i in range(n):
        A, B = at(i / n), at((i + 1) / n)
        k.bar('plaster', up(A, 0.08), up(B, 0.08), 0.3, 0.16, col, 'az'); k.bar('plaster', up(A, h - 0.15), up(B, h - 0.15), 0.22, 0.08, col, 'az'); k.bar('plaster', up(A, h - 0.06), up(B, h - 0.06), 0.34, 0.11, col, 'az')
        m = max(1, round((L / n - 0.42) / 0.25)); g = 0.21 / (L / n)
        RUNS.setdefault(side, []).append([round(q, 3) for q in (*at((i + g) / n), *at((i + 1 - g) / n))] + [m, round(h, 2)])
    for i in range(n + 1):
        if (i == 0 and posts in ('end', 'none')) or (i == n and posts in ('start', 'none')): continue
        a, b, z = at(i / n); lo = min(at(max(0, i / n - 0.03))[2], at(min(1, i / n + 0.03))[2]) - 0.05
        k.box('plaster', a - 0.2, a + 0.2, b - 0.2, b + 0.2, lo, z + h, col, 'bt'); k.box('plaster', a - 0.24, a + 0.24, b - 0.24, b + 0.24, lo, z + 0.2, col, 'b')
        if caps: k.box('plaster', a - 0.26, a + 0.26, b - 0.26, b + 0.26, z + h - 0.02, z + h + 0.08, col, '')


URN = [(0.16, 0), (0.24, 0.05), (0.1, 0.15), (0.13, 0.22), (0.33, 0.42), (0.38, 0.62), (0.3, 0.72), (0.38, 0.78), (0.2, 0.86), (0.07, 0.98), (0.05, 1.05), (0.0, 1.08)]
def urn(k, a, b, y, s=1.0, col=WHITE, n=8): k.lathe('plaster', a, b, [(r * s, y + h * s) for r, h in URN], col, n)


# ---------------------------------------------------------------- copper roofs, laid in sheets between standing seams
def sheet(k, poly, col=COPPER, step=0.62, seed=1):
    """One slope: poly [(a, b, y)...], its first two corners the eave. Sheets `step` wide from the eave up, each a shade of its own,
    a seam standing between them."""
    P0, P1 = poly[0], poly[1]; L = math.hypot(P1[0] - P0[0], P1[1] - P0[1]); ex, ey = (P1[0] - P0[0]) / L, (P1[1] - P0[1]) / L
    nx, ny = -ey, ex; far = max(poly, key=lambda p: abs((p[0] - P0[0]) * nx + (p[1] - P0[1]) * ny))
    if (far[0] - P0[0]) * nx + (far[1] - P0[1]) * ny < 0: nx, ny = -nx, -ny
    Q = [((p[0] - P0[0]) * ex + (p[1] - P0[1]) * ey, (p[0] - P0[0]) * nx + (p[1] - P0[1]) * ny) for p in poly]
    d = max(q[1] for q in Q); rise = max(p[2] for p in poly) - P0[2]; tan = rise / d
    top = lambda s: min([d] + [q0[1] + (q1[1] - q0[1]) * (s - q0[0]) / (q1[0] - q0[0]) for q0, q1 in zip(Q[1:], Q[2:] + Q[:1]) if abs(q1[0] - q0[0]) > 1e-6 and min(q0[0], q1[0]) - 1e-6 <= s <= max(q0[0], q1[0]) + 1e-6])
    at = lambda s, t, u=0.0: (P0[0] + ex * s + nx * t, P0[1] + ey * s + ny * t, P0[2] + tan * t + u)
    out = (-nx * tan, -ny * tan, 1.0); n = max(1, round(L / step)); R = parts.random.Random(seed)
    ss = sorted({*[L * i / n for i in range(n + 1)], *[min(L, max(0, q[0])) for q in Q]})
    for a, b in zip(ss, ss[1:]):
        if b - a < 0.02: continue
        ta, tb = top(a + 1e-5), top(b - 1e-5); c = dim(col, R.uniform(0.9, 1.06)); m = R.uniform(0.35, 0.65); c2 = dim(col, R.uniform(0.9, 1.08))
        if min(ta, tb) > 1.2:
            k.face('plaster', [at(a, 0), at(b, 0), at(b, tb * m), at(a, ta * m)], c, out); k.face('plaster', [at(a, ta * m), at(b, tb * m), at(b, tb), at(a, ta)], c2, out)
        elif max(ta, tb) > 0.02: k.face('plaster', [q for q in (at(a, 0), at(b, 0), at(b, tb), at(a, ta))] if min(ta, tb) > 0.02 else [at(a, 0), at(b, 0), at(b, tb) if tb > ta else at(a, ta)], c, out)
    for i in range(1, n):
        s = L * i / n; t = top(s)
        if t < 0.3: continue
        for sg in (-1, 1): k.face('plaster', [at(s + sg * 0.03, 0.02), at(s + sg * 0.03, t - 0.02), at(s, t - 0.02, 0.055), at(s, 0.02, 0.055)], dim(col, 1.04), (ex * sg, ey * sg, 1.6))


def hip(k, a0, a1, b0, b1, y0, y1, along, run=None, run2=None, col=COPPER, seed=3, cap=True, skip=''):
    """A hipped roof over a0..a1 x b0..b1, its ridge along 'a' or 'b'; run: how far from its ends the ridge begins."""
    am, bm = (a0 + a1) / 2, (b0 + b1) / 2
    if along == 'a': r = (b1 - b0) / 2 if run is None else run; r2 = r if run2 is None else run2; R0, R1 = (a0 + r, bm, y1), (a1 - r2, bm, y1)
    else: r = (a1 - a0) / 2 if run is None else run; r2 = r if run2 is None else run2; R0, R1 = (am, b0 + r, y1), (am, b1 - r2, y1)
    E = [(a0, b0, y0), (a1, b0, y0), (a1, b1, y0), (a0, b1, y0)]
    S = {'n': [E[0], E[1], R1, R0], 'e': [E[1], E[2], R1], 's': [E[2], E[3], R0, R1], 'w': [E[3], E[0], R0]} if along == 'a' else {'n': [E[0], E[1], R0], 'e': [E[1], E[2], R1, R0], 's': [E[2], E[3], R1], 'w': [E[3], E[0], R0, R1]}
    for i, (q, p) in enumerate(S.items()):
        if q not in skip: sheet(k, p, col, seed=seed + i)
    if cap:
        k.bar('plaster', (*R0[:2], R0[2] + 0.02), (*R1[:2], R1[2] + 0.02), 0.2, 0.1, COPPER2)
        for e, r in ((E[0], R0), (E[1], R1 if along == 'a' else R0), (E[2], R1), (E[3], R0 if along == 'a' else R1)): k.bar('plaster', (*e[:2], e[2] + 0.02), (*r[:2], r[2] + 0.02), 0.14, 0.08, COPPER2)


def eyebrow(k, fine, a, b, y, out, slope, r=0.5, white=True):
    """A round dormer in the copper: a barrel lying level, its face (a, b) looking `out` ((da, db)), the roof behind it rising `slope`."""
    n = 8; sx, sy = -out[1], out[0]; P = [(r * math.cos(math.pi * i / n), r * 0.95 * math.sin(math.pi * i / n)) for i in range(n + 1)]
    back = lambda h: max(0.05, h / slope)
    at = lambda s, d, h: (a + sx * s - out[0] * d, b + sy * s - out[1] * d, y + h)
    for (s0, h0), (s1, h1) in zip(P, P[1:]):
        k.face('plaster', [at(s0, -0.12, h0), at(s1, -0.12, h1), at(s1, back(h1), h1), at(s0, back(h0), h0)], dim(COPPER, 0.97), (sx * (s0 + s1), sy * (s0 + s1), h0 + h1))
    f = [at(s, 0, h) for s, h in P]
    for i in range(1, n): k.face('plaster', [f[0], f[i], f[i + 1]], WHITE if white else COPPER2, (*out, 0))
    m = 10; g = lambda q, d, j: at(q * math.cos(2 * math.pi * j / m), -d, r * 0.42 + q * 0.85 * math.sin(2 * math.pi * j / m))
    for j in range(m):
        k.face('plaster', [g(r * 0.5, 0.05, j), g(r * 0.5, 0.05, j + 1), g(r * 0.66, 0.05, j + 1), g(r * 0.66, 0.05, j)], WHITE, (*out, 0))
        k.face('glass', [g(0, 0.02, j), g(r * 0.5, 0.02, j), g(r * 0.5, 0.02, j + 1)], SLATE, (*out, 0))
    for q in ((r * 0.48, 0), (0, r * 0.42)):
        A, B = at(-q[0], -0.04, r * 0.42 - q[1]), at(q[0], -0.04, r * 0.42 + q[1]); fine.bar('plaster', A, B, 0.035, 0.035, WHITE)


def chimney(k, a, b, y0, y1, w=0.8, d=0.8):
    k.box('plaster', a - w / 2, a + w / 2, b - d / 2, b + d / 2, y0, y1 - 0.42, WHITE); k.box('plaster', a - w / 2 - 0.07, a + w / 2 + 0.07, b - d / 2 - 0.07, b + d / 2 + 0.07, y1 - 0.42, y1 - 0.3, WHITE, '')
    k.box('plaster', a - w / 2, a + w / 2, b - d / 2, b + d / 2, y1 - 0.3, y1 - 0.12, WHITE2); k.box('plaster', a - w / 2 - 0.05, a + w / 2 + 0.05, b - d / 2 - 0.05, b + d / 2 + 0.05, y1 - 0.12, y1, COPPER2, '')
    for q in (-w * 0.22, w * 0.22): k.box('plaster', a + q - 0.09, a + q + 0.09, b - d * 0.3, b + d * 0.3, y1, y1 + 0.03, 0x2b2a2c)


# ---------------------------------------------------------------- the palace
def order(f, items, base=None, storeys='gmu', strip=None, y1=FRZ):
    """Bays laid along a front: ('p', width) a pilaster, ('w', width) plain wall, ('b', width, {g, m, u}) a bay; cream between the
    pilasters where `base` says so ({'cream': True} for all; a bay's own 'red' keeps it red)."""
    s = 0.0; run = None; spans = []
    for it in items:
        w = it[1]; q = it[2] if len(it) > 2 else {}
        if it[0] == 'p':
            f.giant(s + 0.04, s + w - 0.04, strip=strip, y1=y1)
            if run is not None: spans.append((run, s)); run = None
        else:
            if run is None and not q.get('red'): run = s
            m = s + w / 2; c = not q.get('red')
            if it[0] == 'b':
                if q.get('m') and 'm' in storeys: f.mainbay(m, q['m'], c)
                if q.get('u') and 'u' in storeys: f.upperbay(m, q['u'], c)
                if q.get('g') and 'g' in storeys: f.groundwin(m)
        s += w
    if run is not None: spans.append((run, s))
    if base:
        for a, b in spans: f.zone(MF, FRZ - 0.12, CREAM, s0=a + 0.17, s1=b - 0.17)
    return s


def palace():
    k, f2 = kit('palace'), kit('palace_fine'); B = lambda **q: ('b', 2.8, dict(dict(g='win', m='win', u='win'), **q))
    # ---- the Weizenbergi front: four bays, the risalit of three, four
    RB = 5.45; side = [('p', 0.95), B(), B(), ('p', 0.95), B(), B()]; w = sum(i[1] for i in side); k0 = (HB - RB) / w
    side = [(i[0], i[1] * k0, *i[2:]) for i in side]
    for sg in (-1, 1):
        a, b = ((FA, -HB), (FA, -RB)) if sg < 0 else ((FA, RB), (FA, HB)); f = Pal(k, f2, a, b, EAVE + 0.05, 9.3, RED, yg=lambda s: 10.05, seed=5 + sg, lit=0.1)
        order(f, side if sg < 0 else side[::-1], True, strip=(10.35, G1 - 0.02))
        f.plinth(0.3, STONE, 0.12); f.string(-0.05, f.L + 0.05, G1, WHITE, STR - G1, 0.24); f.crown(0, f.L, ends=0.55); f.done(ends='')
        q = f.L - 0.33 if sg < 0 else 0.33; f.pipe(q, 10.1, FRZ + 0.55, PIPE, 0.075, 0.2)
        q = 1.12 if sg < 0 else f.L - 1.12; f.pipe(q, 10.1, FRZ + 0.55, PIPE, 0.075, 0.2)
        rail(k, 'front', (FA + 0.1, sg * RB), (FA + 0.1, sg * HB), EAVE + 0.1)
    # the risalit, a third of a metre forward: the arched door onto the balcony, the round window over it, both under one white frame
    RF = FA - 0.34; f = Pal(k, f2, (RF, -RB), (RF, RB), EAVE + 0.05, 9.3, RED, yg=lambda s: 10.05, seed=9, lit=0.1); C = RB
    for q0, q1 in ((0.0, 0.95), (2 * RB - 0.95, 2 * RB)): f.giant(q0 + 0.02, q1 - 0.02)
    for q0, q1 in ((3.42, 3.95), (2 * RB - 3.95, 2 * RB - 3.42)): f.giant(q0, q1, 0.16)
    for s in (2.18, 2 * RB - 2.18): f.mainbay(s, 'win', False); f.upperbay(s, 'win', False)
    o = f.door(C, 1.6, 14.42, 17.55, head='round', rise=0.8, col=0x7f929d, leaves=2, light=0.72, frame=FRAME, depth=0.36, case=0.2, cc=WHITE, cp=0.12)
    f.arched(C - 1.42, C + 1.42, STR, 17.75, 0.05, o)
    f.shell(C, 17.95, 0.3, 0.06); A = [(C + x, 18.2 + y) for x, y in arc(3.0, 0.46, 'seg')]
    for (a, ya), (b, yb) in zip(A, A[1:]): f.slope('plaster', a, ya, b, yb, 0.2, 0.34, WHITE); f.slope('plaster', a, ya + 0.2, b, yb + 0.2, 0.04, 0.38, FLASH)
    f.box('plaster', C - 1.3, C + 1.3, 0, 0.09, 18.72, 19.0, WHITE, ''); f.box('plaster', C - 1.3, C + 1.3, 0, 0.09, 21.7, 21.95, WHITE, '')
    for q in (C - 1.3, C + 1.1): f.box('plaster', q, q + 0.2, 0, 0.09, 19.0, 21.7, WHITE, '')
    ring(f, C, 20.35, 0.74, 1.0, 0.14, WHITE); disc_glass(f, C, 20.35, 0.76)
    for i in range(7): t = (i - 3) / 3; f.shell(C + t * 0.82, 19.2 + 0.13 * t * t, 0.1 if i % 2 else 0.13, 0.02)
    f.box('plaster', C - 0.15, C + 0.15, 0.05, 0.24, 21.3, 21.75, WHITE, '')
    # three doors under the porch: grey-blue leaves glazed in small panes, wrought scrolls in their bowed heads; the middle one stands open, wider than it is
    for s, w, y1 in ((1.95, 1.62, 12.9), (2 * RB - 1.95, 1.62, 12.9)): porchdoor(f, s, w, 10.36, y1)
    o = f.cut(C, WAY, 10.28, WAYH, 'seg', 0.5, 0.42, WHITE, floor=False); f.casing(o, 0.14, 0x8b9caa, 0.05)
    for s in (0.55, 2 * RB - 0.55): f.box('plaster', s - 0.33, s + 0.33, 0, 0.09, 10.75, 13.35, CREAM, ''); f.shell(s, 12.95, 0.22, 0.09)
    f.plinth(0.3, STONE, 0.1); f.string(-0.05, f.L + 0.05, G1, WHITE, STR - G1, 0.24); f.crown(0, f.L, ends=0.55); f.done(ends='lr')
    # ---- the main block's returns and the wings' fronts
    for sg in (-1, 1):
        a, b = ((WA, -HB), (FA, -HB)) if sg < 0 else ((FA, HB), (WA, HB)); f = Pal(k, f2, a, b, EAVE + 0.05, 9.6, RED, yg=lambda s: 13.3 if sg else 10, seed=12 + sg)
        it = [('w', 0.3), B(g=None), B(g=None, **({} if sg < 0 else dict(m='win'))), ('p', 0.95)] if sg < 0 else [('p', 0.95), B(g=None), B(g=None, m='blind', u='blind'), ('w', 0.3)]
        w = sum(i[1] for i in it); it = [(i[0], i[1] * f.L / w, *i[2:]) for i in it]; order(f, it, True)
        f.string(-0.05, f.L + 0.05, G1, WHITE, STR - G1, 0.2); f.crown(0, f.L); f.done(ends=''); f.pipe(0.12 if sg < 0 else f.L - 0.12, 13.4, FRZ + 0.55, PIPE, 0.075, 0.2)
        rail(k, 'front', (FA + 0.1, sg * (HB - 0.1)), (WA + 0.1, sg * (HB - 0.1)), EAVE + 0.1, posts='none')
        a, b = ((WA, -WB), (WA, -HB)) if sg < 0 else ((WA, HB), (WA, WB)); f = Pal(k, f2, a, b, EAVE + 0.05, 12.6, RED, yg=lambda s: 13.3, seed=15 + sg)
        it = [('p', 0.95), ('w', 0.5), B(g=None), ('w', 0.5)]; it = it if sg < 0 else it[::-1]; w = sum(i[1] for i in it); it = [(i[0], i[1] * f.L / w, *i[2:]) for i in it]; order(f, it, True)
        f.string(-0.05, f.L + 0.05, G1, WHITE, STR - G1, 0.2); f.crown(0, f.L); f.done(ends='')
        rail(k, 'front', (WA + 0.1, sg * (HB + 0.3)), (WA + 0.1, sg * (WB - 0.1)), EAVE + 0.1, posts='end' if sg > 0 else 'end')
        # the outer side: blind and real windows as they are, its door on a raised landing
        a, b = ((WE, -WB), (WA, -WB)) if sg < 0 else ((WA, WB), (WE, WB)); f = Pal(k, f2, a, b, EAVE + 0.05, 12.6, RED, yg=lambda s: 13.35, seed=18 + sg)
        it = [('p', 0.95), B(g=None, m='blind'), B(g=None), ('p', 0.95), B(g=None, m='door'), B(g=None), ('p', 0.95)] if sg < 0 else [('p', 0.95), B(g=None, m='blind', u='blind'), B(g=None, m='door'), ('p', 0.95), B(g=None, m='blind'), B(g=None, m='blind', u='blind'), ('p', 0.95)]
        w = sum(i[1] for i in it); it = [(i[0], i[1] * f.L / w, *i[2:]) for i in it]; order(f, it, True)
        f.plinth(0.35, STONE, 0.1); f.string(-0.05, f.L + 0.05, G1, WHITE, STR - G1, 0.2); f.crown(0, f.L); f.done(ends='')
        for q in (1.12, f.L - 1.12): f.pipe(q, 13.4, FRZ + 0.55, PIPE, 0.075, 0.2)
        rail(k, 'front', (WA + 0.1, sg * (WB - 0.1)), (WE - 0.1, sg * (WB - 0.1)), EAVE + 0.1, posts='none')
        # (the landing at its door: red, with a stone top, steps at its end)
        q0, q1 = sg * WB, sg * (WB + 2.45); a0, a1 = -11.7, -6.45; k.box('plaster', a0, a1, q0, q1, 12.9, 14.2, RED2); k.box('slabs', a0 - 0.08, a1 + 0.08, q0, q1 + sg * 0.08, 14.2, 14.34, STEP, '')
        for i in range(5): k.box('slabs', a1 + 0.3 * i, a1 + 0.3 * (i + 1), q0, q0 + sg * 1.3, 12.9, 14.18 - 0.17 * i, STEP)
        # the garden end
        a, b = ((WE, -LB), (WE, -WB)) if sg < 0 else ((WE, WB), (WE, LB)); f = Pal(k, f2, a, b, EAVE + 0.05, 12.6, RED, yg=lambda s: 13.35, seed=22 + sg)
        it = [('p', 0.95), ('w', 0.55), B(g=None), ('w', 0.55), ('p', 0.95)]; w = sum(i[1] for i in it); it = [(i[0], i[1] * f.L / w, *i[2:]) for i in it]; order(f, it, True)
        f.plinth(0.35, STONE, 0.1); f.string(-0.05, f.L + 0.05, G1, WHITE, STR - G1, 0.2); f.crown(0, f.L); f.done(ends='')
        rail(k, 'garden', (WE - 0.1, sg * (LB + 0.1)), (WE - 0.1, sg * (WB - 0.1)), EAVE + 0.1)
        # its inner side over the terrace
        a, b = ((BA, -LB), (WE, -LB)) if sg < 0 else ((WE, LB), (BA, LB)); f = Pal(k, f2, a, b, EAVE + 0.05, 18.6, RED, yg=lambda s: 19.1, seed=25 + sg); m = f.L / 2
        o = f.cut(m, 1.2, 19.75, 21.5, depth=0.08); f.pane(o, o['s0'], o['s1'], 19.75, 21.5, 0.08, RED2, 'plaster'); f.casing(o, 0.14, WHITE, 0.06, bottom=True); f.ears(o, 0.14, 0.32)
        f.crown(0, f.L); f.done(ends=''); rail(k, 'garden', (BA, sg * (LB + 0.1)), (WE, sg * (LB + 0.1)), EAVE + 0.1, posts='none')
    # ---- the porch: four stout white columns, the balcony
    pa, pb = -25.35, 5.0; k.box('slabs', pa - 0.15, FA, -pb - 0.2, pb + 0.2, 9.5, 10.36, STEP)
    for sg in (-1, 1): k.box('slabs', pa - 1.2, pa - 0.15, *sorted((sg * 2.2, sg * 4.0)), 9.5, 10.16, dim(STEP, 1.06))      # (its step, and between a slope for the car)
    for b in (-4.45, -2.66, 2.66, 4.45):                                  # (the two in the middle stand 1.2 m further out than they do, for the car)
        k.box('stone', pa - 0.02, pa + 0.94, b - 0.46, b + 0.46, 9.5, 10.44, dim(STEP, 0.9))
        k.lathe('plaster', pa + 0.46, b, [(0.42, 10.44), (0.42, 10.52), (0.37, 10.6), (0.36, 10.7), (0.355, 11.6), (0.3, 13.2), (0.31, 13.24), (0.34, 13.28), (0.3, 13.32), (0.39, 13.42)], WHITE, 14, cap=False)
        k.box('plaster', pa + 0.02, pa + 0.9, b - 0.44, b + 0.44, 13.42, 13.54, WHITE, '')
        k.box('plaster', FA - 0.55, FA - 0.3, *sorted((b - 0.3, b + 0.3) if abs(b) > 4 else (math.copysign(2.26, b), math.copysign(2.6, b))), 10.36, 13.54, WHITE)
    for q0, q1, c0, c1 in ((pa + 0.06, pa + 0.86, -pb, pb), (pa + 0.86, FA, -pb, -pb + 0.75), (pa + 0.86, FA, pb - 0.75, pb)): k.box('plaster', q0, q1, c0, c1, 13.54, 13.86, WHITE, '')
    k.box('plaster', pa + 0.8, FA, -pb + 0.7, pb - 0.7, 13.78, 13.84, WHITE2, 't')
    for o, y0, y1, c in ((0.0, 13.86, 13.94, WHITE), (0.14, 13.94, 14.02, WHITE), (0.24, 14.02, 14.1, WHITE), (0.3, 14.1, 14.14, COPPER2), (-0.05, 14.14, 14.3, WHITE)): k.box('plaster', pa - o, FA - 0.3, -pb - o, pb + o, y0, y1, c, '')
    k.box('slabs', pa + 0.1, FA - 0.3, -pb + 0.1, pb - 0.1, 14.3, 14.32, 0x9d9489)
    rail(k, 'front', (pa + 0.12, -pb + 0.12), (pa + 0.12, pb - 0.12), 14.3, 1.02, 3.2); rail(k, 'front', (pa + 0.12, -pb + 0.12), (FA - 0.45, -pb + 0.12), 14.3, 1.02, 3.6, 'end'); rail(k, 'front', (pa + 0.12, pb - 0.12), (FA - 0.45, pb - 0.12), 14.3, 1.02, 3.6, 'end')
    k.tube('metal', [(pa + 0.55, pb + 0.3, 14.05), (pa + 1.0, pb + 0.2, 13.7), (FA - 0.75, pb + 0.18, 13.3), (FA - 0.62, pb + 0.18, 12.9), (FA - 0.62, pb + 0.18, 10.3)], 0.075, PIPE, 6)
    # ---- the roofs
    r = kit('roofs'); hip(r, FA + 0.4, BA - 0.4, -HB + 0.4, HB - 0.4, EAVE + 0.18, 26.57, 'b', 6.9)
    for sg in (-1, 1): q0, q1 = sorted((sg * (HB - 1.35), sg * (WB - 0.35))); hip(r, WA + 0.35, WE - 0.35, q0, q1, EAVE + 0.16, 24.9, 'a', 3.5, 3.1, seed=40 + sg)
    for a, out, s0, s1 in ((RF + 0.3, -1, 24.9, 0.473), (BA - 0.35, 1, 24.9, 0.47)):              # (the small roof behind each gable)
        ar = a - out * (25.35 - EAVE - 0.18) / 0.473; g = a
        for sg in (-1, 1): r.face('plaster', [(g, sg * 3.7, 23.42), (ar, 0.0, 25.4), (g, 0.0, 25.4)], COPPER, (0, sg, 1.4))
        r.bar('plaster', (g, 0, 25.42), (ar, 0, 25.42), 0.18, 0.1, COPPER2)
    for b in (-9.9, 10.1): eyebrow(r, f2, -20.0, b, 24.0, (-1, 0), 0.473, 0.72); eyebrow(r, f2, -9.1, b, 24.0, (1, 0), 0.47, 0.72)
    for sg in (-1, 1): eyebrow(r, f2, -17.0, sg * 16.6, 24.2, (0, sg), 0.44, 0.6)
    for a, b, y1 in ((-14.6, -12.6, 28.4), (-14.6, -5.0, 28.85), (-14.6, 4.9, 28.85), (-11.35, -8.4, 28.2), (-14.6, 12.7, 28.4), (-13.7, -18.2, 26.6), (-13.7, 18.3, 26.6), (-7.6, -19.0, 26.3), (-7.6, 19.0, 26.3)): chimney(r, a, b, 23.6, y1, 0.86, 0.86)
    for b in (-11.4, 11.4): r.lathe('metal', -14.2, b, [(0.05, 26.5), (0.03, 29.1)], WHITE2, 5); r.lathe('plaster', -14.2, b, [(0.0, 29.05), (0.13, 29.13), (0.15, 29.22), (0.1, 29.32), (0.0, 29.36)], GOLD, 7)
    # the curved gables front and back
    G = [(5.0, 0.0), (5.0, 1.25), (4.86, 1.52), (4.55, 1.72), (4.2, 1.7), (3.86, 1.5), (3.5, 1.38), (3.2, 1.45), (3.02, 1.72), (2.96, 2.1), (2.74, 2.36), (2.4, 2.5), (1.5, 2.55), (0.75, 2.75), (0.62, 2.95)]
    top = [(5.0 - s, EAVE + 0.05 + y) for s, y in G] + [(5.0 + s, EAVE + 0.05 + y) for s, y in G[::-1]]
    for a, sg in ((RF + 0.06, -1), (BA - 0.02, 1)):
        g = Pal(k, f2, (a, 5.0 * sg), (a, -5.0 * sg), top[1:-1], EAVE - 0.1, RED) if sg > 0 else Pal(k, f2, (a, -5.0), (a, 5.0), top[1:-1], EAVE - 0.1, RED)
        g.done(); g.copings(COPPER, 0.09, 0.16, -0.4, only=lambda s0, y0, s1, y1: abs(s1 - s0) > 1e-3); c = 5.0
        if sg < 0:
            for q in (c - 2.35, c + 2.35): g.box('plaster', q - 0.24, q + 0.24, 0, 0.1, EAVE + 0.05, EAVE + 2.2, WHITE, '')
            for q in (c - 4.62, c + 4.62): g.box('plaster', q - 0.3, q + 0.3, 0, 0.12, EAVE + 0.05, EAVE + 1.3, WHITE, '')
            for q in (c - 1.0, c, c + 1.0): g.shell(q, EAVE + 1.25 + (0.25 if q == c else 0), 0.36 if q == c else 0.24, 0.02, WHITE)
        else: g.box('plaster', c - 1.0, c + 1.0, 0, 0.14, EAVE + 0.05, EAVE + 2.45, WHITE, ''); g.box('plaster', c - 1.1, c + 1.1, 0, 0.2, EAVE + 2.3, EAVE + 2.45, WHITE, '')
        for q in (c - 4.45, c + 4.45, c - 2.7, c + 2.7):                                    # (the copper that rolls up at its shoulders)
            u = g.P(q, -0.12, 0); y = EAVE + (1.72 if abs(q - c) > 4 else 2.3); r.lathe('plaster', u[0], u[1], [(0.0, y - 0.05), (0.26, y + 0.05), (0.3, y + 0.2), (0.2, y + 0.32), (0.0, y + 0.36)], COPPER2, 8)
        q = g.P(c, -0.15, 0); k.box('plaster', q[0] - 0.42, q[0] + 0.42, -0.62, 0.62, EAVE + 2.7, EAVE + 3.15, WHITE, ''); k.box('plaster', q[0] - 0.5, q[0] + 0.5, -0.7, 0.7, EAVE + 3.1, EAVE + 3.2, WHITE, '')
        statue(k, q[0], 0.0, EAVE + 3.2)
    # ---- the garden side: the great hall in one tall storey, its links, the terrace over them, the upper windows behind it
    f = Pal(k, f2, (HA, HHB), (HA, -HHB), HALL + 0.0, 12.6, RED, yg=lambda s: 13.4, seed=61, lit=0.3); L = f.L; y1 = HALL - 0.62
    bays = [(2.25, 'w'), (5.55, 'd'), (8.85, 'w')]
    for s, w in [*bays, *[(L - q, w) for q, w in bays]]:
        if w == 'd': o = f.door(s, 1.42, 14.34, 17.05, col=0x7f929d, leaves=2, light=0.68, frame=FRAME, depth=0.3, case=0.15, cc=WHITE, cp=0.08)
        else: o = f.win(s, 1.42, 15.15, 17.05, panes=(2, 4), frame=FRAME, case=0.15, cc=WHITE, cp=0.08, sill=None, depth=0.3, mull=0.1); f.rails(s, 1.6, 14.34, 15.02)
        f.ears(o, 0.15, 0.45, 0.1, 0.085); f.archhood(s, 1.95, 17.24, 0.46, False)
    for s in (0.42, 3.9, 7.2, L - 7.2, L - 3.9, L - 0.42): hallpil(f, s, 0.72 if 1 < s < L - 1 else 0.8, 13.9, y1)
    c = L / 2; o = f.cut(c, WAY, 14.28, WAYS, 'round', WAYR, 0.4, WHITE, floor=False); f.casing(o, 0.12, WHITE, 0.2); f.arched(c - 2.62, c + 2.62, 13.9, y1, 0.12, o)      # (the middle door stands open, wider than it is)
    for s in (c - 2.44, c + 2.44): f.box('plaster', s - 0.18, s + 0.18, 0.12, 0.26, 13.9, y1, WHITE, 'b')
    A = [(c + x, y1 + 0.3 + y) for x, y in arc(5.5, 0.8, 'seg')]
    f.plate([(c - 2.75, y1 + 0.28), (c + 2.75, y1 + 0.28), *A[::-1]], 0.3, WHITE)
    for (a, ya), (b, yb) in zip(A, A[1:]): f.slope('plaster', a, ya, b, yb, 0.14, 0.5, WHITE); f.slope('plaster', a, ya + 0.14, b, yb + 0.14, 0.05, 0.56, COPPER, -0.4)
    f.shell(c, y1 + 0.55, 0.3, 0.3); f.plinth(0.5, STONE, 0.1); f.crown(0, L, y=y1, ends=0.42, eave=HALL + 0.02); f.done(ends='lr')
    for s in (3.2, L - 3.2): f.pipe(s, 13.45, HALL - 0.35, PIPE, 0.07, 0.18)
    rail(k, 'garden', (HA - 0.2, HHB - 0.15), (HA - 0.2, -HHB + 0.15), HALL + 0.1, 0.95, 2.8)
    for sg in (-1, 1):
        a, b = ((LA, LB), (LA, HHB)) if sg > 0 else ((LA, -HHB), (LA, -LB)); f = Pal(k, f2, a, b, HALL, 12.6, WHITE, yg=lambda s: 13.4, seed=64 + sg, lit=0.4); L = f.L
        for s in (L * 0.27, L * 0.73): f.win(s, 1.95, 14.55, 18.0, panes=(4, 5), frame=0xb9c4cc, case=0.0, sill=0xc9c2b6, depth=0.34, mull=0.06, curtain=False)
        for s in (0.22, L / 2, L - 0.22): f.box('plaster', s - 0.2, s + 0.2, 0, 0.12, 13.9, y1, WHITE, 'b'); f.box('plaster', s - 0.25, s + 0.25, 0, 0.17, y1 - 0.2, y1, WHITE, '')
        f.plinth(0.75, STONE, 0.12); f.crown(0, L, y=y1, ends=0.3, eave=HALL + 0.02); f.done(ends='')
        rail(k, 'garden', (LA - 0.2, sg * HHB), (LA - 0.2, sg * (LB - 0.3)), HALL + 0.1, 0.95, 2.6, 'none'); rail(k, 'garden', (LA - 0.2, sg * (HHB - 0.15)), (HA - 0.2, sg * (HHB - 0.15)), HALL + 0.1, 0.95, 2.6, 'start')
    k.box('concrete', BA - 0.1, LA + 0.1, -LB, LB, HALL - 0.1, HALL + 0.06, 0xcfcac0, 'bwns'); k.box('concrete', LA + 0.1, HA, -HHB, HHB, HALL - 0.1, HALL + 0.05, 0xcfcac0, 'bw')
    f = Pal(k, f2, (BA, LB), (BA, -LB), EAVE + 0.05, 18.7, RED, yg=lambda s: 19.1, seed=71); L = f.L; c = L / 2
    for s, w in ((1.35, 'w'), (4.05, 'w'), (7.3, 'w'), (10.55, 'd'), (c - 3.0, 'w')):
        for q in (s, L - s):
            if w == 'd': o = f.door(q, 1.12, HALL + 0.15, 21.35, col=0xb9c4cc, light=0.62, frame=FRAME, depth=0.26, case=0.15, cc=WHITE, cp=0.07)
            else: o = f.win(q, 1.12, 19.75, 21.35, panes=(2, 3), frame=FRAME, case=0.15, cc=WHITE, cp=0.07, sill=None, depth=0.26, mull=0.1); f.ears(o, 0.15, 0.3, 0.1, foot=True)
            if w != 'd': f.ears(o, 0.15, 0.3, 0.1, 0.075)
    f.porthole(c - 1.0, c + 1.0, 19.55, 21.75, 0.09, c, 20.62, 0.72); ring(f, c, 20.62, 0.7, 0.94, 0.16, WHITE); disc_glass(f, c, 20.62, 0.72)
    f.crown(0, L); f.done(ends='')
    for s in (6.0, 12.35, L - 12.35, L - 6.0): f.pipe(s, 19.2, FRZ + 0.55, PIPE, 0.07, 0.18)
    for sg in (-1, 1): rail(k, 'garden', (BA - 0.1, sg * 5.0), (BA - 0.1, sg * LB), EAVE + 0.1)
    # ---- the garden landing: a stone floor between balustrades, rounded steps
    k.box('slabs', HA, 3.45, -8.75, 8.75, 12.9, 14.28, STEP); A0, R0 = 4.95, 5.0
    for i in range(6):
        y = 14.28 - 0.148 * i; a1 = A0 + 0.34 * i; hb = R0 + 0.34 * i; q = 2.6; pts = [(3.45, -hb)]
        for j in range(9): t = math.pi / 2 * j / 8; pts.append((a1 - q + q * math.sin(t), -hb + q * (1 - math.cos(t))))
        pts += [(a, -b) for a, b in pts[::-1]]
        for j in range(1, len(pts) - 1): k.face('stone', [(*pts[0], y), (*pts[j], y), (*pts[j + 1], y)], dim(STEP, 1.04), (0, 0, 1))
        for p, q2 in zip(pts, pts[1:]): k.face('stone', [(*p, y - 0.148 - (0.4 if i == 5 else 0)), (*q2, y - 0.148 - (0.4 if i == 5 else 0)), (*q2, y), (*p, y)], dim(STEP, 0.92), (q2[1] - p[1], p[0] - q2[0], 0))
    for sg in (-1, 1): rail(k, 'garden', (0.35, sg * 8.55), (3.25, sg * 8.55), 14.28, 0.92, 2.9); rail(k, 'garden', (3.25, sg * 8.55), (3.25, sg * 5.35), 14.28, 0.92, 3.0, 'end')


def hallpil(f, s, w, y0, y1):
    f.box('plaster', s - w / 2 - 0.05, s + w / 2 + 0.05, 0, 0.24, y0, y0 + 0.95, WHITE, 'b'); f.box('plaster', s - w / 2, s + w / 2, 0, 0.18, y0 + 0.95, y1 - 0.3, WHITE, 'bt')
    f.box('plaster', s - w / 2 - 0.04, s + w / 2 + 0.04, 0, 0.22, y1 - 0.34, y1 - 0.28, WHITE2, ''); f.box('plaster', s - w / 2 - 0.09, s + w / 2 + 0.09, 0, 0.28, y1 - 0.12, y1, WHITE, ''); f.box('plaster', s - w / 2, s + w / 2, 0, 0.18, y1 - 0.28, y1 - 0.12, WHITE, 'bt')


def ring(f, s, y, r0, r1, p, col, n=20):
    """A round moulding on a front."""
    N = f.dirs()[0]; g = lambda r, t: (s + r * math.cos(t), y + r * math.sin(t))
    for i in range(n):
        t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; a, b, c, d = g(r0, t0), g(r0, t1), g(r1, t1), g(r1, t0); m = (t0 + t1) / 2; v = (math.cos(m) * f.d[0], math.cos(m) * f.d[1], math.sin(m))
        f.quad('plaster', [(a[0], p, a[1]), (b[0], p, b[1]), (c[0], p, c[1]), (d[0], p, d[1])], col, N)
        f.quad('plaster', [(d[0], 0, d[1]), (c[0], 0, c[1]), (c[0], p, c[1]), (d[0], p, d[1])], col, v); f.quad('plaster', [(a[0], 0.02, a[1]), (b[0], 0.02, b[1]), (b[0], p, b[1]), (a[0], p, a[1])], dim(col, 0.9), tuple(-q for q in v))


def disc_glass(f, s, y, r, o=0.07, n=20):
    N = f.dirs()[0]; g = lambda t: (s + r * math.cos(t), o, y + r * math.sin(t))
    for i in range(n): f.quad('glass', [(s, o, y), g(2 * math.pi * i / n), g(2 * math.pi * (i + 1) / n)], SLATE, N)
    with on(f, f.fine):
        for i in range(4):
            t = math.pi * i / 4; a, b = (s - r * math.cos(t), y - r * math.sin(t)), (s + r * math.cos(t), y + r * math.sin(t)); A, B = f.P(a[0], o + 0.03, a[1]), f.P(b[0], o + 0.03, b[1]); f.k.bar('plaster', A, B, 0.04, 0.04, 0xe9e6de)
        ring(f, s, y, 0.3, 0.35, o + 0.05, 0xe9e6de, 12)


def porchdoor(f, s, w, y0, y1):
    """A door under the porch: a bowed head with wrought scrolls, two leaves glazed 3 by 6, panels at their foot."""
    o = f.cut(s, w, y0, y1, 'seg', 0.34, 0.42); D = 0.42; blue = 0x8b9caa; hy = y1 - 0.78; H = hy - y0
    f.pane(o, o['s0'], o['s1'], y0, y1, D, 0x4a525c, 'glass'); f.casing(o, 0.12, blue, 0.05)
    with on(f, f.fine):
        lw = w / 2
        for i in (0, 1):
            a, b = o['s0'] + lw * i + 0.02, o['s0'] + lw * (i + 1) - 0.02; g = -D + 0.07
            f.box('wood', a, b, -D, g, y0 + 0.02, y0 + 0.78, blue, 'b'); f.box('wood', a + 0.12, b - 0.12, g, g + 0.03, y0 + 0.16, y0 + 0.64, mixed(blue, 0xffffff, 0.12), '')
            for q in (a, b - 0.1): f.box('wood', q, q + 0.1, -D, g, y0 + 0.78, hy, blue, 'tb')
            f.box('wood', a, b, -D, g, hy - 0.1, hy, blue, '')
            for j in (1, 2): q = a + 0.1 + (b - a - 0.2) * j / 3; f.box('wood', q - 0.014, q + 0.014, -D, g - 0.02, y0 + 0.78, hy - 0.1, blue, 'tb')
            for j in range(1, 6): q = y0 + 0.78 + (H - 0.88) * j / 6; f.box('wood', a + 0.1, b - 0.1, -D, g - 0.02, q - 0.012, q + 0.012, blue, 'lr')
        f.box('wood', o['s0'], o['s1'], -D, -D + 0.12, hy, hy + 0.09, blue, '')
        for i in range(5):                                                  # (the scrolls)
            c = f.P(s + (i - 2) * w * 0.19, -D + 0.05, hy + 0.36 + (0.06 if i in (1, 3) else 0.12 if i == 2 else 0)); r = 0.14 if i != 2 else 0.19
            f.k.tube('metal', [(c[0] + f.d[0] * r * math.cos(t) * (1 - t / 11), c[1] + f.d[1] * r * math.cos(t) * (1 - t / 11), c[2] + r * math.sin(t) * (1 - t / 11)) for t in [q * 0.75 for q in range(11)]], 0.016, 0x33383e, 4)


def statue(k, a, b, y, col=WHITE):
    """A small stone figure on its block."""
    k.lathe('plaster', a, b, [(0.36, y), (0.3, y + 0.12), (0.2, y + 0.24), (0.26, y + 0.46), (0.24, y + 0.72), (0.3, y + 0.98), (0.12, y + 1.12), (0.1, y + 1.18), (0.17, y + 1.32), (0.15, y + 1.46), (0.0, y + 1.54)], col, 8)
    for sg in (-1, 1): k.tube('plaster', [(a, b + sg * 0.24, y + 0.96), (a, b + sg * 0.42, y + 0.78), (a - 0.05, b + sg * 0.36, y + 0.55)], 0.075, col, 5)


# ---------------------------------------------------------------- the gatehouses
def gate(side, sg, narrow, wide, eave, r1, r2, chims, dorms, porch):
    """Two hipped bodies in one: `narrow` (a0, a1, b0, b1) along the outer side, `wide` across to the lawn; b counted outwards from
    the axis (positive), sg the side of it."""
    k, f2 = kit('gate' + side), kit('gate_fine'); B = lambda b: sg * b; na0, na1, nb0, nb1 = narrow; wa0, wa1, wb0, wb1 = wide; T = eave - 0.35; BELT = 13.55
    def wall(a, b, wins, g, pil='lr', low=()):
        """a, b: its ends (a, |b|), given as if it stood on the south side; turned round on the north."""
        P, Q = (a[0], B(a[1])), (b[0], B(b[1])); flip = sg < 0
        if flip: P, Q = Q, P
        f = Pal(k, f2, P, Q, eave, 9.4 if g < 12.5 else 12.6, RED, yg=lambda s: g, seed=int(abs(a[0] * 7 + a[1] * 3)) + 80); L = f.L; at = (lambda s: L - s) if flip else (lambda s: s)
        for s, kind in wins:
            s = at(s)
            if kind == 'door': o = f.door(s, 1.15, 13.42, 15.9, col=0xe9e3d6, leaves=1, light=0.0, frame=WHITE, depth=0.25, case=0.16, cc=WHITE, cp=0.07)
            elif kind == 'blind': o = f.cut(s, 1.2, 14.75, 16.85, depth=0.08); f.pane(o, o['s0'], o['s1'], 14.75, 16.85, 0.08, RED2, 'plaster'); f.casing(o, 0.16, WHITE, 0.06, bottom=True)
            else: o = f.win(s, 1.2, 14.75, 16.85, panes=(2, 4), frame=FRAME, case=0.17, cc=WHITE, cp=0.07, sill=0xc9c2b6, depth=0.26, mull=0.09)
            f.ears(o, 0.17 if kind == 'win' else 0.16, 0.42, 0.12, 0.08); f.box('plaster', s - 0.13, s + 0.13, 0, 0.13, 16.95, 17.35, WHITE, '')
        for s in low: s = at(s); f.win(s, 0.6, 12.15, 12.65, panes=(2, 1), frame=0x5b5f64, sill=None, depth=0.25, mull=0.03, curtain=False)
        for e in pil:
            e = {'l': 'r', 'r': 'l'}[e] if flip else e; q0, q1 = (0.02, 0.72) if e == 'l' else (L - 0.72, L - 0.02)
            f.box('plaster', q0, q1, 0, 0.14, 13.4 if g < 12.5 else g, T - 0.35, WHITE, 'b'); f.box('plaster', q0 - 0.05, q1 + 0.05, 0, 0.2, 13.4 if g < 12.5 else g, 14.0, WHITE, ''); f.box('plaster', q0 - 0.08, q1 + 0.08, 0, 0.24, T - 0.37, T - 0.2, WHITE, ''); f.box('plaster', q0 - 0.03, q1 + 0.03, 0, 0.17, T - 0.55, T - 0.48, WHITE2, '')
            m = (q0 + q1) / 2; f.pipe(m + (0.55 if e == 'l' else -0.55), g + 0.05, T + 0.2, PIPE, 0.07, 0.16)
        if g < 12.5: f.box('plaster', 0, L, 0, 0.07, 13.1, 13.32, RED2, '')
        else: f.plinth(0.3, STONE, 0.1)
        f.box('plaster', -0.05, L + 0.05, 0, 0.1, T - 0.22, T, WHITE, ''); f.cornice(-0.3, L + 0.3, T - 0.02, WHITE, 0.33, 0.34); f.done(ends='')
        N = f.dirs()[0]; f.quad('plaster', [(-0.4, 0.4, eave - 0.04), (L + 0.4, 0.4, eave - 0.04), (L + 0.4, 0.4, eave + 0.03), (-0.4, 0.4, eave + 0.03)], COPPER2, N)
        return f
    # (as on the south side: the lawn side looks north, the outer side south, the front west)
    nl, wl = na1 - na0, wa1 - wa0
    wall((wa1, wb0), (wa0, wb0), [(wl * (i + 0.5) / 4 + (0.25 if i < 2 else -0.25) * (1 if i in (0, 3) else 0), 'win') for i in range(4)], 13.3)
    wall((wa0, wb0), (wa0, nb0), [(1.35, 'win'), (nb0 - wb0 - 0.95, 'win')], 11.1, 'l')
    wall((na0, nb0), (na0, nb1), [((nb1 - nb0) * 0.29, 'win'), ((nb1 - nb0) * 0.71, 'win')], 10.7)
    wall((wa0, nb0), (na0, nb0), [], 11.1, 'r')
    wall((na0, nb1), (na1, nb1), [(nl * q, 'win') for q in (0.2, 0.4, 0.62, 0.82)], 11.5, low=(nl * 0.5, nl * 0.72))
    wall((na1, nb1), (na1, nb0), [((nb1 - nb0) * 0.29, 'win'), ((nb1 - nb0) * 0.71, 'win')], 13.35)
    wall((na1, nb0), (wa1, nb0), [((na1 - wa1) * 0.45, 'win')], 13.35, 'l')
    wall((wa1, nb0), (wa1, wb0), [((nb0 - wb0) * 0.38, 'blind')], 13.35, 'r')
    q = lambda b0, b1: sorted((B(b0), B(b1))); e = 0.4
    hip(k, wa0 - e, wa1 + e, *q(wb0 - e, wb1 + e), eave, r1, 'a', seed=90); hip(k, na0 - e, na1 + e, *q(nb0 - e, nb1 + e), eave, r2, 'a', seed=95)
    for a, b, y in chims: chimney(k, a, B(b), eave + 0.6, y, 0.85, 1.05 if y > 22 else 0.7)
    for a, b in dorms: eyebrow(k, f2, a, B(b), eave + (b - (wb0 - e)) * (r1 - eave) / ((wb1 - wb0) / 2 + e) - 0.25, (0, -sg), (r1 - eave) / ((wb1 - wb0) / 2 + e), 0.52)
    # the small roof over its door in the corner
    a0, a1 = porch; k.box('plaster', a0, a1, *q(nb0 - 1.7, nb0), 13.0, 15.9, RED); sheet(k, [(a1 + 0.2, B(nb0 - 1.9), 15.9), (a1 + 0.2, B(nb0), 15.9), (a0, B(nb0), 16.75), (a0, B(nb0 - 1.9), 16.75)], seed=97)
    k.box('slabs', a0, a1 + 0.9, *q(nb0 - 1.9, nb0), 12.9, 13.6, STEP)


# ---------------------------------------------------------------- the forecourt: a middle terrace before a curved wall, stairs in it and at both its ends
BACK = 5.3                                                               # how far behind the walls' faces the garden's level is laid anew
WALK = 3.4                                                               # the gravel walk's width behind the wall's face
COURT = {'n': dict(sg=-1, ai=-17.9, ao=-20.85, top=13.42, rail=1.22, floor=11.05, up=13.32, b0=23.0, b1=50.2, nc=36.2, nw=3.0, nd=1.45, mid=(34.92, 37.32), si=(23.4, 28.2), so=(45.1, 49.9), end=54.9, a0=-24.95, g=9.85),
         's': dict(sg=1, ai=-18.7, ao=-21.2, top=13.36, rail=1.2, floor=11.08, up=13.26, b0=23.5, b1=51.6, nc=38.3, nw=3.0, nd=1.5, mid=(36.95, 39.35), si=(24.4, 29.0), so=(47.1, 51.3), end=54.6, a0=-24.75, g=10.13)}


def level(C, b):
    """The height of the way along the wall at |b|: garden level at its ends, stairs, the middle terrace."""
    (i0, i1), (o0, o1) = C['si'], C['so']; u, f = C['up'], C['floor']
    if b <= i0 or b >= o1: return u
    if b < i1: return u + (f - u) * (b - i0) / (i1 - i0)
    if b > o0: return f + (u - f) * (b - o0) / (o1 - o0)
    return f


def niche(C, b):
    """How far the wall bows back at |b|."""
    d = abs(b - C['nc']); w, h = C['nw'], C['nd']
    if d >= w: return 0.0
    R = (w * w + h * h) / (2 * h); return math.sqrt(R * R - d * d) - (R - h)


def court(side):
    C = COURT[side]; sg = C['sg']; k, f2 = kit('court' + side), kit('court_fine'); B = lambda b: sg * b; ai, ao, fl = C['ai'], C['ao'], C['floor']; W = 0.45
    # ---- the curved wall: cream between white strips, white panels, the cornice, the balustrade on it
    def straight(b0, b1, cells):
        P, Q = (ai, B(b0)), (ai, B(b1)); flip = sg < 0
        if flip: P, Q = Q, P
        f = Pal(k, f2, P, Q, C['top'], fl - 0.5, CREAM, yg=lambda s: level(C, b0 + (s if not flip else (b1 - b0) - s)), seed=int(b0)); L = f.L
        n = max(1, round(L / 4.3)); w = L / n
        for i in range(n):
            m = w * (i + 0.5); f.box('plaster', m - 1.08, m + 1.08, 0, 0.05, fl - 0.4, C['top'] - 0.42, WHITE, 'b'); f.box('plaster', m - 0.94, m + 0.94, 0.05, 0.075, fl + 0.3, C['top'] - 0.56, WHITE2, '')
            for q0, q1 in ((m - w / 2 + 0.3, m - 1.56), (m - 1.28, m - 1.09), (m + 1.09, m + 1.28), (m + 1.56, m + w / 2 - 0.3)): f.zone(fl + 0.17, C['top'] - 0.33, CREAM, s0=q0, s1=q1)
            for q in (m - w / 2 + 0.16, m - 1.42, m + 1.42, m + w / 2 - 0.16): f.box('plaster', q - 0.13, q + 0.13, 0, 0.09, fl - 0.4, C['top'] - 0.3, WHITE, 'b')
        f.box('plaster', 0, L, 0, 0.1, fl - 0.4, fl + 0.16, dim(STONE, 1.05), 'b')
        f.mould(0, L, C['top'] - 0.32, [(0, 0), (0.1, 0.03), (0.12, 0.12), (0.24, 0.2), (0.24, 0.27), (0, 0.28)], WHITE); f.box('plaster', 0, L, -W - 0.1, 0.27, C['top'] - 0.05, C['top'], FLASH, 'b'); f.done(ends='lr', cap=False, rows=(fl + 0.17, fl + 0.6, C['top'] - 0.75, C['top'] - 0.33))
        return f
    straight(C['b0'], C['nc'] - C['nw'], None); straight(C['nc'] + C['nw'], C['b1'], None)
    n = 14; pts = [(ai + niche(C, C['nc'] - C['nw'] + 2 * C['nw'] * i / n), B(C['nc'] - C['nw'] + 2 * C['nw'] * i / n)) for i in range(n + 1)]
    for i, ((a0, b0), (a1, b1)) in enumerate(zip(pts, pts[1:])):
        P, Q = ((a0, b0), (a1, b1)) if sg > 0 else ((a1, b1), (a0, b0)); f = Pal(k, f2, P, Q, C['top'], fl - 0.5, CREAM, yg=lambda s: fl, seed=i); L = f.L
        if i in (2, 3, 4, 9, 10, 11): f.box('plaster', 0, L, 0, 0.05, fl + 0.25, C['top'] - 0.42, WHITE, '')
        if i in (0, 5, 8, 13): f.box('plaster', 0.06, L - 0.06, 0, 0.09, fl - 0.4, C['top'] - 0.3, WHITE, 'b')
        f.box('plaster', 0, L, 0, 0.1, fl - 0.4, fl + 0.16, dim(STONE, 1.05), 'b'); f.mould(-0.02, L + 0.02, C['top'] - 0.32, [(0, 0), (0.1, 0.03), (0.12, 0.12), (0.24, 0.2), (0.24, 0.27), (0, 0.28)], WHITE, ends=False)
        f.box('plaster', -0.03, L + 0.03, -W - 0.1, 0.27, C['top'] - 0.05, C['top'], FLASH, 'b'); f.done(ends='', cap=False, rows=(fl + 0.17, fl + 0.6, C['top'] - 0.75, C['top'] - 0.33))
    # the lion's mask at the niche's back, its bronze bowl
    a, b = ai + C['nd'] - 0.02, B(C['nc'])
    k.lathe('stone', a - 0.18, b, [(0.0, fl), (0.0, fl + 0.02)], STONE, 8); k.lathe('metal', a - 0.3, b, [(0.12, fl + 0.62), (0.3, fl + 0.7), (0.52, fl + 0.92), (0.58, fl + 1.0), (0.5, fl + 0.98), (0.3, fl + 0.86), (0.0, fl + 0.84)], 0x4a463f, 12, cap=False); k.lathe('stone', a - 0.24, b, [(0.24, fl), (0.18, fl + 0.12), (0.12, fl + 0.4), (0.2, fl + 0.64)], 0x8f8a80, 8)
    for r, h, d in ((0.3, 1.62, 0.1), (0.2, 1.62, 0.2), (0.1, 1.55, 0.3)): k.lathe('plaster', a - 0.05, b, [(0.0, fl + h - r * 1.1), (r * 0.8, fl + h - r * 0.7), (r, fl + h), (r * 0.8, fl + h + r * 0.75), (0.0, fl + h + r * 1.1)], 0x9a9184, 9)
    # ---- the balustrade along it
    line = [(ai + W / 2 - 0.2, C['b0'] + 0.2), (ai + W / 2 - 0.2, C['nc'] - C['nw'])]
    rail(k, 'court' + side, (line[0][0], B(line[0][1])), (line[1][0], B(line[1][1])), C['top'], C['rail'], 3.0); rail(k, 'court' + side, (line[0][0], B(C['nc'] + C['nw'])), (line[0][0], B(C['b1'] - 0.2)), C['top'], C['rail'], 3.0)
    m = 7
    for i in range(m):
        q0, q1 = (C['nc'] - C['nw'] + 2 * C['nw'] * j / m for j in (i, i + 1)); rail(k, 'court' + side, (line[0][0] + niche(C, q0), B(q0)), (line[0][0] + niche(C, q1), B(q1)), C['top'], C['rail'], 9.0, 'end' if i in (1, 4) else 'none')
    # ---- the outer wall: red under a stone coping that follows the stairs, open where the steps come up from the forecourt
    top = lambda b: level(C, b) + 0.3; bs = sorted({HB + 0.02, *C['si'], *C['so'], *C['mid'], C['end']}); T = 0.42
    for b0, b1 in zip(bs, bs[1:]):
        if b0 >= C['mid'][0] - 1e-6 and b1 <= C['mid'][1] + 1e-6: continue
        n = max(1, round((b1 - b0) / 3))
        for i in range(n):
            q0, q1 = b0 + (b1 - b0) * i / n, b0 + (b1 - b0) * (i + 1) / n; y0, y1 = top(q0 + 1e-4), top(q1 - 1e-4); lo = 10.2
            k.face('plaster', [(ao - T / 2, B(q0), lo), (ao - T / 2, B(q1), lo), (ao - T / 2, B(q1), y1), (ao - T / 2, B(q0), y0)], lambda u, v, y: dim(RED, 0.82) if y < 10.5 else RED, (-1, 0, 0))
            k.face('plaster', [(ao + T / 2, B(q0), lo), (ao + T / 2, B(q1), lo), (ao + T / 2, B(q1), y1), (ao + T / 2, B(q0), y0)], RED, (1, 0, 0))
        k.bar('slabs', (ao, B(b0), top(b0 + 1e-4) + 0.05), (ao, B(b1), top(b1 - 1e-4) + 0.05), T + 0.16, 0.13, COPING)
    for b in C['mid']: k.box('plaster', ao - T / 2, ao + T / 2, B(b) - 0.01, B(b) + 0.01, 10.2, top(b), RED)
    # ---- the floors and stairs
    def stairs(b0, b1, y0, y1, a0, a1):
        n = max(2, round(abs(y1 - y0) / 0.155))
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; q0, q1 = b0 + (b1 - b0) * t0, b0 + (b1 - b0) * t1; y = y0 + (y1 - y0) * (t1 if y1 > y0 else t0) ; r = y - abs(y1 - y0) / n
            k.face('stone', [(a0, B(q0), y), (a1, B(q0), y), (a1, B(q1), y), (a0, B(q1), y)], dim(STEP, 1.03 - 0.05 * (i % 2)), (0, 0, 1)); e = q0 if y1 > y0 else q1
            k.face('stone', [(a0, B(e), r - 0.02), (a1, B(e), r - 0.02), (a1, B(e), y), (a0, B(e), y)], dim(STEP, 0.84), (0, B(-1 if y1 > y0 else 1), 0))
    x0, x1 = ao + T / 2 - 0.02, ai + 0.05
    stairs(C['si'][0], C['si'][1], C['up'], fl, x0, x1); stairs(C['so'][0], C['so'][1], fl, C['up'], x0, x1)
    n = 14; q = [C['si'][1] + (C['so'][0] - C['si'][1]) * i / n for i in range(n + 1)]; q = sorted({*q, *[C['nc'] - C['nw'] + 2 * C['nw'] * i / 14 for i in range(15)]})
    for b0, b1 in zip(q, q[1:]): k.face('grit', [(x0, B(b0), fl), (x1 + niche(C, b0), B(b0), fl), (x1 + niche(C, b1), B(b1), fl), (x0, B(b1), fl)], GRIT, (0, 0, 1))
    # the gravel walk behind the balustrade, up on the garden's level (the map's own ground is taken down under it)
    q = sorted({C['b0'] - 0.6, C['b1'] + 0.4, *[C['b0'] + (C['b1'] - C['b0']) * i / 8 for i in range(1, 8)], *[C['nc'] - C['nw'] + 2 * C['nw'] * i / 14 for i in range(15)]})
    for b0, b1 in zip(q, q[1:]):
        e0, e1 = (ai + niche(C, b) + (W - 0.05 if C['b0'] <= b <= C['b1'] else 0.0) for b in (b0, b1)); k.face('grit', [(e0, B(b0), C['up']), (ai + WALK, B(b0), C['up']), (ai + WALK, B(b1), C['up']), (e1, B(b1), C['up'])], GRIT, (0, 0, 1))
        for p0, p1 in ((e0, e1),): k.face('plaster', [(p0, B(b0), C['up'] - 0.05), (p1, B(b1), C['up'] - 0.05), (p1, B(b1), C['top']), (p0, B(b0), C['top'])], WHITE2, (1, 0, 0))
    for b0, b1, a1 in ((HB, C['b0'] - 0.6, ai + BACK), (C['b1'] + 0.4, C['end'] + 0.02, ai + BACK), (C['b0'] - 0.6, 28.7, None), (50.1, C['b1'] + 0.4, None)):       # (and its ends, to the houses)
        for i in range(2): q0, q1 = b0 + (b1 - b0) * i / 2, b0 + (b1 - b0) * (i + 1) / 2; k.face('grit', [(x0 if a1 else ai + WALK, B(q0), C['up']), (a1 or ai + BACK, B(q0), C['up']), (a1 or ai + BACK, B(q1), C['up']), (x0 if a1 else ai + WALK, B(q1), C['up'])], GRIT, (0, 0, 1))
    k.face('slabs', [(x0 - 1.4, B(C['mid'][0]), fl + 0.005), (x0, B(C['mid'][0]), fl + 0.005), (x0, B(C['mid'][1]), fl + 0.005), (x0 - 1.4, B(C['mid'][1]), fl + 0.005)], STEP, (0, 0, 1))
    a0, a1 = C['a0'], ao - 1.2; n = 8; ya = C['g']
    for i in range(n):
        q0, q1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n; y = ya + (fl - ya) * (i + 1) / n
        k.box('stone', q0, q1 + (0.4 if i == n - 1 else 0), *sorted((B(C['mid'][0]), B(C['mid'][1]))), ya - 0.4, y, dim(STEP, 1.03 - 0.05 * (i % 2)), 'be')
    for b, o in ((C['mid'][0] - 0.24, -1), (C['mid'][1] + 0.24, 1)):                                      # (their low side walls)
        A = [(a0 - 0.75, ya + 0.12), (a0 - 0.1, ya + 0.24), (ao - 1.0, fl + 0.3), (ao, fl + 0.3)]
        for (p, y0), (q, y1) in zip(A, A[1:]):
            for e in (-0.2, 0.2): k.face('plaster', [(p, B(b + e), ya - 0.4), (q, B(b + e), ya - 0.4), (q, B(b + e), y1), (p, B(b + e), y0)], RED, (0, B(e), 0))
            k.bar('slabs', (p, B(b), y0 + 0.05), (q, B(b), y1 + 0.05), 0.54, 0.13, COPING)
        k.face('plaster', [(A[0][0], B(b - 0.2), ya - 0.4), (A[0][0], B(b + 0.2), ya - 0.4), (A[0][0], B(b + 0.2), A[0][1]), (A[0][0], B(b - 0.2), A[0][1])], RED, (-1, 0, 0))
    # the low wall that falls from the palace's corner to the gravel
    b = HB + 0.2; A = [(-25.5, C['g'] + 0.18), (-24.9, C['g'] + 0.3), (FA + 0.05, 12.15)]
    for (p, y0), (q, y1) in zip(A, A[1:]):
        for e in (-0.22, 0.22): k.face('plaster', [(p, B(b + e), 9.4), (q, B(b + e), 9.4), (q, B(b + e), y1), (p, B(b + e), y0)], RED, (0, B(e), 0))
        k.bar('slabs', (p, B(b), y0 + 0.05), (q, B(b), y1 + 0.05), 0.58, 0.13, COPING)
    k.face('plaster', [(A[0][0], B(b - 0.22), 9.4), (A[0][0], B(b + 0.22), 9.4), (A[0][0], B(b + 0.22), A[0][1]), (A[0][0], B(b - 0.22), A[0][1])], RED, (-1, 0, 0))


GATES = {'n': [(-21.1, 1.95, 59.35, 64.55), (-18.3, -3.7, 54.9, 64.55)], 's': [(-22.5, 0.5, 59.6, 64.7), (-19.35, -5.25, 54.8, 64.7)]}


def ramp(side, sg, b, a0, a1, y0, y1):
    """The white balustrade that falls from a gatehouse's corner to the forecourt's gate, its urn."""
    k = kit('court' + side); k.bar('plaster', (a0, b, y0 - 0.45), (a1, b, y1 - 0.45), 0.36, 0.95, WHITE); rail(k, 'court' + side, (a0, b), (a1, b), y0, 1.05, 2.8, y1=y1); urn(k, a1, b, y1 + 1.13, 0.95)
    rail(k, 'court' + side, (-37.9, b), (-35.3, b), y1 + 0.05, 1.05, 2.6); k.box('plaster', -37.9, -35.3, b - 0.18, b + 0.18, y1 - 0.4, y1 + 0.1, WHITE)      # (and its short piece across the way)


# ---------------------------------------------------------------- what stands about (copies)
def things():
    k = K['bench'] = Kit(0, 3)                                            # white slats on black cast sides
    for sg in (-1, 1):
        v = sg * 0.78
        k.tube('metal', [(-0.3, v, 0.02), (-0.24, v, 0.2), (-0.2, v, 0.4), (0.1, v, 0.41), (0.24, v, 0.38), (0.3, v, 0.2), (0.24, v, 0.02)], 0.032, IRON, 5); k.tube('metal', [(-0.2, v, 0.4), (-0.3, v, 0.62), (-0.38, v, 0.86)], 0.03, IRON, 5)
        k.tube('metal', [(-0.26, v, 0.62), (0.0, v, 0.66), (0.2, v, 0.62), (0.22, v, 0.4)], 0.026, IRON, 5)
    for i in range(6): k.box('plaster', -0.18 + i * 0.072, -0.12 + i * 0.072, -0.95, 0.95, 0.42, 0.455, WHITE, '')
    for i in range(5): t = i / 4; a = -0.225 - 0.14 * t; k.box('plaster', a - 0.018, a + 0.018, -0.95, 0.95, 0.52 + 0.35 * t, 0.58 + 0.35 * t, WHITE, '')
    k = K['lamp'] = Kit(0, 4)                                             # a black cast post with four lanterns
    k.lathe('metal', 0, 0, [(0.24, 0), (0.24, 0.12), (0.16, 0.22), (0.13, 0.6), (0.15, 0.66), (0.07, 0.85), (0.055, 3.0), (0.08, 3.06), (0.05, 3.12), (0.045, 3.75)], IRON, 8)
    for i in range(5):
        if i < 4:
            t = math.pi / 2 * i; c, s = math.cos(t), math.sin(t); k.tube('metal', [(0, 0, 3.05), (c * 0.3, s * 0.3, 2.95), (c * 0.55, s * 0.55, 3.05), (c * 0.62, s * 0.62, 3.22)], 0.025, IRON, 5); u, v, y = c * 0.62, s * 0.62, 3.22
        else: u, v, y = 0, 0, 3.75
        k.lathe('metal', u, v, [(0.03, y), (0.09, y + 0.05)], IRON, 6, cap=False); k.lathe('lamp', u, v, [(0.09, y + 0.05), (0.145, y + 0.36)], 0xffe0ac, 6, cap=False); k.lathe('metal', u, v, [(0.17, y + 0.36), (0.08, y + 0.47), (0.03, y + 0.52), (0.0, y + 0.6)], IRON, 6)
    k = K['bin'] = Kit(0, 5); k.lathe('metal', 0, 0, [(0.2, 0.18), (0.24, 0.82), (0.2, 0.8), (0.0, 0.5)], IRON, 10, cap=False); k.lathe('metal', 0, 0, [(0.0, 1.06), (0.26, 1.06), (0.24, 1.1), (0.0, 1.12)], IRON, 10)
    for sg in (-1, 1): k.box('metal', -0.02, 0.02, sg * 0.27 - 0.02, sg * 0.27 + 0.02, 0, 1.08, IRON)
    k = K['banner'] = Kit(0, 6)                                           # the museum's tall red cloth in its iron frame
    for sg in (-1, 1): k.box('metal', -0.03, 0.03, sg * 0.62 - 0.03, sg * 0.62 + 0.03, 0, 3.9, IRON); k.box('metal', -0.4, 0.4, sg * 0.62 - 0.03, sg * 0.62 + 0.03, 0.02, 0.1, IRON)
    n = 9
    for i in range(n):
        y0, y1 = 0.55 + 3.3 * i / n, 0.55 + 3.3 * (i + 1) / n; w = lambda y: 0.05 * math.sin(y * 2.1); G = (0x9c4844, 0xa84b46, 0x7a4c46, 0x6b544c, 0x86766a, 0xa39a8c, 0xa8675c, 0xb04c47, 0xb04c47, 0xa84844)
        for j in range(4):                                                   # (a painting's blurred lights on the red cloth)
            v0, v1 = -0.58 + 0.29 * j, -0.29 + 0.29 * j; q = lambda v, h: mixed(G[h], 0x3e3634 if (h * 7 + round(v * 10)) % 5 < 2 else 0xd8c8b0, 0.22 if 2 <= h <= 6 and abs(v) < 0.5 else 0.0)
            k.face('sheet', [(w(y0), v0, y0), (w(y0), v1, y0), (w(y1), v1, y1), (w(y1), v0, y1)], lambda u, v, y: q(v, min(9, max(0, round((y - 0.55) / 3.3 * n)))), (1, 0, 0))
    k = K['tub'] = Kit(0, 7); k.box('wood', -0.31, 0.31, -0.31, 0.31, 0.08, 0.62, WHITE); k.box('stone', -0.25, 0.25, -0.25, 0.25, 0.6, 0.63, 0x5a4a3e)
    for u in (-0.29, 0.29):
        for v in (-0.29, 0.29): k.box('wood', u - 0.05, u + 0.05, v - 0.05, v + 0.05, 0, 0.7, WHITE); k.lathe('wood', u, v, [(0.03, 0.7), (0.055, 0.76), (0.0, 0.81)], WHITE, 6)
    for q in range(3):
        for sg in (-1, 1): k.box('wood', -0.24, 0.24, *sorted((sg * 0.31, sg * 0.33)), 0.14 + q * 0.16, 0.27 + q * 0.16, WHITE2, ''); k.box('wood', *sorted((sg * 0.31, sg * 0.33)), -0.24, 0.24, 0.14 + q * 0.16, 0.27 + q * 0.16, WHITE2, '')
    k = K['stem'] = Kit(0, 10); k.tube('wood', [(0, 0, 0), (0.02, 0.01, 1.1), (0, 0, 2.3)], 0.07, 0x6b584a, 6); k.lathe('concrete', 0, 0, [(0.62, 0.0), (0.5, 0.05), (0.0, 0.07)], 0x6d5a4c, 9)      # (a clipped lime's: its crown is the game's leaves)
    k = K['baluster'] = Kit(0, 8); H = 0.8                                # (H high; the game scales it to its run)
    k.lathe('plaster', 0, 0, [(0.075, 0), (0.075, 0.05), (0.05, 0.1), (0.1, 0.3), (0.085, 0.4), (0.04, 0.6), (0.07, 0.66), (0.07, 0.8)], WHITE, 6, cap=False)
    k = K['baluster_far'] = Kit(0, 9)
    for u0, u1, v0, v1 in ((-0.07, 0.07, 0, 0), (0, 0, -0.07, 0.07)):
        for o in (1, -1): k.face('plaster', [(u0, v0, 0), (u1, v1, 0), (u1 * 0.7, v1 * 0.7, H), (u0 * 0.7, v0 * 0.7, H)], dim(WHITE, 0.94), (o * abs(v1 - v0), o * abs(u1 - u0), 0))
    # (benches, bins and lamps where the map's survey has them)
    THINGS.update(bench=[(-0.1, b, 0) for b in (-45.5, -42.6, -38.8, -35.9, -32.5, 32.4, 36.0, 39.1, 42.3, 45.4)] + [(-35.7, b, 0) for b in (-17.4, -12.4, -8.6, 9.2, 13.1, 18.5)],
                  bin=[(-0.4, b, 0) for b in (37.2, 40.6)] + [(-35.8, b, 0) for b in (-15.4, -6.5, 6.7, 15.3)],
                  lamp=[(-38.5, -5.5, 0), (-39.1, 4.7, 0)], banner=[(-38.1, b, 0) for b in (-21.0, -15.0, 11.2, 16.4)],
                  tub=[(FA - 3.9, b, 0) for b in (-7.0, -8.6, 7.0, 8.6)] + [(1.4, sg * (13.2 + 1.9 * i), 1) for sg in (-1, 1) for i in range(5)],
                  stem=[(COURT[s]['ai'] + 2.65, COURT[s]['sg'] * (30.2 + 3.95 * i), 0) for s in COURT for i in range(6)])


def main():
    palace()
    gate('n', -1, *GATES['n'], 18.5, 21.35, 20.12, ((-14.5, 63.3, 21.4), (-14.5, 58.9, 22.3), (-8.2, 57.75, 22.2), (-6.0, 63.1, 21.9)), ((-13.2, 56.4), (-10.0, 56.4)), (-3.7, -2.2))
    gate('s', 1, *GATES['s'], 18.45, 21.27, 20.1, ((-16.0, 63.2, 21.4), (-16.0, 59.3, 22.0), (-9.4, 57.3, 22.2), (-7.5, 63.0, 21.9)), ((-14.3, 56.3), (-11.0, 56.3)), (-5.25, -3.6))
    court('n'); court('s'); ramp('n', -1, -64.4, -21.3, -29.2, 11.3, 9.9); ramp('s', 1, 64.5, -22.9, -30.0, 11.5, 10.25); things()
    big = ('palace', 'roofs', 'gaten', 'gates', 'courtn', 'courts')
    for n, k in K.items():
        if n in big: k.shade(1.5, 26, 0.5 if n == 'roofs' else 0.72, ground=9.9 if n in ('courtn', 'courts') else 13.3 if n == 'roofs' else 9.95)
        elif n.endswith('_fine'): k.shade(0.25, 10, 0.45)
        elif n != 'baluster_far': k.shade(0.6, 30, 0.7, ground=0.0)
    write('kadriorg', K)
    plan = dict(runs=RUNS, things={n: [[round(q, 2) for q in t] for t in v] for n, v in THINGS.items()}, court=COURT, walk=WALK, back=BACK, hb=HB, gates=GATES)
    with open(os.path.join(ROOT, 'src', 'world', 'tln', 'kadriplan.json'), 'w') as fh: fh.write(json.dumps(plan, separators=(',', ':')) + '\n')
    print(sum(r[6] for v in RUNS.values() for r in v), 'balusters')


main()
