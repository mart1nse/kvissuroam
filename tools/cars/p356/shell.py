# the body: the fitted surface, with the arches, lamps and slots cut out and the shut lines let in
import bpy, pickle, numpy as np
from mathutils.geometry import delaunay_2d_cdt
from scipy.spatial import cKDTree
from surf import Surf, NU, NV
from kit import *

S = Surf(pickle.load(open('c.pkl', 'rb'))); KU, KV = .1, .045
_s = np.sign((S.nrm([20.], [10.])[0])[0])                    # (which way is out)
def P(uv): uv = np.atleast_2d(uv); return S.at(uv[:, 0], uv[:, 1])
def Nrm(uv): uv = np.atleast_2d(uv); return S.nrm(np.clip(uv[:, 0], 1e-3, NU - 1e-3), uv[:, 1]) * _s
_g = [q.ravel() for q in np.meshgrid(np.linspace(0, NU, NU * 6 + 1), np.linspace(0, NV, NV * 6 + 1), indexing='ij')]; _T = cKDTree(S.at(*_g))
def near(X, it=8):
    """the surface's nearest (u, v) to each point"""
    X = np.atleast_2d(np.asarray(X, float)); _, j = _T.query(X); u, v = _g[0][j].copy(), _g[1][j].copy()
    for _ in range(it):
        p = S.at(u, v); a = S.at(u, v, 1, 0); b = S.at(u, v, 0, 1); d = X - p; aa, bb, ab, da, db = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1), (d * a).sum(1), (d * b).sum(1); det = np.maximum(aa * bb - ab * ab, 1e-12)
        u = np.clip(u + np.clip((da * bb - db * ab) / det, -.3, .3), 0, NU); v = np.clip(v + np.clip((db * aa - da * ab) / det, -.3, .3), 0, NV)
    return np.stack([u, v], 1)
def fromside(yz):
    """the surface's points that show at (y, z) from the side"""
    yz = np.atleast_2d(np.asarray(yz, float)); x = np.full(len(yz), .8); q = None
    for _ in range(25): q = near(np.c_[x, yz], 6); x = P(q)[:, 0]
    return q
def shift(uv, D):
    """moved by 3D vectors D along the surface"""
    a = S.at(uv[:, 0], uv[:, 1], 1, 0); b = S.at(uv[:, 0], uv[:, 1], 0, 1); aa, bb, ab, da, db = (a * a).sum(1), (b * b).sum(1), (a * b).sum(1), (D * a).sum(1), (D * b).sum(1); det = np.maximum(aa * bb - ab * ab, 1e-12)
    return np.c_[np.clip(uv[:, 0] + (da * bb - db * ab) / det, 0, NU), np.clip(uv[:, 1] + (db * aa - da * ab) / det, 0, NV)]
def along(uv, closed=False):
    X = P(uv); T = unit(np.roll(X, -1, 0) - np.roll(X, 1, 0)) if closed else unit(np.gradient(X, axis=0)); return X, T, np.cross(Nrm(uv), T)
def inside(poly, q):
    x, y = q[:, 0], q[:, 1]; r = np.zeros(len(q), bool); a = poly; b = np.roll(poly, -1, 0)
    for (x0, y0), (x1, y1) in zip(a, b):
        m = (y0 > y) != (y1 > y); r ^= m & (x < (x1 - x0) * (y - y0) / ((y1 - y0) if y1 != y0 else 1) + x0)
    return r
K = A([KU, KV])

# ---- the lines, read off the photographs (x >= 0; both sides' readings brought together)
def curve(X, step, closed=False, ends=(None, None)):
    X = np.asarray(X, float); l = np.linalg.norm(np.diff(np.r_[X, X[:1]] if closed else X, axis=0), axis=1).sum(); uv = near(spline(X, max(4, int(round(l / step))), closed))
    for i, e in zip((0, -1), ends):
        if e: uv[i, e[0]] = e[1]
    return uv
BONNET = [(0, .873, -.655), (.18, .866, -.66), (.36, .853, -.645), (.47, .843, -.622), (.525, .838, -.612), (.546, .834, -.635), (.541, .828, -.69), (.52, .808, -.85), (.48, .78, -1.05), (.436, .738, -1.285), (.407, .703, -1.45), (.386, .652, -1.55), (.357, .592, -1.61), (.32, .551, -1.645),
          (.27, .524, -1.669), (.19, .511, -1.684), (.10, .507, -1.690), (0, .506, -1.694)]
LID = [(0, .897, 1.283), (.135, .892, 1.276), (.26, .872, 1.266), (.376, .838, 1.254), (.43, .81, 1.263), (.451, .778, 1.31), (.45, .745, 1.40), (.43, .71, 1.51), (.407, .684, 1.60), (.37, .669, 1.66), (.31, .674, 1.685), (.185, .70, 1.716), (0, .712, 1.727)]
DOOR = [(.664, .853, -.175), (.678, .846, -.26), (.70, .834, -.35), (.722, .815, -.41), (.746, .775, -.458), (.774, .722, -.491), (.804, .639, -.512), (.823, .567, -.52), (.828, .44, -.521), (.826, .33, -.521), (.82, .298, -.514), (.815, .287, -.49), (.81, .285, -.40), (.808, .285, -.03), (.79, .286, .40), (.787, .287, .52),
        (.79, .298, .55), (.80, .33, .561), (.814, .4, .565), (.80, .52, .568), (.787, .601, .569), (.73, .709, .563), (.689, .781, .545), (.660, .827, .53)]
FLAP = [(.687, .827, -.705), (.624, .834, -.688), (.573, .824, -.729), (.561, .816, -.80), (.592, .82, -.838), (.645, .824, -.845), (.699, .815, -.835), (.712, .816, -.77)]
ARCH = dict(front=(-1.055, .375, .25, .362, 2.15), rear=(1.075, .375, .22, .29, 2.3))     # middle z, half width, foot y, height, squareness
def arch(which, n=24):
    zc, hw, yb, ht, k = ARCH[which]; t = np.linspace(0, np.pi, n); c, s = np.cos(t), np.sin(t); y = yb + ht * np.abs(s) ** (2 / k); z = zc + hw * np.sign(c) * np.abs(c) ** (2 / k)
    foot = lambda d: A([[.20 + (yb - .20) * q, zc + d * (hw + .012 * (1 - q) ** 2)] for q in (0, .4, .75)]); yz = np.r_[foot(1), np.c_[y, z], foot(-1)[::-1]]; uv = fromside(yz); uv[0, 1] = uv[-1, 1] = 0; return uv
LAMP = A([.630, .660, -1.572]); LAX = unit(A([0, .5, -.866]))
def lampring(r, n=20): t = np.arange(n) * 2 * np.pi / n; return near(LAMP + r * (np.outer(np.cos(t), [1, 0, 0]) + np.outer(np.sin(t), [0, .866, .5])))
def rounded(c, r, seg=3):
    """corners of a flat shape rounded: c in any two numbers"""
    c = np.asarray(c, float); out = []; n = len(c)
    for i in range(n):
        a, b, d = c[i - 1], c[i], c[(i + 1) % n]; p, q = b + unit(a - b) * r, b + unit(d - b) * r
        out += [(1 - t) ** 2 * p + 2 * t * (1 - t) * b + t * t * q for t in np.linspace(0, 1, seg + 1)]
    return A(out)
def dense(c, step): c = np.r_[c, c[:1]]; return line(c, step)[:-1]
HORN = [(.432, .447), (.598, .447), (.602, .497), (.436, .497)]; SKIRT = [(.35, .258), (.555, .262), (.572, .309), (.365, .307)]
GRILLE = [(.018, .890, 1.356), (.232, .868, 1.312), (.231, .727, 1.655), (.018, .752, 1.678)]
def fromfront(xy, z0):
    xy = np.asarray(xy, float); z = np.full(len(xy), z0); q = None
    for _ in range(12): q = near(np.c_[xy, z], 6); z = P(q)[:, 2]
    return q
def slot(c, r, z0): return fromfront(dense(rounded(c, r), .03), z0)
def grille(g=0.):
    c = A(GRILLE); m = c.mean(0); c = c + unit(c - m) * g; e = [a + (b - a) * t for a, b in zip(c, np.roll(c, -1, 0)) for t in (0.,)]; return near(dense(rounded(e, .03), .035))

W1, W2 = .0026, .010
def half(flap):
    open_ = [curve(BONNET, .045, ends=((0, 0), (0, 0))), curve(LID, .045, ends=((0, NU), (0, NU))), curve(DOOR, .044, ends=((1, NV), (1, NV)))]; closed = [curve(FLAP, .03, True)] if flap else []
    pts, tags, edges = [], [], []; bound = {'u0': [], 'u1': [], 'v0': [], 'v1': []}; strips, bend = [], {}
    def poly(uv, close=False, tag=None):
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
            o = shift(uv, B * w)
            if not cl:
                for i in (0, -1):
                    for c, hi in ((0, NU), (1, NV)):
                        for e in (0, hi):
                            if abs(uv[i, c] - e) < 1e-9: o[i, c] = e
                ends(o)
            i0 = poly(o, cl); side.append(o)
            if abs(w) == W1:
                for i in range(len(o)): bend[i0 + i] = -np.sign(w) * B[i]
        strips.append((side[1], side[2], cl))
    cut = [arch('front'), arch('rear')]
    for a in cut: ends(a); poly(a)
    lamp = lampring(.104); poly(lamp, True); poly(lampring(.128), True)
    dark = [slot(HORN, .015, -1.64), slot(SKIRT, .02, -1.63), grille()]
    for d in dark: poly(d, True)
    # the sheet's own points, away from the lines
    L = cKDTree(P(A(pts))); gu, gv = np.linspace(0, NU, 53), np.linspace(0, NV, 13); q = A([(u, v) for u in gu[1:-1] for v in gv[1:-1]]); d, _ = L.query(P(q)); pts.extend(q[d > .034])
    for k, g, hi in (('u0', gv, 0), ('u1', gv, NU), ('v0', gu, 0), ('v1', gu, NV)):
        e = np.unique(np.round(bound[k], 9)); w = [x for x in g if x in (0, g[-1]) or not len(e) or np.abs(e - x).min() > .35 * (g[1] - g[0])]; s = np.sort(np.r_[w, e]); poly([(hi, x) if k[0] == 'u' else (x, hi) for x in s])
    q = A(pts) * K; vo, _, fo, ov, *_ = delaunay_2d_cdt([tuple(x) for x in q], edges, [], 0, 1e-7); uv = A([tuple(x) for x in vo]) / K; F = A([list(f) for f in fo]); C = (uv[F].mean(1)) * K
    B = np.full(len(uv), -1); V = P(uv); N = Nrm(uv); Nb = N.copy()
    for i, o in enumerate(ov):
        for k in o:
            if k in bend: Nb[i] = unit(N[i] + .75 * bend[k])
    V[uv[:, 0] < 1e-6, 0] = 0; V[uv[:, 0] > NU - 1e-6, 0] = 0
    f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); ok = np.linalg.norm(f, axis=1) > 1e-9; flip = (f * N[F[:, 0]]).sum(1) < 0; F[flip] = F[flip][:, ::-1]
    kind = np.zeros(len(F), int)
    for a in cut: kind[inside(a * K, C)] = 9
    kind[inside(lamp * K, C)] = 9
    for d in dark: kind[inside(d * K, C)] = 2
    for a, b, cl in strips:
        kind[(inside(a * K, C) ^ inside(b * K, C)) if cl else inside(np.r_[a, b[::-1]] * K, C)] = 1
    pick = lambda k: F[ok & (kind == k)]
    out = [Piece('paint', V, pick(0), Nb), Piece('pal:line', V, pick(1), N), Piece('pal:well', V, pick(2), N)]
    # the arches' turned-in edges and the wells behind them
    for name, a in zip(('front', 'rear'), cut):
        X = P(a); n = Nrm(a); T = unit(np.gradient(X, axis=0)); inn = unit(np.cross(T, n)); zc = ARCH[name][0]; mid = A([0, .3, zc])
        if ((mid - X) * inn).sum(1).mean() < 0: inn = -inn
        inn[:, 0] = 0; G = np.stack([X, X + inn * .004 - n * .002, X + inn * .007 - n * .010, X + inn * .006 - A([.03, 0, 0])], 1); out.append(grid('paint', G, 60, flip=name == 'x'))
        tub = np.stack([X + inn * .005 - A([.012, 0, 0]), X - inn * .012 - A([.05, 0, 0]), np.c_[np.full(len(X), .50), (X - inn * .012)[:, 1:]]], 1); c = tub[:, 2]; out.append(join('pal:well', [sheet(tub), fan(c)], 30))
    return out
def flap():
    """the petrol flap, on the right wing alone: its shut line laid on the sheet"""
    uv = curve(FLAP, .03, True); X, T, B = along(uv, True); n = Nrm(uv); return orient(Piece('pal:line', *sheet(np.stack([X + B * w + n * .0032 for w in (-.0022, .0022)], 1), wrapu=True), np.repeat(n, 2, 0)))
def orient(p):
    """triangles turned the way their normals look"""
    f = np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]]); m = (f * p.N[p.F].mean(1)).sum(1) < 0; p.F[m] = p.F[m][:, ::-1]; return p
def body():
    r = half(False); return r + [p.mirrored() for p in r] + [flap()]
if __name__ == '__main__':
    import time; t = time.time(); b = body(); print('body', sum(len(p.F) for p in b), {m: sum(len(p.F) for p in b if p.mat == m) for m in {p.mat for p in b}}, round(time.time() - t, 1), 's'); pickle.dump(b, open('body.pkl', 'wb'))
