"""The houses west of the start straight (tools/hel/blender/blocks.py), after street photographs of August 2026: Kaikukatu 5 in white plaster with its open top
floor and brick side, Lintulahdenkuja 2 and 4 and Lintulahdenkatu 5, the brick warehouses with glass storeys on their roofs.

    /tmp/bv/bin/python tools/hel/blender/thunder_start.py
"""
import thunder_things as things
from blocks import BRICK, C, DARK, PALE, STEEL, WHITE, Block, Kit, Polygon, Site, awning, box, dim, finish

S = Site('thunderstart', (900.0, 8480.0), 2.0); k, f = Kit(S.y0), Kit(S.y0, seed=9)
LIME, GREYBRICK, RUST, GREEN = 0xeeebe3, 0xb9a99b, 0x9a5647, 0x7d938c


def kaikukatu5():
    """Five floors in white render, square windows cut deep into it; the top one is a screen with the sky behind it. The side to Kaikukatu in brown brick."""
    B = Block(S, k, f, 167, 863, 8561, simp=1.2); top = B.top; row = 3.75; floor = top - 4 * row - 0.5; terrace = top - row + 0.1
    for w in B.sides():
        street, side = w.looks(20) and w.L > 30, w.looks(-49) and w.L > 30
        col, part = (0xa88573, 'brick') if side or w.looks(-132, 15) else (LIME, 'plaster')
        if w.L < 5: w.face(part, w.poly, w.tone(col)); continue
        bay = 4.55 if street or side else 4.2; up = w.grid(floor, 4, row, bay, 2.45, 2.35, 0.75, 1.0); h = min(3.75, up[0][2] - w.g - 0.45); low = w.grid(w.g, 1, 5, bay, 2.7, h, 0.12, 1.0) if h > 1.6 else []
        open_ = [r for r in up if r[2] > terrace] if street or side else []; shut = [r for r in up if r not in open_]
        Z = w.poly.difference(box(-1, terrace - 0.6, 99, 99)) if open_ else w.poly
        w.wall(part, col, shut + low, Z=Z, depth=0.55, nx=1, frame=0x6f747a, reveal=dim(col, 0.97), cell=2.4)
        if open_:                                                    # (the top floor's screen: seen through, a rail in each opening, its back a terrace)
            T = w.zone(terrace - 0.6); w.wall(part, col, open_, Z=T, depth=0.45, frame=None, reveal=dim(col, 0.97), kind='none')
            for s0, s1, y0, y1 in open_: w.rail(s0, s1, -0.2, y0, 0.75, 0xe9e9e6, 1.2, 0.14)
            b = T
            for r in open_: b = b.difference(box(*(round(r[q], 3) for q in (0, 2, 1, 3))))
            for c in C.traps(b): k.face(part, [w.P(s, -0.45, y) for s, y in c], dim(col, 0.9), (-w.n[0], -w.n[1], 0))
        if street:                                                   # the entrances: brown brick inside the first openings, a step, a dark door
            for r in low[:3]: w.box('brick', r[0], r[0] + 0.35, -0.55, -0.1, w.g, r[3], 0x9a6d5c, 'b')
            w.box('stone', low[0][0] - 0.3, low[0][1] + 0.3, 0, 0.5, w.g - 0.3, w.g + 0.12, 0xb7aca2, 'b')
    inner = B.poly.buffer(-7.0, join_style=2); U = B.upper(7.0, terrace, top - 0.2)
    B.roof(0xa9a49c, terrace); B.coping(0xe5e2da, 0.24, 0.05, 0.45)
    for w in U.sides(): w.panes(w.poly, 1.6, 3.4, y0=terrace, lo=0x8f9ba8, hi=0xc9d3de)
    U.roof(0xa29d95); U.coping(0xd8d5cd, 0.3, 0.15)
    # the white stair tower at its far end
    w = next(w for w in B.sides() if w.looks(20) and w.L > 30); a = w.at(0.0 if w.at(0)[1] > w.at(w.L)[1] else w.L); s0 = 0.0 if w.at(0)[1] > w.at(w.L)[1] else w.L - 8.4
    q = [w.at(s0, 0.02), w.at(s0 + 8.4, 0.02), w.at(s0 + 8.4, -8), w.at(s0, -8)]; t = Block(S, k, f, poly=Polygon(q), y0=top - 1, top=top + 4.4)
    for v in t.sides(): v.wall('plaster', LIME, [(v.L / 2 - 0.5, v.L / 2 + 0.5, top + 1.6, top + 2.6)], depth=0.3, frame=0x6f747a, nx=2, ny=2)
    t.roof(0xa29d95); t.coping(0xe5e2da, 0.24, 0.05, 0.3)
    return inner


def piers(w, floor, rows, row, bay, col, panel, m=0.0, m1=None):
    """Lintulahdenkuja 2's grid: brick piers, white windows, a brown slatted panel over each."""
    R = w.grid(floor, rows, row, bay, bay * 0.62, row - 0.5, 0.45, m, m1); top = floor + rows * row
    w.wall('brick', col, R, Z=w.zone(floor, top + 0.2), depth=0.16, kind='none', frame=None)
    for i, (s0, s1, y0, y1) in enumerate(R):
        w.pane(s0, s1, y0, y0 + 1.75, -0.16, i, 0xf2f0ea, nx=2, fw=0.08, lo=0xb9c0c8, hi=0xeceff2, cell=1.6, sill=0xd9d6cf)
        w.face('boards', box(s0, y0 + 1.75, s1, y1), panel, -0.14)
    return R


def lintulahdenkuja2():
    """Brick piers and white windows over a tall ground floor, a windowless gable of pale brick at the corner, two storeys of glass set back over the street."""
    B = Block(S, k, f, 220, 885, 8495, simp=1.0); brick = 0xb8745f; eaves = 24.9
    for w in B.sides():
        if w.L < 1.5: w.face('brick', w.poly, w.tone(brick)); continue
        if w.L < 7: w.face('brick', w.poly, w.tone(0xcdbfb0)); continue
        street = w.looks(16) or w.looks(25); row = 3.32; floor = eaves - 6 * row
        gable = w.L < 24 and (w.looks(105) or w.looks(-64, 10)); hi = eaves + 0.2 if street else w.y1
        if gable: w.face('brick', w.poly, w.tone(0xd2c4b4)); continue
        glass = w.zone(w.g - 0.5, floor - 0.35); w.face('brick', w.zone(w.y0, floor).difference(glass), w.tone(0xab6a56)); w.shops(glass, w.g, floor - 0.35 - w.g, 2.4, 0x2f3b3a, 0x3d4c50, fc=0x7f4f42)
        for i in range(int(w.L / 4.8) + 1): s = min(w.L - 0.4, max(0.4, i * 4.8)); w.pier(s, 0.8, 0.28, w.g - 0.5, floor, 0xb06f5b, 'brick')
        n = 6 if street else 8; piers(w, floor, 6, row, 2.4, brick, 0x8b5f4d, 0.6)
        for i in range(round(w.L / 2.4) + 1): w.pier(min(w.L - 0.1, max(0.1, i * w.L / round(w.L / 2.4))), 0.2, 0.1, floor, eaves, 0xd9cfc2)
        w.line(eaves, 0.3, 0.12, 0xd9d3c9, 'metal')
        if not street: w.panes(w.zone(eaves + 0.3), 1.5, 3.1, y0=eaves + 0.3, lo=0x8c9aa8, hi=0xc3cfdb)
    B.roof(0xa7a29a, eaves + 0.25)
    G = B.upper(2.6, eaves, B.top)
    for w in G.sides():
        w.panes(w.poly, 1.5, 3.1, y0=eaves + 0.3, lo=0x8c9aa8, hi=0xc9d6e2, h=(0.1, 0.16, 0xd9dcdd), v=(0.06, 0.07, 0xc3c8cb)); w.coping(0xd5d8d8)
    G.roof(0xa7a29a)
    for w in B.sides():                                              # (the pale steel frame before the glass, at the wall's own line)
        if not (w.looks(16) and w.L > 30): continue
        n = round(w.L / 4.8)
        for i in range(n + 1): s = w.L * i / n; k.bar('metal', w.P(s, -0.3, eaves), w.P(s, -0.3, B.top - 0.6), 0.16, 0.16, 0xd8dbdb, skip='az'); k.bar('metal', w.P(s, -0.3, B.top - 0.7), w.P(s, -2.6, B.top - 0.7), 0.14, 0.14, 0xd8dbdb)
        k.bar('metal', w.P(0, -0.3, B.top - 0.6), w.P(w.L, -0.3, B.top - 0.6), 0.2, 0.24, 0xd8dbdb); w.rail(0, w.L, -0.15, eaves + 0.3, 1.05, 0xd8dbdb, 1.6)


def store(w, brick, floor, rows, row, bay, ww, h, frame, foot, m=0.6):
    """A warehouse's wall: small wide windows in level rows."""
    R = w.grid(floor, rows, row, bay, ww, h, 1.2, m); low = w.grid(w.g, 1, 4, bay, ww * 1.15, floor - w.g - 1.1, 0.1, m)
    w.wall('brick', brick, R + low, Z=w.zone(-9, floor + rows * row + 0.5), depth=0.22, frame=frame, nx=3, lo=0xa9b2ba, hi=0xe6e8e8, cell=2.2, sill=0xc9c2b8)
    w.box('stone', 0, w.L, 0, 0.06, w.g - 0.6, w.g + 0.5, foot, 'b')


def lintulahdenkuja4():
    """The long brick warehouse of 1953 with two storeys of green glass along its roof."""
    B = Block(S, k, f, 216, 926, 8431, simp=2.2); eaves = 22.6; brick = 0xbd7259
    for w in B.sides():
        if w.L < 4: w.face('brick', w.poly, w.tone(brick)); continue
        store(w, brick, 5.4, 5, 3.25, 4.4, 2.3, 1.0, 0xe9e6de, 0x8f8a86); w.face('brick', w.zone(5.4 + 5 * 3.25 + 0.5, eaves + 0.6), brick); w.line(eaves + 0.35, 0.3, 0.14, 0xd9d3c9, 'metal')
        if w.L > 20:
            for i in range(1, int(w.L / 13.2)): w.pipe(i * 13.2, w.g, eaves, 0xe2ddd3)
            w.rail(0, w.L, -0.2, eaves + 0.65, 1.0, 0xb9c6c0, 2.2)
    B.roof(0x9d9a94, eaves + 0.4)
    G, H = B.upper(1.9, eaves + 0.3, 27.0), B.upper(1.2, 27.0, B.top)
    for w in G.sides(): w.panes(w.poly, 1.5, 4.0, y0=eaves + 0.3, lo=0x86a39d, hi=0xc6dbd4, h=(0.08, 0.12, 0xb9c6c0), v=(0.08, 0.08, 0xaebbb5))
    G.roof(0x8f9a96)
    for w in H.sides():                                              # (dark green blades, a hand apart, over all of the top storey)
        w.panes(w.poly, 1.6, 4.2, y0=27.0, lo=0x5e7770, hi=0x8aa59d, h=None, v=None)
        for y in [27.15 + 0.42 * i for i in range(int((B.top - 27.1) / 0.42))]: w.level(w.poly, y, 0.16, 0.12, 0x6f8c84, part='metal')
    H.roof(0x8f9a96); H.coping(0x9fb1aa, 0.3, 0.25)
    for w in B.sides():
        if w.L < 20: continue
        n = round(w.L / 6.6)
        for i in range(n + 1): s = w.L * i / n; k.bar('metal', w.P(s, -0.3, eaves + 0.6), w.P(s, -0.3, 26.8), 0.14, 0.14, 0xc3d0c9, skip='az')
        k.bar('metal', w.P(0, -0.3, 26.8), w.P(w.L, -0.3, 26.8), 0.16, 0.2, 0xc3d0c9)


def lintulahdenkatu5():
    """The warehouse of 1943: seven rows of slatted windows between flat brick piers, a red tiled roof with a band of light all round it."""
    B = Block(S, k, f, 243, 957, 8380, simp=1.5); eaves = 28.6; brick = 0xb0634f; row = 3.45; floor = eaves - 7 * row - 0.4
    for w in B.sides():
        if w.L < 4: w.face('brick', w.zone(-9, eaves), w.tone(brick)); continue
        store(w, brick, floor, 7, row, 4.15, 2.5, 1.15, 0xe2ded4, 0x8f8a86, 0.7); w.line(eaves - 0.35, 0.35, 0.3, 0xcfc6b9)
        n = max(1, round((w.L - 1.4) / 4.15)); b = (w.L - 1.4) / n
        for i in range(n + 1): w.pier(min(w.L - 0.35, max(0.35, 0.7 + i * b)), 0.75, 0.16, w.g - 0.6, eaves - 0.35, dim(brick, 1.03), 'brick')
        for i in range(1, n, 3): w.pipe(0.7 + i * b, w.g, eaves, 0xdcd8cf)
        for s0, s1, y0, y1 in w.grid(floor, 7, row, 4.15, 2.5, 1.15, 1.2, 0.7): w.slats(s0 + 0.06, s1 - 0.06, y0 + 0.08, y1 - 0.08, -0.12, 4, 0xd9d8d2)
    B.skirt(4.2, eaves, eaves + 2.6, 0xa65a48); T = B.upper(4.2, eaves + 2.4, B.top - 0.4)
    for w in T.sides():
        w.wall('metal', 0xcfccc4, w.grid(eaves + 2.4, 1, 3, 1.7, 1.25, 1.7, 0.9, 0.2), depth=0.08, frame=0xe5e3dc, nx=1, lo=0x9aa5b2, hi=0xd3dae4)
    T.skirt(3.2, B.top - 0.4, B.top + 0.9, 0xa65a48); T.upper(3.0, B.top, B.top + 0.8).roof(0x9a5a48, B.top + 0.75)


kaikukatu5(); lintulahdenkuja2(); lintulahdenkuja4(); lintulahdenkatu5()
things.start(S, k, f)
finish(S, k, f)
