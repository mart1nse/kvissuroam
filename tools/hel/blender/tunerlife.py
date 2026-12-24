"""What the tuners' and drifters' places have beside carlife.py's things (Martin, 24 Dec 2026: "In addition to US stuff, what about tuner and performance and
drift scene"): plastic and concrete barriers, clipping posts, a rolling road with its fan and curve, paddock tents, a judges' scaffold, a start arch, a lit
score board, a tyre machine, sets of deep wheels, a table of turbos, a car carrier, a drinks machine that glows in a dark car park.

    from tunerlife import Life                           # (all of carlife.Life and these)

The same frames and the same rules: deg 0 looks south along +v; no people, no real firm's, club's, driver's or sponsor's name or badge, no number plate.
"""
import math

import carlife
from carlife import AMBER, COOL, CYAN, DARK, LIME, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, noise   # noqa: F401
from carlife import outline                                          # noqa: F401


class Life(carlife.Life):
    # ---- what keeps cars in
    def _along(self, pts, step):
        """(x0, z0, deg, length) of pieces of about `step` along points (x, z), a small gap between them."""
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / step)); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L)
            for i in range(n): yield (a[0] + d[0] * L * (i + 0.5) / n, a[1] + d[1] * L * (i + 0.5) / n, math.degrees(math.atan2(d[1], d[0])), L / n - 0.05)

    def plastic(self, pts, cols=(0xe5503f, 0xf1efe8), h=0.82, step=1.5):
        """Water-filled plastic barriers end to end along points (x, z), one colour and the other in turn: a drift course's edge. Solid."""
        for i, (x, z, deg, l) in enumerate(self._along(pts, step)):
            T = self.T(x, z, deg); y = self.gy(T); c = dim(cols[i % len(cols)], 0.94 + 0.12 * noise(i, x)); e = l / 2; hold(0.5); F = T.small()
            P = [(0.24, 0.0), (0.24, 0.16), (0.12, 0.34), (0.1, h - 0.04), (0.06, h)]          # (the section: a broad foot, a waist, a round top)
            for (a, p), (b, q) in zip(P, P[1:]):
                for s in (-1, 1): T.face('paint', [(-e, s * a, y + p), (e, s * a, y + p), (e, s * b, y + q), (-e, s * b, y + q)], c, (0, s, (a - b) / max(0.05, q - p)))
            T.face('paint', [(-e, -0.06, y + h), (e, -0.06, y + h), (e, 0.06, y + h), (-e, 0.06, y + h)], c, (0, 0, 1))
            for s in (-1, 1):
                for (a, p), (b, q) in zip(P, P[1:]): T.face('paint', [(s * e, -a, y + p), (s * e, a, y + p), (s * e, b, y + q), (s * e, -b, y + q)], dim(c, 0.8), (s, 0, 0))
                for u in (-0.28, 0.28): F.box('paint', u * l - 0.13, u * l + 0.13, *sorted((s * 0.105, s * 0.125)), y + 0.42, y + 0.6, dim(c, 0.72), 's' if s < 0 else 'n')
            F.lathe('paint', 0.3 * l, 0, [(0.05, y + h), (0.05, y + h + 0.03)], DARK, 7); hold(1.0)
        for a, b in zip(pts, pts[1:]): self.S.wall(a, b, top=max(M.ground(*a), M.ground(*b)) + h, both=True)

    def concrete(self, pts, h=0.85, step=3.0, band=None, tags=0):
        """Concrete road barriers along points (x, z), their feet dirty and scraped; band: a painted stripe's colour along the top; tags: every nth has a painted word's worth of colour."""
        for i, (x, z, deg, l) in enumerate(self._along(pts, step)):
            T = self.T(x, z, deg); y = self.gy(T); e = l / 2; c = dim(0xb7b2a9, 0.92 + 0.14 * noise(i, z)); P = [(0.3, -0.1), (0.3, 0.08), (0.17, 0.28), (0.09, h)]; hold(0.75)
            for (a, p), (b, q) in zip(P, P[1:]):
                for s in (-1, 1): T.face('concrete', [(-e, s * a, y + p), (e, s * a, y + p), (e, s * b, y + q), (-e, s * b, y + q)], lambda u, v, w, y=y, c=c: mixed(c, 0x4a4742, 0.42 if w < y + 0.12 else 0.0), (0, s, (a - b) / max(0.05, q - p)))
            T.face('concrete', [(-e, -0.09, y + h), (e, -0.09, y + h), (e, 0.09, y + h), (-e, 0.09, y + h)], dim(c, 1.05), (0, 0, 1))
            for s in (-1, 1):
                for (a, p), (b, q) in zip(P, P[1:]): T.face('concrete', [(s * e, -a, y + p), (s * e, a, y + p), (s * e, b, y + q), (s * e, -b, y + q)], dim(c, 0.8), (s, 0, 0))
                if band is not None: w = lambda q: 0.09 + (0.08 * (h - q) / (h - 0.28)) + 0.006; T.face('paint', [(-e, s * w(h - 0.24), y + h - 0.24), (e, s * w(h - 0.24), y + h - 0.24), (e, s * w(h - 0.02), y + h - 0.02), (-e, s * w(h - 0.02), y + h - 0.02)], band if i % 2 else WHITE, (0, s, 0.15))
            hold(1.0)
        for a, b in zip(pts, pts[1:]): self.S.wall(a, b, top=max(M.ground(*a), M.ground(*b)) + h, both=True)

    def clip(self, x, z, deg=0, col=PINK, text=None):
        """A clipping point: a soft post on a rubber foot with a chevron cloth, which gives way (nothing solid): where a drift car's bumper or tail is to pass."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); hold(0.5); F.lathe('paint', 0, 0, [(0.2, y), (0.18, y + 0.06), (0.05, y + 0.09)], RUBBER, 10); T.lathe('paint', 0, 0, [(0.05, y + 0.06), (0.05, y + 1.25), (0.02, y + 1.3)], WHITE, 7)
        for i in range(3): F.lathe('paint', 0, 0, [(0.053, y + 0.3 + i * 0.3), (0.053, y + 0.42 + i * 0.3)], col, 7, cap=False)
        for s in (-1, 1): T.face('sheet', [(0.05, 0.0, y + 0.72), (0.62, 0.05, y + 0.96), (0.05, 0.0, y + 1.22)], col, (0, s, 0))
        if text: self.word(F, 0.22, 0.045, y + 0.88, text, 0.17, WHITE, keep=0.5)
        hold(1.0)

    def lane(self, pts, w=0.12, col=0xeae4f2, dash=0.0):
        """A painted line on the ground along points (x, z), whole or in dashes of that length."""
        for a, b in zip(pts, pts[1:]):
            L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); t = 0.0; s = dash or 4.0
            while t < L - 0.05:
                e = min(L, t + s); P = lambda q, o: (a[0] + d[0] * q - d[1] * o, a[1] + d[1] * q + d[0] * o); q = [P(t, -w / 2), P(e, -w / 2), P(e, w / 2), P(t, w / 2)]; self.f.face('paint', [(*self.S.uv(p), M.ground(*p) + 0.018) for p in q], col, (0, 0, 1)); t = e + dash

    # ---- a day's paddock
    def tent(self, x, z, deg, w=4.5, d=6.0, col=0x2f3340, trim=PINK, back=True, sides=(), name=None, floor=0x4a4c57, bench=True):
        """A team's paddock tent, open to the front (+v), a car's room and more under it (a car goes in by the list of parked cars): cloth roof to a ridge, legs,
        a floor of clicked tiles, a work bench at the back; name: an invented team's, on the valance."""
        T = self.T(x, z, deg); F = T.small(); a, b = w / 2, d / 2; y = self.gy(T); h = 2.35; r = h + 0.75; hold(0.55)
        for s in (-1, 1):
            T.face('sheet', [(s * a, -b, y + h), (s * a, b, y + h), (0, b, y + r), (0, -b, y + r)], lambda u, v, e: dim(col, 0.95 + 0.1 * abs(u) / a), (s * 0.5, 0, 1))
            T.face('sheet', [(s * a, -b, y + h - 0.32), (s * a, b, y + h - 0.32), (s * a, b, y + h), (s * a, -b, y + h)], trim, (s, 0, 0)); T.face('sheet', [(-a, s * b, y + h - 0.32), (a, s * b, y + h - 0.32), (a, s * b, y + h), (-a, s * b, y + h)], trim, (0, s, 0)); T.face('sheet', [(-a, s * b, y + h), (a, s * b, y + h), (0, s * b, y + r)], col, (0, s, 0))
            if s in sides: T.face('sheet', [(s * a, -b, y + 0.05), (s * a, b, y + 0.05), (s * a, b, y + h - 0.32), (s * a, -b, y + h - 0.32)], dim(col, 0.9), (s, 0, 0)); self.S.wall(self.xz(T, s * a, -b), self.xz(T, s * a, b), top=y + h, both=True)
        if back: T.face('sheet', [(-a, -b, y + 0.05), (a, -b, y + 0.05), (a, -b, y + h - 0.32), (-a, -b, y + h - 0.32)], dim(col, 0.9), (0, 1, 0)); self.S.wall(self.xz(T, -a, -b), self.xz(T, a, -b), top=y + h, both=True)
        hold(1.0)
        for s in (-1, 1):
            for v in (-b, 0, b): q = self.gy(T, s * a, v); T.box('metal', s * a - 0.03, s * a + 0.03, v - 0.03, v + 0.03, q - 0.05, y + h, 0xd9d7d2); self.post(T, s * a, v, 0.08, h)
        if floor is not None:
            n, m = max(2, round(w / 0.9)), max(2, round((d - 0.4) / 0.9))
            for i in range(n):
                for j in range(m): u0, u1, v0, v1 = -a + 0.1 + (w - 0.2) * i / n, -a + 0.1 + (w - 0.2) * (i + 1) / n, -b + 0.2 + (d - 0.4) * j / m, -b + 0.2 + (d - 0.4) * (j + 1) / m; F.face('paint', [(u0, v0, self.gy(T, u0, v0) + 0.02), (u1, v0, self.gy(T, u1, v0) + 0.02), (u1, v1, self.gy(T, u1, v1) + 0.02), (u0, v1, self.gy(T, u0, v1) + 0.02)], floor if (i + j) % 2 else mixed(floor, trim, 0.32), (0, 0, 1))
        if name: self.word(F, 0, b + 0.02, y + h - 0.26, name, 0.2, WHITE, font='slant', keep=0.5)
        if bench:
            T.box('wood', -a + 0.2, -a + 1.7, -b + 0.12, -b + 0.7, y + 0.82, y + 0.87, WOOD, ''); [F.box('metal', q - 0.02, q + 0.02, -b + 0.2, -b + 0.62, y, y + 0.82, STEEL, 'bt') for q in (-a + 0.28, -a + 1.62)]
            for i in range(5): F.box('paint', -a + 0.3 + i * 0.26, -a + 0.42 + i * 0.26, -b + 0.24, -b + 0.36, y + 0.87, y + 0.99 + 0.1 * noise(i, x), (0xc05a4c, 0x5a86a8, 0xe3c25a, 0x6f8f72, 0x9aa1a8)[i], 'b')
            self.cabinet(T, a - 0.55, -b + 0.42, y, dim(trim, 0.85))
        hold(0.15); T.small().box('lamp', -0.6, 0.6, -0.03, 0.03, y + r - 0.34, y + r - 0.29, 0xf6f8ff, 't', True); hold(1.0); self.pool(x, z, min(w, d) * 0.62, COOL, 0.26, oval=max(1, d / w), deg=deg + 90)

    def truss(self, T, p, q, w=0.28, col=0xc3c7cd, every=0.6):
        """A square lattice girder between two points (u, v, y) of a frame, upright or level."""
        d = [q[i] - p[i] for i in range(3)]; L = math.sqrt(sum(e * e for e in d)); up = abs(d[2]) > L * 0.7; o1, o2 = ((w / 2, 0, 0), (0, w / 2, 0)) if up else ((0, 0, w / 2), (-d[1] / L * w / 2, d[0] / L * w / 2, 0)); F = T.small(); n = max(2, round(L / every))
        at = lambda t, s, r: tuple(p[i] + d[i] * t + o1[i] * s + o2[i] * r for i in range(3))
        for s, r in ((-1, -1), (-1, 1), (1, 1), (1, -1)): T.bar('metal', at(0, s, r), at(1, s, r), 0.045, 0.045, col, skip='az')
        for i in range(n):
            for (s, r), (e, f) in (((-1, -1), (-1, 1)), ((-1, 1), (1, 1)), ((1, 1), (1, -1)), ((1, -1), (-1, -1))): a, b = ((s, r), (e, f)) if i % 2 else ((e, f), (s, r)); F.bar('metal', at(i / n, *a), at((i + 1) / n, *b), 0.022, 0.022, dim(col, 0.9), skip='az')

    def arch(self, a, b, text, h=4.6, col=0x2f3340, neon=CYAN, ink=None):
        """A start arch of lattice girders from (x, z) a to b over the way between, a lit board across it with a word read from both sides. Its two legs are solid, 4.3 m clear under it."""
        L = math.hypot(b[0] - a[0], b[1] - a[1]); T = self.T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); g = max(M.ground(*a), M.ground(*b)); hold(0.7)
        for s, p in ((-1, a), (1, b)):
            y = M.ground(*p); self.truss(T, (s * L / 2, 0, y), (s * L / 2, 0, g + h + 0.85), 0.34); T.box('metal', s * L / 2 - 0.45, s * L / 2 + 0.45, -0.45, 0.45, y, y + 0.05, STEEL, 'b'); self.S.post(p[0], p[1], 0.42, y + h)
            for e in (-1, 1): T.box('concrete', s * L / 2 - 0.35, s * L / 2 + 0.35, e * 0.62 - 0.17, e * 0.62 + 0.17, y, y + 0.4, 0xaaa69e)
        self.truss(T, (-L / 2, 0, g + h + 0.14), (L / 2, 0, g + h + 0.14), 0.26); self.truss(T, (-L / 2, 0, g + h + 0.86), (L / 2, 0, g + h + 0.86), 0.26)
        hold(0.5); T.box('metal', -L / 2 + 0.3, L / 2 - 0.3, -0.17, 0.17, g + h, g + h + 1.0, col, ''); hold(1.0)
        for s in (1, -1):
            t = self.T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])) + (0 if s > 0 else 180)); self.neon(t, 0, 0.19, g + h + 0.26, text, 0.5, ink or neon, solid=mixed(ink or neon, 0x232838, 0.72)); self.tube(t, [(-L / 2 + 0.36, 0.2, g + h + 0.07), (L / 2 - 0.36, 0.2, g + h + 0.07)], neon); self.tube(t, [(-L / 2 + 0.36, 0.2, g + h + 0.93), (L / 2 - 0.36, 0.2, g + h + 0.93)], neon)
        self.pool((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, 2.4, neon, 0.22, oval=max(1, L / 4), deg=math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])))

    def tower(self, x, z, deg, h=3.0, w=3.6, d=2.2, col=PINK, name='TUOMARIT', roof=0x2f3340):
        """The judges' place: a deck h metres up on scaffold tubes, cloth round its rail, a flat cloth roof, a ladder at the back, three empty chairs that look along +v."""
        T = self.T(x, z, deg); F = T.small(); a, b = w / 2, d / 2; y = self.gy(T); top = y + h + 2.25; hold(0.7); G = 0xb9bdc3
        for u in (-a, 0, a):
            for v in (-b, b): q = self.gy(T, u, v); T.bar('metal', (u, v, q - 0.05), (u, v, top), 0.055, 0.055, G, skip='az'); F.box('wood', u - 0.15, u + 0.15, v - 0.15, v + 0.15, q, q + 0.05, WOOD, 'b'); self.post(T, u, v, 0.1, h)
        for e in (y + 0.35, y + h * 0.55, y + h - 0.1, y + h + 1.0):
            for v in (-b, b): F.bar('metal', (-a, v, e), (a, v, e), 0.045, 0.045, G, skip='az')
            for u in (-a, a): F.bar('metal', (u, -b, e), (u, b, e), 0.045, 0.045, G, skip='az')
        for s in (-1, 1): F.bar('metal', (s * a, -b, y + 0.35), (s * a, b, y + h - 0.1), 0.035, 0.035, dim(G, 0.9), skip='az'); F.bar('metal', (0, s * b, y + 0.35), (a, s * b, y + h - 0.1), 0.035, 0.035, dim(G, 0.9), skip='az'); F.bar('metal', (0, s * b, y + h - 0.1), (-a, s * b, y + 0.35), 0.035, 0.035, dim(G, 0.9), skip='az')
        for i in range(6): T.box('wood', -a, a, -b + d * i / 6 + 0.01, -b + d * (i + 1) / 6 - 0.01, y + h - 0.04, y + h, dim(WOOD, 0.9 + 0.15 * noise(i, x)), '')
        T.face('sheet', [(-a, b + 0.03, y + h + 0.02), (a, b + 0.03, y + h + 0.02), (a, b + 0.03, y + h + 0.98), (-a, b + 0.03, y + h + 0.98)], lambda u, v, e: dim(col, 0.92 + 0.06 * math.sin(u * 3)), (0, 1, 0)); [T.face('sheet', [(s * a, -b, y + h + 0.02), (s * a, b, y + h + 0.02), (s * a, b, y + h + 0.98), (s * a, -b, y + h + 0.98)], dim(col, 0.9), (s, 0, 0)) for s in (-1, 1)]
        self.word(F, 0, b + 0.045, y + h + 0.32, name, 0.36, WHITE, font='slant', keep=0.5); T.box('sheet', -a - 0.2, a + 0.2, -b - 0.2, b + 0.35, top, top + 0.05, roof, '')
        T.box('wood', -a + 0.2, a - 0.2, b - 0.55, b - 0.15, y + h + 0.7, y + h + 0.74, dim(WOOD, 0.85), '')
        for i in range(3): u = (i - 1) * 1.05; F.box('paint', u - 0.2, u + 0.2, -0.25, 0.15, y + h + 0.43, y + h + 0.46, 0x5f9ea8, ''); F.box('paint', u - 0.2, u + 0.2, -0.28, -0.25, y + h + 0.5, y + h + 0.88, 0x5f9ea8, ''); [F.bar('metal', (u + s * 0.18, v, y + h), (u + s * 0.18, v, y + h + 0.44), 0.02, 0.02, STEEL, skip='az') for s in (-1, 1) for v in (-0.22, 0.12)]; F.box('metal', u - 0.17, u + 0.17, b - 0.42, b - 0.4, y + h + 0.74, y + h + 0.96, DARK, ''); hold(0.2); F.face('lamp', [(u - 0.15, b - 0.422, y + h + 0.76), (u + 0.15, b - 0.422, y + h + 0.76), (u + 0.15, b - 0.422, y + h + 0.94), (u - 0.15, b - 0.422, y + h + 0.94)], CYAN, (0, -1, 0), True); hold(0.7)
        for s in (-1, 1): F.bar('metal', (s * 0.2 - a * 0.5, -b - 0.9, self.gy(T, -a * 0.5, -b - 0.9)), (s * 0.2 - a * 0.5, -b - 0.05, y + h + 0.9), 0.04, 0.04, G, skip='az')
        for i in range(9): t = (i + 0.5) / 10.5; F.bar('metal', (-a * 0.5 - 0.2, -b - 0.9 + 0.85 * t, y + (h + 0.9) * t), (-a * 0.5 + 0.2, -b - 0.9 + 0.85 * t, y + (h + 0.9) * t), 0.03, 0.03, G, skip='az')
        hold(1.0); self.solid(T, -a, a, -b, b, top)

    def board(self, x, z, deg, rows, w=3.2, h=1.9, y=1.7, head=None, neon=CYAN, legs=True):
        """A lit score board on two legs, dark, rows [(left word, right word, colour)] in lamps from its head down. Invented words only."""
        T = self.T(x, z, deg); F = T.small(); g = self.gy(T); y0, y1 = g + y, g + y + h; a = w / 2; hold(0.6)
        if legs: [(T.box('metal', s * a * 0.7 - 0.05, s * a * 0.7 + 0.05, -0.05, 0.05, self.gy(T, s * a * 0.7) - 0.3, y0, 0x5a5b64, 'bt'), self.post(T, s * a * 0.7, 0, 0.12, y)) for s in (-1, 1)]
        T.box('metal', -a, a, -0.12, 0.1, y0, y1, 0x2b2d36, ''); T.box('paint', -a + 0.07, a - 0.07, 0.1, 0.104, y0 + 0.07, y1 - 0.07, 0x15161c, 'nbtwe'); hold(1.0)
        q = y1 - 0.1
        if head: self.word(F, 0, 0.115, q - 0.3, head, 0.24, neon, 'lamp', lit=True, keep=0.2); q -= 0.42
        e = (q - y0 - 0.1) / max(1, len(rows))
        for i, (l, r, c) in enumerate(rows):
            s = min(0.26, e * 0.62)
            for text, side in ((l, -1), (r, 1)):
                if not text: continue
                n = outline(text, s, 'sans')[1] * 2; self.word(F, side * (a - 0.18 - n / 2), 0.115, q - e * (i + 0.5) - s / 2, text, s, c, 'lamp', lit=True, keep=0.2)
        self.pool(*self.xz(T, 0, 1.6), 2.2, neon, 0.2, oval=1.4, deg=deg)

    # ---- the workshop's own
    def dyno(self, T, u, v, y, col=0x2f3340, neon=LIME, screen=True, text='KW'):
        """A rolling road's bed along v for a car that stands on it (its driven wheels at v - 1.25, `lift` 0.12 in the list of parked cars, nose to +v): plates,
        two rollers, straps to the floor behind, a big fan before the nose, a screen with a power curve beside it. In a frame T of a hall at floor height y."""
        F = T.small(); hold(0.6); T.box('metal', u - 1.35, u + 1.35, v - 2.3, v + 2.0, y, y + 0.12, 0x6d7078, 'b')
        for e in (-1.55, -0.95):
            for s in (-1, 1): F.tube('metal', [(u + s * 0.42, v + e, y + 0.07), (u + s * 1.12, v + e, y + 0.07)], 0.12, 0xb9bdc3, 10)
        for s in (-1, 1): F.box('paint', u + s * 1.31 - 0.04, u + s * 1.31 + 0.04, v - 2.3, v + 2.0, y + 0.12, y + 0.135, 0xf0c23e, 'b'); F.bar('paint', (u + s * 0.45, v - 2.15, y + 0.42), (u + s * 1.0, v - 3.3, y + 0.03), 0.05, 0.012, 0xe5503f); F.lathe('metal', u + s * 1.0, v - 3.3, [(0.09, y), (0.09, y + 0.03)], STEEL, 8)
        c = (u, v + 3.15); T.box('metal', c[0] - 0.62, c[0] + 0.62, c[1] - 0.22, c[1] + 0.22, y + 0.1, y + 1.34, col, '')                                    # (the fan's box, its ring and blades)
        F.face('metal', [(c[0] + 0.52 * math.cos(2 * math.pi * i / 18), c[1] - 0.225, y + 0.72 + 0.52 * math.sin(2 * math.pi * i / 18)) for i in range(18)], 0x16171c, (0, -1, 0))
        for i in range(6): t = math.pi * i / 3; F.face('metal', [(c[0] + 0.07 * math.cos(t), c[1] - 0.235, y + 0.72 + 0.07 * math.sin(t)), (c[0] + 0.5 * math.cos(t), c[1] - 0.235, y + 0.72 + 0.5 * math.sin(t)), (c[0] + 0.5 * math.cos(t + 0.5), c[1] - 0.25, y + 0.72 + 0.5 * math.sin(t + 0.5))], 0xf0c23e, (0, -1, 0))
        for r in (0.2, 0.36, 0.52): F.tube('metal', [(c[0] + r * math.cos(2 * math.pi * i / 16), c[1] - 0.26, y + 0.72 + r * math.sin(2 * math.pi * i / 16)) for i in range(17)], 0.008, STEEL, 4)
        for i in range(7): F.box('metal', c[0] - 0.52, c[0] + 0.52, c[1] + 0.22, c[1] + 0.245, y + 0.24 + i * 0.145, y + 0.33 + i * 0.145, mixed(col, 0xffffff, 0.3), 'n')          # (slats at its back)
        [F.lathe('metal', c[0] + s * 0.5, c[1] + e, [(0.05, y), (0.05, y + 0.1)], DARK, 6) for s in (-1, 1) for e in (-0.16, 0.16)]; hold(1.0)
        if screen:                                                    # (its stand and curve, turned to the front)
            p, q = u + 1.85, v + 1.6; F.box('metal', p - 0.03, p + 0.03, q - 0.03, q + 0.03, y, y + 1.2, DARK, 'bt'); F.box('metal', p - 0.25, p + 0.25, q - 0.2, q + 0.2, y, y + 0.04, DARK, 'b'); T.box('metal', p - 0.48, p + 0.48, q - 0.03, q + 0.03, y + 1.15, y + 1.75, 0x1d1e25, ''); hold(0.15); F.face('lamp', [(p - 0.45, q + 0.032, y + 1.18), (p + 0.45, q + 0.032, y + 1.18), (p + 0.45, q + 0.032, y + 1.72), (p - 0.45, q + 0.032, y + 1.72)], 0x14202c, (0, 1, 0), True)
            for k, (g, hgt) in enumerate(((neon, 0.4), (PINK, 0.3))): F.tube('lamp', [(p - 0.4 + 0.8 * i / 12, q + 0.045, y + 1.22 + hgt * (math.sin(min(1.0, i / 12 * (1.05 - 0.2 * k) + 0.05) * math.pi * (0.55 + 0.17 * k)) ** 1.4)) for i in range(13)], 0.009, g, 4)
            self.word(F, p + 0.3, q + 0.05, y + 1.6, text, 0.08, WHITE, 'lamp', lit=True, keep=0.2); hold(1.0)
        self.post(T, u, v + 3.15, 0.55, 1.3)

    def tyrer(self, T, u, v, y, col=0xc8453e):
        """A tyre machine and a balancer side by side, a wheel on each, their backs to -v."""
        F = T.small(); hold(0.5); T.box('paint', u - 0.95, u - 0.25, v - 0.35, v + 0.35, y, y + 0.55, col, 'b'); F.lathe('metal', u - 0.6, v, [(0.24, y + 0.55), (0.24, y + 0.62)], STEEL, 10); T.box('paint', u - 0.72, u - 0.5, v - 0.55, v - 0.36, y, y + 1.75, col, 'b'); F.bar('metal', (u - 0.61, v - 0.45, y + 1.68), (u - 0.61, v + 0.05, y + 1.62), 0.1, 0.1, STEEL); F.bar('metal', (u - 0.61, v + 0.02, y + 1.72), (u - 0.61, v + 0.02, y + 0.95), 0.05, 0.05, 0xd9dce0)
        hold(1.0); self.flat(F, u - 0.6, v, y + 0.62, 0.32, 0.22); hold(0.5); T.box('paint', u + 0.25, u + 0.85, v - 0.35, v + 0.2, y, y + 0.85, dim(col, 0.9), 'b'); F.box('metal', u + 0.3, u + 0.8, v - 0.32, v - 0.24, y + 0.85, y + 1.2, DARK, 'b'); hold(0.2); F.box('lamp', u + 0.42, u + 0.68, v - 0.24, v - 0.236, y + 0.98, y + 1.1, 0xff6a5a, 'n', True); hold(1.0); self.wheel(F, u + 0.55, v + 0.36, y + 0.72, 0.31, 0.2, 0xd9dce0, 6)
        self.solid(T, u - 0.95, u + 0.85, v - 0.5, v + 0.35, y + 1.2)

    def flat(self, F, u, v, y, r=0.31, w=0.22, col=0xd9dce0, spokes=6, lip=0x9aa1a8):
        """A wheel lying down, its face up, a deep lip."""
        F.lathe('paint', u, v, [(r * 0.7, y), (r * 0.95, y), (r, y + w * 0.2), (r, y + w * 0.8), (r * 0.95, y + w), (r * 0.72, y + w)], RUBBER, 14, cap=False); F.lathe('metal', u, v, [(r * 0.72, y + w), (r * 0.68, y + w * 0.45)], lip, 14, cap=False); F.face('metal', [(u + r * 0.69 * math.cos(2 * math.pi * i / 12), v + r * 0.69 * math.sin(2 * math.pi * i / 12), y + w * 0.4) for i in range(12)], DARK, (0, 0, 1))
        for i in range(spokes): t = 2 * math.pi * i / spokes; F.bar('metal', (u + r * 0.08 * math.cos(t), v + r * 0.08 * math.sin(t), y + w * 0.62), (u + r * 0.69 * math.cos(t), v + r * 0.69 * math.sin(t), y + w * 0.5), r * 0.16, 0.03, col, skip='az')
        F.lathe('metal', u, v, [(r * 0.14, y + w * 0.5), (r * 0.12, y + w * 0.72)], dim(col, 0.7), 6)

    def rims(self, x, z, deg=0, n=4, col=0xe7c25a, spokes=6, r=0.3):
        """A set of deep wheels piled face up beside a car, the topmost seen into."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); q = self.r
        for i in range(n): u, v = q.uniform(-0.03, 0.03) * (i > 0), q.uniform(-0.03, 0.03) * (i > 0); self.flat(F, u, v, y + i * 0.23, r, 0.22, col, spokes) if i == n - 1 else F.lathe('paint', u, v, [(r * 0.8, y + i * 0.23), (r, y + i * 0.23 + 0.05), (r, y + i * 0.23 + 0.18), (r * 0.8, y + (i + 1) * 0.23)], dim(RUBBER, 0.95 + 0.2 * noise(i, x)), 12, cap=False)
        self.S.post(x, z, r, y + n * 0.23)

    def rimwall(self, T, u, v, y, n=5, rows=2, cols=(0xe7c25a, 0xe9e9ee, 0x9fd8d2, 0xd97a9c, 0x3a3c44, 0xb48a5a, 0xa98fd0), r=0.29):
        """Wheels shown on a wall behind them (its face at v, looking along +v), rows up, each its own colour, a tube of light under each row."""
        F = T.small()
        for j in range(rows):
            for i in range(n): self.wheel(F, u + (i - (n - 1) / 2) * 0.72, v + 0.14, y + j * 0.72, r, 0.18, cols[(i + j * 3) % len(cols)], (5, 6, 8, 5, 10)[(i + j) % 5], turn=0.3 * i)
            self.tube(T, [(u - n * 0.36, v + 0.1, y - 0.33 + j * 0.72), (u + n * 0.36, v + 0.1, y - 0.33 + j * 0.72)], COOL, 0.014)

    def turbo(self, F, u, v, y, r=0.13, col=0xc9ccd2):
        """A turbocharger: two snails back to back, a mouth, a flange."""
        for s, c, k in ((1, col, 1.0), (-1, 0x8a6f5a, 0.86)):
            P = [(u + s * 0.09, v + k * r * (0.72 + 0.1 * i / 12) * math.cos(2 * math.pi * i / 12), y + r + k * r * (0.72 + 0.1 * i / 12) * math.sin(2 * math.pi * i / 12)) for i in range(13)]; F.tube('metal', P + [(u + s * 0.09, v + k * r * 0.85, y + r * 2.1)], r * 0.36 * k, c, 7)
        for s in (-1, 1): F.tube('metal', [(u + s * 0.05, v, y + r), (u + s * 0.13, v, y + r)], r * 0.74, dim(col, 0.9) if s > 0 else 0x7d6250, 10); F.face('metal', [(u + s * 0.131, v + r * 0.74 * math.cos(2 * math.pi * i / 10), y + r + r * 0.74 * math.sin(2 * math.pi * i / 10)) for i in range(10)], dim(col, 0.95) if s > 0 else 0x86695a, (s, 0, 0))
        F.tube('metal', [(u - 0.06, v, y + r), (u + 0.21, v, y + r)], r * 0.42, dim(col, 0.8), 8); F.face('metal', [(u + 0.211, v + r * 0.36 * math.cos(2 * math.pi * i / 8), y + r + r * 0.36 * math.sin(2 * math.pi * i / 8)) for i in range(8)], 0x1c1d22, (1, 0, 0))

    def parts(self, x, z, deg, cloth=0x3d3a55, name=None):
        """A trestle table of go-faster parts under a cloth: turbos, an intercooler, a steering wheel, gauges, folded shirts, a price card without a price."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); hold(0.5); T.box('sheet', -0.95, 0.95, -0.38, 0.38, y + 0.06, y + 0.76, cloth, 'b'); t = y + 0.76
        self.turbo(F, -0.7, 0.05, t); self.turbo(F, -0.3, -0.12, t, 0.1, 0xe0e3e8); F.box('metal', -0.08, 0.5, -0.32, -0.24, t, t + 0.26, 0xb9bdc3, 'b'); [F.box('metal', -0.07, 0.49, -0.24, -0.235, t + 0.03 + i * 0.045, t + 0.05 + i * 0.045, 0x7c8088, 'n') for i in range(5)]
        F.tube('paint', [(0.2 + 0.17 * math.cos(2 * math.pi * i / 14), 0.08 + 0.17 * math.sin(2 * math.pi * i / 14), t + 0.05) for i in range(15)], 0.016, 0x26262c, 5); [F.bar('metal', (0.2, 0.08, t + 0.03), (0.2 + 0.16 * math.cos(a), 0.08 + 0.16 * math.sin(a), t + 0.05), 0.03, 0.01, STEEL) for a in (0.5, 2.6, 4.71)]
        for i in range(3): F.lathe('metal', 0.55 + i * 0.12, 0.2, [(0.045, t), (0.045, t + 0.05)], DARK, 9); hold(0.2); F.face('lamp', [(0.55 + i * 0.12 + 0.036 * math.cos(2 * math.pi * j / 8), 0.2 + 0.036 * math.sin(2 * math.pi * j / 8), t + 0.052) for j in range(8)], (AMBER, CYAN, RED)[i], (0, 0, 1), True); hold(0.5)
        for i, c in enumerate((0xd97a9c, 0x5f9ea8, 0xe9e4d8)): F.box('sheet', 0.6, 0.88, -0.3, -0.04, t + i * 0.035, t + i * 0.035 + 0.03, c, 'b')
        if name: self.word(F, 0, 0.385, y + 0.32, name, 0.24, WHITE, font='slant', keep=0.5)
        hold(1.0); self.solid(T, -0.95, 0.95, -0.38, 0.38, t)

    def cans(self, x, z, deg=0, n=3, col=0xc8453e):
        """Fuel cans in a row, a funnel on one."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); hold(0.5)
        for i in range(n): u = (i - (n - 1) / 2) * 0.24; F.box('paint', u - 0.08, u + 0.08, -0.17, 0.17, y, y + 0.42, dim(col if i % 3 != 1 else 0x3f6f9a, 0.95), 'b'); F.bar('metal', (u, -0.1, y + 0.47), (u, 0.1, y + 0.47), 0.03, 0.02, DARK); F.lathe('metal', u, 0.13, [(0.03, y + 0.42), (0.03, y + 0.48)], STEEL, 6)
        hold(1.0)

    def carrier(self, x, z, deg, l=5.4, col=0x3a3c44, ramps=True):
        """A twin-axle open car trailer, its drawbar to +u, ramps down at the back (a car stands on it by the list of parked cars, deg + 90, lift 0.55)."""
        T = self.T(x, z, deg); F = T.small(); a, b = l / 2, 1.0; y = self.gy(T); q = y + 0.52; hold(0.6)
        for s in (-1, 1): T.box('metal', -a, a, *sorted((s * 0.42, s * 0.95)), q - 0.05, q, 0x9aa1a8, ''); T.box('metal', -a, a, *sorted((s * 0.95, s * 1.02)), q - 0.12, q + 0.06, col, ''); [self.wheel(F, u, s * 1.14, y + 0.3, 0.3, 0.18, 0xc9ccd2, 5) for u in (-0.55, 0.2)]; F.box('paint', -0.95, 0.6, *sorted((s * 1.03, s * 1.26)), y + 0.62, y + 0.65, col, '')
        for i in range(5): F.box('metal', -a + (l - 0.1) * i / 4, -a + (l - 0.1) * i / 4 + 0.08, -0.95, 0.95, q - 0.13, q - 0.05, col, '')
        F.bar('metal', (a, -0.7, q - 0.08), (a + 1.2, 0, q - 0.1), 0.08, 0.08, col); F.bar('metal', (a, 0.7, q - 0.08), (a + 1.2, 0, q - 0.1), 0.08, 0.08, col); F.lathe('metal', a + 1.1, 0.12, [(0.09, y), (0.09, y + 0.05), (0.03, y + 0.06), (0.03, y + 0.75)], STEEL, 6); F.box('metal', a - 0.35, a - 0.05, -0.3, 0.3, q, q + 0.3, 0xc8453e, 'b')
        if ramps: [F.bar('metal', (-a, s * 0.68, q - 0.03), (-a - 1.6, s * 0.68, self.gy(T, -a - 1.6, s * 0.68) + 0.03), 0.4, 0.05, 0x9aa1a8) for s in (-1, 1)]
        for s in (-1, 1): hold(0.2); F.box('lamp', -a - 0.02, -a, s * 0.85 - 0.1, s * 0.85 + 0.1, q - 0.1, q - 0.02, 0xff4a3a, 'e', True); hold(0.6)
        hold(1.0); self.solid(T, -a, a, -1.05, 1.05, q + 0.05)

    def vending(self, x, z, deg, col=0xe9e6ef, neon=CYAN, name='KYLMÄÄ'):
        """A drinks machine that lights a dark corner: rows of cans behind glass."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T); hold(0.5); T.box('metal', -0.48, 0.48, -0.36, 0.36, y + 0.04, y + 1.86, col, ''); hold(0.15); T.face('lamp', [(-0.42, 0.365, y + 0.86), (0.42, 0.365, y + 0.86), (0.42, 0.365, y + 1.56), (-0.42, 0.365, y + 1.56)], 0xf2f7ff, (0, 1, 0), True); T.face('lamp', [(-0.42, 0.365, y + 1.6), (0.42, 0.365, y + 1.6), (0.42, 0.365, y + 1.8), (-0.42, 0.365, y + 1.8)], mixed(neon, 0x202030, 0.25), (0, 1, 0), True)
        for j in range(3):
            for i in range(8): u = -0.36 + i * 0.103; F.box('paint', u - 0.034, u + 0.034, 0.37, 0.39, y + 0.9 + j * 0.22, y + 1.03 + j * 0.22, (0xd9584f, 0x4f8fb0, 0x6fae7a, 0xf0c23e, 0x8d6fb8, 0x33343b, 0xe58fae)[(i * 2 + j * 3) % 7], 'n')
            F.box('metal', -0.42, 0.42, 0.366, 0.4, y + 0.875 + j * 0.22, y + 0.89 + j * 0.22, STEEL, 'n')
        self.word(F, 0, 0.37, y + 1.65, name, 0.1, WHITE, 'lamp', lit=True, keep=0.2); hold(0.5); F.box('metal', -0.3, 0.3, 0.36, 0.372, y + 0.2, y + 0.42, DARK, 'n'); F.box('metal', 0.26, 0.4, 0.36, 0.375, y + 0.6, y + 0.78, DARK, 'n'); hold(1.0); self.solid(T, -0.48, 0.48, -0.36, 0.36, y + 1.86); self.pool(*self.xz(T, 0, 1.1), 1.7, mixed(neon, 0xffffff, 0.4), 0.22)

    def ramp(self, x, z, deg, n=2):
        """A pair of drive-up ramps for a low car's front wheels (+v the way one drives up)."""
        T = self.T(x, z, deg); F = T.small(); y = self.gy(T)
        for s in (-1, 1): u = s * 0.72; F.face('paint', [(u - 0.15, -0.9, y + 0.01), (u + 0.15, -0.9, y + 0.01), (u + 0.15, 0.1, y + 0.2), (u - 0.15, 0.1, y + 0.2)], 0xf0c23e, (0, -0.2, 1)); F.box('paint', u - 0.15, u + 0.15, 0.1, 0.45, y, y + 0.2, DARK, 'b'); F.face('paint', [(u - 0.15, 0.45, y), (u + 0.15, 0.45, y), (u + 0.15, 0.45, y + 0.2), (u - 0.15, 0.45, y + 0.2)], DARK, (0, 1, 0))
