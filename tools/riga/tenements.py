"""What stands out of the fronts of Riga's tenements: oriels over two to four storeys, gables over the cornice, turrets at the corners. A third
of the centre is Art Nouveau (1899 to 1914), most of the rest eclectic (1870 to 1899), five to seven storeys, side by side along every street;
flat walls with rows of windows are not that town.

tools/tartu/houses.py asks this file for each house of the kind `classic` on Riga's map alone. It answers with
  - more walls of the same form as the house's own (so src/world/tartu/houses.js draws their windows, storeys and colours by the one program it
    has): an oriel is a front and two sides from the first floor up, a gable a wall whose top line is its curve and its back, a turret eight walls
  - facets: four corners each and what they are of (ROOF, TRIM, WALL, BRICK): the oriels' feet and tin caps, the gables' copings, the turrets' domes
  - marks: where a part made in Blender stands (src/world/riga/tenements.js lays it near the car): a spire's finial, an urn, a gable's ornament
  - the house's order and its second colour, twelve bytes in its row of colours
Everything goes by the house's year and storeys and by its own number, so no two neighbours are alike and a second run gives the same town.
A line of looks.txt says better: `f=j,o2,g1,t1,h1` (the order, how many oriels, how many gables, a turret at the corner or none, a merchant's loading
hatches or none), `s=` the second colour.
"""
import math

# the order of a front (houses.js reads it): a its ground floor in grooves; b plain with belts; c the vertical lines of Art Nouveau; d national
# romanticism, rough below; e brick facing between plaster bands; f the thirties, smooth
ORDER = dict(a=0, b=1, j=2, n=3, k=4, p=5)
ROOF, TRIM, WALL, SECOND, SOFFIT = 1, 6, 7, 8, 9            # what a facet is of
MARK = 32                                                    # a facet of this and over is no facet: a part of Blender's stands there
MARKS = dict(finial=0, urn=1, sun=2, corbel=3, rail=4, ball=5, vane=6)
PIECE, OPEN = 48, 8                                          # a wall's style: it stands out of the front; an oriel with a balcony on its top
# (what goes with a wall: the paint of the frames and belts on it, by the order; the colours of the glazed brick, tiles and stone of the time)
SECONDS = [(196, 178, 142), (176, 122, 92), (150, 96, 78), (134, 150, 140), (120, 142, 156), (206, 190, 156), (186, 160, 128), (142, 120, 108), (172, 186, 168), (214, 204, 184)]


class Frame:
    """A wall's own metres: u along it from its left end, v out of it, y the height over the sea."""

    def __init__(s, x, z, ux, uz):
        s.x, s.z, s.ux, s.uz, s.nx, s.nz = x, z, ux, uz, -uz, ux

    def at(s, u, v, y=0.0):
        return s.x + s.ux * u + s.nx * v, y, s.z + s.uz * u + s.nz * v


def wall(a, b, foot, tops, **more):
    """A wall from a to b (x, y, z each) as seen from outside, its foot, its top line [(share of its length, y)]."""
    dx, dz = b[0] - a[0], b[2] - a[2]
    L = math.hypot(dx, dz)
    return dict(x=a[0], z=a[2], ux=dx / L, uz=dz / L, nx=-dz / L, nz=dx / L, L=L, foot=foot, pts=[(t * L, y) for t, y in tops], piece=True, **more)


class Front:
    def __init__(s, h, r, y0, sh, nf):
        s.h, s.r, s.y0, s.sh, s.nf = h, r, y0, sh, nf
        s.walls, s.facets, s.marks = [], [], []

    def quad(s, kind, a, b, c, d):
        s.facets.append((kind, a, b, c, d))

    def mark(s, name, p, yaw, sx=1.0, sy=1.0, sz=1.0, col=0):
        """col: 0 the frames' colour, 1 the wall's, 2 the roof's, 3 the second, -1 its own."""
        s.marks.append((MARKS[name], p, yaw, sx, sy, sz, col))

    def oriel(s, w, u, wide, deep, j0, j1, slant, n, end='cap', up=0.0):
        """An oriel over the storeys j0 to j1 of the wall w, its middle at u. end: a tin cap, a balcony, or 'on': it goes up into a gable."""
        f = Frame(w['x'], w['z'], w['ux'], w['uz'])
        foot, top = s.y0 + j0 * s.sh + 0.16, s.y0 + (j1 + 1) * s.sh - 0.1 + up
        q = slant * deep
        a, b, c, d = (f.at(u + p, v) for p, v in ((-wide / 2, -0.02), (-wide / 2 + q, deep), (wide / 2 - q, deep), (wide / 2, -0.02)))
        side = 1 if q > 0.3 and math.dist(a, b) > 0.95 else 0
        for p, e, k, st in ((a, b, side, 0), (b, c, n, OPEN if end == 'balcony' else 0), (c, d, side, 0)):
            s.walls.append(wall(p, e, foot, [(0, top), (1, top)], n=k, style=PIECE | st, storeys=s.nf))
        # its foot: hollowed towards the wall, three steps seen from the street
        g = lambda t, y, o=0.0: [f.at(u + p, v, y) for p, v in ((-wide / 2 * (0.5 + 0.5 * t) - o * 0.5, -0.02), ((-wide / 2 + q) * (0.55 + 0.45 * t) - o, deep * t + o), ((wide / 2 - q) * (0.55 + 0.45 * t) + o, deep * t + o), (wide / 2 * (0.5 + 0.5 * t) + o * 0.5, -0.02))]
        rows = [g(0.06, foot - 0.95), g(0.42, foot - 0.62), g(0.86, foot - 0.2), g(1.0, foot - 0.16, 0.06), g(1.0, foot + 0.04, 0.06)]
        for lo, hi, kind in zip(rows[:-1], rows[1:], (SOFFIT, SOFFIT, SOFFIT, TRIM)):
            for i in range(3):
                s.quad(kind, lo[i], lo[i + 1], hi[i + 1], hi[i])
        if end == 'on':
            return f, u, wide - 2 * q, deep
        # a moulding round its top, and the tin over it or a balcony's floor
        e = 0.14
        lo = [f.at(u + p, v, top - 0.06) for p, v in ((-wide / 2 - e, -0.02), (-wide / 2 + q - e, deep + e), (wide / 2 - q + e, deep + e), (wide / 2 + e, -0.02))]
        hi = [(x, y + 0.16, z) for x, y, z in lo]
        for i in range(3):
            s.quad(TRIM, lo[i], lo[i + 1], hi[i + 1], hi[i])
        if end == 'balcony':
            s.quad(TRIM, hi[1], hi[2], hi[3], hi[0])
            yaw = math.atan2(f.nx, f.nz)
            s.mark('rail', f.at(u, 0.0, top + 0.1), yaw, (wide - 2 * q) / 2.4, 1.0, (deep + 0.05) / 0.9, -1)
        else:
            y = top + 0.1 + min(0.75, 0.55 * deep + 0.1)
            rl, rr = f.at(u - wide / 2 + min(wide * 0.36, 0.5 + q * 0.6), -0.02, y), f.at(u + wide / 2 - min(wide * 0.36, 0.5 + q * 0.6), -0.02, y)
            s.quad(ROOF, hi[1], hi[2], rr, rl)
            s.quad(ROOF, hi[0], hi[1], rl, rl)
            s.quad(ROOF, hi[2], hi[3], rr, rr)
        return f, u, wide - 2 * q, deep

    def gable(s, w, u, wide, high, shape, y, out=0.03, thick=0.38, window=True):
        """A gable over the eaves of w, its middle at u, on the height y, `out` before the wall."""
        f = Frame(w['x'], w['z'], w['ux'], w['uz'])
        line = [(t * 2 - 1, q) for t, q in SHAPES[shape]]
        line = [(-p, q) for p, q in line[::-1] if p > 1e-6] + [(p, q) for p, q in line] if line[0][0] >= 0 else line
        P = [(u + p * wide / 2, y + q * high) for p, q in line]
        a, b = f.at(P[0][0], out), f.at(P[-1][0], out)
        t = lambda p: (p[0] - P[0][0]) / (P[-1][0] - P[0][0])
        s.walls.append(wall(a, b, y - 0.1, [(t(p), p[1]) for p in P], n=1 if window and wide > 2.6 and high > 1.7 else 0, style=PIECE, storeys=0))
        a, b = f.at(P[-1][0], out - thick), f.at(P[0][0], out - thick)
        s.walls.append(wall(a, b, y - 0.1, [(1 - t(p), p[1]) for p in P[::-1]], n=0, style=PIECE, storeys=0))
        # the coping along its line, a hand wider than the wall
        o, i, k = out + 0.1, out - thick - 0.06, 0.12
        for (u0, y0), (u1, y1) in zip(P[:-1], P[1:]):
            steep = abs(y1 - y0) > 3 * abs(u1 - u0)
            A, B, C, D = f.at(u0, o, y0 + k), f.at(u1, o, y1 + k), f.at(u1, i, y1 + k), f.at(u0, i, y0 + k)
            s.quad(ROOF if not steep else TRIM, A, B, C, D)
            lo = lambda p, dy=k + 0.06: (p[0], p[1] - dy, p[2])
            s.quad(TRIM, lo(A), lo(B), B, A)
        # the shoulders' sheer ends
        for p, q in ((P[0], -1), (P[-1], 1)):
            if p[1] > y + 0.05:
                A, B = f.at(p[0], out if q < 0 else out - thick, y - 0.1), f.at(p[0], out - thick if q < 0 else out, y - 0.1)
                if q < 0:
                    A, B = B, A
                s.quad(TRIM, A, B, (B[0], p[1] + k, B[2]), (A[0], p[1] + k, A[2]))
        return f, P

    def turret(s, x, z, r, foot, eaves, more, face, dome, high):
        """A turret of eight sides round x, z, from `foot` up to `more` metres over the eaves; face: the way out of the corner (a yaw's sine
        and cosine); its dome `high` metres."""
        cor = [(x + r * math.cos(a), z + r * math.sin(a)) for a in (math.pi / 8 + i * math.pi / 4 for i in range(8))]
        top = eaves + more
        st = max(1, round((top - s.y0) / s.sh))
        for i in range(8):
            # (seen from outside its left end first: the way round against the clock on the map, z down)
            a, b = cor[(i + 1) % 8], cor[i]
            nx, nz = -(b[1] - a[1]), b[0] - a[0]
            l = math.hypot(nx, nz)
            out = (nx * face[0] + nz * face[1]) / l
            lo = foot if out > -0.2 else eaves - 0.6
            s.walls.append(wall((a[0], 0, a[1]), (b[0], 0, b[1]), lo, [(0, top), (1, top)], n=1 if out > -0.2 or more > 2 else 0, style=PIECE, storeys=st, tall=top - s.y0))
        ring = lambda q, y: [(x + (px - x) * q, y, z + (pz - z) * q) for px, pz in cor]
        if foot > s.y0 + 1:                                # (hanging on the corner: its foot drawn in to nothing)
            R = [ring(0.12, foot - 1.5), ring(0.62, foot - 0.75), ring(0.94, foot - 0.18), ring(1.05, foot - 0.14), ring(1.05, foot + 0.05)]
            for lo, hi, kind in zip(R[:-1], R[1:], (SOFFIT, SOFFIT, SOFFIT, TRIM)):
                for i in range(8):
                    a, b = (i + 1) % 8, i
                    m = ((lo[a][0] + lo[b][0]) / 2 - x) * face[0] + ((lo[a][2] + lo[b][2]) / 2 - z) * face[1]
                    if m > -0.45 * r:
                        s.quad(kind, lo[a], lo[b], hi[b], hi[a])
        R = [ring(1.02, top - 0.3), ring(1.16, top - 0.02), ring(1.18, top + 0.06)] + [ring(q, top + 0.06 + t * high) for q, t in DOMES[dome]]
        for k, (lo, hi) in enumerate(zip(R[:-1], R[1:])):
            for i in range(8):
                a, b = (i + 1) % 8, i
                s.quad(TRIM if k < 2 else ROOF, lo[a], lo[b], hi[b], hi[a])
        s.mark('finial', (x, top + 0.06 + high * DOMES[dome][-1][1], z), 0.0, 1.0, 1.0 + 0.5 * s.r('fin'), 1.0, 2)


# gables' lines: the right half from the middle (0.5) out, or the whole from 0 to 1; heights as shares
SHAPES = dict(
    bell=[(0.5, 1.0), (0.6, 0.97), (0.7, 0.86), (0.77, 0.66), (0.81, 0.46), (0.88, 0.36), (1.0, 0.32)],
    round=[(0.5, 1.0), (0.64, 0.95), (0.77, 0.81), (0.86, 0.6), (0.9, 0.36), (1.0, 0.34)],
    steps=[(0.5, 1.0), (0.62, 1.0), (0.6201, 0.74), (0.76, 0.74), (0.7601, 0.46), (0.89, 0.46), (0.8901, 0.2), (1.0, 0.2)],
    point=[(0.5, 1.0), (0.84, 0.36), (0.86, 0.26), (1.0, 0.24)],
    horns=[(0.5, 0.86), (0.6, 0.9), (0.68, 1.0), (0.74, 0.98), (0.78, 0.62), (0.9, 0.42), (1.0, 0.4)],
    low=[(0.5, 1.0), (0.78, 0.82), (0.8, 0.55), (1.0, 0.5)],
    tri=[(0.5, 1.0), (1.0, 0.08)])
# domes: (share of the turret's width, share of the height)
DOMES = dict(
    helm=[(1.0, 0.1), (0.9, 0.34), (0.62, 0.6), (0.3, 0.78), (0.1, 0.92), (0.03, 1.0)],
    bell=[(0.92, 0.08), (0.7, 0.2), (0.52, 0.38), (0.42, 0.62), (0.2, 0.84), (0.03, 1.0)],
    cone=[(0.9, 0.1), (0.05, 1.0)],
    onion=[(0.86, 0.06), (1.06, 0.24), (0.98, 0.44), (0.6, 0.62), (0.2, 0.76), (0.05, 1.0)])


def order_of(year, r, old):
    if old and not 1880 < year < 1940:
        return 'b'
    if year and year < 1899:
        return 'a' if r('o') < 0.66 else 'b'
    if 1899 <= year <= 1915:
        q = r('o')
        return 'j' if q < 0.46 else 'k' if q < 0.66 else 'n' if q < 0.8 else 'a'
    if year > 1915:
        return 'p'
    return 'a' if r('o') < 0.5 else 'b'


def said(l):
    """`f=` of a line of looks.txt: the order and how many of each."""
    out = {}
    for q in (l or {}).get('f', '').split(','):
        if q[:1] in ORDER and len(q) == 1:
            out['order'] = q
        elif q[:1] in 'ogth' and q[1:].isdigit():
            out[q[0]] = int(q[1:])
    return out


def corner_of(front):
    """Where two of a house's fronts meet at a street corner, or a short wall cut across it: (x, z, the way out, how wide that wall is)."""
    long_ = [w for w in front if w['L'] > 7]
    best = None
    for w in long_:
        v = w['p1']                                        # (the one that begins where it ends)
        if v is None:
            continue
        cut = None
        if v['L'] < 6.5 and v.get('p1') is not None and v['p1'] in front and v['p1'] is not w:
            cut, v = v, v['p1']
        if v not in front or v['L'] < 7:
            continue
        turn = w['ux'] * v['uz'] - w['uz'] * v['ux']       # (a corner standing out: seen from outside the walls go on to the right, round the house)
        if not cut and abs(turn) < 0.5 or w['nx'] * v['nx'] + w['nz'] * v['nz'] > 0.6 or not cut and w['ux'] * v['nx'] + w['uz'] * v['nz'] < 0.3:
            continue
        nx, nz = w['nx'] + v['nx'], w['nz'] + v['nz']
        l = math.hypot(nx, nz) or 1
        ex, ez = w['x'] + w['ux'] * w['L'], w['z'] + w['uz'] * w['L']
        if cut:
            ex, ez = ex + cut['ux'] * cut['L'] / 2, ez + cut['uz'] * cut['L'] / 2
        q = (w['L'] + v['L'], ex, ez, (nx / l, nz / l), cut['L'] if cut else 0.0, (w, v, cut))
        if best is None or q[0] > best[0]:
            best = q
    return best and best[1:]


def compose(h, front, y0, sh, nf, eaves_of, r, look, year, old, columns):
    """The pieces of one house. eaves_of(w): the height a wall's windows stop at; columns(w): how many windows stand side by side on it."""
    F = Front(h, r, y0, sh, nf)
    say = said(look)
    o = say.get('order') or order_of(year, r, old)
    art, brick = o in 'jnk', o == 'k'
    second = (look or {}).get('s') or list(SECONDS[int(r('second') * len(SECONDS))])
    info = dict(order=ORDER[o] | (8 if brick or o == 'j' and r('faced') < 0.3 else 0) | (16 if o in 'jk' and r('panels') < 0.7 else 0), second=second)
    # (a merchant's house of the Old Town, or of the store streets behind it: loading hatches up the middle of its front)
    if old and o == 'b' and nf > 2 and (say.get('h') or 'h' not in say and 0 < year < 1850 and r('hatch') < 0.28):
        info['order'] |= 32
    tall = sorted((w for w in front if w['L'] > 8.5 and eaves_of(w) - y0 > 3 * sh * 0.9 and not w.get('odd')), key=lambda w: (w['street'] > 9, -w['L']))
    if nf < 3 or not tall and not say or sh < 2.9:
        return F, info
    # ---- a turret at the corner
    corner = corner_of([w for w in front if not w.get('odd')]) if nf > 2 else None
    share = 0.66 if art else 0.42 if o in 'ab' and not old else 0.0
    gone = []
    if corner and say.get('t', int(r('turret') < share)):
        x, z, face, cut, (w, v, c) = corner
        ev = min(eaves_of(w), eaves_of(v))
        rad = min(2.5, max(1.55, cut * 0.56)) if cut else 1.75
        inn = rad * (0.25 if cut else 0.42)
        style = ('helm', 'bell', 'cone', 'onion') if art else ('helm', 'bell', 'cone')
        F.turret(x - face[0] * inn, z - face[1] * inn, rad, y0 + sh * (1 if r('hang') < 0.8 else 2) + 0.2, ev, 0.9 + sh * (0.75 * r('up')) if nf > 3 else 0.6, face, style[int(r('dome') * len(style))], rad * (1.5 + 1.3 * r('high')))
        gone = [(w, w['L'] - rad * 1.5, w['L']), (v, 0, rad * 1.5)] + ([(c, 0, cut)] if c else [])
    # ---- oriels and gables
    og, gg = say.get('o'), say.get('g')
    for w in tall[:3]:
        L, n = w['L'], columns(w)
        if n < 3:
            continue
        cw = (L - 1.2) / n
        ev = eaves_of(w)
        lo, hi = max([b for q, a, b in gone if q is w and a < 1] + [0]), min([a for q, a, b in gone if q is w and a > 1] + [L])
        free = lambda u, half: u - half > lo + 0.25 and u + half < hi - 0.25
        want = og if og is not None else ((0 if r('or', L) > (0.72 if o != 'n' else 0.6) else 1 if L < 13 else 2 if L < 27 else 3) if art else (0 if r('or', L) > 0.24 else 1 if L < 14 else 2)) if not old and o != 'p' else (1 if o == 'p' and r('or', L) < 0.35 and L > 12 else 0)
        two = cw < 2.05 or r('two', L) < 0.3 and cw < 2.6
        wide = min(5.2, (2 if two else 1) * cw + (0.1 if two else 0.35)) if want else 0
        deep = 0.75 + 0.4 * r('deep', L)
        slant = 0.85 if r('slant', L) < (0.6 if art else 0.35) and wide > 2.3 else 0.0
        j0 = 1
        j1 = max(1, nf - 1 - (1 if r('top', L) < 0.55 and nf > 4 else 0) - (1 if nf > 5 and r('top2', L) < 0.25 else 0))
        on = []
        for i in range(want):
            # (on a column's middle, or between two; the same from both ends)
            t = [0.5] if want == 1 else [0.0, 1.0] if want == 2 else [0.0, 0.5, 1.0]
            m = n - (1 if two else 0)
            c = 1 + (r('at', L) < 0.35) * (n > 7) if want > 1 else 0
            q = round(c + t[i] * (m - 1 - 2 * c)) if want > 1 or r('side', L) > 0.3 else (1 if r('side2', L) < 0.5 else max(0, m - 2))
            u = 0.6 + (q + (1.0 if two else 0.5)) * cw
            if not free(u, wide / 2) or any(abs(u - p) < wide + 0.6 for p, _ in on):
                continue
            full = j1 == nf - 1
            up = full and (gg is None or gg >= want) and r('through', L) < (0.6 if art else 0.3)
            end = 'on' if up else 'balcony' if not full and r('bal', L) < 0.6 else 'cap'
            F.oriel(w, u, wide, deep, j0, j1, slant, 2 if two and wide > 3 else 1, end, up=(ev - (y0 + nf * sh) + 0.05) if up else 0.0)
            on.append((u, up))
        # gables: over the oriels that go through, or in the middle, or over each oriel
        shapes = dict(j=('bell', 'round', 'horns', 'bell', 'low'), n=('point', 'steps', 'point', 'tri'), k=('bell', 'round', 'steps', 'point'), a=('low', 'round', 'tri'), b=('low', 'tri'), p=('low',))[o]
        shape = shapes[int(r('gable', L) * len(shapes))]
        high = (1.9 + 1.5 * r('gh', L)) * (0.62 if o in 'abp' else 1.0) * (0.75 if nf < 5 else 1.0)
        spots = [(u, wide - (2 * slant * deep), deep + 0.02) for u, up in on if up]
        # (an oriel that goes on into its gable ends in it whole: the front stands on the oriel's own front)
        some = r('gab', L) < (0.62 if art else 0.26 if not old else 0.0)
        if not spots and (gg if gg is not None else some and o != 'p'):
            k = gg if gg is not None else (1 if L < 17 or r('gab2', L) < 0.45 else 2)
            gw = min(6.5, max(3.2, (1.7 + 0.8 * r('gw', L)) * cw))
            at = [L / 2] if k == 1 else [0.6 + 1.5 * cw, L - 0.6 - 1.5 * cw] if k == 2 else [0.6 + 1.5 * cw, L / 2, L - 0.6 - 1.5 * cw]
            if on and k == 2 and len(on) == 2:
                at = [u for u, _ in on]
            spots = [(u, gw, 0.05) for u in at if free(u, gw / 2)]
        for i, (u, gw, out) in enumerate(spots):
            g = max(2.2, gw)
            f, P = F.gable(w, u, g, high if out < 0.5 else min(high, g * 0.75), shape, ev, out, window=not (art and shape in ('bell', 'round', 'horns') and 1.8 < high < 2.6))
            if out > 0.5:                                  # (the oriel's own sides go back to the roof under a little saddle)
                a, b, y = P[0][0], P[-1][0], ev + 0.1
                F.quad(ROOF, f.at(b, out - 0.35, y), f.at(b, -0.9, y), f.at(u, -0.9, y + high * 0.45), f.at(u, out - 0.35, y + high * 0.45))
                F.quad(ROOF, f.at(a, -0.9, y), f.at(a, out - 0.35, y), f.at(u, out - 0.35, y + high * 0.45), f.at(u, -0.9, y + high * 0.45))
            yaw = math.atan2(f.nx, f.nz)
            if art and shape in ('bell', 'round', 'horns') and high > 1.8:
                F.mark('sun', f.at(u, out, ev + high * 0.98), yaw, min(1.0, g / 4.2), min(1.0, high / 2.6), 1.0, 0)
            if art or r('urn', L) < 0.5:
                for p in (P[0], P[-1]):
                    F.mark('urn' if o != 'n' else 'ball', f.at(p[0], out - 0.19, p[1] + 0.12), yaw, 0.9, 0.9, 0.9, 0)
    return F, info


def rows(F, me, x0, z0, q80):
    """The facets and marks as the square's file has them: 13 figures and what it is of."""
    out16, out8 = [], []
    c = lambda p: (q80(p[0], x0), round(p[1] * 80), q80(p[2], z0))
    for kind, *p in F.facets:
        out16.append((me, *(v for a in p for v in c(a))))
        out8.append(kind)
    for unit, p, yaw, sx, sy, sz, col in F.marks:
        out16.append((me, *c(p), round(yaw * 1000), round(sx * 100), round(sy * 100), round(sz * 100), col, 0, 0, 0, 0))
        out8.append(MARK + unit)
    return out16, out8
