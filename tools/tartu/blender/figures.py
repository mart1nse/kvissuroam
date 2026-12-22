"""Cast figures for Tartu's statues: a body as a field of distances (rounded limbs, cloth, hats, melted into one another),
its surface taken with surface nets and thinned in Blender. kit.py uses it for the two writers on Vallikraavi.

A figure's own frame: x to its right as it looks out (+y ahead of it, z up), the origin on the seat between its hips, metres.
"""
import math

import bpy
import numpy as np

v3 = lambda *p: np.array(p, np.float32)


def capsule(P, a, b, ra, rb=None, flat=None):
    """A limb from a to b, its radius going from ra to rb; flat (x, y, z): how much each way is squeezed about it."""
    rb = ra if rb is None else rb
    a, b = v3(*a), v3(*b)
    s = v3(*(flat or (1, 1, 1)))
    d = (b - a) / s
    q = (P - a) / s
    t = np.clip(q @ d / max(1e-9, float(d @ d)), 0, 1)
    return (np.linalg.norm(q - t[..., None] * d, axis=-1) - (ra + (rb - ra) * t)) * float(min(s))


def ball(P, c, r, turn=0.0, lean=0.0):
    """An egg with its three half sizes r, turned about the upright and leaned forward."""
    q = P - v3(*c)
    if turn:
        k, s = math.cos(turn), math.sin(turn)
        q = np.stack([q[..., 0] * k + q[..., 1] * s, -q[..., 0] * s + q[..., 1] * k, q[..., 2]], -1)
    if lean:
        k, s = math.cos(lean), math.sin(lean)
        q = np.stack([q[..., 0], q[..., 1] * k + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * k], -1)
    r = v3(*r)
    n = np.linalg.norm(q / r, axis=-1)
    return (n - 1) * n / np.maximum(np.linalg.norm(q / (r * r), axis=-1), 1e-6)


def disc(P, c, r, h, dip=0.0, lean=0.0, wave=0.0):
    """A hat's brim: a round sheet of half height h, its rim dipping before and behind and curling up at the sides."""
    q = P - v3(*c)
    if lean:
        k, s = math.cos(lean), math.sin(lean)
        q = np.stack([q[..., 0], q[..., 1] * k + q[..., 2] * s, -q[..., 1] * s + q[..., 2] * k], -1)
    d = np.hypot(q[..., 0], q[..., 1])
    a = np.arctan2(q[..., 0], q[..., 1])
    z = q[..., 2] + (d / r) ** 2 * (dip * np.cos(2 * a) - wave)
    return np.maximum(d - r, np.abs(z) - h) * 0.8


def melt(a, b, k):
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b + (a - b) * h - k * h * (1 - h)


def cut(a, b, k):
    return -melt(-a, b, k)


def surface(field, lo, hi, step):
    """The nought surface of field(P) in a box, as (corners, quads): naive surface nets."""
    ax = [np.arange(lo[i], hi[i] + step, step, dtype=np.float32) for i in range(3)]
    P = np.stack(np.meshgrid(*ax, indexing='ij'), -1)
    F = field(P)
    I = F < 0
    n = [s - 1 for s in F.shape]
    total, count = np.zeros((*n, 3), np.float32), np.zeros(n, np.float32)
    at = lambda o: tuple(slice(o[i], o[i] + n[i]) for i in range(3))
    for axis in range(3):
        for u in (0, 1):
            for v in (0, 1):
                o = [0, 0, 0]; o[(axis + 1) % 3], o[(axis + 2) % 3] = u, v
                e = list(o); e[axis] = 1
                f0, f1 = F[at(o)], F[at(e)]
                hit = (f0 < 0) != (f1 < 0)
                t = np.where(hit, f0 / np.where(hit, f0 - f1, 1), 0)
                p = np.zeros((*n, 3), np.float32)
                for i in range(3): p[..., i] = o[i]
                p[..., axis] += t
                total += p * hit[..., None]; count += hit
    cell = count > 0
    idx = np.full(n, -1, np.int64); idx[cell] = np.arange(cell.sum())
    base = np.stack(np.meshgrid(*[np.arange(x) for x in n], indexing='ij'), -1)[cell]
    verts = (base + total[cell] / count[cell][:, None]) * step + v3(*lo)
    quads = []
    for axis in range(3):
        a, b = (axis + 1) % 3, (axis + 2) % 3
        s = [slice(1, n[i]) for i in range(3)]; s[axis] = slice(0, n[axis])
        e = list(s); e[axis] = slice(1, n[axis] + 1)
        i0, i1 = I[tuple(s)], I[tuple(e)]
        g = np.argwhere(i0 != i1); inside = i0[i0 != i1]
        off = np.array([1, 1, 1]); off[axis] = 0
        c = g + off
        da, db = np.eye(3, dtype=int)[a], np.eye(3, dtype=int)[b]
        q = np.stack([idx[tuple((c - x).T)] for x in (da + db, db, 0 * da, da)], -1)
        q[~inside] = q[~inside][:, ::-1]
        quads.append(q)
    return verts, np.concatenate(quads)


def thinned(verts, quads, triangles):
    """The surface as a mesh of about so many triangles, its corners evened a touch first."""
    me = bpy.data.meshes.new('f'); me.from_pydata(verts.tolist(), [], quads.tolist()); me.update()
    ob = bpy.data.objects.new('f', me); bpy.context.scene.collection.objects.link(ob)
    m = ob.modifiers.new('s', 'SMOOTH'); m.factor = 0.4; m.iterations = 2
    m = ob.modifiers.new('d', 'DECIMATE'); m.ratio = min(1.0, triangles / (len(quads) * 2))
    ev = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()); em = ev.to_mesh()
    em.calc_loop_triangles()
    V = np.array([tuple(p.co) for p in em.vertices], np.float32)
    T = np.array([tuple(t.vertices) for t in em.loop_triangles])
    _, once = np.unique(np.sort(T, 1), axis=0, return_index=True)            # (thinning can leave a face twice, back to back)
    T = T[np.sort(once)]
    ev.to_mesh_clear(); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)
    return V, T


def cast(k, to, layers, triangles, place, step=0.009, box=((-0.42, -0.3, -0.5), (0.42, 0.92, 1.04))):
    """The figure into a kit's piece. layers: [(colour, function P -> distance)]: what they are all of one casting, each its own
    colour where it lies outermost. place((x, y, z)) -> (u, v, y)."""
    field = lambda P: np.minimum.reduce([f(P) for _, f in layers])
    V, T = thinned(*surface(field, *box, step), triangles)
    mid = V[T].mean(1)
    which = np.argmin(np.stack([f(mid) for _, f in layers]), 0)
    nor = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    zero = np.array(place((0, 0, 0)))
    for i, (col, _) in enumerate(layers):
        t = T[which == i]
        if not len(t): continue
        used, inv = np.unique(t, return_inverse=True)
        k.parts[to].append(('smooth', ([tuple(map(float, place(V[j]))) for j in used], [tuple(map(int, f)) for f in inv.reshape(-1, 3)],
                                       [tuple(map(float, np.array(place(o)) - zero)) for o in nor[which == i]]), col))


# ------------------------------------------------------------------ two writers on one bench (Vallikraavi; src/race/valli.js)
# Oscar Wilde and Eduard Vilde by Tiiu Kirsipuu (1999): men of the 1890s in long coats, one with his cane, the other with his
# hands folded over his knee. Modelled from the game's own first shapes and what is written of them: a likeness of the pose, not a copy.
COAT, CLOTH, SKIN, HAT, SHOE, LINEN = 0x6d5842, 0x5c4a38, 0x927250, 0x54432f, 0x4a3b2c, 0x836a4b


def folds(P, d, k=0.006, f=38.0, slant=0.6):
    """Cloth: shallow creases running down and across."""
    return d + k * np.sin(P[..., 0] * f + P[..., 2] * f * slant + 2.2 * np.sin(P[..., 1] * 17 + P[..., 2] * 9))


def head(P, at, turn, beard=False, hair=False):
    """Head and neck at the top of the spine, turned; the face looks along +y before it."""
    q = head_frame(P, at, turn)
    skull = ball(q, (0, -0.012, 0.045), (0.077, 0.096, 0.095))
    face = melt(skull, ball(q, (0, 0.03, -0.03), (0.06, 0.066, 0.09)), 0.03)                                # cheeks and jaw
    face = melt(face, ball(q, (0, 0.068, -0.088), (0.026, 0.024, 0.022)), 0.03)                               # chin
    face = melt(face, capsule(q, (-0.036, 0.078, 0.036), (0.036, 0.078, 0.036), 0.011), 0.02)                 # brow
    face = cut(face, np.minimum(ball(q, (-0.031, 0.094, 0.012), (0.018, 0.017, 0.012)), ball(q, (0.031, 0.094, 0.012), (0.018, 0.017, 0.012))), 0.012)
    face = melt(face, capsule(q, (0, 0.085, 0.026), (0, 0.112, -0.022), 0.009, 0.0145), 0.012)                # nose
    face = melt(face, np.minimum(ball(q, (-0.079, 0.0, 0.0), (0.012, 0.022, 0.034), 0.4), ball(q, (0.079, 0.0, 0.0), (0.012, 0.022, 0.034), -0.4)), 0.008)
    lips = capsule(q, (-0.02, 0.09, -0.052), (0.02, 0.09, -0.052), 0.0085)
    face = melt(face, lips, 0.012)
    face = melt(face, capsule(q, (0, -0.02, -0.06), (0, -0.045, -0.2), 0.054, 0.062), 0.03)                   # neck
    more = np.full(P.shape[:-1], 9.0, np.float32)
    if beard:
        more = melt(capsule(q, (-0.012, 0.098, -0.04), (-0.05, 0.078, -0.052), 0.0125, 0.007), capsule(q, (0.012, 0.098, -0.04), (0.05, 0.078, -0.052), 0.0125, 0.007), 0.012)
        b = capsule(q, (0, 0.066, -0.09), (0, 0.092, -0.175), 0.046, 0.014)
        b = melt(b, np.minimum(capsule(q, (-0.066, 0.012, -0.02), (-0.034, 0.055, -0.095), 0.014, 0.03), capsule(q, (0.066, 0.012, -0.02), (0.034, 0.055, -0.095), 0.014, 0.03)), 0.03)
        more = np.minimum(more, b + 0.0018 * np.sin(q[..., 0] * 260 + 3 * np.sin(q[..., 2] * 60)))
    if hair:                                            # combed from the middle, to the collar
        h = melt(ball(q, (-0.05, -0.03, 0.0), (0.056, 0.085, 0.118)), ball(q, (0.05, -0.03, 0.0), (0.056, 0.085, 0.118)), 0.03)
        h = np.maximum(h, q[..., 1] - 0.048 - 0.35 * np.abs(q[..., 0]))
        more = np.minimum(more, h + 0.0028 * np.sin(q[..., 2] * 95 + 26 * np.abs(q[..., 0]) + 2 * np.sin(q[..., 1] * 45)))
    else:
        h = np.maximum(ball(q, (0, -0.022, 0.03), (0.083, 0.099, 0.1)), q[..., 1] - 0.03 - 0.3 * np.maximum(0, q[..., 2]))
        more = np.minimum(more, np.maximum(h, -q[..., 2] - 0.075))
    return face, more


def hand(P, wrist, to, r=0.026, spread=0.02, side=(1, 0, 0)):
    """A palm from the wrist and four fingers together, a thumb at its side."""
    a, b, s = v3(*wrist), v3(*to), v3(*side)
    d = b - a; L = float(np.linalg.norm(d)); d /= L
    m = a + d * L * 0.5
    h = capsule(P, a, m, r * 0.85, r)
    for i in range(4):
        o = s * (i - 1.5) * spread * 0.72
        h = melt(h, capsule(P, m + o * 0.8, b + o - d * abs(i - 1.3) * 0.009, r * 0.42, r * 0.3), 0.008)
    return melt(h, capsule(P, a + d * L * 0.2 + s * r * 0.8, a + d * L * 0.62 + s * r * 1.7, r * 0.42, r * 0.34), 0.01)


def shoe(P, ankle, toe):
    a, t = v3(*ankle), v3(*toe)
    d = t - a; d /= np.linalg.norm(d)
    s = capsule(P, a, a - v3(0, 0, 0.045) + d * 0.01, 0.043, 0.046)
    s = melt(s, capsule(P, a - v3(0, 0, 0.055) + d * 0.02, t, 0.043, 0.034), 0.04)
    return melt(s, capsule(P, a - v3(0, 0, 0.058) - d * 0.035, a - v3(0, 0, 0.06), 0.038), 0.02)


def torso(P, lean, wide, belly=0.0):
    """A coat over chest, shoulders and seat; lean: how far the shoulders stand before the hips."""
    c = ball(P, (0, 0.0, 0.13), (0.185 + belly * 0.4, 0.15 + belly, 0.17))
    c = melt(c, ball(P, (0, lean * 0.6, 0.36), (wide * 0.92, 0.135 + belly * 0.4, 0.24)), 0.08)
    c = melt(c, capsule(P, (-wide * 0.78, lean, 0.52), (wide * 0.78, lean, 0.52), 0.074), 0.07)
    return melt(c, capsule(P, (0, lean, 0.53), (0, lean + 0.01, 0.6), 0.09, 0.07), 0.05)


def sleeve(P, shoulder, elbow, wrist, r=0.062):
    return melt(capsule(P, shoulder, elbow, r * 1.12, r * 0.9), capsule(P, elbow, wrist, r * 0.88, r * 0.72), 0.03)


def lapels(P, lean, wide, front):
    """The coat's turned edges from the neck down to the belly, a line each side."""
    n = np.minimum(capsule(P, (-0.062, lean + 0.062, 0.6), (-0.03, front, 0.27), 0.02, 0.012, (1.5, 0.7, 1)), capsule(P, (0.062, lean + 0.062, 0.6), (0.03, front, 0.27), 0.02, 0.012, (1.5, 0.7, 1)))
    return melt(n, capsule(P, (-0.075, lean - 0.03, 0.612), (0.075, lean - 0.03, 0.612), 0.026), 0.03)


def wilde():
    lean, wide = 0.015, 0.205
    cane = ((-0.3, 0.47, -0.45), (-0.255, 0.4, 0.33))
    def coat(P):
        c = torso(P, lean, wide, 0.022)
        c = melt(c, sleeve(P, (-0.2, lean, 0.505), (-0.3, 0.13, 0.27), (-0.262, 0.345, 0.335)), 0.035)          # to the cane
        c = melt(c, sleeve(P, (0.2, lean, 0.505), (0.31, 0.05, 0.24), (0.215, 0.29, 0.31)), 0.035)               # the hand that talks
        for x in (-1, 1): c = melt(c, capsule(P, (x * 0.16, -0.06, 0.045), (x * 0.215, 0.24, 0.02), 0.075, 0.05, (0.8, 1, 0.75)), 0.05)      # its skirts over the bench
        for x in (-1, 1): c = melt(c, capsule(P, (x * 0.165, 0.1, 0.07), (x * 0.17, 0.33, 0.045), 0.085, 0.07, (0.6, 1, 0.9)), 0.04)
        return np.minimum(folds(P, c), lapels(P, lean, wide, 0.158))
    def legs(P):
        # one leg over the other
        a = melt(capsule(P, (-0.1, 0.03, 0.085), (-0.085, 0.45, 0.085), 0.086, 0.064), capsule(P, (-0.085, 0.45, 0.085), (-0.1, 0.44, -0.33), 0.062, 0.05), 0.03)
        b = melt(capsule(P, (0.1, 0.03, 0.1), (-0.02, 0.46, 0.205), 0.086, 0.066), capsule(P, (-0.02, 0.46, 0.205), (-0.15, 0.655, -0.1), 0.062, 0.05), 0.03)
        return folds(P, melt(a, b, 0.012), 0.005, 30)
    def linen(P):
        w = ball(P, (0, 0.105, 0.44), (0.05, 0.05, 0.13))
        tie = np.minimum(ball(P, (-0.026, 0.128, 0.575), (0.03, 0.018, 0.02), 0, 0.2), ball(P, (0.026, 0.128, 0.575), (0.03, 0.018, 0.02), 0, 0.2))
        return np.minimum(w, np.minimum(tie, capsule(P, (0, 0.07, 0.61), (0, 0.055, 0.63), 0.058, 0.055)))
    at = (0, 0.045, 0.775)
    return [(COAT, coat), (CLOTH, legs), (LINEN, linen),
            (SHOE, lambda P: np.minimum(shoe(P, (-0.1, 0.44, -0.355), (-0.115, 0.6, -0.425)), shoe(P, (-0.165, 0.675, -0.13), (-0.2, 0.83, -0.17)))),
            (SKIN, lambda P: np.minimum(np.minimum(head(P, at, -0.5)[0], hand(P, (0.205, 0.315, 0.318), (0.135, 0.43, 0.375), side=(0.5, 0.45, 0.6))),
                                        melt(ball(P, (-0.257, 0.405, 0.345), (0.036, 0.045, 0.03)), capsule(P, (-0.262, 0.345, 0.335), (-0.257, 0.4, 0.34), 0.024), 0.02))),
            (HAT, lambda P: np.minimum(head(P, at, -0.5, hair=True)[1], hat(P, at, -0.5, 0.185, 0.115, 0.02))),
            (LINEN, lambda P: np.minimum(capsule(P, *cane, 0.0125, 0.0125), ball(P, (-0.254, 0.397, 0.352), (0.024, 0.024, 0.024))))]


def hat(P, at, turn, r, tall, curl, dent=True):
    q = head_frame(P, at, turn)
    crown = np.maximum(capsule(q, (0, -0.014, 0.075), (0, -0.018, 0.075 + tall), 0.093, 0.079, (0.92, 1.12, 1)), -(q[..., 2] - 0.07))
    crown = np.maximum(crown, q[..., 2] - (0.085 + tall) - (0.02 if dent else 0) * np.abs(q[..., 0]) / 0.05)
    band = np.maximum(capsule(q, (0, -0.014, 0.08), (0, -0.014, 0.1), 0.0965, 0.0955, (0.92, 1.12, 1)), np.abs(q[..., 2] - 0.093) - 0.013)
    return np.minimum(melt(crown, disc(q, (0, -0.014, 0.078), r, 0.0115, -0.018, 0.06, curl), 0.012), band)


def head_frame(P, at, turn):
    k, s = math.cos(turn), math.sin(turn)
    q = P - v3(*at)
    return np.stack([q[..., 0] * k - q[..., 1] * s, q[..., 0] * s + q[..., 1] * k, q[..., 2]], -1)


def vilde():
    lean, wide = 0.05, 0.195
    def coat(P):
        c = torso(P, lean, wide)
        c = melt(c, sleeve(P, (-0.19, lean, 0.505), (-0.275, 0.17, 0.25), (-0.075, 0.375, 0.235)), 0.035)
        c = melt(c, sleeve(P, (0.19, lean, 0.505), (0.285, 0.16, 0.25), (0.085, 0.385, 0.23)), 0.035)
        for x in (-1, 1): c = melt(c, capsule(P, (x * 0.15, -0.06, 0.04), (x * 0.2, 0.26, 0.025), 0.072, 0.05, (0.8, 1, 0.75)), 0.05)
        for x in (-1, 1): c = melt(c, capsule(P, (x * 0.155, 0.1, 0.07), (x * 0.16, 0.36, 0.045), 0.085, 0.07, (0.6, 1, 0.9)), 0.04)
        return np.minimum(folds(P, c, 0.006, 34, -0.5), lapels(P, lean, wide, 0.172))
    def legs(P):
        a = melt(capsule(P, (0.1, 0.03, 0.085), (0.095, 0.46, 0.085), 0.084, 0.063), capsule(P, (0.095, 0.46, 0.085), (0.105, 0.42, -0.33), 0.061, 0.05), 0.03)
        b = melt(capsule(P, (-0.1, 0.03, 0.085), (-0.1, 0.46, 0.09), 0.084, 0.063), capsule(P, (-0.1, 0.46, 0.09), (-0.12, 0.5, -0.33), 0.061, 0.05), 0.03)
        return folds(P, melt(a, b, 0.012), 0.005, 30)
    linen = lambda P: np.minimum(ball(P, (0, 0.13, 0.46), (0.045, 0.045, 0.12)), np.minimum(ball(P, (0, 0.142, 0.575), (0.017, 0.018, 0.022)), capsule(P, (0, 0.09, 0.61), (0, 0.075, 0.632), 0.056, 0.053)))
    at = (0, 0.085, 0.755)
    return [(COAT, coat), (CLOTH, legs), (LINEN, linen),
            (SHOE, lambda P: np.minimum(shoe(P, (0.105, 0.42, -0.355), (0.13, 0.58, -0.425)), shoe(P, (-0.12, 0.5, -0.355), (-0.16, 0.655, -0.425)))),
            (SKIN, lambda P: np.minimum(head(P, at, 0.45)[0], melt(hand(P, (-0.06, 0.39, 0.235), (0.05, 0.425, 0.205), side=(0.2, -0.2, 0.9)), hand(P, (0.07, 0.4, 0.232), (-0.045, 0.45, 0.2), side=(-0.2, -0.2, 0.9)), 0.008))),
            (HAT, lambda P: np.minimum(head(P, at, 0.45, beard=True)[1], hat(P, at, 0.45, 0.158, 0.1, 0.045, False)))]


def seated(turn, u, v, y):
    """Where a figure's points stand in the kit's frame: at (u, v) on a seat y up, turned from straight ahead (+v) towards +u."""
    c, s = math.cos(turn), math.sin(turn)
    return lambda p: (u - p[0] * c + p[1] * s, v + p[0] * s + p[1] * c, y + p[2])
