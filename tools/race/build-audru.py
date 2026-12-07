"""Builds src/race/audru.json: the Audru circuit (Porsche Ring, Papsaare by Pärnu), its full 3.2 km course.

Martin 5 Dec 2026: "Audru Circuit under city Pärnu". The lap runs on the circuit's own asphalt, which the Pärnu bake
has as one paved area (public/data/prn/vectors.json `areas`, the Land Board's ETAK road area). The waypoints below are
joined by the cheapest way over that asphalt that keeps to its middle, each point is then moved to the middle between
the two asphalt edges, and the line is smoothed and laid out every 2 m. The output has the shape of src/race/track.json
(Toomemägi's) and pirita.json, so the lap, its gates, the race and the server's checks take it as they are.

The course: of the ways round the circuit's link roads this is the one that measures the official 3.172 km (3177 m here;
the perimeter alone is 1.85 km). The direction: the starting grid's boxes on the pit straight sit north-west of the
line (the air photo of 2025), so the cars start to the south-east and turn left after the line.
Run: python3 tools/race/build-audru.py     (needs numpy, scipy, pillow)
"""
import heapq, json, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage

ROOT = os.path.join(os.path.dirname(__file__), '..', '..')
# in driving order from the start and finish line (world x east, z south, metres from the map's origin)
WAYPOINTS = [(78, 302), (200, 230), (235, 150), (150, 115), (40, 80), (-30, 20), (-20, -30), (80, -110), (150, -165),
             (195, -135), (260, 0), (320, 150), (300, 280), (195, 405), (90, 570), (40, 595), (-35, 540), (-38, 430),
             (-110, 340), (-200, 250), (-290, 80), (-310, -20), (-270, -95), (-235, -70), (-200, 60), (-120, 170), (0, 250)]
X0, Z0, X1, Z1, R = -420.0, -300.0, 420.0, 680.0, 0.5
TRACK_W = 13.0          # where the asphalt is wider than a track (the pit straight is one piece with the pit lane and
                        # the paddock): the lap keeps this far across from the outer edge
STEP = 2.0

areas = json.load(open(os.path.join(ROOT, 'public/data/prn/vectors.json')))['areas']
W, H = int((X1 - X0) / R), int((Z1 - Z0) / R)
im = Image.new('L', (W, H), 0)
dr = ImageDraw.Draw(im)
px = lambda ring: [((x - X0) / R, (z - Z0) / R) for x, z in ring]
for a in areas:
    dr.polygon(px(a['outer']), fill=255)
    for h in a.get('holes', []):
        dr.polygon(px(h), fill=0)
m = np.asarray(im) > 0
dt = ndimage.distance_transform_edt(m) * R
idx = ndimage.distance_transform_edt(~(m & (dt > 2.5)), return_distances=False, return_indices=True)


def snap(p):
    c, r = int((p[0] - X0) / R), int((p[1] - Z0) / R)
    return int(idx[0][r, c]), int(idx[1][r, c])


CAP = TRACK_W / 2
cost = np.where(m, 1 + (CAP - np.minimum(dt, CAP)) ** 2 * 0.6 + np.where(dt > 16, 30, 0), np.inf)
NB = ((1, 0, 1), (-1, 0, 1), (0, 1, 1), (0, -1, 1), (1, 1, 1.414), (1, -1, 1.414), (-1, 1, 1.414), (-1, -1, 1.414))


def path(a, b):
    s, t = snap(a), snap(b)
    dist, prev, pq = {s: 0.0}, {}, [(0.0, s)]
    while pq:
        d, u = heapq.heappop(pq)
        if u == t:
            break
        if d > dist[u]:
            continue
        for dz, dx, l in NB:
            v = (u[0] + dz, u[1] + dx)
            if not (0 <= v[0] < H and 0 <= v[1] < W) or not np.isfinite(cost[v]):
                continue
            nd = d + l * cost[v]
            if nd < dist.get(v, np.inf):
                dist[v] = nd; prev[v] = u; heapq.heappush(pq, (nd, v))
    out = [t]
    while out[-1] != s:
        out.append(prev[out[-1]])
    return [(c * R + X0, r * R + Z0) for r, c in out[::-1]]


def smooth(p, k):
    ker = np.hanning(2 * k + 1); ker /= ker.sum()
    q = np.concatenate([p[-k:], p, p[:k]])
    return np.stack([np.convolve(q[:, i], ker, 'valid') for i in (0, 1)], 1)


def resample(p, step):
    ring = np.vstack([p, p[:1]])
    seg = np.hypot(*np.diff(ring, axis=0).T)
    L = seg.sum(); n = int(round(L / step)); s = np.concatenate([[0], np.cumsum(seg)])
    t = np.arange(n) * L / n
    return np.stack([np.interp(t, s, ring[:, i]) for i in (0, 1)], 1), L


def edge(p, n, far=24.0):
    """how far the asphalt goes from p along n (m)"""
    for d in np.arange(0.0, far, 0.25):
        c, r = int((p[0] + n[0] * d - X0) / R), int((p[1] + n[1] * d - Z0) / R)
        if not (0 <= r < H and 0 <= c < W) or not m[r, c]:
            return d
    return far


def med(v, k=20):
    """the middle value of the points 40 m either way: a link road's mouth does not pull the line into it"""
    q = np.concatenate([v[-k:], v, v[:k]])
    return ndimage.median_filter(q, 2 * k + 1, mode='nearest')[k:-k]


raw = []
for a, b in zip(WAYPOINTS, WAYPOINTS[1:] + WAYPOINTS[:1]):
    raw += path(a, b)[:-1]
p, _ = resample(smooth(np.array(raw), 25), STEP)
# to the middle of the asphalt; where it is wider than a track, TRACK_W / 2 in from the edge the first pass was nearer to
hw = np.zeros(len(p))
for it in range(6):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.hypot(*t.T)[:, None]
    nL = np.stack([t[:, 1], -t[:, 0]], 1)
    ls = med(np.array([edge(q, n) for q, n in zip(p, nL)])); rs = med(np.array([edge(q, -n) for q, n in zip(p, nL)]))
    for i in range(len(p)):
        l, r = ls[i], rs[i]
        if l + r <= TRACK_W + 5:
            off, hw[i] = (l - r) / 2, (l + r) / 2
        else:
            near_left = l < r
            off, hw[i] = ((l - TRACK_W / 2) if near_left else (TRACK_W / 2 - r)), TRACK_W / 2
        p[i] += nL[i] * off * 0.7
    p = smooth(p, 6)
p, L = resample(p, STEP)

# ---- the edges off the air photo (Martin 5 Dec 2026: "make all the track edges smooth, currently there is quite a bit
# of zigzagginess", and later that day, of the painted edge lines: "make them follow the white lines that are visible
# from looking above. they usually arc smoothly and do not do rough edges that much. currently they wander around").
# The map's asphalt outline is drawn by hand in half metre steps; the photo shows the paint. With the photo's mosaic
# given (sys.argv[1], the one tools/race/audru-dress.py reads), the photo is unwrapped along the line for each side
# (a row every 0.5 m, a column every 0.1 m out from the line) and the white edge line is followed through it as one
# way: the inner side of the paint (the white line, a kerb's blocks, the dashes across a link road's mouth), or
# where the grass begins when there is no paint, chosen so that the way never steps sideways more than the paint
# is worth. So a mouth with nothing across it is crossed straight, and a car, a shadow or the Land Board's letters
# on the photo do not pull it aside. What is left is smoothed over some 16 m (readings that stand off it by over
# 0.3 m count for nothing), the line is moved to the middle of the two sides, and that is done again until both
# sides are as far from it: the lap's width is then the same either side and every edge that hangs on it (the halo,
# the painted lines, the kerbs, the cones) is one smooth curve on the photo's own white line.
MOS = np.load(sys.argv[1]) if len(sys.argv) > 1 else None
MX0, MZ0, MRES = -352.0, -232.0, 0.125
SUB, DA = 4, 0.1                      # rows for each lap point, m across a column
DS = np.arange(1.5, 13.0, DA)         # m out from the line
SIG = 16                              # rows (8 m): the smoothing of a side's readings

def ring_smooth(v, k):
    ker = np.hanning(2 * k + 1); ker /= ker.sum()
    return np.convolve(np.concatenate([v[-k:], v, v[:k]]), ker, 'valid')

def frame(p):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.hypot(*t.T)[:, None]
    return t, np.stack([t[:, 1], -t[:, 0]], 1)

def fine(p):
    n = len(p); a = np.arange(n * SUB) / SUB; i0 = a.astype(int); i1 = (i0 + 1) % n; f = (a - i0)[:, None]
    nL = frame(p)[1]
    nn = nL[i0] * (1 - f) + nL[i1] * f
    return p[i0] * (1 - f) + p[i1] * f, nn / np.hypot(*nn.T)[:, None]

def ring_med(v, k):
    return ndimage.median_filter(np.concatenate([v[-k:], v, v[:k]]), 2 * (k // 2) + 1)[k:-k]

def read_side(pc, nn, s, hw_f, stiff):
    """one side's edge at every row: (m from the line, how sure: 1 paint, 0.35 the grass's beginning, 0 nothing)"""
    q = pc[:, None, :] + s * nn[:, None, :] * DS[None, :, None]
    U = np.stack([ndimage.map_coordinates(MF[c], [(q[..., 1] - MZ0) / MRES, (q[..., 0] - MX0) / MRES], order=1, mode='nearest') for c in range(3)], -1)
    r, g, b = U[..., 0], U[..., 1], U[..., 2]; lum = U.mean(-1)
    M, C = lum.shape
    inner = DS[None, :] < (hw_f[:, None] - 1.5)
    base = ring_med(np.array([np.median(lum[a][inner[a]]) for a in range(M)]), 80)        # the tarmac's own light there
    tint = ring_med(np.array([np.median((b - r)[a][inner[a]]) for a in range(M)]), 80)
    grass = ((r - g) > 7) & ((r - b) > 30)
    # (the pit straight's worn line is lighter than the dark tarmac either side of it, not than the middle's: a thin
    # line stands out of what is 0.3 to 1.1 m before it and after it; a new patch's end is lighter than one side only)
    md = ndimage.median_filter(lum, size=(1, 9), mode='nearest')
    ridge = lum - np.maximum(np.concatenate([np.repeat(md[:, :1], 7, 1), md[:, :-7]], 1), np.concatenate([md[:, 7:], np.repeat(md[:, -1:], 7, 1)], 1))
    white = (~grass) & ((lum - base[:, None] > 26) | (ridge > 14))
    faint = (~grass) & (~white) & (lum - base[:, None] > 15)                                 # (a thin or worn line, blurred in the photo)
    blue = (~grass) & (~white) & (((b - r) - tint[:, None]) > 12) & (lum > base[:, None] - 25)
    tar = (~grass) & (~white) & (~blue) & (~faint)
    before = np.zeros((M, C), np.float32)
    for k in (1, 2, 3): before[:, k:] += tar[:, :-k]                                        # tarmac in the 0.3 m before
    S = np.maximum(ndimage.maximum_filter1d(((white | blue) & (before >= 2.5)).astype(np.float32), 3, axis=1),
                   ndimage.maximum_filter1d(np.maximum((faint & (before >= 2.5)) * 0.7, (grass & (before >= 2.5)) * 0.35).astype(np.float32), 3, axis=1))
    # (a light strip with something black within the next metre is the foot of a wall and its shadow, not a line: along
    # the pit wall the worn edge line runs 1.75 m before the wall's light foot)
    dark = (lum < base[:, None] - 55).astype(np.float32)
    foot = ndimage.maximum_filter1d(np.concatenate([dark[:, 6:], np.zeros((M, 6), np.float32)], 1), 11, axis=1) > 0     # dark 0.1 to 1.1 m on
    S = np.where(foot, S * 0.5, S)                                                           # (still an edge where there is no other: a belt barrier close behind a line)
    cost = -S + np.clip(np.abs(DS[None, :] - hw_f[:, None]) - 1.5, 0, None) * 0.25            # (not far from where the edge was taken to be)
    idx = np.concatenate([np.arange(M // 2, M), np.arange(M), np.arange(0, M // 2)])        # the ring: twice round, the middle kept
    cst = cost[idx]; R = len(idx)
    acc = np.zeros((R, C), np.float32); bk = np.zeros((R, C), np.int8); acc[0] = cst[0]
    for a in range(1, R):
        prev = acc[a - 1]; best = prev.copy(); arg = np.zeros(C, np.int8)
        for dl in (-1, 1):
            sh = np.full(C, np.inf, np.float32)
            if dl == 1: sh[1:] = prev[:-1] + stiff
            else: sh[:-1] = prev[1:] + stiff
            m_ = sh < best; best = np.where(m_, sh, best); arg = np.where(m_, dl, arg)
        acc[a] = best + cst[a]; bk[a] = arg
    path = np.zeros(R, int); path[-1] = int(np.argmin(acc[-1]))
    for a in range(R - 1, 0, -1): path[a - 1] = path[a] - bk[a, path[a]]
    pth = path[M - M // 2:2 * M - M // 2]
    return DS[pth].astype(float), S[np.arange(M), pth].astype(float)

def ring_fit(v, w):
    k = SIG * 4
    g = lambda x: ndimage.gaussian_filter1d(np.concatenate([x[-k:], x, x[:k]]), SIG, mode='nearest')[k:-k]
    w = w + 0.02
    for it in range(5):
        sm = g(v * w) / g(w)
        w = np.where(np.abs(v - sm) > 0.3, 0.02, w)
    return g(v * w) / g(w)

def sides(p, hw, stiff):
    pc, nn = fine(p); hw_f = np.repeat(hw, SUB)
    l, r = (ring_fit(*read_side(pc, nn, s, hw_f, stiff)) for s in (1, -1))
    return frame(p)[1], l.reshape(-1, SUB).mean(1), r.reshape(-1, SUB).mean(1)

if MOS is not None:
    MF = [MOS[..., c].astype(np.float32) for c in range(3)]
    hw = np.full(len(p), TRACK_W / 2)
    # (what a step of one column sideways costs, a row on the paint being worth 1; and how much the line itself is
    # smoothed, in points either way. The first line, down the middle of the map's asphalt, leans into every mouth
    # and crossing, and seen from a leaning line a straight white line bends: so the first passes follow the paint
    # loosely and straighten the line a good deal, the last ones hold to what is then a steady distance)
    PASSES = [(0.4, 8)] * 4 + [(0.6, 4)] * 3 + [(1.0, 2)] * 6
    for it, (stiff, k) in enumerate(PASSES):
        nL, l, r = sides(p, hw, stiff)
        print('pass', it, 'the two sides differ by', round(float(np.abs(l - r).mean()), 3), 'm on average, at most', round(float(np.abs(l - r).max()), 2), 'at', int(np.argmax(np.abs(l - r))), file=sys.stderr)
        if it == len(PASSES) - 1: break
        p = smooth(p + nL * ((l - r) / 2)[:, None], k)
        n0 = len(p); p, L = resample(p, STEP)
        hw = np.interp(np.arange(len(p)) * n0 / len(p), np.arange(n0 + 1), np.append((l + r) / 2, (l[0] + r[0]) / 2))
    hw = np.clip((l + r) / 2, 4.0, 9.0)
    if os.environ.get('LOOK'): np.save(os.environ['LOOK'], np.stack([p[:, 0], p[:, 1], l, r], 1))
else:
    t, nL = frame(p)
    hw = np.minimum(TRACK_W / 2, np.minimum(med(np.array([edge(q, n) for q, n in zip(p, nL)])), med(np.array([edge(q, -n) for q, n in zip(p, nL)])))) - 0.3
    hw = ring_smooth(hw, 10)
# the direction (Martin's onboard video, 5 Dec 2026: the pit wall is on the right at the line): from the line to the
# north-west along the pit straight, so the points drawn the other way round are turned
p, hw = p[::-1].copy(), hw[::-1].copy()
# the line: point 0 where the painted start and finish line crosses, 10 m before the gantry, ahead of the grid's boxes
# (the air photo unwrapped along the lap: E 526190.6, N 6473630.6; the line first taken, 240 m back at the pit
# building's other end, was another painted bar)
i0 = int(np.argmin(np.hypot(p[:, 0] + 109.36, p[:, 1] - 169.40)))
p, hw = np.roll(p, -i0, 0), np.roll(hw, -i0)
n = len(p)
at = lambda x, z: int(np.argmin(np.hypot(p[:, 0] - x, p[:, 1] - z)))
out = {
    'name': 'Audru',
    'length': round(float(L), 1),
    'pts': [[round(float(x), 2), round(float(z), 2)] for x, z in p],
    'hw': [round(float(max(4.0, v)), 2) for v in hw],
    # three split times: the far end of the west side, the end of the east straight, out of the north loop into the infield
    # (the circuit's own sectors, S1 1277 m, S2 972 m, S3 923 m: Martin 7 Dec 2026)
    'checkpoints': [at(125.07, 541.1), at(35.65, -73.41)],
    # where a visit starts (Martin 5 Dec 2026, a blue line he drew across the lap on the big map: "create a new spawn
    # point ... not the arrow, but the blue line"): on the short straight before the last corner, 404 m before the line
    # (x 203, z 226). It was on the pit straight, 150 m before the line
    'spawn': n - int(404 / STEP),
}
json.dump(out, open(os.path.join(ROOT, 'src/race/audru.json'), 'w'), separators=(',', ':'))
print('length', out['length'], 'points', n, 'checkpoints', out['checkpoints'], 'spawn', out['spawn'], 'hw', round(min(out['hw']), 1), round(max(out['hw']), 1))
