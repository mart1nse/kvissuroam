"""House fronts with real depth, from a recipe measured on street photos (tools/tln/elevation.py draws a photo square on to
its wall with a metre grid over it): Martin, 22 Dec 2026: "house fronts, real color, texture, 3d depth etc etc".

A Front stands on one wall of the map's house (its laser scanned body, LOD2): a and b are the wall's ends on the ground as
seen from the street, a on the left. It is a shell `proud` metres before that wall: the openings are cut through it, so
the glass lies back by the wall's own thickness, and what stands out (casings, sills, hoods, pilasters, cornices) stands
out. s is metres along it from a, y the map's height, o metres out from the shell's face.

    f = Front(k, a, b, top=[(0, 28.8), (8.6, 44.1), ...], y0=14.6, col=0xe6dcc4)
    f.win(4.8, 1.9, 29.2, 31.2, panes=(4, 3), case=0.15)
    f.cornice(0, f.L, 28.6)
    f.done()                                          # the wall itself, with its openings

Nothing here is a picture: each part takes the grain or the stones of its material (parts.py GRAIN).
"""
import math

import bpy

from parts import dim, mixed, soft

GLASS = (0x46566a, 0x3d4a5e, 0x52647a, 0x4a5f73, 0x3a4456)          # (each window its own: what stands behind it)
WARM = (0xffd29a, 0xffc786, 0xffdcae)
N_ARC = 7


def arc(w, rise, kind):
    """An opening's head from its left spring to its right: [(ds, dy)...], ds from the opening's middle."""
    h = w / 2
    if kind == 'round': return [(-h * math.cos(math.pi * i / (N_ARC + 1)), rise * math.sin(math.pi * i / (N_ARC + 1))) for i in range(N_ARC + 2)]
    if kind == 'seg':
        R = (h * h + rise * rise) / (2 * rise); a = math.asin(min(1, h / R))
        return [(R * math.sin(-a + 2 * a * i / (N_ARC - 2)), R * math.cos(-a + 2 * a * i / (N_ARC - 2)) - (R - rise)) for i in range(N_ARC - 1)]
    if kind == 'point':                                  # two arcs that meet in a point
        R = (h * h + rise * rise) / (2 * h); c = R - h; t = math.asin(min(1, rise / R))
        L = [(c - R * math.cos(t * i / 5), R * math.sin(t * i / 5)) for i in range(6)]
        return L + [(-x, y) for x, y in L[-2::-1]]
    raise ValueError(kind)


class Front:
    def __init__(self, k, a, b, top, y0, col, part='plaster', proud=0.18, yg=None, foot=0.84, seed=1, lit=0.12):
        self.k, self.a, self.b, self.col, self.part, self.proud = k, a, b, col, part, proud
        self.L = math.hypot(b[0] - a[0], b[1] - a[1]); self.d = ((b[0] - a[0]) / self.L, (b[1] - a[1]) / self.L)
        self.n = (-self.d[1], self.d[0])                 # out, to whoever sees a on the left
        self.top = top if isinstance(top, list) else [(0.0, top), (self.L, top)]
        self.y0 = y0; self.yg = yg or (lambda s: y0); self.foot = foot
        self.o, self.ys, self.zones = [], [], []
        import random
        self.rnd = random.Random(seed); self.lit = lit

    # ---- places
    def P(self, s, o, y): return (self.a[0] + self.d[0] * s + self.n[0] * (o + self.proud), self.a[1] + self.d[1] * s + self.n[1] * (o + self.proud), y)
    def dirs(self): return (self.n[0], self.n[1], 0), (self.d[0], self.d[1], 0), (-self.d[0], -self.d[1], 0)
    def topat(self, s):
        T = self.top
        if s <= T[0][0]: return T[0][1]
        for (s0, y0), (s1, y1) in zip(T, T[1:]):
            if s <= s1: return y0 + (y1 - y0) * (s - s0) / (s1 - s0) if s1 - s0 > 1e-6 else max(y0, y1)
        return T[-1][1]

    def quad(self, part, pts, col, out, lit=False): self.k.face(part, [self.P(*p) for p in pts], col, out, lit)

    def box(self, part, s0, s1, o0, o1, y0, y1, col, skip='b', lit=False):
        """A box on the front; skip: l r (its ends), b t, w (its face)."""
        N, E, W = self.dirs()
        if 'w' not in skip: self.quad(part, [(s0, o1, y0), (s1, o1, y0), (s1, o1, y1), (s0, o1, y1)], col, N, lit)
        if 'l' not in skip: self.quad(part, [(s0, o0, y0), (s0, o1, y0), (s0, o1, y1), (s0, o0, y1)], col, W, lit)
        if 'r' not in skip: self.quad(part, [(s1, o0, y0), (s1, o1, y0), (s1, o1, y1), (s1, o0, y1)], col, E, lit)
        if 't' not in skip: self.quad(part, [(s0, o0, y1), (s1, o0, y1), (s1, o1, y1), (s0, o1, y1)], col, (0, 0, 1), lit)
        if 'b' not in skip: self.quad(part, [(s0, o0, y0), (s1, o0, y0), (s1, o1, y0), (s0, o1, y0)], col, (0, 0, -1), lit)

    # ---- openings
    def cut(self, s, w, y0, y1, head=None, rise=0, depth=0.16, reveal=None, floor=True):
        """An opening w wide round s, from y0 to y1 (its head's top); returns it (what fills it is drawn by its caller)."""
        o = dict(s0=s - w / 2, s1=s + w / 2, s=s, w=w, y0=y0, y1=y1, sp=y1 - (rise if head else 0), arc=[(s + x, y1 - rise + y) for x, y in arc(w, rise, head)] if head else None, depth=depth)
        self.o.append(o)
        N, E, W = self.dirs(); c = reveal if reveal is not None else dim(self.col, 0.97); p = self.part if reveal is None else 'plaster'; D = -depth
        self.quad(p, [(o['s0'], 0, y0), (o['s0'], D, y0), (o['s0'], D, o['sp']), (o['s0'], 0, o['sp'])], c, E)
        self.quad(p, [(o['s1'], 0, y0), (o['s1'], D, y0), (o['s1'], D, o['sp']), (o['s1'], 0, o['sp'])], c, W)
        if floor: self.quad(p, [(o['s0'], 0, y0), (o['s1'], 0, y0), (o['s1'], D, y0), (o['s0'], D, y0)], c, (0, 0, 1))
        if head:
            for (a, ya), (b, yb) in zip(o['arc'], o['arc'][1:]):
                m = (a + b) / 2 - s; self.quad(p, [(a, 0, ya), (b, 0, yb), (b, D, yb), (a, D, ya)], dim(c, 0.95), (-m * self.d[0], -m * self.d[1], -max(0.2, rise * 0.8)))
        else: self.quad(p, [(o['s0'], 0, y1), (o['s1'], 0, y1), (o['s1'], D, y1), (o['s0'], D, y1)], dim(c, 0.92), (0, 0, -1))
        return o

    def headat(self, o, s):
        if not o['arc']: return o['y1']
        A = o['arc']
        for (a, ya), (b, yb) in zip(A, A[1:]):
            if s <= b: return ya + (yb - ya) * (s - a) / (b - a) if b > a else max(ya, yb)
        return A[-1][1]

    def pane(self, o, s0, s1, y0, y1, d, col, part='glass', lit=False):
        """The part of an opening's face between two uprights and two heights, d metres back, under its head."""
        N = self.dirs()[0]; ss = [s0, *[a for a, _ in (o['arc'] or []) if s0 + 1e-3 < a < s1 - 1e-3], s1]
        if not o['arc'] or y1 <= o['sp'] + 1e-6: ss = [s0, s1]
        for a, b in zip(ss, ss[1:]):
            ya, yb = min(y1, self.headat(o, a)), min(y1, self.headat(o, b))
            if max(ya, yb) <= y0 + 1e-3: continue
            q = [(a, -d, y0), (b, -d, y0), (b, -d, max(yb, y0)), (a, -d, max(ya, y0))]
            if yb <= y0 + 1e-3: q = [q[0], q[1], q[3]]
            elif ya <= y0 + 1e-3: q = [q[0], q[1], q[2]]
            self.quad(part, q, col, N, lit)

    def bars(self, o, d, face, col, uprights=(), rails=(), fw=0.06, part='metal'):
        """A frame in an opening: round its edge, and uprights (s, width) and rails (y, height), standing from the glass (d back) to `face` back."""
        N, E, W = self.dirs()
        def up(a, b, y0, y1s, sides):
            for (x0, x1) in ((a, b),):
                t0, t1 = min(y1s, self.headat(o, x0)), min(y1s, self.headat(o, x1))
                self.quad(part, [(x0, -face, y0), (x1, -face, y0), (x1, -face, t1), (x0, -face, t0)], col, N)
                if 'e' in sides: self.quad(part, [(x1, -face, y0), (x1, -d, y0), (x1, -d, t1), (x1, -face, t1)], col, E)
                if 'w' in sides: self.quad(part, [(x0, -face, y0), (x0, -d, y0), (x0, -d, t0), (x0, -face, t0)], col, W)
        def rail(a, b, y0, y1, sides='tb'):
            self.quad(part, [(a, -face, y0), (b, -face, y0), (b, -face, y1), (a, -face, y1)], col, N)
            if 't' in sides: self.quad(part, [(a, -face, y1), (b, -face, y1), (b, -d, y1), (a, -d, y1)], col, (0, 0, 1))
            if 'b' in sides: self.quad(part, [(a, -face, y0), (b, -face, y0), (b, -d, y0), (a, -d, y0)], col, (0, 0, -1))
        s0, s1, y0, y1 = o['s0'], o['s1'], o['y0'], o['y1']
        up(s0, s0 + fw, y0, o['sp'], 'e'); up(s1 - fw, s1, y0, o['sp'], 'w'); rail(s0 + fw, s1 - fw, y0, y0 + fw, 't')
        if o['arc']:
            m, h = o['s'], o['sp']
            In = [(m + (a - m) * (1 - 2 * fw / o['w']), h + (y - h) * (1 - fw / max(0.2, y1 - h))) for a, y in o['arc']]
            for (p, q, r, t) in zip(o['arc'], o['arc'][1:], In, In[1:]): self.quad(part, [(p[0], -face, p[1]), (q[0], -face, q[1]), (t[0], -face, t[1]), (r[0], -face, r[1])], col, N)
        else: rail(s0 + fw, s1 - fw, y1 - fw, y1, 'b')
        for s, w in uprights: up(s - w / 2, s + w / 2, y0 + fw, y1 - (0 if o['arc'] else fw), 'we')
        for y, h in rails:
            if y < o['sp']: rail(s0 + fw, s1 - fw, y - h / 2, y + h / 2)
            else:
                xs = [a for a, ya in o['arc'] if ya >= y]
                if len(xs) > 1: rail(xs[0], xs[-1], y - h / 2, y + h / 2)

    def glaze(self, o, d, tone=None, lit=None, curtain=None, y0=None, y1=None):
        """What an opening shows: dark glass a shade paler high up, the room's light, a curtain at its sides."""
        c = tone if tone is not None else self.rnd.choice(GLASS); lit = self.rnd.random() < self.lit if lit is None else lit
        lo, hi = o['y0'] if y0 is None else y0, o['y1'] if y1 is None else y1; m = lo + (hi - lo) * 0.55
        if lit:
            w = self.rnd.choice(WARM)
            f = lambda u, v, y: dim(mixed(w, 0xd98f54, 0.55), 0.62) if y < lo + 0.02 else dim(w, 0.86) if y < hi - 0.02 else dim(w, 0.7)
            self.pane(o, o['s0'], o['s1'], lo, m, d, f, 'lamp', True); self.pane(o, o['s0'], o['s1'], m, hi, d, f, 'lamp', True)
        else:
            f = lambda u, v, y: dim(c, 0.72) if y < lo + 0.02 else c if y < hi - 0.02 else dim(c, 1.25)
            self.pane(o, o['s0'], o['s1'], lo, m, d, f); self.pane(o, o['s0'], o['s1'], m, hi, d, f)
        if curtain is None: curtain = self.rnd.random() < 0.6
        if curtain and o['w'] < 2.6:
            cw = o['w'] * self.rnd.uniform(0.13, 0.24); cc = dim(self.rnd.choice((0xe9e4da, 0xddd6cc, 0xe6dccb)), 0.82 if lit else 0.55)
            for a, b in ((o['s0'], o['s0'] + cw), (o['s1'] - cw, o['s1'])): self.pane(o, a, b, lo, hi, d - 0.012, cc, 'plaster')

    def win(self, s, w, y0, y1, panes=(2, 3), head=None, rise=0.2, frame=0xf1eee6, fw=0.06, mull=0.09, trans=None, depth=0.15, case=0.0, cc=0xf0ebdf, cp=0.035, sill=0xb9b3a8, hood=None, hc=None, tone=None, lit=None, curtain=None, bar=0.03, reveal=None):
        """A window: panes (across, up), a thick upright in its middle (mull), a thick rail at `trans` of its height; case: the
        width of the painted or stone band round it; sill: its colour or None; hood: 'flat', 'tri', 'seg' over it."""
        o = self.cut(s, w, y0, y1, head, rise, depth, reveal); nx, ny = panes; h = o['y1'] - y0
        self.glaze(o, depth, tone, lit, curtain)
        ups = [(o['s0'] + w * i / nx, mull if nx % 2 == 0 and i == nx // 2 else bar) for i in range(1, nx)]
        rails = [(y0 + h * j / ny, bar) for j in range(1, ny)] if trans is None else [(y0 + h * trans, mull)] + [(y0 + h * trans * j / (ny - 1), bar) for j in range(1, ny - 1)]
        self.bars(o, depth, depth - 0.055, frame, ups, rails, fw)
        if case: self.casing(o, case, cc, cp, bottom=sill is None)
        if sill is not None: self.sill(o['s0'] - case - 0.04, o['s1'] + case + 0.04, y0, sill)
        if hood: self.hood(o['s0'] - case - 0.1, o['s1'] + case + 0.1, y1 + case + 0.12, hood, hc if hc is not None else cc)
        return o

    def casing(self, o, w, col, p=0.035, part=None, bottom=False):
        N, E, W = self.dirs(); part = part or self.part; s0, s1, y0 = o['s0'], o['s1'], o['y0']; b = w if bottom else 0
        self.box(part, s0 - w, s0, 0, p, y0 - b, o['sp'], col, 'b' if not bottom else ''); self.box(part, s1, s1 + w, 0, p, y0 - b, o['sp'], col, 'b' if not bottom else '')
        if bottom: self.box(part, s0, s1, 0, p, y0 - w, y0, col, 'lr')
        if not o['arc']: self.box(part, s0 - w, s1 + w, 0, p + 0.005, o['y1'], o['y1'] + w, col, ''); return
        m, h = o['s'], o['sp']; R = o['arc']; hw = o['w'] / 2; Out = []
        for i, (a, y) in enumerate(R):                                  # (out along the head's own way out)
            p0, p1 = R[max(0, i - 1)], R[min(len(R) - 1, i + 1)]; dx, dy = p1[0] - p0[0], p1[1] - p0[1]; l = math.hypot(dx, dy) or 1
            nx, ny = -dy / l, dx / l
            if i in (0, len(R) - 1): nx, ny = (-1 if i == 0 else 1), 0
            Out.append((a + nx * w, y + ny * w))
        for p0, p1, q0, q1 in zip(R, R[1:], Out, Out[1:]):
            self.quad(part, [(p0[0], p, p0[1]), (p1[0], p, p1[1]), (q1[0], p, q1[1]), (q0[0], p, q0[1])], col, N)
            mx = (q0[0] + q1[0]) / 2 - m
            self.quad(part, [(q0[0], 0, q0[1]), (q1[0], 0, q1[1]), (q1[0], p, q1[1]), (q0[0], p, q0[1])], col, (mx * self.d[0], mx * self.d[1], max(0.3, (q0[1] + q1[1]) / 2 - h)))

    def sill(self, s0, s1, y, col, p=0.09, h=0.06):
        N = self.dirs()[0]
        self.box('metal', s0, s1, 0, p, y - h, y, col, '')

    def hood(self, s0, s1, y, kind, col, p=0.16):
        """A small cornice over an opening; 'tri' and 'seg' with a pediment on it."""
        self.mould(s0, s1, y, [(0.02, 0), (0.05, 0.05), (p, 0.1), (p, 0.17), (0.0, 0.2)], col)
        if kind == 'flat': return
        N = self.dirs()[0]; m, w = (s0 + s1) / 2, (s1 - s0) / 2; h = w * (0.42 if kind == 'tri' else 0.36); yb = y + 0.19
        A = [(s0, yb), (m, yb + h), (s1, yb)] if kind == 'tri' else [(m + x, yb + yy) for x, yy in arc(2 * w, h, 'seg')]
        for (a, ya), (b, y1) in zip(A, A[1:]):
            self.quad('plaster', [(a, 0.04, yb), (b, 0.04, yb), (b, 0.04, y1), (a, 0.04, ya)] if ya > yb + 1e-3 and y1 > yb + 1e-3 else [(a, 0.04, yb), (b, 0.04, yb), (b, 0.04, y1)] if ya <= yb + 1e-3 else [(a, 0.04, yb), (b, 0.04, yb), (a, 0.04, ya)], dim(col, 0.94), N)
            self.slope('plaster', a, ya, b, y1, 0.09, p, col)

    def slope(self, part, a, ya, b, yb, t, p, col, o0=0.0):
        """A bar t thick lying along a rake from (a, ya) to (b, yb), p proud (a gable's coping, a pediment's edge)."""
        N, E, W = self.dirs(); l = math.hypot(b - a, yb - ya); ux, uy = (b - a) / l, (yb - ya) / l; nx, ny = -uy * t, ux * t
        up = (nx * self.d[0], nx * self.d[1], ny)
        self.quad(part, [(a, p, ya), (b, p, yb), (b + nx, p, yb + ny), (a + nx, p, ya + ny)], col, N)
        self.quad(part, [(a + nx, o0, ya + ny), (b + nx, o0, yb + ny), (b + nx, p, yb + ny), (a + nx, p, ya + ny)], col, up)
        self.quad(part, [(a, o0, ya), (b, o0, yb), (b, p, yb), (a, p, ya)], dim(col, 0.9), tuple(-q for q in up))
        for e, ye, sg in ((a, ya, -1), (b, yb, 1)): self.quad(part, [(e, o0, ye), (e, p, ye), (e + nx, p, ye + ny), (e + nx, o0, ye + ny)], col, (sg * self.d[0], sg * self.d[1], 0))

    def door(self, s, w, y0, y1, head=None, rise=0.3, col=0x6b4a3a, leaves=2, light=0.0, frame=0xf1eee6, depth=0.24, case=0.0, cc=0xf0ebdf, cp=0.05, kind='panel', steps=0, sc=0xb9b3a8, hood=None):
        """A door: leaves with raised panels ('panel'), upright boards ('plank') or glass ('glass'); light: the share of its height that is a fanlight."""
        o = self.cut(s, w, y0, y1, head, rise, depth); N, E, W = self.dirs(); yl = y0 + (y1 - y0) * (1 - light) if light else y1
        if light: self.glaze(o, depth, curtain=False, y0=yl)
        if kind == 'glass':
            self.glaze(o, depth, y1=yl, curtain=False, lit=True if self.rnd.random() < 0.6 else False)
            self.bars(o, depth, depth - 0.05, frame, [(o['s0'] + w * i / leaves, 0.09) for i in range(1, leaves)], [(yl, 0.09)] if light else [], 0.08)
            self.pane(o, o['s0'], o['s1'], y0, y0 + 0.45, depth - 0.052, frame, 'metal')
        else:
            self.pane(o, o['s0'], o['s1'], y0, yl, depth, dim(col, 0.8), 'wood')
            lw = w / leaves
            for i in range(leaves):
                a, b = o['s0'] + lw * i + 0.02, o['s0'] + lw * (i + 1) - 0.02
                if kind == 'plank':
                    n = max(3, round(lw / 0.2))
                    for j in range(n): self.pane(o, a + (b - a) * j / n + 0.008, a + (b - a) * (j + 1) / n - 0.008, y0 + 0.03, yl - 0.02, depth - 0.02, dim(col, 0.92 + 0.12 * ((j * 7) % 3) / 2), 'wood')
                else:
                    H = yl - y0
                    for f0, f1 in ((0.04, 0.3), (0.34, 0.62), (0.66, 0.95)):
                        q0, q1 = y0 + H * f0, y0 + H * f1
                        if o['arc'] and q1 > o['sp']: q1 = min(q1, max(q0 + 0.1, min(self.headat(o, a + 0.12), self.headat(o, b - 0.12)) - 0.05))
                        self.box('wood', a + 0.1, b - 0.1, -depth, -depth + 0.035, q0, q1, col, '')
            if light: self.bars(o, depth, depth - 0.05, frame, [], [(yl, 0.08)], 0.05)
        if case: self.casing(o, case, cc, cp)
        if hood: self.hood(o['s0'] - case - 0.1, o['s1'] + case + 0.1, y1 + case + 0.1, hood, cc, 0.22)
        for i in range(steps): self.box('stone', o['s0'] - 0.25 - 0.3 * i, o['s1'] + 0.25 + 0.3 * i, -0.02, 0.35 + 0.32 * i, y0 - 0.16 * (i + 1) - (0.3 if i == steps - 1 else 0), y0 - 0.16 * i, sc, '')
        return o

    def shop(self, s, w, y0, y1, nx=3, frame=0x4a4a4a, depth=0.22, riser=0.45, rc=None, trans=0.78, lit=True, head=None, rise=0.3, case=0, cc=0xf0ebdf):
        """A shop's window: big panes on a low wall, the room behind lit in uneven patches."""
        o = self.cut(s, w, y0 + riser, y1, head, rise, depth); N = self.dirs()[0]; a, b = o['s0'], o['s1']; h = y1 - y0 - riser
        if lit:                                              # (the room behind: light in soft pools, and what stands in the window before it)
            n = max(3, round(w / 0.55)); R = self.rnd; cols = (0xffd9a4, 0xf2b87a, 0xffe6c2, 0xe0a266)
            F = (0, 0.28, 0.62, 1); G = [[dim(R.choice(cols), (0.42, 0.62, 0.95, 0.6)[j] * R.uniform(0.6, 1.0)) for j in range(4)] for i in range(n + 1)]
            def room(u, v, y):
                q = (u - self.a[0]) * self.d[0] + (v - self.a[1]) * self.d[1]; f = (y - o['y0']) / h
                return G[min(n, max(0, round((q - a) / w * n)))][min(range(4), key=lambda j: abs(F[j] - f))]
            for i in range(n):
                for j in range(3): self.pane(o, a + w * i / n, a + w * (i + 1) / n, o['y0'] + h * F[j], o['y0'] + h * F[j + 1], depth, room, 'lamp', True)
            q = a + 0.12
            while q < b - 0.3:
                g = R.uniform(0.14, 0.4); t = h * R.uniform(0.1, 0.36)
                if R.random() < 0.7: self.pane(o, q, min(b - 0.1, q + g), o['y0'], o['y0'] + t, depth - 0.02, dim(R.choice((0x8a5f52, 0x5f6f86, 0x6f7a62, 0x94795a, 0x4f4a55)), R.uniform(0.6, 1.0)), 'plaster')
                q += g + R.uniform(0.05, 0.3)
        else: self.glaze(o, depth, curtain=False, lit=False)
        self.bars(o, depth, depth - 0.07, frame, [(a + w * i / nx, 0.06) for i in range(1, nx)], [(o['y0'] + h * trans, 0.06)] if trans else [], 0.08)
        if case: self.casing(o, case, cc)
        self.sill(a - 0.03, b + 0.03, o['y0'], 0xaaa59b)
        return o

    # ---- what stands out of the wall
    def mould(self, s0, s1, y, prof, col, part='plaster', ends=True):
        """A moulding along the front: prof [(out, up)...] from its foot to its top, from the wall back to the wall."""
        N, E, W = self.dirs(); n = max(1, round((s1 - s0) / 5))
        for (o0, h0), (o1, h1) in zip(prof, prof[1:]):
            dn, dh = o1 - o0, h1 - h0
            out = (self.n[0] * dh, self.n[1] * dh, -dn)
            for i in range(n):
                a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n
                self.quad(part, [(a, o0, y + h0), (b, o0, y + h0), (b, o1, y + h1), (a, o1, y + h1)], col, out)
        if ends:
            for e, w in ((s0, W), (s1, E)):
                P = [(e, o, y + h) for o, h in prof]
                for i in range(1, len(P) - 1): self.quad(part, [(e, 0, y + prof[0][1]), P[i], P[i + 1]], col, w)

    def band(self, s0, s1, y, h, p, col, part=None): self.box(part or self.part, s0, s1, 0, p, y, y + h, col, '')

    def cornice(self, s0, s1, y, col=0xf0ebdf, h=0.5, p=0.35, part='plaster', ends=True):
        """A house's main cornice: a frieze's bead, a hollow, a square edge and its sloping top; y its foot."""
        self.mould(s0, s1, y, [(0.0, 0), (p * 0.18, 0), (p * 0.18, h * 0.2), (p * 0.32, h * 0.3), (p * 0.62, h * 0.55), (p * 0.92, h * 0.62), (p * 0.92, h * 0.8), (p, h * 0.86), (p, h * 0.95), (0.0, h * 1.08)], col, part, ends)

    def string(self, s0, s1, y, col=0xf0ebdf, h=0.16, p=0.08, part='plaster'): self.mould(s0, s1, y, [(0.0, 0), (p * 0.5, 0.0), (p, h * 0.45), (p, h * 0.75), (0.0, h)], col, part)

    def dentils(self, s0, s1, y, col, h=0.16, w=0.14, gap=0.14, p=0.12, part='plaster'):
        n = max(1, int((s1 - s0) / (w + gap)))
        for i in range(n): a = s0 + (s1 - s0) * (i + 0.25) / n; self.box(part, a, a + w, 0, p, y, y + h, col, 't')

    def pilaster(self, s0, s1, y0, y1, col, p=0.07, part='plaster', rust=0, cap=True):
        """A flat pillar; rust: its courses' height (stones with grooves between), 0 smooth."""
        if rust:
            n = max(1, round((y1 - y0) / rust)); h = (y1 - y0) / n
            self.box(part, s0 + 0.015, s1 - 0.015, 0, p - 0.03, y0, y1, dim(col, 0.8), 't')
            for i in range(n): self.box(part, s0, s1, p - 0.03, p, y0 + h * i + 0.02, y0 + h * (i + 1) - 0.02, col, 'b')
        else: self.box(part, s0, s1, 0, p, y0, y1, col, '' if y0 > self.y0 + 0.5 else 'b')
        if cap: self.box(part, s0 - 0.04, s1 + 0.04, 0, p + 0.05, y1 - 0.14, y1, col, '')

    def quoins(self, s, side, y0, y1, col, w=0.55, h=0.34, p=0.03, part='plaster'):
        """Corner stones, long and short in turn; side 1: they go to the right of s, -1 to the left."""
        n = max(1, round((y1 - y0) / h)); h = (y1 - y0) / n
        for i in range(n): a = w if i % 2 == 0 else w * 0.62; self.box(part, *sorted((s, s + side * a)), 0, p, y0 + h * i + 0.015, y0 + h * (i + 1) - 0.015, col, '')

    def plinth(self, h, col, p=0.06, part='stone', s0=0.0, s1=None):
        """The wall's foot in stone, h over the ground; not across the doors (cut first)."""
        s1 = self.L if s1 is None else s1
        gaps = sorted((max(s0, o['s0'] - 0.02), min(s1, o['s1'] + 0.02)) for o in self.o if o['y0'] < self.yg(o['s']) + h - 0.05 and o['s1'] > s0 and o['s0'] < s1)
        a = s0
        for g0, g1 in [*gaps, (s1, s1)]:
            n = max(1, round((g0 - a) / 4))
            if g0 - a > 0.05:
                for i in range(n):
                    p0, p1 = a + (g0 - a) * i / n, a + (g0 - a) * (i + 1) / n; t0, t1 = self.yg(p0) + h, self.yg(p1) + h; N, E, W = self.dirs()
                    self.quad(part, [(p0, p, self.y0), (p1, p, self.y0), (p1, p, t1), (p0, p, t0)], lambda u, v, y: dim(col, 0.72) if y < self.y0 + 0.05 else col, N)
                    self.quad(part, [(p0, 0, t0 + 0.03), (p1, 0, t1 + 0.03), (p1, p, t1), (p0, p, t0)], col, (0, 0, 1))
                    if i == 0: self.quad(part, [(p0, 0, self.y0), (p0, p, self.y0), (p0, p, t0), (p0, 0, t0)], col, W)
                    if i == n - 1: self.quad(part, [(p1, 0, self.y0), (p1, p, self.y0), (p1, p, t1), (p1, 0, t1)], col, E)
            a = max(a, g1)

    def pipe(self, s, y0, y1, col=0x5b5a5c, r=0.055, o=0.13):
        """A rain pipe with its elbow at the eaves, a shoe at its foot and its brackets."""
        self.k.tube('metal', [self.P(s, o + 0.22, y1), self.P(s, o + 0.16, y1 - 0.12), self.P(s, o, y1 - 0.34), self.P(s, o, y0 + 0.3), self.P(s, o + 0.05, y0 + 0.16), self.P(s, o + 0.18, y0 + 0.08)], r, col, 6)
        self.box('metal', s - 0.1, s + 0.1, o + 0.1, o + 0.32, y1 - 0.02, y1 + 0.16, col, '')
        for y in (y0 + 1.2, (y0 + y1) / 2, y1 - 0.9): self.box('metal', s - 0.075, s + 0.075, 0, o + 0.075, y, y + 0.04, dim(col, 0.9), '')

    def gutter(self, s0, s1, y, col=0x5b5a5c, o=0.42, r=0.08): self.k.tube('metal', [self.P(s0 + (s1 - s0) * i / 3, o, y) for i in range(4)], r, col, 6)

    def copings(self, col, t=0.12, p=0.12, back=-0.3, part='plaster', only=None, tiles=False):
        """The gable's own edge: a stone lying along each stretch of the wall's top."""
        for (s0, y0), (s1, y1) in zip(self.top, self.top[1:]):
            if only and not only(s0, y0, s1, y1): continue
            if s1 - s0 < 1e-3: self.box(part, s0 - t / 2, s0 + t / 2, back, p, min(y0, y1), max(y0, y1), col, 'b'); continue
            self.slope(part, s0, y0, s1, y1, t, p, col, back)

    def sign(self, s, y, text, h, col, depth=0.05, part='metal', o=0.0, lit=False, font=None, space=1.0):
        """Letters standing on the wall, s their middle, y their foot, h a capital's height."""
        cu = bpy.data.curves.new('t', 'FONT'); cu.body = text; cu.size = h / 0.72; cu.align_x = 'CENTER'; cu.extrude = 0.0; cu.resolution_u = 2; cu.space_character = space
        if font: cu.font = bpy.data.fonts.load(font, check_existing=True)
        ob = bpy.data.objects.new('t', cu); bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get(); ev = ob.evaluated_get(dg); me = ev.to_mesh(); N = self.dirs()[0]
        vs = [(q.co.x, q.co.y) for q in me.vertices]
        edges = {}
        for poly in me.polygons:
            V = [vs[i] for i in poly.vertices]
            for i in range(1, len(V) - 1): self.quad(part, [(s + q[0], o + depth, y + q[1]) for q in (V[0], V[i], V[i + 1])], col, N, lit)
            idx = list(poly.vertices)
            for a, b in zip(idx, idx[1:] + idx[:1]): edges[(a, b)] = 1
        for (a, b) in edges:                                             # (the letters' own edges: those no neighbour shares)
            if (b, a) in edges: continue
            p, q = vs[a], vs[b]; dx, dy = q[0] - p[0], q[1] - p[1]
            self.quad(part, [(s + p[0], o, y + p[1]), (s + q[0], o, y + q[1]), (s + q[0], o + depth, y + q[1]), (s + p[0], o + depth, y + p[1])], dim(col, 0.8), (dy * self.d[0], dy * self.d[1], -dx), lit)
        ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.curves.remove(cu)

    def lantern(self, s, y, col=0x2f2d33, o=0.0):
        """A wall lantern on its iron arm (lit)."""
        k = self.k; c = self.P(s, o + 0.42, y); k.bar('metal', self.P(s, o, y + 0.62), self.P(s, o + 0.42, y + 0.62), 0.03, 0.03, col); k.bar('metal', self.P(s, o, y + 0.3), self.P(s, o + 0.34, y + 0.6), 0.025, 0.025, col)
        k.lathe('lamp', c[0], c[1], [(0.07, y + 0.08), (0.115, y + 0.4)], 0xffdca2, 6, cap=False)
        k.lathe('metal', c[0], c[1], [(0.02, y), (0.08, y + 0.08)], col, 6, cap=False); k.lathe('metal', c[0], c[1], [(0.14, y + 0.4), (0.05, y + 0.54), (0.02, y + 0.64)], col, 6)

    def awning(self, s0, s1, y, col, out=1.1, drop=0.45, stripe=None, val=0.18):
        """A cloth awning over a shop, its valance hanging."""
        n = max(2, round((s1 - s0) / 0.3)); N, E, W = self.dirs()
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; c = stripe if stripe is not None and i % 2 else col
            self.quad('sheet', [(a, 0.02, y), (b, 0.02, y), (b, out, y - drop), (a, out, y - drop)], c, (self.n[0], self.n[1], 1.5))
            self.quad('sheet', [(a, out, y - drop), (b, out, y - drop), (b, out, y - drop - val), (a, out, y - drop - val)], dim(c, 0.92), N)
        for e in (s0, s1): self.k.bar('metal', self.P(e, 0.0, y - drop - 0.05), self.P(e, out, y - drop - 0.02), 0.025, 0.025, 0x55545a)

    # ---- the wall itself
    def zone(self, y0, y1, col, part=None, s0=0.0, s1=None):
        """A stretch of the wall of another colour or stone (a ground floor of limestone)."""
        self.zones.append((s0, self.L if s1 is None else s1, y0, y1, col, part or self.part)); self.ys += [y0, y1]; return self

    def done(self, rows=(), ends='lr', cap=True):
        """The wall with its openings cut out, under its top line; its foot darker, its top a little; its ends closed."""
        N, E, W = self.dirs(); k = self.k; O = self.o; L = self.L; T = self.top; y0 = self.y0; ymax = max(y for _, y in T)
        ss = sorted({0.0, L, *[s for s, _ in T], *[x for z in self.zones for x in z[:2]], *[x for o in O for x in (o['s0'], o['s1'])], *[L * i / max(1, round(L / 5)) for i in range(1, max(1, round(L / 5)))]})
        gs = [self.yg(L * i / 8) for i in range(9)]
        ys = sorted({y0, ymax, max(gs) + 0.5, *rows, *self.ys, *[t[1] for t in T], *[x for o in O for x in (o['y0'], o['sp'], o['y1'])], *[o['y0'] - 0.5 for o in O if o['y0'] - 0.7 > max(gs)]})
        ss = [s for i, s in enumerate(ss) if (i == 0 or s - ss[i - 1] > 2e-3) and 0 <= s <= L]; ys = [y for i, y in enumerate(ys) if (i == 0 or y - ys[i - 1] > 2e-3) and y0 <= y <= ymax]
        rn = [(self.rnd.uniform(0, 6), self.rnd.uniform(0.3, 1.1), self.rnd.uniform(0.3, 1.1)) for _ in range(3)]
        first = len(k.f)
        for i in range(len(ss) - 1):
            a, b = ss[i], ss[i + 1]; sm = (a + b) / 2; ta, tb = self.topat(a + 1e-4), self.topat(b - 1e-4)
            for j in range(len(ys) - 1):
                p, q = ys[j], ys[j + 1]; ym = (p + q) / 2
                if min(p, q) >= max(ta, tb) - 1e-3: break
                hole = next((o for o in O if o['s0'] < sm < o['s1'] and o['y0'] < ym < o['y1']), None)
                if hole and (not hole['arc'] or ym < hole['sp']): continue
                z = next((z for z in reversed(self.zones) if z[0] <= sm <= z[1] and z[2] <= ym <= z[3]), None); col, part = (z[4], z[5]) if z else (self.col, self.part)
                def tint(u, v, y, col=col):
                    s = (u - self.a[0]) * self.d[0] + (v - self.a[1]) * self.d[1]; h = y - self.yg(s)
                    f = self.foot + (1 - self.foot) * min(1, max(0, h / 0.9)) ** 0.6; t = 0.93 + 0.07 * min(1, max(0, (self.topat(s) - y) / 0.6))
                    w = 1 + sum(0.014 * math.sin(s * r1 + y * r2 + f0) for f0, r1, r2 in rn)
                    return dim(col, f * t * w)
                if hole:                                                  # beside and over an arched head
                    A = [t for t in hole['arc'] if a - 1e-3 <= t[0] <= b + 1e-3]
                    A = ([(a, self.headat(hole, a))] if not A or A[0][0] > a + 1e-3 else []) + A + ([(b, self.headat(hole, b))] if not A or A[-1][0] < b - 1e-3 else [])
                    # (cut where it goes from this row into the next: held to the row at its ends alone, it cut a notch into the arch)
                    A = [t for (x0, h0), (x1, h1) in zip(A, A[1:]) for t in ((x0, h0), *sorted((x0 + (x1 - x0) * (y - h0) / (h1 - h0), y) for y in (p, q) if min(h0, h1) + 1e-3 < y < max(h0, h1) - 1e-3))] + A[-1:]
                    for (x0, h0), (x1, h1) in zip(A, A[1:]):
                        h0, h1 = min(q, max(h0, p)), min(q, max(h1, p))
                        if x1 - x0 < 1e-4 or min(h0, h1) > q - 1e-4: continue
                        self.quad(part, [(x0, 0, h0), (x1, 0, h1), (x1, 0, q), (x0, 0, q)] if max(h0, h1) < q - 1e-4 else [(x0, 0, h0), (x1, 0, q), (x0, 0, q)] if h1 > h0 else [(x0, 0, q), (x1, 0, h1), (x1, 0, q)], tint, N)
                    continue
                pts = [(a, p), (b, p), (b, min(q, tb)), (a, min(q, ta))]
                if q > min(ta, tb) + 1e-3:                                # cut by a sloping top
                    pts = clip([(a, p), (b, p), (b, q), (a, q)], (a, ta), (b, tb))
                pts = [t for n_, t in enumerate(pts) if n_ == 0 or math.hypot(t[0] - pts[n_ - 1][0], t[1] - pts[n_ - 1][1]) > 1e-3]
                if len(pts) < 3: continue
                if len(pts) <= 4: self.quad(part, [(s, 0, y) for s, y in pts], tint, N)
                else:
                    for t in range(1, len(pts) - 1): self.quad(part, [(s, 0, y) for s, y in (pts[0], pts[t], pts[t + 1])], tint, N)
        for f in k.f[first:]: f.lift = 0.09                     # (the thin bands on it throw no broad shade over it)
        c = dim(self.col, 0.9); D = -self.proud - 0.25
        if 'l' in ends: self.quad(self.part, [(0, 0, y0), (0, D, y0), (0, D, T[0][1]), (0, 0, T[0][1])], c, W)
        if 'r' in ends: self.quad(self.part, [(L, 0, y0), (L, D, y0), (L, D, T[-1][1]), (L, 0, T[-1][1])], c, E)
        if cap:
            for (s0, t0), (s1, t1) in zip(T, T[1:]):
                if s1 - s0 > 1e-3: self.quad(self.part, [(s0, 0, t0), (s1, 0, t1), (s1, D, t1), (s0, D, t0)], c, (-(t1 - t0) * self.d[0], -(t1 - t0) * self.d[1], s1 - s0))
                elif abs(t1 - t0) > 1e-3: sg = -1 if t1 > t0 else 1; self.quad(self.part, [(s0, 0, t0), (s0, D, t0), (s0, D, t1), (s0, 0, t1)], c, (sg * self.d[0], sg * self.d[1], 0))
        return self


def clip(poly, a, b):
    """The part of a polygon (s, y) under the line a-b."""
    f = lambda p: a[1] + (b[1] - a[1]) * (p[0] - a[0]) / (b[0] - a[0]) - p[1]; out = []
    for p, q in zip(poly, poly[1:] + poly[:1]):
        fp, fq = f(p), f(q)
        if fp >= -1e-6: out.append(p)
        if (fp > 1e-6 and fq < -1e-6) or (fp < -1e-6 and fq > 1e-6): t = fp / (fp - fq); out.append((p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t))
    return out
