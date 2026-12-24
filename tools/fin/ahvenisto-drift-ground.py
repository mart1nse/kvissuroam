#!/usr/bin/env python3
"""The ground under Ahvenisto's drift layout as it is since its rebuilding, in the map square's heights.

Martin, 24 Dec 2026, of the west wall: "Ahvenisto. The drift track has some waves in it." The bake lays its ground through the
returns of both open scans together (lidar20, lidar26: twice as many points). The loop was built up between them: in 2026
its west side stands 25 to 40 cm higher than in 2020 along the wall, the left bend before it up to 30 cm lower and the
link's start some 20 cm higher, so the ground went up and down between an old point and a new one (up to 17 cm off a
straight 6 m along the wall). Everywhere else in the stadium the two scans agree within 2 or 3 cm.

Here every tarmac cell of the loop, the link and the apron beside them gets the 2026 scan's own surface: the node heights of
the 2 m grid that, read between the nodes as the game reads them, lie nearest to its ground returns (one in 4.5 m2, good to
a centimetre) with as little bend as they allow (a return can move the sheet within some REACH m of it). What is off the
tarmac is left out of that, so the bank behind the wall does not lift the wall's foot; past the tarmac the ground goes over
into the map's own within RING nodes, through the 2026 returns there, and the hillside behind the wall is that scan's too, out
to HILL m: it was built anew with the loop, a flat terrace for the stand and a wall of boards (FACE) holding the bank. No height within LAP_KEEP m of the lap is touched: the
lap and what a car on it can put a wheel on are the bake's, to the last centimetre, and the new ground meets it without a
step or a crease.

  FIN_SRC=<pack> python3 tools/fin/ahvenisto-drift-ground.py [check]        (needs laspy[lazrs]; a few seconds)

After bake.py, ahvenisto-aprons.py and ahvenisto-drift.py; a second run changes nothing. `check` only prints.
"""
import gzip, json, os, struct, sys
import numpy as np
from scipy import ndimage, sparse
from scipy.sparse.linalg import spsolve
from shapely import contains_xy
from shapely.geometry import LineString, Point, Polygon
from shapely.ops import unary_union
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, H0, N0, lidar

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
SQ = (1, 1)                       # the map square that has all of it
EDGE = 4.0                        # m past the loop, the link and the apron they and the lap close in
LAP_KEEP = 1.5                    # m past the lap's edges whose ground stays
RING = 3                          # nodes past the tarmac over which it goes into the map's own ground
HILL = 50.0                       # m past the west wall and the fence: the hillside there was built anew with the loop
REACH, LOOSE, GRASS = 4.0, 2.0, 1.4   # m: how far a return moves the sheet: on the tarmac, where it meets the lap's own ground, on the grass
WALL = 0.6                        # m to each side of a wall whose returns may be the wall's own foot
NOISE, ROUGH = (0.15, 0.02), (0.3, 0.1)   # m: a return further off the sheet than this counts for less and less, at first and once it has settled: tarmac, grass
FACE, BACK = [[-41.9, 101.9], [-85.7, 24.4]], 2.6   # the boards' face on the hillside (BOARDS in bank.js): 2.7 m of wall with the bank behind it at its full
                                  # height, and a flat terrace before it; the 2 m grid makes that step BACK m behind the face, where the boards hide it
PAVED = 1

meta = json.load(open(f'{HML}/meta.json')); G0, SIZE = meta['sector']['grid0'], meta['sector']['size']
Q, OFF = meta['height']['scale'], meta['height']['offset']
f = f'{HML}/sec/{SQ[0]}_{SQ[1]}.kvs'
raw = bytearray(gzip.decompress(open(f, 'rb').read())); hn, sn = struct.unpack('<2I', raw[4:12]); res = SIZE / (hn - 1)
ox, oz = G0 + SQ[0] * SIZE, G0 + SQ[1] * SIZE
Y0 = np.frombuffer(raw, '<u2', hn * hn, 32).reshape(hn, hn).astype(float) * Q + OFF
surf = np.frombuffer(raw, 'u1', sn * sn, 32 + hn * hn * 2).reshape(sn, sn); m = SIZE / sn; per = int(round(res / m))

DRIFT = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-drift.json')); S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json'))
L_, R_ = S['L'], S['R']; N = len(L_)
lap = unary_union([Polygon([L_[i], L_[(i + 1) % N], R_[(i + 1) % N], R_[i]]).buffer(0.02) for i in range(N)])
wall = DRIFT['runs'][0]['pts']; inner = DRIFT['lines'][0][1]
course = unary_union([Polygon(DRIFT['fence'] + wall[1:] + inner[::-1]).buffer(0), Polygon(DRIFT['fresh']).buffer(0)])
shut = [Polygon(h) for g in getattr(unary_union([course, lap]), 'geoms', [unary_union([course, lap])]) for h in g.interiors]
loop = unary_union([course] + [h for h in shut if h.buffer(1).intersects(LineString(inner)) and h.area < 5000])
west = next(g for g in course.buffer(HILL).difference(lap.buffer(LAP_KEEP)).geoms if g.contains(Point(wall[len(wall) // 2])))
apron = loop.buffer(EDGE).difference(west.difference(loop.buffer(0.3)))      # nothing past the west wall and the fence: another level begins there
walls = unary_union([LineString(r['pts']) for r in DRIFT['runs']] + [LineString(DRIFT['fence'])]).buffer(WALL)

# ---- which nodes: the corners of every cell with the area's tarmac in it, less those of every cell the lap has a part of
cx, cz = np.meshgrid(ox + (np.arange(sn) + 0.5) * m, oz + (np.arange(sn) + 0.5) * m)
tar = (surf == PAVED) & contains_xy(apron, cx, cz)
keep = contains_xy(lap.buffer(LAP_KEEP + 0.71 * m), cx, cz)
cells = lambda a: a.reshape(hn - 1, per, hn - 1, per).any((1, 3))
def corners(c):
    n = np.zeros((hn, hn), bool)
    for a in (0, 1):
        for b in (0, 1): n[a:hn - 1 + a, b:hn - 1 + b] |= c
    return n
some = (tar & ~keep).reshape(hn - 1, per, hn - 1, per).mean((1, 3))
ctar = (some > 0.5) | (some > 0) & cells(contains_xy(course, cx, cz))
on = corners(ctar); still = corners(cells(keep))
nx, nz = np.meshgrid(ox + np.arange(hn) * res, oz + np.arange(hn) * res)
on &= ~still; ring = (ndimage.binary_dilation(on, np.ones((3, 3)), RING) | contains_xy(west, nx, nz)) & ~still & ~on
for e in (on, ring): e[[0, -1]] = e[:, [0, -1]] = False

# ---- the 2026 scan's ground returns there
xyz, cls, _ = lidar(26); xyz = xyz[cls == 2]; x, z, y = xyz[:, 0] - E0, N0 - xyz[:, 1], xyz[:, 2] - H0
u, v = (x - ox) / res, (z - oz) / res; k = (u > 0) & (v > 0) & (u < hn - 1) & (v < hn - 1); x, z, y, u, v = x[k], z[k], y[k], u[k], v[k]
i, j = u.astype(int), v.astype(int); a, b_ = u - i, v - j
paved = tar[((z - oz) / m).astype(int), ((x - ox) / m).astype(int)]
tarmac = paved & ctar[j, i] & ~contains_xy(walls, x, z)
corn = lambda i, j, a, b: [(0, 0, (1 - a) * (1 - b)), (0, 1, a * (1 - b)), (1, 0, (1 - a) * b), (1, 1, a * b)]

# which side of the boards' step: 1 the terrace before them, -1 the bank behind, 0 past their ends
(fx, fz), (gx, gz) = FACE; flen = np.hypot(gx - fx, gz - fz); tx, tz = (gx - fx) / flen, (gz - fz) / flen
along = lambda x, z: (x - fx) * tx + (z - fz) * tz
before = lambda x, z: -(x - fx) * tz + (z - fz) * tx
side = np.where((along(nx, nz) < 0) | (along(nx, nz) > flen), 0, np.where(before(nx, nz) > -BACK, 1, -1))
torn = lambda s: (np.max(s, 0) == 1) & (np.min(s, 0) == -1)
wide = (along(x, z) > 0) & (along(x, z) < flen) & (before(x, z) > -BACK) & (before(x, z) < 0.3)      # returns off the bank between the two
sound = ~wide & ~torn([side[j, i], side[j, i + 1], side[j + 1, i], side[j + 1, i + 1]])


def sheet(Y, free, firm, use, reach, noise):
    """the heights of the nodes `free` (the others stay as in Y): nearest to the returns `use`, bent as little as that allows,
    and only over nodes that are `firm` or free themselves"""
    idx = np.full((hn, hn), -1); idx[free] = np.arange(free.sum()); jj, ii = np.nonzero(free)
    use = use & sound & (free[j, i] | free[j, i + 1] | free[j + 1, i] | free[j + 1, i + 1])
    rows, cols, vals, rhs, r0 = [], [], [], [], 0

    def put(J, I, w, r, b):                                  # one node's share of the equations r; a node that stays goes to the right side
        n = idx[J, I]; go = n >= 0; w = np.broadcast_to(w, r.shape)
        rows.append(r[go]); cols.append(n[go]); vals.append(w[go]); np.add.at(b, r[~go] - r[0], -w[~go] * Y[J, I][~go])
    yy = y[use]; I, J = i[use], j[use]; n0 = len(yy); b = yy.copy()
    for dj, di, w in corn(I, J, a[use], b_[use]): put(J + dj, I + di, w, np.arange(n0), b)
    rhs.append(b); r0 = n0
    # the bends of the sheet: along, across, and its twist
    known = free | firm; stiff = lambda r: np.sqrt((r / res) ** 4 * res * res / 4.5)
    for form in ([(0, -1, 1), (0, 0, -2), (0, 1, 1)], [(-1, 0, 1), (0, 0, -2), (1, 0, 1)], [(0, 0, 1.41), (0, 1, -1.41), (1, 0, -1.41), (1, 1, 1.41)]):
        J, I = np.mgrid[1:hn - 1, 1:hn - 1]; J, I = J.ravel(), I.ravel()
        has = np.any([free[J + dj, I + di] for dj, di, _ in form], 0) & np.all([known[J + dj, I + di] for dj, di, _ in form], 0) & ~torn([side[J + dj, I + di] for dj, di, _ in form])
        J, I = J[has], I[has]; r = r0 + np.arange(len(J)); b = np.zeros(len(J))
        k = np.where(np.all([free[J + dj, I + di] for dj, di, _ in form], 0), stiff(reach), stiff(min(reach, LOOSE)))
        for dj, di, c in form: put(J + dj, I + di, c * k, r, b)
        rhs.append(b); r0 += len(J)
    A = sparse.csr_matrix((np.concatenate(vals), (np.concatenate(rows), np.concatenate(cols))), shape=(r0, len(jj))); B = np.concatenate(rhs); W = np.ones(r0)
    for tol in np.geomspace(*noise, 12).tolist() + [noise[1]] * 13:
        h = spsolve((A.T @ A.multiply(W[:, None])).tocsc(), A.T @ (W * B))
        W[:n0] = np.minimum(1, tol / np.maximum(np.abs((A @ h - B)[:n0]), 1e-6))
    out = Y.copy(); out[free] = np.round((h - OFF) / Q) * Q + OFF
    return out


Y1 = sheet(Y0, on, still, tarmac, REACH, NOISE)                     # the tarmac by itself: no bank or ditch beside it has a say
Y1 = sheet(Y1, ring, np.ones((hn, hn), bool), ~ctar[j, i], GRASS, ROUGH)
assert (Y1[still] == Y0[still]).all()

# ---- what it did
read = lambda Y, x, z: (lambda u, v: (lambda i, j: (Y[j, i] * (1 - u + i) + Y[j, i + 1] * (u - i)) * (1 - v + j) + (Y[j + 1, i] * (1 - u + i) + Y[j + 1, i + 1] * (u - i)) * (v - j))(u.astype(int), v.astype(int)))((x - ox) / res, (z - oz) / res)
def even(p, step=1.0):
    p = np.array(p, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.arange(0, d[-1], step); return np.c_[np.interp(t, d, p[:, 0]), np.interp(t, d, p[:, 1])]
print(f'  {int((Y1 != Y0).sum())} nodes changed of {int((on | ring).sum())}, {np.abs(Y1 - Y0)[on].mean() * 100:.0f} cm on average on the tarmac, {np.abs(Y1 - Y0).max() * 100:.0f} at most')
e0, e1 = (np.abs(sum(w * Y[j + dj, i + di] for dj, di, w in corn(i, j, a, b_)) - y)[tarmac] for Y in (Y0, Y1))
print(f'  the scan\'s returns off the ground on the tarmac: {np.sqrt(np.mean(e0 ** 2)) * 100:.1f} cm rms before, {np.sqrt(np.mean(e1 ** 2)) * 100:.1f} after')
g = [np.abs(read(Y, x, z) - y)[~ctar[j, i] & ring[j, i] & ring[j + 1, i + 1]] for Y in (Y0, Y1)]
print(f'  and on the grass round it, half of them within: {np.median(g[0]) * 100:.0f} cm before, {np.median(g[1]) * 100:.0f} after')
for name, p in (('west wall', wall), ('inner line', inner), ('outer line', DRIFT['lines'][1][1]), ('barrier', DRIFT['fence']), ('zone 8 inside', DRIFT['lines'][2][1])):
    q = even(p); w = [read(Y, *q.T) for Y in (Y0, Y1)]
    w = [np.abs(c[3:-3] - (c[:-6] + c[6:]) / 2) for c in w]          # how far a point stands off the line between those 3 m before and after it
    print(f'  {name}: off a straight 6 m, rms / most, cm: {w[0].std() * 100 + 0:.1f} / {w[0].max() * 100:.1f} before, {w[1].std() * 100:.1f} / {w[1].max() * 100:.1f} after')
if 'check' in sys.argv[1:]: sys.exit()
raw[32:32 + hn * hn * 2] = np.round((Y1 - OFF) / Q).astype('<u2').tobytes()
# the trees there go up and down with it (x, height, z first of six values each)
nv, nt = struct.unpack('<2I', raw[16:24]); at = 32 + hn * hn * 2 + sn * sn + meta['sdf']['n'] ** 2 + nv * 15
T = np.frombuffer(bytes(raw[at:at + nt * 24]), '<f4').reshape(nt, 6).copy()
up = read(Y1, T[:, 0], T[:, 2]) - read(Y0, T[:, 0], T[:, 2]); up[np.abs(up) < 0.03] = 0
T[:, 1] += up; raw[at:at + nt * 24] = T.tobytes(); print(f'  {int((up != 0).sum())} trees follow it')
if (Y1 != Y0).any(): open(f, 'wb').write(gzip.compress(bytes(raw), 6)); print('  square written')
