"""The corner four tracks share, and what the drift event sets down round it, as one list: src/world/riga/bikdrift-plan.json (README.md, "The shared
corner" and "The drift course"; the looks are blender/drift.py's).

    python tools/riga/bikernieki/drift/plan.py          (numpy, shapely; after course.py, ../plan.py and ../rx/plan.py)

Every wall, tyre row, kerb and white line of the corner is laid here and nowhere else, off the one list of true places (../corner.py). Most of it stands
always. What only one discipline has is a set of its own, and comes up out of the ground or goes down with the way one drives (src/world/riga/bikswitch.js):
  rx      what the rallycross puts up: its own straight wall at the apex of the first S, a second one behind that and white barriers on the verge, printed cloth all round the
          loop's, which goes on over the lawn in the west, a short block by the access road
  crowd   the place where the crowd of a drift weekend stands: away for the rallycross, which drives there, and for a timed lap of the circuit, whose pit wall does
  norx    the near wall between the loop's two roads, and what stands on the west side on every other day: the wall back along the access road, the long tyres, the crowd with its stand, lounge and tents. In the
          rallycross there is lawn
  loop    the last of the loop's wall, out over the start straight: for a drift run alone
(The circuit's own, `pit`, is ../plan.py's.) Everything else is read off the event's pictures: m along the circuit and q right of its middle where a thing
stands beside it, x and z on the map round the loop. Nothing may stand on the circuit, the rallycross track or the drift course, nor in what stands there
already: it is left out, and told."""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'rx')]
import numpy as np, shapely, shapely.affinity
import corner as C
from rxframe import F, RX
_s = importlib.util.spec_from_file_location('bikplan', f'{F.HERE}/plan.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
r2, r3 = P.r2, P.r3
D = json.load(open(f'{F.ROOT}/src/world/riga/bikernieki-drift.json')); LANE = shapely.Polygon(D['lane']).buffer(0)
CIRC = json.load(open(f'{F.ROOT}/src/world/riga/bikernieki-plan.json')); RALLY = json.load(open(f'{F.ROOT}/src/world/riga/bikrx-plan.json'))
CLOTH = (5, 0, 0.1, 1.1)
# a bay's length, its face and back from the line (m, away from the road), its height
DEEP = {**{k: (3.8, 0, 0.375, 0.95) for k in ('looppale', 'loopworn', 'loopdark', 'loopeast')}, 'dmrow': (2, 0, 0.66, 0.65), 'dmpack': (2.5, 0, 1.9, 1.0), 'dmpack1': (1.3, 0, 0.66, 1.0), 'dmnear': (2.5, 0, 2.2, 0.9), 'rxbluewall': (4, 0, 0.2, 0.95), 'rxblack': (2.5, 0, 0.16, 1.0), 'catch': P.RUN['catch'], 'dmlow': (2, 0, 0.66, 0.42), 'rxwater1': (2, 0, 0.5, 0.84), 'dmthin': (2.5, 0, 0.16, 0.9),
        'dmprint': (2.5, -0.05, 0, 0.9), 'rxnear': (2.5, 0, 1.5, 0.97), 'dmclothw': CLOTH, 'dmclotht': CLOTH, 'dmclothp': CLOTH, 'dmclothc': CLOTH}
ROOM = {**{k: P.ROOM[k] for k in ('open4', 'open3', 'open2', 'cov4', 'cov1', 'tyreheap')}, 'chequer': P.ROOM.get('chequer', []), 'rxlift': [(-1.35, 1.35, 0, 1.15, 5)],
        'dmball': [(-1.45, 1.45, -1.45, 1.45, 4)], 'dmcan': [(-1.3, 1.3, 0.05, 1.4, 3.5)], 'dmarch': [(-11, -9.4, -0.75, 0.75, 4), (9.4, 11, -0.75, 0.75, 4)], 'dmtruss': [(-1.1, 1.1, -0.05, 2.2, 5)], 'dmlounge': [(-0.3, 0.3, -0.3, 0.3, 0.3)],
        'dmtree': [(-0.2, 0.2, -0.15, 0.15, 2.7)], 'dmflag': [(-0.1, 0.1, -0.1, 0.1, 4)], 'rxtentw': [(u - 0.12, u + 0.12, v - 0.12, v + 0.12, 2) for u in (-1.5, 1.5) for v in (0, 3)] + [(-0.8, 0.8, 1.5, 2.1, 0.8)],
        'dmblock': [(-3.15, 3.15, 0, 2.5, 1.0)], 'dmblock2': [(-1.3, 1.3, 0, 1.3, 1.0)], 'dmend': [(-1.15, 1.15, 0, 0.75, 0.95)], 'rxnearend': [(-1.35, 1.35, 0, 1.95, 0.97)], 'dmmarquee': [(-6, 6, 0, 12, 3)]}
# what of it gives under a car from every side: how far its face and ends go in, and its back (m; PACK in src/world/riga/bikpacks.js has the same figures). Its firm core stands that
# much inside it all round; a wall of one row has none and goes back whole
SOFT = {'dmpack': (0.5, 0.4), 'dmnear': (0.5, 0.4), 'dmblock': (0.5, 0.4), 'dmblock2': (0.42, 0.3), 'rxnear': (0.45, 0.2), 'rxnearend': (0.45, 0.4), 'dmpack1': None, 'dmrow': None, 'dmend': None}
def core(k, line, deep, tall, side=1, long=2.5):
    """the firm core of a wall that gives: a box for each of its bays, on the very chords the game lays them on (baysOf in src/world/riga/bikbays.js)"""
    if SOFT[k] is None: return []
    p = joints(line, long) if long else np.array(line, float); room, back = (v + 0.04 for v in SOFT[k]); way = np.unwrap(np.arctan2(*np.diff(p, axis=0).T[::-1])); B = []
    for i in range(len(p) - 1):
        a, b = p[i], p[i + 1]; u = (b - a) / np.hypot(*(b - a)); o = np.array([-u[1], u[0]]) * side
        # (inside a bend the boxes would reach past each other's faces; at its ends it stands as far in as at its face)
        cut = [room if not 0 <= j < len(p) - 2 else max(0.0, side * np.tan((way[j + 1] - way[j]) / 2) * room, -side * np.tan((way[j + 1] - way[j]) / 2) * (deep - back)) for j in (i - 1, i)]
        a, b = a + u * cut[0], b - u * cut[1]; c = (a + b) / 2 + o * (room + deep - back) / 2
        B.append([r2(c[0]), r2(c[1]), r3(np.arctan2(o[0], o[1])), r2(np.hypot(*(b - a)) / 2), r2((deep - back - room) / 2), tall])
    return B
LIGHT = ('dmball', 'dmcan', 'dmcone', 'dmconeo', 'dmext', 'dmwedge1', 'dmwedge2', 'dmwedge3')    # (what a car sends flying: no box here, its feet are in src/world/riga/bikloose.js)


def box(s): return shapely.affinity.translate(shapely.affinity.rotate(shapely.box(-s[3], -s[4], s[3], s[4]), -s[2], (0, 0), use_radians=True), s[0], s[1])
OLD = [box(s) for s in CIRC['solids'] + RALLY['solids'] if 7720 < s[0] < 7990 and s[1] < -1440]; TREE = shapely.STRtree(OLD)
def at(m, q):
    i = m % (F.N * F.STEP) / F.STEP; a = int(i); t = i - a; M = F.M[a] * (1 - t) + F.M[(a + 1) % F.N] * t; d = F.M[(a + 1) % F.N] - F.M[a]; d = d / np.hypot(*d); return M + np.array([-d[1], d[0]]) * q, d
def free(p, circuit=0.7, rx=0.5, lane=0.3):
    p = np.atleast_2d(p); w = (F.of(p[:, 0], p[:, 1], 30.0)[2] >= circuit); w &= RX.of(p[:, 0], p[:, 1], 30.0)[2] >= rx
    return w & (shapely.distance(LANE, shapely.points(p)) >= lane)
def yaw_to(f): return float(np.arctan2(-f[0], -f[1]))
def place(n, p, yaw):
    c, e = np.cos(yaw), np.sin(yaw); return [[r2(p[0] + u * c + v * e), r2(p[1] - u * e + v * c), r3(yaw), r2(max(0.05, (u1 - u0) / 2)), r2(max(0.05, (v1 - v0) / 2)), tall] for u0, u1, v0, v1, tall in ROOM.get(n, []) for u, v in [((u0 + u1) / 2, (v0 + v1) / 2)]]
def spans(ok):
    i = 0
    while i < len(ok):
        if ok[i]:
            j = i
            while j + 1 < len(ok) and ok[j + 1]: j += 1
            yield i, j; i = j
        i += 1
def dense(q, step=0.5):
    q = np.array(q, float); d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = np.linspace(0, d[-1], max(2, int(d[-1] / step) + 1)); return np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]
def outward(p, s): t = np.gradient(p, axis=0); t /= np.hypot(*t.T)[:, None]; return np.c_[-t[:, 1], t[:, 0]] * s


def joints(flat, long=2.5):
    """where the bays of a run meet, as baysOf in src/world/riga/bikbays.js lays them: a cloth hung before a wall goes from joint to joint, or the wall's own shows through it in a bend"""
    p = np.array(flat, float).reshape(-1, 2); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; n = 2 * max(1, int(s[-1] / (2 * long) + 0.5)); t = np.linspace(0, s[-1], n + 1)
    return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]


out, told, mine = {'kerbs': [], 'lines': [], 'runs': [], 'things': [], 'solids': [], 'sets': {'rx': [], 'norx': [], 'crowd': [], 'loop': []}}, [], []
def run(kind, side, line, where=None, set_=None, circuit=0.7, rx=0.5, lane=0.0, old=True, solid=True, high=1):
    p = dense(line); o = outward(p, side); _, face, back, tall = DEEP[kind]; ok = free(p + o * 0.05, circuit, rx, lane) & free(p + o * back, circuit, rx, lane)
    if where is not None: ok &= where(p)
    if old:
        for i in np.nonzero(ok)[0]: ok[i] = not len(TREE.query(shapely.LineString([p[i] + o[i] * 0.04, p[i] + o[i] * max(back, 0.1)]), predicate='intersects'))
    if not ok.all(): told.append(f'{kind}: {(~ok).sum() * 0.5:.0f} of {len(p) * 0.5:.0f} m left out' + (f' [{set_}]' if set_ else ''))
    for a, b in spans(ok):
        if (b - a) * 0.5 < DEEP[kind][0] * 0.55: continue
        q = p[a:b + 1]; keep = q[np.unique(np.r_[0:len(q):3, len(q) - 1])]; out['runs'].append([kind, side, [r2(v) for v in keep.reshape(-1)], high, 1] + ([set_] if set_ else []))
        if solid: B = P.boxes(q, max(0, face), max(0.1, back), tall, side); (out['sets'][set_] if set_ else out['solids']).extend(core(kind, out['runs'][-1][2], back, tall, side) if kind in SOFT else B); mine.extend((box(b), set_) for b in B)
def thing(n, p, yaw, set_=None, circuit=0.7, rx=0.4, lane=0.3, push=None):
    """push: a way to move it, half a metre at a time, till it stands free"""
    p = np.array(p, float)
    for k in range(13 if push is not None else 1):
        B = place(n, p, yaw); G = [box(b) for b in B] or [shapely.Point(p).buffer(0.3)]; ring = np.vstack([np.array(g.exterior.coords) for g in G])
        why = 'on a track' if not free(ring, circuit, rx, lane).all() else 'in a wall' if any(len(TREE.query(g, predicate='intersects')) or any(g.intersects(m) for m, k in mine if {k, set_} != {'rx', 'norx'}) for g in G) else ''
        if not why: break
        if push is not None: p = p + np.array(push) * 0.5
    if why: told.append(f'{n} at {p.round(1).tolist()}: {why}, left out'); return
    out['things'].append([n, r2(p[0]), r2(p[1]), r3(yaw), 0] + ([set_] if set_ else []))
    if n in SOFT: u0, u1, _, deep, tall = ROOM[n][0]; c, e = np.cos(yaw), np.sin(yaw); B = core(n, [p + [c * u0, -e * u0], p + [c * u1, -e * u1]], deep, tall, 1, 0)
    if n not in LIGHT: (out['sets'][set_] if set_ else out['solids']).extend(B)
    mine.extend((g, set_) for g in G if n not in LIGHT)          # (what never stands at the same time may share its ground)
def beside(n, m, q, look='road', **k):
    """at m along the circuit, q right of its middle; look: the road, the cars that come, or degrees more"""
    p, d = at(m, q); s = np.sign(q) or 1; away = np.array([-d[1], d[0]]) * s; f = {'road': -away, 'cars': -d, 'half': (-away - d) / np.sqrt(2)}[look]; thing(n, p, yaw_to(f), push=away, **k)


# ---- the west side: a deep wall of tyres in tight belts right behind the white line, white cloth on its face, its thick end block, a small one before that. In the north it
# goes round in one row to the old concrete wall, so that nobody drives in behind it
CLOSE = dict(circuit=0.1, rx=0.1, lane=-99)          # (as in life they stand at the very edge of the road; the drift's `lane` reaches a metre past its border)
def foot(line, side=1, ease=8):
    """a wall's foot off ../corner.py, which is read to within half a metre: where a border of ours runs over it, it stands a hand's breadth behind that"""
    p = C.soft(line, 0.5, ease); o = outward(p, side); push = np.zeros(len(p))
    for _ in range(40): q = p + o * push[:, None]; push += 0.05 * ((RX.of(q[:, 0], q[:, 1], 30.0)[2] < 0.25) | (F.of(q[:, 0], q[:, 1], 30.0)[2] < 0.25))
    if push.max() > 0: push = np.convolve(np.pad(push, 6, 'edge'), np.ones(7) / 7, 'same')[6:-6].clip(push); told.append(f'a wall moved back by {push.max():.2f} m at most from a border')
    return p + o * push[:, None]
NORX = dict(set_='norx')
run('dmpack1', 1, foot(C.NOSE), **CLOSE, **NORX)
run('dmpack', 1, foot(C.TYRES), **CLOSE, **NORX)
b = np.array(C.BLOCK); thing('dmblock', (b[0] + b[-1]) / 2 + [-0.05, 0], yaw_to([1, 0.06]), push=[-0.1, 0], **CLOSE, **NORX)
b = np.array(C.END); thing('dmblock2', b.mean(0) + [-0.05, 0], yaw_to([1, -0.04]), push=[-0.1, 0], **CLOSE, **NORX)
# ---- the loop's long concrete wall, from the access road on, as one line: metres from its north end where what tyres have left on it changes, read off the pictures of 2026. On its top stands
# a fence in two stretches, and the rubber of all who ran wide lies heaped along its foot (../blender/loop.py). What of it stands over the start straight is a drift run's alone, and behind
# that it goes on to the pit wall's end. West of `west`, where the rallycross's own goes on over the lawn, it is away for the rallycross; the bare blocks past that stay, its cloth before them,
# without what the drift has left on them and at their foot
W = np.array(C.WALL); cut = int(np.argmin(np.hypot(*(W - [7897.8, -1529.5]).T)))
LOOP = np.vstack([np.array(C.HEAD[:-1], float), C.soft(W[:cut + 1]), C.soft(W[cut:])[1:]]); far = np.r_[0, np.cumsum(np.hypot(*np.diff(LOOP, axis=0).T))]
west = float(far[np.argmin(np.hypot(*(LOOP - C.RXWALL[-1]).T))])
def part(a, b): t = np.r_[a, far[(far > a + 0.05) & (far < b - 0.05)], min(b, far[-1])]; return np.c_[np.interp(t, far, LOOP[:, 0]), np.interp(t, far, LOOP[:, 1])]
def bays(flat, long=3.8):
    """where a run's bays meet (baysOf in src/world/riga/bikbays.js): what stands on a block is laid over that block's own two ends"""
    p = np.array(flat, float).reshape(-1, 2); s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]; t = np.linspace(0, s[-1], max(1, int(s[-1] / long + 0.5)) + 1); return np.c_[np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])]
def on(kind, flat, set_=None, bay=None):
    if bay is not None: q = bays(flat); i = range(len(q) - 1)[bay]; flat = [r3(v) for v in q[i:i + 2].reshape(-1)]
    out['runs'].append([kind, 1, flat, 1, 1] + ([set_] if set_ else []))
# (from the block's joint next after x = C.OPEN on to the pit wall it is away for the rallycross too: open tarmac in all its recordings)
q = bays([v for p in part(west, 122.0) for v in p]); joint = int(np.argmax(q[:, 0] >= C.OPEN)); op = west + (122.0 - west) * joint / (len(q) - 1)
# (its blocks, the rubber at its foot, the fence on its top, and which block has what else on it)
for a, b, blocks, heap, fence, more, set_ in (
        (0, 12.14, 'looppale', '', '', {}, 'norx'), (12.14, 30.2, 'looppale', 'loopthin', '', {'loopbits2': -1}, 'norx'),
        (30.2, 41.6, 'loopworn', 'loopthin', 'loopfence', {'loopbits1': -1, 'loopend': -1}, 'norx'), (41.6, 70.5, 'loopdark', 'loopheap', '', {}, 'norx'),
        (70.5, west, 'loopdark', 'loopheap', 'loopfence', {'loopplate': 1}, 'norx'), (west, op, 'loopeast', 'loopheap', 'loopfence', {'loopplate': min(6, joint - 1)}, None),
        (op, 122.0, 'loopeast', 'loopheap', 'loopfence', {'loopend': -1}, 'norx'),
        (122.0, 999, 'looppale', 'loopthin', '', {'loopfencez': 0, 'loopbits3': 0}, 'loop')):
    run(blocks, 1, part(a, b), set_=set_, circuit=-99, rx=-99 if set_ == 'loop' else 0.3, lane=-99, old=False); flat = out['runs'][-1][2]
    if not set_: stays = flat
    for k in (heap, fence):
        if k: on(k, flat, set_ or 'norx')
    for k, i in more.items(): on(k, flat, set_ or 'norx', i)
run('looppale', 1, [W[cut], (7899.6, -1529.9), (7902.3, -1530.5)], old=False, circuit=-99, rx=0.3, lane=-99, **NORX)
# ---- between the lower green and the loop: two rows of tyres with a strip of cloth between, which both the rallycross and the drift drive along, its end a block
# with a white board. Away for the rallycross, whose own stands behind it. The other two sides of the triangle are the drift crowd's
near = foot(C.NEAR); run('dmnear', 1, near[:-2], **CLOSE, **NORX)
t = near[-3] - near[-5]; t = t / np.hypot(*t); thing('dmend', near[-3] + t * 0.8 + np.array([-t[1], t[0]]) * 1.1, yaw_to(t), push=t * 0.1, circuit=0.1, rx=-0.5, lane=-99, **NORX)
run('dmpack', -1, C.SOUTH[:2], set_='crowd', rx=-99, lane=0.15); run('dmthin', -1, [(C.SOUTH[1][0], C.SOUTH[1][1] - 0.56), *C.SOUTH[2:]], set_='crowd', rx=-99, lane=0.15)     # (begins behind the tyres' face: a car pressed into them must not meet its edge)
run('dmthin', 1, C.EAST[:2], set_='crowd', rx=-99, lane=0.15); run('dmthin', 1, C.EAST[1:], set_='crowd', rx=-99, lane=0.15)
# ---- the stands' side of the start straight: a belted row beside the drift's finish, and the rallycross's own walls
# (the same day; Martin, with eight pictures: "it is a straight wall with a specifc endign in the apex ... pay special attention to the tire wall shape and location in the apex"): one straight wall, its block at the apex
run('dmrow', -1, C.FAR, set_='loop', rx=-99, circuit=0.9)
A = np.array(C.STRAIGHT); t = (A[1] - A[0]) / np.hypot(*(A[1] - A[0])); END_L = 2.7
run('rxnear', 1, [A[0], A[1] - t * (END_L + 0.03)], set_='rx', circuit=-99, rx=0.5, lane=-99); thing('rxnearend', A[1] - t * END_L / 2, yaw_to([-t[1] * -1, t[0] * -1]), set_='rx', circuit=-99, rx=0.3, lane=-99)
run('rxnear', 1, C.SECOND, set_='rx', circuit=-99, rx=0.5, lane=-99); run('rxwater1', 1, C.WATER, set_='rx', circuit=0.7, rx=0.5, lane=-99)

# ---- kerbs that are on nobody's border, each along a line of its own: [line, side, width, height, a block's length, look, its top level]
for line, side, wide, top in ((C.STRIP[:-3] + C.STRIP_END, 1, 0.5, 0.03), (C.LOWER_NE, 1, 0.6, 0.05), (C.FLAT, 1, 0.45, 0.02)): out['kerbs'].append([[r2(v) for v in C.soft(line, 0.5, 4)[::2].reshape(-1)], side, wide, top, 1.0, 'redwhite', 0])
# ---- white paint, 12 cm wide, as the corner has it (../rx/plan.py and the circuit leave their own borders out here)
for line in (C.EDGE, C.NORTH, [(7876.5, -1543.1), (7897, -1544.2)], C.LOWER_LINE, C.ACROSS, C.TAIL, C.beside(C.NEAR[:-3], 0.2), *C.ACCESS): out['lines'].append(['white', 0.12, [r2(v) for v in (C.soft(line, 1.0, 2) if len(line) > 2 else C.dense(line, 2.0)).reshape(-1)]])
# sprayed anew for the event, whole and soft (src/world/riga/bikrx.js draws both looks out of one picture, blender/loopmarks.py `spray`): round the loop's inside and the clipping zone's two closing lines
# ('sprayed'), and the zone's own line, its wall on the right ('zone'), beside whose end tyres dragged the wet paint off. And two yellow angles and a bar the teams' measuring left beside its east end.
flat = lambda l: [r2(v) for v in np.asarray(l, float).reshape(-1)]
out['lines'].append(['sprayed', 0.18, flat(C.soft(C.ARC, 1.0, 2))]); out['lines'].append(['zone', 0.16, flat(C.ZONE)])
for e, wide in zip(C.ZONE_ENDS, (0.14, 0.2)): out['lines'].append(['sprayed', wide, flat(C.dense(e, 0.6))])
for look, wide, l in (('yellow', 0.07, [(122.35, 1.05), (122.35, 0.45), (122.95, 0.45)]), ('yellow', 0.07, [(124.5, 4.25), (124.0, 4.25), (124.0, 4.8)]), ('worn', 0.1, [(120.9, 5.0), (122.4, 4.6)])):
    out['lines'].append([look, wide, flat([C.along(C.LOOP, m, off)[0] for m, off in l])])
Z5 = C.BOX5; out['lines'].append(['white', 0.1, [r2(v) for v in C.dense(Z5 + Z5[:1], 1.0).reshape(-1)]])

# ---- the crowd's side: a mesh fence with cloths along the access road and behind the loop, a service road inside it
fence = lambda line, colours: [run('dmcloth' + c, 1, q, **NORX) for c, q in zip(colours, np.array_split(C.soft(line, 0.5, 4), len(colours)))]
fence(C.CROWD_W, 'wtpcwt'); fence(C.CROWD_S, 'pcwt')

# ---- the start: lights and cones at the scoring line, the arch over the road, the balloon and the can
beside('dmtree', 3167, -6.6, 'cars'); beside('dmcone', 3165, -5.5, 'cars'); beside('dmext', 3165.4, -6.0, 'cars')
p, d = at(3181, -0.5); thing('dmarch', p, yaw_to(-d), circuit=2.5)
beside('dmball', 3199, 11.5, 'half'); beside('dmcan', 3214, -8.6, 'half')
# ---- the grass down the first straight: wedges of foam on both sides, the row of white flags behind the cloths on the right
for m, q, k in ((3188, -7.4, 1), (3206, -7.2, 2), (3232, -7.0, 3), (3250, -6.9, 1), (3268, -7.0, 2), (3288, -7.2, 3)): beside(f'dmwedge{k}', m, q, 'half')
for i in range(11): beside('dmflag', 3222 + 10.5 * i, 9.2, 'cars')
# ---- outside the first right-hander the cones on the sand, one of them orange
for i, (m, q) in enumerate(((3322, -10.5), (3331, -11.5), (3340, -12.0), (3350, -12.3), (3361, -12.0))): beside('dmconeo' if i == 2 else 'dmcone', m, q, 'cars')
for m, q in ((3392, 9.6), (3398, 9.9)): beside('dmconeo', m, q, 'cars')
# ---- round the loop: the roofed stand, the lawn to sit on, tents, two blocks of seats, the cameras' towers
N_, S_, E_, W_ = (np.array(v, float) for v in ((0, -1), (0, 1), (1, 0), (-1, 0)))
a, b = np.array([7825.6, -1585.6]), np.array([7835.6, -1546.1]); u = (b - a) / np.hypot(*(b - a)); f = yaw_to([-u[1] * -1, u[0] * -1])
for n, s in (('cov1', 4.5), ('cov4', 20.0), ('cov1', 35.5)): thing(n, a + u * s, f, push=W_, **NORX)
thing('open4', [7875.9, -1507.4], yaw_to(N_), push=S_ * 0.5, **NORX)
for i, (x, z) in enumerate(((7838.6, -1607.5), (7834.6, -1605.0), (7838.9, -1601.0), (7834.2, -1598.3), (7838.7, -1594.6), (7834.5, -1592.0), (7838.0, -1588.6), (7831.6, -1601.5), (7831.2, -1594.8), (7832.0, -1588.6))): thing('dmlounge', [x, z], 0.9 * i, **NORX)
thing('dmmarquee', [7822.9, -1608.0], yaw_to(E_), push=W_, **NORX); thing('rxtentw', [7826.5, -1624.0], yaw_to(E_), push=W_, **NORX); thing('rxtentw', [7824.0, -1628.6], yaw_to(E_), push=W_, **NORX)
thing('dmtruss', [7907.6, -1566.0], yaw_to([-0.9, 0.42]), push=np.array([0.9, -0.42])); thing('dmtruss', [7853.6, -1517.6], yaw_to([0.5, -0.87]), push=np.array([-0.5, 0.87]), **NORX)
for x, z in ((7869.25, -1606.9), (7869.15, -1604.7), (7869.9, -1603.8)): thing('dmcone', [x, z], 0.2, circuit=0.5, rx=0.3, lane=-99)
for i, (x, z) in enumerate(((7845.2, -1532.0), (7850.6, -1524.6), (7857.8, -1518.2), (7893.5, -1518.6))): v = np.array([x, z]) - [7876, -1545]; thing('dmflag', [x, z], yaw_to(-v / np.hypot(*v)), push=v / np.hypot(*v), **(NORX if x < C.RXWALL[-1][0] or x > C.OPEN else {}))
# ---- and the rallycross's own on that side: its wall over the lawn, the same printed cloth on round the concrete that always stands (joint on joint, a finger before it and over its
# top, or the two would flicker), and the block by the access road with its cloth
run('rxbluewall', 1, C.soft(C.RXWALL), set_='rx', circuit=-99, rx=0.3, lane=-99)
q = joints(stays, 4); q -= outward(q, 1) * 0.05; run('rxbluewall', 1, q, set_='rx', old=False, solid=False, circuit=-99, rx=-99, lane=-99, high=1.03)
e = np.array(stays[-2:]); t = e - np.array(stays[-4:-2]); t = t / np.hypot(*t); a = e + np.array([t[1], -t[0]]) * 0.6; run('dmpack1', 1, [a + t * 0.3, a + t * 2.9], set_='rx', circuit=-99, rx=0.3, lane=-99)       # (black tyres close its near end, out before it, so nobody is led into that end)
# its first corner, by the pits: one smooth black wall before the concrete and round past its end (the concrete's own last stretch is away, ../survey/sec6.json), and the fence behind the concrete on to there
run('rxblack', 1, C.soft(C.BLACK[::-1]), set_='rx', old=False, circuit=0.3, rx=0.3, lane=-99)
run('catch', 1, [at(m, 11.2)[0] for m in (3600.0, 3604.0, 3608.0, 3612.0)], set_='rx', old=False, circuit=0.5, rx=0.5, lane=-99)
run('dmnear', 1, C.TONGUE, set_='rx', old=False, circuit=0.1, rx=0.1, lane=-99)
run('dmprint', 1, joints(out['runs'][-1][2]), set_='rx', old=False, solid=False, circuit=-99, rx=-99, lane=-99)
json.dump(out, open(f'{F.ROOT}/src/world/riga/bikdrift-plan.json', 'w'), separators=(',', ':'))
print('\n'.join(told)); print({k: len(v) for k, v in out.items()})
json.dump([[[60, 220, 60] if len(r) < 6 else [40, 40, 255], 2, np.array(r[2]).reshape(-1, 2).tolist()] for r in out['runs']] + [[[255, 60, 200] if s in out['solids'] else [0, 0, 255], 1, np.array(box(s).exterior.coords).tolist()] for s in out['solids'] + sum(out['sets'].values(), [])] + [[[0, 255, 255], 3, [[t[1], t[2]], [t[1] - 1.2 * np.sin(t[3]), t[2] - 1.2 * np.cos(t[3])]]] for t in out['things']], open('/tmp/dp.json', 'w')) if os.path.isdir('/tmp') else None
