"""The light of a hall one drives into, worked out by Blender's own renderer (27 Dec 2026, Martin: "would you be able to do a realism update to all the insides you
are building or alreaedy built"). Until then halls.py asked at each corner of a wall which lamps it sees: a floor laid in squares of a metre and a half was lit in
squares of a metre and a half. Now Cycles follows the light, five times round the room, and it lies on the walls as one small picture a house, 1024 dots wide
(public/data/<map>/bake/halls/<name>in.webp; a phone takes the half as wide `-s.webp`): a dot is some 10 to 15 cm of floor, so a lamp has a pool, a window lies on the
floor, a bench has its shade. What is smaller than a chair's seat keeps its light in its corners' colours, asked of the same renderer.

And in a strip of that picture lies what each room looks like from the middle of its floor, looking up: a floor that has been polished mirrors that, seen flat along it most
(`shine` in halls.py; src/world/halllight.js). Nothing of this costs a lamp, a shadow or a drawing in the game: one picture, one program for all halls of all cities.

What a recipe hands over: the lamps (H.lamps: u, v, y, how strong), the lit faces ('lamp': they shine as bright as they are painted), the doorways, through which the evening
comes in (H.doors), and where there are whole fronts of glass the sky and the low sun (H.open)."""
import math
import os
import time
from pathlib import Path

import bpy
import numpy as np
from PIL import Image
from mathutils import Matrix
from shapely.geometry import Point, Polygon, box
from shapely.ops import unary_union
from shapely.strtree import STRtree

PAD, SAMPLES, PROBE = 2, 24, 128                                            # (dots round each piece of the picture; ways followed from each dot; a room's look, dots across)
QUICK = bool(os.environ.get('QUICK'))                                       # (a draft to look at, in a quarter of a minute: coarse and grainy, never to be merged)
LAMP = (1.0, 0.87, 0.70)


def scene_(ways=SAMPLES):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = 8 if QUICK else ways; c.use_adaptive_sampling = False; c.max_bounces = 6; c.diffuse_bounces = 5; c.glossy_bounces = c.transmission_bounces = 0
    c.sample_clamp_indirect = 3.0; c.sample_clamp_direct = 0; c.use_denoising = False; s.render.threads_mode = 'FIXED'; s.render.threads = 4; c.blur_glossy = 1.0; c.seed = 5
    s.view_settings.view_transform = 'Standard'; return s


# (a picture that keeps its own colours, src/world/tilelist.js `own`: its mean, for the light it hands on)
OWN = {'lit oldbrick': (0.41, 0.22, 0.175), 'lit quarry': (0.265, 0.12, 0.088)}


def solid_(name, faces, mat, shift=0.0, shrink=0.0):
    """Faces as one mesh, each with corners of its own and its colours."""
    V, C, L = [], [], []
    for f in faces:
        m = np.mean(np.array(f.p), 0); n = np.array(f.n); o = OWN.get(f.part, (1, 1, 1))
        for p, c in zip(f.p, f.c): q = np.array(p); V.append(q + (m - q) * shrink + n * shift); C.append((c[0] * o[0], c[1] * o[1], c[2] * o[2], 1.0))
        L.append(len(f.p))
    me = bpy.data.meshes.new(name); V = np.array(V, np.float32); L = np.array(L, np.int32); st = np.r_[0, np.cumsum(L)[:-1]].astype(np.int32)
    me.vertices.add(len(V)); me.vertices.foreach_set('co', V.ravel()); me.loops.add(len(V)); me.loops.foreach_set('vertex_index', np.arange(len(V), dtype=np.int32))
    me.polygons.add(len(L)); me.polygons.foreach_set('loop_start', st); me.update()
    a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.array(C, np.float32).ravel())
    ob = bpy.data.objects.new(name, me); me.materials.append(mat); bpy.context.scene.collection.objects.link(ob); return ob


def paint(name, kind, power=1.0):
    """kind: 'diffuse' (its corners' colour), 'shine' (gives that colour as light)."""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new('ShaderNodeOutputMaterial'); a = t.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'
    if kind == 'diffuse': s = t.nodes.new('ShaderNodeBsdfDiffuse')
    else: s = t.nodes.new('ShaderNodeEmission'); s.inputs['Strength'].default_value = power
    t.links.new(a.outputs[0], s.inputs[0]); t.links.new(s.outputs[0], o.inputs[0]); return m


def hide(ob, camera=False):
    """What is only asked for its light: no ray meets it."""
    for q in ('diffuse', 'glossy', 'transmission', 'shadow', 'volume_scatter'): setattr(ob, f'visible_{q}', False)
    ob.visible_camera = camera


# ---------------------------------------------------------------- the pieces of the picture
def bent(faces, most=9.0):
    """The facets of what is round (a vault, a dome, a pillar): another that leans a little from it at one of their edges. Each for itself in the picture would show as a
    facet, so their light lies in their corners, where neighbours meet in one."""
    at = {}; key = lambda p: (round(p[0] * 50), round(p[1] * 50), round(p[2] * 50))
    for i, f in enumerate(faces):
        K = [key(p) for p in f.p]
        for a, b in zip(K, K[1:] + K[:1]):
            if a != b: at.setdefault((min(a, b), max(a, b)), []).append(i)
    out = set()
    for Q in at.values():
        for i in Q:
            for j in Q:
                if i < j and 0.8 < sum(a * b for a, b in zip(faces[i].n, faces[j].n)) < 0.9996: out |= {i, j}
    def area(f): p = [np.array(q) for q in f.p]; return sum(np.linalg.norm(np.cross(p[i] - p[0], p[i + 1] - p[0])) for i in range(1, len(p) - 1)) / 2
    out = {i for i in out if area(faces[i]) < most}; planes = {}
    for i in out: n = faces[i].n; planes.setdefault((*(round(x, 2) + 0.0 for x in n), round(sum(a * b for a, b in zip(n, faces[i].p[0])), 2) + 0.0), []).append(i)
    mine = {id(faces[i]) for i in out}
    by = {}                                                                 # (but a wall that a vault springs from is flat however its foot leans on it: some metres of one plane both ways)
    for f in faces:
        g = (*(round(x, 2) + 0.0 for x in f.n), round(sum(a * b for a, b in zip(f.n, f.p[0])), 2) + 0.0)
        if g in planes: by.setdefault(g, []).append(f)
    for g, Q in planes.items():
        n = np.array(g[:3]); n /= np.linalg.norm(n); t = np.array([1.0, 0, 0]) if abs(n[1]) > 0.96 else np.array([n[2], 0, -n[0]]); t -= n * (t @ n); t /= np.linalg.norm(t); b = np.cross(n, t)
        flat = lambda f: Polygon([(np.array(p) @ t, np.array(p) @ b) for p in f.p]).buffer(0.02, join_style=2)
        try: whole = unary_union([flat(f) for f in by[g]])
        except Exception: continue
        for w in getattr(whole, 'geoms', [whole]):
            x0, y0, x1, y1 = w.bounds
            wide = min(x1 - x0, y1 - y0)                                    # (and a pier's face, narrower: where a part of it is flat already, or its light would change in a line across it)
            if wide > 2.5 and w.area > 8 or wide > 0.9 and any(w.contains(flat(f).centroid) for f in by[g] if id(f) not in mine): out -= {i for i in Q if w.contains(flat(faces[i]).centroid)}
    return out


def shared(faces, got):
    """Corners of faces that stand in one place and look nearly one way: the mean of their light."""
    at, N, i = {}, [], 0
    for f in faces:
        for p in f.p: at.setdefault((round(p[0] * 33), round(p[1] * 33), round(p[2] * 33)), []).append(i); N.append(f.n); i += 1
    N = np.array(N); out = got.copy(); G = []; own = np.repeat(np.arange(len(faces)), [len(f.p) for f in faces]); many = np.bincount(own)[:, None]
    for Q in at.values():
        if len(Q) > 1: Q = np.array(Q); S = (N[Q] @ N[Q].T > 0.8).astype(np.float32); G.append((Q, S / S.sum(1)[:, None]))
    for t in range(3):                                                      # (and the baking's own noise out of a vault: twice a third of the way to the face's mean and on to the next one's)
        for Q, S in G: out[Q] = S @ out[Q]
        if t < 2: m = np.stack([np.bincount(own, out[:, c]) for c in range(3)], 1) / many; out = out * 0.6 + m[own] * 0.4
    return out


def evened(faces, got, m):
    """The same light on all small things within some `m` metres that look one way: each asks a few ways of its own, so of a thousand seats or shells one came out black beside
    a white one. Shared out over a grid of `m` and read back out of it between its points."""
    p = np.array([q for f in faces for q in f.p], np.float64) / m; n = np.repeat(np.round(np.array([f.n for f in faces]) * 1.5).astype(np.int64), [len(f.p) for f in faces], 0) + 2
    lo = np.floor(p).astype(np.int64); t = p - lo; lo -= lo.min(0); way = n[:, 0] * 25 + n[:, 1] * 5 + n[:, 2]; K, W = [], []
    for i in range(8): o = np.array([i & 1, i >> 1 & 1, i >> 2]); q = lo + o; K.append(((way * 4096 + q[:, 0]) * 4096 + q[:, 1]) * 4096 + q[:, 2]); W.append(np.prod(np.where(o, t, 1 - t), 1))
    _, at = np.unique(np.concatenate(K), return_inverse=True); W = np.concatenate(W); w = np.bincount(at, W); out = np.zeros_like(got)
    for c in range(3): sums = np.bincount(at, W * np.tile(got[:, c], 8)) / np.maximum(w, 1e-9); out[:, c] = (sums[at] * W).reshape(8, -1).sum(0)
    return out


def pieces(faces, small=0.5, thin=0.12):
    """Faces that lie side by side in one plane, as one piece each: [faces, its plane's two ways (t, b), the point both count from, the box round it (m)]; and what is too small for one."""
    way, by = {}, []
    for f in faces: n = f.n; way.setdefault((round(n[0], 2) + 0.0, round(n[1], 2) + 0.0, round(n[2], 2) + 0.0), []).append((sum(a * b for a, b in zip(n, f.p[0])), f))
    for D in way.values():                                                  # (one plane: no step of over 6 mm from one face to the next; a carpet over its floor is another)
        D.sort(key=lambda q: q[0]); at = -1e9
        for d, f in D:
            if d - at > 0.006: by.append([])
            by[-1].append(f); at = d
    out, rest = [], []
    for F in by:
        n = np.array(F[0].n); n /= np.linalg.norm(n)
        if abs(n[1]) > 0.96: t = np.array([1.0, 0, 0])
        else: t = np.array([n[2], 0, -n[0]])
        t = t - n * (t @ n); t /= np.linalg.norm(t); b = np.cross(n, t)
        P = [Polygon([(np.dot(p, t), np.dot(p, b)) for p in f.p]) for f in F]; tree = STRtree(P); seen = [False] * len(F)
        for i in range(len(F)):
            if seen[i]: continue
            seen[i] = True; todo, got = [i], []
            while todo:
                j = todo.pop(); got.append(j)
                for q in tree.query(P[j].buffer(0.004), predicate='intersects'):
                    if not seen[q]: seen[q] = True; todo.append(int(q))
            B = np.array([P[j].bounds for j in got]); a0, b0, a1, b1 = B[:, 0].min(), B[:, 1].min(), B[:, 2].max(), B[:, 3].max(); A = sum(P[j].area for j in got)
            if A < small or min(a1 - a0, b1 - b0) < thin: rest += [F[j] for j in got]; continue
            # (a long piece in stretches, so the picture packs: cut where cells end)
            nu, nv = max(1, math.ceil((a1 - a0) / 14)), max(1, math.ceil((b1 - b0) / 14)); cells = {}
            for j in got: c = P[j].centroid; cells.setdefault((min(nu - 1, int((c.x - a0) / (a1 - a0) * nu)), min(nv - 1, int((c.y - b0) / (b1 - b0) * nv))), []).append(j)
            whole = unary_union([P[j].buffer(0.003, join_style=2) for j in got])
            for J in cells.values():
                B = np.array([P[j].bounds for j in J]); out.append(dict(f=[F[j] for j in J], t=t, b=b, n=n, d=max(float(np.dot(p, n)) for j in J for p in F[j].p), box=(B[:, 0].min(), B[:, 1].min(), B[:, 2].max(), B[:, 3].max()), whole=whole))
    return out, rest


def pack(P, size, taken, floor):
    """Where each piece goes: as many dots a metre as there is room for. taken: rows at the picture's foot kept for something else."""
    room = size - taken
    def lay(k):
        R = []
        for i, p in enumerate(P):
            a0, b0, a1, b1 = p['box']; d = k * p['w']; w, h = math.ceil((a1 - a0) * d) + 2 * PAD, math.ceil((b1 - b0) * d) + 2 * PAD; turn = h > w; R.append((min(w, h), max(w, h), i, turn))
        R.sort(key=lambda r: (-r[0], -r[1])); shelves, y, out = [], 0, {}
        for h, w, i, turn in R:
            if w > size: return None
            for s in shelves:
                if s[1] >= h and s[2] + w <= size: out[i] = (s[2], s[0], turn); s[2] += w; break
            else:
                if y + h > room: return None
                shelves.append([y, h, w]); out[i] = (0, y, turn); y += h
        return out
    lo, hi, best = 0.5, 24.0, None
    for _ in range(18):
        m = (lo + hi) / 2; g = lay(m)
        if g: lo, best = m, (m, g)
        else: hi = m
    if not best: raise SystemExit('the picture of the light is too small for this house: H.dots')
    return best


def flood(img, ok, n):
    """Colours over the edge of what was asked for, `n` dots far."""
    for _ in range(n):
        s, c = np.zeros_like(img), np.zeros(ok.shape, np.float32)
        for dy, dx in ((0, 1), (0, -1), (1, 0), (-1, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)):
            o = np.roll(ok, (dy, dx), (0, 1)); s += np.roll(img, (dy, dx), (0, 1)) * o[..., None]; c += o
        new = ~ok & (c > 0); img[new] = s[new] / c[new][:, None]; ok = ok | new
    return img, ok


def smooth(img, ids, r=2, tol=0.16):
    """The grain of the ways followed taken out: each dot the mean of the ones round it of its own piece that differ little."""
    g = img.mean(-1); base = np.zeros_like(img); w = np.zeros(g.shape, np.float32); big = np.zeros(g.shape, np.float32); nb = np.zeros(g.shape, np.float32)
    for dy in (-1, 0, 1):
        for dx in (-1, 0, 1): same = (np.roll(ids, (dy, dx), (0, 1)) == ids); big += np.roll(g, (dy, dx), (0, 1)) * same; nb += same
    big /= np.maximum(nb, 1)
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            same = np.roll(ids, (dy, dx), (0, 1)) == ids; q = np.roll(big, (dy, dx), (0, 1)); k = same * np.exp(-(dx * dx + dy * dy) / (r * 1.3) ** 2) * np.exp(-((q - big) / (tol * big + 0.012)) ** 2)
            base += np.roll(img, (dy, dx), (0, 1)) * k[..., None]; w += k
    return np.where(ids[..., None] >= 0, base / np.maximum(w, 1e-6)[..., None], img)


def clean(img, ids):
    """The same by the denoiser Blender brings along (Intel's Open Image Denoise, a file of the bpy package): a shop with hundreds of lamps is lit by another few of them at each dot, and what
    `smooth` made of that lay on a mall's floor as cloudy patches (Kaubamaja, 27 Dec 2026). It wants the grain as it came, one dot not knowing of the next, so never both."""
    f = next((q for q in (os.path.join(str(d), 'lib', 'libOpenImageDenoise.so.2') for d in Path(bpy.__file__).parents) if os.path.exists(q)), None)
    if not f: print('light: no denoiser here', flush=True); return smooth(img, ids)
    import ctypes as C
    L, v, z = C.CDLL(f), C.c_void_p, C.c_size_t
    for n, r, a in (('NewDevice', v, [C.c_int]), ('CommitDevice', None, [v]), ('NewFilter', v, [v, C.c_char_p]), ('SetSharedFilterImage', None, [v, C.c_char_p, v, C.c_int, z, z, z, z, z]), ('SetFilterBool', None, [v, C.c_char_p, C.c_bool]),
                    ('CommitFilter', None, [v]), ('ExecuteFilter', None, [v]), ('GetDeviceError', C.c_int, [v, C.POINTER(C.c_char_p)]), ('ReleaseFilter', None, [v]), ('ReleaseDevice', None, [v])): q = getattr(L, 'oidn' + n); q.restype, q.argtypes = r, a
    a = np.ascontiguousarray(flood(img.copy(), ids >= 0, PAD)[0], np.float32); o = np.empty_like(a); h, w = ids.shape; d = L.oidnNewDevice(1); L.oidnCommitDevice(d); g = L.oidnNewFilter(d, b'RT')      # (1: the processor)
    L.oidnSetSharedFilterImage(g, b'color', a.ctypes.data, 3, w, h, 0, 0, 0); L.oidnSetSharedFilterImage(g, b'output', o.ctypes.data, 3, w, h, 0, 0, 0); L.oidnSetFilterBool(g, b'hdr', True); L.oidnCommitFilter(g); L.oidnExecuteFilter(g)
    e = C.c_char_p(); bad = L.oidnGetDeviceError(d, C.byref(e)); L.oidnReleaseFilter(g); L.oidnReleaseDevice(d)
    if bad: raise SystemExit(f'the denoiser: {e.value}')
    return np.where(ids[..., None] >= 0, np.maximum(o, 0), img)


# ---------------------------------------------------------------- the light
def light(H, K, power=1.3, sky=(0.62, 0.6, 0.8), glow=(1.0, 0.72, 0.45), size=None, level=0.6, window=2.0, lamp=1.0, bounce=1.0, path=None):
    """Lights the lit parts of the `in` pieces. Their corners' colours stay what they are painted (the small ones': times their light), each gets its place in the picture
    (Face.lm), and the picture is written. level: how bright the middle of the floors is to be."""
    t0 = time.time(); kits = [k for n, k in K.items() if n.startswith('in_')]; shell = [k for n, k in K.items() if n.startswith('shell_')]
    own = [f for k in kits for f in k.f if f.lit and f.part.startswith('lit art')]; faces = [f for k in kits for f in k.f if f.part.startswith('lit') and not (f.lit and f.part.startswith('lit art'))]; lamps = [f for k in kits for f in k.f if f.part == 'lamp']; size = (size or H.dots) // (2 if QUICK else 1)
    is_open = H.city == 'tartu' if H.open is None else H.open; S = scene_(getattr(H, 'ways', SAMPLES)); stuff = paint('stuff', 'diffuse'); shine = paint('shine', 'shine', window)
    solid_('all', [*faces, *own, *(f for k in kits for f in k.f if f.part not in ('clear', 'glass', 'lamp', 'pool', 'glow') and not f.part.startswith('lit')), *(f for k in shell for f in k.f if f.part not in ('clear', 'glass', 'lamp', 'pool'))], stuff)
    if lamps: o = solid_('lamps', lamps, shine); o.visible_shadow = False
    W = bpy.data.worlds.new('w'); S.world = W; W.use_nodes = True; bg = W.node_tree.nodes['Background']; bg.inputs[0].default_value = (*sky, 1.0); bg.inputs[1].default_value = 1.0 if is_open else 0.0
    if not is_open:                            # (a closed house: the evening stands in its doorways alone, so a hair's breadth between two walls lets nothing in)
        from parts import Face
        E = []
        for d in H.doors:
            l, a, b = d['line'], d['s'] - d['w'] / 2, d['s'] + d['w'] / 2; q = [l.P(a, 0.4, d['floor']), l.P(b, 0.4, d['floor']), l.P(b, 0.4, d['head']), l.P(a, 0.4, d['head'])]; E.append(Face('sky', [(p[0], p[2], p[1]) for p in q], [tuple(1.6 * c for c in sky)] * 4, (-l.n[0], 0.0, -l.n[1])))
        if E: o = solid_('sky', E, paint('evening', 'shine', 1.0)); o.visible_shadow = False
    elif sum(glow) > 0:
        L = bpy.data.lights.new('sun', 'SUN'); L.energy = 3.2; L.color = glow; L.angle = 0.04; o = bpy.data.objects.new('sun', L); S.collection.objects.link(o); o.rotation_mode = 'QUATERNION'; o.rotation_quaternion = H.sun.to_track_quat('Z', 'Y')
    by = {}
    for u, v, y, w in H.lamps: by.setdefault(round(w, 2), []).append((u, y, v))
    for w, Q in by.items():
        L = bpy.data.lights.new('l', 'POINT'); L.energy = 60.0 * w * lamp; L.color = LAMP; L.shadow_soft_size = 0.12
        for q in Q: o = bpy.data.objects.new('l', L); o.location = q; S.collection.objects.link(o)

    B = bent(faces); P, rest = pieces([f for i, f in enumerate(faces) if i not in B], small=getattr(H, 'small', 0.5)); rest += [faces[i] for i in sorted(B)]      # (H.small: a house of many shops has thousands of shelves: what is under so many m2 has its light in its corners)
    for p in P: up = p['n'][1]; y = p['d'] if up > 0.96 else np.mean([q[1] for f in p['f'] for q in f.p]); p['w'] = 1.35 if up > 0.9 else 0.55 if up < -0.3 else 1.0 if y < H.floor + 4.5 else 0.7
    probes = H.probes; cols = size // PROBE; rows = math.ceil(len(probes) / cols); foot = rows * PROBE + 4
    k, at = pack(P, size, foot, H.floor); print(f'light: {len(P)} pieces, {len(rest)} small faces, {k:.1f} dots a metre of wall, {len(H.lamps)} lamps', flush=True)

    # ---- the pieces, each a sheet as large as its place in the picture, a finger before its wall
    ids = np.full((size, size), -1, np.int32); V, T = [], []
    for i, p in enumerate(P):
        x, y, turn = at[i]; a0, b0, a1, b1 = p['box']; d = k * p['w']; w, h = math.ceil((a1 - a0) * d) + 2 * PAD, math.ceil((b1 - b0) * d) + 2 * PAD
        # (a dot's middle in metres: a0 + (column - PAD + 0.5) / d)
        g = lambda c, r: (a0 + (c - PAD) / d, b0 + (r - PAD) / d); p['at'] = (x, y, turn, d)
        for c, r in ((0, 0), (w, 0), (w, h), (0, h)): a, b = g(c, r); V.append(p['t'] * a + p['b'] * b + p['n'] * (p['d'] + 0.012)); T.append(((x + r) / size, (y + c) / size) if turn else ((x + c) / size, (y + r) / size))
        import shapely
        C, R = np.meshgrid(np.arange(w), np.arange(h)); ok = shapely.contains_xy(p['whole'], a0 + (C - PAD + 0.5) / d, b0 + (R - PAD + 0.5) / d)
        if turn: ok = ok.T
        sub = ids[y:y + ok.shape[0], x:x + ok.shape[1]]; sub[ok] = i
    me = bpy.data.meshes.new('sheets'); n = len(P); me.from_pydata([tuple(q) for q in V], [], [(4 * i, 4 * i + 1, 4 * i + 2, 4 * i + 3) for i in range(n)]); uvl = me.uv_layers.new(name='lm'); uvl.data.foreach_set('uv', np.array(T, np.float32).ravel())
    for i, p in enumerate(P):                                               # (looking the way the wall looks)
        if np.dot(np.array(me.polygons[i].normal), p['n']) < 0: raise SystemExit('a piece looks the wrong way')
    m = paint('sheet', 'diffuse'); me.materials.append(m); im = bpy.data.images.new('lm', size, size, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'; tn = m.node_tree.nodes.new('ShaderNodeTexImage'); tn.image = im; m.node_tree.nodes.active = tn
    o = bpy.data.objects.new('sheets', me); S.collection.objects.link(o); hide(o); a = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); a.data.foreach_set('color', np.ones(n * 16, np.float32))
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=0, use_clear=True, target='IMAGE_TEXTURES'); img = np.array(im.pixels[:], np.float32).reshape(size, size, 4)[..., :3]
    print('light: the picture', round(time.time() - t0, 1), 's', flush=True); o.select_set(False)
    if rest:
        q = solid_('small', rest, paint('small', 'diffuse'), 0.01, 0.16); hide(q); q.data.color_attributes.new('L', 'FLOAT_COLOR', 'CORNER'); q.data.color_attributes.active_color = q.data.color_attributes['L']; bpy.context.view_layer.objects.active = q; q.select_set(True)
        S.cycles.samples = 16 if QUICK else round(min(480, max(120, 3e6 / len(rest))))      # (a corner has no neighbours for the denoiser: with the picture's 24 a white dome stood in coloured streaks)
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS'); got = np.empty(len(q.data.loops) * 4, np.float32); q.data.color_attributes['L'].data.foreach_get('color', got); got = shared(rest, got.reshape(-1, 4)[:, :3]); got = evened(rest, got, H.even) if getattr(H, 'even', 0) else got; q.select_set(False)      # (H.even: a hall of a thousand seats)
        print('light: the small things', round(time.time() - t0, 1), 's', flush=True)

    # ---- how bright: the middle of what is driven on
    fl = [i for i, p in enumerate(P) if p['n'][1] > 0.96 and p['d'] < H.floor + 1.0]; v = img[np.isin(ids, fl)].mean(-1); v = v[v > 0.004]; e = level * power / 1.3 / float(np.median(v)) if len(v) else 1.0
    # (dots under what lies flat on their wall, a carpet, a board, see nothing: they take their neighbours' light, or its edge gets a black line)
    ids[img.max(-1) * e < 0.012] = -1; img = clean(img, ids) * e; ok = ids >= 0; soft = lambda q: np.where(q > 0.9, 0.9 + (1 - np.exp(-(q - 0.9) / 0.9)) * 0.9, q)      # (a lamp's own spot on the wall beside it eases off)
    top = 1.8; v = np.sort(img[ok].mean(-1)); print(f'light: exposure {e:.2f}; a tenth, half, nine tenths, the most:', *(round(float(v[int((len(v) - 1) * q)]), 2) for q in (0.1, 0.5, 0.9, 1)), flush=True)
    img, _ = flood(img, ok, PAD + 1); img = soft(img)

    # ---- the rooms as a polished floor sees them
    if probes:
        for ob in S.objects:
            if ob.name.startswith('sheets') or ob.name.startswith('small'): ob.hide_render = True
        shine.node_tree.nodes['Emission'].inputs['Strength'].default_value = window * 1.6
        cam = bpy.data.cameras.new('c'); cam.type = 'PANO'; (cam if hasattr(cam, 'panorama_type') else cam.cycles).panorama_type = 'EQUIRECTANGULAR'; co = bpy.data.objects.new('c', cam); S.collection.objects.link(co); S.camera = co
        # (a camera looks along its -z with +y up: here its up is the house's y, and it looks along the house's -v)
        co.matrix_world = Matrix.Identity(4); S.render.use_persistent_data = True; S.render.resolution_x, S.render.resolution_y = 512, 256; S.cycles.samples = 12 if QUICK else 32;          # (each dot of the mirror is the mean of 25 of its places: 800 ways in all)
        S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_depth = '32'
        for i, q in enumerate(probes):
            co.location = (q['at'][0], q['y'] + 0.25, q['at'][1]); f = os.path.join('/tmp', f'probe-{os.getpid()}.exr'); S.render.filepath = f; bpy.ops.render.render(write_still=True)
            e_ = bpy.data.images.load(f, check_existing=False); e_.colorspace_settings.name = 'Non-Color'; w, h = e_.size; E = np.array(e_.pixels[:], np.float32).reshape(h, w, 4)[..., :3] * e; bpy.data.images.remove(e_); os.remove(f)
            # (the half of the sky over the floor laid on a square: d / (|x| + |y| + |z|), turned by 45 degrees)
            c = (np.arange(PROBE) + 0.5) / PROBE * 2 - 1; c = c * PROBE / (PROBE - 4); X, Y = np.meshgrid(c, c); dx, dz = (X + Y) / 2, (X - Y) / 2; dy = np.maximum(1 - abs(dx) - abs(dz), 0.0); l = np.sqrt(dx * dx + dy * dy + dz * dz); dx, dy, dz = dx / l, dy / l, dz / l
            lon = np.arctan2(dx, -dz); lat = np.arcsin(np.clip(dy, -1, 1)); G = np.zeros((PROBE, PROBE, 3), np.float32); n_ = 0; r = math.radians(q['blur'])
            for s in range(25):                                              # (blurred as the floor is)
                a, z = s * 2.399963, math.sqrt(s / 24) * r; px = ((lon + math.cos(a) * z / np.maximum(0.3, np.cos(lat))) / (2 * math.pi) + 0.5) * w; py = (np.clip(lat + math.sin(a) * z, 0.004, 1.57) / math.pi + 0.5) * h; G += E[np.clip(py.astype(int), 0, h - 1), px.astype(int) % w]; n_ += 1
            x, y = (i % cols) * PROBE, size - (i // cols + 1) * PROBE; img[y:y + PROBE, x:x + PROBE] = top * (1 - np.exp(-G / n_ / top)); q['cell'] = (x / size, y / size, PROBE / size)
        print('light: the floors\' mirrors', round(time.time() - t0, 1), 's', flush=True)

    # ---- each corner's place in it
    wy = size - foot; img[wy:wy + 4, size - 4:] = top; white = ((size - 2) / size, (wy + 2) / size)
    for p in P:
        x, y, turn, d = p['at']; a0, b0 = p['box'][:2]
        for f in p['f']:
            f.lm = []
            for q in f.p: c, r = (np.dot(q, p['t']) - a0) * d + PAD, (np.dot(q, p['b']) - b0) * d + PAD; f.lm.append(((x + r) / size, (y + c) / size) if turn else ((x + c) / size, (y + r) / size))
    if rest:
        i = 0; own_ = len(rest) - len(B)                                     # (what is round comes last: its corners are one with their neighbours' and stay so, or a vault shows its facets)
        for j, f in enumerate(rest):
            L = got[i:i + len(f.p)] * e; i += len(f.p); m = L.mean(0); L = soft(L * 0.6 + m * 0.4 if j < own_ else L); f.lm = [white] * len(f.p); f.c = [tuple(min(1.0, float(a * b)) for a, b in zip(c, l / top)) for c, l in zip(f.c, L)]
    for f in own: f.lm = [white] * len(f.p); f.c = [tuple(min(1.0, q / top) for q in c) for c in f.c]      # (a painted window: as bright as it is painted)
    for i, q in enumerate(probes):                                          # (the floors that mirror them: parts of their own)
        a, b, c, d = q['box']
        for f in faces:
            if f.n[1] > 0.96 and '~' not in f.part and f.part[4:] not in ('render', 'paint') and all(a - 0.05 < p[0] < c + 0.05 and b - 0.05 < p[2] < d + 0.05 and abs(p[1] - q['y']) < 0.25 for p in f.p): f.part += f'~{i}'
    s = np.clip(img / top, 0, 1); s = np.where(s <= 0.0031308, 12.92 * s, 1.055 * s ** (1 / 2.4) - 0.055); q = Image.fromarray((s * 255 + 0.5).astype(np.uint8))      # (its first row is v = 0: the game does not turn it over)
    q.save(path + '.webp', quality=86, method=6); q.resize((size // 2, size // 2), Image.BOX).save(path + '-s.webp', quality=86, method=6)
    print('light:', round(time.time() - t0, 1), 's;', os.path.getsize(path + '.webp') // 1024, 'KB, a phone', os.path.getsize(path + '-s.webp') // 1024, 'KB', flush=True); return dict(top=top, shine=[dict(cell=[round(c, 6) for c in q['cell']], k=q['k'], box=[round(c, 2) for c in q['box']], y=round(q['y'], 2), y1=q['y1'], at=[round(float(c), 2) for c in q['at']]) for q in probes])


def house(K, lamps, floor, path, shines=(), sun=None, bright=0.6, small=0.5, dots=1024, ways=SAMPLES):
    """The same for a house with a recipe of its own beside halls.py (delta.py, erm.py): its pieces are named `in`, `in_...`, `shell`, `shell_...`. shines: the polished
    floors, (box, y1, k, blur, at) each; sun: where the low one stands, or none. Gives what its plan is to say (`light`)."""
    from types import SimpleNamespace
    H = SimpleNamespace(lamps=lamps, floor=floor, dots=dots, small=small, ways=ways, sun=sun, open=True, doors=[], city='tartu', probes=[dict(box=list(b), y1=y1, y=floor, k=k, blur=blur, at=at) for b, y1, k, blur, at in shines])
    named = {n if '_' in n else f'{n}_': k for n, k in K.items()}; out = light(H, named, level=bright, path=path, **({} if sun else dict(glow=(0, 0, 0))))
    for n, k in named.items():
        for f in k.f if n.startswith('in_') else ():                        # (their colours' roots, as halls.py's: squared again in the game)
            if f.lm: f.c = [tuple(round(math.sqrt(max(0.0, q)) * 63.75) / 63.75 for q in c) for c in f.c]
    return out
