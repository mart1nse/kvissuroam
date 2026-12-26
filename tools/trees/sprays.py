"""The leaves of Helsinki's trees and bushes, leaf by leaf (Martin, 24 Dec 2026: "Research tree types and bushes, feel fre to reinvent
them to make it phtoorealistic"). A species' foliage is a handful of sprays: the last two metres of a branch, its twigs set as that
species sets them (alternate, opposite, in two rows, in whorls), each leaf its own shape, size, fold, droop and turn. Blender's Cycles
lights each spray with an even sky, so a leaf under others is as dark as it is there, and three pictures of it are kept:
  cover  where there is a leaf or a twig and where the sky shows through (the small gaps the sun comes through are these)
  light  how bright it is under an even sky: the leaf's own veins and the shade its neighbours throw
  tone   what it is: 0 to 0.12 twig and bark, 0.2 to 0.8 a leaf from the darkest blue green to the yellow of a young one, over 0.9
         a flower or a berry; the colours themselves are the game's (src/trees/skin.js), so autumn is a number and not a picture
  tilt   how the leaf is turned about the spray's cross line, which is what makes one leaf glint and the next not
Run by build.py; needs bpy (Blender 5.3)."""
import math
import numpy as np

TAU = 2 * math.pi


# ---- one leaf: an outline round a point of its middle line, length 1 from the stalk's end (0, 0) to the tip (0, 1)
def outline(kind):
    t = np.linspace(0, 1, 15)
    def both(w, back=()):                                    # a half width for each place along the leaf, mirrored
        r = [(w[i], t[i]) for i in range(1, 14)]
        l = [(-w[i], t[i]) for i in range(13, 0, -1)]
        return np.array([(0, 0.0), *[(x, y) for x, y in back], *r, (0, 1.0), *l, *[(-x, y) for x, y in back[::-1]]])
    if kind in ('lime', 'lilac'):                            # a heart with a drawn-out tip
        wide = 0.47 if kind == 'lime' else 0.38
        w = wide * np.sin(np.pi * np.clip(t, 0, 1) ** 0.62) ** 0.75 * (1 - 0.35 * t ** 3); w[-3:] *= [0.8, 0.5, 0.3]
        o = both(w, [(0.13, -0.07), (0.30, -0.05), (0.42 * wide / 0.47, 0.03)]); 
        if kind == 'lime': o[o[:, 0] > 0] *= [1.08, 1.0]     # (lopsided)
        return o, 0.38
    if kind == 'birch':                                      # a broad wedge below, sides nearly straight to a long point
        w = np.interp(t, [0, 0.08, 0.26, 0.4, 0.62, 0.82, 1], [0, 0.17, 0.38, 0.36, 0.21, 0.08, 0]); w[1::2] *= 1.07
        return both(w), 0.33
    if kind == 'aspen':                                      # nearly a circle with a wavy edge
        w = 0.50 * np.sin(np.pi * t ** 0.86) ** 0.62; w[1::2] *= 1.08
        return both(w), 0.45
    if kind == 'elm':
        w = 0.31 * np.sin(np.pi * t ** 1.18) ** 0.7; w[1::2] *= 1.06; w[-2] *= 0.6
        o = both(w); o[o[:, 0] > 0] *= [1.15, 1.0]; return o, 0.5
    if kind == 'whitebeam':
        w = 0.33 * np.sin(np.pi * t ** 0.95) ** 0.7; w[1::2] *= 1.12
        return both(w), 0.45
    if kind == 'leaflet':                                    # rowan's and the rose's
        w = 0.17 * np.sin(np.pi * t ** 0.9) ** 0.6; return both(w), 0.45
    if kind == 'small':                                      # spiraea
        w = 0.21 * np.sin(np.pi * t ** 1.1) ** 0.8; return both(w), 0.5
    if kind == 'oak':                                        # widest past the middle, four or five round lobes a side
        u = np.linspace(0, 1, 34)
        w = (0.05 + 0.27 * np.sin(np.pi * u ** 1.5) ** 0.8) * (1 + 0.30 * (np.abs(np.sin(u * 4 * np.pi + 0.35)) ** 0.7 * 2 - 1.1)) * (1 - u ** 10)
        r = [(w[i], u[i]) for i in range(1, 33)]
        return np.array([(0, 0.0), *r, (0, 1.0), *[(-x, y) for x, y in r[::-1]]]), 0.55
    if kind == 'thorn':                                      # hawthorn: three deep lobes a side
        u = np.linspace(0, 1, 21); w = (0.05 + 0.36 * np.sin(np.pi * u ** 0.9)) * (1 + 0.45 * np.sin(u * 3 * TAU - 0.9)) * (1 - u ** 7)
        r = [(w[i], u[i]) for i in range(1, 20)]
        return np.array([(0, 0.0), *r, (0, 1.0), *[(-x, y) for x, y in r[::-1]]]), 0.5
    if kind == 'palm':                                       # one of a horse chestnut's five to seven: narrow from the stalk, widest near its end, a short point
        w = 0.185 * np.interp(t, [0, 0.12, 0.35, 0.60, 0.74, 0.86, 0.94, 1], [0, 0.22, 0.50, 0.90, 1.0, 0.74, 0.30, 0]); w[1::2] *= 1.05
        return both(w), 0.6
    if kind == 'petal':                                      # a flower's: round, a little notched
        w = 0.36 * np.sin(np.pi * t ** 1.5) ** 0.6; return both(w), 0.6
    if kind == 'maple':                                      # five pointed lobes from the stalk's end, each with a shoulder
        p = []
        for a, L in ((-112, 0.50), (-58, 0.86), (0, 1.0), (58, 0.86), (112, 0.50)):
            for da, k in ((-27, 0.36), (-15, 0.66), (-10, 0.62), (0, 1.0), (10, 0.62), (15, 0.66)):
                g = math.radians(a + da * (0.86 if abs(a) < 100 else 0.7)); r = L * k
                p.append((math.sin(g) * r * 0.72, 0.30 + math.cos(g) * r * 0.70))
        p.append((0.10, 0.10)); p.append((0, 0.16)); p.append((-0.10, 0.10))
        return np.array(p), 0.34
    raise ValueError(kind)


class Kit:
    """Triangles of a spray with what each corner is: tone, own brightness, place on the leaf (for the veins)."""
    def __init__(s, seed): s.v, s.f, s.a, s.n, s.rng = [], [], [], 0, np.random.default_rng(seed); s.shapes = {}

    def put(s, v, f, a): s.v.append(v); s.f.append(np.asarray(f) + s.n); s.a.append(a); s.n += len(v)

    def twig(s, pts, r0, r1, bright=0.45, sides=4):
        pts = np.asarray(pts, float); out = np.nonzero((np.abs(pts[:, 0]) > 0.725) | (pts[:, 1] > 1.965))[0]        # (nothing reaches the cell's border)
        if len(out): pts = pts[:out[0]]
        n = len(pts); k = np.linspace(0, 1, n)
        if n < 2: return
        d = np.gradient(pts, axis=0); d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9
        u = np.cross(d, [0.3, 0.2, 1.0]); u /= np.linalg.norm(u, axis=1)[:, None] + 1e-9; w = np.cross(d, u)
        r = (r0 + (r1 - r0) * k)[:, None, None]; ang = np.arange(sides) / sides * TAU
        ring = pts[:, None] + r * (u[:, None] * np.cos(ang)[None, :, None] + w[:, None] * np.sin(ang)[None, :, None])
        f = [(i * sides + j, i * sides + (j + 1) % sides, (i + 1) * sides + (j + 1) % sides, (i + 1) * sides + j) for i in range(n - 1) for j in range(sides)]
        f = [t for a, b, c, e in f for t in ((a, b, c), (a, c, e))]
        a = np.zeros((n * sides, 4)); a[:, 0] = 0.06; a[:, 1] = bright
        s.put(ring.reshape(-1, 3), f, a)

    def leaf(s, kind, at, way, face, size, tone, bright=1.0, fold=None, curl=None, stalk=0.0, wide=1.0):
        """at: where the stalk leaves the twig; way: where the leaf points; face: which way its upper side looks."""
        rng = s.rng
        if kind not in s.shapes:
            o, mid = outline(kind); c = np.array([0, mid]); m = len(o)
            pts = np.vstack([c[None], c + (o - c) * 0.55, o])
            f = [(0, 1 + i, 1 + (i + 1) % m) for i in range(m)] + [t for i in range(m) for t in ((1 + i, 1 + m + i, 1 + m + (i + 1) % m), (1 + i, 1 + m + (i + 1) % m, 1 + (i + 1) % m))]
            s.shapes[kind] = (pts, f)
        p, f = s.shapes[kind]
        way = way / (np.linalg.norm(way) + 1e-9); face = face - way * (face @ way); face /= np.linalg.norm(face) + 1e-9; side = np.cross(way, face)
        fold = rng.uniform(0.12, 0.5) if fold is None else fold; curl = rng.uniform(-0.05, 0.38) if curl is None else curl
        x, y = p[:, 0] * wide, p[:, 1]
        z = fold * np.abs(x) - curl * y * y + 0.03 * np.sin(y * 17 + x * 9 + rng.uniform(0, 6)) * np.abs(x) * 4
        base = at + way * stalk
        v = base + size * (x[:, None] * side + y[:, None] * way + z[:, None] * face)
        if stalk > 0.012: s.twig([at, at + way * stalk * 0.5 + face * stalk * 0.06, base], 0.0011, 0.0009, 0.8, 3)
        a = np.zeros((len(v), 4)); a[:, 0] = tone; a[:, 1] = bright; a[:, 2] = p[:, 0]; a[:, 3] = p[:, 1]
        s.put(v, f, a)

    def needles(s, p, n, L, w, lean, tone, bright, spread=0.85):
        """n needles all round a twig p, each w wide (a few real ones side by side: a pixel is 4 mm)."""
        rng = s.rng; seg = np.diff(p, axis=0); ln = np.linalg.norm(seg, axis=1); c = np.concatenate([[0], np.cumsum(ln)]); u = (np.arange(n) + 0.5) / n * c[-1]
        i = np.clip(np.searchsorted(c, u) - 1, 0, len(seg) - 1); d = seg[i] / ln[i][:, None]; at = p[i] + d * (u - c[i])[:, None]
        a = np.arange(n) * 2.4 + rng.normal(0, 0.3, n); x = np.cross(d, [0.1, 0.2, 1.0]); x /= np.linalg.norm(x, axis=1)[:, None]; y = np.cross(d, x)
        q = d * (lean * rng.uniform(0.75, 1.3, n))[:, None] + (x * np.cos(a)[:, None] + y * np.sin(a)[:, None]) * (spread * rng.uniform(0.75, 1.1, n))[:, None]
        q /= np.linalg.norm(q, axis=1)[:, None]; to = at + q * (L * rng.uniform(0.75, 1.15, n))[:, None]
        k = (np.abs(to[:, 0]) < 0.735) & (to[:, 1] > 0.01) & (to[:, 1] < 1.975); at, to, q = at[k], to[k], q[k]; m = len(at)
        if not m: return
        e = np.cross(q, rng.normal(size=(m, 3))); e /= np.linalg.norm(e, axis=1)[:, None]; f = np.cross(q, e); mid = at + (to - at) * 0.55
        v = np.stack([at + e * w * 0.35, at - e * w * 0.35, mid + e * w * 0.5 + f * w * 0.2, mid - e * w * 0.5 + f * w * 0.2, to], 1).reshape(-1, 3)
        b = np.arange(m)[:, None, None] * 5 + np.array([(0, 1, 3), (0, 3, 2), (2, 3, 4)])[None]
        A = np.zeros((m, 5, 4)); A[..., 0] = (np.broadcast_to(tone, len(k))[k] + rng.normal(0, 0.05, m))[:, None]; A[..., 1] = (bright * rng.uniform(0.8, 1.12, m))[:, None] * np.array([0.85, 0.85, 1, 1, 1.12]); A[..., 2] = 0.5
        s.put(v, b.reshape(-1, 3), A.reshape(-1, 4))

    def dot(s, at, r, tone, bright):
        q = np.array([(1, 0, 0), (-1, 0, 0), (0, 1, 0), (0, -1, 0), (0, 0, 1), (0, 0, -1)], float)
        f = [(0, 2, 4), (2, 1, 4), (1, 3, 4), (3, 0, 4), (2, 0, 5), (1, 2, 5), (3, 1, 5), (0, 3, 5)]
        a = np.zeros((6, 4)); a[:, 0] = tone; a[:, 1] = bright
        s.put(at + q * r, f, a)

    def done(s): return np.vstack(s.v), np.vstack(s.f), np.vstack(s.a)


def path(at, way, L, n, bend, rng, wob=0.05):
    """A twig's line: n points from `at`, bent a little more at each toward `bend`."""
    p = [np.asarray(at, float)]; d = np.asarray(way, float); d = d / np.linalg.norm(d)
    for i in range(n - 1):
        d = d + np.asarray(bend) / (n - 1) + rng.normal(0, wob, 3); d /= np.linalg.norm(d); p.append(p[-1] + d * L / (n - 1))
    return np.array(p)


def along(p, u):
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]); q = u * s[-1]; i = min(len(p) - 2, max(0, np.searchsorted(s, q) - 1))
    k = (q - s[i]) / max(1e-9, s[i + 1] - s[i]); d = p[i + 1] - p[i]
    return p[i] + d * k, d / (np.linalg.norm(d) + 1e-9)


# ---- how a broadleaved species builds its sprays. All in metres, the spray's foot at (0, 0, 0), growing up the picture (+y), seen from +z
BROAD = {
    # leaf: its shape, size, stalk; gap: metres between leaves; row: how the leaves sit (2: two rows, op: opposite, sp: spiral); nod: how the leaf hangs
    'lime':   dict(leaf='lime', size=(0.055, 0.095), stalk=0.030, gap=0.040, row='2', nod=0.35, twigs=17, twig=0.62, angle=52, flat=0.55, tone=(0.36, 0.66)),
    'birch':  dict(leaf='birch', size=(0.036, 0.058), stalk=0.020, gap=0.026, row='sp', nod=0.75, twigs=15, twig=0.75, angle=34, flat=0.8, tone=(0.44, 0.76)),
    'oak':    dict(leaf='oak', size=(0.075, 0.125), stalk=0.006, gap=0.030, row='sp', nod=0.15, twigs=15, twig=0.55, angle=56, flat=0.7, tone=(0.26, 0.58), bunch=True),
    'aspen':  dict(leaf='aspen', size=(0.038, 0.062), stalk=0.045, gap=0.028, row='sp', nod=0.7, twigs=15, twig=0.58, angle=48, flat=0.9, tone=(0.40, 0.68)),
    'maple':  dict(leaf='maple', size=(0.09, 0.155), stalk=0.07, gap=0.075, row='op', nod=0.45, twigs=13, twig=0.55, angle=50, flat=0.6, tone=(0.34, 0.68)),
    'elm':    dict(leaf='elm', size=(0.065, 0.115), stalk=0.006, gap=0.036, row='2', nod=0.12, twigs=19, twig=0.62, angle=56, flat=0.35, tone=(0.28, 0.56)),
    'ash':    dict(leaf='pinnate', size=(0.20, 0.30), stalk=0.02, gap=0.12, row='op', nod=0.40, twigs=8, twig=0.52, angle=46, flat=0.7, tone=(0.36, 0.64), pairs=5, wide=1.35, seed=9000),
    # the two in bloom (Riga; Martin, 25 Dec 2026, of twenty ideas for it: "16", lilac and chestnut in bloom): full of leaves, their flowers cards of their own (`blooms`).
    # A lilac is grown three times its size (crown.py), so its leaves are three times theirs here
    'chestnut': dict(leaf='palmate', size=(0.24, 0.36), stalk=0.09, gap=0.17, row='op', nod=0.45, twigs=7, twig=0.56, angle=48, flat=0.7, tone=(0.30, 0.62), seed=11000),
    'lilac':  dict(leaf='lilac', size=(0.17, 0.27), stalk=0.05, gap=0.13, row='op', nod=0.35, twigs=8, twig=0.55, angle=44, flat=0.7, tone=(0.32, 0.62), seed=12000),
    'rowan':  dict(leaf='pinnate', size=(0.13, 0.19), stalk=0.02, gap=0.060, row='sp', nod=0.3, twigs=13, twig=0.48, angle=48, flat=0.7, tone=(0.38, 0.68), berries=5),
}


def pinnate(k, at, way, face, L, tone, pairs=6, leaf='leaflet', size=0.30, wide=1.0):
    """Rowan's or a rose's leaf: leaflets in pairs along a rib, one at its end."""
    rng = k.rng; p = path(at, way, L, 5, -0.35 * face + rng.normal(0, 0.1, 3), rng, 0.02)
    k.twig(p, 0.0013, 0.0008, 0.8, 3)
    for i in range(pairs + 1):
        q, d = along(p, 0.22 + 0.78 * i / pairs)
        for sd in ((-1, 1) if i < pairs else (0,)):
            side = np.cross(d, face); w = d * (0.45 if sd else 1) + side * sd * 0.9
            s = L * size * (0.75 + 0.4 * math.sin(math.pi * (0.25 + 0.6 * i / pairs))) * rng.uniform(0.92, 1.08)
            k.leaf(leaf, q, w, face + rng.normal(0, 0.16, 3), s, tone + rng.normal(0, 0.02), rng.uniform(0.9, 1.08), wide=wide)


def palmate(k, at, way, face, L, tone, stalk):
    """A horse chestnut's leaf: five or seven leaflets spread from the end of a long stalk like a hand's fingers, hanging a little from it."""
    rng = k.rng; way = way / (np.linalg.norm(way) + 1e-9); face = face - way * (face @ way); face /= np.linalg.norm(face) + 1e-9; side = np.cross(way, face)
    foot = at + way * stalk; k.twig([at, at + way * stalk * 0.5 + face * stalk * 0.08, foot], 0.0024, 0.0020, 0.8, 3)
    many = 7 if rng.random() < 0.6 else 5
    for i in range(many):
        a = (i - (many - 1) / 2) * (0.62 if many == 7 else 0.74) + rng.normal(0, 0.05); mid = 1 - abs(i - (many - 1) / 2) / ((many - 1) / 2)
        w = way * math.cos(a) + side * math.sin(a) - face * rng.uniform(0.10, 0.42)
        k.leaf('palm', foot, w, face + (way * math.cos(a) + side * math.sin(a)) * 0.25 + rng.normal(0, 0.10, 3), L * (0.56 + 0.44 * mid) * rng.uniform(0.62, 0.70), tone + rng.normal(0, 0.03), rng.uniform(0.88, 1.1), fold=rng.uniform(0.15, 0.4), curl=rng.uniform(0.0, 0.3))


FIRST = ['aspen', 'birch', 'elm', 'lime', 'maple', 'oak', 'rowan']            # (their seeds, whatever kinds come after them)


def broad(name, variant):
    """0 and 1 are full of leaves; 2 and 3 are the branch as it is seen from under a crown: its twigs bare to where the light is, the leaves
    at their outer ends (Martin, 24 Dec 2026: "could there be some which shows more branches under the leaves? To get more texture").
    There the wood is drawn some twice as thick as it is: a pixel of a spray is 4 mm, and a twig of that is gone ten metres away."""
    c = BROAD[name]; k = Kit(c.get('seed') or 1000 * (FIRST.index(name) + 1) + variant); rng = k.rng; airy = variant >= 2
    if 'seed' in c: rng = k.rng = np.random.default_rng(c['seed'] + variant)
    L = [1.86, 1.78, 1.84, 1.72][variant]
    main = path((rng.normal(0, 0.03), 0.0, -0.05), (rng.normal(0, 0.05), 1, 0.1), L, 12, (rng.normal(0, 0.16), 0, -0.25), rng, 0.045)
    k.twig(main, *((0.021, 0.006) if airy else (0.011, 0.003)), 0.40)
    twigs = []
    n = c['twigs'] if not airy else round(c['twigs'] * 0.72)
    for i in range(n):
        u = (0.20 if airy else 0.06) + (0.78 if airy else 0.92) * (i / (n - 1)) ** 0.9; at, d = along(main, u)
        for sd in ((-1, 1) if c['row'] == 'op' else ((1,) if i % 2 else (-1,))):
            ang = math.radians(c['angle'] + rng.normal(0, 8)) * (1 - 0.45 * u ** 3); side = np.cross(d, [0, 0, 1.0])
            w = d * math.cos(ang) + side * sd * math.sin(ang) + np.array([0, 0, 1]) * rng.normal(0.05, 0.42 * c['flat'])
            T = c['twig'] * (0.45 + 0.75 * math.sin(math.pi * (0.16 + 0.70 * u))) * rng.uniform(0.8, 1.15) * (0.82 if c['row'] == 'op' else 1) * (1.15 if airy else 1)
            p = path(at, w, T, 8, (rng.normal(0, 0.3), 0.25 - 0.5 * (c['nod'] > 0.6), rng.normal(-0.1, 0.3)), rng, 0.05)
            k.twig(p, *((0.0095, 0.0034) if airy else (0.0045, 0.0018)), 0.42); twigs.append((p, T))
            for j in range(int(T / 0.17)):                    # and their own small ones
                q, e = along(p, 0.15 + 0.75 * (j + rng.uniform(0.2, 0.8)) / max(1, int(T / 0.17))); s2 = np.cross(e, [0, 0, 1.0]) * (1 if j % 2 else -1)
                r = path(q, e * 0.75 + s2 * 0.75 + rng.normal(0, 0.3 * c['flat'], 3), T * rng.uniform(0.25, 0.45), 5, (0, 0.1, rng.normal(0, 0.3)), rng, 0.05)
                k.twig(r, *((0.0050, 0.0022) if airy else (0.0022, 0.0012)), 0.45, 3); twigs.append((r, T * 0.35))
    twigs.append((main[9 if airy else 7:], L * 0.4))
    X, lo, hi = 0.70, 0.02, 1.93
    for p, T in twigs:
        ln = np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)); m = max(2, int(ln / c['gap'] * (1.6 if airy else 1)))
        for i in range(m):
            u = 0.10 + 0.90 * (i + 0.5) / m
            if airy and u < (0.55 if T > 0.3 else 0.30) + rng.uniform(0, 0.25): continue
            if c.get('bunch'): u = 1 - (1 - u) ** 1.9 * 0.95                                      # (an oak's leaves crowd at the twig's end)
            at, d = along(p, min(1, u)); end = i == m - 1
            for sd in ((-1, 1) if c['row'] == 'op' and not end else (1 if i % 2 else -1,)):
                side = np.cross(d, [0, 0, 1.0]); side /= np.linalg.norm(side) + 1e-9
                a = rng.uniform(0.75, 1.15) if not end else rng.normal(0, 0.2)
                w = d * math.cos(a) + side * sd * math.sin(a)
                if c['row'] == 'sp': w = w + np.array([0, 0, 1]) * rng.normal(0.0, 0.55)
                # (which way it looks: up the light, which is out of the picture, each its own way off it; a hanging leaf shows its flat side to all sides)
                f = np.array([0, 0.25, 1.0]) + rng.normal(0, 0.34 + 0.42 * c['nod'], 3)
                w = w + np.array([0, -1.0, 0]) * c['nod'] * rng.uniform(0.0, 0.5)
                young = max(0, u - 0.75) * 4 * rng.uniform(0, 1)
                s = rng.uniform(*c['size']) * (1 - 0.35 * young) * (0.8 + 0.3 * math.sin(math.pi * min(1, u)))
                tone = rng.uniform(*c['tone']) + 0.10 * young + rng.normal(0, 0.03)
                if abs(at[0] + w[0] * s * 0.8) > X or not lo < at[1] + w[1] * s * 0.8 < hi: continue
                if c['leaf'] == 'pinnate': pinnate(k, at, w, f, s, tone, c.get('pairs', 6), wide=c.get('wide', 1.0))
                elif c['leaf'] == 'palmate': palmate(k, at, w, f, s, tone, c['stalk'] * rng.uniform(0.7, 1.2))
                else: k.leaf(c['leaf'], at, w, f, s, tone, rng.uniform(0.86, 1.1), stalk=c['stalk'] * rng.uniform(0.7, 1.2))
    for b in range(c.get('berries', 0)):                      # rowan berries, flat bunches at the ends
        p, _ = twigs[rng.integers(0, len(twigs))]; at, d = along(p, 0.97)
        if abs(at[0]) > 0.6 or not 0.15 < at[1] < 1.8: continue
        for _ in range(42):
            q = at + d * 0.03 + np.array([rng.normal(0, 0.030), rng.normal(0, 0.026), 0.05 + rng.normal(0, 0.012)]); k.dot(q, rng.uniform(0.0042, 0.0055), 0.96, rng.uniform(0.75, 1.1))
    return k.done()


BLOOM = ('chestnut', 'lilac')


def blooms(name):
    """The flowers of a kind in bloom, six of them in the fourth cell, three across and two up, each upright in half a metre by one (crown.py sets them at the twigs' ends as
    cards of their own, or they would lie along the boughs): a horse chestnut's candle, some 25 cm of white flowers on short side stalks, each of four or five petals
    with its stamens curving out; a lilac's cone of small four-petalled ones, most of them open. Drawn as big as the cell lets them, told by a tone over 0.9."""
    k = Kit(13000 + BLOOM.index(name)); rng = k.rng
    for n in range(6):
        foot = np.array([(n % 3 - 1) * 0.5, (n // 3) * 1.0 + 0.03, 0.0]); lean = rng.normal(0, 0.05); top = 0.90 * rng.uniform(0.90, 1.0)
        line = path(foot, (lean, 1, rng.normal(0, 0.05)), top, 8, (rng.normal(0, 0.12), 0, 0), rng, 0.02); k.twig(line, 0.013, 0.004, 0.9)
        if name == 'chestnut':
            rows, wide = 17, 0.185
            for i in range(rows):
                u = 0.12 + 0.86 * i / (rows - 1); at, d = along(line, u); r = wide * min(1, 0.55 + 2.2 * (u - 0.12)) * (1 - u) ** 0.62 + 0.012
                m = 6 if u < 0.7 else 4
                for j in range(m):
                    a = i * 2.4 + j / m * TAU + rng.normal(0, 0.2); o = np.array([math.cos(a), 0.30 + rng.normal(0, 0.14), math.sin(a)]); end = at + o * r * rng.uniform(0.75, 1.1)
                    k.twig([at, (at + end) / 2 + (0, 0.008, 0), end], 0.004, 0.003, 0.9, 3)
                    for q in range(2 if r > 0.06 else 1):            # (the flowers along it, the outer one last)
                        c = at + (end - at) * (1 - 0.42 * q) + rng.normal(0, 0.006, 3); f = o * 0.8 + np.array([0, 0.2, 0.45]) + rng.normal(0, 0.3, 3); f /= np.linalg.norm(f); x = np.cross(f, [0.1, 1, 0.2]); x /= np.linalg.norm(x); y = np.cross(f, x)
                        for p in range(5):
                            b = p / 5 * TAU + rng.normal(0, 0.2); w = x * math.cos(b) + y * math.sin(b) + f * 0.45
                            k.leaf('petal', c, w, f, rng.uniform(0.050, 0.068), 0.97, rng.uniform(1.25, 1.75), fold=0.1, curl=0.35)
                        k.dot(c + f * 0.006, 0.009, 0.60, 1.3)
        else:
            rows, wide = 24, 0.20
            for i in range(rows):
                u = 0.08 + 0.91 * i / (rows - 1); at, d = along(line, u); r = wide * min(1, 0.6 + 3.0 * (u - 0.08)) * (1 - u) ** 0.70 * rng.uniform(0.86, 1.1) + 0.014
                m = max(4, int(r * 150))
                for j in range(m):
                    a = i * 2.4 + j / m * TAU + rng.normal(0, 0.25); q = rng.uniform(0.62, 1.06); o = np.array([math.cos(a), 0.22 + rng.normal(0, 0.25), math.sin(a)]); c = at + o * r * q
                    f = o + np.array([0, 0.15, 0.25]) + rng.normal(0, 0.25, 3); f /= np.linalg.norm(f); x = np.cross(f, [0.1, 1, 0.2]); x /= np.linalg.norm(x); y = np.cross(f, x); s = rng.uniform(0.030, 0.040); b0 = rng.uniform(0, 1.5); lit = rng.uniform(1.05, 1.6)
                    if u > 0.9 or rng.random() < 0.10: k.dot(c, 0.010, 0.97, lit * 0.7); continue                 # (still a bud)
                    for p in range(4): k.leaf('petal', c, x * math.cos(b0 + p * TAU / 4) + y * math.sin(b0 + p * TAU / 4) + f * 0.12, f, s, 0.97, lit * rng.uniform(0.92, 1.08), fold=0.25, curl=0.2, wide=1.25)
    return k.done()


def spruce(variant):
    """A spruce's bough: a rib with flat fans of twigs to both sides, the side twigs hanging in the last two, needles all round them."""
    k = Kit(7000 + variant); rng = k.rng; hang = variant >= 2
    L = [1.88, 1.82, 1.74, 1.45][variant]
    main = path((0, 0, 0), (rng.normal(0, 0.03), 1, 0), L, 12, (rng.normal(0, 0.12), 0, 0.15), rng, 0.03)
    k.twig(main, 0.013, 0.004, 0.35); lines = [(main[3:], 1)]
    n = 24
    for i in range(n):
        u = 0.03 + 0.95 * i / (n - 1); at, d = along(main, u)
        for sd in (-1, 1):
            T = 0.66 * (0.40 + 0.72 * math.sin(math.pi * min(1, 0.16 + 0.74 * u))) * rng.uniform(0.70, 1.18); ang = math.radians(rng.normal(57, 8)) * (1 - 0.45 * u ** 3)
            side = np.cross(d, [0, 0, 1.0])
            p = path(at, d * math.cos(ang) + side * sd * math.sin(ang) + np.array([0, 0, rng.normal(0, 0.25)]), T, 7, (0, -0.75 if hang else 0.10, rng.normal(-0.3, 0.25)), rng, 0.04)
            k.twig(p, 0.0045, 0.002, 0.40, 3); lines.append((p, 1))
            m = int(T / 0.062)
            for j in range(m):
                q, e = along(p, 0.10 + 0.86 * (j + 0.5) / m); s2 = np.cross(e, [0, 0, 1.0]) * (1 if j % 2 else -1)
                if hang: s2 = s2 * 0.4 + np.array([0, -0.8, 0])
                r = path(q, e * 0.8 + s2 * 0.65 + np.array([0, 0, rng.normal(-0.05, 0.3)]), T * rng.uniform(0.20, 0.42) * (1.15 - 0.6 * j / m), 4, (0, -0.4 if hang else 0, -0.2), rng, 0.04)
                k.twig(r, 0.0024, 0.0014, 0.42, 3); lines.append((r, 0.92))
    for p, s in lines:
        ln = np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)); m = max(3, int(ln / 0.0036)); u = (np.arange(m) + 0.5) / m
        k.needles(p, m, 0.029 * s, 0.0040, 0.75, 0.30 + 0.26 * np.maximum(0, u - 0.72) / 0.28 + rng.normal(0, 0.03), 1.0, 1.05)
    return k.done()


def pine(variant):
    """A pine's: a crooked bare branch, shoot after shoot turned up at its end, each a brush of long needles."""
    k = Kit(8000 + variant); rng = k.rng
    L = [1.55, 1.5, 1.4, 1.0][variant]
    main = path((0, 0, 0), (rng.normal(0, 0.08), 1, 0), L, 10, (rng.normal(0, 0.2), 0.1, 0.1), rng, 0.08)
    k.twig(main, 0.017, 0.006, 0.50)
    shoots = [main[-4:]]
    for i in range(12):
        u = 0.14 + 0.84 * i / 11; at, d = along(main, u); sd = 1 if i % 2 else -1
        side = np.cross(d, [0, 0, 1.0]); T = 0.62 * (1.10 - 0.55 * u) * rng.uniform(0.8, 1.2)
        p = path(at, d * 0.5 + side * sd * 0.9 + np.array([0, 0, rng.normal(0.1, 0.45)]), T, 7, (0, 0.7, 0.2), rng, 0.07)
        k.twig(p, 0.007, 0.0035, 0.50); shoots.append(p[-4:])
        for j in range(6):
            q, e = along(p, 0.24 + 0.14 * j); s2 = np.cross(e, [0, 0, 1.0]) * (1 if j % 2 else -1)
            r = path(q, e * 0.7 + s2 * 0.75 + np.array([0, 0, rng.normal(0.1, 0.45)]), T * rng.uniform(0.32, 0.56), 5, (0, 0.8, 0.2), rng, 0.06)
            k.twig(r, 0.004, 0.0024, 0.50, 3); shoots.append(r[-4:])
    for p in shoots:
        ln = np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)); m = max(20, int(ln / 0.00115)); u = (np.arange(m) + 0.5) / m
        k.needles(p, m, 0.062, 0.0029, 1.0, 0.36 + 0.24 * u, 1.0, 0.8)
    return k.done()
