"""The bark of the very old trees (Martin, 26 Dec 2026, with a photograph of such a bark, close by: "some inspiration for a few perhaps larger and older trees?"), made in
Blender: deep furrows between long plates that meet and part, broad flat ones among them, and what a hundred wet autumns have put on it, each thing a shape of its own: crusts of pale
grey grains, sage-green lichens in lobes with their rims lifted, cushions of moss shoot by shoot. 1.15 m round and 2.3 m up, met at its own edges both ways.
  /tmp/bv/bin/python tools/trees/oldbark.py [--draft]
-> public/data/trees/old-bark.bin and -s.bin (half as fine): four grey pictures, two and two for a texture of two channels, as a kind's own (build.py, src/trees/trees.worker.js):
  a  how high it stands (0 the bottom of the deepest furrow, 1 the top of a moss cushion: DEEP metres), how bright it is of its own stuff's (its own shade in it)
  b  lichen (0.5 none, above it the grey crust, under it the green lobes; how far from it: which come first as a stem has more of them), moss (the same, from 0)
src/trees/skin.js colours it, says how much of each a spot of a stem has, and follows the eye's way down into the furrows."""
import sys, os, json, struct, io, math
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.spatial import cKDTree
import bpy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import light

WIDE, HIGH, DEEP = 1.15, 2.30, 0.060                             # metres
W, H = 512, 1024                                                 # the picture's
GX, GY = 1024, 2048                                              # the plain bark's own grid
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/trees'); TAU = 2 * math.pi
rng = np.random.default_rng(1926)


def noise(lx, ly, seed):
    """Even noise with features of lx by ly metres, without a seam."""
    r = np.random.default_rng(seed); f = np.fft.rfft2(r.normal(size=(GY, GX))); ky = np.fft.fftfreq(GY)[:, None] * GY / HIGH * ly; kx = np.fft.rfftfreq(GX)[None] * GX / WIDE * lx
    k = np.sqrt(kx * kx + ky * ky); n = np.fft.irfft2(f * np.exp(-(k * 1.1) ** 2) * (1 - np.exp(-(k * 3) ** 2)), s=(GY, GX)); return n / n.std()


def plates(wide, high, bend, seed):
    """Long cells side by side, higher than wide: how far each spot is from the crack beside it (m, across), a number for that crack, the cell it is in and a number for that."""
    r = np.random.default_rng(seed); n = int(WIDE * HIGH / (wide * high)); q = np.array([1.0, wide / high]); p = np.stack([r.uniform(0, WIDE, n), r.uniform(0, HIGH, n)], 1); round_ = lambda p: np.vstack([p + (a * WIDE, b * HIGH) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    for _ in range(6):                                           # (evened a little, or some would be slivers)
        P = round_(p); d, i = cKDTree(P * q).query(p * q, k=4); v = (p[:, None] - P[i[:, 1:]]) * q; p = (p + (v / (d[:, 1:, None] ** 2 + 1e-9)).mean(1) * (wide * 0.16) ** 2 / q) % (WIDE, HIGH)
    y, x = np.mgrid[0:GY, 0:GX]; at = np.stack([x / GX * WIDE + bend[0], y / GY * HIGH + bend[1]], -1).reshape(-1, 2); d, i = cKDTree(round_(p) * q).query(at * q, k=2, workers=-1); i = i % n; a, b = i.min(1), i.max(1)
    h = np.sin(a * 127.1 + b * 311.7) * 43758.5453; f = lambda z: z.reshape(GY, GX); return f((d[:, 1] - d[:, 0]) / 2), f(h - np.floor(h)), f(i[:, 0]), r.uniform(0, 1, n)


def bark():
    """The plain bark: heights (m), how bright its stuff is (0..1), how furrowed it is there (0..1)."""
    bend = (noise(0.11, 0.42, 3) * 0.0085 + noise(0.03, 0.10, 4) * 0.0022 + noise(0.008, 0.016, 7) * 0.0006, noise(0.12, 0.2, 5) * 0.02)
    e, pair, cell, own = plates(0.041, 0.50, bend, 11); col = noise(0.34, 1.9, 23); deep = np.clip(0.66 + 0.46 * col, 0.14, 1.0)     # (long stretches where it is furrowed deep, others where broad plates have grown together)
    e2, pair2, _, _ = plates(0.017, 0.085, (bend[0] * 1.3 + noise(0.014, 0.03, 6) * 0.0016, bend[1]), 13)
    # (a furrow is steep at its lip and round at its bottom; which are deep and which hardly a line is each crack's own, deeper where the bark is furrowed)
    strong = np.clip((pair - 0.40 + 0.72 * deep) * 1.35, 0.04, 1.0); wide = 0.0019 + 0.0072 * strong * deep; cut = np.exp(-(e / wide) ** 1.7)
    h = 0.036 - 0.034 * cut * strong * (0.30 + 0.70 * deep)
    h += 0.0060 * deep * (np.clip(e / 0.018, 0, 1) ** 0.6 - 1) + 0.0075 * (own[cell] - 0.5) * deep                                   # (a plate is a little round, and no two are as thick)
    h -= 0.0062 * np.exp(-(e2 / 0.0014) ** 1.4) * np.clip(pair2 * 1.7 - 0.55, 0, 1) * (0.35 + 0.65 * deep)                            # the fine cracks across and along the plates
    flake = noise(0.007, 0.013, 31); h += 0.0011 * flake + 0.0008 * noise(0.0032, 0.0048, 32) + 0.0018 * noise(0.05, 0.12, 33)
    h -= 0.0020 * np.clip(noise(0.012, 0.026, 34) - 0.8, 0, 1)                                                                       # where a scale has come off
    floor = np.clip((h - 0.004) / 0.030, 0, 1)
    tone = np.clip(0.08 + 0.46 * floor ** 1.3 + 0.065 * flake + 0.05 * noise(0.0035, 0.005, 36) + 0.075 * noise(0.10, 0.25, 35) + 0.14 * (own[cell] - 0.5), 0.02, 1)
    return np.maximum(h, 0.0005), tone, deep


def rosette(r, turn, g):
    """A lichen of lobes round a middle, r m wide each way: its rim torn into lobes and lifted, wrinkled between them."""
    n = int(g.integers(7, 12)); k = n * 5; a = np.arange(k) / k * TAU; lobe = 0.72 + 0.28 * np.abs(np.sin(a * n / 2 + g.uniform(0, 6))) ** 0.6 + g.normal(0, 0.07, k); V, T = [np.array([[0, 0, 0.0016]])], [0.34]; F = []
    rings = ((0.30, 0.0016), (0.62, 0.0011), (0.86, 0.0024), (1.0, 0.0042))
    for j, (q, z) in enumerate(rings):
        rr = r * q * (1 + (lobe - 1) * q * q); V.append(np.stack([np.cos(a + turn) * rr, np.sin(a + turn) * rr, z * (0.5 + r / 0.03) + g.normal(0, 0.0005, k) + 0.0010 * np.cos(a * n) * q], 1)); T += list(np.clip(0.34 + 0.44 * q ** 2 + g.normal(0, 0.06, k), 0, 1))
        for i in range(k):
            i2 = (i + 1) % k; b = 1 + j * k
            F += [(0, b + i, b + i2)] if j == 0 else [(b - k + i, b + i, b + i2), (b - k + i, b + i2, b - k + i2)]
    return np.vstack(V), np.array(F), np.array(T)


def grains(n, g):
    """Grains of the crust, all at once: low lumps with a flat foot, some of them drawn out. -> corners (n, k, 3), tones (n, k), one's triangles"""
    k = 6; a = np.arange(k) / k * TAU + g.uniform(0, 1, (n, 1)); r = np.clip(g.gamma(3.4, 0.00074, (n, 1)), 0.0008, 0.0062); q = r * (1 + g.normal(0, 0.24, (n, k))); z = r * g.uniform(0.35, 0.85, (n, 1)); lay = lambda f, h: np.stack([np.cos(a) * q * f, np.sin(a) * q * f, np.broadcast_to(h, q.shape)], -1)
    V = np.concatenate([lay(1, -0.0004), lay(0.66, z * 0.8), np.concatenate([z * 0, z * 0, z], 1)[:, None]], 1); F = []
    for i in range(k): j = (i + 1) % k; F += [(i, j, k + i), (j, k + j, k + i), (k + i, k + j, 2 * k)]
    return V, np.concatenate([np.full((n, k), 0.34), np.full((n, k), 0.66), np.full((n, 1), 0.84)], 1) + g.normal(0, 0.09, (n, 1)), np.array(F)


def lobes(n, g):
    """The small lobes a green lichen's carpet is of, all at once: leaves of 3 to 9 mm, notched, their rims lifted, lying over one another."""
    k = 9; a = np.arange(k) / k * TAU + g.uniform(0, 1, (n, 1)); r = np.clip(g.gamma(4.0, 0.00115, (n, 1)), 0.0018, 0.0095); q = r * (0.80 + 0.30 * np.abs(np.sin(a * 1.5 + g.uniform(0, 6, (n, 1)))) + g.normal(0, 0.10, (n, k))); lean = g.normal(0, 0.28, (n, 2, 1))
    lay = lambda f, h: (lambda x, y: np.stack([x, y, h + x * lean[:, 0] + y * lean[:, 1]], -1))(np.cos(a) * q * f, np.sin(a) * q * f)
    V = np.concatenate([lay(1, 0.0012 + r * g.uniform(0.10, 0.42, (n, k))), lay(0.6, np.full((n, k), 0.0012)), np.concatenate([r * 0, r * 0, r * 0 + 0.0006], 1)[:, None]], 1); F = []
    for i in range(k): j = (i + 1) % k; F += [(i, j, k + i), (j, k + j, k + i), (k + i, k + j, 2 * k)]
    return V, np.concatenate([0.72 + g.normal(0, 0.08, (n, k)), np.full((n, k), 0.50), np.full((n, 1), 0.36)], 1) + g.normal(0, 0.07, (n, 1)), np.array(F)


def cushion(r, g):
    """A cushion of moss: a dome of short shoots, each three leaves, pale at their tips."""
    n = int(np.clip(560 * (r / 0.02) ** 1.6, 90, 900)); i = np.arange(n) + 0.5; z = 1 - i / n * 0.98; a = i * 2.39996 + g.normal(0, 0.1, n); s = np.sqrt(1 - z * z); d = np.stack([np.cos(a) * s, np.sin(a) * s, z], 1); d += g.normal(0, 0.10, d.shape); d /= np.linalg.norm(d, axis=1)[:, None]
    lump = 1 + 0.16 * np.sin(d @ g.normal(0, 3.0, 3) + g.uniform(0, 6)) + 0.10 * np.sin(d @ g.normal(0, 6.0, 3)); base = d * (1, 1, 0.70) * (r * lump)[:, None]; L = (0.0030 + 0.0030 * g.random(n)) * (0.6 + r / 0.03); V, F, T = [], [], []
    for t in range(3):
        side = np.cross(d, g.normal(size=(n, 3))); side /= np.linalg.norm(side, axis=1)[:, None]; w = side * 0.00085; tip = base + (d + side[:, [1, 2, 0]] * 0.45) * L[:, None]
        b = sum(len(v) for v in V); V.append(np.stack([base - d * 0.002 - w, base - d * 0.002 + w, tip], 1).reshape(-1, 3)); F.append(np.arange(n * 3).reshape(-1, 3) + b); q = np.clip(g.normal(0.62, 0.14, n), 0.2, 1); T.append(np.stack([q * 0.25, q * 0.25, q], 1).ravel())
    # (and the dark body the shoots stand in)
    k = 14; a = np.arange(k) / k * TAU; b = sum(len(v) for v in V); body = [np.stack([np.cos(a) * r * math.cos(e), np.sin(a) * r * math.cos(e), a * 0 + 0.78 * r * math.sin(e)], 1) for e in (-0.1, 0.45, 0.95)] + [np.array([[0, 0, 0.78 * r]])]
    V += body; T.append(np.full(3 * k + 1, 0.10)); f = []
    for j in range(2):
        for i in range(k): i2 = (i + 1) % k; f += [(b + j * k + i, b + j * k + i2, b + (j + 1) * k + i), (b + j * k + i2, b + (j + 1) * k + i2, b + (j + 1) * k + i)]
    for i in range(k): f.append((b + 2 * k + i, b + 2 * k + (i + 1) % k, b + 3 * k))
    F.append(np.array(f)); return np.vstack(V), np.vstack(F), np.concatenate(T)


def grown(h, deep, thin):
    """What has grown on it: lists of corners, triangles, and a corner's (tone, lichen as it is kept, moss). In the order they come as a stem has more: first where they stand thickest."""
    s = gaussian_filter(h, 3, mode='wrap'); gx = (np.roll(s, -1, 1) - np.roll(s, 1, 1)) * GX / WIDE / 2; gy = (np.roll(s, -1, 0) - np.roll(s, 1, 0)) * GY / HIGH / 2; lift = h - gaussian_filter(h, 22, mode='wrap')
    at = lambda f, x, y: f[(y / HIGH * GY).astype(int) % GY, (x / WIDE * GX).astype(int) % GX]
    flat = lambda f: (lambda q: (q - q.min()) / (q.max() - q.min()))(np.argsort(np.argsort(f.ravel())).reshape(f.shape).astype(float))       # (0 to 1, as much of each)
    crusty, leafy, mossy = flat(noise(0.16, 0.30, 41) + 0.45 * noise(0.04, 0.07, 42)), flat(noise(0.15, 0.24, 43) + 0.5 * noise(0.05, 0.06, 44)), flat(noise(0.13, 0.30, 45) + 0.7 * noise(0.04, 0.06, 46)); V, F, A, nv = [], [], [], 0
    def put(shape, x, y, sink, a, stand=0.75):
        nonlocal nv
        v, f, t = shape; nx, ny = -float(at(gx, np.array(x), np.array(y))) * stand, -float(at(gy, np.array(x), np.array(y))) * stand; n = np.array([nx, ny, 1.0]); n /= np.linalg.norm(n); u = np.array([1.0, 0, -nx]); u /= np.linalg.norm(u); w = np.cross(n, u)
        q = v[:, :1] * u + v[:, 1:2] * w + v[:, 2:] * n
        # (what is thin lies on the ridges and goes down into the cracks with them)
        if sink is not None: q[:, 2] = v[:, 2] * n[2] + np.interp(np.hypot(v[:, 0], v[:, 1]), [0, 1], [1, 1]) * at(s, x + q[:, 0], y + q[:, 1]) - sink
        else: q[:, 2] += float(at(s, np.array(x), np.array(y)))
        q[:, 0] += x; q[:, 1] += y; V.append(q); F.append(f + nv); A.append(np.column_stack([np.clip(t, 0, 1), np.full(len(t), a[0]), np.full(len(t), a[1])])); nv += len(q)
    def many(what, x, y, a, stand=0.8):
        """The same for thousands at once: V (n, k, 3), tones (n, k), one's triangles; a: (n, 2)"""
        nonlocal nv
        v, t, f = what; n, k = t.shape; nx, ny = -at(gx, x, y) * stand, -at(gy, x, y) * stand; N_ = np.stack([nx, ny, np.ones(n)], 1); N_ /= np.linalg.norm(N_, axis=1)[:, None]; u = np.stack([np.ones(n), np.zeros(n), -nx], 1); u /= np.linalg.norm(u, axis=1)[:, None]; w = np.cross(N_, u)
        q = v[..., :1] * u[:, None] + v[..., 1:2] * w[:, None] + v[..., 2:] * N_[:, None]; q[..., 0] += x[:, None]; q[..., 1] += y[:, None]; q[..., 2] += at(s, x, y)[:, None]
        V.append(q.reshape(-1, 3)); F.append((f[None] + np.arange(n)[:, None, None] * k + nv).reshape(-1, 3)); A.append(np.column_stack([np.clip(t, 0, 1).ravel(), np.repeat(a, k, 0)])); nv += n * k
    def spots(n, field, power, up):
        x, y = rng.uniform(0, WIDE, n), rng.uniform(0, HIGH, n); q = at(field, x, y); keep = (rng.random(n) < q ** power) & (at(lift, x, y) + rng.normal(0, 0.002, n) > up); return x[keep], y[keep], q[keep]
    order = lambda q, way: np.stack([0.5 + way * 0.5 * np.clip(0.06 + 0.94 * q + rng.normal(0, 0.05, len(q)), 0.06, 1), 0 * q], 1)
    # the crust: grains by the thousand on the plates' backs; the green carpet: small lobes over one another, further into the furrows; and here and there one large lichen by itself
    x, y, q = spots(int(330000 * thin), crusty, 4.2, -0.003); many(grains(len(x), rng), x, y, order(q, 1)); print('grains', len(x), flush=True)
    x, y, q = spots(int(170000 * thin), leafy, 4.6, -0.007); many(lobes(len(x), rng), x, y, order(q, -1)); print('lobes', len(x), flush=True)
    x, y, q = spots(620, leafy, 2.0, -0.004)
    for i in range(len(x)): put(rosette(float(np.clip(rng.gamma(3.0, 0.0042), 0.005, 0.030)), rng.uniform(0, TAU), rng), x[i], y[i], -0.0012, (0.5 - 0.5 * np.clip(0.10 + 0.90 * q[i] + rng.normal(0, 0.05), 0.06, 1), 0))
    print('rosettes', len(x), flush=True)
    # moss in little colonies: a cushion or two of a thumb's width and small ones round them, most on the edges of the furrows
    x, y, q = spots(260, mossy, 3.0, -0.02); big = []; k = rng.integers(2, 9, len(x)); a = rng.uniform(0, TAU, k.sum()); d = np.abs(rng.normal(0, 0.022, k.sum())); d[np.concatenate([[0], np.cumsum(k)[:-1]])] = 0; head = d == 0
    x, y, q = (np.repeat(x, k) + np.cos(a) * d) % WIDE, (np.repeat(y, k) + np.sin(a) * d * 2.2) % HIGH, np.repeat(q, k)
    for i in np.argsort(-q):
        r = float(np.clip(rng.gamma(3.2, 0.0034 if head[i] else 0.0018) * (0.6 + 0.6 * q[i]), 0.0034, 0.019))
        if any(min(abs(x[i] - a), WIDE - abs(x[i] - a)) < (r + c) * 0.8 and min(abs(y[i] - b), HIGH - abs(y[i] - b)) < (r + c) * 0.8 for a, b, c in big): continue
        big.append((x[i], y[i], r)); put(cushion(r, rng), x[i], y[i], None, (0.5, float(np.clip(0.12 + 0.88 * q[i] + rng.normal(0, 0.05), 0.08, 1))), 0.5)
    print('cushions', len(big), flush=True)
    return np.vstack(V), np.vstack(F), np.vstack(A)


def mesh(name, v, f, a):
    m = bpy.data.meshes.new(name); m.vertices.add(len(v)); m.vertices.foreach_set('co', v.astype(np.float32).ravel()); m.loops.add(len(f) * 3); m.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * 3); m.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); m.update()
    for i, n in enumerate(('tone', 'lichen', 'moss')): m.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a[:, i].astype(np.float32))
    return m


def pictures(h, tone, things, spp, thin):
    s = light._scene(W, H, WIDE, HIGH); s.camera.location = (WIDE / 2, HIGH / 2, 5); s.render.film_transparent = False; s.cycles.max_bounces = 3; s.cycles.filter_width = 1.15
    k = 1 if thin == 1 else 2; m = 96; x = np.arange(-m, GX + m + 1, k); y = np.arange(-m, GY + m + 1, k); yy, xx = np.meshgrid(y, x, indexing='ij')       # (a margin of its own other side round it: what stands there throws shade in)
    v = np.stack([xx / GX * WIDE, yy / GY * HIGH, h[yy % GY, xx % GX]], -1).reshape(-1, 3); a = np.stack([tone[yy % GY, xx % GX].ravel(), np.full(xx.size, 0.5), np.zeros(xx.size)], 1); n = len(x); i, j = np.meshgrid(np.arange(len(y) - 1), np.arange(n - 1), indexing='ij'); q = (i * n + j).ravel()
    f = np.concatenate([np.stack([q, q + 1, q + n], 1), np.stack([q + 1, q + n + 1, q + n], 1)])
    mats = [mesh('bark', v, f, a)]; grownon = mesh('grown', *things); mats.append(grownon); mat = bpy.data.materials.new('m'); mat.use_nodes = True
    o = bpy.data.objects.new('bark', mats[0]); s.collection.objects.link(o)
    for a_ in (-1, 0, 1):
        for b_ in (-1, 0, 1): o = bpy.data.objects.new('grown', grownon); o.location = (a_ * WIDE, b_ * HIGH, 0); s.collection.objects.link(o)
    for q in mats: q.materials.append(mat)
    N, K = mat.node_tree.nodes, mat.node_tree.links; bg = s.world.node_tree.nodes['Background']
    def fresh(): N.clear(); return N.new('ShaderNodeOutputMaterial')
    def attr(n): z = N.new('ShaderNodeAttribute'); z.attribute_name = n; return z.outputs['Fac']
    # its own shade: a sky that is brighter above, on something half white
    out = fresh(); d = N.new('ShaderNodeBsdfDiffuse'); d.inputs[0].default_value = (0.45, 0.45, 0.45, 1); K.new(d.outputs[0], out.inputs[0])
    wn, wl = s.world.node_tree.nodes, s.world.node_tree.links; tc, sep, mr = wn.new('ShaderNodeTexCoord'), wn.new('ShaderNodeSeparateXYZ'), wn.new('ShaderNodeMapRange')
    wl.new(tc.outputs['Generated'], sep.inputs[0]); wl.new(sep.outputs['Y'], mr.inputs['Value']); mr.inputs['From Min'].default_value = -0.8; mr.inputs['From Max'].default_value = 0.9; mr.inputs['To Min'].default_value = 0.45; mr.inputs['To Max'].default_value = 1.35; wl.new(mr.outputs['Result'], bg.inputs['Strength']); bg.inputs[0].default_value = (1, 1, 1, 1)
    shade = light._look(s, '/tmp/ob/shade.exr', spp)[..., 0]
    [wl.remove(z) for z in list(bg.inputs['Strength'].links)]; bg.inputs['Strength'].default_value = 0
    out = fresh(); e = N.new('ShaderNodeEmission'); c = N.new('ShaderNodeCombineColor'); [K.new(attr(n), c.inputs[i]) for i, n in enumerate(('tone', 'lichen', 'moss'))]; K.new(c.outputs[0], e.inputs[0]); K.new(e.outputs[0], out.inputs[0]); what = light._look(s, '/tmp/ob/what.exr', 24)
    out = fresh(); e = N.new('ShaderNodeEmission'); g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Position'], sp.inputs[0]); K.new(sp.outputs['Z'], e.inputs[1]); K.new(e.outputs[0], out.inputs[0]); s.cycles.filter_width = 1.6; z = light._look(s, '/tmp/ob/high.exr', 24)[..., 0]
    return np.clip(z / DEEP, 0, 1), shade / np.percentile(shade, 99.0), what


def grey(a, q):
    from PIL import Image
    b = io.BytesIO(); Image.fromarray(np.clip(np.rint(a * 255), 0, 255).astype(np.uint8), 'L').save(b, 'WEBP', quality=q, method=6); return b.getvalue()


if __name__ == '__main__':
    os.makedirs('/tmp/ob', exist_ok=True); draft = '--draft' in sys.argv; thin = 0.35 if draft else 1
    h, tone, deep = bark(); print('bark: heights', h.min(), h.mean(), h.max(), flush=True); things = grown(h, deep, thin); print(len(things[1]), 'triangles on it', flush=True)
    high, shade, what = pictures(h, tone, things, 16 if draft else 64, thin); own = np.clip(what[..., 0], 0, 1)
    t = np.clip(own * np.clip(shade, 0, 1.1) ** 0.85, 0, 1); lich, moss = np.clip(what[..., 1], 0, 1), np.clip(what[..., 2], 0, 1); np.savez('/tmp/ob/old-bark.npz', high=high, tone=t, lichen=lich, moss=moss, shade=shade)
    for small in (False, True):
        half = (lambda x: x.reshape(H // 2, 2, W // 2, 2).mean((1, 3))) if small else (lambda x: x); pics = [grey(half(high), 90), grey(half(t), 82), grey(half(lich), 82), grey(half(moss), 82)]; pics = [d + b'\0' * (-len(d) % 4) for d in pics]
        head = json.dumps(dict(pics=[len(d) for d in pics], mesh={}, plain=True, wide=WIDE, high=HIGH, deep=DEEP)).encode(); head += b' ' * (-(len(head) + 4) % 4); path = f'{OUT}/old-bark{"-s" if small else ""}.bin'
        open(path, 'wb').write(struct.pack('<I', len(head)) + head + b''.join(pics)); print(os.path.basename(path), round(os.path.getsize(path) / 1024), 'KB', [round(len(d) / 1024) for d in pics], flush=True)
