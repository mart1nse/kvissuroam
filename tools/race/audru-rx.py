#!/usr/bin/env python3
"""The Audru rallycross track's course (Martin 7 Dec 2026, Pärnu ?audru=1): src/race/audrurx.json.

Its borders: round 1 traced on the game's air photo (tools/race/audru-rx/round1.json: the middle, left and right edges;
the circuit's own white lines from src/race/audru.json, the diagonal road, the hairpin and the start corridor from the
map's tarmac outline, the gravel from the photo's lighter band), then the lines Martin painted over it (21:25 Tallinn:
blue and yellow the gravel's edges, pink the corrected tarmac parts; martin-lines.json, world metres, read off his picture
whose frame was x0 -60, z0 -160, 5.76 px/m). The middle is moved between his lines first (the link's merge onto the
circuit, the gravel), then every point's ray out to each side takes his line where it meets one of its colour (yellow
left, blue right, pink either), eased into round 1's border over 5 m at each end; gaps under 22 m filled.

Writes: pts (the middle, 1 m apart, driving order, point 0 on the finish line: his red line on the diagonal just past
the junction), L / R (the borders, left and right as driven), gravel [s0, s1] (m along: his blue line's ends; the
surface eases between tarmac and gravel over BLEND m centred on each), corridor { pts, L, R, spawn } (the start corridor
from the paddock, spawn on its painted grid line his pink box marks), tyres: rows [[x, z], ...] of tyre stacks (the inside of each gravel bend as
the 2024 oblique photos show them, and the tyre barrier on the hairpin's inside the air photo has).
Usage: python3 tools/race/audru-rx.py   (numpy, scipy; the steps in tools/race/audru-rx/ ran first: recentre, rays)"""
import json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d as gf

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
D = json.load(open(os.path.join(HERE, 'audru-rx', 'borders.json')))
CO = json.load(open(os.path.join(HERE, 'audru-rx', 'corridor.json')))
BLEND = 10.0
C, L, R = np.array(D['R']), np.array(D['L']), np.array(D['Rt']); g0, g1 = D['gravel']
s = np.r_[0, np.cumsum(np.hypot(*np.diff(np.vstack([C, C[:1]]), axis=0).T))]
total = s[-1]
q = np.arange(0, total - 0.5, 1.0)
def rs(P):
    Q = np.vstack([P, P[:1]])
    return np.c_[np.interp(q, s, Q[:, 0]), np.interp(q, s, Q[:, 1])]
C1, L1, R1 = rs(C), rs(L), rs(R)
n = len(C1)
gs = [float(s[g0]), float(s[g1])]
# curvature of the middle (signed: + bends left)
t = np.gradient(gf(C1, 3, axis=0, mode='wrap'), axis=0); t /= np.hypot(t[:, 0], t[:, 1])[:, None]
ang = np.unwrap(np.arctan2(t[:, 1], t[:, 0])); k = gf(np.gradient(ang), 3, mode='wrap')
NL = np.c_[t[:, 1], -t[:, 0]]           # (tz, -tx): the left
# tyre rows on the inside of each gravel bend
TY = 0.62; rows = []
lo, hi = int(gs[0] + BLEND), int(gs[1] - BLEND)
peaks = [i for i in range(lo + 1, hi - 1) if abs(k[i]) >= abs(k[i - 1]) and abs(k[i]) > abs(k[i + 1]) and abs(k[i]) > 1 / 35]
for p in peaks:
    a = p; b = p
    while a > lo and abs(k[a - 1]) > 0.6 * abs(k[p]) and np.sign(k[a - 1]) == np.sign(k[p]): a -= 1
    while b < hi and abs(k[b + 1]) > 0.6 * abs(k[p]) and np.sign(k[b + 1]) == np.sign(k[p]): b += 1
    half = min(max((b - a) / 2, 4), 10)
    a, b = int(p - half), int(p + half)
    side = L1 if k[p] > 0 else R1; sg = 1 if k[p] > 0 else -1
    line = np.array([side[i] + NL[i] * sg * 0.75 for i in range(a, b + 1)])
    ls = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    m = np.arange(0, ls[-1], TY)
    rows.append(np.c_[np.interp(m, ls, line[:, 0]), np.interp(m, ls, line[:, 1])].round(2).tolist())
# the barrier on the hairpin's inside: along the left from the gravel's start, as far as the air photo's dark line goes
a = int(gs[0]) - 2; b = a + 37
line = np.array([L1[i] + NL[i] * 0.75 for i in range(a, b + 1)])
ls = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]; m = np.arange(0, ls[-1], TY)
rows.append(np.c_[np.interp(m, ls, line[:, 0]), np.interp(m, ls, line[:, 1])].round(2).tolist())
cor = {'pts': CO['C'], 'L': CO['CL'], 'R': CO['CR'], 'spawn': CO['spawn']}
out = {'name': 'AUDRU RALLYCROSS', 'step': 1, 'length': round(float(n), 1), 'pts': C1.round(2).tolist(), 'L': L1.round(2).tolist(), 'R': R1.round(2).tolist(),
       'gravel': [round(gs[0], 1), round(gs[1], 1)], 'blend': BLEND, 'corridor': cor, 'tyres': rows}
json.dump(out, open(os.path.join(ROOT, 'src/race/audrurx.json'), 'w'), separators=(',', ':'))
print(n, 'm, gravel', out['gravel'], 'tyre rows', len(rows), sum(len(r) for r in rows), 'tyres; bends at', [int(p) for p in peaks])
