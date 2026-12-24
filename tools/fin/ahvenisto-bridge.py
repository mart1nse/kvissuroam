#!/usr/bin/env python3
"""The bridge of the Ahvenisto lap at its own length, the ground under it open to the slopes on both sides.

Martin, 24 Dec 2026, driving the lower road to the bridge: "open the land up on both sides under the bridge as in the video so
that the construction of the posts more visible". The bake cuts the lower road through as a trench 0.8 m past its edges and
puts a deck of 22 m over it, so what stands beside the road is a wall. The laser scans have the ground there: level at the
road's height to some 10 m from its middle, then slopes up to the deck's ends, 18 m from the middle on one side and 15 on
the other. Here, from both scans' ground returns (the ones off the deck itself left out, which the scans class as ground):

- the deck (vectors.json) reaches over the slopes, stations FROM to TO of the lap, on the lap's own heights; it is a span
  over land (`land: 1`): its top keeps the photo by a picture of its own (ortho/top), the ground under it is painted as ground;
- the map square's heights under it and RIM m to its sides are the scans', nearest to the returns with as little bend as they
  allow, never less than CLEAR m under the deck's top. The road below to LOW_KEEP m past its edges, and every cell that has a
  part of the road above outside the deck, keep their heights to the last centimetre;
- what was tarmac under the deck is bare earth to a wheel (GRAVEL) but the road below, and earth with thin dry grass in the
  photo, darker towards the deck's middle; the road below is painted there again (roadtex.js, its areas say `under`).

  FIN_SRC=<pack> python3 tools/fin/ahvenisto-bridge.py [check]        (needs laspy[lazrs]; a few seconds)

After bake.py, tools/bake/under_decks.py, ahvenisto-photo.py and ahvenisto-earth.py. A second run changes the heights and the
deck by nothing and leaves the photo as it is (deckTops says it is painted). `check` only prints. Then ortho-ktx2.mjs,
ahvenisto-grass.py and tools/race/track-woods.py ahvenisto, as after ahvenisto-earth.py, and life.py's bake (the model stands on this ground).
"""
import gzip, json, math, os, struct, sys
import cv2
import numpy as np
from PIL import Image
from scipy import sparse
from scipy.sparse.linalg import spsolve
from shapely import contains_xy, distance, points
from shapely.geometry import LineString, Polygon
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, H0, N0, lidar

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
SQ, TILE = (0, 1), '0_1_1_1'      # the map square that has all of it, and its photo tile
FROM, TO = 545, 563               # the lap's stations the deck lies between (2 m each)
RIM = 7.0                         # m past the deck's sides the ground is read anew
LOW_KEEP = 0.1                    # m past the lower road's edges whose cells keep their ground
WALL = 1.2                        # m over the road: a corner of its cells higher than that stood on the trench's edge
CLEAR = 0.95                      # m under the deck's top: the slab with its girder (`bridge` in tools/fin/blender/life.py)
OFF_DECK = 0.9                    # m: a return nearer than this under the deck's top is the deck's own
WIDER = 2.8                       # m the real deck reaches past the lap's on one side: its returns there are no ground
SCANS = (20, 26)
REACH, NOISE = 1.6, (0.3, 0.06)   # m: how far a return moves the sheet; how far off the sheet one counts for less, at first and settled
GRASS, PAVED, GRAVEL = 0, 1, 2
check = 'check' in sys.argv

meta = json.load(open(f'{HML}/meta.json')); G0, SIZE = meta['sector']['grid0'], meta['sector']['size']
Q, OFF = meta['height']['scale'], meta['height']['offset']
V = json.load(open(f'{HML}/vectors.json')); S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json'))
L_, R_, N = np.array(S['L'], float), np.array(S['R'], float), len(S['L']); MID = (L_ + R_) / 2
piece = lambda a, b, out=0.0: unary_union([Polygon([L_[i % N], L_[(i + 1) % N], R_[(i + 1) % N], R_[i % N]]).buffer(0.02) for i in range(a, b)]).buffer(out)
low = piece(S['lower'] - 40, S['lower'] + 40)

# ---- the deck: the lap's middle and its heights at the two sides (src/world/data.js: the first is the side at +hw)
deck = next(d for d in V['decks'] if d.get('n') == 'Ahvenisto'); hw = deck['hw']
deck['pts'] = [[round(MID[i][0], 2), round(MID[i][1], 2), round(S['y'][i] + S['tilt'][i] * hw, 2), round(S['y'][i] - S['tilt'][i] * hw, 2)] for i in range(FROM, TO + 1)]
deck['rs'] = [3] * len(deck['pts']); deck['land'] = 1; deck['nr'] = 1
P = np.array(deck['pts']); d = np.gradient(P[:, :2], axis=0); d /= np.hypot(*d.T)[:, None]; side = np.c_[-d[:, 1], d[:, 0]] * hw
span = Polygon([*(P[:, :2] + side), *(P[::-1, :2] - side[::-1])]).buffer(0)
road = unary_union([piece(FROM - 40, FROM), piece(TO, TO + 40)]).buffer(0.6).difference(span.buffer(0.02))      # the road above, off the deck
line = LineString(P[:, :2])


def top(x, z):                                               # the deck's top over (or level with) a point
    x, z = np.asarray(x, float), np.asarray(z, float); best = np.full(x.shape, 1e9); y = np.zeros(x.shape)
    for k in range(len(P) - 1):
        a, b = P[k], P[k + 1]; e = b[:2] - a[:2]; l = np.hypot(*e); t = np.clip(((x - a[0]) * e[0] + (z - a[1]) * e[1]) / l ** 2, 0, 1)
        o = np.hypot(x - a[0] - e[0] * t, z - a[1] - e[1] * t); f = np.clip((hw - ((x - a[0]) * -e[1] + (z - a[1]) * e[0]) / l) / (2 * hw), 0, 1)
        w = o < best; best[w] = o[w]; y[w] = ((a[2] + (a[3] - a[2]) * f) * (1 - t) + (b[2] + (b[3] - b[2]) * f) * t)[w]
    return y


# ---- the square, and which of its nodes are free: under the deck and beside it, less every corner of a cell that has a part of either road
f = f'{HML}/sec/{SQ[0]}_{SQ[1]}.kvs'
raw = bytearray(gzip.decompress(open(f, 'rb').read())); hn, sn = struct.unpack('<2I', raw[4:12]); res = SIZE / (hn - 1); m = SIZE / sn
ox, oz = G0 + SQ[0] * SIZE, G0 + SQ[1] * SIZE
Y0 = np.frombuffer(raw, '<u2', hn * hn, 32).reshape(hn, hn).astype(float) * Q + OFF
surf = np.frombuffer(raw, 'u1', sn * sn, 32 + hn * hn * 2).reshape(sn, sn).copy()
nx, nz = np.meshgrid(ox + np.arange(hn) * res, oz + np.arange(hn) * res)
bx = [int((v - o) / res) for v, o in zip(span.buffer(RIM + 6).bounds, (ox, oz, ox, oz))]
box = (slice(bx[1], bx[3] + 2), slice(bx[0], bx[2] + 2))


def corners(shape):                                          # the corners of every 2 m cell the shape has a part of
    n = np.zeros((hn, hn), bool)
    for j in range(box[0].start, box[0].stop):
        for i in range(box[1].start, box[1].stop):
            x, z = ox + i * res, oz + j * res
            if Polygon([(x, z), (x + res, z), (x + res, z + res), (x, z + res)]).intersects(shape): n[j:j + 2, i:i + 2] = True
    return n


lowc = corners(low.buffer(LOW_KEEP))
lowy = np.array([S['y'][int(np.argmin(np.hypot(*(MID[S['lower'] - 40:S['lower'] + 40] - (a_, b_)).T))) + S['lower'] - 40] for a_, b_ in zip(nx[lowc], nz[lowc])])
lowc[lowc] = Y0[lowc] < lowy + WALL                          # (a corner up on the old cut's edge is the bank's, not the road's)
still = corners(road) | lowc
free = contains_xy(LineString(line.coords[1:-1]).buffer(hw + RIM), nx, nz) & ~still
under = contains_xy(span, nx, nz)

# ---- the scans' ground there, without the deck
g = np.concatenate([(lambda a, c: a[c == 2])(*lidar(k)[:2]) for k in SCANS]); x, z, y = g[:, 0] - E0, N0 - g[:, 1], g[:, 2] - H0
k = contains_xy(span.buffer(RIM + 8), x, z); x, z, y = x[k], z[k], y[k]


def frame(x, z):                                             # metres along the deck, and across it (over 0 the side at +hw)
    t = np.atleast_1d(line.project(points(x, z))); q0, c, q1 = [np.array([(q.x, q.y) for q in line.interpolate(np.clip(t + d_, 0, line.length))]) for d_ in (-0.5, 0, 0.5)]
    e = q1 - q0; e /= np.hypot(*e.T)[:, None]
    return t, (x - c[:, 0]) * -e[:, 1] + (z - c[:, 1]) * e[:, 0]


t_, o_ = frame(x, z)
# (the real deck reaches WIDER m further on one side than the lap's own rails)
deckpts = (y > top(x, z) - OFF_DECK) & (contains_xy(span.buffer(0.8), x, z) | contains_xy(span.buffer(WIDER), x, z) & (t_ > 3) & (t_ < line.length - 3))
x, z, y, t_, o_ = [q[~deckpts] for q in (x, z, y, t_, o_)]; real = len(x)
# no return comes from right under the deck: the slopes run straight across there, from the one side's returns to the other's
jj, ii = np.nonzero(free & under); tn, on_ = frame(nx[jj, ii], nz[jj, ii]); flank = []
for s_ in (-1, 1):
    w = (o_ * s_ > hw - 0.9) & (o_ * s_ < hw + 3.4) & (t_ > 0) & (t_ < line.length); r = (tn[:, None] - t_[w][None]) / 0.9; k = np.exp(-r * r) + 1e-9 * np.exp(-r * r / 16)
    A0, A1, A2 = k.sum(1), (k * r).sum(1), (k * r * r).sum(1) + 0.05 * k.sum(1); B0, B1 = (k * y[w]).sum(1), (k * r * y[w]).sum(1); flank += [(A2 * B0 - A1 * B1) / (A0 * A2 - A1 * A1), float(o_[w].mean())]
a = (on_ - flank[1]) / (flank[3] - flank[1])
x, z, y = np.r_[x, nx[jj, ii]], np.r_[z, nz[jj, ii]], np.r_[y, flank[0] * (1 - a) + flank[2] * a]
u, v = (x - ox) / res, (z - oz) / res; i, j = u.astype(int), v.astype(int); a, b = u - i, v - j
corn = [(0, 0, (1 - a) * (1 - b)), (0, 1, a * (1 - b)), (1, 0, (1 - a) * b), (1, 1, a * b)]


def sheet(Y, free):
    """the heights of the free nodes: nearest to the returns, bent as little as that allows, from the nodes that stay"""
    idx = np.full((hn, hn), -1); idx[free] = np.arange(free.sum()); rows, cols, vals, rhs, r0 = [], [], [], [], 0

    def put(J, I, w, r, b_):
        n = idx[J, I]; go = n >= 0; w = np.broadcast_to(w, r.shape)
        rows.append(r[go]); cols.append(n[go]); vals.append(w[go]); np.add.at(b_, r[~go] - r[0], -w[~go] * Y[J, I][~go])
    # (a cell that hangs from the road above says nothing of the slope below it: its far corners would dive to make up for the near ones)
    use = np.any([free[j + dj, i + di] for dj, di, _ in corn], 0) & ~np.any([upper[j + dj, i + di] & (w > 1e-6) for dj, di, w in corn], 0); n0 = int(use.sum()); b_ = y[use].copy()
    for dj, di, w in corn: put(j[use] + dj, i[use] + di, w[use], np.arange(n0), b_)
    rhs.append(b_); r0 = n0; stiff = math.sqrt((REACH / res) ** 4 * res * res / 2.2)
    for form in ([(0, -1, 1), (0, 0, -2), (0, 1, 1)], [(-1, 0, 1), (0, 0, -2), (1, 0, 1)], [(0, 0, 1.41), (0, 1, -1.41), (1, 0, -1.41), (1, 1, 1.41)]):
        J, I = np.mgrid[1:hn - 1, 1:hn - 1]; J, I = J.ravel(), I.ravel()
        # (across the deck's end the road above and the slope under it are two levels: no bend asked between them)
        has = np.any([free[J + dj, I + di] for dj, di, _ in form], 0) & ~np.any([upper[J + dj, I + di] for dj, di, _ in form], 0)
        J, I = J[has], I[has]; b_ = np.zeros(len(J))
        for dj, di, c in form: put(J + dj, I + di, c * stiff, r0 + np.arange(len(J)), b_)
        rhs.append(b_); r0 += len(J)
    A = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(r0, int(free.sum()))); B = np.concatenate(rhs); W = np.ones(r0)
    for tol in np.geomspace(*NOISE, 10).tolist() + [NOISE[1]] * 10:
        h = spsolve((A.T @ A.multiply(W[:, None])).tocsc(), A.T @ (W * B)); W[:n0] = np.where(np.nonzero(use)[0] < real, np.minimum(1, tol / np.maximum(np.abs((A @ h - B)[:n0]), 1e-6)), 4)
    out = Y.copy(); out[free] = h
    return out


upper = corners(road) & ~lowc
Y1 = sheet(Y0, free); lid = top(nx, nz) - CLEAR
Y1 = np.where(free & under, np.minimum(Y1, lid), Y1); Y1[free] = np.round((Y1[free] - OFF) / Q) * Q + OFF
assert (Y1[still] == Y0[still]).all()
read = lambda Y, x, z: (lambda u, v: (lambda i, j: (Y[j, i] * (1 - u + i) + Y[j, i + 1] * (u - i)) * (1 - v + j) + (Y[j + 1, i] * (1 - u + i) + Y[j + 1, i + 1] * (u - i)) * (v - j))(u.astype(int), v.astype(int)))((np.asarray(x) - ox) / res, (np.asarray(z) - oz) / res)

print(f' deck: stations {FROM} to {TO}, {line.length:.1f} m; {int(deckpts.sum())} returns off it left out, {real} of the ground read')
print(f' heights: {int((np.abs(Y1 - Y0) > 0.004).sum())} nodes changed, {np.abs(Y1 - Y0).max():.2f} m at most; returns off the ground: {np.median(np.abs(read(Y0, x, z) - y)[:real][contains_xy(span.buffer(RIM), x, z)[:real]]) * 100:.0f} cm before, {np.median(np.abs(read(Y1, x, z) - y)[:real][contains_xy(span.buffer(RIM), x, z)[:real]]) * 100:.0f} now (medians)')
print(' along the deck, m from its start: the deck, the ground under its two sides and its middle')
for t in np.arange(0, line.length + 0.1, 2):
    p = line.interpolate(t); q = line.interpolate(min(t + 0.5, line.length)); r = line.interpolate(max(t - 0.5, 0)); e = np.array([q.x - r.x, q.y - r.y]); e /= np.hypot(*e)
    at = [(p.x - e[1] * o, p.y + e[0] * o) for o in (-4.5, 0, 4.5)]
    print(f'   {t:4.0f}  {float(top(p.x, p.y)):5.2f}   ' + '  '.join(f'{float(read(Y1, *c)):5.2f} ({float(read(Y0, *c)):5.2f})' for c in at))

# ---- the wheels: no tarmac under the deck but the road below, and where the ground comes up to it
cx, cz = np.meshgrid(ox + (np.arange(sn) + 0.5) * m, oz + (np.arange(sn) + 0.5) * m)
inside = contains_xy(span.buffer(0.8), cx, cz); gap = np.full((sn, sn), -9.0); gap[inside] = top(cx[inside], cz[inside]) - read(Y1, cx[inside], cz[inside])
open_ = inside & (gap > 0.5) & ~contains_xy(low.buffer(0.3), cx, cz)
print(f' surface: {int((open_ & (surf == PAVED)).sum())} m2 of tarmac under the deck are earth now')
surf[open_ & (surf == PAVED)] = GRAVEL

# ---- the photo: the deck's top cut out for the span, the ground painted under it
tiles = V.setdefault('deckTops', {}); done = TILE in tiles
if not done and not check:
    img = Image.open(f'{HML}/ortho/{TILE}.jpg').convert('RGB'); px = img.size[0]; tr = SIZE / 2 / px; tx, tz = ox + SIZE / 2, oz + SIZE / 2; img = np.asarray(img).copy()
    c0, r0, c1, r1 = [int(math.floor((v - o) / tr)) + e for v, o, e in zip(span.bounds, (tx, tz, tx, tz), (-4, -4, 5, 5))]
    os.makedirs(f'{HML}/ortho/top', exist_ok=True); Image.fromarray(img[r0:r1, c0:c1]).save(f'{HML}/ortho/top/{TILE}.jpg', quality=90)
    tiles[TILE] = [round(tx + c0 * tr, 3), round(tz + r0 * tr, 3), round(tx + c1 * tr, 3), round(tz + r1 * tr, 3)]
    pad = int(6 / tr); c0, r0, c1, r1 = c0 - pad, r0 - pad, c1 + pad, r1 + pad; gx, gz = np.meshgrid(tx + (np.arange(c0, c1) + 0.5) * tr, tz + (np.arange(r0, r1) + 0.5) * tr)
    rng = np.random.default_rng(24); noise = cv2.GaussianBlur(np.tile(rng.standard_normal((512, 512)).astype('float32'), (3, 3)), (0, 0), 2.2)[512:1024, 512:1024]; noise /= noise.std()
    nz_ = lambda s, q: cv2.remap(noise, ((gx * 8 / s + q * 37.7) % 512).astype('float32'), ((gz * 8 / s + q * 91.3) % 512).astype('float32'), cv2.INTER_LINEAR, borderMode=cv2.BORDER_WRAP)
    ss = lambda a, b, v: (lambda t: t * t * (3 - 2 * t))(np.clip((v - a) / (b - a), 0, 1))
    pt = points(gx, gz); out = distance(pt, span); far = distance(pt, low); y_ = read(Y1, gx, gz); big, mid_, fine = nz_(5.0, 1), nz_(1.7, 2), nz_(0.8, 3)
    w = (1 - ss(1.2, 3.2, out + 0.7 * big)) * ss(0.1, 0.5, far + 0.12 * fine) * ss(0.25, 0.7, np.where(out > 0, 9, top(gx, gz) - y_))
    w *= 1 - ss(0.0, 0.5, -distance(pt, road) + 0.5) * (distance(pt, road) < 0.5)
    # earth trodden brown, paler where it is dry, thin straw-coloured grass over it: more of it out from under the deck
    soil, pale, dry = [np.array(c, 'float32') for c in ((0.205, 0.140, 0.086), (0.300, 0.222, 0.142), (0.268, 0.232, 0.116))]
    t1 = np.clip(0.45 + 0.3 * mid_ + 0.15 * big, 0, 1)[..., None]; t2 = (ss(-0.2, 0.9, 0.6 * big + 0.5 * fine + 0.9 * ss(-3.5, 1.5, np.where(out > 0, out, -distance(pt, span.exterior))) - 0.5) * 0.75)[..., None]
    c = (soil * (1 - t1) + pale * t1) * (1 - t2) + dry * t2; c = c * np.exp(0.2 * (0.6 * fine + 0.5 * mid_))[..., None]
    deep = np.where(out > 0, 0, distance(pt, span.exterior)); c = c * (1 - 0.3 * ss(0.3, 3.5, deep))[..., None]
    old = (img[r0:r1, c0:c1].astype('float32') / 255) ** 2.2; k = w[..., None].astype('float32')
    img[r0:r1, c0:c1] = np.clip((old * (1 - k) + c * k) ** (1 / 2.2) * 255 + 0.5, 0, 255).astype('uint8')
    Image.fromarray(img).save(f'{HML}/ortho/{TILE}.jpg', quality=88)
# (the road below goes on under the span: its areas are painted there again)
n = 0
for q in V['areas']:
    if q.get('t') != 1: continue
    c = np.mean(q['outer'], 0)
    if abs(c[0] - MID[S['lower']][0]) > 90 or abs(c[1] - MID[S['lower']][1]) > 90: continue
    s = Polygon(q['outer']).buffer(0)
    if s.intersects(span) and s.difference(low.buffer(1.5)).area < 0.15 * s.area: q['under'] = 1; n += 1
print(f' {n} areas of the road below run on under the span')
if check: sys.exit()
raw[32:32 + hn * hn * 2] = np.round((Y1 - OFF) / Q).astype('<u2').tobytes(); raw[32 + hn * hn * 2:32 + hn * hn * 2 + sn * sn] = surf.tobytes()
with open(f, 'wb') as h: h.write(gzip.compress(bytes(raw), 9, mtime=0))
json.dump(V, open(f'{HML}/vectors.json', 'w'), ensure_ascii=False, separators=(',', ':'))
