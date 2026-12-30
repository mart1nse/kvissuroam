# The scanned Passat's body tidied, straight on the shipped GLB (30 Dec 2026; its old pipeline is gone).
#   python3 -I tidy.py <the GLB of before> <out.glb>        (numpy, scipy, Pillow)
#   then BASISU=<basisu> node tools/bake/car-ktx2.mjs public/models/passat.glb
# It is run once, on the GLB of before (git show 7ba62896:public/models/passat.glb), never on its own answer.
# Metres in the game's axes: front -z, ground y 0. A thing whose colour is one tone reads one texel in the middle of a big
# even piece of the body picture, and its edge is an edge of the mesh: straight at every distance, no strip that blurs.
import io, json, struct, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components

src, out = sys.argv[1:3]
d = open(src, 'rb').read(); n = struct.unpack('<I', d[12:16])[0]; J = json.loads(d[20:20 + n]); B = d[28 + n:]
def view(i): v = J['bufferViews'][i]; return B[v.get('byteOffset', 0):][:v['byteLength']]
def acc(i):
    a = J['accessors'][i]; dt = {5126: '<f4', 5125: '<u4', 5123: '<u2'}[a['componentType']]; k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3}[a['type']]
    r = np.frombuffer(view(a['bufferView']), dt, a['count'] * k, a.get('byteOffset', 0)); return r.reshape(-1, k) if k > 1 else r
prims = {J['materials'][p['material']]['name']: p for m in J['meshes'] for p in m['primitives']}
def soup(name):
    p = prims[name]; I = acc(p['indices']).reshape(-1, 3); A = p['attributes']; P = acc(A['POSITION'])[I].astype(float); N = acc(A['NORMAL'])[I].astype(float)
    U = acc(A['TEXCOORD_0'])[I].astype(float) if 'TEXCOORD_0' in A else np.zeros((len(I), 3, 2)); return np.concatenate([P, N, U], 2)      # (n, 3, 8)
body, glass = soup('body'), soup('glass')
pic = Image.open(io.BytesIO(view(0))).convert('RGB'); px = np.asarray(pic).copy()
S = 2048
PAINT, BLACK, SILL = np.array([212, 1000]) / S, np.array([403, 774]) / S, None
paint = px[1000, 212].astype(int); print('paint', paint, 'black', px[774, 403])

def cen(t): return t[:, :, :3].mean(1)
def nor(t): return t[:, :, 3:6].mean(1)
def split(T, sel, f):
    """T with the triangles of `sel` cut along f(points) = 0; returns T and the side (+1, -1; 0 not selected) of each."""
    keep, S0 = [T[~sel]], [np.zeros((~sel).sum(), int)]
    for t in T[sel]:
        v = f(t[:, :3]); v = np.where(abs(v) < 2e-4, 0, v)
        if (v >= 0).all() or (v <= 0).all(): keep.append(t[None]); S0.append(np.array([1 if v.sum() > 0 else -1])); continue
        for sg in (1, -1):
            poly = []
            for i in range(3):
                a, b, va, vb = t[i], t[(i + 1) % 3], v[i] * sg, v[(i + 1) % 3] * sg
                if va >= 0: poly.append(a)
                if va * vb < 0: poly.append(a + (b - a) * va / (va - vb))
            for i in range(1, len(poly) - 1): keep.append(np.array([[poly[0], poly[i], poly[i + 1]]])); S0.append(np.array([sg]))
    return np.concatenate(keep), np.concatenate(S0)
def cut(T, sel, fs):
    """the triangles of `sel` cut by every plane; which lie where all are positive"""
    T = np.concatenate([T[~sel], T[sel]]); inn = np.r_[np.zeros((~sel).sum(), bool), np.ones(sel.sum(), bool)]
    for f in fs:
        k = len(T); tag = inn.copy(); T2, s = split(T, tag, f); T, inn = T2, s > 0
    return T, inn
def drop_thin(T): a = np.linalg.norm(np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]), axis=1); return T[a > 2e-9]

# ---- the picture: the paint one tone (the roof had a pale blue sheet with holes in it, the rear arches a blue smear, every edge a grey fuzz)
lampish = Image.new('L', (S, S)); dr = ImageDraw.Draw(lampish); c = cen(body)
for t in body[(c[:, 2] < -1.75) & (abs(c[:, 0]) > .4) & (c[:, 1] > .45) & (c[:, 1] < .9)]: dr.polygon([tuple(p) for p in t[:, 6:] * S], fill=255, outline=255)
for t in body[(c[:, 2] < -2.0) & (abs(c[:, 0]) < .15)]: dr.polygon([tuple(p) for p in t[:, 6:] * S], fill=255, outline=255)      # (the badge in the grille)
safe = np.asarray(lampish.filter(ImageFilter.MaxFilter(5))) == 0
q = px.astype(int); lo = q.min(2)
near = (abs(q - paint).max(2) < 30) | ((lo > 165) & (q[..., 2] >= q[..., 0] + 3))
px[near & safe] = paint

# ---- the boot lid: a repair laid over the old badge stood 1 cm proud of it, from 6 cm left of the middle to 18 cm right
X = .262; T = body; c, N = cen(T), nor(T)
def skin(y): return np.interp(y, [.835, .862, .876, .888, .894, .954, 1.008, 1.037], [2.234, 2.233, 2.226, 2.214, 2.204, 2.179, 2.148, 2.129])
patch = (T[:, :, 0].min(1) > -.0645) & (T[:, :, 0].max(1) < .1835) & (T[:, :, 1].min(1) > .8615) & (c[:, 1] < 1.0365) & (c[:, 2] > 2.12)
print('patch triangles', patch.sum()); T = T[~patch]; c, N = cen(T), nor(T)
lid = (T[:, :, 1].min(1) > .8345) & (T[:, :, 1].max(1) < 1.0375) & (abs(c[:, 0]) < .4) & (c[:, 2] > skin(c[:, 1]) - .012) & (N[:, 2] > .05) & (T[:, :, 0].min(1) < X) & (T[:, :, 0].max(1) > -X)
T, inn = cut(T, lid, [lambda p: p[:, 0] + X, lambda p: X - p[:, 0]])
edge = {}
for sg in (-1, 1):
    r = T[~inn][:, :, :6].reshape(-1, 6); r = r[(abs(r[:, 0] - sg * X) < 1e-5) & (r[:, 1] > .8345) & (r[:, 1] < 1.0375) & (r[:, 2] > skin(r[:, 1]) - .013)]
    r = r[np.argsort(r[:, 1])]; g = np.unique(np.round(r[:, 1], 4)); edge[sg] = np.array([r[abs(r[:, 1] - y) < 1.5e-4].mean(0) for y in g])
T = T[~inn]
L, R = edge[-1], edge[1]; print('profile points', len(L), len(R), L[[0, -1], 1:3])
LINE = 1.0315                                                  # the paint's upper edge under the rear window
ys = np.unique(np.r_[L[:, 1], R[:, 1], LINE]); ys = ys[np.r_[True, np.diff(ys) > 6e-4]]
def at(E): return np.stack([np.interp(ys, E[:, 1], E[:, k]) for k in range(6)], 1)
L, R = at(L), at(R); xs = np.linspace(-X, X, 15); rows = []
bow = np.interp(ys, [.835, .862, .894, 1.037], [.0135, .0135, .0105, .0115])
for x in xs:
    k = (x + X) / (2 * X); r = L * (1 - k) + R * k; r[:, 0] = x; r[:, 2] += bow * (1 - (x / X) ** 2); rows.append(r)
G = np.array(rows); new = []
dy = np.gradient(G[:, :, 1], axis=1); dz = np.gradient(G[:, :, 2], axis=1); tx = np.gradient(G[:, :, 2], xs, axis=0)
nn = np.stack([-tx * dy, -dz, dy], -1); w = np.linalg.norm(nn, axis=-1)[..., None]; nn /= w
nn[:, 1:-1] = nn[:, 1:-1] * .5 + (nn[:, 2:] + nn[:, :-2]) * .25; nn /= np.linalg.norm(nn, axis=-1)[..., None]
was = G[:, :, 3:6] / np.linalg.norm(G[:, :, 3:6], axis=-1)[..., None]; dot = (was * nn).sum(-1)
k = np.clip(1 - np.minimum(np.arange(len(xs)), np.arange(len(xs))[::-1]) / 5, 0, 1); k = (k * k * (3 - 2 * k))[:, None] * np.clip((dot - .8) / .12, 0, 1)      # the neighbours' own light at the seam
nn = nn * (1 - k[..., None]) + was * k[..., None]; G[:, :, 3:6] = nn / np.linalg.norm(nn, axis=-1)[..., None]
G[0, :, 0] -= .0012; G[-1, :, 0] += .0012; G[[0, -1], :, 2] -= .0002      # (a hair over the seam: no specks along it)
for i in range(len(xs) - 1):
    for j in range(len(ys) - 1):
        uv = PAINT if ys[j + 1] <= LINE + 1e-6 else BLACK
        a, b, c1, e = (np.r_[G[i, j], uv], np.r_[G[i + 1, j], uv], np.r_[G[i + 1, j + 1], uv], np.r_[G[i, j + 1], uv]); new += [[a, b, c1], [a, c1, e]]
T = np.concatenate([T, np.array(new)]); print('new lid', len(new))

# ---- behind the plate: the recess had holes in its lower corners
fl = lambda x: np.interp(abs(x), [.2, .27, .31, .36], [2.2415, 2.2375, 2.2330, 2.2270])
new = []
for sg in (-1, 1):
    w = sg * np.linspace(.2, .36, 9)
    for a, b in zip(w[:-1], w[1:]):
        if a > b: a, b = b, a
        v = lambda x, y: np.r_[x, y, fl(x), .04 * sg, .05, .998, PAINT]
        new += [[v(a, .681), v(b, .681), v(b, .732)], [v(a, .681), v(b, .732), v(a, .732)]]
T = np.concatenate([T, np.array(new)])

def recolour(T, sel, uv): T[sel, :, 6:] = uv; return T
ax = lambda p: abs(p[:, 0])
# ---- the rear: paint up to one line under the window and round its lower corners; the lid, the handle and the recess one tone
c, N = cen(T), nor(T)
sel = (c[:, 2] > 1.9) & (N[:, 2] > .12) & (T[:, :, 1].max(1) > .96) & (T[:, :, 1].min(1) < 1.24) & (ax(c) < .80) & (ax(c) > .2)
fs = [lambda p: p[:, 1] - LINE, lambda p: .7265 - .317 * (p[:, 1] - 1.045) - ax(p), lambda p: (p[:, 1] - LINE) * .8 - (ax(p) - .705)]
low = [lambda p: p[:, 1] - .95, lambda p: 1.235 - p[:, 1]]
T, inn = cut(T, sel, low)
sub = T[inn]; rest = T[~inn]; sub = np.concatenate([sub]); mark = np.ones(len(sub), bool)
# cut by each line, all pieces kept, then told by where they stand
for f in fs: sub, _ = split(sub, np.ones(len(sub), bool), f)
cc = cen(sub); dark = np.all([f(cc) > 0 for f in fs], 0); sub[dark, :, 6:] = BLACK; sub[~dark, :, 6:] = PAINT
T = np.concatenate([rest, sub])
c, N = cen(T), nor(T)
recolour(T, (c[:, 2] > 2.0) & (N[:, 2] > .15) & (ax(c) < .632) & (c[:, 1] > .69) & (c[:, 1] < LINE), PAINT)

# ---- the tail lamps: their outline cut into the mesh, a picture of their own (drawn below) in the room of the floor under the car
LW, LH, PAD = 288, 232, 14
room = Image.new('L', (S, S)); dr = ImageDraw.Draw(room); c, N = cen(T), nor(T)
floor_ = (N[:, 1] < -.6) & (c[:, 1] < .40)
for t in T[~floor_]: dr.polygon([tuple(q) for q in t[:, 6:] * S], fill=1, outline=1)
sm = np.pad(np.asarray(room).astype(np.int64).cumsum(0).cumsum(1), ((1, 0), (1, 0))); bw, bh = LW + 2 * PAD, LH + 2 * PAD
free = sm[bh:, bw:] - sm[:-bh, bw:] - sm[bh:, :-bw] + sm[:-bh, :-bw]; free[1::2] = 9e9; free[:, 1::2] = 9e9
at_ = np.unravel_index(free.argmin(), free.shape); LX, LY = int(at_[1]) + PAD, int(at_[0]) + PAD; print('lamp picture at', LX, LY, 'used there', free.min())
Z0 = lambda p: p[:, 2] - (1.982 + (.955 - p[:, 1]) * .0815)
rr = .062; cx, cy = .637 + rr, .952 - rr
lampf = [lambda p: p[:, 1] - .687, lambda p: .952 - p[:, 1], lambda p: ax(p) - .637, Z0]
for a in np.radians([15, 30, 45, 60, 75]): lampf.append(lambda p, a=a: rr - ((cx - ax(p)) * np.cos(a) + (p[:, 1] - cy) * np.sin(a)))
c, N = cen(T), nor(T)
out_ = (N[:, 2] > .1) | (np.sign(c[:, 0]) * N[:, 0] > .2)
sel = out_ & (T[:, :, 0].min(1) * np.sign(c[:, 0]) > -9) & (abs(T[:, :, 0]).max(1) > .62) & (c[:, 2] > 1.80) & (T[:, :, 2].max(1) > 1.9) & (T[:, :, 1].max(1) > .64) & (T[:, :, 1].min(1) < LINE) & (abs(c[:, 0]) > .5)
T, inn = cut(T, sel, [lambda p: p[:, 1] - .645, lambda p: LINE - p[:, 1], lambda p: p[:, 2] - 1.93, lambda p: ax(p) - .600])
sub, rest = T[inn], T[~inn]
for f in lampf: sub, _ = split(sub, np.ones(len(sub), bool), f)
cc = cen(sub); red = np.all([f(cc) > 0 for f in lampf], 0); print('lamp triangles', red.sum())
e_ = sub[red][:, :, :3].reshape(-1, 3); e_ = e_[abs(e_[:, 0]) < .660]; by = np.linspace(.69, .94, 11); bz = [e_[abs(e_[:, 1] - y) < .02][:, 2].max() for y in by]; ez = np.polyfit(by, bz, 2); print('inner edge', np.round(bz, 3))
s = lambda p: (abs(p[..., 0]) - .637) + (np.polyval(ez, p[..., 1]) - p[..., 2])
sm = s(sub[red][:, :, :3]); s0, s1 = sm.min(), sm.max(); print('lamp round the corner', s0, s1)
sub[~red, :, 6:] = PAINT
sub[red, :, 6] = (LX + 3 + (LW - 6) * (sm - s0) / (s1 - s0)) / S
sub[red, :, 7] = (LY + 3 + (LH - 6) * (.952 - sub[red][:, :, 1]) / .265) / S
T = np.concatenate([rest, sub]); lamp = np.r_[np.zeros(len(rest), bool), red]

# whatever read the floor's own piece of the picture reads its one dark tone from now on
uv = T[:, :, 6:] * S
use = ~lamp & (uv[:, :, 0].max(1) > LX - PAD) & (uv[:, :, 0].min(1) < LX + LW + PAD) & (uv[:, :, 1].max(1) > LY - PAD) & (uv[:, :, 1].min(1) < LY + LH + PAD)
cu = uv.mean(1).astype(int); col = px[cu[use, 1] % S, cu[use, 0] % S]; print('floor', use.sum(), 'brightest', col.max(), 'heights', cen(T[use])[:, 1].min(), cen(T[use])[:, 1].max())
T[use, :, 6:] = BLACK

K = 4; W, H = LW * K, LH * K; im = Image.new('RGB', (W, H)); yy, xx = np.mgrid[0:H, 0:W]; u, v = xx / W, yy / H
sv = s0 + u * (s1 - s0); yv = .952 - v * .265                    # metres: along the lamp from its inner edge, and up
base = np.stack([np.full((H, W), 138.), np.full((H, W), 7.), np.full((H, W), 13.)], -1)
base *= (1 + .10 * np.sin(sv / .0065 * 2 * np.pi))[..., None]                                                    # fine upright ribs of the lens
base *= (1 - .16 * np.clip((yv - .87) / .08, 0, 1) - .10 * np.clip((.74 - yv) / .05, 0, 1))[..., None]
for y in (.868, .784): base *= (1 - .42 * np.exp(-((yv - y) / .0022) ** 2))[..., None]                            # its three rooms
RV = (sv > .020) & (sv < .092) & (yv > .702) & (yv < .772)                                                      # the reverse lamp
e = np.minimum.reduce([sv - .020, .092 - sv, yv - .702, .772 - yv])
clear = np.stack([np.full((H, W), 176.), np.full((H, W), 168.), np.full((H, W), 166.)], -1) * (1 + .10 * np.sin(sv / .006 * 2 * np.pi) + .05 * np.sin(yv / .009 * 2 * np.pi))[..., None]
base = np.where(RV[..., None], clear, base); base *= (1 - .55 * np.exp(-(e / .0024) ** 2))[..., None]
rim = np.minimum.reduce([sv - s0, s1 - sv, yv - .687, .952 - yv]); base *= (.45 + .55 * np.clip(rim / .006, 0, 1))[..., None]
art = Image.fromarray(np.clip(base, 0, 255).astype(np.uint8)).resize((LW, LH), Image.LANCZOS)
px[LY - PAD:LY + LH + PAD, LX - PAD:LX + LW + PAD] = (70, 6, 9); px[LY:LY + LH, LX:LX + LW] = np.asarray(art)
glow = np.where(RV, 0, 1.) * (.50 + .50 * np.clip((yv - .775) / .02, 0, 1)) * (.35 + .65 * np.clip(rim / .012, 0, 1)) * (1 - .35 * np.exp(-((yv - .868) / .003) ** 2)) * (1 - .35 * np.exp(-((yv - .784) / .003) ** 2)) * (.86 + .14 * np.sin(sv / .0065 * 2 * np.pi))
g = np.asarray(Image.fromarray((glow * 255).astype(np.uint8)).resize((LW // 2, LH // 2), Image.LANCZOS)) / 255.
em = np.zeros((1024, 1024, 3)); em[LY // 2:(LY + LH) // 2, LX // 2:(LX + LW) // 2] = g[..., None] * np.array([255, 15, 20]); em = Image.fromarray(em.astype(np.uint8))

# ---- the foot of the side windows: one thin dark line along the glass, paint under it (it was a row of torn dark patches)
def foot(sg):
    P = glass[:, :, :3]; g = glass[(np.sign(cen(glass)[:, 0]) == sg) & (abs(cen(glass)[:, 0]) > .6) & (cen(glass)[:, 1] < 1.25)][:, :, :3]
    Z, Y = [], []
    for z in np.linspace(-.80, 1.90, 109):
        lo = 9
        for t in g[(g[:, :, 2].min(1) < z) & (g[:, :, 2].max(1) > z)]:
            for i in range(3):
                a, b = t[i], t[(i + 1) % 3]
                if (a[2] - z) * (b[2] - z) < 0 and abs(a[0]) > .66: lo = min(lo, a[1] + (b[1] - a[1]) * (z - a[2]) / (b[2] - a[2]))
        if lo < 1.12 and lo > .95: Z.append(z); Y.append(lo)
    Z, Y = np.array(Z), np.array(Y); k = Z < 1.2; Z, Y = np.r_[Z[k], np.linspace(1.25, 1.95, 28)], np.r_[Y[k], np.interp(np.linspace(1.25, 1.95, 28), [1.25, 1.95], [1.0405, 1.0445])]      # (behind that an inner sheet hangs lower)
    f = np.polyfit(Z, Y, 4)
    for _ in range(40): r = Y - np.polyval(f, Z); f = np.polyfit(Z, Y, 4, w=1 / (1 + (r / .002) ** 2) ** .5)
    r = Y - np.polyval(f, Z); print('  off by', np.percentile(abs(r), [50, 80, 95, 100]).round(4)); return f
for sg in (-1, 1):
    f = foot(sg); c, N = cen(T), nor(T); F = lambda p: np.polyval(f, p[:, 2])
    fc = F(c); sel = (np.sign(c[:, 0]) == sg) & (sg * N[:, 0] > .3) & (abs(c[:, 0]) > .6) & (T[:, :, 1].max(1) > fc - .078) & (T[:, :, 1].min(1) < fc + .03) & (T[:, :, 2].max(1) > -.93) & (T[:, :, 2].min(1) < 1.915)
    T, inn = cut(T, sel, [lambda p: p[:, 2] + .86, lambda p: 1.905 - p[:, 2] - (F(p) - p[:, 1]) * .3, lambda p: p[:, 1] - F(p) + .078, lambda p: F(p) + .03 - p[:, 1]])
    sub, rest = T[inn], T[~inn]; sub, sd = split(sub, np.ones(len(sub), bool), lambda p: p[:, 1] - F(p) + .007)
    sub[sd > 0, :, 6:] = BLACK; sub[sd < 0, :, 6:] = PAINT; T = np.concatenate([rest, sub])

# ---- the dark sill runs to both arches (its ends were torn into teeth), the rear bumper's foot to its arch
c, N = cen(T), nor(T); sideways = abs(N[:, 0]) > .25
sample = cen(T); k = sideways & (abs(c[:, 2]) < .5) & (c[:, 1] > .24) & (c[:, 1] < .32); cu = (T[k][:, :, 6:].mean(1) * S).astype(int); tone = np.median(px[cu[:, 1], cu[:, 0]], 0); print('sill tone', tone)
# (an even dark spot of that tone somewhere in the picture)
box = np.asarray(Image.fromarray(np.clip(abs(px.astype(int) - tone).max(2), 0, 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(17))); yx = np.unravel_index(box[8:-8, 8:-8].argmin(), box[8:-8, 8:-8].shape); SILL = np.array([yx[1] + 8, yx[0] + 8]) / S; print('sill at', SILL * S, px[yx[0] + 8, yx[1] + 8], box.min())
top = lambda p: .3706 - .0141 * (.843 - p[:, 2])
for z0, z1 in ((-.985, .985), (1.690, 2.12)):
    lim = top if z0 < 1.5 else (lambda p: np.full(len(p), .371))
    c, N = cen(T), nor(T); sel = (abs(c[:, 0]) > .55) & (np.sign(c[:, 0]) * N[:, 0] > .2) & (T[:, :, 1].min(1) < .40) & (T[:, :, 2].max(1) > z0) & (T[:, :, 2].min(1) < z1)
    T, inn = cut(T, sel, [lambda p: p[:, 2] - z0, lambda p: z1 - p[:, 2], lambda p: .395 - p[:, 1]])
    sub, rest = T[inn], T[~inn]; sub, sd = split(sub, np.ones(len(sub), bool), lambda p: lim(p) - p[:, 1])
    sub[sd > 0, :, 6:] = SILL; sub[sd < 0, :, 6:] = PAINT; T = np.concatenate([rest, sub])

c, N = cen(T), nor(T); sel = (c[:, 2] > 2.0) & (N[:, 2] > .3) & (T[:, :, 1].min(1) < .395) & (T[:, :, 1].max(1) > .345)
T, inn = cut(T, sel, [lambda p: p[:, 1] - .345, lambda p: .395 - p[:, 1]]); sub, rest = T[inn], T[~inn]; sub, sd = split(sub, np.ones(len(sub), bool), lambda p: .3706 - p[:, 1])
sub[sd > 0, :, 6:] = SILL; sub[sd < 0, :, 6:] = PAINT; T = np.concatenate([rest, sub])
# the black strips round the rear corners, their edges as straight as they are
c, N = cen(T), nor(T); sel = (c[:, 2] > 1.7) & (abs(c[:, 0]) > .60) & ((N[:, 2] > .15) | (np.sign(c[:, 0]) * N[:, 0] > .2)) & (T[:, :, 1].min(1) < .640) & (T[:, :, 1].max(1) > .505)
T, inn = cut(T, sel, [lambda p: p[:, 1] - .505, lambda p: .640 - p[:, 1], lambda p: p[:, 2] - 1.74, lambda p: ax(p) - .628]); sub, rest = T[inn], T[~inn]
fs = [lambda p: p[:, 1] - .533, lambda p: .618 - p[:, 1], lambda p: p[:, 2] - 1.783 - (.618 - p[:, 1]) * .41]
for f in fs: sub, _ = split(sub, np.ones(len(sub), bool), f)
cc = cen(sub); k = np.all([f(cc) > 0 for f in fs], 0); sub[k, :, 6:] = SILL; sub[~k, :, 6:] = PAINT; T = np.concatenate([rest, sub])

# ---- what was left of the scan's own wheels inside the arches
c = cen(T); gone = np.zeros(len(T), bool)
for hz in (-1.352, 1.351):
    r = np.hypot(T[:, :, 2] - hz, T[:, :, 1] - .317).max(1); gone |= (r < .368) & (abs(T[:, :, 0]).min(1) > .5)
print('left of the old wheels', gone.sum()); T = T[~gone]

# ---- the glass: the rear window one smooth pane (a dark six-sided piece of it was still body), its doubled wiper gone
c, N = cen(T), nor(T); cu = (T[:, :, 6:].mean(1) * S).astype(int) % S; dk = px[cu[:, 1], cu[:, 0]].max(1) < 60
gc, gn = cen(glass), nor(glass); area = np.linalg.norm(np.cross(glass[:, 1, :3] - glass[:, 0, :3], glass[:, 2, :3] - glass[:, 0, :3]), axis=1)
rw = (gn[:, 2] > .45) & (gc[:, 2] > 1.75) & (abs(gc[:, 0]) < .66) & (gc[:, 1] > 1.04)
Q = lambda p: np.stack([np.ones(len(p)), p[:, 0] ** 2, p[:, 1], p[:, 1] ** 2, p[:, 0] ** 2 * p[:, 1]], 1)
ta = np.linalg.norm(np.cross(T[:, 1, :3] - T[:, 0, :3], T[:, 2, :3] - T[:, 0, :3]), axis=1)
rw &= (gc[:, 1] > 1.2) & (glass[:, :, 1].max(1) < 1.35) & (gn[:, 1] > .5) & (area > 4e-3)
P0 = np.concatenate([glass[rw][:, :, :3].reshape(-1, 3), T[(N[:, 2] > .4) & dk & (ta > 4e-3) & (c[:, 1] > 1.05) & (c[:, 1] < 1.21) & (abs(c[:, 0]) < .6) & (c[:, 2] > 1.98)][:, :, :3].reshape(-1, 3)])
wt = np.ones(len(P0))
for _ in range(30): fz = np.linalg.lstsq(Q(P0) * wt[:, None], P0[:, 2] * wt, rcond=None)[0]; r = P0[:, 2] - Q(P0) @ fz; wt = 1 / (1 + (r / .004) ** 2)
off = lambda p: p[:, 2] - Q(p) @ fz
rb = off(T[:, :, :3].reshape(-1, 3)).reshape(-1, 3)
pane = dk & (N[:, 2] > .4) & (abs(rb).max(1) < .02) & (T[:, :, 1].min(1) > 1.036) & (abs(c[:, 0]) < .60) & (c[:, 1] < 1.46)
print(P0.round(3)[:60:3].tolist()); print('window fit', np.median(abs(r)).round(4), 'pane from the body', pane.sum()); glass = np.concatenate([glass, T[pane]])
bits = dk & ~pane & (rb.max(1) > -.01) & (rb.max(1) < .06) & (c[:, 1] > 1.057) & (c[:, 1] < 1.16) & (abs(c[:, 0]) < .42) & (c[:, 2] > 1.95); print('bits of the wiper', bits.sum()); T = T[~pane & ~bits]
key = np.unique(np.round(glass[:, :, :3].reshape(-1, 3) * 1e4).astype(int), axis=0, return_inverse=True)[1].reshape(-1, 3)
comp = connected_components(coo_matrix((np.ones(len(key) * 2), (key[:, [0, 1]].ravel(order='F'), key[:, [1, 2]].ravel(order='F'))), (key.max() + 1,) * 2), False)[1][key[:, 0]]
gp = glass[:, :, :3]; ro = off(gp.reshape(-1, 3)).reshape(-1, 3); wip = np.zeros(len(glass), bool)
for k in np.unique(comp):
    m = comp == k; p = gp[m].reshape(-1, 3); lo, hi = p.min(0), p.max(0)
    if lo[2] > 1.9 and lo[1] > 1.03 and 1.07 < hi[1] < 1.2 and abs(p[:, 0]).max() < .5 and np.median(ro[m]) > .003: wip |= m; print('  wiper piece', m.sum(), lo.round(3), hi.round(3), np.median(ro[m]).round(4))
glass, ro = glass[~wip], ro[~wip]; gn = nor(glass); gc = cen(glass)
m = (gn[:, 2] > .3) & (gc[:, 2] > 1.75) & (abs(ro).max(1) < .07) & (gc[:, 1] > 1.03)
p = glass[m][:, :, :3]; dx = 2 * p[..., 0] * (fz[1] + fz[4] * p[..., 1]); dy = fz[2] + 2 * fz[3] * p[..., 1] + fz[4] * p[..., 0] ** 2; nn = np.stack([-dx, -dy, np.ones_like(dx)], -1); nn /= np.linalg.norm(nn, axis=-1)[..., None]
glass[m, :, 3:6] = nn; print('rear pane', m.sum())

# ---- the last pillar silver up to the roof (Martin, 30 Dec 2026: "change the last pillar to be silver up to the roof"): it was black from half way up,
# along a bow in the picture. Between two lines, seen square on to it (u backwards to forwards, y up); the frames of the glass on both sides stay black
for sg in (-1, 1):
    u = lambda p: sg * p[:, 0] * .819 - p[:, 2] * .574
    fore = lambda p: np.interp(p[:, 1], [1.05, 1.195, 1.3295, 1.4656, 1.485], [-.478, -.4888, -.5066, -.5171, -.5186]) - u(p)
    aft = lambda p: u(p) - np.interp(p[:, 1], [1.235, 1.3295, 1.4656, 1.485], [-.5772, -.5791, -.5817, -.5820])
    c, N = cen(T), nor(T); face = sg * N[:, 0] * .574 + N[:, 2] * .819
    near = (sg * c[:, 0] > .48) & (c[:, 2] > 1.55) & (face > .1) & (T[:, :, 1].max(1) > 1.06) & (T[:, :, 1].min(1) < 1.485)
    T, inn = cut(T, near, [lambda p: p[:, 1] - 1.06, lambda p: 1.485 - p[:, 1], lambda p: u(p) + .600, lambda p: -.470 - u(p)]); sub, rest = T[inn], T[~inn]
    for y in (1.195, 1.235, 1.3295, 1.4656): sub, _ = split(sub, np.ones(len(sub), bool), lambda p, y=y: p[:, 1] - y)      # (the lines bend there)
    for f in (fore, aft): sub, _ = split(sub, np.ones(len(sub), bool), f)
    cc = cen(sub); high = cc[:, 1] > 1.235; a, b = fore(cc) > 0, aft(cc) > 0; on = a & b & (high | (u(cc) > -.55)); print('pillar', on.sum())
    sub[on, :, 6:] = PAINT; sub[(~a & (cc[:, 1] < 1.4656)) | (~b & high & (cc[:, 1] < 1.4656)), :, 6:] = BLACK; T = np.concatenate([rest, sub])

# ---- out again: corners that are alike shared
T, glass = drop_thin(T), drop_thin(glass)
def index(T, uv):
    v = T.reshape(-1, 8); v = v[:, :8 if uv else 6]; r = np.c_[np.round(v[:, :3] * 1e5), np.round(v[:, 3:6] * 200), np.round(v[:, 6:] * 65536)]
    _, first, inv = np.unique(r, axis=0, return_index=True, return_inverse=True); return v[first].astype('<f4'), inv.ravel()
blobs = {}
buf = io.BytesIO(); Image.fromarray(px).save(buf, 'JPEG', quality=90, subsampling=0); blobs[0] = buf.getvalue()
buf = io.BytesIO(); em.save(buf, 'PNG', optimize=True); blobs[1] = buf.getvalue()
for name, t in (('body', T), ('glass', glass)):
    p = prims[name]; v, i = index(t, name == 'body'); A = p['attributes']; print(name, len(t), 'triangles', len(v), 'corners')
    def put(k, arr):
        a = J['accessors'][k]; blobs[a['bufferView']] = arr.tobytes(); a['byteOffset'] = 0; a['count'] = arr.size if arr.ndim == 1 else len(arr)
        J['bufferViews'][a['bufferView']].pop('byteStride', None); return a
    a = put(A['POSITION'], v[:, :3]); a['min'], a['max'] = v[:, :3].min(0).tolist(), v[:, :3].max(0).tolist()
    n_ = v[:, 3:6] / np.maximum(np.linalg.norm(v[:, 3:6], axis=1)[:, None], 1e-9); put(A['NORMAL'], n_.astype('<f4'))
    if name == 'body': put(A['TEXCOORD_0'], v[:, 6:8].copy())
    a = J['accessors'][p['indices']]; short = len(v) < 65536; a['componentType'] = 5123 if short else 5125; put(p['indices'], i.astype('<u2' if short else '<u4'))
bin_ = b''
for i, v in enumerate(J['bufferViews']): b = blobs.get(i, view(i)); bin_ += b'\0' * (-len(bin_) % 4); v['byteOffset'] = len(bin_); v['byteLength'] = len(b); bin_ += b
bin_ += b'\0' * (-len(bin_) % 4); J['buffers'][0]['byteLength'] = len(bin_); js = json.dumps(J, separators=(',', ':')).encode(); js += b' ' * (-len(js) % 4)
open(out, 'wb').write(struct.pack('<4sII', b'glTF', 2, 28 + len(js) + len(bin_)) + struct.pack('<I4s', len(js), b'JSON') + js + struct.pack('<I4s', len(bin_), b'BIN\0') + bin_); print('bytes', 28 + len(js) + len(bin_))
