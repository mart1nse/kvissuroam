"""What stands round Rapla's two laps, made in Blender (Martin, 23 Dec 2026, of the ideas for KART and SUPERMOTO: "do 1, 2, 3, 4, 5,
6, 8, 9, 10, 11. with one caveat - do not add people anywhere"): the paddock's vans, tents, trailers and food stall, the three cabins,
the pop-up tent, the hut by the last corner, the rental karts, the bikes on their stands, the bank of benches with its flags, both
gantries as open trusses with the timing cabin up on one of them, the bridge's joints, bolts and cable trays. Only a page with ?fin=1
has them (RPL_PREVIEW, src/world/rpl/trackblend.js).

    /path/to/python-with-bpy tools/rpl/blender/tracks.py [pit] [paddock] [things]      # half a minute

-> public/data/rpl/bake/{pit,paddock,things}.bin and src/world/rpl/trackplan.json (what a car meets that is new, flags, smoke). A
model is made as units in their own frames, each with its shade worked out by itself, then set down on the map's ground and written as
one mesh a kind of surface. What stands within reach of a lap (under 16 m of either middle line) keeps the shape the car meets there:
only what is drawn is new. Nothing solid that is new stands nearer; `solid` stops the bake if it does.
No people, no real names or sponsors. Kinds of vans, tents and trailers are Ahvenisto's (tools/fin/blender/life.py), the kart and the
profiled sheet FK's (tools/tln/blender/fk.py).
"""
import json
import math
import os
import random
import sys

import bpy
import bmesh                                                      # noqa: E402  (bpy brings it)
from mathutils import Vector
from mathutils.geometry import tessellate_polygon

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.abspath(os.path.join(HERE, '..', '..', '..'))
for d in (os.path.join(ROOT, 'tools', 'fin', 'blender'), os.path.join(ROOT, 'tools', 'tln', 'blender')): sys.path.insert(0, d)
ARGS = [a for a in sys.argv[1:] if not a.startswith('-')]; sys.argv = sys.argv[:1]
import mapdata as M                                               # noqa: E402
import parts                                                      # noqa: E402
import fk                                                         # noqa: E402  (Tallinn's kart track: read before the map is Rapla's)
import life as LF                                                 # noqa: E402
from fk import DARK, GLASS, Loc, bent, chequer, disc, hull, letters, lid, planked, plump, sheet, turned      # noqa: E402
from parts import Face, Kit, dim, mixed, normal_of, opening, write              # noqa: E402

M.SEC = os.path.join(ROOT, 'public', 'data', 'rpl', 'sec'); parts.OUT = os.path.join(ROOT, 'public', 'data', 'rpl', 'bake')
parts.hold(0.8)
OX, OY, OZ = 0.0, 65.0, 100.0                                     # the models' own origin on the map
PLAN = os.path.join(ROOT, 'src', 'world', 'rpl', 'trackplan.json')
RAPLA = os.path.join(HERE, 'rapla.ttf')                           # (the word RAPLA is always in this one, upright: tools/rpl/lettering.py)
RAPLA_HAND = os.path.join(HERE, 'rapla-hand.ttf')                 # (or by hand, 'Rapla': the same tool)
WHITE, STEEL, BLACK, RED, BLUE = 0xe9eae7, 0x9aa1a8, 0x2a2b31, 0xc4493f, 0x3c4f7c
PINK, CYAN, VIOLET, MINT, SAND = 0xe58ab4, 0x7fb9cc, 0x9a86c4, 0x8fbfa4, 0xd9c39c
R = random.Random(23)
ground = M.ground
KART = json.load(open(os.path.join(ROOT, 'src', 'race', 'rapla.json')))['pts']; SM = json.load(open(os.path.join(ROOT, 'src', 'race', 'raplasm.json')))
OUTP = dict(solids=[], flags=[], smoke=[])


def away(x, z): return min(math.hypot(x - p[0], z - p[1]) for q in (KART, SM['pts']) for p in q)


def solid(x, z, yaw, hx, hz, kind):
    """A box a car meets (new: never within 16.5 m of a lap's middle line, where the laps' records were driven without it)."""
    c, s = math.cos(yaw), math.sin(yaw)
    for u in (-hx, 0, hx):
        for v in (-hz, 0, hz):
            d = away(x + c * u + s * v, z - s * u + c * v); assert d > 16.5, (kind, round(x, 1), round(z, 1), 'is only', round(d, 1), 'm from a lap')
    OUTP['solids'].append([round(x, 2), round(z, 2), round(yaw, 4), round(hx, 2), round(hz, 2), kind])


# ---------------------------------------------------------------- units and where they stand
def put(dst, unit, x, z, yaw=0.0, y=None, tilt=True):
    """A unit (a Kit in its own frame: u along (cos yaw, -sin yaw), v along (sin yaw, cos yaw)) set down at (x, z) of the map, leaning with the ground under it."""
    c, s = math.cos(yaw), math.sin(yaw); at = lambda u, v: (x + c * u + s * v, z - s * u + c * v)
    g = ground(x, z) if y is None else y; e = 1.6; su = sv = 0.0
    if tilt and y is None: su = (ground(*at(e, 0)) - ground(*at(-e, 0))) / (2 * e); sv = (ground(*at(0, e)) - ground(*at(0, -e))) / (2 * e)
    T = lambda p: (x - OX + c * p[0] + s * p[2], g - OY + p[1] + su * p[0] + sv * p[2], z - OZ - s * p[0] + c * p[2]); N = lambda n: (c * n[0] + s * n[2], n[1], -s * n[0] + c * n[2])
    for f in unit.f: dst.f.append(Face(f.part, [T(p) for p in f.p], f.c, N(f.n), [N(n) for n in f.smooth] if f.smooth else None, f.lit, f.uv))
    return at


def shaded(k, reach=1.5, strength=0.75, ground=0.0, rays=32, paint=True):
    """Its shade worked out; paint: what is lacquer, cloth or rubber is no plaster (the game's plain `paint`, no grain on it)."""
    for f in k.f:
        if paint and f.part == 'plaster': f.part = 'paint'
    return k.shade(reach=reach, rays=rays, strength=strength, ground=ground)


class Life:
    """Takes one of Ahvenisto's units (box, poly, parts) and draws it into a Kit of ours, turned and moved."""
    def __init__(self): self.parts = {'wall': [], 'metal': [], 'slats': []}
    def box(self, kind, u0, u1, v0, v1, y0, y1, col): self.parts[kind].append(('box', (u0, u1, v0, v1, y0, y1), col))
    def poly(self, kind, quads, col, out=None): self.parts[kind].append(('quads', quads, col, out))


def life(k, fn, c1=WHITE, c2=BLACK, at=(0, 0, 0), y=0.0, part='paint', **o):
    """at: (u, v, how far it is turned, radians from u towards -v)."""
    src = Life(); fn(src, **o) if o else fn(src); c, s = math.cos(at[2]), math.sin(at[2])
    T = lambda p: (at[0] + c * p[0] + s * p[1], at[1] - s * p[0] + c * p[1], y + p[2]); N = lambda n: (c * n[0] + s * n[1], -s * n[0] + c * n[1], n[2])
    for items in src.parts.values():
        for it in items:
            col = {LF.A: c1, LF.B2: c2}.get(it[2], it[2]); p = 'glass' if it[2] == LF.GLASS else part
            if it[0] == 'box':
                q = Kit(); q.box(p, *it[1], col, skip=''); faces = [([(a, d, b) for a, b, d in f.p], (f.n[0], f.n[2], f.n[1])) for f in q.f]
                for pts, n in faces: k.face(p, [T(x) for x in pts], col, N(n))
            elif it[0] == 'quads':
                _, quads, _, out = it
                if out is not None:
                    for q in quads:
                        for t in ([q] if len(q) <= 4 else [[q[i] for i in tri] for tri in tessellate_polygon([[Vector(x) for x in q]])]): k.face(p, [T(x) for x in t], col, N(out))
                else:                                              # (a closed body: which way is out is Blender's to say)
                    bm = bmesh.new()
                    for q in quads: bm.faces.new([bm.verts.new(x) for x in q])
                    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-4); bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
                    for i, step in ((1, 0.95), (2, 0.7)):          # (its long sides in pieces: a corner's shade would run across them in one big triangle)
                        lo, hi = min(v.co[i] for v in bm.verts), max(v.co[i] for v in bm.verts); m = int((hi - lo) / step); no = Vector((0, i == 1, i == 2))
                        for j in range(1, m + 1): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=no * (lo + (hi - lo) * j / (m + 1)), plane_no=no, dist=1e-4)
                    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
                    for f in bm.faces: k.face(p, [T(v.co) for v in f.verts], col, N(f.normal))
                    bm.free()
            else:
                verts, faces, outs = it[1]; nor = []                # (smooth: a corner takes the mean of the faces round it that lean less than 50 degrees from its own)
                def fn_(f, o):
                    n = normal_of([(verts[i][0], verts[i][2], verts[i][1]) for i in f]); n = (n[0], n[2], n[1]); return n if sum(a * b for a, b in zip(n, o)) >= 0 else tuple(-a for a in n)
                nor = [fn_(f, o) for f, o in zip(faces, outs)]; at_v = {}
                for i, f in enumerate(faces):
                    for v in f: at_v.setdefault(v, []).append(i)
                for i, f in enumerate(faces):
                    if len(f) > 4: [k.face(p, [T(verts[f[j]]) for j in (0, a, a + 1)], col, N(nor[i])) for a in range(1, len(f) - 1)]; continue
                    ns = []
                    for v in f: m = [sum(nor[j][q] for j in at_v[v] if sum(a * b for a, b in zip(nor[j], nor[i])) > 0.64) for q in range(3)]; l = math.sqrt(sum(a * a for a in m)) or 1; ns.append(N(tuple(a / l for a in m)))
                    k._smooth(p, [T(verts[v]) for v in f], ns, [parts.soft(col)] * len(f))


def rbox(k, part, u0, u1, v0, v1, y0, y1, col, r=0.03, seg=2):
    """A box with its edges rounded off."""
    me = bpy.data.meshes.new('b'); bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = (v.co.x * (u1 - u0), v.co.y * (v1 - v0), v.co.z * (y1 - y0))
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=0.5, affect='EDGES'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = p.area < 2.5 * r * max(u1 - u0, v1 - v0, y1 - y0)
    ob = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(ob); k.mesh(part, ob, col, ((u0 + u1) / 2, (v0 + v1) / 2, (y0 + y1) / 2)); bpy.data.objects.remove(ob); bpy.data.meshes.remove(me)


def plate(k, part, pts, v, t, col, lean=0.0, y0=0.0):
    """A flat panel (pts (u, y)) t thick standing at v, its outer side to the side v lies on; lean: drawn in so much a metre over y0."""
    s = 1 if v >= 0 else -1; f = lambda u, y, o: (u, v + s * (o - lean * (y - y0)), y)
    for tri in tessellate_polygon([[Vector((a, b, 0)) for a, b in pts]]):
        k.face(part, [f(*pts[i], 0) for i in tri], col, (0, s, 0)); k.face(part, [f(*pts[i], -t) for i in tri], dim(col, 0.6), (0, -s, 0))
    ca, cb = sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts)
    for a, b in zip(pts, pts[1:] + pts[:1]): k.face(part, [f(*a, 0), f(*b, 0), f(*b, -t), f(*a, -t)], dim(col, 0.9), ((a[0] + b[0]) / 2 - ca, 0, (a[1] + b[1]) / 2 - cb))


def ribbon(k, part, path, w, col, drop=0.0, t=0.012):
    """A bent sheet along path [(u, y)...], w (one figure or one a point) to each side of the middle, its edges turned down by drop: a mudguard, a seat's cover."""
    W = w if isinstance(w, (list, tuple)) else [w] * len(path)
    for (a, wa), (b, wb) in zip(zip(path, W), zip(path[1:], W[1:])):
        du, dy = b[0] - a[0], b[1] - a[1]; l = math.hypot(du, dy) or 1; n = (-dy / l, 0, du / l); n = n if n[2] > 0 else tuple(-x for x in n); o = lambda p, v, h: (p[0] - n[0] * h, v, p[1] - n[2] * h)
        k.face(part, [o(a, -wa, 0), o(a, wa, 0), o(b, wb, 0), o(b, -wb, 0)], col, n); k.face(part, [o(a, -wa, t), o(a, wa, t), o(b, wb, t), o(b, -wb, t)], dim(col, 0.55), tuple(-x for x in n))
        if drop:
            for s in (-1, 1): Q = [o(a, s * wa, 0), o(b, s * wb, 0), o(b, s * wb * 1.12, drop), o(a, s * wa * 1.12, drop)]; k.face(part, Q, dim(col, 0.92), (0, s, 0.2)); k.face(part, [(q[0], q[1] - s * 0.006, q[2]) for q in Q], dim(col, 0.5), (0, -s, -0.2))


def bulbs(k, p, q, sag, step=0.55, col=0xffd9a0):
    """A string of bulbs hung from p to q (world u v y of the kit), sagging in the middle: they glow by themselves."""
    l = math.dist(p, q); n = max(4, round(l / step)); P = [(p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n, p[2] + (q[2] - p[2]) * i / n - sag * 4 * (i / n) * (1 - i / n)) for i in range(n + 1)]
    k.tube('metal', P, 0.008, 0x2b2c30, 3)
    for i, (a, b, y) in enumerate(P[1:-1]):
        c = (0xffd9a0, 0xffc9c4, 0xffe6bd, 0xcfe9ff)[i % 4] if col is None else col; r = 0.042; T, B, E = (a, b, y - 0.03), (a, b, y - 0.15), [(a + r * math.cos(t), b + r * math.sin(t), y - 0.095) for t in (0.4, 1.97, 3.54, 5.11)]
        for j in range(4): e, f = E[j], E[(j + 1) % 4]; o = ((e[0] + f[0]) / 2 - a, (e[1] + f[1]) / 2 - b, 0); k.face('lamp', [T, e, f], c, (o[0], o[1], 0.03), lit=True); k.face('lamp', [B, e, f], c, (o[0], o[1], -0.03), lit=True)


# ---------------------------------------------------------------- karts and bikes
RENTAL = (0x30344a, 0xe6e8ea, RED)                                # (the rental karts of his race pictures: white and blue, a red stripe)
def rental(no, fine=1, y=0.0, paint=RENTAL):
    k = Kit(); fk.kart(k, y, no, fine, paint); return k


def trolley(k, y=0.44):
    """The stand a kart is wheeled about on: two hoops, a deck of tubes, four castors."""
    for a in (-0.42, 0.42):
        k.tube('metal', bent([(a, -0.42, 0.09), (a, -0.36, y * 0.6), (a, -0.3, y), (a, 0.3, y), (a, 0.36, y * 0.6), (a, 0.42, 0.09)], 3), 0.017, RED, 5)
        for s in (-1, 1): fk.hoop(k, a, s * 0.43, 0.06, 0.06, 0.035, 8)
    for s in (-1, 1): k.tube('metal', [(-0.62, s * 0.3, y), (0.62, s * 0.3, y)], 0.017, RED, 5); k.tube('metal', [(-0.42, s * 0.39, 0.2), (0.42, s * 0.39, 0.2)], 0.012, RED, 4)


def onstand(no, paint, fine=1):
    k = Kit(); trolley(k); fk.kart(k, 0.4, no, fine, paint); return shaded(k, 0.8, 0.65)


def ring(k, u, y, prof, n, col, v=0.0, part='plaster'):
    turned(k, 0, 0, [(r, h, c) for r, h, c in prof], n, part, at=lambda r, t, h: (u + r * math.cos(t), v + h, y + r * math.sin(t)))


def bike(k, col, no, y=0.09, trim=WHITE, n=16):
    """A supermoto bike, forward along u, up on its box stand: small slick wheels, long fork, high mudguards, flat seat, one silencer."""
    T, F = 0x24252a, 0xc6cad0; gold = 0xb99a5c
    for u, w in ((0.735, 0.055), (-0.735, 0.075)):
        d = dim(T, 1.25); ring(k, u, y + 0.3, [(0.205, -w * 0.8, d), (0.25, -w, d), (0.285, -w * 0.72, T), (0.3, 0.0, dim(T, 0.9)), (0.285, w * 0.72, T), (0.25, w, d), (0.205, w * 0.8, d)], n, T)
        ring(k, u, y + 0.3, [(0.212, -w * 0.82, gold), (0.19, -w * 0.5, dim(gold, 0.8)), (0.19, w * 0.5, dim(gold, 0.8)), (0.212, w * 0.82, gold)], n, gold, part='metal')
        for s in (-1, 1): ring(k, u, y + 0.3, [(0.0, s * w, 0x565a60), (0.05, s * w, 0x7c8188)], 8, F, part='metal')
        for i in range(9): a, b = i * 0.698, i * 0.698 + 0.42 * (1 if i % 2 else -1); k.tube('metal', [(u + 0.045 * math.cos(a), 0.035 * (1 if i % 2 else -1), y + 0.3 + 0.045 * math.sin(a)), (u + 0.195 * math.cos(b), 0, y + 0.3 + 0.195 * math.sin(b))], 0.0055, F, 3)
        q = 0.135 if u > 0 else 0.105; ring(k, u, y + 0.3, [(q * 0.62, w + 0.012, 0x9aa0a6), (q, w + 0.012, 0xb4bac0), (q, w + 0.017, 0x9aa0a6), (q * 0.62, w + 0.017, 0x9aa0a6), (q * 0.62, w + 0.012, 0x9aa0a6)], 12, F, part='metal')
    # the fork, its yokes, the bars with their pad, levers and guards
    H = lambda t: (0.735 - 0.33 * t, y + 0.3 + 0.72 * t)
    for s in (-1, 1):
        k.tube('metal', [(H(-0.03)[0] + 0.02, s * 0.1, H(-0.03)[1]), (H(0.42)[0] + 0.02, s * 0.1, H(0.42)[1])], 0.024, F, 6); k.tube('metal', [(H(0.4)[0] + 0.02, s * 0.1, H(0.4)[1]), (H(1.03)[0] + 0.02, s * 0.1, H(1.03)[1])], 0.029, gold, 7)
        plate(k, 'plaster', [(0.70, y + 0.26), (0.77, y + 0.27), (0.70, y + 0.62), (0.64, y + 0.6)], s * 0.135, 0.01, col)
        k.tube('metal', bent([(0.44, 0, y + 1.09), (0.44, s * 0.1, y + 1.09), (0.4, s * 0.22, y + 1.15), (0.33, s * 0.4, y + 1.17)], 2), 0.012, 0x3a3c42, 5); k.tube('plaster', [(0.36, s * 0.3, y + 1.165), (0.32, s * 0.42, y + 1.17)], 0.018, 0x1f2024, 6)
        k.face('plaster', [(0.45, s * 0.24, y + 1.1), (0.45, s * 0.4, y + 1.11), (0.43, s * 0.4, y + 1.22), (0.45, s * 0.24, y + 1.21)], col, (1, 0, 0)); k.face('plaster', [(0.445, s * 0.24, y + 1.1), (0.445, s * 0.4, y + 1.11), (0.425, s * 0.4, y + 1.22), (0.445, s * 0.24, y + 1.21)], dim(col, 0.6), (-1, 0, 0))
    for t in (0.68, 0.97): a, b = H(t); k.box('metal', a - 0.03, a + 0.05, -0.13, 0.13, b - 0.016, b + 0.016, 0x4a4d54, skip='')
    rbox(k, 'plaster', 0.4, 0.47, -0.1, 0.1, y + 1.08, y + 1.14, 0x2c2d33, 0.02, 1)
    P = [(0.52, -0.1, 0.88), (0.52, 0.1, 0.88), (0.47, 0.115, 1.12), (0.47, -0.115, 1.12)]; k.face('plaster', [(a, b, y + c) for a, b, c in P], trim, (1, 0, 0.2)); k.face('plaster', [(a - 0.01, b, y + c) for a, b, c in P], dim(col, 0.6), (-1, 0, -0.2))
    letters(k, str(no), 0, 0, 0.13, 0x23252b, lambda s, h: (0.524 - (h + 0.05) * 0.21, -s, y + 0.93 + h), (1, 0, 0.2))
    # mudguards
    ribbon(k, 'plaster', [(1.12, y + 0.68), (1.0, y + 0.74), (0.8, y + 0.765), (0.6, y + 0.75), (0.47, y + 0.72)], [0.035, 0.06, 0.07, 0.065, 0.05], col, 0.03)
    ribbon(k, 'plaster', [(-0.44, y + 0.86), (-0.62, y + 0.88), (-0.82, y + 0.93), (-1.0, y + 0.99)], [0.09, 0.08, 0.07, 0.045], col, 0.035)
    # the frame: cradle, spars, subframe, swing arm
    for s in (-1, 1):
        k.tube('metal', bent([(0.42, s * 0.03, y + 0.92), (0.3, s * 0.06, y + 0.5), (0.2, s * 0.1, y + 0.27), (-0.1, s * 0.11, y + 0.24), (-0.22, s * 0.11, y + 0.42), (-0.16, s * 0.09, y + 0.75)], 2), 0.017, 0x55595f, 5); k.bar('metal', (0.4, s * 0.05, y + 0.92), (-0.18, s * 0.11, y + 0.62), 0.03, 0.06, 0x7a7f86)
        k.tube('metal', [(-0.14, s * 0.08, y + 0.8), (-0.68, s * 0.06, y + 0.86)], 0.012, 0x55595f, 5); k.tube('metal', [(-0.18, s * 0.09, y + 0.56), (-0.6, s * 0.06, y + 0.84)], 0.012, 0x55595f, 5)
        k.bar('metal', (-0.2, s * 0.1, y + 0.4), (-0.74, s * 0.105, y + 0.3), 0.03, 0.055, 0x9aa0a6); k.box('metal', -0.2, -0.13, s * 0.12, s * 0.22, y + 0.33, y + 0.355, 0x7a7f86, skip='')
    k.bar('metal', (-0.2, 0.1, y + 0.4), (-0.2, -0.1, y + 0.4), 0.06, 0.06, 0x7a7f86); k.bar('metal', (-0.2, -0.075, y + 0.455), (-0.72, -0.09, y + 0.375), 0.012, 0.014, 0xb99a5c); k.bar('metal', (-0.2, -0.075, y + 0.36), (-0.72, -0.09, y + 0.235), 0.012, 0.014, 0xb99a5c)
    ring(k, -0.735, y + 0.3, [(0.05, -0.098, 0x9aa0a6), (0.09, -0.098, gold), (0.09, -0.09, gold), (0.05, -0.09, 0x9aa0a6)], 10, gold, part='metal')
    for i in range(5): turned(k, -0.23, 0, [(0.034, y + 0.47 + i * 0.055, 0xc9c4bc), (0.045, y + 0.49 + i * 0.055, 0xd8d4cc), (0.034, y + 0.515 + i * 0.055, 0xa9a49c)], 7, 'metal')
    # the engine: cases, covers, a finned cylinder leaning forward, carburettor, pipe and silencer
    rbox(k, 'metal', -0.15, 0.22, -0.1, 0.1, y + 0.28, y + 0.5, 0x83888f, 0.04); ring(k, 0.08, y + 0.39, [(0.0, 0.135, 0xa9aeb4), (0.075, 0.135, 0xa9aeb4), (0.09, 0.12, 0x8d9298), (0.09, 0.09, 0x6f747a)], 10, F, part='metal'); ring(k, -0.04, y + 0.38, [(0.0, -0.13, 0x9aa0a6), (0.065, -0.13, 0x9aa0a6), (0.08, -0.1, 0x6f747a)], 10, F, part='metal')
    for i in range(5): a, b = 0.12 + i * 0.012, y + 0.51 + i * 0.045; k.box('metal', a - 0.075, a + 0.075, -0.075, 0.075, b, b + 0.022, 0x74797f, skip=''); k.box('metal', a - 0.055, a + 0.055, -0.055, 0.055, b + 0.022, b + 0.045, 0x55595f)
    rbox(k, 'metal', 0.1, 0.25, -0.08, 0.08, y + 0.73, y + 0.8, 0x5f646b, 0.02, 1); k.box('metal', -0.06, 0.05, -0.05, 0.05, y + 0.56, y + 0.66, 0x3a3c42, skip='')
    k.tube('metal', bent([(0.2, 0.03, y + 0.66), (0.31, 0.06, y + 0.58), (0.3, 0.12, y + 0.44), (0.1, 0.15, y + 0.42), (-0.12, 0.15, y + 0.52), (-0.3, 0.14, y + 0.68)], 2), 0.021, 0xa08a78, 6)
    k.tube('metal', [(-0.28, 0.14, y + 0.665), (-0.33, 0.145, y + 0.69), (-0.8, 0.15, y + 0.86), (-0.84, 0.15, y + 0.875)], 0.05, 0xb9bec4, 8); k.tube('metal', [(-0.8, 0.15, y + 0.86), (-0.87, 0.152, y + 0.885)], 0.052, 0x3a3c42, 8)
    # shrouds, tank, side plates, seat
    for s in (-1, 1):
        plate(k, 'plaster', [(0.46, y + 0.94), (0.54, y + 0.72), (0.4, y + 0.5), (0.3, y + 0.52), (0.1, y + 0.72), (-0.02, y + 0.88), (0.12, y + 0.95)], s * 0.165, 0.015, col, 0.16, y + 0.7)
        plate(k, 'plaster', [(0.4, y + 0.83), (0.45, y + 0.72), (0.36, y + 0.6), (0.18, y + 0.75)], s * 0.172, 0.006, trim, 0.16, y + 0.7)
        plate(k, 'plaster', [(-0.14, y + 0.86), (-0.62, y + 0.9), (-0.56, y + 0.72), (-0.2, y + 0.58)], s * 0.125, 0.012, trim); letters(k, str(no), 0, 0, 0.15, 0x23252b, lambda a, h, s=s: (-0.36 - s * a, s * 0.129, y + 0.7 + h), (0, s, 0))
        k.box('plaster', 0.28, 0.42, s * 0.05, s * 0.14, y + 0.55, y + 0.88, 0x2c2d33, skip='')
    ribbon(k, 'plaster', [(0.44, y + 0.955), (0.2, y + 0.975), (0.05, y + 0.95)], [0.09, 0.12, 0.1], col, 0.05); turned(k, 0.24, 0, [(0.03, y + 0.97, BLACK), (0.034, y + 1.0, BLACK), (0.0, y + 1.004, BLACK)], 8)
    ribbon(k, 'plaster', [(0.18, y + 0.99), (0.0, y + 0.965), (-0.25, y + 0.955), (-0.5, y + 0.965), (-0.68, y + 0.975)], [0.06, 0.085, 0.1, 0.1, 0.085], 0x2f3037, 0.075, 0.03)
    # its stand: a box of steel, a rubber top
    for s in (-1, 1): k.face('metal', [(-0.24, s * 0.21, 0.0), (0.26, s * 0.21, 0.0), (0.16, s * 0.13, y + 0.2), (-0.14, s * 0.13, y + 0.2)], RED, (0, s, 0.3))
    for s in (-1, 1): k.face('metal', [(0.01 + s * 0.25, -0.21, 0.0), (0.01 + s * 0.25, 0.21, 0.0), (0.01 + s * 0.15, 0.13, y + 0.2), (0.01 + s * 0.15, -0.13, y + 0.2)], dim(RED, 0.85), (s, 0, 0.3))
    k.box('plaster', -0.16, 0.18, -0.15, 0.15, y + 0.19, y + 0.225, 0x26272c, skip='')


# ---------------------------------------------------------------- the paddock
def grill(k):
    """A gas grill on a cart, its lid up, bars over glowing coals, tongs on the shelf."""
    for a in (-0.45, 0.45):
        for b in (-0.22, 0.22): k.box('metal', a - 0.02, a + 0.02, b - 0.02, b + 0.02, 0, 0.72, 0x4a4d54)
    k.box('metal', -0.5, 0.5, -0.27, 0.27, 0.62, 0.86, 0x3a3c42, skip='t'); k.face('lamp', [(-0.45, -0.22, 0.8), (0.45, -0.22, 0.8), (0.45, 0.22, 0.8), (-0.45, 0.22, 0.8)], 0xd8743a, (0, 0, 1), lit=True)
    for i in range(17): k.box('metal', -0.46 + i * 0.056, -0.445 + i * 0.056, -0.25, 0.25, 0.855, 0.865, 0x6f747a, skip='')
    for i in range(8): a, b = -0.36 + (i % 4) * 0.22, -0.1 + (i // 4) * 0.17; k.tube('plaster', bent([(a, b - 0.06, 0.885), (a + 0.012, b, 0.89), (a, b + 0.06, 0.885)], 2), 0.017, 0xa86a4a, 5)
    A = [(0.27 * math.cos(t), 0.27 * math.sin(t)) for t in (0.0, 0.45, 0.9, 1.35, 1.8, 2.25)]
    for p, q in zip(A, A[1:]): [k.face('metal', [(-0.5, -0.5 + p[0] + 0.0, 0.88 + p[1]), (0.5, -0.5 + p[0], 0.88 + p[1]), (0.5, -0.5 + q[0], 0.88 + q[1]), (-0.5, -0.5 + q[0], 0.88 + q[1])], c, (0, -s * (p[0] + q[0]) * -1, s * (p[1] + q[1]))) for s, c in ((1, 0x3a3c42), (-1, 0x24262b))]
    k.box('wood', 0.52, 0.95, -0.24, 0.24, 0.82, 0.85, 0xb99a78, skip=''); k.box('wood', -0.95, -0.52, -0.24, 0.24, 0.82, 0.85, 0xb99a78, skip='')
    LF.lathe; k.lathe('plaster', 0.0, 0.0, [(0.14, 0.02), (0.15, 0.08), (0.15, 0.38), (0.09, 0.47), (0.035, 0.49), (0.035, 0.56)], 0x7fa58a, 9); [k.lathe('plaster', 0.62 + i * 0.09, 0.05, [(0.028, 0.85), (0.03, 0.97), (0.012, 1.0), (0.01, 1.05)], c, 6) for i, c in enumerate((RED, 0xe8c35a, WHITE))]


def bistro(k, c=WHITE):
    """A high table with a cloth drawn in round its foot."""
    k.lathe('plaster', 0, 0, [(0.3, 0.0), (0.2, 0.25), (0.15, 0.6), (0.24, 0.95), (0.35, 1.08), (0.36, 1.1)], c, 10); k.lathe('plaster', 0.1, 0.06, [(0.03, 1.1), (0.038, 1.2), (0.03, 1.2)], RED, 6); k.box('plaster', -0.16, 0.02, -0.12, -0.02, 1.1, 1.115, 0xd9c39c)


def bench(k, l=2.2):
    for v in (-0.2, 0.0): k.box('wood', -l / 2, l / 2, v, v + 0.18, 0.42, 0.46, 0xb99a78, skip='')
    for s in (-1, 1): k.bar('metal', (s * (l / 2 - 0.25), -0.2, 0.0), (s * (l / 2 - 0.25), 0.1, 0.42), 0.04, 0.03, 0x55595f); k.bar('metal', (s * (l / 2 - 0.25), 0.18, 0.0), (s * (l / 2 - 0.25), -0.1, 0.42), 0.04, 0.03, 0x55595f)


def slicks(k):
    """A trolley of kart tyres, two rows on two rails."""
    for y in (0.35, 0.85):
        for v in (-0.12, 0.12): k.tube('metal', [(-0.75, v, y), (0.75, v, y)], 0.015, 0x6d747b, 5)
        for i in range(9): fk.hoop(Loc(k, (fk.O[0] - 0.64 + i * 0.16, fk.O[1]), (0, 1)), 0, 0, y + 0.13, 0.14, 0.13, 10)
    for s in (-1, 1):
        k.tube('metal', bent([(s * 0.75, -0.2, 0.08), (s * 0.75, -0.18, 1.05), (s * 0.75, 0.18, 1.05), (s * 0.75, 0.2, 0.08)], 2), 0.018, 0x6d747b, 5); [fk.hoop(k, s * 0.75, v, 0.06, 0.06, 0.04, 7) for v in (-0.2, 0.2)]


def banner(k, w, text, col, ink=WHITE, y0=0.15, y1=0.95, foot=0.3, high=0.42, lean=0.12, **o):
    """A stretched banner between two posts, its front along +v, in slight waves."""
    n = max(4, round(w / 0.35)); X = [(-w / 2 + w * i / n, 0.02 * math.sin(i * 1.9) * (0 < i < n)) for i in range(n + 1)]
    for (a, b), (c, d) in zip(X, X[1:]):
        for s in (1, -1): k.face('plaster', [(a, b, y0), (c, d, y0), (c, d, y1), (a, b, y1)] if s > 0 else [(a, b - 0.006, y0), (c, d - 0.006, y0), (c, d - 0.006, y1), (a, b - 0.006, y1)], lambda u, v, y, s=s: dim(col, (0.86 + 0.14 * (y - y0) / (y1 - y0)) * (1 if s > 0 else 0.7)), (0, s, 0))
    if text: letters(k, text, 0, y0 + (y1 - y0) * foot, (y1 - y0) * high, ink, lambda s, y: (s, 0.035, y), (0, 1, 0), lean, 'plaster', w * 0.86, **o)
    for s in (-1, 1): k.lathe('metal', s * w / 2, 0, [(0.022, 0), (0.022, y1 + 0.06), (0.0, y1 + 0.08)], 0x7d858c, 6)


def tented(k, fn, col, trim=None):
    life(k, fn, col)


def paddock():
    k = Kit(); E0, D, N = (-10.5, 102.0), (0.5072, 0.8618), (0.8618, -0.5072)          # (the tarmac's west edge, along it, and out over the tarmac)
    face = math.atan2(N[0], N[1])                                                   # (a unit's +v that way; its u then runs back along the edge)
    at = lambda s, o: (E0[0] + D[0] * s + N[0] * o, E0[1] + D[1] * s + N[1] * o)
    def set_(u, s, o, turn=0.0, box=None, kind=''):
        x, z = at(s, o); put(k, shaded(u) if not getattr(u, 'done', 0) else u, x, z, face + turn)
        if box: solid(x, z, face + turn, *box, kind)
    def lettered(w, y, h, x, text, ink, lean=0.15, **o):             # (a van's side, both ways)
        for s in (-1, 1): letters(w, text, 0, y, h, ink, lambda a, b, s=s: (s * (x - max(0, b - 1.1) * 0.115 + 0.012), -0.9 - s * a, b), (s, 0, 0), lean, 'plaster', 2.9, **o)
    # ---- a kart team: a van nose out, a tent of 6 m beside it with two karts up on their trolleys, tools, tyres, a table
    u = Kit(); life(u, LF.van, 0xd7dbe2); lettered(u, 1.42, 0.42, 0.99, 'LINNARING', VIOLET); lettered(u, 1.06, 0.2, 0.99, 'KART TEAM', 0x4a4d57); set_(u, 1.4, 0.7, 0.0, (1.05, 2.8), 'van')
    u = Kit(); life(u, LF.tent6, 0xcfd8ea); u.box('plaster', -2.95, 2.95, -1.45, 1.45, 0.0, 0.02, 0x5b5f68); life(u, LF.kitpile, at=(1.75, -0.95, 0.0), y=0.02); life(u, LF.table, at=(-1.6, -0.95, 0.0), y=0.02); life(u, LF.chair, VIOLET, at=(-2.3, 0.55, 2.7), y=0.02)
    for a, no, c in ((-0.9, 7, (0x2c2e35, VIOLET, WHITE)), (1.1, 21, (0x2c2e35, 0xe6e8ea, VIOLET))): v = Kit(); trolley(v); fk.kart(v, 0.4, no, 1, c); join(u, v, a, 0.35, -math.pi / 2)
    set_(u, 6.2, 1.2, 0.0, (3.0, 1.5), 'tent')
    # ---- a closed trailer and a small tent before it
    u = Kit(); life(u, LF.boxtrailer, 0xe4e2dd); [letters(u, 'RACING', 0, 1.15, 0.55, PINK, lambda a, b, s=s: (s * 1.112, 0.2 - s * a, b), (s, 0, 0), 0.15, 'plaster', 3.0) for s in (-1, 1)]; set_(u, 11.6, -0.4, 0.05, (1.2, 2.8), 'trailer')
    u = Kit(); life(u, LF.tent3, PINK); u.box('plaster', -1.45, 1.45, -1.45, 1.45, 0.0, 0.02, 0x5b5f68); v = Kit(); trolley(v); fk.kart(v, 0.4, 14, 1, (0x2c2e35, 0xe9d3dd, PINK)); join(u, v, 0.1, 0.2, -1.2); slicks(v := Kit()); join(u, v, 0.0, -1.1, 0.0); set_(u, 14.9, 1.4, 0.0, (1.5, 1.5), 'tent')
    # ---- a motorhome lying along the edge, its awning's tent, chairs round a table
    u = Kit(); life(u, LF.camper, 0x8fa9c4); set_(u, 20.4, -0.3, math.pi / 2, (1.15, 3.25), 'camper')
    u = Kit(); life(u, LF.tent3, 0xe9e2d2); life(u, LF.table, at=(0.0, 0.0, 0.3)); [life(u, LF.chair, c, at=(a, b, t)) for a, b, t, c in ((-0.9, 0.7, 2.6, MINT), (0.8, 0.8, 3.6, 0xe88a4e), (1.0, -0.7, 5.2, MINT))]; set_(u, 20.6, 2.9, 0.0, (1.5, 1.5), 'tent')
    # ---- the food stall with its hatch up, high tables, a bench, the grill beside it (its smoke is the game's)
    u = Kit(); life(u, LF.stall); letters(u, 'GRILL', 0, 2.475, 0.12, 0xffe3ae, lambda a, b: (a, 1.06, b), (0, 1, 0), 0.0, 'lamp'); set_(u, 27.0, 0.8, 0.0, (2.25, 1.1), 'stall')
    u = Kit(); grill(u); set_(u, 30.6, 1.3, 0.0, (0.95, 0.35), 'grill'); x, z = at(30.6, 1.3); OUTP['smoke'].append([round(x, 2), round(ground(x, z) + 0.95, 2), round(z, 2)])
    for s, o, c in ((25.6, 3.9, WHITE), (28.0, 4.3, 0xf0d9c4)): u = Kit(); bistro(u, c); set_(u, s, o, 0.4, (0.32, 0.32), 'table')
    u = Kit(); bench(u); life(u, LF.table, at=(0, 0.75, 0)); join(u, benched(), 0, 1.5, math.pi); set_(u, 31.4, 4.2, 0.2, (1.15, 1.0), 'table')
    # ---- the second team: a dark van, a big tent, a racing saloon under it
    u = Kit(); life(u, LF.van, 0x59627c); lettered(u, 1.4, 0.56, 0.99, 'RAPLA', WHITE, 0.0, font=RAPLA); lettered(u, 1.06, 0.2, 0.99, 'KARTING', CYAN, 0.0); set_(u, 34.6, 0.9, 0.04, (1.05, 2.8), 'van')
    u = Kit(); life(u, LF.tent6, CYAN); u.box('plaster', -2.95, 2.95, -1.45, 1.45, 0.0, 0.02, 0x5b5f68); life(u, LF.kitpile, at=(-1.9, -0.95, 0.0), y=0.02); slicks(v := Kit()); join(u, v, 1.6, -1.0, 0.0, 0.02)
    for a, no, c in ((-1.3, 3, (0x2c2e35, CYAN, WHITE)), (0.7, 18, (0x2c2e35, 0xe6e8ea, 0xe88a4e))): v = Kit(); trolley(v); fk.kart(v, 0.4, no, 1, c); join(u, v, a, 0.35, -math.pi / 2 + 0.1)
    set_(u, 39.4, 1.3, 0.0, (3.0, 1.5), 'tent')
    # ---- behind them: two toilets, the loudspeakers' post
    for i in (0, 1): u = Kit(); life(u, LF.toilet); set_(u, 43.8 + i * 1.35, -0.4, 0.0, (0.6, 0.6), 'toilet')
    u = Kit(); life(u, LF.mast, part='wood'); set_(u, 23.9, -1.2, 0.3, (0.14, 0.14), 'mast')
    # ---- posts and strings of bulbs over all of it
    tops = []
    for s, o in ((9.4, 2.9), (17.4, 3.4), (24.0, 3.6), (32.4, 2.4), (42.4, 2.6)):
        u = Kit(); u.lathe('wood', 0, 0, [(0.07, -0.2), (0.06, 2.0), (0.05, 4.1), (0.0, 4.12)], 0x9a7f68, 7); u.lathe('concrete', 0, 0, [(0.28, 0.0), (0.28, 0.16), (0.1, 0.18)], 0xa9a6a2, 10); set_(u, s, o, 0.0, (0.26, 0.26), 'post'); x, z = at(s, o); tops.append((x - OX, z - OZ, ground(x, z) - OY + 4.05))
    x, z = at(3.0, 2.9); tops.insert(0, (x - OX, z - OZ, ground(x, z) - OY + 3.2))
    for p, q in zip(tops, tops[1:]): bulbs(k, p, q, 0.55, col=None)
    # ---- the bays at the south end: cars and an open trailer left there
    for x, z, t, fn, c, b in ((20.0, 148.6, 0.0, LF.van, 0xc9c2b4, (1.05, 2.8)), (24.4, 149.0, math.pi, LF.camper, 0xd8a58e, (1.15, 3.25)), (31.6, 149.4, 0.06, LF.flattrailer, WHITE, (1.4, 2.3)), (28.0, 148.4, math.pi, LF.van, 0x8f9db0, (1.05, 2.8))):
        u = Kit(); life(u, fn, c); put(k, shaded(u), x, z, t + 0.05); solid(x, z, t + 0.05, *b, 'parked')
    # ---- the sea container for the track's own tools, at the edge's north end
    u = container(0x7f93a8); x, z = -14.0, 98.6; t = math.atan2(-D[1], D[0]); put(k, u, x, z, t); solid(x, z, t, 3.05, 1.25, 'container')
    # ---- SUPERMOTO's team on the grass by the container: a van, a tent, five bikes on their stands, fuel, a bench
    t = math.atan2(0.93, 0.36)
    def team(u, x, z, turn, box, kind): put(k, shaded(u, 1.3), x, z, t + turn); solid(x, z, t + turn, *box, kind)
    u = Kit(); life(u, LF.van, 0xe6e4df); lettered(u, 1.42, 0.42, 0.99, 'SUPERMOTO', 0xd2694a); team(u, -21.2, 92.8, 0.0, (1.05, 2.8), 'van')
    u = Kit(); life(u, LF.tent6, 0xe0866a); u.box('plaster', -2.95, 2.95, -1.45, 1.45, 0.0, 0.02, 0x5b5f68); life(u, LF.kitpile, at=(1.9, -1.0, 0.0), y=0.02)
    for a, no, c, w in ((-2.1, 46, 0xd2694a, WHITE), (-0.9, 12, 0x5f8f74, WHITE), (0.35, 88, 0x4a6fa5, 0xe8d36a)): v = Kit(); bike(v, c, no, trim=w); join(u, v, a, 0.2, -math.pi / 2 + 0.12, 0.02)
    team(u, -17.0, 90.4, 0.0, (3.0, 1.5), 'tent')
    u = Kit(); bike(u, 0xe0a13c, 5, trim=WHITE); v = Kit(); bike(v, 0x8a7ab8, 31, trim=WHITE); join(u, v, 0.15, 1.35, 0.1); team(u, -14.0, 86.6, -1.2, (0.95, 1.1), 'bikes')
    return dict(paddock=k)


def join(dst, unit, u, v, turn, y=0.0):
    """A unit drawn into another's frame."""
    c, s = math.cos(turn), math.sin(turn); T = lambda p: (u + c * p[0] + s * p[2], y + p[1], v - s * p[0] + c * p[2]); N = lambda n: (c * n[0] + s * n[2], n[1], -s * n[0] + c * n[2])
    for f in unit.f: dst.f.append(Face(f.part, [T(p) for p in f.p], f.c, N(f.n), [N(n) for n in f.smooth] if f.smooth else None, f.lit, f.uv))


def benched(): k = Kit(); bench(k); return k


def container(col, l=6.06, w=2.44, h=2.6):
    """A 20 foot sea container: corrugated sides, corner posts and castings, doors with their bars at its +u end, rust where it runs."""
    k = Kit(); u, v = l / 2, w / 2; rust = lambda a, b, y: mixed(dim(col, 0.96 + 0.05 * math.sin(a * 2.1)), 0x8a5a48, max(0.0, 0.5 * math.sin(a * 5.3 + b) * math.sin(a * 1.7) - 0.18) + 0.25 * max(0, 0.35 - y))
    for p, q, o in (((-u, -v + 0.03), (u, -v + 0.03), (0, -1)), ((u, v - 0.03), (-u, v - 0.03), (0, 1)), ((-u + 0.03, v), (-u + 0.03, -v), (-1, 0))): sheet(k, p, q, o, 0.16, h - 0.12, h - 0.12, col=col, pitch=0.28, dep=0.03, part='plaster', foot=0.5)
    for a in (-u, u):
        for b in (-v, v): k.box('plaster', a - 0.08, a + 0.08, b - 0.08, b + 0.08, 0.05, h, dim(col, 0.9)); [k.box('metal', a - 0.1, a + 0.1, b - 0.09, b + 0.09, y, y + 0.12, 0x5f6670, skip='') for y in (0.04, h - 0.1)]
    for y0, y1 in ((0.05, 0.18), (h - 0.14, h)): [k.box('plaster', -u, u, b - 0.05, b + 0.05, y0, y1, dim(col, 0.92), skip='') for b in (-v, v)]; [k.box('plaster', a - 0.05, a + 0.05, -v, v, y0, y1, dim(col, 0.92), skip='') for a in (-u, u)]
    lid(k, -u, u, -v, v, h - 0.03, h - 0.03, mixed(col, 0x8a5a48, 0.25), pitch=0.3, trim=dim(col, 0.9), h=0.06, stain=0.7)
    for s in (-1, 1):
        k.face('plaster', [(u + 0.01, s * 0.02, 0.18), (u + 0.01, s * (v - 0.08), 0.18), (u + 0.01, s * (v - 0.08), h - 0.14), (u + 0.01, s * 0.02, h - 0.14)], rust, (1, 0, 0))
        for b in (0.32, 0.8): k.tube('metal', [(u + 0.05, s * b, 0.1), (u + 0.05, s * b, h - 0.08)], 0.018, 0xb9bfc4, 5); k.box('metal', u + 0.03, u + 0.08, s * b - 0.04, s * b + 0.24, 1.05, 1.1, 0xb9bfc4, skip='')
    letters(k, 'KART 03', 0, 1.7, 0.34, 0xe6e8ea, lambda a, y: (-a, -v - 0.012, y), (0, -1, 0), 0.0, 'plaster')
    letters(k, 'KART 03', 0, 1.7, 0.34, 0xe6e8ea, lambda a, y: (a, v + 0.012, y), (0, 1, 0), 0.0, 'plaster')
    return shaded(k, paint=False)


# ---------------------------------------------------------------- the bank of benches with its flag poles
def stand():
    L, n = 21.6, 5; k = Kit(); rise, run = 0.36, 0.72; F = 0x43464e
    top = lambda i: 0.42 + rise * i; vv = lambda i: 1.55 - run * i          # (row i's seat height, its front edge; the first row nearest the track)
    m = 9
    for j in range(m + 1):                                        # (frames of angle steel under it, braced)
        a = -L / 2 + L * j / m
        k.bar('metal', (a, vv(0) - 0.05, 0.08), (a, vv(n - 1) - 0.55, top(n - 1) - 0.32), 0.06, 0.09, F)
        for i in range(n): k.box('metal', a - 0.025, a + 0.025, vv(i) - 0.2, vv(i) - 0.15, top(i) - 0.4 if i else 0.0, top(i) - 0.04, F); k.box('metal', a - 0.025, a + 0.025, vv(i) - 0.42, vv(i) - 0.02, top(i) - 0.08, top(i) - 0.04, F)
        for i in (1, 2, 3, 4): k.box('metal', a - 0.03, a + 0.03, vv(i) - 0.5, vv(i) - 0.44, 0.0, top(i) - 0.35, F)
        k.box('metal', a - 0.12, a + 0.12, vv(n - 1) - 0.6, vv(n - 1) - 0.34, 0.0, 0.03, 0x8d9195)
        if j < m: q = -L / 2 + L * (j + 1) / m; k.bar('metal', (a, vv(4) - 0.47, 0.1), (q, vv(4) - 0.47, top(4) - 0.4), 0.04, 0.04, F) if j % 2 else k.bar('metal', (q, vv(4) - 0.47, 0.1), (a, vv(4) - 0.47, top(4) - 0.4), 0.04, 0.04, F)
    for i in range(n):
        a = -L / 2 - 0.1
        while a < L / 2 + 0.09:                                    # (planks 3.6 m long, each its own age)
            b = min(a + 3.6, L / 2 + 0.1); stair = lambda x: abs(x) < 0.55
            for w0, w1, y in ((-0.3, -0.16, top(i)), (-0.15, -0.01, top(i)), (-0.62, -0.48, top(i) - 0.36 + rise * 0.0), (-0.46, -0.32, top(i) - 0.36)):
                if i == n - 1 and w0 < -0.4 and y < top(i) - 0.1: pass
                k.box('wood', a + 0.01, b - 0.01, vv(i) + w0, vv(i) + w1, y - 0.04, y, dim(mixed(0xb0a498, 0x9a8a7a, R.random()), R.uniform(0.88, 1.08)), skip='')
            a = b
    for i in range(2 * n): y = 0.21 + rise * i / 2; v = 1.62 - run * i / 2; k.box('metal', -0.6, 0.6, v - 0.36, v, y - 0.03, y + 0.02, 0x8d9195, skip='')     # (steps up its middle)
    for e in (-L / 2 - 0.12, L / 2 + 0.12):                          # (rails at its ends and along its back)
        P = [(e, vv(0) - 0.1, top(0) + 0.75), (e, vv(4) - 0.6, top(4) + 0.85)]; k.tube('metal', [(e, vv(0) - 0.1, 0.0), P[0], P[1], (e, vv(4) - 0.6, 0.0)], 0.024, BLUE, 6)
        for q in (0.4, 0.7): k.tube('metal', [(e, vv(0) - 0.1, top(0) + 0.75 * q - 0.05), (e, vv(4) - 0.6, top(4) + 0.85 * q - 0.05)], 0.014, BLUE, 5)
        for t in (0.33, 0.66): v = P[0][1] + (P[1][1] - P[0][1]) * t; k.tube('metal', [(e, v, top(0) + rise * 4 * t - 0.1), (e, v, P[0][2] + (P[1][2] - P[0][2]) * t)], 0.018, BLUE, 5)
    b = vv(4) - 0.6
    for q in (0.3, 0.58, 0.86): k.tube('metal', [(-L / 2 - 0.12, b, top(4) + q), (L / 2 + 0.12, b, top(4) + q)], 0.02, BLUE, 5)
    for j in range(m + 1): a = -L / 2 + L * j / m; k.tube('metal', [(a, b, 0.0), (a, b, top(4) + 0.86)], 0.022, BLUE, 5)
    n = Kit(); banner(n, 9.0, 'LINNARING', VIOLET, y0=0.12, y1=0.72); join(k, n, -5.6, 1.72, 0.0); n = Kit(); banner(n, 9.0, '', 0x5c8fa6, y0=0.12, y1=0.72)
    for i in range(5):                                             # (the track's name along it, every other one by hand: Martin, 25 Dec 2026)
        text, y, h, f = (('RAPLA', 0.265, 0.315, RAPLA), ('Rapla', 0.335, 0.375, RAPLA_HAND))[i % 2]; letters(n, text, (i - 2) * 1.74, y, h, WHITE, lambda s, y: (s, 0.035, y), (0, 1, 0), 0.0, 'plaster', font=f)
    join(k, n, 5.6, 1.72, 0.0)
    P = Kit(); life(P, LF.pole, part='metal'); FL = []
    for i in range(8): a = -L / 2 + 0.4 + (L - 0.8) * i / 7; join(k, P, a, b - 0.55, 0.0, -1.6 if i in (0, 7) else -1.2); FL.append((a, b - 0.55, 7.4 - 0.0 if i in (0, 7) else 7.8))
    x, z, yaw = -44.7, 40.8, math.pi / 2 + 0.05; put(shaded_ := Kit(), shaded(k, 1.4, 0.75), x, z, yaw)
    c, s = math.cos(yaw), math.sin(yaw); w = lambda u, v: (x + c * u + s * v, z - s * u + c * v); kinds = ('est', 'lat', 'ltu', 'fin', 'est', 'line', 'chequer', 'line')
    for (a, v, h), kd in zip(FL, kinds): p = w(a, v); OUTP['flags'].append([round(p[0], 2), round(ground(*p) + h, 2), round(p[1], 2), 1.75, 1.1, kd])
    p = w(0, -0.55); solid(p[0], p[1], yaw, L / 2 + 0.25, 2.35, 'stand')
    return shaded_


# ---------------------------------------------------------------- the cabins, the pop-up tent, the karts in the pit lane
CABINS = [(-5.3, 84.4, 0.52, 4.6, 3.6, 2.7, 0xb4bcc6, 1, 'KARDIRADA'), (-8.62, 76.18, 0.47 - math.pi / 2, 3.62, 3.2, 2.5, 0x8d9aaa, -1, 'KIIVRID'), (-6.98, 79.42, 0.47 - math.pi / 2, 3.62, 3.2, 2.56, 0x9aa6b4, -1, 'TEHNIKA')]     # (kart.js, CABINS: the same boxes)


def cabin(l, d, h, col, side, name):
    """A site cabin of profiled sheet inside the box a car meets: a window with its shutters folded back, a door, a step, a low roof with a gutter, skids under it."""
    k = Kit(); A, B, e = l / 2 - 0.04, d / 2 - 0.04, 0.12; wo = dict(frame=0xf1f1ee, sill=0xc3cad0, glass=GLASS); s = side
    door = opening(2 * A - 1.25 if s > 0 else 0.35, 2 * A - 0.35 if s > 0 else 1.25, 0.2, 2.12, 1, 1, frame=0x4a4d55, panel=0.5, door=0x5d6470); win = opening(0.55 if s > 0 else 2 * A - 2.05, 2.05 if s > 0 else 2 * A - 0.55, 1.05, 2.0, 2, 1, **wo)
    P = sheet(k, (-A, s * B), (A, s * B), (0, s), e, h - 0.06, h - 0.06, sorted((door, win), key=lambda o: o['s0']), col=col, pitch=0.24, dep=0.03, foot=0.7)
    sheet(k, (-A, -s * B), (A, -s * B), (0, -s), e, h - 0.2, h - 0.2, [opening(A - 0.35, A + 0.35, 1.5, 2.0, 1, 1, **wo)], col=col, pitch=0.24, dep=0.03, foot=0.7)
    for t in (-1, 1): sheet(k, (t * A, s * B), (t * A, -s * B), (t, 0), e, h - 0.06, h - 0.2, [opening(1.0, 1.9, 1.1, 1.95, 1, 1, **wo)] if t > 0 else (), col=col, pitch=0.24, dep=0.03, foot=0.7)
    for a in (-A, A): [k.box('metal', a - 0.05, a + 0.05, b - 0.05, b + 0.05, e, h - (0.06 if b * s > 0 else 0.2), 0xdfe2e4) for b in (-B, B)]       # (corner trims)
    lo, hi = (h - 0.16, h) if s > 0 else (h, h - 0.16)
    lid(k, -A - 0.1, A + 0.1, -B - 0.08, B + 0.12 if s > 0 else B + 0.08, lo, hi, 0xaab3ba, pitch=0.24, dep=0.025, trim=0xdfe2e4, h=0.14, stain=0.25); fk.gutter(k, -A - 0.1, A + 0.1, -s * (B + 0.09), h - 0.19, e, -s, (-A + 0.05,))
    # the window's shutters folded back against the wall, the name over it, a lamp over the door
    N = (0, s, 0); W = lambda a, y, o=0.05: (a, s * (B + o), y); w0, w1 = -A + win['s0'], -A + win['s1']
    for a0, a1 in ((w0 - 0.52, w0 - 0.08), (w1 + 0.08, w1 + 0.52)):
        if a0 > -A and a1 < A and not (a1 > -A + door['s0'] and a0 < -A + door['s1']): k.box('wood', a0, a1, s * (B + 0.03), s * (B + 0.065), 1.02, 2.04, VIOLET, skip=''); [k.box('wood', a0 + 0.04, a1 - 0.04, s * (B + 0.065), s * (B + 0.08), y, y + 0.05, dim(VIOLET, 0.8), skip='') for y in (1.12, 1.88)]
    m = (w0 + w1) / 2; k.box('metal', m - 0.95, m + 0.95, s * (B + 0.03), s * (B + 0.06), 2.12, 2.4, 0x2f3340, skip=''); letters(k, name, 0, 2.18, 0.16, 0xf4f0e6, lambda a, y: W(m + s * a, y, 0.066), N, 0.0, 'plaster', 1.75)
    dm = -A + (door['s0'] + door['s1']) / 2; k.box('metal', dm - 0.1, dm + 0.1, s * (B + 0.03), s * (B + 0.15), 2.22, 2.3, 0x3a3d45, skip=''); k.face('lamp', [W(dm - 0.08, 2.215, 0.04), W(dm + 0.08, 2.215, 0.04), W(dm + 0.08, 2.215, 0.14), W(dm - 0.08, 2.215, 0.14)], 0xffe2b0, (0, 0, -1), lit=True); k.box('metal', dm + s * 0.3 - 0.015, dm + s * 0.3 + 0.015, s * (B - 0.04), s * (B + 0.05), 1.08, 1.2, 0xc9ccd0, skip='')
    for i in range(3): k.box('wood', dm - 0.5, dm + 0.5, s * (B + 0.04 + i * 0.13), s * (B + 0.15 + i * 0.13), 0.1, 0.14, dim(0xa58c74, R.uniform(0.9, 1.05)), skip='')
    for a in (dm - 0.42, dm + 0.38): k.box('wood', a, a + 0.05, s * (B + 0.04), s * (B + 0.42), 0.0, 0.1, 0x8a705c)
    k.box('concrete', -A, A, -B + 0.15, -B + 0.45, 0.0, e, 0x8f8d8a, skip=''); k.box('concrete', -A, A, B - 0.45, B - 0.15, 0.0, e, 0x8f8d8a, skip=''); k.face('plaster', [(-A, -B, e), (A, -B, e), (A, B, e), (-A, B, e)], 0x3a3c42, (0, 0, -1))
    # flowers in a box under the window
    k.box('wood', w0, w1, s * (B + 0.05), s * (B + 0.27), 0.74, 0.94, 0x9a7f68, skip='')
    for i in range(26): a, b = R.uniform(w0 + 0.05, w1 - 0.05), B + R.uniform(0.08, 0.25); y = 0.93 + R.uniform(0.0, 0.08); r = R.uniform(0.045, 0.075); c = R.choice((0x7f9a68, 0x6f8a5c, PINK, 0xeeb0c8, WHITE, 0x8fa878)); k.lathe('plaster', a, s * b, [(r * 0.6, y - 0.06), (r, y), (r * 0.5, y + r * 0.7), (0.0, y + r)], c, 5)
    return shaded(k, 1.2, paint=False)


LANE = (0.44, 0.9)
def underdeck(x, z, more):
    """Under SUPERMOTO's bridge or within `more` of its edge (supermoto.js, smUnder)."""
    P = SM['deck']['pts']
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(len(P) - 1, i + 1)]; l = math.hypot(b[0] - a[0], b[1] - a[1]) or 1; t = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); dx, dz = x - p[0], z - p[1]
        if abs(dx * t[0] + dz * t[1]) < 0.8 and abs(dx * t[1] - dz * t[0]) < SM['deck']['hw'] + more: return True
    return False


KARTS = [q for q in [(-16.6 + LANE[0] * 1.7 * i, 57.6 + LANE[1] * 1.7 * i) for i in range(2, 6)] + [(-11.2 + LANE[0] * 1.7 * i, 66.3 + LANE[1] * 1.7 * i) for i in range(6)] if not underdeck(*q, 2.3)]      # (kart.js, KARTS)


def pit():
    k = Kit()
    for x, z, yaw, l, d, h, col, side, name in CABINS: put(k, cabin(l, d, h, col, side, name), x, z, yaw, y=min(ground(x + math.cos(yaw) * a + math.sin(yaw) * b, z - math.sin(yaw) * a + math.cos(yaw) * b) for a in (-l / 2, 0, l / 2) for b in (-d / 2, 0, d / 2)))
    u = Kit(); life(u, LF.tent3, 0xf0efec); u.box('plaster', -1.45, 1.45, -1.45, 1.45, 0.0, 0.015, 0x6a6e77)
    for s in (-1, 1): letters(u, 'LINNARING', 0, 1.99, 0.13, VIOLET, lambda a, y, s=s: (s * a, s * 1.512, y), (0, s, 0), 0.1, 'plaster')
    put(k, shaded(u), -23.5, 74.0, 0.45)
    yaw = math.atan2(-LANE[1], LANE[0])
    for i, (x, z) in enumerate(KARTS): put(k, onstand(i + 1, RENTAL, 1) if i in (1, 5) else shaded(rental(i * 5 + 2, i % 3 != 2), 0.8, 0.65), x, z, yaw + R.uniform(-0.03, 0.03))
    return k


# ---------------------------------------------------------------- the hut by the last corner
def hut():
    k = Kit(); F = Loc(k, fk.O); L, D, S, T = 3.8, 4.3, 1.68, 2.0; A, B = L / 2 - 0.015, D / 2 - 0.015; bend = D / 2 - 0.41; W, G = 0x66574c, 0x9a958c; lo = -0.3
    win = (B - 0.56 - 1.075, B - 0.56 + 1.075, 0.75, 1.5)            # (the wide window in the wall that faces the grid, u = -A)
    planked(F, (-A, -B), (-A, -bend), lo, (S, T), W); planked(F, (-A, -bend), (-A, bend), lo, (T, T), W, [(win[0] - (B - bend), win[1] - (B - bend), win[2], win[3])]); planked(F, (-A, bend), (-A, B), lo, (T, S), W)
    planked(F, (A, -B), (A, -bend), lo, (S, T), W); planked(F, (A, -bend), (A, bend), lo, (T, T), W); planked(F, (A, bend), (A, B), lo, (T, S), W)
    planked(F, (-A, B), (A, B), lo, (S, S), G); planked(F, (-A, -B), (A, -B), lo, (S, S), W, [(2.35, 3.2, -0.2, 1.6)])
    for a in (-A, A): [k.box('wood', a - 0.05, a + 0.05, b - 0.05, b + 0.05, lo, S, dim(W, 0.8)) for b in (-B, B)]
    k.box('wood', -A + 0.04, A - 0.04, -B + 0.04, B - 0.04, lo, S, 0x2c2621); k.box('wood', -A + 0.04, A - 0.04, -bend, bend, S, T - 0.02, 0x2c2621)        # (the dark behind its boards)
    # its two shutters, closed: boards with battens, hinges, a bar across; a sill under them
    for s in (-1, 1):
        b0, b1 = (-0.56 - 1.06, -0.57) if s < 0 else (-0.55, -0.56 + 1.06); n = 7
        for i in range(n): c = b0 + (b1 - b0) * i / n; k.box('wood', -A - 0.045, -A - 0.02, c + 0.006, c + (b1 - b0) / n - 0.006, 0.77, 1.48, dim(0x8a7566, R.uniform(0.88, 1.08)), skip='')
        for y in (0.86, 1.34): k.box('wood', -A - 0.065, -A - 0.045, b0 + 0.05, b1 - 0.05, y, y + 0.08, 0x77665a, skip=''); k.box('metal', -A - 0.075, -A - 0.065, b0 + 0.02 if s < 0 else b1 - 0.3, b0 + 0.3 if s < 0 else b1 - 0.02, y + 0.02, y + 0.06, 0x33353b, skip='')
    k.box('wood', -A - 0.11, -A, -0.56 - 1.15, -0.56 + 1.15, 0.7, 0.74, 0x7b6a5d, skip=''); k.box('metal', -A - 0.085, -A - 0.07, -0.56 - 0.35, -0.56 + 0.35, 1.08, 1.12, 0x33353b, skip='')
    # the door on the north side, boards in a Z, a step of two planks
    for i in range(6): a = -A + 2.37 + i * 0.137; k.box('wood', a, a + 0.128, -B - 0.03, -B - 0.005, 0.02, 1.58, dim(0x7c6049, R.uniform(0.88, 1.08)), skip='')
    for y in (0.25, 1.3): k.box('wood', -A + 2.4, -A + 3.17, -B - 0.05, -B - 0.03, y, y + 0.1, 0x6d5340, skip='')
    k.bar('wood', (-A + 2.45, -B - 0.04, 0.38), (-A + 3.12, -B - 0.04, 1.28), 0.02, 0.09, 0x6d5340); k.box('metal', -A + 2.44, -A + 2.48, -B - 0.09, -B - 0.05, 0.85, 1.0, 0x33353b, skip='')
    for i in range(2): k.box('wood', -A + 2.3, -A + 3.25, -B - 0.3 + i * 0.14, -B - 0.17 + i * 0.14, 0.0, 0.05, 0x8a7566)
    # the roof: old sheet painted rust red, flat on top, a short slope to each side, gutters, a pipe
    for b0, b1, y0, y1 in ((-bend, bend, T + 0.05, T + 0.05), (-(D / 2 + 0.22), -bend, 1.52, T + 0.05), (bend, D / 2 + 0.22, T + 0.05, 1.52)): lid(k, -L / 2 - 0.15, L / 2 + 0.15, b0, b1, y0, y1, 0x9a6259, pitch=0.19, dep=0.022, trim=0x7c4f48, h=0.07, stain=0.45)
    for s in (-1, 1): fk.gutter(k, -L / 2 - 0.12, L / 2 + 0.12, s * (D / 2 + 0.22), 1.5, 0.0, s, (L / 2 - 0.05,), 0x8b929a)
    k.lathe('metal', 0.9, 0.8, [(0.07, T), (0.07, T + 0.42), (0.13, T + 0.44), (0.11, T + 0.5), (0.0, T + 0.55)], 0x4a4d54, 8)
    # on the south wall, grey boards: a life of its own (tyre on a nail, a coil of hose, a board with the track's name)
    fk.hoop(Loc(k, fk.O), -1.1, B + 0.09, 1.0, 0.16, 0.14, 12); [k.tube('plaster', [(0.55 + r * math.cos(t), B + 0.05 + 0.012 * j, 0.95 + r * math.sin(t)) for t in (2 * math.pi * i / 12 for i in range(13))], 0.012, 0x7fa58a, 4) for j, r in enumerate((0.2, 0.18, 0.21))]
    k.box('wood', -0.55, 0.15, B + 0.02, B + 0.045, 1.1, 1.42, 0xe9e2d2, skip=''); letters(k, 'KART', 0, 1.18, 0.16, 0x4a4d57, lambda a, y: (-0.2 + a, B + 0.05, y), (0, 1, 0), 0.0, 'plaster')
    # the white box beside it: a generator's housing with louvres, a lid, feet
    a0, a1, b0, b1, h = 3.1 - 1.0, 3.1 + 1.0, 0.05 - 0.75, 0.05 + 0.75, 1.3
    rbox(k, 'plaster', a0, a1, b0, b1, 0.1, h, 0xe2e3e0, 0.05); rbox(k, 'plaster', a0 - 0.04, a1 + 0.04, b0 - 0.04, b1 + 0.04, h - 0.02, h + 0.06, 0xc9cacc, 0.03); [k.box('metal', a, a + 0.12, b0 + 0.05, b1 - 0.05, 0.0, 0.12, 0x55595f) for a in (a0 + 0.15, a1 - 0.27)]
    for s, b in ((-1, b0), (1, b1)):
        for i in range(8): k.box('metal', a0 + 0.2, a0 + 0.95, b - 0.012, b + 0.012, 0.4 + i * 0.075, 0.43 + i * 0.075, 0x55595f, skip='')
        k.box('metal', a1 - 0.8, a1 - 0.2, b - 0.01, b + 0.01, 0.35, 1.05, 0xd2d4d4, skip=''); k.box('metal', a1 - 0.3, a1 - 0.25, b - 0.03, b + 0.03, 0.65, 0.78, 0x3a3d45, skip='')
    k.tube('metal', [(a1 - 0.3, 0.05, h), (a1 - 0.3, 0.05, h + 0.35), (a1 - 0.22, 0.05, h + 0.42)], 0.03, 0x6d6460, 6)
    x, z, yaw = 76.1, 112.2, -0.6033; out = Kit(); put(out, shaded(k, 1.2, 0.8), x, z, yaw, y=ground(x, z))
    for x, z in FEATHERS: put(out, feather(), x, z, 1.82, y=ground(x, z))
    return out


# (the three feather flags by the last corners: kart.js FLAGS; their cloths wave, src/world/rpl/trackblend.js, which knows the same bend)
FEATHERS = [(77.3, 71.9), (74.9, 85.9), (71.1, 99.0)]
ROD = [(0, 0.05), (0, 2.4), (0.05, 3.0), (0.2, 3.5), (0.52, 3.72)]


def feather():
    k = Kit(); hull(k, [(-0.24, -0.24), (0.24, -0.24), (0.24, 0.24), (-0.24, 0.24)], 0.0, 0.045, 0x3a3c44, 0.03, 'metal'); rbox(k, 'plaster', -0.2, 0.2, -0.2, 0.2, 0.045, 0.14, 0x4a4d57, 0.04)
    k.lathe('metal', 0, 0, [(0.035, 0.1), (0.035, 0.36), (0.024, 0.4)], 0x9a9da2, 8); k.tube('metal', [(a, 0, y) for a, y in ROD[:2]], 0.016, 0xc2c6cb, 6); k.tube('metal', bent([(a, 0, y) for a, y in ROD[1:]], 4), 0.011, 0xc2c6cb, 5)
    return shaded(k, 0.5, 0.6)


# ---------------------------------------------------------------- the gantries, in their own frame (src/race/arch.js: x across the road, z along it, y from its foot)
def truss(k, p, q, w, h, bay, r=0.026, col=0x34363d, thin=0.014, up=(0, 0, 1), side=None):
    """A box truss of round tubes from p to q (its middle line): four chords, frames, diagonals turning over from bay to bay."""
    P, Q = Vector(p), Vector(q); d = Q - P; l = d.length; d /= l; u = Vector(up); s = d.cross(u).normalized() if side is None else Vector(side); u = s.cross(d); n = max(2, round(l / bay)); C = [s * (w / 2) + u * (h / 2), s * (-w / 2) + u * (h / 2), s * (-w / 2) - u * (h / 2), s * (w / 2) - u * (h / 2)]
    for c in C: k.tube('metal', [tuple(P + c), tuple(Q + c)], r, col, 6)
    for i in range(n + 1):
        a = P + d * (l * i / n)
        for j in range(4): k.tube('metal', [tuple(a + C[j]), tuple(a + C[(j + 1) % 4])], thin, col, 4)
        if i < n:
            b = P + d * (l * (i + 1) / n)
            for j in range(4): e, f = (C[j], C[(j + 1) % 4]) if (i + j) % 2 else (C[(j + 1) % 4], C[j]); k.tube('metal', [tuple(a + e), tuple(b + f)], thin, col, 4)
    return C


def gantry(x, z, yaw, a, top, cabin_side=0):
    """Two towers of truss, the beam's truss behind the sign, base plates with ballast, straps, lamps, cables; a: from the road's middle to a tower's
    inside, top: the towers' height over the arch's foot. The sign and the lights along its edges are the arch's own."""
    k = Kit(); TW, TD, clear = 1.45, 1.2, 4.3; at = lambda u, v: (x + math.cos(yaw) * u + math.sin(yaw) * v, z - math.sin(yaw) * u + math.cos(yaw) * v)
    feet = [ground(*at(s * (a + TW / 2), 0)) for s in (-1, 1)]; y0 = max(ground(x, z), *feet)
    for s, g in zip((-1, 1), feet):
        f = g - y0; c = s * (a + TW / 2); H = top + 0.55
        truss(k, (c, 0, f + 0.1), (c, 0, H), TD - 0.16, TW - 0.16, 0.74, side=(0, 1, 0))
        # base plate, spindles, ballast of concrete blocks tied down in the tower's foot
        k.box('metal', c - TW / 2 - 0.12, c + TW / 2 + 0.12, -TD / 2 - 0.12, TD / 2 + 0.12, f - 0.06, f + 0.05, 0x7d8288, skip='b')
        for i, (p, q) in enumerate(((c - TW / 2 + 0.14, c - 0.02), (c + 0.02, c + TW / 2 - 0.14))): [rbox(k, 'concrete', p, q, -TD / 2 + 0.13, TD / 2 - 0.13, f + 0.06 + j * 0.31, f + 0.35 + j * 0.31, dim(0xaaa7a3, R.uniform(0.92, 1.05)), 0.025, 1) for j in range(3)]
        for v in (-0.2, 0.2): k.box('plaster', c - TW / 2 + 0.11, c + TW / 2 - 0.11, v - 0.025, v + 0.025, f + 0.06, f + 1.0, 0xe88a4e)
        for i in (-1, 1):
            for j in (-1, 1): k.lathe('metal', c + i * (TW / 2 - 0.08), j * (TD / 2 - 0.08), [(0.06, f + 0.05), (0.06, f + 0.09), (0.03, f + 0.1), (0.03, f + 0.2)], 0xb9bfc4, 6)
        # its outward faces: a black vinyl from 1.2 m up to the beam with the track's name up it, laced to the chords
        for w in (-1, 1):
            v = w * (TD / 2 - 0.05); k.face('plaster', [(c - TW / 2 + 0.12, v, f + 1.15), (c + TW / 2 - 0.12, v, f + 1.15), (c + TW / 2 - 0.12, v, clear - 0.15), (c - TW / 2 + 0.12, v, clear - 0.15)], lambda u, vv, y: dim(0x33343c, 0.85 + 0.15 * min(1, (y - 1) / 2.5)), (0, w, 0)); k.face('plaster', [(c - TW / 2 + 0.12, v - w * 0.01, f + 1.15), (c + TW / 2 - 0.12, v - w * 0.01, f + 1.15), (c + TW / 2 - 0.12, v - w * 0.01, clear - 0.15), (c - TW / 2 + 0.12, v - w * 0.01, clear - 0.15)], 0x1f2025, (0, -w, 0))
            letters(k, 'RAPLA', 0, 0, 0.72, 0xf0eef4, lambda b, h, w=w, v=v: (c - w * (h - 0.36), v + w * 0.012, (f + 1.15 + clear - 0.15) / 2 + b), (0, w, 0), 0.0, 'plaster', font=RAPLA)
            for i in range(6): y = f + 1.2 + i * (clear - 1.5 - f) / 5; [k.box('plaster', c + q * (TW / 2 - 0.13) - 0.02, c + q * (TW / 2 - 0.13) + 0.02, v - 0.03, v + 0.03, y, y + 0.025, 0xe6e8ea, skip='') for q in (-1, 1)]
    # the beam: its truss from tower to tower, a black board behind each face of the sign, the truss over it all
    m = (clear + top) / 2; truss(k, (-a - 0.1, 0, m), (a + 0.1, 0, m), 0.62, top - clear - 0.16, 0.8)
    for w in (-1, 1): v = w * 0.42; k.box('plaster', -a + 0.05, a - 0.05, v - 0.012, v + 0.012, clear + 0.01, top - 0.02, 0x2a2b31, skip='')
    truss(k, (-a - TW, 0, top + 0.32), (a + TW, 0, top + 0.32), 0.5, 0.44, 0.75)
    for i in range(4):                                             # (lamps on the truss, looking down at the line; a row of speakers)
        u = (-0.6 + 0.4 * i) * a * 1.1; k.box('metal', u - 0.16, u + 0.16, -0.46, -0.28, top + 0.12, top + 0.36, 0x2a2b31, skip=''); k.face('lamp', [(u - 0.13, -0.4, top + 0.115), (u + 0.13, -0.4, top + 0.115), (u + 0.13, -0.32, top + 0.115), (u - 0.13, -0.32, top + 0.115)], 0xfff1d8, (0, 0, -1), lit=True)
    for s in (-1, 1): [rbox(k, 'plaster', s * (a - 0.55) - 0.16, s * (a - 0.55) + 0.16, 0.3, 0.56, top + 0.15 + j * 0.32, top + 0.44 + j * 0.32, 0x2a2b31, 0.03, 1) for j in range(2)]
    # cables down one tower and along the beam
    s = -cabin_side or 1; c = s * (a + 0.1); k.tube('plaster', bent([(c, 0.3, top + 0.2), (c + s * 0.05, 0.42, 3.4), (c + s * 0.03, 0.44, 1.6), (c + s * 0.1, 0.44, feet[0 if s < 0 else 1] - y0 + 0.1)], 4), 0.02, 0x1f2024, 5)
    k.tube('plaster', bent([(-a, 0.33, top + 0.12), (-a * 0.5, 0.35, top + 0.06), (0, 0.33, top + 0.12), (a * 0.5, 0.35, top + 0.05), (a, 0.33, top + 0.12)], 4), 0.016, 0x1f2024, 4)
    if cabin_side: timing(k, cabin_side, a + TW, feet[0 if cabin_side < 0 else 1] - y0, top)
    return shaded(k, 1.0, 0.7, ground=min(feet) - y0)


def timing(k, s, e, f, top):
    """The timing cabin up on the tower's outer side: a platform hung from the truss 3.7 m over the ground (a bus passes under), a small hut with a window to
    the line, a ladder in the tower."""
    y = 3.72 + f; u0, u1, v0, v1 = e - 0.06, e + 1.95, -0.95, 0.95; X = lambda u: s * u
    for v in (v0 + 0.05, 0, v1 - 0.05): k.bar('metal', (X(e - 1.3), v if abs(v) < 0.5 else v * 0.6, y - 0.08), (X(u1), v, y - 0.08), 0.06, 0.12, 0x55595f); k.bar('metal', (X(e - 0.05), v * 0.55, y - 1.35), (X(u1 - 0.25), v, y - 0.14), 0.05, 0.05, 0x55595f)
    for i in range(13): a = u0 + (u1 - u0) * i / 13; k.box('wood', X(a), X(a + (u1 - u0) / 13 - 0.012), v0, v1, y - 0.02, y + 0.02, dim(0x9a8a7a, R.uniform(0.88, 1.06)), skip='')
    P0, P1 = (X(u0 + 0.12), X(u1 - 0.08)); lo, hi = min(P0, P1), max(P0, P1); h = y + 2.05; b0, b1 = v0 + 0.08, v1 - 0.08; wo = dict(frame=0xf1f1ee, sill=0xc3cad0, glass=GLASS)
    sheet(k, (lo, b0), (hi, b0), (0, -1), y + 0.02, h, h, [opening(0.25, hi - lo - 0.25, y + 0.95, y + 1.75, 2, 1, **wo)], col=0xdcdfe4, pitch=0.2, dep=0.02, foot=0.0); sheet(k, (lo, b1), (hi, b1), (0, 1), y + 0.02, h, h, [opening(0.25, hi - lo - 0.25, y + 0.95, y + 1.75, 2, 1, **wo)], col=0xdcdfe4, pitch=0.2, dep=0.02, foot=0.0)
    for q, o in ((lo, -1), (hi, 1)): inner = (o == -s); sheet(k, (q, b0), (q, b1), (o, 0), y + 0.02, h, h, [opening(0.3, b1 - b0 - 0.3, y + (0.02 if inner else 0.95), y + 1.75, 1, 1, frame=0xf1f1ee, panel=0.45 if inner else 0.0, door=0x5d6470, glass=GLASS)], col=0xdcdfe4, pitch=0.2, dep=0.02, foot=0.0)
    for a in (lo, hi): [k.box('metal', a - 0.035, a + 0.035, b - 0.035, b + 0.035, y, h, 0xe6e8ea) for b in (b0, b1)]
    lid(k, lo - 0.12, hi + 0.12, b0 - 0.12, b1 + 0.12, h + 0.02, h + 0.14, 0x6f7686, pitch=0.22, dep=0.02, trim=VIOLET, h=0.12); k.face('plaster', [(lo, b0, y + 0.03), (hi, b0, y + 0.03), (hi, b1, y + 0.03), (lo, b1, y + 0.03)], 0x4a4d55, (0, 0, 1)); k.box('lamp', (lo + hi) / 2 - 0.4, (lo + hi) / 2 + 0.4, -0.05, 0.05, h - 0.1, h - 0.06, 0xffe9c4, skip='', lit=True)
    for w, v in ((-1, b0), (1, b1)): k.box('metal', lo + 0.1, hi - 0.1, v + w * 0.02, v + w * 0.045, y + 0.3, y + 0.78, 0x2f3340, skip=''); letters(k, 'AJAVÕTT', 0, y + 0.42, 0.24, 0xf4f0e6, lambda a, b, w=w, v=v: ((lo + hi) / 2 + w * a, v + w * 0.052, b), (0, w, 0), 0.0, 'plaster', hi - lo - 0.35)
    k.tube('metal', [((lo + hi) / 2, 0.3, h + 0.05), ((lo + hi) / 2, 0.3, h + 1.5)], 0.012, STEEL, 5); [k.tube('metal', [((lo + hi) / 2 - w, 0.3, h + yy), ((lo + hi) / 2 + w, 0.3, h + yy)], 0.007, STEEL, 4) for w, yy in ((0.35, 0.9), (0.28, 1.1), (0.2, 1.3))]
    c = X(e - 0.72); [k.tube('metal', [(c + q, 0.32, f + 0.3), (c + q, 0.32, y + 1.0)], 0.017, 0xc9a254, 5) for q in (-0.2, 0.2)]; [k.tube('metal', [(c - 0.2, 0.32, f + 0.5 + i * 0.3), (c + 0.2, 0.32, f + 0.5 + i * 0.3)], 0.012, 0xc9a254, 4) for i in range(int((y - f) / 0.3) + 1)]


# ---------------------------------------------------------------- what is written
# ---------------------------------------------------------------- what stands in many copies near the car
def pile():
    """Three car tyres as the plain pile has them (its corners lie inside these), with their tread's blocks, the ring on their sides and the dark of their throats."""
    k = Kit(); q = random.Random(4); H = 0.2135; n = 40; g = lambda c: fk.grey(c * 0.17)
    for i in range(3):
        u, v, y, r = q.uniform(-0.009, 0.009), q.uniform(-0.009, 0.009), i * H, 0.334; w = 0.8 + 0.1 * i; low = lambda c, d, o=0: (lambda j: g(c if (j + i + o) % 2 else d))
        prof = [(r - 0.15, y - 0.004, g(0.02)), (r - 0.045, y + 0.004, g(0.08)), (r - 0.008, y + 0.034, low(0.26 * w, 0.05)), (r, y + 0.09, low(0.34 * w, 0.07)), (r, y + 0.108, g(0.05)), (r, y + 0.126, low(0.34 * w, 0.07, 1)),
                (r - 0.008, y + 0.18, low(0.3 * w, 0.05, 1)), (r - 0.045, y + H - 0.004, g(0.2 * w)), (r - 0.15, y + H, g(0.03))]
        if i == 2: prof = prof[:-1] + [(r - 0.068, y + H + 0.004, g(0.42)), (r - 0.076, y + H + 0.0, g(0.16)), (r - 0.128, y + H + 0.003, g(0.3)), (r - 0.16, y + H - 0.02, g(0.12)), (r - 0.15, y + 0.05, g(0.01))]
        turned(k, u, v, prof, n, 'paint')
    k.y0 = 0.0
    return k


def bale(seed=1):
    """A bale of straw, 95 by 45 by 38 cm, bound with two strings that cut into it, straws standing out of its ends."""
    k = Kit(); q = random.Random(seed); L, W, H = 0.475, 0.225, 0.38; nu, r = 12, 0.035; S = 0xe2cf8e
    ring_ = [(-W, 0.03), (-W, 0.12), (-W, 0.25), (-W, H - 0.04), (-W + 0.05, H), (-0.07, H), (0.07, H), (W - 0.05, H), (W, H - 0.04), (W, 0.25), (W, 0.12), (W, 0.03), (W - 0.04, 0.0), (-W + 0.04, 0.0)]; m = len(ring_)
    us = [-L, -L + 0.03, -0.3, -0.235, -0.225, -0.215, -0.1, 0.1, 0.215, 0.225, 0.235, 0.3, L - 0.03, L]; P = []
    for i, u in enumerate(us):
        tight = 0.018 if abs(abs(u) - 0.225) < 0.002 else 0.0; end = 0.03 if i in (0, len(us) - 1) else 0.0
        P.append([(u + q.uniform(-0.008, 0.008), v * (1 - (tight + end) / W) + q.uniform(-0.007, 0.007), max(0.0, (y - H / 2) * (1 - (tight + end) / (H / 2)) + H / 2 + (q.uniform(-0.007, 0.007) if y > 0.01 else 0))) for v, y in ring_])
    for i in range(len(us) - 1):
        for j in range(m):
            a, b, c, d = P[i][j], P[i][(j + 1) % m], P[i + 1][(j + 1) % m], P[i + 1][j]; mid = ((ring_[j][0] + ring_[(j + 1) % m][0]) / 2, (ring_[j][1] + ring_[(j + 1) % m][1]) / 2 - H / 2)
            string = abs(abs((us[i] + us[i + 1]) / 2) - 0.225) < 0.006; t = 0.45 if string else q.uniform(0.97, 1.03) * (0.7 + 0.3 * min(1, max(a[2], b[2]) / H))
            k.face('paint' if string else 'straw', [a, b, c, d], dim(0x7d6fa8 if string else S, 1.0 if string else t), (0, mid[0], mid[1] * 1.2))
    for s, row in ((-1, P[0]), (1, P[-1])):                         # the cut ends: a fan of straw, lighter and darker by the handful
        c = (s * (L + 0.004), 0, H / 2)
        for j in range(m): k.face('straw', [c, row[j], row[(j + 1) % m]], dim(S, 0.8), (s, 0, 0))
    for i in range(26):                                              # loose straws, each one thin sheet
        s = q.choice((-1, 1)); a, b = q.uniform(-0.42, 0.42), q.uniform(0.05, 0.36); l = q.uniform(0.05, 0.11); w = 0.004
        if i % 2: p0, dr = (s * L * 0.99, a * 0.45, b), (s * l, q.uniform(-0.05, 0.05), q.uniform(-0.05, 0.03))
        else: p0, dr = (a, s * W * 0.99, b), (q.uniform(-0.07, 0.07), s * l * 0.5, q.uniform(-0.03, 0.05))
        p1 = tuple(x + y for x, y in zip(p0, dr)); k.face('sheet', [(p0[0], p0[1], p0[2] - w), (p1[0], p1[1], p1[2]), (p0[0], p0[1], p0[2] + w)], dim(S, q.uniform(0.9, 1.15)), (0, s, 0.3))
    return shaded(k, 0.4, 0.5)


def chip(k, u, v, r, col, q, flat=0.62):
    """A stone: two rings and a top, no two alike."""
    n = q.choice((5, 6)); t = q.uniform(0, 6.28); lo, hi = [], []
    for i in range(n):
        a = t + 6.2832 * i / n + q.uniform(-0.2, 0.2); s = r * q.uniform(0.82, 1.16); lo.append((u + s * math.cos(a), v + s * math.sin(a), -0.01)); hi.append((u + s * 0.86 * math.cos(a + 0.1), v + s * 0.86 * math.sin(a + 0.1), r * flat * q.uniform(0.55, 0.9)))
    top = (u + q.uniform(-0.2, 0.2) * r, v + q.uniform(-0.2, 0.2) * r, r * flat * 1.12)
    for i in range(n):
        j = (i + 1) % n; o = ((lo[i][0] + lo[j][0]) / 2 - u, (lo[i][1] + lo[j][1]) / 2 - v); l = math.hypot(*o) or 1; g = q.uniform(0.86, 1.1)
        k.face('paint', [lo[i], lo[j], hi[j], hi[i]], dim(col, 0.72 * g), (o[0] / l, o[1] / l, 0.35)); k.face('paint', [hi[i], hi[j], top], dim(col, g), (o[0] / l * 0.4, o[1] / l * 0.4, 1))


def stones(seed):
    """A handful of what the tyres throw out of a bend: stones of 2 to 7 cm and clods of earth, over a metre or so."""
    k = Kit(); q = random.Random(seed)
    for i in range(22):                                              # (every other one a clod of the track's own brown earth, flat and crumbled)
        a, d = q.uniform(0, 6.28), 0.8 * q.random() ** 0.7; big = i < 2; r = q.uniform(0.05, 0.08) if big else q.uniform(0.018, 0.042); earth = i % 2
        chip(k, d * math.cos(a), d * math.sin(a), r * (1.35 if earth else 1), q.choice((0xad9079, 0x9f846d, 0xb89c84)) if earth else q.choice((0xa99b8b, 0x9b8f84, 0xb5a795, 0xab9b87)), q, 0.36 if earth else 0.62)
    k.y0 = 0.0
    return k


def bolt(k, at, n, r=0.016, h=0.012, col=0xaeb4ba):
    """A bolt's head with its washer, standing out along n from `at`."""
    n = Vector(n).normalized(); a = n.orthogonal().normalized(); b = n.cross(a); p = Vector(at); f = lambda t, rr, hh: tuple(p + n * hh + (a * math.cos(t) + b * math.sin(t)) * rr); m = 6
    for i in range(m):
        s, e = 1.0472 * i, 1.0472 * (i + 1); o = tuple(a * math.cos((s + e) / 2) + b * math.sin((s + e) / 2)); k.face('paint', [f(s, r, 0), f(e, r, 0), f(e, r, h), f(s, r, h)], dim(col, 0.7), o)
    k.face('paint', [f(1.0472 * i, r, h) for i in range(m)], col, tuple(n))


def joint():
    """Where two lengths of the white bridge's slab meet, seen from beside it: u along the bridge, v out from the slab's side (0), the deck's top at y 0 and the slab 35 cm deep. A
    black gasket and two plates bolted across it, a drain's spout under them."""
    k = Kit(); D_ = 0.35
    k.box('paint', -0.012, 0.012, -0.01, 0.006, -D_ + 0.0, -0.02, 0x34333a, skip=''); k.box('paint', -0.012, 0.012, -1.3, 0.0, -D_ - 0.006, -D_ + 0.004, 0x34333a, skip='')
    for y0 in (-0.295, -0.15):
        k.box('paint', -0.15, 0.15, 0.0, 0.014, y0, y0 + 0.095, 0xc3c8cc, skip='')
        for u in (-0.115, -0.05, 0.05, 0.115): bolt(k, (u, 0.014, y0 + 0.0475), (0, 1, 0))
    k.box('paint', -0.17, 0.17, -0.42, -0.2, -D_ - 0.014, -D_, 0xaab0b6, skip='')
    for u in (-0.12, 0.12): bolt(k, (u, -0.31, -D_ - 0.014), (0, 0, -1))
    k.tube('paint', [(0.42, -0.12, -D_ + 0.02), (0.42, -0.12, -D_ - 0.12), (0.42, -0.05, -D_ - 0.2)], 0.03, 0x8f959c, 8)
    return k


def tray():
    """A metre of the cable tray under the slab: u along, y 0 the slab's underside. Two rods with a bar, the tray's pan and lips, four cables, a clip."""
    k = Kit(); Z = 0xb9bec3
    for v in (-0.17, 0.17): k.tube('paint', [(0, v, 0.0), (0, v, -0.22)], 0.007, 0x9aa0a6, 5); bolt(k, (0, v, -0.235), (0, 0, -1), 0.014, 0.012)
    k.box('paint', -0.022, 0.022, -0.2, 0.2, -0.235, -0.205, 0x9aa0a6, skip='')
    k.box('paint', -0.5, 0.5, -0.15, 0.15, -0.205, -0.199, Z, skip=''); [k.box('paint', -0.5, 0.5, s * 0.15 - 0.004, s * 0.15 + 0.004, -0.205, -0.145, Z, skip='') for s in (-1, 1)]
    for i in range(5): k.box('paint', -0.43 + 0.2 * i, -0.33 + 0.2 * i, -0.09, 0.09, -0.2065, -0.205, 0x54565c, skip='')
    for v, r, c in ((-0.1, 0.017, 0x2c2d33), (-0.055, 0.014, 0x2c2d33), (-0.01, 0.02, 0x3f3b55), (0.075, 0.012, 0x7d5a86)): k.tube('paint', [(-0.5, v, -0.199 + r), (0.0, v + 0.006, -0.199 + r), (0.5, v, -0.199 + r)], r, c, 6)
    k.box('paint', 0.24, 0.27, -0.13, 0.1, -0.165, -0.158, 0xe9e6ee, skip='')
    return k


def anchor():
    """A pylon's foot: a pad of grout, a steel plate, its bolts; u along the bridge, v across, the ground at y 0."""
    k = Kit(); hull(k, [(-0.5, -0.36), (0.5, -0.36), (0.5, 0.36), (-0.5, 0.36)], -0.35, 0.05, 0xb2ada6, 0.04, 'paint'); hull(k, [(-0.36, -0.25), (0.36, -0.25), (0.36, 0.25), (-0.36, 0.25)], 0.05, 0.078, 0xc3c8cc, 0.006, 'paint')
    for u in (-0.3, 0.3):
        for v in (-0.19, 0.0, 0.19): bolt(k, (u, v, 0.078), (0, 0, 1), 0.024, 0.024); k.tube('paint', [(u, v, 0.1), (u, v, 0.135)], 0.011, 0xc9ced2, 5)
    return shaded(k, 0.5, 0.6)


SMALL = 8


def small(k):
    """A thing of millimetres: written SMALL times its size (the file's step is 5 mm), its copies laid at an eighth (SMALL in trackblend.js)."""
    for f in k.f: f.p = [tuple(a * SMALL for a in q) for q in f.p]
    return k


def things(): return dict(pile=pile(), bale=bale(), **{f'stones{i + 1}': small(stones(n)) for i, n in enumerate((3, 8, 15))}, joint=small(joint()), tray=small(tray()), anchor=small(anchor()))


def main():
    want = ARGS or ['pit', 'paddock', 'things']
    old = json.load(open(PLAN)) if os.path.exists(PLAN) else {}
    if 'paddock' in want:
        K = paddock(); K['stand'] = stand(); write('paddock', K)
        old = dict(old, origin=[OX, OY, OZ], solids=OUTP['solids'], flags=OUTP['flags'], smoke=OUTP['smoke'])
    if 'pit' in want: write('pit', dict(pit=pit(), hut=hut(), kart=gantry(7.36, 74.87, 0.526, 5.39, 6.366, -1), sm=gantry(-14.922, -32.514, 1.514, 4.5, 6.019)))
    if 'things' in want: write('things', things())
    with open(PLAN, 'w') as fh: fh.write('{\n' + ',\n'.join(f' {json.dumps(n)}: {json.dumps(v, separators=(",", ":"))}' for n, v in sorted(old.items())) + '\n}\n')


if __name__ == '__main__': main()
