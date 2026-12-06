#!/usr/bin/env python3
"""The end of the Audru pit wall after the start/finish bend, round 2 (Martin 6 Dec 2026, on a drone view with lines drawn on
it: "end of first bend wall. make it like the blue line and then also change the transition of the metal barrier (green
line) to the concrete wall").

The pit wall ('p' in src/world/prn/audru-dress.json) came in to 1.5 m past the track's edge by lap point 99 and then bent back
out to 2.2 m at its end (lap point 108, tools/race/audru-hand.py carried it there); the guardrail ('g') began a little
outside the wall's end and wavered in and out before it left the track. Now:
  - the wall runs in one straight line from lap point OFF_AT, closing in on the track's edge to END_OFF m past it at its end,
    WALL_END (his blue line, drawn from where the wall was nearest the track on toward the edge; then 12:20, "end of first
    straight. let the concrete wall be straight as the green line": straight from before the wall's inward wobble at 90-99);
  - the guardrail starts inside the wall's end (TUCK m back, so the beam comes out of the concrete) and leaves the track in
    one smooth curve, along the wall at first, to the line it already has from JOIN on (his green line);
  - the grass blades beside it (vergeR) reach out to it there, no further.

  python3 tools/race/audru-pitend.py

  - the ground photo (public/data/prn/ortho) showed the real wall's top where it was, a white stripe beside the wall's new
    line: from the wall's pit side face out to PAINT_TO m past the edge its pixels take the pit lane's tarmac SHIFT m further
    out (the same distance along the lap).

  - and the photo's own white edge line from lap point 86 to 110, where the game's line now runs straight, takes the track's
    tarmac (Martin 12:45, "also the white line could use some better trajectory").

Needs no photo of its own. Run after audru-hand.py (which writes the wall's end and the guardrail afresh). Running it again
changes nothing in the dress file (it reads the wall up to OFF_AT and the guardrail from JOIN on, which it leaves as they
are); the ground photo is painted again from the same tarmac, which changes nothing but the JPEG's loss.
"""
import json
import os

import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
DRESS = os.path.join(ROOT, 'src/world/prn/audru-dress.json')
SIDE = -1                        # the pit side (right in the driving direction)
OFF_AT = 88                      # lap point from which the wall runs straight to its end (99 in #1483; 88 from Martin's green line, 12:20)
WALL_END = 108                   # lap point of the wall's end (audru-hand.py)
JOIN = 117                       # lap point from which the guardrail keeps its traced line
END_OFF = 0.8                    # m past the edge, the wall's middle at its end (its face 0.65 m from the white line)
TUCK = 0.25                      # m the guardrail starts inside the wall's end
STEP = 2.0                       # m between points
PAINT_TO, SHIFT = 2.9, 1.5       # m past the edge the photo's old wall is painted over to; m further out its tarmac is read

lap = json.load(open(os.path.join(ROOT, 'src/race/audru.json')))
P, HW = np.array(lap['pts']), np.array(lap['hw'])
N = len(P)
t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
t /= np.hypot(t[:, 0], t[:, 1])[:, None]
NRM = np.stack([t[:, 1], -t[:, 0]], 1)


def at(s, off):
    """the point `off` m past the pit side's edge at fractional lap point s"""
    a = int(np.floor(s)) % N
    f = s - np.floor(s)
    b = (a + 1) % N
    n = NRM[a] * (1 - f) + NRM[b] * f
    n /= np.hypot(*n)
    return (P[a] * (1 - f) + P[b] * f) + n * SIDE * (HW[a] * (1 - f) + HW[b] * f + off)


def where(q):
    """fractional lap point of q (projected on the lap's line between 90 and 140), and its distance past the edge"""
    best = None
    for i in range(80, 150):
        a, b = P[i], P[i + 1]
        u = b - a
        f = float(np.clip((q - a) @ u / (u @ u), 0, 1))
        d = np.hypot(*(a + u * f - q))
        if best is None or d < best[0]:
            best = (d, i + f)
    s = best[1]
    c = at(s, 0.0)                        # (the edge point)
    a = int(np.floor(s))
    n = NRM[a]
    return s, float((q - c) @ (n * SIDE))


d = json.load(open(DRESS))
pit = next(w for w in d['walls'] if w['k'] == 'p')
rail = next(w for w in d['walls'] if w['k'] == 'g')

# ---- the wall: as it is to OFF_AT, then one straight line from there to its end, END_OFF m past the edge at WALL_END
pw = [np.array(q) for q in pit['pts']]
st = [where(q) for q in pw]
keep = [k for k, (s, _) in enumerate(st) if s <= OFF_AT]
s_last, off0 = st[keep[-1]]
A, off = pw[keep[-1]], END_OFF
end = at(WALL_END, off)
n_seg = max(1, int(round(np.hypot(*(end - A)) / STEP)))
new_pw = [pw[k] for k in keep] + [A + (end - A) * (k / n_seg) for k in range(1, n_seg + 1)]
pit['pts'] = [[round(float(q[0]), 2), round(float(q[1]), 2)] for q in new_pw]
dirn = (end - A) / np.hypot(*(end - A))
# (its distance past the edge along the lap, for the photo below)
line = [where(A + (end - A) * f) for f in np.linspace(0, 1, 200)]
woff = lambda s: float(np.interp(s, [q[0] for q in line], [q[1] for q in line]))
print(f'pit wall: kept to lap point {s_last:.1f} ({off0:.2f} m past the edge), then straight in to {off:.2f} m at {WALL_END}: ' +
      ' '.join(f'{k}:{woff(k):.2f}' for k in range(int(np.ceil(s_last)), WALL_END + 1, 2)) + f' ({n_seg} points)')

# ---- the guardrail: out of the wall's end in one curve to its own line from JOIN
rp = [np.array(q) for q in rail['pts']]
rs = [where(q) for q in rp]
tail = [k for k, (s, _) in enumerate(rs) if s >= JOIN]
k0 = tail[0]
sj, oj = rs[k0]
s2, o2 = rs[k0 + 1]
slope = (o2 - oj) / (s2 - sj)                                  # (m from the edge per lap point, where it joins)
L = sj - WALL_END


def hermite(s):
    u = (s - WALL_END) / L
    h00, h01, h11 = 2 * u ** 3 - 3 * u ** 2 + 1, -2 * u ** 3 + 3 * u ** 2, u ** 3 - u ** 2
    return off * h00 + oj * h01 + slope * L * h11


curve = [end - dirn * TUCK]
s = float(WALL_END)
while True:
    lo, hi = 0.0, 3.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if np.hypot(*(at(s + mid, hermite(s + mid)) - at(s, hermite(s)))) < STEP:
            lo = mid
        else:
            hi = mid
    s += lo
    if s >= sj - 0.5:
        break
    curve.append(at(s, hermite(s)))
new_rp = curve + [rp[k] for k in tail]
rail['pts'] = [[round(float(q[0]), 2), round(float(q[1]), 2)] for q in new_rp]
print(f'guardrail: from {TUCK} m inside the wall\'s end, {off:.2f} m past the edge, curving out to {oj:.2f} m at lap point {sj:.1f} ' +
      f'({len(curve)} new points): ' + ' '.join(f'{k}:{hermite(k):.2f}' for k in range(WALL_END, int(sj) + 1)))

# ---- grass blades out to it
V = d['vergeR'] if SIDE == -1 else d['vergeL']
for k in range(WALL_END, int(np.ceil(sj))):
    V[k] = round(hermite(k) - 0.2, 1)

json.dump(d, open(DRESS, 'w'), separators=(',', ':'))

# ---- the photo's old wall: the pit lane's tarmac over it
from PIL import Image
from scipy.spatial import cKDTree
OUT = os.path.join(ROOT, 'public/data/prn')
meta = json.load(open(f'{OUT}/meta.json'))
SIZE, G0 = meta['sector']['size'], meta['sector']['grid0']
Ig = np.arange(OFF_AT - 3.0, WALL_END + 0.5, 0.05)
Cg = np.array([at(s, 0.0) for s in Ig])
Ng = np.array([(at(s, 1.0) - at(s, 0.0)) for s in Ig])                       # (out from the edge, toward the pits)
lo_g = np.array([woff(s) if s > s_last else off0 for s in Ig]) + 0.15 + 0.08   # (the wall's pit side face, and its footing)
tg = cKDTree(Cg)
x0, z0 = (Cg - 6).min(0)
x1, z1 = (Cg + 6).max(0)
tiles = {}


def tile_of(x, z):
    """the ortho tile holding (x, z): (path, image array, origin x, z, pixels a metre)"""
    for (a_, b_, n_) in meta['sector']['list']:
        bx, bz, tile = G0 + a_ * SIZE, G0 + b_ * SIZE, SIZE / n_
        if bx <= x < bx + SIZE and bz <= z < bz + SIZE:
            ti, tj = int((x - bx) // tile), int((z - bz) // tile)
            f = f'{OUT}/ortho/{a_}_{b_}_{ti}_{tj}.jpg'
            if f not in tiles:
                im = np.asarray(Image.open(f).convert('RGB')).astype(float)
                tiles[f] = [im, bx + ti * tile, bz + tj * tile, im.shape[0] / tile, False]
            return f
    return None


painted = 0
for xs_ in np.arange(x0, x1, 4.0):
    for zs_ in np.arange(z0, z1, 4.0):
        tile_of(xs_, zs_)
for f, (im, tx0, tz0, px, _) in list(tiles.items()):
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    wx, wz = tx0 + (xx + 0.5) / px, tz0 + (yy + 0.5) / px
    near = (wx > x0) & (wx < x1) & (wz > z0) & (wz < z1)
    if not near.any():
        continue
    q = np.stack([wx[near], wz[near]], 1)
    dist, k = tg.query(q)
    e = ((q - Cg[k]) * Ng[k]).sum(1)
    wgt = np.clip(np.minimum(e - lo_g[k], PAINT_TO - e) / 0.2, 0, 1) * (dist < 12)
    wgt *= np.clip(np.minimum(Ig[k] - Ig[0], WALL_END + 0.5 - Ig[k]) / 1.0, 0, 1)
    if not (wgt > 0).any():
        continue
    src_xy = q + Ng[k] * SHIFT
    src = np.zeros((len(q), 3))
    for j_ in np.flatnonzero(wgt > 0):
        g = tile_of(*src_xy[j_])
        sim, sx0, sz0, spx, _ = tiles[g]
        src[j_] = sim[min(int((src_xy[j_, 1] - sz0) * spx), sim.shape[0] - 1), min(int((src_xy[j_, 0] - sx0) * spx), sim.shape[1] - 1)]
    cur = im[near]
    im[near] = cur * (1 - wgt[:, None]) + src * wgt[:, None]
    tiles[f][4] = True
    painted += int((wgt > 0.5).sum())
# ---- and the photo's own white edge line there: the game draws that line straight now (STRAIGHT_R in src/world/prn/audru.js),
# so the photo's, which wobbles 0.44 m either side of it, takes the track's tarmac LINE_SHIFT m further in
SA, SB, LINE_SHIFT = 86, 110, 1.2
Il = np.arange(SA - 2.0, SB + 2.0, 0.05)
Cl = np.array([at(s, 0.0) for s in Il])
Nl = np.array([(at(s, 1.0) - at(s, 0.0)) for s in Il])
tl = cKDTree(Cl)
lx0, lz0 = (Cl - 4).min(0)
lx1, lz1 = (Cl + 4).max(0)
for xs_ in np.arange(lx0, lx1, 4.0):
    for zs_ in np.arange(lz0, lz1, 4.0):
        tile_of(xs_, zs_)
line_px = 0
for f, (im, tx0, tz0, px, _) in list(tiles.items()):
    yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]
    wx, wz = tx0 + (xx + 0.5) / px, tz0 + (yy + 0.5) / px
    near = (wx > lx0) & (wx < lx1) & (wz > lz0) & (wz < lz1)
    if not near.any():
        continue
    q = np.stack([wx[near], wz[near]], 1)
    dist, k = tl.query(q)
    e = ((q - Cl[k]) * Nl[k]).sum(1)
    wgt = np.clip(np.minimum(e + 0.12, 0.32 - e) / 0.08, 0, 1) * (dist < 3)
    wgt *= np.clip(np.minimum(Il[k] - (SA - 2.0), SB + 2.0 - Il[k]) / 1.5, 0, 1)
    if not (wgt > 0).any():
        continue
    src_xy = q - Nl[k] * LINE_SHIFT
    src = np.zeros((len(q), 3))
    for j_ in np.flatnonzero(wgt > 0):
        g = tile_of(*src_xy[j_])
        sim, sx0, sz0, spx, _ = tiles[g]
        src[j_] = sim[min(int((src_xy[j_, 1] - sz0) * spx), sim.shape[0] - 1), min(int((src_xy[j_, 0] - sx0) * spx), sim.shape[1] - 1)]
    cur = im[near]
    im[near] = cur * (1 - wgt[:, None]) + src * wgt[:, None]
    tiles[f][4] = True
    line_px += int((wgt > 0.5).sum())
print(f'photo: {line_px} pixels of its own white edge line painted over with the track, lap points {SA} to {SB}')
for f, (im, *_r, dirty) in tiles.items():
    if dirty:
        Image.fromarray(np.clip(im, 0, 255).astype('uint8')).save(f, quality=88)
print(f'photo: {painted} pixels of the old wall painted over with the pit lane, in {sum(t[4] for t in tiles.values())} tile(s)')
