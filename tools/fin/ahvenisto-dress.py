"""Ahvenisto's guard rails, walls and kerbs: src/world/hml/ahvenisto-rails.json.

  python3 tools/fin/ahvenisto-dress.py /path/track.json

Every run is a line of WOOD_RUNS or STADIUM_RUNS below: metres along the lap, the driver's side, metres past the
tarmac's edge. In the wooded lap they stood by a rule until 23 Dec 2026 (a rail wherever the scan has trees within 14 m
of the tarmac, for the open scan shows no rail). That day the lap was gone through against two in-car recordings Martin
had found, and he picked what to mend ("do all except for 18 , 23, 33, 34"): the rule had put rails below banks that have
none, so those are gone, the concrete wall outside the bend at 1,510 to 1,570 m is new, and everything is painted blue
and white. The recordings said where a barrier begins and ends (good to some 10 m); how far from the tarmac it stands is
still the rule's figure (behind the mown strip, before the first trees) where the ground allows it. No picture of theirs
is kept here or anywhere in the game.
"""
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import E0, N0, crossing_widths

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
tr = json.load(open(sys.argv[1]))
p = np.array(tr['p']); p = np.c_[p[:, 0] - E0, N0 - p[:, 1]]
n = len(p); step = tr['step']
L, R = crossing_widths(tr)
t = np.roll(p, -1, 0) - np.roll(p, 1, 0); t /= np.linalg.norm(t, axis=1)[:, None]
rt = np.c_[-t[:, 1], t[:, 0]]

def along(a, b, side, d, kind, by='photo', **more):
    """a run from station a to b; d: its distances past the edge, evenly spread along it; more: `fence` the catch fence
    stands behind it, `deck` it goes over a bridge, `paint` one colour of its own"""
    k = [(a + j) % n for j in range((b - a) % n + 1)]
    W = L if side < 0 else R
    out = np.interp(np.linspace(0, 1, len(k)), np.linspace(0, 1, len(d)), d)
    pts = np.array([p[i] + rt[i] * side * (W[i] + dd) for i, dd in zip(k, out)])
    return {'by': by, 'kind': kind, 'side': side, 'from': int(a), 'pts': np.round(pts[::2], 2).tolist(), **more}

def measured(list_, side, kind, cuts, by='model', **more):
    """a run through [lap m, metres past the edge] pairs, a point every 4 m or so, as long as a rail's own beam; cuts: the lap
    metres where its blue and white change, white first (kept as metres along the run, `cuts` in ahvenisto.js)"""
    m, d = np.array(list_, float).T; W = L if side < 0 else R
    def on(at_):
        s_ = np.asarray(at_) / step; i = np.floor(s_).astype(int); f = (s_ - i)[:, None]
        put = lambda i: p[i % n] + rt[i % n] * side * (W[i % n] + np.interp(at_, m, d))[:, None]
        return put(i) * (1 - f) + put(i + 1) * f
    fine = np.arange(m[0], m[-1], 0.1); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(on(fine), axis=0), axis=1))]
    far = lambda at_: np.interp(at_, fine, s)
    pts = on(np.interp(np.linspace(0, s[-1], max(2, round(s[-1] / 4) + 1)), s, fine))
    return {'by': by, 'kind': kind, 'side': side, 'from': st(m[0]) % n, 'pts': np.round(pts, 2).tolist(), 'cuts': [round(float(far(c)), 1) for c in cuts], **more}

def line(pts, side, kind, by='photo', **more):
    """a run along points read off the air photo of 2026 (game metres), a point every 4 m or so"""
    q = np.array(pts, float); s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
    at_ = np.linspace(0, s[-1], max(2, round(s[-1] / 4) + 1))
    out = np.c_[np.interp(at_, s, q[:, 0]), np.interp(at_, s, q[:, 1])]
    a = int(np.argmin(np.linalg.norm(p - out[0], axis=1)))
    return {'by': by, 'kind': kind, 'side': side, 'from': a, 'pts': np.round(out, 2).tolist(), **more}

# round the wood: (from m, to m, side: -1 left, 1 right, metres past the edge along it, kind)
WOOD_RUNS = [
    (1000, 1130, -1, (4.2, 3.87, 3.53, 3.2, 2.6, 2.0, 1.4, 1.12, 0.83, 0.55, 0.55, 0.55, 0.55, 1.23), 'rail', {'deck': 1}),   # and over the
    # bridge; the left-hander after it is open grass on its inside (Martin's pictures from the car, 26 Dec 2026)
    (1838, 1942, -1, (6.0, 5.0, 4.0, 3.0, 1.9, 1.5, 1.5), 'rail'),        # and on before the feet of the bridge's legs
    (1922, 1952, 1, (2.2, 1.8, 1.7, 2.2), 'rail', {'paint': 'steel'}),    # the same on the other side, bare steel
    (2100, 2205, -1, (4.0, 4.6, 5.4, 6.0), 'rail'),
    (2290, 2602, -1, (6.0, 5.4, 3.9, 2.1, 2.0, 2.0, 2.0, 2.0), 'rail'),   # along the foot of the white board wall's bank
    (748, 840, 1, (3.6, 2.4, 2.0, 2.0, 4.1), 'rail'),
    (896, 965, 1, (5.7, 3.5, 2.4, 3.8), 'rail'),
    (1066, 1132, 1, (4.0, 2.4, 0.55, 0.55, 0.55, 1.6), 'rail', {'deck': 1}),                   # over the bridge
    (1290, 1508, 1, (3.3, 2.5, 2.1, 2.0, 2.0, 2.0, 2.0, 2.0, 2.1, 2.2, 2.4), 'rail'),          # from where the covered tyre wall ends (seen.js)
    (1508, 1568, 1, (4.2, 5.6, 5.8, 4.6), 'wall'),                        # blue and white blocks behind a strip of sand
    (1568, 1800, 1, (5.2, 6.0, 6.0, 4.2, 5.2, 5.3, 4.0, 3.5, 3.9, 4.2), 'rail'),
    (2545, 2596, 1, (5.8, 6.0, 5.5), 'rail'),
]
# The stadium and the kerbs off the air photos (Martin, 21 Dec 2026: "review the placement and sizing of all the track
# furniture like kerbs barriers etc", with an oblique photo of the whole circuit and his earlier reference photos). Read by
# eye from the lap straightened (2026 and 2018 side by side, every metre along, every quarter metre across): metres along
# the lap, side, metres past the edge. Concrete walls in blue and white panels round the paddock and the hairpin's inside,
# steel rails elsewhere, the stand's fence along the pit straight's left.
STADIUM_RUNS = [
    # (from m, to m, side, past the edge at its start, at its end, kind)
    (480, 590, 1, (1.0, 1.0), 'wall'),     # the wall along the apron's paddock side (its high white fence: src/world/hml/seen.js)
    # (610 to 690 m: the paddock's wall as it really stands, up to the drift layout's link, tools/fin/ahvenisto-drift.py)
    (700, 760, 1, (4.0, 4.0), 'rail'),
]
# The first right-hander, up the hill (Martin, 26 Dec 2026, with a recording from the car: "review first right hand corner barrier location on
# the hill, make changes accoringly, go frame by frame"). Every figure is measured on the drone model of spring 2023 the rallycross
# was read off (Timo Korkalainen, CC BY 4.0; nothing of it is kept here), seen straight from above, and held against the recording's frames:
# [lap m, metres past the tarmac's edge] of the barrier's middle, then the lap metres where its colour changes. Steel is painted by
# the three beams, some 12 m, the concrete by five blocks, 10 m. What stands under covers between the two outer rails: src/world/hml/seen.js.
FIRST_WALL = [(-62, 0.5), (60, 0.5), (66, 0.6), (72, 0.85), (76, 1.2), (80, 1.65), (85, 2.2), (90, 2.75), (95, 3.4), (100, 4.05), (105, 4.45), (110, 4.65), (115, 4.8), (122, 4.9), (130, 5.0), (138, 5.0),
              (145, 4.9), (150, 4.75), (155, 4.5), (160, 4.15), (165, 3.65), (170, 3.05), (175, 2.4), (180.1, 1.85)]     # inside, concrete with the catch fence
FIRST_IN = [(180.6, 2.1), (185, 2.0), (188, 1.85), (191, 1.73), (194, 1.67), (199, 1.5), (205, 1.1), (210, 0.9), (215, 0.7), (220, 0.6), (226, 0.65), (232, 0.85), (238, 1.0), (250, 1.0), (256, 1.1), (280, 1.1),
            (292, 1.2), (304, 1.13), (310, 1.0), (316, 1.25), (322, 1.38), (328, 1.45), (334, 1.36), (340, 1.25), (350, 1.6)]            # and on round the bend, steel
CLIMB_IN = [(350, 1.6), (357, 1.7), (367, 1.65), (380, 1.8), (386, 2.0), (480, 2.0)]
FIRST_OUT = [(160, 2.0), (163, 1.75), (166, 1.35), (170, 1.15), (175, 1.15), (182, 1.25), (187, 1.35), (191, 1.55), (195, 1.95), (199, 2.8), (202, 3.75), (205, 5.1), (208, 6.5), (211, 8.0), (213, 9.3), (215, 10.8),
             (216.3, 11.5)]                                            # outside: before the tall board wall, over the access road's tunnel, out to the covered tyres
BANK_FOOT = [(258.5, 6.05), (263, 5.6), (268, 5.1), (272, 4.67), (275, 4.43), (280, 4.18), (285, 4.22), (290, 4.34), (293, 4.5), (296, 4.75), (300, 5.25), (303, 5.6), (310, 6.67), (315, 7.33), (318, 7.8), (322, 8.5),
             (326, 9.23), (330, 9.9), (334, 9.85), (340, 9.06), (346, 7.84), (350.3, 6.75)]               # and on from them to where the climb's bank is bare
# the kerbs: blue and white, flat, outside the white line (metres along the lap)
KERBS = {-1: [(235, 262), (425, 480), (715, 730), (865, 890), (1232, 1262), (1488, 1530), (1708, 1760), (2228, 2265), (2718, 2795)],
         1: [(775, 808), (995, 1020), (1272, 1312), (1540, 1585), (1840, 1885), (2190, 2210), (2641, 2651)]}
def st(m):
    return int(round(m / step))
runs = [along(st(a), st(b), side, d, kind, 'wood', **(more[0] if more else {})) for a, b, side, d, kind, *more in WOOD_RUNS]
runs.append(measured(FIRST_WALL, 1, 'wall', [-62, *range(-58, 60, 10), 61.8, 71.8, 81.8, 91.6, 101.8, 111.9, 122, 132.2, 142.3, 152.3, 162.8, 172.8], 'photo', fence=1, deck=1))   # the pit wall
runs.append(along(st(2792), st(104), -1, (4.4, 3.36), 'rail'))         # (on from there the grass is open to the covered tyres)
# outside the last bend, behind its wide strip of sand: a low dark wall with a white pipe railing on it, a gap where the
# yard behind drives in, and blue and white blocks closing it to the straight's rail
runs += [line(((-8.5, -49.9), (1, -49.5)), -1, 'rail'),
         line(((1.5, -49.3), (10, -44), (17, -38), (24, -31), (29, -25.6)), -1, 'wall', paint='dark'),
         line(((36.5, -20), (40, -10), (45, 0), (51, 9), (57, 19), (61.5, 27.5)), -1, 'wall', paint='dark'),
         line(((61.8, 28), (64.2, 33.5), runs[-1]['pts'][0]), -1, 'wall')]
# the first right-hander, its lists above
runs += [measured(FIRST_OUT, -1, 'rail', [160, 161.8, 173.7, 185.4, 195.9, 202.7, 208.2, 215.3], deck=1),
         measured(FIRST_IN, 1, 'rail', [199, 212, 229.4, 242.8, 255.8, 268.3, 280.5, 293.4, 306.8, 319.3, 332, 344.9], fence=1),
         measured(CLIMB_IN, 1, 'rail', [356.5, 367, 384.5, 398.4, 410.5, 422.5, 434.5, 446.5, 458.5, 470.5]),
         measured(BANK_FOOT, -1, 'rail', [262.7, 274.7, 283.7, 294.1, 304.7, 315.5, 326.5, 338.4])]
for a, b, side, d, kind in STADIUM_RUNS:
    runs.append(along(st(a), st(b), side, d, kind))
kerbs = [[side, st(m0), st(m1)] for side in (-1, 1) for m0, m1 in KERBS[side]]
json.dump({'runs': runs, 'kerbs': kerbs}, open(f'{ROOT}/src/world/hml/ahvenisto-rails.json', 'w'), separators=(',', ':'))
m = sum(np.linalg.norm(np.diff(np.array(r['pts']), axis=0), axis=1).sum() for r in runs)
print('%d runs, %.0f m of rail and wall, %d kerbs' % (len(runs), m, len(kerbs)))
