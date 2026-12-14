#!/usr/bin/env python3
"""The Rapla kart track's painted white lines, off the air photo (Martin, 13 Dec 2026: "is it possibel to make the
white lines on tarmac, like grid spots and pit entry and exit lines a bit more crisp?").

The ground photo is 6.25 cm a pixel, so a 12 cm line is two soft pixels in the game. src/world/rpl/kart.js draws the
lines again as a thin white mesh over the photo's own; this tool writes where they are, src/world/rpl/lines.json:
  lines    [width m, [x, z], ...] the grid's four lines along and its 26 box fronts, the start line, the pit lane's
           lines (the two edge lines are the lap's own, kart.js draws them from the lap file)
  dashes   the right edge's dashes across the paddock road's mouth, as lap point ranges
  edgeGap  the lap points between which the right edge is those dashes

It works in the lap's frame (s = lap points from the start line, n = metres to the right of the middle line), on the
photo that tools/race/rapla-edges.py keeps in its cache (run that first). The grid is regular, so it is four straight
lines fitted through their places read at four rows, and the box fronts' rows as read; the pit lane's lines are
followed along the photo's own ridges from a seed each, between the ends given.

  python3 tools/race/rapla-lines.py [--cache /tmp/rapla-edges] [--dry]
"""
import json, sys, os
import numpy as np
from scipy.ndimage import map_coordinates, gaussian_filter, gaussian_filter1d, median_filter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
CACHE = sys.argv[sys.argv.index('--cache') + 1] if '--cache' in sys.argv else '/tmp/rapla-edges'
PIC = np.load(os.path.join(CACHE, 'clean.npy')); RES = 0.0625; X0, Z0 = -60.0, -180.0
L = json.load(open(os.path.join(ROOT, 'src/race/rapla.json')))
P = np.array(L['pts']); HW = np.array(L['hw']); N = len(P)
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.linalg.norm(T, axis=1)[:, None]; NR = np.stack([-T[:, 1], T[:, 0]], 1)
STEP = np.linalg.norm(np.roll(P, -1, 0) - P, axis=1).mean()


def world(s, n):
    """s in lap points (fractional, any sign), n metres right -> x, z"""
    s = np.asarray(s, float); n = np.asarray(n, float)
    i = np.floor(s).astype(int); f = s - i; a = i % N; b = (i + 1) % N
    c = P[a] * (1 - f)[..., None] + P[b] * f[..., None]; nr = NR[a] * (1 - f)[..., None] + NR[b] * f[..., None]
    nr /= np.linalg.norm(nr, axis=-1)[..., None]
    return c + nr * n[..., None]


def strip(s0, s1, n0, n1, ppm):
    S, Nn = np.meshgrid(np.arange(s0, s1, 1 / (ppm * STEP)), np.arange(n0, n1, 1 / ppm), indexing='ij')
    W = world(S, Nn)
    return np.stack([map_coordinates(PIC[..., c].astype(np.float32), [(W[..., 1] - Z0) / RES - 0.5, (W[..., 0] - X0) / RES - 0.5], order=1) for c in range(3)], -1)


# the grid and the pit lane straightened, and how much whiter each pixel is than the ground round it
PPM = 16; S0, S1, N0, N1 = -44, 44, -6, 15
im = strip(S0, S1, N0, N1, PPM); m = im.min(-1); w = m - gaussian_filter(m, PPM * 0.8)
row = lambda s: int(round((s - S0) * PPM * STEP)); col = lambda n: (n - N0) * PPM
THR = 9


def follow(s, n, dirn, lost_m=1.0, win=0.22):
    pts = []; r = row(s); c = col(n); slope = 0.0; lost = 0; last = None
    while 0 <= r < w.shape[0]:
        a = int(round(c - win * PPM)); b = int(round(c + win * PPM)) + 1
        if a < 0 or b > w.shape[1]: break
        seg = w[r, a:b]
        if seg.max() > THR:
            k = np.arange(a, b); mk = seg > max(THR, seg.max() * 0.5); cc = float((k[mk] * seg[mk]).sum() / seg[mk].sum())
            if last is not None: slope = 0.8 * slope + 0.2 * (cc - last[1]) / max(1, abs(r - last[0]))
            c = cc; last = (r, cc); pts.append((r, cc)); lost = 0
        else:
            lost += 1; c += slope
            if lost > lost_m * PPM: break
        r += dirn
    return pts


def rdp(Q, eps):
    if len(Q) < 3: return Q
    a, b = Q[0], Q[-1]; d = b - a; ln = np.hypot(*d)
    dist = np.abs(d[0] * (Q[:, 1] - a[1]) - d[1] * (Q[:, 0] - a[0])) / ln if ln > 1e-9 else np.hypot(*(Q - a).T)
    i = int(dist.argmax())
    if dist[i] <= eps: return np.array([a, b])
    return np.vstack([rdp(Q[:i + 1], eps)[:-1], rdp(Q[i:], eps)])


hw = lambda q: np.interp(np.asarray(q) % N, np.arange(N + 1), np.append(HW, HW[0]))
out = []


def put(ss, nn, wd, eps=0.025):
    W = rdp(world(np.asarray(ss, float), np.asarray(nn, float)), eps)
    out.append([wd] + [[round(float(x), 2), round(float(z), 2)] for x, z in W])


# The grid's own frame: the lap's middle line wobbles by 0.15 m about nine lap points before the line (the pit lane's
# line joins the right edge there), and four lines straight in the lap's frame took the wobble with them (Martin, 14 Dec
# 2026, circling it on a screenshot: "straighten the kink that the start grid has in the middle"). From GRID_S on the
# grid is laid along the straight from the middle line's point there to the start line's, the lap's own curve before
# it, the two blended over three lap points.
GRID_S = -17.0
_ga = world(GRID_S, 0.0); _gd = world(0.0, 0.0) - _ga; _gl = float(np.linalg.norm(_gd)); _gd = _gd / _gl; _gn = np.array([-_gd[1], _gd[0]])
def grid_world(s, n):
    s = np.asarray(s, float); n = np.asarray(n, float)
    straight = _ga + _gd * ((s - GRID_S) / -GRID_S * _gl)[..., None] + _gn * n[..., None]
    k = np.clip((s - (GRID_S - 3)) / 3, 0, 1); k = (k * k * (3 - 2 * k))[..., None]
    return world(s, n) * (1 - k) + straight * k
def put_grid(ss, nn, wd, eps=0.025):
    W = rdp(grid_world(np.asarray(ss, float), np.asarray(nn, float)), eps)
    out.append([wd] + [[round(float(x), 2), round(float(z), 2)] for x, z in W])


# ---- the grid: four lines along, their distance from the middle read at four rows; the boxes' fronts
along = {'L1': [-2.94, -3.0, -3.06, -3.19], 'L2': [-0.81, -0.94, -0.94, -1.06], 'R1': [0.94, 1.0, 1.06, 1.06], 'R2': [3.06, 3.06, 3.19, 3.19]}
sm = np.array([-22, -16, -10, -3.75]); fit = {k: np.polyfit(sm, v, 1) for k, v in along.items()}
at = lambda k, s: np.polyval(fit[k], s)
crossL = [-25.25, -23.14, -21.08, -19.05, -17.06, -15.03, -13.04, -11.04, -9.11, -7.09, -5.09, -3.07, -1.07]
crossR = [-24.94, -23.04, -21.11, -19.12, -17.12, -15.13, -13.16, -11.14, -9.11, -7.15, -5.15, -3.16, -1.16]
for k, c in (('L1', crossL), ('L2', crossL), ('R1', crossR), ('R2', crossR)):
    ss = np.arange(c[0], 0.01, 0.5); ss[-1] = 0; put_grid(ss, at(k, ss), 0.11)
for s in crossL: put_grid([s, s], [at('L1', s), at('L2', s)], 0.11)
for s in crossR: put_grid([s, s], [at('R1', s), at('R2', s)], 0.11)
# ---- the start line, edge to edge
put([0.07, -0.05], [-hw(0) - 0.05, hw(0) + 0.05], 0.24)
# ---- the pit lane's lines, followed along the photo's own: [seed s, n, from, to]
for s, n, a, b in [(-24, 5.44, -33.3, -9.5), (-24, 9.25, -36.8, 2.2), (2, 6.88, 0.2, 9.0), (5, 9.94, 2.2, 12.2), (20, 2.25, 10.0, 27.3)]:
    p = np.array(follow(s, n, -1)[::-1] + follow(s, n, 1)[1:], float)
    ss = S0 + p[:, 0] / (PPM * STEP); nn = N0 + p[:, 1] / PPM
    g = np.arange(a, b + 1e-9, 0.125); nn = np.interp(g, ss, nn)            # (0.25 m steps, gaps bridged straight)
    nn = gaussian_filter1d(median_filter(nn, 17, mode='nearest'), 5, mode='nearest')
    put(g, nn, 0.12)
# ---- the dashes of the right edge at the paddock road's mouth: the first and the last run are the whole line's ends
g = np.arange(27, 38, 1 / (PPM * STEP))
prof = np.array([w[row(s), int(round(col(hw(s)))) - 3:int(round(col(hw(s)))) + 4].max() for s in g])
on = gaussian_filter1d(prof, 2) > 12; runs = []; i = 0
while i < len(on):
    if on[i]:
        j = i
        while j < len(on) and on[j]: j += 1
        runs.append((round(float(g[i]), 2), round(float(g[j - 1]), 2))); i = j
    else: i += 1
res = {'lines': out, 'dashes': [list(r) for r in runs[1:-1]], 'edgeGap': [runs[0][1], runs[-1][0]]}
print(len(out), 'lines,', sum(len(l) - 2 for l in out), 'pieces,', len(res['dashes']), 'dashes, the edge open', res['edgeGap'])
if '--dry' not in sys.argv:
    json.dump(res, open(os.path.join(ROOT, 'src/world/rpl/lines.json'), 'w'), separators=(',', ':'))
