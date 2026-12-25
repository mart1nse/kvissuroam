"""Stone and bronze men for Riga's houses and squares: a body as a field of distances (tools/tartu/blender/figures.py: limbs, cloth and hats melted into one
another), its surface thinned to as few triangles as its size asks, laid into a kit as often as wanted.

    M = man('knight', arms=(((-.24, .02, 1.28), (-.2, .2, 1.1)), ...), n=700)
    stand(t, 'plaster', M, u, v, y, 2.2, (0, 1), STONE)            # its feet at (u, v, y), 2.2 m tall, looking to (0, 1)

A figure's own frame: x to its right as it looks out, y ahead, z up from between its feet, 1.8 m tall.
"""
import math
import os
import sys

import bpy                                                       # noqa: F401  (before mathutils)
import numpy as np

import riga                                                      # noqa: F401  (its folders: parts.py)

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tartu', 'blender'))
from figures import ball, capsule, cut, disc, melt, surface, thinned          # noqa: E402
from parts import soft                                            # noqa: E402

REST = (((-.27, .0, 1.18), (-.24, .1, .95)), ((.27, .0, 1.18), (.24, .1, .95)))


def skirt(P, z0, z1, r0, r1, folds=7, deep=0.02, squeeze=0.78, y=0.0, seed=0.0):
    """Cloth hanging in folds from z1 (r1 wide) down to z0 (r0 wide)."""
    x, q, z = P[..., 0], (P[..., 1] - y) / squeeze, P[..., 2]; t = np.clip((z1 - z) / (z1 - z0), 0, 1); a = np.arctan2(q, x)
    r = r1 + (r0 - r1) * t ** 0.8 + deep * t * np.sin(folds * a + seed + 1.3 * t); return np.maximum((np.hypot(x, q) - r) * 0.7, np.abs(z - (z0 + z1) / 2) - (z1 - z0) / 2)


def man(garb='tunic', arms=REST, legs=((-.1, .02), (.12, .08)), head='bare', cloak=0.0, look=0.0, n=700, step=0.024, extra=None, seed=0.0, broad=1.0, beard=0.0):
    """garb: 'armour', 'tunic' (to the knee), 'robe' (to the ground), 'coat' (a greatcoat to the calf), 'bare'; arms: (elbow, hand) of the left and the right one
    (left: x under 0); legs: where each foot stands; head: 'bare', 'helmet', 'brim', 'cap', 'crown', 'plume'."""
    def field(P):
        X = P.copy(); X[..., 0] = X[..., 0] / broad; f = ball(X, (0, .0, .98), (.17, .13, .15))
        if garb != 'robe':
            for i, (fx, fy) in enumerate(legs):
                s = -1 if i == 0 else 1; k = (fx * 0.75 + s * .03, fy * 0.6 + .035, .5)
                f = melt(f, melt(capsule(X, (s * .095, 0, .92), k, .098, .07), capsule(X, k, (fx, fy, .1), .068, .048), .03), .05)
                f = melt(f, capsule(X, (fx, fy - .02, .05), (fx + s * .05, fy + .17, .045), .055, .045), .03)
        f = melt(f, ball(X, (0, .02, 1.24), (.185, .135, .24)), .07); f = melt(f, capsule(X, (-.15, 0, 1.42), (.15, 0, 1.42), .085), .06)
        f = melt(f, capsule(X, (0, .0, 1.45), (0, .02, 1.6), .055), .03)
        if garb == 'armour': f = melt(f, skirt(X, .74, 1.06, .235, .165, 8, .014, seed=seed), .02); f = np.minimum(f, ball(X, (0, .03, 1.27), (.2, .155, .2)))
        if garb == 'tunic': f = melt(f, skirt(X, .56, 1.08, .25, .16, 7, .022, seed=seed), .03)
        if garb == 'robe': f = melt(f, skirt(X, .0, 1.12, .27, .16, 7, .03, seed=seed), .04)
        if garb == 'coat': f = melt(f, skirt(X, .3, 1.12, .29, .185, 6, .018, .85, seed=seed), .04); f = melt(f, ball(X, (0, .01, 1.26), (.21, .165, .25)), .04)
        for i, (e, h) in enumerate(arms):
            s = -1 if i == 0 else 1; w = .013 if garb == 'coat' else 0
            f = melt(f, melt(capsule(X, (s * .185, 0, 1.41), e, .066 + w, .052 + w), capsule(X, e, h, .05 + w, .036 + w), .02), .03); f = melt(f, ball(X, h, (.05, .05, .055)), .02)
        if cloak: f = melt(f, np.maximum(skirt(X, cloak, 1.46, .33, .16, 9, .03, .8, -.07, seed), X[..., 1] + .03), .03)
        Q = X.copy()
        if look: c, d = math.cos(look), math.sin(look); Q[..., 0], Q[..., 1] = X[..., 0] * c + X[..., 1] * d, -X[..., 0] * d + X[..., 1] * c
        f = melt(f, ball(Q, (0, .03, 1.68), (.08, .1, .125)), .025); f = melt(f, ball(Q, (0, .125, 1.67), (.018, .03, .03)), .015)
        if beard: f = melt(f, ball(Q, (0, .09, 1.57), (.07, .06, .06 + beard)), .03)
        if head == 'bare': f = melt(f, ball(Q, (0, -.005, 1.72), (.1, .115, .1)), .02)
        if head == 'curls':                                               # (hair to the shoulders, the face free)
            f = melt(f, ball(Q, (0, -.04, 1.71), (.108, .1, .115)), .012)
            for s in (-1, 1): f = melt(f, capsule(Q, (s * .082, -.01, 1.7), (s * .1, -.02, 1.5), .038, .046), .012)
        if head in ('helmet', 'plume'): f = np.minimum(f, ball(Q, (0, .0, 1.73), (.105, .125, .105))); f = np.minimum(f, disc(Q, (0, .01, 1.7), .15, .012, .03))
        if head == 'plume': f = melt(f, ball(Q, (0, -.06, 1.86), (.025, .13, .09)), .02)
        if head == 'brim': f = np.minimum(f, ball(Q, (0, .0, 1.76), (.1, .11, .1))); f = np.minimum(f, disc(Q, (0, .0, 1.735), .2, .016, .02, .1, .03))
        if head == 'cap': f = np.minimum(f, ball(Q, (0, -.01, 1.77), (.128, .14, .06))); f = np.minimum(f, ball(Q, (0, .13, 1.73), (.08, .06, .014)))
        if head == 'crown': f = np.minimum(f, np.maximum(np.hypot(Q[..., 0], Q[..., 1] - .01) - .115, np.abs(Q[..., 2] - 1.77) - .05))
        return melt(f, extra(X), .015) if extra else f
    w = .62 * max(1, broad)
    hi = max([1.95, *[p[2] + .1 for a in arms for p in a]]); V, T = thinned(*surface(field, (-w, -.5, -.02), (w, .6, hi), step), n); return V, T


def cast(field, box, n, step=0.02): return thinned(*surface(field, *box, step), n)


def stand(t, part, M, u, v, y, h, face, col, tall=1.8, crease=0.6, lit=None):
    """A figure into a Turn's kit (or a Kit's frame: anything with P, D and k); face: the way it looks (u, v); lit(z) -> how bright its colour is at that height."""
    V, T = M; k = h / tall; l = math.hypot(*face); fu, fv = face[0] / l, face[1] / l
    W = np.c_[u + (V[:, 0] * -fv + V[:, 1] * fu) * k, v + (V[:, 0] * fu + V[:, 1] * fv) * k, y + V[:, 2] * k]
    fn = np.cross(W[T[:, 2]] - W[T[:, 0]], W[T[:, 1]] - W[T[:, 0]]); vn = np.zeros_like(W)
    for i in range(3): np.add.at(vn, T[:, i], fn)
    vn /= np.maximum(np.linalg.norm(vn, axis=1), 1e-9)[:, None]; fu_ = fn / np.maximum(np.linalg.norm(fn, axis=1), 1e-9)[:, None]
    c = soft(col); D = getattr(t, 'D', lambda q: q); P = getattr(t, 'P', lambda a, b: (a, b)); K = getattr(t, 'k', t); first = len(K.f)
    for f, g in zip(T, fu_):
        ns = [vn[i] if float(vn[i] @ g) > crease else g for i in f]
        K._smooth(part, [(*P(float(W[i, 0]), float(W[i, 1])), float(W[i, 2])) for i in f], [D(tuple(map(float, q))) for q in ns], [c if lit is None else tuple(min(1, q * lit(float(V[i, 2]))) for q in c) for i in f])
    for f in K.f[first:]: f.uv = [((p[0] + p[2]) * 0.72, p[1] + 0.3 * (p[0] - p[2])) for p in f.p]      # (one way round the whole body, so its triangles share their corners)
    for f in K.f[first:]: f.lift = 0.06 * k * 1.8                       # (its shade asked from a little off its small faces: they shut one another off)


def at(u, v, y, h, face, p, tall=1.8):
    """Where a point p of a figure's own frame lies once it stands there."""
    k = h / tall; l = math.hypot(*face); fu, fv = face[0] / l, face[1] / l; return (u + (p[0] * -fv + p[1] * fu) * k, v + (p[0] * fu + p[1] * fv) * k, y + p[2] * k)


def lion(n=700):
    """A lion that sits up, holding a shield before it: 1.3 m from its seat to its mane's top."""
    def field(P):
        f = ball(P, (0, -.12, .3), (.24, .3, .28)); f = melt(f, ball(P, (0, .0, .66), (.2, .19, .36)), .1); f = melt(f, ball(P, (0, .04, 1.02), (.23, .2, .26)), .06)
        f = melt(f, ball(P, (0, .17, 1.05), (.13, .19, .16)), .02); f = melt(f, ball(P, (0, .36, .985), (.09, .11, .07)), .02); f = melt(f, ball(P, (0, .34, 1.07), (.045, .12, .05)), .02)
        for i in range(9): a = math.pi * (i / 8 * 1.5 - .25); f = melt(f, ball(P, (.2 * math.cos(a), .05, 1.05 + .2 * math.sin(a)), (.085, .1, .085)), .012)       # (its mane in locks)
        for s in (-1, 1): f = np.maximum(f, -ball(P, (s * .075, .35, 1.1), (.035, .06, .025)))
        for s in (-1, 1): f = melt(f, capsule(P, (s * .15, .1, .72), (s * .17, .28, .1), .075, .05), .04); f = melt(f, ball(P, (s * .19, .33, .05), (.07, .1, .05)), .02); f = melt(f, ball(P, (s * .26, .02, .17), (.09, .24, .16)), .04); f = np.minimum(f, ball(P, (s * .13, .17, 1.23), (.045, .04, .055)))
        return melt(f, capsule(P, (.2, -.36, .1), (.3, .0, .06), .04), .03)
    return cast(field, ((-.5, -.55, -.02), (.5, .5, 1.36)), n, .026)
