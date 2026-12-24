"""What the plain town houses round the station and along the main streets share: ribbons of glass, awnings, a front's twin in the kit that is seen from near."""
import math

from hel import dim
from parts import hold

GLASS, LAMP = 0x57647a, 0xf0c88c
noise = lambda *a: abs(math.sin(sum(v * w for v, w in zip(a, (12.9898, 78.233, 37.719, 4.581)))) * 43758.5453) % 1.0


def panes(Q, s0, s1, y0, y1, o, n, seed, lit=0.1, tone=GLASS):
    """A ribbon of glass in n lights, each its own shade, some of the rooms behind them lit."""
    N = Q.dirs()[0]; w = (s1 - s0) / n
    for i in range(n):
        h = noise(i, seed, s0, y0); on = h < lit; r = 0.62 + 0.34 * noise(i, seed); c = (lambda a, b, y, r=r: dim(LAMP, r * (0.62 + 0.5 * (y - y0) / (y1 - y0)))) if on else dim(tone, 0.82 + 0.4 * h)      # (a lit room is brightest under its ceiling)
        Q.quad('lamp' if on else 'glass', [(s0 + w * i, o, y0), (s0 + w * (i + 1), o, y0), (s0 + w * (i + 1), o, y1), (s0 + w * i, o, y1)], c, N, on)


def near(F, Q):
    """The front Q again in the frame F of the kit that is drawn from near only."""
    q = F.front((0, 0), (1, 0), 10, 0, 0, proud=0.0); q.a, q.b, q.L, q.d, q.n, q.proud = Q.a, Q.b, Q.L, Q.d, Q.n, Q.proud; return q


def sign(Q, *a, **o):
    """A name in its own colour: a brand keeps more of it than a wall does."""
    hold(0.35); Q.sign(*a, **o); hold(1.0)


def awning(Q, s0, s1, y1, y0, out, col):
    """A cloth from the wall at y1 out to y0, `out` metres off, its underside darker, its edge hanging."""
    hold(0.5); N, E, W = Q.dirs(); d = y1 - y0; up = (N[0] * d, N[1] * d, out); h = min(0.25, d * 0.4)
    Q.quad('plaster', [(s0, 0.02, y1), (s1, 0.02, y1), (s1, out, y0), (s0, out, y0)], col, up); Q.quad('plaster', [(s0, 0.02, y1 - 0.04), (s1, 0.02, y1 - 0.04), (s1, out, y0 - 0.04), (s0, out, y0 - 0.04)], dim(col, 0.6), tuple(-v for v in up)); Q.quad('plaster', [(s0, out, y0 - h), (s1, out, y0 - h), (s1, out, y0), (s0, out, y0)], dim(col, 0.92), N)
    if out < 1.5:
        for s, o in ((s0, W), (s1, E)): Q.quad('plaster', [(s, 0.02, y1), (s, out, y0), (s, 0.02, y0)], dim(col, 0.85), o)
    hold(1.0)
