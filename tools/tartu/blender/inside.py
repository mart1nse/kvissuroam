"""Rooms with tall windows, arches and vaults for halls.py: the insides of Tartu's old sights whose outsides other recipes draw (jaanihall.py,
vaksalhall.py, raekojahall.py ...; Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible to drive into").
A wall is an outline over (metres along its line, height) with its openings cut out of it, laid in plates small enough for their corners' light; a window is
its deep reveal, a lit pane (part `lamp`: the evening outside) with its bars, and a lamp before it that lets the light fall in."""
from halls import *
import halls
import fronts

DUSK, ROSE = 0x9fb0dc, 0xf3c3a0                          # (what the panes show: the sky away from the sun, and towards it)


def rect(s0, s1, y0, y1): return box(s0, y0, s1, y1)
def head(s, w, y0, y1, rise, kind='point'):
    """An opening's edge from its foot up over its head and down: [(s, y) ...]; kind: point, round, seg or None (a straight top)."""
    if not kind: return [(s - w / 2, y0), (s - w / 2, y1), (s + w / 2, y1), (s + w / 2, y0)]
    return [(s - w / 2, y0)] + [(s + a, y1 - rise + b) for a, b in fronts.arc(w, rise, kind)] + [(s + w / 2, y0)]


def plate(k, l, shape, part, col, size=1.7, o=0.0, lit=False, tall=None):
    """An outline (s, y) on a line as plates about `size` long; col: a colour, or f(s, y)."""
    for g in getattr(shape, 'geoms', [shape]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.01: continue
        a0, b0, a1, b1 = g.bounds; tall_ = tall or size; n, m = max(1, round((a1 - a0) / size)), max(1, round((b1 - b0) / tall_))
        for i in range(n):
            for j in range(m):
                c = g.intersection(box(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * j / m, a0 + (a1 - a0) * (i + 1) / n, b0 + (b1 - b0) * (j + 1) / m))
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.003: continue
                    for q in convexes(r):
                        C = (lambda u, v, y: col(0, y)) if callable(col) else col
                        for t in range(1, len(q) - 1, 2): k.face(part, [l.P(*p[:1], o, p[1]) for p in (q[0], q[t], q[t + 1])] + ([l.P(q[t + 2][0], o, q[t + 2][1])] if t + 2 < len(q) else []), C, l.N, lit)


def edge(k, l, pts, o0, o1, part, col, step=1.6, foot=False):
    """The depth of an opening along its edge, from o0 to o1 out of the line."""
    s = sum(p[0] for p in pts) / len(pts); y = sum(p[1] for p in pts) / len(pts); m = max(1, round(abs(o1 - o0) / step))
    for (a, ya), (b, yb) in zip(pts, pts[1:] + (pts[:1] if foot else [])):
        w = math.hypot(b - a, yb - ya); n = max(1, round(w / step))
        if w < 1e-4: continue
        nx, ny = -(yb - ya) / w, (b - a) / w
        if nx * (s - (a + b) / 2) + ny * (y - (ya + yb) / 2) < 0: nx, ny = -nx, -ny
        for i in range(n):
            for j in range(m):
                q = [(a + (b - a) * t / n, ya + (yb - ya) * t / n) for t in (i, i + 1)]; e, f = o0 + (o1 - o0) * j / m, o0 + (o1 - o0) * (j + 1) / m
                k.face(part, [l.P(q[0][0], e, q[0][1]), l.P(q[1][0], e, q[1][1]), l.P(q[1][0], f, q[1][1]), l.P(q[0][0], f, q[0][1])], col, (nx * l.d[0], nx * l.d[1], ny))


def pane(k, l, s, w, y0, y1, rise=0.0, kind='point', deep=0.6, part='lit render', col=WHITE, lights=2, row=1.1, sky=DUSK, power=2.2, bar=0xb7ada2, sill=None, rosy=0.45):
    """A window seen from inside; returns what it takes out of its wall."""
    P = head(s, w, y0, y1, rise, kind); edge(k, l, P, -deep, 0.0, part, col, foot=True); q = Polygon(P)
    top = mixed(sky, 0xffffff, 0.25); low = mixed(sky, ROSE, rosy); y_ = lambda _, y: mixed(low, top, max(0, min(1, (y - y0) / (y1 - y0)))); plate(k, l, q, 'lamp', y_, 3.0, -deep, True, 2.0)
    at = lambda x: q.intersection(LineString([(x, y0 - 1), (x, y1 + 1)])).bounds[3]
    for i in range(1, lights): x = s - w / 2 + w * i / lights; l.block(k, 'lit render', x - 0.05, x + 0.05, -deep, -deep + 0.1, y0, at(x), bar, 'itb')
    for y in np.arange(y0 + row, y1 - rise * 0.5, row): l.block(k, 'lit render', s - w / 2, s + w / 2, -deep, -deep + 0.05, y - 0.025, y + 0.025, dim(bar, 0.8), 'iaz')
    n = max(1, round((y1 - y0) / 2.6))
    if power:
        for i in range(n): H.lamps.append((*l.p(s, 0.35), y0 + (y1 - y0) * (i + 0.5) / n, power / n * 1.6))
    return q


def vault(k, u0, u1, v0, v1, y0, rise, part='lit render', col=WHITE, n=7, rib=None, w=0.16):
    """A cross vault over a bay: two pointed barrels through one another, ribs along its two diagonals."""
    f = lambda t: math.sqrt(max(0.0, 1 - (abs(2 * t - 1)) ** 1.7)); z = lambda a, b: y0 + rise * max(f(a), f(b)); p = lambda a, b: (u0 + (u1 - u0) * a, v0 + (v1 - v0) * b, z(a, b))
    G = [0.5 - 0.5 * math.cos(math.pi * i / n) for i in range(n + 1)]
    for i in range(n):
        for j in range(n):
            a, b, c, d = G[i], G[i + 1], G[j], G[j + 1]; m = ((a + b) / 2, (c + d) / 2); e = 0.02
            nr = (-(z(m[0] + e, m[1]) - z(m[0] - e, m[1])) / (2 * e * (u1 - u0)), -(z(m[0], m[1] + e) - z(m[0], m[1] - e)) / (2 * e * (v1 - v0)), 1)
            q = [p(a, c), p(b, c), p(b, d), p(a, d)]; tri = [(0, 1, 2), (0, 2, 3)] if (m[0] - 0.5) * (m[1] - 0.5) > 0 else [(0, 1, 3), (1, 2, 3)]
            for t in tri: k.face(part, [q[x] for x in t], col, tuple(-x for x in nr))
    if rib:
        R = [i / (n + 3) for i in range(n + 4)]
        for g in (0, 1):
            L = [p(t, t if g == 0 else 1 - t) for t in R]; L = [(a, b, c - 0.05) for a, b, c in L]
            for a, b in zip(L, L[1:]): k.bar('lit render', a, b, w, w, rib, 'az')


def pier(k, u, v, hu, hv, y0, y1, part, col, cut=0.25, step=2.0, cap=None, foot=None):
    """A pillar with its corners taken off, a foot and a head that step out."""
    def shaft(a, b, c, y0, y1, col, part, ends=False):
        P = [(-a + c, -b), (a - c, -b), (a, -b + c), (a, b - c), (a - c, b), (-a + c, b), (-a, b - c), (-a, -b + c)]; n = max(1, round((y1 - y0) / step))
        for p, q in zip(P, P[1:] + P[:1]):
            m = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2); e = (q[1] - p[1], -(q[0] - p[0])); g = 1 if e[0] * m[0] + e[1] * m[1] > 0 else -1
            for i in range(n): ya, yb = y0 + (y1 - y0) * i / n, y0 + (y1 - y0) * (i + 1) / n; k.face(part, [(u + p[0], v + p[1], ya), (u + q[0], v + q[1], ya), (u + q[0], v + q[1], yb), (u + p[0], v + p[1], yb)], col, (e[0] * g, e[1] * g, 0))
        if ends:
            for y, up in ((y0, -1), (y1, 1)): k.face(part, [(u + P[0][0], v + P[0][1], y), (u + P[1][0], v + P[1][1], y), (u + P[2][0], v + P[2][1], y), (u + P[7][0], v + P[7][1], y)], col, (0, 0, up)); k.face(part, [(u + P[7][0], v + P[7][1], y), (u + P[2][0], v + P[2][1], y), (u + P[3][0], v + P[3][1], y), (u + P[6][0], v + P[6][1], y)], col, (0, 0, up)); k.face(part, [(u + P[6][0], v + P[6][1], y), (u + P[3][0], v + P[3][1], y), (u + P[4][0], v + P[4][1], y), (u + P[5][0], v + P[5][1], y)], col, (0, 0, up))
    a, b = y0 + (0.55 if foot else 0), y1 - (0.45 if cap else 0); shaft(hu, hv, cut, a, b, col, part)
    if foot: shaft(hu + 0.12, hv + 0.12, cut + 0.05, y0, a, foot, 'lit render', True)
    if cap: shaft(hu + 0.06, hv + 0.06, cut, b, b + 0.2, cap, 'lit render', True); shaft(hu + 0.14, hv + 0.14, cut, b + 0.2, y1, cap, 'lit render', True)


def beams(k, u0, u1, v0, v1, y, col, step=1.5, along='v', plank=None, h=0.34, w=0.22):
    """A flat ceiling of boards on beams."""
    tiles(k, 'lit boards', box(u0, v0, u1, v1), y, 2.0, plank or dim(col, 1.15), -1); a0, a1 = (u0, u1) if along == 'v' else (v0, v1); n = round((a1 - a0) / step)
    for i in range(1, n):
        a = a0 + (a1 - a0) * i / n; e = (a - w / 2, a + w / 2)
        k.box('lit wood', *(e if along == 'v' else (u0, u1)), *((v0, v1) if along == 'v' else e), y - h, y, col, 't')


def pew(k, u, v0, v1, back=-1, col=OAK2):
    """A church bench across the nave, its back on the side `back`."""
    f = H.floor; k.box('lit wood', u - 0.2, u + 0.2, v0, v1, f + 0.42, f + 0.47, col); q = u + back * 0.22; k.box('lit wood', q - 0.03, q + 0.03, v0, v1, f + 0.1, f + 0.92, col, 'b')
    for v in (v0, v1 - 0.05): k.box('lit wood', u - 0.26, u + 0.24, v, v + 0.05, f, f + 0.8, dim(col, 0.85), 'b')


def jambs(l, a, b, o0, o1, top):
    """What a car meets of an opening's two sides, from o0 to o1 out of the line."""
    wall(l.p(a, o0), l.p(a, o1), l.d, top); wall(l.p(b, o0), l.p(b, o1), (-l.d[0], -l.d[1]), top)
