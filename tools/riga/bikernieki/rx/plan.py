"""Everything of the rallycross track that the game sets down, as one list: src/world/riga/bikrx-plan.json out of survey.py (Martin, 27 Dec 2026:
"build everythign with high detail in blender").

    python tools/riga/bikernieki/rx/plan.py          (numpy, shapely; after rx/course.py, rx/ground.py, rxwalls.py, rxthings.py and ../plan.py)

Runs and lines are in metres on the map (x, z), not along a lap, so the circuit's own modules lay them (biksides.js). Nothing of it may stand on
either track's tarmac: a run is cut where it would, a thing left out, and both are told. Run it again after a change to any of those."""
import json



import numpy as np
import shapely
import shapely.affinity
from rxframe import F, RX
import importlib.util

_s = importlib.util.spec_from_file_location('bikplan', f'{F.HERE}/plan.py')      # (tools/riga/bikernieki/plan.py: its boxes, its kinds of run)
P = importlib.util.module_from_spec(_s)
_s.loader.exec_module(P)
import survey as S

CLOTHS = ('pink', 'yellow', 'blue', 'violet', 'white', 'teal', 'coral', 'night')
# a run as a car meets it: metres a bay, face and back behind its line, how high
P.RUN |= {f'rx{c}': (5, 0, 0.62, 0.97) for c in CLOTHS} | {'rxblocks': (2.5, 0, 0.5, 0.78), 'rxbluewall': (4, 0, 0.2, 0.95), 'rxboard1': (5, 0, 0.4, 2.2), 'rxboard2': (5, 0, 0.4, 2.2),
          'rxscreen': (4, -0.05, 0.1, 3), 'rxwater1': (2, 0, 0.5, 0.84), 'rxwater2': (2, 0, 0.5, 0.84), 'rxbank': (5, 0, 1.2, 0.7), 'rxrail': (3, 0, 0.12, 1.0)}
# (what gives: how far, m; the firm box stands behind that. The same rooms as src/world/riga/bikbays.js)
GIVE = {f'rx{c}': 0.42 for c in CLOTHS} | {'belttyres': 0.42, 'rxbank': 0.28}
def behind(q, k, back, side):
    """what stands firm behind a run that gives: a box behind each of its bays, on the very chords the game lays them on (baysOf in bikbays.js)"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = max(1, int(np.floor(d[-1] / 5 + 0.5)))
    t = np.linspace(0, d[-1], n + 1)
    e = np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]
    face, out = GIVE[k] + 0.04, []
    way = np.unwrap(np.arctan2(*np.diff(e, axis=0).T[::-1]))
    for i in range(n):
        a, b = e[i], e[i + 1]
        l = np.hypot(*(b - a))
        u = (b - a) / l
        # (inside a bend the boxes would reach past each other's faces)
        cut = [max(0.0, side * np.tan((way[j + 1] - way[j]) / 2)) * face if 0 <= j < n - 1 else 0.0 for j in (i - 1, i)]
        a, b = a + u * cut[0], b - u * cut[1]
        o = np.array([-u[1], u[0]]) * side
        c = (a + b) / 2 + o * (face + back) / 2
        out.append([P.r2(c[0]), P.r2(c[1]), P.r3(np.arctan2(o[0], o[1])), P.r2(np.hypot(*(b - a)) / 2), P.r2((back - face) / 2), P.RUN[k][3]])
    return out


ROOM = {'rxarm': [(-0.55, 0.55, -0.55, 0.55, 5)], 'rxtent': [(u - 0.12, u + 0.12, v - 0.12, v + 0.12, 2) for u in (-1.5, 1.5) for v in (0, 3)] + [(-0.8, 0.8, 1.5, 2.1, 0.8)], 'rxcage': [(-0.8, 0.8, 0, 1.2, 2.2)], 'rxhut': [(-1.5, 1.5, 0, 2.2, 2.6)],
        'rxwire': [(-0.2, 0.2, -0.2, 0.2, 7)], 'rxjump': [(-0.85, 0.85, -0.05, 0.1, 1.75)], 'rxfinish': [(-1.7, 1.7, -0.05, 0.1, 1.96)], 'rxsplit': [(-0.6, 0.6, 0, 1.2, 1.2)], 'rxwrap': [(-0.6, 0.6, 0.05, 1.27, 1.1)], 'rxjet': [(-0.42, 0.85, 0, 0.7, 0.5)],
        'rxlift': [(-1.35, 1.35, 0, 1.15, 5)], 'rxbig': [(-2.5, 2.5, 0, 1.9, 4.2)], 'rxflag1': [(-0.1, 0.1, -0.1, 0.1, 4)], 'rxflag2': [(-0.1, 0.1, -0.1, 0.1, 4)], 'rxlight': [(-0.3, 0.3, -0.1, 0.3, 2.5)]}
ROOM['rxtentw'] = ROOM['rxtent']
r1, r2, r3 = P.r1, P.r2, P.r3
sgn = lambda s: 1 if s == 'R' else -1
half = lambda m: np.interp(np.mod(m, RX.LEN), np.arange(RX.N + 1) * RX.STEP, np.r_[RX.W, RX.W[:1]]) / 2


def line(side, flat, step=0.5):
    """[m, d ...] as places on the map every half metre."""
    a = np.array(flat, float).reshape(-1, 2)
    d = P.dense(a, step)
    return RX.at(d[:, 0] % RX.LEN, sgn(side) * (half(d[:, 0]) + d[:, 1])), d[:, 0]


def clear(p, circuit=0.65, own=0.3):
    return (F.of(p[:, 0], p[:, 1], 30.0)[2] >= circuit) & (RX.of(p[:, 0], p[:, 1], 30.0)[2] >= own)


def outward(p, s):
    t = np.gradient(p, axis=0)
    t /= np.hypot(*t.T)[:, None]
    return np.c_[-t[:, 1], t[:, 0]] * s


def main():
    C = json.load(open(f'{F.ROOT}/src/world/riga/bikernieki-plan.json'))
    old = [shapely.affinity.translate(shapely.affinity.rotate(shapely.box(-hx, -hz, hx, hz), -yaw, (0, 0), use_radians=True), x, z) for x, z, yaw, hx, hz, tall in C['solids'] if 7480 < x < 8200 and z > -1900]
    tree = shapely.STRtree(old)
    told, out = [], {'kerbs': [], 'runs': [], 'things': [], 'lines': [], 'solids': [], 'pale': S.PALE, 'areas': {'paved': [], 'gravel': [], 'sand': [], 'earth': [], 'dust': [], 'mown': [], 'leaves': []}}
    for side, m0, m1, begins, wide, top, block, look, level in S.KERBS:
        out['kerbs'].append([sgn(side), m0, m1, begins, wide, top, block, look, level])
    firm = []
    for k, side, flat in S.RUNS:
        p, m = line(side, flat)
        s = sgn(side)
        face, back = P.RUN[k][1], P.RUN[k][2]
        o = outward(p, s)
        ok = clear(p + o * max(0, face)) & clear(p + o * back)
        for i in np.nonzero(ok)[0]:                              # (nor in a wall that stands there already)
            if len(tree.query(shapely.LineString([p[i] + o[i] * (face + 0.05), p[i] + o[i] * back]), predicate='intersects')):
                ok[i] = False
        if not ok.all():
            told.append(f'{k} {side} m {m[0]:.0f}-{m[-1]:.0f}: {(~ok).sum() * 0.5:.0f} m left out, at m ' + ', '.join(f'{m[a]:.0f}-{m[b]:.0f}' for a, b in spans(~ok)))
        for a, b in spans(ok):
            if (b - a) * 0.5 < (P.RUN[k][0] * 0.55 if P.RUN[k][0] > 1 else 1.0):
                continue
            q = p[a:b + 1]
            keep = q[np.unique(np.r_[0:len(q):3, len(q) - 1])]
            out['runs'].append([k, s, [r2(v) for v in keep.reshape(-1)], 1, 1])
            if not P.FREE.match(k):
                firm += behind(np.array(out['runs'][-1][2]).reshape(-1, 2), k, back, s) if k in GIVE else P.boxes(q, face, back, P.RUN[k][3], s)
    turn = {'on': lambda s: 180, 'road': lambda s: -90 * s, 'away': lambda s: 90 * s, 'along': lambda s: 0}
    for n, m, side, d, look in S.THINGS:
        s = sgn(side)
        p = RX.at(m % RX.LEN, s * (half(m) + d))
        i = int(round(m / RX.STEP)) % RX.N
        t, a = RX.T[i], np.radians(turn[look](s) if isinstance(look, str) else look)
        f = np.array([t[0] * np.cos(a) - t[1] * np.sin(a), t[0] * np.sin(a) + t[1] * np.cos(a)])
        yaw = float(np.arctan2(-f[0], -f[1]))
        c, e = np.cos(yaw), np.sin(yaw)
        B = [(p[0] + u * c + v * e, p[1] - u * e + v * c, max(0.05, (u1 - u0) / 2), max(0.05, (v1 - v0) / 2), tall) for u0, u1, v0, v1, tall in ROOM.get(n, []) for u, v in [((u0 + u1) / 2, (v0 + v1) / 2)]]
        corners = np.array([[x + a_ * hx * c + b_ * hz * e, z - a_ * hx * e + b_ * hz * c] for x, z, hx, hz, _ in B for a_ in (-1, 0, 1) for b_ in (-1, 0, 1)] or [p])
        if not clear(corners, 0.6, 0.3 if B else 0.05).all():
            told.append(f'{n} {side} m {m}: on the tarmac (circuit {F.of(corners[:, 0], corners[:, 1], 30.0)[2].min():.1f}, own {RX.of(corners[:, 0], corners[:, 1], 30.0)[2].min():.1f}), left out')
            continue
        if B and len(tree.query(shapely.MultiPoint(corners).convex_hull, predicate='intersects')):
            told.append(f'{n} {side} m {m}: in a wall that stands there, left out')
            continue
        out['things'].append([n, r2(p[0]), r2(p[1]), r3(yaw), 0])
        firm += [[r2(x), r2(z), r3(yaw), r2(hx), r2(hz), tall] for x, z, hx, hz, tall in B]
    out['solids'] = [[*map(float, b)] for b in firm]
    # ---- lines: along both borders where the track lies alone, not over the circuit or its paved ground,
    # nor at the shared corner (m 40 to 252), whose own paint is ../drift/plan.py's
    paved = shapely.union_all([shapely.Polygon(a).buffer(0) for a in C['areas']['paved']])
    for side in 'LR':
        m = np.arange(0, RX.LEN + 0.1, 2.0)
        p = RX.at(m % RX.LEN, sgn(side) * (half(m) - 0.06))
        on = (F.of(p[:, 0], p[:, 1], 30.0)[2] > 0.4) & ~shapely.contains_xy(paved.buffer(0.3), p[:, 0], p[:, 1])
        on &= (m < 40) | (m > 252)
        for a, b in spans(on):
            if b - a > 2:
                out['lines'].append(['white', 0.12, [r2(v) for v in p[a:b + 1].reshape(-1)]])
    for look, wide, side, flat in S.LINES:
        p, _ = line(side, flat, 2.0)
        out['lines'].append([look, wide, [r2(v) for v in p.reshape(-1)]])
    for m, q in S.GRID:                                          # (a box's head and its two short sides)
        a = RX.at(np.array([m - 0.9, m, m, m - 0.9]) % RX.LEN, np.array([q - 1.15, q - 1.15, q + 1.15, q + 1.15]))
        out['lines'].append(['white', 0.12, [r2(v) for v in a.reshape(-1)]])
    for side, a, b, wide in S.STREWN:                            # (what the wheels threw out: earth along the pale part)
        o, m = line(side, [a, wide, b, wide], 3.0)
        i, _ = line(side, [a, 0.0, b, 0.0], 3.0)
        ring = shapely.Polygon(np.r_[i, o[::-1]]).buffer(0).difference(shapely.union_all([shapely.Polygon(r).buffer(0) for r in ()]))
        for g in getattr(ring, 'geoms', [ring]):
            if g.area > 4:
                out['areas']['dust'].append([[r2(x), r2(z)] for x, z in g.simplify(0.1).exterior.coords[:-1]])
    f = f'{F.ROOT}/src/world/riga/bikrx-plan.json'
    json.dump(out, open(f, 'w'), separators=(',', ':'))
    print('\n'.join(told))
    print({k: len(v) for k, v in out.items() if isinstance(v, list)}, {k: len(v) for k, v in out['areas'].items() if v})


def spans(on):
    on = np.r_[False, on, False].astype(int)
    d = np.diff(on)
    return list(zip(np.nonzero(d == 1)[0], np.nonzero(d == -1)[0] - 1))


if __name__ == '__main__':
    main()
