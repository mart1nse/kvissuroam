"""What stands about where Finland's car people meet (Martin, 24 Dec 2026: "research up to 20 ... car culture hot spots and gathering places, underground
things, some car club things ... and other viby parts"): grill kiosks, neon, strings of bulbs, tyre marks, workshops with their doors up, lifts, drums, mopeds.
One toolbox for both Finnish cities, on hel.py's Site: a place is a recipe cars_<place>.py of a few dozen lines, written for the city it is in.

    from carlife import Life
    L = Life('cars_kumpula', (x, z), 'hel')             # 'hml': Hämeenlinna's map and folders
    L.kiosk(x, z, deg, 'GRILLI'); L.lights([(x, z), ...]); L.donut(x, z, 4.5)
    L.done()

Everything stands at (x, z) of the game's own map and looks along +v of its own frame: deg 0 looks south, 90 west, 180 north, 270 east (u runs to the
left hand of whoever stands in it and looks out... that is to the right hand of whoever looks at it from the front: a word reads the right way).
Three models a place: `main` (seen from afar, throws shadows), `fine` (within 200 m, a phone's 90) and `light` (tyre marks and light on the ground, which
no shade is worked out for). No people, no real firm's or club's name or badge, no number plate.
"""
import math
import os
import random
import sys

import bpy

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import hel                                                         # noqa: E402
from hel import Kit, M, Site, dim, mixed                           # noqa: E402
from parts import Face, hold                                       # noqa: E402
from street import noise                                           # noqa: E402

PINK, CYAN, AMBER, RED, LIME, VIOLET, WARM, COOL = 0xff5fa8, 0x5fe9ee, 0xffb24d, 0xff5a4f, 0xc8f060, 0xb88cff, 0xffd9a0, 0xe9f3ff
TAR, STEEL, DARK, WHITE, WOOD, RUBBER, RUST, CREAM = 0x4a4b52, 0x9aa1a8, 0x33343b, 0xeceae4, 0xb99a78, 0x2f3035, 0x9b6a4c, 0xf1e6cf
GLOW = 0.6                                                          # (how bright the light on the ground is, all of it)
FONTS = dict(sans='/usr/share/fonts/opentype/inter/InterDisplay-ExtraBold.otf', slim='/usr/share/fonts/opentype/inter/InterDisplay-SemiBold.otf',
             slant='/usr/share/fonts/opentype/inter/InterDisplay-BlackItalic.otf', diner='/usr/share/fonts/truetype/crosextra/Caladea-BoldItalic.ttf',
             serif='/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf')


def outline(text, h, font, r=0.0, fill=True):
    """A word's faces [(polygon points...)] (fill) or its tubes' faces with normals (r: a neon tube's thickness), its middle at 0, its foot at 0."""
    cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = h / 0.72; cu.align_x = 'CENTER'; cu.resolution_u = 2; cu.font = bpy.data.fonts.load(FONTS.get(font, font), check_existing=True)
    if not fill: cu.fill_mode = 'NONE'; cu.bevel_depth = r; cu.bevel_resolution = 0
    ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob); me = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh()
    out = [([tuple(me.vertices[i].co) for i in p.vertices], tuple(p.normal)) for p in me.polygons]; w = max((v.co.x for v in me.vertices), default=0)
    bpy.data.objects.remove(ob); bpy.data.curves.remove(cu); return out, w


class Life:
    def __init__(self, name, at, city='hel', y0=None):
        if city != 'hel': hel.city(city)
        self.name, self.o, self.y0 = name, at, M.ground(*at) if y0 is None else y0; self.S = Site(name, at, self.y0); self.k, self.f, self.g = (Kit(self.y0) for _ in range(3)); self.r = random.Random(name)

    # ---- frames
    def T(self, x, z, deg=0.0): return self.S.turn(self.k, (x, z), deg, self.f)
    def xz(self, T, u, v): p = T.P(u, v); return (p[0] + self.o[0], p[1] + self.o[1])
    def gy(self, T, u=0.0, v=0.0): return M.ground(*self.xz(T, u, v))
    def foot(self, T, u0, u1, v0, v1):
        q = [self.gy(T, u, v) for u in (u0, u1) for v in (v0, v1)]; return min(q), max(q)
    def solid(self, T, u0, u1, v0, v1, top):
        a, b = self.xz(T, u0, v0), self.xz(T, u1, v0); self.S.solid(*self.xz(T, (u0 + u1) / 2, (v0 + v1) / 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) % 360, abs(u1 - u0) / 2, abs(v1 - v0) / 2, top)
    def post(self, T, u, v, r, h=2.0): x, z = self.xz(T, u, v); self.S.post(x, z, r, M.ground(x, z) + h)

    # ---- the cars that stand there (src/world/<city>/meets.json, handed to src/world/parked.js: a car is met as any parked car is, nothing of it is in the bake)
    def car(self, x, z, deg, what, lift=0.0, neon=None):
        """A parked car, its nose the way everything here looks (0 south, 90 west, 180 north, 270 east); what: 'id paint', the paint a name of parked.js, '#c98a2b'
        (enamel) or '~8a9aa0' (metallic); lift: how high it stands over the ground (on a trailer, a lift); neon: the colour of a tube of light under it."""
        id, paint = what.split(' '); q = [round(x, 2), round(z, 2), round(math.radians((deg - 180 + 180) % 360 - 180), 3), id, paint]; self.S.cars.append(q + [round(lift, 2)] if lift else q)
        if neon is not None: self.under(x, z, deg - 180, neon)

    def row(self, a, b, step, deg, cars, crook=2.0):
        """Cars side by side from a towards b (x, z), one every `step` metres, all looking along deg, each a little crooked, as people park; '' leaves a bay empty."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
        for i, c in enumerate(cars):
            t = (i + 0.5) * step
            if c: self.car(a[0] + d[0] * t, a[1] + d[1] * t, deg + self.r.uniform(-crook, crook), c)

    # ---- light and marks (model `light`)
    def raw(self, part, pts, cols, uv=None, out=(0, 0, 1)):
        """A face whose colours are figures of light, not paint: pts (u, v, y) of the site."""
        p = [(a, c - self.y0, b) for a, b, c in pts]; self.g.f.append(Face(part, p, cols, (out[0], out[2], out[1]), lit=True, uv=uv)) if self._up(p, out) else self.g.f.append(Face(part, p[::-1], cols[::-1], (out[0], out[2], out[1]), lit=True, uv=uv and uv[::-1]))

    @staticmethod
    def _up(p, out):
        a, b, c = p[0], p[1], p[2]; u, w = [b[i] - a[i] for i in range(3)], [c[i] - a[i] for i in range(3)]; n = (u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0])
        return n[0] * out[0] + n[1] * out[2] + n[2] * out[1] >= 0

    def pool(self, x, z, r, col, k=0.35, n=14, oval=1.0, deg=0.0):
        """Light lying on the ground round something that shines: r metres, k how much, gone at its edge."""
        c = [((col >> s) & 255) / 255 for s in (16, 8, 0)]; c = [q ** 2.2 * k * GLOW for q in c]; a = math.radians(deg); L = [(0.0, 1.0), (0.28, 0.62), (0.6, 0.2), (1.0, 0.0)]
        def P(t, i): q = 2 * math.pi * i / n; e, w = r * t * math.cos(q) * oval, r * t * math.sin(q); X, Z = x + e * math.cos(a) - w * math.sin(a), z + e * math.sin(a) + w * math.cos(a); return (*self.S.uv((X, Z)), M.ground(X, Z) + 0.025)
        for (t0, k0), (t1, k1) in zip(L, L[1:]):
            for i in range(n):
                q = [P(t0, i), P(t0, i + 1), P(t1, i + 1), P(t1, i)]; m = [tuple(v * w for v in c) for w in (k0, k0, k1, k1)]
                if t0 == 0: q, m = q[1:], m[1:]
                self.raw('glow', q, m)

    def halo(self, T, u, v, y, w, h, col, k=0.3, n=12):
        """The soft light a sign stands in: an oval w by h behind it, looking along +v."""
        c = [((col >> s) & 255) / 255 for s in (16, 8, 0)]; c = [q ** 2.2 * k * GLOW for q in c]; o = T.D((0, 1, 0)); L = [(0.0, 1.0), (0.45, 0.5), (1.0, 0.0)]
        P = lambda t, i: (*T.P(u + w * t * math.cos(2 * math.pi * i / n), v), y + h * t * math.sin(2 * math.pi * i / n))
        for (t0, k0), (t1, k1) in zip(L, L[1:]):
            for i in range(n):
                q = [P(t0, i), P(t0, i + 1), P(t1, i + 1), P(t1, i)]; m = [tuple(g * e for g in c) for e in (k0, k0, k1, k1)]
                if t0 == 0: q, m = q[1:], m[1:]
                self.raw('glow', q, m, out=o)

    def skid(self, pts, w=0.21, dark=0.42):
        """One tyre's mark along points (x, z): the ground under it turned `dark` times as bright, streaked, coming in over its first metre and going over its last."""
        s = 0.0; prev = None; whole = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(pts, pts[1:])); F = lambda s: tuple(1 - (1 - q) * max(0.0, min(1.0, s / 1.3, (whole - s) / 1.3)) for q in (dark, dark, dark * 1.05))
        for i, p in enumerate(pts):
            a, b = pts[max(0, i - 1)], pts[min(len(pts) - 1, i + 1)]; dx, dz = b[0] - a[0], b[1] - a[1]; l = math.hypot(dx, dz) or 1
            if i: s += math.hypot(p[0] - pts[i - 1][0], p[1] - pts[i - 1][1])
            e = [(p[0] - dz / l * w / 2 * q, p[1] + dx / l * w / 2 * q) for q in (-1, 1)]; row = [(*self.S.uv(q), M.ground(*q) + 0.03) for q in e]
            if prev: self.raw('skid', [prev[0][0], prev[0][1], row[1], row[0]], [F(prev[1])] * 2 + [F(s)] * 2, [(0, prev[1]), (1, prev[1]), (1, s), (0, s)])
            prev = (row, s)

    def donut(self, x, z, r=4.2, turns=1.6, start=0.0, track=1.45, dark=0.42, drift=0.5):
        """Somebody's circles: both back tyres round one point that wanders a little."""
        n = max(20, round(turns * r * 9)); 
        for e in (0.0, track): self.skid([(x + drift * math.sin(t * 0.7 + r) * t / 9 + (r + e + 0.18 * math.sin(t * 2.3 + e)) * math.cos(t + start), z + drift * math.cos(t * 0.5) * t / 9 + (r + e + 0.18 * math.sin(t * 2.3 + e)) * math.sin(t + start)) for t in (2 * math.pi * turns * i / n for i in range(n + 1))], dark=dark + 0.08 * (e > 0))

    def burn(self, a, b, bend=0.0, track=1.45, dark=0.4):
        """A start with the wheels spinning: two lines from a to b, bent by `bend` metres in the middle."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = max(6, round(L / 0.8)); p = self.r.uniform(0, 6)
        for e in (-track / 2, track / 2): self.skid([(a[0] + d[0] * s - d[1] * o, a[1] + d[1] * s + d[0] * o) for s, o in ((L * i / n, e + bend * math.sin(math.pi * i / n) + 0.08 * math.sin(i * 0.7 + p)) for i in range(n + 1))], dark=dark)

    # ---- words and neon
    def word(self, T, u, v, y, text, h, col, part='paint', font='sans', lit=False, keep=0.35, back=False):
        """A word standing on the plane v, u its middle, y its foot, h its height; back: read from behind (-v)."""
        F, w = outline(text, h, font); hold(keep); s = -1 if back else 1
        for P, _ in F: T.face(part, [(u + p[0] * s, v, y + p[1]) for p in P], col, (0, s, 0), lit)
        hold(1.0); return w

    def neon(self, T, u, v, y, text, h, col, font='slim', r=None, halo=0.13, solid=None):
        """A word bent of glowing tube, a hand before the plane v; solid: the colour of a dark letter behind it; halo: the light it stands in."""
        F, w = outline(text, h, font, r or max(0.012, h * 0.035), fill=False); hold(0.15); k = T.small()
        for P, n in F: k.face('lamp', [(u + p[0], v + 0.05 + p[2], y + p[1]) for p in P], mixed(col, 0xffffff, 0.25), (n[0], n[2], n[1]), True)
        hold(1.0)
        if solid is not None: self.word(T, u, v + 0.012, y, text, h, solid, 'metal', font)
        if halo: self.halo(T, u, v + 0.02, y + h * 0.5, w * 1.25 + h * 0.5, h * 1.5, col, halo)
        return w

    def tube(self, T, path, col, r=0.018, n=4):
        """A glowing tube along points (u, v, y)."""
        hold(0.15); T.small().tube('lamp', path, r, mixed(col, 0xffffff, 0.25), n); hold(1.0)

    def neoncar(self, T, u, v, y, l, col, kind='box', wheels=None):
        """A car's side drawn in tube, l metres long: 'box' (a saloon of the eighties), 'fin' (an American of the fifties), 'hatch'."""
        S = dict(box=[(0, 0.2), (0.02, 0.52), (0.22, 0.56), (0.35, 0.86), (0.7, 0.86), (0.82, 0.58), (1, 0.54), (1, 0.2)], fin=[(0, 0.22), (0.0, 0.5), (0.3, 0.56), (0.4, 0.84), (0.68, 0.84), (0.77, 0.56), (0.96, 0.62), (1.02, 0.66), (0.98, 0.4), (1, 0.22)],
                 hatch=[(0, 0.2), (0.02, 0.5), (0.26, 0.58), (0.4, 0.88), (0.88, 0.9), (0.99, 0.6), (1, 0.2)])[kind]; e = l * 0.36; P = lambda a, b: (u + (a - 0.5) * l, v, y + b * e)
        arch = lambda c: [P(c - 0.1 * math.cos(t), 0.2 + 0.26 * math.sin(t)) for t in (math.pi * i / 6 for i in range(7))]
        self.tube(T, [P(*p) for p in S], col); self.tube(T, [P(0, 0.2), *arch(0.2), *arch(0.8), P(1, 0.2)], col)
        for c in (0.2, 0.8): self.tube(T, [P(c - 0.075 * math.cos(t), 0.17 + 0.19 * math.sin(t)) for t in (2 * math.pi * i / 10 for i in range(11))], wheels or col, 0.015)

    # ---- signs that stand by themselves
    def pylon(self, x, z, deg, h=5.5, w=1.9, col=0x3f3a55, rows=(), top=None, edge=PINK):
        """A sign on two posts: rows [(text, height, colour, lit)] from its head down on a dark board with a tube round it; read from both sides."""
        T = self.T(x, z, deg); y = self.gy(T); hold(0.6); H = sum(r[1] * 1.75 for r in rows) + 0.35; y1, y0 = y + h, y + h - H
        for s in (-1, 1): T.box('metal', s * (w / 2 - 0.12) - 0.06, s * (w / 2 - 0.12) + 0.06, -0.06, 0.06, y - 0.4, y1 - 0.05, 0x5a5b64); self.post(T, s * (w / 2 - 0.12), 0, 0.12, h)
        T.box('metal', -w / 2, w / 2, -0.11, 0.11, y0, y1, col, ''); hold(1.0)
        for s in (1, -1):
            t = self.T(x, z, deg + (0 if s > 0 else 180)); q = y1 - 0.18; self.tube(t, [(-w / 2 + 0.06, 0.15, y0 + 0.06), (w / 2 - 0.06, 0.15, y0 + 0.06), (w / 2 - 0.06, 0.15, y1 - 0.06), (-w / 2 + 0.06, 0.15, y1 - 0.06), (-w / 2 + 0.06, 0.15, y0 + 0.06)], edge)
            for text, e, c, lit in rows: q -= e * 1.42; self.neon(t, 0, 0.11, q, text, e, c, halo=0.16) if lit == 'neon' else self.word(t.small(), 0, 0.125, q, text, e, c, 'lamp' if lit else 'paint', lit=bool(lit), keep=0.3); q -= e * 0.33
        self.pool(x, z, 3.2, edge, 0.16)
        return y0

    def aframe(self, x, z, deg, rows, col=0x35363d, h=1.05):
        """A sandwich board on the pavement, chalk words on both sides."""
        T = self.T(x, z, deg); y = self.gy(T); F = T.small(); w = 0.32
        for s in (1, -1):
            t = self.T(x, z, deg + (0 if s > 0 else 180)).small(); q = lambda e, a: (e, 0.3 - 0.26 * a, y + 0.06 + a * (h - 0.06)); t.face('wood', [q(-w, 0), q(w, 0), q(w, 1), q(-w, 1)], WOOD, (0, 1, 0.2)); t.face('paint', [(p[0] * 0.86, p[1] + 0.012, p[2]) for p in (q(-w, 0.12), q(w, 0.12), q(w, 0.94), q(-w, 0.94))], col, (0, 1, 0.2)); a = 0.86
            for text, e, c in rows:
                a -= e / h * 1.35; G, l = outline(text, e, 'slim'); G = outline(text, e * 0.25 / l, 'slim')[0] if l > 0.25 else G; hold(0.4)          # (no word wider than its board)
                for P, _ in G: t.face('paint', [(p[0], 0.3 - 0.26 * (a + p[1] / h) + 0.024, y + 0.06 + (a + p[1] / h) * (h - 0.06)) for p in P], c, (0, 1, 0.2))
                hold(1.0)

    def banner(self, a, b, y, text, h=0.42, col=0xf4f0e6, ink=0x6a4a8c, sag=0.12, posts=True, drop=None):
        """Cloth hung between two posts at (x, z) a and b, a word on both its sides, y metres up (its lower edge)."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]); deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); T = self.T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, deg); g = max(M.ground(*a), M.ground(*b)); H = drop or h * 2.1; n = 8; hold(0.45)
        c = lambda t: g + y - sag * (1 - (2 * t - 1) ** 2); w = lambda t: 0.06 * math.sin(t * 9)
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; T.face('sheet', [((t0 - 0.5) * L, w(t0), c(t0)), ((t1 - 0.5) * L, w(t1), c(t1)), ((t1 - 0.5) * L, w(t1), c(t1) + H), ((t0 - 0.5) * L, w(t0), c(t0) + H)], lambda u, v, q: dim(col, 0.93 + 0.07 * math.sin(u * 2)), (0, 1, 0))
        hold(1.0); G, _ = outline(text, h, 'slant'); hold(0.4)
        for s in (1, -1):
            for P, _ in G: T.small().face('paint', [(p[0] * s, w(p[0] * s / L + 0.5) + 0.03 * s, c(p[0] * s / L + 0.5) + (H - h) / 2 + p[1]) for p in P], ink, (0, s, 0))
        hold(1.0)
        for p in (a, b) if posts else ():
            u, v = self.S.uv(p); q = M.ground(*p); self.k.lathe('metal', u, v, [(0.06, q - 0.3), (0.05, g + y + H + 0.2)], 0xd9d7d2, 7); self.S.post(p[0], p[1], 0.12, q + 3)

    def flags(self, x, z, h=6.5, cols=(PINK, WHITE, CYAN), wind=0.5, w=0.75, long=2.3):
        """A beach flag's taller cousin: a pole and a long upright cloth of broad bands (a club's colours, no badge)."""
        u, v = self.S.uv((x, z)); y = M.ground(x, z); self.f.tube('metal', [(u, v, y - 0.2), (u, v, y + h)], 0.035, 0xe7e8e6, 6); self.k.lathe('metal', u, v, [(0.05, y - 0.2), (0.04, y + h)], 0xe7e8e6, 5); self.S.post(x, z, 0.1, y + 3); c, s = math.cos(wind), math.sin(wind); n, m = 5, len(cols); hold(0.45)
        q = lambda t, e: (u + c * w * t - s * 0.09 * math.sin(t * 4 + e * 5), v + s * w * t + c * 0.09 * math.sin(t * 4 + e * 5), y + h - 0.12 - long * e - 0.06 * t)
        for i in range(n):
            for j in range(m * 2): self.k.face('sheet', [q(i / n, j / m / 2), q((i + 1) / n, j / m / 2), q((i + 1) / n, (j + 1) / m / 2), q(i / n, (j + 1) / m / 2)], cols[j // 2], (-s, c, 0.05))
        hold(1.0)

    def bunting(self, pts, h=3.2, cols=(PINK, CYAN, AMBER, WHITE), sag=0.5, step=0.45, posts=True):
        """Little three-cornered flags on a line from post to post."""
        self._line(pts, h, sag, posts, step, lambda p, i, d: (hold(0.45), self.f.face('sheet', [(p[0] - d[0] * 0.13, p[1] - d[1] * 0.13, p[2]), (p[0] + d[0] * 0.13, p[1] + d[1] * 0.13, p[2]), (p[0] + 0.05, p[1], p[2] - 0.3)], cols[i % len(cols)], (-d[1], d[0], 0)), hold(1.0)))

    def lights(self, pts, h=3.6, sag=0.55, posts=True, step=0.62, cols=(WARM,), glow=0.13):
        """A string of bulbs from post to post, warm light under it."""
        def bulb(p, i, d):
            hold(0.2); c = mixed(cols[i % len(cols)], 0xffffff, 0.2); self.f.lathe('lamp', p[0], p[1], [(0.0, p[2] - 0.19), (0.045, p[2] - 0.13), (0.03, p[2] - 0.06)], c, 5, cap=False); self.f.lathe('metal', p[0], p[1], [(0.022, p[2] - 0.06), (0.018, p[2])], DARK, 4, cap=False); hold(1.0)
        self._line(pts, h, sag, posts, step, bulb)
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1])
            if glow: self.pool((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.6, cols[0], glow, oval=max(1, L / 4.5), deg=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))

    def _line(self, pts, h, sag, posts, step, hang):
        for i, p in enumerate(pts):
            if not posts or (posts is not True and i not in posts): continue
            u, v = self.S.uv(p); y = M.ground(p[0], p[1]); self.k.lathe('metal', u, v, [(0.05, y - 0.3), (0.035, y + h + 0.12)], 0x6b6c75, 6); self.f.box('concrete', u - 0.2, u + 0.2, v - 0.2, v + 0.2, y - 0.1, y + 0.2, 0xaaa69e); self.S.post(p[0], p[1], 0.15, y + h)
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); ya, yb = M.ground(a[0], a[1]) + (a[2] if len(a) > 2 else h), M.ground(b[0], b[1]) + (b[2] if len(b) > 2 else h); n = max(4, round(L / step)); (ua, va), (ub, vb) = self.S.uv(a), self.S.uv(b)
            P = lambda t: (ua + (ub - ua) * t, va + (vb - va) * t, ya + (yb - ya) * t - sag * (1 - (2 * t - 1) ** 2)); m = max(4, n // 3)
            for i in range(m): self.f.bar('metal', P(i / m), P((i + 1) / m), 0.018, 0.018, 0x3a3a42, skip='az')
            for i in range(n): hang(P((i + 0.5) / n), i, d)

    # ---- where one eats and sits
    def kiosk(self, x, z, deg, name='GRILLI', col=0xf0d7b4, trim=0xc75b5b, w=5.4, d=2.7, neon=PINK, sausage=True, menu=('MAKKARA', 'PORILAINEN', 'KAHVI')):
        """A grill kiosk: boarded walls, a lit hatch with its counter and awning, the menu on glowing boards, the name in tube on the roof, a sausage in its bun over it."""
        T = self.T(x, z, deg); F = T.small(); lo, y = self.foot(T, -w / 2, w / 2, -d / 2, d / 2); a, b = w / 2, d / 2; top = y + 2.75; hold(0.7)
        T.box('concrete', -a - 0.05, a + 0.05, -b - 0.05, b + 0.05, lo - 0.3, y + 0.14, 0xa8a39c); h0, h1, hw = y + 1.08, y + 2.12, a - 0.62
        T.box('boards', -a, a, -b, b, y + 0.14, top, col, 'bs'); T.box('boards', -a, a, b - 0.02, b, y + 0.14, h0, col, 'bnt'); T.box('boards', -a, a, b - 0.02, b, h1, top, col, 'nt')
        for s in (-1, 1): T.box('boards', *sorted((s * a, s * hw)), b - 0.02, b, h0, h1, col, 'btn')
        T.box('paint', -a - 0.012, a + 0.012, -b - 0.012, b + 0.012, y + 0.14, y + 0.52, trim, 'bt'); hold(0.25)
        inside = lambda u, v, q: mixed(0xffe2b0, 0xe39a5a, 0.35 + 0.4 * abs(u) / a + (0.25 if q < y + 1.2 else 0)); T.face('lamp', [(-hw, b - 0.95, h0), (hw, b - 0.95, h0), (hw, b - 0.95, h1), (-hw, b - 0.95, h1)], inside, (0, 1, 0), True); T.face('lamp', [(-hw, b - 0.95, h1), (hw, b - 0.95, h1), (hw, b, h1), (-hw, b, h1)], 0xffefcf, (0, 0, -1), True); hold(0.7)
        for s in (-1, 1): T.face('plaster', [(s * hw, b - 0.95, h0), (s * hw, b, h0), (s * hw, b, h1), (s * hw, b - 0.95, h1)], 0xd9a878, (-s, 0, 0))
        T.box('metal', -hw - 0.1, hw + 0.1, b - 0.5, b + 0.34, h0 - 0.06, h0, 0xc7ccd2, ''); F.box('metal', -hw, hw, b - 0.94, b - 0.72, h0, h0 + 0.34, 0x8d939b); F.box('metal', -hw * 0.9, -hw * 0.3, b - 0.72, b - 0.5, h0, h0 + 0.16, 0x4b4d55)      # (the counter, the hot plates)
        for i in range(5): F.tube('paint', [(-hw * 0.86 + i * 0.13, b - 0.7, h0 + 0.18), (-hw * 0.86 + i * 0.13, b - 0.54, h0 + 0.18)], 0.026, 0xb4583c, 5)
        for i, c in enumerate((0xd8453f, 0xf0c63e, 0xf4f0e6)): F.lathe('paint', hw * 0.55 + i * 0.12, b + 0.1, [(0.036, h0), (0.036, h0 + 0.16), (0.012, h0 + 0.2), (0.008, h0 + 0.25)], c, 7)
        for i, t in enumerate(menu):                                # (the menu over the hatch, a glowing board a dish)
            q = (i - (len(menu) - 1) / 2) * (2 * hw / len(menu)); e = hw / len(menu) - 0.05; hold(0.3); T.box('lamp', q - e, q + e, b - 0.9, b - 0.86, h1 - 0.42, h1 - 0.06, (0xfff0d0, 0xffd2dc, 0xd2f4f2)[i % 3], 'bnwet', True); self.word(F, q, b - 0.85, h1 - 0.31, t, min(0.14, 1.5 * e / max(4, len(t))), 0x6b2f3a, keep=0.4)
        hold(0.6); n = round(w / 0.3)
        for i in range(n):                                          # (the awning, its stripes)
            u0, u1 = -a + w * i / n, -a + w * (i + 1) / n; c = trim if i % 2 else WHITE; T.face('sheet', [(u0, b, h1 + 0.42), (u1, b, h1 + 0.42), (u1, b + 1.0, h1 + 0.06), (u0, b + 1.0, h1 + 0.06)], c, (0, 0.4, 1)); T.face('sheet', [(u0, b + 1.0, h1 + 0.06), (u1, b + 1.0, h1 + 0.06), (u1, b + 1.0, h1 - 0.12), (u0, b + 1.0, h1 - 0.12)], dim(c, 0.92), (0, 1, 0))
        T.box('metal', -a - 0.22, a + 0.22, -b - 0.22, b + 0.22, top, top + 0.2, trim, ''); T.box('concrete', -a - 0.14, a + 0.14, -b - 0.14, b + 0.14, top + 0.2, top + 0.24, 0x55565e); hold(1.0)
        self.tube(T, [(-a - 0.2, b + 0.25, top + 0.1), (a + 0.2, b + 0.25, top + 0.1)], neon)
        T.box('metal', -a + 0.25, -a + 0.7, -b + 0.4, -b + 0.85, top, top + 0.75, 0x8d939b); T.lathe('metal', -a + 0.48, -b + 0.62, [(0.13, top + 0.75), (0.13, top + 1.2), (0.2, top + 1.22), (0.2, top + 1.32)], 0x7b8088, 8)
        for s in (-1, 1): F.box('metal', s * a * 0.55 - 0.03, s * a * 0.55 + 0.03, b - 0.35, b - 0.29, top + 0.2, top + 0.42, DARK)
        self.neon(T, 0, b - 0.3, top + 0.42, name, 0.62, neon, solid=mixed(neon, 0x2a2030, 0.72)); F.bar('metal', (-a * 0.85, b - 0.32, top + 0.4), (a * 0.85, b - 0.32, top + 0.4), 0.05, 0.05, DARK)
        if sausage: self.sausage(T, 0.0, b - 0.95, top + 1.45, 2.4)
        T.box('wood', -0.45, 0.45, -b - 0.03, -b, y + 0.14, y + 2.15, dim(trim, 0.85), 'bs'); F.box('metal', a + 0.02, a + 0.5, -b + 0.2, -b + 0.7, y, y + 0.8, 0xdadcda); F.lathe('paint', a + 0.8, -b + 0.5, [(0.15, y), (0.16, y + 0.05), (0.16, y + 0.55), (0.1, y + 0.66), (0.05, y + 0.7)], 0xd98a3a, 9)
        self.solid(T, -a, a, -b, b + 0.2, top); x1, z1 = self.xz(T, 0, b + 1.4); self.pool(x1, z1, 2.4, WARM, 0.2, oval=1.5, deg=deg); self.pool(x1, z1, 3.6, neon, 0.12, oval=1.3, deg=deg)

    def sausage(self, T, u, v, y, l=2.0):
        """A sausage in a bun with its mustard, l metres long, lying along u."""
        r = l * 0.095; hold(0.45); ends = lambda R, L: [(-L, 0.0), (-L + R * 0.35, R * 0.75), (-L + R, R), (L - R, R), (L - R * 0.35, R * 0.75), (L, 0.0)]
        def along(R, L, dv, dy, col, n=8, part='paint'):
            P = ends(R, L)
            for (a, p), (b, q) in zip(P, P[1:]):
                for i in range(n):
                    t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; f = lambda x, e, t: (u + x, v + dv + e * math.cos(t), y + dy + e * math.sin(t)); m = (t0 + t1) / 2; T.face(part, [f(a, p, t0), f(a, p, t1), f(b, q, t1), f(b, q, t0)][0 if p else 1:4 if q else 3], col, ((a + b) / 2 * 0.2, math.cos(m), math.sin(m)))
        along(r * 1.25, l * 0.42, -r * 0.95, -r * 0.35, 0xe0a865); along(r * 1.25, l * 0.42, r * 0.95, -r * 0.35, 0xe8b473); along(r, l * 0.5, 0, r * 0.35, 0xc05a42)
        T.small().tube('paint', [(u - l * 0.4 + l * 0.8 * i / 16, v + r * 0.42 * math.sin(i * 1.4), y + r * 1.33) for i in range(17)], r * 0.13, 0xf3c53c, 5); hold(1.0)

    def trailer(self, x, z, deg, name='BURGERS', col=0xa7d3cf, trim=0xf1e6cf, neon=AMBER, w=4.4):
        """A food trailer with a round back and its flap up, light inside, chairs' height counter."""
        T = self.T(x, z, deg); F = T.small(); d, a = 1.05, w / 2; lo, y = self.foot(T, -a, a, -d, d); b0, top = y + 0.42, y + 2.75; hold(0.7); h0, h1, u0, u1 = y + 1.25, y + 2.2, -a + 0.55, a - 1.0
        prof = [(-a, b0), (-a - 0.06, y + 1.4), (-a + 0.12, y + 2.45), (-a + 0.5, top), (a - 0.5, top), (a - 0.12, y + 2.45), (a + 0.06, y + 1.4), (a, b0)]
        for (p, q), (r, s) in zip(prof, prof[1:]): T.face('metal', [(p, -d, q), (r, -d, s), (r, d, s), (p, d, q)], col if q < y + 2.4 or s < y + 2.4 else trim, ((p + r) / 2, 0, (q + s) / 2 - y - 1.5))
        from shapely.geometry import Polygon, box as rect
        from shapely import constrained_delaunay_triangles as cut
        for s, hole in ((-1, None), (1, rect(u0, h0, u1, h1))):
            g = Polygon(prof); g = g.difference(hole) if hole else g
            for q in cut(g).geoms: T.face('metal', [(p[0], s * d, p[1]) for p in list(q.exterior.coords)[:3]], lambda u, v, e: col if e > y + 1.05 else mixed(col, trim, 0.0), (0, s, 0))
        T.box('paint', -a, a, d, d + 0.012, y + 0.95, y + 1.06, trim, 'n'); hold(0.25); T.face('lamp', [(u0, d - 0.7, h0), (u1, d - 0.7, h0), (u1, d - 0.7, h1), (u0, d - 0.7, h1)], lambda u, v, q: 0xffe7bd if q > h0 + 0.1 else 0xd98f58, (0, 1, 0), True); T.face('lamp', [(u0, d - 0.7, h1), (u1, d - 0.7, h1), (u1, d, h1), (u0, d, h1)], 0xfff3da, (0, 0, -1), True); hold(0.7)
        for e, o in ((u0, 1), (u1, -1)): T.face('metal', [(e, d - 0.7, h0), (e, d, h0), (e, d, h1), (e, d - 0.7, h1)], 0xd8b48a, (o, 0, 0))
        T.box('metal', u0 - 0.05, u1 + 0.05, d - 0.7, d + 0.3, h0 - 0.05, h0, 0xc7ccd2, ''); T.face('sheet', [(u0, d, h1 + 0.03), (u1, d, h1 + 0.03), (u1, d + 0.85, h1 + 0.5), (u0, d + 0.85, h1 + 0.5)], trim, (0, -0.4, 1))
        for e in (u0 + 0.05, u1 - 0.05): F.bar('metal', (e, d, h0 + 0.5), (e, d + 0.8, h1 + 0.46), 0.02, 0.02, STEEL)
        self.word(T, 0, d + 0.014, y + 0.6, name, 0.26, 0x8a3f5c, keep=0.8); self.neon(T, (u0 + u1) / 2, d - 0.3, top + 0.12, name, 0.3, neon)
        for i, c in enumerate((0x2c2a3a, 0x2c2a3a)): e0 = u0 + 0.12 + i * 1.5; F.box('paint', e0, e0 + 1.2, d - 0.695, d - 0.67, h0 + 0.42, h1 - 0.08, c, 'n'); [F.box('lamp', e0 + 0.1, e0 + 0.1 + 0.5 + 0.4 * noise(i, k, 3), d - 0.668, d - 0.664, h1 - 0.2 - k * 0.1, h1 - 0.165 - k * 0.1, 0xf6e6c4 if k else 0xffb37a, 'n') for k in range(4)]
        F.box('metal', u0 + 0.15, u0 + 0.6, d - 0.62, d - 0.25, h0, h0 + 0.36, 0xb9bec6, 'b'); self.tube(T, [(-a + 0.45, d + 0.03, top - 0.1), (a - 0.45, d + 0.03, top - 0.1)], neon)
        for s in (-1, 1): self.wheel(F, -0.2, s * (d + 0.02), y + 0.3, 0.3, 0.16, spokes=5)
        T.box('metal', -a + 0.1, a - 0.1, -d + 0.1, d - 0.1, y + 0.28, b0, DARK, ''); T.bar('metal', (a, 0, y + 0.42), (a + 1.1, 0, y + 0.42), 0.09, 0.09, STEEL); F.lathe('metal', a + 0.85, 0, [(0.05, y), (0.03, y + 0.05), (0.03, y + 0.55)], STEEL, 6); hold(1.0)
        self.solid(T, -a, a, -d, d, top); x1, z1 = self.xz(T, (u0 + u1) / 2, d + 1.3); self.pool(x1, z1, 2.2, WARM, 0.2, oval=1.3, deg=deg)

    def picnic(self, x, z, deg, col=WOOD):
        T = self.T(x, z, deg); y = self.gy(T); t = T.small()
        for i in range(5): T.box('wood', -0.9, 0.9, -0.36 + i * 0.147, -0.36 + i * 0.147 + 0.135, y + 0.72, y + 0.76, dim(col, 0.93 + 0.12 * noise(i, x)), '')
        for s in (-1, 1):
            for e in (0.58, 0.72): T.box('wood', -0.9, 0.9, s * e - 0.06 if s > 0 else -e - 0.06, s * e + 0.06 if s > 0 else -e + 0.06, y + 0.42, y + 0.46, dim(col, 0.9 + 0.1 * e), '')
            for u in (-0.65, 0.65): t.bar('wood', (u, s * 0.62, y), (u, s * 0.2, y + 0.72), 0.045, 0.1, dim(col, 0.8), skip='az')
        for u in (-0.65, 0.65): t.bar('wood', (u, -0.75, y + 0.38), (u, 0.75, y + 0.38), 0.045, 0.1, dim(col, 0.8))
        self.S.post(x, z, 0.75, y + 0.8)

    def reel(self, x, z, r=0.55, h=0.72):
        """A cable drum on its side for a table."""
        T = self.T(x, z); y = self.gy(T); T.lathe('wood', 0, 0, [(r, y), (r, y + 0.06), (r * 0.5, y + 0.07), (r * 0.5, y + h - 0.07), (r, y + h - 0.06), (r, y + h)], 0xb08d68, 14); self.S.post(x, z, r, y + h)

    def pallets(self, x, z, deg, n=5, w=1.2, d=0.8, col=0xc09a72, cushion=None):
        T = self.T(x, z, deg); y = self.gy(T); t = T.small()
        for i in range(n):
            q = y + i * 0.145; T.box('wood', -w / 2, w / 2, -d / 2, d / 2, q + 0.105, q + 0.14, dim(col, 0.9 + 0.2 * noise(i, x)), '')
            for e in (-1, 0, 1): t.box('wood', -w / 2, w / 2, e * (d / 2 - 0.05) - 0.05, e * (d / 2 - 0.05) + 0.05, q, q + 0.105, dim(col, 0.72), 'tb')
        if cushion is not None: hold(0.5); T.box('paint', -w / 2 + 0.03, w / 2 - 0.03, -d / 2 + 0.03, d / 2 - 0.03, y + n * 0.145, y + n * 0.145 + 0.11, cushion, 'b'); hold(1.0)
        self.solid(T, -w / 2, w / 2, -d / 2, d / 2, y + n * 0.145)

    def chair(self, x, z, deg, col=0x5f9ea8):
        """A folding camping chair, its cloth slung between tubes."""
        t = self.T(x, z, deg).small(); y = M.ground(x, z); hold(0.5); a = 0.27
        t.face('sheet', [(-a, 0.24, y + 0.44), (a, 0.24, y + 0.44), (a, -0.2, y + 0.38), (-a, -0.2, y + 0.38)], col, (0, 0, 1)); t.face('sheet', [(-a, -0.2, y + 0.38), (a, -0.2, y + 0.38), (a, -0.36, y + 0.92), (-a, -0.36, y + 0.92)], dim(col, 0.9), (0, 1, 0.3)); hold(1.0)
        for s in (-1, 1): t.bar('metal', (s * a, 0.26, y), (s * a, -0.3, y + 0.6), 0.022, 0.022, 0x6b6c75, skip='az'); t.bar('metal', (s * a, -0.32, y), (s * a, 0.26, y + 0.6), 0.022, 0.022, 0x6b6c75, skip='az'); t.bar('metal', (s * a, 0.28, y + 0.62), (s * a, -0.3, y + 0.64), 0.05, 0.02, DARK); t.bar('metal', (s * a, -0.2, y + 0.4), (s * a, -0.36, y + 0.94), 0.022, 0.022, 0x6b6c75, skip='az')

    def parasol(self, x, z, col=0xe58f9e, col2=WHITE, r=1.35, h=2.3):
        T = self.T(x, z); y = self.gy(T); T.lathe('metal', 0, 0, [(0.25, y), (0.25, y + 0.06), (0.025, y + 0.08), (0.025, y + h)], 0xd9d7d2, 6); hold(0.55); n = 8
        for i in range(n):
            q = lambda j, e: (e * r * math.cos(2 * math.pi * j / n), e * r * math.sin(2 * math.pi * j / n), y + h + 0.18 - 0.5 * e * e); m = 2 * math.pi * (i + 0.5) / n; c = col if i % 2 else col2
            T.face('sheet', [q(i, 0), q(i, 1), q(i + 1, 1)], c, (math.cos(m) * 0.4, math.sin(m) * 0.4, 1)); T.face('sheet', [q(i, 1), q(i + 1, 1), (*q(i + 1, 1)[:2], y + h - 0.48), (*q(i, 1)[:2], y + h - 0.48)], dim(c, 0.93), (math.cos(m), math.sin(m), 0))
        hold(1.0); self.S.post(x, z, 0.25, y + h)

    def gazebo(self, x, z, deg, w=3.0, col=0xa991cf, side=None):
        """A pop-up tent on four legs, cloth roof to a point; side: a back wall of cloth in that colour."""
        T = self.T(x, z, deg); y = self.gy(T); a = w / 2; h = 2.15; hold(0.55); C = [(-a, -a), (a, -a), (a, a), (-a, a)]
        for (p, q), (r, s) in zip(C, C[1:] + C[:1]):
            m = ((p + r) / 2, (q + s) / 2); T.face('sheet', [(p, q, y + h + 0.24), (r, s, y + h + 0.24), (0, 0, y + h + 1.05)], lambda u, v, e: col if e < y + h + 0.5 else dim(col, 1.08), (m[0], m[1], 1.2)); T.face('sheet', [(p, q, y + h + 0.24), (r, s, y + h + 0.24), (r, s, y + h), (p, q, y + h)], dim(col, 0.92), (m[0], m[1], 0))
        if side is not None: T.face('sheet', [(-a, -a, y + 0.05), (a, -a, y + 0.05), (a, -a, y + h), (-a, -a, y + h)], side, (0, 1, 0))
        hold(1.0)
        for p, q in C: T.small().box('metal', p - 0.025, p + 0.025, q - 0.025, q + 0.025, self.gy(T, p, q) - 0.05, y + h, 0xd9d7d2); self.post(T, p, q, 0.08, h)

    def grill(self, x, z, col=0x3a3c44):
        """A kettle grill with coals aglow under its lid."""
        T = self.T(x, z).small(); y = M.ground(x, z)
        for i in range(3): a = 2.1 * i; T.bar('metal', (0.28 * math.cos(a), 0.28 * math.sin(a), y), (0.12 * math.cos(a), 0.12 * math.sin(a), y + 0.6), 0.025, 0.025, STEEL, skip='az')
        T.lathe('paint', 0, 0, [(0.08, y + 0.52), (0.24, y + 0.6), (0.29, y + 0.76)], col, 10, cap=False); hold(0.2); T.lathe('lamp', 0, 0, [(0.27, y + 0.745), (0.0, y + 0.75)], 0xff8a3c, 10, cap=False); hold(1.0); T.lathe('metal', 0, 0, [(0.29, y + 0.76), (0.285, y + 0.775)], STEEL, 10, cap=False)
        for i in range(4): T.tube('paint', [(-0.12, -0.12 + i * 0.08, y + 0.795), (0.12, -0.12 + i * 0.08, y + 0.795)], 0.02, 0xa9553c, 5)
        self.pool(x, z, 1.1, 0xff8a3c, 0.25, 10)

    def barrel(self, x, z, col=0x7a6a62, fire=True):
        """An oil drum with a fire in it, holes knocked in its side."""
        T = self.T(x, z); y = self.gy(T); t = T.small(); T.lathe('rust' if fire else 'metal', 0, 0, [(0.285, y), (0.3, y + 0.02), (0.285, y + 0.29), (0.3, y + 0.3), (0.285, y + 0.31), (0.285, y + 0.58), (0.3, y + 0.59), (0.285, y + 0.6), (0.29, y + 0.88)], col, 12, cap=not fire); self.S.post(x, z, 0.32, y + 0.9)
        if not fire: t.lathe('metal', 0.15, 0.1, [(0.04, y + 0.88), (0.04, y + 0.905)], dim(col, 0.6), 6); return
        hold(0.15); t.lathe('lamp', 0, 0, [(0.27, y + 0.72), (0.0, y + 0.75)], 0xffa04a, 10, cap=False)
        for i in range(10): a = 2 * math.pi * i / 10 + 0.2; t.face('lamp', [(0.302 * math.cos(a - 0.09), 0.302 * math.sin(a - 0.09), y + 0.14), (0.302 * math.cos(a + 0.09), 0.302 * math.sin(a + 0.09), y + 0.14), (0.302 * math.cos(a + 0.09), 0.302 * math.sin(a + 0.09), y + 0.2), (0.302 * math.cos(a - 0.09), 0.302 * math.sin(a - 0.09), y + 0.2)], 0xff8a38, (math.cos(a), math.sin(a), 0), True)
        for i in range(7):                                          # (tongues of flame, each a leaning point)
            a = 0.9 * i; r = 0.13 * (i > 0); h = 0.62 - 0.07 * (i % 4) - 0.1 * (i > 0); c, s = r * math.cos(a), r * math.sin(a); t.lathe('lamp', c, s, [(0.1, y + 0.74), (0.075, y + 0.74 + h * 0.4), (0.0, y + 0.74 + h)], (0xffb24d, 0xff8438, 0xffd98a)[i % 3], 5, cap=False)
        hold(1.0); self.pool(x, z, 3.2, 0xff9a4a, 0.2)

    # ---- the workshop
    def tyres(self, x, z, n=4, r=0.31, h=0.2, solid=True):
        """Tyres in a stack, each a little off the one below."""
        T = self.T(x, z); y = self.gy(T); q = self.r
        for i in range(n):
            u, v, e = q.uniform(-0.03, 0.03) * (i > 0), q.uniform(-0.03, 0.03) * (i > 0), y + i * h; c = dim(RUBBER, q.uniform(0.9, 1.25)); T.lathe('paint', u, v, [(r * 0.62, e + 0.03), (r - 0.04, e), (r, e + 0.05), (r, e + h - 0.05), (r - 0.04, e + h), (r * 0.62, e + h - 0.03), (r * 0.6, e + h - 0.1)], c, 12, cap=i == n - 1)
        if solid: self.S.post(x, z, r, y + n * h)

    def wheel(self, F, u, v, y, r=0.31, w=0.2, col=0xc9ccd2, spokes=5, turn=0.0):
        """A wheel standing up, its axle along v, y its middle's height."""
        n = 14; R = lambda e, t: (u + e * math.cos(t), y + e * math.sin(t)); prof = [(r * 0.66, -w / 2), (r * 0.92, -w / 2), (r, -w * 0.32), (r, w * 0.32), (r * 0.92, w / 2), (r * 0.66, w / 2)]
        for (a, p), (b, q) in zip(prof, prof[1:]):
            for i in range(n):
                t0, t1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; m = (t0 + t1) / 2; f = lambda e, o, t: (R(e, t)[0], v + o, R(e, t)[1]); F.face('paint', [f(a, p, t0), f(a, p, t1), f(b, q, t1), f(b, q, t0)], RUBBER, (math.cos(m) * abs(q - p), (p + q) * 2, math.sin(m) * abs(q - p)))
        for s in (-1, 1):
            F.face('paint', [(R(r * 0.66, 2 * math.pi * i / 10)[0], v + s * w * 0.18, R(r * 0.66, 2 * math.pi * i / 10)[1]) for i in range(10)], 0x3b3c44, (0, s, 0))
            for i in range(spokes): t = turn + 2 * math.pi * i / spokes; F.bar('metal', (*R(r * 0.08, t)[:1], v + s * w * 0.3, R(r * 0.08, t)[1]), (R(r * 0.66, t)[0], v + s * w * 0.42, R(r * 0.66, t)[1]), 0.03, r * 0.17, col, skip='az')
            F.face('metal', [(R(r * 0.17, 2 * math.pi * i / 6)[0], v + s * w * 0.36, R(r * 0.17, 2 * math.pi * i / 6)[1]) for i in range(6)], col, (0, s, 0))

    def drums(self, x, z, deg=0, n=3, cols=(0x5a86a8, 0xc05a4c, 0x6f8f72, 0xd9a24a)):
        for i in range(n): T = self.T(x, z, deg); self.barrel(*self.xz(T, i * 0.64 - (n - 1) * 0.32, 0.06 * (-1) ** i), col=cols[i % len(cols)], fire=False)

    def cabinet(self, T, u, v, y, col=0xc8453e, w=0.7, d=0.45, h=0.95):
        """A tool cabinet on castors, its drawers' lines and pulls."""
        F = T.small(); hold(0.45); T.box('paint', u - w / 2, u + w / 2, v - d / 2, v + d / 2, y + 0.12, y + h, col, ''); hold(1.0); F.box('metal', u - w / 2 - 0.01, u + w / 2 + 0.01, v - d / 2 - 0.01, v + d / 2 + 0.01, y + h, y + h + 0.03, DARK, '')
        for i in range(5): e = y + 0.2 + (h - 0.24) * i / 5; F.box('metal', u - w / 2 + 0.05, u + w / 2 - 0.05, v + d / 2, v + d / 2 + 0.02, e + 0.09, e + 0.115, 0xd6d8dc, 'n')
        for a in (-1, 1):
            for b in (-1, 1): F.box('metal', u + a * (w / 2 - 0.08) - 0.03, u + a * (w / 2 - 0.08) + 0.03, v + b * (d / 2 - 0.07) - 0.03, v + b * (d / 2 - 0.07) + 0.03, y, y + 0.12, DARK, 'bt')

    def lift(self, T, u, v, y, h=1.6, col=0x3f7fc0, wide=2.9, tall=2.9):
        """A two post lift, a car's length along v; the car stands h up (its own spot: `lift` in the list of parked cars)."""
        hold(0.45); F = T.small()
        for s in (-1, 1):
            a = u + s * wide / 2; T.box('paint', a - 0.14, a + 0.14, v - 0.17, v + 0.17, y, y + tall, col, 'b'); T.box('metal', a - 0.3, a + 0.3, v - 0.35, v + 0.35, y, y + 0.03, STEEL, 'b'); F.box('metal', a - s * 0.16 - 0.08, a - s * 0.16 + 0.08, v - 0.2, v + 0.2, y + h - 0.25, y + h + 0.45, 0xf0c23e, '')
            for e in (-0.85, 0.85): F.bar('metal', (a - s * 0.2, v, y + h - 0.1), (a - s * (wide / 2 - 0.62), v + e, y + h - 0.04), 0.1, 0.1, 0x55565e); F.lathe('paint', a - s * (wide / 2 - 0.62), v + e, [(0.07, y + h - 0.02), (0.07, y + h + 0.05)], RUBBER, 8)
        T.box('paint', u - wide / 2 - 0.14, u + wide / 2 + 0.14, v - 0.1, v + 0.1, y + tall, y + tall + 0.12, dim(col, 0.9), ''); hold(1.0)
        for s in (-1, 1): self.post(T, u + s * wide / 2, v, 0.22, tall)

    def engine(self, x, z, deg=0, col=0x9aa1a8):
        """An engine on its stand: block, rocker cover, headers."""
        T = self.T(x, z, deg); y = self.gy(T); F = T.small(); F.bar('metal', (-0.4, -0.45, y + 0.06), (-0.4, 0.45, y + 0.06), 0.06, 0.06, 0xc8453e); F.bar('metal', (-0.4, 0, y + 0.06), (0.5, 0, y + 0.06), 0.06, 0.06, 0xc8453e); F.bar('metal', (-0.4, 0, y + 0.06), (-0.4, 0, y + 0.85), 0.07, 0.07, 0xc8453e)
        T.box('metal', -0.34, 0.24, -0.17, 0.17, y + 0.55, y + 0.95, col, ''); hold(0.45); T.box('paint', -0.3, 0.2, -0.1, 0.1, y + 0.95, y + 1.06, 0xc8453e, 'b'); hold(1.0); F.box('metal', -0.3, 0.2, -0.13, 0.13, y + 0.43, y + 0.55, dim(col, 0.7), 't')
        for i in range(4): F.tube('metal', [(-0.24 + i * 0.13, 0.17, y + 0.86), (-0.24 + i * 0.13, 0.3, y + 0.82), (-0.18 + i * 0.08, 0.34, y + 0.6), (-0.05, 0.33, y + 0.42)], 0.025, 0x5f4b48, 5)          # (dark: in tan they read as a hand)
        F.lathe('metal', 0.29, 0.0, [(0.11, y + 0.6), (0.11, y + 0.64)], 0x55565e, 8); self.S.post(x, z, 0.45, y + 1)

    def jack(self, x, z, deg=0, col=0xc8453e):
        F = self.T(x, z, deg).small(); y = M.ground(x, z); hold(0.45); F.box('paint', -0.35, 0.3, -0.15, 0.15, y + 0.06, y + 0.16, col, ''); F.bar('paint', (0.25, 0, y + 0.15), (0.95, 0, y + 0.95), 0.035, 0.035, col); hold(1.0); F.lathe('metal', -0.25, 0, [(0.06, y + 0.16), (0.07, y + 0.3)], STEEL, 7); [F.lathe('metal', u, v, [(0.05, y), (0.05, y + 0.08)], DARK, 6) for u in (-0.3, 0.25) for v in (-0.15, 0.15)]

    def cones(self, pts):
        for x, z in pts: F = self.T(x, z).small(); y = M.ground(x, z); hold(0.45); F.box('paint', -0.18, 0.18, -0.18, 0.18, y, y + 0.03, 0xe8793e, 'b'); F.lathe('paint', 0, 0, [(0.13, y + 0.03), (0.095, y + 0.2)], 0xe8793e, 8, cap=False); F.lathe('paint', 0, 0, [(0.095, y + 0.2), (0.065, y + 0.34)], WHITE, 8, cap=False); F.lathe('paint', 0, 0, [(0.065, y + 0.34), (0.03, y + 0.52)], 0xe8793e, 8); hold(1.0)

    def shelf(self, T, u, v, y, w=1.8, h=1.9, what='tyres'):
        """A rack against a wall behind it (its back to -v), full of tyres or boxes and cans."""
        F = T.small()
        for a in (-w / 2, w / 2): F.box('metal', u + a - 0.02, u + a + 0.02, v - 0.2, v + 0.2, y, y + h, 0x4f6f9a, 'b')
        for i in range(3):
            e = y + 0.1 + i * (h - 0.25) / 2.6; F.box('metal', u - w / 2, u + w / 2, v - 0.2, v + 0.2, e, e + 0.03, 0xd07a3a, '')
            if what == 'tyres': [self.wheel(F, u - w / 2 + 0.34 + j * 0.62, v, e + 0.33, 0.29, 0.34, spokes=0) for j in range(int((w - 0.1) / 0.62))]
            else:
                q = u - w / 2 + 0.06
                while q < u + w / 2 - 0.2: b, t = self.r.uniform(0.14, 0.34), self.r.uniform(0.14, 0.42); hold(0.6); F.box('paint', q, q + b, v - 0.15, v + 0.13, e + 0.03, e + 0.03 + t, self.r.choice((0xb99a78, 0xc05a4c, 0x5a86a8, 0xe3c25a, 0x6f8f72, 0xd9d7d2)), 'b'); hold(1.0); q += b + 0.04

    def hall(self, x, z, deg, w=12.0, d=8.0, h=4.0, bays=3, up=(1,), name=None, col=0xb9c4cc, door=0xd9d5cb, trim=0x5d6f86, neon=CYAN, part='panels', lifts=(), pitch=0.0, floor=None, back=True):
        """A workshop that stands by itself, its doors along the front (+v): `up`: which are rolled up on a lit room with its benches, racks and lifts (`lifts`: bays
        with a two post lift; a car goes there by the list of parked cars). Returns the frame and the floor's height."""
        T = self.T(x, z, deg); F = T.small(); a, b = w / 2, d / 2; lo, y = self.foot(T, -a, a, -b, b); y = floor if floor is not None else y + 0.03; top = y + h; bw = w / bays; dw, dh = min(bw - 0.7, 3.2), min(h - 0.95, 3.1); hold(0.75)
        T.box('concrete', -a, a, -b, b, lo - 0.5, y, 0xa09c96, 'b'); room = 0xd9d6ce; t = 0.14
        for u0, u1, v0, v1, o in ((-a, a, -b, -b + t, 'n'), (-a, -a + t, -b, b, 'w'), (a - t, a, -b, b, 'e')):          # (three walls, outside and in)
            T.box(part, u0, u1, v0, v1, y - 0.3, top, col, ''.join(c for c in 'wensbt' if c != o)); q = {'n': ('s', (u0, u1, v0, v1)), 'w': ('e', (u0, u1, v0, v1)), 'e': ('w', (u0, u1, v0, v1))}[o]; T.box('plaster', *q[1], y, top - 0.3, lambda e, f, g: mixed(room, 0xffe9c4, 0.25), ''.join(c for c in 'wensbt' if c != q[0]))
        P = [-a, *[c for i in range(bays) for c in (-a + bw * (i + 0.5) - dw / 2, -a + bw * (i + 0.5) + dw / 2)], a]
        for i in range(0, len(P), 2): T.box(part, P[i], P[i + 1], b - t, b, y - 0.3, top, col, 'b')
        T.box(part, -a, a, b - t, b, y + dh, top, col, 'we'); T.box('metal', -a - 0.12, a + 0.12, -b - 0.12, b + 0.12, top, top + 0.22, trim, ''); T.box('concrete', -a, a, -b, b, top + 0.22, top + 0.26, 0x6a6b73, 'b'); T.face('plaster', [(-a, -b, top - 0.3), (a, -b, top - 0.3), (a, b, top - 0.3), (-a, b, top - 0.3)], 0xc9c4bb, (0, 0, -1))
        self.S.slab([self.xz(T, *p) for p in ((-a, -b), (a, -b), (a, b), (-a, b))], y); ap = 0.5 + 6 * max(0, y - lo); T.face('concrete', [(-a + 0.2, b, y), (a - 0.2, b, y), (a - 0.2, b + ap, self.gy(T, a, b + ap) + 0.01), (-a + 0.2, b + ap, self.gy(T, -a, b + ap) + 0.01)], 0x9a968f, (0, 0, 1))
        self.S.wall(*[self.xz(T, *p) for p in ((-a, b), (-a, -b), (a, -b), (a, b))], top=top, both=True)
        for i in range(0, len(P), 2): self.S.wall(self.xz(T, P[i], b), self.xz(T, P[i + 1], b), top=top, both=True)
        hold(0.2)
        for i in range(bays):
            c = -a + bw * (i + 0.5); on = i in up; e0, e1 = c - dw / 2, c + dw / 2; hold(0.75)
            for s, e in ((-1, e0), (1, e1)): T.box('metal', *sorted((e, e + s * 0.12)), b, b + 0.05, y, y + dh + 0.12, trim, 'bn')
            T.box('metal', e0 - 0.12, e1 + 0.12, b, b + 0.05, y + dh, y + dh + 0.14, trim, 'n')
            if on: T.box('metal', e0, e1, b - 0.45, b - 0.1, y + dh - 0.32, y + dh, door, 't')          # (rolled up)
            else:
                n = 7
                for j in range(n): q0, q1 = y + dh * j / n, y + dh * (j + 1) / n; lit = j == 4; T.box('metal', e0, e1, b - 0.1, b - 0.04, q0 + 0.015, q1 - 0.015, dim(door, 0.95 + 0.05 * (j % 2)), 'nwe'); [F.box('glass', e0 + 0.2 + m * (dw - 0.4) / 4 + 0.06, e0 + 0.2 + (m + 1) * (dw - 0.4) / 4 - 0.06, b - 0.045, b - 0.03, q0 + 0.09, q1 - 0.09, 0x4d5a70, 'nwebt') for m in range(4) if lit]
                T.face('metal', [(e0, b - 0.09, y), (e1, b - 0.09, y), (e1, b - 0.09, y + dh), (e0, b - 0.09, y + dh)], dim(door, 0.6), (0, 1, 0)); self.S.wall(self.xz(T, e0, b - 0.1), self.xz(T, e1, b - 0.1), top=top, both=True)
            hold(0.2); F.box('lamp', c - 0.18, c + 0.18, b + 0.02, b + 0.2, y + dh + 0.36, y + dh + 0.44, 0xffe2b0, 't', True); hold(0.75); F.box('metal', c - 0.2, c + 0.2, b, b + 0.24, y + dh + 0.44, y + dh + 0.48, DARK, '')
            if on:
                hold(0.15); [T.box('lamp', c - 1.1, c + 1.1, v - 0.06, v + 0.06, top - 0.42, top - 0.36, 0xf6f8ff, 't', True) for v in (b - 2.0, -b + 2.4)]; hold(1.0); xx, zz = self.xz(T, c, b + 1.6); self.pool(xx, zz, 2.6, 0xfff0d8, 0.3, oval=1.2, deg=deg); xx, zz = self.xz(T, c, 0.0)
                self.pool3(T, c, 0, y + 0.012, dw * 0.75, d * 0.5, 0xfff0d8, 0.22)
        hold(1.0)
        for i in up:                                                 # (what stands along the back wall of an open bay)
            c = -a + bw * (i + 0.5); v = -b + 0.42
            if not back: continue
            T.box('wood', c - bw * 0.42, c + bw * 0.05, v - 0.25, v + 0.3, y + 0.86, y + 0.92, WOOD, ''); [F.box('metal', q - 0.03, q + 0.03, v - 0.2, v + 0.25, y, y + 0.86, 0x55565e, 'bt') for q in (c - bw * 0.4, c + bw * 0.03)]; F.box('metal', c - bw * 0.42, c + bw * 0.05, -b + t, -b + t + 0.02, y + 1.15, y + 1.95, 0x6f8f9a, 'n')
            for j in range(9): e = c - bw * 0.39 + j * bw * 0.05; F.bar('metal', (e, -b + t + 0.04, y + 1.85), (e + 0.04 * (j % 3), -b + t + 0.04, y + 1.85 - 0.18 - 0.07 * (j % 4)), 0.03, 0.02, (0xd6d8dc, 0xd07a3a, 0x33343b)[j % 3])
            self.cabinet(T, c + bw * 0.16, v + 0.02, y); self.shelf(T, c + bw * 0.34, v - 0.05, y, min(1.4, bw * 0.3), what='boxes' if i % 2 else 'tyres')
        for i in lifts: self.lift(T, -a + bw * (i + 0.5), -0.2, y)
        if name: self.neon(T, 0, b + 0.02, y + dh + 0.52 if h - dh > 1.1 else top + 0.35, name, 0.45, neon, solid=mixed(neon, 0x232838, 0.72))
        return T, y

    def pool3(self, T, u, v, y, ru, rv, col, k, n=12):
        """Light on a floor at height y."""
        c = [((col >> s) & 255) / 255 for s in (16, 8, 0)]; c = [q ** 2.2 * k * GLOW for q in c]; P = lambda t, i: (*T.P(u + ru * t * math.cos(2 * math.pi * i / n), v + rv * t * math.sin(2 * math.pi * i / n)), y)
        for (t0, k0), (t1, k1) in zip(((0, 1), (0.6, 0.6)), ((0.6, 0.6), (1, 0))):
            for i in range(n):
                q, m = [P(t0, i), P(t0, i + 1), P(t1, i + 1), P(t1, i)], [tuple(g * e for g in c) for e in (k0, k0, k1, k1)]
                if t0 == 0: q, m = q[1:], m[1:]
                self.raw('glow', q, m)

    def doors(self, a, b, y, n=3, dh=3.0, col=0xd9d5cb, trim=0x5d6f86, name=None, neon=CYAN, gap=0.5, lamps=True, proud=0.05, lit=()):
        """Closed roller doors hung on a wall the map has, from (x, z) a to b (a on the left of whoever looks at it), y their foot; lit: doors with light behind their panes."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]); deg = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])); T = self.T(a[0], a[1], deg); F = T.small(); bw = L / n; dw = bw - gap; hold(0.75)
        for i in range(n):
            e0, e1 = bw * i + gap / 2, bw * (i + 1) - gap / 2; T.box('metal', e0 - 0.1, e1 + 0.1, proud - 0.04, proud + 0.02, y - 0.1, y + dh + 0.14, trim, 'bn'); m = 7
            for j in range(m):
                q0, q1 = y + dh * j / m, y + dh * (j + 1) / m; T.box('metal', e0, e1, proud + 0.02, proud + 0.05, q0 + 0.015, q1 - 0.015, dim(col, 0.95 + 0.05 * (j % 2)), 'n')
                if j == 4: hold(0.25 if i in lit else 0.75); [F.box('lamp' if i in lit else 'glass', e0 + 0.2 + q * (dw - 0.4) / 4 + 0.06, e0 + 0.2 + (q + 1) * (dw - 0.4) / 4 - 0.06, proud + 0.05, proud + 0.06, q0 + 0.09, q1 - 0.09, 0xffdca2 if i in lit else 0x4d5a70, 'nwebt', i in lit) for q in range(4)]; hold(0.75)
            if lamps: hold(0.2); F.box('lamp', (e0 + e1) / 2 - 0.18, (e0 + e1) / 2 + 0.18, proud, proud + 0.2, y + dh + 0.36, y + dh + 0.44, 0xffe2b0, 't', True); hold(0.75); F.box('metal', (e0 + e1) / 2 - 0.2, (e0 + e1) / 2 + 0.2, 0, proud + 0.24, y + dh + 0.44, y + dh + 0.48, DARK, ''); self.pool(*self.xz(T, (e0 + e1) / 2, 1.2), 1.9, WARM, 0.24)
        hold(1.0)
        if name: self.neon(T, L / 2, proud, y + dh + 0.62, name, 0.45, neon, solid=mixed(neon, 0x232838, 0.72))
        return T

    def box(self, x, z, deg, col=0x5f86b0, l=6.06, words=None, open_=False, seed='c', neon=None):
        """A shipping container: ribbed sides, its doors' bars; words: a painted side (streetart.py); open_: its doors swung wide on a lit store of tyres."""
        T = self.T(x, z, deg); F = T.small(); a, b, h = l / 2, 1.22, 2.6; lo, y = self.foot(T, -a, a, -b, b); hold(0.55); t = y + h
        T.box('metal', -a, a, -b, b, lo - 0.2, t, col, 'b' if not open_ else 'be')
        for s in (-1, 1):
            if words is None or s < 0:
                for i in range(int(l / 0.56)): e = -a + 0.2 + i * 0.56; F.box('metal', e, e + 0.28, *sorted((s * b, s * (b + 0.035))), y + 0.15, t - 0.12, dim(col, 1.05), 'bn' if s > 0 else 'bs')
            for q in (y + 0.06, t - 0.06): T.box('metal', -a, a, *sorted((s * b, s * (b + 0.045))), q - 0.06, q + 0.06, dim(col, 0.85), 'n' if s > 0 else 's')
        for s in (-1, 1):
            for e in (-a, a): T.box('metal', e - 0.05, e + 0.05, s * b - 0.05, s * b + 0.05, lo - 0.1, t + 0.02, dim(col, 0.8), 'b')
        if words is not None: from blocks import mural; hold(0.6); mural(self.k, lambda s, o, q: (*T.P(s - a, b + 0.045 + o), q), T.D((0, 1, 0)), 0.12, l - 0.12, y + 0.14, t - 0.14, seed=f'{words}{seed}', near=self.f)
        hold(0.55)
        if open_:
            for s in (-1, 1): D = T.turn((a, s * b), s * 105); D.box('metal', -0.02, 0.03, *sorted((0, -s * 1.2)), y + 0.1, t - 0.1, dim(col, 0.92), '')
            hold(0.3); T.face('lamp', [(a - 0.02, -b + 0.1, t - 0.12), (a - 0.02, b - 0.1, t - 0.12), (-a + 0.1, b - 0.1, t - 0.12), (-a + 0.1, -b + 0.1, t - 0.12)], 0xffe9c8, (0, 0, -1), True); hold(1.0)
            for s in (-1, 1): T.face('metal', [(-a + 0.1, s * (b - 0.06), y + 0.05), (a, s * (b - 0.06), y + 0.05), (a, s * (b - 0.06), t), (-a + 0.1, s * (b - 0.06), t)], dim(col, 0.8), (0, -s, 0))
            T.face('metal', [(-a + 0.1, -b, y + 0.05), (-a + 0.1, b, y + 0.05), (-a + 0.1, b, t), (-a + 0.1, -b, t)], dim(col, 0.7), (1, 0, 0)); T.face('wood', [(-a, -b, y + 0.05), (a, -b, y + 0.05), (a, b, y + 0.05), (-a, b, y + 0.05)], 0x8f7a63, (0, 0, 1)); [self.tyres(*self.xz(T, a - 0.6 - i * 0.7, s * 0.8), n=6 + i, solid=False) for i in range(3) for s in (-1, 1)]; self.pool(*self.xz(T, a + 1.4, 0), 2.0, WARM, 0.3)
        else:
            for v in (-0.85, -0.3, 0.3, 0.85): F.tube('metal', [(a + 0.05, v, y + 0.1), (a + 0.05, v, t - 0.1)], 0.018, 0xd6d8dc, 4)
        hold(1.0)
        if neon: self.tube(T, [(-a, b + 0.08, t + 0.04), (a, b + 0.08, t + 0.04)], neon)
        self.solid(T, -a, a, -b, b, t)

    def flatbed(self, x, z, deg, l=5.2, col=0xb9bcc0):
        """A car trailer with its ramps; a car on it goes in the list of parked cars, 0.62 up. Its length lies along u, the bar to +u."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); a = l / 2; q = y + 0.56
        for s in (-1, 1):
            T.box('metal', -a, a, *sorted((s * 0.62, s * 1.0)), q - 0.03, q + 0.03, col, ''); T.box('metal', -a, a, *sorted((s * 1.0, s * 1.05)), q - 0.1, q + 0.05, dim(col, 0.85), ''); T.box('metal', -0.9, 0.9, *sorted((s * 1.05, s * 1.27)), q + 0.12, q + 0.15, dim(col, 0.9), '')
            for u in (-0.38, 0.38): self.wheel(F, u, s * 1.16, y + 0.28, 0.28, 0.17, spokes=0)
            F.bar('metal', (a, s * 0.7, q), (a + 1.35, 0, q), 0.08, 0.1, dim(col, 0.8)); hold(0.4); F.box('paint', -a - 0.03, -a, *sorted((s * 0.75, s * 1.0)), q - 0.12, q - 0.02, 0xd8453f, ''); hold(1.0)
        for u in (-a + 0.1, -a / 2, 0, a / 2, a - 0.1): F.box('metal', u - 0.04, u + 0.04, -0.62, 0.62, q - 0.06, q, dim(col, 0.8), '')
        F.lathe('metal', a + 1.0, 0.12, [(0.09, y), (0.09, y + 0.12), (0.025, y + 0.13), (0.025, y + 0.75)], STEEL, 7); F.lathe('metal', a + 0.7, 0, [(0.08, q), (0.08, q + 0.35), (0.12, q + 0.36), (0.12, q + 0.42)], 0x55565e, 8); self.solid(T, -a, a, -1.1, 1.1, q)
        return q + 0.03 - y

    # ---- a breaker's yard
    def wreck(self, x, z, deg, col=0x9a5b52, y=None, kind='saloon', crush=0.0, bonnet=True, solid=True):
        """A car's shell without its wheels and glass, some 160 triangles, its nose to +u; y: its sills' height (None: on the ground); crush 0..0.5 its roof pressed in."""
        T = self.T(x, z, deg); g = self.gy(T); y = g + 0.02 if y is None else y; q = lambda i, j=0: noise(i, x + z, j); hold(0.5)
        P = {'saloon': [(-2.08, .50, .80, .80), (-1.98, .74, .83, .83), (-1.15, .80, .84, .86), (-0.72, 1.28, .60, .88), (0.38, 1.30, .60, .88), (0.98, .82, .82, .88), (1.95, .68, .78, .84), (2.08, .46, .74, .78)],
             'hatch': [(-1.82, .52, .78, .80), (-1.76, .82, .80, .82), (-1.42, 1.26, .58, .84), (0.32, 1.30, .58, .86), (0.92, .82, .80, .86), (1.72, .66, .76, .82), (1.84, .46, .72, .76)],
             'van': [(-2.1, .5, .82, .84), (-2.08, 1.72, .74, .85), (1.35, 1.74, .74, .86), (1.92, .98, .80, .86), (2.12, .72, .78, .82), (2.14, .46, .74, .78)]}[kind]
        R = [(u, y + 0.16 + (h - (h - 0.8) * crush * (1.4 - 0.8 * q(i)) if h > 0.95 else h) + 0.03 * (q(i, 1) - 0.5), wt, wb) for i, (u, h, wt, wb) in enumerate(P)]; dirt = lambda u, v, e: mixed(mixed(col, RUST, 0.75 if q(int(u * 2.3) + 40, int(v * 3)) > 0.62 else 0.12), 0x5c4a40, max(0.0, 0.5 - (e - y)) * 0.8)
        for i, (A, B) in enumerate(zip(R, R[1:])):
            glass = abs(A[1] - B[1]) > 0.3 * (1 - crush) and max(A[1], B[1]) - y > 1.1; mid = 0.8 + y + 0.16 - 0.16
            glass = glass and not (kind == 'van' and i == 0); T.face('paint' if not glass else 'metal', [(A[0], -A[2], A[1]), (B[0], -B[2], B[1]), (B[0], B[2], B[1]), (A[0], A[2], A[1])], 0x201e26 if glass else dirt, (B[1] < A[1] and 0.4 or -0.4 if glass else 0, 0, 1))
            for s in (-1, 1):
                w0, w1 = min(A[1], y + 0.92), min(B[1], y + 0.92)
                T.face('paint', [(A[0], s * A[3], y + 0.14), (B[0], s * B[3], y + 0.14), (B[0], s * (B[3] if B[1] > w1 else B[2]), w1), (A[0], s * (A[3] if A[1] > w0 else A[2]), w0)], dirt, (0, s, 0))
                if A[1] > w0 + 0.02 or B[1] > w1 + 0.02: T.face('metal', [(A[0], s * (A[3] if A[1] > w0 else A[2]), w0), (B[0], s * (B[3] if B[1] > w1 else B[2]), w1), (B[0], s * B[2], B[1]), (A[0], s * A[2], A[1])], dirt if kind == 'van' and B[0] < 1.4 else 0x24222b, (0, s, 0.2))
        for E, o in ((R[0], -1), (R[-1], 1)): T.face('paint', [(E[0], -E[2], y + 0.14), (E[0], E[2], y + 0.14), (E[0], E[2], E[1]), (E[0], -E[2], E[1])], lambda u, v, e: mixed(dirt(u, v, e), 0x24222b, 0.65 if e < y + 0.4 else 0), (o, 0, 0))
        T.face('metal', [(R[0][0], -0.8, y + 0.14), (R[-1][0], -0.76, y + 0.14), (R[-1][0], 0.76, y + 0.14), (R[0][0], 0.8, y + 0.14)], 0x24222b, (0, 0, -1)); F = T.small(); top = max(r[1] for r in R)
        for s in (-1, 1):
            for u in (-1.28, 1.32): u = u * (0.88 if kind == 'hatch' else 1); e = max(r[3] for r in R) + 0.006; pts = [(u + 0.34 * math.cos(math.pi * i / 6), s * e, y + 0.14 + 0.36 * math.sin(math.pi * i / 6)) for i in range(7)]; F.face('metal', pts, 0x1b1a20, (0, s, 0))
            hold(0.4); F.box('paint', -0.72, 0.62, *sorted((s * 0.6, s * 0.66)), top - 0.09, top - 0.03, col, '')          # (the gutter over the doors)
            if kind != 'van' and crush < 0.3: F.bar('paint', (-0.12, s * 0.87, y + 0.9), (-0.12, s * 0.62, top - 0.05), 0.07, 0.05, col)
            F.box('metal', R[-1][0] - 0.02, R[-1][0] + 0.012, *sorted((s * 0.34, s * 0.66)), y + 0.38, y + 0.54, 0x2b2930, 'w')
        hold(1.0)
        if solid: self.solid(T, R[0][0], R[-1][0], -0.86, 0.86, top)
        return top

    def stack(self, x, z, deg, n=3, seed=0):
        """Shells piled n high, each pressed flat by the ones over it."""
        c = (0x9a5b52, 0x6f86a0, 0xb8a37a, 0x7d8f78, 0x8d8a92, 0xa9773f, 0x5d6f86, 0xc0b6a4); y = None
        for i in range(n): j = int(noise(i, x, seed) * 97); y = self.wreck(x + 0.12 * (j % 5 - 2), z + 0.1 * (j % 3 - 1), deg + (j % 11 - 5) * 1.2 + (180 if j % 2 else 0), c[(j + i * 3) % 8], y, ('saloon', 'hatch', 'saloon', 'van')[j % 4] if i == n - 1 else ('saloon', 'hatch')[j % 2], 0.34 if i < n - 1 else 0.05, solid=i == n - 1) - 0.34
        T = self.T(x, z, deg); self.solid(T, -2.05, 2.05, -0.86, 0.86, y)

    def fence(self, pts, h=2.2, col=0x8f9ba6, gate=None, name=None, neon=AMBER, wire=False):
        """A yard's fence of ribbed sheets on steel posts along points (x, z); wire: of mesh instead."""
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / 2.5)); hold(0.6)
            for i in range(n):
                p, r = ((a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n)); T = self.T(p[0], p[1], math.degrees(math.atan2(r[1] - p[1], r[0] - p[0]))); l = L / n; g0, g1 = M.ground(*p), M.ground(*r); c = dim(col, 0.92 + 0.14 * noise(i, a[0])); F = T.small()
                if wire:
                    for s in (1, -1): T.face('mesh', [(0, 0, g0 + 0.05), (l, 0, g1 + 0.05), (l, 0, g1 + h), (0, 0, g0 + h)], 0xb9c2c8, (0, s, 0))
                else:
                    for j in range(9):                                   # (the ribs: light and dark strips, nothing standing out)
                        e0, e1, q = l * j / 9, l * (j + 1) / 9, lambda e: g0 + (g1 - g0) * e / l; m = dim(c, 1.04 if j % 2 else 0.86)
                        for s in (1, -1): T.face('metal', [(e0, s * 0.02, q(e0) + 0.06), (e1, s * 0.02, q(e1) + 0.06), (e1, s * 0.02, q(e1) + h), (e0, s * 0.02, q(e0) + h)], lambda u, v, e, m=m, g0=g0: mixed(m, RUST, 0.4 if e < g0 + 0.5 else 0.0), (0, s, 0))
                T.box('metal', -0.05, 0.05, -0.07, 0.07, g0 - 0.3, g0 + h + 0.08, 0x55565e, 'b')
            hold(1.0); self.S.wall(a, b, top=max(M.ground(*a), M.ground(*b)) + h, both=True)

    def flood(self, x, z, deg, h=8.0, heads=2, col=COOL, throw=9.0, k=0.3):
        """A tall mast with flood lights that look along +v, and their light on the ground there."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); hold(0.5); T.lathe('metal', 0, 0, [(0.2, y - 0.2), (0.2, y + 0.25), (0.1, y + 0.3), (0.07, y + h)], 0x8c929a, 8); T.box('metal', -0.45 * heads, 0.45 * heads, -0.04, 0.04, y + h - 0.1, y + h, 0x55565e, '')
        for i in range(heads):
            u = (i - (heads - 1) / 2) * 0.8; F.bar('metal', (u, 0.02, y + h - 0.02), (u, 0.3, y + h - 0.2), 0.5, 0.28, DARK); hold(0.15); T.face('lamp', [(u - 0.22, 0.2, y + h - 0.34), (u + 0.22, 0.2, y + h - 0.34), (u + 0.22, 0.42, y + h - 0.14), (u - 0.22, 0.42, y + h - 0.14)], col, (0, 0.7, -0.7), True); hold(0.5)
        hold(1.0); self.post(T, 0, 0, 0.22, h); self.pool(*self.xz(T, 0, throw), throw * 0.95, col, k, n=18, oval=1.25, deg=deg)

    # ---- two wheels
    def moped(self, x, z, deg, col=0x4f8fb0, lean=0.12):
        """A moped of the seventies on its stand, front to +u: step through frame, a saddle with its rack, a round lamp."""
        F = self.T(x, z, deg).small(); y = M.ground(x, z); L = lambda e: lean * (e - y); P = lambda u, q, v=0.0: (u, v + L(y + q), y + q); hold(0.45)
        for c in (-0.52, 0.55): self._ring(F, c, y, 0.26, 0.032, L)
        F.tube('paint', [P(-0.52, 0.27), P(-0.2, 0.42), P(0.05, 0.4), P(0.3, 0.55), P(0.36, 0.84)], 0.042, col, 6); F.tube('paint', [P(-0.2, 0.42), P(-0.18, 0.68)], 0.03, col, 5)
        for s in (-1, 1): F.tube('metal', [P(0.36, 0.84, s * 0.05), P(0.55, 0.27, s * 0.06)], 0.016, 0xd6d8dc, 5); F.tube('metal', [P(-0.52, 0.27, s * 0.06), P(-0.45, 0.62, s * 0.06), P(-0.75, 0.64, s * 0.06)], 0.012, 0xb9bcc0, 4); F.tube('metal', [P(0.34, 0.86, 0), P(0.32, 0.98, s * 0.12), P(0.2, 1.0, s * 0.29)], 0.012, 0xd6d8dc, 5); F.tube('paint', [P(0.2, 1.0, s * 0.29), P(0.1, 1.0, s * 0.31)], 0.018, RUBBER, 5)
        F.box('paint', -0.36, -0.06, L(y + 0.75) - 0.09, L(y + 0.75) + 0.09, y + 0.7, y + 0.78, 0x3b3035, ''); F.box('metal', -0.14, 0.16, L(y + 0.3) - 0.07, L(y + 0.3) + 0.07, y + 0.2, y + 0.38, 0x9aa1a8, ''); F.lathe('metal', 0.02, L(y + 0.45), [(0.055, y + 0.38), (0.06, y + 0.5)], 0x8b9098, 7)
        F.tube('metal', [P(0.08, 0.3, 0.1), P(0.0, 0.18, 0.11), P(-0.7, 0.24, 0.11)], 0.022, 0xd6d8dc, 5); F.lathe('metal', 0.44, L(y + 0.78), [(0.02, y + 0.71), (0.07, y + 0.74), (0.07, y + 0.85), (0.02, y + 0.88)], col, 7); hold(0.3); F.face('milk', [(0.515, L(y + 0.8) - 0.05, y + 0.75), (0.515, L(y + 0.8) + 0.05, y + 0.75), (0.515, L(y + 0.8) + 0.05, y + 0.85), (0.515, L(y + 0.8) - 0.05, y + 0.85)], 0xfff6dc, (1, 0, 0)); hold(1.0)
        for c, a0, a1 in ((-0.52, 0.6, 2.8), (0.55, 0.7, 2.3)): F.tube('paint', [P(c + 0.3 * math.cos(t), 0.27 + 0.3 * math.sin(t)) for t in (a0 + (a1 - a0) * i / 6 for i in range(7))], 0.03, col, 4)

    def bike(self, x, z, deg, col=0x8f3f46, lean=0.14, long=0.0):
        """A big motorcycle on its side stand, front to +u; long: a chopper's fork that much further out."""
        F = self.T(x, z, deg).small(); y = M.ground(x, z); L = lambda e: lean * (e - y); P = lambda u, q, v=0.0: (u, v + L(y + q), y + q); f = 0.78 + long; hold(0.45)
        self._ring(F, -0.72, y, 0.31, 0.075, L); self._ring(F, f, y, 0.32, 0.05, L); chrome = 0xd6d8dc
        for s in (-1, 1): F.tube('metal', [P(0.38, 0.92, s * 0.09), P(f, 0.32, s * 0.09)], 0.025, chrome, 5); F.tube('metal', [P(0.36, 0.95, 0), P(0.3, 1.12, s * 0.15), P(0.12, 1.1, s * 0.4)], 0.014, chrome, 5); F.tube('paint', [P(0.12, 1.1, s * 0.4), P(0.0, 1.09, s * 0.42)], 0.022, RUBBER, 5); F.tube('metal', [P(-0.72, 0.31, s * 0.13), P(-0.2, 0.36, s * 0.13)], 0.025, 0x55565e, 5); F.tube('metal', [P(-0.72, 0.36, s * 0.14), P(-0.52, 0.68, s * 0.14)], 0.03, chrome, 5)
        F.tube('paint', [P(-0.5, 0.62), P(-0.1, 0.6), P(0.36, 0.92), P(0.28, 0.4), P(-0.2, 0.28), P(-0.5, 0.62)], 0.028, DARK, 5)
        T = [(-0.12, 0.0, 0.82), (0.0, 0.13, 0.84), (0.25, 0.16, 0.9), (0.4, 0.04, 0.94)]                  # (the tank: rings across, drawn out along it)
        for (a, r, q), (b, s, e) in zip(T, T[1:]):
            for i in range(8): t0, t1 = 2 * math.pi * i / 8, 2 * math.pi * (i + 1) / 8; g = lambda u, w, c, t: P(u, c + w * 0.62 * math.sin(t), w * math.cos(t)); m = (t0 + t1) / 2; F.face('paint', [g(a, r, q, t0), g(a, r, q, t1), g(b, s, e, t1), g(b, s, e, t0)][0 if r else 1:], col, ((b - a) * (r - s), math.cos(m), math.sin(m)))
        for a, b, q, e, w in ((-0.55, -0.1, 0.7, 0.8, 0.14), (-0.8, -0.55, 0.76, 0.84, 0.1)): F.box('paint', a, b, L(y + q) - w, L(y + q) + w, y + q, y + e, 0x2f2a2e, '')
        F.box('metal', -0.2, 0.2, L(y + 0.4) - 0.13, L(y + 0.4) + 0.13, y + 0.28, y + 0.5, 0x8b9098, '')
        for s in (-1, 1): F.bar('metal', P(0.0, 0.48), P(s * 0.17, 0.72), 0.17, 0.13, chrome); F.tube('metal', [P(s * 0.15, 0.62, 0.12), P(s * 0.1 + 0.1, 0.36, 0.19), P(-0.3, 0.28, 0.2), P(-1.0, 0.3 + 0.05 * s, 0.2)], 0.034, chrome, 6)
        F.lathe('metal', 0.5, L(y + 0.9), [(0.03, y + 0.8), (0.09, y + 0.84), (0.09, y + 0.98), (0.03, y + 1.02)], chrome, 8); F.face('milk', [(0.595, L(y + 0.9) - 0.06, y + 0.85), (0.595, L(y + 0.9) + 0.06, y + 0.85), (0.595, L(y + 0.9) + 0.06, y + 0.97), (0.595, L(y + 0.9) - 0.06, y + 0.97)], 0xfff6dc, (1, 0, 0))
        for c, r, a0, a1 in ((-0.72, 0.38, 0.4, 2.9), (f, 0.37, 0.9, 2.4)): F.tube('paint', [P(c + r * math.cos(t), 0.32 + r * math.sin(t)) for t in (a0 + (a1 - a0) * i / 6 for i in range(7))], 0.05, col, 4)
        F.tube('metal', [P(-0.1, 0.3, -0.1), (-0.15, -0.3, y)], 0.014, DARK, 4); hold(1.0)

    def _ring(self, F, c, y, r, w, L):
        n = 14; Q = [(c + r * math.cos(2 * math.pi * i / n), r + w * 0.3 + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; F.tube('paint', [(a, L(y + b), y + b) for a, b in Q], w, RUBBER, 6); F.tube('metal', [(c + (a - c) * 0.84, L(y + b), y + r + (b - r) * 0.84) for a, b in Q[::2]], w * 0.5, 0xc9ccd2, 4)
        for i in range(5): t = 0.3 + math.pi * i / 5; F.bar('metal', (c + r * 0.84 * math.cos(t), L(y + r + r * 0.84 * math.sin(t)), y + r + r * 0.84 * math.sin(t)), (c - r * 0.84 * math.cos(t), L(y + r - r * 0.84 * math.sin(t)), y + r - r * 0.84 * math.sin(t)), 0.012, 0.012, 0xc9ccd2, skip='az')

    # ---- other things with a mood
    def pump(self, x, z, deg, col=0xd9584f, globe=0xfff2d2):
        """A petrol pump of the late fifties: a square cabinet, its colour below and cream above a chrome belt, a clock face, a lit crown as wide as itself, its hose.
        (Never a round globe over round shoulders: two of those side by side read as two people from across a car park.)"""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); T.box('concrete', -0.45, 0.45, -0.35, 0.35, y - 0.2, y + 0.12, 0xb5b0a7); hold(0.45); T.box('paint', -0.33, 0.33, -0.21, 0.21, y + 0.12, y + 0.98, col, 'b'); T.box('paint', -0.33, 0.33, -0.21, 0.21, y + 0.98, y + 1.68, 0xf4ecdc, 'b')
        F.box('metal', -0.345, 0.345, -0.225, 0.225, y + 0.95, y + 1.01, 0xdfe3e8, 'b'); F.box('metal', -0.36, 0.36, -0.24, 0.24, y + 1.66, y + 1.71, 0xdfe3e8, 'b')
        for s in (-1, 1):
            F.face('metal', [(0.23 * math.cos(2 * math.pi * i / 14) * s, s * 0.216, y + 1.33 + 0.23 * math.sin(2 * math.pi * i / 14)) for i in range(14)], 0xdfe3e8, (0, s, 0)); F.face('milk', [(0.2 * math.cos(2 * math.pi * i / 12) * s, s * 0.222, y + 1.33 + 0.2 * math.sin(2 * math.pi * i / 12)) for i in range(12)], 0xffffff, (0, s, 0))
            F.bar('metal', (0, s * 0.23, y + 1.33), (0.09, s * 0.23, y + 1.45), 0.012, 0.02, DARK); F.box('paint', -0.24, 0.24, *sorted((s * 0.21, s * 0.222)), y + 0.4, y + 0.8, WHITE, 'n' if s > 0 else 's')
        hold(0.15); T.box('lamp', -0.31, 0.31, -0.13, 0.13, y + 1.71, y + 1.95, globe, 'b'); hold(0.45); F.box('metal', -0.33, 0.33, -0.15, 0.15, y + 1.95, y + 1.99, 0xdfe3e8, 'b'); hold(1.0)
        F.tube('paint', [(0.33, 0, y + 1.1), (0.53, 0.05, y + 0.7), (0.45, 0.1, y + 0.3), (0.38, 0.12, y + 0.75), (0.36, 0.1, y + 0.95)], 0.022, RUBBER, 5); F.bar('metal', (0.36, 0.1, y + 0.93), (0.38, 0.16, y + 1.12), 0.03, 0.03, STEEL); self.S.post(x, z, 0.4, y + 1.8); self.pool(x, z, 2.0, globe, 0.18)

    def speakers(self, x, z, deg, n=2, col=0x2f3038):
        """A stack of loudspeakers."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T)
        for i in range(n):
            e = y + i * 0.95; T.box('paint', -0.42, 0.42, -0.35, 0.35, e, e + 0.93, col, 'b')
            for q, r in ((0.32, 0.27), (0.74, 0.12)): F.face('metal', [(r * math.cos(2 * math.pi * j / 12), 0.355, e + q + r * math.sin(2 * math.pi * j / 12)) for j in range(12)], 0x55565e, (0, 1, 0)); F.face('paint', [(r * 0.45 * math.cos(2 * math.pi * j / 8), 0.362, e + q + r * 0.45 * math.sin(2 * math.pi * j / 8)) for j in range(8)], 0x1f2026, (0, 1, 0))
        self.S.post(x, z, 0.45, y + n * 0.95)

    def boombox(self, x, z, deg, y=None, col=0x8f8bb0):
        F = self.T(x, z, deg).small(); y = M.ground(x, z) if y is None else y; F.box('paint', -0.3, 0.3, -0.07, 0.07, y, y + 0.28, col, ''); F.tube('metal', [(-0.24, 0, y + 0.28), (-0.24, 0, y + 0.36), (0.24, 0, y + 0.36), (0.24, 0, y + 0.28)], 0.012, DARK, 4)
        for s in (-1, 1): F.face('paint', [(s * 0.19 + 0.09 * math.cos(2 * math.pi * j / 10), 0.075, y + 0.13 + 0.09 * math.sin(2 * math.pi * j / 10)) for j in range(10)], 0x26262c, (0, 1, 0))
        hold(0.2); F.box('lamp', -0.07, 0.07, 0.07, 0.075, y + 0.19, y + 0.23, CYAN, 'n', True); hold(1.0)

    def under(self, x, z, deg, col=PINK, k=0.5, l=4.4, w=1.8):
        """Neon light under a parked car (deg: its yaw in the list of parked cars, 0 north, clockwise)."""
        self.pool(x, z, w * 0.82, col, k, 16, oval=l / w, deg=deg - 90)

    def cooler(self, x, z, deg, col=0x5f9fc0): F = self.T(x, z, deg).small(); y = M.ground(x, z); hold(0.5); F.box('paint', -0.27, 0.27, -0.17, 0.17, y, y + 0.32, col, 'b'); F.box('paint', -0.285, 0.285, -0.185, 0.185, y + 0.32, y + 0.39, WHITE, ''); hold(1.0)

    def rubbish(self, x, z, col=0x6f8f72): T = self.T(x, z); y = self.gy(T); T.lathe('metal', 0, 0, [(0.22, y), (0.26, y + 0.75), (0.27, y + 0.78), (0.2, y + 0.8)], col, 10); self.S.post(x, z, 0.28, y + 0.8)

    def mural(self, a, b, h, seed='m', y=None, proud=0.06, low=0.1):
        """A wall the map has, painted over from (x, z) a to b (a on the left of whoever looks at it), h metres high."""
        from blocks import mural
        L = math.hypot(b[0] - a[0], b[1] - a[1]); T = self.T(a[0], a[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); y = max(M.ground(*a), M.ground(*b)) if y is None else y; hold(0.6); mural(self.k, lambda s, o, q: (*T.P(s, proud + o), q), T.D((0, 1, 0)), 0.0, L, y + low, y + h, seed=seed, near=self.f); hold(1.0)

    def wall(self, pts, h=2.4, seed='w', inside=None, cap=0xb9b4ab):
        """A concrete wall standing by itself along points (x, z), painted on both sides."""
        from blocks import mural
        for i, (a, b) in enumerate(zip(pts, pts[1:])):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); T = self.T(a[0], a[1], math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); g = [self.gy(T, L * j / 8) for j in range(9)]; y0, y1 = min(g) - 0.4, max(g) + h; T.box('concrete', 0, L, -0.13, 0.13, y0, y1, 0xb5b0a7, 'b'); T.box('concrete', -0.05, L + 0.05, -0.18, 0.18, y1, y1 + 0.08, cap, ''); hold(0.6)
            for s in (1, -1): mural(self.k, (lambda e, o, q, s=s: (*T.P(e if s > 0 else L - e, s * (0.14 + o)), q)), T.D((0, s, 0)), 0.1, L - 0.1, max(g) + 0.1, y1 - 0.06, seed=f'{seed}{i}{s}', near=self.f)
            hold(1.0); self.S.wall(a, b, top=y1, both=True)

    def done(self):
        n = lambda K: sum(len(q.p) - 2 for q in K.f); self.k.shade(1.4, 18, 0.7, others=[self.f]); self.f.shade(0.5, 8, 0.5, others=[self.k]); print(self.name, dict(main=n(self.k), fine=n(self.f), light=n(self.g)), 'triangles', flush=True); self.S.save({m: K for m, K in (('main', self.k), ('fine', self.f), ('light', self.g)) if K.f})
