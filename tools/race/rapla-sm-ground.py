"""The Rapla supermoto gravel loop's real ground in the baked map square (Martin 14 Dec 2026: "review the lidar data to
get the actual angles of the gravel track etc ... there is quite a heavy banking in the first transition that comes from
the tarmac track").

The loop is no road to the map, so the bake did not level it; but the bake's ground is the Land Board's 1 m terrain model
sampled at the map's 2 m nodes, and a supermoto track's shapes are a few metres long: a tabletop's faces, the lip of a
3 m hump, a banked bend 6 m wide. Against the lidar's own ground points (the 2024 flight and the 2022 leaf-off one,
2 a square metre here) the map stood 14 cm off across the gravel (rms), 29 cm at one place in twenty and 95 cm at the
sharpest hump, and the banked bends were nearly flat across: the first one off the tarmac rises 4.2 % to its outside on
average and 11 % at most in the lidar (1.5 and 5 in the map), the right hander in the wood 4.5 and 8.5 % (0.1 and 0.5),
and the left hander between them falls 5 % to its outside. After: 5 cm (rms), 11 cm, 35 cm, and the bends' banking
within half a percent of the lidar's; the six jumps stand 0.4 to 1.6 m over the ground round them, within 10 cm.

Here every 2 m node within NEAR of the gravel's middle line is fitted to the lidar: the node heights that, read between
the nodes as the game reads them, lie nearest to the lidar's ground on a half-metre grid (least squares, with a slight
pull towards a smooth sheet where the points are few). That is the best a 2 m grid can hold. It fades into the map's own
ground over FADE, and it leaves the kart track's strip alone (tools/race/rapla-ground.py: its ribbon and the 2 m past
its lines; from KART_FROM to KART_TO past a white line this tool takes over, where both are the lidar's own ground).
Trees in the changed ground are put back on it.

Run it after tools/race/rapla-ground.py (so after any new bake of square 1_1), once: in the fading strip a second run
moves the ground a little further towards the lidar. Then run tools/race/rapla-supermoto.py, which reads the bridge's
ground from the map.

  python3 tools/race/rapla-sm-ground.py [check] [cache dir, /tmp/rapla-ground]

It fetches four lidar tiles (about 130 MB, needs laspy[lazrs]) into the cache dir once, prints the loop's banking and
its jumps in the lidar and in the map before and after, and writes public/data/rpl/sec/1_1.kvs. `check` only prints.
"""
import gzip
import json
import os
import struct
import sys
import urllib.request

import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import lsqr
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/rpl')
E0, N0 = 548400.0, 6543000.0      # the map's origin (tools/bake/config.py, CITY rapla)
SHEETS = (542548, 543548)
FLIGHTS = ('2024_tava', '2022_mets')      # the first is the one the other is moved to
F = 0.5                           # m, the lidar's ground gathered on this grid
NEAR, FADE = 11.0, 5.0            # m from the gravel's middle line fitted in full, and the fade into the map beyond
KART_FROM, KART_TO = 4.0, 6.5     # m past the kart track's white line: nothing of this tool before, all of it after
EVEN = 0.5                        # how far each fitted node goes towards the mean of the nodes round it (Martin: "even out a touch")
TIDY_ALONG, TIDY_TILT, TIDY_OUT = 0.8, 1.5, 3.5   # m: the heights evened along the course, the tilt, and the ease past the borders
SMOOTH = 0.15                     # the pull towards a smooth sheet (a node's height against its four neighbours' mean)
SX, SZ = 1, 1                     # the map square that has all of the loop

args = [a for a in sys.argv[1:] if a != 'check']
CHECK = 'check' in sys.argv[1:]
CACHE = args[0] if args else '/tmp/rapla-ground'
meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SN, SDFN = meta['surface']['n'], meta['sdf']['n']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HRES = SIZE / (HN - 1)
X0, Z0 = G0 + SX * SIZE, G0 + SZ * SIZE
sm_ = json.load(open(os.path.join(ROOT, 'src/race/raplasm.json')))
P, PL, PR = np.array(sm_['pts'], float), np.array(sm_['L'], float), np.array(sm_['R'], float)
G_A, G_B = int(sm_['gravel'][0]), int(sm_['deck']['from'])          # the gravel's own points: off the tarmac to the bridge's foot
lap = json.load(open(os.path.join(ROOT, 'src/race/rapla.json')))
KP, KHW = np.array(lap['pts'], float), np.array(lap['hw'], float)
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))

# ---- the box the work is done in: the loop and what fades round it, on the map's nodes
GP = P[G_A:G_B + 1]
c0, c1 = int(np.floor((GP[:, 0].min() - NEAR - FADE - X0) / HRES)), int(np.ceil((GP[:, 0].max() + NEAR + FADE - X0) / HRES))
r0, r1 = int(np.floor((GP[:, 1].min() - NEAR - FADE - Z0) / HRES)), int(np.ceil((GP[:, 1].max() + NEAR + FADE - Z0) / HRES))
assert c0 > 0 and r0 > 0 and c1 < HN - 1 and r1 < HN - 1, 'the loop reaches the square\'s edge'
nx, nz = c1 - c0 + 1, r1 - r0 + 1
BX0, BZ0 = X0 + c0 * HRES, Z0 + r0 * HRES
BX1, BZ1 = BX0 + (nx - 1) * HRES, BZ0 + (nz - 1) * HRES


# ---- the lidar's ground on a half-metre grid over the box (each flight's own mean a cell, the second moved to the first)
def flight(fl):
    os.makedirs(CACHE, exist_ok=True)
    f = f'{CACHE}/sm_{fl}.npy'
    if not os.path.exists(f):
        import laspy
        out = []
        for sheet in SHEETS:
            laz = f'{CACHE}/{sheet}_{fl}.laz'
            if not os.path.exists(laz):
                kind = fl.split('_')[1]
                url = (f'https://geoportaal.maaruum.ee/index.php?lang_id=1&plugin_act=otsing&page_id=614&dl=1&kaardiruut={sheet}'
                       f'&andmetyyp=lidar_laz_{kind}&f={sheet}_{fl}.laz')
                print('fetching', url)
                urllib.request.urlretrieve(url, laz)
            l = laspy.read(laz)
            x, z, h, c = np.asarray(l.x) - E0, N0 - np.asarray(l.y), np.asarray(l.z), np.asarray(l.classification)
            m = (c == 2) & (x > BX0 - 2) & (x < BX1 + 2) & (z > BZ0 - 2) & (z < BZ1 + 2)
            out.append(np.stack([x[m], z[m], h[m]], 1))
        np.save(f, np.concatenate(out))
    return np.load(f)


fw, fh = int(round((BX1 - BX0) / F)) + 1, int(round((BZ1 - BZ0) / F)) + 1      # cells centred on the half metres from the box's corner
sums, cnts = [], []
for fl in FLIGHTS:
    g = flight(fl)
    ix, iz = np.round((g[:, 0] - BX0) / F).astype(int), np.round((g[:, 1] - BZ0) / F).astype(int)
    m = (ix >= 0) & (ix < fw) & (iz >= 0) & (iz < fh)
    s, n = np.zeros((fh, fw)), np.zeros((fh, fw))
    np.add.at(s, (iz[m], ix[m]), g[m, 2])
    np.add.at(n, (iz[m], ix[m]), 1)
    sums.append(s)
    cnts.append(n)
both = (cnts[0] > 0) & (cnts[1] > 0)
dz = float(np.median((sums[1] / np.maximum(cnts[1], 1) - sums[0] / np.maximum(cnts[0], 1))[both]))
print(f'the {FLIGHTS[1][:4]} flight lies {dz * 100:+.1f} cm from the {FLIGHTS[0][:4]} one: moved to it')
cnt = cnts[0] + cnts[1]
have = cnt > 0
lid = np.where(have, (sums[0] + sums[1] - dz * cnts[1]) / np.maximum(cnt, 1), np.nan)
print(f'lidar ground points in the box: {int(cnt.sum())} ({cnt.sum() / ((BX1 - BX0) * (BZ1 - BZ0)):.1f} a square metre), '
      f'{100 * (1 - have.mean()):.0f} % of the half-metre cells without one')

# ---- how much of the lidar each node takes: all of it near the gravel's line, none on the kart track's own strip
fine = np.concatenate([np.linspace(GP[i], GP[i + 1], 5)[:-1] for i in range(len(GP) - 1)] + [GP[-1:]])
gtree = cKDTree(fine)
kfine = np.concatenate([np.linspace(KP[i], KP[(i + 1) % len(KP)], 9)[:-1] for i in range(len(KP))])
khw = np.concatenate([np.linspace(KHW[i], KHW[(i + 1) % len(KP)], 9)[:-1] for i in range(len(KP))])
ktree = cKDTree(kfine)


def weight(x, z):
    xy = np.stack([np.ravel(x), np.ravel(z)], 1)
    d = gtree.query(xy)[0]
    dk, kk = ktree.query(xy)
    return (smooth((NEAR + FADE - d) / FADE) * smooth((dk - khw[kk] - KART_FROM) / (KART_TO - KART_FROM))).reshape(np.shape(x))


gx, gz = BX0 + np.arange(nx) * HRES, BZ0 + np.arange(nz) * HRES
NXg, NZg = np.meshgrid(gx, gz)
W = weight(NXg, NZg)

# ---- the fit: node heights whose reading between the nodes lies nearest the lidar's cells
raw = gzip.open(f'{OUT}/sec/{SX}_{SZ}.kvs').read()
Hq = np.frombuffer(raw, '<u2', HN * HN, 32).reshape(HN, HN)
H = Hq * Q + OFF
old = H[r0:r1 + 1, c0:c1 + 1]
cz, cx = np.nonzero(have)
px, pz = BX0 + cx * F, BZ0 + cz * F
fx, fz = (px - BX0) / HRES, (pz - BZ0) / HRES
c, r = np.clip(np.floor(fx).astype(int), 0, nx - 2), np.clip(np.floor(fz).astype(int), 0, nz - 2)
u, v = fx - c, fz - r
rows = np.repeat(np.arange(len(px)), 4)
cols = np.stack([r * nx + c, r * nx + c + 1, (r + 1) * nx + c, (r + 1) * nx + c + 1], 1).ravel()
vals = np.stack([(1 - u) * (1 - v), u * (1 - v), (1 - u) * v, u * v], 1).ravel()
A = sparse.csr_matrix((vals, (rows, cols)), (len(px), nx * nz))
b = lid[cz, cx]
# (the pull: each inner node against its four neighbours' mean; a node with no lidar round it is held by this alone)
ii = (np.arange(1, nz - 1)[:, None] * nx + np.arange(1, nx - 1)[None]).ravel()
Lr = np.repeat(np.arange(len(ii)), 5)
Lc = np.stack([ii, ii - 1, ii + 1, ii - nx, ii + nx], 1).ravel()
Lv = np.tile([1, -.25, -.25, -.25, -.25], len(ii)) * SMOOTH
Lp = sparse.csr_matrix((Lv, (Lr, Lc)), (len(ii), nx * nz))
x0 = old.ravel()
sol = lsqr(sparse.vstack([A, Lp]), np.r_[b - A @ x0, -(Lp @ x0)], atol=1e-8, btol=1e-8, iter_lim=4000)[0]
fit = (x0 + sol).reshape(nz, nx)
# (evened out a touch: the fit holds every stone's worth of the lidar, a car's wheel is not a motocross bike's; each
# node half way to the mean of its 6 m round it, which takes a tenth off a jump's top and a third off its sharpest face)
fit = fit + EVEN * (ndimage.convolve(fit, np.array([[1, 2, 1], [2, 4, 2], [1, 2, 1]]) / 16, mode='nearest') - fit)
# ---- tidied (Martin, the same evening: "the gravel track, make it more smoother regarding the bumps on the track and also
# on the edges. however do keep all the banking"): across the gravel the ground becomes one even curve from border to
# border at each point of the course (a parabola fitted to the fitted ground between the borders: its height, its tilt
# and its hollow, so a bend's banking and a berm's dish stay and a lump on one side goes), those three evened along the
# course over a metre or two (a jump keeps its shape and nine tenths of its height, a ripple goes); past the borders it
# eases back into the fitted ground over TIDY_OUT. Towards the bridge's foot the tilt goes to none, so the deck's level
# edge meets level ground ("the bridge is horizontal with its edge ... make the ends meet"). The fit is between the
# borders only: a berm falls away past its crest, and a fit over half a metre more took a third off a bend's banking.
def boxbil(Hb, x, z):
    fx, fz = (np.asarray(x, float) - BX0) / HRES, (np.asarray(z, float) - BZ0) / HRES
    c, r = np.clip(np.floor(fx).astype(int), 0, nx - 2), np.clip(np.floor(fz).astype(int), 0, nz - 2)
    u, v = fx - c, fz - r
    return (Hb[r, c] * (1 - u) + Hb[r, c + 1] * u) * (1 - v) + (Hb[r + 1, c] * (1 - u) + Hb[r + 1, c + 1] * u) * v


ci = np.arange(G_A, G_B + 1)
ct = P[np.minimum(ci + 1, len(P) - 1)] - P[ci - 1]
ct /= np.hypot(ct[:, 0], ct[:, 1])[:, None]
cl = np.stack([ct[:, 1], -ct[:, 0]], 1)                       # (to the left)
cwl, cwr = np.hypot(*(PL[ci] - P[ci]).T), np.hypot(*(PR[ci] - P[ci]).T)
cc = np.zeros((len(ci), 3))
for k in range(len(ci)):
    d = np.linspace(-cwr[k] + 0.3, cwl[k] - 0.3, 13)             # (between the borders only: a berm falls away past its crest)
    hh = boxbil(fit, P[ci[k], 0] + cl[k, 0] * d, P[ci[k], 1] + cl[k, 1] * d)
    cc[k] = np.polyfit(d, hh, 2)
cc[:, 2] = ndimage.gaussian_filter1d(cc[:, 2], TIDY_ALONG, mode='nearest')
cc[:, 1] = ndimage.gaussian_filter1d(cc[:, 1], TIDY_TILT, mode='nearest')
cc[:, 0] = ndimage.gaussian_filter1d(cc[:, 0], TIDY_TILT, mode='nearest')
cc[:, :2] *= smooth((len(ci) - 1 - np.arange(len(ci))) / 10.0)[:, None]       # (level at the bridge's foot)
ctree = cKDTree(P[ci])
nodes = np.stack([NXg.ravel(), NZg.ravel()], 1)
_, k1 = ctree.query(nodes)
# (each node's place along the course to a fraction of a point, and its distance to the left of the line there)
ka, kb = np.clip(k1 - 1, 0, len(ci) - 1), np.clip(k1 + 1, 0, len(ci) - 1)
seg = P[ci[kb]] - P[ci[ka]]
sl = np.maximum(np.hypot(seg[:, 0], seg[:, 1]), 1e-6)
u_ = np.clip(((nodes - P[ci[ka]]) * seg).sum(1) / sl ** 2, 0, 1)
kf = ka + u_ * (kb - ka)
at = lambda v: np.interp(kf, np.arange(len(ci)), v)
base = np.stack([at(P[ci, 0]), at(P[ci, 1])], 1)
lf = np.stack([at(cl[:, 0]), at(cl[:, 1])], 1)
dd = ((nodes - base) * lf).sum(1)
past = np.where(dd >= 0, dd - at(cwl), -dd - at(cwr))         # m past the border on its side
dc = np.clip(dd, -at(cwr) - 1.0, at(cwl) + 1.0)
ruled = at(cc[:, 2]) + at(cc[:, 1]) * dc + at(cc[:, 0]) * dc * dc
tw = smooth(1 - (past - 0.5) / TIDY_OUT) * smooth((kf - 2) / 6.0)      # (and in from the kart track's side over a few metres)
tw = tw * (np.hypot(*(nodes - base).T) < np.abs(dd) + 1.5)    # (not past the course's two ends)
tidy = fit.ravel() + tw * (ruled - fit.ravel())
print(f'tidied: {int((np.abs(tidy - fit.ravel()) > 0.03).sum())} nodes by over 3 cm, most {np.abs(tidy - fit.ravel()).max() * 100:.0f} cm')
fit = tidy.reshape(nz, nx)
new = old + W * (fit - old)
H2 = H.copy()
H2[r0:r1 + 1, c0:c1 + 1] = new
Hq2 = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2')
Hq2 = np.where(np.abs(H2 - H) > 0.004, Hq2, Hq)              # (a node that does not change keeps its stored value)
H2 = Hq2 * Q + OFF                                           # as the game will read it
ch = np.abs(H2 - H)
print(f'heights: {int((ch > 0.005).sum())} nodes change, {int((ch > 0.05).sum())} by over 5 cm, {int((ch > 0.15).sum())} by over 15 cm, most {ch.max() * 100:.0f} cm')


def bil(Hh, x, z):
    fx, fz = (np.asarray(x, float) - X0) / HRES, (np.asarray(z, float) - Z0) / HRES
    c, r = np.clip(np.floor(fx).astype(int), 0, HN - 2), np.clip(np.floor(fz).astype(int), 0, HN - 2)
    u, v = fx - c, fz - r
    return (Hh[r, c] * (1 - u) + Hh[r, c + 1] * u) * (1 - v) + (Hh[r + 1, c] * (1 - u) + Hh[r + 1, c + 1] * u) * v


lidf = lid.copy()
hole = np.isnan(lidf)
lidf[hole] = lidf[tuple(ndimage.distance_transform_edt(hole, return_distances=False, return_indices=True))][hole]


def lidar(x, z):
    fx, fz = (np.asarray(x, float) - BX0) / F, (np.asarray(z, float) - BZ0) / F
    c, r = np.clip(np.floor(fx).astype(int), 0, fw - 2), np.clip(np.floor(fz).astype(int), 0, fh - 2)
    u, v = fx - c, fz - r
    return (lidf[r, c] * (1 - u) + lidf[r, c + 1] * u) * (1 - v) + (lidf[r + 1, c] * (1 - u) + lidf[r + 1, c + 1] * u) * v


# ---- what it comes to: the gravel between its borders, its banking and its jumps
idx = np.arange(G_A, G_B + 1)
ts = np.linspace(0.08, 0.92, 11)
bx = PL[idx, 0][:, None] + (PR[idx, 0] - PL[idx, 0])[:, None] * ts
bz = PL[idx, 1][:, None] + (PR[idx, 1] - PL[idx, 1])[:, None] * ts
full = weight(bx, bz) > 0.98                                 # (the first metres by the kart track are that tool's)
hl = lidar(bx, bz)
for name, Hh in (('before', H), ('after', H2)):
    d = (bil(Hh, bx, bz) - hl)[full]
    print(f'the map\'s ground from the lidar\'s between the gravel\'s borders, {name}: {np.sqrt((d ** 2).mean()) * 100:.1f} cm (rms), '
          f'{np.percentile(np.abs(d), 95) * 100:.0f} cm at one place in twenty, most {np.abs(d).max() * 100:.0f} cm')
wid = np.hypot(PR[idx, 0] - PL[idx, 0], PR[idx, 1] - PL[idx, 1])
sc = (ts - 0.5)[None] * wid[:, None]


def cross(h):
    """the fall across the gravel at each point, m/m, rising to the right of travel positive"""
    return (sc * (h - h.mean(1, keepdims=True))).sum(1) / (sc ** 2).sum(1)


tan = P[(idx + 2) % len(P)] - P[idx - 2]
hd = np.unwrap(np.arctan2(tan[:, 1], tan[:, 0]))
kap = np.gradient(ndimage.uniform_filter1d(hd, 5))           # rad a point (a metre): a right turn positive (x east, z south)
tl, t0, t1 = cross(hl), cross(bil(H, bx, bz)), cross(bil(H2, bx, bz))
runs, cur = [], None
for j in range(len(idx)):
    s = np.sign(kap[j]) if abs(kap[j]) > 1 / 40 else 0
    if s and cur and cur[0] == s and j - cur[2] <= 6:
        cur[2] = j
    elif s:
        cur = [s, j, j]
        runs.append(cur)
print('bend: course points, turn, tightest radius | banking, % up to the outside (mean, most): lidar | map before | map after')
n = 0
for s, a, b_ in runs:
    turn = np.degrees(kap[a:b_ + 1].sum())
    if abs(turn) < 30:
        continue
    n += 1
    vv = [-s * x[a:b_ + 1] * 100 for x in (tl, t0, t1)]       # (a right turn's outside is the left: a fall to the right is banking)
    print(f'  B{n:<2d} {idx[a]:3d}-{idx[b_]:3d} {"right" if s > 0 else "left "} {abs(turn):3.0f} deg {1 / np.abs(kap[a:b_ + 1]).max():3.0f} m | '
          f'{vv[0].mean():5.1f} {vv[0].max():5.1f} | {vv[1].mean():5.1f} {vv[1].max():5.1f} | {vv[2].mean():5.1f} {vv[2].max():5.1f}')
# (jumps: the middle line's height over a line drawn under it from 9 m before to 9 m after)
mid = [lidar(P[idx, 0], P[idx, 1]), bil(H, P[idx, 0], P[idx, 1]), bil(H2, P[idx, 0], P[idx, 1])]
base = ndimage.minimum_filter1d(ndimage.uniform_filter1d(mid[0], 3), 19)
base = ndimage.uniform_filter1d(base, 9)
up = mid[0] - base
print('jump: course point of its top | height over the ground round it, m: lidar | map before | map after | steepest face up, down (lidar, after), %')
j = 0
while j < len(idx):
    if up[j] > 0.45:
        k = j
        while k + 1 < len(idx) and up[k + 1] > 0.2:
            k += 1
        t = j + int(np.argmax(up[j:k + 1]))
        a, b_ = max(0, t - 9), min(len(idx) - 1, t + 9)
        g0, g2 = np.diff(mid[0][a:b_ + 1]) * 100, np.diff(mid[2][a:b_ + 1]) * 100
        print(f'  {idx[t]:3d} ({P[idx[t], 0]:.0f}, {P[idx[t], 1]:.0f}) | {mid[0][t] - base[t]:.2f} | {mid[1][t] - base[t]:.2f} | {mid[2][t] - base[t]:.2f} | '
              f'{g0.max():.0f} {-g0.min():.0f}, {g2.max():.0f} {-g2.min():.0f}')
        j = k + 1
    else:
        j += 1

if CHECK:
    sys.exit()
hq = np.ascontiguousarray(Hq2).tobytes()
new_d = raw[:32] + hq + raw[32 + len(hq):]
# trees stand on the ground as it is now (x, height, z first of six values each)
nv, nt = struct.unpack_from('<2I', raw, 16)
o_t = 32 + len(hq) + SN * SN + SDFN * SDFN + nv * 15
tr = np.frombuffer(new_d, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
if nt:
    g0, g1 = bil(H, tr[:, 0], tr[:, 2]), bil(H2, tr[:, 0], tr[:, 2])
    mv = np.abs(g1 - g0) > 0.03
    tr[mv, 1] += (g1 - g0)[mv]
    if mv.any():
        print(f'  {int(mv.sum())} trees follow the ground')
        new_d = new_d[:o_t] + tr.astype('<f4').tobytes() + new_d[o_t + nt * 24:]
if new_d != raw:
    assert len(new_d) == len(raw)
    open(f'{OUT}/sec/{SX}_{SZ}.kvs', 'wb').write(gzip.compress(new_d, 6))
    print('square written')
