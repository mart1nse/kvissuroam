"""Shapes that several of Helsinki's landmarks share beside hel.py's: vaults, arches in rings, blocks that draw in, rows of ribs."""
import math

from hel import dim


def vault(t, part, a, b, prof, col, sharp=0.75, ends='', endpart=None, endcol=None, foot=None, long=9.0):
    """A roof or a hall of one section from a to b ((u, v) in t's frame): prof [(o, y)...], o metres to the left of the way from a to b, from one side's eave over to
    the other's. Smooth where it bends gently (`sharp`: the cosine under which an edge stays one). ends: 'a', 'b' closed with endpart in endcol, down to `foot`."""
    L = math.hypot(b[0] - a[0], b[1] - a[1]); d = ((b[0] - a[0]) / L, (b[1] - a[1]) / L); n = (d[1], -d[0]); P = lambda s, o, y: (*t.P(a[0] + d[0] * s + n[0] * o, a[1] + d[1] * s + n[1] * o), y)
    N = []
    for (o0, y0), (o1, y1) in zip(prof, prof[1:]): l = math.hypot(o1 - o0, y1 - y0) or 1; N.append(((y0 - y1) / l, (o1 - o0) / l))
    if sum(q[1] * math.hypot(o1[0] - o0[0], 0) for q, o0, o1 in zip(N, prof, prof[1:])) < 0: N = [(-x, -y) for x, y in N]
    def at(i, j):                                                             # (segment i's normal at its end j: shared with the next where the bend is gentle)
        k = i - 1 if j == 0 else i + 1
        if 0 <= k < len(N) and N[i][0] * N[k][0] + N[i][1] * N[k][1] > sharp: x, y = N[i][0] + N[k][0], N[i][1] + N[k][1]; l = math.hypot(x, y); return x / l, y / l
        return N[i]
    from parts import soft
    m = max(1, round(L / long)); D = lambda q: t.D((n[0] * q[0], n[1] * q[0], q[1]))
    for i, ((o0, y0), (o1, y1)) in enumerate(zip(prof, prof[1:])):
        n0, n1 = D(at(i, 0)), D(at(i, 1)); c = col[i] if isinstance(col, (list, tuple)) else col; p = part[i] if isinstance(part, (list, tuple)) else part
        if c is None: continue
        for e in range(m):
            s0, s1 = L * e / m, L * (e + 1) / m; t.k._smooth(p, [P(s0, o0, y0), P(s1, o0, y0), P(s1, o1, y1), P(s0, o1, y1)], [n0, n0, n1, n1], [soft(c)] * 4)
    lo = min(y for _, y in prof) if foot is None else foot
    for e in ends:
        s, g = (0, -1) if e == 'a' else (L, 1); ec = endcol if endcol is not None else dim(col if isinstance(col, int) else col[0], 0.95)
        for (o0, y0), (o1, y1) in zip(prof, prof[1:]):
            q = [P(s, o0, lo), P(s, o1, lo), P(s, o1, y1), P(s, o0, y0)]; q = [x for i, x in enumerate(q) if i < 2 or x[2] > lo + 1e-3]
            if len(q) > 2: t.k.face(endpart or (part if isinstance(part, str) else part[0]), q, ec, t.D((d[0] * g, d[1] * g, 0)))


def curve(m, w, y0, spring, top, n=14, kind=2.0):
    """An arch's line in (s, y): up from (m - w, y0) to its spring, over at `top`, down again. kind 2: round (or an ellipse), more: squarer shoulders."""
    A = []
    for i in range(n + 1):
        a = math.pi * i / n; c, s = math.cos(a), math.sin(a); r = (abs(c) ** kind + abs(s) ** kind) ** (-1 / kind); A.append((m - w * c * r, spring + (top - spring) * s * r))
    return [(m - w, y0), *A, (m + w, y0)]


def ring(F, part, A, B, o, col, stones=0, seed=0):
    """The face between two such lines (as many points each), o metres out on front F; stones: every so many steps another shade (a sunburst of cut stones)."""
    N = F.dirs()[0]
    for i, (p, q, r, s) in enumerate(zip(A, A[1:], B, B[1:])):
        c = dim(col, 0.95 + 0.1 * (((i // stones) * 7 + seed) % 5) / 4) if stones else col
        F.quad(part, [(p[0], o, p[1]), (q[0], o, q[1]), (s[0], o, s[1]), (r[0], o, r[1])], c, N)


def reveal(F, part, A, o0, o1, col, inward=True):
    """The depth along such a line, from o0 out to o1; inward: it looks to the opening's middle, else away from it (a rim's outside)."""
    mx = sum(p[0] for p in A) / len(A); my = min(p[1] for p in A) + (max(p[1] for p in A) - min(p[1] for p in A)) * 0.45; g = 1 if inward else -1
    for p, q in zip(A, A[1:]):
        dx, dy = q[0] - p[0], q[1] - p[1]; nx, ny = -dy, dx; cx, cy = mx - (p[0] + q[0]) / 2, my - (p[1] + q[1]) / 2
        if (nx * cx + ny * cy) * g < 0: nx, ny = -nx, -ny
        F.quad(part, [(p[0], o0, p[1]), (q[0], o0, q[1]), (q[0], o1, q[1]), (p[0], o1, p[1])], col, (nx * F.d[0], nx * F.d[1], ny))


def block(t, part, u, v, w0, d0, w1, d1, y0, y1, col, top=True, cut=0.0, topcol=None, rows=None):
    """A block standing at (u, v), w0 by d0 at its foot and w1 by d1 at its top; cut: its corners taken off by so much; rows: levels it is divided at (for its shade)."""
    def at(f):
        w, d, c = (w0 + (w1 - w0) * f) / 2, (d0 + (d1 - d0) * f) / 2, cut
        return [(-w, -d), (w, -d), (w, d), (-w, d)] if not c else [(-w + c, -d), (w - c, -d), (w, -d + c), (w, d - c), (w - c, d), (-w + c, d), (-w, d - c), (-w, -d + c)]
    Y = [y0, *[y for y in (rows or []) if y0 + 0.05 < y < y1 - 0.05], y1]
    for a, b in zip(Y, Y[1:]):
        P, Q = at((a - y0) / (y1 - y0)), at((b - y0) / (y1 - y0))
        for i in range(len(P)):
            j = (i + 1) % len(P); e = (P[j][0] - P[i][0], P[j][1] - P[i][1]); h = math.hypot(*e); lean = ((P[i][0] - Q[i][0]) * e[1] / h - (P[i][1] - Q[i][1]) * e[0] / h) / (b - a)
            t.face(part, [(u + P[i][0], v + P[i][1], a), (u + P[j][0], v + P[j][1], a), (u + Q[j][0], v + Q[j][1], b), (u + Q[i][0], v + Q[i][1], b)], col, (e[1], -e[0], h * lean))
    if top:
        Q = at(1.0)
        for i in range(1, len(Q) - 1): t.face(part, [(u + Q[0][0], v + Q[0][1], y1), (u + Q[i][0], v + Q[i][1], y1), (u + Q[i + 1][0], v + Q[i + 1][1], y1)], col if topcol is None else topcol, (0, 0, 1))


def ribs(F, s0, s1, y0, y1, n, col, p=0.22, w=0.55, part='ashlar', cap=0.0):
    """Upright ribs side by side on a front, w of each bay wide."""
    b = (s1 - s0) / n
    for i in range(n):
        m = s0 + b * (i + 0.5); F.box(part, m - b * w / 2, m + b * w / 2, 0, p, y0, y1, dim(col, 1.03), 'b')
        if cap: F.box('stone', m - b * w / 2 - 0.05, m + b * w / 2 + 0.05, 0, p + 0.08, y1, y1 + cap, dim(col, 1.08), '')


def skin(t, part, G, col, out, closed=False):
    """A curved surface over a net of points G[i][j] = (u, v, y), its corners' normals shared so it reads round: col a colour or a function of (i, j) that may say
    None for a hole; `out`: a function of (i, j) or a direction that says which side is seen; closed: the last row joins the first."""
    from parts import soft
    n, m = len(G), len(G[0]); sub = lambda a, b: (a[0] - b[0], a[1] - b[1], a[2] - b[2]); cr = lambda a, b: (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
    def nor(i, j):
        a = G[(i + 1) % n if closed else min(n - 1, i + 1)][j]; b = G[(i - 1) % n if closed else max(0, i - 1)][j]; x = cr(sub(a, b), sub(G[i][min(m - 1, j + 1)], G[i][max(0, j - 1)])); l = math.sqrt(sum(q * q for q in x))
        if l < 1e-6: x = out(min(i, n - 2), min(j, m - 2)) if callable(out) else out; l = math.sqrt(sum(q * q for q in x)) or 1          # (a dome's very top)
        return tuple(q / l for q in x)
    N = [[nor(i, j) for j in range(m)] for i in range(n)]; P = lambda p: (*t.P(p[0], p[1]), p[2])
    for i in range(n if closed else n - 1):
        e = (i + 1) % n
        for j in range(m - 1):
            c = col(i, j) if callable(col) else col
            if c is None: continue
            o = out(i, j) if callable(out) else out; q = [N[i][j], N[e][j], N[e][j + 1], N[i][j + 1]]; q = [x if sum(a * b for a, b in zip(x, o)) >= 0 else tuple(-a for a in x) for x in q]
            p = [G[i][j], G[e][j], G[e][j + 1], G[i][j + 1]]; k = [w for w in range(4) if math.dist(p[w], p[w - 1]) > 1e-4]
            if len(k) > 2: t.k._smooth(part, [P(p[w]) for w in k], [t.D(q[w]) for w in k], [soft(c)] * len(k))


def flat(t, P, y, col, part='plaster', cell=8.0, h=None, to=lambda a, b: (a, b)):
    """A flat roof over an outline of any shape (or a sloping one: h a function of the outline's own two figures) in squares, or its shade is drawn over all of it;
    `to` takes the outline's figures to t's frame."""
    from shapely.geometry import Polygon, box
    from shapely.ops import triangulate
    A = Polygon(P).buffer(0); a0, b0, a1, b1 = A.bounds; n, m = max(1, round((a1 - a0) / cell)), max(1, round((b1 - b0) / cell)); h = h or (lambda a, b: y)
    for i in range(n):
        for j in range(m):
            g = A.intersection(box(a0 + (a1 - a0) * i / n, b0 + (b1 - b0) * j / m, a0 + (a1 - a0) * (i + 1) / n, b0 + (b1 - b0) * (j + 1) / m))
            for q in getattr(g, 'geoms', [g]):
                if q.geom_type != 'Polygon' or q.area < 0.05: continue
                c = dim(col, 0.975 + 0.04 * ((i * 7 + j * 5) % 5) / 4); pts = list(q.exterior.coords)[:-1]
                if len(pts) == 4 and q.convex_hull.area - q.area < 0.01: t.face(part, [(*to(*p), h(*p)) for p in pts], c, (0, 0, 1))
                else: [t.face(part, [(*to(*p), h(*p)) for p in list(r.exterior.coords)[:-1]], c, (0, 0, 1)) for r in triangulate(q) if q.contains(r.representative_point())]


def inset(P, d):
    """An outline drawn in by d[i] metres along its edge i (from corner i to the next), the corners where the moved edges meet; the house lies to the left of its way."""
    n = len(P); E = []
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; l = math.hypot(b[0] - a[0], b[1] - a[1]); e = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); E.append(((a[0] + e[1] * d[i], a[1] - e[0] * d[i]), e))
    out = []
    for i in range(n):
        (p, e), (q, g) = E[i - 1], E[i]; c = e[0] * g[1] - e[1] * g[0]
        s = ((q[0] - p[0]) * g[1] - (q[1] - p[1]) * g[0]) / c if abs(c) > 1e-6 else 0; out.append((p[0] + e[0] * s, p[1] + e[1] * s) if abs(c) > 1e-6 else q)
    return out
