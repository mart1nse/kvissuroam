"""What is parked about Tapa's army base, made in Blender (Martin, 23 Dec 2026: "adding some blendered vehicles etc"): a
covered truck, the same truck with an open bed, an off-roader, a wheeled and a tracked armoured carrier, a trailer, a
container, a stack of crates, a camouflage net on poles.

    /path/to/python-with-bpy tools/tapa/blender/army.py [only=truck,offroader]     (writes public/data/tln/bake/army.bin; half a minute)

Kinds of things, never a real one: no make, no number, no badge or unit's sign, and where they stand is the game's own choice
(what the air photo shows parked there is not copied). A model's foot is at 0 0 0, its front to +v; each has a simple form
beside it for far off (`<name>-far`). Read by src/world/tln/bake.js (bakedCopies).
"""
import math
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tln', 'blender'))
import bpy                                    # (before bmesh: it brings it)
import bmesh
from parts import PAINT, Kit, dim, mixed, write

GREEN, DARK, TARP, RUBBER, STEEL, GLASS = 0x5a6247, 0x3a3f36, 0x6d6c50, 0x26272a, 0x8b9096, 0x39434a
DUST, LAMP, RED, WOOD = 0x8f8470, 0xe9e2cc, 0x9c3a34, 0x9a7f5c


def worn(col, high=1.1, much=0.5):
    """Paint with road dust on its lower part and a soft unevenness."""
    def f(u, v, y):
        d = max(0.0, 1 - y / high) * much + 0.05 * math.sin(u * 3.7 + v * 2.3 + y * 5.1)
        return dim(mixed(col, DUST, min(1, max(0, d))), 1 + 0.035 * math.sin(v * 5.3 - y * 3.1 + u * 7))
    return f


def block(k, prof, w, col, tuck=None, r=0.03, part='paint', at=0.0):
    """A body: its side's outline [(v, y)...] drawn across `w`, each point drawn in by its `tuck`, the edges eased by r."""
    n = len(prof); tuck = tuck or [0] * n
    bm = bmesh.new()
    L = [bm.verts.new((-w / 2 + t + at, -v, y)) for (v, y), t in zip(prof, tuck)]; R = [bm.verts.new((w / 2 - t + at, -v, y)) for (v, y), t in zip(prof, tuck)]
    for i in range(n):
        j = (i + 1) % n; bm.faces.new((L[i], L[j], R[j], R[i]))
    bm.faces.new(L); bm.faces.new(R[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    # (sides that are not flat, a cab drawn in at its roof: cut in flat triangles)
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 4])
    bmesh.ops.join_triangles(bm, faces=bm.faces, angle_face_threshold=0.02, angle_shape_threshold=3.1)
    me = bpy.data.meshes.new('b'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = r > 0
    ob = bpy.data.objects.new('b', me); bpy.context.scene.collection.objects.link(ob)
    if r:
        m = ob.modifiers.new('b', 'BEVEL'); m.width = r; m.segments = 1; m.harden_normals = True; m.limit_method = 'ANGLE'; m.angle_limit = 0.35
    k.mesh(part, ob, col)


def disc(k, part, u, v, y, r, col, s, n=14):
    ring = [(u, v + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n)]
    for i in range(1, n - 1, 2): k.face(part, [ring[0], ring[i], ring[i + 1]] + ([ring[i + 2]] if i + 2 < n else []), col, (s, 0, 0))


def roll(k, u0, u1, v, y, prof, col, n=14, part='paint'):
    """A round thing lying across: prof [(how far along u 0..1, radius)...]."""
    for i in range(len(prof) - 1):
        (a, r0), (b, r1) = prof[i], prof[i + 1]; ua, ub = u0 + (u1 - u0) * a, u0 + (u1 - u0) * b
        for j in range(n):
            q = [2 * math.pi * (j + e) / n for e in (0, 1)]
            pts = [(ua, v + r0 * math.cos(q[0]), y + r0 * math.sin(q[0])), (ua, v + r0 * math.cos(q[1]), y + r0 * math.sin(q[1])), (ub, v + r1 * math.cos(q[1]), y + r1 * math.sin(q[1])), (ub, v + r1 * math.cos(q[0]), y + r1 * math.sin(q[0]))]
            along = (r0 - r1) * (1 if u1 > u0 else -1); wide = abs(ub - ua); l = math.hypot(along, wide) or 1
            nor = [(along / l, wide / l * math.cos(t), wide / l * math.sin(t)) for t in (q[0], q[1], q[1], q[0])]
            c = [k_soft(col)] * 4
            k._smooth(part, pts, nor, c)


def k_soft(col):
    from parts import soft
    return soft(col)


def wheel(k, s, u, v, r, w, rim=GREEN, n=14):
    """A coarse tyre with a dished steel rim: its outer face at u (s its side), standing on the ground."""
    a, b = u, u - s * w
    roll(k, a, b, v, r, [(0.0, r * 0.62), (0.03, r * 0.86), (0.16, r), (0.84, r), (0.97, r * 0.86), (1.0, r * 0.6)], RUBBER, n)
    # the lugs across the tread, one in two
    for i in range(n):
        q = 2 * math.pi * (i + 0.5) / n; c, sn = math.cos(q), math.sin(q); t = 0.11 * r
        if r * (1 + sn) < 0.05: continue
        P = lambda uu, rr, e: (uu, v + rr * c - e * sn, r + rr * sn + e * c)
        for x0, x1 in ((0.12, 0.46), (0.54, 0.88)):
            ua, ub = a + (b - a) * x0, a + (b - a) * x1
            k.face('paint', [P(ua, r * 1.03, -t), P(ub, r * 1.03, -t), P(ub, r * 1.03, t), P(ua, r * 1.03, t)], dim(RUBBER, 1.18), (0, c, sn))
    disc(k, 'paint', u - s * w * 0.12, v, r, r * 0.63, dim(rim, 0.85), s, n)
    roll(k, u - s * w * 0.12, u + s * 0.012, v, r, [(0, r * 0.3), (0.6, r * 0.26), (1, r * 0.2)], dim(rim, 1.05), 8); disc(k, 'paint', u + s * 0.012, v, r, r * 0.2, dim(rim, 0.7), s, 8)


def lamps(k, w, vf, vb, yf, yb):
    for s in (-1, 1):
        k.box('paint', s * (w / 2 - 0.34), s * (w / 2 - 0.12), vf, vf + 0.03, yf - 0.1, yf + 0.1, DARK, skip='n'); k.box('paint', s * (w / 2 - 0.31), s * (w / 2 - 0.15), vf + 0.03, vf + 0.04, yf - 0.075, yf + 0.075, LAMP, skip='nb')
        k.box('paint', s * (w / 2 - 0.36), s * (w / 2 - 0.06), vb - 0.04, vb, yb - 0.06, yb + 0.06, RED, skip='s')


def cab(k, w=2.46):
    """A square cab over the engine, 2 m long: from v 1.75 to 3.75, its roof 2.75 m up."""
    P = worn(GREEN, 1.7, 0.45)
    block(k, [(3.62, 0.78), (3.72, 1.0), (3.7, 1.72), (3.48, 2.62), (3.3, 2.74), (1.95, 2.76), (1.86, 2.68), (1.86, 1.0), (1.95, 0.95), (2.42, 0.95), (2.5, 1.28), (3.18, 1.28), (3.3, 0.95), (3.36, 0.78)], w, P, [0.02, 0.0, 0.0, 0.1, 0.16, 0.16, 0.1, 0.0, 0, 0, 0, 0, 0, 0.0], 0.035)
    # the windscreen in two panes, the side windows, the door's line and handle, a hatch in the roof
    for s in (-1, 1):
        lean = lambda y: 3.7 - (y - 1.72) * 0.2444 + 0.006
        k.face('glass', [(s * 0.05, lean(1.8), 1.8), (s * 1.1, lean(1.8), 1.8), (s * 1.04, lean(2.5), 2.5), (s * 0.05, lean(2.5), 2.5)], GLASS, (0, 1, 0.24))
        x = lambda y: s * (w / 2 + 0.007 - max(0, y - 1.72) * 0.111)
        k.face('glass', [(x(1.78), 3.42, 1.78), (x(1.78), 2.42, 1.78), (x(2.46), 2.42, 2.46), (x(2.46), 3.26, 2.46)], GLASS, (s, 0, 0.1))
        for v in (3.5, 2.34): k.face('paint', [(x(1.3), v - 0.008, 1.3), (x(1.3), v + 0.008, 1.3), (x(1.75), v + 0.008, 1.75), (x(1.75), v - 0.008, 1.75)], DARK, (s, 0, 0))
        k.box('paint', s * (w / 2), s * (w / 2 + 0.03), 2.44, 2.58, 1.5, 1.54, DARK, skip='')
        k.box('paint', s * (w / 2 - 0.3), s * (w / 2 + 0.02), 2.3, 2.42, 0.52, 0.56, DARK, skip='')                                     # the step
        k.bar('paint', (s * (w / 2 - 0.05), 3.5, 2.5), (s * (w / 2 + 0.24), 3.66, 2.45), 0.025, 0.025, DARK); k.box('paint', s * (w / 2 + 0.16), s * (w / 2 + 0.34), 3.64, 3.7, 1.92, 2.42, DARK, skip='')   # the mirror
    k.box('paint', -0.78, 0.78, 3.7, 3.74, 1.06, 1.48, DARK, skip='n')
    for i in range(6): k.box('paint', -0.74, 0.74, 3.74, 3.752, 1.1 + 0.063 * i, 1.13 + 0.063 * i, dim(GREEN, 0.8), skip='nb')
    k.lathe('paint', -0.45, 2.7, [(0.34, 2.75), (0.34, 2.79), (0.3, 2.81)], dim(GREEN, 0.92), 12)
    block(k, [(3.66, 0.5), (3.9, 0.52), (3.92, 0.92), (3.66, 0.95)], w, worn(dim(GREEN, 0.8), 1.7, 0.5), None, 0.03)                                       # the bumper
    for s in (-1, 1): k.bar('paint', (s * 0.55, 3.92, 0.66), (s * 0.55, 4.02, 0.66), 0.05, 0.09, STEEL)


def chassis(k, axles, back, r=0.62, w=2.46):
    for s in (-1, 1): k.box('paint', s * 0.36, s * 0.46, back + 0.1, 3.5, 0.8, 1.04, DARK, skip='')
    for v in axles:
        k.tube('paint', [(-0.9, v, r), (0.9, v, r)], 0.09, DARK, 6); k.lathe('paint', 0, v, [(0.02, r - 0.2), (0.17, r - 0.1), (0.17, r + 0.1), (0.02, r + 0.2)], DARK, 8)
        for s in (-1, 1): wheel(k, s, s * (w / 2 - 0.01), v, r, 0.4)
    # a fuel tank on one side, tool boxes on the other, the mud flaps
    roll(k, 0.52, 1.14, 1.2, 0.82, [(0, 0.02), (0.0, 0.29), (1, 0.29), (1, 0.02)], dim(GREEN, 0.9), 12); k.box('paint', -1.16, -0.5, 0.82, 1.62, 0.55, 1.0, worn(dim(GREEN, 0.9), 1.4), skip='')
    for s in (-1, 1): k.box('paint', s * 0.82, s * 1.22, back + 0.16, back + 0.18, 0.3, 0.92, RUBBER, skip='')


def spare(k):
    """The spare wheel standing behind the cab, the exhaust up beside it."""
    roll(k, -0.2, 0.2, 1.52, 1.72, [(0, 0.36), (0.04, 0.53), (0.18, 0.61), (0.82, 0.61), (0.96, 0.53), (1, 0.36)], RUBBER, 14)
    for s in (-1, 1): disc(k, 'paint', s * 0.17, 1.52, 1.72, 0.38, dim(GREEN, 0.85), s, 12)
    k.tube('paint', [(-0.95, 1.6, 1.0), (-0.95, 1.6, 2.7), (-0.95, 1.52, 2.86)], 0.055, STEEL, 7); k.tube('paint', [(-0.95, 1.6, 1.4), (-0.95, 1.6, 2.2)], 0.1, dim(STEEL, 0.75), 8)


def bed(k, v0, v1, w=2.48, y=1.18, h=0.52):
    """A truck's bed: its floor of planks on bearers, drop sides with their ribs and catches."""
    k.box('paint', -w / 2, w / 2, v0, v1, y - 0.12, y, worn(DARK, 1.6, 0.3), skip='')
    n = 9
    for i in range(n): a = -w / 2 + 0.06 + (w - 0.12) * i / n; k.face('paint', [(a + 0.008, v0 + 0.05, y + 0.012), (a + (w - 0.12) / n - 0.008, v0 + 0.05, y + 0.012), (a + (w - 0.12) / n - 0.008, v1 - 0.05, y + 0.012), (a + 0.008, v1 - 0.05, y + 0.012)], dim(WOOD, 0.72 + 0.12 * ((i * 7) % 3)), (0, 0, 1))
    P = worn(GREEN, 2.4, 0.4)
    for s in (-1, 1):
        k.box('paint', s * (w / 2 - 0.045), s * w / 2, v0, v1, y, y + h, P, skip='')
        m = max(3, round((v1 - v0) / 0.78))
        for i in range(m + 1): v = v0 + 0.05 + (v1 - v0 - 0.1) * i / m; k.box('paint', s * w / 2, s * (w / 2 + 0.035), v - 0.04, v + 0.04, y - 0.04, y + h + 0.01, dim(GREEN, 0.94), skip='')
        k.box('paint', s * w / 2, s * (w / 2 + 0.02), v0, v1, y + h - 0.07, y + h, dim(GREEN, 1.04), skip='')
    for v in (v0, v1 - 0.045): k.box('paint', -w / 2 + 0.045, w / 2 - 0.045, v, v + 0.045, y, y + h, P, skip='')
    for u in (-0.7, 0, 0.7): k.box('paint', u - 0.04, u + 0.04, v0 - 0.03, v0, y - 0.04, y + h, dim(GREEN, 0.94), skip='')


def tilt(k, v0, v1, w, y0, top, bows=6, col=TARP):
    """A tarpaulin over its bows: the roof rounded across, sinking a little between the bows, its foot lashed down."""
    prof = [(-1.0, 0.0), (-1.0, 0.42), (-0.99, 0.84), (-0.93, 0.95), (-0.72, 0.985), (0.0, 1.0), (0.72, 0.985), (0.93, 0.95), (0.99, 0.84), (1.0, 0.42), (1.0, 0.0)]
    rows = bows * 2 + 1; V = [v0 + (v1 - v0) * i / (rows - 1) for i in range(rows)]; ring = []
    for i, v in enumerate(V):
        d = 0.035 if i % 2 else 0.0
        ring.append([(u * (w / 2 - d * (0.6 if abs(u) > 0.9 else 0)), v, y0 + (top - y0) * f - (d if f > 0.9 else 0)) for u, f in prof])
    c = lambda u, v, y: dim(mixed(col, DUST, 0.18 * max(0, 1 - (y - y0) / 0.6)), 1 + 0.05 * math.sin(v * 8.1 + y * 4) + 0.03 * math.sin(u * 5))
    m = len(prof)
    cy = y0 + (top - y0) * 0.45
    nor = lambda p: (p[0] / (w / 2), 0, (p[2] - cy) / (top - cy) * 0.9 if p[2] > cy + 0.3 else 0.12)
    for i in range(rows - 1):
        for j in range(m - 1):
            q = [ring[i][j], ring[i][j + 1], ring[i + 1][j + 1], ring[i + 1][j]]
            slope = 0.12 if i % 2 else -0.12
            k._smooth('paint', q, [(a, slope, b) for a, _, b in map(nor, q)], [k_soft(c(*p)) for p in q])
    # its ends: the front a sheet, the back a flap with its seam and a dark window
    for v, s in ((v0, -1), (v1, 1)):
        for j in range(1, m - 2): e = ring[0 if s < 0 else -1]; k.face('paint', [e[0], e[j], e[j + 1]], c, (0, s, 0))
        k.face('paint', [ring[0 if s < 0 else -1][0], ring[0 if s < 0 else -1][m - 2], ring[0 if s < 0 else -1][m - 1]], c, (0, s, 0))
    k.face('paint', [(-0.42, v0 - 0.008, y0 + 1.0), (0.42, v0 - 0.008, y0 + 1.0), (0.42, v0 - 0.008, y0 + 1.32), (-0.42, v0 - 0.008, y0 + 1.32)], dim(DARK, 0.8), (0, -1, 0))
    for s in (-1, 1):
        k.box('paint', s * 0.86 - 0.02, s * 0.86 + 0.02, v0 - 0.02, v0, y0, top - 0.2, dim(col, 0.8), skip='s')
        k.box('paint', s * (w / 2), s * (w / 2 + 0.012), v0, v1, y0 + 0.1, y0 + 0.125, dim(col, 0.62), skip='')


def truck_base():
    k = Kit(seed=2); chassis(k, (2.86, -1.35, -2.7), -3.75); cab(k); spare(k); lamps(k, 2.4, 3.91, -3.76, 0.74, 0.98)
    return k


def truck():
    k = truck_base(); bed(k, -3.75, 1.12); tilt(k, -3.72, 1.1, 2.56, 1.6, 3.12)
    return k.shade(1.3, 30, 0.85, ground=0.0)


def flat():
    """The open bed, with a few crates under a folded sheet."""
    k = truck_base(); bed(k, -3.75, 1.12)
    crate(k, -0.55, 0.35, 1.2, 1.0, 0.8, 0.62); crate(k, 0.58, 0.3, 1.2, 0.9, 0.95, 0.5); crate(k, -0.45, -0.75, 1.2, 1.2, 0.8, 0.45)
    block(k, [(-1.6, 1.2), (-1.62, 1.42), (-2.0, 1.5), (-2.5, 1.44), (-2.56, 1.2)], 1.7, TARP, [0.02, 0.05, 0.08, 0.06, 0.02], 0.05)
    return k.shade(1.3, 30, 0.85, ground=0.0)


def crate(k, u, v, y, a, b, h, col=0x747a58):
    """A box of boards with its battens and rope handles."""
    k.box('paint', u - a / 2, u + a / 2, v - b / 2, v + b / 2, y, y + h, lambda x, z, t: dim(col, 0.94 + 0.08 * math.sin(x * 9 + z * 7 + t * 5)), skip='b')
    for s in (-1, 1):
        for x in (u - a / 2 + 0.08, u + a / 2 - 0.08): k.box('paint', x - 0.04, x + 0.04, v + s * b / 2, v + s * (b / 2 + 0.02), y, y + h, dim(col, 0.82), skip='b')
        k.box('paint', u - a / 2 + 0.02, u + a / 2 - 0.02, v + s * (b / 2 - 0.09), v + s * (b / 2 - 0.02), y + h, y + h + 0.02, dim(col, 0.86), skip='b')
        k.box('paint', u + s * a / 2, u + s * (a / 2 + 0.03), v - 0.12, v + 0.12, y + h * 0.55, y + h * 0.65, 0xb9a77e, skip='')


def offroader():
    """A square off-roader, 4.4 m, its canvas top, the spare wheel on its back door."""
    k = Kit(seed=5); w = 1.72; P = worn(GREEN, 1.3, 0.5)
    arch = lambda v: [(v + 0.52, 0.62), (v + 0.44, 0.94), (v + 0.26, 1.04), (v - 0.26, 1.04), (v - 0.44, 0.94), (v - 0.52, 0.62)]
    block(k, [(2.05, 0.62), (2.08, 0.78), (2.06, 1.1), (1.98, 1.2), (0.86, 1.28), (0.8, 1.24), (-2.04, 1.2), (-2.1, 1.14), (-2.1, 0.66)] + [(v, y) for v, y in reversed([(1.95 - 0.0, 0.62)] + arch(1.3)[0:0])] + arch(-1.24)[::-1] + arch(1.3)[::-1], w, P, None, 0.03)
    # the arches' black lips, the bonnet's middle, the wings' tops
    block(k, [(2.0, 1.16), (1.97, 1.28), (0.92, 1.35), (0.86, 1.24)], 1.06, dim(GREEN, 1.03), [0, 0.03, 0.03, 0], 0.03)
    for s in (-1, 1):
        for v in (1.3, -1.24):
            A = arch(v)
            for (v0, y0), (v1, y1) in zip(A[:-1], A[1:]): k.bar('paint', (s * (w / 2 + 0.03), v0, y0 + 0.02), (s * (w / 2 + 0.03), v1, y1 + 0.02), 0.09, 0.05, RUBBER)
            wheel(k, s, s * (w / 2 + 0.05), v, 0.4, 0.26)
        k.box('paint', s * (w / 2 - 0.05), s * (w / 2 + 0.06), -0.6, 0.66, 0.5, 0.58, DARK, skip='')
        for v in (0.72, -0.28): k.face('paint', [(s * (w / 2 + 0.004), v - 0.007, 0.68), (s * (w / 2 + 0.004), v + 0.007, 0.68), (s * (w / 2 + 0.004), v + 0.007, 1.2), (s * (w / 2 + 0.004), v - 0.007, 1.2)], DARK, (s, 0, 0))
        k.box('paint', s * w / 2, s * (w / 2 + 0.025), -0.2, -0.06, 1.05, 1.085, DARK, skip='')
        k.bar('paint', (s * 0.82, 0.72, 1.4), (s * 1.02, 0.78, 1.42), 0.02, 0.02, DARK); k.box('paint', s * 0.95, s * 1.1, 0.76, 0.8, 1.32, 1.52, DARK, skip='')
    # the windscreen in its frame, the canvas with its windows
    for s in (-1, 1): k.bar('paint', (s * 0.78, 0.8, 1.24), (s * 0.74, 0.56, 1.86), 0.06, 0.06, GREEN)
    k.bar('paint', (-0.76, 0.555, 1.86), (0.76, 0.555, 1.86), 0.06, 0.06, GREEN); k.bar('paint', (0, 0.79, 1.27), (0, 0.565, 1.84), 0.04, 0.04, GREEN)
    k.face('glass', [(-0.75, 0.8, 1.27), (0.75, 0.8, 1.27), (0.71, 0.58, 1.84), (-0.71, 0.58, 1.84)], GLASS, (0, 1, 0.4))
    block(k, [(0.58, 1.86), (0.5, 1.92), (-0.6, 1.95), (-1.95, 1.9), (-2.04, 1.82), (-2.08, 1.2), (0.76, 1.2)], w - 0.06, lambda u, v, y: dim(TARP, 0.97 + 0.05 * math.sin(v * 7 + y * 6)), [0.1, 0.16, 0.16, 0.14, 0.1, 0.0, 0.0], 0.04)
    for s in (-1, 1):
        x = lambda y: s * (w / 2 - 0.03 + 0.006 - (y - 1.2) * 0.152)
        for a, b, m in ((0.56, -0.24, 'glass'), (-0.42, -1.02, 'glass'), (-1.18, -1.86, 'glass')): k.face(m, [(x(1.32), a if a < 0.5 else 0.66, 1.32), (x(1.32), b, 1.32), (x(1.76), b, 1.76), (x(1.76), a if a < 0.5 else 0.5, 1.76)], dim(GLASS, 0.9), (s, 0, 0.1))
    k.face('glass', [(-0.5, -2.082, 1.36), (0.5, -2.082, 1.36), (0.47, -2.062, 1.72), (-0.47, -2.062, 1.72)], dim(GLASS, 0.9), (0, -1, 0.05))
    # nose: the grille's slots, lamps, bumper with its hooks; the spare wheel behind
    for i in range(7): k.box('paint', -0.42 + 0.14 * i - 0.035, -0.42 + 0.14 * i + 0.035, 2.07, 2.085, 0.84, 1.1, DARK, skip='n')
    for s in (-1, 1):
        k.face('paint', [(s * 0.66 + 0.1 * math.cos(q * math.pi / 2), 2.092, 0.97 + 0.1 * math.sin(q * math.pi / 2)) for q in (0.5, 1.5, 2.5, 3.5)], LAMP, (0, 1, 0)); k.box('paint', s * 0.56, s * 0.76, 2.06, 2.088, 0.87, 1.07, DARK, skip='n')
        k.box('paint', s * 0.7, s * 0.82, -2.13, -2.1, 0.86, 1.04, RED, skip='s'); k.bar('paint', (s * 0.4, 2.2, 0.62), (s * 0.4, 2.28, 0.62), 0.04, 0.07, STEEL)
    block(k, [(2.08, 0.52), (2.22, 0.54), (2.22, 0.7), (2.08, 0.72)], 1.74, dim(DARK, 1.1), None, 0.02); block(k, [(-2.1, 0.5), (-2.2, 0.52), (-2.2, 0.66), (-2.1, 0.68)], 1.66, dim(DARK, 1.1), None, 0.02)
    n = 14
    for (r0, v0), (r1, v1) in (((0.02, -2.27), (0.22, -2.29)), ((0.22, -2.29), (0.24, -2.33)), ((0.24, -2.33), (0.35, -2.34)), ((0.35, -2.34), (0.39, -2.29)), ((0.39, -2.29), (0.39, -2.15)), ((0.39, -2.15), (0.3, -2.11))):
        for i in range(n):
            q = [2 * math.pi * (i + e) / n for e in (0, 1)]; P2 = lambda r, v, t: (0.18 + r * math.cos(t), v, 1.0 + r * math.sin(t)); l = math.hypot(r1 - r0, v1 - v0)
            nv, nr = -abs(r1 - r0) / l * (1 if v0 < -2.12 and r1 > r0 or v0 == -2.27 else -1), abs(v1 - v0) / l
            k._smooth('paint', [P2(r0, v0, q[0]), P2(r0, v0, q[1]), P2(r1, v1, q[1]), P2(r1, v1, q[0])], [(nr * math.cos(t), nv, nr * math.sin(t)) for t in (q[0], q[1], q[1], q[0])], [k_soft(dim(GREEN, 0.9) if r1 < 0.23 else RUBBER)] * 4)
    k.tube('paint', [(-0.7, -1.9, 1.94), (-0.71, -1.98, 3.3)], 0.008, DARK, 4)                                                              # the aerial
    return k.shade(1.0, 30, 0.85, ground=0.0)


def carrier():
    """A wheeled armoured carrier, eight wheels, 7.4 m: a boat's bow, sides that lean in, hatches, a small mast with a camera."""
    k = Kit(seed=7); P = worn(GREEN, 1.5, 0.55); w = 2.74
    block(k, [(3.35, 0.72), (3.74, 1.18), (2.35, 1.82), (1.9, 1.98), (-3.5, 2.02), (-3.62, 1.94), (-3.66, 0.8), (-3.4, 0.62), (2.9, 0.58)], w, P, [0.42, 0.24, 0.3, 0.34, 0.34, 0.32, 0.36, 0.5, 0.5], 0.03)
    block(k, [(3.5, 1.08), (3.62, 1.24), (2.4, 1.44), (-3.5, 1.44), (-3.6, 1.24), (-3.52, 1.06)], w, P, [0.18, 0.16, 0.0, 0.0, 0.02, 0.02], 0.03)      # the sponsons over the wheels
    for s in (-1, 1):
        for v in (2.35, 1.0, -0.62, -2.0): wheel(k, s, s * (w / 2 - 0.02), v, 0.56, 0.36, dim(GREEN, 0.9)); k.tube('paint', [(0, v, 0.6), (s * 1.0, v, 0.56)], 0.08, DARK, 5)
        k.box('paint', s * (w / 2 - 0.02), s * (w / 2 + 0.05), -3.3, -1.3, 1.48, 1.78, worn(dim(GREEN, 0.93), 1.6, 0.3), skip='')                      # stowage boxes
        for v in (-0.9, -0.1, 0.7): k.box('paint', s * 1.09, s * 1.13, v - 0.02, v + 0.02, 1.46, 1.9, dim(GREEN, 0.86), skip='')
        for i in range(3): k.box('paint', s * 1.14, s * 1.2, -0.8 + 0.55 * i, -0.4 + 0.55 * i, 1.52, 1.74, dim(TARP, 0.95), skip='')              # rolled kit along the side
        k.box('paint', s * 0.62, s * 0.84, 3.36, 3.44, 1.3, 1.44, DARK, skip=''); k.box('paint', s * 0.65, s * 0.81, 3.44, 3.45, 1.32, 1.42, LAMP, skip='n')
        k.box('paint', s * 0.92, s * 1.06, -3.68, -3.64, 1.5, 1.66, RED, skip='s')
    hatches(k, [(-0.55, 1.5, 0.34), (0.5, 1.45, 0.34), (-0.5, -2.3, 0.42), (0.5, -2.3, 0.42)], 2.02)
    for u in (-0.75, -0.55, -0.35): k.box('glass', u - 0.08, u + 0.08, 1.84, 1.92, 2.02, 2.12, GLASS, skip='b')
    k.box('paint', -0.6, 0.6, -3.7, -3.64, 0.86, 1.86, dim(GREEN, 0.95), skip='s'); k.box('paint', -0.56, -0.48, -3.74, -3.7, 1.3, 1.36, DARK, skip='')      # the rear door
    k.lathe('paint', 0.1, -0.35, [(0.5, 2.0), (0.5, 2.1), (0.4, 2.14)], dim(GREEN, 0.95), 14)
    block(k, [(0.08, 2.14), (0.1, 2.46), (-0.1, 2.56), (-0.7, 2.52), (-0.78, 2.14)], 0.62, P, [0.04, 0.08, 0.12, 0.1, 0.04], 0.03, at=0.1)
    k.tube('paint', [(0.1, 0.05, 2.36), (0.1, 1.0, 2.36)], 0.03, DARK, 6); k.box('paint', 0.42, 0.6, -0.5, -0.1, 2.3, 2.54, dim(GREEN, 0.85), skip=''); k.box('glass', 0.45, 0.57, -0.1, -0.09, 2.36, 2.5, GLASS, skip='n')
    for u in (-0.9, 0.95): k.tube('paint', [(u, -3.2, 2.0), (u * 1.03, -3.5, 4.2)], 0.012, DARK, 4)
    return k.shade(1.2, 30, 0.85, ground=0.0)


def hatches(k, at, y):
    for u, v, r in at:
        k.lathe('paint', u, v, [(r, y - 0.02), (r, y + 0.05), (r * 0.9, y + 0.075)], dim(GREEN, 0.96), 12); k.box('paint', u - 0.05, u + 0.05, v - r - 0.08, v - r + 0.04, y, y + 0.07, DARK, skip='b')


def tracked():
    """A tracked carrier, 6.4 m: its tracks round six road wheels, skirts over them, a low turret with a thin gun."""
    k = Kit(seed=8); P = worn(GREEN, 1.5, 0.6); w = 3.0
    block(k, [(3.0, 0.62), (3.32, 1.02), (1.7, 1.76), (-2.95, 1.8), (-3.08, 1.7), (-3.1, 0.72), (-2.8, 0.52), (2.5, 0.5)], 1.9, P, None, 0.03)
    block(k, [(3.1, 1.06), (3.16, 1.12), (1.72, 1.77), (-2.95, 1.81), (-3.06, 1.7), (-3.08, 1.1)], w, P, [0.06, 0.06, 0.18, 0.18, 0.12, 0.0], 0.03)
    loop = [(2.98, 0.78), (2.82, 1.0), (-2.7, 1.02), (-2.98, 0.86), (-2.96, 0.56), (-2.3, 0.02), (2.12, 0.02), (2.9, 0.52)]
    for s in (-1, 1):
        u0, u1 = s * (w / 2 - 0.42), s * (w / 2 - 0.02)
        L = [(a, b) for a, b in loop]
        for (v0, y0), (v1, y1) in zip(L, L[1:] + L[:1]):
            m = max(1, round(math.hypot(v1 - v0, y1 - y0) / 0.32)); nx, ny = y0 - y1, v1 - v0; l = math.hypot(nx, ny); nx, ny = nx / l, ny / l
            if nx * ((v0 + v1) / 2) + ny * ((y0 + y1) / 2 - 0.55) < 0: nx, ny = -nx, -ny
            for i in range(m):
                a, b = i / m, (i + 1) / m; q0, q1 = (v0 + (v1 - v0) * a, y0 + (y1 - y0) * a), (v0 + (v1 - v0) * b, y0 + (y1 - y0) * b); c = mixed(RUBBER, DUST, 0.18 + 0.12 * (i % 2))
                k.face('paint', [(u0, *q0), (u1, *q0), (u1, *q1), (u0, *q1)], c, (0, nx, ny)); g0, g1 = (q0[0] + (q1[0] - q0[0]) * 0.3 + nx * 0.03, q0[1] + (q1[1] - q0[1]) * 0.3 + ny * 0.03), (q0[0] + (q1[0] - q0[0]) * 0.7 + nx * 0.03, q0[1] + (q1[1] - q0[1]) * 0.7 + ny * 0.03)
                if q0[1] + q1[1] > 0.12: k.face('paint', [(u0, *g0), (u1, *g0), (u1, *g1), (u0, *g1)], dim(RUBBER, 1.3), (0, nx, ny))
                for u, e in ((u0, -s), (u1, s)): k.face('paint', [(u, *q0), (u, *q1), (u, q1[0] - nx * 0.09, q1[1] - ny * 0.09), (u, q0[0] - nx * 0.09, q0[1] - ny * 0.09)], dim(RUBBER, 1.1), (e, 0, 0))
        for v, r, y in [(2.12 - 0.88 * i, 0.31, 0.42) for i in range(6)] + [(2.62, 0.24, 0.74), (-2.68, 0.25, 0.76)]:
            roll(k, u1 - s * 0.03, u0 + s * 0.03, v, y, [(0, r * 0.72), (0, r), (1, r), (1, r * 0.7)], RUBBER, 12); disc(k, 'paint', u1 - s * 0.03, v, y, r * 0.78, worn(dim(GREEN, 0.9), 0.9, 0.5), s, 12); roll(k, u1 - s * 0.03, u1, v, y, [(0, r * 0.3), (1, r * 0.24)], DARK, 8); disc(k, 'paint', u1, v, y, r * 0.24, DARK, s, 8)
        for i in range(5): a = 2.5 - 1.08 * i; k.box('paint', s * (w / 2 - 0.02), s * (w / 2 + 0.02), a - 1.06, a, 0.78, 1.3, worn(dim(GREEN, 0.97 + 0.03 * (i % 2)), 1.5, 0.6), skip='')
        k.box('paint', s * 0.98, s * 1.24, 2.62, 2.78, 1.34, 1.5, DARK, skip=''); k.box('paint', s * 1.01, s * 1.21, 2.78, 2.79, 1.37, 1.47, LAMP, skip='n'); k.box('paint', s * 1.2, s * 1.36, -3.1, -3.06, 1.36, 1.5, RED, skip='s')
    hatches(k, [(-0.62, 1.2, 0.33), (-0.5, -2.2, 0.4), (0.5, -2.2, 0.4)], 1.8)
    k.lathe('paint', 0.05, -0.35, [(1.02, 1.78), (1.02, 1.86)], DARK, 18)
    block(k, [(0.78, 1.88), (0.86, 2.1), (0.4, 2.4), (-1.2, 2.44), (-1.4, 2.32), (-1.42, 1.9)], 2.05, P, [0.28, 0.3, 0.42, 0.36, 0.3, 0.22], 0.03, at=0.05)
    k.box('paint', -0.18, 0.28, 0.68, 0.98, 1.98, 2.26, dim(GREEN, 0.9), skip=''); k.tube('paint', [(0.05, 0.9, 2.12), (0.05, 1.5, 2.13)], 0.062, dim(GREEN, 0.85), 8); k.tube('paint', [(0.05, 1.5, 2.13), (0.05, 3.1, 2.17)], 0.036, DARK, 8); k.tube('paint', [(0.05, 3.06, 2.169), (0.05, 3.3, 2.175)], 0.055, DARK, 8)
    k.lathe('paint', -0.4, -0.5, [(0.33, 2.42), (0.33, 2.52), (0.28, 2.55)], dim(GREEN, 0.95), 12); k.box('paint', 0.45, 0.75, -0.1, 0.14, 2.4, 2.66, dim(GREEN, 0.88), skip=''); k.box('glass', 0.5, 0.7, 0.14, 0.145, 2.46, 2.62, GLASS, skip='n')
    k.box('paint', -0.85, 0.95, -1.72, -1.4, 1.94, 2.24, dim(TARP, 0.95), skip='')                                                                  # the basket behind with rolled sheets
    for u in (-0.8, 0.9): k.tube('paint', [(u, -1.2, 2.4), (u * 1.04, -1.42, 4.5)], 0.012, DARK, 4)
    k.box('paint', -0.7, 0.7, -3.14, -3.08, 0.8, 1.66, dim(GREEN, 0.95), skip='s')
    return k.shade(1.2, 30, 0.85, ground=0.0)


def trailer():
    """A small two-wheeled trailer under its sheet, on its stand."""
    k = Kit(seed=9)
    bed(k, -1.35, 1.35, 1.9, 0.86, 0.46); tilt(k, -1.34, 1.34, 1.96, 1.28, 1.98, 3)
    for s in (-1, 1):
        wheel(k, s, s * 1.12, 0.0, 0.46, 0.28); k.box('paint', s * 0.8, s * 1.14, -0.55, 0.55, 0.95, 0.99, dim(GREEN, 0.9), skip=''); k.bar('paint', (s * 0.6, 1.35, 0.76), (0, 2.6, 0.72), 0.07, 0.09, DARK)
        k.box('paint', s * 0.72, s * 0.92, -1.4, -1.36, 0.72, 0.84, RED, skip='s')
    k.tube('paint', [(-0.9, 0, 0.46), (0.9, 0, 0.46)], 0.06, DARK, 6); k.tube('paint', [(0.02, 2.3, 0.0), (0.02, 2.3, 0.92)], 0.035, STEEL, 6); k.box('paint', -0.1, 0.14, 2.2, 2.4, 0, 0.03, DARK, skip='b')
    k.tube('paint', [(0, 2.56, 0.72), (0, 2.82, 0.72)], 0.045, STEEL, 6)
    return k.shade(1.0, 28, 0.85, ground=0.0)


def container():
    """A steel container of twenty feet, 6.06 by 2.44 by 2.59 m, its walls in folds, the doors' locking bars; the copy's colour."""
    k = Kit(seed=11); W, L, H = 1.22, 3.03, 2.59
    for su in (-1, 1):
        for sv in (-1, 1): k.box('metal', su * (W - 0.13), su * W, sv * (L - 0.13), sv * L, 0, H, PAINT, skip='')
        k.box('metal', su * (W - 0.08), su * W, -L, L, 0.02, 0.17, PAINT, skip=''); k.box('metal', su * (W - 0.08), su * W, -L, L, H - 0.1, H - 0.005, PAINT, skip='')
        # the folds: 0.28 m a wave, 36 mm deep
        n = 20; a0, a1 = -L + 0.13, L - 0.13; p = (a1 - a0) / n; out, inn = W - 0.012, W - 0.048
        for i in range(n):
            v = a0 + p * i; q = [(v, inn), (v + p * 0.18, out), (v + p * 0.5, out), (v + p * 0.68, inn), (v + p, inn)]
            for (va, ua), (vb, ub) in zip(q[:-1], q[1:]): k.face('metal', [(su * ua, va, 0.17), (su * ub, vb, 0.17), (su * ub, vb, H - 0.1), (su * ua, va, H - 0.1)], PAINT, (su, -(ub - ua) / (vb - va), 0))
    n = 8; p = (2 * W - 0.26) / n
    for i in range(n):
        u = -W + 0.13 + p * i; q = [(u, L - 0.05), (u + p * 0.18, L - 0.012), (u + p * 0.5, L - 0.012), (u + p * 0.68, L - 0.05), (u + p, L - 0.05)]
        for (ua, va), (ub, vb) in zip(q[:-1], q[1:]): k.face('metal', [(ua, va, 0.17), (ub, vb, 0.17), (ub, vb, H - 0.1), (ua, va, H - 0.1)], PAINT, (-(vb - va) / (ub - ua), 1, 0))
    for sv in (-1, 1): k.box('metal', -W, W, sv * (L - 0.08), sv * L, 0.02, 0.17, PAINT, skip=''); k.box('metal', -W, W, sv * (L - 0.08), sv * L, H - 0.12, H - 0.005, PAINT, skip='')
    k.box('metal', -W, W, -L, L, H - 0.03, H - 0.02, PAINT, skip='')
    for s in (-1, 1):
        k.box('metal', s * 0.01, s * (W - 0.13), -L + 0.03, -L + 0.07, 0.17, H - 0.12, PAINT, skip='s')
        for u in (0.3, 0.82):
            k.tube('metal', [(s * u, -L + 0.01, 0.12), (s * u, -L + 0.01, H - 0.08)], 0.02, STEEL, 5); k.box('metal', s * (u - 0.05), s * (u + 0.16), -L - 0.005, -L + 0.012, 1.02, 1.06, STEEL, skip='')
        for y in (0.4, 1.0, 1.6, 2.2): k.box('metal', s * (W - 0.2), s * (W - 0.1), -L - 0.004, -L + 0.03, y, y + 0.09, dim(STEEL, 0.8), skip='')
        for sv in (-1, 1):
            for y in (0.0, H - 0.12): k.box('metal', s * (W - 0.18), s * (W + 0.004), sv * (L - 0.18), sv * (L + 0.004), y, y + 0.12, dim(STEEL, 0.7), skip='')
    return k.shade(0.9, 28, 0.85, ground=0.0)


def crates():
    """A stack of crates on pallets, a sheet half over them, two cans."""
    k = Kit(seed=12)
    for u in (-0.75, 0.75):
        for i in range(5): k.box('paint', u - 0.6, u + 0.6, -0.4 + 0.19 * i - 0.05, -0.4 + 0.19 * i + 0.05, 0.12, 0.145, dim(WOOD, 0.85 + 0.1 * (i % 2)), skip='')
        for v in (-0.36, 0, 0.36): k.box('paint', u - 0.6, u + 0.6, v - 0.05, v + 0.05, 0, 0.12, dim(WOOD, 0.8), skip='b')
    crate(k, -0.95, 0, 0.145, 0.75, 0.8, 0.5); crate(k, -0.95, 0, 0.665, 0.75, 0.8, 0.5); crate(k, 0.7, 0.02, 0.145, 1.1, 0.78, 0.55); crate(k, 0.45, 0.02, 0.715, 0.6, 0.7, 0.42)
    block(k, [(0.44, 0.2), (0.5, 1.2), (0.3, 1.24), (-0.3, 1.24), (-0.5, 1.18), (-0.46, 0.5)], 0.9, TARP, [0.02, 0.05, 0.08, 0.08, 0.05, 0.0], 0.04, at=-0.93)
    for u, c in ((1.55, GREEN), (1.8, dim(GREEN, 1.1))): block(k, [(-0.17, 0), (-0.17, 0.4), (-0.1, 0.46), (0.1, 0.46), (0.17, 0.4), (0.17, 0)], 0.17, c, None, 0.02, at=u); k.box('paint', u - 0.015, u + 0.015, -0.1, 0.1, 0.46, 0.5, DARK, skip='b')
    return k.shade(0.8, 28, 0.85, ground=0.0)


# ------------------------------------------------------------------ far off: the same shapes in a few faces
def far(parts, wheels=(), r=0.55, w=1.2):
    k = Kit(seed=1)
    for prof, wide, col, tuck in parts: block(k, prof, wide, col, tuck, 0)
    for s in (-1, 1):
        for v0, v1 in wheels: k.box('paint', s * (w - 0.35), s * w, v0, v1, 0, 2 * r, RUBBER, skip='b')
    return k.shade(1.2, 24, 0.85, ground=0.0)


CAB = ([(3.9, 0.55), (3.72, 1.72), (3.35, 2.74), (1.86, 2.74), (1.86, 0.8)], 2.46, GREEN, [0, 0, 0.14, 0.12, 0]); GLASSY = ([(3.71, 1.8), (3.52, 2.52), (3.4, 2.52), (3.6, 1.8)], 2.1, GLASS, None)
AXLES = ((-3.3, -0.75), (2.25, 3.45))
def truck_far(): return far([CAB, GLASSY, ([(1.12, 1.0), (1.12, 1.66), (-3.75, 1.66), (-3.75, 1.0)], 2.5, GREEN, None), ([(1.1, 1.66), (1.1, 2.95), (0.95, 3.1), (-3.6, 3.1), (-3.72, 2.95), (-3.72, 1.66)], 2.56, TARP, [0, 0.02, 0.2, 0.2, 0.02, 0])], AXLES, 0.62)
def flat_far(): return far([CAB, GLASSY, ([(1.12, 1.0), (1.12, 1.66), (-3.75, 1.66), (-3.75, 1.0)], 2.5, GREEN, None), ([(0.7, 1.6), (0.7, 1.82), (-1.1, 1.75), (-1.1, 1.6)], 2.0, TARP, None)], AXLES, 0.62)
def offroader_far(): return far([([(2.1, 0.5), (2.06, 1.15), (0.8, 1.27), (-2.1, 1.2), (-2.12, 0.5)], 1.74, GREEN, None), ([(0.74, 1.22), (0.52, 1.9), (-1.95, 1.9), (-2.08, 1.2)], 1.66, TARP, [0, 0.14, 0.14, 0]), ([(0.79, 1.27), (0.6, 1.82), (0.56, 1.82), (0.7, 1.27)], 1.5, GLASS, None)], ((-1.64, -0.84), (0.9, 1.7)), 0.4, 0.91)
def carrier_far(): return far([([(3.35, 0.72), (3.74, 1.18), (2.1, 1.96), (-3.55, 2.0), (-3.66, 0.8), (-3.4, 0.62)], 2.74, GREEN, [0.3, 0.2, 0.32, 0.32, 0.1, 0.4]), ([(0.1, 2.0), (0.0, 2.54), (-0.72, 2.52), (-0.78, 2.0)], 0.7, GREEN, None)], ((1.8, 2.9), (0.45, 1.55), (-1.17, -0.07), (-2.55, -1.45)), 0.56, 1.35)
def tracked_far(): return far([([(3.0, 0.72), (3.2, 1.08), (1.7, 1.77), (-3.0, 1.8), (-3.1, 0.75)], 3.0, GREEN, [0.05, 0.05, 0.18, 0.15, 0]), ([(0.84, 1.8), (0.4, 2.4), (-1.3, 2.4), (-1.42, 1.8)], 1.9, GREEN, [0.2, 0.36, 0.3, 0.1]), ([(3.3, 2.13), (3.3, 2.2), (0.6, 2.16), (0.6, 2.06)], 0.09, DARK, None)], ((-2.9, 2.85),), 0.42, 1.48)
def trailer_far(): return far([([(1.35, 0.75), (1.34, 1.9), (-1.34, 1.9), (-1.35, 0.75)], 1.92, TARP, [0, 0.1, 0.1, 0]), ([(2.7, 0.68), (2.7, 0.78), (1.3, 0.8), (1.3, 0.66)], 0.12, DARK, None)], ((-0.42, 0.42),), 0.46, 1.12)


def container_far():
    k = Kit(seed=1); k.box('metal', -1.21, 1.21, -3.02, 3.02, 0, 2.58, PAINT)
    return k.shade(1.0, 24, 0.85, ground=0.0)


def crates_far():
    k = Kit(seed=1); k.box('paint', -1.35, -0.55, -0.42, 0.42, 0, 1.2, TARP); k.box('paint', 0.15, 1.25, -0.4, 0.4, 0, 0.7, 0x747a58); k.box('paint', 0.15, 0.75, -0.35, 0.35, 0.7, 1.13, 0x747a58)
    return k.shade(0.8, 24, 0.85, ground=0.0)


UNITS = dict(truck=truck, flat=flat, offroader=offroader, carrier=carrier, tracked=tracked, trailer=trailer, container=container, crates=crates)
FAR = dict(truck=truck_far, flat=flat_far, offroader=offroader_far, carrier=carrier_far, tracked=tracked_far, trailer=trailer_far, container=container_far, crates=crates_far)

if __name__ == '__main__':
    only = next((a[5:].split(',') for a in sys.argv if a.startswith('only=')), None)
    kits = {}
    for n in UNITS:
        if only and n not in only: continue
        kits[n] = UNITS[n](); kits[n + '-far'] = FAR[n]()
    write('army' if not only else 'army-try', kits)
