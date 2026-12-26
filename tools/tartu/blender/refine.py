"""What a hand-made place's boxes stand for, made finer in Blender before the shade is baked (forge.py asks this for every
piece; Martin, 22 Dec 2026: "use blender to convert these. essentially all of it").

The places are boxes and tubes with a colour, so what each is can be told from its shape, its colour and what it stands on:
a plate on a post is a cap stone, a long plate on a wall its coping, a row of thin uprights a railing, a brown bar a board.
Each gets the shape such a thing has, within a few centimetres of the box, and a kind: the grain the game draws on it
(src/world/forge.js: 'brick', 'plaster', 'stone', 'concrete', 'wood', or none). What a car meets is the game's own.
"""
import numpy as np

UP = np.array([0.0, 1.0, 0.0])


def srgb(c):
    c = np.asarray(c, float)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)


def kind_of(size, col, thin):
    """The grain of a surface by its colour (sRGB 0..1) and size: (along, up, across) in metres."""
    r, g, b = srgb(col)
    hi, lo = max(r, g, b), min(r, g, b)
    if hi < 0.24: return ''                      # (iron and steel stay plain: the metal grain is rivets and rust streaks, wrong on a railing)
    warm, sat = r - b, (hi - lo) / max(hi, 1e-6)
    big = sorted(size)[1] > 0.7
    if r > g >= b - 0.03 and sat > 0.4 and big and thin > 0.09 and size[1] > 0.5: return 'brick'
    if warm > 0.08 and r >= g >= b and sat > 0.16 and thin <= 0.14 and hi < 0.85: return 'wood'
    if sat < 0.13 and thin <= 0.07: return ''
    if sat < 0.16 and hi < 0.86: return 'stone' if thin < 0.6 else 'concrete'
    if big and thin > 0.05: return 'plaster'
    return ''


def solid(points, faces):
    """Flat faces with normals of their own: (P, N) triangles from corner lists wound any way round a convex body."""
    c = np.mean(points, axis=0)
    P, N = [], []
    for f in faces:
        q = [np.asarray(points[i], float) for i in f]
        n = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(n)
        if l < 1e-9: continue
        n /= l
        if n @ (np.mean(q, axis=0) - c) < 0: n = -n; q = q[::-1]
        for i in range(1, len(q) - 1): P += [q[0], q[i], q[i + 1]]; N += [n] * 3
    return np.array(P), np.array(N)


def rings(c, ax, secs):
    """A body of rectangular rings one over the other, [(y, half along, half across)], in a box's own axes; closed ends."""
    pts, faces = [], []
    for y, a, b in secs:
        for sa, sb in ((-1, -1), (1, -1), (1, 1), (-1, 1)): pts.append(c + ax[0] * sa * a + UP * y + ax[2] * sb * b)
    for k in range(len(secs) - 1):
        o = k * 4
        for i in range(4): faces.append([o + i, o + (i + 1) % 4, o + 4 + (i + 1) % 4, o + 4 + i])
    faces += [[0, 1, 2, 3], [len(pts) - 4 + i for i in range(4)]]
    return solid(pts, faces)


def cast(soups, Soup, voxel=0.022, faces=9000):
    """A sculpture of balls and capsules as one cast body: Blender makes one skin of them all and smooths it."""
    import bpy
    P = np.concatenate([s.P[s.T].reshape(-1, 3) for s in soups]); o = P.mean(axis=0)
    me = bpy.data.meshes.new('cast'); me.from_pydata((P - o).tolist(), [], np.arange(len(P)).reshape(-1, 3).tolist())
    ob = bpy.data.objects.new('cast', me); bpy.context.collection.objects.link(ob)
    a = ob.modifiers.new('weld', 'WELD'); a.merge_threshold = 0.0005
    a = ob.modifiers.new('skin', 'REMESH'); a.mode, a.voxel_size = 'VOXEL', voxel
    a = ob.modifiers.new('soft', 'SMOOTH'); a.factor, a.iterations = 0.5, 34
    a = ob.modifiers.new('few', 'DECIMATE'); a.ratio = 1.0
    dg = bpy.context.evaluated_depsgraph_get(); n = len(ob.evaluated_get(dg).data.loop_triangles) or len(ob.evaluated_get(dg).data.polygons) * 2
    a.ratio = min(1.0, faces / max(1, n)); dg = bpy.context.evaluated_depsgraph_get()
    got = ob.evaluated_get(dg).to_mesh(); got.calc_loop_triangles()
    V = np.array([v.co[:] for v in got.vertices]) + o; N = np.array([v.normal[:] for v in got.vertices]); T = np.array([t.vertices[:] for t in got.loop_triangles])
    ob.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    q = Soup(V[T].reshape(-1, 3), N[T].reshape(-1, 3), np.tile(soups[0].C[0], (len(T) * 3, 1)), soups[0].far)
    q.kind = ''
    return q


def tris(P): return np.cross(P[1::3] - P[::3], P[2::3] - P[::3])


GREEN = np.array([0.075, 0.17, 0.065])


def flowers(s, seed, more=1):
    """A lump that stands for flowers (a ball of twenty or eighty faces): blossoms of five petals over a dark green heart, a
    leaf between them. A green lump: leaves alone."""
    r = np.random.default_rng(seed)
    lo, hi = s.P.min(axis=0), s.P.max(axis=0); c, h = (lo + hi) / 2, (hi - lo) / 2; col = s.C.mean(axis=0)
    leafy = col[1] > col[0] * 1.15 and col[1] > col[2] * 1.15
    P, C = [], []
    # the heart: a dark body of eight faces
    ax = np.array([[1, 0, 0], [0, 0, 1], [-1, 0, 0], [0, 0, -1]], float)
    q = np.array([v for i in range(4) for g in (1, -1) for v in (ax[i], ax[(i + 1) % 4], UP * g)]) * h * 0.86 + c
    P.append(q); C.append(np.tile(col * 0.55 if leafy else GREEN * 0.8, (len(q), 1)))
    size, n = float(h.mean()), (9 if h.mean() < 0.22 else 16) if leafy else 5 if h.mean() < 0.22 else 8
    n *= more; size /= more ** 0.4             # (a big basket: more and smaller ones)
    for k in range(n):
        y = 1 - 2 * (k + 0.5) / n; a = k * 2.39996 + r.random() * 0.5; d = np.array([np.cos(a) * (1 - y * y) ** 0.5, y, np.sin(a) * (1 - y * y) ** 0.5])
        if d[1] < -0.75: continue
        at = c + d * h * 0.8; u = np.cross(d, UP if abs(d[1]) < 0.9 else [1.0, 0, 0]); u /= np.linalg.norm(u); v = np.cross(u, d)
        if not leafy:
            m = 5; w = size * (0.56 + 0.14 * r.random()); turn = r.random() * 6
            rim = [at + d * (0.12 + 0.1 * (i & 1)) * size + (u * np.cos(turn + i * np.pi / m) + v * np.sin(turn + i * np.pi / m)) * w * (1.0 if i & 1 else 0.62) for i in range(2 * m)]
            mid = at + d * 0.26 * size; tone = col * (0.98 + 0.34 * r.random()); eye = tone * 0.5 + np.array([0.45, 0.32, 0.06]) * 0.5
            for i in range(2 * m):
                P.append(np.array([mid, rim[i], rim[(i + 1) % (2 * m)]])); C.append(np.array([eye, tone, tone]))
        # a leaf, folded along its rib
        for j in range(1):
            a = r.random() * 6.28; e = u * np.cos(a) + v * np.sin(a); f = np.cross(d, e); L = size * (0.75 + 0.35 * r.random()); base = at + e * size * 0.15; tip = base + e * L * 0.8 + d * L * (0.25 + 0.3 * r.random()); midp = (base + tip) / 2 + d * L * 0.12
            tone = (col if leafy else GREEN * 1.5) * (0.8 + 0.5 * r.random())
            for sgn in (1, -1):
                side = midp + f * sgn * L * 0.24 + d * L * 0.08
                P.append(np.array([base, side, tip] if sgn > 0 else [base, tip, side])); C.append(np.tile(tone, (3, 1)))
    P, C = np.concatenate(P), np.concatenate(C)
    # every face looks away from the lump's middle
    n = tris(P); out = ((P[::3] + P[1::3] + P[2::3]) / 3 - c); turn = np.nonzero((n * out).sum(axis=1) < 0)[0]
    P = P.reshape(-1, 3, 3); P[turn] = P[turn][:, ::-1]; C = C.reshape(-1, 3, 3); C[turn] = C[turn][:, ::-1]; P, C = P.reshape(-1, 3), C.reshape(-1, 3)
    N = (P - c) / h; N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
    return P, N, C


def boughs(s, seed):
    """A tier of the square's Christmas tree (an open cone): a ring of drooping spruce boughs, each a fan of side twigs."""
    r = np.random.default_rng(seed); col = s.C.mean(axis=0)
    top, foot = s.P[:, 1].max(), s.P[:, 1].min(); at = s.P[s.P[:, 1] < foot + 0.01].mean(axis=0); R = float(np.hypot(*(s.P[:, [0, 2]] - at[[0, 2]]).T).max()); H = top - foot
    P, C = [], []
    # the dark inside, so nothing shows through
    inner = (s.P[s.T].reshape(-1, 3) - [at[0], top, at[2]]) * [0.72, 0.9, 0.72] + [at[0], top, at[2]]
    P.append(inner); C.append(np.tile(col * 0.45, (len(inner), 1)))
    for lay, (share, y0, reach) in enumerate(((1.0, 0.0, 1.0), (0.62, 0.34, 0.7))):
        n = max(9, int(R * 7 * share))
        for k in range(n):
            a = (k + 0.5 * lay + r.random() * 0.5) / n * 2 * np.pi; o = np.array([np.cos(a), 0, np.sin(a)]); f = np.array([-o[2], 0, o[0]])
            L = R * reach * (0.88 + 0.2 * r.random()); root = np.array([at[0], foot + H * (y0 + 0.42) + r.random() * 0.06 * H, at[2]]) + o * L * 0.25
            tip = np.array([at[0], foot + H * y0 - 0.02 * H + r.random() * 0.08 * H, at[2]]) + o * L; way = lambda t: root + (tip - root) * t + UP * 0.1 * H * np.sin(np.pi * t) + UP * (0.06 * H * max(0, t - 0.75) * 4)
            tone = col * (0.95 + 0.55 * r.random()); m = 5 if R > 1.2 else 4; W = L * 0.2 + 0.12
            for i in range(m):
                t0, t1 = i / m, (i + 1) / m; p, q = way(t0), way(t1); w = W * (1 - t0) ** 0.7 * (0.85 + 0.3 * r.random())
                for g in (1, -1):
                    twig = q * 0.55 + p * 0.45 + o * w * 0.35 + f * g * w - UP * w * 0.32
                    P.append(np.array([p, twig, q])); C.append(np.array([tone * 0.7, tone * 1.25, tone * 0.7]))
    P, C = np.concatenate(P), np.concatenate(C); k = len(inner)
    n = tris(P); turn = np.nonzero(n[:, 1] < 0)[0]; turn = turn[turn >= k // 3]
    P = P.reshape(-1, 3, 3); P[turn] = P[turn][:, ::-1]; C = C.reshape(-1, 3, 3); C[turn] = C[turn][:, ::-1]
    # seen from under too
    P, C = np.concatenate([P, P[k // 3:, ::-1]]).reshape(-1, 3), np.concatenate([C, C[k // 3:, ::-1]]).reshape(-1, 3)
    out = P - [at[0], foot, at[2]]; out[:, 1] = 0; out /= np.maximum(1e-9, np.linalg.norm(out, axis=1))[:, None]
    N = out * 0.6 + UP * 0.45; N /= np.maximum(1e-9, np.linalg.norm(N, axis=1))[:, None]
    return P, N, C


def lump(s):
    """What a round lump of a few faces is: 'flowers', 'boughs' (an open green cone), or None."""
    n, e = len(s.tree), np.ptp(s.P, axis=0)
    r, g, b = s.C.mean(axis=0); sat = (max(r, g, b) - min(r, g, b)) / max(1e-6, max(r, g, b))
    if n in (20, 80) and e.max() < 1.0 and e.max() / max(1e-6, e.min()) < 2.2 and sat > 0.3 and np.ptp(s.C, axis=0).max() < 0.01:
        c = (s.P.min(axis=0) + s.P.max(axis=0)) / 2; d = np.linalg.norm((s.P - c) / (e / 2), axis=1)
        if d.min() > 0.8 and d.max() < 1.25: return 'flowers'
    if n in (14, 28) and g > r and g > b and e[1] > 1 and e[0] > 0.6 and abs(e[0] - e[2]) < 0.1 * e[0]:
        top = s.P[s.P[:, 1] > s.P[:, 1].max() - 0.01]
        if np.ptp(top[:, [0, 2]], axis=0).max() < 0.02: return 'boughs'
    return None


def linear(hexed):
    c = np.array([hexed >> 16 & 255, hexed >> 8 & 255, hexed & 255]) / 255.0
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def same(col, *hexes): return any(np.abs(srgb(col) - srgb(linear(q))).max() < 0.012 for q in hexes)


def drawn_out(c, ax, u, v, a, sec, round_=True):
    """A section [(across, up, normal across, normal up)] drawn out a metres each way along axis u: smooth where the section's
    normals are, its two ends closed. Corners run round the section one way."""
    A, B = ax[u], ax[v]; P, N = [], []; n = len(sec)
    at = lambda g, q: c + A * g * a + B * q[0] + UP * q[1]
    nor = lambda q: (B * q[2] + UP * q[3]) / max(1e-9, np.hypot(q[2], q[3]))
    for i in range(n):
        p, q = sec[i], sec[(i + 1) % n]
        if abs(p[0] - q[0]) + abs(p[1] - q[1]) < 1e-6: continue
        quad = [at(-1, p), at(1, p), at(1, q), at(-1, q)]; ns = [nor(p), nor(p), nor(q), nor(q)]
        f = np.cross(quad[1] - quad[0], quad[2] - quad[0]); o = (0, 1, 2, 0, 2, 3) if f @ (ns[0] + ns[2]) > 0 else (0, 2, 1, 0, 3, 2)
        P += [quad[k] for k in o]; N += [ns[k] for k in o]
    m = c + UP * np.mean([q[1] for q in sec])
    for g in (-1, 1):
        for i in range(n):
            t = [m + A * g * a, at(g, sec[i]), at(g, sec[(i + 1) % n])]; f = np.cross(t[1] - t[0], t[2] - t[0])
            if np.linalg.norm(f) < 1e-9: continue
            if f @ (A * g) < 0: t = [t[0], t[2], t[1]]
            P += t; N += [A * g] * 3
    return np.array(P), np.array(N)


def w_section(low, high, b=0.058, dip=0.03):
    """A steel guard rail's W seen from its end, on both faces: two ridges and the valley between them."""
    mid, r = (low + high) / 2, (high - low) / 2; k = np.linspace(-1, 1, 13); y = mid + r * k
    d = dip + (b - dip) * np.clip(np.sin(np.abs(k) * np.pi / 1.06) ** 0.8, 0, 1); g = np.gradient(d, y)
    one = [(d[i], y[i], 1.0, -g[i]) for i in range(13)]
    return one + [(-x, h, -m, q) for x, h, m, q in one[::-1]]


def made(Soup, P, N, col, far, kind=''):
    q = Soup(P, N, np.tile(col, (len(P), 1)), far); q.kind = kind
    return q


def roadside(s, Soup):
    """What stands along the Pirita-Kose lap, told by its own colours and size (handbuilt.js guardrail, pirita.js, race2005.js):
    the pieces it becomes, or None where the box is something else."""
    w, h, d = s.h * 2; u, v = (0, 2) if w >= d else (2, 0); a, b = s.h[u], s.h[v]; near = lambda x, y, e=0.006: abs(x - y) < e
    if near(h, 0.15) and near(2 * b, 0.06) and same(s.col, 0xc4c8ce):              # the W-beam, both halves of it in one
        return [made(Soup, *drawn_out(s.c, s.ax, u, v, a + 0.02, w_section(-0.08, 0.23)), s.col, s.far)]
    if near(h, 0.15) and near(2 * b, 0.07) and same(s.col, 0xb4b8be): return []
    if near(h, 0.34) and near(2 * b, 0.07) and same(s.col, 0x18171b, 0xeeedea):    # the race years' beam in black and white
        return [made(Soup, *drawn_out(s.c, s.ax, u, v, a + 0.002, w_section(-0.17, 0.17, 0.062)), s.col, s.far)]
    if near(h, 0.8) and near(w, 0.12) and near(d, 0.1) and same(s.col, 0x8d9096, 0xe4e3e0):      # its post, a rolled channel
        out = []
        for o, x, z in ((-0.045, 0.006, 0.05), (0.0, 0.045, 0.004), (0.045, 0.006, 0.05)):
            c = s.c + s.ax[0] * o; P, N = rings(c, s.ax, [(-s.h[1] - 0.1, x, z), (s.h[1], x, z)]); out.append(made(Soup, P, N, s.col, s.far))
        return out
    if near(h, 0.62) and near(2 * a, 1.8) and near(2 * b, 0.42) and same(s.col, 0xeeeeea):       # a plastic barrier with its broad foot
        half = [(0.0, -0.31), (0.29, -0.31), (0.31, -0.28), (0.31, -0.13), (0.29, -0.1), (0.205, 0.03), (0.165, 0.27), (0.145, 0.305), (0.0, 0.312)]
        sec = [(x, y) for x, y in half[1:-1]] + [(-x, y) for x, y in half[1:-1][::-1]]; n = len(sec); full = []
        for i, (x, y) in enumerate(sec):
            p, q = sec[i - 1], sec[(i + 1) % n]; t = (q[0] - p[0], q[1] - p[1]); full.append((x, y, t[1], -t[0]))
        out = [made(Soup, *drawn_out(s.c, s.ax, u, v, a - 0.012, full), s.col, s.far)]
        for g in (-0.45, 0.45):                                                       # where a fork lifts it, right through the foot
            for e in (-1, 1):
                P, N = rings(s.c + s.ax[u] * g + s.ax[v] * e * 0.309, s.ax if u == 0 else s.ax[[2, 1, 0]], [(-0.305, 0.13, 0.003), (-0.2, 0.13, 0.003)])
                out.append(made(Soup, P, N, s.col * 0.12, s.far))
        return out
    if near(h, 0.2) and near(2 * b, 0.62) and same(s.col, 0xe2e2de): return []
    if near(h, 0.22) and near(d, 0.22) and near(w, 0.04) and same(s.col, 0x3a1416, 0x3a2a12, 0x3cff7a):      # a signal's round lens under its hood
        ring = [np.array([np.cos(t), np.sin(t)]) for t in np.linspace(0, 2 * np.pi, 15)[:-1]]; P, N, Q, M = [], [], [], []
        for g in (-1, 1):
            m = s.c + s.ax[0] * g * 0.028
            for i in range(14):
                p, q = ring[i], ring[(i + 1) % 14]; r = [s.c + s.ax[0] * g * 0.012 + s.ax[2] * x[0] * 0.1 + UP * x[1] * 0.1 for x in (p, q)]; t = [m, *r]
                if np.cross(t[1] - t[0], t[2] - t[0]) @ (s.ax[0] * g) < 0: t = [t[0], t[2], t[1]]
                P += t; N += [s.ax[0] * g] * 3
        for i in range(0, 7):                                                          # the hood over it, towards the cars (both ways: thin sheet)
            p, q = ring[i], ring[i + 1]; r = [s.c + s.ax[0] * k + s.ax[2] * x[0] * 0.115 + UP * x[1] * 0.115 for k, x in ((-0.17, p), (0.0, p), (0.0, q), (-0.17, q))]
            f = np.cross(r[1] - r[0], r[2] - r[0]); f = f / np.linalg.norm(f)
            for o, m in (((0, 1, 2, 0, 2, 3), f), ((0, 2, 1, 0, 3, 2), -f)): Q += [r[k] for k in o]; M += [m] * 6
        return [made(Soup, np.array(P), np.array(N), s.col, s.far), made(Soup, np.array(Q), np.array(M), linear(0x1c1d20), s.far)]
    return None


def refine(shapes, Box, Soup, name):
    if name.startswith('isapoeg'):              # ("Isa ja poeg", the bronze where Küüni turns into Vallikraavi)
        body = [s for s in shapes if isinstance(s, Soup)]
        for s in shapes: s.kind = ''
        return [s for s in shapes if not isinstance(s, Soup)] + [cast(body, Soup)]
    boxes = [s for s in shapes if isinstance(s, Box) and s.ax[1][1] > 0.99]
    # what each box stands on: another's top within 6 cm under its own foot, under its middle
    C = np.array([s.c for s in boxes]).reshape(-1, 3); H = np.array([s.h for s in boxes]).reshape(-1, 3)
    out = []
    for s in shapes:
        s.kind = getattr(s, 'kind', '')
        what = lump(s) if not isinstance(s, Box) and len(s.P) and s.far < (90 if len(s.tree) in (14, 28) else 26) else None
        if what:
            P, N, C = (flowers if what == 'flowers' else boughs)(s, len(out))
            q = Soup(P, N, C, s.far); q.kind, q.lift = '', 0.6 if what == 'flowers' else 0.45; out.append(q); continue      # (petals and needles let light through: less shade)
        if not isinstance(s, Box) or s.ax[1][1] < 0.99:
            if not isinstance(s, Box) and len(s.P): s.kind = kind_of(np.ptp(s.P, axis=0), s.C[0], float(np.ptp(s.P, axis=0).min()))
            out.append(s); continue
        along = roadside(s, Soup) if name.startswith('tln-') else None
        if along is not None: out += along; continue
        w, h, d = s.h * 2
        thin, long_, wide = min(w, h, d), max(w, d), min(w, d)
        s.kind = kind_of((long_, h, wide), s.col, thin)
        near = np.nonzero((np.abs(C[:, 0] - s.c[0]) < 3) & (np.abs(C[:, 2] - s.c[2]) < 3))[0]
        rel = (s.c - C[near])
        lx = np.abs(np.einsum('ij,ij->i', rel, np.array([boxes[i].ax[0] for i in near]).reshape(-1, 3))); lz = np.abs(np.einsum('ij,ij->i', rel, np.array([boxes[i].ax[2] for i in near]).reshape(-1, 3)))
        inside = (lx < H[near, 0] + 0.01) & (lz < H[near, 2] + 0.01) & (H[near, 1] > s.h[1])
        under = inside & (np.abs(C[near, 1] + H[near, 1] - (s.c[1] - s.h[1])) < 0.12)
        above = (lx < H[near, 0]) & (lz < H[near, 2]) & (C[near, 1] - H[near, 1] > s.c[1]) & (C[near, 1] - H[near, 1] - (s.c[1] + s.h[1]) < 0.08)
        crossed = (lx < H[near, 0] + 0.02) & (lz < H[near, 2] + 0.02) & (np.abs(C[near, 1] - (s.c[1] + s.h[1])) < H[near, 1] + 0.03) & (H[near, 1] < s.h[1]) 
        far = s.far
        if far < 26 and 0.035 < h < 0.17 and 0.2 < wide and long_ < 1.0 and long_ / wide < 1.7 and under.any():
            # a cap stone: a slab with a drip edge, its top a low pyramid
            a, b, y = s.h[0], s.h[2], s.h[1]; e = min(0.02, h * 0.25)
            P, N = rings(s.c, s.ax, [(-y, a - 0.015, b - 0.015), (-y + e, a, b), (y - e, a, b), (y, a - e, b - e), (y + min(0.07, wide * 0.14), 0.02, 0.02)])
            q = Soup(P, N, np.tile(s.col, (len(P), 1)), far); q.kind = s.kind or 'stone'; out.append(q); continue
        if far < 26 and 0.035 < h < 0.17 and 0.12 < wide < 0.75 and long_ / wide > 2 and under.any():
            # a wall's coping: two slopes to a ridge, a joint to its neighbour
            u, v = (0, 2) if w >= d else (2, 0)
            a, b, y = s.h[u] - 0.004, s.h[v], s.h[1]; e = min(0.018, h * 0.25); r = y + min(0.045, wide * 0.1)
            A, B = s.ax[u], s.ax[v]
            sec = [(-b + 0.012, -y), (-b, -y + e), (-b, y - e * 0.5), (0, r), (b, y - e * 0.5), (b, -y + e), (b - 0.012, -y)]
            pts = [s.c + A * g * a + B * q + UP * t for g in (-1, 1) for q, t in sec]; n = len(sec)
            P, N = solid(pts, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n)), list(range(n, 2 * n))])
            q = Soup(P, N, np.tile(s.col, (len(P), 1)), far); q.kind = s.kind or 'stone'; out.append(q); continue
        free = not above.any() and not crossed.any()
        if far < 18 and h > 0.5 and h / long_ > 6 and long_ <= 0.055 and free:
            # an upright of a railing: a point on it
            out.append(s); a, b = s.h[0], s.h[2]; k = 0.35
            P, N = rings(s.c + UP * s.h[1], s.ax, [(-0.002, a * 1.0, b * 1.0), (0.02, a * 1.5, b * 1.5), (0.075, a * 0.15, b * 0.15)])
            q = Soup(P, N, np.tile(s.col, (len(P), 1)), far); q.kind = s.kind; out.append(q); continue
        rails = (lx < H[near, 0] + 0.02) & (lz < H[near, 2] + 0.09) & (H[near, 1] < 0.08) & (H[near][:, [0, 2]].max(axis=1) > 0.4) & (np.abs(C[near, 1] - s.c[1]) < s.h[1]) if len(near) else inside
        if far < 20 and 0.5 < h < 2.4 and wide <= 0.045 and 0.05 < long_ <= 0.16 and free and rails.sum() >= 2:
            # a picket on its rails: its top cut to a point
            u, v = (0, 2) if w >= d else (2, 0)
            a, b, y = s.h[u], s.h[v], s.h[1]; e = min(0.05, a * 0.8)
            sec = [(-a, -y), (a, -y), (a, y - e), (0, y), (-a, y - e)]; n = len(sec)
            pts = [s.c + s.ax[u] * q + UP * t + s.ax[v] * g * b for g in (-1, 1) for q, t in sec]
            P, N = solid(pts, [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)] + [list(range(n)), list(range(n, 2 * n))])
            q = Soup(P, N, np.tile(s.col, (len(P), 1)), far); q.kind = s.kind; out.append(q); continue
        if far < 22 and s.kind == 'wood' and h > 0.6 and 0.06 <= long_ <= 0.2 and long_ / wide < 1.5 and free:
            # a wooden post: its top cut to a low point against the rain
            a, b, y = s.h[0], s.h[2], s.h[1]; e = 0.012
            P, N = rings(s.c, s.ax, [(-y, a, b), (y - 0.01, a, b), (y + 0.03, a * 0.25, b * 0.25)])
            q = Soup(P, N, np.tile(s.col, (len(P), 1)), far); q.kind = 'wood'; out.append(q); continue
        out.append(s)
    return out
