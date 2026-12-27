"""What the insides of Riga's landmarks are made of (Martin, 27 Dec 2026: "find 5-10 places/buildkings/landmarks in every city ... and make them possible
to drive into. try to locate the exact door locations and if possible floor plan etc"): Tartu's kit for halls one drives into (tools/tartu/blender/halls.py:
floors, walls and doors a car meets, the light worked out into the corners) with what an old house wants beside it: walls pierced by arches and coloured
windows, vaults on ribs, pillars, pews, an organ. A recipe <name>in.py stands in the frame of the landmark's own recipe (u, v the same), so a door is where the
front has it; it writes public/data/riga/bake/<name>in.bin with the lit doorways in <name>.bin, and src/world/riga/<name>plan.json.

    CITY=riga /tmp/bv/bin/python tools/riga/blender/<name>in.py"""
import json
import math
import os
import sys

from PIL import Image

os.environ['CITY'] = 'riga'
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'tartu', 'blender'))
from halls import *                                                     # noqa: E402,F401,F403
import halls                                                            # noqa: E402
import lightmap                                                         # noqa: E402
import parts                                                            # noqa: E402
from shapely.geometry import Polygon, box                               # noqa: E402

CREAM, CHALK, BRICK, BRICKL, STONE, STONED, WOODD, WOODL, GILT, RUG = 0xf0e6d4, 0xf6f1e8, 0xb9684a, 0xc98468, 0xd3cabb, 0xa79d90, 0x6b4a3a, 0xa67a55, 0xd8b050, 0xa8505c
BARS = 0x4a474c                                                             # (lead, and dark iron)
GLASSES = ((0x8fb2e6, 0xe88a9a, 0xf0cf7a, 0x9ad1b8, 0xb79ae0), (0x7fa6dd, 0xf0b36a, 0xc9d8f2, 0xe58fb0, 0x8fc7c0), (0xa99be6, 0xf3d08a, 0x86bfe0, 0xef9f8a, 0xc6e0b4))
WAYS, GLOW = [], []


ART_ = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'art.json')))
for g in ART_: parts.GRAIN.update({f'lit {g}{q}': 1.0 for q in ('', *(f'~{i}' for i in range(16)))})      # (their uv say where in the sheet a face lies: art.py; ~2: on a floor that mirrors the third room, lightmap.py)
PIC = {}
def seen_(f):
    """The mean colour of what is painted on a face: what light its glass gives."""
    g = f.part[4:]
    if g not in ART_ or not f.uv: return (1.0, 1.0, 1.0)
    if g not in PIC: PIC[g] = np.asarray(Image.open(os.path.join(parts.ROOT, 'public', 'data', 'tiles', g + '.jpg')).convert('RGB'))
    I = PIC[g]; h, w = I.shape[:2]; x, y = [q[0] * w for q in f.uv], [(1 - q[1]) * h for q in f.uv]; q = I[int(min(y)):max(int(max(y)), int(min(y)) + 1), int(min(x)):max(int(max(x)), int(min(x)) + 1)].reshape(-1, 3) / 255
    return tuple(float(v) for v in (q ** 2.2).mean(0)) if len(q) else (1.0, 1.0, 1.0)


def flat_(F):
    """Faces of four corners that do not lie in one plane (a vault's) as two of three: their light is asked a finger before them, and half of a bent one would lie behind itself."""
    out, moved = [], {}
    for f in F:
        p = [np.array(q) for q in f.p]; n = np.array(f.n)
        if len(p) != 4 or not f.part.startswith('lit') or max(abs((q - p[0]) @ n) for q in p) < 0.004: out.append(f); continue
        two = []
        for i in ((0, 1, 2), (0, 2, 3)) if np.linalg.norm(p[0] - p[2]) <= np.linalg.norm(p[1] - p[3]) else ((1, 2, 3), (1, 3, 0)):
            P = [f.p[j] for j in i]; m = parts.normal_of(P)
            if m == (0.0, 0.0, 0.0): continue
            g = parts.Face(f.part, P, [f.c[j] for j in i], m, f.smooth, f.lit, [f.uv[j] for j in i] if f.uv else None); g.lift = f.lift; two.append(g)
        out += two; moved[id(f)] = two
    return out, moved


def apart_(F, webs):
    """Faces that lie in one plane over one another flicker (a wall's foot of tiles in the wall's own plane): one that later ones cover whole is left out, and one laid over another that looks
    otherwise stands a centimetre before it, and whatever hangs close before that goes along."""
    from shapely.geometry import Polygon
    from shapely.ops import unary_union
    from shapely.strtree import STRtree
    G, gone, moved = {}, set(), 0; look = lambda f: np.mean(np.array(f.c), 0)
    for i, f in enumerate(F):
        if (f.part.startswith('lit') or f.part == 'lamp') and id(f) not in webs: G.setdefault(tuple(round(e, 2) + 0.0 for e in f.n), []).append(i)
    for key, Q in G.items():
        n = np.array(F[Q[0]].n, float); t = np.cross(n, (0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0)); t /= np.linalg.norm(t); b = np.cross(n, t); D = {i: float(np.mean(np.array(F[i].p) @ n)) for i in Q}
        Q.sort(key=lambda i: (round(D[i] / 0.003), i)); S = [Polygon(np.c_[np.array(F[i].p) @ t, np.array(F[i].p) @ b]) for i in Q]; S = [q if q.is_valid else q.buffer(0) for q in S]; T = STRtree(S); near = [[] for _ in Q]; at = [D[i] for i in Q]
        for x, y in zip(*T.query(S, predicate='intersects')):
            if x < y and at[y] - at[x] < 0.05: near[x].append(int(y))
        under = [[] for _ in Q]
        for x, ys in enumerate(near):
            ys = [y for y in ys if S[x].intersection(S[y]).area > 0.002]
            if (c := [S[y] for y in ys if at[y] - at[x] < 0.004]) and S[x].difference(unary_union(c)).area < 0.002: gone.add(id(F[Q[x]])); continue
            for y in ys: under[y].append(x)
        for y, xs in enumerate(under):
            f = F[Q[y]]; d = at[y]
            for x in xs:
                g = F[Q[x]]
                if at[x] == D[Q[x]] and at[y] - at[x] < 0.004 and f.part == g.part and not f.uv and not g.uv and abs(look(f) - look(g)).max() < 0.05: continue      # (the same stone twice)
                if d - at[x] < 0.0075: d = at[x] + 0.01
            if d != at[y]: f.p = [tuple(np.array(q) + n * (d - at[y])) for q in f.p]; at[y] = d; moved += 1
    print(f'apart: {len(gone)} hidden faces left out, {moved} a centimetre forward'); return [f for f in F if id(f) not in gone]


WEBS = []                                                                   # (the webs of vaults: `web_` notes them)
def web_(make):
    """A vault's maker, its webs, which come first, told from its ribs by their colour."""
    def f(k, *a, **q):
        n = len(k.f); make(k, *a, **q); c = k.f[n].c[0]; WEBS.extend(g for g in k.f[n:] if g.c[0] == c)
    f.__doc__ = make.__doc__; return f


def calm_(F, top, reach=1.1):
    """The light on a vault goes evenly over it. It is asked at each web's corners, and many a corner lies in the wall or the rib the web runs into, where it is night: those take
    their light from the corners round them that look the same way."""
    from scipy.spatial import cKDTree
    P, N, L = (np.array(q, float) for q in (([p for f, _ in F for p in f.p]), ([f.n for f, _ in F for p in f.p]), ([[a / max(b, 1e-4) * top for a, b in zip(x, y)] for f, c in F for x, y in zip(f.c, c)]))); T = cKDTree(P); g = L.mean(1); lit = g > 0.35 * np.median(g)
    if lit.any() and not lit.all():            # (under a round picture up there, or where a lustre's chain hangs from, it is night too: the nearest that are not say how light it is)
        d, j = cKDTree(P[lit]).query(P[~lit], k=min(12, int(lit.sum()))); w = 1 / (d + 0.05) ** 2 * np.maximum(0.05, (N[lit][j] * N[~lit][:, None]).sum(-1)); L[~lit] = (L[lit][j] * w[..., None]).sum(1) / w.sum(1)[:, None]
    near = T.query_ball_point(P, 2.4 * reach); out = L.copy()
    for i, Q in enumerate(near):
        Q = np.array(Q); w = np.exp(-((P[Q] - P[i]) ** 2).sum(1) / (2 * reach * reach)) * np.maximum(0.0, N[Q] @ N[i] - 0.3); l = L[Q]; g = l.mean(1); m = (g * w).sum() / w.sum(); w = w * np.clip((g / max(m, 1e-4) - 0.55) / 0.35, 0.0, 1.0) + 1e-6; out[i] = (l * w[:, None]).sum(0) / w.sum()
    i = 0
    for f, c in F: f.c = [tuple(min(1.0, float(a * b / top)) for a, b in zip(x, l)) for x, l in zip(c, out[i:i + len(f.p)])]; i += len(f.p)


_light = halls.light
FLAT = set()          # (parts, or a question asked of a face: flat for all their bends, a roof of boards in five planes: all of it in the picture, or what is cut round a window stands out as wedges)


def planes_(pieces):
    """The pieces of the light's picture plane by plane: what hangs a finger before a wall (a sheet of goods, a sign) took the wall's place in it, and stood black where that is never lit."""
    def get(F, **more):
        by, out, rest = {}, [], []
        for f in F: by.setdefault(tuple(round(e, 2) + 0.0 for e in f.n), []).append((sum(p * e for p, e in zip(f.n, f.p[0])), f))
        for Q in by.values():
            Q.sort(key=lambda q: q[0]); G = [[Q[0]]]
            for q in Q[1:]: G[-1].append(q) if q[0] - G[-1][-1][0] < 0.002 else G.append([q])
            for g in G: P, r = pieces([f for _, f in g], **more); out += P; rest += r
        return out, rest
    return get


def light_(*a):
    """What shines by itself (GLOW: painted glass, a globe) gives its light to the room as a lamp does, and is seen as bright as it is whatever falls on it."""
    for n, k in K.items():
        if n.startswith('in_'): k.f[:], m = flat_(k.f); GLOW[:] = [(g, [c[0]] * len(g.p)) for f, c in GLOW if id(f) in m for g in m[id(f)]] + [q for q in GLOW if id(q[0]) not in m]; WEBS[:] = [g for f in WEBS for g in m.get(id(f), [f])]
        if n.startswith('in_'): k.f[:] = apart_(k.f, {id(f) for f in WEBS})
    was = [(f, f.part) for f, c in GLOW]
    for f, c in GLOW: f.c = [tuple(q * r for q, r in zip(e, m)) for m in (seen_(f),) for e in c]; f.part = 'lamp'
    if hasattr(halls, 'LAMP'): lightmap.LAMP = halls.LAMP                    # (a recipe's own: a hall lit by white day)
    painted, web = [(f, list(f.c)) for f in WEBS], {id(f) for f in WEBS}; bent = lightmap.bent; lightmap.bent = lambda F: {i for i in bent(F) if not any(q(F[i]) if callable(q) else q == F[i].part for q in FLAT)} | {i for i, f in enumerate(F) if id(f) in web}      # (none of a vault in the picture)
    pieces = lightmap.pieces; lightmap.pieces = planes_(pieces)
    _light(*a); lightmap.bent, lightmap.pieces = bent, pieces; s = min(H.dots, H.dots // (2 if os.environ.get('QUICK') else 1)); rows = math.ceil(len(H.probes) / (s // 128)); white = ((s - 2) / s, (s - rows * 128 - 4 + 2) / s); top = H.light['top']      # (the picture's own white dot: lightmap.py)
    for (f, c), (_, part) in zip(GLOW, was): f.part, f.lm, f.c = part, [white] * len(f.p), [tuple(q / top for q in e) for e in c]
    if painted: calm_(painted, top)
halls.light = light_


def start(name, C, deg, out, floor, ceil, top, sun=300):
    """name: the files'; C, deg: the landmark's own frame (hel.py's `turn`); out: the outline inside its walls (u, v)."""
    a = math.radians(deg); begin(name, C, (C[0] + math.cos(a), C[1] + math.sin(a)), out, floor, ceil, ceil - 0.4, top, sun, 'riga')


def line(a, b, out): return Line(a, b, out)


# ---------------------------------------------------------------- walls with holes in them
def pts(s, w, y0, sp, rise, n=6):
    """An opening's outline from its left foot over its arch to its right foot: w wide, upright to sp, `rise` high over that (more than half its width: pointed)."""
    h = w / 2
    if rise <= 0.01: return [(s - h, y0), (s - h, sp), (s + h, sp), (s + h, y0)]
    if rise > h * 1.02: R = (h * h + rise * rise) / (2 * h); c = h - R; a = math.acos((R - h) / R); half = [(c + R * math.cos(a * i / n), R * math.sin(a * i / n)) for i in range(n + 1)]
    else: half = [(h * math.cos(math.pi / 2 * i / n), rise * math.sin(math.pi / 2 * i / n)) for i in range(n + 1)]
    return [(s - h, y0), *[(s - x, sp + y) for x, y in half], *[(s + x, sp + y) for x, y in half[-2::-1]], (s + h, y0)]


def plate(k, l, poly, part, col, size=2.0, o=0.0):
    """An upright wall over an outline (s, y), in squares small enough for its light. part: a kind of grain, or (a painted cell that repeats, metres a repeat)."""
    if isinstance(part, tuple): return [artwall(k, l, g, *part, o, H.floor, col) for g in getattr(poly, 'geoms', [poly]) if g.geom_type == 'Polygon' and g.area > 0.02]
    for g in getattr(poly, 'geoms', [poly]):
        if g.is_empty or g.geom_type != 'Polygon' or g.area < 0.02: continue
        a0, b0, a1, b1 = g.bounds; n, m = max(1, round((a1 - a0) / size)), max(1, round((b1 - b0) / size))
        for i in range(n):
            for j in range(m):
                c = g.intersection(box(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * j / m, a0 + (a1 - a0) * (i + 1) / n, b0 + (b1 - b0) * (j + 1) / m))
                for r in getattr(c, 'geoms', [c]):
                    if r.geom_type != 'Polygon' or r.area < 0.004: continue
                    for q in convexes(r):
                        q = [l.P(s, o, y) for s, y in q]; C = col(i, j) if callable(col) else col
                        for e in range(1, len(q) - 1, 2): k.face(part, [q[0], q[e], q[e + 1]] + ([q[e + 2]] if e + 2 < len(q) else []), C, l.N)


def reveal(k, l, P, o0, o1, part, col, foot=False):
    """The depth of an opening: its two sides and the underside of its arch, looking into it."""
    part, col = ('lit render', CHALK) if isinstance(part, tuple) else (part, col); P = list(P) + ([P[0]] if foot else []); cx, cy = (min(p[0] for p in P) + max(p[0] for p in P)) / 2, min(p[1] for p in P) + 0.4 * (max(p[1] for p in P) - min(p[1] for p in P))
    for (a, ya), (b, yb) in zip(P, P[1:]):
        L = math.hypot(b - a, yb - ya)
        if L < 0.01: continue
        n = max(1, round(L / 2.5)); d = ((yb - ya) / L, -(b - a) / L); m = ((a + b) / 2, (ya + yb) / 2); w = 1 if d[0] * (cx - m[0]) + d[1] * (cy - m[1]) > 0 else -1; N = (l.d[0] * d[0] * w, l.d[1] * d[0] * w, d[1] * w)
        for i in range(n):
            s0, y0, s1, y1 = a + (b - a) * i / n, ya + (yb - ya) * i / n, a + (b - a) * (i + 1) / n, ya + (yb - ya) * (i + 1) / n; k.face(part, [l.P(s0, o0, y0), l.P(s1, o0, y1), l.P(s1, o1, y1), l.P(s0, o1, y0)], col, N)


def casing(k, l, P, w, o, part, col):
    """A band round an opening on the wall's face."""
    cx = (min(p[0] for p in P) + max(p[0] for p in P)) / 2; top = max(p[1] for p in P); h = max(p[0] for p in P) - cx; sp = min(p[1] for p in P[1:-1]); f = (h + w) / h; g = (top - sp + w) / max(0.01, top - sp); Q = [(cx + (s - cx) * f, sp + (y - sp) * g if y > sp + 1e-6 else y) for s, y in P]
    for a, b, c, d in zip(P, P[1:], Q[1:], Q): k.face(part, [l.P(a[0], o, a[1]), l.P(b[0], o, b[1]), l.P(c[0], o, c[1]), l.P(d[0], o, d[1])], col, l.N)
    for d, c in zip(Q, Q[1:]): k.face(part, [l.P(d[0], 0, d[1]), l.P(c[0], 0, c[1]), l.P(c[0], o, c[1]), l.P(d[0], o, d[1])], dim(col, 0.9), (l.d[0] * (d[0] + c[0] - 2 * cx), l.d[1] * (d[0] + c[0] - 2 * cx), 1.0))


def glaze(k, l, hole, s, w, y0, y1, o, lights, name, tone, bar=0x8d8a84):
    """A window's lights in painted glass: a cell that repeats upwards, or one picture as high as the light is. It shines by itself (GLOW)."""
    part, (a, b, c, d, r) = cell_(name); W = w / lights - 0.08; again = name in ('quarry',); h = W / r if again else y1 - y0; tone = tone if callable(tone) else (lambda y, t=tone: t)
    for i in range(lights):
        x0 = s - w / 2 + w * i / lights + 0.04
        for j in range(math.ceil((y1 - y0) / h - 0.01)):
            q = hole.intersection(box(x0, y0 + h * j, x0 + W, y0 + h * (j + 1)))
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type != 'Polygon' or g.area < 0.004: continue
                e = list(g.exterior.coords[:-1])
                for n in range(1, len(e) - 1, 2):
                    z = [e[0], e[n], e[n + 1]] + ([e[n + 2]] if n + 2 < len(e) else []); m = len(k.f); k.face(part, [l.P(x, o, y) for x, y in z], 0xffffff, l.N, uv=[(a + (c - a) * ((x - x0) / W if l.r else 1 - (x - x0) / W), b + (d - b) * min(1.0, (y - y0) / h - j)) for x, y in z])
                    for f in k.f[m:]: GLOW.append((f, [(tone(y),) * 3 for x, y in z]))
    for i in range(1, lights): x = s - w / 2 + w * i / lights; t = max((y for u, y in hole.intersection(box(x - 0.01, y0, x + 0.01, y1)).exterior.coords), default=y1); l.block(k, 'lit render', x - 0.06, x + 0.06, o - 0.01, o + 0.12, y0, t, bar, 'itb')


def window(k, l, s, w, y0, y1, rise=None, deep=0.7, lights=3, pal=0, tone=1.0, part='lit render', col=CHALK, plain=False, case=None, glass=None):
    """A tall window seen from inside: its glass shines by itself (coloured, or plain pale panes; glass: a painted cell), and that is the room's light. Returns the hole for `plate`."""
    rise = w * 0.8 if rise is None else rise; P = pts(s, w, y0, y1 - rise, rise, 5); hole = Polygon(P); reveal(k, l, P, 0.0, -deep, part, col, True); C = GLASSES[pal % 3]; rows = max(2, round((y1 - y0) / (w / lights * 1.5)))
    if case: casing(k, l, P, 0.28, 0.05, *case)
    e = [l.P(a, -deep, y) for a, y in P]                                    # (the bars: one dark sheet behind the panes, or what stands outside shows between them)
    for n in range(1, len(e) - 1, 2): k.face('lamp', [e[0], e[n], e[n + 1]] + ([e[n + 2]] if n + 2 < len(e) else []), BARS, l.N, lit=True)
    if glass: glaze(k, l, hole, s, w, y0, y1, -deep + 0.05, lights, glass, tone)
    for i in range(0 if glass else lights):
        for j in range(rows):
            q = hole.intersection(box(s - w / 2 + w * i / lights + 0.05, y0 + (y1 - y0) * j / rows + 0.04, s - w / 2 + w * (i + 1) / lights - 0.05, y0 + (y1 - y0) * (j + 1) / rows - 0.04))
            for r in getattr(q, 'geoms', [q]):
                if r.geom_type != 'Polygon' or r.area < 0.01: continue
                c = mixed(0xf6e3c6, 0xd9dcf2, rnd.random()) if plain else mixed(C[(i * 2 + j * 3 + (j // 3)) % 5], 0xfff2e0, 0.12 + 0.3 * rnd.random()); c = dim(c, tone); e = [l.P(a, -deep + 0.05, y) for a, y in r.exterior.coords[:-1]]
                for n in range(1, len(e) - 1, 2): k.face('lamp', [e[0], e[n], e[n + 1]] + ([e[n + 2]] if n + 2 < len(e) else []), c, l.N, lit=True)
    return hole


# ---------------------------------------------------------------- vaults and what holds them
def arc_(t, rise, h):
    """How high a pointed arch of half width h stands at t (0 its middle, 1 its foot)."""
    if rise > h: R = (h * h + rise * rise) / (2 * h); return math.sqrt(max(0.0, R * R - (t * h + R - h) ** 2))
    return rise * math.sqrt(max(0.0, 1 - t * t))


@web_
def vault(k, u0, u1, v0, v1, spring, rise, col=CHALK, rib=BRICK, part='lit render', rpart='lit render', n=4, w=0.34, sides_='', h=None):
    """A bay's vault: four webs that meet on two ribs across it. sides_: which of its edges get a rib too (w e n s). h: the half width its arches are drawn for: one for
    all bays of a row, or the arches where two of unlike widths meet are not the same curve and the sky stands between them."""
    hu, hv = (u1 - u0) / 2, (v1 - v0) / 2; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; y = lambda t: spring + arc_(t, rise, h or min(hu, hv))
    for ax in (0, 1):
        for sg in (-1, 1):                                                  # (a web: its arch stands on the bay's side, level lines run in to the ribs)
            q = lambda a, b: (cu + sg * hu * a, cv + hv * b) if ax == 0 else (cu + hu * b, cv + sg * hv * a)
            m = max(1, round((hu if ax == 0 else hv) / 1.8))                # (as many in every row: where rows of three and of two met, pinholes stood open along the line)
            for j in range(-n, n):
                t0, t1 = j / n, (j + 1) / n
                for i in range(m):
                    e = lambda t, i: abs(t) + (1 - abs(t)) * i / m; F = [(*q(e(t0, i), t0), y(abs(t0))), (*q(e(t1, i), t1), y(abs(t1))), (*q(e(t1, i + 1), t1), y(abs(t1))), (*q(e(t0, i + 1), t0), y(abs(t0)))]; F = [p for z, p in enumerate(F) if math.dist(p, F[z - 1]) > 0.01]; tm = (t0 + t1) / 2; dy = y(abs(t1)) - y(abs(t0)); N = (0, dy / ((hv if ax == 0 else hu) / n), -1) if ax == 0 else (dy / (hu / n), 0, -1)
                    if len(F) > 2: k.face(part, F, col, N)
    m = 2 * n; g = 0.08
    for a in (1, -1):
        P = [(cu + hu * t, cv + a * hv * t, y(abs(t)) - g) for t in [-1 + 2 * i / m for i in range(m + 1)]]
        for p, q in zip(P, P[1:]): k.bar(rpart, p, q, w * 0.8, w * 0.8, rib)
    for s, f in (('w', lambda t: (u0, cv + hv * t)), ('e', lambda t: (u1, cv + hv * t)), ('n', lambda t: (cu + hu * t, v0)), ('s', lambda t: (cu + hu * t, v1))):
        if s in sides_:
            P = [(*f(t), y(abs(t)) - g) for t in [-1 + 2 * i / m for i in range(m + 1)]]
            for p, q in zip(P, P[1:]): k.bar(rpart, p, q, w * 1.5, w * 1.5, rib)
    k.lathe('lit paint', cu, cv, [(0.02, spring + rise - 0.5), (0.4, spring + rise - 0.4), (0.4, spring + rise)], GILT, 8, cap=False)


def star(k, u0, u1, v0, v1, spring, rise, rib=BRICK, w=0.2, part='lit render', out=0.5, h=None):
    """The finer ribs of a star over a bay `vault` has made: from each corner two more to the ridges (out: how far from the middle they meet them), and a ring of short ones."""
    hu, hv = (u1 - u0) / 2, (v1 - v0) / 2; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2; Y = lambda a, b: spring + arc_(min(abs(a), abs(b)), rise, h or min(hu, hv)) - 0.04; at = lambda a, b, d=0.0: (cu + hu * a, cv + hv * b, Y(a, b) - d)
    def go(a, b, n):
        for i in range(n):
            p, q = [(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for t in (i / n, (i + 1) / n)]; A, B = at(*p), at(*q); L = math.hypot(B[0] - A[0], B[1] - A[1]) or 1; s = ((B[1] - A[1]) / L * w / 2, -(B[0] - A[0]) / L * w / 2); f = lambda P, e, d: (P[0] + s[0] * e, P[1] + s[1] * e, P[2] - d); d = w * 0.8
            k.face(part, [f(A, 1, d), f(B, 1, d), f(B, -1, d), f(A, -1, d)], rib, (0, 0, -1)); [k.face(part, [f(A, e, -0.1), f(B, e, -0.1), f(B, e, d), f(A, e, d)], dim(rib, 0.92), (s[0] * e, s[1] * e, 0)) for e in (-1, 1)]
    for a in (-1, 1):
        for b in (-1, 1): go((a, b), (a * out, 0), 3); go((a, b), (0, b * out), 3); go((a * out, 0), (a * out / 2, b * out / 2), 1); go((a * out / 2, b * out / 2), (0, b * out), 1)
        go((a * out, 0), (0, 0), 1); go((0, a * out), (0, 0), 1)


def pier(k, u, v, h, y0, y1, part='lit brick', col=BRICK, arm=None, base=STONE, cap=STONE, shaft=True, solid=True):
    """A pillar: square, or a cross (arm: how wide its arms are), slim shafts in the corners, its foot and its head of pale stone."""
    f = y0; ys = [f + 0.9, f + 2.6, f + 5.0, (f + 5 + y1) / 2, y1] if y1 - f > 8 else [f + 0.9, (f + y1) / 2, y1]
    for hu, hv in (((h, arm), (arm, h)) if arm else ((h, h),)):
        for a, b in zip(ys, ys[1:]): k.box(part, u - hu, u + hu, v - hv, v + hv, a, b, col, 'bt')
        k.box('lit render', u - hu - 0.12, u + hu + 0.12, v - hv - 0.12, v + hv + 0.12, f, f + 0.9, base, 'bt'); k.box('lit render', u - hu - 0.14, u + hu + 0.14, v - hv - 0.14, v + hv + 0.14, y1 - 0.5, y1, cap, 'b')
        for e, y, z, c in ((0.12, f + 0.9, f + 1.0, base), (0.14, y1 - 0.5, y1 - 0.62, cap)):      # (a slope back to the shaft over the one and under the other: a flat ledge a hand wide is black in the light's picture, whose dots there lie inside the pillar)
            O, I = ([(u + a * (hu + q), v + b_ * (hv + q)) for a, b_ in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q in (e, 0.0))
            for i in range(4): j = (i + 1) % 4; k.face('lit render', [(*O[i], y), (*O[j], y), (*I[j], z), (*I[i], z)], c, ((O[i][0] + O[j][0]) / 2 - u, (O[i][1] + O[j][1]) / 2 - v, 2.0 * (z - y) / abs(z - y)))
    if arm and shaft:
        for a in (-1, 1):
            for b in (-1, 1): k.lathe('lit render', u + a * (arm + 0.14), v + b * (arm + 0.14), [(0.17, f), (0.17, f + 3), (0.17, y1)], cap, 6, cap=False)
    if solid: post(u, v, h + 0.05, h + 0.05, y1)


def arcade_(k, l, thick, bounds, half, foot, spring, rise, top, part, col, holes=(), size=2.2, edge=None, both_=True, y0=None):
    """A wall on arches between two aisles: l its face to the nave, thick deep; bounds: the pillars' places along it, half: half a pillar's width."""
    P = [pts((a + b) / 2, b - a - 2 * half, foot, spring, rise) for a, b in zip(bounds, bounds[1:])]; W = box(bounds[0], spring if y0 is None else y0, bounds[-1], top)
    back = Line(l.p(0, -thick), l.p(l.L, -thick), l.I[:2]); cut = unary_union([Polygon(p) for p in P])
    plate(k, l, W.difference(cut).difference(unary_union(list(holes)) if holes else Polygon()), part, col, size)
    if both_: plate(k, back, W.intersection(box(-1e3, -1e3, 1e3, both_ if both_ is not True else top)).difference(cut), part, col, size)
    for p in P:
        A = [q for q in p if q[1] >= spring - 0.01]; reveal(k, l, A, 0.0, -thick, part, dim(col, 1.02))
        if edge:
            for L in (l, back) if both_ else (l,): casing(k, L, A, 0.34, 0.06, *edge)


# ---------------------------------------------------------------- what is painted: the cells of art.py's two sheets
def cell_(name): g = next(g for g in ART_ if name in ART_[g]); return 'lit ' + g, ART_[g][name]


def artface(k, name, P, N, col=0xffffff, lift=1.3, cut=(0, 0, 1, 1), n=(1, 1)):
    """A painted cell over four corners, as somebody before it sees them: its foot's left and right, its head's right and left. cut: which share of it (x0, y0, x1, y1); n: in how many pieces across and
    up (each corner has its own light); lift: how much of that light it gives back."""
    part, (a, b, c, d, _) = cell_(name); w, h = n; X = lambda i: (a + (c - a) * (cut[0] + (cut[2] - cut[0]) * i / w)); Y = lambda j: (b + (d - b) * (cut[1] + (cut[3] - cut[1]) * j / h)); at = lambda i, j: lerp(lerp(P[0], P[1], i / w), lerp(P[3], P[2], i / w), j / h)
    for i in range(w):
        for j in range(h):
            m = len(k.f); k.face(part, [at(i, j), at(i + 1, j), at(i + 1, j + 1), at(i, j + 1)], col, N, uv=[(X(i), Y(j)), (X(i + 1), Y(j)), (X(i + 1), Y(j + 1)), (X(i), Y(j + 1))])
            for f in k.f[m:]: f.c = [tuple(q * lift for q in c_) for c_ in f.c]


def art(name, k, l, s, y, w, h=None, o=0.03, frame=None, col=0xffffff, lift=1.3, n=None):
    """One picture on a wall: s its middle, y its foot, w wide (h: none, as high as it is painted). frame: (part, colour, width, how far it stands out)."""
    h = h or w / cell_(name)[1][4]; a, b = (s - w / 2, s + w / 2) if l.r else (s + w / 2, s - w / 2); artface(k, name, [l.P(a, o, y), l.P(b, o, y), l.P(b, o, y + h), l.P(a, o, y + h)], l.N, col, lift, n=n or (max(1, round(w / 2.2)), max(1, round(h / 2.2))))
    if frame:
        p, c, q, e = frame
        for s0, s1, y0, y1, sk in ((s - w / 2 - q, s + w / 2 + q, y - q, y, 'iaz'), (s - w / 2 - q, s + w / 2 + q, y + h, y + h + q, 'iaz'), (s - w / 2 - q, s - w / 2, y, y + h, 'itb'), (s + w / 2, s + w / 2 + q, y, y + h, 'itb')): l.block(k, p, s0, s1, 0, o + e, y0, y1, c, sk)
    return h


def artstrip(k, name, A, B, N, width=None, col=0xffffff, lift=1.3, flip=False, step=1.6):
    """A band that repeats along two edges, foot A and head B (as many points each, from left to right as one sees it), as long a repeat as it is painted (width: another, in metres); a whole number of them. N: the way it looks, or f(middle)."""
    r = cell_(name)[1][4]; C = [lerp(a, b, 0.5) for a, b in zip(A, B)]; S = [0.0]
    for p, q in zip(C, C[1:]): S.append(S[-1] + math.dist(p, q))
    L = S[-1]
    if L < 0.02: return
    w = width or r * math.dist(A[len(A) // 2], B[len(B) // 2]); m = max(1, round(L / w)); cuts = sorted({*[round(s, 4) for s in S], *[round(L * i / m, 4) for i in range(m + 1)]}); fine = [cuts[0]]
    for c in cuts[1:]: e = max(1, math.ceil((c - fine[-1]) / step)); fine += [fine[-1] + (c - fine[-1]) * (i + 1) / e for i in range(e)] if c - fine[-1] > 1e-3 else []
    def on(E, s): i = max(0, min(len(S) - 2, next((i for i in range(len(S) - 1) if s <= S[i + 1] + 1e-6), len(S) - 2))); return lerp(E[i], E[i + 1], (s - S[i]) / ((S[i + 1] - S[i]) or 1))
    for a, b in zip(fine, fine[1:]):
        i = math.floor((a + b) / 2 / (L / m)); x0, x1 = max(0.0, a / (L / m) - i), min(1.0, b / (L / m) - i); P = [on(A, a), on(A, b), on(B, b), on(B, a)]; c = tuple(sum(p[z] for p in P) / 4 for z in range(3)); artface(k, name, P, N(c) if callable(N) else N, col, lift, (x0, 1, x1, 0) if flip else (x0, 0, x1, 1))


def artband(k, l, s0, s1, y0, y1, name, o=0.03, **q):
    """A painted band level along a wall."""
    a, b = (s0, s1) if l.r else (s1, s0); artstrip(k, name, [l.P(a, o, y0), l.P(b, o, y0)], [l.P(a, o, y1), l.P(b, o, y1)], l.N, **q)


def artarch(k, l, P, w, o, name, out=True, **q):
    """A painted band round an opening's outline P (`pts`), on the wall's face: w wide, outside it (or inside)."""
    P = [p for i, p in enumerate(P) if i == 0 or math.dist(p, P[i - 1]) > 1e-3]; Q = []; cx = (P[0][0] + P[-1][0]) / 2
    for i, p in enumerate(P):
        d = [(b[0] - a[0], b[1] - a[1]) for a, b in ((P[i - 1], p) if i else (p, P[1]), (p, P[i + 1]) if i + 1 < len(P) else (P[-2], p))]; n = [(-y / math.hypot(x, y), x / math.hypot(x, y)) for x, y in d]; m = (n[0][0] + n[1][0], n[0][1] + n[1][1]); z = w * 2 / (m[0] ** 2 + m[1] ** 2) * (1 if (n[0][0] * (p[0] - cx) + n[0][1] * (p[1] - P[0][1]) >= 0) == out else -1); Q.append((p[0] + m[0] * z, p[1] + m[1] * z))
    A, B = [l.P(s, o, y) for s, y in P], [l.P(s, o, y) for s, y in Q]
    if not l.r: A.reverse(); B.reverse()
    artstrip(k, name, A, B, l.N, **q)


def artwall(k, l, poly, name, size, o=0.0, y0=0.0, col=0xffffff, lift=1.3):
    """A wall over an outline (s, y) hung with a cell that repeats both ways (silk, scrolls), `size` metres a repeat."""
    part, (a, b, c, d, r) = cell_(name); sy = size / r; a0, b0, a1, b1 = poly.bounds
    for i in range(math.floor(a0 / size), math.ceil(a1 / size)):
        for j in range(math.floor((b0 - y0) / sy), math.ceil((b1 - y0) / sy)):
            q = poly.intersection(box(i * size, y0 + j * sy, (i + 1) * size, y0 + (j + 1) * sy))
            for g in getattr(q, 'geoms', [q]):
                if g.geom_type != 'Polygon' or g.area < 0.004: continue
                for m in convexes(g):
                    for e in range(1, len(m) - 1, 2):
                        z = [m[0], m[e], m[e + 1]] + ([m[e + 2]] if e + 2 < len(m) else []); n = len(k.f); k.face(part, [l.P(s, o, y) for s, y in z], col, l.N, uv=[(a + (c - a) * ((s / size - i) if l.r else 1 - (s / size - i)), b + (d - b) * ((y - y0) / sy - j)) for s, y in z])
                        for f in k.f[n:]: f.c = [tuple(v * lift for v in x) for x in f.c]


def artfloor(k, poly, y, name, size, col=0xffffff, up=1, lift=1.3, at=(0.0, 0.0), turn=False):
    """A floor (or a ceiling: up -1) of a cell that repeats both ways, `size` metres a repeat from the point `at`; y: a height or f(u, v)."""
    part, (a, b, c, d, r) = cell_(name); y = flat(y); su, sv = (size, size / r) if not turn else (size / r, size)
    for g0 in getattr(poly, 'geoms', [poly]):
        if g0.is_empty or g0.geom_type != 'Polygon': continue
        a0, b0, a1, b1 = g0.bounds
        for i in range(math.floor((a0 - at[0]) / su), math.ceil((a1 - at[0]) / su)):
            for j in range(math.floor((b0 - at[1]) / sv), math.ceil((b1 - at[1]) / sv)):
                q = g0.intersection(box(at[0] + i * su, at[1] + j * sv, at[0] + (i + 1) * su, at[1] + (j + 1) * sv))
                for g in getattr(q, 'geoms', [q]):
                    if g.geom_type != 'Polygon' or g.area < 0.004: continue
                    for m in convexes(g):
                        for e in range(1, len(m) - 1, 2):
                            z = [m[0], m[e], m[e + 1]] + ([m[e + 2]] if e + 2 < len(m) else []); n = len(k.f); X = [((p[0] - at[0]) / su - i, (p[1] - at[1]) / sv - j) for p in z]; X = [(q_, p_) for p_, q_ in X] if turn else X
                            k.face(part, [(*p, y(*p)) for p in z], col, (0, 0, up), uv=[(a + (c - a) * p_, b + (d - b) * q_) for p_, q_ in X])
                            for f in k.f[n:]: f.c = [tuple(v * lift for v in x) for x in f.c]


def artpoly(k, name, F, at, N, col=0xffffff, lift=1.3):
    """A painted cell laid over any face as a light throws it: at(point) says where in the picture that is (0 to 1 each way; past its edge the edge goes on)."""
    part, (a, b, c, d, _) = cell_(name); n = len(k.f); e = 0.012; X = [tuple(min(1 - e, max(e, q)) for q in at(p)) for p in F]; k.face(part, F, col, N, uv=[(a + (c - a) * x, b + (d - b) * y) for x, y in X])
    for f in k.f[n:]: f.c = [tuple(v * lift for v in x) for x in f.c]


def artdisc(k, name, at, N, m=16, rings=2, **q):
    """A round picture: at(x, y) says where in the hall a point of it lies (-1 to 1 each way, x to the right as one sees it), the cell's corners left out. Bent as `at` is."""
    e = 0.985; P = lambda r, i: (r * math.cos(2 * math.pi * i / m), r * math.sin(2 * math.pi * i / m))
    for j in range(rings):
        for i in range(m):
            X = [P(e * j / rings, i), P(e * (j + 1) / rings, i), P(e * (j + 1) / rings, i + 1), P(e * j / rings, i + 1)][:4 if j else 3]; F = [at(*x) for x in X]; uv = dict(zip([tuple(f) for f in F], [((x + 1) / 2, (y + 1) / 2) for x, y in X])); artpoly(k, name, F, lambda p: uv[tuple(p)], N, **q)


# ---------------------------------------------------------------- what stands in a church
def pew(k, u, v0, v1, f, face=1, col=WOODL):
    """A bench across the nave; one looks the way of `face` (u) from it."""
    b = u - face * 0.24; k.box('lit wood', min(b, b - face * 0.06), max(b, b - face * 0.06), v0, v1, f + 0.12, f + 0.95, col, 'b'); k.box('lit wood', u - 0.2, u + 0.2, v0, v1, f + 0.42, f + 0.47, dim(col, 1.08), 'b')
    for v in (v0, v1 - 0.07): k.box('lit wood', u - 0.34, u + 0.3, v, v + 0.07, f, f + 1.05, dim(col, 0.88), 'b')
def pews(k, u0, u1, v0, v1, f, face=1, step=0.95, col=WOODL):
    n = int((u1 - u0) // step)
    for i in range(n + 1): pew(k, u0 + (u1 - u0) * i / n, v0, v1, f, face, col)
    post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2 + 0.35, (v1 - v0) / 2 + 0.05, f + 1.1)


def chandelier(k, u, v, y, r, up, power=9.0, n=12):
    """A ring of brass with its candles, on a chain."""
    k.lathe('lit paint', u, v, [(0.05, y - 0.5), (0.26, y - 0.3), (0.12, y), (0.2, y + 0.4), (0.03, y + 0.8)], GILT, 8, cap=False); k.bar('lit paint', (u, v, y + 0.8), (u, v, up), 0.04, 0.04, 0x8a7a55)
    for i in range(n):
        a, b = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n; p = (u + r * math.cos(a), v + r * math.sin(a)); q = (u + r * math.cos(b), v + r * math.sin(b)); k.bar('lit paint', (*p, y), (*q, y), 0.07, 0.09, GILT)
        if i % 3 == 0: k.bar('lit paint', (u, v, y + 0.3), (*p, y), 0.04, 0.04, GILT)
        k.lathe('lamp', *p, [(0.05, y + 0.04), (0.055, y + 0.32), (0.015, y + 0.54)], 0xffe6b0, 4, cap=False)
    for a in (0.8, 2.9, 5.0): H.lamps.append((u + r * math.cos(a), v + r * math.sin(a), y + 0.3, power / 3))


def candle(k, u, v, f, h=1.5):
    k.lathe('lit paint', u, v, [(0.2, f), (0.05, f + 0.12), (0.04, f + h - 0.1), (0.12, f + h)], GILT, 7, cap=False); k.lathe('lamp', u, v, [(0.05, f + h), (0.055, f + h + 0.32), (0.01, f + h + 0.5)], 0xffe2a8, 4, cap=False); H.lamps.append((u, v, f + h + 0.4, 0.5))


def altar(k, u, v, f, w=3.2, face=-1, back=None, col=0xf4efe6):
    """A stone table with its cloth on three steps, candles and a cross; back: the height of a tall carved altarpiece behind it."""
    for i in range(3): k.box('lit slabs', u - 1.6 + 0.35 * i, u + 1.6 - 0.35 * i, v - w / 2 - 1.3 + 0.35 * i, v + w / 2 + 1.3 - 0.35 * i, f + 0.16 * i, f + 0.16 * (i + 1), STONE, 'b')
    y = f + 0.48; k.box('lit render', u - 0.5, u + 0.5, v - w / 2, v + w / 2, y, y + 1.0, col, 'b'); k.box('lit paint', u - 0.56, u + 0.56, v - w / 2 - 0.08, v + w / 2 + 0.08, y + 0.94, y + 1.03, CHALK, ''); k.box('lit paint', u + face * 0.51 - 0.01, u + face * 0.51 + 0.01, v - 0.5, v + 0.5, y + 0.25, y + 0.94, RUG, '')
    for s in (-1, 1): candle(k, u, v + s * w * 0.38, y + 1.03, 0.45)
    x = u - face * 0.25; k.box('lit paint', x - 0.05, x + 0.05, v - 0.06, v + 0.06, y + 1.0, y + 2.3, GILT, ''); k.box('lit paint', x - 0.05, x + 0.05, v - 0.4, v + 0.4, y + 1.75, y + 1.87, GILT, ''); post(u, v, 1.65, w / 2 + 1.35, f + 1.6)
    if back:
        x = u - face * 1.5; k.box('lit wood', x - 0.3, x + 0.3, v - w * 0.7, v + w * 0.7, f, f + back * 0.62, WOODD, 'b'); k.box('lit wood', x - 0.28, x + 0.28, v - w * 0.42, v + w * 0.42, f + back * 0.62, f + back * 0.9, WOODD, 'b'); e = x + face * 0.31
        for a, b, y0, y1, c in ((-0.36, 0.36, 0.2, 0.58, 0xd8b7a0), (-0.62, -0.42, 0.22, 0.54, 0xb7bfd8), (0.42, 0.62, 0.22, 0.54, 0xcfc0de), (-0.3, 0.3, 0.65, 0.86, 0xe9d2a2)):
            k.box('lit paint', min(e, e + face * 0.05), max(e, e + face * 0.05), v + w * a, v + w * b, f + back * y0, f + back * y1, c, ''); [k.box('lit paint', min(e, e + face * 0.12), max(e, e + face * 0.12), v + w * z - 0.07, v + w * z + 0.07, f + back * y0 - 0.1, f + back * y1 + 0.1, GILT, '') for z in (a, b)]
        k.lathe('lit paint', x, v, [(0.3, f + back * 0.9), (0.12, f + back * 0.94), (0.2, f + back * 0.97), (0.02, f + back)], GILT, 8, cap=False)


def organ(k, l, s, w, y0, y1, deep=2.2, col=WOODD, towers=5):
    """An organ on its loft: round towers of pipes with flat fields between them, a carved case, gilt at the pipes' mouths."""
    n = towers * 2 - 1; W = w / (towers * 1.15 + (towers - 1) * 0.95); x = s - w / 2; h = y1 - y0
    l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, deep * 0.7, y0, y0 + h * 0.16, col, 'ib'); l.sheet(k, 'lit wood', s - w / 2, s + w / 2, y0, y1 - h * 0.25, dim(col, 0.7), deep * 0.3)
    for i in range(n):
        t = i % 2 == 0; q = W * (1.15 if t else 0.95); c = x + q / 2; mid = 1 - abs(i - (n - 1) / 2) / ((n - 1) / 2 or 1); H_ = h * ((0.72 + 0.24 * mid) if t else (0.52 + 0.16 * mid)); y = y0 + h * 0.16; m = 7 if t else 6
        for j in range(m):
            z = (j - (m - 1) / 2) / (m / 2); o = deep * 0.7 + (0.42 * W * math.sqrt(max(0, 1 - z * z)) if t else -0.25); r = q / m * 0.44; p = l.p(c + z * q * 0.46, o); tip = y + (H_ - h * 0.16) * ((0.86 + 0.14 * (1 - abs(z))) if t else (0.8 + 0.2 * abs(z)))
            k.lathe('lit paint', *p, [(0.05, y), (r, y + 0.5), (r, y + 1.4), (r, tip)], 0xe2e2e6, 6, cap=False); l.block(k, 'lit paint', c + z * q * 0.46 - r * 0.6, c + z * q * 0.46 + r * 0.6, o + r * 0.8, o + r + 0.02, y + 0.55, y + 0.7, GILT, 'i')
        for a in (x, x + q): l.block(k, 'lit wood', a - 0.09, a + 0.09, deep * 0.3, deep * 0.7 + (0.18 if t else 0), y, y0 + H_ + 0.1, col, 'ib')
        l.block(k, 'lit wood', x - 0.05, x + q + 0.05, deep * 0.3, deep * 0.7 + (0.5 * W if t else 0.05), y0 + H_, y0 + H_ + 0.35, col, 'i'); l.block(k, 'lit paint', x - 0.08, x + q + 0.08, deep * 0.3, deep * 0.7 + (0.54 * W if t else 0.08), y0 + H_ + 0.35, y0 + H_ + 0.45, GILT, 'i')
        if t: k.lathe('lit paint', *l.p(c, deep * 0.6), [(0.32, y0 + H_ + 0.45), (0.14, y0 + H_ + 0.8), (0.24, y0 + H_ + 1.1), (0.02, y0 + H_ + 1.5)], GILT, 7, cap=False)
        x += q


def loft(k, a, b, v0, v1, y, face, rail=WOODL, under=WOODL):
    """A gallery's floor from u a to b, with the panelled rail on the side it looks to (face: 1 to b's side)."""
    k.box('lit boards', a, b, v0, v1, y - 0.4, y, under, ''); e = b if face > 0 else a; k.box('lit wood', e - 0.1, e + 0.1, v0, v1, y, y + 1.1, rail, 'b'); n = max(1, round((v1 - v0) / 1.3))
    for i in range(n): p, q = v0 + (v1 - v0) * i / n + 0.12, v0 + (v1 - v0) * (i + 1) / n - 0.12; k.box('lit paint', min(e + face * 0.1, e + face * 0.14), max(e + face * 0.1, e + face * 0.14), p, q, y + 0.2, y + 0.9, 0xe6d3ae, '')
    k.box('lit paint', e - 0.16, e + 0.16, v0, v1, y + 1.1, y + 1.18, GILT, '')


def rug(k, u0, u1, v0, v1, f, col=RUG, edge=GILT):
    """A runner on the floor, a hand's breadth of gilt along its edges."""
    tiles(k, 'lit render', box(u0, v0, u1, v1), f + 0.02, 1.8, col, 1)
    for a, b in ((v0 - 0.12, v0), (v1, v1 + 0.12)): tiles(k, 'lit render', box(u0, a, u1, b), f + 0.02, 4.0, edge, 1)


# ---------------------------------------------------------------- what stands and hangs in a rich room
MAHOG, MAHOGD, VELVET = 0x7c4433, 0x5a3328, 0x861c2a


def free_(r, taken, m=0.15):
    """What is left of a wall: the spans [s0, s1] of a line beside what is on it, [(s, w)]."""
    s = [0.0]
    for q, w in sorted(taken): s += [max(s[-1], q - w / 2 - m), q + w / 2 + m] if q + w / 2 + m > s[-1] else []
    s.append(r.L); return [(a, b) for a, b in zip(s[::2], s[1::2]) if b - a > 0.3]


def gilded(k, l, name, s, y, w, h=None, f=0.34, o=0.06, col=0xffffff):
    """A picture in a broad carved gilt frame (the plaster scrolls of art.py, gilded)."""
    h = art(name, k, l, s, y, w, h, o + 0.02, None, col); G = 0xe2a94a; l.block(k, 'lit paint', s - w / 2 - f, s + w / 2 + f, 0, o, y - f, y + h + f, dim(GILT, 0.8), 'i'); a, b = (s - w / 2, s + w / 2) if l.r else (s + w / 2, s - w / 2); e = f if l.r else -f; P = lambda q, z, t=0.0: l.P(q, o + 0.02 + t, z); y1 = y + h
    for A, B in ((((b + e, y - f), (a - e, y - f)), ((b, y), (a, y))), (((a - e, y1 + f), (b + e, y1 + f)), ((a, y1), (b, y1))), (((a - e, y - f), (a - e, y1 + f)), ((a, y), (a, y1))), (((b + e, y1 + f), (b + e, y - f)), ((b, y1), (b, y)))): artstrip(k, 'stucco', [P(*q) for q in B], [P(*q, 0.09) for q in A], l.N, col=G)
    return h


def crystal(k, u, v, y, r, up, power=8.0, n=8, m=2):
    """A chandelier of cut glass: rings of candles on bent arms, strings of drops up to its crown and down to its bowl."""
    W, S = 0xf4f1ee, 0xdcdfe8; k.bar('lit paint', (u, v, y + r * 1.5), (u, v, up), 0.03, 0.03, 0x8a7a55, 'az'); k.lathe('lit paint', u, v, [(0.03, y - r * 0.55), (r * 0.2, y - r * 0.42), (r * 0.42, y - r * 0.12), (r * 0.16, y), (0.05, y + r * 0.4), (r * 0.13, y + r * 0.7), (0.04, y + r), (r * 0.3, y + r * 1.3), (0.03, y + r * 1.5)], W, 8, cap=False)
    for j in range(m):
        R, Y = r * (1 - 0.45 * j), y + r * 0.62 * j; c = max(5, n - 2 * j); q = lambda i, d: (u + d * math.cos(2 * math.pi * (i + j / 2) / c), v + d * math.sin(2 * math.pi * (i + j / 2) / c))
        for i in range(c):
            p, z = q(i, R), q(i + 1, R); k.bar('lit paint', (*q(i, R * 0.18), Y + 0.02), (*q(i, R * 0.62), Y - r * 0.16), 0.03, 0.03, W, 'az'); k.bar('lit paint', (*q(i, R * 0.62), Y - r * 0.16), (*p, Y + 0.04), 0.03, 0.03, W, 'az'); k.lathe('lamp', *p, [(0.05, Y + 0.06), (0.05, Y + 0.24), (0.012, Y + 0.4)], 0xffe9bc, 4, cap=False)
            k.lathe('lit paint', *p, [(0.012, Y - 0.3), (0.045, Y - 0.16), (0.09, Y), (0.1, Y + 0.05)], S, 4, cap=False)
        k.lathe('clear', u, v, [(R * 0.62, Y - r * 0.3), (R, Y), (R * 0.45, Y + r * 0.22), (r * 0.1, Y + r * 0.6)], 0xfbf8ff, c, cap=False)          # (the strings of drops, as one thin skin)
        for i in range(0, c, max(1, c // 3)): H.lamps.append((*q(i, R), Y + 0.2, power / (3 * m)))


def swag(k, l, s0, s1, y, drop, n=None, col=VELVET, o=0.12, fringe=0xd9ae57):
    """Cloth hung in bows along a wall from the height y, its fringe under it."""
    n = n or max(1, round((s1 - s0) / 0.9)); m = 6
    for i in range(n):
        f = lambda t: drop * (0.45 + 0.55 * math.sin(math.pi * t) ** 0.7); X = lambda t: s0 + (s1 - s0) * (i + t) / n; O = lambda t: o + 0.09 * math.sin(math.pi * t)
        for j in range(m):
            a, b = j / m, (j + 1) / m; c = dim(col, 0.86 + 0.28 * (j % 2)); A, B = [(X(t), O(t), y - f(t)) for t in (a, b)]
            k.face('lit render', [l.P(X(a), o * 0.5, y), l.P(X(b), o * 0.5, y), l.P(*B), l.P(*A)], c, l.N); k.face('lit paint', [l.P(*B), l.P(*A), l.P(A[0], A[1], A[2] - 0.07), l.P(B[0], B[1], B[2] - 0.07)], fringe, l.N)


def drape(k, l, s, w, y0, y1, col=VELVET, o=0.05, tie=None, part=None, fringe=0xd9ae57):
    """A curtain beside an opening, in folds; tie: gathered to one side (-1, 1) some way up."""
    n = max(3, round(w / 0.13)); Z = [0, 0.42, 1] if tie else [0, 1]
    for j in range(len(Z) - 1):
        for i in range(n):
            F = []
            for t, z in ((i, Z[j]), (i + 1, Z[j]), (i + 1, Z[j + 1]), (i, Z[j + 1])):
                x = t / n - 0.5; q = 0.55 if tie and z == 0.42 else 0.8 if tie and z == 0 else 1.0; F.append(l.P(s + w * (x * q + (0 if not tie else tie * (1 - q) / 2)), o + 0.07 * (t % 2), y0 + (y1 - y0) * z))
            k.face('lit render', F, dim(col, 1.1 if i % 2 else 0.82), (l.n[0] + l.d[0] * (0.5 if i % 2 else -0.5), l.n[1] + l.d[1] * (0.5 if i % 2 else -0.5), 0))
    if tie: l.block(k, 'lit paint', s + w * (tie * 0.225 - 0.28), s + w * (tie * 0.225 + 0.28), o, o + 0.1, y0 + (y1 - y0) * 0.42 - 0.05, y0 + (y1 - y0) * 0.42 + 0.03, fringe, 'i')


def settee(k, l, s, w, cloth=0x5f8a7c, wood=0xc89a52, o=0.12, f=None, solid=True):
    """A bench (or a chair, w under a metre) of gilded wood against a wall, its seat and its back covered."""
    f = H.floor if f is None else f; m = max(2, round(w / 0.5)); top = lambda t: 1.02 + 0.16 * math.sin(math.pi * t)
    l.block(k, 'lit wood', s - w / 2, s + w / 2, o, o + 0.58, f + 0.32, f + 0.4, wood, 'i'); l.block(k, 'lit render', s - w / 2 + 0.04, s + w / 2 - 0.04, o + 0.06, o + 0.55, f + 0.4, f + 0.48, cloth, 'ib')
    for i in range(m):
        a, b = i / m, (i + 1) / m; X = lambda t, e=0.0: s - w / 2 + e + (w - 2 * e) * t; k.face('lit wood', [l.P(X(a), o + 0.02, f + 0.4), l.P(X(b), o + 0.02, f + 0.4), l.P(X(b), o, f + top(b)), l.P(X(a), o, f + top(a))], wood, l.N); k.face('lit render', [l.P(X(a, 0.07), o + 0.045, f + 0.5), l.P(X(b, 0.07), o + 0.045, f + 0.5), l.P(X(b, 0.07), o + 0.03, f + top(b) - 0.09), l.P(X(a, 0.07), o + 0.03, f + top(a) - 0.09)], cloth, l.N)
    for q in (s - w / 2, s + w / 2 - 0.06): l.block(k, 'lit wood', q, q + 0.06, o + 0.48, o + 0.56, f, f + 0.68, wood, 'b'); l.block(k, 'lit wood', q, q + 0.06, o, o + 0.56, f + 0.64, f + 0.7, wood, 'i')
    if solid: post(*l.p(s, o + 0.3), w / 2, 0.33, f + 1.1, l.d)


def doorcase(k, l, s, w, h, f=None, col=MAHOG, clock=False, leaf=True, o=0.2):
    """A great carved doorway of dark wood on a wall: its two leaves with their panels, half columns, a beam, a gable over it (a clock in that)."""
    f = H.floor if f is None else f; D = dim(col, 0.72); y = f + h
    if leaf:
        l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, 0.06, f, y, D, 'i')
        for e in (-1, 1):
            for a, b in ((0.06, 0.24), (0.29, 0.62), (0.67, 0.95)): x0, x1 = sorted((s + e * w * 0.05, s + e * w * 0.45)); l.block(k, 'lit wood', x0, x1, 0.06, 0.1, f + h * a, f + h * b, col, 'i')
    for e in (-1, 1): x = s + e * (w / 2 + 0.2); l.block(k, 'lit wood', x - 0.22, x + 0.22, 0, o, f, f + 0.55, D, 'i'); k.lathe('lit wood', *l.p(x, o * 0.6), [(0.17, f + 0.55), (0.13, f + 0.7), (0.12, y - 0.3), (0.19, y - 0.12), (0.19, y)], col, 8, cap=False)
    l.block(k, 'lit wood', s - w / 2 - 0.5, s + w / 2 + 0.5, 0, o + 0.12, y, y + 0.34, col, 'i'); l.block(k, 'lit wood', s - w / 2 - 0.62, s + w / 2 + 0.62, 0, o + 0.26, y + 0.34, y + 0.46, D, 'i'); g = 0.26 * (w + 1.2); W = w / 2 + 0.62; Z = o + 0.1
    k.face('lit wood', [l.P(s - W, Z, y + 0.46), l.P(s + W, Z, y + 0.46), l.P(s, Z, y + 0.46 + g)], col, l.N)
    for e in (-1, 1): k.face('lit wood', [l.P(s + e * W, 0, y + 0.46), l.P(s + e * W, Z + 0.16, y + 0.46), l.P(s, Z + 0.16, y + 0.46 + g), l.P(s, 0, y + 0.46 + g)], D, (l.d[0] * e, l.d[1] * e, 1.5)); k.face('lit wood', [l.P(s + e * W, Z + 0.16, y + 0.46), l.P(s, Z + 0.16, y + 0.46 + g), l.P(s, Z + 0.16, y + 0.32 + g), l.P(s + e * (W - 0.5), Z + 0.16, y + 0.46)], dim(col, 1.15), l.N)
    if clock:
        cy = y + 0.46 + g * 0.42; at = lambda r, i, z: l.P(s + r * math.cos(i * 0.5236), Z + z, cy + r * math.sin(i * 0.5236))
        for r, c, z in ((0.34, GILT, 0.02), (0.29, 0xf2e8d2, 0.03)): [k.face('lit paint', [l.P(s, Z + z, cy), at(r, i, z), at(r, i + 1, z)], c, l.N) for i in range(12)]
        for a, b in ((0.9, 0.2), (2.3, 0.26)): k.bar('lit paint', l.P(s, Z + 0.05, cy), l.P(s + b * math.cos(a), Z + 0.05, cy + b * math.sin(a)), 0.03, 0.02, 0x3a2a24)


def cartouche(k, l, s, y, w, i=0, h=None):
    """A family's memorial on a pillar: a board with a cut, curling outline, dark and gilt, its arms in the middle and a tablet under them."""
    h = h or w * 1.55; n = 20; at = lambda r, o: [(s + w / 2 * r * math.cos(t) * (1 + 0.1 * math.cos(4 * t + i)), y + h / 2 + h / 2 * r * math.sin(t) * (1 + 0.07 * math.cos(5 * t + 1.3 * i)), o) for t in [2 * math.pi * j / n for j in range(n)]]; R = [at(1.0, 0.04), at(0.95, 0.13), at(0.84, 0.17), at(0.74, 0.13)]; P = lambda q: l.P(q[0], q[2], q[1])
    for j in range(n):
        e = (j + 1) % n; a = 2 * math.pi * (j + 0.5) / n; N = lambda q: (l.d[0] * math.cos(a) * q + l.n[0], l.d[1] * math.cos(a) * q + l.n[1], math.sin(a) * q); [k.face('lit paint', [P(A[j]), P(A[e]), P(B[e]), P(B[j])], c, N(q)) for A, B, c, q in ((R[0], R[1], 0x6a4a34, 1), (R[1], R[2], 0xd9ae57, 0.5), (R[2], R[3], 0xa87c3c, -0.5))]; k.face('lit wood', [l.P(s, 0.14, y + h / 2), P(R[3][j]), P(R[3][e])], 0x5a4030, l.N)
    art(f'shield{i % 6}', k, l, s, y + h * 0.42, w * 0.5, None, 0.25); l.block(k, 'lit paint', s - w * 0.27, s + w * 0.27, 0.2, 0.26, y + h * 0.17, y + h * 0.36, 0x2f2826, 'i'); [l.sheet(k, 'lit paint', s - w * 0.2, s + w * 0.2, y + h * q, y + h * q + 0.03, 0xd9b45a, 0.27) for q in (0.21, 0.26, 0.31)]


def showcase(k, u, v, w, d, f, h=2.2, way=(1, 0), wood=MAHOG, solid=True, inside=0x8f2f3a, things=3):
    """A lit glass case with silver in it: w wide along `way`, d deep."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); y = f + 0.85; l.block(k, 'lit wood', 0, w, -d / 2, d / 2, f, y, wood, 'b'); l.block(k, 'lit wood', -0.05, w + 0.05, -d / 2 - 0.05, d / 2 + 0.05, f + h, f + h + 0.16, wood, ''); l.block(k, 'lit render', 0.04, w - 0.04, -d / 2 + 0.04, d / 2 - 0.04, y, y + 0.02, inside, 'b'); l.block(k, 'lamp', 0.08, w - 0.08, -0.05, 0.05, f + h - 0.05, f + h, 0xfff2da, 't', lit=True); H.lamps.append((u, v, f + h - 0.2, 1.4))
    for a in (0, w - 0.05):
        for b in (-d / 2, d / 2 - 0.05): l.block(k, 'lit wood', a, a + 0.05, b, b + 0.05, y, f + h, wood, 'tb')
    l.block(kit('in'), 'clear', 0.02, w - 0.02, -d / 2 + 0.01, d / 2 - 0.01, y, f + h, 0xdce6ee, 'bt'); m = 0.6 * (f + h - y)
    for i in range(things): q = l.p(w * (i + 0.5) / things, 0.04 * (-1) ** i); z = m * (0.75 + 0.35 * ((i * 7 + round(u)) % 3) / 2); k.lathe('lit paint', *q, [(0.1, y + 0.02), (0.03, y + 0.1), (0.05, y + z * 0.4), (0.12, y + z * 0.62), (0.1, y + z * 0.8), (0.02, y + z)], 0xf0f0f4 if i % 2 else 0xe8c06a, 7, cap=False)
    if solid: post(u, v, w / 2, d / 2, f + h, way)


# ---------------------------------------------------------------- doors
def way(name, a, w, deep, far=2.4, head=4.0, spring=None, rise=0.0, col=CREAM, part='lit render', g=None, floor=None, leaf=None, tone=0xe6b98a, out=1.4, seen=None):
    """A door through a thick wall: at the point `a` (u, v) of the outline, w wide; `deep` metres of wall to its outer face, then `far` of a ramp down to the ground. The passage's floor,
    sides and arch, the outer face beside it for a car, the map's own wall taken away there, and the lit sheet that stands for the hall from afar. seen: how much of that depth is drawn here (the front's own portal draws the rest)."""
    l = front(*a); s = l.at(*a); k = kit('in'); y = H.floor if floor is None else floor
    if g is None: g = min(land(*l.p(s + q, deep + far)) for q in (-w / 2, 0, w / 2))
    D = door(name, a, w, far, y + head, line=l, g=g); D['deep'] = deep; s = D['s']; print(f'way {name}: ground {g:.2f}, floor {y:.2f}, {100 * (y - g) / far:.0f} %')
    X = Line(l.p(0, deep), l.p(l.L, deep), l.n); p = [l.p(s - w / 2 - 0.05, -0.05), l.p(s + w / 2 + 0.05, -0.05), l.p(s + w / 2 + 0.05, deep), l.p(s - w / 2 - 0.05, deep)]
    with level(y, y + head): hall(p, None, ceil=None)
    P = pts(s, w, y, y + (spring if spring else head), rise); e = deep if seen is None else seen; reveal(k, l, P, 0.0, e, part, col); q = [l.p(s - w / 2, 0), l.p(s + w / 2, 0), l.p(s + w / 2, deep), l.p(s - w / 2, deep)]; tiles(k, 'lit slabs', Polygon(q), y, 1.2, STONE, 1)
    for e in (-1, 1): wall(l.p(s + e * w / 2, 0), l.p(s + e * w / 2, deep), (l.d[0] * -e, l.d[1] * -e), y + head); wall(X.p(s + e * w / 2), X.p(s + e * (w / 2 + out)), l.n, y + head)
    f = [X.P(s - w / 2, 0, y), X.P(s + w / 2, 0, y), X.P(s + w / 2, far, g - 0.02), X.P(s - w / 2, far, g - 0.02)]; kit('shell').face('stone', f, STONED, (0, 0, 1)) if y - g > 0.04 else None
    for e in (-1, 1): kit('shell').face('stone', [X.P(s + e * w / 2, 0, y), X.P(s + e * w / 2, far, g - 0.02), X.P(s + e * w / 2, far, g - 0.4), X.P(s + e * w / 2, 0, g - 0.4)], dim(STONED, 0.9), (l.d[0] * e, l.d[1] * e, 0)) if y - g > 0.04 else None
    hole = Polygon(P); far_ = kit('far')                                      # (from afar the hall is this: a warm dusk in the doorway)
    for t in convexes(hole): k_ = [l.P(a_, 0.05, y_) for a_, y_ in t]; [far_.face('lit render', [k_[0], k_[n], k_[n + 1]] + ([k_[n + 2]] if n + 2 < len(k_) else []), lambda u, v, z: mixed(dim(tone, 0.55), tone, min(1, (z - y) / head)), l.N) for n in range(1, len(k_) - 1, 2)]
    WAYS.append(Polygon([l.p(s - w / 2 - 0.8, -0.5), l.p(s + w / 2 + 0.8, -0.5), l.p(s + w / 2 + 0.8, deep + far * 0.5), l.p(s - w / 2 - 0.8, deep + far * 0.5)]))
    return hole


_plan = halls.plan
def plan_(zones, free):
    for d in H.doors: d['line'] = d['line'].shifted(d.get('deep', 0.0))       # (a ramp begins at the wall's outer face, the opening in the hall's own walls is at the inner one)
    _plan(zones, free)
halls.plan = plan_


def done(zones=None, power=1.3, grow=0.8):
    """The end of a recipe: the map's walls are taken away inside the outline (and in the doorways), no further: past that they stand as they did. And the map's ground is lowered there wherever it stands over the floor (the market halls had up to 0.7 m of the square in them)."""
    H.dig = H.dig or [(H.poly.buffer(1.5 if H.name.startswith('tirgus') else 0.7, join_style=2), H.floor - 0.25)]
    H.hide = H.hide or H.poly.buffer(0.3, join_style=2); finish(H.floor, zones, True, power, unary_union([H.poly.buffer(grow, join_style=2), *WAYS]))


# ---------------------------------------------------------------- whole rooms
def lunette(k, a, b, out, spring, rise, h, top, col=CHALK, part='lit render', n=8):
    """The wall over a vault's open end, where another kind of vault begins: from a to b, over the pointed arch the vault ends in, seen from either side."""
    l = line(a, b, out); m = l.L / 2; P = [(m + m * t, spring + arc_(abs(t), rise, h)) for t in [-1 + 2 * i / n for i in range(n + 1)]]; R = Polygon([*P, (l.L, top), (0, top)]); plate(k, l, R, part, col); plate(k, Line(l.p(0, -0.05), l.p(l.L, -0.05), (-out[0], -out[1])), R, part, col)


@web_
def swept(k, poly, spring, rise, col=CHALK, part='lit render', size=1.3, reach=None, edge=None):
    """A vault over a room of any shape: it rises from every wall as a barrel does, highest where the walls are farthest. edge: the walls it rises from, where some of them stand on arches."""
    edge = edge or poly.exterior if not poly.interiors else unary_union([poly.exterior, *poly.interiors]); reach = reach or max(edge.distance(Point(u, v)) for u in np.arange(poly.bounds[0], poly.bounds[2], 0.7) for v in np.arange(poly.bounds[1], poly.bounds[3], 0.7) if poly.contains(Point(u, v)))
    tiles(k, part, poly, lambda u, v: spring + rise * math.sqrt(max(0.0, 1 - (1 - min(1.0, edge.distance(Point(u, v)) / reach)) ** 2)), size, col, -1)


def between(k, l, big, small, part, col, n=4):
    """The wall that shows over a vault's arch where the next bay's is higher (big, small: from, to along l, spring, rise, the half width it is drawn for)."""
    m = len(k.f); A = [Polygon([((a + b) / 2 + (b - a) / 2 * i / n, y + arc_(abs(i) / n, r, h)) for i in range(-n, n + 1)]) for a, b, y, r, h in (big, small)]; plate(k, l, A[0].difference(A[1]), part, col); WEBS.extend(k.f[m:])


@web_
def fan(k, ring_, mid, spring, rise, col=CHALK, rib=BRICK, w=0.3, n=5, boss=True):
    """The vault over a polygon's end: a rib from each corner up to one boss (mid: u, v), a web over each side."""
    y = lambda t: spring + arc_(t, rise, 4.0); P = lambda p, t: (mid[0] + (p[0] - mid[0]) * t, mid[1] + (p[1] - mid[1]) * t, y(t))
    for a, b in zip(ring_, ring_[1:]):
        for i in range(n):
            t0, t1 = i / n, (i + 1) / n; F = [P(a, t0), P(a, t1), P(b, t1), P(b, t0)] if i else [P(a, 0), P(a, t1), P(b, t1)]; k.face('lit render', F, col, (mid[0] - (a[0] + b[0]) / 2, mid[1] - (a[1] + b[1]) / 2, -4 / (0.3 + t0)))
    for a in ring_:
        for i in range(n): p, q = P(a, i / n), P(a, (i + 1) / n); k.bar('lit render', (*p[:2], p[2] - 0.08), (*q[:2], q[2] - 0.08), w, w, rib)
    if boss: k.lathe('lit paint', *mid, [(0.02, spring + rise - 0.5), (0.45, spring + rise - 0.4), (0.45, spring + rise)], GILT, 8, cap=False)


def cells(size, cols):
    """A floor of large stones in two or three shades, laid as a chequer."""
    return lambda i, j: dim(cols[(i + j) % len(cols)], 0.95 + 0.1 * rnd.random())


def epitaph(k, l, s, y, w, h, pal=0):
    """A carved memorial of painted wood on a wall: its picture, two little columns, a gable, gilt on the edges."""
    c = (0xc7b6d6, 0xb9cbe0, 0xe2c6b4)[pal % 3]; l.block(k, 'lit wood', s - w / 2, s + w / 2, 0, 0.16, y, y + h * 0.75, WOODD, 'i'); l.block(k, 'lit paint', s - w * 0.32, s + w * 0.32, 0.16, 0.2, y + h * 0.1, y + h * 0.65, c, 'i')
    for e in (-0.42, 0.42): l.block(k, 'lit paint', s + w * e - 0.06, s + w * e + 0.06, 0.16, 0.28, y + 0.05, y + h * 0.7, GILT, 'i')
    l.block(k, 'lit paint', s - w * 0.56, s + w * 0.56, 0, 0.32, y + h * 0.72, y + h * 0.77, GILT, 'i'); l.block(k, 'lit wood', s - w * 0.3, s + w * 0.3, 0, 0.16, y + h * 0.77, y + h * 0.93, WOODD, 'i'); l.block(k, 'lit paint', s - w * 0.12, s + w * 0.12, 0, 0.2, y + h * 0.93, y + h, GILT, 'i'); l.block(k, 'lit wood', s - w * 0.36, s + w * 0.36, 0, 0.2, y - h * 0.08, y, WOODD, 'i')


def walls_(k, wins, y1, part='lit render', col=CHALK, size=2.0, base=None, deep=0.7, holes=(), pal=0, y0=None, case=None, look=None):
    """The outline's own walls from inside, with windows (u, v, w, y0, y1[, more of `window`'s figures]) and the doorways' holes [((u, v), hole)]; base: (height, part, colour) of a dado; look(line): (part, colour) of a wall of its own."""
    cut = {}
    for a, h in holes: l = front(*a); cut.setdefault(id(l), []).append(h)
    for i, (u, v, w, a, b, *more) in enumerate(wins):
        l = front(u, v); K_ = dict(more[0]) if more else {}; K_.setdefault('pal', pal + i); K_.setdefault('deep', deep); r = Line(l.b, l.a, (-l.n[0], -l.n[1])); cut.setdefault(id(l), []).append(('in', window(k, r, r.at(u, v), w, a, b, **{'case': case, **K_})))
    from shapely.affinity import affine_transform
    for l in H.G:
        r = Line(l.b, l.a, (-l.n[0], -l.n[1])); f = H.floor if y0 is None else y0; W = box(0, f, l.L, y1(l) if callable(y1) else y1)
        for h in cut.get(id(l), []): W = W.difference(h[1] if isinstance(h, tuple) else affine_transform(h, [-1, 0, 0, 1, l.L, 0]))
        if base: b = box(-1, f - 1, l.L + 1, f + base[0]); plate(k, r, W.intersection(b), base[1], base[2], size); W = W.difference(b)
        plate(k, r, W, part, col, size)


def over(k, l, half, spring, rise, h, top, col=CHALK, part='lit render', n=8, deep=1.5):
    """The wall over a lower bay's vault, where a higher one stands beside it: from that vault's edge (half wide, `rise` high over spring, h as in `arc_`) up to top."""
    m = l.L / 2; P = [(m + half * t, spring + arc_(abs(t), rise, h) - 0.15) for t in [-1 + 2 * i / n for i in range(n + 1)]]; plate(k, l, Polygon([*P, (l.L, spring), (l.L, top), (0, top), (0, spring)]).buffer(0), part, col, 3.0); reveal(k, l, P, 0, -deep, part, col)
