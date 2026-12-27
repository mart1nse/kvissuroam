"""Oodi's own lines, which its outside (oodi.py) and its ground floor (in_oodi.py) share, or a door would stand beside its opening. Metres from the recipe's middle, u east, v south.

The glass line, the round porch, the two places where the boards come down to the floor and the doors are the architects' own ground-floor plan (ALA Architects, published on
archdaily.com), read off at 10.47 dots a metre; the heights of the wave's low edge are by street photographs."""
import math

from shapely.geometry import LineString, Point, Polygon

FL, V0, N, UW = 3.9, -69.8, 60, -9.6                                      # (the floor; the north end; stations along the house; how far in the wave's underside is one skin)
LOW, END = [(0, 3.4), (0.16, 3.5), (0.42, 8.0), (0.56, 10.6), (0.68, 10.4), (0.78, 7.8), (0.88, 4.1), (1.0, 3.7)], (4.4, 8.2)
E = lambda v: 21.0 + (v + 69.8) * (2.4 / 129.0)                           # (the long side to the railway, straight)
south = lambda u: 66.7 + (23.0 - u) * (14.1 / 34.6)                       # (the south end, cut aslant)
st = lambda i, u: V0 + (south(u) - V0) * i / N                            # (where station i lies on the line of that u: the last ones follow the aslant end)


def soft(t, keys):
    for (a, p), (b, q) in zip(keys, keys[1:]):
        if t <= b: e = (t - a) / (b - a); return p + (q - p) * (e * e * (3 - 2 * e))
    return keys[-1][1]


low = lambda v: soft((v - V0) / (south(UW) - V0), LOW)                    # (how high the wave's low edge hangs over the square)
PORCH, PR = (0.5, -3.4), 4.8                                              # (the round porch, the spiral stairs in it)
_turn = [(PORCH[0] + PR * math.cos(a), PORCH[1] + PR * math.sin(a)) for a in (math.radians(258 - 172 * i / 10) for i in range(11))]
GLASS = [(-2.8, -22.5), (-1.7, -15.5), *_turn, (2.2, 8.0), (3.25, 16.0), (3.5, 20.5), (3.2, 25.4), (2.3, 31.0), (0.0, 40.4), (-1.8, 47.7), (-3.6, 55.5)]      # (north to south)
BOARDS_N = [(-9.8, V0), (-7.8, -51.6), (-4.9, -33.7), (-2.8, -22.5)]      # (north and south of the glass the wave itself stands on the ground)
BOARDS_S = [(-3.6, 55.5), (-6.1, 63.0), (-8.1, 70.6), (-9.8, 78.5)]
LUMP_N = [(-2.8, -22.5), (0.8, -26.8), (3.66, -28.3), (4.9, -30.6), (5.5, -34.0), (5.76, -37.8)]          # (and inside its other side comes down to the floor)
LUMP_S = [(-3.6, 55.5), (-0.2, 57.2), (3.66, 59.6), (6.7, 63.0), (9.1, 69.6)]
FOOT_N, FOOT_S = Polygon(LUMP_N + [(3.5, -42.6)] + BOARDS_N[:1] + BOARDS_N[1:3]), Polygon(LUMP_S + [(9.1, 72.2)] + BOARDS_S[::-1][:-1])
WEST = {'the door to the square': ((3.25 + 2.2) / 2, 12.0), 'the second door to the square': (1.15, 35.7)}; DOORW, HEAD = 4.6, 7.1
CLEAR_E, CLEAR_N, CLEAR_S = ((24, 31), (41, N - 1)), (10.8, 16.95), 5              # (where one sees in: stations of the east side, u of the north end, the south end from its fifth bay on)
_line = LineString(BOARDS_N[:-1] + GLASS + BOARDS_S[1:])


def glass_u(v):
    """The glass line's u there (the porch left out: where it would run without it)."""
    P = [p for p in BOARDS_N[:-1] + GLASS + BOARDS_S[1:] if p not in _turn]
    for (a, p), (b, q) in zip(P, P[1:]):
        if v <= q: return a + (b - a) * (v - p) / (q - p)
    return P[-1][0]


def ceil(u, v):
    """The boards from below: high over the glass towards the square, level along the street, down to the floor where the two lumps stand."""
    e = min(1.0, max(0.0, (u - UW) / 17.0)); e = e * e * (3 - 2 * e); w = min(low(v) + 0.2, 10.6); y = w + (7.62 - w) * e; p = Point(u, v)
    for foot, far in ((FOOT_N, 8.0), (FOOT_S, 12.0)):
        d = foot.distance(p)
        if d < far: y = FL - 0.3 + (y - FL + 0.3) * math.sin(math.pi / 2 * d / far) ** 0.7
    return y


def under(u, v):
    """The same outside the glass: from the wave's low edge in to the glass, or to the ground where it stands on it."""
    g = glass_u(v); s = min(1.0, max(0.0, (u - UW) / max(0.05, g - UW))); a, b = low(v) + 0.2, max(FL - 0.9, ceil(g, v) if GLASS[0][1] < v < GLASS[-1][1] else FL - 0.9); return a + (b - a) * s ** 1.6
