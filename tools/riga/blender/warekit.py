"""What the recipes of the warehouses beside Riga's Central Market share (spikeri.py to spikeri5.py): a long house under a tiled or sheet roof, its gables, cross gables,
lean-tos and loading platforms, small windows with segmental heads, arched gates in pale casings, pilaster strips, a frieze of dentils under the eaves.

    w = Ware(S, K, (1096.1, 940.1), -51, (-19.1, 19.0), (-6.9, 6.7), (12.5, 12.5), 0.0, 16.7, 0xdd7d56, 0x8a8f94)
    F = w.front('n', gables=[(0.5, 6.5, 16.7)]); small(F, 4.0, 0.9, 8.6, 10.1); ...; w.close(F); w.roof(n=[(0.5, 6.5, 16.7)]); w.walls()

A house stands in a frame of its own: u along its ridge, v across it; its sides are n (looks to -v), s (+v), w (-u) and e (+u). Heights off the 3D model of the city (the roofs'
planes, some 10 cm), colours and windows off street photographs.
"""
import math

from riga import M, Turn, dim
import fronts
from tirguskit import late_of, near

CREAM, FRAME, DARK, GLASS, GREY, WOOD, BRICK, PIPE = 0xf1e8d4, 0x4a4f55, 0x3a3f45, 0x64798a, 0xb4b0aa, 0x8f745c, 0xb9674a, 0x9aa3a8
TH = 0.17


def ground(x, z, other=5.0):
    try: return float(M.ground(x, z))
    except Exception: return other


class Ware:
    def __init__(w, S, K, c, deg, U, V, eave, vr, ridge, col, roofc, part='plaster', over=0.55, verge=0.5, seed=1, trim=CREAM, key='main', gy=None, roof2=None, flush=0.0):
        w.flush = flush; w.S, w.t, w.c, w.U, w.V, w.e, w.vr, w.ridge, w.col, w.roofc, w.part, w.over, w.verge, w.seed, w.trim = S, S.turn(K[key], c, deg, K[key + 'fine']), c, U, V, eave, vr, ridge, col, roofc, part, over, verge, seed, trim
        w.gy = gy; w.sl = ((ridge - eave[0]) / (vr - V[0] + over), (ridge - eave[1]) / (V[1] + over - vr)); w.top = tuple(eave[i] + w.sl[i] * over - TH for i in (0, 1)); w.roof2 = roof2 or roofc

    def out(w, u, v): p = w.t.P(u, v); return p[0] + w.S.o[0], p[1] + w.S.o[1]
    def ground(w, u, v): return w.gy if w.gy is not None else ground(*w.out(u, v))

    def ends(w, side):
        (u0, u1), (v0, v1) = w.U, w.V; return {'n': ((u1, v0), (u0, v0)), 's': ((u0, v1), (u1, v1)), 'w': ((u0, v0), (u0, v1)), 'e': ((u1, v1), (u1, v0))}[side]

    def s(w, side, u):
        """Where the place u (v for a gable) of the house's frame is along that side's front."""
        a, b = w.ends(side); i = 0 if side in 'ns' else 1; return (u - a[i]) * (1 if b[i] > a[i] else -1)

    def front(w, side, gables=(), par=0.0, col=None, part=None, lit=0.12, y0=None, seed=0):
        """A side's wall as a front (tools/tln/blender/fronts.py), its top along the roof's underside; gables: (middle u, half its width, its peak); par: a gable raised over the roof."""
        a, b = w.ends(side); L = math.dist(a, b); ga, gb = w.ground(*a), w.ground(*b)
        if side in 'ns':
            y = w.top[0 if side == 'n' else 1]; T = [(0.0, y)]
            for uc, h, pk in sorted(gables, key=lambda g: w.s(side, g[0])): m = w.s(side, uc); T += [(max(0.0, m - h), y), *([(max(0.0, m - h) + 2e-3, y + w.flush), (m, pk), (min(L, m + h) - 2e-3, y + w.flush)] if w.flush else [(m, pk - TH)]), (min(L, m + h), y)]
            T.append((L, y)); T = [p for i, p in enumerate(T) if i == 0 or p[0] - T[i - 1][0] > 1e-3]
        else: T = [(0.0, w.top[0 if side == 'w' else 1] + par), (w.s(side, w.vr), w.ridge - TH + par), (L, w.top[1 if side == 'w' else 0] + par)]
        F = w.t.front(a, b, T, min(ga, gb) - 0.6 if y0 is None else y0, col or w.col, part=part or w.part, proud=0.0, yg=lambda s: ga + (gb - ga) * s / L, foot=0.93, seed=w.seed * 7 + 'nswe'.index(side) + seed, lit=lit); F.gy = (ga + gb) / 2; F.par = par; F.side = side
        return F

    def close(w, F, rows=()):
        F.done(rows=list(rows), ends='', cap=False)
        if F.par:
            F.copings(dim(w.trim, 1.03), 0.14, 0.1, -0.42); N = F.dirs()[0]
            for (s0, y0), (s1, y1) in zip(F.top, F.top[1:]): F.quad(F.part, [(s0, -0.36, y0 - F.par - 0.4), (s1, -0.36, y1 - F.par - 0.4), (s1, -0.36, y1), (s0, -0.36, y0)], dim(F.col, 0.9), (-N[0], -N[1], 0))

    def roof(w, n=(), s=(), par=(0, 0), step=4.0, part='paint', brackets=0.0, tone=None, seams=True, soffit=WOOD, skip=()):
        """The two slopes, those of the cross gables on each, their edges and the eaves' undersides; par: a gable end that stands over the roof (w, e); skip: stretches (side, u0, u1) without an eave."""
        t, (u0, u1), (v0, v1) = w.t, w.U, w.V; U0, U1 = u0 - (w.verge if not par[0] else -0.3), u1 + (w.verge if not par[1] else -0.3); f = t.small()
        for i, (g, G) in enumerate(((-1, n), (1, s))):
            ve, e, sl = (v0 - w.over, w.e[0], w.sl[0]) if g < 0 else (v1 + w.over, w.e[1], w.sl[1]); base = e + sl * w.over; P = []
            for uc, h, pk in G: pk -= w.flush; k = (pk - base) / h; P.append((uc, h + (0.0 if w.flush else 0.45), pk, k))
            def low(u):
                y = e
                for uc, H, pk, k in P:
                    if abs(u - uc) <= H + 1e-6: y = max(y, pk - k * abs(u - uc))
                return y
            cuts = sorted({U0, U1, *[x for uc, H, _, _ in P for x in (uc - H, uc, uc + H) if U0 < x < U1]}); cuts = [c + (d - c) * j / m for c, d in zip(cuts, cuts[1:]) for m in [max(1, round((d - c) / step))] for j in range(m)] + [U1]
            at = lambda y: ve - g * (y - e) / sl; up = (0, g * sl, 1); col = (w.roofc, w.roof2)[i]
            for j, (a, b) in enumerate(zip(cuts, cuts[1:])):
                ya, yb = low(a + 1e-5), low(b - 1e-5); c = dim(col, 0.96 + 0.07 * ((j * 3 + i) % 4) / 3) if tone is None else tone(j, i, (a + b) / 2)
                t.face(part, [(a, at(ya), ya), (b, at(yb), yb), (b, w.vr, w.ridge), (a, w.vr, w.ridge)], c, up)
                if max(ya, yb) <= e + 1e-3 and not any(q[0] == 'ns'[i] and q[1] <= (a + b) / 2 <= q[2] for q in skip):
                    t.face('paint', [(a, ve, e - TH), (b, ve, e - TH), (b, ve, e), (a, ve, e)], dim(col, 0.8), (0, g, 0)); t.face('wood', [(a, ve, e - TH), (b, ve, e - TH), (b, v0 if g < 0 else v1, e - TH + sl * w.over), (a, v0 if g < 0 else v1, e - TH + sl * w.over)], soffit, (0, g * 0.2, -1))
            for uc, H, pk, k in P:
                y = pk - k * H; vf = ve if not w.flush else (v0 if g < 0 else v1) - g * 0.05
                for h in (-1, 1):
                    q = [(uc, vf, pk), (uc + h * H, vf, y), (uc + h * H, at(max(e, y)), max(e, y)), (uc, at(pk), pk)]; q = [p for z, p in enumerate(q) if z == 0 or math.dist(p, q[z - 1]) > 1e-3]
                    if len(q) == 4 and abs(q[2][2] - q[1][2]) > 1e-3: q = [q[0], q[1], q[3]]
                    t.face(part, q, dim(col, 1.0 + 0.03 * h), (h * k, 0, 1))
                    if w.flush: continue
                    t.face('paint', [(uc, vf, pk - TH), (uc + h * H, vf, y - TH), (uc + h * H, vf, y), (uc, vf, pk)], dim(col, 0.8), (0, g, 0)); vw = v0 if g < 0 else v1
                    t.face('wood', [(uc, vf, pk - TH), (uc + h * H, vf, y - TH), (uc + h * H, vw, y - TH), (uc, vw, pk - TH)], soffit, (-h * k, 0, -1)); t.face('paint', [(uc + h * H, vf, y - TH), (uc + h * H, vw, y - TH), (uc + h * H, vw, y), (uc + h * H, vf, y)], dim(col, 0.8), (h, 0, 0))
            for x, d, pr in ((U0, -1, par[0]), (U1, 1, par[1])):
                if pr: continue
                t.face('paint', [(x, ve, e - TH), (x, w.vr, w.ridge - TH), (x, w.vr, w.ridge), (x, ve, e)], dim(col, 0.8), (d, 0, 0)); x1 = x - d * w.verge; t.face('wood', [(x, ve, e - TH), (x, w.vr, w.ridge - TH), (x1, w.vr, w.ridge - TH), (x1, ve, e - TH)], soffit, (0, g * 0.1, -1))
            if brackets:
                m = round((u1 - u0) / brackets)
                for j in range(m + 1):
                    u = u0 + 0.1 + (u1 - u0 - 0.2) * j / m
                    if low(u) <= e + 1e-3: f.box('wood', u - 0.07, u + 0.07, *sorted((ve - g * 0.06, (v0 if g < 0 else v1))), e - TH - 0.14, e - TH + 0.02, soffit, 't')
            if seams:                                                                  # (the sheets' folds, laid on after the shade is worked out: they would throw it over the corners under them)
                q = Turn(late_of(t.fine), t.o, t.a); m = round((U1 - U0) / 1.3)
                for j in range(1, m):
                    u = U0 + (U1 - U0) * j / m; y = low(u); q.face('paint', [(u - 0.035, at(y), y + 0.015), (u + 0.035, at(y), y + 0.015), (u + 0.035, w.vr, w.ridge + 0.015), (u - 0.035, w.vr, w.ridge + 0.015)], dim(col, 1.1), up)
        t.box('paint', U0, U1, w.vr - 0.16, w.vr + 0.16, w.ridge - 0.08, w.ridge + 0.08, dim(w.roofc, 1.08), 'b')

    def crest(w, F, col=None, turret=None, block=(1.1, 1.0), ends=True, tc=None):
        """The stones along the edges of a front's gables that stand over the roof, and a small brick block at each peak (and, on a gable end, at its two shoulders)."""
        c = col or dim(w.trim, 1.03); T = F.top; F.copings(c, 0.13, 0.12, -0.42, only=lambda s0, y0, s1, y1: s1 - s0 > 0.3 and abs(y1 - y0) > 0.3); N = F.dirs()[0]; tc = tc or F.col
        for (s0, y0), (s1, y1) in zip(T, T[1:]):
            if s1 - s0 > 0.3 and abs(y1 - y0) > 0.3: b = F.par + 0.4 if F.side in 'we' else w.flush + 0.4; F.quad(F.part, [(s0, -0.36, y0 - b), (s1, -0.36, y1 - b), (s1, -0.36, y1), (s0, -0.36, y0)], dim(F.col, 0.9), (-N[0], -N[1], 0))
        for i in range(1, len(T) - 1):
            if T[i][1] > T[i - 1][1] + 0.3 and T[i][1] > T[i + 1][1] + 0.3: w.turret(F, *T[i], *block, tc, c)
        if ends and F.side in 'we':
            for s in (0.5, F.L - 0.5): w.turret(F, s, F.topat(s) - 0.1, block[0] * 0.95, block[1] * 0.75, tc, c)

    def turret(w, F, s, y, a, h, col, cap):
        N = F.dirs()[0]; B = (-N[0], -N[1], 0); F.quad(F.part, [(s - a / 2, -0.7, y - 0.75), (s + a / 2, -0.7, y - 0.75), (s + a / 2, -0.7, y + h), (s - a / 2, -0.7, y + h)], dim(col, 0.96), B); F.quad('plaster', [(s - a / 2 - 0.12, -0.82, y + h), (s + a / 2 + 0.12, -0.82, y + h), (s + a / 2 + 0.12, -0.82, y + h + 0.16), (s - a / 2 - 0.12, -0.82, y + h + 0.16)], cap, B)
        F.box(F.part, s - a / 2, s + a / 2, -0.7, 0.16, y - 0.75, y + h, col, ''); F.box('plaster', s - a / 2 - 0.12, s + a / 2 + 0.12, -0.82, 0.28, y + h, y + h + 0.16, cap, ''); F.box('plaster', s - a / 2, s + a / 2, -0.7, 0.16, y + h + 0.16, y + h + 0.3, cap, 'b')

    def walls(w, top=None, U=None, V=None):
        (u0, u1), (v0, v1) = U or w.U, V or w.V; w.S.wall(*[w.out(*p) for p in ((u0, v0), (u0, v1), (u1, v1), (u1, v0), (u0, v0))], top=top or min(w.e)); w.S.clear(*[w.out(*p) for p in ((u0 - 1, v0 - 1), (u1 + 1, v0 - 1), (u1 + 1, v1 + 1), (u0 - 1, v1 + 1))])

    def chimney(w, u, v, h=1.6, a=0.9, b=0.6, col=0xb9836c):
        i = 0 if v < w.vr else 1; y = w.ridge - w.sl[i] * abs(v - w.vr); w.t.box('brick', u - a / 2, u + a / 2, v - b / 2, v + b / 2, y - 0.6, y + h, col, 'b'); w.t.box('concrete', u - a / 2 - 0.08, u + a / 2 + 0.08, v - b / 2 - 0.08, v + b / 2 + 0.08, y + h, y + h + 0.12, 0xd9d2c6, 'b')

    def shed(w, u0, u1, v0, v1, y0, y1, col, roofc, fr=None, side=-1, base=None):
        """A closed lean-to before the long side (side -1 n, 1 s): v0 its outer line, y0 its eave there, y1 where its roof meets the wall; fr(F, L): what its front has."""
        a, b = ((u1, v0), (u0, v0)) if side < 0 else ((u0, v0), (u1, v0)); L = u1 - u0; gy = w.ground((u0 + u1) / 2, v0); F = w.t.front(a, b, y0 - TH, gy - 0.6, col, part=w.part, proud=0.0, yg=lambda s: gy, foot=0.93, seed=w.seed + 21, lit=0.4); F.gy = gy
        if fr: fr(F, L)
        F.done(ends='', cap=False)
        for u, d in ((u0, -1), (u1, 1)): w.t.face(w.part, [(u, v0, gy - 0.6), (u, v1, gy - 0.6), (u, v1, y1 - TH), (u, v0, y0 - TH)], dim(col, 0.97), (d, 0, 0))
        o = 0.45 * side; sl = (y1 - y0) / abs(v1 - v0); n = max(1, round(L / 4))
        for i in range(n):
            p, q = u0 - 0.3 + (L + 0.6) * i / n, u0 - 0.3 + (L + 0.6) * (i + 1) / n; w.t.face('paint', [(p, v0 + o, y0 - sl * 0.45), (q, v0 + o, y0 - sl * 0.45), (q, v1, y1), (p, v1, y1)], dim(roofc, 0.95 + 0.08 * (i % 2)), (0, side * sl, 1)); w.t.face('paint', [(p, v0 + o, y0 - sl * 0.45 - 0.16), (q, v0 + o, y0 - sl * 0.45 - 0.16), (q, v0 + o, y0 - sl * 0.45), (p, v0 + o, y0 - sl * 0.45)], dim(roofc, 0.8), (0, side, 0))
        w.t.face('wood', [(u0 - 0.3, v0 + o, y0 - sl * 0.45 - 0.15), (u1 + 0.3, v0 + o, y0 - sl * 0.45 - 0.15), (u1 + 0.3, v0, y0 - TH), (u0 - 0.3, v0, y0 - TH)], WOOD, (0, 0, -1))
        for u, d in ((u0 - 0.3, -1), (u1 + 0.3, 1)): w.t.face('paint', [(u, v0 + o, y0 - sl * 0.45 - 0.16), (u, v1, y1 - 0.16), (u, v1, y1), (u, v0 + o, y0 - sl * 0.45)], dim(roofc, 0.8), (d, 0, 0))
        w.walls(top=y0, U=(u0, u1), V=tuple(sorted((v0, v1)))); return F

    def dock(w, u0, u1, v0, v1, y0, y1, roofc, h=1.1, back=2.2, post=0x6f7a78, every=4.4, plat=0xcfc8bc, side=-1, stairs=(), load=True, solid=True):
        """An open roof on posts over a loading platform along the long side: the roof from v0 (y0 high) to v1 at the wall (y1), the platform h high and `back` in from the roof's edge."""
        t, f = w.t, w.t.small(); L = u1 - u0; gy = w.ground((u0 + u1) / 2, v0); n = max(1, round(L / 3.6)); sl = (y1 - y0) / abs(v1 - v0); vp = v0 - side * back
        for i in range(n):
            p, q = u0 + L * i / n, u0 + L * (i + 1) / n; t.face('paint', [(p, v0, y0), (q, v0, y0), (q, v1, y1), (p, v1, y1)], dim(roofc, 0.95 + 0.08 * (i % 2)), (0, side * sl, 1)); t.face('sheet', [(p, v0, y0 - 0.12), (q, v0, y0 - 0.12), (q, v1, y1 - 0.12), (p, v1, y1 - 0.12)], dim(roofc, 0.72), (0, 0, -1))
        t.face('paint', [(u0, v0, y0 - 0.3), (u1, v0, y0 - 0.3), (u1, v0, y0), (u0, v0, y0)], dim(roofc, 0.85), (0, side, 0))
        for u, d in ((u0, -1), (u1, 1)): t.face('paint', [(u, v0, y0 - 0.16), (u, v1, y1 - 0.16), (u, v1, y1), (u, v0, y0)], dim(roofc, 0.85), (d, 0, 0))
        m = max(1, round(L / every))
        for i in range(m + 1):
            u = u0 + 0.25 + (L - 0.5) * i / m; ya = y0 + sl * back - 0.15; t.box('metal', u - 0.08, u + 0.08, vp - 0.08, vp + 0.08, gy + (h if h else 0), ya, post, 'bt'); f.bar('metal', (u, vp, ya - 1.0), (u, vp + side * 1.1, ya - 0.35), 0.07, 0.07, post); f.bar('metal', (u, vp, ya - 0.1), (u, v0 - side * 0.1, y0 - 0.18), 0.08, 0.1, post)
        if h:
            a, b = sorted((vp + side * 0.25, v1)); t.box('concrete', u0 + 0.2, u1 - 0.2, a, b, gy - 0.5, gy + h, plat, 'b'); f.box('wood', u0 + 0.2, u1 - 0.2, *sorted((vp + side * 0.25, vp + side * 0.36)), gy + h - 0.28, gy + h - 0.02, 0xa98c6c, '')
            for u in stairs:
                for j in range(5): t.box('concrete', u - 0.9, u + 0.9, *sorted((vp + side * 0.25, vp + side * (0.25 + 0.3 * (5 - j)))), gy + h * j / 6 - (0.4 if j == 0 else 0), gy + h * (j + 1) / 6, dim(plat, 1.04), 'b')
            if solid: w.S.wall(*[w.out(u, v) for u, v in ((u0 + 0.2, a), (u0 + 0.2, b), (u1 - 0.2, b), (u1 - 0.2, a), (u0 + 0.2, a))], top=gy + 3.0)
            if load:                                                                   # (goods waiting on it: crates and sacks on pallets)
                import random; r = random.Random(w.seed)
                for i in range(int(L / 3.4)):
                    if r.random() < 0.35: continue
                    u, v = u0 + 1.6 + 3.4 * i + r.uniform(-0.6, 0.6), (a + b) / 2 + side * r.uniform(-0.1, 0.5); k = r.uniform(0.7, 1.5); f.box('wood', u - 0.6, u + 0.6, v - 0.45, v + 0.45, gy + h, gy + h + 0.14, 0xbf9f78, 'b'); f.box('boards', u - 0.55, u + 0.55, v - 0.4, v + 0.4, gy + h + 0.14, gy + h + 0.14 + k, r.choice((0xd8b98a, 0xc9a274, 0xb8c6b2, 0xd9c8a6)), 'b')
        return gy


# ---------------------------------------------------------------- what a front has
def pil(F, s, y1, w=0.9, col=CREAM, p=0.12, foot=True, part='plaster'):
    F.box(part, s - w / 2, s + w / 2, 0, p, F.y0, y1, col, 'bt')


def small(F, s, w, y0, y1, head='seg', rise=0.1, tone=GLASS, frame=FRAME, nx=2, ny=3, sill=None, depth=0.3, blind=None, case=0.0, cc=CREAM, lit=None, arch=None):
    """A warehouse's small window under a flat arch; blind: a niche of that colour; arch: a course of upright bricks over it (its colour)."""
    was, fronts.N_ARC = fronts.N_ARC, 4; o = F.cut(s, w, y0, y1, head, rise if head else 0, depth); fronts.N_ARC = was
    if blind: F.pane(o, o['s0'], o['s1'], y0, y1, depth, blind, F.part)
    else:
        F.pane(o, o['s0'], o['s1'], y0, y1, depth, lambda u, v, y: dim(tone, 0.8) if y < y0 + 0.02 else dim(tone, 1.2), 'lamp' if lit else 'glass', bool(lit)) if not lit else F.glaze(o, depth, None, True, False); G = near(F)
        G.bars(o, depth, depth - 0.07, frame, [(o['s0'] + w * i / nx, 0.05) for i in range(1, nx)], [(y0 + (y1 - y0) * j / ny, 0.045) for j in range(1, ny)], 0.07)
    if sill is not None: F.box('plaster' if F.part == 'plaster' else 'stone', s - w / 2 - 0.1, s + w / 2 + 0.1, 0, 0.12, y0 - 0.14, y0, sill, '')
    if case: F.casing(o, case, cc, 0.05)
    if arch is not None: near(F).quad(F.part, [(s - w / 2 - 0.12, 0.02, y1 - rise - 0.02), (s + w / 2 + 0.12, 0.02, y1 - rise - 0.02), (s + w / 2 + 0.2, 0.02, y1 + 0.26), (s - w / 2 - 0.2, 0.02, y1 + 0.26)], arch, F.dirs()[0]) if False else F.box(F.part, s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.04, y1 + 0.02, y1 + 0.22, arch, '')
    return o


def gate(F, s, w, h, rise=0.5, col=0x8fa39a, case=0.32, cc=CREAM, kind='boards', leaves=2, depth=0.38, y=0.03, frame=DARK, light=0.0):
    """An arched gate in the wall, h high, its casing pale; kind: boards, or glass in a dark frame."""
    was, fronts.N_ARC = fronts.N_ARC, 8; g = F.yg(s) + y; o = F.cut(s, w, g, g + h, 'seg' if rise else None, rise, depth); fronts.N_ARC = was; N = F.dirs()[0]; G = near(F)
    if kind == 'glass':
        F.glaze(o, depth, lit=True, curtain=False); F.bars(o, depth, depth - 0.09, frame, [(o['s0'] + w * i / leaves, 0.11) for i in range(1, leaves)], [(g + h - rise - 0.1, 0.1)], 0.12); F.pane(o, o['s0'], o['s1'], g, g + 0.5, depth - 0.095, frame, 'metal')
    else:
        F.pane(o, o['s0'], o['s1'], g, g + h, depth, col, 'boards')
        for i in range(1, leaves): G.box('metal', o['s0'] + w * i / leaves - 0.03, o['s0'] + w * i / leaves + 0.03, -depth, -depth + 0.04, g, g + h - 0.02, dim(col, 0.6), 'b')
        for i in range(leaves):
            a, b = o['s0'] + w * i / leaves + 0.06, o['s0'] + w * (i + 1) / leaves - 0.06
            for q in (0.16, 0.76): G.box('metal', a, b, -depth, -depth + 0.05, g + (h - rise) * q, g + (h - rise) * q + 0.1, dim(col, 0.72), '')
    if case: F.casing(o, case, cc, 0.06)
    F.box('stone', s - w / 2, s + w / 2, -depth, 0.08, F.y0, g + 0.02, 0xbdb6ab, 'b')
    return o


def trio(F, s, w, y0, y1, frame=0x4a5258, sill=None, lit=None, tone=GLASS):
    """A window of three lights with their own panes above."""
    o = F.cut(s, w, y0, y1, depth=0.2); F.glaze(o, 0.2, tone, lit, False); F.bars(o, 0.2, 0.12, frame, [(o['s0'] + w / 3, 0.07), (o['s0'] + 2 * w / 3, 0.07)], [(y1 - (y1 - y0) * 0.32, 0.07)], 0.07)
    if sill: F.box('plaster', s - w / 2 - 0.12, s + w / 2 + 0.12, 0, 0.13, y0 - 0.12, y0, sill, '')
    return o


EDGE = [(0.0, 0.0), (0.08, 0.02), (0.12, 0.16), (0.34, 0.24), (0.34, 0.4), (0.4, 0.44), (0.4, 0.54), (0.0, 0.6)]          # (the straight cornices of the 1930s)


def sign(F, s, y, r, kind='diamond', col=None, d=0.05):
    """An ornament let into the wall: a diamond, a round, a cross."""
    G = near(F); N = F.dirs()[0]; c = col or dim(F.col, 0.72)
    if kind == 'cross': G.box('plaster', s - r * 0.16, s + r * 0.16, 0, 0.012, y - r, y + r, c, ''); G.box('plaster', s - r * 0.62, s + r * 0.62, 0, 0.012, y + r * 0.1, y + r * 0.42, c, ''); return
    n = 4 if kind == 'diamond' else 10; P = [(s + r * math.cos(math.pi / 2 + 2 * math.pi * i / n), y + r * math.sin(math.pi / 2 + 2 * math.pi * i / n)) for i in range(n)]
    for i in range(1, n - 1): G.quad(F.part, [(P[j][0], 0.012, P[j][1]) for j in (0, i, i + 1)], c, N)
    if n == 4:
        for p, q in zip(P, P[1:] + P[:1]): e = ((q[0] - s) * 1.3 + s, (q[1] - y) * 1.3 + y); b = ((p[0] - s) * 1.3 + s, (p[1] - y) * 1.3 + y); G.quad(F.part, [(p[0], d, p[1]), (q[0], d, q[1]), (e[0], d, e[1]), (b[0], d, b[1])], dim(F.col, 1.08), N)


def pipes(F, ss, y1, col=PIPE):
    for s in ss: near(F).pipe(s, F.yg(s) + 0.1, y1, col, 0.06, 0.2)


def frieze(F, y, h=0.5, col=None, s0=0.0, s1=None, p=0.12, gap=0.3, part=None, teeth=True):
    """The bricks' own cornice: a course that stands out over a row of teeth (near only)."""
    c = col or dim(F.col, 1.05); s1 = F.L if s1 is None else s1; part = part or F.part; F.box(part, s0, s1, 0, p, y + h * 0.55, y + h, c, '')
    if teeth: near(F).dentils(s0, s1, y + h * 0.12, dim(c, 0.98), h * 0.43, 0.16, gap, p * 0.85, part)


def slopes(F, h=0.42, p=0.12, col=None, part=None, drop=0.12, every=0.55):
    """The same along a gable's two slopes: a band under the roof with teeth that hang from it."""
    c = col or dim(F.col, 1.05); N = F.dirs()[0]; part = part or F.part; G = near(F)
    for (s0, y0), (s1, y1) in zip(F.top, F.top[1:]):
        if s1 - s0 < 0.3: continue
        a, b = y0 - drop, y1 - drop; F.quad(part, [(s0, p, a - h * 0.5), (s1, p, b - h * 0.5), (s1, p, b), (s0, p, a)], c, N); F.quad(part, [(s0, 0, a - h * 0.5), (s1, 0, b - h * 0.5), (s1, p, b - h * 0.5), (s0, p, a - h * 0.5)], dim(c, 0.8), (0, 0, -1)); n = int((s1 - s0) / every)
        for i in range(n): s = s0 + (s1 - s0) * (i + 0.5) / n; y = a + (b - a) * (i + 0.5) / n - h * 0.5; G.box(part, s - 0.1, s + 0.1, 0, p * 0.85, y - h * 0.5, y + 0.12, c, 't')


def solid(S, t, *pts, top=13.0, gap=False):
    """What a car meets of a block: walls round these corners of turn t, (u0, v0), (u0, v1), (u1, v1), (u1, v0) being the way round that holds whoever is outside (so a hall
    stops a car whether or not the map's own house is in its square yet); gap: not closed, the last corner is not joined to the first."""
    q = [(t.P(*p)[0] + S.o[0], t.P(*p)[1] + S.o[1]) for p in pts]; S.wall(*q, *([] if gap else q[:1]), top=top)


def hide(S, *at):
    """The map's own houses these places stand in give way (once its squares have their houses: run the recipe again then). A car goes on meeting them where nothing is freed."""
    import numpy as np
    done, none = set(), []
    for x, z in at:
        s = M.square(int((x - M.G) // M.S), int((z - M.G) // M.S)); X, B = s['X'], s['B']; hit = None
        if len(X):
            A, C, D = X[:, 0][:, [0, 2]], X[:, 1][:, [0, 2]], X[:, 2][:, [0, 2]]; p = np.array((x, z)); f = lambda u, v: (v[:, 0] - u[:, 0]) * (p[1] - u[:, 1]) - (v[:, 1] - u[:, 1]) * (p[0] - u[:, 0])
            a, b, c = f(A, C), f(C, D), f(D, A); i = np.flatnonzero((((a >= 0) & (b >= 0) & (c >= 0)) | ((a <= 0) & (b <= 0) & (c <= 0))) & (np.abs(a + b + c) > 1e-3))
            if not len(i): m = X.mean(1); d = np.hypot(m[:, 0] - x, m[:, 2] - z); i = [int(d.argmin())] if d.min() < 3.0 else []
            if len(i): hit = int(B[i[0]])
        if hit is None: none.append((x, z)); continue
        # (the number is only the height of a house's foot, and a market of like kiosks has several of the same: the one meant is the triangles that hang together with this point)
        i = np.flatnonzero(B == hit); T = X[i][:, :, [0, 2]]; near = np.hypot(*(T.mean(1) - (x, z)).T) < 90; T = T[near]; lo, hi = T.min(1) - 0.3, T.max(1) + 0.3
        on = (lo[:, 0] <= x) & (hi[:, 0] >= x) & (lo[:, 1] <= z) & (hi[:, 1] >= z)
        if not on.any(): on[np.hypot(*(T.mean(1) - (x, z)).T).argmin()] = True
        while True:                                                                        # (grown from it, box by box)
            l, h = lo[on], hi[on]; new = np.array([((l[:, 0] <= hi[j, 0]) & (h[:, 0] >= lo[j, 0]) & (l[:, 1] <= hi[j, 1]) & (h[:, 1] >= lo[j, 1])).any() for j in range(len(T))]) | on
            if new.sum() == on.sum(): break
            on = new
        q = T[on].reshape(-1, 2); c = (q.min(0) + q.max(0)) / 2; key = (hit, round(float(c[0])), round(float(c[1])))
        if key in done: continue
        r = float(np.hypot(*(q - c).T).max()); done.add(key); S.house(hit, x, z, hide=True, r=max(20, round(r) + 2), reach=round(r) + 2)
        H = S.houses[-1]; H.update(x=round(float(c[0]), 1), z=round(float(c[1]), 1)); H.pop('sq', None); sq = lambda a, b: f'{int((a - M.G) // M.S)}_{int((b - M.G) // M.S)}'
        if sq(*c) != sq(x, z): H['sq'] = sq(x, z)                                          # (its middle lies in the square next to the one that holds it)
    if none: print('no house of the map at', none, '(run this recipe again when its squares have their houses: tools/riga/roofs.py)')
    if done: print(len(done), 'houses of the map give way')


# ---------------------------------------------------------------- what stands before the market's warehouses
def shops(S, t, L, D, gy, y0=2.75, y1=3.9, seed=1, col=0x8c6a58, roofc=0x6a5f5c, awn=0x6fb5a6, porch=None):
    """A row of small shops leaning on a wall: L long, D deep, their front to -v, the wall at v = 0; shutters and lit windows in turn under a dark tiled roof, a cloth awning
    over some; porch: where a small gable stands over a way in."""
    import random
    r = random.Random(seed); F = t.front((L / 2, -D), (-L / 2, -D), gy + y0, gy - 0.4, col, proud=0.0, yg=lambda s: gy, foot=0.94, seed=seed, lit=1.0); n = max(2, round(L / 2.6)); d = L / n; G = near(F)
    for i in range(n):
        s = d * (i + 0.5); w = d - 0.3
        if porch is not None and abs(s - porch) < d * 0.5: gate(F, s, 1.7, 2.35, 0, 0x5d4a42, 0.0, kind='glass', leaves=2, depth=0.4); continue
        if (i + seed) % 3 == 0: F.box('sheet', s - w / 2, s + w / 2, 0.0, 0.05, gy + 0.12, gy + 2.4, 0xc9ced0, 'b'); [G.box('metal', s - w / 2, s + w / 2, 0.05, 0.065, gy + 0.3 + 0.3 * j, gy + 0.33 + 0.3 * j, 0xaab2b6, 'b') for j in range(7)]
        else:
            F.shop(s, w, gy + 0.05, gy + 2.35, nx=2, frame=0x4f4640, depth=0.5, riser=0.55)
            for j in range(3): x = s - w * 0.3 + w * 0.3 * j; G.box('plaster', x - 0.26, x + 0.26, -0.05, 0.42, gy + 0.05, gy + 0.55 + 0.12 * (j % 2), r.choice((0xe8a89a, 0xf0cf8a, 0xa9cfc4, 0xb9b4dc, 0xf3e6d2)), 'b')
            if r.random() < 0.7: F.awning(s - w / 2 - 0.1, s + w / 2 + 0.1, gy + 2.62, r.choice((awn, 0xf0b9a0, awn, 0xf3e2b0)), 1.15, 0.4)
    F.done(ends='', cap=False); sl = (y1 - y0) / D
    for u, h in ((-L / 2, -1), (L / 2, 1)): t.face('plaster', [(u, -D, gy - 0.4), (u, 0, gy - 0.4), (u, 0, gy + y1), (u, -D, gy + y0)], dim(col, 0.96), (h, 0, 0))
    m = max(1, round(L / 4))
    for i in range(m): a, b = -L / 2 - 0.25 + (L + 0.5) * i / m, -L / 2 - 0.25 + (L + 0.5) * (i + 1) / m; t.face('pantiles', [(a, -D - 0.5, gy + y0 + 0.1 - sl * 0.5), (b, -D - 0.5, gy + y0 + 0.1 - sl * 0.5), (b, 0, gy + y1 + 0.1), (a, 0, gy + y1 + 0.1)], roofc, (0, -sl, 1)); t.face('wood', [(a, -D - 0.5, gy + y0 - 0.08 - sl * 0.5), (b, -D - 0.5, gy + y0 - 0.08 - sl * 0.5), (b, -D - 0.5, gy + y0 + 0.1 - sl * 0.5), (a, -D - 0.5, gy + y0 + 0.1 - sl * 0.5)], 0x6b4a3e, (0, -1, 0))
    t.face('wood', [(-L / 2 - 0.25, -D - 0.5, gy + y0 - 0.08 - sl * 0.5), (L / 2 + 0.25, -D - 0.5, gy + y0 - 0.08 - sl * 0.5), (L / 2 + 0.25, -D, gy + y0), (-L / 2 - 0.25, -D, gy + y0)], 0x7d5f4e, (0, 0, -1))
    if porch is not None:
        u = L / 2 - porch
        for h in (-1, 1): t.face('pantiles', [(u, -D - 1.0, gy + 3.75), (u + h * 1.9, -D - 1.0, gy + 2.62), (u + h * 1.9, -D + 0.6, gy + 2.62), (u, -0.4, gy + 3.75)], roofc, (h * 0.6, 0, 1)); t.box('wood', u + h * 1.7 - 0.06, u + h * 1.7 + 0.06, -D - 0.9, -D - 0.78, gy, gy + 2.7, 0x6b4a3e, 'bt')
        t.face('boards', [(u - 1.8, -D - 0.95, gy + 2.62), (u + 1.8, -D - 0.95, gy + 2.62), (u, -D - 0.95, gy + 3.7)], 0xb0564e, (0, -1, 0))
    q = lambda *p: (t.P(*p)[0] + S.o[0], t.P(*p)[1] + S.o[1]); S.wall(*[q(*p) for p in ((-L / 2, -D), (-L / 2, 0), (L / 2, 0), (L / 2, -D), (-L / 2, -D))], top=gy + y0); S.clear(*[q(*p) for p in ((-L / 2 - 1, -D - 1.2), (L / 2 + 1, -D - 1.2), (L / 2 + 1, 0), (-L / 2 - 1, 0))])


# ---------------------------------------------------------------- the old warehouse quarter by the river: golden brick with red strips
BUFF, RED, BLACK = 0xecc98c, 0xc77a55, 0x4b4549


def shutters(F, s, w, y0, y1, col=BLACK, a=0.5):
    """The two leaves of a window or a gate folded back on the wall."""
    G = near(F)
    for h in (-1, 1): m = s + h * (w / 2 + a / 2 + 0.06); G.box('boards', m - a / 2, m + a / 2, 0, 0.06, y0, y1, col, 'b')


def store(S, K, c, deg, U, V, eave, ridge, roofc, roof2=None, n=(), s=(), h=3.0, rows=((1.3, 2.6), (4.9, 6.2), (7.7, 8.8)), wall=BUFF, red=RED, vr=0.0, seed=1, flush=0.8, gy=None, gates=(), lights=6, base=0xcfc6b8, strips=True, ends='we', every=3.1):
    """One of them: walls of golden brick between red strips, a red corbel under every eave, cross gables (n, s: (middle, peak of the roof there)) and gable ends that stand
    over the roof with a small block at the peak and the shoulders, arched gates, windows under red arches; gates: numbers of the plain bays that have one."""
    w = Ware(S, K, c, deg, U, V, (eave, eave), vr, ridge, wall, roofc, 'brick', over=0.3, seed=seed, trim=0xd8cdbd, roof2=roof2, flush=flush, gy=gy); P, N = red, {'n': [(u, h, p + flush) for u, p in n], 's': [(u, h, p + flush) for u, p in s]}; k = 0
    def big(F, m, a, b, sh=True, ww=1.4): o = small(F, m, ww, F.gy + a, F.gy + b, 'seg', 0.22, nx=2, ny=3, arch=P, sill=base, depth=0.28); shutters(F, m, ww, F.gy + a, F.gy + b - 0.2) if sh else None; return o
    def bay(F, m, i, r):
        """A plain stretch's upright row of small windows, or a gate with one over it."""
        nonlocal k
        if i in gates: gate(F, m, 2.3, 3.1, 0.55, BLACK, 0.0, kind='boards' if (i + seed) % 2 else 'glass', depth=0.35); k += 1; r = r[1:]
        for a, b in r: small(F, m, 0.8, F.gy + a, F.gy + b, 'seg', 0.12, ny=2, arch=P, sill=base)
    for side in 'ns':
        F = w.front(side, gables=N[side], lit=0.05); gy_, L = F.gy, F.L; mid = sorted(w.s(side, g[0]) for g in N[side]); cut = [0.42, *[x for m in mid for x in (m - h - 0.05, m + h + 0.05)], L - 0.42]
        for x in cut: pil(F, x, F.topat(min(L - 0.1, max(0.1, x))) - 0.4, 0.84, P, 0.13, part='brick') if strips or x in (cut[0], cut[-1]) else None
        i = 0
        for a, b in zip(cut, cut[1:]):
            m = (a + b) / 2
            if any(abs(m - q) < 0.3 for q in mid):                                     # (under a cross gable: a gate, a wide window, a pair, a slit up in the point)
                if (len(rows) > 2): big(F, m, rows[1][0] - 0.1, rows[1][1] + 0.35, False, 1.3); [small(F, m + d, 0.75, F.gy + rows[2][0], F.gy + rows[2][1], 'seg', 0.1, ny=2, arch=P, sill=base) for d in (-0.62, 0.62)]
                else: big(F, m, rows[1][0] - 0.1, rows[1][1] + 0.3, False, 1.2)
                gate(F, m, 2.5, 3.2, 0.6, BLACK, 0.0, kind='glass' if (seed + round(m)) % 2 else 'boards', depth=0.35); shutters(F, m, 2.5, F.gy + 0.1, F.gy + 2.6, a=0.9)
                pk = max(y for _, y in F.top); small(F, m, 0.6, pk - 2.5, pk - 1.45, 'seg', 0.15, nx=1, ny=1, blind=dim(wall, 0.72), arch=P)
                [small(F, m + d, 0.7, F.gy + rows[0][0], F.gy + rows[0][1], 'seg', 0.1, ny=2, arch=P) for d in (-h + 0.75, h - 0.75)] if h > 3.2 else None
            elif b - a > 1.7:
                q = max(1, round((b - a) / every))
                for j in range(q): bay(F, a + (b - a) * (j + 0.5) / q, i, rows); i += 1
        for y in (rows[1][0] - 0.75, *([rows[2][0] - 0.65] if len(rows) > 2 else ())): F.box('brick', 0, L, 0, 0.06, gy_ + y, gy_ + y + 0.16, P, '') if strips or y == rows[1][0] - 0.75 else None
        slopes(F, 0.55, 0.16, P, drop=0.25, every=0.6); foot(F, base) if False else F.plinth(0.55, base, 0.08, 'concrete'); pipes(F, [0.95, L - 0.95], F.top[0][1] - 0.1, 0x6e757b)
        if N[side]: w.crest(F, block=(0.95, 0.7), tc=P)
        F.done(rows=[gy_ + rows[1][0] - 0.8], ends='', cap=False)
    for side in 'we':
        if side not in ends: continue
        F = w.front(side, par=0.5, lit=0.05); gy_, L = F.gy, F.L; m = w.s(side, vr); d = min(2.2, L * 0.17); X = [0.42, m - d, m + d, L - 0.42]
        for x in X: pil(F, x, F.topat(x) - 0.9, 0.84, P, 0.13, part='brick') if strips or x in (X[0], X[-1]) else None
        gate(F, m, 2.4, 3.1, 0.6, BLACK, 0.0, kind='glass' if seed % 2 else 'boards', depth=0.35); shutters(F, m, 2.4, gy_ + 0.1, gy_ + 2.5, a=0.8); top = max(y for _, y in F.top) - gy_
        up = list(rows[1:]) + [(rows[-1][0] + 2.9, rows[-1][1] + 2.9)]
        for a, b in up:
            if b + 1.7 < top: big(F, m, a - 0.1, b + 0.25)
        sign(F, m, gy_ + top - 1.35, 0.42, 'round', dim(wall, 0.75)) if not strips else None
        for a, b in rows:
            for x in ((X[0] + X[1]) / 2, (X[2] + X[3]) / 2):
                if gy_ + b + 1.3 < min(F.topat(x - 0.5), F.topat(x + 0.5)): small(F, x, 0.85, gy_ + a, gy_ + b, 'seg', 0.12, ny=2, arch=P, sill=base)
        for y in (rows[1][0] - 0.75, *([rows[2][0] - 0.65] if len(rows) > 2 else ())): F.box('brick', 0, L, 0, 0.06, gy_ + y, gy_ + y + 0.16, P, '') if strips or y == rows[1][0] - 0.75 else None
        slopes(F, 0.6, 0.16, P, drop=0.3, every=0.6); F.plinth(0.55, base, 0.08, 'concrete'); w.crest(F, block=(1.05, 0.8), tc=P if strips else wall); F.done(rows=[gy_ + rows[1][0] - 0.8], ends='', cap=False)
    w.roof(n=N['n'], s=N['s'], par=tuple(0.5 if x in ends else 0 for x in 'we'), step=5.0); w.walls(); t = w.t
    for i, g in enumerate((-1, 1)):                                                    # (skylights in the slopes)
        v = vr + g * (V[1] - V[0]) * 0.21; y = ridge - w.sl[i] * abs(v - vr) + 0.09; f = 0.62
        for j in range(lights): u = U[0] + 2.2 + (U[1] - U[0] - 4.4) * j / max(1, lights - 1); t.small().face('glass', [(u - 0.4, v - f, y - g * w.sl[i] * -f), (u + 0.4, v - f, y - g * w.sl[i] * -f), (u + 0.4, v + f, y - g * w.sl[i] * f), (u - 0.4, v + f, y - g * w.sl[i] * f)], 0x5f7484, (0, g * w.sl[i], 1))
    return w
