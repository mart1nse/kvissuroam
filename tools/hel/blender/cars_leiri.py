"""The camp of the drift weekend at Kantola's event park: in July the European championship's Finnish round has its camp site and its car park here, motorhomes
and caravans on their marked places, a wristband for those who stay, the grill at one place for everybody, a bus stop of its own to the track, quiet from ten
to eight. Built here is a night of it in the pocket between the street and the wood: a lane between two rows of worn caravans, motorhomes and vans with their
awnings out, bulbs fanned over them from a tall pole with a neon car for a weathercock, a drift car just come on its trailer, another on stands in a tent where
somebody promised five minutes more, a washing line, a small track on a camping table. No text or sponsor here is a real one's.
    <Blender python> tools/hel/blender/cars_leiri.py"""
import math

from tunerlife import AMBER, COOL, CYAN, DARK, LIME, Life, M, PINK, RED, RUBBER, STEEL, VIOLET, WARM, WHITE, WOOD, dim, hold, mixed, noise

L = Life('cars_leiri', (3903.0, 2108.0), 'hml')
D = 58.0; O = L.T(3905.0, 2108.0, D); at = lambda u, v: L.xz(O, u, v)             # (u along the street, south-east; v towards it)
STREET, WOODS, ON, BACK = D, D + 180, D - 90, D + 90                              # (which way a thing looks: to the street, to the wood, along the lane, back along it)
MINT, ROSE, BUTTER, LILAC, SKY, CREAM, OLD = 0x8fcdbb, 0xe79bb0, 0xf0cf86, 0xb7a3dc, 0x8fbfdc, 0xf0e9da, 0xe6dcc6
car = lambda u, v, deg, what, lift=0.0, neon=None: L.car(*at(u, v), deg, what, lift, neon)


# ---- what the campers are made of
def shell(T, prof, hw, col, bev=0.08, part='metal', low=None):
    """A side outline [(u, y)...] (once round, convex) made a body 2 hw wide, its long edges rounded off; low: the height its dirt comes up to."""
    n = len(prof); cu, cy = sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n; N = []; c = (lambda u, v, y: mixed(col, 0x7a6f62, 0.45 if y < low else 0.0)) if low else col
    for i in range(n): (a, b), (p, q) = prof[i], prof[(i + 1) % n]; l = math.hypot(p - a, q - b); m = ((q - b) / l, (a - p) / l); N.append(m if m[0] * ((a + p) / 2 - cu) + m[1] * ((b + q) / 2 - cy) > 0 else (-m[0], -m[1]))
    Q = []
    for i in range(n): a, b = N[i - 1], N[i]; k = bev / max(0.35, 1 + a[0] * b[0] + a[1] * b[1]); Q.append((prof[i][0] - (a[0] + b[0]) * k, prof[i][1] - (a[1] + b[1]) * k))
    for i in range(n):
        j = (i + 1) % n; (a, b), (p, q), m, h = prof[i], prof[j], N[i], hw - bev; T.face(part, [(a, -h, b), (p, -h, q), (p, h, q), (a, h, b)], c, (m[0], 0, m[1]))
        for s in (-1, 1): T.face(part, [(a, s * h, b), (p, s * h, q), (Q[j][0], s * hw, Q[j][1]), (Q[i][0], s * hw, Q[i][1])], c, (m[0], s, m[1]))
    for s in (-1, 1): T.face(part, [(q[0], s * hw, q[1]) for q in Q], c, (0, s, 0))


def pane(T, P, n, col=PINK, light=WARM, k=1.0):
    """A camper's window: P(a, b, o) a point of it (a, b 0 to 1, o proud of the wall), n the way it looks; a lit one has its curtains drawn aside, k 0: asleep."""
    F = T.small(); hold(0.6); q = lambda a0, a1, b0, b1, o: [P(a0, b0, o), P(a1, b0, o), P(a1, b1, o), P(a0, b1, o)]; F.face('metal', q(-0.06, 1.06, -0.09, 1.09, 0.012), 0x55565f, n)
    if not k: F.face('glass', q(0, 1, 0, 1, 0.02), 0x2b3550, n); F.face('paint', q(0.05, 0.95, 0.1, 1, 0.024), dim(col, 0.5), n); hold(1.0); return
    hold(0.25); w = mixed(light, 0xffffff, 0.15); F.face('lamp', q(0, 1, 0, 0.45, 0.02), mixed(w, 0xc9764a, 0.35), n, True); F.face('lamp', q(0, 1, 0.45, 1, 0.02), w, n, True); hold(0.35)
    for s in (0, 1):
        e = lambda i: abs(s - 0.27 * i / 3); [F.face('lamp', q(*sorted((e(i), e(i + 1))), 0.02, 1, 0.026 + 0.004 * (i % 2)), mixed(col, w, 0.3 if i % 2 else 0.12), n, True) for i in range(3)]
    F.face('lamp', q(0, 1, 0.88, 1, 0.034), mixed(col, w, 0.22), n, True); hold(1.0)


side = lambda s, hw, u0, u1, y0, y1: ((lambda a, b, o: (u0 + (u1 - u0) * (a if s > 0 else 1 - a), s * (hw + o), y0 + (y1 - y0) * b)), (0, s, 0))
def front(p, q, w, s=1):
    """A window in a wall that looks along u, from (u, y) p up to q, w to each side."""
    l = math.hypot(q[0] - p[0], q[1] - p[1]); m = (s * abs(q[1] - p[1]) / l, abs(q[0] - p[0]) / l if s * (p[0] - q[0]) > 0 else -abs(q[0] - p[0]) / l); return (lambda a, b, o: (p[0] + (q[0] - p[0]) * b + m[0] * o, w * (1 - 2 * a) * s, p[1] + (q[1] - p[1]) * b + m[1] * o)), (m[0], 0, m[1])


def stripes(T, hw, u0, u1, g, rows):
    """Bands of paint along both sides: rows [(y0, y1, colour)]."""
    hold(0.55); [T.face('paint', [(u0, s * (hw + 0.005), g + a), (u1, s * (hw + 0.005), g + a), (u1, s * (hw + 0.005), g + b), (u0, s * (hw + 0.005), g + b)], c, (0, s, 0)) for s in (-1, 1) for a, b, c in rows]; hold(1.0)


def wheels(T, hw, g, us, r=0.31, col=0xd9d7d0):
    F = T.small()
    for u in us:
        for s in (-1, 1): F.face('paint', [(u + (r + 0.09) * math.cos(math.pi * i / 8), s * (hw + 0.007), max(g + 0.46, g + r + (r + 0.09) * math.sin(math.pi * i / 8))) for i in range(9)], 0x26262c, (0, s, 0)); L.wheel(F, u, s * (hw - 0.08), g + r, r, 0.2, col, 8)


def awning(T, u0, u1, v0, g, cols, dep=2.3, y0=2.32, y1=2.02, mat=ROSE, bulbs=True, floor=True):
    """Cloth rolled out of a camper's side at v0 on two poles, a woven mat under it, small lights along its edge."""
    F = T.small(); n = max(4, round((u1 - u0) / 0.42)); hold(0.6)
    for i in range(n):
        a, b, c = u0 + (u1 - u0) * i / n, u0 + (u1 - u0) * (i + 1) / n, cols[i % len(cols)]; m = (v0 + dep / 2, g + (y0 + y1) / 2 - 0.07); T.face('sheet', [(a, v0, g + y0), (b, v0, g + y0), (b, *m), (a, *m)], c, (0, 0.2, 1)); T.face('sheet', [(a, *m), (b, *m), (b, v0 + dep, g + y1), (a, v0 + dep, g + y1)], c, (0, 0.1, 1)); T.face('sheet', [(a, v0 + dep, g + y1), (b, v0 + dep, g + y1), (b, v0 + dep + 0.02, g + y1 - 0.17), ((a + b) / 2, v0 + dep + 0.02, g + y1 - 0.22), (a, v0 + dep + 0.02, g + y1 - 0.17)], dim(c, 0.94), (0, 1, 0))
    hold(1.0)
    for u in (u0 + 0.05, u1 - 0.05): F.bar('metal', (u, v0 + dep - 0.03, L.gy(T, u, v0 + dep)), (u, v0 + dep - 0.03, g + y1), 0.035, 0.035, 0xd9d7d2, skip='az'); L.post(T, u, v0 + dep, 0.07, 2.0); F.bar('metal', (u, v0 + 0.03, g + y0 - 0.5), (u, v0 + dep - 0.03, g + y1 - 0.02), 0.025, 0.025, 0xd9d7d2, skip='az')
    if floor:
        hold(0.55); p = lambda i, j: (e := u0 + 0.2 + (u1 - u0 - 0.4) * i / 4, w := v0 + 0.25 + (dep - 0.3) * j / 6, L.gy(T, e, w) + 0.014)
        for i in range(4): [F.face('sheet', [p(i, j), p(i + 1, j), p(i + 1, j + 1), p(i, j + 1)], (mat, 0xf1ece0)[j % 2], (0, 0, 1)) for j in range(6)]
        hold(1.0)
    if bulbs:
        hold(0.2); m = round((u1 - u0) / 0.5)
        for i in range(m): F.lathe('lamp', u0 + (u1 - u0) * (i + 0.5) / m, v0 + dep + 0.03, [(0.0, g + y1 - 0.33), (0.04, g + y1 - 0.27), (0.0, g + y1 - 0.2)], (0xffe2b0, 0xffc2d6, 0xffe2b0, 0xc4f3f0)[i % 4], 4, cap=False)
        hold(1.0)
    L.pool(*L.xz(T, (u0 + u1) / 2, v0 + dep * 0.6), 2.0, WARM, 0.42, oval=(u1 - u0) / 3.4, deg=math.degrees(T.a))


def doorway(T, hw, u, g, y0=0.56, y1=2.2, col=CREAM, open_=True):
    """The living room's door on the right side: open, its leaf against the wall, light out over the step."""
    F = T.small(); w = 0.3; hold(0.5)
    if open_:
        hold(0.2); F.face('lamp', [(u - w, hw + 0.012, g + y0), (u + w, hw + 0.012, g + y0), (u + w, hw + 0.012, g + y1), (u - w, hw + 0.012, g + y1)], lambda a, b, y: mixed(0xffe0ae, 0xb0663e, max(0.0, min(0.7, (g + 1.3 - y) / 1.0))), (0, 1, 0), True); hold(0.6)
        F.box('wood', u - w, u - 0.02, hw + 0.012, hw + 0.03, g + y0, g + y0 + 0.75, 0x9a6f4c, 'n'); F.box('paint', u - w + 0.03, u - 0.06, hw + 0.012, hw + 0.03, g + y0 + 1.05, g + y0 + 1.3, 0x6f8f9a, 'n')
        T.box('metal', u + w, u + w + 0.035, hw, hw + 0.58, g + y0, g + y1, col, ''); F.box('glass', u + w - 0.004, u + w + 0.039, hw + 0.14, hw + 0.44, g + 1.45, g + 1.9, 0x2b3550, 'nstb'); L.pool(*L.xz(T, u, hw + 0.9), 1.3, WARM, 0.5)
    else: F.box('metal', u - w, u + w, hw, hw + 0.015, g + y0, g + y1, dim(col, 0.94), 'n'); F.box('metal', u + w - 0.12, u + w - 0.04, hw, hw + 0.04, g + 1.3, g + 1.36, DARK, 'n')
    F.box('metal', u - 0.27, u + 0.27, hw + 0.05, hw + 0.4, g + 0.2, g + 0.25, 0x8d9097, ''); [F.bar('metal', (u + s * 0.24, hw + 0.22, g), (u + s * 0.24, hw + 0.22, g + 0.2), 0.03, 0.26, 0x8d9097, skip='az') for s in (-1, 1)]; hold(1.0)


def caravan(u, v, deg, col=OLD, a=MINT, b=0xd97f5c, cur=PINK, lamps=(1, 1, 1, 1), awn=None, spare=False, aerial=True, door=True):
    """A caravan of the eighties, its front rounded, two bands of tired paint round it; it was towed along +u, its door and its awning are at +v."""
    T = L.T(*at(u, v), deg); F = T.small(); g = L.gy(T); hw = 1.05; Y = lambda q: [(p[0], g + p[1]) for p in q]; hold(0.8)
    shell(T, Y([(-2.55, 0.48), (2.2, 0.48), (2.5, 0.62), (2.68, 1.0), (2.68, 1.45), (2.56, 1.98), (2.28, 2.38), (1.75, 2.54), (-2.1, 2.5), (-2.42, 2.36), (-2.6, 2.0), (-2.66, 1.0), (-2.62, 0.6)]), hw, col, 0.09, low=g + 0.7)
    stripes(T, hw, -2.55, 2.55, g, [(0.92, 1.14, a), (1.17, 1.22, b)]); wheels(T, hw, g, (-0.2,), 0.3, 0xe9e6de); L.solid(T, -2.65, 2.7, -hw, hw, g + 2.5)
    pane(T, *front((2.66, g + 1.42), (2.55, g + 1.98), 0.82), cur, k=lamps[0]); pane(T, *front((-2.655, g + 1.35), (-2.6, g + 1.92), 0.7, -1), cur, k=lamps[3])
    pane(T, *side(1, hw, 0.95, 2.05, g + 1.36, g + 1.94), cur, k=lamps[1]); pane(T, *side(1, hw, -2.15, -1.15, g + 1.36, g + 1.94), cur, light=0xc9e4ff if lamps[2] == 2 else WARM, k=lamps[2]); pane(T, *side(-1, hw, 0.6, 2.0, g + 1.36, g + 1.94), cur, k=lamps[1]); pane(T, *side(-1, hw, -2.0, -1.2, g + 1.5, g + 1.94), cur, k=0)
    doorway(T, hw, -0.2 + 0.55, g, col=col, open_=door); hold(0.7)
    for s in (-1, 1): F.bar('metal', (2.2, s * 0.62, g + 0.44), (3.45, 0, g + 0.44), 0.06, 0.07, 0x8d9097); [(F.bar('metal', (e, s * 0.8, g + 0.05), (e * 0.92, s * 0.72, g + 0.5), 0.04, 0.04, 0x8d9097, skip='az'), F.box('wood', e - 0.13, e + 0.13, s * 0.8 - 0.1, s * 0.8 + 0.1, g - 0.02, g + 0.06, WOOD, 'b')) for e in (-2.35, 2.05)]
    F.box('metal', 3.35, 3.62, -0.05, 0.05, g + 0.42, g + 0.52, DARK, ''); F.lathe('metal', 3.15, 0.1, [(0.09, g), (0.09, g + 0.05), (0.03, g + 0.06), (0.03, g + 0.7)], 0x8d9097, 6); T.box('metal', 2.72, 3.05, -0.5, 0.5, g + 0.46, g + 0.98, dim(col, 0.96), 'b'); F.box('metal', 2.715, 3.06, -0.03, 0.03, g + 0.8, g + 0.99, 0x8d9097, 'b')
    T.box('metal', -0.75, -0.2, -0.28, 0.28, g + 2.5, g + 2.6, 0xd6d2c8, 'b'); F.lathe('metal', 1.2, 0.4, [(0.1, g + 2.5), (0.1, g + 2.62), (0.14, g + 2.64), (0.0, g + 2.7)], 0xc9c4b8, 8); hold(0.25)
    for s in (-1, 1): F.box('lamp', -2.665, -2.6, s * 0.86 - 0.07, s * 0.86 + 0.07, g + 0.66, g + 0.86, 0xc8443c, 'e', True)
    hold(1.0)
    if aerial: F.bar('metal', (-1.9, -0.7, g + 2.4), (-1.9, -0.7, g + 3.5), 0.025, 0.025, 0xb9bdc3, skip='az'); F.bar('metal', (-2.3, -0.7, g + 3.45), (-1.5, -0.7, g + 3.45), 0.018, 0.018, 0xb9bdc3); [F.bar('metal', (-2.25 + i * 0.17, -0.95 + 0.02 * i, g + 3.45), (-2.25 + i * 0.17, -0.45 - 0.02 * i, g + 3.45), 0.012, 0.012, 0xb9bdc3, skip='az') for i in range(5)]
    if spare: [F.lathe('paint', q, w, [(0.19, g + 0.01 + k * 0.2), (0.3, g + 0.04 + k * 0.2), (0.3, g + 0.17 + k * 0.2), (0.19, g + 0.2 + k * 0.2)], dim(RUBBER, 1.1), 12, cap=False) for q, w, m in ((0.75, 0.55, 2), (1.42, 0.6, 2), (-1.05, 0.6, 1), (-1.7, 0.5, 2)) for k in range(m)]; L.flat(F, -1.05, 0.6, g + 0.21, 0.3, 0.2, 0xe7c25a, 5)       # (the tyres of the whole weekend, dry under its floor)
    if awn: awning(T, -1.3, 2.2, hw, g, awn, y0=2.3, mat=mixed(a, 0xffffff, 0.1))
    return T, g


def alcove(u, v, deg, col=CREAM, a=ROSE, b=0x8f6f9a, cur=SKY, lamps=(1, 1, 1, 1), awn=None, cover=True, rack=True, door=True):
    """A motorhome with a bed over its cab: a square living room behind a van's nose, thermal mats on the windscreen for the night, spare wheels where bicycles go."""
    T = L.T(*at(u, v), deg); F = T.small(); g = L.gy(T); hw = 1.12; Y = lambda q: [(p[0], g + p[1]) for p in q]; hold(0.8)
    shell(T, Y([(-3.1, 0.5), (1.35, 0.5), (1.35, 3.0), (-2.95, 3.0), (-3.1, 2.86)]), hw, col, 0.07, low=g + 0.62); shell(T, Y([(1.2, 2.0), (1.95, 2.0), (2.36, 2.12), (2.62, 2.4), (2.6, 2.7), (2.36, 2.93), (1.9, 3.0), (1.2, 3.0)]), hw, col, 0.09); shell(T, Y([(1.2, 0.42), (3.02, 0.42), (3.1, 0.62), (3.08, 0.94), (2.9, 1.09), (2.36, 1.22), (1.74, 2.03), (1.2, 2.03)]), 0.94, dim(col, 0.97), 0.08, low=g + 0.6)
    stripes(T, hw, -3.02, 1.3, g, [(0.86, 1.1, a), (1.14, 1.2, b)]); hold(0.55)
    for s in (-1, 1): T.face('paint', [(e, s * (hw + 0.005), g + y) for e, y in ((0.55, 2.2), (2.42, 2.2), (2.5, 2.42), (0.4, 2.42))], a, (0, s, 0)); T.face('glass', [(1.42, s * 0.947, g + 1.24), (2.24, s * 0.947, g + 1.24), (1.72, s * 0.947, g + 1.9), (1.42, s * 0.947, g + 1.9)], 0x2b3550, (0, s, 0)); F.box('metal', 2.05, 2.17, s * 0.96, s * 1.16, g + 1.28, g + 1.56, DARK, ''); hold(0.3); F.box('milk', 3.06, 3.11, s * 0.68 - 0.15, s * 0.68 + 0.15, g + 0.72, g + 0.9, 0xf3f0ea, ''); F.box('lamp', -3.11, -3.06, s * 0.98 - 0.06, s * 0.98 + 0.06, g + 0.66, g + 0.92, 0xc8443c, 'e', True); hold(0.55)
    hold(0.7); P, n = front((2.33, g + 1.27), (1.79, g + 1.97), 0.78); q = [P(0, 0, 0.012), P(1, 0, 0.012), P(0.94, 1, 0.012), P(0.06, 1, 0.012)]; T.face('metal' if cover else 'glass', q, 0xc6ccd6 if cover else 0x2b3550, n)
    if cover: [F.bar('metal', P(0.03, e, 0.02), P(0.97, e, 0.02), 0.012, 0.012, 0x9aa1ad, skip='az') for e in (0.25, 0.5, 0.75)]
    T.box('paint', 3.0, 3.16, -0.96, 0.96, g + 0.36, g + 0.6, 0x3f4048, ''); F.box('paint', 3.08, 3.115, -0.46, 0.46, g + 0.7, g + 0.9, 0x2a2b33, 'w'); wheels(T, hw - 0.17, g, (2.4,), 0.33); wheels(T, hw, g, (-1.75,), 0.33); L.solid(T, -3.1, 1.35, -hw, hw, g + 3.0); L.solid(T, 1.35, 3.1, -0.95, 0.95, g + 2.0)
    pane(T, *side(1, hw, -2.6, -1.55, g + 1.4, g + 2.1), cur, k=lamps[0]); pane(T, *side(1, hw, -1.1, -0.2, g + 1.4, g + 2.1), cur, k=lamps[1]); pane(T, *side(-1, hw, -2.4, -1.2, g + 1.4, g + 2.1), cur, k=lamps[0]); pane(T, *side(-1, hw, -0.6, 0.6, g + 1.4, g + 2.1), cur, k=lamps[1]); pane(T, *front((-3.1, g + 1.5), (-3.1, g + 2.2), 0.62, -1), cur, k=lamps[2])
    for s in (-1, 1): pane(T, *side(s, hw, 1.45, 2.05, g + 2.5, g + 2.82), cur, light=0xffc2d6, k=lamps[3])
    doorway(T, hw, 0.62, g, 0.56, 2.35, col, door); hold(0.7); T.box('metal', -2.2, -1.6, -0.3, 0.3, g + 3.0, g + 3.11, 0xd6d2c8, 'b'); T.box('paint', -0.9, 0.7, -0.75, 0.05, g + 3.06, g + 3.36, 0x4a4b55, ''); F.box('glass', -0.8, 0.6, 0.25, 0.85, g + 3.06, g + 3.1, 0x24345e, 'b'); [F.bar('metal', (-3.18, s * 0.16 - 0.75, g + 0.7), (-3.18, s * 0.16 - 0.75, g + 3.1), 0.03, 0.03, STEEL, skip='az') for s in (-1, 1)]; [F.bar('metal', (-3.18, -0.91, g + 0.85 + 0.32 * i), (-3.18, -0.59, g + 0.85 + 0.32 * i), 0.025, 0.025, STEEL, skip='az') for i in range(7)]
    if rack: t = T.turn((-3.38, 0.0), 90).small(); [L.wheel(t, e, 0.0, g + 1.14, 0.3, 0.22, c, 5) for e, c in ((-0.02, 0xe7c25a), (0.62, 0xd9dce2))]; [F.bar('metal', (-3.1, e, g + 0.78), (-3.55, e, g + 0.8), 0.04, 0.04, STEEL, skip='az') for e in (-0.35, 0.3, 0.95)]
    hold(1.0)
    if awn: awning(T, -2.6, 1.05, hw, g, awn, y0=2.52, y1=2.12, mat=mixed(b, 0xffffff, 0.15))
    return T, g


def poptop(u, v, deg, low=SKY, cream=CREAM, cur=BUTTER, awn=None, up=True):
    """A van of the seventies in two colours, its roof pushed up at the front, somebody reading behind the cloth."""
    T = L.T(*at(u, v), deg); F = T.small(); g = L.gy(T); hw = 0.88; Y = lambda q: [(p[0], g + p[1]) for p in q]; hold(0.7)
    shell(T, Y([(-2.16, 0.36), (2.06, 0.36), (2.24, 0.55), (2.28, 0.95), (2.22, 1.13), (-2.24, 1.13), (-2.28, 0.8), (-2.24, 0.5)]), hw, low, 0.07, low=g + 0.45); shell(T, Y([(-2.24, 1.13), (2.22, 1.13), (1.84, 1.8), (1.6, 1.94), (-2.02, 1.94), (-2.18, 1.8)]), hw - 0.02, cream, 0.09); [T.box('metal', -2.24, 2.24, *sorted((s * (hw - 0.01), s * (hw + 0.012))), g + 1.1, g + 1.15, 0xe9e6de, '') for s in (-1, 1)]
    wheels(T, hw, g, (1.38, -1.4), 0.31, 0xe9e6de); T.box('metal', 2.2, 2.38, -0.86, 0.86, g + 0.4, g + 0.54, 0xe9e6de, ''); T.box('metal', -2.36, -2.2, -0.86, 0.86, g + 0.4, g + 0.54, 0xe9e6de, ''); L.solid(T, -2.3, 2.3, -hw, hw, g + 2.0)
    P, n = front((2.17, g + 1.2), (1.87, g + 1.74), 0.74); T.face('glass', [P(0, 0, 0.012), P(1, 0, 0.012), P(0.95, 1, 0.012), P(0.05, 1, 0.012)], 0x2b3550, n); hold(0.3)
    for s in (-1, 1): F.face('milk', [(2.285, s * 0.62 + 0.12 * math.cos(i * math.pi / 5), g + 0.82 + 0.12 * math.sin(i * math.pi / 5)) for i in range(10)], 0xf6f3ea, (1, 0, 0)); F.box('lamp', -2.3, -2.26, s * 0.76 - 0.05, s * 0.76 + 0.05, g + 0.66, g + 0.9, 0xc8443c, 'e', True)
    hold(1.0); T.face('glass', [(1.0, hw - 0.01, g + 1.22), (1.9, hw - 0.01, g + 1.22), (1.62, hw - 0.01, g + 1.74), (1.0, hw - 0.01, g + 1.74)], 0x2b3550, (0, 1, 0)); T.face('glass', [(1.0, -hw + 0.01, g + 1.22), (1.9, -hw + 0.01, g + 1.22), (1.62, -hw + 0.01, g + 1.74), (1.0, -hw + 0.01, g + 1.74)], 0x2b3550, (0, -1, 0))
    for s in (-1, 1): [pane(T, *side(s, hw - 0.02, e, e + 0.95, g + 1.24, g + 1.72), cur, k=k) for e, k in ((-0.15, 1), (-1.75, s > 0))]
    pane(T, *front((-2.235, g + 1.24), (-2.19, g + 1.7), 0.6, -1), cur, k=1)
    if up:                                                          # (the roof's bed: cloth lit from behind, a hatch of net at its front)
        h = lambda e: g + 1.95 + 0.86 * (e + 1.8) / 3.1; hold(0.3)
        for s in (-1, 1):
            for i in range(5): a, b = -1.8 + 0.62 * i, -1.8 + 0.62 * (i + 1); T.face('lamp', [(a, s * 0.7, g + 1.94), (b, s * 0.7, g + 1.94), (b, s * 0.7, h(b)), (a, s * 0.7, h(a))][0 if i else 1:], mixed((0xe8a26a, 0xf3d9a8)[i % 2], 0x7a4a3a, 0.25 - 0.05 * i), (0, s, 0), True)
        T.face('lamp', [(1.3, -0.7, g + 1.94), (1.3, 0.7, g + 1.94), (1.3, 0.7, h(1.3)), (1.3, -0.7, h(1.3))], 0xe8b077, (1, 0, 0), True); F.face('paint', [(1.31, -0.42, g + 2.12), (1.31, 0.42, g + 2.12), (1.31, 0.42, h(1.3) - 0.14), (1.31, -0.42, h(1.3) - 0.14)], 0x5a4238, (1, 0, 0)); hold(0.8)
        T.bar('metal', (-1.95, 0, h(-1.95) + 0.05), (1.5, 0, h(1.5) + 0.05), 1.56, 0.11, cream)
    else: hold(0.8); T.box('metal', -1.95, 1.4, -0.72, 0.72, g + 1.93, g + 2.04, cream, 'b')
    hold(1.0)
    if awn: awning(T, -1.6, 1.0, hw, g, awn, dep=2.1, y0=1.95, y1=1.86, mat=SKY)
    return T, g


def table(T, u, v, w=1.1, d=0.65, h=0.7, col=0xd9d2c4):
    F = T.small(); y = L.gy(T, u, v); F.box('metal', u - w / 2, u + w / 2, v - d / 2, v + d / 2, y + h - 0.035, y + h, col, ''); [F.bar('metal', (u + a * (w / 2 - 0.06), v - d / 2 + 0.05, y), (u + a * (w / 2 - 0.06), v + d / 2 - 0.05, y + h - 0.03), 0.025, 0.025, STEEL, skip='az') for a in (-1, 1)]; [F.bar('metal', (u + a * (w / 2 - 0.06), v + d / 2 - 0.05, y), (u + a * (w / 2 - 0.06), v - d / 2 + 0.05, y + h - 0.03), 0.025, 0.025, STEEL, skip='az') for a in (-1, 1)]; return y + h


mug = lambda F, u, v, y, c=WHITE: F.lathe('paint', u, v, [(0.036, y), (0.04, y + 0.09)], c, 7, cap=False)
def lantern(T, u, v, y, col=WARM): F = T.small(); F.lathe('metal', u, v, [(0.06, y), (0.06, y + 0.04)], DARK, 7); hold(0.15); F.lathe('lamp', u, v, [(0.045, y + 0.04), (0.055, y + 0.12), (0.045, y + 0.19)], mixed(col, 0xffffff, 0.2), 7, cap=False); hold(1.0); F.lathe('metal', u, v, [(0.065, y + 0.19), (0.03, y + 0.24)], DARK, 7)


# ---- the wood's side of the lane: caravan, sleeper, motorhome, washing, caravan, van
T, g = caravan(-24.6, -12.6, D, OLD, MINT, 0xd97f5c, PINK, (1, 1, 2, 0), awn=(MINT, 0xf3efe4)); y = table(T, 1.2, 2.3); F = T.small(); lantern(T, 1.45, 2.3, y); [mug(F, 0.85 + 0.2 * i, 2.2 + 0.12 * (i % 2), y, (PINK, 0xf4f0e6, MINT)[i]) for i in range(3)]; L.chair(*L.xz(T, 0.5, 2.7), D + 24, 0x5f9ea8); L.chair(*L.xz(T, 1.9, 2.75), D - 28, 0xc97a8a); L.cooler(*L.xz(T, -0.75, 2.5), D + 10, 0x5f9fc0); L.boombox(*L.xz(T, -0.75, 2.5), D + 10, L.gy(T, -0.75, 2.5) + 0.39)
car(-18.6, -10.4, STREET + 2, 'passat silver')
T, g = alcove(-6.6, -12.7, D, CREAM, ROSE, 0x8f6f9a, SKY, (1, 1, 0, 1), awn=(0xe79bb0, 0xf3efe4, 0xf3efe4)); car(-0.4, -10.5, STREET - 3, 'e36 #5a2f94')

# the small track on its table under the motorhome's cloth: a figure of eight, four cars sideways, a judges' tower of a milk carton
u, v = -0.9, 2.6; y = table(T, u, v, 2.3, 1.15, 0.74, 0x6f7f6a); F = T.small(); P8 = lambda t, o=0.0: (u + 0.86 * math.sin(t) + o * math.cos(2 * t) * 0.9, v + 0.42 * math.sin(2 * t) - o * math.cos(t) * 1.0); hold(0.5)
for i in range(36):
    a, b = 2 * math.pi * i / 36, 2 * math.pi * (i + 1) / 36; e = 0.075; F.face('paint', [(*P8(a, -e), y + 0.006), (*P8(b, -e), y + 0.006), (*P8(b, e), y + 0.006), (*P8(a, e), y + 0.006)], 0x34353e, (0, 0, 1))
    if i % 9 in (3, 4, 5, 6): F.face('paint', [(*P8(a, e), y + 0.01), (*P8(b, e), y + 0.01), (*P8(b, e + 0.022), y + 0.01), (*P8(a, e + 0.022), y + 0.01)], (PINK, WHITE)[i % 2], (0, 0, 1))
for t, q, c in ((0.9, 0.7, 0xef5a1e), (1.25, 0.8, 0xf3f1ec), (3.9, -0.9, 0x7fd6c6), (5.4, 0.8, 0xd44a86)):
    p, w = P8(t), P8(t + 0.05); k = T.turn(p, math.degrees(math.atan2(w[1] - p[1], w[0] - p[0])) + math.degrees(q)).small(); hold(0.2); k.box('paint', -0.075, 0.075, -0.033, 0.033, y + 0.014, y + 0.036, c, ''); k.box('paint', -0.045, 0.028, -0.027, 0.027, y + 0.036, y + 0.054, 0x26262c, 'b'); k.box('paint', -0.078, -0.062, -0.034, 0.034, y + 0.052, y + 0.056, c, '')
hold(0.5); F.box('paint', u - 0.04, u + 0.04, v - 0.5, v - 0.42, y, y + 0.2, 0xf4f0e6, 'b'); F.bar('paint', (u - 0.045, v - 0.46, y + 0.2), (u + 0.045, v - 0.46, y + 0.23), 0.09, 0.01, SKY); hold(1.0); L.word(F, u, v - 0.418, y + 0.1, '9', 0.06, 0xb0407f, keep=0.4); lantern(T, u + 1.0, v - 0.42, y, COOL); mug(F, u - 1.03, v + 0.44, y, BUTTER); L.pool3(T, u, v, y + 0.02, 1.0, 0.5, COOL, 0.25); L.solid(T, u - 1.15, u + 1.15, v - 0.57, v + 0.57, y)
L.chair(*L.xz(T, -2.5, 2.7), D - 70, 0x8d6fb8); L.chair(*L.xz(T, -1.0, 1.75), D, 0x5f9ea8); L.pallets(*L.xz(T, 0.55, 3.5), D + 8, 2, 0.6, 0.45)

# he who drove here in what he drifts and sleeps in it: a mat with its eyes shut in the windscreen, a tent for his tyres, his shoes outside
x, z = at(-13.4, -10.3); d = STREET + 4; L.car(x, z, d, 's14 ~2b4f8a'); T = L.T(x, z, d); F = T.small(); h = [L.gy(T, a, b) for a in (-0.74, 0.74) for b in (-1.26, 1.26)]; g, ga, gb = sum(h) / 4, (h[2] + h[3] - h[0] - h[1]) / 2.96, (h[1] + h[3] - h[0] - h[2]) / 5.04; hold(0.35)
W = lambda a, b, o=0.02: (p := a * (0.62 - 0.1 * b), q := 0.5 - 0.56 * b, g + ga * p + gb * q + 0.961 + 0.24 * b - 0.05 * p * p + o)          # (a -1 to 1 over the glass, b 0 to 1 up it, on a car that leans as the ground does)
for i in range(6): a, b = -0.9 + 0.3 * i, -0.6 + 0.3 * i; F.face('sheet', [W(a, 0.06), W(b, 0.06), W(b, 0.94), W(a, 0.94)], (0xd8dce6, 0xcdd2de)[i % 2], (0, 0.45, 0.9))
line = lambda pts, w, c: [F.bar('paint', W(*p, 0.03), W(*q, 0.03), w, 0.006, c, skip='az') for p, q in zip(pts, pts[1:])]
for e in (-0.45, 0.35): line([(e + 0.24 * k / 3, 0.34 + 0.18 * (k / 3) ** 2) for k in range(-3, 4)], 0.028, 0x4a3f63); [line([(e + 0.09 * k, 0.33 + 0.02 * k * k / 4), (e + 0.125 * k, 0.17 + 0.02 * k * k / 4)], 0.02, 0x4a3f63) for k in (-2, 0, 2)]
for a, b, e in ((0.42, 0.68, 0.04), (0.55, 0.75, 0.055), (0.72, 0.83, 0.07)): line([(a - e, b + e), (a + e, b + e), (a - e, b - e), (a + e, b - e)], 0.018, 0xc0508a)
T2 = L.T(*at(-16.0, -11.2), STREET - 6); F2 = T2.small(); g2 = L.gy(T2); n = 5; hold(0.5)
for i in range(n * 2):                                              # (the tent: two hoops, cloth in two colours, its door rolled aside, light in it)
    a, b = 2 * math.pi * i / (n * 2), 2 * math.pi * (i + 1) / (n * 2); f = lambda t, r, h: (1.0 * r * math.cos(t), 1.2 * r * math.sin(t), g2 + h); c = (0xe08a5c, 0xf0cf86)[i % 2] if i not in (2,) else 0xffd9a0
    for (r0, h0), (r1, h1) in zip(((1, 0.02), (0.93, 0.5), (0.68, 0.86)), ((0.93, 0.5), (0.68, 0.86), (0, 1.02))): q = [f(a, r0, h0), f(b, r0, h0), f(b, r1, h1), f(a, r1, h1)][:4 if r1 else 3]; T2.face('lamp' if i == 2 and h0 < 0.4 else 'sheet', q, c, (math.cos((a + b) / 2), math.sin((a + b) / 2), 0.5), i == 2 and h0 < 0.4)
hold(0.4); p = lambda a, h, o=0.03: (a, 1.2 - 0.17 * h - 0.55 * max(0.0, h - 0.5) + o - 0.32 * abs(a), g2 + h); q = [p(-0.3, 0.03), p(-0.27, 0.45), p(0.0, 0.78), p(0.27, 0.45), p(0.3, 0.03)]; F2.tube('sheet', q, 0.022, 0x9a4f42, 4); F2.tube('sheet', [p(0.36, 0.04, 0.06), p(0.33, 0.45, 0.06), p(0.06, 0.76, 0.05)], 0.055, 0xf0cf86, 6)
for a in (0.7, 2.44, 3.84, 5.58): e, w = math.cos(a), 1.2 * math.sin(a); F2.bar('sheet', (0.72 * e, 0.72 * w, g2 + 0.82), (1.55 * e, 1.5 * w, L.gy(T2, 1.55 * e, 1.5 * w) + 0.02), 0.012, 0.012, 0xf4f0e6, skip='az')
[F2.box('paint', 0.1 + s * 0.09 - 0.045, 0.1 + s * 0.09 + 0.045, 1.42, 1.69, g2 + 0.01, g2 + 0.09, 0xf0c23e, 'b') for s in (-1, 1)]; hold(1.0); L.tyres(*at(-17.0, -9.1), 2); L.S.post(*at(-16.0, -11.2), 1.0, g2 + 1.0)


# the washing: shirts, socks that do not match, a towel in squares, between two poles
A, B = (1.9, -11.6), (7.0, -13.6); a, b = at(*A), at(*B); T = L.T((a[0] + b[0]) / 2, (a[1] + b[1]) / 2, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); F = T.small(); l = math.dist(a, b) / 2; g = L.gy(T); W_ = lambda e: g + 1.95 - 0.16 * (1 - (e / l) ** 2)
for s in (-1, 1): T.lathe('wood', s * l, 0, [(0.05, g - 0.2), (0.04, g + 2.05)], WOOD, 6); F.bar('wood', (s * l, -0.35, g + 1.96), (s * l, 0.35, g + 1.96), 0.05, 0.05, WOOD); L.post(T, s * l, 0, 0.1, 2.0)
for i in range(8): F.bar('metal', (-l + 2 * l * i / 8, 0, W_(-l + 2 * l * i / 8)), (-l + 2 * l * (i + 1) / 8, 0, W_(-l + 2 * l * (i + 1) / 8)), 0.01, 0.01, WHITE, skip='az')
hold(0.45)
for e, kind, c in ((-2.25, 'shirt', PINK), (-1.35, 'shirt', 0xf4f0e6), (-0.68, 'sock', CYAN), (-0.5, 'sock', AMBER), (0.18, 'towel', None), (1.05, 'shirt', 0x5f6fae), (1.72, 'sock', PINK), (1.9, 'sock', 0x6fae7a), (2.4, 'shorts', MINT)):
    y = W_(e); w = lambda q, h: (e + q, 0.05 * math.sin(e * 3 + h * 4) * h, y - h)
    if kind == 'shirt': F.face('sheet', [w(-0.27, 0), w(0.27, 0), w(0.27, 0.66), w(-0.27, 0.68)], c, (0, 1, 0)); [F.face('sheet', [w(s * 0.27, 0.0), w(s * 0.45, 0.16), w(s * 0.38, 0.3), w(s * 0.27, 0.2)], dim(c, 0.92), (0, 1, 0)) for s in (-1, 1)]; F.face('paint', [(p[0], p[1] + 0.012, p[2]) for p in (w(-0.14, 0.2), w(0.14, 0.2), w(0.1, 0.36), w(-0.1, 0.36))], mixed(c, 0x33304a, 0.6), (0, 1, 0))
    elif kind == 'sock': F.face('sheet', [w(-0.045, 0), w(0.045, 0), w(0.045, 0.24), w(-0.045, 0.34)], c, (0, 1, 0)); F.face('sheet', [w(-0.045, 0.34), w(0.045, 0.24), w(0.14, 0.3), w(0.11, 0.38)], c, (0, 1, 0))
    elif kind == 'shorts': F.face('sheet', [w(-0.2, 0), w(0.2, 0), w(0.24, 0.42), w(0.03, 0.42), w(0, 0.2)], c, (0, 1, 0)); F.face('sheet', [w(-0.2, 0), w(0, 0.2), w(-0.03, 0.42), w(-0.24, 0.42)], c, (0, 1, 0))
    else: [F.face('sheet', [w(-0.4 + 0.16 * i, 0.16 * j), w(-0.24 + 0.16 * i, 0.16 * j), w(-0.24 + 0.16 * i, 0.16 * (j + 1)), w(-0.4 + 0.16 * i, 0.16 * (j + 1))], (0xf4f0e6, 0x33343b)[(i + j) % 2], (0, 1, 0)) for i in range(5) for j in range(6)]
hold(1.0)

T, g = caravan(12.4, -12.6, D, 0xe9dfd0, 0xe3a45c, 0x9a6f8a, BUTTER, (0, 1, 1, 0), awn=(0xf0cf86, 0xf3efe4), spare=True); y = table(T, 0.6, 2.2, 0.9, 0.6, 0.62, 0xb99a78); lantern(T, 0.8, 2.15, y, PINK); L.chair(*L.xz(T, -0.2, 2.55), D + 30, 0x6f8f72); L.chair(*L.xz(T, 1.5, 2.6), D - 24, 0xd97a5c); L.chair(*L.xz(T, 0.6, 3.5), WOODS, 0x5f9ea8)
car(18.6, -10.6, STREET + 3, 'v940 #14233f')
T, g = poptop(24.4, -11.6, D, SKY, CREAM, ROSE, awn=(SKY, 0xf3efe4)); car(29.9, -10.6, STREET - 4, 'v940d #f3f1ec')

# the children's machine: three wheels, the hind two in drain pipe, so that it slides
x, z = at(23.2, -7.7); T = L.T(x, z, ON - 24); F = T.small(); g = L.gy(T); q = lambda a, b, h: (a, b, g + h); t = T.turn((0, 0), 90).small(); hold(0.4)
L.wheel(t, 0.62, 0, g + 0.22, 0.22, 0.05, 0xe9e6de, 8); [F.tube('paint', [q(s * 0.24, -0.42, 0.13), q(s * 0.4, -0.42, 0.13)], 0.13, 0xf4f0e6, 12) for s in (-1, 1)]; F.tube('metal', [q(-0.4, -0.42, 0.13), q(0.4, -0.42, 0.13)], 0.02, STEEL, 5); F.tube('paint', [q(0, 0.55, 0.62), q(0, 0.42, 0.45), q(0, 0.0, 0.16), q(0, -0.42, 0.14)], 0.026, PINK, 6); [F.tube('paint', [q(0, 0.56, 0.6), q(s * 0.05, 0.6, 0.46), q(s * 0.05, 0.62, 0.22)], 0.018, PINK, 5) for s in (-1, 1)]; F.tube('metal', [q(-0.3, 0.36, 0.86), q(-0.12, 0.48, 0.8), q(0.12, 0.48, 0.8), q(0.3, 0.36, 0.86)], 0.018, STEEL, 6); F.tube('metal', [q(0, 0.48, 0.8), q(0, 0.55, 0.6)], 0.02, STEEL, 6); F.box('paint', -0.18, 0.18, -0.4, -0.05, g + 0.24, g + 0.29, 0x33343b, ''); F.box('paint', -0.18, 0.18, -0.44, -0.4, g + 0.24, g + 0.56, 0x33343b, ''); hold(1.0)
L.skid([at(20.0 + 0.35 * i, -6.2 - 0.9 * math.sin(i * 0.8)) for i in range(9)], 0.07, 0.6); L.skid([at(20.0 + 0.35 * i, -5.75 - 0.9 * math.sin(i * 0.8)) for i in range(9)], 0.07, 0.6)

# a second row by the trees, most of it asleep, and one across the lane's end with its light on
alcove(-17.0, -19.6, D + 6, 0xe7e2d6, 0x8fbfdc, 0x6f7f9a, LILAC, (0, 1, 0, 0), rack=False, door=False); caravan(3.6, -19.6, D - 4, 0xe4dccb, LILAC, 0x8f6f9a, LILAC, (0, 0, 1, 0), door=False, aerial=False)
T, g = caravan(37.6, -2.6, BACK + 6, OLD, LILAC, PINK, MINT, (1, 1, 1, 0), awn=(LILAC, 0xf3efe4)); y = table(T, 0.9, 2.2, 0.9, 0.6); lantern(T, 1.0, 2.2, y); mug(T.small(), 0.7, 2.1, y, PINK); L.chair(*L.xz(T, 0.2, 2.6), BACK + 36, 0xc97a8a); L.chair(*L.xz(T, 1.7, 2.6), BACK - 16, 0x5f9ea8)

# ---- the street's side: the hut where one gets a band on the wrist, its bar up for the night
T = L.T(*at(-17.4, 8.2), BACK); F = T.small(); lo, g = L.foot(T, -1.6, 1.6, -1.05, 1.05); hold(0.7); T.box('boards', -1.6, 1.6, -1.05, 1.05, lo - 0.1, g + 2.45, 0x8fcdbb, 'bs'); T.box('boards', -1.6, 1.6, 1.0, 1.05, lo - 0.1, g + 1.0, 0x8fcdbb, 'b'); T.box('boards', -1.6, 1.6, 1.0, 1.05, g + 2.0, g + 2.45, 0x8fcdbb, 'b'); [T.box('boards', s * 1.6, s * 1.15, 1.0, 1.05, g + 1.0, g + 2.0, 0x8fcdbb, 'bt') for s in (-1, 1)]; L.solid(T, -1.6, 1.6, -1.05, 1.1, g + 2.4)
hold(0.25); T.face('lamp', [(-1.15, 0.55, g + 1.0), (1.15, 0.55, g + 1.0), (1.15, 0.55, g + 2.0), (-1.15, 0.55, g + 2.0)], lambda a, b, y: mixed(0xffe6bc, 0xd98a52, max(0, (g + 1.5 - y) * 1.1)), (0, 1, 0), True); hold(0.7); T.face('plaster', [(-1.15, 0.55, g + 1.0), (1.15, 0.55, g + 1.0), (1.15, 1.0, g + 1.0), (-1.15, 1.0, g + 1.0)], 0xd9b48a, (0, 0, 1)); [T.face('plaster', [(s * 1.15, 0.55, g + 1.0), (s * 1.15, 1.0, g + 1.0), (s * 1.15, 1.0, g + 2.0), (s * 1.15, 0.55, g + 2.0)], 0xc79a70, (-s, 0, 0)) for s in (-1, 1)]; T.face('plaster', [(-1.15, 0.55, g + 2.0), (1.15, 0.55, g + 2.0), (1.15, 1.0, g + 2.0), (-1.15, 1.0, g + 2.0)], 0xe0bb8c, (0, 0, -1)); T.box('wood', -1.05, 0.05, 0.55, 0.72, g + 1.52, g + 1.55, WOOD, 'n')
[F.lathe('paint', -0.95 + 0.17 * i, 0.64, [(0.05, g + 1.55), (0.05, g + 1.63 + 0.05 * (i % 3))], (0xd9584f, 0xf4f0e6, 0x5f9ea8, 0xf0c23e, 0xf4f0e6, 0x8d6fb8)[i], 7) for i in range(6)]; F.lathe('metal', 0.78, 0.84, [(0.05, g + 1.0), (0.055, g + 1.2), (0.035, g + 1.24), (0.035, g + 1.3)], 0x4f6f9a, 8); mug(F, 0.62, 0.9, g + 1.0, 0xf4f0e6); T.box('wood', -1.25, 1.25, 1.0, 1.36, g + 0.96, g + 1.0, WOOD, ''); T.box('metal', -1.75, 1.75, -1.2, 1.45, g + 2.45, g + 2.56, 0xf3efe4, ''); T.box('paint', -1.77, 1.77, 1.44, 1.47, g + 2.4, g + 2.6, PINK, '')
for i, c in enumerate((PINK, AMBER, CYAN)): F.lathe('paint', -0.8 + i * 0.3, 1.18, [(0.09, g + 1.0), (0.09, g + 1.09)], c, 10, cap=False); F.lathe('paint', -0.8 + i * 0.3, 1.18, [(0.045, g + 1.09), (0.045, g + 1.1)], 0xf4f0e6, 8); F.face('sheet', [(-0.8 + i * 0.3, 1.27, g + 1.05), (-0.78 + i * 0.3, 1.27, g + 1.05), (-0.76 + i * 0.3, 1.37, g + 0.72), (-0.78 + i * 0.3, 1.37, g + 0.72)], c, (0, 1, 0))      # (the bands, a colour a day, on their rolls)
T.box('paint', 0.2, 1.1, 0.56, 0.58, g + 1.2, g + 1.85, 0xf6f1e4, 'n'); [(L.word(F, 0.42, 0.585, g + 1.68 - i * 0.2, t, 0.12, 0x5a4a6e, keep=0.4), F.box('paint', 0.6, 1.0, 0.58, 0.585, g + 1.69 - i * 0.2, g + 1.77 - i * 0.2, c, 'n')) for i, (t, c) in enumerate((('PE', PINK), ('LA', AMBER), ('SU', CYAN)))]
hold(1.0); L.word(F, 0, 1.075, g + 2.1, 'RANNEKE', 0.24, 0x6a3a5c, font='slant', keep=0.5); L.pool(*L.xz(T, 0, 2.2), 2.0, WARM, 0.45, oval=1.3, deg=BACK); L.rubbish(*at(-18.8, 10.6))
T = L.T(*at(-17.0, 8.6), STREET); [T.bar('metal', (s * 1.45, 0, g + 2.5), (s * 1.45, 0, g + 3.85), 0.06, 0.06, STEEL, skip='az') for s in (-1, 1)]; T.box('metal', -1.6, 1.6, -0.05, 0.03, g + 2.86, g + 3.82, 0x3a3550, ''); L.neon(T, 0, 0.03, g + 2.98, 'LEIRI', 0.72, PINK, 'slant', halo=0.24); L.tube(T, [(-1.55, 0.06, g + 2.9), (1.55, 0.06, g + 2.9), (1.55, 0.06, g + 3.78), (-1.55, 0.06, g + 3.78), (-1.55, 0.06, g + 2.9)], CYAN)
T = L.T(*at(-17.0, 8.6), WOODS); L.neon(T, 0, 0.05, g + 3.16, 'HYVÄÄ YÖTÄ', 0.38, VIOLET, 'slant', halo=0.18)          # (what its back says to those inside)
T = L.T(*at(-20.0, 11.6), STREET); F = T.small(); g = L.gy(T); hold(0.5); T.box('metal', -0.2, 0.2, -0.2, 0.2, g - 0.05, g + 1.05, 0xf0c23e, 'b'); L.post(T, 0, 0, 0.25, 1.05); a = math.radians(104)
for i in range(9): p, q = 0.1 + i * 0.52, 0.1 + (i + 1) * 0.52; T.bar('paint', (-p * -math.cos(a), 0.24, g + 0.95 + p * math.sin(a)), (-q * -math.cos(a), 0.24, g + 0.95 + q * math.sin(a)), 0.05, 0.11, (0xe5503f, 0xf4f0e6)[i % 2], skip='az')
hold(0.15); F.lathe('lamp', 4.85 * math.cos(a), 0.24, [(0.0, g + 0.95 + 4.75 * math.sin(a)), (0.07, g + 1.02 + 4.75 * math.sin(a)), (0.0, g + 1.12 + 4.75 * math.sin(a))], AMBER, 7, cap=False); hold(1.0)

# the bus to the track: a stop knocked up of plywood, a bench of tyres and a plank, a cap somebody forgot
T = L.T(*at(-7.6, 11.4), STREET); F = T.small(); lo, g = L.foot(T, -1.6, 1.6, -0.6, 0.7); PLY = 0xd3b384; hold(0.8); T.box('wood', -1.5, 1.5, -0.62, -0.57, g + 0.1, g + 2.25, PLY, ''); [(T.box('wood', s * 1.5 - 0.025, s * 1.5 + 0.025, -0.6, 0.35, g + 0.1, g + 2.2, dim(PLY, 0.93), ''), [T.box('wood', s * 1.5 - 0.05, s * 1.5 + 0.05, e - 0.04, e + 0.04, lo - 0.1, g + 2.3, dim(WOOD, 0.8), 'b') for e in (-0.55, 0.4)]) for s in (-1, 1)]
T.face('sheet', [(-1.75, -0.8, g + 2.24), (1.75, -0.8, g + 2.24), (1.75, 0.75, g + 2.48), (-1.75, 0.75, g + 2.48)], 0x7f9aa8, (0, -0.1, 1)); T.box('wood', -1.75, 1.75, 0.7, 0.76, g + 2.26, g + 2.5, PINK, ''); L.word(F, 0, 0.765, g + 2.31, 'BUSSI RADALLE', 0.15, 0xfff4e4, keep=0.5); [F.lathe('paint', s * 0.95, -0.15, [(0.2, g + k * 0.2), (0.31, g + 0.03 + k * 0.2), (0.31, g + 0.17 + k * 0.2), (0.2, g + 0.2 + k * 0.2)], dim(RUBBER, 1.1), 12, cap=False) for s in (-1, 1) for k in range(2)]; T.box('wood', -1.3, 1.3, -0.32, 0.02, g + 0.4, g + 0.45, WOOD, ''); L.solid(T, -1.55, 1.55, -0.65, 0.4, g + 2.3)
F.box('paint', -0.95, -0.45, -0.57, -0.56, g + 1.2, g + 1.85, 0xf6f1e4, 'n'); [F.box('paint', -0.9, -0.62 + 0.12 * (i % 2), -0.56, -0.555, g + 1.74 - i * 0.075, g + 1.765 - i * 0.075, 0x6a5a7e if i else PINK, 'n') for i in range(7)]; hold(0.4); F.lathe('paint', 0.35, -0.15, [(0.1, g + 0.45), (0.1, g + 0.51), (0.06, g + 0.56), (0.0, g + 0.57)], 0x5f6fae, 9, cap=False); F.face('sheet', [(0.27, -0.08, g + 0.465), (0.43, -0.08, g + 0.465), (0.41, 0.06, g + 0.455), (0.29, 0.06, g + 0.455)], 0x5f6fae, (0, 0, 1)); hold(0.15); F.box('lamp', -0.5, 0.5, 0.5, 0.54, g + 2.3, g + 2.33, 0xfff0d4, '', True); hold(1.0); L.pool(*L.xz(T, 0, 0.5), 2.0, WARM, 0.36, oval=1.3, deg=STREET)

# the trailer that came an hour ago, still on its hook
T = L.T(*at(-10.6, 5.2), D); L.carrier(*at(-10.6, 5.2), D, ramps=False); x, z = at(-10.7, 5.2); L.car(x, z, D - 90, 's14d #f3f1ec', 0.55); car(-4.0, 5.2, ON, 'hiace #2f5f95'); F = T.small(); g = L.gy(T)
for s in (-1, 1): [F.bar('paint', (e, s * 0.78, g + 0.72), (e + 0.5 * k, s * 0.96, g + 0.56), 0.05, 0.015, 0xf0c23e, skip='az') for e, k in ((1.6, 1), (-1.6, -1))]
L.tyres(*at(-14.6, 6.4), 4); L.tyres(*at(-15.2, 5.2), 3)


# ---- the one place where one may grill: a drum on legs, its coals still red, logs round it; from here the light goes up and out
GX, GV = 4.4, 7.2; T = L.T(*at(GX, GV), WOODS); F = T.small(); g = L.gy(T); hold(0.7); n = 8
for i in range(n):                                                  # (the drum's lower half, its ends, the lid thrown back)
    a, b = math.pi + math.pi * i / n, math.pi + math.pi * (i + 1) / n; f = lambda t, u, r=0.36: (u, r * math.cos(t), g + 0.86 + r * math.sin(t)); T.face('rust', [f(a, -0.75), f(b, -0.75), f(b, 0.75), f(a, 0.75)], 0x6a5a55, (0, math.cos((a + b) / 2), math.sin((a + b) / 2))); T.face('rust', [f(a, -0.75, 0.34), f(b, -0.75, 0.34), f(b, 0.75, 0.34), f(a, 0.75, 0.34)], 0x3a3030, (0, -math.cos((a + b) / 2), -math.sin((a + b) / 2)))
    k = lambda t, u, r=0.36: (u, -0.36 - 0.36 + r * math.cos(t) + 0.0, g + 0.9 + r * math.sin(t)); a, b = math.pi * 0.0 + math.pi * i / n + 0.35, math.pi * (i + 1) / n + 0.35; T.face('sheet', [k(a, -0.75), k(b, -0.75), k(b, 0.75), k(a, 0.75)], 0x5a4c4a, (0, math.cos((a + b) / 2), math.sin((a + b) / 2)))
for s in (-1, 1): T.face('sheet', [(s * 0.75, 0.36 * math.cos(math.pi + math.pi * i / n), g + 0.86 + 0.36 * math.sin(math.pi + math.pi * i / n)) for i in range(n + 1)], 0x5f514d, (s, 0, 0)); [F.bar('metal', (s * 0.62, e * 0.38, g), (s * 0.62, e * 0.12, g + 0.6), 0.045, 0.045, 0x4a4b52, skip='az') for e in (-1, 1)]
hold(0.15); F.face('lamp', [(-0.72, -0.3, g + 0.76), (0.72, -0.3, g + 0.76), (0.72, 0.3, g + 0.76), (-0.72, 0.3, g + 0.76)], lambda a, b, y: mixed(0xff7a34, 0x5a2320, 0.7 * noise(a * 3.1, b * 5.3)), (0, 0, 1), True); [F.lathe('paint', -0.6 + 0.17 * i, 0.18 * math.sin(i * 2.4), [(0.07, g + 0.75), (0.05, g + 0.8)], (0x2a2426, 0x8a3a2a)[i % 3 == 0], 5) for i in range(8)]; hold(0.6)
[F.bar('metal', (-0.72 + 0.12 * i, -0.33, g + 0.87), (-0.72 + 0.12 * i, 0.33, g + 0.87), 0.012, 0.012, STEEL, skip='az') for i in range(13)]; [F.tube('paint', [(-0.5 + 0.11 * i, -0.14 + 0.03 * (i % 2), g + 0.9), (-0.5 + 0.11 * i, 0.06 + 0.03 * (i % 2), g + 0.9)], 0.024, (0xb0523a, 0x9a4632, 0xc06a44)[i % 3], 6) for i in range(5)]; F.bar('metal', (0.3, 0.05, g + 0.9), (0.55, 0.55, g + 0.93), 0.025, 0.012, STEEL); hold(1.0)
L.solid(T, -0.8, 0.8, -0.5, 0.42, g + 1.0); L.pool(*at(GX, GV), 3.6, 0xff9a4a, 0.55); L.S.post(*at(GX, GV), 0.6, g + 1.0)
for i, (a, l) in enumerate(((20, 1.7), (92, 1.9), (160, 1.6), (232, 1.5))):                        # (split logs on stubs, a rug on one, what was drunk by another)
    r = 2.35; u, v = GX + r * math.cos(math.radians(a)), GV + r * math.sin(math.radians(a)) * 1.02; t = L.T(*at(u, v), D + a - 90); f = t.small(); y = L.gy(t); hold(0.8); t.box('wood', -l / 2, l / 2, -0.17, 0.17, y + 0.38, y + 0.45, dim(WOOD, 0.95 + 0.1 * noise(i, 2)), 'b'); t.face('wood', [(-l / 2, -0.17, y + 0.38), (l / 2, -0.17, y + 0.38), (l / 2, 0, y + 0.26), (-l / 2, 0, y + 0.26)], 0x7a5f48, (0, -1, -0.6)); t.face('wood', [(-l / 2, 0.17, y + 0.38), (l / 2, 0.17, y + 0.38), (l / 2, 0, y + 0.26), (-l / 2, 0, y + 0.26)], 0x7a5f48, (0, 1, -0.6)); [t.lathe('wood', s * l * 0.33, 0, [(0.14, y - 0.03), (0.13, y + 0.3)], 0x8a6a4e, 7) for s in (-1, 1)]; hold(0.5); L.solid(t, -l / 2, l / 2, -0.17, 0.17, y + 0.45)
    if i == 1: [f.face('sheet', [(-0.6 + 0.15 * k, -0.19, y + 0.3), (-0.45 + 0.15 * k, -0.19, y + 0.3), (-0.45 + 0.15 * k, -0.18, y + 0.46), (-0.6 + 0.15 * k, -0.18, y + 0.46)], c, (0, -1, 0)) or f.face('sheet', [(-0.6 + 0.15 * k, -0.18, y + 0.46), (-0.45 + 0.15 * k, -0.18, y + 0.46), (-0.45 + 0.15 * k, 0.18, y + 0.46), (-0.6 + 0.15 * k, 0.18, y + 0.46)], c, (0, 0, 1)) for k, c in enumerate((ROSE, 0xf4f0e6, 0x5f9ea8, 0xf4f0e6, ROSE))]
    if i == 2: [f.lathe('paint', -0.3 + 0.14 * k, 0.02, [(0.033, y + 0.45), (0.033, y + 0.57)], (0x5fc9c4, 0xd9584f, 0xf0c23e)[k], 7) for k in range(3)]
    hold(1.0)
T = L.T(*at(GX - 2.9, GV - 2.1), WOODS - 24); F = T.small(); g = L.gy(T); T.box('wood', -0.04, 0.04, -0.04, 0.04, g - 0.2, g + 1.75, WOOD, 'b'); hold(0.7); F.box('wood', -0.72, 0.72, 0.03, 0.06, g + 1.22, g + 1.62, 0x7a5a7e, ''); hold(1.0); L.word(F, 0, 0.065, g + 1.35, 'GRILLIPAIKKA', 0.15, 0xfff1dc, keep=0.5); L.post(T, 0, 0, 0.08, 1.6)
F.lathe('metal', 0.42, 0.1, [(0.13, g), (0.16, g + 0.3)], RED, 10, cap=False); hold(0.6); F.lathe('paint', 0.42, 0.1, [(0.15, g + 0.25), (0.0, g + 0.3)], 0xd9c7a0, 8, cap=False); hold(1.0)          # (the bucket of sand)

# the pole: what one sees of the camp from the town, a neon car sideways on its tip for a weathercock
PU, PV = GX + 0.4, GV + 3.5; T = L.T(*at(PU, PV), STREET + 30); F = T.small(); g = L.gy(T); hold(0.6); T.lathe('wood', 0, 0, [(0.17, g - 0.3), (0.15, g + 0.5), (0.1, g + 9.0)], 0xa88a70, 8); L.S.post(*at(PU, PV), 0.25, g + 4); [T.bar('wood', (0.8 * math.cos(a), 0.8 * math.sin(a), g), (0, 0, g + 1.5), 0.07, 0.07, 0x8a6a4e, skip='az') for a in (0.4, 2.5, 4.6)]; hold(0.2)
for i in range(46): a = i * 0.72; y = g + 1.7 + i * 0.145; r = 0.16 - 0.0011 * i; F.lathe('lamp', r * math.cos(a), r * math.sin(a), [(0.0, y - 0.05), (0.035, y), (0.0, y + 0.05)], (0xffe2b0, 0xffb7d2, 0xffe2b0, 0xbff2ee)[i % 4], 4, cap=False)
hold(1.0); F.bar('metal', (-0.75, 0, g + 9.12), (0.75, 0, g + 9.12), 0.03, 0.03, STEEL); F.bar('metal', (0, -0.75, g + 9.12), (0, 0.75, g + 9.12), 0.03, 0.03, STEEL); T.lathe('metal', 0, 0, [(0.05, g + 9.0), (0.03, g + 9.6)], STEEL, 6)
W1 = L.T(*at(PU, PV), 0.0)                                          # (north, east, south and west, as a weathercock has them)
for t, d in (('P', 180), ('I', 270), ('E', 0), ('L', 90)): w = L.T(*at(PU, PV), d); L.word(w.small(), 0, 0.8, g + 9.02, t, 0.24, 0xfff1dc, 'lamp', lit=True, keep=0.2); L.word(w.small(), 0, 0.79, g + 9.02, t, 0.24, 0xfff1dc, 'lamp', lit=True, keep=0.2, back=True); w.small().bar('metal', (0, 0, g + 9.1), (0, 0.8, g + 9.1), 0.025, 0.025, STEEL)
P = lambda a, b: (0.1 + (a - 0.5) * 3.3, 0.0, g + 9.62 + b * 1.19); ring = lambda c, q, e0, e1, n: [P(c - q * math.cos(e0 + (e1 - e0) * i / n), 0.18 + 2.75 * q * math.sin(e0 + (e1 - e0) * i / n)) for i in range(n + 1)]
L.tube(T, [P(0.3, 0.2), P(0.7, 0.2)], PINK, 0.034); L.tube(T, [*ring(0.2, 0.1, math.pi, 0, 6), P(0, 0.2), P(0.02, 0.5), P(0.27, 0.57), P(0.42, 0.88), P(0.68, 0.88), P(0.85, 0.6), P(1, 0.56), P(1, 0.2), *ring(0.8, 0.1, math.pi, 0, 6)], PINK, 0.034)
L.tube(T, [P(0.91, 0.58), P(0.93, 0.8), P(0.87, 0.82), P(1.04, 0.84)], PINK, 0.028); [L.tube(T, ring(c, 0.07, 0, 2 * math.pi, 9), CYAN, 0.028) for c in (0.2, 0.8)]          # (a coupe with a wing on its boot, thick enough of tube to read from the town)
for i, (a, r) in enumerate(((1.62, 0.17), (2.0, 0.24), (2.45, 0.3))): L.tube(T, [(a + 0.28 + r * (1 - 0.12 * k) * math.cos(k * 0.75 + 2.6), 0, g + 9.72 + r * 0.8 + 0.06 * i + r * (1 - 0.12 * k) * math.sin(k * 0.75 + 2.6)) for k in range(8)], (0xf4f0ff, VIOLET, 0xf4f0ff)[i], 0.026)       # (its smoke)
L.halo(T, 0.3, -0.03, g + 10.2, 2.8, 1.4, PINK, 0.11); L.halo(L.T(*at(PU, PV), STREET + 210), -0.3, -0.03, g + 10.2, 2.8, 1.4, PINK, 0.11)
top = (*at(PU, PV), 8.7)
for u, v, h in ((-7.5, -14.6, 3.4), (-17.0, 7.0, 2.7), (12.6, -14.2, 2.8), (25.0, -12.4, 2.9), (-23.5, -14.0, 2.8), (36.6, -1.2, 2.8), (13.4, 8.8, 3.1)): L.lights([top, (*at(u, v), h)], 0, 0.7, posts=False, step=1.1, cols=(WARM, WARM, PINK, WARM, CYAN), glow=0.0)
L.pool(*at(PU, PV), 5.0, WARM, 0.3)

# ---- the night repair: the tent, the car on four stands, a lamp on three legs, what came out of it on a trolley; the sign about the hour, and the answer to it
x, z = at(14.2, 6.3); L.tent(x, z, WOODS, 4.6, 6.0, 0x3b3f58, AMBER, sides=(-1,), floor=0x55525f); L.car(*at(14.2, 5.7), WOODS + 1, 'e36d #ef5a1e', 0.42); T = L.T(*at(14.2, 5.7), WOODS + 1); F = T.small(); g = L.gy(T); hold(0.5)
for a in (-0.62, 0.62):
    for b in (-1.05, 1.0): F.lathe('paint', a, b, [(0.15, g + 0.01), (0.05, g + 0.3), (0.04, g + 0.5)], 0xd9584f, 4, cap=False); F.box('metal', a - 0.07, a + 0.07, b - 0.05, b + 0.05, g + 0.48, g + 0.53, STEEL, '')
hold(1.0); L.jack(*L.xz(T, 0.2, 2.9), WOODS + 60); q = L.T(*L.xz(T, -1.55, 0.6), WOODS + 82); f = q.small(); y = L.gy(q); hold(0.6); f.box('metal', -0.45, 0.4, -0.25, 0.25, y + 0.1, y + 0.16, 0x4f6f9a, ''); [f.lathe('metal', s * 0.36, e * 0.2, [(0.05, y), (0.05, y + 0.1)], DARK, 6) for s in (-1, 1) for e in (-1, 1)]; f.tube('metal', [(-0.35, 0, y + 0.4), (-0.12, 0, y + 0.4)], 0.23, 0xaab0b8, 10); f.tube('metal', [(-0.12, 0, y + 0.4), (0.2, 0, y + 0.36)], 0.15, 0x9aa1a8, 9); f.tube('metal', [(0.2, 0, y + 0.36), (0.42, 0, y + 0.35)], 0.08, 0x8d939b, 8); f.box('metal', -0.02, 0.05, -0.04, 0.04, y + 0.5, y + 0.68, 0xd9dce0, ''); hold(1.0)        # (the gearbox)
T = L.T(*at(11.0, 2.9), D - 40); F = T.small(); g = L.gy(T); [F.bar('metal', (0.42 * math.cos(a), 0.42 * math.sin(a), g), (0, 0, g + 0.8), 0.03, 0.03, 0xf0c23e, skip='az') for a in (0.3, 2.4, 4.5)]; F.bar('metal', (0, 0, g + 0.75), (0, 0, g + 1.7), 0.03, 0.03, 0xf0c23e, skip='az'); F.bar('metal', (-0.42, 0, g + 1.7), (0.42, 0, g + 1.7), 0.03, 0.03, 0xf0c23e, skip='z')
for s in (-1, 1): hold(0.5); F.box('metal', s * 0.28 - 0.14, s * 0.28 + 0.14, -0.05, 0.07, g + 1.62, g + 1.86, 0xf0c23e, ''); hold(0.12); F.face('lamp', [(s * 0.28 - 0.12, 0.075, g + 1.64), (s * 0.28 + 0.12, 0.075, g + 1.64), (s * 0.28 + 0.12, 0.075, g + 1.84), (s * 0.28 - 0.12, 0.075, g + 1.84)], 0xfff6df, (0, 1, 0), True); hold(1.0)
L.halo(T, 0, 0.1, g + 1.74, 0.9, 0.7, 0xfff0cf, 0.5); L.pool(*at(13.6, 4.6), 3.0, 0xfff0cf, 0.55, oval=1.3, deg=ON); L.S.post(*at(11.0, 2.9), 0.2, g + 1.8)
hold(0.4); w = [(11.0, 3.1), (10.6, 4.4), (10.9, 7.6), (9.4, 9.9), (7.4, 10.6), (PU + 0.4, PV - 0.1)]; F2 = O.small(); [F2.bar('paint', (*a, L.gy(O, *a) + 0.02), (*b, L.gy(O, *b) + 0.02), 0.022, 0.022, 0xe8793e, skip='az') for a, b in zip(w, w[1:])]; hold(1.0)                         # (its cable, to the pole's own socket)
T = L.T(*at(9.4, 2.9), WOODS + 14); F = T.small(); g = L.gy(T); T.box('metal', -0.03, 0.03, -0.03, 0.03, g - 0.2, g + 2.0, STEEL, 'b'); hold(0.6); T.box('metal', -0.5, 0.5, 0.03, 0.05, g + 1.3, g + 2.0, 0x4a5f8a, ''); hold(1.0); L.word(F, 0, 0.055, g + 1.74, 'HILJAISUUS', 0.13, WHITE, keep=0.4); L.word(F, 0, 0.055, g + 1.42, '22–08', 0.23, WHITE, keep=0.4); L.post(T, 0, 0, 0.08, 1.9)
hold(0.8); F.face('sheet', [(-0.42, 0.075, g + 0.86), (0.4, 0.075, g + 0.9), (0.41, 0.09, g + 1.27), (-0.41, 0.09, g + 1.24)], 0xc79f6e, (0, 1, 0)); hold(1.0); L.word(F, 0, 0.1, g + 1.09, 'VIELÄ', 0.1, 0x33343b, keep=0.4); L.word(F, 0, 0.1, g + 0.94, '5 MIN', 0.12, 0xb0302a, keep=0.4)
L.rims(*at(17.4, 2.7), 0, 4, 0xe7c25a, 5); L.tyres(*at(18.0, 3.4), 3); L.cans(*at(17.5, 4.2), D, 2)

T, g = alcove(21.6, 7.2, ON, 0xf1ece2, 0xf0cf86, 0xd97f5c, ROSE, (1, 1, 1, 0), awn=(0xf0cf86, 0xf3efe4, 0xe3a45c), cover=False); y = table(T, -0.6, 2.4); lantern(T, -0.4, 2.4, y); mug(T.small(), -0.9, 2.3, y, AMBER); L.chair(*L.xz(T, -1.5, 2.6), ON + 30, 0x6f8f72); L.chair(*L.xz(T, 0.3, 2.7), ON - 30, 0x8d6fb8)

# ---- three small houses at the lane's beginning, and small lamps on stakes along both its sides
for i, c in enumerate((ROSE, BUTTER, MINT)):
    T = L.T(*at(-33.6, -10.4 + 1.5 * i), ON + 3 * (i - 1)); F = T.small(); g = L.gy(T); hold(0.6); T.box('paint', -0.55, 0.55, -0.55, 0.55, g - 0.05, g + 2.1, c, 'b'); shell(T, [(-0.58, g + 2.1), (0.58, g + 2.1), (0.5, g + 2.28), (0.25, g + 2.38), (-0.25, g + 2.38), (-0.5, g + 2.28)], 0.58, 0xf3efe4, 0.06, 'paint'); T.box('paint', -0.42, 0.42, 0.55, 0.575, g + 0.1, g + 2.0, mixed(c, 0xffffff, 0.35), 'n'); F.box('metal', 0.27, 0.36, 0.575, 0.6, g + 0.98, g + 1.1, (0x6fae7a, 0xd9584f, 0x6fae7a)[i], 'n'); [F.box('paint', -0.3, 0.3, 0.576, 0.58, g + 1.72 + 0.07 * k, g + 1.75 + 0.07 * k, dim(c, 0.6), 'n') for k in range(3)]; F.lathe('paint', -0.38, -0.38, [(0.05, g + 2.1), (0.05, g + 2.65)], 0xd9d7d2, 6); hold(1.0); L.solid(T, -0.58, 0.58, -0.58, 0.6, g + 2.3)
L.pool(*at(-31.9, -8.9), 2.0, COOL, 0.3); L.neon(L.T(*at(-33.0, -8.9), ON), 0, 0.05, L.gy(O, -33, -8.9) + 2.45, 'WC', 0.34, CYAN, halo=0.2)
F = O.small()
for i in range(10):
    for v in (-4.6, 2.5):
        u = -27.5 + 6.1 * i + (1.6 if v > 0 else 0)
        if (v > 0 and u < -18.5) or u > 28: continue
        y = L.gy(O, u, v); F.lathe('metal', u, v, [(0.018, y - 0.05), (0.018, y + 0.34)], DARK, 4); hold(0.15); F.lathe('lamp', u, v, [(0.045, y + 0.34), (0.05, y + 0.43)], (0xfff0c8, 0xffc9dc)[i % 2], 6, cap=False); hold(1.0); F.lathe('metal', u, v, [(0.07, y + 0.43), (0.0, y + 0.49)], DARK, 6, cap=False); L.pool(*at(u, v), 0.9, WARM, 0.4, n=8)

# ---- those who came by car alone: a second row by the trees, two by the way in, and how one of them came and another left for the shop
car(33.2, -11.0, STREET + 5, 'hiace #9a6a3c'); car(-9.4, -19.4, STREET + 9, 'e36 #e9e9e6'); car(11.2, -19.7, STREET - 6, 'v940 #5a1418'); car(-31.6, 9.0, WOODS + 6, 'passat grey'); car(-34.7, 9.6, WOODS - 7, 's14 #eeeeea')
T = L.T(*at(-33.2, 5.7), WOODS); F = T.small(); lantern(T, 0.0, 0.3, L.gy(T, 0, 0.3) + 0.36); L.cooler(*L.xz(T, 0, 0.3), WOODS + 8, 0xd97a5c); L.chair(*L.xz(T, -0.8, 0.1), WOODS - 26, 0x5f9ea8); L.chair(*L.xz(T, 0.85, 0.15), WOODS + 32, 0x8d6fb8); L.pool(*L.xz(T, 0, 0.3), 1.6, WARM, 0.42)          # (come late, a nightcap before the lane)
[L.skid([at(-12 - (11.8 + e) * math.cos(a), 13 - (14 + e) * math.sin(a)) for a in (0.1 * i for i in range(1, 16))], dark=0.4) for e in (-0.72, 0.72)]; L.burn(at(27.4, 5.5), at(31.8, 15.5), -1.4)
L.done()
