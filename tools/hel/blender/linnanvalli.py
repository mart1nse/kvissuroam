"""The moat round Häme Castle: its stone banks, the fence along the street and seven bridges (27 Dec 2026; Martin, with a picture from the air: "around häme castle, there should
be water in the trench around it and bridges over it?").

Where the water lies, what is dug out for it and where the bridges run is tools/fin/castle-moat.py's (src/world/hml/moat.json, `BRIDGES` in vectors.json's decks); this is what
one sees of them. What is known, off his picture and the laser flight: a wall of rough pale granite blocks along the castle's side with grass on top of it, a lower edge of stone on the
other, a strip of steep grass and a rail on posts along the street; each bridge's line, width and height; the long wooden bridge in the west with its gate at the castle's end,
the arched stone bridge to the prison, the plain wooden footbridge beside it, pale low stone posts on the one in the south. What is guessed: the two bridges by the lake
(light, of timber), the arch under the one to the yard in the east, how the timber goes together.
    /tmp/bv/bin/python tools/hel/blender/linnanvalli.py"""
import json
import math
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import hel  # noqa: E402

hel.city('hml')
from shapely.geometry import LineString, Point, Polygon  # noqa: E402
from hel import Kit, M, ROOT, Site, dim  # noqa: E402

MOAT = json.load(open(os.path.join(ROOT, 'src/world/hml/moat.json'))); V = json.load(open(os.path.join(ROOT, 'public/data/hml/vectors.json')))
DECKS = {d['n']: d for d in V['decks'] if d.get('n')}; LEVEL, BED = MOAT['level'], MOAT['bed']; ring = Polygon(MOAT['ring'])
O, Y0 = (2247.0, 110.0), -18.0; S = Site('linnanvalli', O, Y0); R = random.Random(12)
PALE, WARM, GREY, BROWN, TIMBER, OLDWOOD, IRON = 0xb9b2a6, 0xb3a898, 0x9d978f, 0x968a7b, 0x8d7b67, 0x75685b, 0x3a3a40
PARTS = 6; near, fine = [[Kit(Y0, seed=i) for i in range(PARTS)] for _ in range(2)]          # (the ring in six pieces of cake, so what lies behind the camera is left out)
part_of = lambda x, z: int((math.atan2(z - O[1], x - O[0]) / (2 * math.pi) % 1) * PARTS) % PARTS
G = M.ground; uv = S.uv


# ---------------------------------------------------------------- the banks: stones laid dry, each its own grey, the wall leaning back from the water
E = MOAT['edge']; N = len(E); way = []
for x0, z0, x1, z1, _ in E:
    l = math.dist((x0, z0), (x1, z1)); n = (-(z1 - z0) / l, (x1 - x0) / l); m = ((x0 + x1) / 2, (z0 + z1) / 2)
    way.append(n)
DUG = Polygon([(e[0], e[1]) for e in E]); s_ = 1 if DUG.contains(Point((E[8][0] + E[8][2]) / 2 + way[8][0] * 0.1, (E[8][1] + E[8][3]) / 2 + way[8][1] * 0.1)) else -1
way = [(n[0] * s_, n[1] * s_) for n in way]                      # (towards the water)


def corner(i):                                                # the way in at an edge's first corner, as long as both its walls need it
    p, q = way[i - 1], way[i % N]; d = 1 + p[0] * q[0] + p[1] * q[1]
    return ((p[0] + q[0]) / d, (p[1] + q[1]) / d) if d > 0.35 else ((p[0] + q[0]) * 1.4, (p[1] + q[1]) * 1.4)


for i, (x0, z0, x1, z1, k) in enumerate(E):
    L = math.dist((x0, z0), (x1, z1))
    if k == 2 or (L < 4 and abs(L - 3.82) < 0.05 and z0 < -30): continue                   # (the two mouths to the lake)
    set_ = 0.9 if k == 0 else 0.5; n = way[i]; c0, c1 = corner(i), corner(i + 1); m = max(1, round(L / 1.3))

    def at(s, w, y):                                           # s along it 0 to 1, w m in towards the water
        c = (c0[0] + (c1[0] - c0[0]) * s, c0[1] + (c1[1] - c0[1]) * s); return (*uv((x0 + (x1 - x0) * s + c[0] * w, z0 + (z1 - z0) * s + c[1] * w)), y)
    ground = lambda s: max(LEVEL + 0.12, *(G(x0 + (x1 - x0) * s - n[0] * q, z0 + (z1 - z0) * s - n[1] * q) - (q - 0.15) * 0.25 for q in (0.15, 0.5, 0.9)))       # (as the ground is drawn it may bulge a little beside the cut: the stones stand over it)
    cut = [0.0] + [(j + R.uniform(-0.22, 0.22)) / m for j in range(1, m)] + [1.0]
    for s0, s1 in zip(cut, cut[1:]):
        t0, t1 = ground(s0), ground(s1); K = near[part_of(x0 + (x1 - x0) * s0, z0 + (z1 - z0) * s0)]
        rows = max(2, round((max(t0, t1) - LEVEL) / 0.62)); F = [-0.6, 0.0] + [(r + R.uniform(-0.12, 0.12)) / rows for r in range(1, rows)] + [1.0]; prev = None
        for r, (f0, f1) in enumerate(zip(F, F[1:])):
            y = lambda f, t: LEVEL + (t - LEVEL) * f if f >= 0 else LEVEL + (BED + 0.15 - LEVEL) * f / -0.6; w = lambda f: set_ * (1 - max(0, f)) + (0.12 if f < 0 else 0)
            bulge = R.uniform(-0.07, 0.07) if 0 < r < len(F) - 2 else 0.0
            tone = 0.62 if r == 0 else (0.8 if r == 1 else 1.0) * R.uniform(0.95, 1.05); col = dim(R.choice((PALE, PALE, WARM) if k == 0 else (GREY, WARM)), tone)
            K.face('stacked', [at(s0, w(f0) + (0 if r < 2 else bulge), y(f0, t0)), at(s1, w(f0) + (0 if r < 2 else bulge), y(f0, t1)), at(s1, w(f1), y(f1, t1)), at(s0, w(f1), y(f1, t0))], col, (n[0], n[1], 0.25))
        # (its top course: flat stones, a hand's breadth over the grass and out over it)
        h = R.uniform(0.07, 0.14); col = dim(PALE, R.uniform(0.9, 1.08)); b = -R.uniform(0.6, 0.85)
        K.face('granite', [at(s0, 0.05, t0 + h), at(s1, 0.05, t1 + h), at(s1, b, t1 + h - 0.02), at(s0, b, t0 + h - 0.02)], col, (0, 0, 1))
        K.face('rubble', [at(s0, 0.05, t0 - 0.12), at(s1, 0.05, t1 - 0.12), at(s1, 0.05, t1 + h), at(s0, 0.05, t0 + h)], dim(col, 0.9), (n[0], n[1], 0))
        K.face('rubble', [at(s0, b, t0 - 0.35), at(s1, b, t1 - 0.35), at(s1, b, t1 + h - 0.02), at(s0, b, t0 + h - 0.02)], dim(col, 0.9), (-n[0], -n[1], 0))
    for _ in range(int(L * (0.5 if k == 0 else 0.3))):         # (blocks that have come down to the water's edge)
        s = R.random(); r = R.uniform(0.16, 0.42); a = R.uniform(0, 6.3); x, z, y = at(s, set_ + r * 0.5, LEVEL); K = fine[part_of(x + O[0], z + O[1])]
        q = [(x + r * math.cos(a + e) * R.uniform(0.75, 1.1), z + r * math.sin(a + e) * R.uniform(0.75, 1.1)) for e in (0, 1.3, 2.5, 3.7, 5.0)]; h = r * R.uniform(0.3, 0.75); col = dim(R.choice((PALE, GREY, BROWN)), R.uniform(0.8, 1.0)); top = [(x + (p[0] - x) * 0.6, z + (p[1] - z) * 0.6) for p in q]
        K.face('granite', [(*p, y + h) for p in top[:4]], col, (0, 0, 1)); K.face('granite', [(*top[0], y + h), (*top[3], y + h), (*top[4], y + h)], col, (0, 0, 1))
        for j in range(5): e = (j + 1) % 5; K.face('granite', [(*q[j], y - 0.4), (*q[e], y - 0.4), (*top[e], y + h), (*top[j], y + h)], dim(col, 0.85), (q[j][0] + q[e][0] - 2 * x, q[j][1] + q[e][1] - 2 * z, 0.3))


# ---------------------------------------------------------------- the bridges
class Bridge:
    """One of them in its own measure: s metres along its deck, o across it, y the map's height."""

    def __init__(self, name):
        d = DECKS[name]; self.pts = [(p[0], p[1]) for p in d['pts']]; self.y = [(p[2] + p[3]) / 2 for p in d['pts']]; self.hw = d['hw']; self.line = LineString(self.pts); self.L = self.line.length
        a, b = self.pts[0], self.pts[-1]; self.d = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L); self.n = (-self.d[1], self.d[0]); i = part_of(*self.line.interpolate(0.5, normalized=True).coords[0]); self.k, self.f = near[i], fine[i]
        on = self.line.intersection(DUG); self.s0, self.s1 = sorted(self.line.project(Point(p)) for p in (on.coords[0], on.coords[-1])) if on.geom_type == 'LineString' else self.legs(on)

    def legs(self, on): q = max(on.geoms, key=lambda g: g.length); return sorted(self.line.project(Point(p)) for p in (q.coords[0], q.coords[-1]))
    def xz(self, s, o): return self.pts[0][0] + self.d[0] * s + self.n[0] * o, self.pts[0][1] + self.d[1] * s + self.n[1] * o
    def P(self, s, o, y): return (*uv(self.xz(s, o)), y)
    def D(self, a, b, c): return (self.d[0] * a + self.n[0] * b, self.d[1] * a + self.n[1] * b, c)
    def top(self, s): t = max(0, min(1, s / self.L)) * (len(self.y) - 1); i = min(int(t), len(self.y) - 2); return self.y[i] + (self.y[i + 1] - self.y[i]) * (t - i)
    def low(self, s, o): return min(G(*self.xz(s, o)), self.top(s) - 0.1) - 0.5

    def block(self, part, s0, s1, o0, o1, y0, y1, col, skip='', k=None):          # y0, y1: heights at s0 and s1 (a figure: over the deck's top there)
        k = k or self.k; Y = lambda s, y: self.top(s) + y; q = {}
        for g, s, ss in ((-1, s0, 'a'), (1, s1, 'z')):
            if ss not in skip: k.face(part, [self.P(s, o0, Y(s, y0)), self.P(s, o1, Y(s, y0)), self.P(s, o1, Y(s, y1)), self.P(s, o0, Y(s, y1))], col, self.D(g, 0, 0))
        for g, o, ss in ((-1, o0, 'l'), (1, o1, 'r')):
            if ss not in skip: k.face(part, [self.P(s0, o, Y(s0, y0)), self.P(s1, o, Y(s1, y0)), self.P(s1, o, Y(s1, y1)), self.P(s0, o, Y(s0, y1))], col, self.D(0, g, 0))
        for g, y, ss in ((-1, y0, 'b'), (1, y1, 't')):
            if ss not in skip: k.face(part, [self.P(s0, o0, Y(s0, y)), self.P(s1, o0, Y(s1, y)), self.P(s1, o1, Y(s1, y)), self.P(s0, o1, Y(s0, y))], col, (0, 0, g))

    def post(self, part, s, o, a, y0, y1, col, k=None): self.block(part, s - a / 2, s + a / 2, o - a / 2, o + a / 2, y0, y1, col, 'b', k)

    # ---- of stone: one arch from bank to bank, the road on it between two low walls
    def stone(self, col, wall=0.62, thick=0.3, part='stacked', road='cobbles', lean=0.0):
        hw, a0, a1 = self.hw, self.s0 + 0.15, self.s1 - 0.15; m, a = (a0 + a1) / 2, (a1 - a0) / 2; spring = LEVEL + 0.15; rise = min(self.top(s) for s in (m - a * 0.4, m, m + a * 0.4)) - 0.42 - spring; n = 12; F = lambda s: spring + rise * math.sqrt(max(0, 1 - ((s - m) / a) ** 2))
        T = [m - a * math.cos(math.pi * i / n) for i in range(n + 1)]
        for e in (-1, 1):
            o = hw * e; out = self.D(0, e, 0)
            for i, (s, t) in enumerate(zip(T, T[1:])):
                self.k.face(part, [self.P(s, o, F(s)), self.P(t, o, F(t)), self.P(t, o, self.top(t)), self.P(s, o, self.top(s))], dim(col, R.uniform(0.94, 1.03)), out)
                r = lambda q: F(q) + 0.34                      # (the arch's own stones, a finger before the wall)
                c = dim(PALE, R.uniform(0.9, 1.08)); g = 0.06 * (t - s); self.k.face('ashlar', [self.P(s + g, o * 1.02, F(s + g)), self.P(t - g, o * 1.02, F(t - g)), self.P(t - g + (t - g - m) * 0.09, o * 1.02, min(r(t - g), self.top(t) - 0.03)), self.P(s + g + (s + g - m) * 0.09, o * 1.02, min(r(s + g), self.top(s) - 0.03))], c, out)
            for s, t in ((0, a0), (a1, self.L)):               # (from the arch to the bridge's end, down into the bank)
                q = max(2, round((t - s) / 1.6))
                for i in range(q):
                    u, w = s + (t - s) * i / q, s + (t - s) * (i + 1) / q; lo = lambda x: LEVEL - 1.2 if self.s0 - 0.1 < x < self.s1 + 0.1 or abs(x - a0) < 0.2 or abs(x - a1) < 0.2 else self.low(x, o)
                    self.k.face(part, [self.P(u, o, lo(u)), self.P(w, o, lo(w)), self.P(w, o, self.top(w)), self.P(u, o, self.top(u))], dim(col, R.uniform(0.94, 1.03)), out)
            j = max(3, round(self.L / 1.5))                      # (the low wall, its flat stones)
            for i in range(j):
                s, t = self.L * i / j, self.L * (i + 1) / j; skip = ('a' if i else '') + ('z' if i < j - 1 else ''); lo, hi = sorted((e * (hw - thick), e * hw))
                self.block(part, s, t, lo, hi, -0.02, wall, dim(col, R.uniform(0.92, 1.04)), 'bt' + skip); self.block('granite', s + 0.01, t - 0.01, lo - 0.05, hi + 0.05, wall, wall + 0.11, dim(PALE, R.uniform(0.92, 1.08)))
        for s, t in zip(T, T[1:]): x = (s + t) / 2 - m; self.k.face(part, [self.P(s, -hw, F(s)), self.P(t, -hw, F(t)), self.P(t, hw, F(t)), self.P(s, hw, F(s))], dim(col, 0.8), self.D(-x, 0, -a * 0.6))
        for e, s in ((1, a0), (-1, a1)): self.k.face(part, [self.P(s, -hw, LEVEL - 1.2), self.P(s, hw, LEVEL - 1.2), self.P(s, hw, spring), self.P(s, -hw, spring)], dim(col, 0.62), self.D(e, 0, 0))
        self.road(road, 0xa8a199, hw - thick)

    def road(self, part, col, w):
        n = len(self.y) - 1
        for i in range(n): s, t = self.L * i / n, self.L * (i + 1) / n; self.k.face(part, [self.P(s, -w, self.top(s) + 0.01), self.P(t, -w, self.top(t) + 0.01), self.P(t, w, self.top(t) + 0.01), self.P(s, w, self.top(s) + 0.01)], dim(col, 0.97 + 0.05 * (i % 2)), (0, 0, 1))
        for s, g in ((0, -1), (self.L, 1)): self.k.face(part, [self.P(s, -w, self.top(s) + 0.01), self.P(s, w, self.top(s) + 0.01), self.P(s + g * 0.5, w, self.top(s) - 0.14), self.P(s + g * 0.5, -w, self.top(s) - 0.14)], col, self.D(g * 0.2, 0, 1))

    # ---- of timber: planks across two or three beams, a rail on posts
    def wood(self, col, rail=1.05, step=1.9, beams=2, mid=True, brace=True, posts=0.13):
        hw = self.hw; n = round(self.L / 0.24)
        for i in range(n):                                       # (the planks, each its own shade; between them a dark line a finger wide)
            s, t = self.L * i / n, self.L * (i + 1) / n; c = dim(col, R.uniform(0.86, 1.12)); w = hw + R.uniform(-0.02, 0.05); self.k.face('wood', [self.P(s + 0.012, -w, self.top(s) + 0.012), self.P(t - 0.012, -w, self.top(t) + 0.012), self.P(t - 0.012, w, self.top(t) + 0.012), self.P(s + 0.012, w, self.top(s) + 0.012)], c, (0, 0, 1))
        m = len(self.y) - 1
        for i in range(m):
            s, t = self.L * i / m, self.L * (i + 1) / m; sk = ('a' if i else '') + ('z' if i < m - 1 else '')
            self.block('wood', s, t, -hw, hw, -0.09, -0.006, dim(col, 0.62), 'b' + sk)
            for b in range(beams): o = -hw + 0.22 + (2 * hw - 0.44) * b / (beams - 1); self.block('wood', s, t, o - 0.13, o + 0.13, -0.48, -0.09, dim(OLDWOOD, 0.95), 't' + sk)
        q = max(2, round(self.L / step)); S_ = [0.2 + (self.L - 0.4) * i / q for i in range(q + 1)]; H = self.f
        for e in (-1, 1):
            o = e * (hw - 0.05); I = lambda v: sorted((o, o - e * v))
            for i, s in enumerate(S_):
                self.post('wood', s, o, posts, -0.42, rail, dim(col, R.uniform(0.86, 1.0)))
                if brace and 0 < i < q: self.k.bar('wood', self.P(s, o + e * 0.55, self.top(s) - 0.3), self.P(s, o + e * 0.05, self.top(s) + rail * 0.62), 0.07, 0.07, dim(col, 0.85))
                if brace and 0 < i < q: self.k.bar('wood', self.P(s, 0, self.top(s) - 0.3), self.P(s, o + e * 0.62, self.top(s) - 0.3), 0.1, 0.12, dim(col, 0.75))
            for s, t in zip(S_, S_[1:]):
                self.block('wood', s, t, o - 0.075, o + 0.075, rail, rail + 0.06, dim(col, R.uniform(0.95, 1.08)))
                for h in ((0.3, 0.62) if mid else (0.5,)): self.block('wood', s, t, *I(0.045), h, h + 0.12, dim(col, R.uniform(0.86, 1.02)), 'az', H)
        for e, s in ((-1, 0), (1, self.L)):                      # (what it lies on at its two ends: a sill of stone in the bank)
            y = self.low(s, 0) - self.top(s); self.block('granite', *sorted((s, s - e * 0.7)), -hw - 0.15, hw + 0.15, y, -0.1, GREY, 'b')

    def legs_under(self, col, every=5.0):                      # (piles in the water and on the bank under a long one)
        n = max(1, round((self.L - 4) / every))
        for i in range(n + 1):
            s = 2 + (self.L - 4) * i / n
            for o in (-self.hw + 0.35, 0, self.hw - 0.35):
                g = BED if DUG.contains(Point(self.xz(s, o))) else self.low(s, o)
                if self.top(s) - 0.7 > g: T = uv(self.xz(s, o)); self.k.lathe('wood', *T, [(0.15, g), (0.14, self.top(s) - 0.72)], dim(col, R.uniform(0.8, 0.95)), 8, cap=False)
            self.block('wood', s - 0.14, s + 0.14, -self.hw, self.hw, -0.74, -0.48, dim(col, 0.85))
            y = LEVEL + 0.7
            if self.top(s) - y > 2.2: self.k.bar('wood', self.P(s, -self.hw + 0.35, y), self.P(s, self.hw - 0.35, self.top(s) - 0.9), 0.08, 0.16, dim(col, 0.8)); self.k.bar('wood', self.P(s, self.hw - 0.35, y), self.P(s, -self.hw + 0.35, self.top(s) - 0.9), 0.08, 0.16, dim(col, 0.8))


# the long one in the west, with a gate of squared timber where it comes to the castle
B = Bridge('Linnan pitkä silta'); B.wood(TIMBER, 1.12, 2.0, 3); B.legs_under(OLDWOOD, 4.6); g = B.L - 1.2
for e in (-1, 1):
    o = e * (B.hw + 0.2); B.post('wood', g, o, 0.34, B.low(g, o) - B.top(g), 3.95, dim(TIMBER, 0.86)); B.k.bar('wood', B.P(g, o, B.top(g) + 2.9), B.P(g, o - e * 0.95, B.top(g) + 3.72), 0.16, 0.16, dim(TIMBER, 0.8)); B.k.bar('wood', B.P(g + 1.3, o, B.low(g + 1.3, o)), B.P(g + 0.1, o, B.top(g) + 2.5), 0.18, 0.18, dim(TIMBER, 0.8)); S.post(*B.xz(g, o), 0.2, B.top(g) + 3.9)
yg = B.top(g); beam = lambda a, b, w, h0, h1, c: B.k.bar('wood', B.P(g + a, -w, yg + (h0 + h1) / 2), B.P(g + a, w, yg + (h0 + h1) / 2), 0.32, h1 - h0, c)
beam(0, 0, B.hw + 0.75, 3.72, 4.02, dim(TIMBER, 0.92)); [B.k.bar('wood', B.P(g + 0.85, 0 + o, yg + 4.0), B.P(g - 0.85, o, yg + 4.0), 0.12, 0.12, dim(TIMBER, 0.8)) for o in (-2.3, -1.15, 0, 1.15, 2.3)]
for e in (-1, 1): B.k.face('boards', [B.P(g + e * 0.95, -B.hw - 0.9, yg + 4.02), B.P(g + e * 0.95, B.hw + 0.9, yg + 4.02), B.P(g, B.hw + 0.9, yg + 4.62), B.P(g, -B.hw - 0.9, yg + 4.62)], dim(OLDWOOD, 0.85), B.D(e * 0.6, 0, 1)); B.k.face('boards', [B.P(g + e * 0.95, -B.hw - 0.9, yg + 4.0), B.P(g + e * 0.95, B.hw + 0.9, yg + 4.0), B.P(g, B.hw + 0.9, yg + 4.58), B.P(g, -B.hw - 0.9, yg + 4.58)], dim(OLDWOOD, 0.6), B.D(-e * 0.6, 0, -1)); B.k.face('boards', [B.P(g - 0.95, e * (B.hw + 0.9), yg + 4.0), B.P(g + 0.95, e * (B.hw + 0.9), yg + 4.0), B.P(g, e * (B.hw + 0.9), yg + 4.6)], dim(OLDWOOD, 0.8), B.D(0, e, 0))

# the prison's and the yard's, of stone; the south one, a flat slab between low pale posts; the light ones
Bridge('Vankilan kivisilta').stone(BROWN); Bridge('Pihan kivisilta').stone(GREY, 0.55)
B = Bridge('Linnan eteläsilta'); hw = B.hw; B.road('setts', 0xaaa39a, hw - 0.28); m = len(B.y) - 1
for i in range(m):
    s, t = B.L * i / m, B.L * (i + 1) / m; sk = ('a' if i else '') + ('z' if i < m - 1 else ''); B.block('granite', s, t, -hw, hw, -0.55, -0.02, GREY, 't' + sk); [B.block('granite', s + 0.01, t - 0.01, *sorted((e * (hw - 0.3), e * (hw + 0.06))), -0.02, 0.16, dim(PALE, R.uniform(0.94, 1.05)), 'b') for e in (-1, 1)]
for s, e in ((B.s0, 1), (B.s1, -1)): B.block('rubble', *sorted((s - e * 1.0, s + e * 0.6)), -hw + 0.02, hw - 0.02, LEVEL - 0.8 - B.top(s), -0.5, dim(GREY, 0.85), 'b')
n = 8; X = [0.25 + (B.L - 0.5) * i / n for i in range(n + 1)]
for e in (-1, 1):
    o = e * (hw - 0.12)
    for s in X: B.post('granite', s, o, 0.3, -0.02, 0.92, dim(PALE, R.uniform(0.96, 1.08))); B.k.face('granite', [B.P(s - 0.15, o - 0.15, B.top(s) + 0.921), B.P(s + 0.15, o - 0.15, B.top(s) + 0.921), B.P(s + 0.15, o + 0.15, B.top(s) + 0.921), B.P(s - 0.15, o + 0.15, B.top(s) + 0.921)], dim(PALE, 1.1), (0, 0, 1))
    for s, t in zip(X, X[1:]): [B.k.bar('metal', B.P(s + 0.15, o, B.top(s) + h), B.P(t - 0.15, o, B.top(t) + h), 0.06, 0.06, IRON, skip='az') for h in (0.42, 0.76)]
for name, brace in (('Linnan rantasilta', True), ('Linnan itäsilta', True), ('Vallin kävelysilta', False)): Bridge(name).wood(dim(TIMBER, 1.12), 1.05, 1.9, 2, brace, brace, 0.11)

# ---------------------------------------------------------------- the rail along the street: posts of granite, one round bar; it holds a car, and lets it through at the bridges
over = [(LineString([p[:2] for p in DECKS[n]['pts']]), DECKS[n]['hw']) for n in ('Linnan rantasilta', 'Linnan pitkä silta', 'Linnan itäsilta', 'Linnan eteläsilta', 'Vankilan kivisilta', 'Vallin kävelysilta', 'Pihan kivisilta')]
outer = [e for e in E if e[4] == 1 and not (e[1] < -32 and e[3] < -31)]; line = LineString([(outer[0][0], outer[0][1])] + [(e[2], e[3]) for e in outer])
rail = max((line.parallel_offset(1.1, s, join_style='mitre', mitre_limit=1.6) for s in ('left', 'right')), key=lambda l: Polygon([*l.coords]).area)
n = round(rail.length / 2.6); P = [rail.interpolate(i / n, normalized=True) for i in range(n + 1)]; off = lambda p, m: all(l.distance(p) > h + m for l, h in over); free = lambda p, m: off(p, m) and G(p.x, p.y) > LEVEL + 0.5; cols = 0
for i, p in enumerate(P):
    q = P[i + 1] if i < n else None; j = part_of(p.x, p.y); y = G(p.x, p.y)
    if free(p, 0.35): near[j].lathe('granite', *uv((p.x, p.y)), [(0.13, y - 0.3), (0.12, y + 0.82), (0.07, y + 0.9)], dim(PALE, R.uniform(0.9, 1.05)), 6)
    if q is None or not free(p, 0.35) or not free(q, 0.35) or not off(LineString([p, q]), 0.25): continue
    near[j].tube('metal', [(*uv((p.x, p.y)), y + 0.68), (*uv((q.x, q.y)), G(q.x, q.y) + 0.68)], 0.045, IRON, 5); S.wall((p.x, p.y), (q.x, q.y), top=max(y, G(q.x, q.y)) + 0.9, both=True); cols += 1
print(f'rail {rail.length:.0f} m, {cols} of {n} bays')

# nothing of the map's own grows or stands in the water, on the banks' stones or on a bridge
C = [*DUG.buffer(1.3, join_style='mitre').simplify(0.3).exterior.coords][:-1]; S.clear(*C)
for l, h in over: S.clear(*[*l.buffer(h + 0.7, cap_style='flat').exterior.coords][:-1])

kits = {}
for i in range(PARTS):
    near[i].shade(1.6, 20, 0.65); fine[i].shade(0.6, 10, 0.5, others=[near[i]]); kits[f'part{i}'] = near[i]
    if fine[i].f: kits[f'part{i}fine'] = fine[i]
S.save(kits)
