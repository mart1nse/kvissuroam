# the body: the fitted sheet with its shoulder's fold let in, the arches cut out, the shut lines, windows, lamps and grilles let in
import bpy, pickle, numpy as np
from mathutils.geometry import delaunay_2d_cdt
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator
from surf import Surf, NU, NV
from kit import *
from lines import *

S = Surf(pickle.load(open('c.pkl', 'rb')))
_s = np.sign((S.nrm([30.], [8.])[0])[0])                    # (which way is out)
def P0(uv): uv = np.atleast_2d(uv); return S.at(uv[:, 0], uv[:, 1])
def N0(uv): uv = np.atleast_2d(uv); return S.nrm(np.clip(uv[:, 0], 1e-3, NU - 1e-3), np.clip(uv[:, 1], 0, NV - 1e-3)) * _s
_g = [q.ravel() for q in np.meshgrid(np.linspace(0, NU, NU * 6 + 1), np.linspace(0, NV, NV * 6 + 1), indexing='ij')]; _T = cKDTree(S.at(*_g))
def near(X, it=8):
    """the sheet's nearest (u, v) to each point"""
    X = np.atleast_2d(np.asarray(X, float)); _, j = _T.query(X); u, v = _g[0][j].copy(), _g[1][j].copy()
    for _ in range(it):
        p = S.at(u, v); a = S.at(u, v, 1, 0); b = S.at(u, v, 0, 1); d = X - p; aa, bb, ab, da, db = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1), (d * a).sum(1), (d * b).sum(1); det = np.maximum(aa * bb - ab * ab, 1e-12)
        u = np.clip(u + np.clip((da * bb - db * ab) / det, -.3, .3), 0, NU); v = np.clip(v + np.clip((db * aa - da * ab) / det, -.3, .3), 0, NV)
    return np.stack([u, v], 1)
def fromside(yz):
    """the sheet's points that show at (y, z) from the side"""
    yz = np.atleast_2d(np.asarray(yz, float)); x = np.full(len(yz), .75); q = None
    for _ in range(30): q = near(np.c_[x, yz], 6); x = P0(q)[:, 0]
    return q
def shift(uv, D):
    """moved by 3D vectors D along the sheet"""
    a = S.at(uv[:, 0], uv[:, 1], 1, 0); b = S.at(uv[:, 0], uv[:, 1], 0, 1); aa, bb, ab, da, db = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1), (D * a).sum(1), (D * b).sum(1); det = np.maximum(aa * bb - ab * ab, 1e-12)
    return np.c_[np.clip(uv[:, 0] + (da * bb - db * ab) / det, 0, NU), np.clip(uv[:, 1] + (db * aa - da * ab) / det, 0, NV)]
def along(uv, closed=False):
    X = P0(uv); T = unit(np.roll(X, -1, 0) - np.roll(X, 1, 0)) if closed else unit(np.gradient(X, axis=0)); return X, T, np.cross(N0(uv), T)
def inside(poly, q):
    x, y = q[:, 0], q[:, 1]; r = np.zeros(len(q), bool); b = np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(poly, b):
        m = (y0 > y) != (y1 > y); r ^= m & (x < (x1 - x0) * (y - y0) / ((y1 - y0) if y1 != y0 else 1) + x0)
    return r
K = A([.09, .06])

# the fold along the shoulder: the side stands out above it and falls back under it, sharp at the line
_fy = PchipInterpolator([z for _, z in CREASE], [y for y, _ in CREASE])
def fold(X):
    z = np.clip(X[:, 2], CREASE[0][1], CREASE[-1][1]); d = X[:, 1] - _fy(z); k = np.interp(X[:, 2], [-1.02, -.35, 1.9, 2.0], [0, 1, 1, .6]) * (X[:, 0] > .6)
    up = .0055 * np.exp(-np.maximum(d, 0) / .05); low = -.0045 * np.exp(-np.maximum(-d, 0) / .035); t = np.clip(d / .005 + .5, 0, 1); return k * (low + (up - low) * t)
def P(uv): uv = np.atleast_2d(uv); X = P0(uv); return X + N0(uv) * fold(X)[:, None]
def Nrm(uv, e=.012):
    uv = np.atleast_2d(uv); lo, hi = A([0, 0]), A([NU, NV]); d = [P(np.clip(uv + q, lo, hi)) - P(np.clip(uv - q, lo, hi)) for q in (A([e, 0]), A([0, e]))]; n = np.cross(*d); n = np.where((n * n).sum(1, keepdims=True) > 1e-22, n, N0(uv)); n = unit(n); return n * np.sign((n * N0(uv)).sum(1, keepdims=True))

def curve(X, step, closed=False, ends=(None, None), side=False, smooth=True):
    X = np.asarray(X, float); l = np.linalg.norm(np.diff(np.r_[X, X[:1]] if closed else X, axis=0), axis=1).sum(); n = max(4, int(round(l / step))); X = spline(X, n, closed) if smooth else line(np.r_[X, X[:1]] if closed else X, step)[:-1 if closed else None]; uv = fromside(X) if side else near(X)
    for i, e in zip((0, -1), ends):
        if e: uv[i, e[0]] = e[1]
    return uv
def corners(X, closed=True, k=.35, step=.03, side=False):
    """a drawn outline with its corners a little eased: straight between its points, each corner cut by a small arc"""
    X = np.asarray(X, float); out = []; n = len(X)
    for i in range(n):
        a, b, c = X[i - 1], X[i], X[(i + 1) % n]; r = min(.012, k * min(np.linalg.norm(a - b), np.linalg.norm(c - b))); p, q = b + unit(a - b) * r, b + unit(c - b) * r; bend = unit(b - a) @ unit(c - b)
        out += [b] if bend > .94 else [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in (0, .5, 1)]
    out = line(np.r_[out, out[:1]], step)[:-1]; return fromside(out) if side else near(out)
def arch(which, n=30):
    zc, hw, yb, ht, k = ARCH[which]; t = np.linspace(0, np.pi, n); c, s = np.cos(t), np.sin(t); y = yb + ht * np.abs(s) ** (2 / k); z = zc + hw * np.sign(c) * np.abs(c) ** (2 / k)
    foot = lambda d: A([[.19 + (yb - .19) * q, zc + d * (hw + .012 * (1 - q) ** 2)] for q in (0, .5)]); yz = np.r_[foot(1), np.c_[y, z], foot(-1)[::-1]]; uv = fromside(yz); uv[0, 1] = uv[-1, 1] = 0; return uv
def flapring(g=0., n=20):
    y, z, h, l = FLAP; t = np.arange(n) * 2 * np.pi / n; f = lambda q: np.sign(q) * np.abs(q) ** .55; return fromside(np.c_[y + (h + g) * f(np.sin(t)), z + (l + g) * f(np.cos(t))])

W1, W2 = .0030, .011
ART = {'lamp': 4, 'tail': 5, 'kidney': 6, 'sidein': 7, 'midin': 8}
def half():
    mid0, mid1 = (0, 0), (0, NU)
    open_ = [curve(BONNET, .05, ends=(mid0, None)), curve(BONNET2, .05, ends=(None, mid0)), curve(DOOR_F, .05, side=True), curve(GAP_B, .06, side=True), curve(DOOR_R, .05, side=True), curve(SILL, .075, side=True), curve(BUMP_F, .04), curve(BUMP_R, .045, side=True),
             curve(GATE, .05), curve(GATE2, .045, ends=(None, mid1)), curve(GLASS_LOW, .05, ends=(None, mid1))]
    closed = [flapring()]
    pts, tags, edges = [], [], []; bound = {'u0': [], 'u1': [], 'v0': [], 'v1': []}; strips, bend = [], {}
    def poly(uv, close=False):
        i0 = len(pts); pts.extend(uv); m = len(uv); edges.extend((i0 + i, i0 + (i + 1) % m) for i in range(m if close else m - 1)); return i0
    def ends(uv):
        for q in (uv[0], uv[-1]):
            if q[0] < 1e-9: bound['u0'].append(q[1])
            elif q[0] > NU - 1e-9: bound['u1'].append(q[1])
            elif q[1] < 1e-9: bound['v0'].append(q[0])
            elif q[1] > NV - 1e-9: bound['v1'].append(q[0])
    for uv, cl in [(q, False) for q in open_] + [(q, True) for q in closed]:
        X, T, B = along(uv, cl); side = []
        for w in (-W2, -W1, W1, W2):
            if abs(w) == W2 and cl: side.append(None); continue
            o = shift(uv, B * w)
            if not cl:
                for i in (0, -1):
                    for c, hi in ((0, NU), (1, NV)):
                        for e in (0, hi):
                            if abs(uv[i, c] - e) < 1e-9: o[i, c] = e
                ends(o)
            i0 = poly(o, cl); side.append(o)
            if abs(w) == W1 and not cl:                 # (a closed line has no row beyond it to end the bend)
                for i in range(len(o)): bend[i0 + i] = -np.sign(w) * B[i]
        strips.append((side[1], side[2], cl))
    # the fold's own rows of points
    cz = np.linspace(-1.0, 1.96, 38)
    for d in (.0030, -.0030, .05, -.035): poly(fromside(np.c_[_fy(cz) + d, cz]))
    cut = [arch('front'), arch('rear')]
    for a in cut: ends(a); poly(a)
    areas = []                                              # (outline in (u, v), kind), later ones over earlier ones
    def area(uv, kind, close=True): poly(uv, close); areas.append((uv, kind))
    def upto(uv, *c): ends(uv); poly(uv); return np.r_[uv, A(c, float)]
    lip = curve(LIP, .06, ends=(mid0, None)); dif = curve(DIFF, .06, ends=(mid1, None)); dif[-1, 1] = 0; low = P0(cut[0][-1:])
    lip = np.r_[lip, cut[0][[int(np.argmin(np.abs(P0(cut[0])[:, 1] - .235) + 9 * (P0(cut[0])[:, 2] > -1.4)))]]]
    e = cut[0][0 if P0(cut[0][:1])[0, 2] < -1.4 else -1]
    areas.append((upto(lip, e, (0, 0)), 2)); areas.append((upto(dif, (NU, 0)), 2))
    bon = curve(BONNET2, .05, ends=(None, mid0)); scr = corners(SCREEN[1:-1]); sc = near(A(SCREEN)); sc[0, 0] = sc[-1, 0] = 0; ends(sc); poly(sc); areas.append((sc, 3)); i = int(np.argmin(np.linalg.norm(P0(bon) - A([.69, .967, -.752]), axis=1)))
    j = int(np.argmin(np.linalg.norm(P0(sc) - A([.678, 1.025, -.605]), axis=1))); cowl = np.r_[bon[i:], sc[:j + 1]]; areas.append((cowl, 2)); poly(A([sc[j], bon[i]]))
    dlo = corners(DLO, side=True, step=.05); area(dlo, 2)
    for p in PANES: area(corners(p, side=True, step=.055), 3)
    rg = near(A(REAR_GLASS)); rg[0, 0] = rg[-1, 0] = NU; ends(rg); poly(rg); areas.append((rg, 3))
    lamp = corners(LAMP, step=.03); area(lamp, ART['lamp']); tail = corners(TAIL, step=.035); area(tail, ART['tail']); area(corners(KIDNEY, step=.03), ART['kidney']); area(corners(BRIDGE, step=.04), 12); area(corners(SIDE_IN, step=.04), ART['sidein'])
    mi = near(A([q for q in MID_IN if q[0] >= 0])); mi[A([q[0] for q in MID_IN if q[0] >= 0]) == 0, 0] = 0; o = A([q for q in MID_IN if q[0] >= 0]); ends(mi); poly(mi); areas.append((mi, ART['midin']))
    area(corners(REFLECTOR, step=.05), 10)
    for z, y in ((.155, .838), (1.12, .88)): t = np.arange(14) * 2 * np.pi / 14; area(fromside(np.c_[y + .040 * np.sin(t), z + .074 * np.cos(t)]), 11)
    # the sheet's own points, away from the lines
    L = cKDTree(P0(A(pts))); gu, gv = np.linspace(0, NU, 55), np.linspace(0, NV, 27); q = A([(u, v) for u in gu[1:-1] for v in gv[1:-1]]); X = P0(q); d, _ = L.query(X); q, X = q[d > .042], X[d > .042]; keep = np.ones(len(q), bool); t = cKDTree(X)
    for i in range(len(q)):                                 # (thinned where the grid lies close)
        if keep[i]:
            for j in t.query_ball_point(X[i], .072):
                if j > i: keep[j] = False
    pts.extend(q[keep])
    for k, g, hi in (('u0', gv, 0), ('u1', gv, NU), ('v0', gu, 0), ('v1', gu, NV)):
        e = np.unique(np.round(bound[k], 9)); w = [x for x in g if x in (0, g[-1]) or not len(e) or np.abs(e - x).min() > .35 * (g[1] - g[0])]; s = np.sort(np.r_[w, e]); poly([(hi, x) if k[0] == 'u' else (x, hi) for x in s])
    q = A(pts) * K; vo, _, fo, ov, *_ = delaunay_2d_cdt([tuple(x) for x in q], edges, [], 0, 1e-7); uv = A([tuple(x) for x in vo]) / K; F = A([list(f) for f in fo]); C = (uv[F].mean(1)) * K
    V = P(uv); N = Nrm(uv); Nb = N.copy()
    for i, o in enumerate(ov):
        for k in o:
            if k in bend: Nb[i] = unit(N[i] + .75 * bend[k])
    ax = np.abs(V[:, 0]); back = np.interp(ax, [0, .232, .399, .50, .559], [2.016, 2.006, 1.972, 1.915, 1.842]) - V[:, 2]; m = (back > -.03) & (back < np.interp(ax, [0, .3, .45, .53], [.19, .18, .14, .03])) & (V[:, 1] > 1.27) & (ax < .53); V[m] -= N[m] * .008      # (out of the way of the lip over the rear window: parts.py)
    V[uv[:, 0] < 1e-6, 0] = 0; V[uv[:, 0] > NU - 1e-6, 0] = 0; V[uv[:, 1] > NV - 1e-6, 0] = 0
    f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-9; flip = (f * N[F[:, 0]]).sum(1) < 0; F[flip] = F[flip][:, ::-1]
    kind = np.zeros(len(F), int)
    for a, k in areas: kind[inside(a * K, C)] = k
    for a, b, cl in strips:
        m = (inside(a * K, C) ^ inside(b * K, C)) if cl else inside(np.r_[a, b[::-1]] * K, C); kind[m & np.isin(kind, (0, 2))] = 13 if cl else 1
    for a in cut: kind[inside(a * K, C)] = 9
    pick = lambda k: F[ok & (kind == k)]
    out = [Piece('paint', V, pick(0), Nb), Piece('pal:line', V, pick(1), N), Piece('pal:gloss', V, pick(2), N), Piece('glass', V, pick(3), N), Piece('pal:reflector', V, pick(10), N), Piece('pal:well', V, pick(11), N), Piece('pal:chrome', V, pick(12), N), Piece('flap', V, pick(13), N)]
    out += [Piece('art:' + n, V, pick(k), N) for n, k in ART.items()]
    # the arches' turned-in edges and the wells behind them
    for name, a in zip(('front', 'rear'), cut):
        X = P(a); n = Nrm(a); T = unit(np.gradient(X, axis=0)); inn = unit(np.cross(T, n)); zc = ARCH[name][0]; mid = A([0, .3, zc])
        if ((mid - X) * inn).sum(1).mean() < 0: inn = -inn
        inn[:, 0] = 0; G = np.stack([X, X + inn * .004 - n * .002, X + inn * .008 - n * .010, X + inn * .008 - A([.045, 0, 0])], 1); out.append(orient2(grid('paint', G, 60), inn, X))
        tub = np.stack([X + inn * .006 - A([.03, 0, 0]), X - inn * .014 - A([.06, 0, 0]), np.c_[np.full(len(X), .52), (X - inn * .014)[:, 1:]]], 1); c = tub[:, 2]; out += [orient2(join('pal:well', [q], 30), inn, X) for q in (sheet(tub), fan(c))]
    for g in GAPS:                                          # (the doors' ends between the panes: a dark groove on the black)
        uv = fromside(line(A(g), .1)); X, T, B = along(uv); n = Nrm(uv); out.append(orient(Piece('pal:line', *sheet(np.stack([X + B * w + n * .002 for w in (-.003, .003)], 1)), np.repeat(n, 2, 0))))
    return [p for p in out if len(p.F)]
def orient(p):
    """triangles turned the way their normals look"""
    f = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]]); m = (f * p.N[p.F].mean(1)).sum(1) < 0; p.F[m] = p.F[m][:, ::-1]; return p
def orient2(p, inn, X):
    """the arch's lip looks outwards and into the arch"""
    c = X.mean(0); f = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]]); m = p.V[p.F].mean(1); w = np.c_[np.full(len(m), .3), (c - m)[:, 1:]]
    if ((f * w).sum(1)).sum() < 0: p.F = p.F[:, ::-1]; p.N = -p.N
    return p
def body():
    r = half(); f = [p for p in r if p.mat == 'flap'][0]; r = [p for p in r if p is not f]; l = f.mirrored(); del l.src; f.mat, l.mat = 'pal:line', 'paint'      # (the fuel flap is on the right wing alone)
    return r + [p.mirrored() for p in r] + [f, l]
if __name__ == '__main__':
    import time; t = time.time(); b = body(); print('body', sum(len(p.F) for p in b), {m: sum(len(p.F) for p in b if p.mat == m) for m in {p.mat for p in b}}, round(time.time() - t, 1), 's'); pickle.dump(b, open('body.pkl', 'wb'))
