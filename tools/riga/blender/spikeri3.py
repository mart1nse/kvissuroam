"""The warehouses beside Riga's Central Market, the three farthest from the halls (tools/riga/blender/warekit.py): the tall brick one with its loading platform and white
panels, the brick one with crosses let into its walls and the shops that lean on it, and the yellow office with a tall stair window, a row of stalls before it.

    /tmp/bv/bin/python tools/riga/blender/spikeri3.py
"""
from riga import Kit, Site, dim
import fronts
from parts import hold
from tirguskit import AWN, canopy, finish, foot, near, table, umbrella
from warekit import BRICK, DARK, EDGE, GLASS, Ware, frieze, gate, hide, pil, pipes, shops, sign, small, slopes, trio

S = Site('spikeri3', (1182.0, 873.0), 5.0); K = {n: Kit(S.y0) for n in ('main', 'mainfine')}
SHEET, SLATE, ZINC = 0xaab4ba, 0x6f767d, 0xc3cacd


def teeth(F, y, P, s0=0.0, s1=None):
    s1 = F.L if s1 is None else s1; F.box('brick', s0, s1, 0, 0.1, y, y + 0.26, P, ''); near(F).dentils(s0, s1, y - 0.26, P, 0.26, 0.16, 0.3, 0.09, 'brick')


def long(w, side, rows, n, P, gates=(), cross=(), strings=(), first=None, piers=0, doors=0x6b4a42, hoist=None):
    F = w.front(side, lit=0.05); gy, L = F.gy, F.L; y1 = F.top[0][1]; d = L / n; frieze(F, y1 - 1.0, 0.85, P, p=0.18); [teeth(F, gy + y, P) for y in strings]
    for i in range(piers + 1 if piers else 0): pil(F, min(L - 0.45, max(0.45, L * i / piers)), y1 - 0.3, 0.8, P, 0.13, part='brick')
    for i in range(n):
        s = d * (i + 0.5)
        if hoist is not None and i == hoist:                                           # (the loading doors over one another)
            for a, b in rows: o = F.cut(s, 1.3, gy + a - 0.5, gy + b + 0.4, 'seg', 0.2, 0.25); F.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.25, doors, 'boards')
        else: [small(F, s, 0.85, gy + a, gy + b, arch=P, sill=0xcdb9a6) for a, b in rows]
        if i in gates: gate(F, s, 2.3, 3.2, 0.5, doors, 0.3, P)
        elif i in cross: sign(F, s, gy + 4.0, 0.8, 'cross', dim(BRICK, 0.55))
        elif first: small(F, s, 0.8, gy + first[0], gy + first[1], arch=P, ny=2)
    pipes(F, [L * 0.27, L * 0.73], y1 - 0.1, 0xc3cacd); foot(F, 0.6, 0.1, 0xb5a99b); w.close(F, [gy + strings[0] - 0.8] if strings else ()); return F


def end(w, side, P, rows, strings, panels=None, par=0.45, doors=0x6b4a42, crosses=False, gates=True):
    """A brick gable: loading doors up its middle, small windows beside them, strips and teeth; panels: the walls between the strips in white plaster."""
    F = w.front(side, par=par, lit=0.05); gy, L = F.gy, F.L; m = w.s(side, w.vr); X = [0.45, m - 1.9, m + 1.9, L - 0.45]
    if panels: [F.zone(gy + 0.7, F.topat(min(a, b)) - 1.2 if False else gy + 12.0, panels, 'plaster', a + 0.42, b - 0.42) for a, b in zip(X, X[1:])]
    for s in X: pil(F, s, F.topat(s) - 0.6 - par, 0.85, P, 0.13, part='brick')
    for y in strings: teeth(F, gy + y, P, 0, m - 1.0) if not panels else F.box('brick', 0, L, 0, 0.1, gy + y, gy + y + 0.24, P, ''); teeth(F, gy + y, P, m + 1.0, L) if not panels else None
    for k, (a, b) in enumerate(rows):
        for s in (m - 4.4, m + 4.4):
            if gy + b + 0.6 < F.topat(s): small(F, s, 0.85, gy + a, gy + b, arch=P if not panels else None, sill=0xcdb9a6)
        o = F.cut(m, 1.35, gy + a - 0.4, gy + b + 0.5, 'seg', 0.2, 0.25); F.pane(o, o['s0'], o['s1'], o['y0'], o['y1'], 0.25, doors, 'boards'); near(F).box('metal', m - 0.02, m + 0.02, -0.25, -0.21, o['y0'], o['y1'] - 0.1, dim(doors, 0.7), 'b')
    if crosses: [sign(F, m + e, gy + 4.9, 0.8, 'cross', dim(BRICK, 0.55)) for e in (-4.0, 4.0)]
    if gates: gate(F, m, 2.4, 3.1, 0.5, doors, 0.3, P)
    slopes(F, 0.45, 0.14, P, drop=0.35); foot(F, 0.6, 0.1, 0xb5a99b); w.crest(F, 0xd9cfc0, block=(1.1, 0.6)); F.done(rows=[gy + strings[0] - 0.8], ends='', cap=False)


def loading():
    """G: raw brick, white panels on its ends, a steep roof with a hoist house, the platform under its own roof."""
    P = dim(BRICK, 1.1); w = Ware(S, K, (1159.6, 922.0), -51.0, (-20.4, 17.0), (-4.7, 8.8), (17.5, 17.6), 2.2, 24.2, BRICK, ZINC, 'brick', seed=6, trim=0xd9cfc0, roof2=SHEET); R = ((5.9, 7.1), (8.4, 9.6), (10.6, 11.6))
    long(w, 'n', R, 9, P, gates=(1, 3, 5, 7), strings=(5.2, 7.7), first=(1.9, 3.0)); long(w, 's', R, 9, P, gates=(2, 6), strings=(5.2, 7.7), first=(1.7, 2.9), piers=3)
    end(w, 'w', P, ((5.9, 7.1), (8.6, 9.8), (11.6, 12.8), (14.6, 15.6)), (5.2, 7.9), panels=0xefe9dd, gates=False); end(w, 'e', P, ((5.9, 7.1), (8.6, 9.8), (11.6, 12.8), (14.6, 15.6)), (5.2, 7.9))
    w.roof(par=(0.45, 0.45)); w.walls(); w.dock(-20.4, 7.2, -9.7, -4.7, 9.4, 10.3, SLATE, stairs=(-17.0, 3.5)); t = w.t
    t.box('brick', 1.8, 5.6, -3.0, 2.2, 19.0, 23.6, dim(BRICK, 0.98), 'bt'); t.box('paint', 1.5, 5.9, -3.3, 2.5, 23.6, 23.82, SHEET, ''); t.box('boards', 2.9, 4.5, -3.06, -3.0, 20.9, 23.0, 0x6b4a42, 'n')
    a = t.turn((17.0, -0.3), 90); shops(S, a, 17.6, 3.6, w.ground(19, 0), 2.6, 3.7, 3, 0xd8cbb8, SLATE)


def crosses():
    """J: raw brick, crosses let into the ground floor's walls, loading doors one over the other, shops along both its ends."""
    P = dim(BRICK, 1.1); w = Ware(S, K, (1191.4, 882.5), -51.1, (-19.0, 19.0), (-4.7, 8.7), (18.0, 18.1), 2.1, 22.4, BRICK, SHEET, 'brick', seed=7, trim=0xd9cfc0, roof2=ZINC); R = ((6.6, 7.7), (9.2, 10.3), (11.2, 12.1))
    long(w, 'n', R, 9, P, cross=(1, 7), gates=(5,), strings=(5.9, 10.8), first=(2.0, 3.0), hoist=4); long(w, 's', R, 9, P, cross=(1, 3, 5, 7), gates=(2,), strings=(5.9, 10.8), first=(1.9, 3.0), hoist=4)
    for side in 'we': end(w, side, P, ((6.6, 7.7), (9.4, 10.5), (12.4, 13.6)), (5.9, 11.2), crosses=True, gates=False)
    w.roof(par=(0.45, 0.45)); w.walls(); t = w.t; t.box('brick', -2.4, 1.9, -0.4, 4.4, 19.5, 23.0, dim(BRICK, 0.98), 'bt'); t.box('paint', -2.7, 2.2, -0.8, 4.8, 23.0, 23.2, SHEET, ''); [t.box('boards', -1.0, 0.5, v0, v1, 21.2, 22.6, 0x6b4a42, 'n') for v0, v1 in ((-0.46, -0.4), (4.4, 4.46))]
    g = w.ground(-20, 2); shops(S, t.turn((-19.0, 2.0), -90), 14.6, 2.9, g, 2.7, 3.9, 4, porch=5.2); shops(S, t.turn((19.0, 2.0), 90), 14.6, 2.9, w.ground(20, 2), 2.7, 3.9, 5, porch=9.8); shops(S, t.turn((-5.8, -4.7)), 8.6, 4.6, w.ground(-6, -7), 2.6, 3.4, 6)


def office():
    """K: the yellow office: a lower wing under a dark roof, at its end a taller block with a stair window between threes of lights."""
    Y, C, GR = 0xffe3a0, 0xfff3d8, 0xb9b8b4; hold(0.6); c, A = (1193.5, 817.0), -51.2; w = Ware(S, K, c, A, (-18.9, 5.0), (-5.6, 7.9), (13.7, 13.7), 1.2, 18.5, Y, SLATE, seed=8, trim=C); b = Ware(S, K, c, A, (5.0, 18.8), (-5.6, 7.9), (15.35, 15.35), 1.2, 18.6, Y, SLATE, seed=9, trim=C, over=0.4, verge=0.35); g = [(11.9, 6.9, 17.7)]
    for side in 'ns':
        F = w.front(side, lit=0.3); gy, L = F.gy, F.L; y1 = F.top[0][1]; n = 7; d = L / n
        for i in range(n):
            s = d * (i + 0.5); trio(F, s, 1.7, gy + 5.0, gy + 6.9, 0xe6e2d8, sill=C)
            if i in (1, 5): gate(F, s, 1.5, 2.7, 0, 0x7d6a58, 0.0, kind='glass', depth=0.25)
            else: trio(F, s, 1.7, gy + 1.2, gy + 3.1, 0xe6e2d8, sill=C, lit=i % 2 == 0)
        for y in (gy + 4.1, y1 - 0.62): F.mould(0, L, y, EDGE, C)
        F.plinth(0.7, GR, 0.07, 'plaster'); pipes(F, [0.5 if side == 's' else L - 0.5], y1 - 0.1, 0x6b625c); w.close(F)
        F = b.front(side, gables=g, lit=0.3); L = F.L; m = L / 2; o = F.cut(m, 1.35, gy + 4.6, gy + 10.6, depth=0.3); F.glaze(o, 0.3, GLASS, False, False); F.bars(o, 0.3, 0.2, 0xe6e2d8, [(m, 0.07)], [(gy + 4.6 + 6.0 * i / 7, 0.09) for i in range(1, 7)], 0.09)
        gate(F, m, 1.6, 2.9, 0, 0x7d6a58, 0.0, kind='glass', depth=0.35); F.box('plaster', m - 1.4, m + 1.4, 0, 0.9, gy + 3.1, gy + 3.25, C, ''); small(F, m, 0.7, gy + 11.3, gy + 12.0, 'round', 0.35, nx=1, ny=1)
        for h in (-1, 1):
            e = m + h * 4.1; trio(F, e, 2.5, gy + 5.0, gy + 6.9, 0xe6e2d8, sill=C); trio(F, e, 2.5, gy + 8.7, gy + 10.0, 0xe6e2d8); trio(F, e, 2.6, gy + 1.0, gy + 3.2, 0xe6e2d8, lit=True); p, q = sorted((m + h * 1.3, m + h * L / 2)); [F.mould(p, q, y, EDGE, C) for y in (gy + 4.1, gy + 7.6)]
        F.plinth(0.7, GR, 0.07, 'plaster'); b.close(F)
    F = b.front('e', lit=0.3); gy, L = F.gy, F.L; m = b.s('e', 1.2)
    for s in (2.2, m, L - 2.2): trio(F, s, 1.9, gy + 5.0, gy + 6.9, 0xe6e2d8, sill=C)
    for i in range(5): small(F, m + (i - 2) * 1.5, 0.6, gy + 8.7, gy + 10.2, None, 0, nx=1, ny=2, depth=0.2)
    gate(F, m, 1.8, 2.8, 0, 0x7d6a58, 0.0, kind='glass', depth=0.35); [trio(F, s, 2.6, gy + 1.0, gy + 3.2, 0x5d6468, lit=True) for s in (2.6, L - 2.6)]; [F.mould(0, L, y, EDGE, C) for y in (gy + 4.1, gy + 7.6)]; F.box('plaster', 0.4, m - 1.4, 0, 0.09, gy + 3.45, gy + 3.95, 0x9cc4dc, ''); F.box('plaster', m + 1.4, L - 0.4, 0, 0.09, gy + 3.45, gy + 3.95, 0x9cc4dc, ''); F.plinth(0.7, GR, 0.07, 'plaster'); b.close(F)
    F = w.front('w', lit=0.3); L = F.L; m = w.s('w', 1.2)
    for s in (2.4, m, L - 2.4): trio(F, s, 1.8, gy + 5.0, gy + 6.9, 0xe6e2d8, sill=C); trio(F, s, 1.8, gy + 1.2, gy + 3.1, 0xe6e2d8, sill=C) if s != m else gate(F, s, 1.6, 2.8, 0, 0x7d6a58, 0.0, kind='glass', depth=0.3)
    small(F, m, 1.0, gy + 9.2, gy + 10.6, 'round', 0.5, sill=C); [F.mould(0, L, y, EDGE, C) for y in (gy + 4.1, gy + 7.6)]; F.plinth(0.7, GR, 0.07, 'plaster'); w.close(F)
    F = w.t.front((5.0, -5.6), (5.0, 7.9), [(0, 15.4), (6.8, 18.4), (13.5, 15.4)], 13.0, Y, proud=0.0, yg=lambda s: 5.0, foot=1.0, seed=3); F.done(ends='', cap=False)
    w.roof(soffit=0xe7dcc2); b.roof(n=g, s=g, soffit=0xe7dcc2); w.walls(); b.walls(); [w.chimney(u, v, 1.3, 1.1, 0.7, 0xd9cdb9) for u, v in ((-14.0, 2.6), (-6.0, 2.6), (1.0, 2.6))]; b.chimney(9.0, 0.2, 1.2, 1.1, 0.7, 0xd9cdb9); b.chimney(15.5, 2.4, 1.2, 1.1, 0.7, 0xd9cdb9); hold(1.0)
    for i in range(4): u, v = -15.8 + 5.2 * i, 4.6; y = 18.5 - w.sl[1] * (v - 1.2); t = w.t; t.face('glass', [(u - 0.45, v - 0.6, y + 0.1 + w.sl[1] * 0.6), (u + 0.45, v - 0.6, y + 0.1 + w.sl[1] * 0.6), (u + 0.45, v + 0.6, y + 0.1 - w.sl[1] * 0.6), (u - 0.45, v + 0.6, y + 0.1 - w.sl[1] * 0.6)], 0x8ea3b1, (0, w.sl[1], 1))
    # the stalls before it, towards the square: one long pale roof with a yellow edge, tables and umbrellas under it
    t = w.t; gy = w.ground(0, 14); hold(0.5); canopy(t, -21.0, 21.0, 12.2, 15.8, gy + 3.3, gy + 2.6, 0xf6eeda, foot=gy, every=5.2); t.box('sheet', -21.1, 21.1, 15.75, 15.85, gy + 2.3, gy + 2.66, 0xf4c83e, ''); t.box('sheet', -21.1, 21.1, 12.1, 12.2, gy + 3.1, gy + 3.4, 0xf4c83e, ''); hold(1.0); q = t.turn((0, 0), 180)
    for i in range(12): table(q, -18.8 + 3.42 * i, -14.6, 2.7, 1.0, gy, 60 + i, flowers=i % 4 == 2)
    for i in range(5): umbrella(t, -15.0 + 7.4 * i, 17.0, gy, 1.35, AWN[i], 2.25, 45 * (i % 2))
    r = w.out; S.wall(*[r(*p) for p in ((-20.4, 13.6), (-20.4, 15.3), (20.4, 15.3), (20.4, 13.6), (-20.4, 13.6))], top=gy + 2.3); S.clear(*[r(*p) for p in ((-22, 11.5), (22, 11.5), (22, 18.4), (-22, 18.4))])


if __name__ == '__main__':
    for part in (loading, crosses, office): n0 = [len(k.f) for k in K.values()]; part(); print(part.__name__, *[len(k.f) - n for k, n in zip(K.values(), n0)], flush=True)
    for q in ((1147.4, 922.6, 128.8, 12.8, 0.7), (1189.4, 904.2, -51.6, 4.0, 2.1), (1174.3, 892.8, 38.4, 1.5, 3.7), (1219.0, 808.8, 38.8, 2.2, 1.3), (1191.3, 843.2, 128.8, 0.7, 2.3), (1208.5, 868.8, 38.3, 7.5, 2.2), (1210.2, 876.8, 38.3, 1.6, 4.8), (1199.0, 863.3, -51.7, 3.0, 2.3)): S.free(*q[:3], q[3] + 0.8, q[4] + 0.8)          # (the shops and roofs of the map that are gone or shorter by now, solid to a car without this)
    hide(S, (1199.1, 863.1), (1158.2, 924.3), (1193.2, 883.4), (1194.5, 817.6), (1185.7, 903.2), (1208.6, 869.0), (1175.3, 894.7), (1205.5, 826.3)); finish(S, K)
