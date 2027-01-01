"""What the drift event sets down, as one list: src/world/riga/bikdrift-plan.json (Martin, 1 Jan 2027; the looks are blender/drift.py's).

    python tools/riga/bikernieki/drift/plan.py          (numpy, shapely; after course.py, ../plan.py and ../rx/plan.py)

Places are read off the event's pictures: m along the circuit and q right of its middle where a thing stands beside it, x and z on the map round the
loop. Nothing may stand on the circuit, the rallycross track or the drift course, nor in what stands there already: it is left out, and told. What
stands across another track (`loop`) is there for a drift run alone (src/world/riga/bikswitch.js)."""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.dirname(HERE), os.path.join(os.path.dirname(HERE), 'rx')]
import numpy as np, shapely, shapely.affinity
from rxframe import F, RX
_s = importlib.util.spec_from_file_location('bikplan', f'{F.HERE}/plan.py'); P = importlib.util.module_from_spec(_s); _s.loader.exec_module(P)
r2, r3 = P.r2, P.r3
D = json.load(open(f'{F.ROOT}/src/world/riga/bikernieki-drift.json')); LANE = shapely.Polygon(D['lane']).buffer(0)
CIRC = json.load(open(f'{F.ROOT}/src/world/riga/bikernieki-plan.json')); RALLY = json.load(open(f'{F.ROOT}/src/world/riga/bikrx-plan.json'))
DEEP = {'dmwall': (4, 0, 0.2, 0.95), 'dmrow': (2, 0, 0.66, 0.65), 'pipefence': P.RUN['pipefence'], 'dmclothw': (5, 0, 0.1, 1.1), 'dmclotht': (5, 0, 0.1, 1.1), 'dmclothp': (5, 0, 0.1, 1.1), 'dmclothc': (5, 0, 0.1, 1.1)}
ROOM = {'dmball': [(-1.45, 1.45, -1.45, 1.45, 4)], 'dmcan': [(-1.3, 1.3, 0.05, 1.4, 3.5)], 'dmarch': [(-11, -9.4, -0.75, 0.75, 4), (9.4, 11, -0.75, 0.75, 4)], 'dmtruss': [(-1.1, 1.1, -0.05, 2.2, 5)], 'dmlounge': [(-0.3, 0.3, -0.3, 0.3, 2.4)],
        'dmtree': [(-0.2, 0.2, -0.15, 0.15, 2.7)], 'dmflag': [(-0.1, 0.1, -0.1, 0.1, 4)], 'rxtentw': [(u - 0.12, u + 0.12, v - 0.12, v + 0.12, 2) for u in (-1.5, 1.5) for v in (0, 3)] + [(-0.8, 0.8, 1.5, 2.1, 0.8)],
        'open4': P.ROOM['open4'], 'open2': P.ROOM['open2'], 'chequer': P.ROOM.get('chequer', []), 'rxlift': [(-1.35, 1.35, 0, 1.15, 5)]}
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


out, told, mine = {'runs': [], 'things': [], 'solids': [], 'moving': []}, [], []
def run(kind, side, line, where=None, set_=None, circuit=0.7, rx=0.5, lane=0.0, old=True):
    p = dense(line); o = outward(p, side); _, face, back, tall = DEEP[kind]; ok = free(p + o * 0.05, circuit, rx, lane) & free(p + o * back, circuit, rx, lane)
    if where is not None: ok &= where(p)
    if old:
        for i in np.nonzero(ok)[0]: ok[i] = not len(TREE.query(shapely.LineString([p[i] + o[i] * 0.04, p[i] + o[i] * max(back, 0.1)]), predicate='intersects'))
    if not ok.all(): told.append(f'{kind}: {(~ok).sum() * 0.5:.0f} of {len(p) * 0.5:.0f} m left out' + (f' [{set_}]' if set_ else ''))
    for a, b in spans(ok):
        if (b - a) * 0.5 < DEEP[kind][0] * 0.55: continue
        q = p[a:b + 1]; keep = q[np.unique(np.r_[0:len(q):3, len(q) - 1])]; out['runs'].append([kind, side, [r2(v) for v in keep.reshape(-1)], 1, 1] + ([set_] if set_ else []))
        B = P.boxes(q, max(0, face), max(0.1, back), tall, side); out['moving' if set_ else 'solids'] += B; mine.extend(map(box, B))
def thing(n, p, yaw, set_=None, circuit=0.7, rx=0.4, lane=0.3, push=None):
    """push: a way to move it, half a metre at a time, till it stands free"""
    p = np.array(p, float)
    for k in range(13 if push is not None else 1):
        B = place(n, p, yaw); G = [box(b) for b in B] or [shapely.Point(p).buffer(0.3)]; ring = np.vstack([np.array(g.exterior.coords) for g in G])
        why = 'on a track' if not free(ring, circuit, rx, lane).all() else 'in a wall' if any(len(TREE.query(g, predicate='intersects')) or any(g.intersects(m) for m in mine) for g in G) else ''
        if not why: break
        if push is not None: p = p + np.array(push) * 0.5
    if why: told.append(f'{n} at {p.round(1).tolist()}: {why}, left out'); return
    out['things'].append([n, r2(p[0]), r2(p[1]), r3(yaw), 0] + ([set_] if set_ else []))
    if n not in LIGHT: out['moving' if set_ else 'solids'] += B
    mine.extend(G if n not in LIGHT else [])
def beside(n, m, q, look='road', **k):
    """at m along the circuit, q right of its middle; look: the road, the cars that come, or degrees more"""
    p, d = at(m, q); s = np.sign(q) or 1; away = np.array([-d[1], d[0]]) * s; f = {'road': -away, 'cars': -d, 'half': (-away - d) / np.sqrt(2)}[look]; thing(n, p, yaw_to(f), push=away, **k)


# ---- the loop: its outer wall, whole where nobody else drives; the last of it, over the start straight, for a run alone; a fence of pipes behind it
L = np.array(D['loop']); PIT = [np.array([7893.6, -1548.2]), np.array([7902.2, -1530.7])]; u = PIT[1] - PIT[0]
west = lambda p: ((p - PIT[0]) @ np.array([-u[1], u[0]]) / np.hypot(*u)) > 0.45                     # (this side of the pit wall)
run('dmwall', 1, L, where=west, circuit=-99, old=False)
run('dmwall', 1, L, where=lambda p: ~west(p) & (p[:, 1] < -1500), set_='loop', circuit=-99, rx=-99, old=False)
off = lambda d: np.array(shapely.LineString(L).offset_curve(-d if False else d).simplify(0.05).coords)
def around(d):
    a, b = off(d), off(-d); c = L.mean(0); return a if np.hypot(*(a - c).T).mean() > np.hypot(*(b - c).T).mean() else b
def oriented(q): return q if np.hypot(*(q[0] - L[0])) < np.hypot(*(q[-1] - L[0])) else q[::-1]
run('pipefence', 1, oriented(around(0.9)), where=west)
banner = dense(oriented(around(7.0))); n = len(banner)
for i, c in enumerate('wtpcwtp'): run('dmcloth' + c, 1, banner[n * i // 7: n * (i + 1) // 7 + 1], where=lambda p: west(p) & (p[:, 1] < -1500))
# ---- the lawn inside: a low wall of tyres round it, as far as the track of old walls there leaves room
run('dmrow', 1, [[7863.0, -1547.6], [7867.5, -1547.9], [7872.5, -1549.3], [7880, -1552.9], [7887.5, -1556.0]], lane=0.15)
run('dmrow', -1, [[7873.5, -1543.6], [7880, -1543.4], [7887, -1543.5]], lane=0.15)
# ---- the far side of the start straight: a short row of tyres, where the loop lets the cars out
run('dmrow', 1, [[7899.6, -1577.6], [7902.4, -1571.2], [7904.9, -1566.0]], set_='loop', rx=-99, circuit=0.9)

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
# ---- round the loop: stands, the lawn to sit on, the cameras' tower
E, N_, S_, W_ = np.array([1., 0]), np.array([0, -1.]), np.array([0, 1.]), np.array([-1., 0])
thing('open4', [7877.0, -1512.2], yaw_to(N_), push=S_ * 0.5); thing('open4', [7836.6, -1564.5], yaw_to(np.array([0.97, -0.23])), push=W_)
for i, (x, z) in enumerate(((7841.5, -1610.5), (7837.2, -1606.0), (7842.0, -1601.6), (7837.0, -1597.0), (7842.3, -1592.6), (7837.6, -1588.0), (7832.6, -1601.5), (7832.4, -1592.0))): thing('dmlounge', [x, z], 0.9 * i)
thing('rxtentw', [7827.5, -1604.0], yaw_to(E), push=W_); thing('rxtentw', [7827.5, -1599.6], yaw_to(E), push=W_)
thing('dmtruss', [7912.0, -1562.0], yaw_to(np.array([-0.92, 0.38])), push=np.array([0.92, -0.38])); thing('dmtruss', [7853.0, -1517.0], yaw_to(np.array([0.5, -0.87])), push=np.array([-0.5, 0.87]))
for x, z in ((7845.6, -1556.0), (7843.9, -1566.0)): thing('dmconeo', [x, z], 0.3)
for i, (x, z) in enumerate(((7846.0, -1534.0), (7850.6, -1526.6), (7857.8, -1520.0), (7895.0, -1517.6))): v = np.array([x, z]) - L.mean(0); thing('dmflag', [x, z], yaw_to(-v / np.hypot(*v)), push=v / np.hypot(*v))
json.dump(out, open(f'{F.ROOT}/src/world/riga/bikdrift-plan.json', 'w'), separators=(',', ':'))
print('\n'.join(told)); print({k: len(v) for k, v in out.items()})
json.dump([[[60, 220, 60] if len(r) < 6 else [40, 40, 255], 2, np.array(r[2]).reshape(-1, 2).tolist()] for r in out['runs']] + [[[255, 60, 200] if s in out['solids'] else [0, 0, 255], 1, np.array(box(s).exterior.coords).tolist()] for s in out['solids'] + out['moving']] + [[[0, 255, 255], 3, [[t[1], t[2]], [t[1] - 1.2 * np.sin(t[3]), t[2] - 1.2 * np.cos(t[3])]]] for t in out['things']], open('/tmp/dp.json', 'w')) if os.path.isdir('/tmp') else None
