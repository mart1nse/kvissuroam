"""Ahvenisto: the lap's middle line and both edges, traced independently of the supplied draft.

    FIN_SRC=<unzipped pack> python3 tools/fin/ahvenisto-edges.py [out.json]

Evidence, kept apart (nothing is forced to the operator's 2,840 m):
  photo   the 2026 air photo (0.5 m) with its false-colour twin: sunlit, grey, not vegetation = tarmac. Shade is no
          evidence either way.
  scan    return intensity of the ground points of the two open surveys (2020, 2026), each normalised by itself,
          read across the track from the points within 7 m along it. The only evidence under the trees of the
          western low section. Its threshold reads narrower than the photo; the bias is measured where both see
          the edge and added.
  hand    the stadium (the pit straight, the first bend, the loop round the paddock): tarmac meets paved aprons
          there, so the edge is the painted line, picked by hand off 3x zooms of the photo (about 1 m), then
          snapped to the detected white paint within 1.5 m where there is some.
The result: src-frame points every 2 m with left and right widths, the evidence of each, and the disagreement
between photo and scan. Lap direction is clockwise (the pit straight is driven south-east).
"""
import json
import sys
import os
import numpy as np
from scipy import ndimage
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import lidar, raster, arclen

X0, Y1 = 359780.0, 6766180.0                       # the pack's rasters: west edge, north edge
rgbr, _, _ = raster('rgb26'); rgb = np.moveaxis(rgbr, 0, 2).astype(float)
cir, _, _ = raster('cir26')
ndvi = (cir[0].astype(float) - cir[1]) / np.maximum(cir[0].astype(float) + cir[1], 1)
lum = rgb.mean(2); sat = (rgb.max(2) - rgb.min(2)) / np.maximum(rgb.max(2), 1)
white = (lum - ndimage.median_filter(lum, 9) > 22) & (lum > 120) & ((rgb.max(2) - rgb.min(2)) < 40)
sun = lum >= 62
asun = (sun & (sat < 0.16) & (lum < 215) & (ndvi < 0.08)) | white


def zoom(ox, oy, pts):
    """Points picked on a 3x zoom whose top left is photo pixel (ox, oy) -> east, north."""
    a = np.array(pts, float)
    return np.c_[X0 + (ox + a[:, 0] / 3) / 2, Y1 - (oy + a[:, 1] / 3) / 2]


# The draft's control points (photo pixels of a window at E 359820, N 6766080), with the stadium's loop put on the
# racing tarmac west of the paddock's grass island: the draft cut straight through the island.
SEED = np.array([
    [1215, 365], [1312, 504], [1407, 640], [1427, 682], [1430, 720], [1420, 750], [1390, 780], [1345, 806], [1305, 823], [1253, 827],
    [1205, 818], [1167, 796], [1136, 765], [1118, 728], [1113, 682], [1115, 618], [1122, 545], [1120, 500],
    [1105, 457], [1077, 390], [1027, 363], [980, 343], [958, 310], [954, 273], [965, 243], [962, 222], [943, 208], [910, 200],
    [875, 195], [843, 200], [800, 221], [739, 258], [703, 300], [684, 339], [670, 399], [660, 517], [652, 561], [633, 597], [602, 623],
    [559, 640], [508, 646], [440, 639], [338, 624], [233, 612], [190, 618], [165, 639], [157, 669], [172, 724], [205, 797], [248, 879],
    [309, 961], [375, 1025], [422, 1047], [459, 1043], [495, 1021], [590, 928], [667, 852], [687, 817], [685, 776], [660, 742],
    [626, 727], [581, 728], [505, 764], [467, 781], [429, 773], [402, 749], [396, 711], [406, 675], [438, 632], [500, 550], [548, 486],
    [560, 451], [552, 422], [525, 401], [487, 400], [409, 430], [342, 455], [311, 452], [291, 430], [292, 394], [317, 340], [361, 259],
    [403, 210], [472, 159], [549, 135], [628, 123], [807, 128], [924, 133], [995, 146], [1059, 170], [1103, 207], [1149, 270]], float) * [.5, -.5] + [359820, 6766080]

# Hand-picked stadium edges (driver's left and right), in lap order
HAND_L = np.r_[
    zoom(990, 330, [(0, 8), (100, 8), (200, 12), (300, 30), (400, 62), (480, 100), (560, 150), (620, 200), (660, 262)]),
    zoom(1190, 360, [(110, 255), (170, 340), (230, 425), (300, 520), (340, 575), (400, 660)]),
    zoom(1370, 560, [(0, 300), (60, 395), (110, 470), (170, 560), (230, 640), (290, 720), (340, 790)]),
    zoom(1270, 820, [(655, 0), (700, 100), (745, 190), (768, 270), (770, 340), (752, 405), (710, 465), (650, 515), (580, 560), (500, 600),
                     (400, 625), (300, 645), (200, 655), (100, 650), (0, 640)])]
HAND_R = np.r_[
    zoom(990, 330, [(0, 48), (100, 48), (200, 55), (240, 62), (300, 85), (420, 165), (490, 235), (540, 290)]),
    zoom(1190, 360, [(0, 250), (60, 340), (100, 400), (180, 500), (240, 580), (300, 660), (350, 740), (400, 820)]),
    zoom(1370, 560, [(0, 430), (50, 500), (100, 580), (160, 660), (220, 740), (270, 810)]),
    zoom(1270, 820, [(580, 90), (625, 160), (665, 230), (680, 300), (672, 370), (640, 430), (590, 480), (520, 520), (450, 548), (400, 560),
                     (300, 575), (200, 580), (100, 575), (0, 555)])]
HAND2_L = np.r_[
    zoom(1130, 640, [(190, 900), (170, 800), (158, 700), (155, 600), (158, 500), (160, 400), (162, 300), (160, 200), (155, 100), (140, 0)]),
    zoom(990, 330, [(540, 900), (500, 850), (450, 800), (400, 762), (300, 705), (230, 670), (165, 630), (125, 575), (103, 500), (100, 420),
                    (115, 350), (145, 300), (185, 268), (150, 235), (100, 205), (40, 190), (0, 182)])]
HAND2_R = np.r_[
    zoom(1130, 640, [(250, 900), (235, 800), (225, 700), (218, 600), (220, 500), (222, 400), (222, 300), (220, 200), (212, 100), (200, 0)]),
    zoom(990, 330, [(600, 900), (560, 840), (500, 775), (430, 715), (330, 660), (250, 620), (200, 575), (170, 520), (160, 450), (165, 380),
                    (185, 335), (205, 270), (195, 215), (150, 180), (100, 160), (0, 128)])]


def samp(a, e, n, order=1):
    return ndimage.map_coordinates(a.astype(float), [(Y1 - n) * 2 - 0.5, (e - X0) * 2 - 0.5], order=order, mode='nearest')


def resample(P, step=2.0):
    P = np.r_[P[:-1] if np.linalg.norm(P[0] - P[-1]) < 0.01 else P, P[:1]]
    s = arclen(P); cs = CubicSpline(s, P, bc_type='periodic')
    u = np.linspace(0, s[-1], 40000); d = cs(u); L = arclen(d)
    n = int(round(L[-1] / step))
    return cs(np.interp(np.arange(n) * L[-1] / n, L, u)), L[-1]


def frame(p):
    t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
    return t, np.c_[t[:, 1], -t[:, 0]]             # tangent; the driver's right in (east, north)


def sm(v, k):
    return ndimage.uniform_filter1d(ndimage.uniform_filter1d(v, k, mode='wrap'), k, mode='wrap')


LP = []
for yr in (20, 26):
    xyz, cls, it = lidar(yr); g = cls == 2
    LP.append((xyz[g, :2], it[g]))
OFFS = np.arange(-18, 18.01, 0.25); C = len(OFFS) // 2


def iprof(p, r, t, which=None, half_s=7.0, bw=1.0):
    out = np.full((len(p), len(OFFS)), np.nan)
    sel = LP if which is None else [LP[which]]
    pts = np.concatenate([a for a, _ in sel]); val = np.concatenate([b for _, b in sel])
    T = cKDTree(pts)
    for i in range(len(p)):
        j = T.query_ball_point(p[i], 20.0)
        if not j:
            continue
        d = pts[j] - p[i]; u = d @ t[i]; v = d @ r[i]; k = np.abs(u) < half_s
        v = v[k]; w = val[j][k]
        if len(v) < 8:
            continue
        D = (OFFS[:, None] - v[None, :]) / bw; K = np.exp(-0.5 * D * D); sw = K.sum(1)
        out[i] = np.where(sw > 1.2, (K * w).sum(1) / np.maximum(sw, 1e-9), np.nan)
    return out


def auto_edges(p, which=None):
    """Per station and side: the photo's edge and the scan's edge (m from the line), NaN where that evidence is silent."""
    t, r = frame(p)
    E = p[:, 0, None] + r[:, 0, None] * OFFS; N = p[:, 1, None] + r[:, 1, None] * OFFS
    S = samp(sun, E, N, 0) > 0.5
    A = ndimage.median_filter((samp(asun, E, N, 0) > 0.5).astype(float), size=(5, 1), mode='wrap') > 0.5
    IP = iprof(p, r, t, which)
    res = {}
    for name, side in (('L', -1), ('R', 1)):
        e_rgb = np.full(len(p), np.nan); e_int = np.full(len(p), np.nan)
        idx = np.arange(C, len(OFFS)) if side > 0 else np.arange(C, -1, -1)
        for i in range(len(p)):
            a = A[i, idx]; s_ = S[i, idx]
            run = ndimage.uniform_filter1d(((~a) & s_).astype(float), 3) > 0.99
            k = np.nonzero(run)[0]
            if len(k) and k[0] > 4 and s_[max(k[0] - 4, 0):k[0] - 1].all():
                e_rgb[i] = abs(OFFS[idx[k[0] - 1]]) - 0.125
            ip = IP[i, idx]
            if np.isfinite(ip[:60]).sum() > 40:
                th = max(np.nanmedian(ip[:8]) + 0.14, 0.33)
                k = np.nonzero(ip > th)[0]; k = k[k > 6]
                if len(k) and k[0] < len(idx) - 1:
                    a0, a1 = ip[k[0] - 1], ip[k[0]]
                    e_int[i] = abs(OFFS[idx[k[0] - 1]]) + 0.25 * ((th - a0) / (a1 - a0) if a1 > a0 else 0)
        res[name] = (e_rgb, e_int)
    return res


def ray_hit(p, r, poly, reach=13.0):
    """Distance along +r from each p to the polyline (NaN if none within reach)."""
    out = np.full(len(p), np.nan)
    a, b = poly[:-1], poly[1:]
    for i in range(len(p)):
        d = b - a; w = a - p[i]
        den = r[i, 0] * d[:, 1] - r[i, 1] * d[:, 0]
        with np.errstate(divide='ignore', invalid='ignore'):
            tt = (w[:, 0] * d[:, 1] - w[:, 1] * d[:, 0]) / den
            uu = (w[:, 0] * r[i, 1] - w[:, 1] * r[i, 0]) / den
        ok = (np.abs(den) > 1e-9) & (uu >= 0) & (uu <= 1) & (tt > 0) & (tt < reach)
        if ok.any():
            out[i] = tt[ok].min()
    return out


def snap_white(p, r, e, side, reach=1.5):
    """Move a hand-picked edge onto detected paint within reach; returns (edge, snapped?)."""
    out = e.copy(); hit = np.zeros(len(e), bool)
    for i in np.nonzero(np.isfinite(e))[0]:
        o = np.arange(e[i] - reach, e[i] + reach + 0.01, 0.125)
        q = p[i, None] + side * r[i, None] * o[:, None]
        w = samp(white, q[:, 0], q[:, 1], 1) > 0.4
        if w.any():
            k = np.nonzero(w)[0]; j = k[np.argmin(np.abs(o[k] - e[i]))]
            run = [j]
            while run[-1] + 1 < len(o) and w[run[-1] + 1]:
                run.append(run[-1] + 1)
            while run[0] - 1 >= 0 and w[run[0] - 1]:
                run.insert(0, run[0] - 1)
            if len(run) * 0.125 < 1.2:                # a line, not a white roof or a concrete slab
                out[i] = o[run].mean(); hit[i] = True
    return out, hit


def refine(p, r, e, side, lo=3.0, hi=1.5):
    """The stadium's racing tarmac is darker than its aprons: from a first guess of the edge, the first place going
    out where the photo stops looking like the tarmac at the line (paint, paler paving, grass, a wall's shadow)."""
    out = e.copy()
    mid = np.arange(-1.5, 1.51, 0.25)
    for i in np.nonzero(np.isfinite(e))[0]:
        q = p[i, None] + r[i, None] * mid[:, None]
        level = np.median(samp(lum, q[:, 0], q[:, 1]))
        if level < 62:
            continue                                   # the line itself in shade: no evidence
        o = np.arange(max(e[i] - lo, 2.0), e[i] + hi + 0.01, 0.125)
        q = p[i, None] + side * r[i, None] * o[:, None]
        l = samp(lum, q[:, 0], q[:, 1]); v = samp(ndvi, q[:, 0], q[:, 1])
        bad = (l > level + 26) | (l < level - 38) | (v > 0.1)
        bad = ndimage.uniform_filter1d(bad.astype(float), 3) > 0.6
        k = np.nonzero(bad)[0]
        if len(k):
            out[i] = o[k[0]]
    return out


def solve(p, bias):
    t, r = frame(p)
    res = auto_edges(p)
    out = {}
    for name, side, hands in (('L', -1, (HAND_L, HAND2_L)), ('R', 1, (HAND_R, HAND2_R))):
        e_rgb, e_int = res[name]
        hand = np.full(len(p), np.nan)
        for h in hands:
            d = ray_hit(p, side * r, h)
            hand = np.where(np.isfinite(d), d, hand)
        hand, snapped = snap_white(p, r, hand, side)
        e = np.where(np.isfinite(e_rgb), e_rgb, e_int + bias)
        e[e > 11] = np.nan
        src = np.where(np.isfinite(e_rgb), 1, 2)
        x = np.arange(len(e)); ok = np.isfinite(e)
        e = ndimage.median_filter(np.interp(x, x[ok], e[ok], period=len(e)), 9, mode='wrap')
        src[~ok] = 0
        use = np.isfinite(hand)
        e = np.where(use, hand, e); src = np.where(use, np.where(snapped, 4, 3), src)
        stad = (np.arange(len(p)) * 2.0 < 770) | (np.arange(len(p)) * 2.0 > 2625)
        ref = refine(p, r, np.where(stad, e, np.nan), side)
        e = np.where(stad, sm(ndimage.median_filter(np.where(np.isfinite(ref), ref, e), 13, mode='wrap'), 5), e)
        src = np.where(stad & (src < 3), 5, src)        # 5: the photo's tone step from a filled guess
        out[name] = (sm(e, 3), src, e_rgb, e_int)
    return out


if __name__ == '__main__':
    p, L0 = resample(SEED)
    # where both the photo and the scan see an edge on the plain wooded lap, how much narrower the scan reads
    res = auto_edges(p)
    st = np.arange(len(p)) * L0 / len(p)
    plain = (st > 780) & (st < 2600)
    dif = np.concatenate([(res[k][0] - res[k][1])[plain] for k in 'LR']); dif = dif[np.isfinite(dif) & (np.abs(dif) < 3)]
    bias = float(np.median(dif))
    print('scan reads narrower than the photo by %.2f m (median of %d), spread p95 %.2f m' % (bias, len(dif), np.percentile(np.abs(dif - bias), 95)))
    for it in range(16):
        o = solve(p, bias)
        t, r = frame(p)
        shift = np.clip((o['R'][0] - o['L'][0]) / 2, -2.5, 2.5)
        p, L = resample(p + r * sm(shift, 7)[:, None])
        print(it, 'length %.1f' % L, 'worst off-centre %.2f' % np.abs(shift).max())
    o = solve(p, bias); t, r = frame(p)
    # the line itself smoothed over 10 m (the edges stay where they were found), widths taken again from it
    le = p - r * o['L'][0][:, None]; re = p + r * o['R'][0][:, None]
    q = np.c_[sm(p[:, 0], 3), sm(p[:, 1], 3)]
    q = np.c_[sm(q[:, 0], 3), sm(q[:, 1], 3)]
    p2, L = resample(q); t2, r2 = frame(p2)
    near = cKDTree(p).query(p2)[1]
    Lw = ray_hit(p2, -r2, np.r_[le, le[:1]]); Rw = ray_hit(p2, r2, np.r_[re, re[:1]])
    Lw = np.where(np.isfinite(Lw), Lw, o['L'][0][near]); Rw = np.where(np.isfinite(Rw), Rw, o['R'][0][near])
    o = {'L': (Lw, o['L'][1][near], o['L'][2][near], o['L'][3][near]), 'R': (Rw, o['R'][1][near], o['R'][2][near], o['R'][3][near])}
    p, t, r = p2, t2, r2
    n = len(p)
    json.dump({
        'crs': 'EPSG:3067', 'length': round(L, 2), 'step': L / n, 'scanBias': round(bias, 3),
        'p': np.round(p, 3).tolist(), 'L': np.round(o['L'][0], 3).tolist(), 'R': np.round(o['R'][0], 3).tolist(),
        'srcL': o['L'][1].tolist(), 'srcR': o['R'][1].tolist(),            # 0 filled, 1 photo, 2 scan, 3 hand, 4 hand snapped to paint
        'rgbL': [None if not np.isfinite(v) else round(float(v), 2) for v in o['L'][2]],
        'intL': [None if not np.isfinite(v) else round(float(v), 2) for v in o['L'][3]],
        'rgbR': [None if not np.isfinite(v) else round(float(v), 2) for v in o['R'][2]],
        'intR': [None if not np.isfinite(v) else round(float(v), 2) for v in o['R'][3]],
    }, open(sys.argv[1] if len(sys.argv) > 1 else '/tmp/fin/work/edges.json', 'w'))
    print('length', round(L, 1), 'points', n, 'width mean %.2f min %.2f max %.2f' % ((o['L'][0] + o['R'][0]).mean(), (o['L'][0] + o['R'][0]).min(), (o['L'][0] + o['R'][0]).max()))
    for k in 'LR':
        print(k, 'evidence counts (filled, photo, scan, hand, hand+paint, stadium tone step):', np.bincount(o[k][1], minlength=6).tolist())
