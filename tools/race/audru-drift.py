#!/usr/bin/env python3
"""The Audru drift run's line (Martin, 7 Dec 2026): the NEZ Summer Bash 2026 STREET course, entered his pink way:
west along the pit straight as the lap goes, left into the infield link at the gantry, down the link's S to the west
side, along it, round the infield loop, on down the west side and left onto the diagonal road, where it ends.

Writes src/race/audrudrift.json: pts (2 m apart), wl / wr (tarmac to the left and right of each, from the map's own
tarmac outline, public/data/prn/vectors.json area 43, so no air photo is needed), start and finish (indices into
pts) and the eight OUTER CLIP zones of the event's map [from, to, side] (side 1 left, -1 right, as the lap counts
sides: the outside of the bend there).  Usage: python3 tools/race/audru-drift.py (needs numpy, scipy, Pillow)"""
import json, os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter1d

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
S = 6; X0, Z0, X1, Z1 = -380, -260, 440, 680
V = json.load(open(os.path.join(ROOT, 'public/data/prn/vectors.json')))
LAP = json.load(open(os.path.join(ROOT, 'src/race/audru.json'))); P = np.array(LAP['pts']); HW = LAP['hw']
def _box(a):
    xs = [q[0] for q in a['outer']]; zs = [q[1] for q in a['outer']]
    return min(xs), max(xs), min(zs), max(zs)
# the circuit's tarmac: the smallest paved area with holes whose box holds the lap's line
A = min((a for a in V['areas'] if a.get('t') == 1 and a.get('holes') and _box(a)[0] < P[:, 0].min() and _box(a)[1] > P[:, 0].max() and _box(a)[2] < P[:, 1].min() and _box(a)[3] > P[:, 1].max()),
        key=lambda a: (_box(a)[1] - _box(a)[0]) * (_box(a)[3] - _box(a)[2]))
m = Image.new('L', (int((X1 - X0) * S), int((Z1 - Z0) * S)), 0); d = ImageDraw.Draw(m)
f = lambda pts: [((x - X0) * S, (z - Z0) * S) for x, z in pts]
d.polygon(f(A['outer']), fill=255)
for h in A['holes']: d.polygon(f(h), fill=0)
tar = np.asarray(m) > 128
T = lambda x, z: tar[int(round((z - Z0) * S)), int(round((x - X0) * S))]
lap = lambda a, b: P[a:b + 1] if a <= b else np.vstack([P[a:], P[:b + 1]])
# read off the air photo (2 m grid): the link, the loop, the diagonal road (DIAG_W where the junction's open tarmac hides its edges)
LINK = [(-143, 152), (-152, 158), (-158, 168), (-157, 180), (-150, 190), (-143, 200), (-143, 210), (-150, 220), (-161, 230), (-170, 240), (-174, 250), (-172, 262), (-165, 272), (-157, 283)]
LOOP = [(-110, 336), (-95, 336), (-80, 336), (-67, 340), (-57, 350), (-53, 362), (-55, 375), (-58, 388), (-56, 398)]
DIAG = [(-40, 473), (-33, 479), (-18.2, 475.7), (1.6, 464.7), (21.6, 452.2), (41.6, 439.7), (61.6, 427.2), (81.6, 415.2), (93.6, 407.7)]
DIAG_W = 6.0
raw = np.vstack([lap(1500, 14), LINK, lap(390, 420), LOOP, lap(468, 499), DIAG])
def resample(R, step=2.0):
    s = np.r_[0, np.cumsum(np.hypot(*np.diff(R, axis=0).T))]
    q = np.arange(0, s[-1], step)
    return np.c_[np.interp(q, s, R[:, 0]), np.interp(q, s, R[:, 1])]
smooth = lambda R, g: np.c_[gaussian_filter1d(R[:, 0], g, mode='nearest'), gaussian_filter1d(R[:, 1], g, mode='nearest')]
def normal(R):
    t = np.gradient(R, axis=0); t /= np.hypot(t[:, 0], t[:, 1])[:, None]
    return np.c_[t[:, 1], -t[:, 0]]                                  # (tz, -tx): the lap's left
FAR = 14
def widths(R):
    N = normal(R); W = np.zeros((len(R), 2))
    for i, (p, n) in enumerate(zip(R, N)):
        for k, sg in enumerate((1, -1)):
            w = 0
            while w < FAR and T(*(p + n * sg * (w + 0.25))): w += 0.25
            W[i, k] = w
    return N, W
R = smooth(resample(raw), 2)
for it in range(3):                                                   # to the middle of the tarmac where both edges are found
    N, W = widths(R)
    ok = (W[:, 0] < FAR - 0.5) & (W[:, 1] < FAR - 0.5) & (W.min(1) > 0) & ~((R[:, 0] > -30) & (R[:, 1] > 400))   # (not the diagonal: the triangle's mouths pull it about)
    R = resample(smooth(R + N * gaussian_filter1d(np.where(ok, (W[:, 0] - W[:, 1]) / 2, 0), 2)[:, None], 1.5))
N, W = widths(R)
n = len(R)
# an edge not found (a mouth, the pit lane's wide tarmac, the diagonal): the other side's, or the lap's own width
for i in range(n):
    on_diag = R[i, 0] > -30 and R[i, 1] > 400
    for k in (0, 1):
        if on_diag: W[i, k] = DIAG_W
        elif k == 1 and i < 100 and W[i, k] >= FAR - 0.5: W[i, k] = HW[0]      # (the pit straight: the lap's own edge, before the wall)
        elif W[i, k] >= FAR - 0.5 or W[i, k] == 0: W[i, k] = -1
for k in (0, 1):                                                      # gaps: carried from the nearest found edge along the line
    idx = np.where(W[:, k] > 0)[0]
    W[:, k] = np.interp(np.arange(n), idx, W[idx, k])
W = np.clip(gaussian_filter1d(W, 1.5, axis=0), 3, 9)
near = lambda x, z: int(np.argmin(np.hypot(R[:, 0] - x, R[:, 1] - z)))
# the start line: in the first corner, where the course is 2 m past the lap's own edge (Martin 7 Dec 2026, a blue line
# drawn across the link's mouth: "start in the middle of the first corner, then it would not hinder ... a quick lap")
off = lambda i: float(np.min(np.hypot(P[:60, 0] - R[i, 0], P[:60, 1] - R[i, 1])))
gantry = near(*P[0])
start = next(i for i in range(gantry, n) if off(i) >= HW[0] + 2)
finish = near(21.6, 452.2)
# the event's OUTER CLIP zones: the rear of the car within BAND of the edge while sliding. The event's first (the pit
# wall's side of the start straight) is left out: nothing of the run is on the start straight (Martin 7 Dec 2026)
CLIPS = [[near(-158, 166), near(-155, 184), -1],        # 1 the link's first left: its west edge
         [near(-148, 222), near(-161, 235), 1],         # 2 after the link's right, the east edge of the stretch to the next left
         [near(-153, 304), near(-141, 317), 1],         # 3 on the west side, the infield's edge
         [near(-133, 325), near(-119, 336), -1],        # 4 the outside of the left into the loop
         [near(-103.5, 338), near(-85.6, 337.7), 1],    # 5 the way in to the loop's right: its north (outer) edge
         [near(-53.6, 362), near(-54.9, 382), 1],       # 6 the loop's leg back down: its east edge
         [near(-38.9, 442.3), near(-40.9, 462.2), 1]]   # 7 the east edge after the right kink, before the last left
# a zone on the lap's own road gets a 1 after its side: no flag there and its cones on the edge line (Martin 7 Dec 2026: "remove ...
# all cones flags etc on the main circuit track", then "the cones would be on the line of the track not on it ... add those cones back")
lapoff = lambda i: float(np.min(np.hypot(P[:, 0] - R[i, 0], P[:, 1] - R[i, 1])))
for c in CLIPS: c.append(int(min(lapoff(c[0]), lapoff(c[1])) < 7))
out = {'name': 'AUDRU DRIFT', 'step': 2, 'pts': [[round(float(x), 2), round(float(z), 2)] for x, z in R],
       'wl': [round(float(w), 2) for w in W[:, 0]], 'wr': [round(float(w), 2) for w in W[:, 1]],
       'gantry': gantry, 'start': start, 'finish': finish, 'clips': CLIPS}
json.dump(out, open(os.path.join(ROOT, 'src/race/audrudrift.json'), 'w'), separators=(',', ':'))
print(n, 'points', 'start', start, 'finish', finish, 'length', (finish - start) * 2, 'm', CLIPS)
