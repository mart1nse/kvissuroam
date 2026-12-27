"""What the insides of Tartu's shopping centres and halls have in common with the real ones (Martin, 27 Dec 2026: "do a realism update to all
the insides ... use whatever tools needed to get photos or layouts"): galleries over any outline with the balustrades that stand there, bare
concrete columns, floors with their inlaid lines, ceilings in steps, shop fronts as they are built today, lamps and benches. All over the
kit (halls.py), in its frame; a recipe says `from real import *` in its place. What was looked at for each house is told in its own recipe; no
picture or plan is in the repository."""
import halls
from halls import *
from halls import np, math, rnd                                         # noqa: F401

CONCRETE, TIMBER_, IRON, BRASS, CHALK, INKY = 0xb9b1a4, 0x9a6a40, 0x8d8780, 0xb08a45, 0xf4f1ec, 0x1f1f22
LEAF = (0x4f7049, 0x638558, 0x3f5c40, 0x7b965f)


# ---------------------------------------------------------------- floors
def inlay(segs, w=0.09, col=INKY, part='lit render', poly=None):
    """Lines of another stone in the floor, from wall to wall: segs [(p, q)] (only where one drives, called after the shops are said)."""
    k = kit('in'); shut = unary_union([s.poly for s in H.shops] + [Polygon(p) if not hasattr(p, 'area') else p for p in H.extra])
    way = unary_union([h['poly'] for h in H.halls if h['zone'] == H.zone and h['floor'] == H.floor and not h['plane']]).difference(shut)
    q = unary_union([LineString(s).buffer(w / 2, cap_style=2) for s in segs]).intersection(way if poly is None else poly); H.cuts.append(q); tiles(k, part, q, H.floor, 3.0, col, 1)


def mixtone(*cols, seed=7):
    """Slabs of one stone, each a little another shade."""
    return lambda i, j: cols[(i * 7 + j * 13 + (i * j) % seed) % len(cols)]


# ---------------------------------------------------------------- columns, plants, benches, lamps
def drum(k, u, v, r=0.36, y1=None, y0=None, collar=None, col=CONCRETE):
    """A round column of bare concrete; collar: the height of its lamps' ring."""
    y0, y1 = halls.fy(u, v) if y0 is None else y0, H.ceil if y1 is None else y1; n = max(1, round((y1 - y0) / 2.4)); ys = [y0 + (y1 - y0) * i / n for i in range(n + 1)]
    k.lathe('lit concrete', u, v, [(r, y) for y in ys], col, 14, cap=False); post(u, v, r * 0.9, r * 0.9, min(y1, y0 + 4.2))
    if collar:
        k.lathe('lit metal', u, v, [(r + 0.02, collar), (r + 0.16, collar + 0.05), (r + 0.16, collar + 0.17), (r + 0.02, collar + 0.22)], 0xd8d6d2, 14, cap=False)
        for i in range(4):
            a = i * math.pi / 2 + 0.4; c, s = math.cos(a), math.sin(a); x, z = u + c * (r + 0.3), v + s * (r + 0.3)
            k.face('lamp', [(x - 0.11, z - 0.11, collar + 0.23), (x + 0.11, z - 0.11, collar + 0.23), (x + 0.11, z + 0.11, collar + 0.23), (x - 0.11, z + 0.11, collar + 0.23)], 0xfff3df, (0, 0, 1), lit=True); H.lamps.append((x + c * 0.2, z + s * 0.2, collar + 0.45, 0.9))


def foliage(k, u, v, f, h, r, n=90, size=0.3, cols=LEAF, stems=5, trunk=None):
    """A leafy plant: small leaves about its stems, more of them outside and above. trunk: a bare one that tall under the crown."""
    y0 = f + (trunk or 0.0)
    if trunk: k.tube('lit wood', [(u, v, f), (u + 0.03, v - 0.02, f + trunk * 0.55), (u, v, y0 + h * 0.35)], 0.045, 0x6f5a48, 5)
    else:
        for i in range(stems): a = i * 2.4; k.bar('lit wood', (u + math.cos(a) * 0.06, v + math.sin(a) * 0.06, f), (u + math.cos(a) * r * 0.5, v + math.sin(a) * r * 0.5, f + h * 0.8), 0.018, 0.018, 0x7d7a52)
    for i in range(n):
        a, t = rnd.random() * 6.283, rnd.random() ** 0.8; e = r * (0.35 + 0.65 * rnd.random()) * math.sin(math.pi * (0.14 + 0.8 * t)) ** 0.7; x, z, y = u + math.cos(a) * e, v + math.sin(a) * e, y0 + h * (0.06 + 0.94 * t)
        d = Vector((math.cos(a + rnd.uniform(-0.9, 0.9)), rnd.uniform(-0.65, 0.35), math.sin(a + rnd.uniform(-0.9, 0.9)))).normalized() * size * rnd.uniform(0.7, 1.25); s = Vector((-d.z, rnd.uniform(-0.2, 0.2) * size, d.x)) * 0.24; c = rnd.choice(cols)
        P = [(x, z, y), (x + d.x * 0.5 + s.x, z + d.z * 0.5 + s.z, y + d.y * 0.5 + s.y), (x + d.x, z + d.z, y + d.y), (x + d.x * 0.5 - s.x, z + d.z * 0.5 - s.z, y + d.y * 0.5 - s.y)]; m = Vector((d.x, d.y, d.z)).cross(s); N = (m.x, m.z, m.y) if m.y > 0 else (-m.x, -m.z, -m.y)
        k.face('lit render', P, c, N); k.face('lit render', P, dim(c, 0.8), tuple(-q for q in N))


def pot(k, u, v, r=0.45, h=0.7, col=0x4a4a4c, part='lit render'):
    f = halls.fy(u, v); k.lathe(part, u, v, [(r * 0.8, f), (r, f + h), (r * 0.9, f + h), (r * 0.88, f + h - 0.08), (0.0, f + h - 0.08)], col, 12, cap=False); post(u, v, r * 0.85, r * 0.85, f + h + 1.0); return f + h - 0.08
def tree(k, u, v, h=1.5, r=0.75, trunk=1.0, n=120, col=0x4a4a4c, size=0.3, pr=0.42, ph=0.6, cols=LEAF): foliage(k, u, v, pot(k, u, v, pr, ph, col), h, r, n, size, cols, trunk=trunk)


def roundbench(k, u, v, r0=0.75, r1=1.35, col=0x5d3f30, n=44, h=0.46):
    """A round bench of slats about a column."""
    f = halls.fy(u, v); q = lambda t, d: (u + math.cos(t) * d, v + math.sin(t) * d)
    for i in range(n):
        a, b = 6.2832 * i / n, 6.2832 * (i + 0.72) / n; c = dim(col, 0.9 + 0.2 * rnd.random())
        k.face('lit render', [(*q(a, r0), f + h), (*q(b, r0), f + h), (*q(b, r1), f + h), (*q(a, r1), f + h)], c, (0, 0, 1)); k.face('lit render', [(*q(a, r1), f + h - 0.06), (*q(b, r1), f + h - 0.06), (*q(b, r1), f + h), (*q(a, r1), f + h)], c, (math.cos(a), math.sin(a), 0))
    for i in range(8):
        for d in (r0 + 0.08, r1 - 0.08): x, z = q(i * 0.7854, d); k.bar('lit metal', (x, z, f), (x, z, f + h - 0.05), 0.035, 0.035, INKY)
    post(u, v, r1 * 0.88, r1 * 0.88, f + 1.2)


def slatbench(k, u, v, way, w=2.0, d=0.62, col=0x8a5a38, leg=INKY, back=True):
    """A bench of slats on two iron feet, low back across its middle."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (way[1], -way[0])); f = halls.fy(u, v)
    for i in range(6): o = -d / 2 + d * (i + 0.12) / 6; l.block(k, 'lit wood', 0, w, o, o + d / 6 * 0.72, f + 0.4, f + 0.46, dim(col, 0.92 + 0.03 * i), 'b')
    if back: l.block(k, 'lit wood', w * 0.08, w * 0.92, -0.05, 0.05, f + 0.62, f + 0.82, col, 'b')
    for s in (w * 0.16, w * 0.84): l.block(k, 'lit metal', s - 0.05, s + 0.05, -d * 0.42, d * 0.42, f, f + 0.4, leg, 'bt')
    post(u, v, w * 0.45, d * 0.4, f + 1.1, way)


def globe(k, x, z, y, r=0.17, col=0xfff4e2, power=1.1):
    k.lathe('lamp', x, z, [(0.0, y - r), (r * 0.72, y - r * 0.7), (r, y), (r * 0.72, y + r * 0.7), (0.0, y + r)], col, 9, cap=False); H.lamps.append((x, z, y - r - 0.12, power))


def armlamps(k, u, v, y, out=0.75, n=4, turn=0.0, r=0.17, arm=INKY):
    """Black arms from a column, a white ball on each."""
    for i in range(n):
        a = turn + 6.2832 * i / n; c, s = math.cos(a), math.sin(a); k.bar('lit metal', (u + c * 0.2, v + s * 0.2, y), (u + c * out, v + s * out, y), 0.045, 0.045, arm); k.bar('lit metal', (u + c * 0.2, v + s * 0.2, y - 0.3), (u + c * out * 0.8, v + s * out * 0.8, y - 0.03), 0.03, 0.03, arm); globe(k, u + c * out, v + s * out, y + r + 0.05, r)


# ---------------------------------------------------------------- balustrades
def rail(k, l, y, kind='glass', s0=0.0, s1=None, top=TIMBER_, metal=IRON, tint=0x5a6f74, o=0.0):
    """A gallery's balustrade along a line, 1.05 m high: 'wire' curved flat posts, wires between them, a wooden rail; 'glass' sheets under a rail."""
    s1 = l.L if s1 is None else s1; w = s1 - s0
    if w < 0.2: return
    if kind == 'wire':
        n = max(1, round(w / 1.35))
        for i in range(n):
            s = s0 + w * (i + 0.5) / n; Q = [(o - 0.02, y), (o + 0.05, y + 0.45), (o - 0.08, y + 1.0)]
            for (a, p), (b, q) in zip(Q, Q[1:]): k.face('lit metal', [l.P(s, a - 0.1, p), l.P(s, a + 0.1, p), l.P(s, b + 0.08, q), l.P(s, b - 0.08, q)], metal, l.W); k.face('lit metal', [l.P(s, a - 0.1, p), l.P(s, a + 0.1, p), l.P(s, b + 0.08, q), l.P(s, b - 0.08, q)], metal, l.E)
        for i in range(5): z = y + 0.17 + i * 0.155; l.block(k, 'lit metal', s0, s1, o - 0.008, o + 0.008, z, z + 0.014, 0xc9c6c0, 'azbi')
        l.block(k, 'lit wood', s0, s1, o - 0.13, o - 0.02, y + 1.0, y + 1.06, top, 'az')
    else: l.sheet(kit('near'), 'clear', s0, s1, y - 0.12, y + 0.98, tint, o); l.block(k, 'lit wood' if top in (TIMBER_,) else 'lit metal', s0, s1, o - 0.035, o + 0.035, y + 0.98, y + 1.04, top, 'az')


# ---------------------------------------------------------------- galleries
def goodswall(k, l, s0, s1, y0, y1, o, tone=1.0, warm=0xf6e6c8):
    """What shows through an upper shop's glass: a lit back wall with shelves of things and clothes."""
    l.sheet(k, 'lamp', s0, s1, y0, y1, lambda u, v, y: dim(mixed(0xcbb79a, warm, min(1, max(0, (y - y0) / (y1 - y0)))), 0.8 * tone), o, True)
    cols = rnd.sample(CLOTH, 5); y = y0 + 0.35
    while y < y1 - 0.75:
        s = s0 + 0.25
        while s < s1 - 0.4: w = rnd.uniform(0.28, 0.8); e = min(s + w, s1 - 0.25); l.sheet(k, 'lit render', s, e, y, y + rnd.uniform(0.24, 0.46), rnd.choice(cols), o + 0.03); s = e + rnd.uniform(0.05, 0.35)
        l.sheet(k, 'lit render', s0 + 0.15, s1 - 0.15, y - 0.05, y, 0xe9e4da, o + 0.05); y += 0.62


def hanging(k, l, s, y, w=1.5):
    """A dark box on a balustrade, plants hanging out of it."""
    l.block(k, 'lit paint', s - w / 2, s + w / 2, 0.06, 0.34, y, y + 0.34, 0x4b4d4f)
    for i in range(16):
        a = s + w * (rnd.random() - 0.5); o = rnd.uniform(0.12, 0.42); d = rnd.uniform(-0.75, 0.3); r = 0.14; t = rnd.uniform(-0.5, 0.5); Y = y + 0.32 + d
        k.face('lit render', [l.P(a - r, o, Y), l.P(a + t * r, o + 0.05, Y - r * 1.6), l.P(a + r, o + 0.02, Y + 0.02), l.P(a - t * r, o - 0.03, Y + r * 1.4)], dim(rnd.choice((0x5c8a4e, 0x6f9c58, 0x4a7a4c)), rnd.uniform(0.8, 1.15)), l.N)


def turned(way): h = math.hypot(*way); c, s = way[0] / h, way[1] / h; return lambda a, b: (a * c - b * s, a * s + b * c)          # (a floor's own way: along it, and to its left)


def folds(k, poly, y, way=(1, 0), step=2.4, fall=0.42, col=CHALK, lamp=0xfff1dc, power=1.0):
    """A white ceiling folded like a saw's teeth, light in every upright of it. way: across the folds."""
    h = math.hypot(*way); c, s = way = way[0] / h, way[1] / h; a0, b0, a1, b1 = poly.bounds; t = [u * c + v * s for u in (a0, a1) for v in (b0, b1)]; q = [-u * s + v * c for u in (a0, a1) for v in (b0, b1)]; P = lambda t, q: (t * c - q * s, t * s + q * c)
    for i in range(math.floor(min(t) / step), math.ceil(max(t) / step)):
        x = i * step; g = poly.intersection(Polygon([P(x, min(q)), P(x + step, min(q)), P(x + step, max(q)), P(x, max(q))]))
        for r in getattr(g, 'geoms', [g]):
            if r.geom_type != 'Polygon' or r.area < 0.1: continue
            tiles(k, 'lit render', r, lambda u, v, x=x: y - fall * (u * c + v * s - x) / step, 2.4, col, -1, turned(way))
            e = r.intersection(LineString([P(x + step - 0.01, min(q)), P(x + step - 0.01, max(q))]))
            for h in getattr(e, 'geoms', [e]):
                if h.geom_type == 'LineString' and h.length > 0.4:
                    l = Line(h.coords[0], h.coords[-1], (c, s)); l.sheet(k, 'lit render', 0, l.L, y - fall, y, col); l.sheet(k, 'lamp', 0.1, l.L - 0.1, y - 0.16, y - 0.05, lamp, 0.02, True)
                    for w in np.arange(1.2, l.L, 2.4): H.lamps.append((*l.p(w, 0.35), y - 0.5, power))


def ribbed(k, u, v, r=0.34, col=0xb9b9b6, foot=BRASS, lamps=3.1, turn=0.4, n=12):
    """A round grey column with upright ribs, a brass ring at its foot, black arms with white balls."""
    f, c = halls.fy(u, v), H.ceil; k.lathe('lit render', u, v, [(r, f + 0.45), (r, f + 2.2), (r, c)], col, n, cap=False); k.lathe('lit metal', u, v, [(r + 0.05, f), (r + 0.05, f + 0.45), (r, f + 0.47)], foot, n, cap=False)
    for i in range(n): a = 6.2832 * i / n; x, z = u + math.cos(a) * r, v + math.sin(a) * r; k.box('lit render', x - 0.025, x + 0.025, z - 0.025, z + 0.025, f + 0.47, c, dim(col, 0.72), 'tb')
    post(u, v, r, r, c)
    if lamps: armlamps(k, u, v, f + lamps, 0.85, 4, turn)


def atrium(poly, floors, top, deep=3.6, rails='wire', slab=0.3, drop=0.85, edge=CONCRETE, face=CHALK, fronts=(), floorcol=CHALK, ceilcol=CHALK, bay=5.0, handrail=TIMBER_, tint=0x5a6f74, roof='steps', over=None, power=5.0, high=3.0, glasscol=None, shut=None, green=False):
    """A hole in the ceiling of any outline with the upper floors' galleries round it. floors: their levels, top: where the last one's ceiling is. fronts: [(name,
    colour, ink)] the shops up there, black or white as they come. roof: 'steps' (white rings one above the other over the hole), 'sky' (glass between white
    ribs), a callable(k, hole) for one of the recipe's own. glasscol: panels of coloured glass over the slab's edge. shut(u, v): for a side of the hole by its
    middle, the height from which a plain wall goes up there and no gallery stands. green: boxes with hanging plants outside the balustrades."""
    k = kit('in'); H.holes.append(poly); S = [Line(l.a, l.b, l.I[:2]) for l in sides(list(poly.exterior.coords[:-1]))]; B = poly.buffer(deep, join_style=2, mitre_limit=2.0)
    if shut:
        for l in S[:]:
            y = shut(*l.p(l.L / 2))
            if y is not None: S.remove(l); inner(k, l, 0, l.L, y, top, 'lit render', face, 2.4, ())
    if over is not None: B = B.intersection(over).union(poly)
    ring_, Y, names, back = B.difference(poly), [*floors, top], list(fronts), []
    e = B.exterior.difference(poly.exterior.buffer(0.03))                  # (what of the galleries' outer edge is not the hole's own side)
    for g in getattr(e, 'geoms', [e]):
        P = list(g.simplify(0.02).coords)
        for a, b in zip(P, P[1:]):
            m, d = lerp(a, b, 0.5), math.dist(a, b); n = ((b[1] - a[1]) / max(d, 1e-6), (a[0] - b[0]) / max(d, 1e-6))
            if d > 0.05: back.append(Line(a, b, n if B.contains(Point(m[0] + n[0] * 0.1, m[1] + n[1] * 0.1)) else (-n[0], -n[1])))
    for f, y in enumerate(floors):
        low = H.ceil if f == 0 else floors[f] - drop - slab; y1 = Y[f + 1] - (slab + drop if f + 2 < len(Y) else 0.0)
        for l in S:
            inner(k, l, 0, l.L, low, y - slab, 'lit render', face, 2.4, ()); l.block(k, 'lit concrete' if edge == CONCRETE else 'lit render', 0, l.L, 0.0, 0.1, y - slab, y, edge, 'azi')
            if glasscol: l.block(k, 'lit paint', 0, l.L, 0.1, 0.14, y - slab - drop * 0.8, y + 0.35, glasscol, 'azi')
            rail(k, l, y, rails, top=handrail, tint=tint)
            if green:
                for i in range(int(l.L // 3.4)): s = l.L / 2 + (i - (l.L // 3.4 - 1) / 2) * 3.4; hanging(k, l, s, y + 0.62)
        tiles(k, 'lit slabs', ring_, y, 1.6, floorcol, 1); tiles(k, 'lit render', ring_, y1, 2.4, ceilcol, -1); spots(k, ring_, 2.7, 1.3, y=y1)
        for l in back:                                                     # (the shops up there: glass, their things in the light behind it, the name over it)
            n = max(1, round(l.L / bay))
            for i in range(n):
                a, b = l.L * i / n, l.L * (i + 1) / n; z = min(y1, y + high); name, col, ink = names.pop(0) if names and b - a > 2.4 else ('', rnd.choice((INKY, 0x3a3a3e, CHALK, 0xe6e0d6)), 0xfff6e6)
                if b - a < 2.2: l.sheet(k, 'lit render', a, b, y, y1, face); continue
                goodswall(k, l, a + 0.18, b - 0.18, y + 0.02, z - 0.5, -0.02); l.block(k, 'lit paint', a, b, 0, 0.12, z - 0.5, z, col, 'azi')
                for s in (a, b - 0.18, (a + b) / 2 - 0.03): l.block(k, 'lit paint', s, s + (0.18 if s != (a + b) / 2 - 0.03 else 0.06), 0, 0.1, y, z - 0.5, col, 'tbi')
                if y1 > z + 0.02: l.sheet(k, 'lit render', a, b, z, y1, face)
                if name: letters(k, l, (a + b) / 2, z - 0.39, name, min(0.28, 0.28 * (b - a - 0.6) / width(name, 0.28)), ink, 0.13, 'lamp', 0, BOLD, True)
    if roof == 'steps':                                                    # (rings of white ceiling, each a hand higher and further in)
        q, y = poly, top
        for i in range(5):
            r = q.buffer(-0.95 - 0.12 * i, join_style=1, quad_segs=3); r = max(r.geoms, key=lambda g: g.area) if hasattr(r, 'geoms') else r
            if r.is_empty or r.area < 14: break
            tiles(k, 'lit render', q.difference(r), y, 2.4, face, -1)
            for l in sides(list(r.simplify(0.05).exterior.coords[:-1])): m = Line(l.a, l.b, l.I[:2]); m.sheet(k, 'lit render', 0, m.L, y, y + 0.38, dim(face, 0.8)); m.sheet(k, 'lamp', 0, m.L, y + 0.3, y + 0.36, 0xfff0da, 0.01, True)
            q, y = r.simplify(0.05), y + 0.38
        tiles(k, 'lit render', q, y, 2.4, face, -1); spots(k, q, 2.6, 2.4, y=y)
    elif roof == 'sky': glazed(k, B if deep < 4.2 else poly.buffer(1.0, join_style=2), top)
    elif callable(roof): roof(k, poly)
    a0, b0, a1, b1 = poly.bounds
    for u in np.arange(a0 + 1.2, a1, 2.6):
        for v in np.arange(b0 + 1.2, b1, 2.6):
            if poly.contains(Point(u, v)): H.lamps.append((u, v, top - 0.4, power))


def glazed(k, poly, y, bay=1.6, ribs=WHITE, cross=3.2):
    """Glass overhead between white ribs, the evening sky in it."""
    tiles(k, 'lamp', poly, y + 0.3, bay * 2, lambda i, j: mixed(0xc3cbea, 0xf0cfd6, 0.5 + 0.5 * math.sin(j * 0.9 + i * 0.3)), -1, lit=True); a0, b0, a1, b1 = poly.bounds
    for along, x0, x1, step, w, h in ((0, a0, a1, bay, 0.05, 0.16), (1, b0, b1, cross, 0.07, 0.24)):
        for x in np.arange(math.ceil(x0 / step) * step, x1, step):
            q = poly.intersection(LineString([(x, b0 - 1), (x, b1 + 1)] if not along else [(a0 - 1, x), (a1 + 1, x)]))
            for g in getattr(q, 'geoms', [q]):
                if g.length > 0.3:
                    (p0, q0), (p1, q1) = g.coords[0], g.coords[-1]
                    if along: k.box('lit render', min(p0, p1), max(p0, p1), x - w, x + w, y + 0.28 - h, y + 0.29, ribs, 'tew')
                    else: k.box('lit render', x - w, x + w, min(q0, q1), max(q0, q1), y + 0.28 - h, y + 0.29, ribs, 'tns')


# ---------------------------------------------------------------- shop fronts of today
FRONT = {}                                                              # name -> a front's look: 'black', 'white', 'glass', 'wood', a colour; the rest by the recipe's own rule
def looks(**o): FRONT.update({n.replace('_', ' '): v for n, v in o.items()})


def front_(k, l, s, turn=(False, False)):
    """A shop front from floor to ceiling: a flat frame of dark or white panels, tall panes without bars, an open entrance, the name small and lit."""
    L, f, c = l.L, s.y, s.c; look = FRONT.get(s.name, 'black' if (len(s.name) + round(L)) % 3 else 'white'); col = {'black': INKY, 'white': CHALK, 'glass': 0x3c3e42, 'wood': 0xb98a5c}.get(look, look); T, g, top = 0.14, min(f + 3.1, c - 0.45), min(f + 3.75, c - 0.02)
    e = s.gate if s.gate is not None else (L / 2 if L < 8 else L * 0.42); w = 1.7 if L > 6 else 1.15; e = min(L - w - 0.7, max(w + 0.7, e)) if L > 5 else L / 2; pier = 0.55 if L > 5 else 0.25; ink = INKY if col == CHALK else 0xfff6e6; part = 'lit wood' if look == 'wood' else 'lit paint'
    for a, b in ((0.0, e - w), (e + w, L)):
        if b - a < 0.25: continue
        l.block(k, part, a, a + pier, -T, 0.0, f, g, col, 'tb'); l.block(k, part, b - pier, b, -T, 0.0, f, g, col, 'tb')
        if b - a > 2 * pier + 0.3:
            l.sheet(kit('near'), 'clear', a + pier, b - pier, f + 0.1, g, 0x5a6f74, -T / 2); l.block(k, 'lit paint', a + pier, b - pier, -T, 0, f, f + 0.1, INKY, 'azb')
            for i in range(1, max(1, round((b - a - 2 * pier) / 2.6))): x = a + pier + (b - a - 2 * pier) * i / max(1, round((b - a - 2 * pier) / 2.6)); l.block(k, 'lit paint', x - 0.012, x + 0.012, -T * 0.7, -T * 0.3, f + 0.1, g, 0x9aa0a3, 'tb')
    for x in (e - w + 0.12, e + w - 0.2): l.block(k, 'lit render', x, x + 0.08, -0.8, -0.2, f, f + 1.5, 0xe8e8ea, 'b')
    l.block(k, part, 0, L, -T, 0.02, g, top, col, 'azt' if top < c - 0.1 else 'az', False)
    if s.name: h = min(s.size, 0.46, 0.46 * (L - 1.0) / max(0.1, width(s.name, 0.46, s.font))); letters(k, l, min(max(e, width(s.name, h, s.font) / 2 + 0.4), L - width(s.name, h, s.font) / 2 - 0.4), g + (top - g - h) / 2 + 0.02, s.name, h, ink, 0.05, 'lit paint' if col == CHALK else 'lamp', 0, s.font, col != CHALK)
    if top < c - 0.03: inner(k, l, 0, L, top, c, 'lit render', CHALK, 2.4)
    inner(k, Line(l.a, l.b, l.I[:2]), 0, L, g, c, 'lit render', WHITE, 2.4, (), T); both(l.a, l.b, l.n, c - 0.02)


halls.shopfront = front_


# ---------------------------------------------------------------- a department store's own
def lattice(k, poly, y, a=2.6, gap=0.24, w=0.13, h=0.3, col=0xf3f1ed, lamps=0.0):
    """White bars hung under a dark ceiling in triangles, six meeting at each knot without touching; a spot here and there between them. y: their underside."""
    H3 = a * math.sqrt(3) / 2; a0, b0, a1, b1 = poly.bounds; q = poly.buffer(-0.12, join_style=2)
    for j in range(math.floor(b0 / H3), math.ceil(b1 / H3) + 1):
        for i in range(math.floor(a0 / a) - 1, math.ceil(a1 / a) + 1):
            p = ((i + 0.5 * (j % 2)) * a, j * H3)
            for t in (0, 60, 120):
                c, s = math.cos(math.radians(t)), math.sin(math.radians(t)); e = LineString([(p[0] + c * gap, p[1] + s * gap), (p[0] + c * (a - gap), p[1] + s * (a - gap))]).intersection(q)
                if e.is_empty or e.geom_type != 'LineString' or e.length < 0.4: continue
                l = Line(e.coords[0], e.coords[-1], (-s, c)); l.block(k, 'lit render', 0, l.L, -w / 2, w / 2, y, y + h, col, 'az')
            if q.contains(Point(p)) and (i + j) % 2 == 0:
                k.box('lamp', p[0] - 0.09, p[0] + 0.09, p[1] - 0.09, p[1] + 0.09, y + 0.1, y + 0.2, 0xfff4e2, 'tnsew', lit=True)
                if lamps: H.lamps.append((*p, y - 0.1, lamps))


def leaning(k, u, v, du, dv, r=0.34, col=0x55575d):
    """A dark square column that leans: du, dv how far its head stands off its foot."""
    f, c = halls.fy(u, v), H.ceil; q = [(-r, -r), (r, -r), (r, r), (-r, r)]
    for i, N in enumerate(((0, -1, 0), (1, 0, 0), (0, 1, 0), (-1, 0, 0))):
        (a, b), (d, e) = q[i], q[(i + 1) % 4]; m = 4
        for j in range(m): s, t = j / m, (j + 1) / m; k.face('lit render', [(u + a + du * s, v + b + dv * s, f + (c - f) * s), (u + d + du * s, v + e + dv * s, f + (c - f) * s), (u + d + du * t, v + e + dv * t, f + (c - f) * t), (u + a + du * t, v + b + dv * t, f + (c - f) * t)], col, N)
    post(u + du / 4, v + dv / 4, r + abs(du) / 4, r + abs(dv) / 4, c)


def goldcolumn(k, u, v, y0, y1, r=0.27, bands=(), col=0xf0ece4, gold=0xc79a45, solid=True):
    """A white square column with golden bands round it, each with its floor's number: bands [(height, '2')]."""
    k.box('lit render', u - r, u + r, v - r, v + r, y0, y1, col, 'tb'); k.box('lit metal', u - r - 0.02, u + r + 0.02, v - r - 0.02, v + r + 0.02, y0, y0 + 0.16, gold, 'b')
    for y, t in bands:
        R = r + 0.05; k.box('lit metal', u - R, u + R, v - R, v + R, y, y + 0.42, gold)
        for n in ((1, 0), (-1, 0), (0, 1), (0, -1)): l = Line((u + n[0] * R + n[1] * R, v + n[1] * R + n[0] * R), (u + n[0] * R - n[1] * R, v + n[1] * R - n[0] * R), n); letters(k, l, R, y + 0.08, t, 0.27, INKY, 0.02, 'lit paint')
    if solid: post(u, v, r, r, y1)


def ridge(top, rise=2.4, bay=1.5, ribs=WHITE, along=None):
    """A pitched skylight for atrium(roof=...): two slopes of glass between white ribs, white ties across under them."""
    def roof(k, poly):
        a0, b0, a1, b1 = poly.bounds; A = (a1 - a0 >= b1 - b0) if along is None else along; x0, x1, z0, z1 = (a0, a1, b0, b1) if A else (b0, b1, a0, a1); m, n = (z0 + z1) / 2, max(2, round((x1 - x0) / bay)); P = (lambda x, z, y: (x, z, y)) if A else (lambda x, z, y: (z, x, y))
        for e, w in ((z0, 1), (z1, -1)):
            for i in range(n):
                p, q = lerp((x0, 0), (x1, 0), i / n)[0], lerp((x0, 0), (x1, 0), (i + 1) / n)[0]
                for j in range(3): s, t = j / 3, (j + 1) / 3; k.face('lamp', [P(p, e + (m - e) * s, top + rise * s), P(q, e + (m - e) * s, top + rise * s), P(q, e + (m - e) * t, top + rise * t), P(p, e + (m - e) * t, top + rise * t)], mixed(mixed(0xb9c6ee, 0xf1cdd6, (t if w > 0 else 1 - t) * 0.7), 0xffffff, 0.08 * (i % 2)), P(0, 0, -1), lit=True)
            for i in range(n + 1): x = x0 + (x1 - x0) * i / n; k.bar('lit render', P(x, e, top - 0.05), P(x, m, top + rise - 0.05), 0.07, 0.14, ribs, '')
        for i in range(1, n, 2): x = x0 + (x1 - x0) * i / n; k.bar('lit render', P(x, z0, top + 0.02), P(x, z1, top + 0.02), 0.07, 0.07, ribs, ''); k.bar('lit render', P(x, m, top), P(x, m, top + rise), 0.05, 0.05, ribs, '')
        k.bar('lit render', P(x0, m, top + rise - 0.1), P(x1, m, top + rise - 0.1), 0.1, 0.14, ribs, '')
        for x, N in ((x0, 1), (x1, -1)): k.face('lit render', [P(x, z0, top), P(x, z1, top), P(x, m, top + rise)], WHITE, P(N, 0, 0))
    return roof


# ---------------------------------------------------------------- a long dark way of today
def slatwave(k, a, b, y, wide=4.4, swing=0.7, wave=17.0, pitch=0.36, col=0xc79a6c, edge=0x242428, high=0.5, lamp=2.2, phase=0.0):
    """A band of wooden slats hung under a dark ceiling from a to b, its two edges winding like a river's, each with a dark rim. y: the ceiling's height."""
    l = Line(a, b, (-(b[1] - a[1]), b[0] - a[0])); L, e = l.L, lambda s, w: w * wide / 2 + swing * math.sin(6.2832 * s / wave + phase + (0.9 if w > 0 else 0)); n = round(L / pitch); y0 = y - high
    for i in range(n):
        s = L * (i + 0.5) / n; l.block(k, 'lit wood', s - 0.045, s + 0.045, e(s, -1), e(s, 1), y0 + 0.06, y0 + 0.2, dim(col, 0.9 + 0.2 * rnd.random()), 'zio')
    m = round(L / 1.1)
    for w in (-1, 1):
        for i in range(m):
            s, t = L * i / m, L * (i + 1) / m; P = [l.P(s, e(s, w), y0), l.P(t, e(t, w), y0), l.P(t, e(t, w), y), l.P(s, e(s, w), y)]; N = [x * w for x in l.N]; k.face('lit render', P, edge, N); k.face('lit render', P, dim(edge, 0.7), [-x for x in N])
            Q = [l.P(s, e(s, w), y0), l.P(t, e(t, w), y0), l.P(t, e(t, w) + 0.16 * w, y0 + 0.02), l.P(s, e(s, w) + 0.16 * w, y0 + 0.02)]; k.face('lit render', Q, dim(edge, 1.3), (0, 0, -1))
    for i in range(round(L / 4.2)):
        s = 2.1 + 4.2 * i
        if s > L - 1: break
        for o in (-0.8, 0.9): l.block(k, 'lamp', s - 0.7, s + 0.7, o - 0.05, o + 0.05, y0 + 0.02, y0 + 0.05, 0xfff0d8, 'ew', True)
        H.lamps.append((*l.p(s, 0.0), y0 - 0.25, lamp))
        for w in (-1, 1): x, z = l.p(s + 2.0, w * (wide / 2 + swing + 0.75)); k.box('lamp', x - 0.1, x + 0.1, z - 0.1, z + 0.1, y - 0.12, y - 0.02, 0xfff4e2, 't', lit=True); H.lamps.append((x, z, y - 0.4, lamp * 0.6))


def greenwall(k, l, s0, s1, y0, y1, name=''):
    """A wall grown over with leaves."""
    inner(k, l, s0, s1, y0, y1, 'lit render', 0x3f5f40, 1.4, ())
    for i in range(int((s1 - s0) * (y1 - y0) * 9)):
        a, z, o, r, t = rnd.uniform(s0 + 0.1, s1 - 0.1), rnd.uniform(y0 + 0.1, y1 - 0.1), rnd.uniform(0.03, 0.13), rnd.uniform(0.1, 0.2), rnd.uniform(-0.7, 0.7)
        k.face('lit render', [l.P(a - r, o, z), l.P(a + t * r, o + 0.03, z - r * 1.3), l.P(a + r, o, z), l.P(a - t * r, o + 0.02, z + r * 1.3)], dim(rnd.choice((0x4f8a4a, 0x6aa45a, 0x3f7a48, 0x87b06a)), rnd.uniform(0.75, 1.15)), l.N)
    if name: letters(k, l, (s0 + s1) / 2, (y0 + y1) / 2, name, 0.6, 0xfff6e6, 0.18, 'lamp', 0, HEAVY, True)


def slatstand(k, l, s0, s1, y, top, red=0xb8432f, name=''):
    """A food stand let into a wall: a counter of patterned tiles, red slats over it and beside it, warm light behind."""
    l.sheet(k, 'lamp', s0, s1, y + 1.05, top - 0.9, lambda u, v, w: mixed(0x7a4a34, 0xf0c48e, (w - y - 1.05) / max(0.5, top - 1.95 - y)), -0.02, True); l.block(k, 'lit render', s0, s1, 0, 0.62, y, y + 1.0, 0xe9dcc6, 'b'); l.block(k, 'lit wood', s0, s1, -0.02, 0.68, y + 1.0, y + 1.05, 0x9a6a44, 'b')
    for i in range(int((s1 - s0) / 0.25)):
        for j in range(4): a = s0 + 0.25 * i; l.sheet(k, 'lit render', a, a + 0.25, y + 0.25 * j, y + 0.25 * (j + 1), rnd.choice((0xd9a95a, 0xc9583f, 0x4f7f86, 0xeee3cf, 0x6f4a3a, 0xe0c08a)), 0.63)
    for s in np.arange(s0, s1, 0.3): l.block(k, 'lit wood', s, s + 0.13, 0.5, 0.62, top - 0.9, top, red, 'a')
    for a, b in ((s0, s0 + 1.2), (s1 - 1.2, s1)):
        for s in np.arange(a, b, 0.3): l.block(k, 'lit wood', s, s + 0.13, 0.4, 0.52, y + 1.05, top - 0.9, red, 'tb')
    if name: letters(k, l, (s0 + s1) / 2, top - 0.66, name, 0.42, 0xfff6e6, 0.66, 'lamp', 0, HEAVY, True)


@halls.contextmanager
def strong(k=0.3):
    """For what is really that bright (a robot's orange, a slide's blue): its colours keep their strength here."""
    was = halls.parts.HOLD; halls.parts.hold(k)
    try: yield
    finally: halls.parts.hold(was)


def barrel(k, part, a, b, r0, r1, col, n=12, ends=True):
    """A round barrel lying from a to b, r0 and r1 wide at its ends."""
    d = [q - p for p, q in zip(a, b)]; L = math.sqrt(sum(x * x for x in d)); d = [x / L for x in d]; e = (-d[1], d[0], 0.0); h = math.hypot(*e) or 1.0; e = [x / h for x in e] if h > 1e-6 and (d[0] or d[1]) else [1.0, 0.0, 0.0]
    g = [d[1] * e[2] - d[2] * e[1], d[2] * e[0] - d[0] * e[2], d[0] * e[1] - d[1] * e[0]]; f = lambda t, r, c: tuple(c[i] + r * (math.cos(t) * e[i] + math.sin(t) * g[i]) for i in range(3))
    for i in range(n):
        t, u = 6.2832 * i / n, 6.2832 * (i + 1) / n; N = [math.cos((t + u) / 2) * e[j] + math.sin((t + u) / 2) * g[j] for j in range(3)]; k.face(part, [f(t, r0, a), f(u, r0, a), f(u, r1, b), f(t, r1, b)], col, N)
        if ends: k.face(part, [f(t, r0, a), f(u, r0, a), tuple(a)], dim(col, 0.8), [-x for x in d]); k.face(part, [f(t, r1, b), f(u, r1, b), tuple(b)], dim(col, 0.8), d)


def palm(k, u, v, h=3.4, pot_=0xd2b48c):
    """A slender palm in a tub: a ringed stem and a crown of arching feathered leaves."""
    k.lathe('lit render', u, v, [(0.24, halls.H.floor), (0.32, halls.H.floor + 0.62), (0.27, halls.H.floor + 0.62), (0.0, halls.H.floor + 0.56)], pot_, 12, cap=False); y0, lean = halls.H.floor + 0.56, rnd.uniform(-0.12, 0.12); P = [(u + lean * t * t, v + 0.6 * lean * t, y0 + (h - 0.6) * t) for t in (0, 0.33, 0.66, 1)]; k.tube('lit wood', P, 0.055, 0x8a7350, 6); c = P[-1]
    for i in range(13):
        a = i * 2.4; L = rnd.uniform(0.95, 1.35); up = 0.5 - 0.055 * i; f = lambda t: (c[0] + L * t * math.cos(a), c[1] + L * t * math.sin(a), c[2] + up * 1.5 * t - 1.25 * t * t * (1.0 - up * 0.6)); S = (-math.sin(a), math.cos(a)); g = dim(LEAF[i % len(LEAF)], 0.85 + 0.4 * rnd.random())
        for j in range(4):
            t, q = j / 4, (j + 1) / 4; A, B = f(t), f(q); w0, w1 = 0.17 * math.sin(math.pi * min(1, t + 0.12)), 0.17 * math.sin(math.pi * min(1, q + 0.02))
            for z in (1, -1):
                Q = [A, B, (B[0] + S[0] * w1 * z, B[1] + S[1] * w1 * z, B[2] - w1 * 0.6), (A[0] + S[0] * w0 * z, A[1] + S[1] * w0 * z, A[2] - w0 * 0.6)]; Q = Q if w1 > 0.01 else Q[:2] + Q[3:]; k.face('lit render', Q, g, (0, 0, 1)); k.face('lit render', Q, dim(g, 0.8), (0, 0, -1))
    halls.post(u, v, 0.32, 0.32, halls.H.floor + 1.0)


def truss(k, a, b, y, deep=1.1, w=0.7, col=0xf4f4f1, step=2.2, gap=0x26272b, wide=1.1):
    """A white three-sided steel girder under a sloping ceiling y(u, v), and over it the dark slot between two fields of the ceiling."""
    L = math.dist(a, b); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (-d[1], d[0]); m = max(1, round(L / step)); P = lambda s, o: (a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o)
    top = lambda s, o: (*P(s, o), y(*P(s, o)) - 0.16); low = lambda s: (*P(s, 0), y(*P(s, 0)) - deep)
    for i in range(m):
        s, t = L * i / m, L * (i + 1) / m; k.face('lit render', [(*P(q, o), y(*P(q, o)) - 0.02) for q, o in ((s, -wide / 2), (t, -wide / 2), (t, wide / 2), (s, wide / 2))], gap, (0, 0, -1))
        for o in (-w / 2, w / 2): k.bar('lit render', top(s, o), top(t, o), 0.09, 0.09, col, 'az'); k.bar('lit render', top(s, o), low((s + t) / 2), 0.05, 0.05, col, 'az'); k.bar('lit render', low((s + t) / 2), top(t, o), 0.05, 0.05, col, 'az')
        k.bar('lit render', top(s, -w / 2), top(s, w / 2), 0.05, 0.05, col, 'az')
        if i: k.bar('lit render', low(s - L / m / 2), low(s + L / m / 2), 0.1, 0.1, col, 'az')
