"""The drift course at the old Malmi airfield (24 Dec 2026): on Friday the 6th of July 2018 the third round of the Finnish drifting championship was driven on the
closed airfield, qualifying from noon, the sixteen best shown to the public at three, then pair against pair until five. Built where the runway meets the taxiway
that crosses it: a run down the runway, a long bend to the left with its outside zone along the old edge, over to the other side past the post, a bend to the right
and out along the taxiway; the rubber of tandem pairs all the way round it, concrete and water barriers and tyres on the outsides alone. The judges' scaffold sees
all of it, the sixteen are on a lit board, their cars stand before it in a fan as they were shown, a van with a mast sends the pictures home, and the runway's own
low lamps burn along the edges. The paddock is on the runway behind the wall.
    <Blender python> tools/hel/blender/cars_malmidrift.py"""
import math
from tunerlife import AMBER, COOL, CYAN, DARK, Life, M, PINK, RUBBER, STEEL, WHITE, WOOD, dim, hold, mixed, noise

L = Life('cars_malmidrift', (5694.0, 738.0)); X = L.T(5694.0, 738.0).small()
CREAM, ROSE, SKY, PLUM = 0xf2e8d5, 0xe58fae, 0x9fc9d9, 0x2a2436
uv = L.S.uv; g = M.ground
lerp = lambda a, b, t: (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
look = lambda dx, dz: math.degrees(math.atan2(-dx, dz))                                    # (the way a thing faces that looks along (dx, dz))


# ================================================================ shapes the toolbox lacks
def spline(P, step=1.25):
    """A smooth line through points (x, z), a point about every `step` metres."""
    P = [(2 * P[0][0] - P[1][0], 2 * P[0][1] - P[1][1]), *P, (2 * P[-1][0] - P[-2][0], 2 * P[-1][1] - P[-2][1])]; out = []
    for a, b, c, d in zip(P, P[1:], P[2:], P[3:]):
        n = max(2, round(math.dist(b, c) / step))
        for i in range(n): t = i / n; out.append(tuple(0.5 * (2 * b[e] + (c[e] - a[e]) * t + (2 * a[e] - 5 * b[e] + 4 * c[e] - d[e]) * t * t + (3 * b[e] - a[e] - 3 * c[e] + d[e]) * t ** 3) for e in (0, 1)))
    return out + [P[-2]]


def aside(P, o):
    """The line o metres to the right of a line."""
    n = len(P); D = [(P[min(n - 1, i + 1)][0] - P[max(0, i - 1)][0], P[min(n - 1, i + 1)][1] - P[max(0, i - 1)][1]) for i in range(n)]
    return [(p[0] - d[1] / math.hypot(*d) * (o[i] if isinstance(o, list) else o), p[1] + d[0] / math.hypot(*d) * (o[i] if isinstance(o, list) else o)) for i, (p, d) in enumerate(zip(P, D))]


def rubber(P, k, w=0.23):
    """One tyre's mark whose darkness goes along with k (0 nothing, 1 black), a point each."""
    s = 3.0; prev = None; n = len(P)
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; l = math.dist(a, b) or 1; d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); s += math.dist(p, P[i - 1]) if i else 0; f = 1 - 0.72 * max(0.0, min(1.0, k[i])); f = (f, f, f * 1.03)
        row = [(*uv(q), g(*q) + 0.03) for q in ((p[0] - d[1] * w / 2 * e, p[1] + d[0] * w / 2 * e) for e in (-1, 1))]
        if prev and max(k[i], k[i - 1]) > 0.03: L.raw('skid', [prev[0][0], prev[0][1], row[1], row[0]], [prev[2], prev[2], f, f], [(0, prev[1]), (1, prev[1]), (1, s), (0, s)])
        prev = (row, s, f)


def slide(P, A, k, front=0.45, wb=1.3, tr=0.74):
    """A car gone sideways along P: A the angle it hangs at in degrees at each point (over 0 its nose to the left), so its back tyres run outside its front ones and change sides where it is thrown over."""
    n = len(P); R = [[], [], [], []]
    for i, p in enumerate(P):
        a, b = P[max(0, i - 1)], P[min(n - 1, i + 1)]; t = math.atan2(b[1] - a[1], b[0] - a[0]) - math.radians(A[i]); h = (math.cos(t), math.sin(t)); r = (-h[1], h[0])
        for q, (e, s) in enumerate(((-1, -1), (-1, 1), (1, -1), (1, 1))): R[q].append((p[0] + h[0] * wb * e + r[0] * tr * s, p[1] + h[1] * wb * e + r[1] * tr * s))
    for q in (0, 1): rubber(R[q], k)
    if front:
        for q in (2, 3): rubber(R[q], [e * front for e in k], 0.17)


SEG = ((0, 2, 1, 2), (1, 1, 1, 2), (1, 0, 1, 1), (0, 0, 1, 0), (0, 0, 0, 1), (0, 1, 0, 2), (0, 1, 1, 1)); FIG = dict(zip('0123456789', ('012345', '12', '01346', '01236', '1256', '02356', '023456', '012', '0123456', '012356')))


def lamps(T, u, v, y, text, h, col, k=None):
    """Figures of seven lit bars each, as on a scoreboard; u their middle."""
    w = h * 0.5; b = h * 0.12; q = w * 1.42; x = u - q * (len(text) - 1) / 2 - w / 2
    for c in text:
        for s in FIG.get(c, ''):
            a0, b0, a1, b1 = SEG[int(s)]; p, r = (x + a0 * w, y + b0 * h / 2), (x + a1 * w, y + b1 * h / 2); lie = b0 == b1; e = b * 0.75
            F = [(p[0] + e, v, p[1] - b / 2), (r[0] - e, v, p[1] - b / 2), (r[0] - e, v, p[1] + b / 2), (p[0] + e, v, p[1] + b / 2)] if lie else [(p[0] - b / 2, v, p[1] + e), (p[0] + b / 2, v, p[1] + e), (p[0] + b / 2, v, r[1] - e), (p[0] - b / 2, v, r[1] - e)]
            hold(0.1); T.face('lamp', F, col, (0, 1, 0), True)
        x += q
    hold(1.0)


def tyres(x, z, n=4, top=None, solid=True):
    """Worn tyres in a stack, lighter to draw than the toolbox's; top: the colour the uppermost is painted."""
    T = L.T(x, z, 40 * noise(x, z)); y = L.gy(T); hold(0.6)
    for i in range(n):
        c = top if top and i == n - 1 else dim(0x2b2b30, 0.85 + 0.5 * noise(i, x)); du, dv = 0.05 * (noise(i, x, 1) - 0.5), 0.05 * (noise(i, z, 2) - 0.5); q = y + 0.2 * i
        T.lathe('paint', du, dv, [(0.25, q), (0.31, q + 0.05), (0.31, q + 0.15), (0.25, q + 0.2)] + ([(0.17, q + 0.19), (0.17, q + 0.1)] if i == n - 1 else []), c, 9, cap=False)
    T.small().lathe('paint', 0, 0, [(0.18, y + 0.2 * n - 0.1), (0.0, y + 0.2 * n - 0.1)], 0x141418, 7, cap=False); hold(1.0)
    if solid: L.S.post(x, z, 0.31, y + 0.2 * n)


# ================================================================ the course: its line, its rubber
WAY = spline([(5678.4, 676), (5676.4, 690), (5672.6, 704), (5667.0, 717), (5662.2, 729), (5662.0, 739.5), (5667.6, 747.6), (5676.4, 749.4), (5685.0, 745.6), (5693.4, 740.4), (5702.4, 738.6), (5711.0, 742.6), (5718.0, 751.6), (5724.2, 762.6), (5730.6, 772.4), (5738.0, 782.0)], 1.25)
N = len(WAY); near = lambda p: min(range(N), key=lambda i: math.dist(WAY[i], p)); GO, OVER, OUT = near((5668.6, 713)), near((5690.6, 741.8)), near((5731.0, 773))
ease = lambda t: max(0.0, min(1.0, t)) ** 2 * (3 - 2 * max(0.0, min(1.0, t)))
def hang(i, late=0, big=1.0):                                    # (the angle: thrown in at GO to the left, over to the right at OVER, straight again at OUT)
    i -= late; a = 46 * ease((i - GO) / 6) * (1 - ease((i - OVER + 5) / 6)); b = -42 * ease((i - OVER - 1) / 6) * (1 - ease((i - OUT + 3) / 7)); return (a + b) * big
for q, (o, late, big, k, fr) in enumerate(((0.0, 0, 1.0, 1.0, 0.5), (1.9, 2, 0.86, 0.95, 0.4), (-1.3, -1, 1.1, 0.8, 0.0), (3.0, 1, 0.95, 0.7, 0.35), (-2.5, 3, 0.8, 0.55, 0.0), (4.3, 0, 1.15, 0.45, 0.0))):
    side = [(1 if i < OVER else -1) * o * ease(abs(i - OVER) / 7) + 0.35 * math.sin(i * 0.17 + q * 2) for i in range(N)]; P = aside(WAY, side); A = [hang(i, late, big) for i in range(N)]
    K = [k * (0.14 * ease((i - 9 - q * 3) / 8) + 0.86 * (abs(A[i]) / 46) ** 0.7) * (0.8 + 0.35 * noise(i // 3, q, 7)) * (1 - ease((i - N + 8) / 7)) for i in range(N)]
    if q in (0, 1): K = [max(e, 0.72 * (1 - ease((i - 5) / 6)) * (i > 0)) for i, e in enumerate(K)]            # (the pair's start side by side)
    slide(P, A, K, fr)
for o, w, k in ((1.2, 5.2, 0.34), (2.4, 2.6, 0.26)):               # (the ground gone grey with a day's rubber, most where the tails hung out)
    P = aside(WAY, [(1 if i < OVER else -1) * o * ease(abs(i - OVER) / 6) for i in range(N)]); rubber(P[GO - 4::2], [k * ease((i - GO + 4) / 9) * (1 - ease((i - OUT + 2) / 8)) for i in range(GO - 4, N, 2)], w)
for i in range(330):                                               # crumbs of it rolled out to the edges, thick where the bends throw them
    t = noise(i, 3, 1); j = int(GO + 3 + (OUT - GO - 3) * t); s = 1 if j < OVER else -1; r = s * (4.4 + 3.6 * noise(i, 9, 2) ** 1.6) * min(1, 0.3 + abs(j - OVER) / 9); x, z = aside(WAY, r)[j]; a, l = noise(i, 1, 5) * 6.3, 0.045 + 0.11 * noise(i, 6, 6) ** 2; y = g(x, z) + 0.03
    X.face('paint', [(*uv((x + math.cos(a + b) * l * q, z + math.sin(a + b) * l * q)), y) for b, q in ((0, 1), (2.3, 0.45), (3.6, 0.7))], (0x26252b, 0x36343b)[i % 2], (0, 0, 1))


def paint(P, w, col, dash=0.0):
    """A painted line along points (x, z), whole or in dashes."""
    for a, b in zip(P, P[1:]):
        l = math.dist(a, b); d = ((b[0] - a[0]) / l, (b[1] - a[1]) / l); t = 0.0
        while t < l - 0.05: e = min(l, t + (dash or l)); X.face('line', [(*uv(p), g(*p) + 0.028) for p in ((a[0] + d[0] * q - d[1] * o, a[1] + d[1] * q + d[0] * o) for q, o in ((t, -w / 2), (e, -w / 2), (e, w / 2), (t, w / 2)))], col, (0, 0, 1)); t = e + dash


def zone(i0, i1, o0, o1, col):
    """An outside zone: a box along the line, its edge painted, faint bars across it."""
    a, b = [aside(WAY, o)[i0:i1 + 1:2] for o in (o0, o1)]; paint([*a, *b[::-1], a[0]], 0.26, col)
    for p, q in list(zip(a, b))[1:-1]: paint([lerp(p, q, 0.1), lerp(q, p, 0.1)], 0.18, dim(col, 0.96))
zone(near((5664.6, 723)), near((5665.4, 745.4)), 2.2, 5.0, 0xf29ab8); zone(near((5701.0, 738.7)), near((5717.4, 750.6)), -2.2, -5.0, 0x93d3dc)
a, b = (aside(WAY, o)[near((5730.6, 772.4))] for o in (-6.0, 7.5)); paint([a, b], 0.22, 0xeae4f2)
paint([(5670.6, 685.2), (5681.6, 686.8)], 0.22, 0xeae4f2); paint([(5676.0, 686.2), (5675.1, 692.6)], 0.14, 0xeae4f2, 0.9)
L.clip(5674.6, 733.6, look(-1, -0.7), PINK, '1'); L.clip(5702.8, 751.4, look(-0.3, -1), CYAN, '2'); L.clip(5688.0, 750.6, look(-0.4, -1), AMBER)
L.cones([(5684.4, 706), (5663.6, 707.4), (5682.6, 714), (5673.2, 735.2), (5675.8, 731.6), (5701.2, 750.0), (5704.8, 752.6), (5721.2, 772.4), (5722.6, 774.8), (5737.6, 767.6)])


# ================================================================ what keeps them in: concrete down the runway's old edge, water along the bend's end, concrete and tyres on the other side
WEST = [(5658.6, 713), (5657.2, 724.5), (5655.6, 736), (5653.9, 749.5)]; SOUTH = [(5660.6, 756.6), (5668.4, 758.8), (5677.4, 758.9), (5685.6, 756.2), (5693.8, 751.8)]; EAST = [(5704.6, 727.4), (5713.4, 738.6), (5722.4, 749.8), (5731.2, 761.6)]
L.concrete(WEST, band=ROSE); L.concrete(EAST, band=0x8fc6cf); L.plastic(SOUTH, (0xe08a9c, 0xf1efe8))
def rubs(a, b, s, n, seed):
    """Black where bumpers and back tyres went along a concrete wall; s: which side of a to b (1 its left as one goes)."""
    l = math.dist(a, b); T = L.T(*lerp(a, b, 0.5), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))); w = lambda q: 0.17 - 0.08 * (q - 0.28) / 0.57 + 0.008; y = L.gy(T)
    for i in range(n):
        u, e, q, h = (noise(i, seed, 1) - 0.5) * (l - 3), 0.5 + 1.5 * noise(i, seed, 2), 0.3 + 0.26 * noise(i, seed, 3), 0.05 + 0.09 * noise(i, seed, 4); T.small().face('paint', [(u - e / 2, s * w(q), y + q), (u + e / 2, s * w(q + 0.03), y + q + 0.03), (u + e / 2 - 0.12, s * w(q + h), y + q + h), (u - e / 2 + 0.2, s * w(q + h), y + q + h)], (0x3a383e, 0x4d4950, 0x6b5560)[i % 3], (0, s, 0.14))
for i in (0, 1, 2): rubs(WEST[i], WEST[i + 1], -1, 6 + 2 * i, 3 + i); rubs(EAST[i], EAST[i + 1], 1, 8 - i, 13 + i)
d = ((EAST[1][0] - EAST[0][0]) / math.dist(EAST[0], EAST[1]), (EAST[1][1] - EAST[0][1]) / math.dist(EAST[0], EAST[1]))
for i in range(9): p = lerp(EAST[0], EAST[2], 0.42 + i * 0.058); tyres(p[0] - d[1] * 0.75 + 0.1 * noise(i, 2), p[1] + d[0] * 0.75, (3, 4, 3, 3, 4, 2, 3, 4, 3)[i], (0xa9d3d9, 0xf1efe8)[i % 2])
for i, n in enumerate((3, 4, 2)): tyres(5656.9 + 0.1 * i, 739.0 - i * 0.72, n, (ROSE, 0xf1efe8, ROSE)[i])
for x, z, n in ((5661.0, 755.3, 3), (5694.6, 750.9, 3), (5703.8, 726.6, 4)): tyres(x, z, n, ROSE if n == 3 else 0xa9d3d9)


# ================================================================ the judges' scaffold: it sees the throw-in, the turn-over and the way out; tube light on its roof
Jx, Jz = 5690.6, 760.2; Ja = look(-0.22, -1); L.tower(Jx, Jz, Ja, h=4.0, w=4.8, d=2.4, col=0xd99bb0, name='TUOMARIT', roof=PLUM); J = L.T(Jx, Jz, Ja); F = J.small(); y = L.gy(J); top = y + 6.3; hold(0.6)
for s in (-1, 0, 1): J.box('metal', s * 2.0 - 0.03, s * 2.0 + 0.03, 1.1, 1.16, top, top + 1.42, 0x5a5b64, 'b'); F.bar('metal', (s * 2.0, 1.1, top + 1.1), (s * 2.0, 0.1, top + 0.05), 0.04, 0.04, 0x5a5b64, skip='az')
for e in (0.12, 1.36): J.box('metal', -2.35, 2.35, 1.12, 1.17, top + e, top + e + 0.05, 0x5a5b64, '')
hold(1.0); J.box('metal', -2.35, 2.35, 1.13, 1.17, top + 0.17, top + 1.36, 0x2b2734, ''); L.neon(J, 0, 1.18, top + 0.36, 'PARIAJO', 0.82, PINK, r=0.038, halo=0.06, solid=0x4a2a44); L.tube(J, [(-2.35, 1.22, top + 0.1), (2.35, 1.22, top + 0.1)], CYAN); L.pool(*L.xz(J, 0, 3.0), 4.2, PINK, 0.24, oval=1.4, deg=Ja)
J.face('sheet', [(-2.38, 1.24, y + 1.55), (2.38, 1.24, y + 1.55), (2.38, 1.24, y + 2.95), (-2.38, 1.24, y + 2.95)], lambda u, v, e: dim(CREAM, 0.9 + 0.1 * math.sin(u * 2.6)), (0, 1, 0)); L.word(F, 0, 1.26, y + 1.95, 'KYLKI EDELLÄ', 0.52, 0x5a4a86, font='slant', keep=0.5)
for s in (-1, 1): hold(0.5); J.box('paint', s * 2.75 - 0.24, s * 2.75 + 0.24, 0.6, 1.0, y, y + 1.25, DARK, 'b'); F.box('metal', s * 2.75 - 0.19, s * 2.75 + 0.19, 1.0, 1.015, y + 0.12, y + 1.15, 0x4b4d57, 'n'); hold(1.0); L.solid(J, s * 2.75 - 0.24, s * 2.75 + 0.24, 0.6, 1.0, y + 1.25)

# ================================================================ the sixteen best shown to the public: a fan of cars nose to one point, the podium of tyres in its middle, the pairs on a lit board behind it
Cx, Cz = 5664.5, 711.0; rnd = lambda q, r: (Cx + r * math.cos(math.radians(q)), Cz + r * math.sin(math.radians(q))); inn = lambda q: look(-math.cos(math.radians(q)), -math.sin(math.radians(q)))
FAN = ((-26.4, 's14d #f3f1ec', '7'), (-21.3, 'rx7d #7fd6c6', '40'), (-16.2, 'ae86 #f0f0ec', '86'), (-11.1, 'e36d #ef5a1e', '18'), (-6.0, 'v940d #f3f1ec', '94'), (6.0, 'v940d #1d3a6e', '3'), (11.1, 'e36d #18a06a', '55'), (16.2, 's14 ~5a3f86', '14'), (21.3, 'rx7d #f2b41c', '71'), (26.4, 'supra #efeeea', '22'))
for i, (q, c, n) in enumerate(FAN):
    L.car(*rnd(q, 33.9 + 0.3 * noise(i, 5)), inn(q) + 5 * (noise(i, 8) - 0.5), c)
    T = L.T(*rnd(q + 1.0, 31.0), inn(q)); y = L.gy(T); F = T.small(); hold(0.5); F.face('paint', [(-0.34, 0.12, y + 0.02), (0.34, 0.12, y + 0.02), (0.34, -0.1, y + 0.44), (-0.34, -0.1, y + 0.44)], PLUM, (0, 1, 0.5)); F.face('paint', [(0.34, -0.3, y), (-0.34, -0.3, y), (-0.34, -0.1, y + 0.44), (0.34, -0.1, y + 0.44)], 0x4b4560, (0, -1, 0.5)); hold(1.0)
    w = 0.3; F_ = L.T(*rnd(q + 1.0, 31.0), inn(q)).small(); lamps(F_, 0, 0.13, y + 0.12, n, 0.24, (0xffb3cc, 0xa8f0ff)[i % 2])
R = [rnd(-29 + 58 * i / 24, 30.2) for i in range(25)]                                         # (a line of light on the ground before their noses)
c = [((PINK >> e & 255) / 255) ** 2.2 * 0.13 for e in (16, 8, 0)]; z0 = (0, 0, 0); up = lambda p: (*uv(p), g(*p) + 0.035)
for o in (-1.7, 1.7): E = aside(R, o); [L.raw('glow', [up(R[i]), up(R[i + 1]), up(E[i + 1]), up(E[i])], [c, c, z0, z0]) for i in range(24)]
hold(0.1); E, K = aside(R, -0.035), aside(R, 0.035); [X.face('lamp', [up(E[i]), up(E[i + 1]), up(K[i + 1]), up(K[i])], 0xffa9cf, (0, 0, 1), True) for i in range(24)]; hold(1.0)
P = L.T(*rnd(0, 35.4), inn(0)); y = L.gy(P)                                                  # (the podium)
for u, n, t in ((0, 4, '1'), (-1.35, 3, '2'), (1.35, 2, '3')):
    for e in (-0.33, 0.33): tyres(*L.xz(P, u + e, 0.0), n, solid=False)
    h = y + 0.2 * n; hold(0.5); P.box('boards', u - 0.66, u + 0.66, -0.4, 0.4, h, h + 0.07, 0xd2ab7a, ''); hold(1.0); P.small().box('paint', u - 0.17, u + 0.17, 0.33, 0.35, y + 0.2 * n - 0.38, y + 0.2 * n - 0.02, CREAM, 'n'); L.word(P.small(), u, 0.354, y + 0.2 * n - 0.32, t, 0.24, PLUM, keep=0.6); L.solid(P, u - 0.66, u + 0.66, -0.4, 0.4, h + 0.07)
    P.small().lathe('metal', u, 0.05, [(0.09, h + 0.07), (0.08, h + 0.1), (0.02, h + 0.13), (0.02, h + 0.2), (0.09, h + 0.27), (0.12, h + (0.46 if n == 4 else 0.38)), (0.11, h + (0.46 if n == 4 else 0.38))], (0xe7c25a, 0xc9ccd2, 0xb87a4a)[(4, 3, 2).index(n)], 9)
B = L.T(*rnd(0, 40.6), inn(0)); y = L.gy(B); F = B.small(); hold(0.7)                        # (the board: eight pairs from the two sides to the middle, who won so far in light)
for s in (-1, 1): B.box('metal', s * 3.0 - 0.07, s * 3.0 + 0.07, -0.2, -0.06, y - 0.2, y + 5.3, 0x5a5b64, 'b'); B.bar('metal', (s * 3.0, -0.15, y + 2.8), (s * 3.0, -1.3, y + 0.05), 0.07, 0.07, 0x5a5b64, skip='az'); B.box('concrete', s * 3.0 - 0.45, s * 3.0 + 0.45, -1.0, 0.35, y, y + 0.32, 0xaaa69e, 'b'); L.solid(B, s * 3.0 - 0.45, s * 3.0 + 0.45, -1.35, 0.35, y + 5)
B.box('metal', -3.9, 3.9, -0.06, 0.12, y + 1.5, y + 5.1, 0x2b2d36, ''); B.box('metal', -2.5, 2.5, -0.06, 0.1, y + 5.1, y + 6.05, 0x2b2d36, 'b'); F.box('paint', -3.8, 3.8, 0.12, 0.125, y + 1.6, y + 5.0, 0x15161c, 'nbtwe'); hold(1.0)
DRAW = (('7', '64', '40', '11', '86', '27', '18', '9'), ('94', '33', '3', '68', '55', '14', '71', '22')); ON, OFF = 0xffa3c8, 0x6a5a86; WON = 0xbdf3ff; V = 0.14
def rod(a, b, col): hold(0.1); w = 0.018; F.face('lamp', [(a[0] - w, V, a[1]), (b[0] + w, V, a[1]), (b[0] + w, V, a[1] + 2 * w), (a[0] - w, V, a[1] + 2 * w)] if a[1] == b[1] else [(a[0] - w, V, a[1]), (a[0] + w, V, a[1]), (a[0] + w, V, b[1]), (a[0] - w, V, b[1])], col, (0, 1, 0), True); hold(1.0)
for s, names in zip((-1, 1), DRAW):
    now = [(n, y + 1.86 + (7 - i) * 0.375) for i, n in enumerate(names)]; x = 3.5; [lamps(F, s * x, V, h - 0.12, n, 0.24, WON if i % 2 == 0 else 0x9a8fc4) for i, (n, h) in enumerate(now)]
    for r in range(3):
        new = []; x0 = x - (0.32 if r == 0 else 0.3); x1 = x0 - 0.3
        for i in range(0, len(now), 2):
            (n, p), (m, q) = now[i], now[i + 1]; up = (i // 2 + r) % 3 != 2 if r else True; h = round((p + q) / 2, 3); a, b = sorted((s * x0, s * x1)); rod((a, p), (b, p), ON if up else OFF); rod((a, q), (b, q), OFF if up else ON); rod((s * x1, h), (s * x1, p), ON if up else OFF); rod((s * x1, q), (s * x1, h), OFF if up else ON); new.append((n if up else m, h))
        x = x1 - 0.32; now = new
        if r < 2: [lamps(F, s * x, V, h - 0.13, n, 0.26, WON) for n, h in now]
    a, b = sorted((s * (x1 - 0.02), s * 0.55)); rod((a, now[0][1]), (b, now[0][1]), ON); lamps(F, s * 0.64, V, now[0][1] + 0.12, now[0][0], 0.36, 0xfff0c4)
hold(0.1); F.face('lamp', [(-0.26, V, y + 2.95), (0.26, V, y + 2.95), (0.17, V, y + 2.62), (-0.17, V, y + 2.62)][::-1], 0xffd28a, (0, 1, 0), True); F.face('lamp', [(-0.03, V, y + 2.4), (0.03, V, y + 2.4), (0.03, V, y + 2.64), (-0.03, V, y + 2.64)], 0xffd28a, (0, 1, 0), True); F.face('lamp', [(-0.16, V, y + 2.34), (0.16, V, y + 2.34), (0.16, V, y + 2.41), (-0.16, V, y + 2.41)], 0xffd28a, (0, 1, 0), True); hold(1.0)
L.neon(B, 0, 0.1, y + 5.27, 'PARHAAT 16', 0.62, CYAN, r=0.03, halo=0.05, solid=0x1f3448); L.pool(*rnd(0, 38.0), 4.4, CYAN, 0.2, oval=1.6, deg=inn(0))
for q, r, c in ((-23.5, 38.6, (ROSE, CREAM, SKY)), (-13.5, 39.2, (SKY, CREAM, 0xf0c76a)), (13.5, 39.2, (0xf0c76a, CREAM, SKY)), (23.5, 38.8, (SKY, CREAM, ROSE))): L.flags(*rnd(q, r), 6.4, c, 0.5)
L.speakers(*rnd(-7.4, 39.4), inn(-6), 2); L.speakers(*rnd(7.4, 39.4), inn(6), 2)


# ================================================================ the van that sends the pictures home: its mast up, its side door open on a wall of screens
def slab(T, prof, v, part, col, skip=()):
    """A side's outline (u, y) drawn out from -v to v; skip: edges left out."""
    n = len(prof); cu, cy = sum(p[0] for p in prof) / n, sum(p[1] for p in prof) / n
    for i in range(n):
        if i in skip: continue
        a, b = prof[i], prof[(i + 1) % n]; o = (b[1] - a[1], a[0] - b[0]); o = o if o[0] * ((a[0] + b[0]) / 2 - cu) + o[1] * ((a[1] + b[1]) / 2 - cy) > 0 else (-o[0], -o[1]); T.face(part, [(a[0], -v, a[1]), (b[0], -v, b[1]), (b[0], v, b[1]), (a[0], v, a[1])], col, (o[0], 0, o[1]))
    for s in (-1, 1): T.face(part, [(p[0], s * v, p[1]) for p in prof], col, (0, s, 0))
V_ = L.T(5649.6, 701.4, look(0.8, -0.6)); F = V_.small(); y = L.gy(V_); vc = 0xeef0ee; q = lambda P: [(u, y + e) for u, e in P]; hold(0.8)      # (its nose to the south-east, its door to the runway)
slab(V_, q([(-3.0, 0.42), (1.0, 0.42), (1.0, 2.62), (0.8, 2.7), (-2.85, 2.7), (-3.0, 2.55)]), 1.0, 'paint', lambda u, v, e: mixed(vc, 0x8b7fb8, 0.55) if e < y + 0.5 else vc)
slab(V_, q([(1.0, 0.42), (2.12, 0.42), (2.12, 1.42), (1.62, 2.4), (1.0, 2.62)]), 0.98, 'paint', vc, (0, 4)); slab(V_, q([(2.12, 0.42), (2.95, 0.42), (3.04, 0.7), (2.96, 1.12), (2.12, 1.42)]), 0.95, 'paint', vc, (0, 4)); hold(1.0)
F.face('glass', [(2.135, -0.86, y + 1.44), (2.135, 0.86, y + 1.44), (1.66, 0.8, y + 2.37), (1.66, -0.8, y + 2.37)], 0x39434e, (0.9, 0, 0.5)); [F.face('glass', [(1.1, s * 0.99, y + 1.45), (2.02, s * 0.99, y + 1.45), (1.6, s * 0.99, y + 2.28), (1.1, s * 0.99, y + 2.28)], 0x39434e, (0, s, 0)) for s in (-1, 1)]
F.box('paint', 2.9, 3.08, -0.92, 0.92, y + 0.4, y + 0.66, 0x4a4c57, ''); F.box('paint', 2.98, 3.03, -0.5, 0.5, y + 0.76, y + 0.98, DARK, 'w'); hold(0.2); [F.face('lamp', [(3.035, s * 0.86, y + 0.76), (3.035, s * 0.6, y + 0.76), (3.02, s * 0.6, y + 0.98), (3.0, s * 0.86, y + 0.98)], 0xfff0d2, (1, 0, 0), True) for s in (-1, 1)]; [F.box('lamp', -3.02, -3.0, s * 0.92 - 0.06, s * 0.92 + 0.06, y + 0.9, y + 1.5, 0xe0504a, 'e', True) for s in (-1, 1)]; hold(1.0)
F.box('metal', -3.02, -3.0, -0.012, 0.012, y + 0.5, y + 2.55, 0x6b6580, 'e'); [F.face('glass', [(-3.012, s * 0.12, y + 1.75), (-3.012, s * 0.78, y + 1.75), (-3.012, s * 0.78, y + 2.3), (-3.012, s * 0.12, y + 2.3)], 0x39434e, (-1, 0, 0)) for s in (-1, 1)]; F.box('paint', -3.12, -2.98, -0.9, 0.9, y + 0.38, y + 0.52, 0x4a4c57, ''); F.box('metal', -3.03, -3.0, 0.05, 0.1, y + 1.2, y + 1.45, DARK, '')
[L.wheel(F, u, s * 0.9, y + 0.36, 0.36, 0.24, 0xb9bdc3, 6) for u in (-1.9, 2.0) for s in (-1, 1)]
F.face('paint', [(-1.75, 1.008, y + 0.6), (0.45, 1.008, y + 0.6), (0.45, 1.008, y + 2.35), (-1.75, 1.008, y + 2.35)], 0x24222c, (0, 1, 0)); hold(0.15); F.box('lamp', -1.6, 0.3, 1.01, 1.03, y + 2.26, y + 2.3, 0xd8e6ff, 'n', True)
for i in range(6):                                                 # (six pictures of the same course)
    u, e = -1.62 + (i % 3) * 0.66, y + 1.64 - (i // 3) * 0.5; F.face('lamp', [(u, 1.015, e), (u + 0.58, 1.015, e), (u + 0.58, 1.015, e + 0.4), (u, 1.015, e + 0.4)], (0x3f5f86, 0x5a4a86, 0x7a4a6e, 0x466a72, 0x3f5f86, 0x5a4a86)[i], (0, 1, 0), True); C_ = [(0.1, 0.34), (0.08, 0.16), (0.2, 0.07), (0.33, 0.14), (0.45, 0.16), (0.52, 0.05)]; C_ = C_[i % 2:] + [(0.3, 0.3)] * (i % 2)
    for a, b in zip(C_, C_[1:]): F.bar('lamp', (u + a[0], 1.02, e + a[1]), (u + b[0], 1.02, e + b[1]), 0.004, 0.022, (0xfff0f6, 0xbdf3ff)[i % 2], skip='az')
hold(1.0); F.box('metal', -1.7, 0.4, 1.0, 1.42, y + 1.02, y + 1.06, STEEL, ''); V_.box('paint', -2.9, -1.8, 1.01, 1.06, y + 0.55, y + 2.45, vc, 'n'); L.word(F, -2.35, 1.07, y + 1.7, 'KUVA', 0.3, 0x5a4a86, font='slant', keep=0.5)
hold(0.5); V_.box('metal', -2.7, 0.7, -0.85, 0.85, y + 2.72, y + 2.78, 0xb9bdc3, 'b'); [V_.lathe('metal', -2.2, -0.35, [(r, y + a), (r, y + b)], c, 8) for r, a, b, c in ((0.11, 2.75, 5.2, 0xc9ccd2), (0.085, 5.2, 7.4, 0xb9bdc3), (0.06, 7.4, 9.4, 0xc9ccd2))]; V_.box('metal', -2.5, -1.9, -0.45, -0.25, y + 9.4, y + 9.52, STEEL, ''); [F.box('paint', -2.2 + s * 0.24 - 0.13, -2.2 + s * 0.24 + 0.13, -0.24, -0.16, y + 9.0, y + 9.9, 0xf1ede4, '') for s in (-1, 1)]; hold(1.0)
F.lathe('lamp', -2.2, -0.35, [(0.0, y + 9.52), (0.07, y + 9.6), (0.0, y + 9.72)], 0xff5a50, 6); D_ = [(-0.6 + 0.62 * r * math.cos(t), 0.1 + 0.3 * (1 - r * r) + 0.45 * r * math.sin(t), y + 3.42 + 0.3 * (1 - r * r) * -0.5 + 0.45 * r * math.sin(t)) for r in (1,) for t in (2 * math.pi * i / 12 for i in range(12))]; hold(0.7); V_.face('paint', D_, 0xf4f1ea, (0, 1, -1)); V_.face('paint', D_, 0xc9c6cf, (0, -1, 1)); F.bar('metal', (-0.6, 0.1, y + 2.75), (-0.6, 0.12, y + 3.4), 0.08, 0.08, STEEL, skip='az'); F.bar('metal', (-0.6, 0.12, y + 3.4), (-0.6, 0.66, y + 2.96), 0.03, 0.03, STEEL, skip='a'); hold(1.0)
L.solid(V_, -3.0, 3.05, -1.0, 1.0, y + 2.7); hold(0.15); F.box('lamp', -0.75, 0.55, 1.0, 1.05, y + 2.42, y + 2.64, 0xff5a62, '', True); hold(1.0); L.word(F, -0.1, 1.056, y + 2.47, 'SUORA', 0.13, WHITE, 'lamp', lit=True, keep=0.2); L.pool(*L.xz(V_, -0.6, 2.2), 2.4, 0xa9c4ff, 0.22, oval=1.3, deg=look(0.8, -0.6))
for u, v, d in ((-0.9, 2.0, 190), (-0.1, 2.2, 160)): L.chair(*L.xz(V_, u, v), look(0.8, -0.6) + d, 0x4f5a86)
L.reel(*L.xz(V_, 1.9, 1.75), 0.4, 0.5); F.tube('paint', [(1.9 + 0.5 * math.sin(i * 0.8) * (i / 14), 2.2 + i * 0.62, L.gy(V_, 1.9, 2.2 + i * 0.62) + 0.02) for i in range(13)], 0.014, 0x2a2a30, 4)
def camera(x, z, dx, dz, h=1.55, sun=None):
    """A film camera on its three legs, looking along (dx, dz)."""
    T = L.T(x, z, look(dx, dz)); F = T.small(); y = L.gy(T); hold(0.6); [F.bar('metal', (0.5 * math.cos(a), 0.5 * math.sin(a), y), (0.05 * math.cos(a), 0.05 * math.sin(a), y + h), 0.035, 0.035, DARK, skip='az') for a in (1.57, 3.67, 5.76)]; T.box('paint', -0.09, 0.09, -0.3, 0.22, y + h + 0.05, y + h + 0.3, 0x33343b, ''); F.box('paint', -0.07, 0.07, 0.22, 0.52, y + h + 0.08, y + h + 0.24, DARK, ''); F.box('paint', -0.2, -0.09, -0.15, 0.05, y + h + 0.12, y + h + 0.26, 0x4b4d57, ''); F.bar('metal', (0.06, -0.25, y + h), (0.12, -0.7, y + h - 0.12), 0.025, 0.025, STEEL); hold(0.2); F.box('lamp', -0.02, 0.02, 0.2, 0.225, y + h + 0.3, y + h + 0.34, 0xff4a4a, 'b', True); hold(1.0)
camera(5655.4, 709.4, 0.55, 0.9); camera(5688.6, 757.6, -0.9, -0.5); camera(5703.0, 722.6, -0.3, 1)

# ================================================================ the paddock on the runway behind the wall: four teams' tents, their tow vans, the day's worn tyres; the way past them stays open
W_ = 98.0; row = lambda i, o=0.0: (5674.7 - 0.141 * i + o, 768.6 + i)                          # (the tents' line along the runway's east side, open to the west)
for i, (n, c, t, sd) in enumerate((('SIVU', 0x3a3550, 0xf0a0bd, (1,)), ('LUISU', 0x2f4a48, 0xef8a4a, ()), ('KIERTO', 0x35506a, 0x9fd8d2, ()), ('TIILI', 0x4a3550, 0xf0c76a, (-1,)))): L.tent(*row(i * 6.4), W_, w=4.6, d=6.0, col=c, trim=t, name=n, sides=sd)
L.car(*row(6.4, -0.2), W_ + 3, 'e30 #b01217'); L.car(*row(19.2, -0.4), W_ - 4, 'sierra #f1f1ec')
q = L.T(*row(0), W_); L.engine(*L.xz(q, -0.9, 0.8), W_ + 20, 0xa9b0b8); L.jack(*L.xz(q, 0.9, 1.2), W_ + 60, 0x5a86a8); L.rims(*L.xz(q, 1.2, -0.6), W_ + 14, 4, 0xe7c25a); L.cans(*L.xz(q, 1.2, -2.2), W_, 3)
q = L.T(*row(12.8), W_); L.tyrer(q, 0.2, -0.4, L.gy(q)); [tyres(*L.xz(q, u, v), n) for u, v, n in ((-1.5, 1.4, 4), (-0.8, 1.5, 3), (1.5, 1.7, 4), (1.6, 0.9, 2))]
for i, (u, v, n) in enumerate(((0, 0, 5), (0.66, 0.05, 4), (1.3, -0.05, 5), (0.3, 0.6, 4), (0.95, 0.62, 3), (1.6, 0.6, 2), (-0.62, 0.35, 3))): tyres(5670.4 + u * 0.99, 763.4 + v, n)       # (the day's worn ones, and some that rolled)
for x, z, a in ((5668.6, 765.0, 0.4), (5669.2, 762.3, 1.9)): t = L.T(x, z, math.degrees(a)).small(); y = M.ground(x, z); t.lathe('paint', 0, 0, [(0.17, y + 0.03), (0.28, y), (0.31, y + 0.05), (0.31, y + 0.16), (0.28, y + 0.2), (0.17, y + 0.17)], RUBBER, 12, cap=False)
N_ = 188.0; west = lambda s, o=0.0: (5651.3 - 0.141 * (s - 768) + o, s)                        # (the tow vans along the west side, noses north, one with its trailer's ramps down)
L.car(*west(767.4), N_ + 1, 'hiace #2f5f95'); L.carrier(*west(774.2), N_ + 90); L.car(*west(774.4), N_, 'e30 ~b9bdc1', lift=0.55); L.car(*west(785.6, 0.2), N_ - 2, 'hiace #9a6a3c'); L.carrier(*west(792.4, 0.2), N_ + 88)
L.drums(*west(781.6, -0.8), 20, 2); L.cooler(*west(781.4, 0.9), 30); [L.chair(*west(782.4 + e, 0.8 + o), d, c) for e, o, d, c in ((0, 0.9, 80, 0xb86f86), (-1.6, 1.2, 40, 0x5f9ea8))]

# ================================================================ where people sat a minute ago: the bank behind the tyres, over the second bend
ED = ((EAST[1][0] - EAST[0][0]) / math.dist(EAST[0], EAST[1]), (EAST[1][1] - EAST[0][1]) / math.dist(EAST[0], EAST[1])); out = (ED[1], -ED[0]); on = lambda s, o: (EAST[0][0] + ED[0] * s + out[0] * o, EAST[0][1] + ED[1] * s + out[1] * o); back = look(-out[0], -out[1])        # (s along the wall, o metres behind it)
for i, (s, o, a, c) in enumerate(((13.2, 3.4, -8, 0xb86f86), (14.1, 3.3, 6, 0x5f9ea8), (15.8, 3.7, 14, 0xc9a24d), (16.7, 3.5, -4, 0x8d6fb8), (19.4, 3.6, 10, 0x5f9ea8), (20.6, 5.2, -30, 0xb86f86), (11.2, 5.0, 24, 0xc9a24d))): L.chair(*on(s, o), back + a, c)
L.parasol(*on(15.0, 5.0), 0xe58f9e); L.cooler(*on(17.6, 3.6), back + 20); L.grill(*on(21.6, 6.8)); L.boombox(*on(15.0, 3.9), back); L.gazebo(*on(23.6, 6.4), back, 3.0, 0x9fc9d9); L.picnic(*on(23.6, 6.2), back + 90); L.rubbish(*on(18.6, 6.4)); tyres(*on(12.4, 4.0), 2)
for s, o, a, t, c in ((14.6, 2.6, -6, '100', ROSE), (16.3, 2.5, 8, '98', 0x9fd0c2), (19.9, 2.7, -12, '100', 0xf0c76a)):                                  # (the cards they held up)
    T = L.T(*on(s, o), back + a); F = T.small(); y = L.gy(T); hold(0.6); F.bar('wood', (0, 0, y - 0.1), (0.06, -0.03, y + 0.85), 0.04, 0.025, WOOD, skip='az'); F.box('paint', -0.3, 0.42, 0, 0.012, y + 0.78, y + 1.24, c, ''); hold(1.0); L.word(F, 0.06, 0.016, y + 0.88, t, 0.27, PLUM, keep=0.5); L.word(L.T(*on(s, o), back + a + 180).small(), -0.06, 0.004, y + 0.88, t, 0.27, PLUM, keep=0.5)
b0, b1 = on(1.6, 2.2), on(10.6, 2.2); L.banner(b0, b1, 1.35, 'SAVU SAKENEE', 0.62, CREAM, 0x6a4a8c); L.bunting([on(11.8, 7.6), on(17.0, 8.0), on(25.4, 8.6)], 3.0)

# ================================================================ light: floods from outside the bends, the runway's own low lamps along its edges, blue ones along the taxiway
L.flood(5651.4, 733.0, 270, 8.5, 2, COOL, 11, 0.07); L.flood(*on(27.4, 2.4), back + 8, 8.5, 2, 0xffe6c4, 10, 0.07); L.flood(5683.4, 761.6, look(-0.5, -1), 8.5, 2, 0xffe6c4, 12, 0.06)
def low(x, z, col, k=0.22): u, v = uv((x, z)); y = g(x, z); hold(0.6); L.f.lathe('paint', u, v, [(0.12, y), (0.1, y + 0.05), (0.035, y + 0.08), (0.035, y + 0.24)], 0xe8a13c, 6); hold(0.15); L.f.lathe('lamp', u, v, [(0.06, y + 0.24), (0.06, y + 0.32), (0.0, y + 0.37)], col, 6); hold(1.0); L.pool(x, z, 1.4, col, k, 8)
for i in range(5): low(5650.6 - 0.141 * i * 9, 762 + i * 9, 0xffe2a8)
for i in range(4): low(5710.4 + 6.6 * i, 768.0 + 8.8 * i, 0x9fb4ff, 0.26); low(5735.6 + 6.6 * i, 764.6 + 8.8 * i, 0x9fb4ff, 0.26)

# ================================================================ what a hard day leaves: a bumper torn off behind the wall, cable ties and a roll of tape by it
def bumper(x, z, a, col):
    T = L.T(x, z, a); F = T.small(); y = L.gy(T); hold(0.7); A_ = [(-0.92, -0.5), (-0.86, -0.12), (-0.62, 0.1), (0, 0.17), (0.62, 0.1), (0.86, -0.12), (0.9, -0.3)]
    for (u, v), (p, r) in zip(A_, A_[1:]):
        n = (v - r, p - u)
        for e, o in ((1, 1), (0.86, -1)): T.face('paint', [(u, v, y + 0.02), (p, r, y + 0.02), (p * 0.97, r - 0.03, y + 0.42), (u * 0.97, v - 0.03, y + 0.42)], dim(col, e), (n[0] * o, n[1] * o, 0.1 * o))
    F.box('paint', -0.42, 0.42, 0.16, 0.175, y + 0.1, y + 0.24, DARK, 'n'); F.face('paint', [(-0.7, 0.09, y + 0.3), (-0.4, 0.13, y + 0.27), (-0.38, 0.13, y + 0.33), (-0.7, 0.09, y + 0.36)], 0x33313a, (0, 1, 0)); F.lathe('paint', 0.5, 0.55, [(0.07, y), (0.07, y + 0.05), (0.04, y + 0.05)], 0xc9ccd2, 9); hold(1.0)
bumper(*on(9.4, 1.3), back + 160, 0xf3f1ec); bumper(5656.0, 752.4, 60, 0xef7a3e)

L.done()
