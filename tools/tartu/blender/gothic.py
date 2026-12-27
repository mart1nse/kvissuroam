"""Brick Gothic for Tartu's two old churches (toomkirik.py, jaani.py): the edge of an opening as a line of points, a band laid between two such lines, windows whose brick
steps back in orders, ledges of glazed tile."""
import math

from tartu import dim
import fronts
from shapes import reveal

MUL, GLASS, GLAZE = 0xa9a79f, 0x5d6f80, 0x4d7d66


def line(w, y0, y1, rise, kind='point', step=0.62):
    """An opening's edge from its foot up over its head and down: [(ds, y)...], as many points whatever its width."""
    n = max(1, round((y1 - rise - y0) / step)); sp = y1 - rise
    return [(-w / 2, y0 + (sp - y0) * i / n) for i in range(n)] + [(a, sp + b) for a, b in fronts.arc(w, rise, kind)] + [(w / 2, sp - (sp - y0) * i / n) for i in range(1, n + 1)]


def bow(w, h, n):
    """A pointed arch's edge from its left spring to its right, n points a side and the crown."""
    a = w / 2; r = (a * a + h * h) / (2 * a); t = math.asin(min(1, h / r)); L = [(-a + r - r * math.cos(t * i / n), r * math.sin(t * i / n)) for i in range(n + 1)]; return L + [(-x, y) for x, y in L[-2::-1]]


def band(F, part, A, C, o, col, only=None):
    for i, (a, b, c, d) in enumerate(zip(A, A[1:], C, C[1:])):
        if only is None or only(i): F.quad(part, [(a[0], o, a[1]), (b[0], o, b[1]), (d[0], o, d[1]), (c[0], o, c[1])], col, F.dirs()[0])


def ledge(F, s0, s1, y, out=0.22, h=0.42, col=GLAZE, under=None):
    """A ledge of glazed tiles sloping off a wall, a course of brick under it."""
    N = F.dirs()[0]; F.quad('pantiles', [(s0, out, y), (s1, out, y), (s1, 0, y + h), (s0, 0, y + h)], col, (F.n[0], F.n[1], 0.8)); F.box('brick' if under is None else 'plaster', s0, s1, 0, out - 0.04, y - 0.2, y, under or F.col, 't')
    F.quad('pantiles', [(s0, out, y - 0.07), (s1, out, y - 0.07), (s1, out, y), (s0, out, y)], dim(col, 0.8), N)
    for s, g in ((s0, -1), (s1, 1)): F.quad('brick', [(s, 0, y), (s, out, y), (s, 0, y + h)], F.col, (F.d[0] * g, F.d[1] * g, 0))


def opening(F, s, w, y0, y1, rise, kind='point', orders=2, order=0.24, deep=0.2, lights=3, col=None, tone=GLASS, sill=GLAZE, fill='glass', bars=0.75, step=1.6, n=3, pale=None):
    """A tall window under a pointed ('point') or round head: `orders` steps of brick going in, leaded panes between bars of stone, a sill of glazed tiles. w, y0 and y1 are the
    glass's own; pale: the innermost step plastered."""
    col = col or F.col; hw = lambda i: w + 2 * order * (orders - i); r = lambda i: rise + order * (orders - i) * (1.0 if kind == 'round' else 1.15); top = lambda i: (y1 - rise) + r(i); N = F.dirs()[0]
    edge = lambda i: [(s - hw(i) / 2, y0)] + [(s - hw(i) / 2, y0 + (y1 - rise - y0) * j / m) for j in range(1, m)] + [(s + a, y1 - rise + b) for a, b in (bow(hw(i), r(i), n) if kind == 'point' else fronts.arc(hw(i), r(i), kind))] + [(s + hw(i) / 2, y0 + (y1 - rise - y0) * j / m) for j in range(m - 1, 0, -1)] + [(s + hw(i) / 2, y0)]
    m = max(1, round((y1 - rise - y0) / step)); A = [edge(i) for i in range(orders + 1)]; o_ = lambda i: -deep * (i + 1)
    F.o.append(dict(s0=s - hw(0) / 2, s1=s + hw(0) / 2, s=s, w=hw(0), y0=y0, y1=top(0), sp=y1 - rise, arc=A[0][m:-m], depth=deep))
    for i in range(orders + 1):
        c = pale if pale and i == orders else dim(col, 0.98 - 0.02 * i); part = 'plaster' if pale and i == orders else 'brick'
        reveal(F, part, A[i], o_(i), o_(i) + deep, c)
        if i < orders: band(F, 'brick', A[i], A[i + 1], o_(i), dim(col, 1.04 if i % 2 else 1.0))
    if fill is None: return A[-1]                                                       # (an open way: what is behind it another recipe draws, jaanihall.py)
    d = o_(orders); G = A[-1]; H = G[m:-m]; sp = y1 - rise; a, b = s - w / 2, s + w / 2
    if fill == 'louvres':
        F.quad('wood', [(a, d, y0), (b, d, y0), (b, d, sp), (a, d, sp)], 0x3a3432, N)
        for (p, yp), (q, yq) in zip(H, H[1:]): F.quad('wood', [(p, d, sp), (q, d, sp), (q, d, yq), (p, d, yp)], 0x3a3432, N)
    else:
        F.quad(fill, [(a, d, y0), (b, d, y0), (b, d, sp), (a, d, sp)], tone, N)
        for (p, yp), (q, yq) in zip(H, H[1:]):
            if q - p > 0.01: F.quad(fill, [(p, d, sp), (q, d, sp), (q, d, yq), (p, d, yp)], tone, N)
    at = lambda x: next((yp + (yq - yp) * (x - p) / (q - p) for (p, yp), (q, yq) in zip(H, H[1:]) if p <= x <= q and q > p), sp)
    if fill == 'glass':
        for i in range(1, lights): x = a + w * i / lights; F.box('plaster', x - 0.05, x + 0.05, d, d + 0.09, y0, at(x), MUL, 'tb')
        k = F.k; F.k = F.kf or k; c = max(1, round((sp - y0) / bars))
        for i in range(1, c + 1): y = y0 + (sp - y0) * i / c; F.box('plaster', a, b, d, d + 0.05, y - 0.022, y + 0.022, MUL, 'lr')
        L = w / lights
        for i in range(lights):                                              # (each light ends in a small point of its own)
            P = [(a + L * (i + 0.5) + x, sp - 0.1 + yy) for x, yy in bow(L - 0.02, min(L * 0.8, rise * 0.45), 3)]
            for (p, yp), (q, yq) in zip(P, P[1:]): F.quad('plaster', [(p, d + 0.07, yp), (q, d + 0.07, yq), (q, d + 0.07, yq + 0.075), (p, d + 0.07, yp + 0.075)], MUL, N)
        F.k = k
    if sill is not None: h = min(0.5, 0.14 * w + 0.2); F.quad('pantiles', [(s - hw(0) / 2, 0.08, y0 - 0.08), (s + hw(0) / 2, 0.08, y0 - 0.08), (b, d, y0 + h), (a, d, y0 + h)], sill, (F.n[0], F.n[1], 1.0)); F.quad('pantiles', [(s - hw(0) / 2, 0.08, y0 - 0.2), (s + hw(0) / 2, 0.08, y0 - 0.2), (s + hw(0) / 2, 0.08, y0 - 0.08), (s - hw(0) / 2, 0.08, y0 - 0.08)], dim(sill, 0.8), N)
    return A


def blind(F, s, w, y0, y1, rise, d=0.14, col=0xd8d0c1, kind='point', part='plaster'):
    """A blind arch with its back plastered."""
    o = F.cut(s, w, y0, y1, kind, rise, d); F.pane(o, o['s0'], o['s1'], y0, y1, d, col, part); return o


def disc(F, s, y, r, col, o=0.03, n=12, rim=None):
    """A round of plaster on a wall, a ring of brick round it."""
    N = F.dirs()[0]; P = [(s + r * math.cos(2 * math.pi * i / n), y + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    for a, b in zip(P, P[1:]): F.quad('plaster', [(s, o, y), (a[0], o, a[1]), (b[0], o, b[1])], col, N)
    if rim:
        Q = [(s + (r + 0.13) * math.cos(2 * math.pi * i / n), y + (r + 0.13) * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; band(F, 'brick', P, Q, o + 0.03, rim); reveal(F, 'brick', P, 0.0, o + 0.03, rim)
