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
# of zigzagginess"): the map's asphalt outline is drawn by hand in half metre steps, the photo shows the paint. With
# the photo's mosaic given (sys.argv[1], the one tools/race/audru-dress.py reads), each side's edge is read off it at
# every point (the white line's outer side, or where the grass begins), the gaps (link roads' mouths, the pit
# straight's wide asphalt) are bridged, both are smoothed over some 25 m, and the line is moved to their middle: the
# lap's width is then the same either side and every edge that hangs on it (the halo, the laid tarmac, the lines,
# the kerbs) is one smooth curve.
MOS = np.load(sys.argv[1]).astype(np.int16) if len(sys.argv) > 1 else None
MX0, MZ0, MRES = -352.0, -232.0, 0.125
DD = np.arange(1.5, 12.0, 0.125)

def photo_edge(q, t, n):
    al = np.array([-0.5, -0.25, 0, 0.25, 0.5])
    pts = q[None, None, :] + n[None, None, :] * DD[:, None, None] + t[None, None, :] * al[None, :, None]
    c = np.median(MOS[np.clip(((pts[..., 1] - MZ0) / MRES).astype(int), 0, MOS.shape[0] - 1), np.clip(((pts[..., 0] - MX0) / MRES).astype(int), 0, MOS.shape[1] - 1)], axis=1)
    r, g, b = c[:, 0], c[:, 1], c[:, 2]
    lum = (r + g + b) / 3; base = np.median(lum[:16]); tint = np.median((b - r)[:16])
    grass = ((r - g) > 7) & ((r - b) > 30)
    paint = (~grass) & ((lum - base > 28) | (((b - r) - tint > 12) & (lum > base - 25)))
    e = next((k for k in range(len(DD) - 12) if grass[k:k + 12].mean() > 0.75), -1)
    if e < 0: return np.nan
    k1 = next((k for k in range(min(e + 4, len(DD) - 1), max(e - 24, 0), -1) if paint[k]), -1)
    if k1 < 0: return DD[e] - 0.3
    k0 = k1
    while k0 - 1 >= 0 and (paint[k0 - 1] or (k0 - 2 >= 0 and paint[k0 - 2])) and k1 - k0 < 16: k0 -= 1      # (the whole band: a kerb lies outside the edge)
    return DD[k0] + 0.2

def ring_fill(v):
    ok = ~np.isnan(v); i = np.arange(len(v))
    return np.interp(i, np.concatenate([i[ok] - len(v), i[ok], i[ok] + len(v)]), np.tile(v[ok], 3))

def ring_smooth(v, k):
    ker = np.hanning(2 * k + 1); ker /= ker.sum()
    return np.convolve(np.concatenate([v[-k:], v, v[:k]]), ker, 'valid')

def frame(p):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.hypot(*t.T)[:, None]
    return t, np.stack([t[:, 1], -t[:, 0]], 1)

def sides(p):
    t, nL = frame(p)
    out = []
    for s in (1, -1):
        v = np.array([photo_edge(q, tt, s * nn) for q, tt, nn in zip(p, t, nL)])
        v[v > TRACK_W / 2 + 2.5] = np.nan                      # (wider than a track: a mouth or the pit straight)
        m5 = ndimage.median_filter(np.concatenate([ring_fill(v)[-5:], ring_fill(v), ring_fill(v)[:5]]), 11, mode='nearest')[5:-5]
        v = np.where(np.abs(v - m5) > 1.0, np.nan, v)          # (a stray reading: a car, a shadow)
        # (a link road's mouth: where its corner rounds away the grass begins a metre or three further out for 10 to
        # 30 m, and the edge bulged into every mouth. What stands out of the readings 60 m round it for under 44 m
        # is no edge: the lowest then the highest of 22 points takes such bumps off and keeps a hairpin's wide exit)
        f = ring_fill(v); k = 11
        q = np.concatenate([f[-2 * k:], f, f[:2 * k]])
        op = ndimage.grey_opening(q, size=2 * k + 1, mode='nearest')[2 * k:-2 * k]
        v = np.where(f > op + 0.3, np.nan, v)
        out.append(ring_smooth(ring_fill(v), 12))
    return nL, out[0], out[1]

if MOS is not None:
    for it in range(3):
        nL, l, r = sides(p)
        p = smooth(p + nL * ((l - r) / 2)[:, None], 5)
        p, L = resample(p, STEP)
    nL, l, r = sides(p)
    hw = np.clip((l + r) / 2, 4.5, TRACK_W / 2 + 1.5)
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
    'checkpoints': [at(-200, 250), at(318, 180), at(-30, 5)],
    # where a visit starts: on the pit straight, 150 m before the line
    'spawn': n - int(150 / STEP),
}
json.dump(out, open(os.path.join(ROOT, 'src/race/audru.json'), 'w'), separators=(',', ':'))
print('length', out['length'], 'points', n, 'checkpoints', out['checkpoints'], 'spawn', out['spawn'], 'hw', round(min(out['hw']), 1), round(max(out['hw']), 1))
