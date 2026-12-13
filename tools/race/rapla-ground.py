"""The Rapla kart track's real tilt in the baked map squares (Martin 13 Dec 2026: "is there some realistic measured
tilt/camber in the corners?", then "if you put the real tilt, then also make sure to tilt the surface so it looks good").

The real track falls to the inside of every one of its eleven corners, 1.0 to 2.3 % on average and 3.6 % at most (2.1
degrees, the north-west hairpin), and 0.5 to 1 % to one side on the straights; the whole lap rises and falls 1.3 m.
Three Land Board lidar flights (2020, 2022, 2024) give the same crossfall within 0.2 %, and the 1 m terrain model
agrees with them to 0.1 %. The map has the track as a road, so the bake levelled it from side to side like a street
(tools/bake/terrain.py grade_roads): the middle was right to a centimetre, the tilt was gone and the edges stood up to
17 cm off the real ground, with steps of up to 40 cm where the levelled band ended on the grass.

Here the track's own surface is fitted to the lidar's ground points on the tarmac (the three flights together, each
moved to the 2024 flight's height: about 8 points a square metre) as a smooth ribbon along the lap: at every quarter
metre of the middle line a height, a crossfall, a slight crown (the middle is 1 to 2 cm proud of the edges) and the
slope along the lap, from the points within a few metres along it, the nearer the heavier. Each 2 m height node of the
map on the track takes that ribbon's height; so do the nodes up to EXT past each white line, on the ribbon carried
straight on, so that the tarmac's edge and the kerbs lie in one plane with the track and the crease to the verge sits
back on the grass (a crease under the edge zigzags on a 2 m grid). Over the next BLEND metres that turns into the
lidar's own ground (the mean of the ground points within R_MEAN of the node), which is kept out to BESIDE from the
line and fades into what the map has over FADE. Trees in the changed strip are put back on the ground.

The surface classes are not touched (src/world/rpl/kart.js stamps them as the squares load). The game must not level
the lap's shoulders after this: levelTrackShoulders is off in Rapla as in Pärnu (src/main.js).

Run again after any new bake of the track's squares (1_0 and 1_1):

  python3 tools/race/rapla-ground.py [check] [cache dir, /tmp/rapla-ground]

It fetches the six lidar tiles (about 220 MB, needs laspy[lazrs]) into the cache dir once, prints each corner's tilt in
the lidar and in the map before and after, and writes public/data/rpl/sec. `check` only prints.
"""
import gzip
import json
import os
import struct
import sys
import urllib.request

import numpy as np
from scipy import ndimage
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/rpl')
E0, N0 = 548400.0, 6543000.0      # the map's origin (tools/bake/config.py, CITY rapla)
SHEETS = (542548, 543548)         # 1 km lidar sheets the track lies on
FLIGHTS = ('2024_tava', '2022_mets', '2020_tava')     # the first is the one the others are moved to
STEP = 0.25                       # m between the ribbon's stations along the lap
INSET = 0.3                       # m inside each white line: the tarmac's lidar points (off the kerbs and the grass)
ALONG, SIGMA = 5.0, 2.0           # m along the lap that a station's fit reaches, and how fast the points' weight falls
EXT, BLEND = 2.0, 3.0             # m past each white line on the ribbon carried on, then turning into the lidar's ground
BESIDE, FADE = 9.0, 4.0           # m past the line that take the lidar's ground, and the fade into the map beyond
R_MEAN = 0.9                      # m: off the track a node's height is the mean of the lidar's ground points this near

args = [a for a in sys.argv[1:] if a != 'check']
CHECK = 'check' in sys.argv[1:]
CACHE = args[0] if args else '/tmp/rapla-ground'
meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SN, SDFN = meta['surface']['n'], meta['sdf']['n']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HRES = SIZE / (HN - 1)
lap = json.load(open(os.path.join(ROOT, 'src/race/rapla.json')))
P, HW = np.array(lap['pts'], float), np.array(lap['hw'], float)
N = len(P)


# ---- the lidar's ground points round the track: x, z (the map's), height, one array a flight
def ground(flight):
    os.makedirs(CACHE, exist_ok=True)
    f = f'{CACHE}/ground_{flight}.npy'
    if not os.path.exists(f):
        import laspy
        out = []
        for sheet in SHEETS:
            laz = f'{CACHE}/{sheet}_{flight}.laz'
            if not os.path.exists(laz):
                kind = flight.split('_')[1]
                url = (f'https://geoportaal.maaruum.ee/index.php?lang_id=1&plugin_act=otsing&page_id=614&dl=1&kaardiruut={sheet}'
                       f'&andmetyyp=lidar_laz_{kind}&f={sheet}_{flight}.laz')
                print('fetching', url)
                urllib.request.urlretrieve(url, laz)
            l = laspy.read(laz)
            x, z, h, c = np.asarray(l.x) - E0, N0 - np.asarray(l.y), np.asarray(l.z), np.asarray(l.classification)
            m = (c == 2) & (x > P[:, 0].min() - 60) & (x < P[:, 0].max() + 60) & (z > P[:, 1].min() - 60) & (z < P[:, 1].max() + 60)
            out.append(np.stack([x[m], z[m], h[m]], 1))
        np.save(f, np.concatenate(out))
    return np.load(f)


# ---- the lap's middle line, a station every STEP: place, half width, the way it runs, its right-hand side
seg = np.hypot(*(np.roll(P, -1, 0) - P).T)
cum = np.r_[0, np.cumsum(seg)]
LEN = cum[-1]
NS = int(round(LEN / STEP))
sd = np.arange(NS) * LEN / NS
Pc, HWc = np.r_[P, P[:1]], np.r_[HW, HW[:1]]
C = np.stack([np.interp(sd, cum, Pc[:, 0]), np.interp(sd, cum, Pc[:, 1])], 1)
HWS = np.interp(sd, cum, HWc)
k8 = int(round(2.0 / STEP))
T = np.roll(C, -k8, 0) - np.roll(C, k8, 0)               # (over 4 m: the lap's own points are 2 m apart)
T /= np.hypot(T[:, 0], T[:, 1])[:, None]
RIGHT = np.stack([-T[:, 1], T[:, 0]], 1)                 # x east, z south: the right of travel
hd = np.unwrap(np.arctan2(T[:, 1], T[:, 0]))
KAP = np.angle(np.exp(1j * (np.roll(hd, -k8) - np.roll(hd, k8)))) / (2 * k8 * LEN / NS)      # 1/m, a right turn positive
stree = cKDTree(C)


def onlap(xy):
    """each point's station, its metres to the right of the middle line and its metres past the white line (below 0: on the track)"""
    d, k = stree.query(xy)
    s = ((xy - C[k]) * RIGHT[k]).sum(1)
    return k, s, d - HWS[k]


# ---- the flights together, each moved to the first one's height (their own difference on the tarmac)
def profile(g):
    """a flight's mean height on the tarmac along the lap, over 10 m of it at each station"""
    k, s, e = onlap(g[:, :2])
    m = e < -INSET
    run = lambda v: ndimage.uniform_filter1d(v, int(10 / STEP) + 1, mode='wrap')
    return run(np.bincount(k[m], g[m, 2], NS)) / np.maximum(run(np.bincount(k[m], minlength=NS).astype(float)), 1e-9)


G = []
for n, fl in enumerate(FLIGHTS):
    g = ground(fl)
    if n == 0:
        base = profile(g)
    else:
        dz = np.median(profile(g) - base)
        print(f'the {fl[:4]} flight lies {dz * 100:+.1f} cm from the {FLIGHTS[0][:4]} one on the tarmac: moved to it')
        g = g + [0, 0, -dz]
    G.append(g)
G = np.concatenate(G)
gk, gs, ge = onlap(G[:, :2])
tar = ge < -INSET
print(f'lidar ground points: {len(G)} round the track, {int(tar.sum())} on the tarmac ({tar.sum() / (2 * (HWS - INSET).mean() * LEN):.1f} a square metre)')

# ---- the ribbon: at each station height a, crossfall b (to the right, m/m), crown c and the slope along the lap
order = np.argsort(gk[tar])
tk, ts, th = gk[tar][order], gs[tar][order], G[tar, 2][order]
first = np.searchsorted(tk, np.arange(NS + 1))
A_, B_, C_ = np.zeros(NS), np.zeros(NS), np.zeros(NS)
left = np.zeros(NS)
W = int(round(ALONG / STEP))
for j in range(NS):
    idx = np.concatenate([np.arange(first[q % NS], first[q % NS + 1]) for q in range(j - W, j + W + 1)])
    u = (((tk[idx] - j + NS // 2) % NS) - NS // 2) * STEP
    w = np.sqrt(np.exp(-0.5 * (u / SIGMA) ** 2))
    s, h = ts[idx], th[idx]
    M = np.stack([np.ones(len(idx)), s, s * s, u], 1)
    co = np.linalg.lstsq(M * w[:, None], h * w, rcond=None)[0]
    A_[j], B_[j], C_[j] = co[0], co[1], co[2]
    near = np.abs(u) <= 1.0
    left[j] = np.sqrt(np.mean((h[near] - M[near] @ co) ** 2)) if near.sum() > 5 else np.nan
print(f'the ribbon leaves {np.nanmedian(left) * 100:.1f} cm (rms) of the points\' heights over, {np.nanmax(left) * 100:.1f} cm at its worst station; '
      f'the crown at the white lines {np.median(C_ * HWS ** 2) * 100:.1f} cm on the median')


def ribbon(k, s):
    """the ribbon's height at station k, s metres to the right; past a white line carried on straight"""
    se = np.clip(s, -HWS[k], HWS[k])
    return A_[k] + B_[k] * se + C_[k] * se * se + (B_[k] + 2 * C_[k] * se) * (s - se)


# ---- the squares the lap's strip lies in, as one grid of height nodes
REACH = BESIDE + FADE + 1
sxs = range(int(np.floor((P[:, 0].min() - HW.max() - REACH - G0) / SIZE)), int(np.floor((P[:, 0].max() + HW.max() + REACH - G0) / SIZE)) + 1)
szs = range(int(np.floor((P[:, 1].min() - HW.max() - REACH - G0) / SIZE)), int(np.floor((P[:, 1].max() + HW.max() + REACH - G0) / SIZE)) + 1)
X0, Z0 = G0 + sxs[0] * SIZE, G0 + szs[0] * SIZE
raw = {}
Hq = np.zeros((len(szs) * (HN - 1) + 1, len(sxs) * (HN - 1) + 1), '<u2')
for a, sx in enumerate(sxs):
    for b, sz in enumerate(szs):
        d = raw[sx, sz] = gzip.open(f'{OUT}/sec/{sx}_{sz}.kvs').read()
        Hq[b * (HN - 1):b * (HN - 1) + HN, a * (HN - 1):a * (HN - 1) + HN] = np.frombuffer(d, '<u2', HN * HN, 32).reshape(HN, HN)
H = Hq * Q + OFF
nz, nx = H.shape
gx, gz = X0 + np.arange(nx) * HRES, Z0 + np.arange(nz) * HRES
cx = np.nonzero((gx >= P[:, 0].min() - HW.max() - REACH) & (gx <= P[:, 0].max() + HW.max() + REACH))[0]
cz = np.nonzero((gz >= P[:, 1].min() - HW.max() - REACH) & (gz <= P[:, 1].max() + HW.max() + REACH))[0]
NX_, NZ_ = np.meshgrid(gx[cx], gz[cz])
nodes = np.stack([NX_.ravel(), NZ_.ravel()], 1)
nk, ns, ne = onlap(nodes)

# off the track: the mean of the lidar's ground points round each node (sums on a 0.25 m grid, then a disc)
F = 0.25
fx0, fz0 = gx[cx[0]] - 2, gz[cz[0]] - 2
fw, fh = int((gx[cx[-1]] - fx0 + 2) / F) + 1, int((gz[cz[-1]] - fz0 + 2) / F) + 1
pc, pr = np.round((G[:, 0] - fx0) / F).astype(int), np.round((G[:, 1] - fz0) / F).astype(int)
m = (pc >= 0) & (pc < fw) & (pr >= 0) & (pr < fh)
sm, cn = np.zeros((fh, fw)), np.zeros((fh, fw))
np.add.at(sm, (pr[m], pc[m]), G[m, 2])
np.add.at(cn, (pr[m], pc[m]), 1)
rr = int(R_MEAN / F)
yy, xx = np.mgrid[-rr:rr + 1, -rr:rr + 1]
disc = (xx * xx + yy * yy <= (R_MEAN / F) ** 2).astype(float)
sm, cn = ndimage.convolve(sm, disc, mode='constant'), ndimage.convolve(cn, disc, mode='constant')
ir, ic = np.round((nodes[:, 1] - fz0) / F).astype(int), np.round((nodes[:, 0] - fx0) / F).astype(int)
have = cn[ir, ic] >= 6
old = H[np.ix_(cz, cx)].ravel()
verge = np.where(have, sm[ir, ic] / np.maximum(cn[ir, ic], 1), old)          # (no ground points, under a roof or thick trees: the map's own)

smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
w_rib = smooth((EXT + BLEND - ne) / BLEND)                  # 1 on the track and EXT past the line, 0 from EXT + BLEND
w_new = smooth((BESIDE + FADE - ne) / FADE)                 # 1 out to BESIDE, 0 from BESIDE + FADE
new = w_rib * ribbon(nk, ns) + (1 - w_rib) * verge
new = old + w_new * (new - old)
ch = np.abs(new - old)
on = ne <= 0
print(f'heights: {int((ch > 0.005).sum())} nodes change ({int(on.sum())} of them on the track), {int((ch > 0.05).sum())} by over 5 cm, '
      f'{int((ch > 0.15).sum())} by over 15 cm, most {ch.max() * 100:.0f} cm; nodes in the strip without lidar ground: {int(((w_new > 0) & (w_rib < 1) & ~have).sum())}')
H2 = H.copy()
H2[np.ix_(cz, cx)] = new.reshape(NX_.shape)
Hq2 = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2')
Hq2 = np.where(np.abs(H2 - H) > 0.004, Hq2, Hq)              # (a node that does not change keeps its stored value)
H2 = Hq2 * Q + OFF                                           # as the game will read it


def bil(Hh, x, z):
    fx, fz = (np.asarray(x) - X0) / HRES, (np.asarray(z) - Z0) / HRES
    c, r = np.clip(np.floor(fx).astype(int), 0, nx - 2), np.clip(np.floor(fz).astype(int), 0, nz - 2)
    u, v = fx - c, fz - r
    return (Hh[r, c] * (1 - u) + Hh[r, c + 1] * u) * (1 - v) + (Hh[r + 1, c] * (1 - u) + Hh[r + 1, c + 1] * u) * v


# ---- what it comes to: the map's ground against the ribbon across the track, and each corner's tilt
lat = np.linspace(-1, 1, 9)
for name, Hh in (('before', H), ('after', H2)):
    d = np.stack([bil(Hh, C[:, 0] + RIGHT[:, 0] * HWS * f, C[:, 1] + RIGHT[:, 1] * HWS * f) - ribbon(np.arange(NS), HWS * f) for f in lat], 1)
    print(f'the map\'s ground from the ribbon, white line to white line, {name}: {np.sqrt((d ** 2).mean()) * 100:.1f} cm (rms), '
          f'most {np.abs(d).max() * 100:.1f} cm; at the lines themselves {np.sqrt((d[:, [0, -1]] ** 2).mean()) * 100:.1f} cm, most {np.abs(d[:, [0, -1]]).max() * 100:.1f} cm')


def tilt(Hh):
    """the map's crossfall at each station: a line through its ground at nine places from line to line, m/m to the right"""
    s = HWS[:, None] * lat[None] * 0.92
    h = np.stack([bil(Hh, C[:, 0] + RIGHT[:, 0] * s[:, i], C[:, 1] + RIGHT[:, 1] * s[:, i]) for i in range(len(lat))], 1)
    sc = s - s.mean(1, keepdims=True)
    return (sc * (h - h.mean(1, keepdims=True))).sum(1) / (sc ** 2).sum(1)


t0, t1 = tilt(H), tilt(H2)
inc = np.abs(KAP) > 1 / 75
lab = np.where(inc, np.sign(KAP), 0)
runs, cur = [], None
start = int(np.argmax(lab == 0))
for q in range(NS):
    j = (start + q) % NS
    if lab[j] != 0 and cur and cur[0] == lab[j] and (j - cur[2]) % NS <= int(8 / STEP):
        cur[2] = j
    elif lab[j] != 0:
        cur = [lab[j], j, j]
        runs.append(cur)
print('corner: lap m, turn, tightest radius | tilt to the inside, % (mean, peak): lidar | map before | map after')
n = 0
for d, a, b in runs:
    span = np.arange(a, a + (b - a) % NS + 1) % NS
    turn = np.degrees(np.sum(KAP[span]) * LEN / NS)
    if abs(turn) < 25:
        continue
    n += 1
    v = [-np.sign(turn) * x[span] * 100 for x in (B_, t0, t1)]
    print(f'  T{n:<2d} {sd[a]:4.0f}-{sd[b]:4.0f} m {"right" if turn > 0 else "left "} {abs(turn):3.0f} deg {1 / np.abs(KAP[span]).max():3.0f} m | '
          f'{v[0].mean():4.1f} {v[0].max():4.1f} | {v[1].mean():4.1f} {v[1].max():4.1f} | {v[2].mean():4.1f} {v[2].max():4.1f}')
print(f'  straights (sideways fall, mean of its size): lidar {np.abs(B_[~inc]).mean() * 100:.1f} % | before {np.abs(t0[~inc]).mean() * 100:.1f} % | after {np.abs(t1[~inc]).mean() * 100:.1f} %')
print(f'  the whole lap, the map\'s tilt from the lidar\'s: before {np.sqrt(((t0 - B_) ** 2).mean()) * 100:.2f} % (rms), after {np.sqrt(((t1 - B_) ** 2).mean()) * 100:.2f} %')

if CHECK:
    sys.exit()
changed = 0
for a, sx in enumerate(sxs):
    for b, sz in enumerate(szs):
        d = raw[sx, sz]
        hq = np.ascontiguousarray(Hq2[b * (HN - 1):b * (HN - 1) + HN, a * (HN - 1):a * (HN - 1) + HN]).tobytes()
        new_d = d[:32] + hq + d[32 + len(hq):]
        # trees stand on the ground as it is now (x, height, z first of six values each)
        nv, nt = struct.unpack_from('<2I', d, 16)
        o_t = 32 + len(hq) + SN * SN + SDFN * SDFN + nv * 15
        tr = np.frombuffer(new_d, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
        if nt:
            g0, g1 = bil(H, tr[:, 0], tr[:, 2]), bil(H2, tr[:, 0], tr[:, 2])
            inb = (tr[:, 0] >= X0) & (tr[:, 0] <= gx[-1]) & (tr[:, 2] >= Z0) & (tr[:, 2] <= gz[-1])
            mv = inb & (np.abs(g1 - g0) > 0.03)
            tr[mv, 1] += (g1 - g0)[mv]
            if mv.any():
                print(f'  {sx},{sz}: {int(mv.sum())} trees follow the ground')
                new_d = new_d[:o_t] + tr.astype('<f4').tobytes() + new_d[o_t + nt * 24:]
        if new_d != d:
            assert len(new_d) == len(d)
            open(f'{OUT}/sec/{sx}_{sz}.kvs', 'wb').write(gzip.compress(new_d, 6))
            changed += 1
print('squares changed', changed)
