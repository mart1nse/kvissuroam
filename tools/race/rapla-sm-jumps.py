"""Three of the Rapla supermoto loop's jumps broader and level across their tops (Martin 16 Dec 2026, with pictures of
three jumps in the wood and one before the paddock: "make the three pictured gravel jumps borader, the aim is to have a
more flat upper surfes, which rounds a bit less to the sides").

tools/race/rapla-sm-ground.py fits the ground to the lidar and lays a parabola across the gravel at each point, so a
jump's top fell away towards its borders as the lidar's hump does. Here, at each named jump, the ground across the
course is raised to the course's middle-line height at that point (never lowered: a berm's outside stays) out to FLAT m
past the gravel's border, easing into the ground round it over EASE m. Along the jump it follows the middle line's own
profile, so its faces and its height stay as they were and it fades out at its feet. The gravel is made as wide in
tools/race/rapla-supermoto.py (WIDE).

Run it once after rapla-sm-ground.py and rapla-supermoto.py (it reads the borders from src/race/raplasm.json): a second
run reads the raised sides into the middle line and lifts the edges a little more. Then tools/race/rapla-damp.py (its pools stand in the low places of the ground).

  python3 tools/race/rapla-sm-jumps.py [check]
"""
import gzip
import json
import os
import struct
import sys

import numpy as np
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
OUT = os.path.join(ROOT, 'public/data/rpl')
JUMPS = [126, 191, 252]      # course points of their tops (the jumps rapla-sm-ground.py prints)
REACH = 14                        # points each way along the course the jump is looked for in
FLAT, EASE = 0.8, 3.0             # m past the gravel's border level with the middle, then the ease into the ground
SX, SZ = 1, 1
CHECK = 'check' in sys.argv[1:]

meta = json.load(open(f'{OUT}/meta.json'))
HN, Q, OFF = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
SN, SDFN = meta['surface']['n'], meta['sdf']['n']
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
HRES = SIZE / (HN - 1)
X0, Z0 = G0 + SX * SIZE, G0 + SZ * SIZE
sm = json.load(open(os.path.join(ROOT, 'src/race/raplasm.json')))
P, PL, PR = np.array(sm['pts'], float), np.array(sm['L'], float)[:, :2], np.array(sm['R'], float)[:, :2]
smooth = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))

raw = gzip.open(f'{OUT}/sec/{SX}_{SZ}.kvs').read()
Hq = np.frombuffer(raw, '<u2', HN * HN, 32).reshape(HN, HN)
H = Hq * Q + OFF


def bil(Hh, x, z):
    fx, fz = (np.asarray(x, float) - X0) / HRES, (np.asarray(z, float) - Z0) / HRES
    c, r = np.clip(np.floor(fx).astype(int), 0, HN - 2), np.clip(np.floor(fz).astype(int), 0, HN - 2)
    u, v = fx - c, fz - r
    return (Hh[r, c] * (1 - u) + Hh[r, c + 1] * u) * (1 - v) + (Hh[r + 1, c] * (1 - u) + Hh[r + 1, c + 1] * u) * v


def across(Hh, j):
    """the ground across the course at point j, from 2 m past the right border to 2 m past the left, as (offset, height)"""
    t = P[j + 1] - P[j - 1]; t /= np.hypot(*t); l = np.array([t[1], -t[0]])
    wl, wr = np.hypot(*(PL[j] - P[j])), np.hypot(*(PR[j] - P[j]))
    d = np.linspace(-wr - 2, wl + 2, 17)
    return d, bil(Hh, P[j, 0] + l[0] * d, P[j, 1] + l[1] * d), wl, wr


H2 = H.copy()
tree = cKDTree(P)
for J in JUMPS:
    seg = np.arange(J - REACH, J + REACH + 1)
    mid = bil(H, P[seg, 0], P[seg, 1])
    base = np.interp(seg, [seg[0], seg[-1]], [mid[:3].min(), mid[-3:].min()])
    up = mid - base
    # the jump: from foot to foot round its top (the middle line over the line between the reach's two ends)
    a = b = REACH
    while a > 0 and up[a - 1] > 0.08: a -= 1
    while b < len(seg) - 1 and up[b + 1] > 0.08: b += 1
    a, b = seg[a], seg[b]
    # the nodes round it, each with its place along the course and its offset to the left
    x0, x1 = P[a - 2:b + 3, 0].min() - 12, P[a - 2:b + 3, 0].max() + 12
    z0, z1 = P[a - 2:b + 3, 1].min() - 12, P[a - 2:b + 3, 1].max() + 12
    c0, c1 = int(np.floor((x0 - X0) / HRES)), int(np.ceil((x1 - X0) / HRES))
    r0, r1 = int(np.floor((z0 - Z0) / HRES)), int(np.ceil((z1 - Z0) / HRES))
    gx, gz = np.meshgrid(X0 + np.arange(c0, c1 + 1) * HRES, Z0 + np.arange(r0, r1 + 1) * HRES)
    nodes = np.stack([gx.ravel(), gz.ravel()], 1)
    _, k = tree.query(nodes)
    ka, kb = np.clip(k - 1, 0, len(P) - 1), np.clip(k + 1, 0, len(P) - 1)
    sv = P[kb] - P[ka]
    sl = np.maximum(np.hypot(*sv.T), 1e-6)
    u = np.clip(((nodes - P[ka]) * sv).sum(1) / sl ** 2, 0, 1)
    kf = ka + u * (kb - ka)
    at = lambda v: np.interp(kf, np.arange(len(P)), v)
    tx, tz = sv[:, 0] / sl, sv[:, 1] / sl
    base_ = np.stack([at(P[:, 0]), at(P[:, 1])], 1)
    dd = (nodes[:, 0] - base_[:, 0]) * tz - (nodes[:, 1] - base_[:, 1]) * tx      # (to the left of travel: x east, z south)
    wl, wr = at(np.hypot(*(PL - P).T)), at(np.hypot(*(PR - P).T))
    past = np.where(dd >= 0, dd - wl, -dd - wr)
    ok = (kf >= a - 1) & (kf <= b + 1) & (np.hypot(*(nodes - base_).T) < np.abs(dd) + 1.5)
    target = np.interp(kf, np.arange(len(P)), bil(H, P[:, 0], P[:, 1]))
    w = smooth(1 - (past - FLAT) / EASE) * smooth(np.minimum(kf - (a - 1), (b + 1) - kf) / 2.0) * ok
    cur = H[r0:r1 + 1, c0:c1 + 1].ravel()
    H2[r0:r1 + 1, c0:c1 + 1] = np.maximum(H2[r0:r1 + 1, c0:c1 + 1], (cur + w * np.maximum(0, target - cur)).reshape(gx.shape))
    for name, Hh in (('before', H), ('after', H2)):
        d, h, wl_, wr_ = across(Hh, J)
        inside = (d > -wr_) & (d < wl_)
        print(f'jump {J} (points {a}..{b}) {name}: across its top from border to border the ground falls {(h[inside].max() - h[inside].min()) * 100:.0f} cm; '
              f'gravel {wl_ + wr_:.1f} m wide; across: ' + ' '.join(f'{v - h[8]:+.2f}' for v in h))

Hq2 = np.clip(np.round((H2 - OFF) / Q), 0, 65535).astype('<u2')
Hq2 = np.where(np.abs(H2 - H) > 0.004, Hq2, Hq)
H2 = Hq2 * Q + OFF
ch = np.abs(H2 - H)
print(f'heights: {int((ch > 0.01).sum())} nodes change, {int((ch > 0.1).sum())} by over 10 cm, most {ch.max() * 100:.0f} cm')
if CHECK:
    sys.exit()
hq = np.ascontiguousarray(Hq2).tobytes()
new_d = raw[:32] + hq + raw[32 + len(hq):]
nv, nt = struct.unpack_from('<2I', raw, 16)
o_t = 32 + len(hq) + SN * SN + SDFN * SDFN + nv * 15
if nt:
    tr = np.frombuffer(new_d, '<f4', nt * 6, o_t).reshape(-1, 6).copy()
    g0, g1 = bil(H, tr[:, 0], tr[:, 2]), bil(H2, tr[:, 0], tr[:, 2])
    mv = np.abs(g1 - g0) > 0.03
    if mv.any():
        tr[mv, 1] += (g1 - g0)[mv]
        print(f'  {int(mv.sum())} trees follow the ground')
        new_d = new_d[:o_t] + tr.astype('<f4').tobytes() + new_d[o_t + nt * 24:]
if new_d != raw:
    assert len(new_d) == len(raw)
    open(f'{OUT}/sec/{SX}_{SZ}.kvs', 'wb').write(gzip.compress(new_d, 6))
    print('square written')
