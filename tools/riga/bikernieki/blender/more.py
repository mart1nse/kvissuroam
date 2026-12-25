"""Biķernieki's small things that the first pages left out (Martin, 24 Dec 2026: "go frame by frame to add all the details in blender, as much
as you can see"), as street photographs and the two recordings show them (looked at only):

    /path/to/python-with-bpy tools/riga/bikernieki/blender/more.py [names]        -> public/data/riga/bake/bikmore.bin

v = 0 the face towards the track, y = 0 the ground, +u the LEFT hand as seen from the track. What is a bay runs from u = -L/2 to L/2:
  cablerail   4.5 m   the thin pipe rail over the first left wall, a white cable and tape tied along it, light netting under it; cablerailend its pipe
                      bent down in a round corner where a piece begins (its pipe comes from -u, the driver's right; turned about where one ends)
  stockfence  2.4 m   pale flat posts with light knotted netting and level wires, no pipe on top
  edging      2.0 m   a line of cream kerbstones 10 cm wide, 8 cm out of the ground
  barepanel   6.0 m   the high bare panel along the first gravel bed, 1.7 m, 0.2 m thick: water stains, tyre scuffs, cracks, a joint at its end
Single things:
  slatrail 5 m of maroon boards one over the other; pinkend the pink board at a stand's corner; plate2A, plate11A the marshals' numbers, as posts.py
  makes the others; notice, whiteboard boards without a letter; digitboard the time under stand 2's roof; stonepile, chips1, chips2 broken stone;
  grating a slotted drain, flat; pipegap the pipe over the gap in the right wall; stump1, stump2 old concrete posts; orangebox; sod;
  tyreshort1 .. 3 low free stacks (three black, two black, two rusty red; origin their middle), tyreedge a tyre on its edge; beltflap a sheet of belt
  folded off a stack's top; whiteslab; leanpole; redletters a board in the wood, its letters red bars
Marks on a wall, flat pieces a centimetre before its face (origin on the wall's face at the foot):
  scrape1 level white, 2 m; scrape2 slanted chalk strokes, 1.6 m; scrape3 dark, 2.5 m, and scrape4 the same on the leaning face of a jersey block; spill white run down from the top edge (of a wall of 0.64 m);
  rusthole two rust hollows with white rims
"""
from bik import *
import bmesh                                                      # (after bik.py, which brings Blender)

CREAM, CREAM2, PANEL, PANEL2, WET = 0xe6e0cf, 0xd3ccb8, 0xc9c4b6, 0xbab4a6, 0x7d7a70
PIPEG, PIPEG2, POSTB, CABLEW = 0x8e9093, 0x74736f, 0x635a54, 0xf1efea
MAROON, MAROON2, PINK, PINK2 = 0x7c5e56, 0x5f4a44, 0xd4afa6, 0xc29a92
CHALK, SCUFF, RUSTP, RUSTD = 0xd4d0c5, 0x4e4b48, 0x786456, 0x5a4d45
PLATE, PLATE2, SIDE = 0xc9434a, 0xb23a43, 0xd8d5cc                 # (posts.py's)


# ---------------------------------------------------------------- tools
def clamp(x, a=0.0, b=1.0): return a if x < a else b if x > b else x


def noise(x, y, seed=0):
    def h(i, j):
        q = math.sin(i * 127.1 + j * 311.7 + seed * 74.7) * 43758.5453
        return (q - math.floor(q)) * 2 - 1
    i, j = math.floor(x), math.floor(y); f, g = x - i, y - j; f, g = f * f * (3 - 2 * f), g * g * (3 - 2 * g)
    return (h(i, j) * (1 - f) + h(i + 1, j) * f) * (1 - g) + (h(i, j + 1) * (1 - f) + h(i + 1, j + 1) * f) * g


def rod(k, part, path, r, col, n=6, caps=''):
    """A round pipe along points (u, v, y), r and col a figure or one a point; caps: 'a', 'z' the ends that are closed."""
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


def sheet(k, part, u0, u1, y0, y1, v, col, out=FRONT, nu=1, ny=1):
    for i in range(nu):
        for j in range(ny):
            a, b = u0 + (u1 - u0) * i / nu, u0 + (u1 - u0) * (i + 1) / nu; c, e = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
            k.face(part, [(a, v, c), (b, v, c), (b, v, e), (a, v, e)], col, out)


def dia(u, y, w, h): a, b = u * 0.1 / w, y * 0.1 / h; return a + b, a - b


def twine(k, us, y0, y1, v, col, w):
    """Chain-link netting: the game's sheet of wires laid cornerwise."""
    for a, b in zip(us, us[1:]):
        q = [(a, y0), (b, y0), (b, y1), (a, y1)]; k.face('twine', [(p[0], v, p[1]) for p in q], col, FRONT, uv=[dia(*p, w, w) for p in q])


GLYPH = {'1': [[(0.2, 0.76), (0.6, 1), (0.6, 0)]], '2': [[(0.05, 0.76), (0.25, 0.97), (0.7, 0.98), (0.93, 0.74), (0.75, 0.47), (0.04, 0.03), (1, 0.03)]],
         'A': [[(0, 0), (0.5, 1), (1, 0)], [(0.2, 0.32), (0.8, 0.32)]]}
RING = [(0.21, 0.08), (0.29, 0.26), (0.38, 0.44), (0.47, 0.62), (0.51, 0.82), (0.42, 1.0), (0.31, 0.87), (0.17, 0.73), (0.03, 0.58), (-0.01, 0.38), (-0.03, 0.18), (-0.13, 0.02), (-0.28, -0.12),
        (-0.46, -0.22), (-0.64, -0.31), (-0.63, -0.49), (-0.54, -0.67), (-0.45, -0.86), (-0.29, -0.92), (-0.13, -0.8), (-0.02, -0.63), (0.06, -0.46), (0.22, -0.34), (0.31, -0.16), (0.22, 0.01)]


def stroke(k, pts, w, v, col, shut=False, part='paint'):
    """A line of flat quads through pts (x to the RIGHT as the driver sees it, y), mitred, on the plane v, looking to the driver."""
    n = len(pts); L, R = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[i - 1] if i or shut else pts[i]; b = pts[(i + 1) % n] if i < n - 1 or shut else pts[i]
        d1, d2 = ((x - a[0], y - a[1]) if a != (x, y) else (b[0] - x, b[1] - y)), ((b[0] - x, b[1] - y) if b != (x, y) else (x - a[0], y - a[1]))
        l1, l2 = math.hypot(*d1) or 1, math.hypot(*d2) or 1; n1, n2 = (-d1[1] / l1, d1[0] / l1), (-d2[1] / l2, d2[0] / l2)
        m = (n1[0] + n2[0], n1[1] + n2[1]); q = m[0] * n1[0] + m[1] * n1[1]; q = max(q, 0.62); m = (m[0] / q * w / 2, m[1] / q * w / 2)
        L.append((x + m[0], y + m[1])); R.append((x - m[0], y - m[1]))
    for i in range(n if shut else n - 1):
        j = (i + 1) % n; k.face(part, [(-p[0], v, p[1]) for p in (L[i], L[j], R[j], R[i])], col, FRONT)


def text(k, s, x, y, w, h, gap, bold, v, col):
    adv = [w * (0.62 if c == '1' else 1) for c in s]; W = sum(adv) + gap * (len(s) - 1); a = x - W / 2
    for c, q in zip(s, adv):
        off = 0.3 if c == '1' else 0
        for g in GLYPH[c]: stroke(k, [(a + (p - off) * w, y + r * h) for p, r in g], bold, v, col)
        a += q + gap


def lump(k, part, at, size, seed, col, n=9, spin=0.0, low=None, tilt=None):
    """A broken stone: the hull of a box of this size (w, d, h) with its corners knocked in, one of them gone (n under 8: a splinter of n points),
    each side its own shade; what looks straight down and what lies under `low` is left out."""
    r = random.Random(seed); b = bmesh.new(); c, s = math.cos(spin), math.sin(spin); tilt = 0.3 * r.uniform(-1, 1) if tilt is None else tilt; ct, st = math.cos(tilt), math.sin(tilt); pts = []
    if n < 8:
        for i in range(n): z = -1 + 2 * (i + 0.5) / n; a = i * 2.39996 + r.random() * 0.9; q = math.sqrt(1 - z * z); m = 0.8 + 0.35 * r.random(); pts.append((q * math.cos(a) * m, q * math.sin(a) * m, z * 0.9))
    else:
        gone = r.randrange(4, 8)                                      # (one upper corner broken off: three points for it)
        for i in range(8):
            x, y, z = (1 if i & 1 else -1), (1 if i & 2 else -1), (1 if i & 4 else -1); j = lambda: 1 - 0.36 * r.random() ** 1.5
            if i == gone and n > 8: q = 0.25 + 0.3 * r.random(); pts += [(x * (1 - 2 * q), y * j(), z * j()), (x * j(), y * (1 - 2 * q), z * j()), (x * j(), y * j(), z * (0.8 - 2 * q))]
            else: pts.append((x * j(), y * j(), z * j()))
    for x, y, z in pts:
        x, y, z = x * size[0] / 2, y * size[1] / 2, z * size[2] / 2; x, z = x * ct - z * st, x * st + z * ct; b.verts.new((at[0] + x * c - y * s, at[1] + x * s + y * c, at[2] + z))
    bmesh.ops.convex_hull(b, input=b.verts); b.normal_update(); mid = Vector(at); low = at[2] - size[2] * 0.3 if low is None else low
    bmesh.ops.dissolve_limit(b, angle_limit=0.16, verts=b.verts, edges=b.edges)                                # (flat sides whole)
    for f in b.faces:
        o = f.normal if f.normal.dot(f.calc_center_median() - mid) > 0 else -f.normal
        if o[2] < -0.9 or max(v.co[2] for v in f.verts) < low: continue
        t = 0.86 + 0.24 * r.random(); k.face(part, [tuple(v.co) for v in f.verts], (lambda t: lambda u, v, y: dim(mixed(0x837c6c, col, clamp(0.45 + (y - at[2] + size[2] / 2) / size[2])), t))(t), tuple(o))
    b.free()


def strip(k, pts, w, v, col, end, flip=1):
    """One ragged scrape through pts (u, y): nothing wide at both ends, w (a figure or one an inner point) between; 2 triangles a piece."""
    n = len(pts); w = w if isinstance(w, (list, tuple)) else [w] * (n - 2)
    L = [pts[0]] + [(u, y + q / 2) for (u, y), q in zip(pts[1:-1], w)] + [pts[-1]]; R = [pts[0]] + [(u, y - q / 2) for (u, y), q in zip(pts[1:-1], w)] + [pts[-1]]
    at = v if callable(v) else (lambda y: v); a, b, c = soft(col), soft(end), Vector(FRONT)
    for i in range(n - 1):
        p = [(L[i], i), (R[i], i), (R[i + 1], i + 1), (L[i + 1], i + 1)]
        if i == 0: p = [p[0], p[2], p[3]]
        elif i == n - 2: p = p[:3]
        k._smooth('paint', [(u, at(y), y) for (u, y), _ in p], [c] * len(p), [b if j in (0, n - 1) else a for _, j in p])


# ---------------------------------------------------------------- the rail with the white cable
CR, CH = 4.5, 1.0


def cablerail():
    k = Kit(); e = CR / 2
    rod(k, 'paint', [(0.02, 0.01, -0.35), (0.0, 0.0, CH - 0.02)], [0.024, 0.021], [dim(POSTB, 0.85), POSTB], n=5)
    sag = lambda u: CH - 0.012 * math.sin(u * 2.1) * (abs(u) < e - 0.01)
    rod(k, 'paint', [(u, 0, sag(u)) for u in (-e, -1.1, 0, 1.2, e)], 0.025, [PIPEG, PIPEG2, PIPEG, dim(PIPEG2, 0.9), PIPEG], n=5)
    k.shade(reach=0.4, rays=20, strength=0.5, ground=None)
    y = lambda u: CH + 0.012 + 0.03 * math.sin(u * 2 * math.pi / CR * 2 + 0.6) + 0.014 * math.sin(u * 2 * math.pi / CR * 5)
    us = [-e + CR * i / 11 for i in range(12)]; rod(k, 'paint', [(u, -0.036, y(u)) for u in us], 0.0095, CABLEW, n=3)                     # the cable, lying along it
    for u, a in ((-1.62, 0.03), (-0.48, 0.045), (0.55, 0.03), (1.72, 0.035)):               # tape round pipe and cable
        for (v0, y0), (v1, y1), o in (((-0.047, -0.034), (-0.047, 0.036), FRONT), ((-0.047, 0.036), (0.03, 0.036), UP), ((0.03, 0.036), (0.03, -0.034), BACK)):
            k.face('paint', [(u - a, v0, CH + y0), (u + a, v0, CH + y0), (u + a, v1, CH + y1), (u - a, v1, CH + y1)], CABLEW, o)
    k.face('paint', [(-0.52, -0.05, CH - 0.03), (-0.455, -0.05, CH - 0.03), (-0.47, -0.062, CH - 0.18), (-0.5, -0.058, CH - 0.19)], 0xe2ded4, FRONT)       # and a loose end of it
    ring = [(1.06 + 0.062 * math.cos(t), CH + 0.005 + 0.062 * math.sin(t)) for t in (math.pi / 4 * i for i in range(8))]                   # a pale round thing tied on, one a bay
    k.face('paint', [(u, -0.062, y) for u, y in ring], lambda u, v, y: mixed(0xcfc9ba, 0xf0ece0, clamp((y - CH + 0.06) / 0.1)), FRONT); k.face('paint', [(u, 0.034, y) for u, y in ring], 0xc4beb0, BACK)
    k.box('paint', 1.0, 1.12, -0.06, 0.034, CH - 0.035, CH + 0.045, 0xc9c3b4, skip='nsb')
    twine(k, [-e, -0.8, 0.9, e], 0.03, CH - 0.03, 0.026, lambda u, v, y: mixed(0x9c9a92, 0xb9bcbc, clamp(y + 0.2 * math.sin(u * 3))), 0.12)
    return k


def cablerailfar():
    k = Kit(); e = CR / 2
    for v, o in ((-0.02, FRONT), (0.02, BACK)):
        sheet(k, 'paint', -e, e, CH - 0.025, CH + 0.025, v, 0xa6a7a6, o); sheet(k, 'paint', -0.022, 0.022, -0.3, CH - 0.02, v, POSTB, o)
    sheet(k, 'paint', -e, e, CH - 0.06, CH - 0.035, -0.022, 0xdedbd4)
    twine(k, [-e, e], 0.03, CH - 0.03, 0.026, 0xaeb0ae, 0.12)
    return k


def cablerailend():
    """The pipe's end: bent down in a round corner to the ground, tape wound where the cable stops."""
    k = Kit(); q = [(-0.45, 0, CH)] + [(-0.3 + 0.3 * math.sin(a), 0, CH - 0.3 + 0.3 * math.cos(a)) for a in (0.0, 0.45, 0.9, 1.3, 1.5708)] + [(0, 0, 0.3), (0.0, 0, -0.35)]
    rod(k, 'paint', q, 0.027, [PIPEG, 0xd8d3ca, 0xe9e6df, 0xd9c9c2, 0xe9e6df, 0xd6c5bd, 0xdad5cc, dim(POSTB, 0.9)], n=6)                  # (bound with white tape)
    k.shade(reach=0.4, rays=20, strength=0.5, ground=None)
    rod(k, 'paint', [(-0.45, -0.034, CH - 0.02), (-0.25, -0.036, CH - 0.03), (-0.06, -0.036, CH - 0.17), (-0.012, -0.036, 0.62), (0.02, -0.04, 0.4), (-0.015, -0.036, 0.12)], 0.0095, 0xc9a9a2, n=3)
    for y, a in ((CH - 0.38, 0.04), (0.5, 0.03)):
        for (u0, v0), (u1, v1), o in (((-0.035, -0.041), (0.035, -0.041), FRONT), ((0.035, -0.041), (0.035, 0.03), (1, 0, 0)), ((-0.035, 0.03), (-0.035, -0.041), (-1, 0, 0))):
            k.face('paint', [(u0, v0, y - a), (u1, v1, y - a), (u1, v1, y + a), (u0, v0, y + a)], CABLEW, o)
    return k


def cablerailendfar():
    k = Kit()
    for v, o in ((-0.02, FRONT), (0.02, BACK)):
        k.face('paint', [(-0.45, v, CH - 0.027), (-0.27, v, CH - 0.027), (-0.09, v, CH - 0.12), (-0.05, v, CH), (-0.2, v, CH + 0.027), (-0.45, v, CH + 0.027)][:3] + [(-0.24, v, CH + 0.025), (-0.45, v, CH + 0.027)], 0xd2cdc4, o)
        k.face('paint', [(-0.09, v, CH - 0.12), (-0.028, v, CH - 0.32), (0.028, v, CH - 0.3), (-0.04, v, CH - 0.08), (-0.24, v, CH + 0.025), (-0.27, v, CH - 0.027)], 0xd2cdc4, o); sheet(k, 'paint', -0.028, 0.028, -0.2, CH - 0.3, v, 0xcfc8be, o)
    return k


# ---------------------------------------------------------------- the light fence behind the exit's wall
SL, SH = 2.4, 2.0


def stockfence():
    k = Kit(); e = SL / 2; g = lambda u, v, y: mixed(0x9a9c96, 0xccd0cd, clamp(y / 1.1))
    for (u0, v0), (u1, v1), o in (((-0.03, -0.02), (0.03, -0.02), FRONT), ((0.03, -0.02), (0.03, 0.022), (1, 0, 0)), ((0.03, 0.022), (-0.03, 0.022), BACK), ((-0.03, 0.022), (-0.03, -0.02), (-1, 0, 0))):
        for a, b in ((-0.4, 0.9), (0.9, SH)): t = lambda y: 0.018 * y / SH; k.face('paint', [(u0 + t(a), v0, a), (u1 + t(a), v1, a), (u1 + t(b), v1, b), (u0 + t(b), v0, b)], g, o)
    k.face('paint', [(-0.012, -0.02, SH), (0.048, -0.02, SH), (0.048, 0.022, SH), (-0.012, 0.022, SH)], 0xd3d6d3, UP)
    for y in (0.35, 0.95, 1.55): k.box('paint', -0.034, 0.05, -0.034, -0.02, y - 0.018, y + 0.018, 0x8c9092, skip='bs')      # the clips that hold it
    c = lambda u, v, y: mixed(0xbdbeb6, 0xdfe2df, clamp(y / 1.2))
    us, out = [-e, -0.55, 0.0, 0.62, e], {-0.55: 0.03, 0.62: -0.02}
    for a, b in zip(us, us[1:]):                                       # knotted netting, its level wires closer low down; slack between the posts
        for y0, y1, w0, w1 in ((0.04, 0.64, 0.0, 0.8), (0.64, SH - 0.02, 0.8, 1.6 + 0.8)):
            q = [(a, y0, w0), (b, y0, w0), (b, y1, w1), (a, y1, w1)]
            k.face('mesh', [(u, -0.027 + out.get(u, 0) * math.sin(math.pi * y / SH), y) for u, y, _ in q], c, FRONT, uv=[(u * 0.05 / 0.06, z) for u, _, z in q])
    return k


def stockfencefar():
    k = Kit(); e = SL / 2
    for v, o in ((-0.02, FRONT), (0.022, BACK)): sheet(k, 'paint', -0.03, 0.03, -0.3, SH, v, 0xbfc2be, o)
    k.face('mesh', [(-e, -0.027, 0.04), (e, -0.027, 0.04), (e, -0.027, SH - 0.02), (-e, -0.027, SH - 0.02)], 0xbcbfba, FRONT, uv=[(-e / 1.2, 0), (e / 1.2, 0), (e / 1.2, 2.0), (-e / 1.2, 2.0)])
    return k


# ---------------------------------------------------------------- the cream edging stones
def edging():
    k = Kit(); r = random.Random(5); W = 0.07; CREAM, CREAM2 = 0xc2baa4, 0xaea692
    for i, (a, b, h, t) in enumerate(((-1.0, -0.004, 0.036, 0.0), (0.004, 1.0, 0.03, 0.006))):
        us = [a + 0.004, a + 0.36 + 0.1 * i, b - 0.3 + 0.12 * i, b - 0.004]; hs = [h + 0.004 * r.uniform(-1, 1) for _ in us]
        col = lambda u, v, y, t=t: mixed(mixed(0xa79f88, CREAM, clamp(y / 0.05)), CREAM2, clamp(0.35 + 0.8 * noise(u * 4.3, v * 9 + i, 3)))
        for j in range(3):
            u0, u1, h0, h1 = us[j], us[j + 1], hs[j], hs[j + 1]
            k.face('concrete', [(u0, t, -0.05), (u1, t, -0.05), (u1, t, h0 * 0 + h1 - 0.012), (u0, t, h0 - 0.012)], col, FRONT)
            k.face('concrete', [(u0, t, h0 - 0.012), (u1, t, h1 - 0.012), (u1, t + 0.012, h1), (u0, t + 0.012, h0)], CREAM, (0, -1, 1))             # its worn edge
            k.face('concrete', [(u0, t + 0.012, h0), (u1, t + 0.012, h1), (u1, t + W, h1), (u0, t + W, h0)], col, UP)
        k.face('concrete', [(us[0], t + W, -0.05), (us[3], t + W, -0.05), (us[3], t + W, hs[3]), (us[0], t + W, hs[0])], col, BACK)
    for u in (0.0, 1.0 - 0.0005):                                    # the open joints: dark, a finger wide
        a = 0.006 if u == 0 else 0.004
        k.face('concrete', [(u - a, 0.012, 0.0), (u + a, 0.012, 0.0), (u + a, 0.012, 0.026), (u - a, 0.012, 0.026)], 0x6b6455, FRONT); k.face('concrete', [(u - a, 0.012, 0.026), (u + a, 0.012, 0.026), (u + a, W, 0.026), (u - a, W, 0.026)], 0x6b6455, UP)
    for u, s in ((0.03, 1), (-0.52, -1)):                             # corners knocked off, weathered dark; crumbs of earth in the joint
        k.face('concrete', [(u, -0.004, 0.014), (u + 0.075 * s, -0.004, 0.034), (u, 0.03, 0.04)][::s], 0xb9b09a, (0, -1, 1))
    return k


# ---------------------------------------------------------------- the first gravel bed's high panels
BL, BH, BT = 6.0, 1.7, 0.2


def panelcol(u, y, seed=2):
    """Bare cast concrete: a creamy grey, darker low down where the gravel splashes, water run from the top in uneven tongues."""
    c = mixed(PANEL2, PANEL, clamp(0.55 + 0.5 * noise(u * 0.9, y * 1.1, seed)))
    c = mixed(c, 0x9c9484, 0.55 * clamp(1 - (y + 0.1) / 0.5)); q = clamp(noise(u * 2.3, 0.5, seed + 4) * 1.3 - 0.05); long = 0.45 + 0.9 * abs(noise(u * 1.7, 3.1, seed + 9))
    return mixed(c, WET, 0.75 * q * clamp(1 - (BH - y) / long))


def barepanel():
    k = Kit(); e = BL / 2; r = random.Random(8); col = lambda u, v, y: panelcol(u, y)
    us = [-e + 0.012] + sorted(-e + 0.35 + (i + 0.6 * r.random()) * (BL - 0.6) / 9 for i in range(9)) + [e - 0.012]; ys = [-0.15, 0.3, 0.8, 1.25, 1.6, BH]
    for a, b in zip(us, us[1:]):
        for y0, y1 in zip(ys, ys[1:]): k.face('concrete', [(a, 0, y0), (b, 0, y0), (b, 0, y1), (a, 0, y1)], col, FRONT)
    for a, b in zip(us[::5], us[5::5] + [us[-1]]): k.face('concrete', [(a, 0, BH), (b, 0, BH), (b, BT, BH), (a, BT, BH)], lambda u, v, y: mixed(0xa9a594, MOSS, clamp(0.25 + 0.7 * noise(u * 2.2, v * 4, 7))), UP)
    sheet(k, 'concrete', -e, e, -0.15, BH, BT, 0x9d988b, BACK)
    sheet(k, 'concrete', e - 0.012, e, -0.15, BH, 0.02, 0x4d4a44); sheet(k, 'concrete', -e, -e + 0.012, -0.15, BH, 0.02, 0x4d4a44)                # half the joint at each end
    shaded(k, reach=0.8, strength=0.35)
    for g in (-2.55, -1.7, -1.52, -0.2, 0.9, 1.12, 2.35):              # water run down from the top edge, in handfuls of thin tongues
      for j in range(3):
        u = g + (j - 1) * 0.1 + 0.05 * r.random(); l = 0.15 + 0.95 * r.random() ** 1.6; w = 0.03 + 0.05 * r.random(); t = mixed(panelcol(u, BH - 0.1), WET, 0.2 + 0.4 * r.random())
        k._smooth('concrete', [(u - w / 2, -0.006, BH), (u + w / 2, -0.006, BH), (u + 0.01, -0.006, BH - l)], [Vector(FRONT)] * 3, [soft(t), soft(t), soft(panelcol(u, BH - l))])
    for pts, w, c in (([(-2.3, 0.2), (-1.7, 0.29), (-1.0, 0.335), (-0.5, 0.33)], [0.022, 0.03], 0x7d7870), ([(-1.6, 0.4), (-1.25, 0.44), (-0.8, 0.45), (-0.45, 0.43)], [0.014, 0.018], 0x88837a), ([(-1.0, 0.24), (-0.6, 0.245), (-0.2, 0.22)], 0.016, 0x8c877e),
                      ([(0.8, 0.17), (1.3, 0.28), (1.95, 0.36), (2.6, 0.385)], [0.026, 0.034], 0x787369), ([(1.0, 0.4), (1.5, 0.47), (2.2, 0.51)], 0.014, 0x8b867c), ([(1.9, 0.62), (2.2, 0.68), (2.42, 0.7)], 0.03, 0x6f695f)):
        strip(k, pts, w, -0.008, c, panelcol(*pts[0]))                 # rubber left low down, thin
    for pts in ([(0.42, BH), (0.45, 1.3), (0.38, 1.02), (0.46, 0.72), (0.43, 0.5)], [(-2.62, 0.1), (-2.55, 0.42), (-2.63, 0.66), (-2.57, 0.9)]):   # hair cracks, black with damp
        for (a, y0), (b, y1) in zip(pts, pts[1:]): k.face('paint', [(a - 0.006, -0.006, y0), (a + 0.006, -0.006, y0), (b + 0.005, -0.006, y1), (b - 0.005, -0.006, y1)], 0x59554e, FRONT)
    return k


def barepanelfar():
    k = Kit(); e = BL / 2; c = lambda u, v, y: mixed(0xa29b8c, 0xbbb6a8, clamp((y + 0.1) / 0.6)) if y < 1 else 0xaaa597
    for y0, y1 in ((-0.15, 0.5), (0.5, BH)): sheet(k, 'concrete', -e, e, y0, y1, 0, c, nu=2)
    sheet(k, 'concrete', e - 0.02, e, -0.1, BH, -0.004, 0x67635b)
    k.face('concrete', [(-e, 0, BH), (e, 0, BH), (e, BT, BH), (-e, BT, BH)], 0x9c9a83, UP); sheet(k, 'concrete', -e, e, -0.15, BH, BT, 0x9d988b, BACK)
    return k


# ---------------------------------------------------------------- by the stands
def slatrail():
    k = Kit(); e = 2.5
    for i, u in enumerate((-2.42, -0.82, 0.84, 2.44)): k.box('paint', u - 0.025, u + 0.025, 0.02, 0.07, -0.05, 1.2, lambda a, v, y: mixed(dim(MAROON2, 0.8), MAROON2, clamp(y / 0.7)), skip='b')
    r = random.Random(3)
    for i in range(6):                                                # six boards, 14 cm wide, a hand between, one slipped
        y = 0.09 + i * 0.195; t = 0.035 if i == 3 else 0.006 * r.uniform(-1, 1); c = [MAROON, 0x74574f, 0x846a61, 0x6f544d, 0x7e6259, 0x786057][i]
        for a, b in ((-e, -0.82), (-0.82, 0.84), (0.84, e)):
            z = lambda u: y + t * (u / e); q = lambda u, v, yy: mixed(c, 0xa58e81, clamp(0.15 + 0.55 * noise(u * 1.9, i * 1.7, 6)))
            k.face('wood', [(a, 0, z(a)), (b, 0, z(b)), (b, 0, z(b) + 0.14), (a, 0, z(a) + 0.14)], q, FRONT); k.face('wood', [(b, 0.02, z(b)), (a, 0.02, z(a)), (a, 0.02, z(a) + 0.14), (b, 0.02, z(b) + 0.14)], q, BACK)
            k.face('wood', [(a, 0, z(a) + 0.14), (b, 0, z(b) + 0.14), (b, 0.02, z(b) + 0.14), (a, 0.02, z(a) + 0.14)], dim(c, 1.1), UP)
        for s in (-1, 1): k.face('wood', [(s * e, 0, y + t * s), (s * e, 0.02, y + t * s), (s * e, 0.02, y + t * s + 0.14), (s * e, 0, y + t * s + 0.14)], dim(c, 0.9), (s, 0, 0))
    return shaded(k, reach=0.5, strength=0.4)


def slatrailfar():
    k = Kit(); e = 2.5
    for i in range(3):
        for v, o in ((0, FRONT), (0.02, BACK)): sheet(k, 'wood', -e, e, 0.1 + i * 0.39, 0.1 + i * 0.39 + 0.27, v, 0x765d55, o)
    for u in (-2.42, 0, 2.44):
        for v, o in ((0.0, FRONT), (0.07, BACK)): sheet(k, 'paint', u - 0.025, u + 0.025, 0.0, 1.2, v, MAROON2, o)
    return k


def pinkend():
    k = Kit(); w, h = 0.5, 1.3
    c = lambda u, v, y: mixed(mixed(PINK2, PINK, clamp(0.5 + 0.7 * noise(u * 3, y * 2.4, 4))), 0xb9a79c, clamp(0.75 - y * 1.5 + 0.4 * noise(u * 7, y * 5, 9)) * 0.75)
    sheet(k, 'paint', -w + 0.04, w - 0.04, 0.05, h - 0.04, 0.012, c, nu=5, ny=5)
    f = lambda u, v, y: mixed(0xa56f67, 0xb98078, clamp(y))
    for a, b, y0, y1 in ((-w, -w + 0.04, 0, h), (w - 0.04, w, 0, h), (-w + 0.04, w - 0.04, h - 0.04, h), (-w + 0.04, w - 0.04, 0.0, 0.05)): k.box('paint', a, b, 0, 0.045, y0, y1, f, skip='bs')
    sheet(k, 'paint', -w, w, 0, h, 0.045, 0xa08a80, BACK)
    for u in (-0.42, 0.42): k.box('paint', u - 0.02, u + 0.02, 0.045, 0.085, -0.05, h - 0.1, 0x7b5c55, skip='bn')
    shaded(k, reach=0.4, strength=0.4)
    for q, c in (([(-0.31, 0.97), (-0.27, 1.0), (-0.12, 0.99), (0.02, 1.02), (0.05, 0.99), (-0.06, 0.965), (-0.2, 0.955)], 0xd8beb4), ([(0.3, 0.05), (0.33, 0.12), (0.39, 0.15), (0.41, 0.23), (0.45, 0.26), (0.45, 0.05)], 0xc4b0a4)):
        k.face('paint', [(u, 0.006, y) for u, y in q], c, FRONT)       # paint gone in two places
    return k


def digitboard():
    """The time under the roof's edge: a dark box on a thin post, four yellow figures lit. Its y 0 is the box's own lower edge, the post goes on 4.2 m
    down to the stand's walk."""
    k = Kit(); w, h, d = 0.75, 0.7, 0.14
    k.box('paint', -w, w, 0, d, 0, h, 0x4a474c, skip=''); f = 0x6d6257
    for a, b, y0, y1 in ((-w, w, 0, 0.035), (-w, w, h - 0.035, h), (-w, -w + 0.035, 0.035, h - 0.035), (w - 0.035, w, 0.035, h - 0.035)): sheet(k, 'paint', a, b, y0, y1, -0.006, f)
    k.box('paint', -0.035, 0.035, d, d + 0.07, -4.25, h - 0.1, 0x8a8886, skip='bn')
    shaded(k, reach=0.3, strength=0.3)
    SEG = {'a': ((0, 1), (1, 1)), 'b': ((1, 1), (1, 0.5)), 'c': ((1, 0.5), (1, 0)), 'd': ((0, 0), (1, 0)), 'e': ((0, 0), (0, 0.5)), 'f': ((0, 0.5), (0, 1)), 'g': ((0, 0.5), (1, 0.5))}
    x = -0.69
    for i, s in enumerate(('bc', 'afgcd', 'afgcd', 'abged')):         # 15:52
        for q in s:
            (a, b), (c, e) = SEG[q]; L = 0.22; H = 0.42; g = 0.018; p0, p1 = (x + a * L, 0.14 + b * H), (x + c * L, 0.14 + e * H)
            if b == e: p0, p1 = (p0[0] + g, p0[1]), (p1[0] - g, p1[1])
            else: p0, p1 = (p0[0], p0[1] - g), (p1[0], p1[1] + g)
            if q in 'ef': p0, p1 = p0 if p0[1] > p1[1] else p1, p1 if p0[1] > p1[1] else p0
            stroke(k, [p0, p1], 0.045, -0.012, 0xffc832, part='lamp')
        x += 0.31 + (0.06 if i == 1 else 0)
    for y in (0.26, 0.44): sheet(k, 'lamp', 0.063, 0.107, y - 0.022, y + 0.022, -0.012, 0xffc832)
    return k


# ---------------------------------------------------------------- numbers and boards
def plate(s):
    """posts.py's red box plate under the fence's rail, with another number."""
    k = Kit(); w, h, d, y0 = 0.175, 0.45, 0.05, 1.38; y1 = y0 + h; f = -0.09; r = 0.011
    red = lambda u, v, y: mixed(PLATE2, PLATE, clamp((y - y0) / h * 1.3 + 0.25 * noise(u * 9, y * 9, 1))); rim = 0xf1ebe4
    sheet(k, 'paint', -w + r, w - r, y0 + r, y1 - r, f, red, ny=2)
    for a, b, c, e in ((-w, w, y0, y0 + r), (-w, w, y1 - r, y1), (-w, -w + r, y0 + r, y1 - r), (w - r, w, y0 + r, y1 - r)): sheet(k, 'paint', a, b, c, e, f, rim)
    k.box('paint', -w, w, f, f + d, y0, y1, lambda u, v, y: mixed(SIDE, 0xa9a398, clamp(0.8 - (y - y0) / h)), skip='n')
    for y in (y0 + 0.08, y1 - 0.08): k.box('paint', -0.05, 0.05, f + d, 0.03, y - 0.012, y + 0.012, STEEL, skip='ns')
    T = lambda x, z: (0.012 - z * 0.118, y0 + 0.352 - x * 0.07); c = 0xf0d9c4
    stroke(k, [T(*p) for p in RING[::2]], 0.008, f - 0.005, c, shut=True); stroke(k, [T(0.22, 0.45), T(0.02, 0.1), T(-0.2, -0.3), T(-0.3, -0.7)], 0.006, f - 0.005, c)
    for i, (x0, x1) in enumerate(((-0.125, -0.085), (-0.135, -0.08), (-0.125, -0.09))): stroke(k, [(x0, y0 + 0.306 - i * 0.014), (x1, y0 + 0.31 - i * 0.014)], 0.007, f - 0.005, c)
    n = len(s); lw = 0.098 if n == 2 else 0.076; text(k, s, 0, y0 + 0.125, lw, 0.135, 0.02 if n == 2 else 0.017, 0.028 if n == 2 else 0.024, f - 0.01, 0xf6f2ec)
    return shaded(k, reach=0.25, strength=0.4)


def plate2A(): return plate('2A')
def plate11A(): return plate('11A')


def notice():
    """A board hung on a gate: a red headline, four grey lines, no letter; its middle 1.7 m up."""
    k = Kit(); w, h, y0 = 0.475, 0.6, 1.4; f = -0.055; c = lambda u, v, y: mixed(0xdcd8cd, 0xf1efea, clamp((y - y0) / 0.25 + 0.4 * noise(u * 5, y * 6, 2)))
    k.box('paint', -w, w, f, f + 0.012, y0, y0 + h, c, skip='n'); sheet(k, 'paint', -w, w, y0, y0 + h, f, c, nu=2, ny=2)
    for u in (-0.36, 0.36):
        for y in (y0 + 0.07, y0 + h - 0.07): k.box('paint', u - 0.014, u + 0.014, f - 0.006, 0.0, y - 0.014, y + 0.014, 0x8f9296, skip='bs')     # ties
    shaded(k, reach=0.2, strength=0.3); r = random.Random(4)
    stroke(k, [(-0.33, y0 + 0.475), (0.33, y0 + 0.475)], 0.085, f - 0.006, 0xc4474c)
    for i, (a, b) in enumerate(((-0.38, 0.36), (-0.38, 0.39), (-0.38, 0.3), (-0.24, 0.2))):
        x = a; y = y0 + 0.35 - i * 0.082
        while x < b - 0.05: q = min(b, x + r.uniform(0.09, 0.2)); stroke(k, [(x, y), (q, y)], 0.03, f - 0.006, 0x77777c); x = q + 0.022       # (words as short bars)
    return k


def whiteboard():
    """A white board over a green panel on two thin posts among the bushes."""
    k = Kit(); w, top = 0.75, 2.0
    c = lambda u, v, y: mixed(0xc9c9bd, 0xeceae2, clamp(0.55 + 0.6 * noise(u * 2.6, y * 3.1, 6) + (y - 1.4)))
    g = lambda u, v, y: mixed(0x5f7f63, 0x7ba07c, clamp(0.4 + 0.7 * noise(u * 2.2, y * 3, 9) + 0.5 * (y - 0.9)))
    sheet(k, 'paint', -w, w, 1.32, top, 0, c, nu=4, ny=2); sheet(k, 'paint', -w + 0.03, w - 0.03, 0.8, 1.29, 0.012, g, nu=4, ny=2)
    k.box('paint', -w, w, 0, 0.022, 1.32, top, 0xbfbdb2, skip='n'); k.box('paint', -w + 0.03, w - 0.03, 0.012, 0.03, 0.8, 1.29, 0x5c725e, skip='n')
    for u in (-0.6, 0.6): k.box('paint', u - 0.03, u + 0.03, 0.03, 0.09, -0.3, top - 0.12, lambda a, v, y: mixed(0x5c5148, 0x7f7468, clamp(y / 1.2)), skip='bn')
    for u in (-0.6, 0.6):
        for y in (1.42, 1.9, 0.9): sheet(k, 'paint', u - 0.012, u + 0.012, y - 0.012, y + 0.012, -0.006, 0x8b8174)
    shaded(k, reach=0.5, strength=0.45)
    for u, y, l in ((-0.45, 1.36, 0.16), (0.18, 1.36, 0.22), (0.52, 1.36, 0.12)): strip(k, [(u, y - 0.03), (u + 0.02, y + l * 0.4), (u - 0.01, y + l)], 0.03, -0.006, 0x9da08c, 0xd2d1c6)        # green run up from its foot
    return k


# ---------------------------------------------------------------- stones
def stonepile():
    """Grey stones and broken slabs thrown on a heap beside the path, 2 x 1.5 x 0.8 m."""
    k = Kit(); G = [0xa9a69d, 0x9a978f, 0xb6b2a6, 0x8f8f8b, 0xa79f90, 0xc0bbad]
    L = [((-0.62, 0.28, 0.13), (0.62, 0.5, 0.36), 0.3), ((0.02, 0.2, 0.16), (0.7, 0.48, 0.42), 1.2), ((0.66, 0.3, 0.12), (0.55, 0.5, 0.34), 2.0), ((-0.35, 0.72, 0.24), (0.8, 0.55, 0.5), 0.7), ((0.42, 0.78, 0.24), (0.75, 0.6, 0.5), 2.6),
         ((-0.78, 0.8, 0.14), (0.5, 0.6, 0.36), 1.7), ((0.05, 1.2, 0.22), (0.9, 0.5, 0.5), 0.1), ((-0.2, 0.55, 0.52), (0.62, 0.45, 0.3), 0.5), ((0.3, 0.72, 0.58), (0.55, 0.5, 0.28), 1.5), ((0.0, 0.8, 0.7), (0.5, 0.42, 0.24), 2.2),
         ((-0.95, 0.42, 0.06), (0.26, 0.22, 0.2), 0.9), ((0.93, 0.62, 0.07), (0.3, 0.24, 0.2), 0.4), ((0.34, 0.02, 0.05), (0.24, 0.2, 0.16), 1.1), ((-0.24, -0.02, 0.04), (0.18, 0.16, 0.12), 0.2), ((0.52, 0.4, 0.36), (0.4, 0.34, 0.22), 1.9)]
    for i, (at, s, a) in enumerate(L): lump(k, 'concrete', at, tuple(x * 1.12 for x in s), 40 + i, G[i % 6], n=9 if s[0] > 0.45 else 7, spin=a, low=-0.01)
    for u, v, y, w in ((-0.36, 0.42, 0.44, 0.13), (0.5, 0.52, 0.42, 0.1), (0.12, 0.62, 0.7, 0.11)):          # a little moss, a dry leaf
        k.face('concrete', [(u - w, v, y), (u + w * 0.8, v - 0.03, y - 0.01), (u + w, v + 0.16, y + 0.05), (u - w * 0.7, v + 0.14, y + 0.05)], [MOSS, 0x8c8f62, 0xb58a56][int(u * 10) % 3], (0, -0.4, 1))
    return shaded(k, reach=0.7, strength=0.6)


def stonepilefar():
    k = Kit()
    for i, (at, s, c) in enumerate((((-0.4, 0.5, 0.16), (1.5, 1.35, 0.7), 0x9b978d), ((0.42, 0.55, 0.16), (1.45, 1.35, 0.74), 0xa29e92), ((0.02, 0.72, 0.42), (1.3, 1.1, 0.8), 0xa09d92))): lump(k, 'concrete', at, s, 70 + i, c, n=7, low=0.0)
    return k


def chips(L, seed):
    k = Kit(); G = [0xd6d2c6, 0xc6c1b3, 0xdedacf, 0xb5afa1, 0xcfc7b6]
    for i, (u, v, w, h, a) in enumerate(L): lump(k, 'concrete', (u, v, h * 0.32), (w, w * 0.72, h), seed + i, G[(i + seed) % 5], n=9 if w > 0.3 else 7 if w > 0.13 else 6, spin=a, low=0.0)
    return shaded(k, reach=0.4, strength=0.45)


def chips1(): return chips([(-0.7, 0.05, 0.16, 0.11, 0.4), (-0.42, 0.16, 0.24, 0.14, 1.1), (-0.3, -0.08, 0.1, 0.07, 0.2), (-0.05, 0.1, 0.13, 0.09, 2.0), (0.22, 0.17, 0.19, 0.16, 0.8), (0.36, -0.04, 0.09, 0.06, 1.5), (0.62, 0.12, 0.14, 0.08, 2.4), (0.92, 0.02, 0.11, 0.07, 0.6), (-1.0, 0.18, 0.12, 0.09, 1.9)], 11)
def chips2(): return chips([(0.0, 0.2, 0.6, 0.62, 0.35), (-0.45, 0.1, 0.26, 0.17, 1.4), (0.44, 0.05, 0.2, 0.14, 0.9), (0.2, -0.14, 0.12, 0.08, 0.1), (-0.24, -0.16, 0.14, 0.08, 2.2), (0.72, 0.18, 0.3, 0.2, 1.7), (-0.8, 0.02, 0.11, 0.07, 0.5), (1.02, 0.0, 0.1, 0.06, 1.2)], 31)


def grating():
    """A slotted drain channel, 7 x 0.25 m, lying 1.5 cm over the road: two edges, bars and slots, a joint each metre, earth in some."""
    k = Kit(); L, W, y = 7.0, 0.25, 0.015; e = L / 2; r = random.Random(6); n = 49; p = L / n; a, b = 0.045, W - 0.045
    c = lambda u, v, w: mixed(0x9c988e, 0xb8b4a8, clamp(0.5 + 0.7 * noise(u * 1.3, v * 8, 2)))
    q = lambda u0, u1, v0, v1, col: k.face('floor', [(u0, v0, y), (u1, v0, y), (u1, v1, y), (u0, v1, y)], col, UP)
    for i in range(7): q(-e + i, -e + i + 1, 0, a, dim(0xb0aca0, 0.93 + 0.12 * r.random())); q(-e + i, -e + i + 1, b, W, dim(0xaba79b, 0.93 + 0.12 * r.random()))
    for i in range(n):
        u = -e + i * p; s = 0.052; joint = i % 7 == 0
        q(u, u + s, a, b, 0x8b867a if r.random() < 0.18 else 0x45433f); q(u + s, u + p, a, b, 0x7d786e if joint else c)
    return k


def gratingfar():
    k = Kit(); e = 3.5
    k.face('floor', [(-e, 0, 0.015), (e, 0, 0.015), (e, 0.25, 0.015), (-e, 0.25, 0.015)], 0x908c83, UP); return k


# ---------------------------------------------------------------- the pipe over the gap in the right wall
def pipegap():
    k = Kit(); e = 3.0; y = 1.9
    for u, l in ((-e, -0.03), (e, 0.025)): rod(k, 'paint', [(u + l, 0.02, -0.4), (u + l * 0.6, 0.01, 0.7), (u, 0, y + 0.03)], 0.03, [dim(RUSTD, 0.85), RUSTP, 0x846f5e], n=6, caps='z')
    rod(k, 'paint', [(-e - 0.12, 0, y), (-1.4, -0.01, y - 0.03), (0.1, 0.0, y - 0.045), (1.6, 0.012, y - 0.03), (e + 0.1, 0, y)], 0.022, [RUSTP, 0x87705e, RUSTD, 0x7c6959, RUSTP], n=5, caps='az')
    for u in (-e, e):                                                 # the bent wire that ties it on
        rod(k, 'paint', [(u - 0.035, -0.034, y - 0.06), (u + 0.02, -0.036, y + 0.0), (u + 0.04, 0.0, y + 0.036), (u - 0.02, 0.034, y - 0.03)], 0.005, 0x9a958c, n=3)
    rod(k, 'paint', [(0.86, 0, y - 0.04), (0.865, -0.004, y - 0.3), (0.84, 0.0, y - 0.42)], 0.004, 0xa7a49b, n=3)              # a loose end of wire hanging from it
    for u, c in ((-1.4, 0xa38d76), (0.55, 0x93735d), (2.1, 0xa1886f)): rod(k, 'paint', [(u - 0.06, 0, y - 0.034), (u + 0.06, 0, y - 0.036)], 0.0235, c, n=5)
    return k.shade(reach=0.4, rays=20, strength=0.45, ground=None)


def pipegapfar():
    k = Kit(); e = 3.0; y = 1.9
    for v, o in ((-0.02, FRONT), (0.02, BACK)):
        for a, b in ((-e, 0), (0, e)): z = lambda u: y - 0.045 * (1 - abs(u) / e); k.face('paint', [(a, v, z(a) - 0.022), (b, v, z(b) - 0.022), (b, v, z(b) + 0.022), (a, v, z(a) + 0.022)], 0x6e5e52, o)
        for u in (-e, e): sheet(k, 'paint', u - 0.03, u + 0.03, -0.3, y + 0.03, v, 0x64554b, o)
    return k


# ---------------------------------------------------------------- old stumps, a box, a sod
def pale(u, v, y, h, seed):
    c = mixed(0xb3ad9c, 0xd2cdbf, clamp(0.5 + 0.8 * noise(u * 7 + v * 5, y * 3, seed))); return mixed(c, MOSS, clamp(0.55 - y / h * 1.3) * 0.7) if y < h * 0.6 else mixed(c, 0xc6c39c, 0.25)


def stump(h, b, t, seed, lean):
    """A square concrete post, tapered from b to t, its corners cut, its top broken."""
    k = Kit(); ys = [-0.3, h * 0.35, h * 0.72, h]; r = random.Random(seed); c = lambda u, v, y: pale(u, v, y, h, seed)
    S = lambda y: (b + (t - b) * clamp(y / h)) / 2; R = []
    for i, y in enumerate(ys):
        s = S(y); q = s * 0.68; o = lean * y / h; top = i == 3
        R.append([(u + o, v + s, y + (0.035 * r.uniform(-1, 0.4) * (1 if top else 0))) for u, v in ((-q, -s), (q, -s), (s, -q), (s, q), (q, s), (-q, s), (-s, q), (-s, -q))])
    for A, B in zip(R, R[1:]):
        for j in range(8):
            m = (j + 1) % 8; o = ((A[j][0] + A[m][0]) / 2 - lean * 0.5, (A[j][1] + A[m][1]) / 2 - S(0) * 1.0, 0.12); k.face('concrete', [A[j], A[m], B[m], B[j]], c, o)
    mid = (sum(p[0] for p in R[3]) / 8, sum(p[1] for p in R[3]) / 8, h + 0.015)
    for j in range(8): k.face('concrete', [R[3][j], R[3][(j + 1) % 8], mid], 0xbdb7a2 if j % 3 else 0x9aa07c, UP)
    return k


def stump1():
    k = stump(1.55, 0.32, 0.25, 3, 0.05)
    for u, y in ((-0.02, 1.3), (0.03, 0.95)): sheet(k, 'concrete', u - 0.018, u + 0.018, y - 0.03, y + 0.03, -0.002 + 0.03 * y / 1.55, 0x7b4f3c)          # rust where the bolts sat
    return shaded(k, reach=0.5, strength=0.4)


def stump2(): return shaded(stump(1.45, 0.62, 0.12, 9, -0.03), reach=0.5, strength=0.4)


def orangebox():
    """The marshals' orange box on an old crate, a high-visibility bag beside it: what stands behind the wall by their plate."""
    k = Kit(); c = lambda u, v, y: mixed(0xd96f38, 0xef8a4a, clamp((y - 0.7) / 0.35 + 0.3 * noise(u * 6, y * 5, 3)))
    k.box('paint', -0.25, 0.25, 0, 0.36, 0.7, 1.05, c, skip='b'); k.box('paint', -0.27, 0.27, -0.02, 0.38, 1.05, 1.12, 0xe07a40, skip='')
    sheet(k, 'paint', -0.25, 0.25, 0.86, 0.92, -0.005, 0xf0ede4); k.box('paint', -0.05, 0.05, -0.035, -0.02, 1.02, 1.07, 0x55535a, skip='s')
    for i, y in enumerate((0.05, 0.27, 0.49)):                        # the crate: grey boards on corner posts
        k.box('wood', -0.36, 0.62, 0.0, 0.42, y, y + 0.15, [0x9b8d7b, 0x8c8072, 0xa39480][i], skip='bt')
    k.box('wood', -0.38, 0.64, -0.02, 0.44, 0.65, 0.695, 0x97897a, skip='b')
    for u in (-0.34, 0.6): k.box('wood', u - 0.025, u + 0.025, 0.012, 0.06, 0, 0.65, 0x7a6e61, skip='bts')
    n = 7; prof = ((0.13, 0.695), (0.185, 0.745), (0.17, 0.83), (0.1, 0.9), (0.03, 0.925), (0.05, 0.965)); hi = [0xb7b35e, 0xcfcb6c, 0xd8d47a, 0xc9c56c, 0xa8a45a, 0xd0cc78]     # (a soft bag, drawn together at its neck)
    at = lambda j, i: Vector((0.43 + prof[j][0] * (1 + 0.12 * math.sin(i * 2.4 + j)) * math.cos(6.2832 * i / n) + 0.03 * j * 0.3, 0.2 + prof[j][0] * 0.86 * (1 + 0.1 * math.cos(i * 3.1 + j)) * math.sin(6.2832 * i / n), prof[j][1] + 0.008 * math.sin(i * 1.7)))
    for j in range(len(prof) - 1):
        for i in range(n):
            q = [at(j, i), at(j, (i + 1) % n), at(j + 1, (i + 1) % n), at(j + 1, i)]; m = Vector((0.43, 0.2, prof[j][1] - 0.04)); k._smooth('paint', q, [(x - m).normalized() for x in q], [soft(dim(hi[j + (z > 1)], 1 + 0.06 * math.sin(i * 2.1 + z))) for z in range(4)])
    return shaded(k, reach=0.5, strength=0.5)


def sod():
    """Turned sod on the lawn, 1 x 0.3 x 0.1 m: dark earth, torn grass along its edge."""
    k = Kit(); E = [0x5b544a, 0x504a43, 0x676053]
    L = ((-0.36, 0.17, 0.34, 0.26, 0.15, 0.2), (-0.1, 0.12, 0.3, 0.24, 0.19, -0.3), (0.16, 0.17, 0.34, 0.28, 0.2, 0.15), (0.4, 0.15, 0.26, 0.24, 0.13, 0.5), (-0.57, 0.08, 0.12, 0.1, 0.08, 0.8), (0.6, 0.1, 0.13, 0.11, 0.07, 0.3), (0.08, -0.06, 0.1, 0.09, 0.06, 1.0), (-0.24, -0.03, 0.08, 0.07, 0.05, 2.0))
    for i, (u, v, w, d, h, a) in enumerate(L): lump(k, 'rust', (u, v, h * 0.1), (w * 1.12, d * 1.1, h * 0.78), 60 + i, E[i % 3], n=11 if w > 0.2 else 6, spin=a, low=0.0, tilt=0.05 * (-1) ** i)
    r = random.Random(2)
    for i in range(26):                                               # torn grass lying out from it on both sides
        s = 1 if i % 2 else -1; u = -0.44 + i * 0.036 + 0.02 * r.random(); v = 0.15 + s * 0.11; l = 0.08 + 0.08 * r.random(); t = r.uniform(-0.08, 0.08); h = 0.06 + 0.04 * r.random()
        k.face('rust', [(u - 0.012, v, h), (u + 0.012, v, h), (u + t, v + s * l, 0.012 + 0.03 * r.random())], [0x7d8a56, 0x929b64, 0xaaa673, 0x6f7a4c][i % 4], (0, s * 0.3, 1))
    return shaded(k, reach=0.3, strength=0.35)


def sodfar():
    k = Kit()
    for i, (u, w, h) in enumerate(((-0.34, 0.46, 0.13), (0.02, 0.44, 0.16), (0.36, 0.42, 0.14))): lump(k, 'rust', (u, 0.14, 0.02), (w, 0.3, h), 60 + i, (0x5b564a, 0x55504a, 0x625d50)[i], n=6, low=0.0)
    return k


# ---------------------------------------------------------------- what cars and years left on the walls
def low(c, y): return dim(c, 0.84 + 0.16 * clamp(y / 0.3))             # (the walls' own faces are darker at the foot)


def streaks(L, seed, end, wob=0.006, face=None):
    """Strokes [(u, y, long, rise, wide, colour)...]: each of 4 or 5 points a little off its line, thick and thin by turns
    (the heights as on a wall of 0.77 m: the blocks stand 0.64 m out of the grass). face: how far back the wall's face lies at a height."""
    k = Kit(); r = random.Random(seed)
    for u, y, l, up, w, c in L:
        y *= 0.83; up *= 0.88
        n = 4 if l < 1.1 else 5; t = [0] + sorted(clamp(i / (n - 1) + 0.12 * r.uniform(-1, 1), 0.08, 0.92) for i in range(1, n - 1)) + [1]
        P = [(u - l * q, y + up * (q ** 0.8) + (wob * r.uniform(-1, 1) if 0 < q < 1 else 0)) for q in t]
        strip(k, P, [w * r.uniform(0.55, 1.35) for _ in P[1:-1]], (lambda z, o=0.02 if w > 0.017 else 0.025: face(z) - o) if face else -0.01 if w > 0.017 else -0.015, c, low(end, y))
    return k


def scrape1():
    """Level white scratches, 2 m, where a car's side ran along the wall: 0.35 to 0.6 m up."""
    return streaks([(1.0, 0.525, 1.95, 0.012, 0.036, CHALK), (0.78, 0.64, 1.5, 0.018, 0.02, 0xcbc7bb), (0.36, 0.452, 1.25, 0.014, 0.027, CHALK), (-0.1, 0.7, 0.75, 0.012, 0.016, 0xc5c1b5), (0.96, 0.425, 0.55, 0.006, 0.02, 0xc5c1b5),
                    (0.22, 0.582, 0.95, 0.008, 0.011, 0xccc8bc), (0.86, 0.555, 0.6, 0.012, 0.01, 0xc8c4b8), (-0.35, 0.49, 0.6, 0.004, 0.012, 0xccc8bc)], 3, 0xbdb9ae)


def scrape2():
    """Slanted chalk strokes, 1.6 m long, low on the blocks."""
    return streaks([(0.76, 0.18, 0.44, 0.2, 0.042, CHALK), (0.5, 0.24, 0.56, 0.24, 0.05, CHALK), (0.44, 0.17, 0.3, 0.15, 0.018, 0xc5c1b5), (0.12, 0.2, 0.4, 0.21, 0.034, 0xccc8bc), (-0.02, 0.3, 0.52, 0.22, 0.044, CHALK), (-0.3, 0.2, 0.3, 0.17, 0.022, 0xc5c1b5),
                    (-0.42, 0.36, 0.36, 0.13, 0.026, 0xcbc7bb), (0.66, 0.4, 0.42, 0.12, 0.014, 0xc5c1b5)], 7, 0xb9b5aa, 0.01)


def scrape3():
    """Dark level streaks of rubber and paint, 2.5 m, two pale ones between them."""
    D, D2 = 0x8b8780, 0x7d7973
    return streaks([(1.25, 0.43, 2.45, 0.02, 0.034, D2), (0.98, 0.56, 2.0, 0.01, 0.024, D), (0.46, 0.34, 1.3, 0.006, 0.03, D), (0.85, 0.655, 1.05, 0.008, 0.012, D), (0.3, 0.27, 0.8, 0.008, 0.014, 0x96928a), (-0.3, 0.485, 0.85, -0.012, 0.018, D),
                    (0.9, 0.5, 1.95, 0.016, 0.014, 0xd5d1c7), (-0.1, 0.61, 0.9, 0.004, 0.011, 0xd0ccc2)], 11, 0xaca89e)


JERSEY = ((0.1, 0.0), (0.2, 0.077), (0.3, 0.145), (0.4, 0.182), (0.5, 0.195), (0.6, 0.2), (0.8, 0.205))


def leaning(y):
    """How far behind its foot's edge the face of a jersey block (walls.py) lies at a height."""
    for (a, p), (b, q) in zip(JERSEY, JERSEY[1:]):
        if y <= b: return p + (q - p) * clamp((y - a) / (b - a))
    return JERSEY[-1][1]


def scrape4():
    """scrape3's streaks for the blocks with a leaning foot: 0.33 to 0.6 m up, laid on that face."""
    D, D2 = 0x8b8780, 0x7d7973
    return streaks([(1.25, 0.5, 2.45, 0.02, 0.032, D2), (0.98, 0.62, 2.0, 0.01, 0.024, D), (0.46, 0.43, 1.3, 0.006, 0.026, D), (0.85, 0.71, 1.05, 0.008, 0.012, D), (-0.3, 0.55, 0.85, -0.012, 0.018, D),
                    (0.9, 0.56, 1.95, 0.016, 0.014, 0xd5d1c7), (-0.1, 0.665, 0.9, 0.004, 0.011, 0xd0ccc2)], 11, 0xaca89e, face=leaning)


def spill():
    """White run down from a wall's top edge, 0.6 m wide, on the blocks of 0.64 m."""
    k = Kit(); T = 0.605; at = lambda y: -0.01 + 0.008 * y; c = Vector(FRONT); a, m0, b = soft(0xd9d6cb), soft(0xcac6ba), soft(0xb4b0a5)
    q = [(0.4, T), (0.3, 0.588), (0.17, 0.557), (0.06, 0.57), (-0.04, 0.53), (-0.17, 0.57), (-0.3, 0.583), (-0.42, T)]          # the edge it came over, thin and uneven
    for i in range(len(q) - 1):
        p = [q[i], q[i + 1], (q[i + 1][0], T), (q[i][0], T)]; k._smooth('paint', [(u, at(y), y) for u, y in p], [c] * 4, [m0, m0, a, a])
    for u, y0, y1, w, d in ((0.03, 0.56, 0.1, 0.044, 0.012), (0.2, 0.57, 0.33, 0.03, -0.008), (-0.07, 0.56, 0.38, 0.018, -0.004), (-0.24, 0.585, 0.21, 0.034, 0.008), (0.115, 0.57, 0.45, 0.02, 0.003)):   # its runs, no two alike, thin where they dried
        m = y0 + (y1 - y0) * 0.5; f = [(u - w / 2, y0), (u + w / 2, y0), (u + w * 0.36 + d, m), (u - w * 0.4 + d, m), (u - w * 0.12 + d * 0.4, y1), (u + w * 0.16 + d * 0.4, y1 + 0.02)]
        k._smooth('paint', [(x, at(y) - 0.004, y) for x, y in f[:4]], [c] * 4, [a, a, m0, m0]); k._smooth('paint', [(x, at(y) - 0.004, y) for x, y in (f[3], f[2], f[5], f[4])], [c] * 4, [m0, m0, b, b])
    return k


def rusthole():
    """Two hollows where the iron has burst the face: a white rim of lime round dark rust, rust run down under them."""
    k = Kit(); r = random.Random(12); c = Vector(FRONT)
    for u, y, s, n in ((0.24, 0.45, 0.115, 7), (-0.27, 0.34, 0.08, 6)):
        a = [6.2832 * (i + 0.55 * r.random()) / n for i in range(n)]; q = [0.62 + 0.62 * r.random() for _ in a]; g = [1.25 + 0.75 * r.random() for _ in a]
        P = lambda f: [(u + s * e * m * math.cos(t), y + s * e * m * 0.72 * math.sin(t)) for t, m, e in zip(a, q, f)]; O, I = P(g), P([0.95] * n); rim, out = soft(0xcbc7bb), soft(0xb5b1a6)
        for i in range(n): j = (i + 1) % n; k._smooth('paint', [(x, -0.01, z) for x, z in (O[i], O[j], I[j], I[i])], [c] * 4, [out, out, rim, rim])
        d = [soft(0x54433b if z > y - s * 0.1 else 0x86604b) for _, z in I]
        for i in range(1, n - 1): k._smooth('paint', [(x, -0.01, z) for x, z in (I[0], I[i], I[i + 1])], [c] * 3, [d[0], d[i], d[i + 1]])
        if n == 7: strip(k, [(u - 0.015, y - s * 0.5), (u + 0.01, y - s * 1.5), (u + 0.015, y - s * 1.5 - 0.22)], s * 0.45, -0.015, 0x9d765f, low(0xb0ab9f, 0.2))
    return k


# ---------------------------------------------------------------- the first long bend's and the second corner's own (section 2)
def tyre(k, at, axis, R, w, seed, col, n=8, whole=True):
    """One tyre, its axis a direction (u, v, y): its round tread, dark where the next one lies on it; (whole) its shoulder and the dark inside."""
    A = Vector(axis).normalized(); r = Vector((1, 0, 0)) if abs(A[0]) < 0.8 else Vector((0, 1, 0)); X = (r - A * r.dot(A)).normalized(); Y = A.cross(X); C = Vector(at); f = random.Random(seed).random()
    prof = [(0.9, -0.5), (1.0, 0.1), (0.76, 0.5), (0.54, 0.02)] if whole else [(0.9, -0.5), (1.0, 0.05), (0.88, 0.5)]; cs = [dim(col, 0.5), dim(col, 1.18), dim(col, 1.05 if whole else 0.4), 0x26272a]
    N = [Vector(((q - p) * w, (a - b) * R)).normalized() for (a, p), (b, q) in zip(prof, prof[1:])]; N = [N[0]] + [(x + y).normalized() for x, y in zip(N, N[1:])] + [N[-1]]           # (rounded over its rings)
    for j in range(len(prof) - 1):
        for i in range(n):
            t, s = 6.2832 * (i + f) / n, 6.2832 * (i + 1 + f) / n; pts, nor, c = [], [], []
            for g, th in ((j, t), (j, s), (j + 1, s), (j + 1, t)):
                e = X * math.cos(th) + Y * math.sin(th); P = C + e * prof[g][0] * R + A * prof[g][1] * w; pts.append(P); nor.append((e * N[g][0] + A * N[g][1]).normalized())
                c.append(soft(mixed(cs[g], 0x77736b, clamp(0.1 + 0.35 * noise(P[0] * 4 + seed, P[1] * 4 + P[2] * 3, seed)))))
            k._smooth('paint', pts, nor, c)


BLACK, RED = (0x47484e, 0x3f4046, 0x505056), (0x685049, 0x5d4943, 0x705750)


def short(high, cols, seed):
    k = Kit(); r = random.Random(seed); j = lambda q: q * r.uniform(-1, 1)
    for i in range(high): tyre(k, (j(0.022), j(0.022), 0.1 + 0.198 * i), (j(0.02), j(0.02), 1), 0.31 + 0.012 * r.random(), 0.212, seed + i, cols[i % 3], n=9, whole=i == high - 1)
    return shaded(k, reach=0.4, strength=0.5)


def tyreshort1(): return short(3, BLACK, 51)                          # (its origin the stack's middle, as walls.py's free stacks have it)
def tyreshort1far():
    k = Kit(); rod(k, 'paint', [(0, 0, 0), (0, 0, 0.6)], 0.31, [0x3a3b3f, 0x5a5a5c], n=6, caps='z'); return k
def tyreshort2(): return short(2, BLACK, 57)
def tyreshort3(): return short(2, RED, 63)


def tyreedge():
    """One tyre on its edge, leaning back against what stands behind it."""
    k = Kit(); tyre(k, (0, 0, 0.305), (0.12, -1, 0.27), 0.315, 0.205, 71, 0x4a4b50, n=10)
    return shaded(k, reach=0.4, strength=0.5)


def beltflap():
    """A stiff worn sheet of conveyor belt, 1.2 m wide, folded down slantwise off the top of the last stack: pale grey, dark where it is wet below."""
    k = Kit(); nu, ny = 4, 5; col = lambda u, v, y: mixed(0x6d6c69, 0xb4b1a8, clamp(0.35 + 0.65 * y + 0.75 * noise(u * 2.4, y * 3.0, 5)))
    def at(a, b):                                                     # a along it (0 the left hand), b down from its fold
        drop = 0.92 - 0.42 * a; fold = clamp(b / 0.2); y = 1.02 - 0.05 * a - drop * max(0, b - 0.2) / 0.8 - 0.015 * fold
        return (0.6 - 1.2 * a + 0.16 * b * (1 - a), 0.2 - 0.27 * fold - 0.1 * b - 0.07 * math.sin(a * 5 + 0.6) * b - (0.16 * a * b * b), y + 0.03 * math.sin(a * 7) * b)
    G = [[Vector(at(i / nu, j / ny)) for j in range(ny + 1)] for i in range(nu + 1)]
    for i in range(nu):
        for j in range(ny):
            q = [G[i][j], G[i][j + 1], G[i + 1][j + 1], G[i + 1][j]]; n = (q[2] - q[0]).cross(q[3] - q[1]).normalized(); n = n if n[1] < 0 or n[2] > 0.5 else -n
            k.face('paint', [tuple(x) for x in q], col, tuple(n))
            if j: k.face('paint', [tuple(x + n * -0.012) for x in q], 0x4b4a49, tuple(-n))
    for a, b in [((i, ny), (i + 1, ny)) for i in range(nu)] + [((nu, j), (nu, j + 1)) for j in range(1, ny)]:     # its cut edge, a finger thick
        p, q = G[a[0]][a[1]], G[b[0]][b[1]]; k.face('paint', [tuple(p), tuple(q), tuple(q + Vector((0, 0.014, 0))), tuple(p + Vector((0, 0.014, 0)))], 0x5b5a57, (-0.3, -0.2, -1))
    return shaded(k, reach=0.5, strength=0.45)


def whiteslab():
    """A white painted slab lying on edge at a post's foot, just over the tyres: 1 x 0.25 m."""
    k = Kit(); c = lambda u, v, y: mixed(0xc2bfb4, 0xeeece5, clamp(0.45 + 2.2 * y + 0.6 * noise(u * 4, y * 9, 8)))
    sheet(k, 'paint', -0.5, 0.5, 0, 0.25, 0, c, nu=5, ny=2); k.box('paint', -0.5, 0.5, 0, 0.14, 0, 0.25, c, skip='nb'); return shaded(k, reach=0.25, strength=0.3)


def leanpole():
    """A white pole of 3 m leaning in the fence, its foot in the weeds: paint gone at the foot, a dark band."""
    k = Kit(); a, b = Vector((0.62, 0.05, -0.12)), Vector((-0.62, 0.22, 2.68)); P = lambda t: tuple(a + (b - a) * t); c = [0x8d8a80, 0xc9c6bb, 0xe9e7df, 0x77767a, 0x77767a, 0xe9e7df, 0xefeee8]
    T = [0, 0.16, 0.52, 0.52, 0.58, 0.58, 1]
    for i, j in ((0, 1), (1, 2), (3, 4), (5, 6)): rod(k, 'paint', [P(T[i]), P(T[j])], 0.03, [c[i], c[j]], n=6, caps='z' if j == 6 else '')
    return k


def redletters():
    """A white board on a post in the wood, red bars where its letters are, too far off to read: 1 x 0.6 m, its top at 2.1 m."""
    k = Kit(); w, y0, y1 = 0.5, 1.5, 2.1; c = lambda u, v, y: mixed(0xcfccc1, 0xf0eee8, clamp((y - y0) / 0.4 + 0.5 * noise(u * 4, y * 6, 3)))
    sheet(k, 'paint', -w, w, y0, y1, 0, c, nu=3, ny=2); k.box('paint', -w, w, 0, 0.015, y0, y1, 0xb9b6ab, skip='n'); k.box('wood', -0.04, 0.04, 0.015, 0.085, -0.25, y1 - 0.06, lambda u, v, y: mixed(0x6d5c4c, 0x8b7b68, clamp(y / 1.4)), skip='b')
    shaded(k, reach=0.3, strength=0.3); r = random.Random(9)
    for y, a, b, h in ((1.93, -0.38, 0.38, 0.11), (1.76, -0.3, 0.3, 0.07), (1.63, -0.36, 0.2, 0.05)):
        x = a
        while x < b - 0.04: q = min(b, x + h * r.uniform(0.7, 2.2)); stroke(k, [(x, y), (q, y)], h, -0.006, 0xb9464b); x = q + 0.03
    return k


if os.environ.get('MORE_WALL'):                                       # (only to look at the marks: a plain wall behind each; bake again without it)
    def backed(f):
        def g():
            k = f(); k.face('concrete', [(-1.6, 0.008, 0), (1.6, 0.008, 0), (1.6, 0.022, 0.64), (-1.6, 0.022, 0.64)], lambda u, v, y: low(CONC, y), FRONT); return k
        g.__name__ = f.__name__; return g
    scrape1, scrape2, scrape3, spill, rusthole = map(backed, (scrape1, scrape2, scrape3, spill, rusthole))


bake('more', {f.__name__: f for f in (cablerail, cablerailfar, cablerailend, cablerailendfar, stockfence, stockfencefar, edging, barepanel, barepanelfar, slatrail, slatrailfar, pinkend, digitboard, plate2A, plate11A, notice, whiteboard,
                                      stonepile, stonepilefar, chips1, chips2, grating, gratingfar, pipegap, pipegapfar, stump1, stump2, orangebox, sod, sodfar,
                                      tyreshort1, tyreshort1far, tyreshort2, tyreshort3, tyreedge, beltflap, whiteslab, leanpole, redletters, scrape1, scrape2, scrape3, scrape4, spill, rusthole)})
