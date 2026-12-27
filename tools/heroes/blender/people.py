# The local heroes, one recipe each. `python people.py drape <name>` drops the clothes (a minute or two; kept in $WORK by what they are cut like), `make <name>`
# does the rest and writes $WORK/<name>.npz, .png, .json; pack.py then writes what the game reads. `look <name>` takes pictures.
import sys, os, json, time, hashlib
import numpy as np
import human, garment as G, wear, hair as H, bake as B, person as P, extras as X
from human import BONES, unit
WORK = os.environ.get('WORK', '/root/bl/w'); T0 = time.time()
say = lambda *a: print(f'{time.time() - T0:5.1f}', *a, flush=True)
SOLE = .024

class Figure:
    def __init__(s, name, tall, tone, shod=SOLE, **shape):
        s.name, s.tone, s.pieces, s.cloths, s.bones, s.data = name, tone, [], {}, list(BONES), {}; h = s.h = human.Human(tall - shod, **shape); h.V[:, 1] += shod; h.places(); s.sole = shod; s.k = h.headk; s.over = []
    def eye(s): return s.h.J['eyeR']
    # ---- clothes, kept from run to run
    def cloth(s, key, make, *a, **kw):
        q = hashlib.md5(repr((s.name, key, make.__name__, a, {k: v for k, v in kw.items() if k != 'over'}, s.h.V.sum().round(5), len(s.over))).encode()).hexdigest()[:8]; f = f'{WORK}/{s.name}-{key}-{q}.npz'
        if os.path.exists(f): z = np.load(f); c = G.Cloth(z['V'], z['F'], z['W'])
        else: c = make(s.h, *a, over=[(o.V, o.F) for o in s.over], **kw); np.savez(f, V=c.V, F=c.F, W=c.W); say(s.name, key, 'dropped', len(c.F))
        if key == 'top': s.settle(c)
        s.cloths[key] = c; s.over.append(c); return c
    def settle(s, c):
        """a shirt as it hangs over the trousers: its largest piece alone, eased where the cloth puckers over the seat and steps over the waistband, long enough to
        cover that; what the trousers have under it goes or is drawn in, so nothing of them comes through"""
        l = H.pieces(c.F, len(c.V)); c.V, c.F, c.W = G.used(c.V, c.F[l[c.F[:, 0]] == np.bincount(l[c.F[:, 0]]).argmax()], c.W); body = G.used(s.h.V, G.tri([s.h.F[i] for i in s.h.faces('body')])); over = s.over[0]; band = over.V[:, 1].max()
        hem = lambda: (lambda b: b[b[:, 1] < band + .02])(c.V[np.unique(G.border(c.F))])
        if (lack := hem()[:, 1].max() - band + .03) > 0: c.V[:, 1] -= lack * np.clip((band + .12 - c.V[:, 1]) / .12, 0, 1)
        y = hem()[:, 1].min(); edge = np.zeros(len(c.V)); edge[np.unique(G.border(c.F))] = 1; free = np.clip((band + .07 - c.V[:, 1]) / .05, 0, 1) * (np.abs(c.V[:, 0]) < .30); c.V = G.even(G.smooth(c.V, c.F, 40, hold=np.maximum(1 - free, edge)), c.F, 12)
        from scipy.spatial import cKDTree; r = hem(); d, i = cKDTree(r[:, [0, 2]]).query(over.V[:, [0, 2]], 6); top = r[i, 1].mean(1) + .095; over.V, over.F, over.W = G.used(over.V, over.F[(over.V[:, 1] < top)[over.F].all(1)], over.W); G.outside(c, *body, gap=.01, rounds=1); c.V = G.smooth(c.V, c.F, 6, hold=np.maximum(1 - free, edge)); G.outside(over, c.V, c.F[:, ::-1], gap=.014, rounds=2)
    def add(s, *a, **kw): s.pieces.append(B.Piece(*a, **kw)); return s.pieces[-1]
    def head(s, n, bone='head'): return np.eye(len(BONES))[[BONES.index(bone)] * n]
    def wearing(s, key, colour, tris, dense=.85, hem=.012, extra=None, **kw):
        c = s.cloths[key]; R = np.concatenate(wear.rims(c)); d, _ = wear.lip(c, hem); from scipy.spatial import cKDTree; t = cKDTree(R); low = G.Cloth(*G.used(c.V, G.fewer(c.V, c.F, tris), c.W)); key == 'top' and G.outside(low, s.over[0].V, s.over[0].F, gap=.011, rounds=1); l, _ = wear.lip(low, hem)
        def seams(q, d_):
            r = t.query(d_['P'])[0]; q = q * (1 - .16 * np.exp(-((r - .017) / .0016) ** 2) - .1 * np.exp(-(r / .0025) ** 2))[:, None]; return extra(q, d_) if extra else q
        s.add(key, (d.V, d.F), (l.V, l.F), P.cloth_paint(colour, seed=len(s.pieces), extra=seams, **kw), l.W, dense, far=.03, ao=.75, even=6, keep=True)
    # ---- the person
    def bare(s, collar=.05, sleeve=None, leg=None, lids=9, tris=2300, brow=None, own=None, hand=.78, **paint):
        """collar: how far below the neck's joint the skin goes on; sleeve: from where along the arm (`reach`); leg: (from, to) heights"""
        h, k = s.h, s.h.top / 1.75; n = h.J['neck'][1]; h.V = P.lids(h, lids)
        def keep(V, W):
            f = np.minimum(V[:, 1] - (n - collar * k), .13 * k - np.abs(V[:, 0]))
            if sleeve is not None: _, o = wear.along(h, V, 'farm', 'hand'); f = np.maximum(f, np.minimum((wear.reach(h, V) - sleeve) * .25 * k, .15 * k - np.linalg.norm(o, axis=1)))
            if leg: f = np.maximum(f, np.minimum(np.minimum(leg[1] - V[:, 1], V[:, 1] - leg[0]), .5 * k - np.abs(V[:, 0])))
            return f
        
        others = B.tri_mesh(*B.stack([G.used(h.V, G.tri([h.F[i] for i in h.faces('body')]))] + [(c.V, c.F) for c in s.cloths.values()]))
        def hide(V, F): T = V[F]; n = unit(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0])); on = B.openness(T.mean(1), n, others, 64, far=2., hard=True) > .035; v = np.zeros(len(V), bool); v[F[on]] = True; return v[F].any(1)
        (fv, ff, fw, also), (lv, lf, lw) = P.skin(h, own or keep, hide=hide); e = s.eye(); face = np.clip(P.bump(lv, np.array([0, e[1] - .028 * s.k, e[2] - .02]), np.array([.055, .06, .05]) * s.k) * 1.6, 0, 1) * .78; face = np.maximum(face, .7 * np.clip(1.5 * P.bump(np.abs(lv) * [1, 0, 0] + lv * [0, 1, 1], np.array([.074 * s.k, e[1] - .008 * s.k, e[2] + .088 * s.k]), np.array([.022, .036, .026]) * s.k), 0, 1)); hands = np.clip(lw[:, [BONES.index('handL'), BONES.index('handR')]].sum(1), 0, 1) * hand; L = H.thin(lv, lf, tris, hold=np.maximum(np.maximum(face, hands),  .97 * P.lipedge(h, lv, lf))); L = G.near(L[0], lv, lf), L[1]; s.skinned = (fv, ff)
        s.add('skin', (fv, ff), L, P.skin_paint(h, s.tone, brow=brow, **paint), G.carry(L[0], lv, lf, lw), 1.2, far=.012, also=also, ao=.9, relief=.35)
    def eyes(s, iris=0x5d7a86):
        for g in 'LR':
            V, F = P.eye(s.h, g); c = (V.max(0) + V.min(0)) / 2; r = np.ptp(V, axis=0).max() / 2; lo = X.ball(c, r, [0, -.04, -1], (0, 24, 48, 72), 9); s.add('eye', (V, F), lo, P.eye_paint(s.h, g, iris), s.head(len(lo[0])), 4, far=.004, ao=.6, relief=.2, keep=True)
    def shoes(s, main, sole, lace, accent=None, stripe=None, tris=(250, 160), **kw):
        for g in 'LR':
            (uv, uf), (sv, sf) = P.shoe(s.h, g, sole=s.sole, **kw); up, so = P.shoe_paint(s.h, g, main, sole, lace, accent, stripe, s.sole); lo = H.thin(uv, uf, tris[0]); s.add('shoe', (uv, uf), lo, up, P.shoe_weights(s.h, g, lo[0]), 1.); lo = H.thin(sv, sf, tris[1]); s.add('sole', (sv, sf), lo, so, P.shoe_weights(s.h, g, lo[0]), .75)
    def sandals(s, colour, tris=120):
        """a flat sole and two bands over the bare foot"""
        for g in 'LR':
            for V, F in X.sandal(s.h, g, s.sole): lo = H.thin(V, F, tris); s.add('sandal', (V, F), lo, P.cloth_paint(colour, seed=7), P.shoe_weights(s.h, g, lo[0]), .8)
    # ---- hair
    def scalp(s, n, field, seed=1): v, f = H.head_skin(s.h); return H.roots(v, f, field, n, seed)
    def clothed(s): return H.Skin(*B.stack([G.used(s.h.V, G.tri([s.h.F[i] for i in s.h.faces('body')]))] + [(c.V, c.F) for k, c in s.cloths.items() if k in ('top',)]))
    def locks(s, C, r, hull, tris, paint, W=None, voxel=.0075, smooth=3, dense=1., name='hair', far=.02, sides=5, relief=.9, ao=1., **tube):
        V, F, I = H.tubes(C, r, sides=sides, **tube); lo = H.hull([H.tubes(C, hull, sides=4, **tube)[:2]], voxel=voxel, smooth=smooth, tris=tris); s.add(name, (V, F), lo, paint, (W or (lambda V: s.head(len(V))))(lo[0]), dense, far=far, also=I, relief=relief, ao=ao, plain=lo)
    def falling(s, V, over=.16, most=.65): W = np.zeros((len(V), len(BONES))); c = np.clip((s.h.J['neck'][1] + .03 - V[:, 1]) / over, 0, 1) * most; W[:, BONES.index('head')] = 1 - c; W[:, BONES.index('chest')] = c; return W
    def short(s, colour, tip, n=460, length=.045, tris=700, fringe=.02, r=.0042, line={}, wild=.35, light=.25, seed=3, field=None, gap=(.004, .013)):
        """short hair, forward over the brow and down at the sides"""
        h, e, k = s.h, s.eye(), s.k; rnd = np.random.default_rng(seed); R, N = s.scalp(n, field or (lambda V: H.hairline(h, V, **line)), seed); j = rnd.normal(0, wild, (n + 9, 3))
        def comb(p, m): z = np.clip((p[:, 2] - e[2]) / k / .12, 0, 1); return np.stack([np.sign(p[:, 0]) * .25 + j[:len(p), 0], -.35 - .3 * z + j[:len(p), 1] * .5, -.9 * (1 - z) + .5 * z + j[:len(p), 2] * .5], 1)
        C = H.grow(R, N, H.Skin(*G.used(h.V, G.tri([h.F[i] for i in h.faces('body')]))), length * k * np.interp((R[:, 2] - e[2]) / k, [0, .06, .14, .18], [1 + fringe / .045, 1.05, .8, .6]), comb, points=10, lift=.55, fall=.35, gap=gap, seed=seed); s.locks(C, r * k, .0062 * k, tris, P.hair_paint(colour, tip, light=light, vary=.12, fine=.5), voxel=.0062 * k, smooth=4, tip=.35, relief=.5, ao=.6)
    # ---- the picture and the drawn mesh
    def make(s, size=1024):
        for q in s.pieces: q.W = np.concatenate([q.W, np.zeros((len(q.W), len(s.bones) - q.W.shape[1]))], 1)
        body = G.used(s.h.V, G.tri([s.h.F[i] for i in s.h.faces('body')])); m, img = B.dress(s.pieces, size, body=body); img.save(f'{WORK}/{s.name}.png'); np.savez(f'{WORK}/{s.name}.npz', **m)
        J = {k: [round(float(q), 5) for q in v] for k, v in s.h.J.items()}; json.dump(dict(name=s.name, parts=[q.name for q in s.pieces], bones=s.bones, J=J, top=float(s.h.top), headk=float(s.k), lip=P.lipline(s.h).tolist(), data=s.data), open(f'{WORK}/{s.name}.json', 'w')); say(s.name, 'made', len(m['F']))

WHO = {}
def who(f): WHO[f.__name__] = f; return f
FIST = dict(curl=(.9, 1.2, .7), thumb=(.35, .35)); LOOSE = dict(curl=(.45, .6, .35), thumb=(.15, .2)); RUN = dict(curl=(.8, 1.15, .6), thumb=(.3, .3))

@who
def lifter(drape):
    s = Figure('lifter', 1.75, 0xd9a98c, gender=1, age=.62, muscle=.8, weight=.6, height=.5); h, e, k = s.h, s.eye(), s.k
    for g in 'LR': h.fingers(g, (1.0, 1.35, .9), (.5, .5))
    s.cloth('trousers', wear.trousers, 1.04, .05, wide=(.1, .105, .12), longer=1.05, frames=36); s.cloth('top', wear.top, .905, ease=.022, tank=True, frames=32)
    if drape: return s
    s.wearing('trousers', 0x33363f, 1100, .8); s.wearing('top', 0x4b4d55, 850); s.bare(brow=0x2c1f19, stubble=.5, stub=0x4a352b, own=lambda V, W: np.maximum(V[:, 1] - (h.J['uarmR'][1] - .27), np.abs(V[:, 0]) - .19), tris=3000); s.eyes(); s.shoes(0x8d9299, 0xe6e3dc, 0xe9e9ec, 0x6b7078, 0xd9dde4)
    sk = s.clothed(); R, N = s.scalp(420, lambda V: H.hairline(h, V))
    def comb(p, n): b = np.clip((p[:, 2:3] - e[2]) / .1, 0, 1); q = np.clip(p[:, 0:1] / (.004 + .05 * b), -1, 1) + 1e-4; return np.concatenate([q * (.7 - .5 * b), np.full_like(q, .1), .55 + 0 * q], 1)
    def off(p): q = p.copy(); f = (q[:, 2] < e[2] + .055 * k) & (q[:, 1] < e[1] + .05 * k) & (q[:, 1] > e[1] - .16 * k); a = np.where(q[:, 0] < 0, -1, 1); q[f, 0] = np.where(np.abs(q[f, 0]) < .08 * k, a[f] * .08 * k, q[f, 0]); q[f, 2] = np.maximum(q[f, 2], e[2] + .03 * k); return q
    s.locks(H.curl(H.grow(R, N, sk, .36, comb, lift=.75, fall=.55, gap=(.007, .028), keep=off), r=.0125, pitch=.05), .0066, .0092, 2200, P.hair_paint(0x2c1f19, 0x43301f, light=.3), s.falling)
    # his beard and moustache leave the mouth free
    lip = P.lipline(h); y0 = lambda V: (V[:, 1] - e[1]) / k; z0 = lambda V: (V[:, 2] - e[2]) / k; mouth = lambda V, a=1.: 1 - np.hypot(V[:, 0] / (.027 * k), (V[:, 1] - lip[1]) / (.0085 * k)) / a
    def field(V): low = np.interp(z0(V), [-.03, 0, .03, .06, .085], [-.053, -.06, -.053, -.03, .0]); return np.minimum(np.minimum(np.minimum(low - y0(V), .085 - z0(V)), y0(V) + .15), np.where(z0(V) < 0, -mouth(V) * .02, 1))
    R, N = s.scalp(330, field, 4); under = R[:, 1] < lip[1] - .004; L = np.where(under, .15 * np.clip(1 - (np.abs(R[:, 0]) / .1) ** 2 * .6, .3, 1), .045) * np.interp(z0(R), [-.03, .02, .08], [1, .8, .35])
    def off(p): q = p.copy(); m = (mouth(p) > 0) & (p[:, 2] < e[2] + .01); d = np.where(np.abs(p[:, 0]) < .001, .001, p[:, 0]); r = np.hypot(p[:, 0] / (.027 * k), (p[:, 1] - lip[1]) / (.0085 * k)); f = 1 / np.maximum(r, .15); q[m, 0] = p[m, 0] * np.minimum(f[m], 3); q[m, 1] = lip[1] + (p[m, 1] - lip[1]) * np.minimum(f[m], 3); return q
    C = H.grow(R, N, sk, L, lambda p, n: np.stack([np.where(p[:, 1] > lip[1], p[:, 0] * 22, -p[:, 0] * 3), 0 * p[:, 0] - .8, 0 * p[:, 0] - .1], 1), points=16, lift=.25, fall=.5, gap=(.003, .014), seed=8, keep=off); s.locks(H.curl(C, r=.004, pitch=.03, m=44), .0032, .0052, 800, P.hair_paint(0x30211a, 0x4a3527, light=.2), voxel=.0052, dense=1.1, name='beard', far=.013); return s

def jog_ponytail(s, colour, tip):
    h, e, k = s.h, s.eye(), s.k; c = np.array([0, e[1] + .02 * k, e[2] + .09 * k]); tie = c + np.array([0, .03, .118]) * k; sk = H.Skin(*G.used(h.V, G.tri([h.F[i] for i in h.faces('body')]))); R, N = s.scalp(460, lambda V: H.hairline(h, V, front=.062)); m = 16; C = np.zeros((len(R), m, 3)); a, b = unit(R - c), unit(tie - c); w = np.arccos(np.clip(a @ b, -1, 1))[:, None]; rnd = np.random.default_rng(5); g = rnd.uniform(.002, .009, len(R))
    for i, t in enumerate(np.linspace(0, 1, m)):
        d = (a * np.sin((1 - t) * w) + b * np.sin(t * w)) / np.maximum(np.sin(w), 1e-4); p = c + unit(d) * .1 * k
        for _ in range(6): o, n, _i = sk.out(p); p = p + unit(d) * ((g * min(1, i / 2) - o) * .8)[:, None]
        C[:, i] = p
    C[:, -1] = tie + rnd.normal(0, .006, (len(R), 3)); C[:, -2] = (C[:, -3] + C[:, -1]) / 2; s.locks(C, .0045 * k, .0065 * k, 750, P.hair_paint(colour, tip, light=.35, vary=.22), voxel=.0062, smooth=4, tip=.8)
    n = 90; L = .36; q = np.zeros((n, 20, 3)); an, ra = rnd.uniform(0, 6.283, n), np.sqrt(rnd.random(n)); t = np.linspace(0, 1, 20)
    for i, u in enumerate(t): wide = np.interp(u, [0, .08, .3, .7, 1], [.011, .017, .03, .024, .007]); drop = L * u; q[:, i] = tie + np.array([0, .004, .012]) + np.stack([np.cos(an) * ra * wide + .004 * np.sin(u * 9 + an), -drop * (.86 + .14 * (1 - ra)), np.sin(an) * ra * wide * .8 + .045 * np.sin(min(u * 3, 1) * np.pi / 2)], 1)
    top = tie[1]; s.bones += ['tail1', 'tail2', 'tail3']; s.h.J |= {'tail1': tie, 'tail2': tie + np.array([0, -L * .3, .05]), 'tail3': tie + np.array([0, -L * .62, .055])}
    def W(V): w = np.zeros((len(V), len(s.bones))); u = (top - V[:, 1]) / L; x = np.clip((u - .3) / .18 + .5, 0, 1); y = np.clip((u - .62) / .18 + .5, 0, 1); i = len(BONES); w[:, i] = 1 - x; w[:, i + 1] = x * (1 - y); w[:, i + 2] = x * y; return w
    s.locks(q, .0042, .0058, 420, P.hair_paint(colour, tip, light=.3, vary=.22), W, voxel=.006, smooth=3, name='tail', tip=.4); V, F = X.tube([tie + np.array([0, .0, d]) for d in (-.004, .004, .012)], [.0135, .016, .0135], 10); s.add('tie', (V, F), (V, F), P.cloth_paint(0x1b1b20), s.head(len(V)), .8)

@who
def jogger(drape):
    s = Figure('jogger', 1.85, 0xdeae92, gender=1, age=.64, muscle=.55, weight=.42, height=.55); h = s.h
    for g in 'LR': h.fingers(g, **FIST)
    s.cloth('trousers', wear.trousers, 1.11, .085, wide=(.085, .074, .056), longer=1.0, frames=32); s.cloth('top', wear.top, .965, sleeve=.55, ease=.02, arm=.01, neck=(.012, -.034), frames=32)
    if drape: return s
    def stripe(c, d): P_ = d['P']; o = wear.along(h, P_, 'thigh', 'shin')[1]; return P.mixc(c, B.hexc(0x4d5160), np.clip(1.5 - np.abs(P_[:, 2] - .0) / .006, 0, 1) * (np.abs(P_[:, 0]) > np.abs(h.J['thighR'][0]) + .03))
    s.wearing('trousers', 0x24252c, 1050, .75, extra=stripe); s.wearing('top', 0x6388c4, 950); s.bare(sleeve=.35, brow=0x22170f, stubble=.22, stub=0x4a3a32); s.eyes(0x6d5a45); s.shoes(0x3a3c46, 0xe9e9ec, 0xb8bccb, 0x2a2b30, 0x8fb6e0); jog_ponytail(s, 0x22170f, 0x3a281b); return s

BOY = dict(gender=1, age=.1875, muscle=.45, weight=.42, height=.5)
@who
def mint(drape):
    s = Figure('mint', 1.46, 0xe4b99f, **BOY); h, k = s.h, s.k
    for g in 'LR': h.fingers(g, **(RUN if s.name in ("jogger", "mint") else LOOSE))
    t = h.top; s.cloth('trousers', wear.trousers, .565 * t, .07, wide=(.082, .07, .058), cuff=.042, longer=1.06, frames=32); s.cloth('top', wear.top, .475 * t, sleeve=1.96, ease=.024, arm=.012, neck=(.02, -.022), cuffs=True, band=True, longer=1.06, frames=32)
    if drape: return s
    chest = h.J['chest'][1]; belly = h.J['belly'][1]
    def pouch(c, d):
        Q = d['P']; x, y = np.abs(Q[:, 0]), Q[:, 1]; f = d['N'][:, 2] < -.2; half = np.interp(y, [belly - .1, belly - .02, belly + .035], [.105, .105, .06]); inside = np.minimum(np.minimum(half - x, y - belly + .1), belly + .035 - y); c = c * (1 - .24 * f * np.exp(-(inside / .0022) ** 2))[:, None]
        for q in (-1, 1): c = P.mixc(c, np.array([.93, .95, .94]), f * np.clip(1.6 - np.abs(Q[:, 0] - q * (.021 + .006 * np.sin(y * 60))) / .0024, 0, 1) * (y > chest - .035) * (y < h.J['neck'][1] - .02))
        return c
    s.wearing('trousers', 0x666c7c, 950, .75); s.wearing('top', 0x9fd3c5, 1000, extra=pouch); hv = X.hood(h, wear.rims(s.cloths['top'])[0], .86); s.add('hood', hv, hv, P.cloth_paint(0x9fd3c5, seed=1), s.head(len(hv[0]), 'chest'), .8, keep=True); s.bare(sleeve=1.8, collar=.03, tris=1700, brow=0x7a5232, blush=.65); s.eyes(0x5c7f95); s.shoes(0xdcdae2, 0xc3c5ce, 0xffffff, 0xb9bccb, 0x9fd3c5, puff=.0065, high=.098); s.short(0x755640, 0x997557); return s
@who
def lilac(drape):
    s = Figure('lilac', 1.46, 0xe6bca3, **(BOY | dict(weight=.47, proportions=.45))); h, k = s.h, s.k
    for g in 'LR': h.fingers(g, (.7, .8, .5), (.25, .3))
    t = h.top; s.cloth('trousers', wear.trousers, .565 * t, .06, wide=(.082, .07, .062), longer=1.02, frames=32); s.cloth('top', wear.top, .485 * t, sleeve=1.96, ease=.026, arm=.014, neck=(.032, .012), cuffs=True, band=True, longer=1.04, frames=32)
    if drape: return s
    def zip_(c, d):
        Q = d['P']; f = d['N'][:, 2] < 0; x = np.abs(Q[:, 0]); c = P.mixc(c, B.hexc(0x8f82b4), f * np.clip(1.5 - x / .0045, 0, 1)); c = P.mixc(c, np.array([.93, .92, .97]), f * np.clip(1.6 - x / .0012, 0, 1) * .8); ch = h.J['chest'][1]; w = np.abs(Q[:, 1] - ch - .01); c = P.mixc(c, B.hexc(0xe9e2f6), np.clip(1.5 - w / .011, 0, 1) * .8); return c
    s.wearing('trousers', 0x3a4260, 950, .75); s.wearing('top', 0xbcade0, 1000, extra=zip_); s.bare(sleeve=1.8, collar=.02, tris=1700, brow=0xb08f5c, blush=.6); s.eyes(0x6a93a8); s.shoes(0x4a4e5e, 0xe9e9ee, 0xd8d6e2, 0x3a3d4a, 0xbcade0, puff=.0065, high=.098); capped(s, 0x8fb8e8, 0xb3a07c, 0xd8c8a6); return s
def capped(s, colour, hair, tip, trim=None, **kw):
    (a, b, c) = X.cap(s.h); f = X.cap_paint(s.h, colour, c, trim); L = H.thin(*a, 330); s.add('cap', a, L, f, s.head(len(L[0])), .9); s.add('peak', b, H.thin(*b, 130), f, s.head(len(H.thin(*b, 130)[0])), .9); e, k = s.eye(), s.k; line = lambda V: np.minimum(H.hairline(s.h, V), e[1] + (.043 + .012) * k - .10 * (V[:, 2] - e[2]) - V[:, 1])
    s.short(hair, tip, n=220, length=.03, tris=420, field=line, gap=(.002, .008), wild=.2, **kw)

@who
def dad(drape):
    s = Figure('dad', 1.80, 0xdcab8e, gender=1, age=.68, muscle=.55, weight=.6, height=.5); h = s.h; h.fingers('R', (.75, 1.0, .5), (.45, .3)); h.fingers('L', **LOOSE)
    s.cloth('trousers', wear.trousers, 1.08, .5, wide=(.098, .1, .102), longer=1.02, frames=30); s.cloth('top', wear.top, .94, sleeve=.62, ease=.024, arm=.014, neck=(.012, -.034), frames=32)
    if drape: return s
    s.wearing('trousers', 0x3d404c, 800); s.wearing('top', 0x7d8c62, 950); s.bare(sleeve=.4, leg=(.09, .60), tris=2500, brow=0x4a3a2c, stubble=.24, stub=0x5a4a3e); s.eyes(0x5f7a6a); s.shoes(0x5b606e, 0xe6e6ea, 0xd6d8e0, 0x40434f, 0xc9ccd6); capped(s, 0x3c3f49, 0x4a3a2c, 0x5f4b39); return s
def son(name, tall, age, shirt, shorts, hair, tip, band, iris, tone, drape, brow):
    s = Figure(name, tall, tone, shod=.02, gender=1, age=age, muscle=.45, weight=.45, height=.5); h = s.h; t = h.top; h.fingers('R', (.75, 1.0, .5), (.45, .3)); h.fingers('L', **LOOSE)
    s.cloth('trousers', wear.trousers, .555 * t, .275 * t, wide=(.056 * t, .058 * t, .06 * t), longer=1.02, frames=28); s.cloth('top', wear.top, .465 * t, sleeve=.62, ease=.02, arm=.012, neck=(.01, -.026), frames=30)
    if drape: return s
    ch = h.J['chest'][1] - .02 * t; stripe = lambda c, d: P.mixc(c, B.hexc(band), np.clip(1.5 - np.abs(d['P'][:, 1] - ch) / (.012 * t), 0, 1))
    s.wearing('trousers', shorts, 700); s.wearing('top', shirt, 850, extra=stripe); s.bare(sleeve=.4, collar=.03, leg=(.045 * t, .335 * t), tris=2100, brow=brow, blush=.75); s.eyes(iris); s.shoes(0x5a6072, 0xe9e9ee, 0xf0f0f4, 0x444a5c, band, puff=.006, high=.085, tris=(220, 140)); s.short(hair, tip, length=.05 if name == 'boy6' else .042); return s
@who
def boy8(drape): return son('boy8', 1.33, .135, 0xc9574f, 0x3a4260, 0xad9874, 0xd6c5a4, 0xf0e2d0, 0x5c7f95, 0xe6bca3, drape, 0x9a7440)
@who
def boy6(drape): return son('boy6', 1.19, .10, 0xecc84e, 0x6a7080, 0x6a4a30, 0x8f6843, 0xfbf3da, 0x6d5a45, 0xe8c0a8, drape, 0x7a5a3c)

@who
def builder(drape):
    """The man who finishes the terrace behind Elva 35b (src/world/elvabuilder.js): forty, 1.80 m, lean and strong; nobody's likeness."""
    s = Figure('builder', 1.80, 0xd9a585, gender=1, age=.62, muscle=.74, weight=.36, height=.5); h = s.h; h.fingers('R', (.95, 1.15, .6), (.4, .35)); h.fingers('L', **LOOSE)
    s.cloth('trousers', wear.trousers, 1.07, .062, wide=(.08, .07, .07), longer=1.02, frames=30); s.cloth('top', wear.top, .95, sleeve=.6, ease=.018, arm=.011, neck=(.012, -.034), frames=32)
    if drape: return s
    s.wearing('trousers', 0x5a5247, 1000); s.wearing('top', 0x8f9aa6, 950); s.bare(sleeve=.4, collar=.03, tris=1900, brow=0x43352a, stubble=.3, stub=0x6b5a50, blush=.2); s.eyes(0x66808c)
    s.shoes(0x6b4f3a, 0x3a3634, 0xb08a5c, 0x51402f, 0x6b4f3a); s.short(0x54463a, 0x85776a, length=.025); return s

@who
def mum(drape):
    s = Figure('mum', 1.69, 0xe2b59b, shod=.014, gender=0, age=.62, muscle=.45, weight=.48, height=.5, cupsize=.45); h, e, k = s.h, s.eye(), s.k; h.sit((1.25, 1.40), (.64, 1.26), (.04, -.02), (-.38, -.14)); low = min(h.V[:13380][h.bone('footR', 'toeR')[:13380] > .5][:, 1].min(), 9); h.V[:, 1] -= low - .014; h.places(); e = s.eye()
    h.fingers('R', (.5, .9, .5), (.5, .35)); h.fingers('L', **LOOSE); w = h.J['belly'][1] + .055
    s.cloth('skirt', wear.skirt, w, frames=34); s.cloth('top', wear.top, w - .02, ease=.012, tank=True, frames=26)
    if drape: return s
    s.wearing('skirt', 0x57998f, 900); s.wearing('top', 0x57998f, 700); s.bare(own=lambda V, W: np.maximum(np.maximum(V[:, 1] - (h.J['uarmR'][1] - .2), np.abs(V[:, 0]) - .19), np.minimum(h.J['shinR'][1] + .1 - V[:, 1], .36 - np.abs(V[:, 0]))), tris=2900, brow=0x6b4526, lips=0xc9786f, brown=.7, browy=.002); s.sandals(0xd9b88c)
    # shoulder-long, parted a little to one side, behind the ears' front
    sk = s.clothed(); R, N = s.scalp(430, lambda V: H.hairline(h, V, front=.064)); part = .018 * k
    def comb(p, n): q = np.clip((p[:, 0:1] - part) / .02, -1, 1); b = np.clip((p[:, 2:3] - e[2]) / .1, 0, 1); return np.concatenate([q * (.95 - .5 * b), np.full_like(q, -.15), .30 + .3 * b + .3 * (1 - np.abs(q))], 1)
    def off(p): q = p.copy(); f = (q[:, 2] < e[2] + .06 * k) & (q[:, 1] < e[1] + .05 * k) & (q[:, 1] > e[1] - .16 * k); a = np.where(q[:, 0] < 0, -1, 1); q[f, 0] = np.where(np.abs(q[f, 0]) < .078 * k, a[f] * .078 * k, q[f, 0]); q[f, 2] = np.maximum(q[f, 2], e[2] + .028 * k); return q
    s.locks(H.curl(H.grow(R, N, sk, .31, comb, lift=.5, fall=.6, gap=(.004, .02), keep=off), r=.0045, pitch=.12, m=40), .0058, .0082, 1500, P.hair_paint(0x74553e, 0xa98a68, light=.35, vary=.12, fine=.6), s.falling, tip=.45, relief=.55, ao=.7)
    g = X.glasses(h); s.add('glasses', g, g, P.cloth_paint(0x3a2f2a, weave=0, patch=0), s.head(len(g[0])), .8, keep=True); return s

if __name__ == '__main__':
    what, names = sys.argv[1], sys.argv[2:] or list(WHO)
    for n in names:
        if what == 'drape': WHO[n](True); say(n, 'draped')
        if what in ('make', 'all'): WHO[n](False).make()
        if what in ('look', 'all'):
            import look; from PIL import Image
            m = np.load(f'{WORK}/{n}.npz'); j = json.load(open(f'{WORK}/{n}.json')); uv = m['uv'][m['F']].reshape(-1, 2) * [1, -1] + [0, 1]; ex = [(m['V'], m['F'], 0, uv, f'{WORK}/{n}.png', m['N'])]; e = np.array(j['J']['eyeR']); t = j['top']; k = j['headk']; c = (m['V'].min(0) + m['V'].max(0)) / 2; S = max(t, 1.3) / 1.75
            v = [((500, 700), (1.6 * S, 1.45 * S, -3.2 * S), (0, c[1], 0), 60), ((560, 700), (.4, e[1] + .03, -1.0), (0, e[1] - .04 * k, 0), 88), ((500, 700), (-1.7 * S, 1.6 * S, 3 * S), (0, c[1], 0), 60)]; im = Image.new('RGB', (1560 + 700, 700)); x = 0
            for i, (sz, eye, at, lens) in enumerate(v): look.look(f'{WORK}/_{n}{i}.jpg', ex, size=sz, eye=eye, at=at, lens=lens, samples=16); q = Image.open(f'{WORK}/_{n}{i}.jpg'); im.paste(q, (x, 0)); x += sz[0]
            im.paste(Image.open(f'{WORK}/{n}.png').resize((700, 700)), (x, 0)); im.save(f'{WORK}/{n}.jpg'); say(n, 'looked')
