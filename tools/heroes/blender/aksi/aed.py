"""What stands in the gardens round the brown house and the white one on Angerja tänav, Äksi: three greenhouses, the two trampolines, the
children's house on its posts, the small seesaw and the water tank. Places and shapes from the Land Board's slanted air photos of 2024.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *                                                   # noqa: F401,F403,E402
from kit import S, Lot, Street, beam, box4, homes, math, planks, post, quad, rnd, shade, tube, unit      # noqa: E402

G = Street((-1739.0, -13238.0), 24.0)
PANE, FRAME = 0xd3dee4, 0xdfe2e4


def lot(x, z, tx, tz, along, out, base):
    """A thing's own frame round its middle (x, z): s along (tx, tz), from 0 to `along`; r from 0 back to -out."""
    l = math.hypot(tx, tz); tx, tz = tx / l, tz / l; nx, nz = -tz, tx; O = (x - tx * along / 2 + nx * out / 2, z - tz * along / 2 + nz * out / 2)
    return Lot(G, O, (O[0] + tx, O[1] + tz), base)


def pane(k, P, col=PANE, o=(0, 0, 1)):
    """A sheet one looks through, seen from both sides."""
    quad(k, 'clear', P, col, o); quad(k, 'clear', [tuple(c - 0.012 * v for c, v in zip(p, o)) for p in P], shade(col, 0.9), tuple(-v for v in o))


def beds(k, s0, s1, r0, r1, seed, green=(0x7f9a5c, 0x6f8c56, 0x8fa468)):
    """What grows inside: dark earth in two beds with a path of boards, and leaves on canes."""
    g = lambda s, r: k.ground(s, r) + 0.05; m = (r0 + r1) / 2
    for a, b in ((r0 + 0.15, m - 0.25), (m + 0.25, r1 - 0.15)):
        quad(k, 'wall', [(s0 + 0.15, b, g(s0, b) + 0.08), (s1 - 0.15, b, g(s1, b) + 0.08), (s1 - 0.15, a, g(s1, a) + 0.08), (s0 + 0.15, a, g(s0, a) + 0.08)], 0x6d5c52, (0, 0, 1))
        n = max(3, round((s1 - s0) / 0.8))
        for i in range(n):
            s, r = s0 + 0.45 + (s1 - s0 - 0.9) * i / (n - 1), (a + b) / 2 + 0.2 * (rnd(seed, i, a) - 0.5); y = g(s, r); h = 0.8 + 0.6 * rnd(seed, i, 'h')
            for j in range(4):
                e = 6.283 * rnd(seed, i, j); w = 0.16 + 0.12 * rnd(seed, i, j, 'w'); y0 = y + h * j / 4.5; c, d = math.cos(e) * w, math.sin(e) * w; quad(k, 'wall', [(s - c, r - d, y0), (s + c, r + d, y0), (s + c * 0.7, r + d * 0.7, y0 + h / 3), (s - c * 0.7, r - d * 0.7, y0 + h / 3)], shade(green[j % 3], 0.85 + 0.3 * rnd(seed, i, j, 'c')), (-d, c, 0.4)); quad(k, 'wall', [(s + c, r + d, y0), (s - c, r - d, y0), (s - c * 0.7, r - d * 0.7, y0 + h / 3), (s + c * 0.7, r + d * 0.7, y0 + h / 3)], shade(green[j % 3], 0.8), (d, -c, 0.4))
    quad(k, 'wood', [(s0 + 0.1, m + 0.22, g(s0, m) + 0.04), (s1 - 0.1, m + 0.22, g(s1, m) + 0.04), (s1 - 0.1, m - 0.22, g(s1, m) + 0.04), (s0 + 0.1, m - 0.22, g(s0, m) + 0.04)], 0xb39d8c, (0, 0, 1))


# ------------------------------------------------------------------ the round topped one by the thuja row
A = lot(-1747.2, -13256.8, 0.775, -0.63, 6.0, 2.9, 24.0)


def kaar(k):
    L, W, H = 6.0, 2.9, 2.15; N = 8; y0 = min(k.ground(s, r) for s in (0, L) for r in (0, -W)) - 0.1
    arc = [(-W / 2 + W / 2 * math.sin(a) * (1.0 if abs(a) < 1.5 else 1), y0 + 0.1 + H * max(0.0, math.cos(a)) ** 0.72) for a in [-math.pi / 2 + math.pi * i / N for i in range(N + 1)]]
    for i in range(N):
        (r, y), (q, z) = arc[i], arc[i + 1]; o = (0, -(z - y), q - r); o = o if o[2] >= 0 else tuple(-v for v in o); l = math.hypot(o[1], o[2]) or 1; pane(k, [(0, r, y), (L, r, y), (L, q, z), (0, q, z)], shade(PANE, 0.94 + 0.12 * rnd('ka', i)), (0, o[1] / l, o[2] / l))
    for j in range(7):
        s = L * j / 6; tube(k, [(s, r, y) for r, y in arc], 0.018, FRAME, 4)
    for r, y in arc[1::2] + [arc[N // 2]]: tube(k, [(0, r, y + 0.005), (L, r, y + 0.005)], 0.012, FRAME, 4)
    for s, w in ((0, -1), (L, 1)):
        P = [(s, r, y) for r, y in arc]
        for i in range(N): pane(k, [(s, arc[i][0], y0), (s, arc[i + 1][0], y0), P[i + 1], P[i]], shade(PANE, 0.97), (w, 0, 0))
        for r in (-W / 2 - 0.42, -W / 2 + 0.42): tube(k, [(s, r, y0), (s, r, y0 + 1.95)], 0.02, FRAME, 4)
        tube(k, [(s, -W / 2 - 0.42, y0 + 1.95), (s, -W / 2 + 0.42, y0 + 1.95)], 0.02, FRAME, 4); tube(k, [(s, -W / 2 - 0.42, y0 + 0.95), (s, -W / 2 + 0.42, y0 + 0.95)], 0.014, FRAME, 4)
    for r in (0, -W): beam(k, 'wood', (0, r, y0), (L, r, y0), 0.09, 0.2, 0x9d8573)
    beds(k, 0, L, -W, 0, 'kab')


# ------------------------------------------------------------------ the gabled ones: glass in pale frames
def glasshouse(k, L, W, eave, ridge, bays, seed, foot=0.18, strip=None, door=True):
    y0 = min(k.ground(s, r) for s in (0, L) for r in (0, -W)) - 0.15; f = max(k.ground(s, r) for s in (0, L) for r in (0, -W)) + foot; e, t = f + eave, f + ridge; m = -W / 2
    for r, w in ((0, 1), (-W, -1)):                                                                      # (the foot, the long sides, the slopes)
        quad(k, 'wall', [(0, r, y0), (L, r, y0), (L, r, f), (0, r, f)], 0xb1aaa4, (0, w, 0)); quad(k, 'wall', [(0, r - 0.1 * w, f), (L, r - 0.1 * w, f), (L, r, f), (0, r, f)], 0xbab3ac, (0, 0, 1))
        for i in range(bays):
            a, b = L * i / bays, L * (i + 1) / bays; pane(k, [(a, r, f), (b, r, f), (b, r, e), (a, r, e)], shade(PANE, 0.93 + 0.12 * rnd(seed, i, r)), (0, w, 0)); g = (t - e) / (W / 2); l = math.hypot(1, g)
            pane(k, [(a, r, e), (b, r, e), (b, m, t), (a, m, t)], shade(PANE, 0.93 + 0.14 * rnd(seed, i, r, 'r')), (0, g * w / l, 1 / l))
        for i in range(bays + 1): s = L * i / bays; tube(k, [(s, r, f), (s, r, e), (s, m, t)], 0.02 if i % 4 else 0.032, FRAME, 4)
        for y in (f + 0.03, f + eave / 2, e): tube(k, [(0, r, y), (L, r, y)], 0.022, FRAME, 4)
        if strip: q = lambda u: (r + (m - r) * u, e + (t - e) * u + 0.02); quad(k, 'wall', [(0, *q(0.86)), (L, *q(0.86)), (L, *q(1.0)), (0, *q(1.0))], strip, (0, w * 0.4, 1))
        else: tube(k, [(0, (r + m) / 2, (e + t) / 2), (L, (r + m) / 2, (e + t) / 2)], 0.014, FRAME, 4)
    tube(k, [(0, m, t + 0.01), (L, m, t + 0.01)], 0.03, FRAME, 5)
    for s, w in ((0, -1), (L, 1)):
        quad(k, 'wall', [(s, 0, y0), (s, -W, y0), (s, -W, f), (s, 0, f)], 0xb1aaa4, (w, 0, 0)); pane(k, [(s, 0, f), (s, -W, f), (s, -W, e), (s, 0, e)], shade(PANE, 0.98), (w, 0, 0)); pane(k, [(s, 0, e), (s, -W, e), (s, m, t)], shade(PANE, 1.02), (w, 0, 0)) if False else quad(k, 'clear', [(s, 0, e), (s, -W, e), (s, m, t)], PANE, (w, 0, 0))
        for r in (m - 0.45, m + 0.45): tube(k, [(s + 0.01 * w, r, f), (s + 0.01 * w, r, e + (t - e) * (1 - 0.45 / (W / 2)) * 0.9)], 0.022, FRAME, 4)
        tube(k, [(s, 0, e), (s, -W, e)], 0.022, FRAME, 4); tube(k, [(s + 0.03 * w, m + 0.38, f + 0.9), (s + 0.03 * w, m + 0.38, f + 1.05)], 0.012, 0x6d7078, 4)
    beds(k, 0, L, -W, 0, (seed, 'b'))


B = lot(-1749.7, -13264.6, 0.77, -0.635, 4.2, 3.0, 23.7)


def klaas(k): glasshouse(k, 4.2, 3.0, 1.6, 2.45, 6, 'kl')


C = lot(-1729.5, -13214.3, -0.59, -0.807, 15.2, 4.7, 25.0)


def pikk(k): glasshouse(k, 15.2, 4.7, 1.7, 3.0, 19, 'pk', 0.12, strip=0x5d5f69)


# ------------------------------------------------------------------ the trampolines
D = Lot(G, (-1749.0, -13240.7), (-1748.0, -13240.7), 24.5)
E = Lot(G, (-1722.4, -13216.6), (-1721.4, -13216.6), 24.8)


def ring(R, y, n, a0=0.0): return [(R * math.cos(a0 + 2 * math.pi * i / n), R * math.sin(a0 + 2 * math.pi * i / n), y) for i in range(n)]


def bouncer(k, R, h, n, legs, pad, mat=0x2b2a33, skirt=None):
    """A mat on springs, its ring of padding, its legs with their feet."""
    y = h; O, P, Q = ring(R, y, n), ring(R - 0.3, y + 0.015, n), ring(R, y - 0.07, n); S.poly(k, ring(R - 0.28, y - 0.02, n), mat, (0, 0, 1), 'wall'); S.poly(k, ring(R - 0.28, y - 0.05, n), shade(mat, 0.8), (0, 0, -1), 'wall')
    for i in range(n):
        j = (i + 1) % n; o = tuple((a + b) / 2 for a, b in zip(O[i], O[j]))[:2]; c = shade(pad, 0.95 + 0.1 * rnd('pad', i)); quad(k, 'wall', [O[i], O[j], P[j], P[i]], c, (0, 0, 1)); quad(k, 'wall', [Q[i], Q[j], O[j], O[i]], shade(c, 0.86), (*o, 0)); quad(k, 'wall', [Q[i], Q[j], P[j], P[i]], shade(c, 0.6), (0, 0, -1))
    for i in range(legs):
        a = 2 * math.pi * (i + 0.5) / legs; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); p = lambda d, e, y: (u[0] * d + v[0] * e, u[1] * d + v[1] * e, y); g = k.ground(*p(R, 0, 0)[:2]) + 0.03
        tube(k, [p(R - 0.05, -0.55, y - 0.05), p(R + 0.02, -0.5, g + 0.05), p(R + 0.02, 0.5, g + 0.05), p(R - 0.05, 0.55, y - 0.05)], 0.022, 0x9aa0a8, 5)


def rohevork(k):
    """The green one: arches that cross over the mat and hold the net between them."""
    R, n, h = 1.85, 24, k.ground(0, 0) + 0.72; bouncer(k, R, h, n, 4, 0x3b3a44); M = 6; col = 0x9fe0b4
    for i in range(M):
        for w in (1, -1):                                                                                 # (each arch leans round a third of the ring as it goes up and comes down)
            a0 = 2 * math.pi * i / M; path = []
            for j in range(9): t = j / 8; a = a0 + w * 2 * math.pi / M * t; y = 1.75 * math.sin(math.pi / 2 * t) ** 0.8; path.append(((R + 0.05) * math.cos(a), (R + 0.05) * math.sin(a), h - 0.05 + y))
            tube(k, path, 0.034, shade(col, 0.94 + 0.1 * rnd('rv', i, w)), 5, 'wall')
    A, B = ring(R - 0.02, h + 0.02, 18), ring(R - 0.02, h + 1.6, 18)
    for i in range(18): j = (i + 1) % 18; o = ((A[i][0] + A[j][0]) / 2 / R, (A[i][1] + A[j][1]) / 2 / R, 0); quad(k, 'clear', [A[i], A[j], B[j], B[i]], 0x4a4a55, o)
    # the small seesaw on the lawn beside it, red and white
    s, r = 4.7, 0.4; g = k.ground(s, r); quad(k, 'wall', [(s - 0.75, r - 0.14, g + 0.2), (s + 0.75, r - 0.14, g + 0.52), (s + 0.75, r + 0.14, g + 0.52), (s - 0.75, r + 0.14, g + 0.2)], 0xd0585c, (-0.2, 0, 1)); quad(k, 'wall', [(s - 0.75, r + 0.14, g + 0.14), (s + 0.75, r + 0.14, g + 0.46), (s + 0.75, r + 0.14, g + 0.52), (s - 0.75, r + 0.14, g + 0.2)], 0xb84a50, (0, 1, 0)); quad(k, 'wall', [(s - 0.75, r - 0.14, g + 0.14), (s + 0.75, r - 0.14, g + 0.46), (s + 0.75, r - 0.14, g + 0.52), (s - 0.75, r - 0.14, g + 0.2)], 0xb84a50, (0, -1, 0))
    k.box('wall', s - 0.12, s + 0.12, r - 0.2, r + 0.2, g - 0.05, g + 0.32, 0xe9e6e2)
    for w, y in ((-0.55, 0.25), (0.55, 0.48)): tube(k, [(s + w * 0.8, r - 0.2, g + y + 0.22), (s + w * 0.8, r + 0.2, g + y + 0.22)], 0.016, 0xf0eee9, 4); tube(k, [(s + w * 0.8, r, g + y), (s + w * 0.8, r, g + y + 0.22)], 0.014, 0xf0eee9, 4)


def ring14(k):
    """The big one behind the long greenhouse: a pale blue rim, no net; its ladder, the white tank by the greenhouse's wall."""
    R, h = 2.35, k.ground(0, 0) + 0.9; bouncer(k, R, h, 28, 6, 0xb9e3e4); a = 2.6; u, v = (math.cos(a), math.sin(a)), (-math.sin(a), math.cos(a)); g = k.ground(R * u[0], R * u[1])
    for w in (-0.2, 0.2): tube(k, [((R + 0.05) * u[0] + v[0] * w, (R + 0.05) * u[1] + v[1] * w, h), ((R + 0.5) * u[0] + v[0] * w, (R + 0.5) * u[1] + v[1] * w, g)], 0.02, 0xdadde0, 5)
    for t in (0.3, 0.65): d = R + 0.05 + 0.45 * t; y = h + (g - h) * t; tube(k, [(d * u[0] - v[0] * 0.2, d * u[1] - v[1] * 0.2, y), (d * u[0] + v[0] * 0.2, d * u[1] + v[1] * 0.2, y)], 0.02, 0xdadde0, 5)
    s, r = -5.0, -2.9; g = k.ground(s, r); k.box('wall', s - 0.5, s + 0.5, r - 0.55, r + 0.55, g + 0.14, g + 1.12, 0xe6e8e8); k.box('trim', s - 0.55, s + 0.55, r - 0.6, r + 0.6, g - 0.1, g + 0.14, 0x9fa3a8)
    for i in range(5): y = g + 0.2 + 0.21 * i; tube(k, [(s - 0.53, r - 0.58, y), (s + 0.53, r - 0.58, y), (s + 0.53, r + 0.58, y), (s - 0.53, r + 0.58, y), (s - 0.53, r - 0.58, y)], 0.012, 0xa8adb2, 4)
    for i in range(5):
        for w in (-0.58, 0.58): x = s - 0.53 + 1.06 * i / 4; tube(k, [(x, r + w, g + 0.12), (x, r + w, g + 1.1)], 0.01, 0xa8adb2, 4)
    turned_lid(k, s, r, g + 1.12)


def turned_lid(k, s, r, y): homes.turned(k, [(0.0, y + 0.07), (0.17, y + 0.06), (0.18, y)], 10, 0x3f4048, s, r, to='trim')


# ------------------------------------------------------------------ the children's house on its posts, with a slide and a beam to climb along
F = lot(-1727.2, -13244.8, 0.45, 0.89, 2.1, 1.7, 24.3)


def majake(k):
    L, W, fl = 2.1, 1.7, k.ground(1.0, -0.8) + 1.15; e, t = fl + 1.15, fl + 1.75; m = -W / 2; ORA, DARK = 0xd9a066, 0xb98452; roof = lambda r: t - (t - e) * abs(r - m) / (W / 2)
    for s in (0.05, L - 0.05):
        for r in (-0.05, -W + 0.05): post(k, 'wood', s, r, k.ground(s, r) - 0.3, e, 0.09, shade(DARK, 0.95))
    planks(k, [(-0.55, 0.0), (L, 0.0), (L, -W), (-0.55, -W)], fl, 0xc99a6a, (1.0, 0.0), 0.12, seed='mj', skirt=0.12)
    n = 8
    for i in range(n):                                                                                     # (its walls of upright boards, open window and door)
        for q, o in ((0.0, 1), (-W, -1)):
            a, b = L * i / n, L * (i + 1) / n - 0.012; c = shade(ORA, 0.9 + 0.2 * rnd('mw', i, q))
            for y0, y1 in ((fl, fl + 0.55), (e - 0.2, e)) if 2 < i < 6 else ((fl, e),): quad(k, 'board', [(a, q, y0), (b, q, y0), (b, q, y1), (a, q, y1)], c, (0, o, 0)); quad(k, 'board', [(a, q - 0.03 * o, y0), (b, q - 0.03 * o, y0), (b, q - 0.03 * o, y1), (a, q - 0.03 * o, y1)], shade(c, 0.7), (0, -o, 0))
    for s, o in ((0.0, -1), (L, 1)):
        for i in range(n):
            a, b = -W + W * i / n, -W + W * (i + 1) / n - 0.012; c = shade(ORA, 0.9 + 0.2 * rnd('mg', i, s))
            if o < 0 and 2 < i < 6: P = [(s, a, fl + 1.05), (s, b, fl + 1.05), (s, b, roof(b)), (s, a, roof(a))]
            else: P = [(s, a, fl), (s, b, fl), (s, b, roof(b)), (s, a, roof(a))]
            quad(k, 'board', P, c, (o, 0, 0)); quad(k, 'board', [(p[0] - 0.03 * o, *p[1:]) for p in P], shade(c, 0.7), (-o, 0, 0))
    for w in (1, -1):
        r = m + w * (W / 2 + 0.16); y = roof(m + w * W / 2) - 0.16 * (t - e) / (W / 2); P = [(-0.2, r, y), (L + 0.2, r, y), (L + 0.2, m, t + 0.03), (-0.2, m, t + 0.03)]; quad(k, 'wall', P, 0x86666a, (0, 0.6 * w, 1)); quad(k, 'wall', [(p[0], p[1], p[2] - 0.03) for p in P], 0x9a7a62, (0, -0.6 * w, -1)); beam(k, 'wood', (-0.2, r, y - 0.05), (L + 0.2, r, y - 0.05), 0.03, 0.09, DARK)
    quad(k, 'wall', [(-0.2, m - 0.09, t), (L + 0.2, m - 0.09, t), (L + 0.2, m, t + 0.05), (-0.2, m, t + 0.05)], 0xc6b3ad, (0, -0.5, 1)); quad(k, 'wall', [(-0.2, m, t + 0.05), (L + 0.2, m, t + 0.05), (L + 0.2, m + 0.09, t), (-0.2, m + 0.09, t)], 0xc6b3ad, (0, 0.5, 1))
    for r in (-0.03, -W + 0.03): post(k, 'wood', -0.52, r, k.ground(-0.52, r) - 0.3, fl + 0.7, 0.08, DARK); beam(k, 'wood', (-0.52, r, fl + 0.62), (0.0, r, fl + 0.62), 0.05, 0.07, DARK)
    # the green slide down from its front, a ladder at the side
    g = k.ground(-2.6, -0.45) + 0.12; a, b = (-0.55, fl - 0.02), (-2.75, g); G2 = 0x74b592; p = lambda u: (a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * (u if u < 0.8 else 0.8 + (u - 0.8) * 0.55) * 1.05)
    for i in range(6):
        (s, y), (q, z) = p(i / 6), p((i + 1) / 6)
        quad(k, 'wall', [(q, -0.22, z), (s, -0.22, y), (s, -0.68, y), (q, -0.68, z)], G2, (-0.4, 0, 1)); quad(k, 'wall', [(q, -0.22, z - 0.03), (s, -0.22, y - 0.03), (s, -0.68, y - 0.03), (q, -0.68, z - 0.03)], shade(G2, 0.7), (0.4, 0, -1))
        for r, o in ((-0.22, 1), (-0.68, -1)):
            for d, w in ((0.0, 1), (0.02, -1)): quad(k, 'wall', [(s, r - d * o, y - 0.03), (q, r - d * o, z - 0.03), (q, r - d * o, z + 0.13), (s, r - d * o, y + 0.13)], shade(G2, 0.92), (0, o * w, 0))
    for r in (-1.0, -1.45): beam(k, 'wood', (-0.55, r, fl), (-1.25, r, k.ground(-1.25, r) - 0.05), 0.05, 0.08, DARK)
    for i in range(1, 5): t_ = i / 5; y = fl + (k.ground(-1.25, -1.2) - fl) * t_; beam(k, 'wood', (-0.55 - 0.7 * t_, -0.98, y), (-0.55 - 0.7 * t_, -1.47, y), 0.09, 0.035, 0xc99a6a)
    # what stands on past the slide: a low climbing frame of orange timber
    for s, r in ((-3.7, 0.1), (-3.7, 0.9), (-4.6, 0.3)):
        y = k.ground(s, r); [beam(k, 'wood', (s + w * 0.45, r, y - 0.1), (s, r, y + 0.6), 0.07, 0.07, 0xc97f55) for w in (-1, 1)]
    beam(k, 'wood', (-3.7, 0.1, k.ground(-3.7, 0.1) + 0.6), (-3.7, 0.9, k.ground(-3.7, 0.9) + 0.6), 0.08, 0.08, 0xc97f55)


UNITS = [unit('kaar', A.at, kaar, (3.0, -1.4, 1.0), (-1, 7, -4, 1)), unit('klaas', B.at, klaas, (2.1, -1.5, 1.0), (-1, 5.2, -4, 1)), unit('pikk', C.at, pikk, (7.6, -2.3, 1.2), (-1, 16.2, -5.7, 1)),
         unit('rohevork', D.at, rohevork, (1.5, 0.0, 1.0), (-3, 6, -3, 3)), unit('ring14', E.at, ring14, (-1.2, -0.8, 0.8), (-6.5, 4, -4.5, 4)), unit('majake', F.at, majake, (-1.2, -0.5, 1.0), (-5.5, 3, -2.7, 2))]

if __name__ == '__main__': S.main(UNITS, 'lm-aksiaed')
