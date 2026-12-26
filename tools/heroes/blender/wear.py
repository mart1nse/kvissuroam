# What the figures wear, each a cut of the body stocking let out to its garment and dropped on the person (garment.py). A garment is a Cloth.
import numpy as np
import garment as G
from human import BONES, unit

def stocking(h, fine=2):
    V, F, W = G.used(h.V, G.tri([h.F[i] for i in h.faces('helper-tights')]), h.W)
    for _ in range(fine): V, F, W = G.split4(V, F, W)
    return V, F, W
def body(h):
    # (what clothes fall on is the stocking with the neck, a fifth of the body's own triangles: a drop takes a sixth of the time)
    return G.used(h.V, G.tri([h.F[i] for i in h.faces('helper-tights')]), h.W)
def arms(W, *n): return W[:, [BONES.index(b + g) for b in (n or ('uarm', 'farm', 'hand')) for g in 'LR']].sum(1)
def side(V): return (V[:, 0] >= 0).astype(int)
def along(h, V, a, b):
    """how far each point lies along the bone a to b of its own side (0 at a, 1 at b), and how far from its line"""
    A = np.stack([h.J[a + g] for g in 'LR'])[side(V)]; B = np.stack([h.J[b + g] for g in 'LR'])[side(V)]; d = B - A; t = ((V - A) * d).sum(1) / (d * d).sum(1); return t, V - (A + d * t[:, None])
def reach(h, V):
    """along the arm: 0 the shoulder, 1 the elbow, 2 the wrist"""
    t, _ = along(h, V, 'uarm', 'farm'); u, _ = along(h, V, 'farm', 'hand'); return np.where(t < 1, np.minimum(t, 1), 1 + np.clip(u, 0, 3))
def step(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def trousers(h, waist, hem, wide=(.105, .1, .11), longer=1.03, cuff=None, frames=45, stuff={}, fine=2, over=()):
    """waist, hem: heights; wide: the leg's radius at hip, knee and hem; cuff: a hem this narrow (jogging trousers)"""
    B = body(h); V, F, W = G.cut(*stocking(h, fine), lambda V: np.minimum(waist - V[:, 1], V[:, 1] - hem)); V = G.even(V, F); top = h.J['thighL'][1]; crotch = top - .055 * h.top
    mid = h.J['shinL'][1]; mid = mid if mid > hem + .08 else (hem + top) / 2       # (shorts: their own middle)
    axis = np.stack([np.stack([h.J['foot' + g], h.J['shin' + g], h.J['thigh' + g]]) for g in 'LR'])
    def let(V, r, long):
        ax, want = np.zeros((len(V), 2)), np.zeros(len(V))
        for k in range(2):
            i = side(V) == k; q = axis[k]; ax[i, 0] = np.interp(V[i, 1], q[:, 1], q[:, 0]); ax[i, 1] = np.interp(V[i, 1], q[:, 1], q[:, 2])
        want = np.interp(V[:, 1], [hem, mid, top], [r[2], r[1], r[0]])
        if cuff: want = np.where(V[:, 1] < hem + .06, cuff + (want - cuff) * step(V[:, 1], hem + .035, hem + .06), want)
        d = V[:, [0, 2]] - ax; l = np.maximum(np.linalg.norm(d, axis=1), 1e-6); w = 1 - step(V[:, 1], crotch - .1, crotch + .02); k = 1 + (np.maximum(l * 1.05, want) / l - 1) * w; R = V.copy(); leg = ax + d * k[:, None]; seat = V[:, [0, 2]] * 1.045
        R[:, [0, 2]] = leg * w[:, None] + seat * (1 - w[:, None]); R[:, 1] = np.where(V[:, 1] < top, top - (top - V[:, 1]) * long, V[:, 1]); return R
    c = G.Cloth(let(V, wide, 1.), F, W, 'trousers'); G.outside(c, *B[:2], gap=.004); pin = step(c.V[:, 1], waist - .05, waist - .015)
    if cuff: pin = np.maximum(pin, 1 - step(c.V[:, 1], hem + .008, hem + .02))
    return G.drape(c, [B[:2], *over], rest=let(V, wide, longer), pin=pin, frames=frames, stuff=dict(mass=.22, tension=14, shear=5, bending=.06, damping=3) | stuff, selfc=False)

def top(h, hem, sleeve=.45, ease=.02, neck=(-.012, -.05), tank=False, arm=0., cuffs=False, band=False, longer=1.02, frames=45, stuff={}, fine=2, over=(), pull=None):
    """hem: a height; sleeve: as `reach` counts; ease: metres the cloth stands off the body; neck: the collar's height over the neck's joint behind and in front; tank: bare shoulders"""
    B = body(h); S = stocking(h, fine); n = h.J['neck']; sh = h.J['uarmR']; k = h.top / 1.75
    def field(V):
        slope = (neck[0] - neck[1]) / (.13 * k); f = np.minimum(V[:, 1] - hem, (n[1] + (neck[0] + neck[1]) / 2 + slope * (V[:, 2] - n[2])) - V[:, 1]); a = np.zeros(len(V))
        if tank:
            # the arm holes: a wide strap over the shoulder, the hole down to the ribs
            y = V[:, 1]; w = np.interp(y, [sh[1] - .17 * k, sh[1] - .12 * k, sh[1] - .05 * k, sh[1] + .03 * k, sh[1] + .1 * k], np.array([.205, .168, .132, .12, .112]) * k); x = np.abs(V[:, 0]) / (.068 * k); front = step(-V[:, 2], -n[2] - .01, -n[2] + .02)
            round_ = n[1] + np.where(V[:, 2] < n[2], -.125, -.05) * k + .16 * k * x ** 3; return np.minimum(np.minimum(V[:, 1] - hem, w - np.abs(V[:, 0])), round_ - y)
        return f
    V, F, W = G.cut(*S, field)
    if not tank:
        aw = arms(W); V, F, W = G.cut(V, F, W, lambda V: np.where((np.abs(V[:, 0]) > sh[0] * .8) & (V[:, 1] > h.J['handL'][1] - .2) & (along(h, V, 'uarm', 'farm')[0] > .3) & (np.linalg.norm(along(h, V, 'uarm', 'farm')[1], axis=1) < .1 * k + .1 * (reach(h, V) > 1)), sleeve - reach(h, V), 1.))
    V = G.even(V, F, 14); N = G.normals(V, F); aw = arms(W); r = reach(h, V)
    def let(e, long):
        off = np.full(len(V), e); off = off * (1 - .55 * step(V[:, 1], n[1] - .09 * k, n[1] - .02 * k)); off = off + aw * arm
        if cuffs: off = np.where(aw > .5, off * (1 - step(r, sleeve - .3, sleeve - .12)) + .004, off)
        if band: off = off * step(V[:, 1], hem + .035, hem + .07) + .008 * (1 - step(V[:, 1], hem + .035, hem + .07))
        R = V + N * off[:, None]; mid = n[1] - .1 * k; R[:, 1] = np.where((aw < .5) & (V[:, 1] < mid), mid - (mid - R[:, 1]) * long, R[:, 1])
        if long != 1 and not tank:
            A = np.stack([h.J['uarm' + g] for g in 'LR'])[side(V)]; D = unit(np.stack([h.J['hand' + g] - h.J['uarm' + g] for g in 'LR']))[side(V)]; t = ((V - A) * D).sum(1); R += D * (np.maximum(t, 0) * aw * (long - 1) * 1.6)[:, None]
        return R
    c = G.Cloth(let(ease * .7, 1.), F, W, 'top'); cover = [B[:2], *over]
    for v, f in cover: G.outside(c, v, f, gap=.005)
    pin = step(c.V[:, 1], sh[1] - .2 * k, sh[1] - .1 * k) if tank else step(c.V[:, 1], n[1] - .06 * k, n[1] - .035 * k) * (aw < .3)
    if cuffs: pin = np.maximum(pin, step(r, sleeve - .05, sleeve - .02) * (aw > .5))
    c = G.drape(c, cover, rest=let(ease, longer), pin=pin * .9, frames=frames, stuff=dict(mass=.2, tension=12, shear=5, bending=.05, damping=3) | stuff, selfc=False); c.V = G.even(c.V, c.F, 6)
    # (where it lies on a waistband: evened, or the band shows as a step all round)
    return c

def rims(c):
    """the open edges as loops of points, from the highest to the lowest"""
    E = {int(a): int(b) for a, b in G.border(c.F)}; r = []
    while E:
        a, b = next(iter(E.items())); l = [a]; del E[a]
        while b in E: l.append(b); b = E.pop(b)
        r.append(c.V[l])
    return sorted([q for q in r if len(q) > 8], key=lambda q: -q[:, 1].mean())

def skirt(h, waist, hem_out=.1, down=.09, rows=26, round_=64, ease=.02, flare=1.12, frames=40, over=(), stuff={}):
    """a skirt for somebody sitting: a tube from the waist along the thighs and on past the knees, dropped over them"""
    H, K = (h.J['thighL'] + h.J['thighR']) / 2, (h.J['shinL'] + h.J['shinR']) / 2; d = unit(K - H); W0 = np.array([0, waist, h.J['belly'][2]]); L = np.linalg.norm(K - H); up = unit(np.array([0, 1., 0]) - d * d[1]); t = np.linspace(0, 1, rows); a = np.linspace(0, 2 * np.pi, round_, endpoint=False)
    kx = abs(h.J['shinL'][0] - h.J['shinR'][0]) / 2; V = []
    for q in t:
        s = step(np.array(q), 0, .42); c = W0 * (1 - s) + (H + d * (L + hem_out) * q) * s; n = unit(np.array([0, 1., 0]) * (1 - s) - d * s * 1.); x = np.array([1., 0, 0]); y = unit(np.cross(n, x)); rx = np.interp(q, [0, .2, .45, 1], [.142, .19, .205, max(kx + .09, .16)]) * h.top / 1.7 * (1 + (flare - 1) * q); ry = np.interp(q, [0, .2, .45, 1], [.112, .15, .115, .09]) * h.top / 1.7; V.append(c + x * (np.cos(a)[:, None] * rx) + y * (np.sin(a)[:, None] * ry))
    V = np.concatenate(V); F = []
    for i in range(rows - 1):
        for j in range(round_): p, r_, u, w = i * round_ + j, i * round_ + (j + 1) % round_, (i + 1) * round_ + j, (i + 1) * round_ + (j + 1) % round_; F += [[p, u, w], [p, w, r_]]
    F = np.array(F); mid = V[:round_].mean(0)
    if ((V[:round_] - mid) * G.normals(V, F)[:round_]).sum() < 0: F = F[:, ::-1]
    c = G.Cloth(V, F, np.zeros((len(V), len(BONES))), 'skirt'); B = body(h); G.outside(c, *B[:2], gap=.006); pin = 1 - step(np.repeat(t, round_), .0, .1); c = G.drape(c, [B[:2], *over], pin=pin, frames=frames, stuff=dict(mass=.25, tension=10, shear=5, bending=.06, damping=3) | stuff, selfc=False); c.W = G.carry(c.V, *B); return c

def lip(c, deep=.012, inn=.004):
    """a hem's fold: a narrow strip from each open edge back inside, so an edge is no sheet of paper"""
    E = G.border(c.F); N = G.normals(c.V, c.F); u = np.unique(E); at = {int(q): i for i, q in enumerate(u)}; n = len(c.V); T = np.zeros_like(c.V)
    for f in c.F:
        for k in range(3): T[f[k]] += c.V[f].mean(0) - c.V[f[k]]
    T, N = unit(T[u]), N[u]; a, b = np.array([[at[int(q)] for q in e] for e in E]).T
    for _ in range(4):                 # (evened along the edge: of a few large triangles each points somewhere else, and the fold comes out torn)
        for A in (T, N): q = A.copy(); np.add.at(q, a, A[b]); np.add.at(q, b, A[a]); A[:] = unit(q)
    P = c.V[u] + T * deep - N * inn; F = [[b, a, n + at[a]] for a, b in E.tolist()] + [[b, n + at[a], n + at[b]] for a, b in E.tolist()]
    return G.Cloth(np.concatenate([c.V, P]), np.concatenate([c.F, F]), np.concatenate([c.W, c.W[u]]), c.name), np.concatenate([np.zeros(n), np.ones(len(P))])
