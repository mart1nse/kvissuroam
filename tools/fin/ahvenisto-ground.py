"""Ahvenisto: the track's own surface from the two open lidar surveys: height, grade and crossfall at every 2 m.

    FIN_SRC=<pack> python3 tools/fin/ahvenisto-ground.py edges.json [track.json]

At each station a plane z = h + grade * along + cross * across is fitted (Huber) to the ground returns of both
surveys between the traced edges less 0.5 m, 5 m each way along. Positive cross = rising to the driver's right (a
left-hander banked inward). Each survey is also fitted by itself, for the table of bends: agreement between 2020 and
2026 says the figure repeats, not that it is exact.
The crossing: both surveys class the upper road's deck as ground, so near it a station keeps only the returns within
0.6 m of the plane its neighbour found, walking away from the crossing along its own road; where the lower road has
too few returns under the deck its height is carried through from both approaches (a cubic through their heights and
grades), never from the deck's returns and never zero.
"""
import json
import os
import sys
import numpy as np
from scipy.spatial import cKDTree
from scipy.signal import savgol_filter
from scipy import ndimage
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import lidar

d = json.load(open(sys.argv[1])); p = np.array(d['p']); L = np.array(d['L']); R = np.array(d['R']); n = len(p); step = d['step']
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]; r = np.c_[t[:, 1], -t[:, 0]]
G = {}
for yr in (20, 26):
    xyz, cls, it = lidar(yr); G[yr] = xyz[cls == 2]
ALL = np.concatenate([G[20], G[26]]); WHO = np.r_[np.zeros(len(G[20]), int), np.ones(len(G[26]), int)]
T = cKDTree(ALL[:, :2])

from shapely.geometry import LineString
half = n // 2
ix = LineString(p[:half]).intersection(LineString(p[half:]))
CX = np.array([ix.x, ix.y]); dc = np.linalg.norm(p - CX, axis=1)
iu = int(np.argmin(np.where(np.arange(n) < half, dc, 9e9))); il = int(np.argmin(np.where(np.arange(n) >= half, dc, 9e9)))


def huber_plane(u, v, z, it=6):
    M = np.c_[np.ones(len(u)), u, v]; w = np.ones(len(u))
    for _ in range(it):
        c = np.linalg.lstsq(M * w[:, None], z * w, rcond=None)[0]
        res = z - M @ c; s = max(1.4826 * np.median(np.abs(res)), 0.01)
        w = np.sqrt(np.minimum(1.0, 1.5 * s / np.maximum(np.abs(res), 1e-9)))
    return c, float(np.sqrt(np.mean(res ** 2)))


def station(i, prior=None, who=None, half_u=5.0):
    j = np.array(T.query_ball_point(p[i], 14.0))
    if len(j) == 0:
        return None
    q = ALL[j]; dd = q[:, :2] - p[i]; u = dd @ t[i]; v = dd @ r[i]
    m = (np.abs(u) < half_u) & (v > -L[i] + 0.5) & (v < R[i] - 0.5)
    if who is not None:
        m &= WHO[j] == who
    if prior is not None:
        m &= np.abs(q[:, 2] - (prior[0] + prior[1] * u + prior[2] * v)) < 0.6
    if m.sum() < 10 or (v[m].max() - v[m].min()) < 0.5 * (L[i] + R[i] - 1.0):
        return None
    c, rmse = huber_plane(u[m], v[m], q[m, 2])
    return c, rmse, int(m.sum())


def walk(who=None):
    H = np.full((n, 3), np.nan); RM = np.full(n, np.nan); CNT = np.zeros(n, int)
    near = dc < 30
    for i in np.nonzero(~near)[0]:
        f = station(i, who=who)
        if f:
            H[i], RM[i], CNT[i] = f
    # into the crossing from both sides of each road, each keeping to its own level
    for centre in (iu, il):
        for sgn in (1, -1):
            i = centre + sgn * 16
            while np.isnan(H[i % n, 0]):
                i += sgn
            prior = H[i % n].copy()
            k = i - sgn
            while (k - centre) * sgn > -1:
                pr = prior.copy(); pr[0] -= sgn * pr[1] * step          # carried one station on
                f = station(k % n, prior=pr, who=who)
                if f and abs(f[0][0] - pr[0]) < 0.25:
                    cand = f[0]
                    if np.isnan(H[k % n, 0]):
                        H[k % n], RM[k % n], CNT[k % n] = f
                    prior = cand
                else:
                    prior = pr
                k -= sgn
    return H, RM, CNT


H, RM, CNT = walk()
H20, _, C20 = walk(0); H26, _, C26 = walk(1)
miss = np.isnan(H[:, 0])
print('stations', n, 'without a fit', int(miss.sum()), 'at', sorted(set((np.nonzero(miss)[0] * step).astype(int).tolist()))[:40])
x = np.arange(n)


def fill(v, cubic=False):
    ok = np.isfinite(v)
    return np.interp(x, x[ok], v[ok], period=n)


h = H[:, 0].copy()
# the lower road under the deck: a cubic through both approaches' heights and grades
gap = np.nonzero(miss)[0]
if len(gap):
    for run in np.split(gap, np.nonzero(np.diff(gap) > 1)[0] + 1):
        a, b = run[0] - 1, run[-1] + 1
        ga = np.nanmedian(np.diff(h[a - 4:a + 1])); gb = np.nanmedian(np.diff(h[b:b + 5]))
        m_ = b - a; s_ = (np.arange(1, m_)) / m_
        h00 = 2 * s_ ** 3 - 3 * s_ ** 2 + 1; h10 = s_ ** 3 - 2 * s_ ** 2 + s_; h01 = -2 * s_ ** 3 + 3 * s_ ** 2; h11 = s_ ** 3 - s_ ** 2
        h[run] = h00 * h[a] + h10 * m_ * ga + h01 * h[b] + h11 * m_ * gb
        print(' carried through %d..%d m: %.2f -> %.2f, grades %.1f %% and %.1f %%' % (a * step, b * step, h[a], h[b], ga / step * 100, gb / step * 100))
cross = fill(H[:, 2]); cross20 = fill(H20[:, 2]); cross26 = fill(H26[:, 2])
hs = savgol_filter(np.r_[h[-20:], h, h[:20]], 7, 2)[20:-20]                    # 14 m window: a crest keeps its top
cs = savgol_filter(np.r_[cross[-20:], ndimage.median_filter(cross, 5, mode='wrap'), cross[:20]], 9, 2)[20:-20]
print('height: low %.2f at %d m, high %.2f at %d m, span %.2f m' % (hs.min(), hs.argmin() * step, hs.max(), hs.argmax() * step, hs.max() - hs.min()))
print('fit rmse median %.3f p95 %.3f m; returns per station median %d min %d' % (np.nanmedian(RM), np.nanpercentile(RM, 95), np.median(CNT[CNT > 0]), CNT[CNT > 0].min()))
print('smoothing moved the height by at most %.3f m' % np.abs(hs - h).max())
grade = np.gradient(np.r_[hs[-1], hs, hs[0]], step)[1:-1]
print('grade: steepest climb %.1f %% at %d m, steepest fall %.1f %% at %d m' % (grade.max() * 100, grade.argmax() * step, grade.min() * 100, grade.argmin() * step))
print('crossing: upper road at %d m, %.2f; lower road at %d m, %.2f; deck top over the lower road %.2f m' % (iu * step, hs[iu], il * step, hs[il], hs[iu] - hs[il]))

# bends: signed curvature of the line, a bend = a run tighter than 120 m radius
tt = np.arctan2(t[:, 1], t[:, 0]); curv = np.angle(np.exp(1j * (np.roll(tt, -1) - np.roll(tt, 1)))) / (2 * step)      # + = left
curv = ndimage.uniform_filter1d(curv, 5, mode='wrap')
tight = np.abs(curv) > 1 / 120
bends = []
i = 0
lab = np.where(tight, np.sign(curv), 0)
start = int(np.nonzero(lab == 0)[0][0])
order = (np.arange(n) + start) % n
run = []
for k in order:
    if lab[k] != 0 and (not run or lab[k] == lab[run[-1]]):
        run.append(k)
    else:
        if len(run) * step > 16:
            bends.append(run)
        run = [k] if lab[k] != 0 else []
if len(run) * step > 16:
    bends.append(run)
print('\nbends (s from, to; way; tightest radius; height from, to; tilt inward %: 2020, 2026, both; fit rmse; returns)')
table = []
for b in bends:
    b = np.array(b); left = curv[b].mean() > 0
    sgn = 1 if left else -1                                   # inward tilt: a left-hander rises to the right
    row = dict(s0=round(float(b[0] * step)), s1=round(float(b[-1] * step)), way='L' if left else 'R', radius=round(float(1 / np.abs(curv[b]).max())),
               h0=round(float(hs[b[0]]), 2), h1=round(float(hs[b[-1]]), 2),
               tilt20=round(float(sgn * np.nanmean(H20[b, 2]) * 100), 1), tilt26=round(float(sgn * np.nanmean(H26[b, 2]) * 100), 1),
               tilt=round(float(sgn * cs[b].mean() * 100), 1), peak=round(float((sgn * cs[b]).max() * 100), 1),
               rmse=round(float(np.nanmean(RM[b])), 3), returns=int(np.mean(CNT[b])))
    table.append(row)
    print(' %4d-%4d %s  R %3d m  %6.2f -> %6.2f   %5.1f %5.1f  %5.1f (peak %4.1f)  %.3f  %d' % (row['s0'], row['s1'], row['way'], row['radius'], row['h0'], row['h1'], row['tilt20'], row['tilt26'], row['tilt'], row['peak'], row['rmse'], row['returns']))
out = dict(d)
out.update(h=np.round(hs, 3).tolist(), cross=np.round(cs, 4).tolist(), cross20=[None if not np.isfinite(v) else round(float(v), 4) for v in H20[:, 2]],
           cross26=[None if not np.isfinite(v) else round(float(v), 4) for v in H26[:, 2]], rmse=[None if not np.isfinite(v) else round(float(v), 3) for v in RM],
           carried=miss.astype(int).tolist(), crossing=dict(e=float(CX[0]), n=float(CX[1]), upper=iu, lower=il), bends=table)
json.dump(out, open(sys.argv[2] if len(sys.argv) > 2 else '/tmp/fin/work/track.json', 'w'))
