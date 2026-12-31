"""Hulls and deckhouses for the boats in Helsinki's harbours: each stands in a Turn whose u runs from stern to bow, v to starboard, 0 at the hull's middle, y the
sea's level 0. A boat here is drawn only; nobody but a jumping car meets it."""
import math

from hel import IRON, WHITE, dim


def plan(L, W, bow=0.3, stern=0.86, n=9):
    """A hull's outline seen from above, from the stern's port corner round the bow: [(u, v)...], bow: the share of its length that draws in."""
    half = [(-L / 2, W / 2 * stern), (-L / 2 + 0.12 * L, W / 2)]
    for i in range(n + 1): e = i / n; half.append((L / 2 - bow * L * (1 - e), W / 2 * (1 - e ** 2.2)))
    return [(u, v) for u, v in half] + [(u, -v) for u, v in half[-2::-1]]


def hull(t, L, W, H, col, bands=(), bow=0.3, rake=0.0, sheer=0.0, deck=0x9a8f80, flare=0.86, under=0.25, part='metal', stern=0.86, n=9, plates=0):
    """The hull from under the water to the deck's edge at H: bands [(share of the height, colour)...] from below up, rake: how far the bow leans out over the
    water, sheer: how much higher the deck's edge stands at the bow; plates: a big ship's sides in plates of that many metres, no two of quite one tone. Returns the deck's outline."""
    O = plan(L, W, bow, stern, n)
    if plates: O = [q for a, b in zip(O, O[1:]) for m in [max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / plates))] for q in [(a[0] + (b[0] - a[0]) * i / m, a[1] + (b[1] - a[1]) * i / m) for i in range(m)]] + [O[-1]]
    m = len(O); rows = sorted({-under, 0.0, *[b * H for b, _ in bands], H})
    def at(q, y):
        e = max(0.0, min(1.0, y / H)); g = flare + (1 - flare) * e ** 0.6; r = max(0.0, (q[0] - L / 2 + bow * L) / (bow * L)); return (q[0] + rake * (e - 1) * r, q[1] * g, y + (sheer * r * r * e if y > 0 else 0))
    def tone(y): cs = [k for b, k in bands if y < b * H - 1e-6]; return cs[0] if cs else col
    for a, b in zip(rows, rows[1:]):
        for i in range(m - 1): p, q = O[i], O[i + 1]; t.face(part, [at(p, a), at(q, a), at(q, b), at(p, b)], dim(tone((a + b) / 2), 0.965 + 0.05 * ((i * 7 + int(b * 3)) % 5) / 4) if plates else tone((a + b) / 2), ((p[0] + q[0]) * 0.02 + (abs(q[1] - p[1]) if p[0] > 0.2 * L else 0), (p[1] + q[1]) or 0.01, 0))
        p, q = O[0], O[-1]; t.face(part, [at(p, a), at(q, a), at(q, b), at(p, b)], tone((a + b) / 2), (-1, 0, 0))
    if deck is None: return O                                                       # (the boat lays its own)
    D = [at(p, H) for p in O]; t.face('wood' if part == 'metal' and not plates else part, [(p[0], p[1], p[2] - 0.05) for p in D], deck, (0, 0, 1))
    return O


def house(t, u0, u1, W, y0, y1, col, front=0.0, back=0.0, win=None, glass=0x3a4652, roof=None, nose=0.0, over=0.25, part='metal', gap=1.5, w=1.05, top=True):
    """A deckhouse from u0 (aft) to u1 (forward), W wide: front, back: how far those walls lean in at the top; nose: how far the front is drawn out to a point; win
    (y0, y1): a row of windows every `gap` metres, `w` wide (w None: one band of glass); roof: its colour."""
    h = W / 2; P = [((u0, -h), (u0 + back, -h)), ((u1, -h), (u1 - front, -h)), *([((u1 + nose, 0), (u1 + nose - front, 0))] if nose else []), ((u1, h), (u1 - front, h)), ((u0, h), (u0 + back, h))]; m = len(P); s = t.small()
    for i in range(m):
        (a, A), (b, B) = P[i], P[(i + 1) % m]; o = (b[1] - a[1], a[0] - b[0], 0.0); L = math.hypot(b[0] - a[0], b[1] - a[1])
        t.face(part, [(*a, y0), (*b, y0), (*B, y1), (*A, y1)], col, o)
        if win:
            g = lambda e, y, out=0.03: ((a[0] + (b[0] - a[0]) * e) * (1 - (y - y0) / (y1 - y0)) + (A[0] + (B[0] - A[0]) * e) * (y - y0) / (y1 - y0) + o[0] / L * out, a[1] + (b[1] - a[1]) * e + o[1] / L * out, y)
            if w is None: t.face('glass', [g(0.4 / L, win[0]), g(1 - 0.4 / L, win[0]), g(1 - 0.4 / L, win[1]), g(0.4 / L, win[1])], glass, o); n = max(1, round(L / gap)); [s.face(part, [g(j / n - 0.05 / L, win[0], 0.05), g(j / n + 0.05 / L, win[0], 0.05), g(j / n + 0.05 / L, win[1], 0.05), g(j / n - 0.05 / L, win[1], 0.05)], col, o) for j in range(1, n)]
            else:
                n = max(1, int((L - 0.5) / gap))
                for j in range(n): c = (L - (n - 1) * gap) / 2 + j * gap; t.face('glass', [g((c - w / 2) / L, win[0]), g((c + w / 2) / L, win[0]), g((c + w / 2) / L, win[1]), g((c - w / 2) / L, win[1])], dim(glass, 0.85 + 0.1 * ((j * 7) % 4)), o)
    if top:
        c = roof if roof is not None else dim(col, 0.98); e = over; cu = sum(q[1][0] for q in P) / m; R = [(q[1][0] + math.copysign(e, q[1][0] - cu), q[1][1] + (math.copysign(e, q[1][1]) if q[1][1] else 0)) for q in P]
        t.face(part, [(*q, y1 + 0.12) for q in R], c, (0, 0, 1)); t.face(part, [(*q, y1) for q in R], dim(c, 0.8), (0, 0, -1))
        for i in range(m): a, b = R[i], R[(i + 1) % m]; t.face(part, [(*a, y1), (*b, y1), (*b, y1 + 0.12), (*a, y1 + 0.12)], c, (b[1] - a[1], a[0] - b[0], 0))


def rail(t, pts, y, h=1.0, col=0xe8e8e4, every=1.5, rows=2, r=0.03):
    """A ship's railing along points (u, v)."""
    s = t.small()
    for a, b in zip(pts, pts[1:]):
        L = math.hypot(b[0] - a[0], b[1] - a[1]); n = max(1, round(L / every)); q = lambda e: (a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e)
        for i in range(rows): t.k.bar('metal', (*t.P(*a), y + h * (i + 1) / rows), (*t.P(*b), y + h * (i + 1) / rows), r * 1.3, r * 1.3, col, 'be')
        for i in range(n): s.bar('metal', (*q(i / n), y), (*q(i / n), y + h), r, r, col, 'be')


def rings(t, L, W, y, n=3, col=0xe2683c):
    """Lifebuoys on the sides."""
    s = t.small()
    for g in (-1, 1):
        for i in range(n):
            u = -L * 0.3 + L * 0.6 * i / max(1, n - 1); q = [(u + 0.36 * math.cos(a), g * W, y + 0.36 * math.sin(a)) for a in (2 * math.pi * j / 10 for j in range(11))]; s.tube('paint', q, 0.07, col, 5)


def cruiser(t, L, W, col=WHITE, stripe=None, name=None, open_top=True, seats=0x3f6f9c, hullcol=None):
    """A sightseeing boat: a low hull, one long glazed saloon, a sun deck on it with a railing and benches, a wheelhouse forward."""
    hc = hullcol or col; O = hull(t, L, W, 1.5, hc, [(0.2, 0x5a2f2c), *([(0.62, hc), (0.82, stripe)] if stripe else [])], bow=0.28, rake=1.2, sheer=0.7)
    house(t, -L * 0.42, L * 0.2, W * 0.84, 1.45, 3.75, col, front=0.5, back=0.0, win=(2.25, 3.35), w=None, gap=1.6, nose=0.8, over=0.2)
    house(t, L * 0.06, L * 0.17, W * 0.42, 3.85, 6.0, col, front=0.5, back=0.15, win=(4.85, 5.7), w=None, gap=0.9)
    h = W * 0.42; rail(t, [(L * 0.05, -h), (-L * 0.42, -h), (-L * 0.42, h), (L * 0.05, h)], 3.85, 1.0, col=0xdfe2e4)
    if open_top:
        for i in range(int(L * 0.4 / 1.5)):
            u = -L * 0.39 + 1.5 * i
            for g in (-1, 1): t.small().box('wood', u - 0.22, u + 0.22, g * 0.35, g * (h - 0.35), 4.2, 4.28, seats, ''); t.small().box('wood', u - 0.26, u - 0.2, g * 0.35, g * (h - 0.35), 4.28, 4.75, seats, '')
    t.tube('metal', [(L * 0.1, 0, 6.0), (L * 0.08, 0, 8.4)], 0.05, 0xd8dadb, 5); rings(t, L, W * 0.42 + 0.06, 2.0, 3); t.small().tube('metal', [(L * 0.26, -0.9, 2.1), (L * 0.42, 0, 2.6), (L * 0.26, 0.9, 2.1)], 0.03, 0xdfe2e4, 4)
    return O


# ---------------------------------------------------------------- the big ships: a hull with straight sides, its decks of cabins over it, bridge, funnel, boats
def letters(t, text, u, y, v, h, col, out=0.12, space=1.0, font='/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf'):
    """A name on both sides of a hull, u its middle, y its foot, v how far out the side stands."""
    for g in (-1, 1): F = t.front((-g * 80 + u, g * v), (g * 80 + u, g * v), y + h, y, col, part='paint', proud=0.0, yg=lambda s: y); F.sign(80, y, text, h, col, 0.02, o=out, font=font, space=space, part='paint')


def patch(t, pts, v, col, out=0.08):
    """A flat painted shape on both sides: points (u, y)."""
    for g in (-1, 1): t.face('paint', [(u, g * (v + out), y) for u, y in pts], col, (0, g, 0))


def lifeboat(t, u, v, y, L=9.4, col=0xe8712c, low=0xf2f0ec):
    s = t.small(); g = math.copysign(1, v); w = 1.55
    P = [(-L / 2, 0.55), (-L / 2 + 1.1, 1.0), (L / 2 - 1.8, 1.0), (L / 2, 0.15)]; rows = [(0.0, 0.45, low), (0.9, 1.0, low), (1.5, 1.0, col), (2.5, 0.62, col)]
    ring = lambda e: [(u + p, v + w * q * e) for p, q in P] + [(u + p, v - w * q * e) for p, q in P[::-1]]
    for (a, ea, _), (b, eb, c) in zip(rows, rows[1:]):
        A, B = ring(ea), ring(eb); n = len(A)
        for i in range(n): j = (i + 1) % n; m = ((A[i][0] + A[j][0]) / 2 - u, (A[i][1] + A[j][1]) / 2 - v); s.face('paint', [(*A[i], y + a), (*A[j], y + a), (*B[j], y + b), (*B[i], y + b)], c, (m[0] * 0.15, m[1], 0.1))
    s.face('paint', [(*p, y + 2.5) for p in ring(0.62)], dim(col, 1.05), (0, 0, 1))
    for e in (-L * 0.32, L * 0.32): t.k.bar('metal', (*t.P(u + e, v - g * 1.9), y + 3.6), (*t.P(u + e, v + g * 0.3), y + 3.9), 0.24, 0.34, 0xdddcd8, 'be'); t.k.bar('metal', (*t.P(u + e, v), y + 2.5), (*t.P(u + e, v), y + 3.8), 0.08, 0.08, IRON, 'be')


def funnel(t, u, L, W, y0, y1, col, cap=0x23262b, lean=1.6, band=None, v=0.0):
    """A funnel with rounded ends, leaning aft; band (share, share, colour)."""
    n = 16; O = [(L / 2 * math.copysign(abs(math.cos(a)) ** 0.8, math.cos(a)), W / 2 * math.copysign(abs(math.sin(a)) ** 0.8, math.sin(a))) for a in (2 * math.pi * i / n for i in range(n))]
    cuts = sorted({0.0, 0.86, 1.0, *(band[:2] if band else ())}); at = lambda q, e: (u + q[0] * (1 - 0.12 * e) - lean * e, v + q[1] * (1 - 0.12 * e), y0 + (y1 - y0) * e)
    for a, b in zip(cuts, cuts[1:]):
        c = cap if a >= 0.86 else band[2] if band and band[0] <= a < band[1] else col
        for i in range(n): p, q = O[i], O[(i + 1) % n]; t.face('paint', [at(p, a), at(q, a), at(q, b), at(p, b)], c, (p[0] + q[0], p[1] + q[1], 0))
    t.face('paint', [at(q, 1.0) for q in O], 0x17191c, (0, 0, 1))
    for g in (-0.22, 0.0, 0.22): t.lathe('metal', u - lean + g * L, v, [(0.42, y1 - 0.2), (0.42, y1 + 1.5), (0.0, y1 + 1.4)], 0x33363a, 8)


def mast(t, u, y, h, col=0xe9e9e5):
    s = t.small(); t.box('metal', u - 0.5, u + 0.5, -0.5, 0.5, y, y + h * 0.55, col, 'b'); s.tube('metal', [(u, 0, y + h * 0.5), (u, 0, y + h)], 0.12, col, 6)
    for e, w in ((0.45, 3.4), (0.62, 2.4)): t.box('metal', u - 0.25, u + 0.6, -w, w, y + h * e, y + h * e + 0.2, col, ''); s.box('metal', u + 0.6, u + 0.85, -w * 0.7, w * 0.7, y + h * e + 0.5, y + h * e + 0.8, 0xf4f3ef, '')
    for v in (-2.6, 2.6): t.lathe('paint', u - 1.2, v, [(0.0, y + 0.2), (0.95, y + 0.75), (1.1, y + 1.4), (0.8, y + 2.1), (0.0, y + 2.45)], 0xf3f2ee, 10)


def liner(t, L, W, spec):
    """A ferry of some 200 m: spec: hull (height), bands, col, decks [(first u, last u, floor, height, windows (gap, width, height, up from the floor) or None, share of the width)], bridge (u, y), funnels, boats [(u...), y], top."""
    H, h = spec['hull'], W / 2; c = spec.get('col', WHITE); bow = spec.get('bow', 0.2); O = hull(t, L, W, H, c, spec['bands'], bow=bow, rake=spec.get('rake', 9.0), sheer=2.2, deck=spec['deck'], flare=1.0, stern=1.0, under=0.4, n=14, part='paint', plates=9)
    ship = t.small()
    for i, (u0, u1, y0, dy, win, share) in enumerate(spec['decks']):
        kw = dict(part='paint'); last = i == len(spec['decks']) - 1 or spec['decks'][i + 1][1] < u1 - 0.8 or spec['decks'][i + 1][0] > u0 + 0.8 or spec['decks'][i + 1][5] < share - 0.01
        if win: kw.update(win=(y0 + win[3], y0 + win[3] + win[2]), gap=win[0], w=win[1])
        house(t, u0, u1, W * share, y0, y0 + dy, c, front=0.35, back=0.0, nose=spec.get('nose', 2.6), over=0.35, top=last, roof=spec['deck'], glass=0x33404c, **kw)
        if last: y = y0 + dy + 0.12; q = W * share / 2; rail(t, [(u1 - 1.0, -q), (u0, -q), (u0, q), (u1 - 1.0, q)], y, 1.1, every=3.2)
    u, y = spec['bridge']; house(t, u - 9.5, u, W * 0.94, y, y + 3.0, c, front=-0.9, back=0.0, win=(y + 1.05, y + 2.35), w=None, gap=1.6, nose=2.0, over=0.5, roof=c, glass=0x222c36, part='paint')
    for g in (-1, 1): t.box('paint', u - 4.6, u - 1.0, g * (W * 0.47), g * (h + 1.9), y, y + 2.9, c, ''); t.box('glass', u - 4.7, u - 0.9, g * (W * 0.47 + 0.2), g * (h + 1.96), y + 1.1, y + 2.3, 0x222c36, 'tb')
    mast(t, u - 6.5, y + 3.0, 9.5)
    for f_ in spec['funnels']: funnel(t, **f_)
    us, yb = spec['boats']
    for a in us:
        for g in (-1, 1): lifeboat(t, a, g * (h + 0.75), yb)
    for a, b, y0, y1, w, col in spec.get('houses', ()): house(t, a, b, w, y0, y1, col, front=0.5, back=0.3, win=(y0 + 0.9, min(y1 - 0.5, y0 + 2.3)), gap=2.2, w=1.5, roof=dim(col, 0.96), part='paint')
    # the stern: two doors for the cars and the mooring deck's openings over them
    for a, b in ((-0.36, -0.04), (0.04, 0.36)): t.face('paint', [(-L / 2 - 0.06, a * W, 2.1), (-L / 2 - 0.06, b * W, 2.1), (-L / 2 - 0.06, b * W, 7.6), (-L / 2 - 0.06, a * W, 7.6)], dim(spec.get('door', c), 0.86), (-1, 0, 0))
    for a, b in ((-0.44, -0.16), (0.16, 0.44)): t.face('paint', [(-L / 2 - 0.05, a * W, 8.3), (-L / 2 - 0.05, b * W, 8.3), (-L / 2 - 0.05, b * W, H - 0.25), (-L / 2 - 0.05, a * W, H - 0.25)], 0x20262d, (-1, 0, 0))
    return O


def breaker(t, L, W, col=0x1d2c4c, name=None):
    """A state icebreaker: a high dark hull without a transom, its white house stepping up amidships, two funnels abreast, the working deck aft."""
    H = 7.6; hull(t, L, W, H, col, [(0.12, 0x7a2f2c)], bow=0.34, rake=5.0, sheer=2.0, deck=0x4f8f6c, flare=0.8, stern=0.62, under=0.4, n=10, part='paint', plates=8); c = 0xeceae4
    patch(t, [(-L * 0.36, 6.3), (L * 0.14, 6.3), (L * 0.14, 6.9), (-L * 0.36, 6.9)], W / 2 * 0.985, 0xf0eee8)
    for u0, u1, y0, y1, w in ((-0.18, 0.27, H, H + 3.0, 0.8), (-0.14, 0.24, H + 3.0, H + 5.8, 0.72), (-0.1, 0.21, H + 5.8, H + 8.6, 0.64), (-0.02, 0.18, H + 8.6, H + 11.2, 0.56)): house(t, u0 * L, u1 * L, W * w, y0, y1, c, front=0.3, back=0.2, win=(y0 + 1.0, y0 + 1.9), gap=2.3, w=0.9, nose=1.2, roof=0x5d9a78, over=0.4, part='paint')
    y = H + 11.2; house(t, 0.05 * L, 0.17 * L, W * 0.98, y, y + 3.1, c, front=-0.5, win=(y + 1.1, y + 2.4), w=None, gap=1.5, nose=1.0, roof=c, glass=0x222c36, part='paint')
    for g in (-1, 1): funnel(t, u=-0.075 * L, L=6.0, W=3.4, y0=H + 5.8, y1=H + 15.5, col=c, lean=0.5, band=(0.6, 0.86, 0x24406e), v=g * W * 0.2)
    mast(t, 0.08 * L, y + 3.1, 10.5); s = t.small(); s.bar('metal', (*t.P(-0.2 * L, 5.0), H + 0.2), (*t.P(-0.2 * L, 5.0), H + 6.5), 0.9, 0.9, 0xe0a83c, 'be'); s.bar('metal', (*t.P(-0.2 * L, 5.0), H + 6.3), (*t.P(-0.4 * L, 1.0), H + 8.4), 0.5, 0.6, 0xe0a83c, 'be')
    for g in (-1, 1): lifeboat(t, 0.02 * L, g * W * 0.42, H + 3.4, 7.0)
