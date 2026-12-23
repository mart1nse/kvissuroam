"""Rõngu's landmarks modelled in Blender (Martin, 23 Dec 2026: "build rõngu, with the realism from all land board pics etc you
can find"): the church of St Michael, the ruin of the bishop's vassals' castle, the song stage on Hiugemäe. A Tartu page with
Rõngu on it alone (?city=tartu&fin=1); src/world/tartu/landmarks.js sets them down as Tartu's (src/world/rongu/marks.js says where).

    /path/to/python-with-bpy tools/rongu/blender/landmarks.py [--file kirik|linnus|lava|coop|kevili] [--samples 48] [--only spire]

The toolbox, the frame (u along the front to the right as seen from before it, y up, v out to the viewer) and the files' form are
tools/tartu/blender/landmarks.py's; the files go to public/data/rongu/bake/lm-<file>.bin. Measured on the Land Board's laser flight
of 2022 and its slanted air photos, the church's front read off Mapillary street photographs (CC BY-SA, never in the repo).
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
import street as S                                                # noqa: E402
import landmarks as T                                             # noqa: E402
from landmarks import GLASS, Face, arc, bar_on, cuts, mix, mould, quad, rnd     # noqa: E402
from street import pipe, shade, turned                            # noqa: E402

spec = importlib.util.spec_from_file_location('rplmarks', os.path.join(HERE, '..', '..', 'rpl', 'blender', 'landmarks.py'))
R = importlib.util.module_from_spec(spec); spec.loader.exec_module(R)       # (Rapla's church: `under`, `seams`, `frieze`)
S.OUT = os.path.join(S.ROOT, 'public', 'data', 'rongu', 'bake')
PIECES = ('wall', 'stone', 'brick', 'glass', 'lit')


# ------------------------------------------------------------------ paint that is worn as the real walls are
def noise(seed, x, y):
    """Smooth value noise, 0 to 1."""
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j
    f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    v = lambda a, b: rnd(seed, i + a, j + b)
    return (v(0, 0) * (1 - f) + v(1, 0) * f) * (1 - g) + (v(0, 1) * (1 - f) + v(1, 1) * f) * g


class Skin:
    """A plastered wall's colour at a place on it: worn in broad patches and in streaks down it, darker at its foot."""
    def __init__(s, col, worn, seed, amt=0.9, foot=1.3): s.col, s.worn, s.seed, s.amt, s.foot = col, worn, seed, amt, foot

    def __call__(s, f, a, y, d=0.0):
        p = f.at(a, d, 0.0); x = p[0] * 0.83 - p[1] * 1.19
        w = 0.6 * noise((s.seed, 1), x / 3.1, y / 2.6) + 0.4 * noise((s.seed, 2), x / 0.8, y / 4.5)
        w = max(0.0, (w - 0.42) / 0.58)
        low = max(0.0, 1 - y / s.foot) * 0.5 if s.foot else 0.0
        return shade(mix(s.col, s.worn, min(1.0, s.amt * w * 1.5 + low)), 0.95 + 0.1 * noise((s.seed, 3), x / 1.4, y / 1.4))


def dense(xs, step):
    out = []
    for a, b in zip(xs, xs[1:]):
        n = max(1, math.ceil((b - a) / step - 0.3)); out += [a + (b - a) * i / n for i in range(n)]
    return out + [xs[-1]]


def plaster(k, f, s0, s1, y0, y1, skin, holes=(), lo=None, d=0.0, step=1.7, to='wall'):
    """A wall's face without its holes (s0, s1, y0, y1), each corner its own tone; lo(s): the slope it ends on at its top."""
    ss, ys = dense(cuts(s0, s1, [(h[0], h[1]) for h in holes], 0.25), step), dense(cuts(y0, y1, [(h[2], h[3]) for h in holes], 0.25), step)
    for a, b in zip(ss, ss[1:]):
        for c, e in zip(ys, ys[1:]):
            m, n = (a + b) / 2, (c + e) / 2
            if any(h[0] < m < h[1] and h[2] < n < h[3] for h in holes): continue
            P = [(a, c), (b, c), (b, e), (a, e)]
            if lo: P = R.under(P, lo)
            if len(P) > 2: f.quad(k, to, [(p, d, q) for p, q in P], [skin(f, p, q) for p, q in P])


def parc(c, y, r, n=8, q=1.35):
    """A pointed arch over a half width r, left to right: each side a piece of a circle q times as wide (1: a round arch)."""
    if q <= 1.001: return arc(c, y, r, n)
    B = q * r; end = math.acos((r - B) / B); m = n // 2
    left = [(c - r + B + B * math.cos(math.pi - (math.pi - end) * i / m), y + B * math.sin(math.pi - (math.pi - end) * i / m)) for i in range(m + 1)]
    return left + [(2 * c - s, h) for s, h in reversed(left[:-1])]


def fan(k, f, pts, d, col, to):
    k.parts[to].append(('quads', [[f.at(s, d, y) for s, y in pts]], col, f.out(0, 1, 0)))


def gothic(k, f, c, lo, sp, r, skin, seed, nx=2, ny=4, deep=0.34, trim=0.16, tcol=None, q=1.35, fill=None, slats=None, bars=0x6d5f5c, sill=True, n=8, d=0.0, out=0.05, lit=0.0):
    """A pointed window: what of the wall its square hole leaves open, the band round it, its reveal, its panes (or a blind panel's
    colour, or a belfry's slats). Gives back the hole for `plaster`."""
    B = r + trim; A = parc(c, sp, B, n, q); top = max(p[1] for p in A) + 0.06
    for p, g in zip(A, A[1:]):
        P = [p, g, (g[0], top), (p[0], top)]; f.quad(k, 'wall', [(s, d, y) for s, y in P], [skin(f, s, y) for s, y in P])
    I = parc(c, sp, r, n, q); g = d - deep; tc = tcol or skin.col
    inner, outer = [(c - r, lo), *I, (c + r, lo)], [(c - B, lo), *A, (c + B, lo)]
    for (a, b), (e, h) in zip(zip(inner, inner[1:]), zip(outer, outer[1:])):
        if trim:
            f.quad(k, 'wall', [(a[0], d + out, a[1]), (b[0], d + out, b[1]), (h[0], d + out, h[1]), (e[0], d + out, e[1])], tc)
            m = ((e[0] + h[0]) / 2 - c, 0, max(0.0, (e[1] + h[1]) / 2 - sp)); f.quad(k, 'wall', [(e[0], d, e[1]), (h[0], d, h[1]), (h[0], d + out, h[1]), (e[0], d + out, e[1])], shade(tc, 0.94), m)
        m = (c - (a[0] + b[0]) / 2, 0, -max(0.0, (a[1] + b[1]) / 2 - sp))
        f.quad(k, 'wall', [(a[0], g, a[1]), (b[0], g, b[1]), (b[0], d + (out if trim else 0), b[1]), (a[0], d + (out if trim else 0), a[1])], shade(tc, 0.95), m)
    f.quad(k, 'wall', [(c - r, g, lo), (c + r, g, lo), (c + r, d + out, lo - 0.04), (c - r, d + out, lo - 0.04)], shade(tc, 0.96), (0, 0.2, 1))
    if sill: f.block(k, 'wall', c - B - 0.05, c + B + 0.05, d, d + 0.13, lo - 0.17, lo - 0.03, tc, 0.02)
    apex = max(p[1] for p in I)
    top_ = lambda s: next((a[1] + (b[1] - a[1]) * (s - a[0]) / max(1e-6, b[0] - a[0]) for a, b in zip(I, I[1:]) if a[0] - 1e-6 <= s <= b[0] + 1e-6), sp)
    if fill is not None:                                      # a blind panel
        f.quad(k, 'wall', [(c - r, g, lo), (c + r, g, lo), (c + r, g, sp), (c - r, g, sp)], fill); fan(k, f, I, g, fill, 'wall'); return (c - B, c + B, lo, top)
    if slats is not None:
        f.quad(k, 'wall', [(c - r, g, lo), (c + r, g, lo), (c + r, g, sp), (c - r, g, sp)], 0x2a2226); fan(k, f, I, g, 0x2a2226, 'wall')
        m = round((apex - lo) / 0.22)
        for i in range(m):
            y = lo + (apex - lo) * i / m; h = r if y <= sp else max((abs(s - c) for s, z in I if z >= y), default=0.0) * 0.96
            if h > 0.12: f.quad(k, 'wall', [(c - h, d - 0.08, y + 0.01), (c + h, d - 0.08, y + 0.01), (c + h, g + 0.04, y + 0.17), (c - h, g + 0.04, y + 0.17)], shade(slats, 0.88 + 0.2 * rnd(seed, i)), (0, 1, 1))
        for s in (c - r + 0.04, c, c + r - 0.04): bar_on(k, f, s - 0.04, s + 0.04, lo, top_(s) - 0.02, d - 0.09, d - 0.04, shade(slats, 0.9))
        return (c - B, c + B, lo, top)
    g += 0.02; to = 'lit' if rnd(seed, 'l') < lit else 'glass'
    pane = lambda i, j: shade(GLASS, 0.82 + 0.34 * rnd(seed, i, j)) if to == 'glass' else shade(0xe0b088, 0.8 + 0.25 * rnd(seed, i, j))
    X = [c - r + 2 * r * i / nx for i in range(nx + 1)]; Y = [lo + (sp - lo) * j / ny for j in range(ny + 1)]
    for i in range(nx):
        for j in range(ny): f.quad(k, to, [(X[i], g, Y[j]), (X[i + 1], g, Y[j]), (X[i + 1], g, Y[j + 1]), (X[i], g, Y[j + 1])], pane(i, j))
    fan(k, f, I, g, pane(0, 'top'), to)
    for i in range(nx + 1):
        w = 0.05 if i in (0, nx) else 0.024; s = min(max(X[i], c - r + w), c + r - w); bar_on(k, f, s - w, s + w, lo, top_(X[i]) - 0.01 if 0 < i < nx else sp, g, g + 0.05, bars)
    for j in range(ny + 1): w = 0.045 if j in (0, ny) else 0.022; bar_on(k, f, c - r, c + r, Y[j] - w * (j > 0), Y[j] + w, g, g + 0.044, bars)
    return (c - B, c + B, lo, top)


def slot(k, f, c, y0, y1, w, tcol, seed, deep=0.3, ny=3, nx=1, bars=0x5e4a48, trim=0.0):
    """A small square window."""
    T.hollow(k, f, c - w, c + w, y0, y1, 0, deep, tcol)
    T.panes_on(k, f, [c - w + 2 * w * i / nx for i in range(nx + 1)], [y0 + (y1 - y0) * i / ny for i in range(ny + 1)], -deep, bars, T.panes(seed), w=0.035, t=0.04, edge=0.05)
    f.block(k, 'wall', c - w - 0.08, c + w + 0.08, 0, 0.08, y0 - 0.1, y0, tcol, 0.015)
    return (c - w, c + w, y0, y1)


RUST, PALE = 0x875448, 0xaba29e


def sheets(k, pts, nx, ny, out, seed, share=0.24):
    """An old sheet roof: red-brown rust with whole sheets still pale, in columns from the eaves up. pts: eave left, eave right, top right, top left."""
    A, B, C, D = pts
    P = lambda x, y: tuple((a + (b - a) * x) * (1 - y) + (d + (c - d) * x) * y for a, b, c, d in zip(A, B, C, D))
    for i in range(nx):
        shift = rnd(seed, i, 's')
        for j in range(ny):
            a, b, c, d = i / nx, (i + 1) / nx, j / ny, (j + 1) / ny
            q = [P(a, c), P(b, c), P(b, d), P(a, d)]; q = [x for m, x in enumerate(q) if sum(abs(u - v) for u, v in zip(x, q[m - 1])) > 1e-4]
            if len(q) < 3: continue
            w = noise((seed, 'p'), i / 5.0, (j + shift) / 1.6) * 0.5 + rnd(seed, i, j) * 0.5
            c_ = mix(RUST, 0x6e3c36, 0.7 * rnd(seed, i, j, 1)) if w < 1 - share - 0.14 else mix(RUST, PALE, 0.55 + 0.45 * rnd(seed, i, j, 2))
            quad(k, 'wall', q, shade(c_, 0.94 + 0.12 * rnd(seed, i, j, 3)), out)


# ------------------------------------------------------------------ the church (1901, R. von Engelhardt; the tower's older foot): its front
# looks west, 10.7 degrees off. y 0 at the front's ground, world 31.3; u to the south.
OCHRE, CREAM, WORN, TRIM = 0xd0b48b, 0xdfcdab, 0xa98b69, 0xe6d8b6
ZINC, ZINCD, IRON, SHUT = 0xaeb9c4, 0x8f9ba8, 0x4a4346, 0xa5524a
TC, TH, V0, V1 = -0.12, 3.02, 2.9, -2.8                             # the tower: its middle's u, half its width, its front and back
N0, N1 = -6.7, 6.5                                                  # the nave's walls
X0, X1, XV0, XV1 = -11.5, 11.0, -20.4, -33.4                         # the transept
EAVE, RIDGE = 9.9, 16.43
FLAT = [[(-40, 30, 0.2), (40, 30, 0.2), (40, -60, 0.45), (-40, -60, 0.45)]]
tower, nave = Skin(OCHRE, WORN, 'kt'), Skin(CREAM, 0xc0a37c, 'kn', 0.8)


def tower_faces(h=TH, a=V0, b=V1): return [Face((TC - h, a), (TC + h, a)), Face((TC + h, a), (TC + h, b)), Face((TC + h, b), (TC - h, b)), Face((TC - h, b), (TC - h, a))]


def kr_front(k):
    """The tower up to the wings' ridge: the deep round door, the round window, the pair of pointed windows, the buttresses at its corners."""
    k.at, k.low, k.floor = (TC, 7.0, 0.0), -0.4, FLAT
    F = tower_faces(); f = F[0]; m = TH; holes = []
    # the door
    B, sp = 1.5, 2.95; A = arc(m, sp, B, 12); top = sp + B + 0.06
    for p, g in zip(A, A[1:]): P = [p, g, (g[0], top), (p[0], top)]; f.quad(k, 'wall', [(s, 0, y) for s, y in P], [tower(f, s, y) for s, y in P])
    holes.append((m - B, m + B, -0.8, top))
    ring = [(1.5, 0.05), (1.32, 0.05), (1.32, -0.2), (1.2, -0.26), (1.2, -0.46), (1.08, -0.52), (1.08, -0.72)]
    path = lambda r: [(m - r, 0.1), *arc(m, sp, r, 12), (m + r, 0.1)]
    for (r0, d0), (r1, d1) in zip(ring, ring[1:]):
        for (a, b), (e, h) in zip(zip(path(r0), path(r0)[1:]), zip(path(r1), path(r1)[1:])):
            o = (m - (a[0] + b[0]) / 2, 0, -max(0.0, (a[1] + b[1]) / 2 - sp))
            if abs(r0 - r1) < 1e-6: f.quad(k, 'wall', [(a[0], d0, a[1]), (b[0], d0, b[1]), (h[0], d1, h[1]), (e[0], d1, e[1])], shade(TRIM, 0.93), o)
            else: f.quad(k, 'wall', [(a[0], d0, a[1]), (b[0], d0, b[1]), (h[0], d1, h[1]), (e[0], d1, e[1])], TRIM, (o[0] * 0.2, 1, o[2] * 0.2))
    r, g = 1.08, -0.72; PLANK, RAIL = 0xe7d3c2, 0xb9877b
    fan(k, f, [(m - r, 0.1), *arc(m, sp, r, 12), (m + r, 0.1)], g, shade(PLANK, 0.95), 'wall')
    for e in (-1, 1):
        for s in (0.05, 0.98): a, b = sorted((m + e * (s - 0.05), m + e * (s + 0.05))); bar_on(k, f, a, b, 0.12, sp + math.sqrt(max(0.0, r * r - s * s)) - 0.03, g, g + 0.05, RAIL)
        for y in (0.2, 1.05, 1.95, 2.9): a, b = sorted((m + e * 0.1, m + e * 0.94)); bar_on(k, f, a, b, y - 0.06, y + 0.06, g, g + 0.045, RAIL)
        for i in range(4): s = 0.24 + 0.17 * i; bar_on(k, f, m + e * s - 0.006, m + e * s + 0.006, 0.26, 2.84, g, g + 0.012, shade(PLANK, 0.7))
    pipe(k, [f.at(m + 0.16, g + 0.05, 1.3), f.at(m + 0.16, g + 0.12, 1.33), f.at(m + 0.16, g + 0.12, 1.5), f.at(m + 0.16, g + 0.05, 1.53)], 0.014, 5, IRON, 'wall')
    k.box('stone', TC - 1.6, TC + 1.6, V0 - 0.72, V0 + 0.55, -0.4, 0.12, 0xa9a29a)
    # the round window
    c, r = 6.6, 0.86; q = (m - 1.0, m + 1.0, c - 1.0, c + 1.0); n = 16
    pt = lambda a, rr: (m + rr * math.cos(a), c + rr * math.sin(a))
    def edge(a): e = 1.0 / max(abs(math.cos(a)), abs(math.sin(a))); return (m + e * math.cos(a), c + e * math.sin(a))
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; P = [pt(a, r), pt(b, r), edge(b), edge(a)]; f.quad(k, 'wall', [(s, 0, y) for s, y in P], [tower(f, s, y) for s, y in P])
        for (r0, d0), (r1, d1) in (((0.86, 0.0), (0.86, 0.07)), ((0.86, 0.07), (0.7, 0.07)), ((0.7, 0.07), (0.6, -0.12)), ((0.6, -0.12), (0.56, -0.3))):
            s_ = 1 if d1 > d0 else -1; o = (s_ * math.cos((a + b) / 2), 0.7 if r0 != r1 else 0, s_ * math.sin((a + b) / 2)) if r0 == r1 or d1 < d0 else (0, 1, 0)
            f.quad(k, 'wall', [(pt(a, r0)[0], d0, pt(a, r0)[1]), (pt(b, r0)[0], d0, pt(b, r0)[1]), (pt(b, r1)[0], d1, pt(b, r1)[1]), (pt(a, r1)[0], d1, pt(a, r1)[1])], TRIM, o)
    fan(k, f, [pt(2 * math.pi * i / n, 0.57) for i in range(n)], -0.29, shade(GLASS, 1.05), 'glass')
    for a in (-0.19, 0.19): bar_on(k, f, m + a - 0.018, m + a + 0.018, c - 0.53, c + 0.53, -0.29, -0.25, 0x6d5f5c); bar_on(k, f, m - 0.53, m + 0.53, c + a - 0.018, c + a + 0.018, -0.29, -0.254, 0x6d5f5c)
    holes.append(q)
    for e in (-1, 1): holes.append(gothic(k, f, m + e * 0.76, 10.7, 12.35, 0.42, tower, ('kf', e), nx=2, ny=4, trim=0.26, tcol=TRIM, deep=0.42))
    plaster(k, f, 0, 2 * TH, -0.8, 13.6, tower, holes)
    for i in (1, 3): plaster(k, F[i], 0, V0 - V1, -0.8, 13.6, tower)
    line = [(TC - TH, V0), (TC + TH, V0)]
    for a, b in ((0, m - 1.56), (m + 1.56, 2 * TH)): f.block(k, 'wall', a, b, 0, 0.09, -0.6, 0.85, shade(OCHRE, 0.9), 0.05)
    # the buttresses, flush with the front, stepping in under sheets of zinc
    for e, g in ((1, F[1]), (-1, F[3])):
        L = V0 - V1
        for a, b in ((0.06, 1.06), (L - 1.0, L)) if e > 0 else ((L - 1.06, L - 0.06), (0.0, 1.0)):
            y0 = -0.8
            for (y1, d), up in (((7.5, 1.3), 0.5), ((12.95, 0.5), 0.0)):
                P = [g.at(a, 0, 0)[:2], g.at(a, d, 0)[:2], g.at(b, d, 0)[:2], g.at(b, 0, 0)[:2]]
                for p, q_ in zip(P, P[1:]):
                    h = Face(p, q_); plaster(k, h, 0, h.len, y0, y1, tower)
                R.ledge(k, g, a - 0.05, b + 0.05, y1, up, d + 0.07, ZINC, rise=(d - up) * 0.95 + 0.1)
                for s, o in ((a, -1), (b, 1)): g.quad(k, 'wall', [(s, up, y1), (s, d, y1), (s, up, y1 + (d - up) * 0.9)], OCHRE, (o, 0, 0))
                y0 = y1


def kr_belfry(k):
    """The tower over the roofs: three pointed openings a side, the middle one with its red shutter, the frieze and the cornice."""
    k.at, k.low, k.floor = (TC, 17.5, 0.0), -99.0, [[(-20, 12, 13.0), (20, 12, 13.0), (20, -12, 13.0), (-20, -12, 13.0)]]
    for i, f in enumerate(tower_faces()):
        m = f.len / 2
        holes = [gothic(k, f, m, 16.85, 18.6, 0.52, tower, ('kb', i), trim=0.2, tcol=TRIM, slats=SHUT, deep=0.4)]
        for e in (-1, 1): holes.append(gothic(k, f, m + e * 1.4, 17.05, 18.6, 0.36, tower, ('kb', i, e), trim=0.17, tcol=TRIM, fill=shade(CREAM, 1.03), deep=0.22))
        plaster(k, f, 0, f.len, 13.6, 20.75, tower, holes)
        R.frieze(k, f, 0.05, f.len - 0.05, 20.55, 0.09, CREAM, 0.5, 0.3)
    q = [(TC - TH, V0), (TC + TH, V0), (TC + TH, V1), (TC - TH, V1)]
    mould(k, q, [(0.09, 20.68), (0.14, 20.72), (0.14, 20.86), (0.24, 20.94), (0.34, 21.08), (0.36, 21.28)], TRIM, True, tone=0.06)
    mould(k, q, [(0.36, 21.28), (0.42, 21.3), (0.42, 21.36), (0.3, 21.42)], ZINCD, True)


def kr_spire(k):
    """The spire's eight sides of zinc over its flared skirt, a pinnacle on each corner, the ball and the cock."""
    vm, E = (V0 + V1) / 2, TH + 0.36
    k.at, k.low, k.floor = (TC, 33.5, vm), -99.0, [[(-20, 12, 20.0), (20, 12, 20.0), (20, -12, 20.0), (-20, -12, 20.0)]]
    EV = (V0 - V1) / 2 + 0.36; q = [(TC - E, vm + EV), (TC + E, vm + EV), (TC + E, vm - EV), (TC - E, vm - EV)]
    P = [(1.95, 22.55), (1.78, 23.4), (1.24, 30.2), (0.7, 37.3), (0.13, 44.55)]
    O = lambda r: [(TC + a * r, vm + b * r) for a, b in ((-0.414, 1), (0.414, 1), (1, 0.414), (1, -0.414), (0.414, -1), (-0.414, -1), (-1, -0.414), (-1, 0.414))]
    A = O(P[0][0])
    for i in range(4):
        a, b, p, r_ = A[2 * i], A[2 * i + 1], q[i], q[(i + 1) % 4]; o = (a[0] + b[0] - 2 * TC, a[1] + b[1] - 2 * vm, 4.0)
        R.seams(k, [(*p, 21.4), (*r_, 21.4), (*b, P[0][1]), (*a, P[0][1])], 7, ZINC, o, ('ks', i), 0.12)
        c, e = A[2 * i + 1], A[(2 * i + 2) % 8]; quad(k, 'wall', [(*c, P[0][1]), (*r_, 21.4), (*e, P[0][1])], shade(ZINC, 1.02), (r_[0] - TC, r_[1] - vm, 5.0))
    for j, ((r0, h0), (r1, h1)) in enumerate(zip(P, P[1:])):
        A, B = O(r0), O(r1)
        for i in range(8):
            m = (i + 1) % 8; o = (A[i][0] + A[m][0] - 2 * TC, A[i][1] + A[m][1] - 2 * vm, 0.6)
            for t0, t1 in ((0, 0.5), (0.5, 1)) if j else ((0, 1),):
                L = lambda a, b, t: tuple(x + (y - x) * t for x, y in zip(a, b))
                R.seams(k, [L((*A[i], h0), (*B[i], h1), t0), L((*A[m], h0), (*B[m], h1), t0), L((*A[m], h0), (*B[m], h1), t1), L((*A[i], h0), (*B[i], h1), t1)], 3 if j == 1 else 2 if j == 2 else 1, mix(ZINC, 0x8d98a6, 0.6 * rnd('kz', i, j, t0)), o, ('kp', i, j, t0), 0.14)
    for i in range(8): pipe(k, [(*O(r + 0.012)[i], h) for r, h in P], 0.03, 4, shade(ZINC, 1.12), 'wall')
    for e in range(4):                                                  # the pinnacles
        u, v = q[e]; u -= math.copysign(0.5, u - TC); v -= math.copysign(0.5, v - vm); w = 0.33
        c = [(u - w, v + w), (u + w, v + w), (u + w, v - w), (u - w, v - w)]
        for i in range(4):
            f = Face(c[i], c[(i + 1) % 4]); peak = lambda s: 22.55 + 0.42 * (1 - abs(s - w) / w)
            for a, b in ((0, w), (w, 2 * w)): plaster(k, f, a, b, 21.2, 23.0, nave, lo=peak, step=0.9)
            f.rect(k, 'wall', w - 0.12, w + 0.12, 21.75, 22.4, 0.012, 0x9a7f66)
            for (s0, h0), (s1, h1) in (((-0.06, 22.5), (w, 23.03)), ((w, 23.03), (2 * w + 0.06, 22.5))):
                g = Face(*(((p[0] - u) * 1.18 + u, (p[1] - v) * 1.18 + v) for p in (c[i], c[(i + 1) % 4])))
                T_ = lambda s: s * g.len / f.len
                quad(k, 'wall', [g.at(T_(s0), 0, h0), g.at(T_(s1), 0, h1), (u, v, max(h0, h1) + 0.1)], ZINCD, (*f.n, 1.2)); quad(k, 'wall', [g.at(T_(s0), 0, h0 - 0.08), g.at(T_(s1), 0, h1 - 0.08), g.at(T_(s1), 0, h1), g.at(T_(s0), 0, h0)], TRIM, (*f.n, 0))
        turned(k, [(0.27, 22.75), (0.22, 23.2), (0.1, 24.7), (0.035, 25.75)], 8, ZINC, u, v, to='wall'); turned(k, [(0.0001, 25.7), (0.1, 25.8), (0.0001, 25.95)], 6, SHUT, u, v, to='wall')
    for i in (1, 5): a = O(1.68)[i]; k.box('wall', a[0] - 0.24, a[0] + 0.24, a[1] - 0.2, a[1] + 0.2, 23.2, 24.0, ZINCD)          # its hatches
    turned(k, [(0.13, 44.5), (0.2, 44.6), (0.07, 44.8), (0.05, 45.2)], 8, ZINCD, TC, vm, to='wall'); turned(k, [(0.0001, 45.15), (0.2, 45.24), (0.29, 45.45), (0.2, 45.66), (0.0001, 45.75)], 10, 0x4f4a4c, TC, vm, to='wall')
    pipe(k, [(TC, vm, 45.7), (TC, vm, 47.05)], 0.025, 5, IRON, 'wall')
    cock = [(-0.5, 47.35), (-0.38, 47.12), (-0.08, 47.0), (0.16, 47.03), (0.32, 47.25), (0.4, 47.5), (0.52, 47.52), (0.42, 47.62), (0.36, 47.76), (0.24, 47.66), (0.12, 47.4), (-0.12, 47.36), (-0.3, 47.62), (-0.5, 47.72), (-0.42, 47.5)]
    for e in (-1, 1): k.parts['wall'].append(('quads', [[(TC + a, vm + 0.02 * e, y) for a, y in cock]], 0xd9c08a, (0, e, 0)))


def wing_path(e):
    P = [(TC + TH, 2.35), (8.0, 2.35), (8.78, 1.15), (8.78, -1.1), (8.0, -2.3), (6.3, -2.3)]
    return P if e > 0 else [(2 * TC - u, v) for u, v in reversed(P)]


def kr_wing(k, e):
    """A stair's pavilion beside the tower: its end cut in three, a row of pointed windows over the string, slits up the stair."""
    k.at, k.low, k.floor = (TC + e * 6.3, 7.0, 0.0), -0.4, FLAT
    P = wing_path(e); F = [Face(p, q) for p, q in zip(P, P[1:])]
    if e < 0: F = F[::-1]                                              # (the front first, as on the right)
    way = lambda f, s: s if e > 0 else f.len - s                        # metres from the tower's side
    for i, f in enumerate(F):
        holes = []
        if i == 0:
            for j, u in enumerate((4.55, 5.92, 7.29)): holes.append(gothic(k, f, way(f, u - TH), 6.98, 8.12, 0.41, nave, ('kw', e, j), nx=2, ny=2, trim=0.17, tcol=TRIM, deep=0.3))
            holes += [slot(k, f, way(f, 5.45 - TH), 2.6, 3.95, 0.21, TRIM, ('kw1', e)), slot(k, f, way(f, 7.05 - TH), 3.7, 5.05, 0.21, TRIM, ('kw2', e))]
        elif i in (1, 3): holes = [gothic(k, f, f.len / 2, 7.05, 8.15, 0.27, nave, ('kw', e, i), nx=1, ny=2, trim=0.15, tcol=TRIM, deep=0.28), slot(k, f, f.len / 2, 3.8, 5.1, 0.17, TRIM, ('kw3', e, i))]
        elif i == 2: holes = [gothic(k, f, f.len / 2, 7.05, 8.15, 0.36, nave, ('kw', e, i), nx=2, ny=2, trim=0.17, tcol=TRIM, deep=0.28), slot(k, f, f.len / 2, 3.3, 4.6, 0.2, TRIM, ('kw3', e, i))]
        plaster(k, f, 0, f.len, -0.8, 9.55, nave, holes)
    mould(k, P, [(0.1, -0.8), (0.1, 1.36), (0.04, 1.46), (0, 1.5)], shade(CREAM, 0.95), tone=0.08)
    mould(k, P, [(0, 6.55), (0.08, 6.6), (0.1, 6.72), (0.05, 6.8), (0, 6.82)], TRIM)
    mould(k, P, [(0, 9.0), (0.06, 9.03), (0.06, 9.16), (0, 9.2)], TRIM); mould(k, P, [(0, 9.38), (0.1, 9.42), (0.16, 9.56), (0.3, 9.68), (0.34, 9.84)], TRIM); mould(k, P, [(0.34, 9.84), (0.42, 9.85), (0.42, 9.91), (0.2, 9.95)], ZINCD)
    d = 0.42; H = 13.9
    E = [(TC + TH, 2.35 + d), (8.0 + 0.2, 2.35 + d), (8.78 + d, 1.15 + 0.2), (8.78 + d, -1.1 - 0.2), (8.0 + 0.2, -2.3 - d), (TC + TH, -2.3 - d)]
    if e < 0: E = [(2 * TC - u, v) for u, v in E]
    ap, r0 = (TC + e * 6.75, 0.02, H), (TC + e * TH, 0.02, H)
    sheets(k, [(*E[0], EAVE), (*E[1], EAVE), ap, r0], 9, 4, (0, 1, 0.8), ('kwr', e, 0), 0.5)
    for i in range(1, 4): sheets(k, [(*E[i], EAVE), (*E[i + 1], EAVE), ap, ap], 4 if i == 2 else 3, 4, (E[i][0] + E[i + 1][0] - 2 * ap[0], E[i][1] + E[i + 1][1], 1.5), ('kwr', e, i), 0.12)
    sheets(k, [(*E[4], EAVE), (*E[5], EAVE), r0, ap], 9, 4, (0, -1, 0.8), ('kwr', e, 4), 0.3)
    for i in range(1, 5): pipe(k, [(*E[i], EAVE + 0.03), (ap[0], ap[1], H + 0.03)], 0.045, 5, shade(RUST, 0.9), 'wall')
    turned(k, [(0.16, H - 0.1), (0.13, H + 0.15), (0.05, H + 0.55), (0.02, H + 0.95)], 6, 0x7d3431, ap[0], ap[1], to='wall')
    # its rain pipe by the nave
    f = F[3]; s = way(f, f.len - 0.12); pipe(k, [f.at(s, 0.36, 9.75), f.at(s, 0.1, 9.3), f.at(s, 0.1, 0.4)], 0.055, 6, ZINCD, 'wall')


def cope(k, f, a, b, d0, d1, t, col):
    """A gable's coping along a wall's top from a to b, (s, y) each, d0 to d1 deep: `T.coping` on a Face."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); n = (-(b[1] - a[1]) / L, (b[0] - a[0]) / L); n = n if n[1] > 0 else (-n[0], -n[1])
    c, d = (b[0] + n[0] * t, b[1] + n[1] * t), (a[0] + n[0] * t, a[1] + n[1] * t)
    for x, o in ((d1, 1), (d0, -1)): f.quad(k, 'wall', [(p[0], x, p[1]) for p in (a, b, c, d)], col, (0, o, 0))
    f.quad(k, 'wall', [(d[0], d0, d[1]), (c[0], d0, c[1]), (c[0], d1, c[1]), (d[0], d1, d[1])], shade(col, 1.05), (n[0], 0, n[1]))
    f.quad(k, 'wall', [(a[0], d0, a[1]), (b[0], d0, b[1]), (b[0], d1, b[1]), (a[0], d1, a[1])], shade(col, 0.8), (-n[0], 0, -n[1]))


def eaves(k, path, y=EAVE):
    """The plastered cornice under a roof's edge and the pale gutter on it."""
    mould(k, path, [(0, y - 1.05), (0.06, y - 1.02), (0.06, y - 0.88), (0, y - 0.84)], TRIM)
    mould(k, path, [(0, y - 0.55), (0.1, y - 0.5), (0.18, y - 0.34), (0.32, y - 0.2), (0.36, y - 0.05)], TRIM, tone=0.05); mould(k, path, [(0.36, y - 0.06), (0.46, y - 0.06), (0.48, y + 0.06), (0.36, y + 0.07)], 0xc3ccd2)


def foot(k, path, y=1.3): mould(k, path, [(0.12, -0.8), (0.12, y - 0.1), (0.05, y), (0, y + 0.03)], shade(CREAM, 0.93), tone=0.08)


def kr_nave(k):
    """The nave from the tower to the transept under its great roof of old sheets."""
    k.at, k.low, k.floor = (0.0, 8.0, -11.5), -0.4, FLAT
    um = (N0 + N1) / 2
    for e, f in ((1, Face((N1, -2.0), (N1, XV0))), (-1, Face((N0, XV0), (N0, -2.0)))):
        S_ = lambda v: -2.0 - v if e > 0 else v - XV0
        holes = [gothic(k, f, S_(v), 2.75, 6.75, 0.86, nave, ('kn', e, v), nx=3, ny=6, trim=0.24, tcol=TRIM, deep=0.42, q=1.12, n=10) for v in (-9.8, -17.0)]
        plaster(k, f, 0, f.len, -0.8, EAVE - 0.4, nave, holes)
        line = [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]]; foot(k, line); eaves(k, line)
        w = e * (N1 - N0) / 2 + e * 0.5
        sheets(k, [(um + w, -1.9, EAVE), (um + w, XV0 - 3.2, EAVE), (um, XV0 - 3.2, RIDGE), (um, -1.9, RIDGE)], 34, 8, (e, 0, 1), ('knr', e))
        pipe(k, [f.at(S_(-19.9), d, y) for d, y in ((0.4, EAVE - 0.05), (0.1, EAVE - 0.6), (0.1, 0.5))], 0.055, 6, ZINCD, 'wall')
    f = Face((N0 - 0.1, -1.95), (N1 + 0.1, -1.95)); top = lambda s: EAVE - 0.1 + (RIDGE - EAVE) * (1 - abs(s - f.len / 2) / (f.len / 2))
    for a, b in ((0, f.len / 2), (f.len / 2, f.len)): plaster(k, f, a, b, 8.6, RIDGE, nave, lo=top)
    pipe(k, [(um, -1.9, RIDGE + 0.02), (um, XV0 - 3.2, RIDGE + 0.02)], 0.07, 5, shade(RUST, 1.05), 'wall')


def kr_cross(k, e):
    """An arm of the transept: its coped gable with a pair of tall windows, the small ones under the string."""
    k.at, k.low, k.floor = (e * 9.0, 8.5, (XV0 + XV1) / 2), -0.4, FLAT
    U, N, C = (X1, N1, 6.1) if e > 0 else (X0, N0, -6.4)
    g = Face((U, XV0), (U, XV1)) if e > 0 else Face((U, XV1), (U, XV0)); L = g.len; m = L / 2
    H = RIDGE + 0.35; top = lambda s: EAVE + 0.35 + (H - EAVE - 0.35) * (1 - abs(s - m) / m)
    holes = [gothic(k, g, m + d, 5.75, 10.4, 0.62, nave, ('kx', e, d), nx=2, ny=7, trim=0.22, tcol=TRIM, deep=0.4, n=10) for d in (-0.86, 0.86)]
    holes += [gothic(k, g, m, 12.55, 13.1, 0.42, nave, ('kx', e), nx=2, ny=1, trim=0.18, tcol=TRIM, deep=0.35)]
    holes += [slot(k, g, m + d, 2.3, 3.7, 0.36, TRIM, ('kxs', e, d), nx=2, ny=2) for d in (-1.5, 1.5)]
    for a, b in ((0, m), (m, L)): plaster(k, g, a, b, -0.8, H, nave, holes, lo=top)
    g.block(k, 'wall', 0, L, 0, 0.1, 4.85, 5.02, TRIM, 0.03)
    for a, b in (((-0.1, EAVE + 0.22), (m, H)), ((m, H), (L + 0.1, EAVE + 0.22))): cope(k, g, a, b, -0.5, 0.14, 0.14, TRIM)
    for s in (0.0, L): g.block(k, 'wall', s - 0.36, s + 0.36, -0.5, 0.2, EAVE - 0.7, EAVE + 0.75, TRIM, 0.05); q = g.at(s, -0.15, 0); turned(k, [(0.42, EAVE + 0.75), (0.3, EAVE + 0.95), (0.05, EAVE + 1.25)], 4, TRIM, q[0], q[1], math.pi / 4, 'wall')
    q = g.at(m, -0.18, 0); turned(k, [(0.26, H + 0.05), (0.2, H + 0.45), (0.28, H + 0.5), (0.12, H + 0.75), (0.2, H + 0.95), (0.03, H + 1.7)], 6, TRIM, q[0], q[1], to='wall')
    for f in ((Face((N, XV0), (U, XV0)), Face((U, XV1), (C, XV1))) if e > 0 else (Face((U, XV0), (N, XV0)), Face((C, XV1), (U, XV1)))):
        plaster(k, f, 0, f.len, -0.8, EAVE - 0.4, nave); line = [f.at(0, 0, 0)[:2], f.at(f.len, 0, 0)[:2]]; foot(k, line); eaves(k, line)
    foot(k, [g.at(0, 0, 0)[:2], g.at(L, 0, 0)[:2]])
    vm, w = (XV0 + XV1) / 2, (XV0 - XV1) / 2 + 0.46; a, b = e * 0.0, U - e * 0.3
    sheets(k, [(a, vm + w, EAVE), (b, vm + w, EAVE), (b, vm, RIDGE), (a, vm, RIDGE)], 20, 8, (0, 1, 1), ('kxr', e, 0)); sheets(k, [(b, vm - w, EAVE), (a, vm - w, EAVE), (a, vm, RIDGE), (b, vm, RIDGE)], 20, 8, (0, -1, 1), ('kxr', e, 1))
    pipe(k, [(a, vm, RIDGE + 0.02), (b, vm, RIDGE + 0.02)], 0.07, 5, shade(RUST, 1.05), 'wall')


def kr_choir(k):
    """The choir with its end cut in three, the zinc-roofed sacristies in the corners behind the transept."""
    k.at, k.low, k.floor = (0.0, 8.0, -38.0), -0.4, FLAT
    c0, c1, v0, v1, v2 = -6.4, 6.1, XV1, -39.7, -42.4; um = (c0 + c1) / 2
    P = [(c1, v0), (c1, v1), (um + 3.85, v2), (um - 3.85, v2), (c0, v1), (c0, v0)]
    for i, (p, q) in enumerate(zip(P, P[1:])):
        f = Face(p, q); holes = []
        if i in (1, 3): holes = [gothic(k, f, f.len / 2, 2.6, 5.9, 0.62, nave, ('kc', i), nx=3, ny=5, trim=0.2, tcol=TRIM, deep=0.4, q=1.02, n=10)]
        if i == 2: holes = [gothic(k, f, f.len / 2, 6.6, 8.5, 0.42, nave, ('kc', i), trim=0.2, tcol=TRIM, fill=shade(CREAM, 0.94), deep=0.2, q=1.02)]
        plaster(k, f, 0, f.len, -0.8, EAVE - 0.4, nave, holes)
        if i == 2:                                                # the round-headed gable on its end
            m = f.len / 2; A = arc(m, EAVE + 0.55, 1.55, 10)
            fan(k, f, [(m - 1.55, EAVE - 0.4), *A, (m + 1.55, EAVE - 0.4)], 0.06, CREAM, 'wall'); f.quad(k, 'wall', [(m - 1.55, -0.5, EAVE - 0.4), (m - 1.55, 0.06, EAVE - 0.4), (m - 1.55, 0.06, EAVE + 0.55), (m - 1.55, -0.5, EAVE + 0.55)], CREAM, (-1, 0, 0)); f.quad(k, 'wall', [(m + 1.55, -0.5, EAVE - 0.4), (m + 1.55, 0.06, EAVE - 0.4), (m + 1.55, 0.06, EAVE + 0.55), (m + 1.55, -0.5, EAVE + 0.55)], CREAM, (1, 0, 0))
            for a, b in zip(A, A[1:]): cope(k, f, a, b, -0.9, 0.16, 0.12, TRIM)
            for a, b, h0, h1 in ((-0.2, 0.2, EAVE + 0.7, EAVE + 1.4),): f.rect(k, 'wall', m + a, m + b, h0, h1, 0.07, 0x8a7a6c)
    foot(k, P); eaves(k, P)
    d = 0.46; ap = (um, -36.3, RIDGE)
    E = [(c1 + d, XV1 + 7, 0), (c1 + d, v1 - 0.2), (um + 3.85 + 0.2, v2 - d), (um - 3.85 - 0.2, v2 - d), (c0 - d, v1 - 0.2), (c0 - d, XV1 + 7)]
    back = (um, XV1 + 7, RIDGE)
    sheets(k, [(E[0][0], E[0][1], EAVE), (*E[1], EAVE), ap, back], 22, 8, (1, 0, 1), 'kcr0', 0.3)
    for i in range(1, 4): sheets(k, [(*E[i], EAVE), (*E[i + 1], EAVE), ap, ap], 8, 8, (E[i][0] + E[i + 1][0] - 2 * um, E[i][1] + E[i + 1][1] - 2 * ap[1], 5), ('kcr', i), 0.4)
    sheets(k, [(*E[4], EAVE), (E[5][0], E[5][1], EAVE), back, ap], 22, 8, (-1, 0, 1), 'kcr4', 0.3)
    for i in range(1, 5): pipe(k, [(*E[i], EAVE + 0.03), (ap[0], ap[1], RIDGE + 0.03)], 0.05, 5, shade(RUST, 1.05), 'wall')
    turned(k, [(0.2, RIDGE - 0.1), (0.16, RIDGE + 0.3), (0.05, RIDGE + 0.7), (0.02, RIDGE + 1.15)], 6, 0x7d3431, um, -36.3, to='wall')
    for u, v, y0, y1 in ((-4.7, -38.3, 10.5, 13.3), (4.4, -38.6, 10.5, 13.0)):
        k.box('brick', u - 0.36, u + 0.36, v - 0.36, v + 0.36, y0, y1, 0x9a5e50); k.box('brick', u - 0.43, u + 0.43, v - 0.43, v + 0.43, y1 - 0.3, y1 - 0.12, 0x8d5649); k.box('wall', u - 0.2, u + 0.2, v - 0.2, v + 0.2, y1, y1 + 0.02, 0x2c2527)
    for e in (1, -1):                                                 # the sacristies
        I, O_ = (c1, 10.6) if e > 0 else (c0, -11.0); v3 = -39.3
        F = [Face((O_, v0), (O_, v3)), Face((O_, v3), (I, v3))] if e > 0 else [Face((I, v3), (O_, v3)), Face((O_, v3), (O_, v0))]
        for i, f in enumerate(F):
            side = (i == 0) == (e > 0)
            holes = [slot(k, f, f.len * s, 2.2, 3.5, 0.4, TRIM, ('ksc', e, i, s), nx=2, ny=2) for s in ((0.3, 0.72) if side else (0.5,))]
            plaster(k, f, 0, f.len, -0.8, 5.5, nave, holes)
        line = [F[0].at(0, 0, 0)[:2], F[0].at(F[0].len, 0, 0)[:2], F[1].at(F[1].len, 0, 0)[:2]]
        foot(k, line, 1.1); mould(k, line, [(0, 5.0), (0.1, 5.05), (0.16, 5.25), (0.28, 5.4), (0.3, 5.55)], TRIM)
        o, w = O_ + e * 0.35, v3 - 0.35; A = (I, v0, 8.9)
        R.seams(k, [(o, v0, 5.6), (o, w, 5.6), A, A] if e > 0 else [(o, w, 5.6), (o, v0, 5.6), A, A], 9, 0xb9c6d2, (e, 0, 1), ('kss', e), 0.2)
        R.seams(k, [(o, w, 5.6), (I, w, 5.6), A, A] if e > 0 else [(I, w, 5.6), (o, w, 5.6), A, A], 7, 0xc3d0da, (0, -1, 1), ('kse', e), 0.2)
        pipe(k, [(o, w, 5.62), (A[0], A[1], 8.93)], 0.05, 5, ZINC, 'wall')


STAIR = [(12.4, -0.42), (13, -0.57), (14, -0.74), (15, -0.96), (16, -1.2), (17, -1.46), (18, -1.73), (19, -2.0), (20, -2.28), (21, -2.57), (22, -2.86), (23, -3.12)]


def kr_stair(k):
    """The wide stair up the bank from the road, its cheeks and its rails, on the map's own slope."""
    k.at, k.low, k.floor = (0.1, -1.0, 17.0), -99.0, [[(-9, a[0], a[1] - 0.05), (9, a[0], a[1] - 0.05), (9, b[0], b[1] - 0.05), (-9, b[0], b[1] - 0.05)] for a, b in zip(STAIR, STAIR[1:])]
    def at(y):
        for (a, h), (b, g) in zip(STAIR, STAIR[1:]):
            if g <= y <= h: return a + (b - a) * (h - y) / (h - g)
        return STAIR[-1][0]
    U0, U1, n = -3.0, 3.2, 15; ys = [-0.55 - 2.4 * i / n for i in range(n + 1)]; V = [at(y) for y in ys]
    for i in range(n):
        c = shade(mix(0x8d8580, 0xa49b93, rnd('st', i)), 0.94 + 0.12 * rnd('st', i, 1)); y = ys[i] + 0.05
        for j in range(4):
            a, b = U0 + (U1 - U0) * j / 4, U0 + (U1 - U0) * (j + 1) / 4; q = shade(c, 0.93 + 0.14 * rnd('st', i, j))
            quad(k, 'stone', [(a, V[i] - 0.03, y), (b, V[i] - 0.03, y), (b, V[i + 1], y), (a, V[i + 1], y)], q, (0, 0, 1)); quad(k, 'stone', [(a, V[i + 1], y - 0.2), (b, V[i + 1], y - 0.2), (b, V[i + 1], y), (a, V[i + 1], y)], shade(q, 0.8), (0, 1, 0))
    for e, u in ((-1, U0 - 0.2), (1, U1 + 0.2)):
        for (a, h), (b, g) in zip(STAIR[1:-1], STAIR[2:]):
            c = shade(0xb3aaa0, 0.92 + 0.14 * rnd('ch', e, a))
            quad(k, 'stone', [(u - 0.2, a, h + 0.2), (u + 0.2, a, h + 0.2), (u + 0.2, b, g + 0.2), (u - 0.2, b, g + 0.2)], c, (0, 0, 1))
            for s in (-1, 1): quad(k, 'stone', [(u + s * 0.2, a, h - 0.3), (u + s * 0.2, b, g - 0.3), (u + s * 0.2, b, g + 0.2), (u + s * 0.2, a, h + 0.2)], shade(c, 0.85), (s, 0, 0))
        a, h = STAIR[-1][0], STAIR[-1][1]; quad(k, 'stone', [(u - 0.2, a, h - 0.4), (u + 0.2, a, h - 0.4), (u + 0.2, a, h + 0.2), (u - 0.2, a, h + 0.2)], shade(0xb3aaa0, 0.9), (0, 1, 0))
        G = lambda v: next((h + (g - h) * (v - a) / (b - a) for (a, h), (b, g) in zip(STAIR, STAIR[1:]) if a <= v <= b), STAIR[-1][1])
        vs = [13.1 + 9.6 * i / 6 for i in range(7)]
        for v in vs: pipe(k, [(u, v, G(v) + 0.1), (u, v, G(v) + 1.2)], 0.02, 5, 0x6f6a6c, 'wall')
        for h in (0.65, 1.18): pipe(k, [(u, v, G(v) + h) for v in vs], 0.022, 5, 0x6f6a6c, 'wall')


def kr_nest(k):
    """The storks' nest on its pole in the yard behind the church."""
    u, v, y = 21.7, -54.0, 0.75
    k.at, k.low, k.floor = (u, y + 5.0, v), -99.0, [[(u - 9, v - 9, y), (u + 9, v - 9, y), (u + 9, v + 9, y), (u - 9, v + 9, y)]]
    turned(k, [(0.15, y - 0.3), (0.14, y + 4.0), (0.11, y + 8.6)], 7, 0x8f8375, u, v, to='wall')
    for a in range(5):
        q = 2 * math.pi * a / 5; pipe(k, [(u, v, y + 8.1), (u + 0.62 * math.cos(q), v + 0.62 * math.sin(q), y + 8.65)], 0.025, 4, 0x77695c, 'wall')
    turned(k, [(0.4, y + 8.55), (0.72, y + 8.72), (0.86, y + 9.0), (0.8, y + 9.22), (0.45, y + 9.12), (0.0001, y + 9.08)], 11, 0x7a6450, u, v, to='wall')
    for i in range(46):                                                 # its sticks
        q, h = 6.283 * rnd('ns', i), y + 8.62 + 0.55 * rnd('ns', i, 1); r = 0.7 + 0.16 * math.sin((h - y - 8.62) / 0.55 * 2.4); t = q + 1.2 + 0.9 * rnd('ns', i, 2); l = 0.3 + 0.35 * rnd('ns', i, 3)
        a = (u + r * math.cos(q), v + r * math.sin(q), h); pipe(k, [a, (a[0] + l * math.cos(t), a[1] + l * math.sin(t), h + 0.14 * (rnd('ns', i, 4) - 0.35))], 0.014, 3, shade(0x86705a, 0.75 + 0.5 * rnd('ns', i, 5)), 'wall')


KIRIK = [('front', ['front'], kr_front, PIECES), ('belfry', ['belfry'], kr_belfry, PIECES), ('spire', ['spire'], kr_spire, PIECES),
         ('wingn', ['wingn'], lambda k: kr_wing(k, -1), PIECES), ('wings', ['wings'], lambda k: kr_wing(k, 1), PIECES),
         ('nave', ['nave'], kr_nave, PIECES), ('crossn', ['crossn'], lambda k: kr_cross(k, -1), PIECES), ('crosss', ['crosss'], lambda k: kr_cross(k, 1), PIECES),
         ('choir', ['choir'], kr_choir, PIECES), ('stair', ['stair'], kr_stair, PIECES), ('nest', ['nest'], kr_nest, PIECES)]


# ------------------------------------------------------------------ the map's own ground round the two that stand on uneven ground
# (ground.json: world.heightAt every 2 m, centimetres; world metres, y 0 as the model's)
class Land:
    def __init__(s, name, C, t, y0):
        s.g = json.load(open(os.path.join(HERE, 'ground.json')))[name]; s.C, s.t, s.n, s.y0 = C, t, (-t[1], t[0]), y0

    def __call__(s, u, v):
        x, z = s.C[0] + s.t[0] * u + s.n[0] * v, s.C[1] + s.t[1] * u + s.n[1] * v; g = s.g
        i, j = (x - g['x0']) / g['step'], (z - g['z0']) / g['step']; a, b = max(0, min(39, int(i))), max(0, min(39, int(j))); f, h, c = i - a, j - b, g['cm']
        return ((c[b][a] * (1 - f) + c[b][a + 1] * f) * (1 - h) + (c[b + 1][a] * (1 - f) + c[b + 1][a + 1] * f) * h) / 100 - s.y0

    def floor(s, u0, u1, v0, v1, st=1.5):
        U, V = dense([u0, u1], st), dense([v0, v1], st)
        return [[(a, c, s(a, c)), (b, c, s(b, c)), (b, d, s(b, d)), (a, d, s(a, d))] for a, b in zip(U, U[1:]) for c, d in zip(V, V[1:])]


# ------------------------------------------------------------------ the castle (14th century, burnt by Russians in 1558): what is left of its hall, a
# wall of brick 24 m long under a roof of boards, with a doorway and a low arch through it, and the stub of a cross wall. Seen
# from the field on its east side, u to the north; y 0 at world 26.5.
BRICK, BRICKL, MORTAR, FIELD, BOARD = 0xa8705f, 0xc79c88, 0xb8aa9c, 0x958c85, 0xa49e99
L_LAND = Land('linnus', (-9648.63, 12966.23), (-0.34125, -0.93997), 26.5)
W_T = 0.85                                                         # half the wall's thickness


def ruin(k, P, out, ins, us, ys, half, seed, ground, top):
    """A broken wall: a grid of ragged stones kept where ins(u, y) says, both its faces and every edge that is open. P(s, d, y):
    a place on it, s along, d across; out(s, d, y) the way a face looks."""
    N, M = len(us) - 1, len(ys) - 1
    keep = [[ins((us[i] + us[i + 1]) / 2, (ys[j] + ys[j + 1]) / 2) for j in range(M)] for i in range(N)]
    def at(i, j, e):
        s, y = us[i] + 0.34 * (rnd(seed, i, j) - 0.5) * (us[1] - us[0]), ys[j] + 0.34 * (rnd(seed, i, j, 1) - 0.5) * (ys[1] - ys[0])
        if abs(y - top(s)) < 0.75 * (ys[1] - ys[0]): y = top(s)                         # (its broken head runs along the slope, not in steps)
        d = half + 0.1 * (rnd(seed, i, j, e, 2) - 0.6)
        return (s, d * e, y)
    def tone(i, j, e):
        s, d, y = at(i, j, e); g = max(0.0, y - ground(s))
        c = mix(BRICK, BRICKL, 0.85 * noise((seed, e), s / 1.7, y / 1.1) ** 1.5); c = mix(c, MORTAR, 0.7 * max(0.0, noise((seed, e, 1), s / 2.4, y / 0.7) - 0.45) / 0.55)
        if g < 2.3: c = mix(c, FIELD, max(0.0, min(1.0, (2.3 - g) / 1.1)) * (0.35 + 0.65 * rnd(seed, i, j, e, 5)))             # its foot of field stones
        if j < M and not all(keep[min(N - 1, max(0, i - 1 + a))][min(M - 1, j + b)] for a in (0, 1) for b in (0, 1)): c = mix(c, 0xb7aca0, 0.6)          # lime where it broke and was capped
        return shade(c, 0.86 + 0.24 * rnd(seed, i, j, e, 3))
    for i in range(N):
        for j in range(M):
            if not keep[i][j]: continue
            for e in (-1, 1):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]; quad(k, 'brick', [P(*at(a, b, e)) for a, b in q], [tone(a, b, e) for a, b in q], out(0, e, 0))
            for di, dj, a, b in ((-1, 0, (i, j), (i, j + 1)), (1, 0, (i + 1, j), (i + 1, j + 1)), (0, 1, (i, j + 1), (i + 1, j + 1)), (0, -1, (i, j), (i + 1, j))):
                m, n = i + di, j + dj
                if 0 <= m < N and 0 <= n < M and keep[m][n]: continue
                p = [P(*at(*a, -1)), P(*at(*b, -1)), P(*at(*b, 1)), P(*at(*a, 1))]; c = [mix(BRICK, MORTAR, 0.6 if dj == 1 else 0.3 * rnd(seed, i, j, x, 7)) for x in range(4)]
                quad(k, 'brick', p, [shade(x, 0.9 + 0.15 * rnd(seed, i, j, w)) for w, x in enumerate(c)], out(di, 0, dj))


def shelter(k, P, out, s0, s1, ridge, eave, half, seed, posts, foot):
    """The ruin's roof of grey boards on thin posts."""
    n = round((s1 - s0) / 0.3)
    for e in (-1, 1):
        for i in range(n):
            a, b = s0 + (s1 - s0) * i / n, s0 + (s1 - s0) * (i + 1) / n; up = 0.03 * (i % 2); c = shade(mix(BOARD, 0x6f6663, 0.75 * rnd(seed, e, i) ** 2), 0.9 + 0.2 * rnd(seed, e, i, 1)); lo = half + 0.07 * rnd(seed, e, i, 2)
            quad(k, 'wall', [P(a, 0, ridge + up), P(b, 0, ridge + up), P(b, e * lo, eave + up), P(a, e * lo, eave + up)], c, out(0, e * 0.4, 1))
            quad(k, 'wall', [P(a, e * lo, eave - 0.05), P(b, e * lo, eave - 0.05), P(b, e * lo, eave + up), P(a, e * lo, eave + up)], shade(c, 0.8), out(0, e, 0))
        quad(k, 'wall', [P(s0, 0, ridge - 0.07), P(s1, 0, ridge - 0.07), P(s1, e * half, eave - 0.07), P(s0, e * half, eave - 0.07)], 0x5a4c46, out(0, -e * 0.3, -1))
        for s, o in ((s0, -1), (s1, 1)): quad(k, 'wall', [P(s, 0, ridge - 0.2), P(s, e * half, eave - 0.2), P(s, e * half, eave + 0.03), P(s, 0, ridge + 0.03)], shade(BOARD, 0.85), out(o, 0, 0))
        pipe(k, [P(s0 + 0.05, e * (half - 0.35), eave + 0.0), P(s1 - 0.05, e * (half - 0.35), eave + 0.0)], 0.07, 4, 0x5f524c, 'wall')
        for s in posts: pipe(k, [P(s, e * (half - 0.4), eave), P(s, e * (W_T + 0.09), eave - 1.1), P(s, e * (W_T + 0.09), foot(s))], 0.042, 4, 0x6e625c, 'wall')


def ln_wall(k, a, b):
    k.at, k.low, k.floor = ((a + b) / 2, 5.0, 0.0), -99.0, L_LAND.floor(a - 3, b + 3, -5, 5)
    g = lambda s: L_LAND(s, 0.0)
    top = lambda s: min(8.75 + 0.9 * (noise('lt', s / 1.6, 0.0) - 0.5) + 0.5 * (noise('lt', s / 0.5, 9.0) - 0.5), 9.2, 8.6 - max(0.0, s - 10.4) * 2.7 if s < 12.0 else 4.3 - (s - 12.0) * 2.2)
    def ins(s, y):
        if y > top(s): return False
        if 5.4 < s < 8.35 and y < (4.7 if s < 7.2 else 4.7 - 0.8 * (s - 7.2)): return False                 # the doorway a car can go through, the slot broken out over it
        if 7.2 < s < 7.95 and 4.9 < y < 7.4: return False
        if abs(s - 2.65) < 1.5 and y < 1.45 + math.sqrt(max(0.0, 1.5 ** 2 - (s - 2.65) ** 2)): return False        # the low arch
        if 0.95 < s < 1.5 and 4.4 < y < 6.6: return False                                                # a window's slot
        if abs(s + 6.2) < 0.32 and 5.0 < y < 5.6 or abs(s + 1.9) < 0.3 and 4.2 < y < 4.7: return False              # putlog holes
        return True
    n = round((b - a) / 0.44); us = [a + (b - a) * i / n for i in range(n + 1)]; ys = [-2.2 + 0.42 * j for j in range(28)]
    ruin(k, lambda s, d, y: (s, d, y), lambda s, d, y: (s, d, y), ins, us, ys, W_T, 'ln', g, top)


def ln_roof(k):
    k.at, k.low, k.floor = (0.0, 9.0, 0.0), -99.0, [[(-20, -5, 5.5), (20, -5, 5.5), (20, 5, 5.5), (-20, 5, 5.5)]]
    shelter(k, lambda s, d, y: (s, d - 0.05, y), lambda s, d, y: (s, d, y), -12.2, 11.9, 10.78, 10.08, 1.72, 'lr', [-11.4, -9.0, -6.6, -4.2, -1.8, 0.6, 3.0, 5.4, 7.8, 10.2], lambda s: 6.4)


def ln_stub(k):
    """The cross wall's stub, broken to a wedge, its own small roof on its head."""
    k.at, k.low, k.floor = (-1.15, 5.0, 5.8), -99.0, L_LAND.floor(-6, 4, 0.9, 13)
    u0 = -1.1; P = lambda s, d, y: (u0 - d, s, y); out = lambda s, d, y: (-d, s, y); g = lambda s: L_LAND(u0, s)
    def top(s): return (2.6 + (s - 2.3) * 1.95 if s < 5.0 else 7.9 if s < 8.35 else 7.9 - (s - 8.35) * 4.6) + 0.8 * (noise('ls', s / 0.7, 0.0) - 0.5)
    us = [2.2 + 0.42 * i for i in range(20)]; ys = [-1.6 + 0.42 * j for j in range(24)]
    ruin(k, P, out, lambda s, y: y < top(s) and not (abs(s - 6.4) < 0.5 and 3.2 < y < 4.6), us, ys, 0.8, 'lst', g, top)
    shelter(k, P, out, 4.75, 8.6, 10.6, 9.75, 1.5, 'lsr', [5.2, 8.1], lambda s: 6.6)


def ln_stones(k):
    """Stones that fell from it, half sunk in the grass."""
    k.at, k.low, k.floor = (0.0, 1.0, 2.0), -99.0, L_LAND.floor(-14, 15, -5, 9)
    for i in range(46):
        s, v = -12 + 26 * rnd('ls', i), (1.1 + 3.4 * rnd('ls', i, 1) ** 1.6) * (1 if rnd('ls', i, 2) < 0.6 else -1); r = 0.13 + 0.3 * rnd('ls', i, 3) ** 2
        if 4.9 < s < 8.8: continue                                    # (the way through stays clear)
        y = L_LAND(s, v); c = shade(mix(FIELD, BRICK, 0.6 * (rnd('ls', i, 4) < 0.35)), 0.85 + 0.3 * rnd('ls', i, 5)); q = 6.28 * rnd('ls', i, 6)
        turned(k, [(r * 1.0, y - 0.1), (r * 1.08, y + r * 0.25), (r * 0.72, y + r * 0.7), (0.0001, y + r * 0.82)], 6, c, s, v, q, 'stone')


LINNUS = [('walls', ['walls'], lambda k: ln_wall(k, -11.9, 0.0), PIECES), ('walln', ['walln'], lambda k: ln_wall(k, 0.0, 13.6), PIECES),
          ('roof', ['roof'], ln_roof, PIECES), ('stub', ['stub'], ln_stub, PIECES), ('stones', ['stones'], ln_stones, PIECES)]


# ------------------------------------------------------------------ the song stage on Hiugemäe: a tent of white sheets, wide and high in front, low
# and narrow behind, timber under it; an apron of concrete before it and three blocks of benches down the slope. y 0 at world 40.7.
SHEET, TIMB, TIMBD, SLAB = 0xdfe3e8, 0xc99e78, 0xa67f60, 0x9c958f
S_LAND = Land('lava', (-8552.1, 13365.95), (0.97862, -0.20565), 40.7)
S_F = lambda s: (7.25 * s, 0.25, 7.35 - 5.75 * abs(s)); S_B = lambda s: (3.2 * s, -11.1, 3.75 - 1.4 * abs(s))         # the roof's front and back edges, s -1..1


def st_stage(k):
    k.at, k.low, k.floor = (0.0, 4.0, -4.5), -99.0, S_LAND.floor(-12, 12, -14, 8)
    N = 12
    for e in (-1, 1):
        for i in range(N):
            a, b = e * i / N, e * (i + 1) / N
            for j in range(3):
                L = lambda s, t: tuple(p + (q - p) * t for p, q in zip(S_F(s), S_B(s)))
                quad(k, 'wall', [L(a, j / 3), L(b, j / 3), L(b, (j + 1) / 3), L(a, (j + 1) / 3)], shade(SHEET, 0.92 + 0.12 * rnd('sr', e, i, j)), (e, 0, 1.2))
            U = lambda s, t: (lambda p: (p[0], p[1], p[2] - 0.16))(L(s, t))
            quad(k, 'wall', [U(a, 0.0), U(b, 0.0), U(b, 1.0), U(a, 1.0)], shade(TIMB, 0.86 + 0.2 * rnd('su', e, i)), (-e, 0, -1.2))
        for t in range(1, 4): pipe(k, [(lambda p: (p[0], p[1], p[2] - 0.24))(L(s, t / 4)) for s in (0.0, e * 0.97)], 0.09, 4, TIMBD, 'wall')           # its rafters
        for (p, q), o, c in (((S_F(0), S_F(e)), (0, 1, 0), TIMBD), ((S_B(0), S_B(e)), (0, -1, 0), TIMBD)):
            quad(k, 'wall', [(p[0], p[1] + 0.02 * o[1], p[2] - 0.34), (q[0], q[1] + 0.02 * o[1], q[2] - 0.34), (q[0], q[1] + 0.02 * o[1], q[2] + 0.02), (p[0], p[1] + 0.02 * o[1], p[2] + 0.02)], c, o)
        p, q = S_F(e), S_B(e); quad(k, 'wall', [(p[0], p[1], p[2] - 0.2), (q[0], q[1], q[2] - 0.2), (q[0], q[1], q[2] + 0.02), (p[0], p[1], p[2] + 0.02)], 0xc2c6cc, (e, 0, 0))
    # its back wall and the slanting side walls, of upright boards; a board front at each side of the opening
    roof = lambda u, v: (lambda t: 7.35 - 3.6 * t - (5.75 - 4.35 * t) * min(1.0, abs(u) / (7.25 - 4.05 * t)))((0.25 - v) / 11.35)
    def boards(p, q, y0, way, seed, w=0.24, col=TIMB):
        f = Face(p, q); n = max(1, round(f.len / w))
        for i in range(n):
            a, b = f.len * i / n, f.len * (i + 1) / n; c = shade(mix(col, TIMBD, 0.6 * rnd(seed, i) ** 2), 0.9 + 0.2 * rnd(seed, i, 1)); d = 0.015 * (i % 2)
            h = [roof(*f.at(s, 0, 0)[:2]) - 0.17 for s in (a, b)]
            for e in way: f.quad(k, 'wall', [(a, d * e, y0), (b, d * e, y0), (b, d * e, h[1]), (a, d * e, h[0])], c, (0, e, 0))
    boards((-3.05, -9.6), (3.05, -9.6), -0.6, (1,), 'b0'); boards((3.05, -9.75), (-3.05, -9.75), -0.9, (1,), 'b1', col=TIMBD)
    for e in (-1, 1):
        a, b = (e * 5.75, -0.7), (e * 3.05, -9.6); p, q = (a, b) if e > 0 else (b, a)
        boards(p, q, -0.7, (1, -1), ('b2', e)); a, b = sorted((e * 4.55, e * 5.75)); boards((a, -0.7), (b, -0.7), 0.0, (1, -1), ('b3', e))
        k.box('wall', e * 4.5 - 0.11, e * 4.5 + 0.11, -0.82, -0.58, 0.0, roof(4.5, -0.7) - 0.15, TIMBD)
        for s in (0.98,): x = S_F(e * s); k.box('wall', x[0] - 0.1, x[0] + 0.1, 0.0, 0.2, S_LAND(x[0], 0.1) - 0.2, x[2] - 0.1, TIMBD)
    # the floor of planks, its step, four rows for the choir
    n = 34
    for i in range(n):
        v0, v1 = -9.6 + 9.4 * i / n, -9.6 + 9.4 * (i + 1) / n; w = 3.05 + (5.75 - 3.05) * min(1, (v0 + 9.6) / 8.9); c = shade(mix(0xa98a6e, 0x8b7564, rnd('sf', i)), 0.92 + 0.16 * rnd('sf', i, 1))
        quad(k, 'wall', [(-w, v0 + 0.01, 0.42), (w, v0 + 0.01, 0.42), (w, v1 - 0.01, 0.42), (-w, v1 - 0.01, 0.42)], c, (0, 0, 1))
    quad(k, 'wall', [(-5.75, -0.2, -0.3), (5.75, -0.2, -0.3), (5.75, -0.2, 0.42), (-5.75, -0.2, 0.42)], TIMBD, (0, 1, 0)); k.box('wall', -1.6, 1.6, -0.2, 0.25, -0.2, 0.22, shade(TIMB, 0.9))
    for i in range(4): w = 3.2 + 0.28 * (3 - i); k.box('wall', -w, w, -5.0 - 1.05 * (i + 1), -5.0 - 1.05 * i, 0.42, 0.42 + 0.3 * (i + 1), shade(0xa98a6e, 0.94 + 0.05 * (i % 2)))
    # the apron of concrete slabs
    A = lambda s, t: (-7.6 - 1.2 * t + s * (15.0 + 1.2 * t), 0.2 + 7.6 * t)
    for i in range(12):
        for j in range(6):
            q = [A(i / 12, j / 6), A((i + 1) / 12, j / 6), A((i + 1) / 12, (j + 1) / 6), A(i / 12, (j + 1) / 6)]; quad(k, 'stone', [(u, v, S_LAND(u, v) + 0.09) for u, v in q], shade(SLAB, 0.92 + 0.12 * rnd('sa', i // 2, j // 2)), (0, 0, 1))
    q = [A(0, j / 6) for j in range(7)]; r = [A(1, j / 6) for j in range(7)]
    for w, o in ((q, -1), (r, 1)):
        for a, b in zip(w, w[1:]): quad(k, 'stone', [(*a, S_LAND(*a) - 0.3), (*b, S_LAND(*b) - 0.3), (*b, S_LAND(*b) + 0.09), (*a, S_LAND(*a) + 0.09)], shade(SLAB, 0.85), (o, 0, 0))
    q = [A(i / 12, 1) for i in range(13)]
    for a, b in zip(q, q[1:]): quad(k, 'stone', [(*a, S_LAND(*a) - 0.3), (*b, S_LAND(*b) - 0.3), (*b, S_LAND(*b) + 0.09), (*a, S_LAND(*a) + 0.09)], shade(SLAB, 0.85), (0, 1, 0))


BENCH = [[((-10.6 - 0.09 * i, 14.2 + 1.22 * i), (-5.2 - 0.04 * i, 15.1 + 1.22 * i)) for i in range(12)], [((-4.1, 15.1 + 1.205 * i), (1.9, 15.4 + 1.205 * i)) for i in range(13)],
         [((3.9 + 0.17 * i, 15.4 + 1.2 * i), (9.0 + 0.2 * i, 14.5 + 1.2 * i)) for i in range(9)]]


def st_benches(k, b, i0, i1):
    rows = BENCH[b][i0:i1]; m = rows[len(rows) // 2]
    k.at = ((m[0][0] + m[1][0]) / 2, 0.5, m[0][1]); k.low = -99.0; k.floor = S_LAND.floor(k.at[0] - 8, k.at[0] + 8, rows[0][0][1] - 2, rows[-1][1][1] + 3)
    for i, (p, q) in enumerate(rows):
        f = Face(p, q); n = 3; c = shade(mix(0xb59b80, 0x8d7a6b, rnd('be', b, i0 + i)), 0.92 + 0.16 * rnd('be', b, i0 + i, 1))
        ys = [S_LAND(*f.at(f.len * j / n, 0, 0)[:2]) for j in range(n + 1)]; P = lambda s, d, h: f.at(s, d, h + ys[0] + (ys[-1] - ys[0]) * s / f.len)
        for d0, d1 in ((-0.18, -0.01), (0.01, 0.18)):
            quad(k, 'wall', [P(0, d0, 0.46), P(f.len, d0, 0.46), P(f.len, d1, 0.46), P(0, d1, 0.46)], shade(c, 1.0 + 0.06 * (d0 > 0)), (0, 0, 1))
        for d in (-0.18, 0.18): quad(k, 'wall', [P(0, d, 0.4), P(f.len, d, 0.4), P(f.len, d, 0.46), P(0, d, 0.46)], shade(c, 0.85), f.out(0, d, 0))
        for s, o in ((0.0, -1), (f.len, 1)): quad(k, 'wall', [P(s, -0.18, 0.4), P(s, 0.18, 0.4), P(s, 0.18, 0.46), P(s, -0.18, 0.46)], shade(c, 0.8), f.out(o, 0, 0))
        for j in range(3):
            s = 0.4 + (f.len - 0.8) * j / 2
            for d in (-0.13, 0.13): quad(k, 'wall', [P(s - 0.08, d, -0.25), P(s + 0.08, d, -0.25), P(s + 0.08, d, 0.4), P(s - 0.08, d, 0.4)], shade(TIMBD, 0.75), f.out(0, d, 0))
            for x, o in ((s - 0.08, -1), (s + 0.08, 1)): quad(k, 'wall', [P(x, -0.13, -0.25), P(x, 0.13, -0.25), P(x, 0.13, 0.4), P(x, -0.13, 0.4)], shade(TIMBD, 0.7), f.out(o, 0, 0))


LAVA = [('stage', ['stage'], st_stage, PIECES), *((f'bench{b}', [f'bench{b}'], lambda k, b=b: st_benches(k, b, 0, len(BENCH[b])), PIECES) for b in range(3))]


# ------------------------------------------------------------------ the Coop on Valga maantee: its front to the car park (street photographs of 2025)
CB, CY, CO = 0x2f86c2, 0xe3bf5e, 0xe08c52                     # its blue, the canopy's yellow, the parcel locker's orange
CD, CM, CL = 0x7c7f86, 0xb2b4ba, 0xdddfe2                     # the front's three greys, the foot's first
CW, CH = 18.99, 6.3


def strokes(k, f, lines, w, d, col, to='wall'):
    """Letters as bent bands: each line of points (s, y) drawn w wide, d before the wall."""
    for ln in lines:
        shut = math.dist(ln[0], ln[-1]) < 1e-6; n = len(ln); E = []
        for i, (x, y) in enumerate(ln):
            p, q = ln[i - 1] if i else (ln[-2] if shut else ln[0]), ln[i + 1] if i < n - 1 else (ln[1] if shut else ln[-1])
            a, b = (x - p[0], y - p[1]), (q[0] - x, q[1] - y); a, b = a if math.hypot(*a) > 1e-6 else b, b if math.hypot(*b) > 1e-6 else a
            a, b = [v / math.hypot(*a) for v in a], [v / math.hypot(*b) for v in b]; m = (-(a[1] + b[1]), a[0] + b[0]); l = math.hypot(*m) or 1; m = (m[0] / l, m[1] / l)
            h = w / 2 / max(0.5, m[0] * -a[1] + m[1] * a[0]); E.append(((x + m[0] * h, y + m[1] * h), (x - m[0] * h, y - m[1] * h)))
        for (a, b), (c, e) in zip(E, E[1:]): f.quad(k, to, [(b[0], d, b[1]), (e[0], d, e[1]), (c[0], d, c[1]), (a[0], d, a[1])], col)


def oval(x, y, rx, ry, a0=0, a1=360, n=14):
    p = [(x + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), y + ry * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]
    return p[:-1] + [p[0]] if a1 - a0 == 360 else p


def coop(s, y, h):
    """The word, leaning, its letters touching: h high without the p's tail."""
    r = h / 2; x = [s + r * (1 + 1.92 * i) for i in range(4)]; lean = lambda L: [(a + 0.16 * (b - y), b) for a, b in L]; q = r * 0.76
    return [lean(oval(x[0], y + r, q, q, 48, 312)), lean(oval(x[1], y + r, q, q)), lean(oval(x[2], y + r, q, q)), lean(oval(x[3], y + r, q, q)), lean([(x[3] - q, y + r), (x[3] - q, y - r * 0.62)])]


def konsum(s, y, h):
    x, o, u = h * 0.68, [], h * 0.62                          # (x: the small letters' height, u: a letter's room)
    o += [[(s, y), (s, y + h)], [(s + u * 0.8, y + h), (s, y + h * 0.42), (s + u * 0.86, y)]]; s += u * 1.25
    o += [oval(s + u * 0.42, y + x / 2, u * 0.4, x / 2, n=10)]; s += u * 1.12
    o += [[(s, y), (s, y + x)], [(s, y + x * 0.6), (s + u * 0.2, y + x * 0.96), (s + u * 0.55, y + x * 0.94), (s + u * 0.68, y + x * 0.6), (s + u * 0.68, y)]]; s += u
    o += [[(s + u * 0.6, y + x * 0.9), (s + u * 0.25, y + x), (s + u * 0.06, y + x * 0.74), (s + u * 0.58, y + x * 0.34), (s + u * 0.42, y), (s, y + x * 0.08)]]; s += u * 0.92
    o += [[(s, y + x), (s, y + x * 0.35), (s + u * 0.18, y), (s + u * 0.5, y + x * 0.02), (s + u * 0.68, y + x * 0.35)], [(s + u * 0.68, y + x), (s + u * 0.68, y)]]; s += u
    o += [[(s, y), (s, y + x)], [(s, y + x * 0.7), (s + u * 0.25, y + x), (s + u * 0.52, y + x * 0.7), (s + u * 0.52, y)], [(s + u * 0.52, y + x * 0.7), (s + u * 0.8, y + x), (s + u * 1.04, y + x * 0.7), (s + u * 1.04, y)]]
    return o


def hours(s, y, h):
    u = h * 0.62; two = lambda s: [(s, y + h * 0.74), (s + u * 0.14, y + h * 0.95), (s + u * 0.5, y + h * 0.97), (s + u * 0.66, y + h * 0.72), (s, y), (s + u * 0.7, y)]
    return [oval(s + u * 0.36, y + h * 0.68, u * 0.32, h * 0.3, n=10), [(s + u * 0.68, y + h * 0.68), (s + u * 0.62, y + h * 0.25), (s + u * 0.2, y)], [(s + u * 1.05, y + h * 0.45), (s + u * 1.5, y + h * 0.45)], two(s + u * 1.9), two(s + u * 2.85)]


def co_front(k):
    k.at, k.low = (0.0, 3.0, 1.0), -0.6
    f = Face((-CW / 2, 0), (CW / 2, 0)); E0, E1 = 0.35, 6.1            # (the entrance's bay)
    joints = [E1, 10.4, 14.7, CW]; bands = [(-0.9, 1.45, CD), (1.45, 2.95, CM), (2.95, CH, CL)]
    for a, b in zip(joints, joints[1:]):
        for y0, y1, c in bands:
            for i in range(m := max(1, round((y1 - y0) / 1.05))):
                p, q = y0 + (y1 - y0) * i / m, y0 + (y1 - y0) * (i + 1) / m; f.quad(k, 'wall', [(a, 0.1, p), (b, 0.1, p), (b, 0.1, q - 0.02), (a, 0.1, q - 0.02)], shade(c, 0.95 + 0.08 * rnd('co', a, y0, i)))
                f.quad(k, 'wall', [(a, 0.09, q - 0.02), (b, 0.09, q - 0.02), (b, 0.09, q), (a, 0.09, q)], shade(c, 0.72))
        f.block(k, 'wall', b - 0.05, b + 0.05 * (b < CW), 0.1, 0.13, -0.9, CH, 0xd9dade)
    f.block(k, 'wall', E1, CW, -0.3, 0.16, CH, CH + 0.14, 0x85888e)
    # the entrance: a darker block a metre over the roof, glass doors under yellow slats, the yellow canopy round its corner
    T0 = 2.75
    f.quad(k, 'wall', [(E0 - 0.35, 0.22, 2.95), (E1, 0.22, 2.95), (E1, 0.22, 7.35), (E0 - 0.35, 0.22, 7.35)], shade(CD, 0.92))
    for y in (4.4, 5.4, 6.4): f.quad(k, 'wall', [(E0 - 0.35, 0.225, y), (E1, 0.225, y), (E1, 0.225, y + 0.03), (E0 - 0.35, 0.225, y + 0.03)], shade(CD, 0.68))
    for s, o in ((E0 - 0.35, -1), (E1, 1)): f.quad(k, 'wall', [(s, 0.22, 0.0 if o < 0 else 2.95), (s, -4.0, 0.0 if o < 0 else CH), (s, -4.0, 7.35), (s, 0.22, 7.35)], shade(CD, 0.85), (o, 0, 0))
    f.quad(k, 'wall', [(E0 - 0.35, 0.22, 7.35), (E1, 0.22, 7.35), (E1, -4.0, 7.35), (E0 - 0.35, -4.0, 7.35)], shade(CD, 0.8), (0, 1, 0))
    f.block(k, 'wall', E0 - 0.35, E0 + 0.05, 0.0, 0.22, -0.9, 2.96, CD); f.block(k, 'wall', E1 - 0.25, E1 + 0.05, 0.0, 0.22, -0.9, 2.96, CD)
    f.quad(k, 'wall', [(E0, 0.1, T0), (E1 - 0.2, 0.1, T0), (E1 - 0.2, 0.1, 3.6), (E0, 0.1, 3.6)], shade(CD, 0.6))
    f.quad(k, 'wall', [(E0, 0.12, -0.9), (E1 - 0.25, 0.12, -0.9), (E1 - 0.25, 0.12, 0.12), (E0, 0.12, 0.12)], shade(CD, 0.8))
    T.panes_on(k, f, [E0 + 0.05 + (E1 - 0.3 - E0) * i / 5 for i in range(6)], [0.12, 2.12, T0], 0.02, 0x3f4248, T.panes('coop'), w=0.05, t=0.06, edge=0.07)
    for i in range(6): y = T0 + 0.05 + 0.13 * i; f.block(k, 'wall', E0, E1 - 0.2, 0.14, 0.26, y, y + 0.09, shade(CY, 0.8))
    k.box('wall', -CW / 2 - 1.1, -CW / 2 + E1 + 0.5, -2.2, 2.35, 3.62, 4.12, CY); k.box('wall', -CW / 2 - 0.95, -CW / 2 + E1 + 0.35, -2.0, 2.2, 3.57, 3.62, shade(CY, 0.78))
    # its sign over it, a cube, and the name on the wall
    C0, C1, Y0 = 3.5, 5.4, 7.35
    c = Face((-CW / 2 + C0, 0.1), (-CW / 2 + C1, 0.1)); k.box('wall', -CW / 2 + C0, -CW / 2 + C1, -1.8, 0.1, Y0, Y0 + 1.8, CB)
    for g in (c, Face((-CW / 2 + C1, 0.1), (-CW / 2 + C1, -1.8)), Face((-CW / 2 + C0, -1.8), (-CW / 2 + C0, 0.1))):
        strokes(k, g, coop(0.2, Y0 + 0.92, 0.42), 0.12, 0.03, 0xf2f2ee); strokes(k, g, konsum(0.62, Y0 + 0.36, 0.2), 0.035, 0.03, 0xf2f2ee)
    strokes(k, f, coop(E1 + 0.75, 4.55, 1.0), 0.29, 0.2, CB); strokes(k, f, coop(E1 + 0.72, 4.52, 1.0), 0.29, 0.15, shade(CB, 0.6))
    strokes(k, f, [[(E1 + 5.05, 4.5), (E1 + 5.05, 5.55)], *konsum(E1 + 5.35, 4.72, 0.62)], 0.075, 0.18, 0xf0f0ee); strokes(k, f, hours(E1 + 5.75, 3.55, 0.52), 0.07, 0.18, 0xf0f0ee)
    # two frames with the week's offers, benches, a bin, the parcel locker
    for s in (E1 + 0.75, E1 + 2.1):
        f.block(k, 'wall', s, s + 1.05, 0.1, 0.16, 1.25, 2.55, CY); f.quad(k, 'wall', [(s + 0.07, 0.165, 1.32), (s + 0.98, 0.165, 1.32), (s + 0.98, 0.165, 2.48), (s + 0.07, 0.165, 2.48)], 0xe9e5de)
        for i in range(3):
            for j in range(3): f.quad(k, 'wall', [(s + 0.13 + 0.28 * i, 0.17, 1.4 + 0.35 * j), (s + 0.35 + 0.28 * i, 0.17, 1.4 + 0.35 * j), (s + 0.35 + 0.28 * i, 0.17, 1.66 + 0.35 * j), (s + 0.13 + 0.28 * i, 0.17, 1.66 + 0.35 * j)], (0xd9a7a0, 0xa9b99a, 0xb7aec4, 0xdcc48e)[int(4 * rnd('po', s, i, j))])
    x = lambda s: s - CW / 2
    for s in (E1 + 3.0, E1 + 5.3):
        k.box('wall', x(s), x(s + 1.9), 0.5, 0.95, 0.42, 0.49, 0x8a6f62)
        for q in (0.15, 1.65): k.box('wall', x(s + q), x(s + q + 0.08), 0.54, 0.91, -0.3, 0.42, 0x4c4a50)
    k.box('wall', x(13.55), x(13.95), 0.35, 0.75, -0.3, 1.05, 0xc97f4e)
    k.box('wall', x(14.3), x(17.7), 0.25, 0.95, -0.3, 2.1, CO); k.box('wall', x(14.1), x(17.9), 0.15, 1.35, 2.2, 2.28, 0x55565c)
    g = Face((x(14.3), 0.95), (x(17.7), 0.95))
    for i in range(8):
        for j in range(5): g.quad(k, 'wall', [(0.05 + 0.415 * i, 0.012, 0.1 + 0.39 * j), (0.445 + 0.415 * i, 0.012, 0.1 + 0.39 * j), (0.445 + 0.415 * i, 0.012, 0.465 + 0.39 * j), (0.05 + 0.415 * i, 0.012, 0.465 + 0.39 * j)], shade(CO, 1.05 + 0.07 * rnd('om', i, j)) if (i, j) != (3, 3) else 0x3c4048)


COOP = [('front', ['front'], co_front, PIECES)]

# ------------------------------------------------------------------ KEVILI's grain terminal by the highway
# Measured on the laser flight of 2022 (every silo's middle, width and height) and the slanted air photos of 2023 and 2024 (the two
# great silos, the hut and its bins came then), the hall's bays off a Mapillary photograph of 2023. u runs south along the hall,
# v out to the highway, u 0 v 0 at the yard's middle, y 0 the yard.
KY, KG, KW, KC, STEEL, DARKST = 0xe6b64a, 0x948d8c, 0xe9e7ea, 0x9d99a0, 0xc3c7d2, 0x7f8290
KEV = (-9345.0, 13600.0, 0.264, 0.9645)


def kev(x, z):
    dx, dz = x - KEV[0], z - KEV[1]; return dx * KEV[2] + dz * KEV[3], -dx * KEV[3] + dz * KEV[2]


def stick(k, a, b, w, h, col, foot=False):
    """A plain bar between two points (u, v, y), w wide and h high (one that stands: w each way), four sides without ends."""
    if foot: c = [(-w, -w), (w, -w), (w, w), (-w, w)]; P = lambda p, i: (p[0] + c[i % 4][0], p[1] + c[i % 4][1], p[2])
    else:
        l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; s, t = -(b[1] - a[1]) / l * w, (b[0] - a[0]) / l * w; c = [(-1, 0), (1, 0), (1, 1), (-1, 1)]; P = lambda p, i: (p[0] + s * c[i % 4][0], p[1] + t * c[i % 4][0], p[2] + h * c[i % 4][1])
    m = [(a[j] + b[j]) / 2 + (h / 2 if j == 2 and not foot else 0) for j in range(3)]
    for i in range(4):
        q = [P(a, i), P(a, i + 1), P(b, i + 1), P(b, i)]; o = [sum(x[j] for x in q) / 4 - m[j] for j in range(3)]; quad(k, 'wall', q, shade(col, 1.06 if o[2] > 0.01 else 0.8 if o[2] < -0.01 else 0.96), o)


def ring(k, cu, cv, r, y0, y1, n, col):
    for i in range(n):
        a, b = -2 * math.pi * i / n, -2 * math.pi * (i + 1) / n
        Face((cu + r * math.cos(a), cv + r * math.sin(a)), (cu + r * math.cos(b), cv + r * math.sin(b))).rect(k, 'wall', 0, 2 * r * math.sin(math.pi / n), y0, y1, 0, col)


def drum(k, cu, cv, r, y0, y1, n, seed, rows=2, ribs=True):
    """A silo's wall: sheets each a little its own tone, brighter on one side as rolled steel is, a post on every other joint."""
    for i in range(n):
        a, b = -2 * math.pi * i / n, -2 * math.pi * (i + 1) / n
        f = Face((cu + r * math.cos(a), cv + r * math.sin(a)), (cu + r * math.cos(b), cv + r * math.sin(b)))
        L = 2 * r * math.sin(math.pi / n); lit = 0.93 + 0.07 * math.cos((a + b) / 2 - 1.1)
        for j in range(rows):
            p, q = y0 + (y1 - y0) * j / rows, y0 + (y1 - y0) * (j + 1) / rows
            f.rect(k, 'wall', 0, L, p, q, 0, shade(STEEL, lit * (0.93 + 0.11 * rnd(seed, i, j)) * (0.93 if j == 0 else 1)))
        if ribs and i % 2 == 0:
            w, d = 0.09, 0.1
            f.rect(k, 'wall', -w, w, y0, y1, d, shade(STEEL, lit * 1.04))
            for e, o in ((-w, -1), (w, 1)): f.quad(k, 'wall', [(e, 0, y0), (e, d, y0), (e, d, y1), (e, 0, y1)], shade(STEEL, lit * 0.74), (o, 0, 0))


def cone(k, cu, cv, r, y0, y1, n, seed, top=0.5):
    """Its roof: sheets laid up to a cap, a seam on each joint, vents round it."""
    P = lambda i, q: (cu + q * math.cos(-2 * math.pi * i / n), cv + q * math.sin(-2 * math.pi * i / n))
    H = lambda q: y0 + (y1 - y0) * (r - q) / (r - top)
    for i in range(n):
        m = -2 * math.pi * (i + 0.5) / n; o = (math.cos(m) * 0.5, math.sin(m) * 0.5, 0.86)
        for q0, q1 in ((r, r * 0.55), (r * 0.55, top)):
            quad(k, 'wall', [(*P(i, q0), H(q0)), (*P(i + 1, q0), H(q0)), (*P(i + 1, q1), H(q1)), (*P(i, q1), H(q1))], shade(STEEL, (1.03 + 0.05 * math.cos(m - 1.1)) * (0.95 + 0.09 * rnd(seed, 'c', i))), o)
        if i % 2 == 0:
            a = -2 * math.pi * i / n; w = 0.07; t = (-math.sin(a) * w, math.cos(a) * w); A, B = P(i, r), P(i, top)
            quad(k, 'wall', [(A[0] - t[0], A[1] - t[1], H(r) + 0.07), (A[0] + t[0], A[1] + t[1], H(r) + 0.07), (B[0] + t[0], B[1] + t[1], y1 + 0.07), (B[0] - t[0], B[1] - t[1], y1 + 0.07)], shade(STEEL, 0.82), (math.cos(a) * 0.5, math.sin(a) * 0.5, 0.86))
    ring(k, cu, cv, top + 0.12, y1 - 0.1, y1 + 0.5, 6, shade(STEEL, 0.9))
    for i in range(3 if r > 5 else 0): a = 0.6 + math.pi / 1.5 * i; q = r * 0.62; stick(k, (cu + q * math.cos(a), cv + q * math.sin(a), H(q) - 0.1), (cu + q * math.cos(a), cv + q * math.sin(a), H(q) + 0.7), 0.3, 0, shade(STEEL, 0.78), foot=True)
    ring(k, cu, cv, r, y0 - 0.18, y0, n, shade(STEEL, 0.78))


def big(x, z, r, eave, apex, n, seed):
    """One of the silos as two units: its wall, its roof (a unit's corners reach 16 m from its middle)."""
    u, v = kev(x, z)

    def wall(k):
        k.at, k.low = (u, eave / 2, v), -0.8
        ring(k, u, v, r + 0.25, -0.8, 0.4, n, KC); drum(k, u, v, r, 0.4, eave, n, seed)
        a = 0.9 + 0.5 * rnd(seed, 'ladder'); q = r + 0.3
        for b in (a, a + 0.55 / r): p = (u + q * math.cos(b), v + q * math.sin(b)); stick(k, (*p, 0.4), (*p, eave + 0.6), 0.035, 0, DARKST, foot=True)

    def roof(k): k.at, k.low = (u, (eave + apex) / 2, v), 0.0; cone(k, u, v, r + 0.2, eave, apex, n, seed)
    return [(f'wall{seed}', ['silo'], wall, ('wall',)), (f'roof{seed}', ['silo'], roof, ('wall',))]


def slim(x, z, seed, r=3.75, eave=22.2, apex=24.6, foot=4.6):
    """A tall bin on legs, its hopper under it."""
    u, v = kev(x, z)

    def fn(k):
        k.at, k.low = (u, 12.4, v), -0.6
        drum(k, u, v, r, foot, eave, 16, seed, rows=3); cone(k, u, v, r + 0.12, eave, apex, 16, seed, top=0.4)
        for i in range(12):
            P = lambda j, q, y: (u + q * math.cos(math.pi / 6 * j), v + q * math.sin(math.pi / 6 * j), y); m = math.pi / 6 * (i + 0.5); quad(k, 'wall', [P(i, r, foot), P(i + 1, r, foot), P(i + 1, 0.35, foot - 3.2), P(i, 0.35, foot - 3.2)], shade(STEEL, 0.76), (math.cos(m), math.sin(m), -0.7))
        for i in range(8):
            a = math.pi / 4 * i + 0.2; p = (u + r * math.cos(a), v + r * math.sin(a)); stick(k, (*p, -0.6), (*p, foot + 0.3), 0.11, 0, DARKST, foot=True)
        ring(k, u, v, r + 0.12, foot - 0.15, foot + 0.2, 16, DARKST)
    return [(f'slim{seed}', ['silo'], fn, ('wall',))]


def belt(name, a, b, y, w=0.62, h=1.5):
    """A conveyor on its bridge between two places on the map: a closed trough on a truss with a rail."""
    (u0, v0), (u1, v1) = kev(*a), kev(*b); L = math.hypot(u1 - u0, v1 - v0); n = max(1, math.ceil(L / 27)); out = []
    for i in range(n):
        def fn(k, i=i):
            p, q = i / n, (i + 1) / n; A, B = (u0 + (u1 - u0) * p, v0 + (v1 - v0) * p), (u0 + (u1 - u0) * q, v0 + (v1 - v0) * q); f = Face(A, B); l = L / n
            k.at, k.low = ((A[0] + B[0]) / 2, y, (A[1] + B[1]) / 2), 0.0
            stick(k, f.at(0, -0.2, y + 0.35), f.at(l, -0.2, y + 0.35), w - 0.25, 0.6, shade(STEEL, 0.92)); stick(k, f.at(0, 0, y - 0.02), f.at(l, 0, y - 0.02), w, 0.1, DARKST)
            for d in (-w, w):
                stick(k, f.at(0, d, y - h * 0.55), f.at(l, d, y - h * 0.55), 0.05, 0.1, shade(STEEL, 0.75)); stick(k, f.at(0, d, y + 1.1), f.at(l, d, y + 1.1), 0.035, 0.07, shade(STEEL, 0.8))
                m = max(2, round(l / 3.4))
                for j in range(m + 1): s = min(l - 0.06, l * j / m); stick(k, f.at(s, d, y - h * 0.55), f.at(s, d, y + 1.1), 0.035, 0, shade(STEEL, 0.72), foot=True)
        out.append((f'{name}{i}', ['belt'], fn, ('wall',)))
    return out


def box4(u0, u1, v0, v1): return [Face((u0, v1), (u1, v1)), Face((u1, v1), (u1, v0)), Face((u1, v0), (u0, v0)), Face((u0, v0), (u0, v1))]


def clad(k, f, a, b, bands, seed, step=3.0):
    """Sandwich panels across a wall's stretch: bands (y0, y1, colour), each sheet its own touch, a dark joint over it."""
    m = max(1, round((b - a) / step))
    for i in range(m):
        p, q = a + (b - a) * i / m, a + (b - a) * (i + 1) / m
        for j, (y0, y1, c) in enumerate(bands):
            f.rect(k, 'wall', p, q, y0, y1 - 0.03, 0, shade(c, 0.96 + 0.06 * rnd(seed, i, j) - (0.06 if y0 < 0.5 else 0))); f.rect(k, 'wall', p, q, y1 - 0.03, y1, 0, shade(c, 0.78))


HE, HR = 10.1, 11.5                     # (the eaves, the ridge)
HU0, HU1, HV1, HV0 = kev(-9408.8, 13584.6)[0], kev(-9392.8, 13643.3)[0], (kev(-9408.8, 13584.6)[1] + kev(-9392.8, 13643.3)[1]) / 2, (kev(-9379, 13576.5)[1] + kev(-9363.1, 13635.2)[1]) / 2
BANDS = [(-0.8, 3.0, KW), (3.0, 6.3, KY), (6.3, 7.3, KG), (7.3, 9.4, KY), (9.4, HE, KW)]


def ke_hall(i, n=3):
    """The hall in three lengths: five bays a side, white posts between them, a low gable, two great doors in each end."""
    a, b = HU0 + (HU1 - HU0) * i / n, HU0 + (HU1 - HU0) * (i + 1) / n; mid = (HV0 + HV1) / 2

    def fn(k):
        k.at, k.low = ((a + b) / 2, 5.0, mid), -0.8
        for f, s0, s1 in ((Face((HU0, HV1), (HU1, HV1)), a - HU0, b - HU0), (Face((HU1, HV0), (HU0, HV0)), HU1 - b, HU1 - a)):
            clad(k, f, s0, s1, BANDS, ('hall', i, s0), 4.0); bay = (HU1 - HU0) / 5
            for j in range(6):
                c = min(max(bay * j, 0.75), HU1 - HU0 - 0.75)
                if s0 <= c < s1 or (j == 5 and s1 > HU1 - HU0 - 0.1): f.block(k, 'wall', c - 0.75, c + 0.75, 0, 0.1, -0.8, HE, KW)
        for v0, v1, o in ((mid, HV1 + 0.5, 1), (HV0 - 0.5, mid, -1)):
            m = max(1, round((b - a) / 5))
            for j in range(m):
                p, q = a + (b - a) * j / m, a + (b - a) * (j + 1) / m; y = lambda v: HR - (HR - HE) * abs(v - mid) / (HV1 - mid)
                quad(k, 'wall', [(p, v0, y(v0)), (q, v0, y(v0)), (q, v1, y(v1)), (p, v1, y(v1))], shade(0xcfd3dc, 0.97 + 0.05 * rnd('hr', i, j, o)), (0, o * 0.1, 1))
            k.box('wall', a, b, v0 if o < 0 else v1 - 0.12, v0 + 0.12 if o < 0 else v1, HE - 0.35, HE + 0.02, shade(KW, 0.8))
        ends = ([(Face((HU0, HV0), (HU0, HV1)), HU0, 0)] if i == 0 else []) + ([(Face((HU1, HV1), (HU1, HV0)), HU1, 1)] if i == n - 1 else [])
        for f, u, e in ends:
            W = HV1 - HV0; clad(k, f, 0, W, BANDS, ('end', e), 4.0)
            f.quad(k, 'wall', [(0, 0, HE), (W, 0, HE), (W / 2, 0, HR)], KY)
            for c in (0.75, W / 2, W - 0.75): f.block(k, 'wall', c - 0.75, c + 0.75, 0, 0.1, -0.8, HE, KW)
            for c in (W * 0.25, W * 0.75):
                f.block(k, 'wall', c - 2.6, c + 2.6, 0, 0.06, 0, 5.2, shade(KG, 0.72))
                for j in range(12): f.rect(k, 'wall', c - 2.4, c + 2.4, 0.1 + 0.41 * j, 0.47 + 0.41 * j, 0.09, shade(KG, 0.9 + 0.05 * (j % 2)))
            f.block(k, 'wall', -0.4, W + 0.4, 0.0, 0.2, HE - 0.05, HE + 0.1, shade(KW, 0.85))
    return (f'hall{i}', ['hall'], fn, ('wall',))


BU0, BV1 = kev(-9359.2, 13587.25); BU1 = kev(-9352.5, 13611.9)[0]; BV0 = kev(-9340.7, 13582.3)[1]
TU0, TV1 = kev(-9336.5, 13596.7); TU1, TV0 = kev(-9320.25, 13603.3)


def ke_block(k):
    """The intake: yellow with two white lines round it, lorries drive through its foot."""
    k.at, k.low = ((BU0 + BU1) / 2, 9.6, (BV0 + BV1) / 2), -0.8
    bands = [(-0.8, 4.9, KY), (4.9, 8.4, KY), (8.4, 9.5, KW), (9.5, 13.2, KY), (13.2, 14.3, KW), (14.3, 17.2, KY), (17.2, 17.9, KG), (17.9, 20.1, KY)]
    for i, f in enumerate(box4(BU0, BU1, BV0, BV1)):
        L = f.len; clad(k, f, 0, L, bands, ('bl', i), 4.0)
        if i in (1, 3):
            for c in (0.2, 0.48, 0.76):
                s = L * c; f.block(k, 'wall', s - 0.1, s + 4.3, 0, 0.07, -0.1, 5.0, shade(KG, 0.6)); f.rect(k, 'wall', s + 0.1, s + 4.1, 0, 4.8, 0.1, 0x4a4650)
        f.block(k, 'wall', -0.1, L + 0.1, -0.25, 0.12, 20.1, 20.4, shade(KW, 0.86))
    quad(k, 'wall', [(BU0, BV0, 20.12), (BU1, BV0, 20.12), (BU1, BV1, 20.12), (BU0, BV1, 20.12)], 0xcfd3dc, (0, 0, 1))


def ke_tower(part):
    """The working tower: a zigzag of white across its front, the firm's name to the south."""
    y0, y1 = ((-0.8, 19.0), (19.0, 36.4))[part]

    def fn(k):
        k.at, k.low = ((TU0 + TU1) / 2, (y0 + y1) / 2, (TV0 + TV1) / 2), -0.8
        bands = [(-0.8, 4.9, KY), (4.9, 8.4, KY), (8.4, 9.5, KW), (9.5, 13.2, KY), (13.2, 14.3, KW), (14.3, 19.0, KY)] if part == 0 else [(19.0, 21.4, KY), (21.4, 22.5, KW), (22.5, 27.0, KY), (27.0, 31.5, KY), (31.5, 34.0, KY), (34.0, 36.4, KY)]
        for i, f in enumerate(box4(TU0, TU1, TV0, TV1)):
            L = f.len; clad(k, f, 0, L, bands, ('tw', part, i), 3.4)
            if part:
                f.block(k, 'wall', -0.1, L + 0.1, -0.25, 0.12, 36.4, 36.7, shade(KW, 0.86))
                if i == 0:
                    for a, b, y in ((0.0, 0.72, 25.2), (0.3, 1.0, 28.2), (0.0, 0.72, 31.2)): f.rect(k, 'wall', L * a, L * b, y, y + 1.0, 0.03, KW)
                    f.quad(k, 'wall', [(L * 0.72, 0.03, 25.2), (L * 0.72 + 1.0, 0.03, 25.9), (L * 0.72, 0.03, 26.2)], KW)
                if i == 1:
                    strokes(k, f, [[(1.4, 31.6), (2.2, 32.5), (3.2, 32.7), (4.0, 32.1), (3.2, 31.4), (2.1, 31.3), (1.4, 31.6)]], 0.25, 0.05, 0x4c4a50)
                    firm(k, f, 'KEVILI', 4.6, 31.2, 1.9)
        if part: quad(k, 'wall', [(TU0, TV0, 36.42), (TU1, TV0, 36.42), (TU1, TV1, 36.42), (TU0, TV1, 36.42)], 0xcfd3dc, (0, 0, 1))
    return (f'tower{part}', ['tower'], fn, ('wall',))


def firm(k, f, text, s, y, h):
    """The firm's name in plain strokes."""
    G = {'K': [[(0, 0), (0, 1)], [(0.62, 1), (0, 0.42), (0.66, 0)]], 'E': [[(0.55, 0), (0, 0), (0, 1), (0.55, 1)], [(0, 0.52), (0.48, 0.52)]], 'V': [[(0, 1), (0.34, 0), (0.68, 1)]], 'I': [[(0, 0), (0, 1)]], 'L': [[(0, 1), (0, 0), (0.52, 0)]]}
    W = {'K': 0.86, 'E': 0.78, 'V': 0.86, 'I': 0.26, 'L': 0.72}
    for c in text:
        strokes(k, f, [[(s + a * h, y + b * h) for a, b in l] for l in G[c]], h * 0.17, 0.05, 0x4c4a50); s += W[c] * h * 1.04


def ke_dryer(k):
    u, v = kev(-9333.2, 13588); k.at, k.low = (u, 13.5, v), -0.6
    k.box('wall', u - 3.4, u + 3.4, v - 2.4, v + 2.4, -0.6, 21.8, shade(STEEL, 0.86))
    for i in range(9): k.box('wall', u - 3.55, u + 3.55, v - 2.55, v + 2.55, 1.6 + 2.3 * i, 1.8 + 2.3 * i, DARKST)
    k.box('wall', u - 1.6, u + 1.6, v - 1.2, v + 1.2, 21.8, 27.6, shade(STEEL, 0.95))
    for i in (-1, 1): stick(k, (u + 2.5 * i, v, 21.8), (u + 2.5 * i, v, 25.0), 0.55, 0, shade(STEEL, 0.88), foot=True)


def hut(name_, at, y1, ridge, bands, doors):
    """A small shed off its four corners on the map (the first two along its front)."""
    P = [kev(*q) for q in at]; u0, u1, v0, v1 = min(p[0] for p in P), max(p[0] for p in P), min(p[1] for p in P), max(p[1] for p in P); m = (u0 + u1) / 2

    def fn(k):
        k.at, k.low = (m, 3.0, (v0 + v1) / 2), -0.8
        for i, f in enumerate(box4(u0, u1, v0, v1)):
            L = f.len; clad(k, f, 0, L, bands, (name_, i), 4.0)
            if i % 2 == 0: f.quad(k, 'wall', [(0, 0, y1), (L, 0, y1), (L / 2, 0, ridge)], bands[-1][2])
            if i in doors: f.block(k, 'wall', L * 0.28, L * 0.72, 0, 0.07, -0.1, min(4.2, y1 - 0.7), shade(KG, 0.7))
        for a, b, o in ((u0 - 0.25, m, -1), (m, u1 + 0.25, 1)):
            y = lambda u: ridge + 0.05 - (ridge - y1) * abs(u - m) / (m - u0); quad(k, 'wall', [(a, v0 - 0.25, y(a)), (b, v0 - 0.25, y(b)), (b, v1 + 0.25, y(b)), (a, v1 + 0.25, y(a))], 0xcdd1da, (o * 0.2, 0, 1))
    return (name_, ['hut'], fn, ('wall',))


ROW1 = [(-9325.0, 13549.5), (-9320.0, 13567.6), (-9314.9, 13585.7), (-9310.2, 13604.9), (-9305.2, 13623.2), (-9300.2, 13641.6)]     # (nearer the highway)
ROW2 = [(-9305.0, 13543.7), (-9300.1, 13561.8), (-9295.0, 13580.0), (-9290.6, 13599.2), (-9285.6, 13617.5), (-9280.5, 13636.2)]
SLIM = [(-9340.1, 13561.3), (-9337.8, 13569.4), (-9335.3, 13577.6), (-9325.6, 13610.4), (-9323.3, 13618.6), (-9321.0, 13626.9), (-9318.8, 13635.2), (-9316.5, 13643.3), (-9314.1, 13651.3)]
GREAT = [(-9284.6, 13666.6), (-9276.9, 13697.9)]
KEVILI = [ke_hall(i) for i in range(3)] + [('intake', ['hall'], ke_block, ('wall',)), ke_tower(0), ke_tower(1), ('dryer', ['tower'], ke_dryer, ('wall',))]
for j, (x_, z_) in enumerate(ROW1 + ROW2): KEVILI += big(x_, z_, 8.9, 17.6, 23.2, 32, j)
for j, (x_, z_) in enumerate(GREAT): KEVILI += big(x_, z_, 13.7, 24.2, 32.4, 44, 20 + j)
for j, (x_, z_) in enumerate(SLIM): KEVILI += slim(x_, z_, 30 + j)
KEVILI += belt('row1', ROW1[0], ROW1[-1], 24.2) + belt('row2', ROW2[0], ROW2[-1], 24.2) + belt('slim1', SLIM[0], (-9333.4, 13584.3), 25.4) + belt('slim2', (-9326.6, 13606.6), SLIM[-1], 25.4)
KEVILI += belt('over', (-9321.5, 13598.0), (-9291.8, 13590.0), 26.2, w=1.6) + belt('great', ROW2[-1], GREAT[0], 28.6) + belt('great2', GREAT[0], GREAT[1], 33.4)
KEVILI += [hut('shed', [(-9351.2, 13544.2), (-9338.9, 13541.0), (-9335.3, 13555.2), (-9347.2, 13558.9)], 4.6, 6.0, [(-0.8, 3.6, KW), (3.6, 4.6, KY)], (0, 2)),
           hut('hut', [(-9292.1, 13678.1), (-9304.5, 13681.7), (-9300.2, 13690.5), (-9288.5, 13688.2)], 6.0, 6.7, [(-0.8, 1.4, KW), (1.4, 3.4, KY), (3.4, 4.2, KG), (4.2, 6.0, KY)], (0, 3))]


FILES = {'kirik': KIRIK, 'linnus': LINNUS, 'lava': LAVA, 'coop': COOP, 'kevili': KEVILI}

if __name__ == '__main__':
    want = sys.argv[sys.argv.index('--file') + 1] if '--file' in sys.argv else None
    for name, units in FILES.items():
        if want in (None, name): S.main(units, f'lm-{name}')
