"""Biķernieki's marshals' places, boards and whatever else stands singly beside the lap (Martin, 24 Dec 2026: "go frame by frame to add all the
details in blender, as much as you can see"), as street photographs and the two recordings show them (looked at only):

    /path/to/python-with-bpy tools/riga/bikernieki/blender/posts.py [names]        -> public/data/riga/bake/bikposts.bin

v = 0 is the face towards the track (a shelter's front posts, a board's face), y = 0 the ground. Seen from the track +u is the LEFT hand, so
letters run along -u. Everything that hangs on a fence has its height built in. Most have a <name>far.
  barrel, barreltwo, barrelmoss   the usual marshals' post: a vault of thin sheet on four square posts, open all round, its arch to the track; 2.5 x 2.4 m
  plate8B .. plate16     its number, a red box plate under the rail of the fence before it: the track's outline over a white number
  plate13                the one on a stake of its own; plateold a faded one without a number
  longshed, longshedb    the long flat shelters on thin grey posts beside the old straight, 10.2 x 5.6 and 10 x 4.2 m; bigshed the one on the
                         right that reaches out over the fence, 10 x 6 m (sizes by the laser flight)
  chequer                the high red and white board on its posts; chequerred the other one, gone to plain coral
  cloth2010 .. cloth2023, clothwhat, clothname     the white cloths of the years on the dark red fence before the finish straight, a bay of 2.45 m each
                         (its post on the viewer's left; clothname has one at both ends): a grey line where a name stood, the year, a car from the side
  disc, backboard        a round red sign on its post; a white board in the brown frame behind that fence
  campole                a white pole with two pale square boxes and a T arm; camdome the like on a tripod on the low hut's roof, a dome on top
  trestle, maroonrail, crowdbar, rustgate       what stands where the white wall ends before the straight
  netboard, arrowsign, whiteplate               small signs on the fences
  signal                 the light panel after the start
  darkhut, lowhut        the hut with the turquoise door by the stand, the low brick one behind the bent fence
  bluebox                a blue container behind the rail, big white shapes on it; tyreheap spare tyres thrown on a low heap, 5.2 x 3 m
"""
from bik import *

DARKP, DARKQ = 0x6b5f59, 0x5d5551                                   # the shelters' dark posts
ROSE = 0x8f7265                                                     # old red primer gone brown
SHEET, SHEET2, UNDERR = 0x7d7a73, 0x5f5c55, 0xa58d74                # the vault: weathered dark outside, rust brown under it
PLATE, PLATE2, SIDE = 0xc9434a, 0xb23a43, 0xd8d5cc
TIMBER, TIMBER2, GREYP = 0x94857a, 0x7c7069, 0xcfc8bb               # the long shelter's boards; its pale posts
MAROON, MAROON2 = 0x8a544c, 0x68403a


# ---------------------------------------------------------------- tools
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x


def noise(x, y, seed=0):
    def h(i, j):
        q = math.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return (q - math.floor(q)) * 2 - 1
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def done(k, reach=1.0, strength=0.45, grey=0.4):
    """Old wood and rust drawn towards grey (this evening's light is warm enough by itself), then the shade where shapes meet."""
    for f in k.f:
        if f.part in ('wood', 'rust', 'boards'): f.c = [tuple(x + (0.3 * c[0] + 0.55 * c[1] + 0.15 * c[2] - x) * grey for x in c) for c in f.c]
    return shaded(k, reach=reach, strength=strength)


def grid(k, part, P, nu, nv, col, out, uv=None):
    """A sheet P(a, b) -> (u, v, y), a and b from 0 to 1, in nu x nv faces; col(u, v, y) or a colour; out(a, b) the way it looks."""
    for i in range(nu):
        for j in range(nv):
            q = [(i / nu, j / nv), ((i + 1) / nu, j / nv), ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)]
            o = out(i / nu + 0.5 / nu, j / nv + 0.5 / nv) if callable(out) else out
            k.face(part, [P(*x) for x in q], col, o, uv=[uv(*P(*x)) for x in q] if uv else None)


def rod(k, part, path, r, col, n=6, caps=''):
    """A round pipe along points (u, v, y), r and col a figure or one a point."""
    P = [Vector(p) for p in path]; m = len(P)
    r = r if isinstance(r, (list, tuple)) else [r] * m; col = col if isinstance(col, (list, tuple)) else [col] * m; rings = []
    for i, p in enumerate(P):
        d = (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]).normalized(); ref = Vector((1, 0, 0)) if abs(d[2]) > 0.8 else Vector((0, 0, 1))
        s = (ref - d * ref.dot(d)).normalized(); t = s.cross(d)
        rings.append([(p + (s * math.cos(q) + t * math.sin(q)) * r[i], s * math.cos(q) + t * math.sin(q)) for q in (2 * math.pi * (j + 0.5) / n for j in range(n))])
    c = [soft(x) for x in col]
    for i in range(m - 1):
        for j in range(n):
            a, b, e, f = rings[i][j], rings[i][(j + 1) % n], rings[i + 1][(j + 1) % n], rings[i + 1][j]
            k._smooth(part, [x[0] for x in (a, b, e, f)], [x[1] for x in (a, b, e, f)], [c[i], c[i], c[i + 1], c[i + 1]])
    for w, ring, d, q in (('a', rings[0], P[0] - P[1], col[0]), ('z', rings[-1], P[-1] - P[-2], col[-1])):
        if w in caps:
            for j in range(1, n - 1): k.face(part, [tuple(ring[0][0]), tuple(ring[j][0]), tuple(ring[j + 1][0])], q, tuple(d))


def post(k, part, u, v, y0, y1, w, d, col, top=False, lean=(0, 0)):
    """A square post w by d; col a colour or a function of (u, v, y); two lengths, so its foot can be darker."""
    c = col if callable(col) else (lambda a, b, y: mixed(dim(col, 0.72), col, clamp((y - y0) / 0.8)))
    ys = [y0, min(y0 + 0.75, (y0 + y1) / 2), y1]
    for a, b in zip(ys, ys[1:]):
        P = lambda su, sv, y: (u + su * w / 2 + lean[0] * (y - y0) / (y1 - y0), v + sv * d / 2 + lean[1] * (y - y0) / (y1 - y0), y)
        for (s1, t1), (s2, t2), o in (((-1, -1), (1, -1), FRONT), ((-1, 1), (1, 1), BACK), ((-1, -1), (-1, 1), (-1, 0, 0)), ((1, -1), (1, 1), (1, 0, 0))):
            k.face(part, [P(s1, t1, a), P(s2, t2, a), P(s2, t2, b), P(s1, t1, b)], c, o, uv=[(a, u), (a, u + w), (b, u + w), (b, u)] if part == 'wood' else None)
    if top: k.face(part, [(u + a * w / 2 + lean[0], v + b * d / 2 + lean[1], y1) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], c, UP)


def sheet(k, part, u0, u1, y0, y1, v, col, out=FRONT, nu=1, ny=1):
    """An upright panel at v, cut in nu by ny faces for its stains."""
    grid(k, part, lambda a, b: (u0 + (u1 - u0) * a, v, y0 + (y1 - y0) * b), nu, ny, col, out)


def rbox(k, part, at, size, yaw, col, skip=''):
    """A box round `at` (its middle), size (w, d, h), turned by yaw about the upright; skip as in Kit.box (n its face)."""
    c, s = math.cos(yaw), math.sin(yaw); w, d, h = (x / 2 for x in size); X = lambda a, b, y: (at[0] + a * c - b * s, at[1] + a * s + b * c, at[2] + y)
    D = lambda a, b: (a * c - b * s, a * s + b * c, 0)
    Q = {'n': ([(-w, -d, -h), (w, -d, -h), (w, -d, h), (-w, -d, h)], D(0, -1)), 's': ([(-w, d, -h), (w, d, -h), (w, d, h), (-w, d, h)], D(0, 1)),
         'w': ([(-w, -d, -h), (-w, d, -h), (-w, d, h), (-w, -d, h)], D(-1, 0)), 'e': ([(w, -d, -h), (w, d, -h), (w, d, h), (w, -d, h)], D(1, 0)),
         'b': ([(-w, -d, -h), (w, -d, -h), (w, d, -h), (-w, d, -h)], DOWN), 't': ([(-w, -d, h), (w, -d, h), (w, d, h), (-w, d, h)], UP)}
    for q, (p, o) in Q.items():
        if q not in skip: k.face(part, [X(*x) for x in p], col, o)


# letters as strokes in a box one wide and one high
GLYPH = {'1': [[(0.2, 0.76), (0.6, 1), (0.6, 0)]], '2': [[(0.05, 0.76), (0.25, 0.97), (0.7, 0.98), (0.93, 0.74), (0.75, 0.47), (0.04, 0.03), (1, 0.03)]],
         '3': [[(0.05, 0.85), (0.3, 1), (0.7, 1), (0.92, 0.78), (0.7, 0.53), (0.4, 0.53)], [(0.7, 0.53), (0.95, 0.27), (0.7, 0), (0.3, 0), (0.03, 0.16)]],
         '4': [[(0.76, 0), (0.76, 1), (0.02, 0.3), (1, 0.3)]], '5': [[(0.9, 1), (0.16, 1), (0.1, 0.55), (0.55, 0.62), (0.93, 0.42), (0.9, 0.16), (0.6, 0), (0.25, 0), (0.03, 0.14)]],
         '6': [[(0.88, 0.9), (0.5, 1), (0.15, 0.78), (0.05, 0.35), (0.25, 0.03), (0.7, 0), (0.95, 0.25), (0.8, 0.52), (0.35, 0.56), (0.07, 0.36)]],
         '8': [[(0.5, 1), (0.14, 0.88), (0.14, 0.66), (0.5, 0.54), (0.86, 0.66), (0.86, 0.88), (0.5, 1)], [(0.5, 0.54), (0.05, 0.38), (0.05, 0.12), (0.5, 0), (0.95, 0.12), (0.95, 0.38), (0.5, 0.54)]],
         '7': [[(0.05, 1), (0.95, 1), (0.36, 0)]], '9': [[(0.12, 0.1), (0.5, 0), (0.85, 0.22), (0.95, 0.65), (0.75, 0.97), (0.3, 1), (0.05, 0.75), (0.2, 0.48), (0.65, 0.44), (0.93, 0.64)]],
         '?': [[(0.06, 0.78), (0.25, 0.98), (0.7, 0.99), (0.92, 0.76), (0.55, 0.45), (0.5, 0.24)], [(0.5, 0.11), (0.5, 0.0)]],
         '0': [[(0.5, 1), (0.1, 0.8), (0.06, 0.25), (0.5, 0), (0.94, 0.25), (0.9, 0.8), (0.5, 1)]],
         'A': [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.32), (0.8, 0.32)]], 'B': [[(0.08, 0), (0.08, 1), (0.6, 1), (0.88, 0.77), (0.6, 0.53), (0.08, 0.53)], [(0.6, 0.53), (0.95, 0.27), (0.6, 0), (0.08, 0)]]}
# the ring's outline, north up, x to the right
RING = [(0.21, 0.08), (0.29, 0.26), (0.38, 0.44), (0.47, 0.62), (0.51, 0.82), (0.42, 1.0), (0.31, 0.87), (0.17, 0.73), (0.03, 0.58), (-0.01, 0.38), (-0.03, 0.18), (-0.13, 0.02), (-0.28, -0.12),
        (-0.46, -0.22), (-0.64, -0.31), (-0.63, -0.49), (-0.54, -0.67), (-0.45, -0.86), (-0.29, -0.92), (-0.13, -0.8), (-0.02, -0.63), (0.06, -0.46), (0.22, -0.34), (0.31, -0.16), (0.22, 0.01)]


def stroke(k, pts, w, v, col, shut=False):
    """A line of flat quads through pts (x to the RIGHT as the driver sees it, y), mitred, on the plane v, looking to the driver."""
    n = len(pts); L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[i - 1] if i or shut else pts[i]; b = pts[(i + 1) % n] if i < n - 1 or shut else pts[i]
        d1, d2 = ((x - a[0], y - a[1]) if a != (x, y) else (b[0] - x, b[1] - y)), ((b[0] - x, b[1] - y) if b != (x, y) else (x - a[0], y - a[1]))
        l1, l2 = math.hypot(*d1) or 1, math.hypot(*d2) or 1; n1, n2 = (-d1[1] / l1, d1[0] / l1), (-d2[1] / l2, d2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1]); q = m[0] * n1[0] + m[1] * n1[1]; q = max(q, 0.62); m = (m[0] / q * w / 2, m[1] / q * w / 2)
        L.append((x + m[0], y + m[1])); R.append((x - m[0], y - m[1]))
    for i in range(n if shut else n - 1):
        j = (i + 1) % n; k.face('paint', [(-p[0], v, p[1]) for p in (L[i], L[j], R[j], R[i])], col, FRONT)


def text(k, s, x, y, w, h, gap, bold, v, col):
    """s with its middle at x (to the driver's right), its foot at y: each letter w by h."""
    adv = [w * (0.62 if c == '1' else 1) for c in s]; W = sum(adv) + gap * (len(s) - 1); a = x - W / 2
    for c, q in zip(s, adv):
        off = 0.3 if c == '1' else 0
        for g in GLYPH[c]: stroke(k, [(a + (p - off) * w + (0 if c != '1' else 0), y + r * h) for p, r in g], bold, v, col)
        a += q + gap


# ---------------------------------------------------------------- the marshals' vault
BW, BD, BE, BR = 1.25, 2.4, 1.92, 0.48                               # (half its width at the eaves, its depth, the eaves' height, the arch's rise)


def arch(a, r=0.0):
    """The vault's line, a from 0 to 1 from one eave over to the other: a flat bow, thinner by r inside."""
    t = (a * 2 - 1); R = (BW * BW + BR * BR) / (2 * BR); th = math.asin(BW / R) * t
    return (R - r) * math.sin(th), BE + BR - R + (R - r) * math.cos(th)


def vault(moss=0.0, struts=0, dark=0.0):
    k = Kit(); N = 10; P = lambda r: (lambda a, b: (arch(a, r)[0], b * BD - 0.02, arch(a, r)[1]))
    def top(u, v, y):
        e = clamp((abs(u) - 0.55) / 0.7); n = noise(u * 2.2 + 7, v * 1.7, 3); c = mixed(SHEET, SHEET2, clamp(0.25 + 0.5 * e + 0.35 * n))
        if moss: c = mixed(c, mixed(0xa3aa58, MOSS, clamp(0.5 + 0.6 * noise(u * 3, v * 2.5, 9))), clamp(moss * (0.45 + 0.75 * noise(u * 1.8 + 2, v * 2.1, 5) + 0.4 * e)))
        return mixed(mixed(c, 0x8f6a55, 0.35 if v < 0.05 and e > 0.8 else 0), 0x1d1a17, 0.35 * dark)
    def under(u, v, y): return mixed(mixed(UNDERR, mixed(0xd9b083, 0xac937a, clamp(v / BD * 0.8)), clamp(0.55 + 0.6 * noise(u * 2.4, v * 1.9, 11))), 0x1d1a17, 0.7 * dark)
    def rad(a, b): x, y = arch(a); return (x, 0, y - (BE + BR - (BW * BW + BR * BR) / (2 * BR)))
    grid(k, 'rust' if moss else 'paint', P(0), N, 3, top, lambda a, b: (rad(a, b)[0], 0, rad(a, b)[2]))
    grid(k, 'paint', P(0.035), N, 2, under, lambda a, b: (-rad(a, b)[0], 0, -rad(a, b)[2]))
    for v, o in ((-0.02, FRONT), (BD - 0.02, BACK)):                  # its thin edge
        for i in range(N):
            a, b = i / N, (i + 1) / N
            k.face('paint', [(arch(a)[0], v, arch(a)[1]), (arch(b)[0], v, arch(b)[1]), (arch(b, 0.035)[0], v, arch(b, 0.035)[1]), (arch(a, 0.035)[0], v, arch(a, 0.035)[1])], lambda u, w, y: mixed(0x8b8078, 0x6f625b, clamp(0.5 + noise(u * 3, 1, 2))), o)
    for s in (-1, 1):                                                 # the beams at the eaves, the posts under them
        k.box('paint', s * 1.13, s * 1.21, -0.01, BD - 0.03, BE - 0.085, BE - 0.005, DARKP, skip='t')
    post(k, 'paint', 1.17, 0.045, -0.2, BE - 0.08, 0.08, 0.08, lambda u, v, y: mixed(0x9a7a68, 0x7d6455, clamp(0.9 - y * 0.6 + 0.4 * noise(y * 3, 2, 4))))
    post(k, 'paint', -1.17, 0.045, -0.2, BE - 0.08, 0.08, 0.08, lambda u, v, y: mixed(0x6f625b, 0x524943, clamp(0.6 - y * 0.3)))
    post(k, 'paint', 1.17, BD - 0.08, -0.2, BE - 0.08, 0.08, 0.08, lambda u, v, y: mixed(DARKP, 0x73735a, clamp(0.7 - y * 0.6)))
    post(k, 'paint', -1.17, BD - 0.08, -0.2, BE - 0.08, 0.08, 0.08, lambda u, v, y: mixed(ROSE, 0x6b564e, clamp(0.8 - y * 0.4)))
    for v in (0.03, BD - 0.07): k.box('paint', -1.13, 1.13, v - 0.018, v + 0.018, BE - 0.075, BE - 0.035, DARKQ, skip='we')          # the ties
    a = 0.62; x, y = arch(a, 0.05); k.box('paint', x - 0.02, x + 0.02, 0.0, BD - 0.05, y - 0.03, y + 0.01, 0x7a6354, skip='t')       # one rib along it
    if struts == 2:                                                   # two struts from the middle of the tie out to the arch
        for s in (-1, 1): x, y = arch(0.5 + s * 0.2, 0.03); k.bar('paint', (s * 0.02, 0.03, BE - 0.04), (x, 0.03, y), 0.022, 0.022, 0xa89f94, skip='az')
    elif struts == 1:                                                 # two upright ones
        for s in (-1, 1): x, y = arch(0.5 + s * 0.17, 0.03); k.bar('paint', (x, 0.03, BE - 0.04), (x, 0.03, y), 0.022, 0.022, 0x8d7a70, skip='az')
    else:                                                             # thin braces crossed under the vault
        for s in (-1, 1): A, B = arch(0.5 - s * 0.24, 0.045), arch(0.5 + s * 0.26, 0.045); k.bar('paint', (A[0], 0.05, A[1]), (B[0], BD * 0.75, B[1]), 0.014, 0.014, 0xa08a7c, skip='az')
    if moss:                                                          # needles and moss lying along the low eave, hanging over a little
        for i in range(8):
            v = 0.12 + i * 0.29; s = 1 if i % 3 else -1; h = 0.03 + 0.03 * abs(noise(i, 3, 8)); u = s * (BW - 0.03)
            k.face('rust', [(u + s * 0.04, v - 0.15, BE - 0.02), (u + s * 0.04, v + 0.15, BE - 0.03), (u - s * 0.16, v + 0.1, BE + 0.09 + h), (u - s * 0.16, v - 0.1, BE + 0.09 + h)], [MOSS, 0x9aa152, 0x8c7a4e][i % 3], (s, 0, 1))
    return done(k, reach=1.0, strength=0.42)


def barrel(): return vault()
def barreltwo(): return vault(0.25, 1, 1.0)
def barrelmoss(): return vault(1.0, 2)


def vaultfar(moss, dark=0.0):
    k = Kit(); N = 5; c = mixed(0x777a5b if moss else 0x716e68, 0x1d1a17, 0.35 * dark)
    for i in range(N):
        a, b = arch(i / N), arch((i + 1) / N); m = ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2 - BE + 1.4)
        for off, col, s in ((0, c, 1), (-0.05, mixed(0xa9917a, 0x1d1a17, 0.7 * dark), -1)): k.face('paint', [(a[0], -0.02, a[1] + off), (b[0], -0.02, b[1] + off), (b[0], BD, b[1] + off), (a[0], BD, a[1] + off)], col, (m[0] * s, 0, m[1] * s))
    k.face('paint', [(-BW, -0.02, BE - 0.08), (BW, -0.02, BE - 0.08), (BW, -0.02, BE - 0.01), (-BW, -0.02, BE - 0.01)], DARKQ, FRONT)
    for u, v, col in ((1.17, 0.04, 0x8d7162), (-1.17, 0.04, 0x625751), (1.17, BD - 0.08, 0x6d645a), (-1.17, BD - 0.08, 0x80675b)): k.box('paint', u - 0.04, u + 0.04, v - 0.04, v + 0.04, -0.2, BE - 0.05, col, skip='tbs')
    return k


def smaller(k, u, v, y, r, g, b):                                   # (a face keeps its corners as u, y, v)
    for f in k.f:
        f.p = [(a[0] * u, a[1] * y, a[2] * v) for a in f.p]; f.c = [(c[0] * r, c[1] * g, c[2] * b) for c in f.c]
    return k
def barreldark(): return smaller(vault(), 0.7, 0.63, 0.86, 0.62, 0.7, 0.8)                     # (a low one by the plate at m 2139: dark blue-grey, hardly higher than the fence)
def barreldarkfar(): return smaller(vaultfar(False), 0.7, 0.63, 0.86, 0.62, 0.7, 0.8)
def barrelfar(): return vaultfar(False)
def barrelmossfar(): return vaultfar(True)


# ---------------------------------------------------------------- its number
def plate(s, stake=False, faded=False):
    """The red box plate: its top just under the fence's rail, or on a stake of its own."""
    k = Kit(); w, h, d, y0 = 0.175, 0.45, 0.05, 1.38; y1 = y0 + h; f = -0.09; r = 0.011
    red = lambda u, v, y: mixed(PLATE2, PLATE, clamp((y - y0) / h * 1.3 + 0.25 * noise(u * 9, y * 9, 1))); rim = 0xf1ebe4
    if faded: red = lambda u, v, y: mixed(0xdcd0c6, 0xd9b7ac, clamp((y - y0) / h * 0.7 + 0.4 * noise(u * 7, y * 7, 5)))
    sheet(k, 'paint', -w + r, w - r, y0 + r, y1 - r, f, red, ny=2)
    for a, b, c, e in ((-w, w, y0, y0 + r), (-w, w, y1 - r, y1), (-w, -w + r, y0 + r, y1 - r), (w - r, w, y0 + r, y1 - r)): sheet(k, 'paint', a, b, c, e, f, rim)
    k.box('paint', -w, w, f, f + d, y0, y1, lambda u, v, y: mixed(SIDE, 0xa9a398, clamp(0.8 - (y - y0) / h)), skip='n')
    for y in (y0 + 0.08, y1 - 0.08): k.box('paint', -0.05, 0.05, f + d, 0.03, y - 0.012, y + 0.012, STEEL, skip='ns')              # the clamps on the fence's post
    if stake: post(k, 'paint', 0, 0.02, -0.25, y1 - 0.02, 0.045, 0.045, 0x8d7f74, top=True)
    if not faded:
        T = lambda x, z: (0.012 - z * 0.118, y0 + 0.352 - x * 0.07); c = 0xf0d9c4         # (the track lies on its side there, its thin end to the left)
        stroke(k, [T(*p) for p in RING[::2]], 0.008, f - 0.005, c, shut=True); stroke(k, [T(0.22, 0.45), T(0.02, 0.1), T(-0.2, -0.3), T(-0.3, -0.7)], 0.006, f - 0.005, c)
        for i, (x0, x1) in enumerate(((-0.125, -0.085), (-0.135, -0.08), (-0.125, -0.09))): stroke(k, [(x0, y0 + 0.306 - i * 0.014), (x1, y0 + 0.31 - i * 0.014)], 0.007, f - 0.005, c)
        n = len(s); lw = 0.098 if n == 2 else 0.076; text(k, s, 0, y0 + 0.125, lw, 0.135, 0.02 if n == 2 else 0.017, 0.028 if n == 2 else 0.024, f - 0.01, 0xf6f2ec)
    return done(k, reach=0.25, strength=0.4)


# ---------------------------------------------------------------- the long flat shelters
def slabroof(k, L, D0, D1, y, thick, n, lift=0.0, droop=0.03, moss=0.5, seed=0):
    """A thin dark sheet in n lapped pieces over a deep board: from v = D0 (the track) back to D1, its under side at y; lift: how much the
    front stands higher than the back."""
    H = lambda v: y + lift * (D1 - v) / (D1 - D0)
    wob = lambda i: droop * noise(i * 1.7, 0.5, seed + 1)
    def tint(u, v, _):
        c = mixed(0x756c65, 0x958c81, clamp(0.5 + 0.6 * noise(u * 0.9, v * 1.3, seed)))
        return mixed(c, mixed(MOSS, 0x9c9b62, clamp(0.5 + noise(u * 2, v * 2, seed + 4))), clamp(moss * (0.35 + 0.9 * noise(u * 0.7 + 3, v * 0.9, seed + 2))))
    for i in range(n):
        a, b = -L / 2 + L * i / n, -L / 2 + L * (i + 1) / n + 0.05; s = 0.012 * (i % 2); w0, w1 = wob(i), wob(i + 1)
        for j in range(3):
            p, q = D0 - 0.06 + (D1 - D0 + 0.12) * j / 3, D0 - 0.06 + (D1 - D0 + 0.12) * (j + 1) / 3
            k.face('rust', [(a, p, H(p) + thick + s + (w0 if j == 0 else 0)), (b, p, H(p) + thick + s + (w1 if j == 0 else 0)), (b, q, H(q) + thick + s), (a, q, H(q) + thick + s)], tint, UP)
        k.face('rust', [(a, D0 - 0.06, H(D0) + thick + s + w0 - 0.03), (b, D0 - 0.06, H(D0) + thick + s + w1 - 0.03), (b, D0 - 0.06, H(D0) + thick + s + w1), (a, D0 - 0.06, H(D0) + thick + s + w0)], mixed(0x8a8074, 0x6a6058, (i * 0.37) % 1), FRONT)
    m = max(4, n // 2)
    board = lambda c: (lambda u, v, y_: mixed(c, dim(c, 0.72), clamp(0.5 + 0.7 * noise(u * 1.1, v, seed + 6))))
    grid(k, 'wood', lambda a, b: (-L / 2 + L * a, D0, H(D0) + (thick - 0.02) * b), m, 1, board(TIMBER), FRONT, uv=lambda u, v, y_: (u, y_))
    grid(k, 'wood', lambda a, b: (-L / 2 + L * a, D1, H(D1) + (thick - 0.02) * b), 2, 1, board(TIMBER2), BACK, uv=lambda u, v, y_: (u, y_))
    for s in (-1, 1): k.face('wood', [(s * L / 2, D0, H(D0)), (s * L / 2, D1, H(D1)), (s * L / 2, D1, H(D1) + thick - 0.01), (s * L / 2, D0, H(D0) + thick - 0.01)], board(TIMBER), (s, 0, 0), uv=[(D0, 0), (D1, 0), (D1, thick), (D0, thick)])
    grid(k, 'wood', lambda a, b: (-L / 2 + L * a, D0 + (D1 - D0) * b, H(D0 + (D1 - D0) * b)), m, 2, board(0xb09b8c), DOWN)
    return H


def shelter(L, D1, y, lift, seed):
    k = Kit(); D0 = -0.35; H = slabroof(k, L, D0, D1, y, 0.2, 10, lift=lift, seed=seed)
    grey = lambda j: (lambda u, v, y: mixed(mixed(GREYP, 0xa8a094, clamp(0.5 + 0.8 * noise(y * 2.3, j, 7))), MOSS, clamp(0.55 - y * 0.9)))
    e = L / 2 - 0.2
    for j, u in enumerate((3.95, 0.35, -3.5)):                        # the pale posts before it, the dark ones behind them, a beam along each row
        post(k, 'wood', u, 0.05, -0.2, H(0.05), 0.095, 0.095, grey(j))
        for q in ((D1 * 0.52,) if D1 > 5 else ()) + (D1 - 0.25,): post(k, 'wood', u + 0.1, q, -0.2, H(q), 0.1, 0.1, TIMBER2)
        a, b = 0.0, D1 - 0.2; k.bar('wood', (u, a, H(a) - 0.065), (u, b, H(b) - 0.065), 0.1, 0.13, 0x8a7a6f, skip='az')
    k.box('wood', -e, e, 0.0, 0.05, H(0) - 0.1, H(0) + 0.0, 0x8d7d72, skip='ts'); k.box('wood', -e, e, D1 - 0.3, D1 - 0.24, H(D1) - 0.12, H(D1) + 0.01, 0x75685f, skip='t')
    a = 3.3                                                           # the upright boards that close a corner of it, dark red brown
    for i in range(5):
        u = a + i * 0.128; c = [0xa07f74, 0x8d6c61, 0xa88579, 0x86665c, 0x97766b][i]
        post(k, 'wood', u + 0.064, 0.635, 0.32 + 0.03 * ((i * 7) % 3), y + lift - 0.35, 0.118, 0.028, lambda q, v, y, c=c: mixed(dim(c, 0.7), c, clamp(y - 0.2)), top=True)
    for h in (0.6, 1.85): k.box('wood', a, a + 0.64, 0.65, 0.69, h, h + 0.08, 0x7f6960, skip='n')
    return done(k, reach=1.4, strength=0.42)


def longshed(): return shelter(10.2, 5.25, 2.15, 0.5, 1)
def longshedb(): return shelter(10.0, 3.85, 2.5, 0.3, 5)


def flatfar(L, D0, D1, y, thick, lift, posts, cols):
    k = Kit(); e, h = L / 2, lift
    for p, o in (([(-e, D0, y + h), (e, D0, y + h), (e, D0, y + h + thick), (-e, D0, y + h + thick)], FRONT), ([(-e, D1, y), (e, D1, y), (e, D1, y + thick), (-e, D1, y + thick)], BACK),
                 ([(e, D0, y + h), (e, D1, y), (e, D1, y + thick), (e, D0, y + h + thick)], (1, 0, 0)), ([(-e, D0, y + h), (-e, D1, y), (-e, D1, y + thick), (-e, D0, y + h + thick)], (-1, 0, 0))): k.face('paint', p, cols[0], o)
    k.face('paint', [(-L / 2, D0, y + lift + thick), (L / 2, D0, y + lift + thick), (L / 2, D1, y + thick), (-L / 2, D1, y + thick)], cols[1], UP)
    k.face('paint', [(-L / 2, D0, y + lift), (L / 2, D0, y + lift), (L / 2, D1, y), (-L / 2, D1, y)], 0xa9988c, DOWN)
    for u, v, c in posts:
        w = 0.05; Y = lambda q: y + lift * (D1 - q) / (D1 - D0)
        for o in (-1, 1): k.face('paint', [(u - w, v, -0.2), (u + w, v, -0.2), (u + w, v, Y(v)), (u - w, v, Y(v))], c, (0, o, 0))
        k.face('paint', [(u + w, v - w, -0.2), (u + w, v + w, -0.2), (u + w, v + w, Y(v)), (u + w, v - w, Y(v))], c, (1, 0, 0)); k.face('paint', [(u - w, v - w, -0.2), (u - w, v + w, -0.2), (u - w, v + w, Y(v)), (u - w, v - w, Y(v))], c, (-1, 0, 0))
    return k


def shelterfar(L, D1, y, lift):
    k = flatfar(L, -0.35, D1, y, 0.21, lift, [(3.95, 0.05, 0xb0a89c), (0.35, 0.05, 0xb0a89c), (-3.5, 0.05, 0xb0a89c), (4.0, D1 - 0.25, 0x7a6e66), (-3.4, D1 - 0.25, 0x7a6e66)], (0x94857a, 0x8a8474))
    k.box('paint', 3.3, 3.94, 0.62, 0.66, 0.33, y + lift - 0.35, 0x85695f, skip='btwe'); return k


def longshedfar(): return shelterfar(10.2, 5.25, 2.15, 0.5)
def longshedbfar(): return shelterfar(10.0, 3.85, 2.5, 0.3)


def bigshed():
    """Thin dark posts, a nearly flat roof reaching out over the fence, a bench with a blue sheet thrown over its things."""
    k = Kit(); L, D0, D1 = 10.0, -0.7, 5.3; H = slabroof(k, L, D0, D1, 2.32, 0.13, 10, lift=0.5, droop=0.04, moss=0.9, seed=21)
    us = (3.3, 1.6, 0.1, -1.7, -3.9)
    for j, u in enumerate(us):
        post(k, 'wood', u, 0.05, -0.2, H(0.05), 0.09, 0.09, [0x9a897d, 0x877a70, 0xa39184, 0x8f8076, 0x9a897d][j]); post(k, 'wood', u - 0.15 * (j % 2), D1 - 0.35, -0.2, H(D1 - 0.35), 0.09, 0.09, 0x7a6e66)
        a, b = D0 + 0.05, D1 - 0.1; k.bar('wood', (u, a, H(a) - 0.07), (u, b, H(b) - 0.07), 0.09, 0.13, 0x85776c)
        if j % 2 == 0: post(k, 'wood', u + 0.05, 2.6, -0.2, H(2.6), 0.09, 0.09, 0x82756b)
    # the bench along the back and what lies on it
    for u in (-0.3, 1.0, 2.3): k.box('wood', u - 0.04, u + 0.04, 1.55, 1.95, -0.05, 0.42, 0x8a7b70, skip='bt')
    k.box('wood', -0.55, 2.55, 1.5, 2.0, 0.42, 0.47, lambda u, v, y: mixed(0xb39f8e, 0x94836f, clamp(0.5 + noise(u * 2, v * 6, 3))), skip='')
    def tarp(a, b):
        e = min(a, 1 - a, b, 1 - b); h = 0.47 + clamp(e * 5) * (0.34 + 0.1 * noise(a * 4, b * 3, 12)) - (0.3 if b == 0 else 0)
        return (0.25 + 1.7 * a, 1.44 + 0.6 * b, h)
    grid(k, 'paint', tarp, 6, 4, lambda u, v, y: mixed(0x4f7fb4, 0x86a9cc, clamp(0.4 + 0.9 * noise(u * 3.1, v * 4 + y * 3, 14))), lambda a, b: (0, -0.8 if b < 0.3 else 0, 1))
    return done(k, reach=1.4, strength=0.42)


def bigshedfar():
    k = flatfar(10.0, -0.7, 5.3, 2.32, 0.14, 0.5, [(3.3, 0.05, 0x95867b), (0.85, 0.05, 0x8c7e74), (-1.7, 0.05, 0x93847a), (-3.9, 0.05, 0x95867b), (0.2, 4.95, 0x7a6e66)], (0x9a8b80, 0x8d8b72))
    sheet(k, 'paint', -0.55, 2.55, -0.05, 0.47, 1.5, 0x7c6e64); sheet(k, 'paint', 0.27, 1.93, 0.4, 0.84, 1.45, 0x6f96bf); return k


# ---------------------------------------------------------------- the boards
def fieldboard(cols, rows, w, h, y0, fill, frame, back, legs):
    k = Kit(); f = 0.045; W, Hh = w / 2 - f, h - 2 * f
    for i in range(cols):
        for j in range(rows):
            u0, y = -W + 2 * W * i / cols, y0 + f + Hh * j / rows
            sheet(k, 'paint', u0, u0 + 2 * W / cols, y, y + Hh / rows, 0.0, fill(i, j))
    for a, b, c, d in ((-w / 2, w / 2, y0, y0 + f), (-w / 2, w / 2, y0 + h - f, y0 + h), (-w / 2, -W, y0 + f, y0 + h - f), (W, w / 2, y0 + f, y0 + h - f)): k.box('paint', a, b, -0.018, 0.03, c, d, frame, skip='s')
    sheet(k, 'wood', -w / 2, w / 2, y0, y0 + h, 0.032, back, out=BACK, nu=3, ny=2)
    for y in (y0 + 0.25 * h, y0 + 0.75 * h): k.box('wood', -w / 2 + 0.03, w / 2 - 0.03, 0.032, 0.075, y - 0.035, y + 0.035, dim(OLDWOOD, 0.8), skip='n')
    for u, top in legs: post(k, 'wood', u, 0.115, -0.3, top, 0.085, 0.085, lambda a, v, y: mixed(0x9a8b7f, MOSS, clamp(0.5 - y * 0.6)), top=True)
    return done(k, reach=0.7, strength=0.4)


def chequer():
    def fill(i, j):
        r = random.Random(i * 31 + j * 97); q = r.random()
        return mixed(0xb06a66, 0x9a5f5e, q) if (i + j) % 2 else mixed(0xdbd2c4, 0xc3b8aa, q)
    return fieldboard(10, 8, 2.2, 1.7, 2.3, fill, lambda u, v, y: mixed(0xcdc0ae, 0xa99b8b, clamp(0.5 + noise(u * 3, y * 3, 2))), lambda u, v, y: mixed(0xa89b8e, 0x8a7e74, clamp(0.5 + noise(u * 2, y * 2, 8))), ((-0.78, 3.9), (0.78, 3.9)))


def chequerfar():
    k = Kit()
    sheet(k, 'paint', -1.1, 1.1, 2.3, 4.0, 0, 0xccc2b4)
    for i in range(10):                                               # (every red field one triangle as big as the field: as fine a pattern as the near board's)
        for j in range(8):
            if (i + j) % 2: u, y, a, b = -1.05 + 0.21 * (i + 0.5), 2.345 + 0.2012 * (j + 0.5), 0.133, 0.151; k.face('paint', [(u - a, -0.012, y - b), (u + a, -0.012, y - b), (u, -0.012, y + b)], 0xa96561, FRONT)
    sheet(k, 'paint', -1.1, 1.1, 2.3, 4.0, 0.01, 0x857a70, out=BACK)
    for u in (-0.78, 0.78): k.box('paint', u - 0.04, u + 0.04, 0.03, 0.11, -0.3, 2.3, 0x7a6d63, skip='bts')
    return k


def chequerred():
    def fill(i, j):                                                   # (its white fields are left along the top and down the sides, the rest gone into the red)
        r = random.Random(i * 13 + j * 57); edge = j >= 5 or i in (0, 7); red = mixed(0xd3655f, 0xc0564f, r.random())
        return mixed(red, 0xeadfd2, 0.85 if edge else 0.12 + 0.16 * r.random()) if (i + j) % 2 == 0 else red
    k = fieldboard(8, 6, 2.2, 1.55, 2.2, fill, lambda u, v, y: mixed(0xc7b7a0, 0xab977f, clamp(0.5 + noise(u * 3, y * 3, 2))), lambda u, v, y: mixed(0xa89a8c, 0x8c8074, clamp(0.5 + noise(u * 2, y * 2, 8))), ((-0.62, 3.6), (0.62, 3.6)))
    return k


def chequerredfar():
    k = Kit(); sheet(k, 'paint', -1.1, 1.1, 2.2, 3.4, 0, 0xcb7770)
    for i in range(6): sheet(k, 'paint', -1.1 + i * 0.3667, -1.1 + (i + 1) * 0.3667, 3.4, 3.75, 0, 0xcd8a82 if i % 2 else 0xdcc0b6)
    sheet(k, 'paint', -1.1, 1.1, 2.2, 3.75, 0.01, 0x857a70, out=BACK)
    for u in (-0.62, 0.62): k.box('paint', u - 0.045, u + 0.045, 0.03, 0.12, -0.3, 2.2, 0x7a6d63, skip='bts')
    return k


# ---------------------------------------------------------------- the years' cloths
CARS = {'2010': (0x2f3036, 0xb09a5a), '2011': (0x86b4d8, 0xe4e8ec), '2012': (0xc0453c, 0xb9bdc4), '2013': (0x3f9a5c, 0x2c5f44), '2014': (0xc4483f, 0xeceae6), '2015': (0xb53c42, 0x6d7078), '2016': (0x3d3634, 0x96423c),
        '2017': (0xe2e4e8, 0x5678ae), '2018': (0x565f70, 0x3d4452), '2019': (0x4468ae, 0x2f4474), '2020': (0x46a3a3, 0x9ed0cc), '2021': (0x4b443c, 0xb48a4e), '2022': (0xe0c040, 0x3c3c40), '2023': (0x4a74bc, 0xe8eaee)}
CW, C0, C1 = 1.17, 0.77, 1.81                                         # (half a cloth, its lower and its upper edge: 0.33 and 1.37 m over the road beyond the grass bank)


def quad(k, pts, v, col):
    """A flat shape on the cloth: x to the driver's right."""
    k.face('paint', [(-x, v, y) for x, y in pts], col, FRONT)


def racer(k, x, y, L, c, c2, way, v):
    """A car from the side, L long, its wheels on y, its nose to the right (way 1) or the left; c its paint, c2 the other colour on it."""
    q = lambda col, dv, *p: quad(k, [(x + way * a * L, y + b * L) for a, b in p], v - dv, col); dark = 0x33363d
    q(0xa9acb2, 0.0, (-0.5, 0.0), (0.52, 0.0), (0.46, 0.035), (-0.46, 0.035))
    q(c, 0.005, (-0.49, 0.06), (0.49, 0.05), (0.505, 0.13), (-0.5, 0.15)); q(c, 0.005, (-0.5, 0.15), (0.505, 0.13), (0.2, 0.205), (-0.46, 0.215))
    q(c2, 0.010, (-0.49, 0.075), (0.02, 0.075), (0.2, 0.135), (-0.5, 0.145)); q(dim(c, 1.12), 0.010, (0.2, 0.2), (0.46, 0.145), (0.44, 0.158), (0.21, 0.212))
    q(dark, 0.005, (-0.36, 0.21), (0.2, 0.205), (0.04, 0.305), (-0.24, 0.31)); q(c, 0.010, (-0.26, 0.302), (0.06, 0.298), (0.02, 0.322), (-0.23, 0.326)); q(c, 0.010, (-0.115, 0.21), (-0.08, 0.21), (-0.09, 0.305), (-0.115, 0.305))
    q(c2, 0.010, (-0.53, 0.275), (-0.38, 0.275), (-0.38, 0.292), (-0.53, 0.292)); q(dark, 0.005, (-0.46, 0.21), (-0.44, 0.21), (-0.44, 0.275), (-0.46, 0.275))
    for a in (-0.31, 0.32):
        w = [(a + 0.078 * math.cos(math.radians(t)), 0.078 + 0.078 * math.sin(math.radians(t))) for t in range(22, 382, 45)]
        q(0x2c2d32, 0.015, *w[:4]); q(0x2c2d32, 0.015, w[3], w[4], w[7], w[0]); q(0x2c2d32, 0.015, *w[4:]); q(0x9ea2a9, 0.020, (a - 0.036, 0.078), (a, 0.042), (a + 0.036, 0.078), (a, 0.114))


def frame(k, ends=(1,)):
    """The fence the cloth hangs on: dark red posts (at the viewer's left end), a rail over and under it, brown sheets below."""
    for s in ends: post(k, 'paint', s * 1.225, 0.05, -0.2, C1 + 0.1, 0.1, 0.07, lambda u, v, y: mixed(0x6d3b38, 0x4d2c2b, clamp(0.4 + 0.7 * noise(y * 2.7, 2, 6))), top=True)
    for a, b in ((C0 - 0.06, C0 - 0.005), (C1 + 0.005, C1 + 0.07)): k.box('paint', -1.175, 1.175, 0.01, 0.06, a, b, lambda u, v, y: mixed(0x65403b, 0x82685c, clamp(0.5 + noise(u * 2, y * 5, 3))), skip='bwe' if a > C1 else 'we')
    brown = lambda i: (lambda u, v, y: mixed(0x5f4a45, 0x86695d, clamp(0.3 + y * 0.3 + 0.6 * noise(i * 3.7, 0.4, 11))))
    for i in range(9): sheet(k, 'paint', -1.225 + 2.45 * i / 9, -1.225 + 2.45 * (i + 1) / 9, 0.02, C0 - 0.04, 0.03, brown(i))
    sheet(k, 'paint', -1.225, 1.225, 0.02, C0 - 0.04, 0.045, brown(1), out=BACK)


def weave(k, seed):
    """White cloth, a little hollow and grey at its foot, pale squares strewn over its upper corners and the left edge."""
    r = random.Random(seed); hang = lambda u, y: -0.018 * math.cos(u * 2.6) * (1 - abs(y - C0 - 0.52) * 1.4)
    grid(k, 'paint', lambda a, b: (-CW + 2 * CW * a, hang(-CW + 2 * CW * a, C0 + (C1 - C0) * b), C0 + (C1 - C0) * b), 6, 2, lambda u, v, y: mixed(0xf3f1ee, 0xd4d4d8, clamp(0.35 + 0.55 * noise(u * 2.1, y * 2.6, seed) + 0.7 * (C0 + 0.23 - y))), FRONT)
    sheet(k, 'paint', -CW, CW, C0, C1, 0.012, 0xc9c8c6, out=BACK)
    for i in range(13):                                               # grey blocks of all sizes in a ragged heap over its upper left corner, thinner along the top
        if i < 6: x, y = -1.03 + 0.17 * (i % 3) + 0.05 * r.random(), C1 - 0.09 - 0.15 * (i // 3) - 0.04 * r.random()
        elif i < 8: x, y = -1.07 + 0.08 * r.random(), C1 - 0.42 - 0.15 * (i - 6)
        else: x, y = [-0.5, 0.42, 0.64, 0.86, 1.03][i - 8] + 0.04 * r.random(), C1 - 0.08 - 0.05 * r.random()
        e, f = 0.045 + 0.045 * r.random(), 0.04 + 0.03 * r.random()
        quad(k, [(x - e, y - f), (x + e, y - f), (x + e, y + f), (x - e, y + f)], -0.03 - 0.005 * (i % 2), [0xc6c7cb, 0xa7a9b0, 0xb9bbc1, 0x9a9ca4][i % 4])


def cloth(year):
    k = Kit(); n = int(year); r = random.Random(n); frame(k); weave(k, n)
    x = 0.05 * (r.random() - 0.4); quad(k, [(x - 0.3, C1 - 0.13), (x + 0.32, C1 - 0.13), (x + 0.32, C1 - 0.1), (x - 0.3, C1 - 0.1)], -0.04, 0xa6a8ae)          # (whose year it was: a line, no name)
    text(k, year, x, C0 + 0.6, 0.18, 0.25, 0.05, 0.048, -0.035, 0x4a4853)
    c, c2 = CARS[year]; racer(k, x + 0.08 * (r.random() - 0.5), C0 + 0.03, 1.72 + 0.2 * r.random(), c, c2, 1 if n % 3 else -1, -0.04)
    if year == '2021':                                                # a cream notice has been hung over its corner
        k.box('paint', -0.95, 0.12, -0.075, -0.045, C1 - 0.4, C1 + 0.04, lambda u, v, y: mixed(0xf0dfc4, 0xdcc6a6, clamp(0.5 + noise(u * 3, y * 4, 2))), skip='s'); quad(k, [(0.12, C1 - 0.07), (0.72, C1 - 0.07), (0.72, C1 - 0.015), (0.12, C1 - 0.015)], -0.085, 0xc4483f)
        for i in range(4): quad(k, [(0.02 + 0.03 * i, C1 - 0.15 - 0.055 * i), (0.84 - 0.05 * (i % 2), C1 - 0.15 - 0.055 * i), (0.84 - 0.05 * (i % 2), C1 - 0.13 - 0.055 * i), (0.02 + 0.03 * i, C1 - 0.13 - 0.055 * i)], -0.085, 0xa98f7a)
    return k


def clothwhat():
    """The first of the row: whoever is next, a big question mark."""
    k = Kit(); frame(k); weave(k, 7); text(k, '?', 0, C0 + 0.18, 0.42, 0.66, 0, 0.11, -0.035, 0x4a4853); return k


def clothname():
    """The last one, with the row's name: lines only."""
    k = Kit(); frame(k, (1, -1)); weave(k, 3)
    for a, b, y, h, c in ((-0.62, 0.62, C0 + 0.58, 0.13, 0x55535e), (-0.55, 0.55, C0 + 0.38, 0.08, 0x8b8c95), (-0.07, 0.09, C0 + 0.77, 0.09, 0x6d6c77)): quad(k, [(a, y), (b, y), (b + 0.02, y + h), (a + 0.02, y + h)], -0.035, c)
    return k


def clothfar(c=0x55535e, blot=None, ends=(1,)):
    k = Kit()
    for o in (FRONT, BACK): sheet(k, 'paint', -CW, CW, C0, C1, 0.0, 0xe6e4e2 if o == FRONT else 0xc9c8c6, out=o); sheet(k, 'paint', -1.225, 1.225, 0.02, C0 - 0.005, 0.02, 0x72524a, out=o)
    for s in ends: k.box('paint', s * 1.225 - 0.05, s * 1.225 + 0.05, 0.02, 0.09, -0.2, C1 + 0.1, 0x5f3835, skip='bt')
    sheet(k, 'paint', -1.175, 1.175, C1, C1 + 0.07, 0.0, 0x70524a); quad(k, [(-0.42, C0 + 0.62), (0.42, C0 + 0.62), (0.42, C0 + 0.83), (-0.42, C0 + 0.83)], -0.015, 0x9a989f); quad(k, [(-1.12, C1 - 0.3), (-0.72, C1 - 0.2), (-0.62, C1 - 0.02), (-1.12, C1 - 0.02)], -0.015, 0xc2c2c5)
    if blot: quad(k, [(-0.9, C0 + 0.08), (0.9, C0 + 0.08), (0.86, C0 + 0.36), (-0.86, C0 + 0.36)], -0.015, mixed(mixed(blot[0], blot[1], 0.3), 0x55565c, 0.15)); quad(k, [(-0.52, C0 + 0.36), (0.52, C0 + 0.36), (0.3, C0 + 0.57), (-0.3, C0 + 0.57)], -0.02, 0x4b4d55)
    return k


def disc():
    """A round red sign, 0.6 m across, on a thin pipe."""
    k = Kit(); y, n = 1.85, 14; rod(k, 'paint', [(0, 0.035, -0.2), (0, 0.035, y + 0.24)], 0.024, 0x9b9c99, n=6, caps='z')
    P = lambda r, i: (r * math.cos(6.2832 * i / n), r * math.sin(6.2832 * i / n))
    for i in range(n):
        a, b, c, d = P(0.3, i), P(0.3, i + 1), P(0.272, i + 1), P(0.272, i)
        k.face('paint', [(a[0], 0, y + a[1]), (b[0], 0, y + b[1]), (c[0], 0, y + c[1]), (d[0], 0, y + d[1])], 0xe2cfc6, FRONT); k.face('paint', [(d[0], 0, y + d[1]), (c[0], 0, y + c[1]), (0, 0, y)], lambda u, v, q: mixed(0xd9573f, 0xc04a3c, clamp(0.5 + noise(u * 6, q * 6, 3))), FRONT)
        k.face('paint', [(a[0], 0.01, y + a[1]), (b[0], 0.01, y + b[1]), (0, 0.01, y)], 0x9da1a3, BACK)
    k.box('paint', -0.05, 0.05, 0.01, 0.03, y - 0.03, y + 0.03, STEEL, skip='ns'); return done(k, reach=0.3, strength=0.35)


def backboard():
    """A white board hung in the brown frame of the old fence, a brace across it."""
    k = Kit(); c = lambda u, v, y: mixed(0xefeeea, 0xc9cbcd, clamp(0.4 + 0.7 * noise(u * 3, y * 4, 13))); b = lambda u, v, y: mixed(0x6f4a42, 0x8a6a5c, clamp(0.5 + 0.8 * noise(u * 2 + y * 2, 1, 5)))
    for u in (-0.72, 0.72): post(k, 'paint', u, 0.03, -0.2, 2.15, 0.07, 0.07, b, top=True)
    k.box('paint', -0.69, 0.69, 0.0, 0.05, 2.05, 2.12, b, skip='we'); k.box('paint', -0.69, 0.69, 0.0, 0.05, 1.12, 1.17, b, skip='we')
    k.box('paint', -0.53, 0.53, 0.0, 0.02, 1.3, 1.8, c, skip='')
    for i in range(4): a, e = -0.4 + 0.05 * (i % 2), 0.36 - 0.07 * i; quad(k, [(a, 1.7 - 0.1 * i), (e, 1.7 - 0.1 * i), (e, 1.725 - 0.1 * i), (a, 1.725 - 0.1 * i)], -0.005, 0xb2b7bd)
    k.bar('paint', (0.7, -0.03, 1.0), (-0.45, -0.03, 1.95), 0.045, 0.03, 0x7c5a50); return done(k, reach=0.4, strength=0.35)


# ---------------------------------------------------------------- masts
def boxes(k, y, e, g):
    """Two pale square boxes side by side at an angle on a pole, their middle at y, e across."""
    for q in (-1, 1):
        yaw = q * 0.42; at = (q * e * 0.55, -0.09, y); rbox(k, 'paint', at, (e, 0.09, e), yaw, g[q > 0]); f = (at[0] + 0.05 * math.sin(yaw), at[1] - 0.05 * math.cos(yaw), y)
        rbox(k, 'paint', f, (e * 0.8, 0.012, e * 0.8), yaw, dim(g[q > 0], 0.93), skip='bsw'); k.bar('paint', (0, 0, y), (at[0], at[1] + 0.05, y), 0.04, 0.04, STEEL, skip='az')


def campole():
    """A white pole in the wood's edge, two pale boxes high on it and a T of thin pipe on top, its tips hanging (a transmitter or a camera)."""
    k = Kit(); k.box('concrete', -0.2, 0.2, -0.2, 0.2, -0.1, 0.06, CONC2, skip='b')
    rod(k, 'paint', [(0, 0, 0.0), (0, 0, 1.2), (0, 0, 5.6)], [0.055, 0.05, 0.035], [0xa4a8a4, 0xd6dadb, 0xe6e8e8], n=8, caps='z'); k.box('paint', 0.03, 0.17, -0.09, 0.05, 1.15, 1.5, 0xb9bec0, skip='')
    boxes(k, 4.62, 0.52, (0xeceae4, 0xccd2d6)); rod(k, 'paint', [(-0.58, 0, 5.46), (-0.5, 0, 5.58), (0, 0, 5.62), (0.5, 0, 5.58), (0.58, 0, 5.46)], 0.022, 0xe4e6e6, n=5, caps='az')
    for q in (-1, 1): k.box('paint', q * 0.58 - 0.035, q * 0.58 + 0.035, -0.035, 0.035, 5.38, 5.47, 0xf0eee8, skip='t')
    return done(k, reach=0.5, strength=0.3)


def camdome():
    """The same boxes on a short white tripod on the low hut's roof (the roof's height built in), a dark dome on top."""
    k = Kit(); y = 2.76; g = 0xe2e4e2
    for i in range(3):
        a = math.radians(90 + 120 * i); c, q = math.cos(a), math.sin(a); rod(k, 'paint', [(0.42 * c, 0.42 * q, y), (0.02 * c, 0.02 * q, y + 0.66)], 0.02, [0xc2c6c6, g], n=5); k.box('paint', 0.42 * c - 0.05, 0.42 * c + 0.05, 0.42 * q - 0.05, 0.42 * q + 0.05, y - 0.01, y + 0.015, GALV, skip='b')
    rod(k, 'paint', [(0, 0, y + 0.55), (0, 0, y + 1.72)], 0.024, g, n=7); boxes(k, y + 1.4, 0.46, (0xeceae4, 0xc6cdd4))
    k.lathe('paint', 0, 0, [(0.05, y + 1.7), (0.13, y + 1.72), (0.15, y + 1.8), (0.13, y + 1.89), (0.07, y + 1.95), (0.0, y + 1.97)], 0x6a7078, n=9, cap=False); return done(k, reach=0.4, strength=0.3)


def campolefar():
    k = Kit(); k.box('paint', -0.038, 0.038, -0.038, 0.038, 0.0, 5.56, 0xc4c8c8, skip='bt'); k.box('paint', -0.58, 0.58, -0.02, 0.02, 5.54, 5.6, 0xd2d5d5, skip='bwe')
    for q in (-1, 1): rbox(k, 'paint', (q * 0.29, -0.05, 4.62), (0.52, 0.09, 0.52), q * 0.42, (0xd6d4ce, 0xbcc2c6)[q > 0], skip='bt')
    return k


def camdomefar():
    k = Kit(); y = 2.76
    for i in range(3):
        a = math.radians(90 + 120 * i); c, q = math.cos(a), math.sin(a)
        for o in (-1, 1): k.face('paint', [(0.42 * c - 0.02, 0.42 * q, y), (0.42 * c + 0.02, 0.42 * q, y), (0.02, 0, y + 0.66), (-0.02, 0, y + 0.66)], 0xd2d5d4, (0, o, 0))
    k.box('paint', -0.024, 0.024, -0.024, 0.024, y + 0.6, y + 1.72, 0xdcdedc, skip='bt'); k.box('paint', -0.13, 0.13, -0.13, 0.13, y + 1.71, y + 1.93, 0x6f757c, skip='b')
    for q in (-1, 1): rbox(k, 'paint', (q * 0.25, -0.05, y + 1.4), (0.46, 0.09, 0.46), q * 0.42, (0xe8e6e0, 0xc6cdd4)[q > 0], skip='bt')
    return k


# ---------------------------------------------------------------- where the white wall ends
def trestle():
    """A white board between two dark posts on splayed feet, an arm's length from the wall."""
    k = Kit()
    for s in (-1, 1):
        post(k, 'paint', s * 0.5, 0.0, 0.02, 1.1, 0.045, 0.045, 0x55544f, top=True)
        for q in (-1, 1): k.bar('paint', (s * 0.5, 0, 0.17), (s * 0.5, q * 0.34, 0.012), 0.05, 0.03, 0x4c4b47, skip='a')
        k.box('paint', s * 0.5 - 0.03, s * 0.5 + 0.03, -0.03, 0.03, 0.14, 0.2, 0x4a4945)
    k.box('paint', -0.475, 0.475, -0.016, 0.01, 0.6, 1.06, lambda u, v, y: mixed(0xeceae6, 0xc9ccd2, clamp(0.45 + 0.6 * noise(u * 3, y * 4, 3) + 0.4 * (0.8 - y))), skip='')
    k.box('paint', -0.475, 0.475, -0.02, 0.014, 0.585, 0.605, 0x6c6a65, skip='s'); return done(k, reach=0.5, strength=0.5)


def wbeam(k, u0, u1, y, front, back, v=0.0, h=0.31):
    """A steel rail's two waves, seen from both sides, y its middle."""
    P = [(-0.5, 0.0), (-0.36, 0.0), (-0.24, 0.075), (-0.1, 0.075), (0.0, 0.01), (0.1, 0.075), (0.24, 0.075), (0.36, 0.0), (0.5, 0.0)]
    for (a, p), (b, q) in zip(P, P[1:]):
        for s, c in ((-1, front), (1, back)):
            w = 0.0 if s < 0 else 0.004; col = lambda u, v_, y_, c=c, d=(p + q) / 2: mixed(dim(c, 0.72 if d < 0.03 else 0.88 if d < 0.07 else 1.04), RUST2, clamp(0.55 * noise(u * 2.1, y_ * 9, 6)))
            k.face('paint', [(u0, v + p + w, y + a * h), (u1, v + p + w, y + a * h), (u1, v + q + w, y + b * h), (u0, v + q + w, y + b * h)], col, (0, s * (b - a) * h, -s * (q - p)))


def maroonrail():
    """Two rails one over the other on three posts, painted a dull maroon on the side towards the track, a white bar laid before them."""
    k = Kit(); L = 4.5
    for y in (0.82, 0.42):
        for i in range(3): wbeam(k, -L / 2 + L * i / 3, -L / 2 + L * (i + 1) / 3, y, MAROON, 0x9aa09c, v=0.0)
    for u in (-1.95, 0.0, 1.95):                                      # I posts on the track's side of them
        for v0, v1, w in ((-0.15, -0.135, 0.065), (-0.03, -0.015, 0.065), (-0.135, -0.03, 0.008)): k.box('paint', u - w, u + w, v0, v1, -0.25, 1.04, lambda a, v, y: mixed(0x51372f, MAROON2, clamp(y * 1.2)), skip='b')
    k.box('paint', -1.1, 2.1, -0.24, -0.2, 0.56, 0.64, lambda u, v, y: mixed(0xf0ede8, 0xd3cfc8, clamp(0.5 + noise(u * 2, 1, 4))), skip='')
    for u in (-0.95, 1.95): k.box('paint', u - 0.02, u + 0.02, -0.2, -0.14, 0.58, 0.62, STEEL, skip='ns')
    return done(k, reach=0.6, strength=0.55)


def maroonrailfar():
    k = Kit()
    for y in (0.82, 0.42): sheet(k, 'paint', -2.25, 2.25, y - 0.15, y + 0.15, 0.03, 0x67403a); sheet(k, 'paint', -2.25, 2.25, y - 0.15, y + 0.15, 0.04, 0x8d938f, out=BACK)
    for u in (-1.95, 0.0, 1.95): k.box('paint', u - 0.06, u + 0.06, -0.12, 0.0, -0.25, 1.04, 0x5a3a34, skip='bs')
    sheet(k, 'paint', -1.1, 2.1, 0.56, 0.64, -0.22, 0xe6e2dc); return k


def crowdbar():
    """The police barrier of round zinc pipe, 2.3 m, on two flat feet."""
    k = Kit(); w, y0, y1, r, z = 1.13, 0.22, 1.08, 0.1, 0xb9c1c6
    pts = [(-w, y0 + r), (-w, y1 - r), (-w + 0.03, y1 - 0.03), (-w + r, y1), (w - r, y1), (w - 0.03, y1 - 0.03), (w, y1 - r), (w, y0 + r), (w - 0.03, y0 + 0.03), (w - r, y0), (-w + r, y0), (-w + 0.03, y0 + 0.03), (-w, y0 + r)]
    rod(k, 'paint', [(u, 0, y) for u, y in pts], 0.02, z, n=5)
    for i in range(14): u = -w + 2 * w * (i + 1) / 15; rod(k, 'paint', [(u, 0, y0), (u, 0, y1)], 0.008, dim(z, 0.92), n=3)
    for s in (-1, 1):
        u = s * (w - 0.18); rod(k, 'paint', [(u, -0.3, 0.02), (u, -0.24, 0.07), (u, 0.24, 0.07), (u, 0.3, 0.02)], 0.02, dim(z, 0.88), n=5); rod(k, 'paint', [(u, 0, 0.05), (u, 0, y0)], 0.02, dim(z, 0.88), n=5)
    return k


def crowdbarfar():
    k = Kit(); z = 0xb2babf
    for o in (-1, 1):
        for a, b, c, d in ((-1.13, 1.13, 1.05, 1.09), (-1.13, 1.13, 0.2, 0.24), (-1.15, -1.11, 0.24, 1.05), (1.11, 1.15, 0.24, 1.05)): sheet(k, 'paint', a, b, c, d, 0, z, out=(0, o, 0))
        for i in range(4): u = -0.68 + i * 0.453; sheet(k, 'paint', u - 0.006, u + 0.006, 0.24, 1.05, 0, dim(z, 0.9), out=(0, o, 0))
        for s in (-1, 1): sheet(k, 'paint', s * 0.95 - 0.02, s * 0.95 + 0.02, 0.05, 0.21, 0, 0xa0a8ad, out=(0, o, 0))
    for s in (-1, 1): k.box('paint', s * 0.95 - 0.02, s * 0.95 + 0.02, -0.3, 0.3, 0.02, 0.07, 0xa0a8ad, skip='bt')
    return k


def rustgate():
    """A narrow tall gate of brown steel in the fence, its leaf of netting, a rail across it at hip height."""
    k = Kit(); w, H = 0.6, 2.2; c = lambda u, v, y: mixed(0x74605a, 0x8f7568, clamp(0.5 + 0.8 * noise(u * 3, y * 2, 5)))
    for s in (-1, 1): post(k, 'paint', s * w, 0, -0.25, H, 0.07, 0.07, c, top=True)
    k.box('paint', -w, w, -0.03, 0.03, H - 0.06, H, c, skip='we')
    for y in (0.12, 0.98, H - 0.16): k.box('paint', -w + 0.06, w - 0.06, -0.018, 0.018, y, y + 0.04, c, skip='')
    for s in (-1, 1): k.box('paint', s * (w - 0.08) - 0.02, s * (w - 0.08) + 0.02, -0.018, 0.018, 0.12, H - 0.12, c, skip='bt')
    u0, u1, y0, y1 = -w + 0.08, w - 0.08, 0.16, H - 0.14
    k.face('mesh', [(u0, 0, y0), (u1, 0, y0), (u1, 0, y1), (u0, 0, y1)], 0x8d7a6e, FRONT, uv=[(u0, y0), (u1, y0), (u1, y1), (u0, y1)])
    k.box('paint', w - 0.2, w - 0.12, -0.035, 0.035, 1.02, 1.14, 0x4b4440, skip=''); return done(k, reach=0.4, strength=0.4)


# ---------------------------------------------------------------- small signs
def netboard():
    """A white board tied behind the net right under the fence's pipe, 0.78 by 0.42 m, a small plate hung under its right hand end and past it."""
    k = Kit(); c = lambda u, v, y: mixed(0xe6e4de, 0xc6c8c4, clamp(0.45 + 0.6 * noise(u * 3, y * 4, 3) + 0.6 * (1.55 - y)))
    grid(k, 'paint', lambda a, b: (-0.39 + 0.78 * a, 0.03, 1.43 + 0.42 * b), 4, 2, c, FRONT); k.box('paint', -0.39, 0.39, 0.03, 0.045, 1.43, 1.85, 0xb9b8b2, skip='n')
    k.box('paint', -0.47, -0.27, 0.025, 0.04, 1.10, 1.40, c, skip='')
    for i in range(3): y = 1.70 - 0.085 * i; sheet(k, 'paint', -0.27 + 0.05 * i, 0.29, y, y + 0.026, 0.02, 0xaeb4bb)                   # (grey lines: nothing to be read)
    for i in range(4): y = 1.33 - 0.055 * i; sheet(k, 'paint', -0.44, -0.31 - 0.02 * (i % 2), y, y + 0.016, 0.015, 0xb4b9be)
    for u, y in ((-0.36, 1.82), (0.36, 1.82), (-0.36, 1.46), (0.36, 1.46)): k.box('paint', u - 0.01, u + 0.01, 0.01, 0.03, y - 0.01, y + 0.01, 0x5d6166, skip='s')
    return k


def arrowsign():
    """A white square on a stick over the fence, a dark blue arrow to the left."""
    k = Kit(); y = 2.12; w = 0.18
    k.box('paint', -w, w, -0.03, -0.015, y - w, y + w, lambda u, v, q: mixed(0xf0eee9, 0xd9dadb, clamp(0.5 + 0.5 * noise(u * 5, q * 5, 2))), skip='')
    b = 0x34507e; f = -0.035
    k.face('paint', [(0.13, f, y), (0.01, f, y + 0.11), (0.01, f, y - 0.11)], b, FRONT); sheet(k, 'paint', -0.12, 0.01, y - 0.042, y + 0.042, f, b)
    post(k, 'paint', 0, 0.005, 0.9, y + 0.1, 0.03, 0.03, 0x8e8b84); return k


def whiteplate():
    k = Kit(); c = lambda u, v, y: mixed(0xefede7, 0xd2d3d0, clamp(0.4 + 0.7 * noise(u * 5, y * 5, 9)))
    k.box('paint', -0.225, 0.225, -0.05, -0.035, 1.32, 1.67, c, skip='')
    for i, (a, b) in enumerate(((-0.12, 0.16), (-0.17, 0.17), (-0.15, 0.17), (-0.02, 0.17))): y = 1.585 - 0.07 * i; sheet(k, 'paint', a, b, y, y + (0.032 if i == 0 else 0.02), -0.06, 0x9ba3ad)
    for u in (-0.19, 0.19): k.box('paint', u - 0.01, u + 0.01, -0.06, -0.05, 1.63, 1.65, 0x6a6e73, skip='s')
    return k


def signal():
    """The light panel by the wall after the start: a dark casing with a hood, blue over green."""
    k = Kit(); y0 = 1.45; d = 0x4b5057
    post(k, 'paint', 0, 0.12, -0.2, y0 + 0.5, 0.07, 0.07, GALV, top=True)
    k.box('paint', -0.25, 0.25, -0.02, 0.1, y0, y0 + 0.8, d, skip='')
    sheet(k, 'paint', -0.21, 0.21, y0 + 0.04, y0 + 0.76, -0.025, 0x33373d)
    for y, c, h in ((y0 + 0.58, 0x6fb4ff, 0xcfe6ff), (y0 + 0.22, 0x5fe39a, 0xd4ffe4)):
        for r, q, v in ((0.13, c, -0.03), (0.07, h, -0.035)):
            pts = [(r * math.cos(6.2832 * i / 10), v, y + r * math.sin(6.2832 * i / 10)) for i in range(10)]
            for i in range(0, 8, 2): k.face('lamp', [pts[0], pts[i + 1], pts[i + 2], pts[min(i + 3, 9)]] if i + 3 < 10 else [pts[0], pts[i + 1], pts[i + 2]], q, FRONT, lit=True)
        for s in (-1, 0, 1): a, b = 1.05 + 0.55 * s - 0.28 + 0.52, 1.05 + 0.55 * s + 0.28 + 0.52; k.face('sheet', [(0.145 * math.cos(a), -0.026, y + 0.145 * math.sin(a)), (0.145 * math.cos(b), -0.026, y + 0.145 * math.sin(b)), (0.145 * math.cos(b), -0.15, y + 0.15 * math.sin(b)), (0.145 * math.cos(a), -0.15, y + 0.15 * math.sin(a))], 0x3c4148, UP)
    k.box('paint', -0.27, 0.27, -0.05, 0.12, y0 + 0.8, y0 + 0.825, 0x5b6067); return k


# ---------------------------------------------------------------- huts
def stained(c, y0=0.0, y1=1.8, seed=0, foot=0x8a8578):
    """Paint with rain down it: paler high up, dirt and splashes at its foot."""
    return lambda u, v, y: mixed(mixed(dim(c, 1.03), dim(c, 0.88), clamp(0.45 + 0.7 * noise((u + v) * 1.9, y * 0.8, seed))), foot, clamp(0.55 - (y - y0) * 1.6) * 0.75)


def boxfar(w, d, h, c, roof, over=0.05, th=0.05, extra=None):
    k = Kit(); k.box('paint', -w / 2, w / 2, 0, d, -0.15, h, lambda u, v, y: dim(c, 0.84) if y < 0 else c, skip='bt'); k.box('paint', -w / 2 - over, w / 2 + over, -over, d + over, h, h + th, roof, skip='' if over > 0.1 else 'b')
    if extra: extra(k)
    return k


def ribbed(k, u0, u1, v0, v1, y0, y1, n, col, out):
    """Trapeze sheet from (u0, v0) to (u1, v1), n ribs of 3 cm, looking to `out` ((u, v))."""
    dx, dy = (u1 - u0) / n, (v1 - v0) / n; q = [(0, 0), (0.42, 0), (0.55, 0.028), (0.87, 0.028), (1.0, 0)]
    for i in range(n):
        for (a, p), (b, r) in zip(q, q[1:]):
            A, B = (u0 + dx * (i + a) + out[0] * p, v0 + dy * (i + a) + out[1] * p), (u0 + dx * (i + b) + out[0] * r, v0 + dy * (i + b) + out[1] * r)
            k.face('paint', [(*A, y0), (*B, y0), (*B, y1), (*A, y1)], col, (out[0] - (r - p) * dx * 30, out[1] - (r - p) * dy * 30, 0))


def blob(k, x, y, rx, ry, v, col, n=12, sq=2.6):
    """A rounded shape (a swollen oval) on a wall."""
    P = [(x + rx * math.copysign(abs(math.cos(t)) ** (2 / sq), math.cos(t)), y + ry * math.copysign(abs(math.sin(t)) ** (2 / sq), math.sin(t))) for t in (6.2832 * (i + 0.5) / n for i in range(n))]
    for i in range(1, n // 2): quad(k, [P[i - 1], P[i], P[n - 1 - i], P[n - i]], v, col)
    return P


def bluebox():
    """A twenty foot container, worn blue under a pale top rail, white swollen shapes over its left two thirds (nothing to be read), a pale scuffed
    patch, a dark spot and a red line in the right one. (The brown uprights the recordings show before it are the fence's posts.)"""
    k = Kit(); w, d, h, c = 3.03, 2.44, 2.59, 0x4a74ba; st = lambda u, v, y: mixed(mixed(dim(c, 1.05), 0x6a90c6, clamp(0.4 + 0.7 * noise(u * 0.8 + v, y * 0.9, 4))), 0x77645c, clamp(0.5 - y * 1.1) * 0.6 + (0.3 if y > 2.3 and noise(u * 3, v, 8) > 0.35 else 0))
    ribbed(k, -w + 0.1, w - 0.1, 0.06, 0.06, 0.15, h - 0.11, 15, st, (0, -1))
    for s in (-1, 1): ribbed(k, s * (w - 0.04), s * (w - 0.04), 0.08, d - 0.02, 0.15, h - 0.11, 5, st, (s, 0))
    sheet(k, 'paint', -w, w, 0.0, h, d, dim(c, 0.9), out=BACK, nu=4, ny=2); fr = lambda u, v, y: mixed(0x6489c4, 0x5075b0, clamp(0.5 + noise(u * 1.5, y * 2, 2)))
    k.box('paint', -w, w, 0.0, 0.08, 0.0, 0.16, dim(c, 0.72), skip='b'); k.box('paint', -w, w, 0.0, 0.08, h - 0.12, h - 0.03, fr, skip='t'); k.box('paint', -w, w, -0.005, 0.08, h - 0.03, h, 0xb9c8dc, skip='b')
    for s in (-1, 1):
        k.box('paint', s * (w - 0.06) - 0.06, s * (w - 0.06) + 0.06, 0.0, 0.14, 0.0, h, fr, skip='bt')
        for a, b in ((0.0, 0.16), (h - 0.12, h)): k.box('paint', s * (w - 0.02) - 0.02, s * (w - 0.02) + 0.02, 0.08, d, a, b, dim(c, 0.84), skip='nsb')
    grid(k, 'rust', lambda a, b: (-w + 2 * w * a, d * b, h - 0.005), 4, 2, lambda u, v, y: mixed(0x6f8db8, 0x8a7a6a, clamp(0.4 + 0.8 * noise(u, v, 6))), UP)
    v = 0.02; W, W2, ink = 0xe6eaee, 0xcdd3dc, 0x5b606f              # x to the right from the middle
    Q = lambda col, dv, *p: quad(k, list(p), v - dv, col)
    Q(0xc3d0e2, 0, (-2.92, 2.02), (-2.4, 2.1), (-2.3, 2.4), (-2.86, 2.36)); Q(0xb4c6de, 0, (-2.36, 2.12), (-1.7, 2.18), (-1.86, 2.33), (-2.3, 2.38)); Q(0x9fb6d6, 0, (-2.86, 0.7), (-2.56, 0.8), (-2.62, 1.5), (-2.8, 1.42))
    Q(W, 0, (-2.28, 0.3), (-1.46, 0.3), (-1.42, 1.94), (-2.42, 1.86)); Q(W2, 0, (-1.46, 0.3), (-0.9, 0.34), (-0.82, 1.36), (-1.44, 1.24))          # a tall one and what leans on it
    Q(W2, 0, (-1.38, 1.62), (-0.92, 1.56), (-0.98, 2.28), (-1.44, 2.3)); Q(0xaab3c2, 0, (-0.92, 1.66), (-0.5, 1.72), (-0.46, 2.24), (-0.94, 2.12))
    Q(W, 0.005, (-0.92, 0.32), (0.84, 0.32), (0.86, 0.95), (-0.88, 1.3)); Q(W, 0.005, (-0.88, 1.3), (0.86, 0.95), (0.62, 1.36), (-0.46, 1.52)); Q(W, 0.005, (-0.46, 1.52), (0.62, 1.36), (0.28, 1.55), (-0.1, 1.6))          # the wide low one, round at its right
    Q(W, 0.005, (-0.34, 1.84), (0.7, 1.8), (0.78, 2.2), (-0.36, 2.3)); Q(W, 0.005, (-0.36, 2.3), (0.78, 2.2), (0.66, 2.36), (-0.2, 2.38))
    for q, b, col in (([(-1.4, 1.5), (-0.98, 1.42), (-0.5, 1.63), (0.1, 1.7), (0.72, 1.64)], 0.07, ink), ([(-1.48, 0.92), (-1.12, 1.06), (-0.7, 1.02), (-0.3, 0.82)], 0.05, ink), ([(0.3, 2.34), (0.24, 2.08), (0.36, 1.84)], 0.045, 0x8d95a5),
                      ([(-1.44, 0.3), (-1.42, 1.1), (-1.36, 1.5)], 0.045, 0x7a86a0), ([(-0.62, 1.26), (-0.2, 1.36), (0.3, 1.24)], 0.035, 0xa7afbd), ([(-0.5, 2.3), (-0.42, 1.95), (-0.6, 1.72)], 0.05, 0x71809f)): stroke(k, q, b, v - 0.015, col)
    for p in (((2.02, 0.95), (2.5, 1.02), (2.44, 1.36), (2.14, 1.3)), ((2.1, 1.42), (2.58, 1.44), (2.62, 1.6), (2.16, 1.56)), ((2.3, 1.66), (2.62, 1.68), (2.58, 1.88), (2.24, 1.82)), ((1.72, 0.76), (2.4, 0.8), (2.36, 0.88), (1.78, 0.85))): Q(0x93acd0, 0, *p)
    blob(k, 1.95, 1.86, 0.13, 0.15, v, 0x3d4354, 8, 2.0); Q(0x9c5460, 0, (2.69, 0.25), (2.76, 0.25), (2.75, 2.4), (2.7, 2.4))
    return done(k, reach=0.8, strength=0.4)


def blueboxfar():
    def more(k):
        for p, c in ((((-2.28, 0.3), (-1.46, 0.3), (-1.42, 1.94), (-2.42, 1.86)), 0xdfe4e9), (((-1.46, 0.3), (0.86, 0.32), (0.8, 1.1), (-1.44, 1.3)), 0xd6dbe2), (((-0.9, 1.24), (0.8, 1.08), (0.4, 1.52), (-0.4, 1.52)), 0xdfe4e9),
                     (((-1.42, 1.66), (-0.4, 1.72), (-0.42, 2.3), (-1.44, 2.3)), 0xbcc4cf), (((-0.36, 1.84), (0.74, 1.8), (0.74, 2.36), (-0.36, 2.38)), 0xdfe4e9), (((-2.92, 2.02), (-1.7, 2.18), (-1.86, 2.34), (-2.86, 2.38)), 0xb4c4db),
                     (((2.08, 0.95), (2.5, 1.0), (2.6, 1.88), (2.2, 1.8)), 0x7f9cc8), (((1.83, 1.72), (2.07, 1.72), (2.07, 2.0), (1.83, 2.0)), 0x465069), (((2.69, 0.25), (2.76, 0.25), (2.76, 2.4), (2.69, 2.4)), 0x8f5a6a)): quad(k, p, -0.02, c)
        quad(k, [(-3.03, 2.55), (3.03, 2.55), (3.03, 2.59), (-3.03, 2.59)], -0.01, 0xb0bfd4)
    return boxfar(6.06, 2.44, 2.56, 0x5078b8, 0x7587a2, 0.0, 0.03, extra=more)


def darkhut():
    """The dark grey hut at the end of the stand's wall: a pale turquoise double door, each leaf with its small window, a flat roof reaching out.
    By the laser flight: its roof 6.0 by 5.4 m, 2.9 m over the ground."""
    k = Kit(); w, d, h, dt = 2.7, 4.8, 2.7, 2.2; c = 0x7d8084; st = stained(c, 0, h, 7, 0x837f74)
    k.box('concrete', -w - 0.05, w + 0.05, -0.05, d + 0.05, -0.2, 0.06, CONC2, skip='b')
    U0, U1 = -1.75, -0.25                                              # the door, on the viewer's right
    grid(k, 'plaster', lambda a, b: (U1 + (w - U1) * a, 0, 0.06 + (h - 0.06) * b), 3, 4, st, FRONT); grid(k, 'plaster', lambda a, b: (-w + (U0 + w) * a, 0, 0.06 + (h - 0.06) * b), 1, 4, st, FRONT)
    sheet(k, 'plaster', U0, U1, dt, h, 0, st, nu=2)
    for s in (-1, 1): grid(k, 'plaster', lambda a, b, s=s: (s * w, d * a, 0.06 + (h - 0.06) * b), 3, 3, st, (s, 0, 0))
    sheet(k, 'plaster', -w, w, 0.06, h, d, st, out=BACK, nu=3, ny=2)
    for a, b, o in ((U0, U0, (1, 0, 0)), (U1, U1, (-1, 0, 0))): k.face('plaster', [(a, 0, 0.06), (a, 0.07, 0.06), (a, 0.07, dt), (a, 0, dt)], dim(c, 0.8), o)
    k.face('plaster', [(U0, 0, dt), (U1, 0, dt), (U1, 0.07, dt), (U0, 0.07, dt)], dim(c, 0.6), DOWN)
    sheet(k, 'paint', U0, U1, 0.06, dt, 0.085, 0x2f3538)            # (dark behind the leaves, or one looks through their gaps)
    t = 0xa9d2cf; dc = stained(t, 0.06, dt, 9, 0x7f8c86); m = (U0 + U1) / 2
    for a, b, hs in ((U0 + 0.02, m - 0.006, 1), (m + 0.006, U1 - 0.02, -1)):
        x0, x1, y0, y1 = a + 0.2, b - 0.2, 1.48, 1.92                 # its window
        for p, q, r, s in ((a, b, 0.09, y0), (a, b, y1, dt - 0.02), (a, x0, y0, y1), (x1, b, y0, y1)): sheet(k, 'paint', p, q, r, s, 0.05, dc, ny=2 if r < 0.1 else 1)
        sheet(k, 'glass', x0, x1, y0, y1, 0.075, 0x45565f)
        for p, q, r, s in ((x0 - 0.03, x1 + 0.03, y0 - 0.03, y0), (x0 - 0.03, x1 + 0.03, y1, y1 + 0.03), (x0 - 0.03, x0, y0, y1), (x1, x1 + 0.03, y0, y1)): k.box('paint', p, q, 0.034, 0.075, r, s, dim(t, 1.06), skip='s')
        k.box('paint', a + 0.1, b - 0.1, 0.04, 0.05, 0.3, 1.2, dim(t, 0.94), skip='s'); k.box('paint', (m + hs * -0.08) - 0.012, (m + hs * -0.08) + 0.012, 0.0, 0.05, 1.0, 1.16, 0x5d6468, skip='s')
    sheet(k, 'paint', m - 0.006, m + 0.006, 0.09, dt - 0.02, 0.06, 0x3b4649)
    k.box('paint', 0.5, 0.82, -0.09, 0.0, 1.45, 1.9, 0xb9bdbf, skip='s'); rod(k, 'paint', [(0.66, -0.04, 1.9), (0.66, -0.04, h)], 0.015, 0xb0b4b6, n=4)          # a fuse box and its pipe
    k.box('paint', -w - 0.32, w + 0.32, -0.4, d + 0.2, h, h + 0.17, lambda u, v, y: mixed(0xd9d5cb, 0xaaa598, clamp(0.45 + noise(u * 1.7, v * 1.3 + y * 5, 6))), skip='t')
    grid(k, 'rust', lambda a, b: (-w - 0.32 + (2 * w + 0.64) * a, -0.4 + (d + 0.6) * b, h + 0.17), 4, 3, lambda u, v, y: mixed(0x77746c, MOSS2, clamp(0.35 + 0.8 * noise(u, v, 3))), UP)
    return done(k, reach=1.2, strength=0.55)


def darkhutfar():
    def more(k):
        sheet(k, 'paint', -1.73, -0.27, 0.09, 2.18, -0.02, 0x9fc4c1)
        for u in (-1.37, -0.63): sheet(k, 'paint', u - 0.15, u + 0.15, 1.48, 1.92, -0.03, 0x4d5c64)
    k = boxfar(5.4, 4.8, 2.7, 0x777a7e, 0xbdb9ae, 0.32, 0.17, extra=more); return k


def lowhut():
    """The low house behind the bent fence of the first bend, its long side to the coming driver (10 x 5.5 m, roof 2.75 m, by the laser flight): ochre brick
    with two old windows painted over in the half that lies in the wood, the dark flat roof going on over an open place on thin posts towards the track."""
    k = Kit(); L, d, h, w0, w1 = 5.0, 5.5, 2.42, -0.35, 4.75; c = 0xa39a83; st = lambda u, v, y: mixed(stained(c, 0, h, 12, 0x8d8070)(u, v, y), 0x8d7c69, clamp(0.25 + 0.8 * noise((u + v) * 1.1, y * 1.6, 17)))
    wins = ((3.4, 1.15), (0.95, 2.05)); y0, y1 = 0.95, 2.02; xs = [w0, 0.95 - 1.025, 0.95 + 1.025, 3.4 - 0.575, 3.4 + 0.575, w1]
    grid(k, 'plaster', lambda a, b: (w0 + (w1 - w0) * a, 0.15, 0.1 + (y0 - 0.1) * b), 6, 2, st, FRONT); grid(k, 'plaster', lambda a, b: (w0 + (w1 - w0) * a, 0.15, y1 + (h - y1) * b), 6, 1, st, FRONT)
    for a, b in ((xs[0], xs[1]), (xs[2], xs[3]), (xs[4], xs[5])): sheet(k, 'plaster', a, b, y0, y1, 0.15, st)
    for s in (-1, 1): u = w1 if s > 0 else w0; grid(k, 'plaster', lambda a, b, u=u: (u, 0.15 + (d - 0.4) * a, 0.1 + (h - 0.1) * b), 3, 2, st, (s, 0, 0))
    sheet(k, 'plaster', w0, w1, 0.1, h, d - 0.25, st, out=BACK, nu=3, ny=2); k.box('concrete', w0 - 0.04, w1 + 0.04, 0.11, d - 0.21, -0.2, 0.12, lambda u, v, y: mixed(CONC2, MOSS2, clamp(0.55 - y * 1.5)), skip='b')
    for n, (u, w) in enumerate(wins):                                 # each shut with a pale board in its reveal, grey blue scribble and patches over it
        a, b = u - w / 2, u + w / 2; grid(k, 'paint', lambda p, q: (a + w * p, 0.2, y0 + (y1 - y0) * q), 4, 2, stained(0xd3d8d8, 0.7, 2.0, n + 3, 0x9ea5a5), FRONT)
        for p, r, q, t, o in ((a, a, y0, y1, (1, 0, 0)), (b, b, y0, y1, (-1, 0, 0))): k.face('plaster', [(p, 0.15, q), (p, 0.2, q), (p, 0.2, t), (p, 0.15, t)], dim(c, 0.72), o)
        k.box('concrete', a - 0.06, b + 0.06, 0.09, 0.2, y0 - 0.07, y0, 0x9a958b, skip='s'); k.box('plaster', a - 0.1, b + 0.1, 0.135, 0.15, y1, y1 + 0.13, 0x94765f, skip='s')
        r = random.Random(40 + n)
        for i in range(9 if n else 5):                                # (sprayed smears one over the other and a loop or two, no letters)
            x, y = -b + 0.14 + w * (0.55 if n else 0.72) * r.random(), y0 + 0.2 + 0.62 * r.random(); e, f = 0.1 + 0.13 * r.random(), 0.07 + 0.12 * r.random(); c3 = [0x8794a2, 0x66727f, 0x9fabb8, 0x515c69, 0xb9c2ca][i % 5]; g = lambda: 0.75 + 0.5 * r.random()
            quad(k, [(max(-b + 0.03, x - e * g()), y - f * g()), (min(-a - 0.03, x + e * g()), y - f * g()), (min(-a - 0.03, x + e * g()), y + f * g()), (max(-b + 0.03, x - e * g()), y + f * g())], 0.195 - 0.005 * (i % 3), c3)
        for i in range(2 if n else 1): x, y, e = -b + (0.45 + 0.62 * i if n else 0.6), y0 + 0.62 - 0.12 * i, 0.17; stroke(k, [(x + e * 1.2 * math.cos(t), y + 1.5 * e * math.sin(t)) for t in (0.2, 0.95, 1.8, 2.6, 3.5, 4.3)], 0.04, 0.175, 0x434d5a)
        if n: quad(k, [(-a - 0.42, y0 + 0.06), (-a - 0.05, y0 + 0.06), (-a - 0.05, y1 - 0.16), (-a - 0.42, y1 - 0.12)], 0.17, 0xa3b9cf); quad(k, [(-a - 1.05, y0 + 0.2), (-a - 0.5, y0 + 0.15), (-a - 0.55, y1 - 0.2), (-a - 1.0, y1 - 0.14)], 0.17, 0x9fabb6)
    for u, v in ((-4.75, 0.25), (-2.9, 0.25), (-4.75, 5.2), (-2.6, 5.2)): post(k, 'paint', u, v, -0.2, h, 0.08, 0.08, lambda a, b, y: mixed(0xb9b4aa, 0x857d72, clamp(0.8 - y * 0.5)))
    k.box('wood', -L + 0.1, w0, 0.2, 0.3, h - 0.14, h, 0x6e6259, skip='tw'); k.box('wood', -L + 0.1, w0, d - 0.35, d - 0.25, h - 0.14, h, 0x6e6259, skip='tw')
    k.box('wood', -L, L, 0.0, d, h, h + 0.32, lambda u, v, y: mixed(0x6a625c, 0x4c4743, clamp(0.5 + 0.8 * noise((u + v) * 1.4, y * 4, 2))), skip='tb')
    grid(k, 'boards', lambda a, b: (-L + 2 * L * a, d * b, h), 4, 2, 0x7a6c62, DOWN)
    grid(k, 'rust', lambda a, b: (-L - 0.03 + (2 * L + 0.06) * a, -0.03 + (d + 0.06) * b, h + 0.33), 6, 3, lambda u, v, y: mixed(0x5a5550, 0x73774f, clamp(0.35 + 0.9 * noise(u * 0.8, v * 1.1, 3))), UP)
    return done(k, reach=1.2, strength=0.5)


def lowhutfar():
    k = Kit(); k.box('paint', -5.0, 5.0, 0, 5.5, 2.42, 2.75, 0x55504b, skip=''); k.box('paint', -0.35, 4.75, 0.15, 5.25, -0.1, 2.42, 0x9f9381, skip='bt')
    for u, w, c in ((3.4, 1.15, 0xb0b6ba), (0.95, 2.05, 0xaeb7bf)): sheet(k, 'paint', u - w / 2, u + w / 2, 0.95, 2.02, 0.12, c)
    for u, v in ((-4.75, 0.2), (-2.9, 0.2), (-4.75, 5.16), (-2.6, 5.16)): k.box('paint', u - 0.045, u + 0.045, v, v + 0.09, -0.1, 2.42, 0xa09a90, skip='bts' + ('e' if v > 1 else ''))
    return k


# ---------------------------------------------------------------- tyres
def tyre(k, at, axis, R, w, seed, n=8):
    """One tyre: its axis a direction (u, v, y), at its middle; tread, shoulders and the dark inside, in three bands."""
    A = Vector(axis).normalized(); r = Vector((1, 0, 0)) if abs(A[0]) < 0.8 else Vector((0, 1, 0)); X = (r - A * r.dot(A)).normalized(); Y = A.cross(X); C = Vector(at); f = random.Random(seed).random()
    prof = [(0.97, -0.5), (1.0, 0.3), (0.74, 0.5), (0.52, 0.05)]; cs = [0x55555a, 0x67666a, 0x5f6064, 0x2c2d31]
    for (a, p), (b, q), c1, c2 in zip(prof, prof[1:], cs, cs[1:]):
        for i in range(n):
            t, s = 6.2832 * (i + f) / n, 6.2832 * (i + 1 + f) / n; nr, na = (q - p) * w, (a - b) * R; pts, nor, col = [], [], []
            for m, z, th, c in ((a, p, t, c1), (a, p, s, c1), (b, q, s, c2), (b, q, t, c2)):
                e = X * math.cos(th) + Y * math.sin(th); P = C + e * m * R + A * z * w; pts.append(P); nor.append((e * nr + A * na).normalized())
                col.append(soft(mixed(dim(c, 0.92 + 0.2 * f), 0x8a877f, clamp(0.12 + 0.3 * noise(P[0] * 4, P[1] * 4 + P[2] * 3, seed)))))
            k._smooth('paint', pts, nor, col)


def mound(k, L, D, h, v0, c, n=9):
    """The heap's body: a low flat topped mound of dark rubber, L along the track, D deep from v0."""
    ring = lambda f, y: [(f * L / 2 * math.cos(6.2832 * i / n), v0 + D / 2 + f * D / 2 * math.sin(6.2832 * i / n), y * (1 + 0.16 * noise(i * 1.3, y, 5))) for i in range(n)]; R = [ring(1.0, 0.0), ring(0.84, h * 0.5), ring(0.4, h)]
    for A, B in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; k.face('paint', [A[i], A[j], B[j], B[i]], c, ((A[i][0] + A[j][0]) * D / L, (A[i][1] + A[j][1] - 2 * v0 - D) * L / D, 1.2))
    for i in range(1, n - 1): k.face('paint', [R[2][0], R[2][i], R[2][i + 1]], c, UP)


def tyreheap():
    """Spare tyres thrown on a low heap across the old road, 5.2 x 3 m and 0.8 m high (as wide and as low as the recording has it)."""
    k = Kit(); mound(k, 4.6, 2.7, 0.50, 0.15, lambda u, v, y: mixed(0x36373b, 0x4a4a4d, y)); r = random.Random(4)
    for i, (u, v, y, ax) in enumerate(((-1.98, 0.75, 0.13, (-0.15, -0.1, 1)), (-1.3, 0.36, 0.14, (0, -0.2, 1)), (-0.52, 0.22, 0.14, (0.05, -0.15, 1)), (0.22, 0.3, 0.16, (0.1, -0.35, 1)), (0.98, 0.26, 0.13, (0, -0.1, 1)), (1.72, 0.55, 0.14, (0.2, -0.1, 1)),
                                       (-1.5, 1.05, 0.42, (-0.35, -0.3, 1)), (-0.82, 0.8, 0.48, (-0.1, -0.45, 1)), (-0.08, 0.78, 0.55, (0.1, -0.3, 1)), (0.68, 0.82, 0.5, (0.2, -0.5, 1)), (1.38, 1.05, 0.42, (0.5, -0.3, 1)),
                                       (-0.75, 1.45, 0.82, (-0.3, -0.1, 1)), (0.0, 1.35, 0.94, (0.15, -0.25, 1)), (0.75, 1.5, 0.8, (0.35, 0.05, 1)), (2.12, 1.25, 0.16, (0.2, 0, 1)), (-1.55, 2.0, 0.36, (-0.4, 0.3, 1)), (1.84, 0.12, 0.30, (0.30, -0.62, 0.72)))):
        tyre(k, (u * 1.14, v, y if y < 0.2 else 0.17 + (y - 0.17) * 0.58), ax, 0.31 + 0.03 * r.random(), 0.2 + 0.03 * r.random(), i)
    return done(k, reach=0.7, strength=0.6)


def tyreheapfar():
    k = Kit(); mound(k, 5.15, 2.95, 0.70, 0.0, lambda u, v, y: mixed(0x434347, 0x56565a, y), n=11)
    return k


MADE = {f.__name__: f for f in (barrel, barreltwo, barreldark, barreldarkfar, barrelfar, barrelmoss, barrelmossfar, longshed, longshedfar, longshedb, longshedbfar, bigshed, bigshedfar, chequer, chequerfar, chequerred, chequerredfar,
                                clothwhat, clothname, disc, backboard, campole, campolefar, camdome, camdomefar, trestle, maroonrail, maroonrailfar, crowdbar, crowdbarfar, rustgate, netboard, arrowsign,
                                whiteplate, signal, bluebox, blueboxfar, darkhut, darkhutfar, lowhut, lowhutfar, tyreheap, tyreheapfar)}
MADE['barreltwofar'] = lambda: vaultfar(False, 1.0); MADE['clothwhatfar'] = clothfar; MADE['clothnamefar'] = lambda: clothfar(ends=(1, -1))
for y in CARS: MADE[f'cloth{y}'] = lambda y=y: cloth(y); MADE[f'cloth{y}far'] = lambda y=y: clothfar(blot=CARS[y])
MADE.update({f'plate{n}': (lambda n=n: plate(n, stake=n == '13')) for n in ('8B', '10A', '11B', '12A', '13', '13A', '14', '15', '16')}); MADE['plateold'] = lambda: plate('', faded=True)
bake('posts', MADE)
