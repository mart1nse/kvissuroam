"""How a shape of Biķernieki's takes its look out of the one rendered picture (gear.py; Martin, 30 Dec 2026: "redo them with high immersion and quality in
blender. aim for the same realism as was with th erx inner corner tires and grass"). The part is `rxgear`, its uv places in that picture, a corner's colour paints it.

    put      one smooth face with its places in the picture        skin    a grid of them over a surface P(a, b), its normals found from it (cloth, a flag)
    pipe     a round pipe with a row wound along it                 card    a flat face that shows one CELL
    slab     a box of a row, its long way along the row             dress   a whole model's plain `paint`, `wood` and `concrete`, face by face"""
from bik import *
import gear
from gear import CELLS, ROWS, cell, row, tall

parts.GRAIN['rxgear'] = 1.0
GAIN = 1.25                                                        # (how light the game's paint for it is: src/world/riga/bikturf.js)
# what each is on average, as light: a corner's colour is made good for it, so a thing is as light as its colour says
MEAN = {k: tuple(parts.lin(x / 255) for x in v) for k, v in dict(metal=(221, 217, 210), zinc=(194, 197, 199), planks=(154, 145, 133), crete=(175, 170, 160), weave=(233, 231, 224), plastic=(226, 223, 218), louvre=(196, 193, 187),
        roof=(235, 233, 228), door=(221, 218, 211), crate=(195, 191, 184), bag=(193, 187, 174), foot=(185, 178, 168), horn=(197, 195, 190)).items()}
OWN = (1 / GAIN,) * 3                                              # (a print's own colours)
def tint(name, col, k=1.0): c = soft(col) if isinstance(col, int) else col; m = MEAN.get(name, (1, 1, 1)); return tuple(min(1.0, k * a / (b * GAIN)) for a, b in zip(c, m))


def put(k, pts, nors, cols, uvs, lit=False):
    n = len(k.f); k._smooth('rxgear', list(pts), list(nors), list(cols))
    if len(k.f) == n: return
    f = k.f[-1]; f.lit = lit; q = pts[0]; same = all(abs(a - b) < 1e-9 for a, b in zip(f.p[0], (q[0], q[2] - k.y0, q[1]))); f.uv = list(uvs) if same else list(uvs)[::-1]


def skin(k, P, nu, nv, out, U, col, lit=False):
    """P(a, b) -> (u, v, y), a and b 0 to 1; U(a, b) its place in the picture; col a tint or a function of a, b; out: roughly how it looks."""
    e = 0.02; O = Vector(out)
    def N(a, b): p, q, r, s = (Vector(P(*x)) for x in ((max(0, a - e), b), (min(1, a + e), b), (a, max(0, b - e)), (a, min(1, b + e)))); n = (q - p).cross(s - r); n = n.normalized() if n.length > 1e-9 else O; return tuple(n if n.dot(O) > 0 else -n)
    for i in range(nu):
        for j in range(nv):
            q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]; pts = [P(*x) for x in q]
            if min((Vector(pts[2]) - Vector(pts[3])).length, 1) < 1e-4: q, pts = q[:3], pts[:3]
            put(k, pts, [N(*x) for x in q], [col(*x) if callable(col) else col for x in q], [U(*x) for x in q], lit)


def pipe(k, path, r, col, name='zinc', n=6, at=0.0, caps=False):
    """A round pipe through path; r a figure or one a point; col a colour (own=OWN)."""
    P = [Vector(p) for p in path]; m = len(P); r = r if isinstance(r, (list, tuple)) else [r] * m; c = col if isinstance(col, tuple) else tint(name, col); rings, s, L = [], [], at
    for i, p in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); ref = Vector((1, 0, 0)) if abs(d[2]) > 0.8 else Vector((0, 0, 1)); a = (ref - d * ref.dot(d)).normalized(); b = a.cross(d)
        if i: L += (p - P[i - 1]).length
        s.append(L / ROWS[name][2]); rings.append([(p + (a * math.cos(q) + b * math.sin(q)) * r[i], a * math.cos(q) + b * math.sin(q)) for q in (2 * math.pi * (j + 0.5) / n for j in range(n))])
    w = min(1.0, 2 * math.pi * max(r) / tall(name)); t0 = (at * 7.3 + path[0][0] * 3.1 + path[0][1] * 1.7) % 1 * (1 - w)
    T = lambda j: t0 + w * (1 - abs(1 - 2 * j / n))                 # (there and back again, so it has no seam)
    for i in range(m - 1):
        for j in range(n):
            q = [(i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)]; put(k, [tuple(rings[a][b % n][0]) for a, b in q], [tuple(rings[a][b % n][1]) for a, b in q], [c] * 4, [row(name, s[a], T(b)) for a, b in q])
    if caps:
        for ring, d in ((rings[0], P[0] - P[1]), (rings[-1], P[-1] - P[-2])):
            for j in range(1, n - 1): put(k, [tuple(ring[x][0]) for x in (0, j, j + 1)], [tuple(d)] * 3, [c] * 3, [row(name, 0.1 + 0.01 * x, 0.5) for x in (0, 1, 2)])


def card(k, name, a, b, c, d, out, col=OWN, lit=False):
    """The cell on the face whose corners are, as one reads it, its lower left, lower right, upper right, upper left."""
    put(k, [a, b, c, d], [out] * 4, [col if isinstance(col, tuple) else tint(name, col)] * 4, [cell(name, 0, 1), cell(name, 1, 1), cell(name, 1, 0), cell(name, 0, 0)], lit)


def front(k, name, u0, u1, y0, y1, v=0.0, col=OWN): card(k, name, (u1, v, y0), (u0, v, y0), (u0, v, y1), (u1, v, y1), FRONT, col)      # (+u is the left hand of whoever looks at it)


def slab(k, name, u0, u1, v0, v1, y0, y1, col, skip='b'):
    n = len(k.f); k.box('paint', u0, u1, v0, v1, y0, y1, col, skip=skip); dress(k, {'paint': name}, n)


def bagof(k, u, v, y, w, d, h, yaw=0.0, col=0xb3a68c):
    """A sandbag that lies flat, sagging over its ends."""
    c, s = math.cos(yaw), math.sin(yaw); X = lambda a, b, z: (u + a * c - b * s, v + a * s + b * c, z)
    def P(a, b): x, z = a * 2 - 1, b * 2 - 1; e = max(0.0, 1 - max(abs(x), abs(z)) ** 4) ** 0.5; return X(x * w / 2, z * d / 2, y + 0.012 + h * e * (0.86 + 0.14 * math.cos(3 * x)))
    skin(k, P, 6, 4, UP, lambda a, b: cell('bag', a, b), tint('bag', col))


def dress(k, names=None, start=0, grey=True, pick=None):
    """The plain faces from `start` on take a row each: which part takes which (`names`; grey round pipes are zinc). Faces that lie in one plane and touch are one panel."""
    names = names or {'paint': 'metal', 'wood': 'planks', 'concrete': 'crete'}; todo = [f for f in k.f[start:] if f.part in names and not f.lit]; kind = {id(f): (pick and pick(f)) or names[f.part] for f in todo}; todo = [f for f in todo if kind[id(f)] != 'plain']; flat_ = [f for f in todo if not f.smooth]; up = {}
    def root(a):
        while up.setdefault(a, a) != a: up[a] = up[up[a]]; a = up[a]
        return a
    key = {}
    for f in flat_:
        pl = (kind[id(f)], *(round(x, 2) + 0.0 for x in f.n), round(sum(a * b for a, b in zip(f.n, f.p[0])), 2)); ids = [(pl, *(round(q, 3) for q in p)) for p in f.p]; key[id(f)] = ids[0]
        for a in ids[1:]: up[root(a)] = root(ids[0])
    groups = {}
    for f in flat_: groups.setdefault(root(key[id(f)]), []).append(f)
    def lay(fs, own):
        n = fs[0].n; h = math.hypot(n[0], n[2]); a = (n[2] / h, 0.0, -n[0] / h) if h > 0.3 else (1.0, 0.0, 0.0)
        if own: f = fs[0]; e = max(((tuple(y - x for x, y in zip(p, q))) for p, q in zip(f.p, f.p[1:] + f.p[:1])), key=lambda d: sum(x * x for x in d)); l = math.sqrt(sum(x * x for x in e)) or 1; a = tuple(x / l for x in e); a = a if max(a, key=abs) > 0 else tuple(-x for x in a)
        b = (n[1] * a[2] - n[2] * a[1], n[2] * a[0] - n[0] * a[2], n[0] * a[1] - n[1] * a[0]); D = lambda p, q: sum(x * y for x, y in zip(p, q)); A, B = [D(p, a) for f in fs for p in f.p], [D(p, b) for f in fs for p in f.p]
        if not own and max(B) - min(B) > max(A) - min(A): a, b, A, B = b, a, B, A
        f = fs[0]; name = kind[id(f)]; g = sum(f.c[0]) / 3; light = max(f.c[0]) - min(f.c[0])
        if grey and name == 'metal' and own and light < 0.16 * max(f.c[0]) + 0.01 and 0.16 < g < 0.75: name = 'zinc'
        w = max(max(B) - min(B), 1e-6); H = tall(name); sc = 1 / max(w, H); room = 1 - w * sc; t0 = room * ((min(B) * 1.37 + min(A) * 0.61 + 9.7) % 1); m = MEAN.get(name, (1, 1, 1)); L = ROWS[name][2]; mid = (min(A) + max(A)) * 3.1 % 1 if not own else 0.0
        for f in fs: f.uv = [row(name, D(p, a) / L + mid, t0 + (D(p, b) - min(B)) * sc) for p in f.p]; f.c = [tuple(min(1.0, q / (x * GAIN)) for q, x in zip(c, m)) for c in f.c]; f.part = 'rxgear'
    for fs in groups.values(): lay(fs, False)
    for f in todo:
        if f.smooth: lay([f], True)
    return k


def wear(k, name):
    """The circuit's own things (posts.py, pit.py, more.py, fences.py, back.py, stands.py): worn paint, zinc for grey pipes, old boards; black rubber stays rubber, leaves stay leaves."""
    CLOTH = name.startswith(('cloth', 'flagpole', 'disc', 'backboard')); SOFT = name.startswith(('cone', 'stake', 'neonstake', 'crowdbar', 'tyre'))
    def pick(f):
        r, g, b = f.c[0]; hi, lo = max(f.c[0]), min(f.c[0]); sat = (hi - lo) / (hi + 1e-6)
        if f.part in ('wood', 'boards'): return 'planks'
        if g >= hi - 1e-6 and sat > 0.42 and hi < 0.4 and not name.startswith(('greengate', 'garagerow')): return 'plain'      # leaves, moss
        if hi < 0.07 and sat < 0.5: return 'plastic'                    # rubber, a dark pane
        if CLOTH and (sat > 0.25 or not f.smooth): return 'weave'
        if SOFT: return 'plastic'
        if name.startswith(('stump', 'stonepile', 'sod', 'chips', 'tunnel', 'grating', 'scrape', 'spill', 'rusthole')): return 'plain' if name.startswith(('sod', 'stump', 'scrape', 'spill', 'rusthole')) else 'crete'
    return dress(k, {'paint': 'metal', 'wood': 'planks', 'rust': 'metal', 'boards': 'planks'}, pick=pick)
