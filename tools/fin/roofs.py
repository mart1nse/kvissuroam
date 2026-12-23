#!/usr/bin/env python3
"""The roofs of Hämeenlinna's houses that are newer than its laser scan (2008), told off the open air photo (23 Dec 2026,
Martin, of new districts that follow their plans: "same approach could be done for other cities as well?").

  python3 tools/fin/roofs.py /tmp/fin/wide2          (rgb26.jp2, rgbC23.jp2, rgbLB26.jp2, rgbLD23.jp2: the NLS orthophoto)

It writes tools/fin/roofs.txt, a line a house: its middle and `cross` (the ridge runs across the long way) or `pent` (one
plain slope); every other new house keeps a ridge along its long way, as three in four have. houses.py reads it.
How: the sun lights one side of a ridge and not the other, so a roof's two halves differ in brightness, along or across,
by how the house stands to the sun of that photo's flight. The 3,800 houses built since 1975 whose roofs the scan has
measured say what each kind looks like: a new house is what most of its 40 nearest are. Tried on the scan's own houses the
rule is right for 71 of 100 it calls `cross` and 75 of 100 it calls `pent`; where it is less sure it says nothing.
Needs houses.py run once before (its houses-info.json has each roof as the scan gave it).
"""
import json
import math
import os
import sys

import numpy as np
import rasterio
from scipy.spatial import cKDTree
from shapely.geometry import Point

import houses as H

HERE = os.path.dirname(os.path.abspath(__file__))
SHEETS = dict(rgb26=(356000, 6768000), rgbC23=(362000, 6768000), rgbLB26=(356000, 6762000), rgbLD23=(362000, 6762000))
KINDS = ['gable', 'cross', 'hip', 'plain']
SURE = dict(cross=0.6, plain=0.7)


def photos(folder):
    out = []
    for name, (e, n) in SHEETS.items():
        r = rasterio.open(os.path.join(folder, name + '.jp2'))
        w = rasterio.windows.from_bounds(max(e, H.E0 - 3600), max(n - 6000, H.N0 - 5200), min(e + 6000, H.E0 + 7700), min(n, H.N0 + 2200), r.transform)
        t = r.window_transform(w)
        out.append((r.read(window=w).astype('f4'), t.c, t.f, e, n))
    return out


def sample(sheets, x, z):
    """the photo's brightness at game points"""
    e, n = H.E0 + x, H.N0 - z
    out = np.full(x.shape, np.nan, 'f4')
    for a, c, f, e0, n1 in sheets:
        m = (e >= e0) & (e < e0 + 6000) & (n <= n1) & (n > n1 - 6000)
        if not m.any():
            continue
        j, i = (e[m] - c) / 0.5 - 0.5, (f - n[m]) / 0.5 - 0.5
        i0, j0 = np.clip(np.floor(i).astype(int), 0, a.shape[1] - 2), np.clip(np.floor(j).astype(int), 0, a.shape[2] - 2)
        fi, fj = np.clip(i - i0, 0, 1), np.clip(j - j0, 0, 1)
        v = a[:, i0, j0] * (1 - fi) * (1 - fj) + a[:, i0 + 1, j0] * fi * (1 - fj) + a[:, i0, j0 + 1] * (1 - fi) * fj + a[:, i0 + 1, j0 + 1] * fi * fj
        out[m] = v[0] * 0.3 + v[1] * 0.59 + v[2] * 0.11
    return out


def halves(y, axis):
    """a roof cut in two across one axis, at each trial place: how the halves' means differ, and what is left inside them"""
    a, b = (y[:, :8], y[:, 8:]) if axis == 0 else (y[:, :, :8], y[:, :, 8:])
    n = len(y)
    return a.mean((1, 2)) - b.mean((1, 2)), (a.reshape(n, -1).var(1) + b.reshape(n, -1).var(1)) / 2


def main():
    sheets = photos(sys.argv[1])
    info = json.load(open(os.path.join(H.SRC, 'houses-info.json')))
    at = cKDTree([(q['x'], q['z']) for q in info])
    reg = json.load(open(os.path.join(H.SRC, 'ryhti', 'pts.json')))
    rt = cKDTree([q[:2] for q in reg])
    grid = np.linspace(-0.92, 0.92, 16)
    step = np.arange(-3, 3.1, 0.75)                    # (a roof stands some metres off its house's outline in the photo)
    off = np.array([(a, b) for a in step for b in step])
    far = 1 + 0.03 * (off ** 2).sum(1)
    rows = []
    for g, _ in H.footprints():
        c = g.centroid
        d, i = at.query([c.x, c.y])
        if d > 0.3 or not 50 <= g.area <= 1600:
            continue
        near = [reg[j] for j in rt.query_ball_point([c.x, c.y], math.sqrt(g.area) + 12) if g.buffer(1.5).contains(Point(reg[j][0], reg[j][1]))]
        year = max(near, key=lambda q: q[6] or 0)[3] or 0 if near else 0
        t, rs, iou = H.rects(H.orient(np.array(g.exterior.coords)[:-1]), g.area)
        if not rs or iou < 0.72:
            continue
        u0, u1, v0, v1 = rs[0]
        sw = (v1 - v0) > (u1 - u0)
        a, b = max(u1 - u0, v1 - v0) / 2, min(u1 - u0, v1 - v0) / 2
        if b >= 8 or a * b * 4 >= 450:
            continue
        mu, mv = (u0 + u1) / 2, (v0 + v1) / 2
        w = t + (math.pi / 2 if sw else 0)              # the long way
        cx, cz = mu * math.cos(t) - mv * math.sin(t), mu * math.sin(t) + mv * math.cos(t)
        p, q = np.meshgrid(grid * a, grid * b, indexing='ij')
        y = sample(sheets, cx + p * math.cos(w) - q * math.sin(w) + off[:, 0, None, None], cz + p * math.sin(w) + q * math.cos(w) + off[:, 1, None, None])
        if np.isnan(y).any():
            continue
        tot = y.reshape(len(off), -1).var(1) + 1
        (dq, rq), (dp, rp) = halves(y, 1), halves(y, 0)
        iq, ip, iu = np.argmin(rq * far), np.argmin(rp * far), np.argmin(tot * far)
        m = y.mean((1, 2))
        ty = info[i]['ty'][0] if info[i]['ty'] else ''
        rows.append((c.x, c.y, year, info[i]['scan'], KINDS.index(ty) if ty in KINDS else 3, w, math.log(a / b), m[iq], dq[iq], 1 - rq[iq] / tot[iu], dp[ip], 1 - rp[ip] / tot[iu], math.sqrt(tot[iu])))
    x, z, year, scan, kind, w, slim, m, dq, gq, dp, gp, dev = np.array(rows, float).T
    scan = scan > 0.5
    # where the light came from, a sheet a flight: what the measured ridges' two sides say
    across, along = np.zeros(len(x)), np.zeros(len(x))
    sheet = (H.E0 + x >= 362000) + 2 * (H.N0 - z < 6762000)
    for k in range(4):
        s = sheet == k
        r = s & scan & (kind == 0)
        if r.sum() < 30:
            continue
        side = np.stack([np.sin(w), -np.cos(w)], 1)
        sun = np.linalg.lstsq(side[r], (dq / m)[r], rcond=None)[0]
        sun /= np.hypot(*sun)
        across[s], along[s] = side[s] @ sun, np.cos(w[s]) * sun[0] + np.sin(w[s]) * sun[1]
    F = np.stack([dq / m * np.sign(across) * 3, gq * 1.5, dp / m * np.sign(along) * 3, gp * 1.5, dev / m * 3, np.abs(across) * 1.2, m / 255, slim * 0.7], 1)
    known = np.flatnonzero(scan & (year >= 1975))
    k0 = kind[known].astype(int)
    rare = np.bincount(k0, minlength=4) ** 0.6           # (so that a rare roof is not lost among the ridges)
    tree = cKDTree(F[known])

    def share(ix, own):
        i = tree.query(F[ix], 40 + own)[1][:, own:]
        p = np.stack([(k0[i] == c).sum(1) / rare[c] for c in range(4)], 1)
        return p / p.sum(1, keepdims=True)
    p = share(known, 1)
    for name, lim in SURE.items():
        c = KINDS.index(name)
        s = p[:, c] > lim
        print(f'{name}: of the scanned houses {s.sum()} told, {(k0[s] == c).mean():.0%} of them right')
    new = np.flatnonzero(~scan)
    p = share(new, 0)
    out = []
    for i, q in zip(new, p):
        for name, lim in SURE.items():
            if q[KINDS.index(name)] > lim:
                out.append((round(x[i], 1), round(z[i], 1), 'pent' if name == 'plain' else name))
    with open(os.path.join(HERE, 'roofs.txt'), 'w') as f:
        f.write('# made by roofs.py: houses newer than the laser scan whose roof is not a ridge along their long way\n')
        f.writelines(f'{a},{b} {n}\n' for a, b, n in sorted(out))
    print(len(new), 'new houses,', sum(q[2] == 'cross' for q in out), 'with the ridge across,', sum(q[2] == 'pent' for q in out), 'with one slope')


if __name__ == '__main__':
    main()
