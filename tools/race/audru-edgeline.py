#!/usr/bin/env python3
"""Stretches of the Audru lap's edges laid on the air photo's own white line (Martin 6 Dec 2026, on drone views of
the game: "small imperfections of the white line and/or halo before the last corner on the left and after the last corner
on the left (before approaching finish line)"; and "have a look at the inside line of the first corner ... review the
original aerophoto white line on the ground and adjust the race track edge accordingly").

  1. The inside of the first hairpin's way in (lap points 118 to 145): the photo's white line swings in an S, up to 1.1 m
     inside the lap's edge at 133 to 135, before it meets the kerb at 140; the edge ran straight over the grass there.
  2. The straight before the last corner (1360 to 1441): audru-edgefix.py's fitted curve over the link road's mouth left the
     edge up to 0.35 m inside the photo's line (its line showed beside the game's) and kinked 0.15 m either way at its ends.
     The right edge's own fitted curve over the link road's mouth there (1404 to 1424) bent 0.4 m at its start: smoothed
     into the photo's line before it.
  3. The run to the line after the link road's mouth (1486 to 1566): where audru-edgefix.py's tarmac edge joined the lap's
     own edge it stepped 0.2 m in and out.

On each stretch the inner side of the photo's paint (the step from tarmac up to white, a line's or a kerb's) is read across
the edge every lap point, followed along from the last reading (it moves at most 0.35 m from one point to the next); where
nothing is read (a link road's mouth, a kerb's soft start) the edge is joined across, then the whole is smoothed as one
curve (a cubic fitted over WIN points) and eased into the lap's edge over the last RAMP points at either end. The other
edge stays; the lap's middle is put half way between, as audru-edgefix.py does. The grass blades beside the left edge
(vergeL in src/world/prn/audru-dress.json) keep their far side.

Then (2.) the whole lap's both edges on the photo's line and smoothed: see below.

  python3 tools/race/audru-edgeline.py <mosaic.npy> [check]

Run after audru-edgefix.py, before audru-dress.py (then the rest of the order in the circuit's notes: audru-walls.py,
audru-hand.py, audru-pitend.py, audru-ground.py, pace-geometric.mjs audru). Running it again moves the edge by a few cm at
most: it reads the photo afresh from where the edge now is.
"""
import gzip
import json
import os
import sys

import numpy as np
from scipy import ndimage
from scipy.signal import savgol_filter
from scipy.spatial import cKDTree

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
LAPF = os.path.join(ROOT, 'src/race/audru.json')
DRESS = os.path.join(ROOT, 'src/world/prn/audru-dress.json')
MX0, MZ0, MPX = -352.0, -232.0, 0.125
# side (1 the left, "L" as the other audru tools and audru.js have it; -1 the right), first and last lap point, the points
# read as nothing (no paint, a mouth, a kerb's soft start), points held where they are, WIN, RAMP
STRETCHES = [
    (1, 118, 145, range(138, 141), range(141, 146), 7, 4),
    (1, 1360, 1441, (), (), 15, 4),
    (-1, 1376, 1432, range(1397, 1426), range(1426, 1433), 21, 4),
    (1, 1486, 1566, range(1510, 1523), (), 31, 10),
]
STEP_MIN = 2.5                             # grey levels per 3 cm: a weaker step is no paint's side
FOLLOW = 0.35                              # m the paint's side may move from one lap point to the next

mos = sys.argv[1]
CHECK = len(sys.argv) > 2 and sys.argv[2] == 'check'
PASSES = os.environ.get('PASSES', '12345')           # which passes run (PASSES=3: only the straights, on a lap 1-2 already did)
lap = json.load(open(LAPF))
P, HW = np.array(lap['pts'], float), np.array(lap['hw'], float)
N = len(P)


def normals(P):
    t = np.roll(P, -1, 0) - np.roll(P, 1, 0)
    t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    return np.stack([t[:, 1], -t[:, 0]], 1)


NRM = normals(P)
cross = lambda p, q: p[0] * q[1] - p[1] * q[0]
E = {1: P + NRM * HW[:, None], -1: P - NRM * HW[:, None]}
before = {s: E[s].copy() for s in E}
M = np.load(mos, mmap_mode='r')
u = np.arange(-1.6, 1.6001, 1 / 32)

for SIDE, a, b, none, hold, win, ramp in (STRETCHES if '1' in PASSES else ()):
    ii = np.arange(a, b + 1)
    X = E[SIDE][ii, 0, None] + NRM[ii, 0, None] * SIDE * u
    Z = E[SIDE][ii, 1, None] + NRM[ii, 1, None] * SIDE * u
    r, c = (Z - MZ0) / MPX - 0.5, (X - MX0) / MPX - 0.5
    sub = M[int(r.min()) - 2:int(r.max()) + 3, int(c.min()) - 2:int(c.max()) + 3]
    r0, c0 = int(r.min()) - 2, int(c.min()) - 2
    g = np.mean([ndimage.map_coordinates(np.asarray(sub[..., ch], float), [(r - r0).ravel(), (c - c0).ravel()], order=1)
                 for ch in range(3)], 0).reshape(X.shape)
    step = np.gradient(ndimage.gaussian_filter1d(g, 1.5, axis=1), axis=1)      # (outward: tarmac up to paint)
    off, ok, prev = np.zeros(len(ii)), np.zeros(len(ii), bool), 0.0
    for j, i in enumerate(ii):
        if i in hold:
            off[j], ok[j] = 0.0, True
            continue
        k = int(np.argmax(np.where(np.abs(u - prev) <= FOLLOW, step[j], -1e9)))
        if i in none or step[j, k] < STEP_MIN:
            continue
        off[j], ok[j] = u[k], True
        prev = 0.7 * u[k] + 0.3 * prev
    off = np.interp(np.arange(len(ii)), np.nonzero(ok)[0], off[ok])
    off = ndimage.median_filter(off, 5, mode='nearest')
    T = E[SIDE][ii] + NRM[ii] * SIDE * off[:, None]
    T = savgol_filter(T, win, 3, axis=0, mode='interp')
    w = np.clip(np.minimum(ii - a, b - ii) / ramp, 0, 1)
    w = (w * w * (3 - 2 * w))[:, None]
    E[SIDE][ii] = E[SIDE][ii] * (1 - w) + T * w
    mv = np.einsum('ij,ij->i', E[SIDE][ii] - before[SIDE][ii], NRM[ii] * SIDE)
    print(f'{"left" if SIDE == 1 else "right"} {a}-{b}: edge moved ' + ' '.join(f'{i}:{m:+.2f}' for i, m in zip(ii[::3], mv[::3])))

# ---- 2. the whole lap, both edges, on the photo's own line (Martin 6 Dec 2026, 17:44: "if you can do it in a way that the
# result will be smooth white lines and halos then i think we should go for it"): the game's line (LINE_MID m past the edge
# in its middle) is laid on the middle of the photo's line wherever the photo shows one (a thin light line standing out of
# what is on either side of it, the nearest to where the game's is, at most READ_MAX m off), and the whole edge is then
# smoothed: the offsets (a median over 7 points, then a gaussian of SIGMA points), then the edge itself (a cubic over WIN2
# points). Where nothing is read (mouths, kerbs, worn paint) the offset fades to nothing within 6 points of the last reading.
# The right edge beside the pit wall's straight end (FIXED, eased over 6 points) stays: race.js and audru.js draw it straight.
LINE_MID, READ_MAX, SIGMA, WIN2 = 0.09, 0.6, 3, 11
FIXED = {1: [], -1: [(80, 116)]}
dress0 = json.load(open(DRESS))
ut = np.arange(-1.2, 1.2001, 1 / 32)
KT = int(0.22 * 32)                        # (the sides of a line: 0.22 m either way)
for SIDE in ((1, -1) if '2' in PASSES else ()):
    mouth = np.array(dress0['openL' if SIDE == 1 else 'openR']).astype(bool)
    kerb = np.zeros(N, bool)
    for k in dress0['kerbs']:
        if k['s'] == SIDE:
            kerb[np.arange(k['a'] - 2, k['a'] + k['n'] + 3) % N] = True
    held = np.zeros(N)
    for a, b in FIXED[SIDE]:
        for i in range(a - 6, b + 7):
            held[i % N] = max(held[i % N], np.clip(min(i - (a - 6), (b + 6) - i) / 6, 0, 1))
    X = E[SIDE][:, 0, None] + NRM[:, 0, None] * SIDE * ut
    Z = E[SIDE][:, 1, None] + NRM[:, 1, None] * SIDE * ut
    r, c = (Z - MZ0) / MPX - 0.5, (X - MX0) / MPX - 0.5
    I = np.stack([ndimage.map_coordinates(np.asarray(M[..., ch], np.float32), [r.ravel(), c.ravel()], order=1).reshape(X.shape)
                  for ch in range(3)], -1)
    g = ndimage.gaussian_filter1d(I.mean(-1), 1.0, axis=1)
    stand = g - np.maximum(np.roll(g, KT, 1), np.roll(g, -KT, 1))
    stand[:, :KT] = stand[:, -KT:] = 0
    stand[(I.max(-1) - I.min(-1)) > 40] = 0                        # (white paint is grey; the straw of the grass is not)
    peak = (stand >= np.roll(stand, 1, 1)) & (stand >= np.roll(stand, -1, 1)) & (stand > 10)
    dev = np.full(N, np.nan)
    for i in range(N):
        if mouth[i] or kerb[i] or held[i] > 0:
            continue
        ks = np.nonzero(peak[i])[0]
        if len(ks):
            j = ks[np.argmin(np.abs(ut[ks] - LINE_MID))]
            if abs(ut[j] - LINE_MID) <= READ_MAX:
                dev[i] = ut[j] - LINE_MID
    ok = np.isfinite(dev)
    full = np.interp(np.arange(N), np.nonzero(ok)[0], dev[ok], period=N)
    gap = ndimage.distance_transform_edt(np.tile(~ok, 3))[N:2 * N]
    full *= np.clip(1 - (gap - 2) / 4, 0, 1)
    full = ndimage.gaussian_filter1d(ndimage.median_filter(full, 7, mode='wrap'), SIGMA, mode='wrap')
    T = savgol_filter(E[SIDE] + NRM * SIDE * np.clip(full, -0.5, 0.5)[:, None], WIN2, 3, axis=0, mode='wrap')
    w = (1 - held)[:, None]
    was = E[SIDE].copy()
    E[SIDE] = E[SIDE] * (1 - w) + T * w
    mv = np.einsum('ij,ij->i', E[SIDE] - was, NRM * SIDE)
    print(f'whole lap, {"left" if SIDE == 1 else "right"}: photo line read at {int(ok.sum())} of {N} points; edge moved '
          f'over 0.1 m at {int((np.abs(mv) > 0.1).sum())}, over 0.2 m at {int((np.abs(mv) > 0.2).sum())}, most {np.abs(mv).max():.2f} m at {int(np.abs(mv).argmax())}')

# ---- 3. straights laid straight (Martin 6 Dec 2026, evening: "after the first hard lefthander and in the end of that straight.
# the cones are in good position, but the painted white line should track the straight white line from the map pic"). Pass 2
# follows the photo only where it reads a line; past the mouth on the straight after the hairpin the paint is faint and the
# edge bulged 0.7 m out. On a STRAIGHT the photo's line is one straight line: fitted (trimmed least squares) to the strong
# readings of its middle, and the edge laid LINE_MID m inside it, eased in over RAMP3 points at both ends.
STRAIGHTS = [(1, 396, 472)]
RAMP3, STRONG = 4, 14
for SIDE, a, b in (STRAIGHTS if '3' in PASSES else ()):
    ii = np.arange(a, b + 1)
    mouth = np.array(dress0['openL' if SIDE == 1 else 'openR']).astype(bool)
    n = NRM[ii] * SIDE
    X = E[SIDE][ii, 0, None] + n[:, 0, None] * ut
    Z = E[SIDE][ii, 1, None] + n[:, 1, None] * ut
    r, c = (Z - MZ0) / MPX - 0.5, (X - MX0) / MPX - 0.5
    I = np.stack([ndimage.map_coordinates(np.asarray(M[..., ch], np.float32), [r.ravel(), c.ravel()], order=1).reshape(X.shape)
                  for ch in range(3)], -1)
    g = ndimage.gaussian_filter1d(I.mean(-1), 1.0, axis=1)
    stand = g - np.maximum(np.roll(g, KT, 1), np.roll(g, -KT, 1))
    stand[:, :KT] = stand[:, -KT:] = 0
    stand[(I.max(-1) - I.min(-1)) > 40] = 0
    peak = (stand >= np.roll(stand, 1, 1)) & (stand >= np.roll(stand, -1, 1)) & (stand >= STRONG)
    Q = []
    for k, i in enumerate(ii):
        if mouth[i % N]:
            continue
        ks = np.nonzero(peak[k] & (np.abs(ut - LINE_MID) <= 1.0))[0]
        if len(ks):
            j = ks[np.argmin(np.abs(ut[ks] - LINE_MID))]
            Q.append(E[SIDE][i] + n[k] * ut[j])
    Q = np.array(Q)
    o = E[SIDE][a]
    d = (E[SIDE][b] - o) / np.hypot(*(E[SIDE][b] - o))
    sq, dq = (Q - o) @ d, (Q - o) @ np.array([-d[1], d[0]])
    keep = np.ones(len(Q), bool)
    for _ in range(4):
        k1, k0 = np.polyfit(sq[keep], dq[keep], 1)
        res = dq - (k0 + k1 * sq)
        keep = np.abs(res) < max(0.06, 2.5 * np.median(np.abs(res[keep])))
    q0 = o + np.array([-d[1], d[0]]) * k0
    dl = d + np.array([-d[1], d[0]]) * k1
    dl /= np.hypot(*dl)
    x = np.array([cross(dl, q0 - E[SIDE][i]) / cross(dl, nn) for i, nn in zip(ii, n)])
    T = E[SIDE][ii] + n * (x - LINE_MID)[:, None]
    w = np.clip(np.minimum(ii - a, b - ii) / RAMP3, 0, 1)
    w = (w * w * (3 - 2 * w))[:, None]
    was = E[SIDE][ii].copy()
    E[SIDE][ii] = was * (1 - w) + T * w
    mv = np.einsum('ij,ij->i', E[SIDE][ii] - was, n)
    print("  kept along the chord (m):", " ".join(f"{v:.0f}" for v in np.sort(sq[keep])))
    print(f'straight {"left" if SIDE == 1 else "right"} {a}-{b}: {len(Q)} readings, {int(keep.sum())} kept, spread '
          f'{np.std(res[keep]) * 100:.1f} cm; edge moved ' + ' '.join(f'{i}:{m:+.2f}' for i, m in zip(ii[::4], mv[::4])))

# ---- 4. lines Martin drew (6 Dec 2026, 19:06, on a picture from above with our kerb and halo hidden: "do you feel as well
# that this should be our actual white line? i painted over the map white line in blue"). The hairpin's inside: inside its
# kerb pass 2 reads nothing (kerb points are skipped) and the photo's paint there is the kerb's, so his line is the guide.
# His drawing taken back to the ground through the game's camera: where the middle of our line should go, m past it
# (+ = out past our line, into the corner), by lap point; smoothed, eased in and out over the first and last points of each.
DRAWN = [(1, {134: 0.0, 136: 0.40, 138: 0.74, 140: 0.97, 142: 1.02, 144: 0.87, 146: 0.69, 148: 0.51, 150: 0.46, 152: 0.42,
              154: 0.39, 156: 0.42, 158: 0.39, 160: 0.35, 162: 0.28, 164: 0.23, 166: 0.15, 168: 0.03, 170: 0.0})]
for SIDE, tab in (DRAWN if '4' in PASSES else ()):
    ks = sorted(tab)
    ii = np.arange(ks[0], ks[-1] + 1)
    off = np.interp(ii, ks, [tab[k] for k in ks])
    off = ndimage.gaussian_filter1d(off, 1.0, mode='nearest')
    off[0] = off[-1] = 0
    was = E[SIDE][ii].copy()
    E[SIDE][ii] = was + NRM[ii] * SIDE * off[:, None]          # (+ = out past the edge, into the corner's grass)
    print(f'drawn {"left" if SIDE == 1 else "right"} {ks[0]}-{ks[-1]}: edge moved out ' + ' '.join(f'{i}:{m:.2f}' for i, m in zip(ii[::2], off[::2])))

# ---- 5. kerb lines (Martin 6 Dec 2026, 20:24: "implement 1, 2, 4, 5, 7, 8, 9, 10, 11, 12, 14, 15, 16" of my proposals): where the
# photo's kerb paint meets the tarmac along each kerb (stripes standing out along the kerb, the half rise, less the 0.2 m by
# which that read past his own hairpin line), smoothed (median 3 lap points, gaussians), eased back onto the line 6 points
# past each end. Pass 2 reads nothing inside kerbs. As DRAWN: m past the line's middle by lap point, on the lap after pass 4.
KERB_LINES = [
    (1, {519: 0.0, 520: 0.02, 521: 0.04, 522: 0.08, 523: 0.12, 524: 0.16, 525: 0.18, 526: 0.17, 527: 0.14, 528: 0.1, 529: 0.06, 530: 0.05, 531: 0.06, 532: 0.07, 533: 0.08, 534: 0.07, 535: 0.06, 536: 0.04, 537: 0.02, 538: 0.01, 539: 0.0}),
    (1, {572: 0.0, 573: 0.0, 574: 0.01, 575: 0.01, 576: 0.02, 577: 0.03, 578: 0.04, 579: 0.05, 580: 0.07, 581: 0.08, 582: 0.08, 583: 0.07, 584: 0.06, 585: 0.05, 586: 0.03, 587: 0.01, 588: -0.02, 589: -0.04, 590: -0.06, 591: -0.08, 592: -0.09, 593: -0.09, 594: -0.09, 595: -0.08, 596: -0.07, 597: -0.05, 598: -0.03, 599: -0.01, 600: -0.0, 601: -0.0, 602: -0.0, 603: -0.0, 604: -0.0, 605: 0.0}),
    (1, {1020: 0.0, 1021: 0.0, 1022: 0.01, 1023: 0.02, 1024: 0.03, 1025: 0.04, 1026: 0.05, 1027: 0.06, 1028: 0.06, 1029: 0.06, 1030: 0.05, 1031: 0.03, 1032: 0.02, 1033: 0.01, 1034: 0.0, 1035: 0.01, 1036: 0.03, 1037: 0.06, 1038: 0.09, 1039: 0.11, 1040: 0.13, 1041: 0.13, 1042: 0.11, 1043: 0.08, 1044: 0.05, 1045: 0.01, 1046: -0.02, 1047: -0.05, 1048: -0.07, 1049: -0.07, 1050: -0.06, 1051: -0.05, 1052: -0.04, 1053: -0.03, 1054: -0.02, 1055: -0.02, 1056: -0.02, 1057: -0.01, 1058: -0.01, 1059: -0.0, 1060: -0.0, 1061: 0.0}),
    (1, {1163: 0.0, 1164: 0.02, 1165: 0.04, 1166: 0.08, 1167: 0.12, 1168: 0.17, 1169: 0.2, 1170: 0.22, 1171: 0.22, 1172: 0.22, 1173: 0.21, 1174: 0.19, 1175: 0.18, 1176: 0.17, 1177: 0.16, 1178: 0.16, 1179: 0.16, 1180: 0.16, 1181: 0.16, 1182: 0.16, 1183: 0.13, 1184: 0.1, 1185: 0.05, 1186: -0.0, 1187: -0.05, 1188: -0.09, 1189: -0.13, 1190: -0.15, 1191: -0.16, 1192: -0.16, 1193: -0.14, 1194: -0.12, 1195: -0.09, 1196: -0.06, 1197: -0.03, 1198: -0.01, 1199: -0.0, 1200: 0.0, 1201: 0.0, 1202: 0.0, 1203: 0.0, 1204: 0.0}),
    (1, {1358: 0.0, 1359: 0.02, 1360: 0.04, 1361: 0.07, 1362: 0.1, 1363: 0.14, 1364: 0.17, 1365: 0.19, 1366: 0.21, 1367: 0.21, 1368: 0.2, 1369: 0.18, 1370: 0.16, 1371: 0.13, 1372: 0.1, 1373: 0.08, 1374: 0.07, 1375: 0.07, 1376: 0.07, 1377: 0.08, 1378: 0.08, 1379: 0.08, 1380: 0.07, 1381: 0.06, 1382: 0.06, 1383: 0.05, 1384: 0.04, 1385: 0.03, 1386: 0.02, 1387: 0.01, 1388: 0.01, 1389: 0.01, 1390: 0.0, 1391: 0.0, 1392: 0.0, 1393: 0.0, 1394: 0.0}),
    (1, {1459: 0.0, 1460: -0.01, 1461: -0.03, 1462: -0.05, 1463: -0.08, 1464: -0.1, 1465: -0.12, 1466: -0.11, 1467: -0.09, 1468: -0.06, 1469: -0.04, 1470: -0.02, 1471: -0.01, 1472: -0.0, 1473: 0.0, 1474: 0.01, 1475: 0.01, 1476: 0.02, 1477: 0.03, 1478: 0.04, 1479: 0.05, 1480: 0.05, 1481: 0.06, 1482: 0.06, 1483: 0.06, 1484: 0.06, 1485: 0.05, 1486: 0.05, 1487: 0.04, 1488: 0.03, 1489: 0.02, 1490: 0.01, 1491: -0.0, 1492: -0.01, 1493: -0.01, 1494: -0.01, 1495: -0.01, 1496: -0.01, 1497: -0.01, 1498: -0.01, 1499: -0.0, 1500: -0.0, 1501: -0.0, 1502: 0.0}),
    (-1, {470: 0.0, 471: -0.01, 472: -0.01, 473: -0.03, 474: -0.04, 475: -0.05, 476: -0.06, 477: -0.06, 478: -0.05, 479: -0.04, 480: -0.02, 481: 0.0, 482: 0.02, 483: 0.05, 484: 0.07, 485: 0.09, 486: 0.1, 487: 0.1, 488: 0.09, 489: 0.07, 490: 0.04, 491: 0.02, 492: 0.01, 493: 0.0}),
    (-1, {533: 0.0, 534: 0.01, 535: 0.03, 536: 0.05, 537: 0.07, 538: 0.09, 539: 0.11, 540: 0.11, 541: 0.09, 542: 0.08, 543: 0.07, 544: 0.07, 545: 0.07, 546: 0.08, 547: 0.09, 548: 0.09, 549: 0.09, 550: 0.09, 551: 0.09, 552: 0.09, 553: 0.09, 554: 0.09, 555: 0.09, 556: 0.1, 557: 0.1, 558: 0.11, 559: 0.12, 560: 0.13, 561: 0.13, 562: 0.13, 563: 0.12, 564: 0.11, 565: 0.1, 566: 0.09, 567: 0.08, 568: 0.07, 569: 0.06, 570: 0.05, 571: 0.04, 572: 0.03, 573: 0.01, 574: 0.01, 575: 0.0}),
    (-1, {629: 0.0, 630: 0.0, 631: 0.0, 632: 0.01, 633: 0.01, 634: 0.01, 635: 0.02, 636: 0.02, 637: 0.03, 638: 0.04, 639: 0.05, 640: 0.06, 641: 0.07, 642: 0.08, 643: 0.09, 644: 0.11, 645: 0.12, 646: 0.13, 647: 0.14, 648: 0.14, 649: 0.15, 650: 0.16, 651: 0.16, 652: 0.17, 653: 0.17, 654: 0.18, 655: 0.18, 656: 0.19, 657: 0.19, 658: 0.18, 659: 0.16, 660: 0.13, 661: 0.1, 662: 0.06, 663: 0.03, 664: 0.01, 665: 0.0}),
    (-1, {874: 0.0, 875: 0.02, 876: 0.04, 877: 0.07, 878: 0.1, 879: 0.13, 880: 0.15, 881: 0.14, 882: 0.12, 883: 0.09, 884: 0.07, 885: 0.06, 886: 0.06, 887: 0.06, 888: 0.06, 889: 0.06, 890: 0.06, 891: 0.06, 892: 0.06, 893: 0.06, 894: 0.06, 895: 0.06, 896: 0.07, 897: 0.07, 898: 0.08, 899: 0.08, 900: 0.09, 901: 0.1, 902: 0.1, 903: 0.11, 904: 0.11, 905: 0.12, 906: 0.12, 907: 0.12, 908: 0.12, 909: 0.11, 910: 0.1, 911: 0.09, 912: 0.08, 913: 0.07, 914: 0.07, 915: 0.06, 916: 0.06, 917: 0.05, 918: 0.05, 919: 0.04, 920: 0.04, 921: 0.04, 922: 0.03, 923: 0.02, 924: 0.02, 925: 0.01, 926: 0.01, 927: 0.01, 928: 0.0, 929: 0.0, 930: 0.0, 931: 0.0}),
    (-1, {1205: 0.0, 1206: -0.0, 1207: -0.01, 1208: -0.02, 1209: -0.02, 1210: -0.03, 1211: -0.03, 1212: -0.03, 1213: -0.02, 1214: -0.0, 1215: 0.01, 1216: 0.02, 1217: 0.02, 1218: 0.03, 1219: 0.04, 1220: 0.04, 1221: 0.05, 1222: 0.06, 1223: 0.08, 1224: 0.09, 1225: 0.1, 1226: 0.11, 1227: 0.12, 1228: 0.12, 1229: 0.12, 1230: 0.12, 1231: 0.12, 1232: 0.11, 1233: 0.11, 1234: 0.1, 1235: 0.1, 1236: 0.09, 1237: 0.07, 1238: 0.05, 1239: 0.04, 1240: 0.02, 1241: 0.01, 1242: 0.0}),
    (-1, {1318: 0.0, 1319: 0.0, 1320: 0.01, 1321: 0.01, 1322: 0.02, 1323: 0.03, 1324: 0.04, 1325: 0.06, 1326: 0.08, 1327: 0.11, 1328: 0.14, 1329: 0.19, 1330: 0.25, 1331: 0.32, 1332: 0.4, 1333: 0.48, 1334: 0.54, 1335: 0.59, 1336: 0.63, 1337: 0.64, 1338: 0.64, 1339: 0.63, 1340: 0.59, 1341: 0.55, 1342: 0.48, 1343: 0.42, 1344: 0.36, 1345: 0.32, 1346: 0.3, 1347: 0.31, 1348: 0.32, 1349: 0.32, 1350: 0.29, 1351: 0.24, 1352: 0.17, 1353: 0.1, 1354: 0.03, 1355: -0.02, 1356: -0.05, 1357: -0.06, 1358: -0.06, 1359: -0.04, 1360: -0.03, 1361: -0.02, 1362: -0.01, 1363: 0.0}),
    (-1, {1430: 0.0, 1431: -0.0, 1432: -0.01, 1433: -0.01, 1434: -0.02, 1435: -0.02, 1436: -0.02, 1437: 0.01, 1438: 0.05, 1439: 0.1, 1440: 0.15, 1441: 0.2, 1442: 0.23, 1443: 0.24, 1444: 0.22, 1445: 0.17, 1446: 0.1, 1447: 0.02, 1448: -0.06, 1449: -0.1, 1450: -0.11, 1451: -0.09, 1452: -0.04, 1453: 0.01, 1454: 0.05, 1455: 0.05, 1456: 0.04, 1457: 0.03, 1458: 0.01, 1459: 0.01, 1460: 0.0}),
]
for SIDE, tab in (KERB_LINES if '5' in PASSES else ()):
    ks = sorted(tab)
    ii = np.arange(ks[0], ks[-1] + 1) % N
    off = np.array([tab[k] for k in ks])
    E[SIDE][ii] = E[SIDE][ii] + NRM[ii] * SIDE * off[:, None]
    print(f'kerb line {"left" if SIDE == 1 else "right"} {ks[0]}-{ks[-1]}: most {off.max():+.2f} least {off.min():+.2f} m')

P2 = (E[1] + E[-1]) / 2
HW2 = np.hypot(*(E[1] - E[-1]).T) / 2
seg = np.hypot(*(np.roll(P2, -1, 0) - P2).T)
print(f'spacing {seg.min():.2f} to {seg.max():.2f} m; half width {HW2.min():.2f} to {HW2.max():.2f}')
N2 = normals(P2)
# (how far the left edge bends from a straight line through its neighbours 5 points either way, before and after)
for SIDE, a, b, *_ in STRETCHES:
    for name, L in (('before', before[SIDE]), ('after', P2 + N2 * SIDE * HW2[:, None])):
        dv = [abs(cross(L[i + 5] - L[i - 5], L[i] - L[i - 5])) / np.hypot(*(L[i + 5] - L[i - 5])) for i in range(a, b + 1)]
        jerk = np.abs(np.diff(dv, 2)).max()
        print(f'  {SIDE:+d} {a}-{b} {name}: bend jumps by at most {jerk * 100:.1f} cm from point to point')

dress = json.load(open(DRESS))
for SIDE, key in ((1, 'vergeL'), (-1, 'vergeR')):
    mv = np.einsum('ij,ij->i', P2 + N2 * SIDE * HW2[:, None] - before[SIDE], N2 * SIDE)
    V = np.array([v or 0 for v in dress[key]], float)
    ch = (np.abs(mv) > 0.02) & (V > 0)
    V[ch] = np.maximum(0.0, V[ch] - mv[ch])
    dress[key] = [round(float(v), 1) if (o or 0) or v else o for v, o in zip(V, dress[key])]
if not CHECK:
    json.dump(dress, open(DRESS, 'w'), separators=(',', ':'))
    lap['pts'] = [[round(float(x), 2), round(float(z), 2)] for x, z in P2]
    lap['hw'] = [round(float(v), 2) for v in HW2]
    open(LAPF, 'w').write(json.dumps(lap, separators=(',', ':')))
    print('written', LAPF)

# ---- the map's surface: where the edge came in (the hairpin's S), the strip it left is grass again (1 m cells; one is paved
# when its middle is within REACH of the edge, as audru-ground.py paves them, which runs after this)
REACH = 0.9
OUT = os.path.join(ROOT, 'public/data/prn')
meta = json.load(open(f'{OUT}/meta.json'))
HN, SN, SIZE, G0 = meta['height']['n'], meta['surface']['n'], meta['sector']['size'], meta['sector']['grid0']
SIDE = 1
after = P2 + N2 * HW2[:, None]
before = before[1]
came_in = np.nonzero(np.einsum('ij,ij->i', after - before, N2) < -0.3)[0]
turned = 0
if len(came_in):
    a, b = came_in.min() - 2, came_in.max() + 2
    Is = np.arange(a, b, 0.1)
    i0, f = np.floor(Is).astype(int), (Is - np.floor(Is))[:, None]
    Cn, Co = after[i0] * (1 - f) + after[i0 + 1] * f, before[i0] * (1 - f) + before[i0 + 1] * f
    Nn = N2[i0] * (1 - f) + N2[i0 + 1] * f
    moved_in = np.einsum('ij,ij->i', Cn - Co, Nn * SIDE) < -0.2      # (only beside the points that came in, off any mouth)
    moved_in &= ~np.array(dress['openL'], bool)[i0 % N]
    tree = cKDTree(Cn)
    x0, z0 = np.minimum(Cn.min(0), Co.min(0)) - 3
    x1, z1 = np.maximum(Cn.max(0), Co.max(0)) + 3
    for sx in range(int(np.floor((x0 - G0) / SIZE)), int(np.floor((x1 - G0) / SIZE)) + 1):
        for sz in range(int(np.floor((z0 - G0) / SIZE)), int(np.floor((z1 - G0) / SIZE)) + 1):
            fn = f'{OUT}/sec/{sx}_{sz}.kvs'
            raw = gzip.open(fn).read()
            o = 32 + HN * HN * 2
            S = np.frombuffer(raw, 'uint8', SN * SN, o).reshape(SN, SN).copy()
            bx, bz = G0 + sx * SIZE, G0 + sz * SIZE
            cx, cz = np.meshgrid(bx + np.arange(SN) + 0.5, bz + np.arange(SN) + 0.5)
            box = (cx > x0) & (cx < x1) & (cz > z0) & (cz < z1)
            q = np.stack([cx[box], cz[box]], 1)
            dist, k = tree.query(q)
            e_new = np.einsum('ij,ij->i', q - Cn[k], Nn[k] * SIDE)          # (m past the new edge)
            e_old = np.einsum('ij,ij->i', q - Co[k], Nn[k] * SIDE)          # (... and past the old one)
            cells = S[box]
            flip = (dist < 3) & moved_in[k] & (e_new > REACH) & (e_old < REACH + 0.3) & (cells == 1)
            turned += int(flip.sum())
            cells[flip] = 0
            S[box] = cells
            if flip.any() and not CHECK:
                open(fn, 'wb').write(gzip.compress(raw[:o] + S.tobytes() + raw[o + SN * SN:], 6))
print(f'surface: {turned} cells of 1 m2 beside the edge that came in become grass')
