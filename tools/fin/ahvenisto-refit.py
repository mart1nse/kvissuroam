"""Ahvenisto: both edges read again from six years of air photos together, as one smooth line a side.

    FIN_SRC=<unzipped pack> python3 tools/fin/ahvenisto-refit.py /path/track.json <dir of rgb<year>.tif>

Martin, 20 Dec 2026, of the evened edges drawn over the photo: "It still has mistakes. Do you have any other photos or
input to consult with". The first reading took each station by itself from one photo (2026), the stadium's by hand
within a metre, and evened the result: on the pit straight the edge wandered a metre about a wall that is dead straight,
and a parked car, a tree's shadow or a crown moved it. The National Land Survey's open orthophotos (CC BY 4.0) have the
same sheet, M4131A, flown in 2010, 2015, 2018, 2020, 2023 and 2026 (the mirror's
mml/orto/normal_color_3067/<flight>/<year>/M41/02m/1/M4131A.jp2, cut to the pack's box as rgb<year>.tif; see README).
The sun stands elsewhere in each, so a shadow is in one place only once and the tarmac's edge in the same place always.

  1. Every year's photo is laid out along the trace (stations down, metres across), and each pixel scored by how much it
     looks like the tarmac at the trace there, in that year's own light. Shade says nothing.
  2. Each year is moved sideways onto 2026 (the sheets differ by up to a metre), by what makes their scores agree.
  3. The evidence of an edge is where that score falls going outward, summed over the years (2026 double: it is the
     photo the game's ground shows), with the scan's edge (seen between branches) and, faintly, the edge as it stood.
  4. One line a side is drawn through that evidence that may move only 0.25 m between stations 2 m apart and pays for
     every move (dynamic programming over the whole lap, closed), so a straight edge comes out straight and a misread of
     a few stations cannot pull it.

Writes L and R back into track.json (the first reading kept as L0, R0) and marks it `refit`. Nothing of the photos
ships.
"""
import json
import os
import sys

import numpy as np
import rasterio
from scipy import ndimage

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

YEARS = {2010: 0.6, 2015: 0.8, 2018: 1.0, 2020: 1.0, 2023: 0.8, 2026: 1.5}
OFF = np.arange(-14, 14.001, 0.125); C = len(OFF) // 2
STEP_MAX = 2                                        # states (0.125 m) an edge may move between stations
MOVE_COST = 0.55
LO, HI = 2.0, 13.0                                  # m from the trace an edge may lie


def strip(path, p, r, shift=None):
    with rasterio.open(path) as s:
        a = s.read().astype(np.float32); T = s.transform
    q = p if shift is None else p + r * shift[:, None]
    E = q[:, 0, None] + r[:, 0, None] * OFF; N = q[:, 1, None] + r[:, 1, None] * OFF
    col = (E - T.c) / T.a - 0.5; row = (N - T.f) / T.e - 0.5
    return np.stack([ndimage.map_coordinates(a[c], [row, col], order=1, mode='nearest') for c in range(3)], 2)


def likeness(S):
    """How much each pixel of a strip looks like the tarmac at the trace (0..1), and where the light says nothing."""
    S = ndimage.uniform_filter1d(S, 3, axis=0, mode='wrap')
    lum = S.mean(2); grn = S[..., 1] - (S[..., 0] + S[..., 2]) / 2
    mid = slice(C - 10, C + 11)                     # 1.25 m each side of the trace
    l0 = ndimage.median_filter(np.median(lum[:, mid], 1), 5, mode='wrap')
    g0 = ndimage.median_filter(np.median(grn[:, mid], 1), 5, mode='wrap')
    thr = 0.55 * np.percentile(l0, 75)
    d2 = ((lum - l0[:, None]) / np.maximum(0.2 * l0[:, None], 22)) ** 2 + ((grn - g0[:, None]) / 7.0) ** 2
    like = 1 / (1 + d2)
    dark = (lum < thr) | (l0 < thr)[:, None]
    return like, dark


def falls(like, dark):
    """Evidence of an edge at each offset: the fall of likeness going outward, both sides, none in or next to shade."""
    g = np.zeros_like(like)
    g[:, C + 2:-2] = like[:, C:-4] - like[:, C + 4:]          # over 0.5 m, centred
    g[:, 2:C - 1] = like[:, 4:C + 1] - like[:, :C - 3]
    bad = ndimage.binary_dilation(dark, structure=np.ones((1, 9)))
    g[bad] = 0
    return np.maximum(g, 0)


def register(ev, ref):
    """Sideways shift (m, along the driver's right) that lays a year's evidence on the reference's, a smooth value a station."""
    n = len(ev); sh = np.arange(-12, 13)             # 0.125 m steps, 1.5 m each way
    score = np.zeros((n, len(sh)))
    for k, s in enumerate(sh):
        m = np.roll(ev, s, axis=1) * ref
        score[:, k] = m[:, 16:-16].sum(1)
    score = ndimage.uniform_filter1d(score, 61, axis=0, mode='wrap')      # 120 m of the lap decide together
    best = sh[np.argmax(score, 1)] * 0.125
    weak = score.max(1) < 0.15 * np.median(score.max(1))
    best[weak] = np.nan
    x = np.arange(n); ok = np.isfinite(best)
    best = np.interp(x, x[ok], best[ok], period=n)
    return ndimage.gaussian_filter1d(ndimage.median_filter(best, 41, mode='wrap'), 20, mode='wrap')


def path(E):
    """The line through evidence E (stations x states) that gains the most, paying for moves; closed round the lap."""
    n, m = E.shape
    E3 = np.r_[E, E, E]
    best = np.zeros(m); back = np.zeros((3 * n, m), np.int8)
    idx = np.arange(m)
    for i in range(3 * n):
        cand = np.full((2 * STEP_MAX + 1, m), -1e9)
        for j, d in enumerate(range(-STEP_MAX, STEP_MAX + 1)):
            src = idx - d; ok = (src >= 0) & (src < m)
            cand[j, ok] = best[src[ok]] - MOVE_COST * d * d
        k = np.argmax(cand, 0); back[i] = k - STEP_MAX
        best = cand[k, idx] + E3[i]
    out = np.zeros(3 * n, int); s = int(np.argmax(best))
    for i in range(3 * n - 1, -1, -1):
        out[i] = s; s -= back[i, s]
    return out[n:2 * n]


def first_edge(like, dark, side):
    """Going outward from the trace, the first place a side stops looking like the tarmac for half a metre (m; NaN
    where shade lies on the way, which is no evidence either way)."""
    n = len(like); out = np.full(n, np.nan)
    idx = C + side * np.arange(0, C - 4)
    lk = like[:, idx]; dk = dark[:, idx]
    off = lk < 0.5
    run = off[:, :-3] & off[:, 1:-2] & off[:, 2:-1] & off[:, 3:]
    run[:, :12] = False                              # never within 1.5 m of the trace
    for i in range(n):
        k = np.nonzero(run[i])[0]
        if len(k) and not dk[i, :k[0] + 5].any():
            out[i] = k[0] * 0.125 - 0.06
    return out


def refit(tr, photos):
    from common import crossing_widths
    p = np.array(tr['p']); n = len(p)
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
    r = np.c_[t[:, 1], -t[:, 0]]
    L0, R0 = crossing_widths(tr, even=True)
    like26, dark26 = likeness(strip(f'{photos}/rgb2026.tif', p, r))
    ref = falls(like26, dark26)
    cand = {}
    for y, w in YEARS.items():
        f = f'{photos}/rgb{y}.tif'
        if not os.path.exists(f):
            continue
        if y == 2026:
            lk, dk, sh = like26, dark26, np.zeros(n)
        else:
            sh = register(falls(*likeness(strip(f, p, r))), ref)
            lk, dk = likeness(strip(f, p, r, -sh))
        cand[y] = (w, first_edge(lk, dk, -1), first_edge(lk, dk, 1))
        print(y, 'moved onto 2026 by %.2f m on average, %.2f at most; stations it reads L %d R %d' % (
            np.abs(sh).mean(), np.abs(sh).max(), np.isfinite(cand[y][1]).sum(), np.isfinite(cand[y][2]).sum()))
    k = np.arange(n); wood = (k >= 385) & (k < 1312)
    num = lambda key: np.array([np.nan if v is None else v for v in tr[key]], float)
    near = lambda at, reach: np.abs(((k - at + n // 2) % n) - n // 2) * tr['step'] <= reach
    cross = near(tr['crossing']['upper'], 26) | near(tr['crossing']['lower'], 26)
    o = np.arange(LO, HI + 0.001, 0.125)
    repaved = (k * tr['step'] >= 560) & (k * tr['step'] <= 760)
    ps = np.c_[ndimage.gaussian_filter1d(p[:, 0], 6, mode='wrap'), ndimage.gaussian_filter1d(p[:, 1], 6, mode='wrap')]
    wob = ((p - ps) * r).sum(1)                       # m the trace stands to the right of itself evened
    # (only where the lap runs straight or nearly: in a bend the evened trace cuts the corner, which is no wander)
    hd = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
    kap = np.abs(ndimage.gaussian_filter1d(np.gradient(np.r_[hd[-30:] - 2 * np.pi * round((hd[-1] - hd[0]) / (2 * np.pi)), hd, hd[:30] + 2 * np.pi * round((hd[-1] - hd[0]) / (2 * np.pi))]), 6)[30:-30]) / tr['step']
    wob *= ndimage.gaussian_filter1d(np.clip((1 / np.maximum(kap, 1e-4) - 60) / 60, 0, 1), 4, mode='wrap')
    print('the trace wanders about its even self by %.2f m on average, %.2f at most' % (np.abs(wob).mean(), np.abs(wob).max()))
    bump = lambda at, sd: np.where(np.isfinite(at)[:, None], np.exp(-0.5 * ((o[None] - np.nan_to_num(at)[:, None]) / sd) ** 2), 0)
    res = {}; used = {}
    for name, j, cur in (('L', 1, L0), ('R', 2, R0)):
        c26 = cand[2026][j]; lit = np.isfinite(c26)
        # Every year speaks, 2026 a little louder (it is the photo the game's ground shows): the tarmac's real edge is
        # where several years put it, and what one year alone shows there (a lane of newer tarmac, a parked car, a
        # shadow's rim) is outvoted. In 2018 and 2020 the stadium's track lay between grass on both sides, where 2026
        # has aprons paved up to it in tones of their own.
        E = np.zeros((n, len(o))); others = np.zeros_like(E)
        for y, c in cand.items():
            if y != 2026:
                others += c[0] * bump(c[j], 0.35)
        # (the loop round the paddock, 560 to 760 m, was a narrow road between sand and grass until 2023 and lies in
        # a paved field since: there the earlier years show another track, and 2026 speaks alone where it is lit)
        E = cand[2026][0] * bump(c26, 0.35) + np.where((repaved & lit)[:, None], 0, others)
        scan = np.where(wood, num('int' + name) + 0.4, np.nan)
        E += 0.5 * bump(scan, 0.35)
        # a crown over the edge reads as an edge well inside the scan's: under trees the photos count little there
        E = np.where(np.isfinite(scan)[:, None] & (o[None] < np.nan_to_num(scan)[:, None] - 1.0), E * 0.15, E)
        E += 0.12 * bump(cur, 0.8)
        # at the bridge every reading is the deck, its shadow and the other road: the edge as it was carried stays
        E = np.where(cross[:, None], bump(cur, 0.3), E)
        # The trace itself wanders by half a metre over some 40 m (it was laid through the first reading), so an edge
        # that keeps its distance from the trace wanders with it. The line is drawn in distances from the trace evened
        # over 12 m instead: each station's evidence is moved by where the trace stands from that even line.
        sgn = 1 if name == 'R' else -1
        Es = np.stack([np.interp(o - sgn * wob[i], o, E[i], left=0, right=0) for i in range(n)])
        a = ndimage.gaussian_filter1d(o[path(Es)], 1.5, mode='wrap')
        res[name] = np.clip(a - sgn * wob, LO, HI)
        used[name] = np.where(cross, 0, np.where(lit, 1, np.where(others.max(1) > 0.5, 2, np.where(np.isfinite(scan), 3, 0))))
    for name, cur in (('L', L0), ('R', R0)):
        d = res[name] - cur
        print(name, 'moved from the evened edge: mean %.2f m, p95 %.2f, max %.2f; stations over 0.5 m: %d; read from 2026 %d, other years %d, scan %d, carried %d' % (
            np.abs(d).mean(), np.percentile(np.abs(d), 95), np.abs(d).max(), (np.abs(d) > 0.5).sum(),
            (used[name] == 1).sum(), (used[name] == 2).sum(), (used[name] == 3).sum(), (used[name] == 0).sum()))
    return res


if __name__ == '__main__':
    tr = json.load(open(sys.argv[1]))
    if tr.get('refit'):
        tr['L'], tr['R'] = tr['L0'], tr['R0']; tr.pop('refit')
    res = refit(tr, sys.argv[2])
    tr['L0'], tr['R0'] = tr['L'], tr['R']
    tr['L'], tr['R'] = np.round(res['L'], 3).tolist(), np.round(res['R'], 3).tolist()
    tr['refit'] = sorted(YEARS)
    json.dump(tr, open(sys.argv[1], 'w'))
    print('written', sys.argv[1])
