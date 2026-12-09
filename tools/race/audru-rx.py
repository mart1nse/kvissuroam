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
from the paddock, spawn on its painted grid line his pink box marks), walls: the lorry tyre walls [{ name, pts (stack
middles), back (each one's way away from the course), room (m it can be shoved back), bank (1: an earth bank behind) }]
as his oblique photos show them, tractor: [x, z] the big tractor tyre inside the hook's hairpin, rim: { i0, L, R }
how far in from each edge the hairpin's bare light rim goes (m, from point i0 on), and road (from i0 to past the
gravel's far blend): 1 where a map road's tarmac paint lies just inside the edge, 2 where it lies just outside, 3 both.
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
# The tyre walls (Martin 7 Dec 2026, 22:34 Tallinn: "Triple stack the tire walls, use a bit bigger, lorry tyres. Add a bit
# of landmass with a bit of grass ontop to support the tire wall from the other side ... Review my initial kaldaerofotod
# for the locations of the tyre walls"). Where they stand was read off his eleven Land Board oblique screenshots
# (20:43 to 20:48), each lined up with the game's air photo (a rough turn and scale, then ECC on the grey of the roads
# and tracks: within a metre over the course) and the dark tyre arcs traced in game metres: every one stands on the
# inside of its bend, a metre or so past the course's edge. (The rows of 7 Dec's first build stood on the outside: their
# bend sign was turned round.) Each: the side, the first and last middle point it runs along, as the photos show it.
# The island's wall stands in front of the island's barrier (the map's belt, src/world/prn/audru-dress.json), which
# holds it from behind; the others have an earth bank behind them (src/world/prn/rallycross.js).
LORRY_R, GAP = 0.5, 0.4                 # m: a lorry tyre's radius; from the course's edge to the front of the tyres
STEP = 2 * LORRY_R + 0.04               # m: stack to stack along a wall
WALLS = [('L', 98, 134, 'hairpin island'),        # 20.44.58, 20.48.30: tyres down the island in front of its barrier
         ('L', 155, 167, 'gravel left kink'),      # 20.44.58: a short arc on the kink's inside
         ('R', 187, 208, 'pond corner'),           # 20.44.58, 20.45.20: the arc inside the right-hander by the pond
         ('L', 270, 293, 'pond left'),             # 20.45.20, 20.45.26: inside the left-hander past the pond
         ('R', 323, 331, 'esses in'),              # 20.45.33: before the straw bales
         ('R', 342, 383, 'esses right'),           # 20.45.26, 20.45.33, 20.48.38: the long arc round the right-hander
         ('L', 420, 442, 'top left')]              # 20.45.26, 20.45.33, 20.48.42: inside the left-hander to the top
NL = np.c_[np.gradient(gf(C1, 3, axis=0, mode='wrap'), axis=0)[:, 1], -np.gradient(gf(C1, 3, axis=0, mode='wrap'), axis=0)[:, 0]]
NL /= np.hypot(NL[:, 0], NL[:, 1])[:, None]       # (tz, -tx): the left
DR = json.load(open(os.path.join(ROOT, 'src/world/prn/audru-dress.json')))
belt = [np.array(w['pts']) for w in DR['walls'] if w['k'] == 'b' and np.hypot(*(np.array(w['pts'])[0] - [290, 140])) < 40][0]
def seg_dist(P, A):
    # distance from each point of P to the polyline A
    d = np.full(len(P), np.inf)
    for a, b in zip(A[:-1], A[1:]):
        ab = b - a; t = np.clip(((P - a) @ ab) / (ab @ ab), 0, 1)
        d = np.minimum(d, np.hypot(*(P - a - t[:, None] * ab).T))
    return d
walls = []
for side, i0, i1, name in WALLS:
    B = L1 if side == 'L' else R1; sg = 1 if side == 'L' else -1
    out = NL[i0:i1 + 1] * sg
    off = np.full(i1 - i0 + 1, GAP + LORRY_R)
    if name == 'hairpin island':
        # (up to the barrier: the tyres' backs 5 cm off it, never nearer the course than GAP)
        bd = seg_dist(B[i0:i1 + 1], belt)
        off = np.clip(bd - LORRY_R - 0.05, 0.15 + LORRY_R, GAP + LORRY_R)
    line = B[i0:i1 + 1] + out * off[:, None]
    ls = np.r_[0, np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    m = np.linspace(0, ls[-1], max(2, int(round(ls[-1] / STEP)) + 1))
    pts = np.c_[np.interp(m, ls, line[:, 0]), np.interp(m, ls, line[:, 1])]
    bk = np.c_[np.interp(m, ls, out[:, 0]), np.interp(m, ls, out[:, 1])]; bk /= np.hypot(bk[:, 0], bk[:, 1])[:, None]
    w = {'name': name, 'pts': pts.round(2).tolist(), 'back': bk.round(3).tolist()}
    if name == 'hairpin island':
        w['room'] = np.clip(seg_dist(pts, belt) - LORRY_R - 0.02, 0.03, 0.3).round(2).tolist(); w['bank'] = 0
    else:
        w['room'] = 0.3; w['bank'] = 1
    walls.append(w)
# The spur wedge (Martin 8 Dec 2026 17:20, his light blue ring: "add tyre wall to the light blue area. 3 high and 8 long or
# so"): on the grass wedge between the light concrete link and the circuit, before they meet, a free-standing row of 8
# lorry stacks along the circuit's edge line, SPUR_IN m (their middles) into the grass from it; a car cutting across from
# the concrete shoves it towards the circuit (its back), up to 0.5 m, then is held. No bank and no stop behind it (the
# circuit's road is there): `free`.
SPUR = (574.0, 8)                       # where its first stack is beside (course metres, the course's own R border) and how many
SPUR_IN = 1.25
_lap = json.load(open(os.path.join(ROOT, 'src/race/audru.json'))); _A = np.array(_lap['pts']); _hw = np.array(_lap['hw'])
_T = np.gradient(_A, axis=0); _T /= np.hypot(*_T.T)[:, None]; _NL = np.c_[_T[:, 1], -_T[:, 0]]
_k0 = int(np.argmin(np.hypot(*(_A - R1[int(SPUR[0])]).T)))
_sg = 1 if np.dot(R1[int(SPUR[0])] - _A[_k0], _NL[_k0]) > 0 else -1          # (the circuit's side the wedge is on)
_ks = np.arange(_k0 - 12, _k0 + 12)
_line = _A[_ks] + _NL[_ks] * (_sg * (_hw[_ks] + SPUR_IN))[:, None]
_ls = np.r_[0, np.cumsum(np.hypot(*np.diff(_line, axis=0).T))]
_s0 = _ls[np.argmin(np.hypot(*(_line - R1[int(SPUR[0])]).T))]
_m = _s0 + np.arange(SPUR[1]) * STEP
_d = np.sign(np.dot(_line[-1] - _line[0], R1[int(SPUR[0]) + 5] - R1[int(SPUR[0])]))   # (the way the course goes along it)
_m = _s0 + _d * np.arange(SPUR[1]) * STEP
_pts = np.c_[np.interp(_m, _ls, _line[:, 0]), np.interp(_m, _ls, _line[:, 1])]
_bk = -_sg * np.c_[np.interp(_m, _ls, _NL[_ks, 0]), np.interp(_m, _ls, _NL[_ks, 1])]
_bk /= np.hypot(*_bk.T)[:, None]
walls.append({'name': 'spur wedge', 'pts': _pts.round(2).tolist(), 'back': _bk.round(3).tolist(), 'room': 0.5, 'bank': 0, 'free': 1})
# The fork's red and white wall (Martin 8 Dec 2026 19:03 Tallinn, his red ring on a screenshot from the spawn: "add a red and
# white tire wall here"): round the tip of the grass nose between the diagonal (the course) and the circuit, facing the
# spawn junction, from the diagonal's side round to the circuit's. Read off the game's own ground (world.surfaceAt, the
# nose's grass), its middles ~1.5 m in from the grass's edge (the stacks' fronts ~1 m in), smoothed, a stack a STEP;
# their backs into the nose. Free standing as the spur wedge's (the nose is narrow: no bank); stacks red and white in turn.
FORK = {'pts': [[243.75, 149.27], [243.47, 148.27], [243.53, 147.24], [243.95, 146.29], [244.59, 145.47], [245.43, 144.86], [246.37, 144.42], [247.38, 144.21], [248.4, 144.39], [249.35, 144.81], [250.28, 145.28]],
        'back': [[0.952, -0.307], [0.989, -0.147], [0.964, 0.264], [0.861, 0.508], [0.691, 0.723], [0.501, 0.865], [0.336, 0.942], [0.019, 1.0], [-0.326, 0.945], [-0.444, 0.896], [-0.45, 0.893]]}
walls.append({'name': 'fork nose', **FORK, 'room': 0.5, 'bank': 0, 'free': 1, 'paint': 'rw'})
# the big tractor tyre (Martin 7 Dec 22:59, his pink ring: "big tractor tire. bouncy and will move on very hard impact just
# a bit"; 8 Dec 08:34, his red ring: "put the tractor tire to the inside of the last corner"): on the grass inside the
# hook's hairpin (the last corner before the line), where his ring sits on the screenshot (~x 302, z 173.8), kept 2.6 m
# (its middle) from the course's inner edge and clear of the island's wall and the barrier. 9 Dec 11:38 "make the tractor
# tire a lot larger": TRACTOR_R 0.9 -> 1.5 (src/world/tln/tyrewear.js), its edge kept 1.7 m from the course as before
TRACTOR_R = 1.5
W0 = np.array(walls[0]['pts'])
want = np.array([302.0, 173.8])
cand = np.array([(x, z) for x in np.arange(want[0] - 4, want[0] + 4, 0.25) for z in np.arange(want[1] - 4, want[1] + 4, 0.25)])
dl = seg_dist(cand, L1[40:100]); db = seg_dist(cand, belt); dw = np.min(np.hypot(*(cand[:, None, :] - W0[None, :, :]).transpose(2, 0, 1)), axis=1)
ok = (dl > TRACTOR_R + 1.7) & (db > TRACTOR_R + 0.3) & (dw > TRACTOR_R + 0.5 + 0.3)
score = np.where(ok, -np.hypot(*(cand - want).T), -np.inf)
tractor = cand[np.argmax(score)].round(2).tolist()
# (what stands near: nothing of a wall's bank on the course or the circuit)
LAP = json.load(open(os.path.join(ROOT, 'src/race/audru.json'))); LP = np.array(LAP['pts']); LHW = np.array(LAP['hw'])
for w in walls:
    P = np.array(w['pts']); Bk = np.array(w['back'])
    reach = P + Bk * (LORRY_R + (3.0 if w['bank'] else 0.3))
    dc = np.min(np.hypot(*(reach[:, None, :] - C1[None, :, :]).transpose(2, 0, 1)), axis=1)
    k = np.argmin(np.hypot(*(reach[:, None, :] - LP[None, :, :]).transpose(2, 0, 1)), axis=1)
    dlap = np.hypot(*(reach - LP[k]).T) - LHW[k]
    print('wall', w['name'], len(P), 'stacks; its back nearest the course middle %.1f m, the circuit edge %.1f m' % (dc.min(), dlap.min()))
# The hairpin's light rims (Martin 22:59, his blue rings: "gravel sort of fading around the edges"): between the course's
# edge and where the map's tarmac (its surface grid's paved class) begins, the photo's own road edge shows bare and
# light, with a hard edge. rallycross.js lays gravel over it that fades out onto the tarmac and the grass. How wide it is
# at each point was measured in the game (audru-rx/rim.json); here smoothed, 0 where the tarmac reaches the edge.
from scipy.ndimage import median_filter
RIM = json.load(open(os.path.join(HERE, 'audru-rx', 'rim.json')))
RIM0, RIM1 = 40, 100
# (and where the hairpin meets the diagonal the photo's light concrete lies on the tarmac inside the edges, at least as
# wide as given here: seen from above in the game)
LIGHT = {'L': (55, 60, 1.3), 'R': (63, 68, 2.0)}
# Where a map road's paint (its red: tarmac) lies at each edge point, half a metre in and a metre out: there the gravel
# fades back into the road's red instead of the bare ground, and no band goes out over it.
ROADS = [r for r in json.load(open(os.path.join(ROOT, 'public/data/prn/vectors.json')))['roads'] if r.get('s') != 4 and len(r['pts']) > 1]
ROADS = [(np.array(r['pts']), r['w'] / 2) for r in ROADS if any(abs(p[0] - 250) < 400 and abs(p[1]) < 400 for p in r['pts'])]
def on_road(Q):
    hit = np.zeros(len(Q), bool)
    for A, hw in ROADS: hit |= seg_dist(Q, A) < hw
    return hit
rim, red = {}, {}
E1 = int(gs[1] + BLEND / 2) + 2
for sd in ('L', 'R'):
    v = np.array([max(0.0, RIM[sd][i] if RIM[sd][i] is not None else 2.0) for i in range(RIM0, RIM1 + 1)])
    v = gf(median_filter(v, 5, mode='nearest'), 1.5, mode='nearest')
    a, b, w = LIGHT[sd]; v[a - RIM0:b - RIM0 + 1] = np.maximum(v[a - RIM0:b - RIM0 + 1], w)
    rim[sd] = v.round(2).tolist()
    B = L1 if sd == 'L' else R1; ii = np.arange(RIM0, E1 + 1); u = B[ii] - C1[ii]; u /= np.hypot(u[:, 0], u[:, 1])[:, None]
    red[sd] = (on_road(B[ii] - u * 0.5).astype(int) + 2 * on_road(B[ii] + u * 1.2).astype(int)).tolist()
# the timing / finish line (Martin 7 Dec 2026 23:41, his red line on a screenshot: "new finish / timing line"): across the
# gravel just after the hook's hairpin, 3 stacks short of where the old island row ended (course metre 123). Point 0 stays
# where it was (the course's indexes, the gravel range and the rim count from it); the lap's rules count from FINISH.
FINISH = 123
# the two checkpoints (Martin 23:46, his yellow lines on the map; the old half-lap one removed): the gravel's neck by the
# pond's north-east tip, and the circuit's west side after the long left-hander
CHECKPOINTS = [398, 797]
cor = {'pts': CO['C'], 'L': CO['CL'], 'R': CO['CR'], 'spawn': CO['spawn']}
out = {'name': 'AUDRU RALLYCROSS', 'step': 1, 'length': round(float(n), 1), 'pts': C1.round(2).tolist(), 'L': L1.round(2).tolist(), 'R': R1.round(2).tolist(),
       'gravel': [round(gs[0], 1), round(gs[1], 1)], 'blend': BLEND, 'corridor': cor, 'walls': walls, 'tractor': tractor, 'rim': {'i0': RIM0, 'L': rim['L'], 'R': rim['R'], 'road': red}, 'finish': FINISH, 'checkpoints': CHECKPOINTS}
json.dump(out, open(os.path.join(ROOT, 'src/race/audrurx.json'), 'w'), separators=(',', ':'))
print(n, 'm, gravel', out['gravel'], 'walls', len(walls), sum(len(w['pts']) for w in walls), 'stacks; tractor tyre', tractor)
