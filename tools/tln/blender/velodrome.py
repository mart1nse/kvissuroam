"""The Pirita velodrome's buildings and furniture (Martin, 22 Dec 2026: "first up - focus on the velodrome and its
elements"), seen only behind ?city=tallinn&fin=1 until he says so.

    /path/to/python-with-bpy tools/tln/blender/velodrome.py        (pip install bpy==5.3.1 in a Python 3.13 venv; a minute)

In the oval's own frame (src/world/tln/velodroom.js: u along, v across towards the main building) and at the map's own
heights. Sizes: the Land Board's laser scans of 2020 and 2024 (roof 13.8 at its front edge v 48.2 to 13.1 at the back v
59.9; tower 20.9 to 20.5; the terrace's rows 0.42 m high and 0.8 deep from v 41.5) and its air photos of 2023 and 2024.
The terrace follows the oval's edge as the game's own slope there does (what a car drives up is velodroom.js's and stays).
Writes public/data/tln/bake/velodrome.bin.
"""
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy                                    # (before bmesh: it brings it)
import bmesh
from parts import PAINT, Kit, dim, facade, mixed, opening, write

# ---- the oval, as velodroom.js has it
IN, OUT, FIELD = (58.7, 30.6, 3.26), (71.8, 40.8, 2.86), 5.05
se = lambda t, q: (abs(math.cos(t) / q[0]) ** q[2] + abs(math.sin(t) / q[1]) ** q[2]) ** (-1 / q[2])
def smooth(a, b, x): t = min(1, max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def rim(u, sv):
    """The top of the banking at u on side sv (its height on the map)."""
    v = edge(u, sv); t = math.atan2(v, u)
    return FIELD + 0.06 + 1.9 + 2.7 * smooth(0.45, 0.92, abs(math.cos(t)) * se(t, IN) / IN[0])
def edge(u, sv): return sv * OUT[1] * max(0, 1 - abs(u / OUT[0]) ** OUT[2]) ** (1 / OUT[2])
def way(u, sv):
    a, b, n = OUT; v = edge(u, sv)
    gu, gv = n * abs(u) ** (n - 1) / a ** n * (1 if u > 0 else -1), n * abs(v) ** (n - 1) / b ** n * sv
    l = math.hypot(gu, gv); return gu / l, gv / l
def off(u, sv, d):
    """A point d metres past the edge at u."""
    n = way(u, sv); return u + n[0] * d, edge(u, sv) + n[1] * d

WHITE, PLINTH, GREEN, FRAME = 0xe9e7e2, 0xbdbab4, 0x5f9474, 0xdfe4de
CONC, CONC_OLD, CONC_DARK = 0xb4b0a8, 0x9c9890, 0x86827b
FELT, FELT_OLD, STEEL, GLASS = 0x9a9ca1, 0x85827c, 0xb9bcc0, 0x50687c
WALK, TREAD, RISE = 1.3, 0.8, 0.42          # (the walkway before the first row; a row's depth and height: velodroom.js stand())


def terrace(k, sv, u0, u1, rows, gaps, slot=None, wear=0.0):
    """A stand's concrete: `rows` steps up from the walkway, following the edge; gaps: [(from, to)] the stairs between
    the seats' blocks (a half step on each row); slot: (from, to, rows) left open for a way in."""
    cuts = sorted({u0, u1, *[u0 + (u1 - u0) * i / round((u1 - u0) / 2.4) for i in range(1, round((u1 - u0) / 2.4))], *(slot[:2] if slot else ())})
    top = lambda u, r: rim(u, sv) - 0.7 + RISE * r
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        if b - a < 0.02: continue
        inslot = slot and slot[0] - 0.01 < (a + b) / 2 < slot[1]
        for r in range(rows):
            if inslot and r < slot[2]: continue
            d0, d1 = WALK + TREAD * r, WALK + TREAD * (r + 1)
            c = dim([CONC, CONC_OLD, CONC][(i * 3 + r * 2) % 3], 1 - wear + 0.05 * math.sin(i * 2.1 + r * 1.3))
            A, B, C, D = off(a, sv, d0), off(b, sv, d0), off(b, sv, d1), off(a, sv, d1)
            ya, yb = top(a, r), top(b, r)
            k.face('concrete', [(*A, ya), (*B, yb), (*C, yb), (*D, ya)], c, (0, 0, 1))
            foot = -0.75 if r == 0 else -RISE
            n = way((a + b) / 2, sv)
            if not (inslot and r == slot[2]): k.face('concrete', [(*A, ya + foot), (*B, yb + foot), (*B, yb), (*A, ya)], dim(c, 0.9), (-n[0], -n[1], 0))
            # the slab's worn nose: a pale strip along its edge
            if r:
                A2, B2 = off(a, sv, d0 + 0.05), off(b, sv, d0 + 0.05)
                k.face('concrete', [(*A, ya + 0.004), (*B, yb + 0.004), (*B2, yb + 0.004), (*A2, ya + 0.004)], dim(c, 1.1), (0, 0, 1))
    for a, b in gaps:
        for r in range(rows - 1):
            if slot and slot[0] - 0.3 < (a + b) / 2 < slot[1] + 0.3 and r < slot[2]: continue
            m = (a + b) / 2; d1 = WALK + TREAD * (r + 1); y = top(m, r)
            n = way(m, sv); s = (-n[1], n[0]); w = (b - a) / 2 - 0.03
            q = off(m, sv, d1 - 0.2)
            pt = lambda x, z: (q[0] + s[0] * x + n[0] * z, q[1] + s[1] * x + n[1] * z)
            P = [pt(-w, -0.2), pt(w, -0.2), pt(w, 0.2), pt(-w, 0.2)]
            k.face('concrete', [(*p, y + RISE / 2) for p in P], CONC_OLD, (0, 0, 1))
            k.face('concrete', [(*P[0], y), (*P[1], y), (*P[1], y + RISE / 2), (*P[0], y + RISE / 2)], dim(CONC_OLD, 0.9), (-n[0], -n[1], 0))
            for (x, p, z) in ((-1, 0, 3), (1, 1, 2)):
                k.face('concrete', [(*P[p], y), (*P[z], y), (*P[z], y + RISE / 2), (*P[p], y + RISE / 2)], dim(CONC_OLD, 0.88), (s[0] * x, s[1] * x, 0))


# the main stand's blocks of seats along u, and the stairs between them (the air photo of 2023; the game's slope runs from
# -26 to 31, so the terrace does)
E0, E1 = -26.0, 31.0
E_BLOCKS = [(-24.4, -20.4), (-19.4, -11.8), (-10.8, -0.1), (3.7, 13.7), (14.7, 22.6), (23.6, 28.4)]
SLOT = (0.4, 3.2, 6)
E_GAPS = [(-20.4, -19.4), (-11.8, -10.8), (13.7, 14.7), (22.6, 23.6)]
W0, W1 = -38.0, 41.0
W_BLOCKS = [(-37.5, -24, 'w'), (-22.8, -6, 'b'), (-4.8, 12, 'b'), (13.2, 28, 'b'), (29.2, 40.5, 'w')]
W_GAPS = [(-24, -22.8), (-6, -4.8), (12, 13.2), (28, 29.2)]

GF = 49.3                                    # the glass front's line (v)


def grandstand():
    k = Kit(y0=0.0)
    terrace(k, 1, E0, E1, 8, E_GAPS, SLOT, 0.06)
    land = lambda u: rim(u, 1) - 0.7 + RISE * 8                                   # the landing before the glass
    n = 24
    for i in range(n):
        a, b = E0 + (E1 - E0) * i / n, E0 + (E1 - E0) * (i + 1) / n
        A, B = off(a, 1, WALK + TREAD * 8), off(b, 1, WALK + TREAD * 8)
        nn = way((a + b) / 2, 1); at = lambda u: (u + way(u, 1)[0] * (GF - edge(u, 1)) / way(u, 1)[1], GF + 0.02)
        if A[1] < GF: k.face('concrete', [(*A, land(a)), (*B, land(b)), (*at(b), land(b)), (*at(a), land(a))], CONC_OLD, (0, 0, 1))
        k.face('concrete', [(*A, land(a) - RISE), (*B, land(b) - RISE), (*B, land(b)), (*A, land(a))], CONC_DARK, (-nn[0], -nn[1], 0))
    # ---- the way in under the seats: white walls, a floor at the walkway's height, a glass door, a kerb and a rail over it
    s0, s1, r = SLOT; d1 = WALK + TREAD * r; m = (s0 + s1) / 2; fl = rim(m, 1) - 0.72
    F, Bk = off(m, 1, WALK - 0.2)[1], off(m, 1, d1)[1]
    k.face('concrete', [(s0, F, fl), (s1, F, fl), (s1, Bk, fl), (s0, Bk, fl)], CONC_DARK, (0, 0, 1))
    tp = lambda v: fl + 0.35 + max(0, (v - F - 0.2)) * RISE / TREAD + 0.25
    for u, o in ((s0, 1), (s1, -1)):
        for i in range(6):                                                      # (in bays: the light falls off into it)
            va, vb = F + (Bk - F) * i / 6, F + (Bk - F) * (i + 1) / 6
            k.face('plaster', [(u, va, fl - 0.02), (u, vb, fl - 0.02), (u, vb, tp(vb)), (u, va, tp(va))], lambda a, b, y: dim(WHITE, 0.86 if y < fl + 0.3 else 0.98), (o, 0, 0))
        w = u - o * 0.16
        k.face('plaster', [(w, F, fl - 0.4), (w, Bk, tp(Bk) - 0.35), (w, Bk, tp(Bk)), (w, F, tp(F))], dim(WHITE, 0.95), (-o, 0, 0))
        k.face('concrete', [(u, F, tp(F)), (w, F, tp(F)), (w, Bk, tp(Bk)), (u, Bk, tp(Bk))], CONC, (0, 0, 1))
        k.face('plaster', [(u, F, fl - 0.4), (w, F, fl - 0.4), (w, F, tp(F)), (u, F, tp(F))], WHITE, (0, -1, 0))
        h = (u + w) / 2
        k.bar('metal', (h, F + 0.1, tp(F) + 0.32), (h, Bk, tp(Bk) + 0.32), 0.045, 0.045, STEEL)
        for i in range(4): v = F + 0.15 + (Bk - F - 0.2) * i / 3; k.bar('metal', (h, v, tp(v)), (h, v, tp(v) + 0.32), 0.035, 0.035, STEEL, 'az')
    head = tp(Bk)
    facade(k, (s1, Bk), (s0, Bk), (0, -1), fl, head, [opening(0.25, s1 - s0 - 0.25, fl + 0.02, fl + 2.15, nx=2, ny=1, frame=0xd9dcd8, depth=0.2)], WHITE, yg=fl)
    k.box('concrete', s0 - 0.16, s1 + 0.16, Bk, Bk + 0.18, head - 0.02, head + 0.1, CONC)
    k.bar('metal', (s0, Bk + 0.09, head + 0.42), (s1, Bk + 0.09, head + 0.42), 0.045, 0.045, STEEL)
    for u in (s0, m, s1): k.bar('metal', (u, Bk + 0.09, head + 0.1), (u, Bk + 0.09, head + 0.42), 0.035, 0.035, STEEL, 'az')
    # ---- the stand's end walls: white, sloping up with the rows (square to the oval's edge, as the rows' ends are), a grey coping
    for u, o in ((E0, -1), (E1, 1)):
        n = way(u, 1); e0 = (GF - edge(u, 1)) / n[1]
        P = lambda d, w: (u + n[0] * d + n[1] * o * w, edge(u, 1) + n[1] * d - n[0] * o * w)       # (d past the edge, w out of the stand)
        O = (n[1] * o, -n[0] * o)
        prof = [(0.7, rim(u, 1) - 0.25), (WALK + 0.2, rim(u, 1) - 0.05), (WALK + TREAD * 8, land(u) + 0.6), (e0, land(u) + 0.6)]
        for i in range(3):
            (da, ya), (db, yb) = prof[i], prof[i + 1]
            for y0, y1a, y1b in ((4.9, min(ya, 6.6), 6.6), (min(ya, 6.6), ya, yb)):
                k.face('plaster', [(*P(da, 0.3), y0), (*P(db, 0.3), 4.9 if y0 < 5 else 6.6), (*P(db, 0.3), y1b), (*P(da, 0.3), y1a)],
                       lambda a, b, y: dim(PLINTH, 0.92) if y < 5.5 else dim(WHITE, 0.92 if y < 6.7 else 1), (*O, 0))
            k.face('plaster', [(*P(da, 0), ya - 0.7), (*P(db, 0), yb - 1.1), (*P(db, 0), yb), (*P(da, 0), ya)], dim(WHITE, 0.94), (-O[0], -O[1], 0))
            A, B, C, D = P(da, -0.04), P(da, 0.34), P(db, 0.34), P(db, -0.04)
            k.face('concrete', [(*A, ya + 0.07), (*B, ya + 0.07), (*C, yb + 0.07), (*D, yb + 0.07)], CONC_OLD, (0, 0, 1))
            k.face('concrete', [(*B, ya), (*C, yb), (*C, yb + 0.07), (*B, ya + 0.07)], CONC_OLD, (*O, 0))
            k.face('concrete', [(*A, ya), (*D, yb), (*D, yb + 0.07), (*A, ya + 0.07)], CONC_OLD, (-O[0], -O[1], 0))
        da, ya = prof[0]
        k.face('plaster', [(*P(da, 0), 4.9), (*P(da, 0.3), 4.9), (*P(da, 0.3), ya), (*P(da, 0), ya)], WHITE, (-n[0], -n[1], 0))

    # ---- the glass front: a low wall, panes a metre wide in three rows between slim posts, a double door by the way in
    L0, L1, base, sill, head = -25.6, 22.2, 9.35, 9.95, 13.2
    door = (3.55, 5.35)
    k.face('plaster', [(L0, GF, base), (door[0], GF, base), (door[0], GF, sill), (L0, GF, sill)], dim(WHITE, 0.9), (0, -1, 0))
    k.face('plaster', [(door[1], GF, base), (L1, GF, base), (L1, GF, sill), (door[1], GF, sill)], dim(WHITE, 0.9), (0, -1, 0))
    k.box('metal', L0, door[0], GF - 0.08, GF, sill - 0.04, sill, GREEN, skip='sb'); k.box('metal', door[1], L1, GF - 0.08, GF, sill - 0.04, sill, GREEN, skip='sb')
    ys = [sill, 11.0, 12.1, head]
    def panes(a, b, lo):
        nb = max(1, round((b - a) / 1.02))
        for i in range(nb):
            x0, x1 = a + (b - a) * i / nb, a + (b - a) * (i + 1) / nb
            for j in range(3):
                y0 = lo if j == 0 else ys[j]
                # (each pane its own shade: some with a blind or a lit room's grey behind)
                g = dim(GLASS, 0.82 + 0.1 * ((i * 7 + j * 5) % 5) / 2)
                k.face('glass', [(x0, GF + 0.1, y0), (x1, GF + 0.1, y0), (x1, GF + 0.1, ys[j + 1]), (x0, GF + 0.1, ys[j + 1])], g, (0, -1, 0))
            if i: k.box('metal', x0 - 0.035, x0 + 0.035, GF - 0.02, GF + 0.1, lo, head, FRAME, skip='sbt')
        for y in ys[1:3]: k.box('metal', a, b, GF, GF + 0.1, y - 0.03, y + 0.03, FRAME, skip='swe')
        for y0, y1 in ((lo, lo + 0.07), (head - 0.08, head)): k.box('metal', a, b, GF - 0.01, GF + 0.1, y0, y1, FRAME, skip='swe')
    panes(L0, door[0] - 0.09, sill); panes(door[1] + 0.09, L1, sill)
    panes(*door, base + 0.02)
    for u in (*door, L0, L1): k.box('plaster', u - 0.1, u + 0.1, GF - 0.1, GF + 0.12, base, head, WHITE, skip='sbt')
    k.face('plaster', [(-29.5, GF, head - 0.01), (28.0, GF, head - 0.01), (28.0, GF, 13.6), (-29.5, GF, 13.6)], dim(WHITE, 0.94), (0, -1, 0))        # the lintel up to the roof
    # the white stretch towards the tower with its round window
    pu, py, pr = 25.0, 11.55, 0.8
    seg = 20; ring = [(pu + pr * math.cos(2 * math.pi * i / seg), py + pr * math.sin(2 * math.pi * i / seg)) for i in range(seg)]
    X0, X1, Y0, Y1 = L1, 28.0, base, head
    def rect(a):                                                             # (where the way out from the round window meets the wall's edge)
        c, s = math.cos(a), math.sin(a)
        t = min(((X1 - pu) / c if c > 1e-6 else (X0 - pu) / c if c < -1e-6 else 1e9), ((Y1 - py) / s if s > 1e-6 else (Y0 - py) / s if s < -1e-6 else 1e9))
        return pu + c * t, py + s * t
    marks = sorted({*[2 * math.pi * i / seg for i in range(seg)], *[math.atan2(y - py, x - pu) % (2 * math.pi) for x in (X0, X1) for y in (Y0, Y1)]})
    for i in range(len(marks)):
        a, b = marks[i], marks[(i + 1) % len(marks)] + (2 * math.pi if i == len(marks) - 1 else 0)
        pa, pb = (pu + pr * math.cos(a), py + pr * math.sin(a)), (pu + pr * math.cos(b), py + pr * math.sin(b))
        qa, qb = rect(a), rect(b)
        k.face('plaster', [(pa[0], GF, pa[1]), (pb[0], GF, pb[1]), (qb[0], GF, qb[1]), (qa[0], GF, qa[1])], WHITE, (0, -1, 0))
        k.face('metal', [(pa[0], GF, pa[1]), (pb[0], GF, pb[1]), (pb[0], GF + 0.16, pb[1]), (pa[0], GF + 0.16, pa[1])], GREEN, (pu - pa[0], 0, py - pa[1]))
    for i in range(1, seg - 1): k.face('glass', [(ring[0][0], GF + 0.16, ring[0][1]), (ring[i][0], GF + 0.16, ring[i][1]), (ring[i + 1][0], GF + 0.16, ring[i + 1][1])], GLASS, (0, -1, 0))
    k.box('metal', pu - 0.03, pu + 0.03, GF + 0.08, GF + 0.15, py - pr, py + pr, FRAME, skip='sbt'); k.box('metal', pu - pr, pu + pr, GF + 0.08, GF + 0.15, py - 0.03, py + 0.03, FRAME, skip='swe')
    # the south corner: open under the roof, a parapet, a slim pillar, the glass side of the hall behind it
    S = -29.5
    for p, q, o in (((S, 48.7), (L0 - 0.1, 48.7), (0, -1)), ((S, 53.0), (S, 48.7), (-1, 0))): facade(k, p, q, o, 4.9, 9.52, [], WHITE, yg=6.2)
    k.face('concrete', [(S, 48.7, 9.5), (L0 - 0.1, 48.7, 9.5), (L0 - 0.1, 53.0, 9.5), (S, 53.0, 9.5)], CONC_OLD, (0, 0, 1))
    for (a, b, c, d) in ((S, S + 0.16, 48.7, 53.0), (S, L0 - 0.1, 48.7, 48.86)): k.box('plaster', a, b, c, d, 9.5, 10.45, WHITE); k.box('concrete', a - 0.03, b + 0.03, c - 0.03, d + 0.03, 10.45, 10.51, CONC_OLD)
    k.box('plaster', S + 0.02, S + 0.32, 48.72, 49.02, 10.51, 13.4, WHITE)
    facade(k, (L0 - 0.1, GF), (L0 - 0.1, 53.0), (-1, 0), 9.5, 13.3, [opening(0.3, 3.4, 9.95, 12.9, nx=3, ny=2, frame=FRAME, sill=GREEN)], WHITE, yg=9.5)
    facade(k, (S, 53.0), (L0 - 0.1, 53.0), (0, -1), 9.5, 13.3, [opening(1.2, 2.2, 9.52, 11.7, frame=FRAME, door=0x8e9a94, panel=0.45)], WHITE, yg=9.5)

    # ---- the south end wall: the big window, the shop's door and its window under a yellow board, the club's logo (the game's own paint)
    facade(k, (S, 59.9), (S, 53.0), (-1, 0), 4.9, 13.0, [
        opening(3.6, 6.4, 9.9, 12.4, nx=3, ny=2, frame=FRAME, sill=GREEN), opening(3.4, 4.4, 6.55, 8.75, frame=0x59636b, door=0x4c565e, panel=0.35, depth=0.2),
        opening(4.75, 5.65, 7.1, 8.6, nx=1, frame=0x59636b, sill=PLINTH)], WHITE, yg=6.5)
    k.box('metal', S - 0.12, S, 54.1, 56.7, 8.95, 9.45, 0xd9c27c, skip='be')
    # ---- the back: two storeys, windows in pairs on green sills, pipes, bushes' height of dirt
    opens, bays = [], 15
    for i in range(bays):
        c = 1.9 + i * (S * -1 + 22.6) / bays; u = 22.6 - c                      # (along the wall from its north end, u falling)
        big = 0.95 if i % 5 != 2 else 0.6
        opens.append(opening(c - big, c + big, 10.55, 12.1, nx=2 if big > 0.8 else 1, frame=FRAME, sill=GREEN))
        if not -13.5 < u < 0.4 or i % 2: opens.append(opening(c - 0.7, c + 0.7, 7.75, 8.75, nx=2, frame=FRAME, sill=GREEN))
    cdoor = 22.6 + 8.6
    opens = [o for o in opens if not (o['y0'] < 9 and o['s0'] < cdoor + 1.6 and o['s1'] > cdoor - 1.3)]
    opens.append(opening(cdoor - 1.0, cdoor + 1.0, 6.75, 9.0, nx=2, frame=0xd9dcd8, door=0x7f9a8c, panel=0.3, depth=0.25))
    facade(k, (22.6, 59.9), (S, 59.9), (0, 1), 5.8, 13.0, opens, WHITE, yg=6.75)
    k.box('concrete', S - 0.03, 22.6, 59.9, 59.95, 5.8, 7.0, PLINTH, skip='nb')
    for u in (22.3, 9.2, -5.2, -16.9, -29.2):
        k.tube('metal', [(u, 60.02, 6.8), (u, 60.02, 12.7), (u, 60.35, 13.0)], 0.055, 0xb3b6ba)
        for y in (8.2, 10.1, 11.9): k.box('metal', u - 0.08, u + 0.08, 59.9, 60.08, y, y + 0.05, 0x9a9ea3, skip='nb')
    # the green canopy at the entrance: a wedge out from the wall to a post, falling outwards
    A, B, C = (0.0, 59.9), (-13.0, 59.9), (-12.4, 62.7)
    ya, yc = 9.75, 9.15
    k.face('metal', [(*A, ya), (*B, ya), (*C, yc)], GREEN, (0, 0, 1)); k.face('metal', [(*A, ya - 0.16), (*B, ya - 0.16), (*C, yc - 0.16)], dim(WHITE, 0.85), (0, 0, -1))
    for p, q, yp, yq, o in ((A, C, ya, yc, (0.2, 1, 0)), (B, C, ya, yc, (-1, 0.1, 0))): k.face('metal', [(*p, yp - 0.16), (*q, yq - 0.16), (*q, yq), (*p, yp)], dim(GREEN, 0.9), o)
    for i in range(1, 9):                                                    # (its sheets' seams)
        u = -13 + i * 1.44; t = (u + 13) / 13; e = 2.8 * (1 - t) * 0.96
        k.bar('metal', (u, 59.95, ya + 0.015), (u, 59.9 + e, ya - (ya - yc) * e / 2.8 + 0.015), 0.04, 0.03, dim(GREEN, 0.88), 'az')
    k.box('plaster', -12.75, -12.4, 62.2, 62.55, 6.4, 9.1, WHITE)
    k.box('concrete', cdoor * -1 + 22.6 - 1.8, cdoor * -1 + 22.6 + 1.8, 59.9, 61.2, 6.4, 6.92, CONC, skip='nb'); k.box('concrete', cdoor * -1 + 22.6 - 2.1, cdoor * -1 + 22.6 + 2.1, 61.2, 61.5, 6.4, 6.84, CONC_OLD, skip='nb')
    # ---- the corner by the tower: the hall's end, the low annex under a green lean-to roof
    facade(k, (22.6, 57.2), (22.6, 59.9), (1, 0), 9.0, 13.0, [], WHITE)
    facade(k, (28.0, 57.2), (22.6, 57.2), (0, 1), 9.0, 13.1, [opening(1.2, 2.4, 10.7, 11.9, nx=2, frame=FRAME, sill=GREEN)], WHITE, yg=9.4)
    facade(k, (27.9, 60.1), (22.6, 60.1), (0, 1), 5.8, 9.2, [opening(1.0, 2.0, 6.75, 8.8, frame=0xd9dcd8, door=0x7f9a8c, panel=0.4), opening(3.0, 4.4, 7.7, 8.6, nx=2, frame=FRAME, sill=GREEN)], WHITE, yg=6.7)
    facade(k, (27.9, 58.6), (27.9, 60.1), (1, 0), 5.8, 9.2, [], WHITE, yg=6.7)
    k.face('metal', [(22.45, 57.2, 9.85), (28.0, 57.2, 9.85), (28.1, 60.4, 9.3), (22.45, 60.4, 9.3)], GREEN, (0, 0.2, 1))
    k.face('metal', [(22.45, 60.4, 9.12), (28.1, 60.4, 9.12), (28.1, 60.4, 9.3), (22.45, 60.4, 9.3)], dim(GREEN, 0.85), (0, 1, 0))
    k.face('metal', [(28.1, 57.2, 9.67), (28.1, 60.4, 9.12), (28.1, 60.4, 9.3), (28.1, 57.2, 9.85)], dim(GREEN, 0.85), (1, 0, 0))
    k.face('metal', [(22.45, 57.2, 9.67), (22.45, 60.4, 9.12), (22.45, 60.4, 9.3), (22.45, 57.2, 9.85)], dim(GREEN, 0.85), (-1, 0, 0))
    for i in range(1, 8): u = 22.45 + i * 0.7; k.bar('metal', (u, 57.25, 9.865), (u, 60.38, 9.318), 0.035, 0.03, dim(GREEN, 0.88), 'az')

    # ---- the roof: one plane from 13.8 over the seats to 13.1 at the back, the new membrane on its front half, old strips behind
    R0, R1, V0, V1, V2 = -30.0, 28.0, 48.15, 53.6, 60.4
    top = lambda v: 13.82 - (v - V0) * 0.72 / (59.9 - V0)
    n = 16
    for i in range(n):
        a, b = R0 + (R1 - R0) * i / n, R0 + (R1 - R0) * (i + 1) / n
        k.face('concrete', [(a, V0, top(V0)), (b, V0, top(V0)), (b, V1, top(V1)), (a, V1, top(V1))], dim(FELT, 0.98 + 0.03 * math.sin(i * 2.7)), (0, 0, 1))
        for j in range(2):                                                  # (the old felt's strips run down the slope)
            x0, x1 = a + (b - a) * j / 2, a + (b - a) * (j + 1) / 2
            e = V2 if x1 <= 22.7 else 57.5
            cc = mixed(FELT_OLD, FELT, 0.15 + 0.3 * (((i * 2 + j) * 7) % 5) / 4)
            k.face('concrete', [(x0, V1, top(V1) - 0.01), (x1, V1, top(V1) - 0.01), (x1, e, top(e)), (x0, e, top(e))], lambda u, v, y, cc=cc: dim(cc, 1 if v < 55 else 0.93), (0, 0, 1))
            k.box('concrete', x0 - 0.03, x0 + 0.03, V1, e, top(e) - 0.4, top(e) + 0.001, dim(FELT_OLD, 0.8), skip='bnswet')
    def eave(p, q, o, h=0.26, c=GREEN):                                      # a fascia board along an edge of the roof, white under it
        k.face('metal', [(*p, top(p[1]) - h), (*q, top(q[1]) - h), (*q, top(q[1]) + 0.03), (*p, top(p[1]) + 0.03)], c, o)
    eave((R0, V0), (R1, V0), (0, -1, 0), 0.34, 0x6d7177); eave((R0, V0), (R0, V2), (-1, 0, 0)); eave((R0, V2), (22.7, V2), (0, 1, 0)); eave((22.7, V2), (22.7, 57.5), (1, 0, 0)); eave((22.7, 57.5), (R1, 57.5), (0, 1, 0)); eave((R1, V0), (R1, 57.5), (1, 0, 0))
    for (a, b, c, d) in ((R0, R1, V0, GF + 0.3), (R0, S + 0.05, GF, V2), (S, 22.7, 59.85, V2), (22.6, R1, 57.1, 57.5), (S, L0, GF, 53.1)):
        k.face('plaster', [(a, c, top(c) - 0.3), (b, c, top(c) - 0.3), (b, d, top(d) - 0.3), (a, d, top(d) - 0.3)], dim(WHITE, 0.93), (0, 0, -1))
    # the green ventilators: a rounded hood on a low box
    for u, v, along in ((21.4, 56.3, 1), (-2.6, 55.6, 1), (-11.4, 55.4, 1), (-25.3, 54.6, 1)):
        w, h, l = 0.42, 0.62, 0.85; y = top(v) - 0.05
        arc = [(v - w, y)] + [(v - w * math.cos(math.pi * i / 6), y + h * 0.45 + h * 0.55 * math.sin(math.pi * i / 6)) for i in range(7)] + [(v + w, y)]
        for i in range(len(arc) - 1):
            (va, ya_), (vb, yb_) = arc[i], arc[i + 1]
            k.face('metal', [(u - l, va, ya_), (u + l, va, ya_), (u + l, vb, yb_), (u - l, vb, yb_)], GREEN, (0, (va + vb) / 2 - v, (ya_ + yb_) / 2 - y - 0.1))
        for x, o in ((u - l, -1), (u + l, 1)):
            for i in range(1, len(arc) - 1): k.face('metal', [(x, *arc[0]), (x, *arc[i]), (x, *arc[i + 1])], dim(GREEN, 0.85), (o, 0, 0))
    for u, v in ((17.5, 54.6), (8.4, 54.2), (0.6, 54.0), (-7.6, 53.9), (-15.8, 53.8), (-21.7, 53.7)):
        k.lathe('metal', u, v, [(0.06, top(v) - 0.05), (0.06, top(v) + 0.42), (0.13, top(v) + 0.44), (0.13, top(v) + 0.56), (0.02, top(v) + 0.62)], 0x4b4e52, 6)
    # four small floodlights on brackets at the roof's front edge
    for u in (19.5, 7.0, -7.5, -19.0):
        k.bar('metal', (u, V0 + 0.3, top(V0) + 0.02), (u, V0 - 0.25, top(V0) + 0.22), 0.05, 0.05, STEEL)
        k.box('metal', u - 0.24, u + 0.24, V0 - 0.42, V0 - 0.2, top(V0) + 0.06, top(V0) + 0.3, 0xe3e4e2, skip='')
        k.face('metal', [(u - 0.2, V0 - 0.43, top(V0) + 0.09), (u + 0.2, V0 - 0.43, top(V0) + 0.09), (u + 0.2, V0 - 0.43, top(V0) + 0.27), (u - 0.2, V0 - 0.43, top(V0) + 0.27)], 0xfaf3dc, (0, -1, 0), lit=True)

    # ---- the terrace block between the hall and the tower: two storeys, a black flat roof with a thin rail
    T0, T1, TV0, TV1 = 28.0, 32.6, 48.0, 52.8
    facade(k, (T0, TV0), (T1, TV0), (0, -1), 4.9, 12.35, [opening(0.5, 1.7, 10.5, 11.75, nx=1, frame=FRAME, sill=GREEN), opening(2.1, 3.3, 10.5, 11.75, nx=1, frame=FRAME, sill=GREEN)], WHITE, yg=6.2)
    facade(k, (T1, TV0), (T1, TV1), (1, 0), 4.9, 12.35, [opening(0.45, 4.2, 10.35, 11.75, nx=3, frame=FRAME, sill=GREEN), opening(0.8, 1.6, 7.5, 8.7, frame=FRAME, sill=GREEN), opening(2.5, 3.3, 7.5, 8.7, frame=FRAME, sill=GREEN)], WHITE, yg=6.2)
    k.face('plaster', [(T0, TV0, 9.3), (T0, GF, 9.3), (T0, GF, 12.35), (T0, TV0, 12.35)], WHITE, (-1, 0, 0))
    k.box('concrete', T0, T1 + 0.12, TV0 - 0.12, TV1, 12.35, 12.55, 0x5b5d61, skip='b'); k.box('concrete', T0, T1 - 0.1, TV0 + 0.1, TV1, 12.5, 12.56, 0x67686b, skip='bnswe')
    rail = [(T0 + 0.1, TV0), (T1, TV0), (T1, TV1)]
    for a, b in ((rail[0], rail[1]), (rail[1], rail[2])):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); m = round(L / 1.15)
        for y in (13.55, 13.05): k.bar('metal', (*a, y), (*b, y), 0.04, 0.04, 0xdfe0de)
        for i in range(m + 1): p = (a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m); k.bar('metal', (*p, 12.5), (*p, 13.55), 0.035, 0.035, 0xdfe0de, 'az')
    # ---- the tower: white, a glazed room under a thin roof, rows of windows towards the track, small ones up the back
    U0, U1, W_, W1_ = 27.8, 32.7, 52.8, 58.7
    ro = 20.45
    facade(k, (U0, W_), (U1, W_), (0, -1), 12.4, ro, [opening(0.55, 4.45, 18.55, 20.05, nx=4, frame=FRAME, sill=GREEN), opening(0.9, 4.0, 16.2, 17.6, nx=3, frame=FRAME, sill=GREEN), opening(1.0, 2.9, 14.1, 15.35, nx=2, frame=FRAME, sill=GREEN), opening(3.6, 4.4, 12.6, 14.6, frame=FRAME, door=0xcfd3d0, panel=0.5)], WHITE, yg=12.5)
    facade(k, (U1, W_), (U1, W1_), (1, 0), 4.9, ro, [opening(0.35, 3.3, 18.55, 20.05, nx=3, frame=FRAME, sill=GREEN)], WHITE, yg=6.6)
    facade(k, (U1, W1_), (U0, W1_), (0, 1), 5.8, ro, [opening(2.0, 2.9, y, y + 0.95, frame=FRAME, sill=GREEN) for y in (8.0, 11.0, 14.0, 17.0)], WHITE, yg=6.6)
    facade(k, (U0, W1_), (U0, W_), (-1, 0), 9.3, ro, [opening(2.2, 5.4, 18.55, 20.05, nx=3, frame=FRAME, sill=GREEN)], WHITE, yg=13.2)
    k.box('concrete', U1 - 0.02, U1 + 0.03, W_, W1_ + 0.03, 5.6, 6.75, PLINTH, skip='bws')
    k.box('metal', U1 + 0.0, U1 + 0.05, W_ + 0.1, W1_ - 0.05, 12.2, 12.26, 0xd5d5d1, skip='bw')                 # (a cable's trunking along it)
    a0, a1, b0, b1 = U0 - 0.55, U1 + 0.55, W_ - 0.65, W1_ + 0.5
    yt = lambda v: 20.95 - (v - b0) * 0.4 / (b1 - b0)
    k.face('concrete', [(a0, b0, yt(b0)), (a1, b0, yt(b0)), (a1, b1, yt(b1)), (a0, b1, yt(b1))], FELT_OLD, (0, 0, 1))
    k.face('plaster', [(a0, b0, yt(b0) - 0.3), (a1, b0, yt(b0) - 0.3), (a1, b1, yt(b1) - 0.3), (a0, b1, yt(b1) - 0.3)], dim(WHITE, 0.92), (0, 0, -1))
    for p, q, o in (((a0, b0), (a1, b0), (0, -1, 0)), ((a1, b0), (a1, b1), (1, 0, 0)), ((a1, b1), (a0, b1), (0, 1, 0)), ((a0, b1), (a0, b0), (-1, 0, 0))):
        k.face('metal', [(*p, yt(p[1]) - 0.3), (*q, yt(q[1]) - 0.3), (*q, yt(q[1]) + 0.03), (*p, yt(p[1]) + 0.03)], GREEN, o)
    for p, q in (((U0, W_), (U1, W_)),): pass
    k.box('concrete', 29.9, 30.6, 55.4, 56.1, 20.7, 20.98, 0x77787a)
    for u, v in ((30.9, 53.4),): k.lathe('metal', u, v, [(0.05, 20.8), (0.05, 23.4), (0.02, 24.6)], 0xd8d9d8, 6)            # (the mast on its roof)
    # the ticket machine under its own little roof at the tower's foot
    k.box('metal', 32.75, 33.55, 50.9, 51.8, 4.9, 7.9, 0x7f93ad, skip='bw'); k.face('metal', [(33.56, 51.05, 6.6), (33.56, 51.65, 6.6), (33.56, 51.65, 7.5), (33.56, 51.05, 7.5)], 0xe7ecef, (1, 0, 0))
    k.box('metal', 32.7, 33.95, 50.6, 52.1, 8.05, 8.18, 0x67686b, skip='')
    return k


def west():
    k = Kit(y0=0.0)
    terrace(k, -1, W0, W1, 9, W_GAPS)
    # the ends of the terrace: low sloping cheeks of concrete
    for u, o in ((W0, -1), (W1, 1)):
        for r in range(9):
            a, b = off(u, -1, WALK + TREAD * r), off(u, -1, WALK + TREAD * (r + 1)); y = rim(u, -1) - 0.7 + RISE * r
            k.face('concrete', [(*a, y - 1.6), (*b, y - 1.6), (*b, y), (*a, y)], CONC_DARK, (o, 0, 0))
    return k


# ---------------------------------------------------------------- single things, each at its own origin (u right, v the way it faces, y up)
def rounded(name, x, y, z, r, seg=2):
    """A Blender box x by y by z, its edges rounded by r."""
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(x, y, z), verts=bm.verts)
    bmesh.ops.bevel(bm, geom=bm.edges[:], offset=r, segments=seg, profile=0.6, affect='EDGES')
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(ob); return ob


def seat():
    """A moulded plastic seat on its foot, the sitter looking along +v: a shell curved from the pan's front lip up the back."""
    k = Kit()
    prof = [(0.22, 0.405, 0.2), (0.17, 0.434, 0.215), (-0.1, 0.415, 0.22), (-0.18, 0.46, 0.21), (-0.225, 0.68, 0.195), (-0.25, 0.8, 0.13)]     # (v, y, half its width)
    bm = bmesh.new(); rows = []
    for v, y, w in prof: rows.append([bm.verts.new((w * x, -v, y + 0.03 * x * x * (1 if y < 0.44 else 0.2))) for x in (-1, -0.45, 0.45, 1)])
    for a, b in zip(rows, rows[1:]):
        for i in range(3): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    me = bpy.data.meshes.new('seat'); bm.normal_update(); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new('seat', me); bpy.context.scene.collection.objects.link(ob)
    k.mesh('sheet', ob, PAINT)                                     # ('sheet': seen from both sides)
    k.box('sheet', -0.03, 0.03, -0.12, 0.08, 0.0, 0.41, 0x8f9296, skip='bt')
    return k


def goal(w=7.32, h=2.44, d=2.0, top=0.9):
    """A full goal, its mouth to +v: round white posts, the frame on the ground, a net of real strings leaning back."""
    k = Kit(); W, P = w / 2, 0xf4f4f2
    for s in (-1, 1):
        k.lathe('metal', s * W, 0, [(0.06, 0), (0.06, h)], P, 10, cap=False)
        k.tube('metal', [(s * W, 0, h - 0.02), (s * W, -top, h - 0.05), (s * W, -d, 0.05)], 0.03, 0xdcdcda, 6)
        k.tube('metal', [(s * W, 0, 0.04), (s * W, -d, 0.04)], 0.035, 0xdcdcda, 6)
    k.tube('metal', [(-W - 0.06, 0, h), (W + 0.06, 0, h)], 0.06, P, 10)
    k.tube('metal', [(-W, -d, 0.04), (W, -d, 0.04)], 0.035, 0xdcdcda, 6)
    # the net: strings every 0.3 m across and along, each a flat ribbon 1.2 cm wide seen from both sides
    S = 0xe9e9e6
    def ribbon(a, b, o, t=0.006):
        d_ = [b[i] - a[i] for i in range(3)]; l = math.sqrt(sum(q * q for q in d_)) or 1
        s = (d_[1] * o[2] - d_[2] * o[1], d_[2] * o[0] - d_[0] * o[2], d_[0] * o[1] - d_[1] * o[0]); m = math.sqrt(sum(q * q for q in s)) or 1
        s = [q / m * t for q in s]
        pts = [tuple(a[i] - s[i] for i in range(3)), tuple(b[i] - s[i] for i in range(3)), tuple(b[i] + s[i] for i in range(3)), tuple(a[i] + s[i] for i in range(3))]
        k.face('net', pts, S, o, lit=True)
    prof = [(0, h), (-top * 0.5, h - 0.09), (-top, h - 0.05), (-top - (d - top) * 0.33, h * 0.68), (-top - (d - top) * 0.7, h * 0.33), (-d, 0.06)]
    step = 0.3; nu = round(w / step)
    for i in range(nu + 1):
        u = -W + w * i / nu
        for a, b in zip(prof, prof[1:]): ribbon((u, *a), (u, *b), (0, -0.4, 1) if a[1] > h - 0.12 and b[1] > h - 0.12 else (0, -1, 0.3))
    def along(t):                                                       # (a point down the net's length, metres from the bar)
        for a, b in zip(prof, prof[1:]):
            l = math.hypot(b[0] - a[0], b[1] - a[1])
            if t <= l: return a[0] + (b[0] - a[0]) * t / l, a[1] + (b[1] - a[1]) * t / l
            t -= l
        return prof[-1]
    T = sum(math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])); nt = round(T / step)
    for i in range(1, nt):
        q = along(T * i / nt); ribbon((-W, *q), (W, *q), (0, -0.4, 1) if q[1] > h - 0.12 else (0, -1, 0.3))
    # its sides
    def back(y):                                                        # (how far back the net is at y)
        for a, b in zip(prof[2:], prof[3:]):
            if b[1] <= y <= a[1]: return a[0] + (b[0] - a[0]) * (a[1] - y) / (a[1] - b[1])
        return prof[2][0]
    for s in (-1, 1):
        for i in range(1, 8): y = h * i / 8; ribbon((s * W, 0, y), (s * W, back(y), y), (s, 0, 0))
        for i in range(1, 7):
            v = -d * i / 7
            t = h if v > -top else max(0.1, next(a[1] + (b[1] - a[1]) * (a[0] - v) / (a[0] - b[0]) for a, b in zip(prof[2:], prof[3:]) if b[0] <= v <= a[0]))
            ribbon((s * W, v, 0.05), (s * W, v, t - 0.05), (s, 0, 0))
    return k


def bench():
    """The field's benches: two grey planks to sit on, one to lean on, white tube legs."""
    k = Kit(); L = 1.15
    for v0, v1, y in ((-0.02, 0.13, 0.45), (0.17, 0.32, 0.45)):
        ob = rounded('plank', 2 * L, v1 - v0, 0.045, 0.012, 1); k.mesh('wood', ob, lambda u, v, y: dim(0xa59c90, 0.95 + 0.07 * math.sin(u * 3 + v * 9)), (0, (v0 + v1) / 2, y))
    ob = rounded('back', 2 * L, 0.04, 0.16, 0.012, 1); k.mesh('wood', ob, 0xa59c90, (0, -0.16, 0.76))
    for u in (-0.85, 0.85):
        k.tube('metal', [(u, 0.3, 0), (u, 0.27, 0.42), (u, 0.0, 0.42), (u, -0.12, 0.62), (u, -0.13, 0.86)], 0.022, 0xe9e9e5, 6)
        k.tube('metal', [(u, -0.2, 0), (u, 0.03, 0.42)], 0.022, 0xe9e9e5, 6)
    return k


def mast():
    """A floodlight mast of 24 m: a tapering steel pole on a concrete foot, a frame of six lamps, a ladder, to +v."""
    k = Kit(); H = 24.0
    k.lathe('concrete', 0, 0, [(0.55, -0.6), (0.55, 0.18), (0.5, 0.24)], CONC, 10)
    k.lathe('metal', 0, 0, [(0.34, 0.24), (0.34, 0.3), (0.3, 0.32), (0.24, 8.0), (0.21, 8.05), (0.17, 16.0), (0.15, 16.05), (0.12, H + 1.8)], 0xa3a7ac, 10)
    for i in range(8): a = math.pi * i / 4; k.lathe('metal', 0.42 * math.cos(a), 0.42 * math.sin(a), [(0.03, 0.24), (0.03, 0.34)], 0x6c7075, 5)
    k.box('metal', -0.1, 0.1, 0.27, 0.31, 0.9, 1.6, 0x8d9196)
    for y in (H + 0.15, H + 1.25):
        k.box('metal', -1.6, 1.6, 0.12, 0.2, y - 0.05, y + 0.05, 0x7a7f85, skip='')
        for u in (-1.05, 0, 1.05):
            k.box('metal', u - 0.4, u + 0.4, 0.24, 0.52, y - 0.1, y + 0.55, 0x686d73, skip='s')
            k.box('metal', u - 0.4, u + 0.4, 0.5, 0.54, y - 0.1, y - 0.06, 0x565a5f, skip='')
            k.face('lamp', [(u - 0.36, 0.52, y - 0.06), (u + 0.36, 0.52, y - 0.06), (u + 0.36, 0.52, y + 0.51), (u - 0.36, 0.52, y + 0.51)], 0xfff6dc, (0, 1, 0), lit=True)
            k.bar('metal', (u, 0.2, y), (u, 0.26, y + 0.2), 0.06, 0.06, 0x7a7f85, 'az')
    for u in (-1.55, 1.55): k.bar('metal', (u, 0.16, H + 0.15), (u, 0.16, H + 1.25), 0.05, 0.05, 0x7a7f85, 'az')
    k.box('metal', -0.75, 0.75, -0.7, 0.1, H - 0.62, H - 0.56, 0x7a7f85, skip='')                           # the platform to reach them
    for a, b in (((-0.75, -0.7), (0.75, -0.7)), ((-0.75, -0.7), (-0.75, 0.1)), ((0.75, -0.7), (0.75, 0.1))): k.bar('metal', (*a, H + 0.4), (*b, H + 0.4), 0.04, 0.04, 0x8d9196); k.bar('metal', (*a, H - 0.56), (*a, H + 0.4), 0.04, 0.04, 0x8d9196, 'az')
    return k


def lamp():
    """The slim lamp posts behind the open stand: 9 m, two white heads, to +v."""
    k = Kit(); H = 9.0
    k.lathe('metal', 0, 0, [(0.1, -0.4), (0.1, 1.2), (0.065, 1.3), (0.05, H)], 0xc3c6c9, 8)
    k.bar('metal', (-0.55, 0.02, H - 0.05), (0.55, 0.02, H - 0.05), 0.05, 0.05, 0xc3c6c9)
    for u in (-0.42, 0.42):
        k.box('metal', u - 0.2, u + 0.2, 0.02, 0.34, H - 0.02, H + 0.22, 0xe6e7e4, skip='')
        k.face('lamp', [(u - 0.16, 0.345, H + 0.01), (u + 0.16, 0.345, H + 0.01), (u + 0.16, 0.345, H + 0.19), (u - 0.16, 0.345, H + 0.19)], 0xfaf3dc, (0, 1, 0), lit=True)
    return k


LIME, LIME_OLD, CAP, MOSS = 0xcbc4b6, 0xa8a294, 0xc9c5bc, 0x8b9470


def wavy(a, b): return 0.5 + 0.5 * math.sin(a * 1.31 + b * 0.77) * math.sin(a * 0.43 - b * 1.19 + 0.8)


def tunnel(q, paved=False, poles=(), railed=False):
    """A tunnel's open ramps as the air photos show the old one: walls of rough limestone in courses, a pale cap of single
    stones, white rails; its mouths' headwalls over a concrete beam. q: its shape as the game has it (velo-tunnels.json:
    tools/tln/velo-profile.mjs); every face where the game's plain wall was (what a car meets is the game's own). railed: its
    outer ramp has its rail to the very end (the map's own wall stands there and stops a car)."""
    k = Kit(seed=11); R = q['rows']; at = lambda r, e, o: (r[0] + r[2] * e * o, r[1] + r[3] * e * o)
    ln = [0.0]
    for a, b in zip(R, R[1:]): ln.append(ln[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))
    side = lambda r, e: (r[4], r[6], r[11]) if e < 0 else (r[5], r[7], r[12])           # (clear half width, ground, a rail)
    runs = []
    for i, r in enumerate(R):
        if r[10]: (runs[-1].append(i) if runs and runs[-1][-1] == i - 1 else runs.append([i]))
    if railed:
        for i in runs[-1]: R[i][11] = R[i][12] = 1
    for run in runs:
        for e in (-1, 1):
            I = 0.012                                            # (just inside the clear width's edge)
            def face(o, lo, hi, out, col, i, j):
                (a, b) = R[i], R[j]; pa, pb = at(a, e, o(a)), at(b, e, o(b)); ya, yb = lo(a), lo(b); Ya, Yb = hi(a), hi(b)
                n = max(1, round(max(Ya - ya, Yb - yb) / 0.9))
                for m in range(n):
                    t0, t1 = m / n, (m + 1) / n; A0, B0, A1, B1 = ya + (Ya - ya) * t0, yb + (Yb - yb) * t0, ya + (Ya - ya) * t1, yb + (Yb - yb) * t1
                    k.face('rubble', [(*pa, A0), (*pb, B0), (*pb, B1), (*pa, A1)], col, out, uv=[(ln[i], A0), (ln[j], B0), (ln[j], B1), (ln[i], A1)])
            for i, j in zip(run, run[1:]):
                nx, ny = R[i][2] * e, R[i][3] * e; fl = R[i][9]; tp = side(R[i], e)[1] + 0.15
                def stone(u, v, y):
                    c = mixed(LIME, LIME_OLD, 0.7 * wavy(u * 0.9 + y, v * 0.9)); up = min(1, max(0, (y - fl) / 1.1))
                    c = mixed(c, MOSS, 0.35 * wavy(u + 9, v * 0.8 - y) * (1 if tp - y < 0.7 else 0.35))
                    return dim(c, 0.74 + 0.26 * up)
                face(lambda r: side(r, e)[0] - I, lambda r: r[9] - 0.06, lambda r: side(r, e)[1] + 0.15, (-nx, -ny, 0), stone, i, j)
                face(lambda r: side(r, e)[0] + r[8] + I, lambda r: side(r, e)[1] - 0.45, lambda r: side(r, e)[1] + 0.15, (nx, ny, 0), stone, i, j)
            # its ends
            for i, sgn in ((run[0], -1), (run[-1], 1)):
                r = R[i]; hw, g, _ = side(r, e); a, b = at(r, e, hw - I), at(r, e, hw + r[8] + I); t = (r[3] * sgn, -r[2] * sgn, 0)
                k.face('rubble', [(*a, r[9] - 0.3), (*b, r[9] - 0.3), (*b, g + 0.15), (*a, g + 0.15)], LIME, t if (R[-1][0] - R[0][0]) * r[3] - (R[-1][1] - R[0][1]) * r[2] > 0 else tuple(-x for x in t))
            # the cap: stones of about a metre, a finger's gap between them
            P = lambda s: next(((i, (s - ln[i]) / (ln[i + 1] - ln[i])) for i in run[:-1] if s <= ln[i + 1] + 1e-6), (run[-2], 1.0))
            def cap(s, o, dy):
                i, t = P(s); a, b = R[i], R[i + 1]; r = [x + (y - x) * t for x, y in zip(a, b)]; hw, g, _ = side(r, e)
                return (*at(r, e, hw + (o if o < 0 else r[8] + o)), g + 0.15 + dy)
            s0, s1 = ln[run[0]], ln[run[-1]]; n = max(1, round((s1 - s0) / 1.05))
            for m in range(n):
                a, b = s0 + (s1 - s0) * m / n + 0.007, s0 + (s1 - s0) * (m + 1) / n - 0.007; h = 0.085 + k.rnd.uniform(-0.008, 0.012)
                c = mixed(dim(CAP, k.rnd.uniform(0.9, 1.04)), MOSS, k.rnd.uniform(0, 0.16)); w = 0.055
                A, B, C, D = cap(a, -w, h), cap(b, -w, h), cap(b, w, h), cap(a, w, h); a0, b0, c0, d0 = cap(a, -w, -0.01), cap(b, -w, -0.01), cap(b, w, -0.01), cap(a, w, -0.01)
                N = (R[run[0]][2] * e, R[run[0]][3] * e, 0); i = P((a + b) / 2)[0]; N = (R[i][2] * e, R[i][3] * e, 0); T = (B[0] - A[0], B[1] - A[1], 0)
                k.face('concrete', [A, B, C, D], c, (0, 0, 1)); k.face('concrete', [a0, b0, B, A], c, tuple(-x for x in N)); k.face('concrete', [d0, c0, C, D], c, N)
                k.face('concrete', [b0, c0, C, B], dim(c, 0.6), T); k.face('concrete', [a0, d0, D, A], dim(c, 0.6), tuple(-x for x in T))
            # the white rail, its height eased along
            rails = [[]]
            for i in run: (rails[-1].append(i) if side(R[i], e)[2] else rails.append([]) if rails[-1] else None)
            for rl in rails:
                if len(rl) < 3: continue
                y = {i: sum(side(R[j], e)[1] for j in rl[max(0, m - 2):m + 3]) / len(rl[max(0, m - 2):m + 3]) for m, i in enumerate(rl)}
                pt = lambda i, h: (*at(R[i], e, side(R[i], e)[0] + 0.15), y[i] + h)
                k.tube('metal', [pt(i, 1.17) for i in rl], 0.026, 0xeeefec, 6); k.tube('metal', [pt(i, 0.68) for i in rl], 0.018, 0xe6e7e4, 5)
                for m, i in enumerate(rl):
                    if m % 2 and m != len(rl) - 1: continue
                    a = pt(i, 1.16); k.bar('metal', (a[0], a[1], side(R[i], e)[1] + 0.2), a, 0.045, 0.045, 0xe6e7e4, 'az')
        if paved:                                                # the ramp's floor in blocks, worn in two paths
            for i, j in zip(run, run[1:]):
                a, b = R[i], R[j]; C = [-1, -0.55, 0, 0.55, 1]
                for x0, x1 in zip(C, C[1:]):
                    p = lambda r, x: (*at(r, 1, x * (r[5] if x > 0 else r[4])), r[9] + 0.035)
                    col = lambda u, v, y: dim(0xaaa096, 0.86 + 0.16 * wavy(u * 1.3, v * 0.7))
                    k.face('pavers', [p(a, x0), p(b, x0), p(b, x1), p(a, x1)], col, (0, 0, 1), uv=[(x0 * 2.5, ln[i]), (x0 * 2.5, ln[j]), (x1 * 2.5, ln[j]), (x1 * 2.5, ln[i])])
    # the mouths: a headwall of the same stone over a beam, where the game's stood
    first, last = runs[0][-1], runs[-1][0]
    for m, (i, sgn) in enumerate(((first, -1), (last, 1))):
        r = R[i]; f = r[9] + q['clear']; top = q['tops'][m]; fw = 0.4 if m else 0.0; dep = 0.35 + 2 * fw
        tu, tv = r[3], -r[2]                                       # (the way along, outwards: across turned back a quarter)
        d = (R[min(i + 1, len(R) - 1)][0] - R[max(0, i - 1)][0], R[min(i + 1, len(R) - 1)][1] - R[max(0, i - 1)][1])
        if tu * d[0] + tv * d[1] < 0: tu, tv = -tu, -tv
        wP, wM = r[5] + r[8] + 2 * fw, r[4] + r[8] + 2 * fw
        pt = lambda w, l, y: (r[0] + r[2] * w + tu * l, r[1] + r[3] * w + tv * l, y)
        l0, l1 = fw - dep / 2, fw + dep / 2; lf = l1 if sgn > 0 else l0; lb = l0 if sgn > 0 else l1; F = (tu * sgn, tv * sgn, 0)
        stone = lambda u, v, y: dim(mixed(mixed(LIME, LIME_OLD, 0.7 * wavy(u + y, v)), MOSS, 0.4 * wavy(u * 0.8, v + 3) * (1 if top - y < 0.6 else 0.25)), 0.93)
        n, h = max(1, round((wP + wM) / 1.4)), max(1, round((top - f) / 1.2))
        for a in range(n):
            for b in range(h):
                w0, w1 = -wM + (wP + wM) * a / n, -wM + (wP + wM) * (a + 1) / n; y0, y1 = f + (top - f) * b / h, f + (top - f) * (b + 1) / h
                k.face('rubble', [pt(w0, lf, y0), pt(w1, lf, y0), pt(w1, lf, y1), pt(w0, lf, y1)], stone, F, uv=[(w0, y0), (w1, y0), (w1, y1), (w0, y1)])
                if m: k.face('rubble', [pt(w0, lb, y0), pt(w1, lb, y0), pt(w1, lb, y1), pt(w0, lb, y1)], stone, tuple(-x for x in F), uv=[(w0, y0), (w1, y0), (w1, y1), (w0, y1)])
        for w, o in ((-wM, -1), (wP, 1)): k.face('rubble', [pt(w, l0, f), pt(w, l1, f), pt(w, l1, top), pt(w, l0, top)], stone, (r[2] * o, r[3] * o, 0))
        k.face('concrete', [pt(-wM, l0, f), pt(wP, l0, f), pt(wP, l1, f), pt(-wM, l1, f)], 0xa09c95, (0, 0, -1))
        # (the beam, 4 cm proud, and the cap)
        bh = min(0.34, top - f - 0.02); o = lf + 0.04 * sgn
        a, b = -r[4] - 0.3, r[5] + 0.3
        k.face('concrete', [pt(a, o, f), pt(b, o, f), pt(b, o, f + bh), pt(a, o, f + bh)], CONC, F); k.face('concrete', [pt(a, lf, f + bh), pt(b, lf, f + bh), pt(b, o, f + bh), pt(a, o, f + bh)], CONC, (0, 0, 1)); k.face('concrete', [pt(a, lf, f), pt(b, lf, f), pt(b, o, f), pt(a, o, f)], CONC_DARK, (0, 0, -1))
        n = max(1, round((wP + wM) / 1.05))
        for a in range(n):
            w0, w1 = -wM - 0.05 + (wP + wM + 0.1) * a / n + 0.007, -wM - 0.05 + (wP + wM + 0.1) * (a + 1) / n - 0.007; c = mixed(dim(CAP, k.rnd.uniform(0.9, 1.04)), MOSS, k.rnd.uniform(0, 0.16)); L0, L1 = l0 - 0.05, l1 + 0.05; t, y = top, top + 0.09
            k.face('concrete', [pt(w0, L0, y), pt(w1, L0, y), pt(w1, L1, y), pt(w0, L1, y)], c, (0, 0, 1))
            k.face('concrete', [pt(w0, L1, t), pt(w1, L1, t), pt(w1, L1, y), pt(w0, L1, y)], c, (tu, tv, 0)); k.face('concrete', [pt(w0, L0, t), pt(w1, L0, t), pt(w1, L0, y), pt(w0, L0, y)], c, (-tu, -tv, 0))
            for w, o in ((w0, -1), (w1, 1)): k.face('concrete', [pt(w, L0, t), pt(w, L1, t), pt(w, L1, y), pt(w, L0, y)], dim(c, 0.7), (r[2] * o, r[3] * o, 0))
    for v in poles:                                                # the flag poles along the pitch side's wall
        i = min(runs[0], key=lambda i: abs(R[i][1] - v)); r = R[i]; u, w = at(r, 1, r[5] + r[8] / 2); g = r[7] + 0.2
        k.lathe('metal', u, w, [(0.09, g), (0.09, g + 0.05), (0.05, g + 0.08), (0.05, g + 3), (0.032, g + 7.2), (0.055, g + 7.24), (0.05, g + 7.32), (0.0, g + 7.35)], 0xe9ebea, 8)
    return k


if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True)
    K = {'grandstand': grandstand(), 'west': west(), 'seat': seat(), 'goal': goal(), 'bench': bench(), 'mast': mast(), 'lamp': lamp()}
    K['grandstand'].shade(ground=5.6); K['west'].shade(ground=5.6)
    T = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'velo-tunnels.json')))
    K['tunnel'] = tunnel(T[0], paved=True, poles=(12.5, 15.5, 18.5), railed=True).shade(reach=2.2); K['tunnel2'] = tunnel(T[1]).shade(reach=2.2)
    for n in ('seat', 'goal', 'bench', 'mast', 'lamp'): K[n].shade(reach=0.8, ground=0.0)
    write('velodrome', K)
