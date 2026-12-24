"""A yard off Duntes iela, a small memory of the city's own minibuses under the open sky (24 Dec 2026). Told of it: a works on this street built bus bodies from 1949 and, from the end of
the fifties, the round little minibus with large windows; in 1976 the building of a new, square one began in Jelgava and the street fell quiet. The map has a house by that works' name here;
whether it is one of the very halls we do not know, and nothing of this stands there today: the yard is full of parked vans, which is why it was picked. Minibuses in a row along the
yard's west edge and at its south end, an ambulance and a yellow route taxi at its stop among them; a wooden master form, as such bodies' sheets were once beaten over, on a deck in the
middle; one bus on a lift without its wheels, one as a bare shell on trestles, one in the painting shop's pink glow; crates, drums, printed sheets by years and a board that tells of the
works; on the house's blind end a minibus seven metres long in tube before a painted evening. Made up: every word and sheet, the painting shop, the stop, the form's exact shape.
    <Blender python> tools/riga/blender/cars_raf.py"""
from meetkit import *

L = Life('cars_raf', (1988.0, -4155.0), 'riga'); R = L.r; A = At(L, 1978.7, -4165.95, -25.0); D = A.deg; TAU = 2 * math.pi       # (u along the house's south end, v away from it into the yard)
CREAM_, ROSE, TEAL, REDDY, BLUE_, LEAF, PRIMER, PLY = 0xfaf0dc, 0xf08fb4, 0x5fb0ac, 0xa8322a, 0x3f6f9e, 0x5d8a78, 0xb9705a, 0xd9b483

# ---- the row along the west edge, the row at the south end
ROW = ('raf977 #a8322a', 'raf977 #3f6f9e', 'raf977 #5d8a78', 'raf2203 #e9e3d0', 'raf2203 #8496a6')
for i, c in enumerate(ROW): v = 10.2 + 3.5 * i; A.car(1.5 + 0.11 * (v - 8), v, -90 + R.uniform(-1.2, 1.2), c)
A.car(7.6, 28.2, 180 + 2, 'raf2203a #f2f1ec'); A.car(11.2, 28.4, 180 - 1, 'volga #9fbfd0'); A.car(17.6, 26.2, 90 + 3, 'raf2203 #d9ad35')
for i, (t, w) in enumerate((('1961', 'DEVIŅAS VIETAS'), ('1966', 'JŪRMALAS REISS'), ('1972', 'PASTS UN MAIZE'), ('1978', 'LIELAIS LOGS'), ('1984', 'EKSPEDĪCIJA'))):
    if i % 2 == 0: v = 10.2 + 3.5 * i; easel(L, *A.w(5.0 + 0.11 * (v - 8), v + 1.75), D - 68, [(t, 0.22, 0xffe2a8), (w, 0.085, CREAM_)], 0.64, 0.66)
L.bunting([A.w(-1.7 + 0.11 * (v - 8), v) for v in (6.8, 13.0, 19.2, 25.8)], 3.4, (0xf3b0be, 0xa9d3c4, 0xf3d48a, CREAM_), step=0.6)

# ---- the house's end: a painted evening on a sheet, a minibus in tube over it
T = A.T(0, 0.0); F = T.small(); y = L.gy(T, 0, 1.0); W, B0, B1 = 5.6, y + 3.5, y + 10.2; hold(0.4)
bands = ((0.0, 0x4a3f78, 0.24, 0x6a4a8c), (0.24, 0xffa07a, 0.42, 0xff7f9a), (0.42, 0xff7f9a, 0.7, 0x9a5fa4), (0.7, 0x9a5fa4, 1.0, 0x4a4488))
for a, p, b, q in bands: T.face('sheet', [(-W, 0.34, B0 + (B1 - B0) * a), (W, 0.34, B0 + (B1 - B0) * a), (W, 0.34, B0 + (B1 - B0) * b), (-W, 0.34, B0 + (B1 - B0) * b)], lambda u, v, e, a=a, p=p, b=b, q=q: mixed(p, q, min(1, max(0, ((e - B0) / (B1 - B0) - a) / (b - a)))), (0, 1, 0))
for q in ((-W - 0.09, -W, B0 - 0.09, B1 + 0.09), (W, W + 0.09, B0 - 0.09, B1 + 0.09), (-W, W, B0 - 0.09, B0), (-W, W, B1, B1 + 0.09)): T.box('metal', q[0], q[1], 0.0, 0.37, q[2], q[3], 0xe9e2d6, '')
hz = B0 + (B1 - B0) * 0.24; disc(T, 1.3, 0.355, hz, 2.3, lambda e: mixed(0xff6f9e, 0xffe6a0, e), False, half=True, part='sheet', cuts=[(0.06, 0.1), (0.2, 0.235), (0.35, 0.378), (0.5, 0.52)]); hold(0.4)
F.face('sheet', [(-4.6, 0.352, B0), (4.8, 0.352, B0), (1.45, 0.352, hz), (1.1, 0.352, hz)], 0x35305c, (0, 1, 0))
for a, b, g in ((0.0, 0.26, 1.0), (0.42, 0.58, 0.55), (0.7, 0.8, 0.28)): m = lambda t: 0.1 + (1.27 - 0.1) * t; F.face('sheet', [(m(a) - 0.16 * g, 0.358, B0 + (hz - B0) * a), (m(a) + 0.16 * g, 0.358, B0 + (hz - B0) * a), (m(b) + 0.12 * g, 0.358, B0 + (hz - B0) * b), (m(b) - 0.12 * g, 0.358, B0 + (hz - B0) * b)], 0xfff0c8, (0, 1, 0))
for i in range(9):                                                  # (pines of the coast at its edges)
    u, c = ((-4.7, 1.45), (-4.15, 1.1), (-3.75, 0.8), (-3.45, 0.55), (4.72, 1.4), (4.3, 1.05), (3.98, 0.75), (3.75, 0.55), (3.55, 0.4))[i]; F.face('sheet', [(u - 0.05, 0.353, hz - 0.15), (u + 0.05, 0.353, hz - 0.15), (u + 0.03, 0.353, hz + 1.7 * c), (u - 0.03, 0.353, hz + 1.7 * c)], 0x3a2f58, (0, 1, 0))
    for k, (e, h, r) in enumerate(((0.0, 1.75, 0.5), (0.22, 1.45, 0.42), (-0.24, 1.3, 0.38))): F.face('sheet', [(u + c * (e + r * math.cos(TAU * j / 9)), 0.3535 + k * 0.0004, hz + c * (h + 0.42 * r * math.sin(TAU * j / 9))) for j in range(9)], 0x3a2f58, (0, 1, 0))
hold(1.0)
def neonbus(T, u, v, y, l, a, b, r=0.035, lamp=AMBER):
    """The round minibus from its side: body, waist line, windows, wheels, l metres long."""
    P = lambda p, q: (u + (p - 0.5) * l, v, y + q * l); ring = lambda c, e: [P(c + e * math.cos(t), 0.075 + e * math.sin(t)) for t in (TAU * i / 14 for i in range(15))]; arch = lambda c: [P(c + 0.1 * math.cos(t), 0.075 + 0.1 * math.sin(t)) for t in (math.pi - math.pi * i / 7 for i in range(8))][::1]
    hold(1.0); up = [P(0.0, 0.2), P(0.005, 0.23), P(0.05, 0.33), P(0.1, 0.375), P(0.2, 0.392), P(0.5, 0.4), P(0.82, 0.392), P(0.93, 0.37), P(0.98, 0.3), P(1.0, 0.2)]; W_ = lambda q, d: [(a, v - d, e) for a, _, e in q]
    T.face('sheet', W_(up[::-1], 0.08), 0x4b3a78, (0, 1, 0)); T.face('sheet', W_([P(0.02, 0.09), P(0.98, 0.09), P(0.995, 0.12), P(1.0, 0.2), P(0.0, 0.2), P(0.0, 0.14)], 0.08), 0x33295a, (0, 1, 0))
    for c in (0.2, 0.79): T.face('sheet', W_([P(c + 0.074 * math.cos(TAU * i / 16), 0.075 + 0.074 * math.sin(TAU * i / 16)) for i in range(16)], 0.07), 0x241d40, (0, 1, 0))
    L.tube(T, [P(0.02, 0.09), P(0.0, 0.14), P(0.005, 0.23), P(0.05, 0.33), P(0.1, 0.375), P(0.2, 0.392), P(0.5, 0.4), P(0.82, 0.392), P(0.93, 0.37), P(0.98, 0.3), P(1.0, 0.2), P(0.995, 0.12), P(0.98, 0.09)], a, r)
    L.tube(T, [P(0.02, 0.09), *arch(0.2), *arch(0.79), P(0.98, 0.09)], a, r); L.tube(T, [P(0.01, 0.2), P(0.12, 0.215), P(0.9, 0.215), P(0.995, 0.21)], b, r * 0.8)
    for p0, p1, s in ((0.085, 0.21, 0.035), (0.235, 0.39, 0), (0.41, 0.565, 0), (0.585, 0.74, 0), (0.76, 0.92, -0.025)): L.tube(T, [P(p0, 0.24), P(p1, 0.24), P(p1 + min(s, 0), 0.35), P(p0 + max(s, 0), 0.35), P(p0, 0.24)], b, r * 0.8)
    for c in (0.2, 0.79): L.tube(T, ring(c, 0.072), a, r); L.tube(T, ring(c, 0.03)[::2], b, r * 0.7)
    L.tube(T, [P(0.012 + 0.018 * math.cos(TAU * i / 8), 0.17 + 0.018 * math.sin(TAU * i / 8)) for i in range(9)], lamp, r * 0.8)
neonbus(T, -0.4, 0.47, B0 + 0.62, 7.0, PINK, CYAN); L.halo(T, -0.4, 0.4, B0 + 2.0, 6.0, 2.6, 0xff7fb0, 0.1, 18); L.neon(T, -2.6, 0.4, B1 - 1.35, 'UZ JŪRU', 0.95, 0xffe2a8, 'slant', r=0.035, halo=0.1, solid=0x4a3a70)
for s in (-1, 1): L.pool(*A.w(s * 2.6, 2.2), 3.8, 0xff8fb4, 0.14, oval=1.4, deg=D)

# ---- at its foot: a board that tells of the works in two languages, sheets by years
t = A.T(-4.2, 1.35, 0); f = t.small(); y = L.gy(t); hold(0.6); t.box('boards', -2.0, 2.0, -0.05, 0.05, y + 0.62, y + 2.62, 0xf6ead4, ''); [t.box('wood', s * 1.86 - 0.06, s * 1.86 + 0.06, -0.09, 0.03, y - 0.1, y + 2.68, LEAF, 'b') for s in (-1, 1)]; t.box('wood', -2.12, 2.12, -0.12, 0.14, y + 2.68, y + 2.76, LEAF, ''); hold(1.0); L.solid(t, -2.0, 2.0, -0.12, 0.12, y + 2.5)
for w, h, e, c, fo in (('NO KOKA FORMAS LĪDZ CEĻAM', 0.2, 2.24, REDDY, 'sans'), ('SĀKUMĀ ŠAJĀ IELĀ BŪVĒJA AUTOBUSU VIRSBŪVES,', 0.105, 1.96, 0x3a3550, 'slim'), ('TAD MAZU BUSIŅU AR LIELIEM LOGIEM.', 0.105, 1.79, 0x3a3550, 'slim'), ('FROM A WOODEN FORM TO THE ROAD', 0.17, 1.36, BLUE_, 'sans'), ('FIRST THIS STREET BUILT BODIES FOR BUSES,', 0.105, 1.1, 0x3a3550, 'slim'), ('THEN A SMALL BUS WITH LARGE WINDOWS.', 0.105, 0.93, 0x3a3550, 'slim')): L.word(f, 0, 0.056, y + e, w, h, c, font=fo)
for i in range(3): c = (REDDY, 0xf0b85a, BLUE_)[i]; f.face('paint', [(-1.8, 0.055, y + 1.62 + i * 0.035), (1.8, 0.055, y + 1.62 + i * 0.035), (1.8, 0.055, y + 1.645 + i * 0.035), (-1.8, 0.055, y + 1.645 + i * 0.035)], c, (0, 1, 0))
t = A.T(0.9, 1.35, 0); f = t.small(); y = L.gy(t); hold(0.6); t.bar('metal', (-2.7, -0.03, y + 2.42), (2.7, -0.03, y + 2.42), 0.05, 0.05, 0x6b6c75); [t.bar('metal', (s, -0.03, y), (s, -0.03, y + 2.42), 0.05, 0.05, 0x6b6c75, skip='az') for s in (-2.68, -0.9, 0.9, 2.68)]; hold(1.0); L.solid(t, -2.7, 2.7, -0.1, 0.1, y + 2.3)
poster(t, -1.8, 0.0, y + 0.7, 1.6, 1.62, (0xf0c9a0, 0xf6e6cc), [('1949', 0.72, 0.3, REDDY, 'slant'), ('PIRMIE AUTOBUSI', 0.08, 0.13, 0x4a3a44, 'slim')], car=('bus', 0.5, 0.24, 0.8, 0xc8624a, 0), stripes=[(0.6, 0.02, REDDY), (0.64, 0.02, 0xf0b85a)])
poster(t, 0.0, 0.0, y + 0.7, 1.6, 1.62, (0xffa98a, 0x7f6fb4), [('1959', 0.76, 0.28, CREAM_, 'slant'), ('LOGI UZ JŪRU', 0.07, 0.13, 0x4a3560, 'slim')], sun=(0.5, 0.5, 0.22, 0xff8f8a), car=('van', 0.5, 0.22, 0.62, 0xf4efe0, 0))
poster(t, 1.8, 0.0, y + 0.7, 1.6, 1.62, (0x8fc7c4, 0xe6f0e4), [('1976', 0.72, 0.3, BLUE_, 'slant'), ('CEĻŠ UZ JELGAVU', 0.055, 0.125, 0x35506a, 'slim')], stripes=[(0.19, 0.06, 0x4a5a78), (0.216, 0.008, 0xfff0c8)], car=('van', 0.5, 0.29, 0.62, 0xd9ad35, 0))
for u in (-6.3, -1.95, 3.9): A.do('tyres', u, 1.7, 1, solid=False); flowers(L, *A.w(u, 1.7), D, tub=(0xf0b0bc, 0xa9d3c4, 0xf3d48a)[int(u + 7) % 3], w=0.42, d=0.42, h=0.3, seed=int(u * 10) % 17)

# ---- the lift: one up on it without its wheels, its wheels in a stack beside
T = A.T(7.4, 3.6); F = T.small(); y = L.gy(T); L.lift(T, 0, 0, y, 1.55, 0x5f9ea8, 2.9, 3.1); x, z = A.w(7.4, 3.6); carshape(L, 'raf977', BLUE_, x, z, D, y + 1.55 - 0.3, wheels=False)
A.do('tyres', 5.0, 5.4, 4, r=0.33); A.do('drums', 9.6, 5.6, D + 20, 3); L.jack(*A.w(6.0, 6.7), D + 200); L.pool(x, z, 3.0, COOL, 0.16); hold(0.4); F.lathe('lamp', 0.3, 0.6, [(0.03, y + 0.9), (0.05, y + 0.98), (0.03, y + 1.1)], 0xfff0c8, 6); F.tube('paint', [(0.3, 0.6, y + 1.1), (0.5, 0.9, y + 1.2)], 0.012, DARK, 3); hold(1.0)

# ---- a bare shell in red lead on trestles, doors and lids leaning by it
x, z = A.w(17.2, 9.0); T = A.T(17.2, 9.0, 90 - 8); F = T.small(); y = L.gy(T); carshape(L, 'raf977', PRIMER, x, z, D + 90 - 8, y + 0.38, wheels=False, keep=0.7); hold(0.7)
for v in (-1.35, 1.35):
    F.bar('wood', (-0.95, v, y + 0.66), (0.95, v, y + 0.66), 0.1, 0.09, PLY); [F.bar('wood', (s * 0.8 + e, v + q, y), (s * 0.8, v, y + 0.64), 0.06, 0.06, PLY, skip='az') for s in (-1, 1) for e, q in ((0.0, -0.25), (0.0, 0.25))]
hold(1.0); L.solid(T, -1.0, 1.0, -2.4, 2.4, y + 2.1)

# ---- the painting shop: a boarded hut with its front open, pink light and one bus half done in it
T, y = L.hall(*A.w(13.0, -2.6), D, 6.0, 7.0, 3.9, 1, (0,), 'KRĀSOTAVA', 0xe9d6c4, 0xf4c4cf, 0x8f5f7f, PINK, 'boards', back=False); F = T.small()
A.car(13.0, -2.9, 0, 'raf977 #c8788e'); hold(0.15)
for s in (-1, 1): [F.box('lamp', s * 2.8 - 0.03, s * 2.8 + 0.03, v - 0.05, v + 0.05, y + 0.3, y + 2.9, 0xffc4dc, '', True) for v in (-2.2, 0.0, 2.0)]
hold(1.0); L.pool(*A.w(13.0, 2.4), 4.2, 0xff8fc0, 0.28, oval=1.0, deg=D); L.pool3(T, 0, -0.2, y + 0.014, 2.8, 3.3, 0xff8fc0, 0.35); L.halo(T, 0, 1.6, y + 1.5, 2.6, 2.0, 0xff9fc8, 0.12)
hold(0.5)
for i, c in enumerate((REDDY, 0xf0b85a, BLUE_, LEAF, ROSE, CREAM_)): t = A.T(16.7 + 0.42 * (i % 3), 1.5 + 0.42 * (i // 3)); g = L.gy(t); t.small().lathe('paint', 0, 0, [(0.15, g), (0.15, g + 0.32), (0.13, g + 0.33)], 0xb9bec8, 9); t.small().lathe('paint', 0, 0, [(0.151, g + 0.08), (0.151, g + 0.24)], c, 9, cap=False)

# ---- crates with stencilled words, a trolley of panes
def crate(u, v, deg, w, d, h, word, y0=0.0, col=0xd2a878):
    T = A.T(u, v, deg); F = T.small(); y = L.gy(T) + y0; hold(0.7); T.box('wood', -w / 2, w / 2, -d / 2, d / 2, y, y + h, col, 'b' if not y0 else 'b')
    for s in (-1, 1):
        for e in (-1, 1): F.box('wood', e * w / 2 - 0.05 - 0.02 * e, e * w / 2 + 0.05 - 0.02 * e, *sorted((s * d / 2, s * (d / 2 + 0.03))), y, y + h, dim(col, 0.86), 'b')
        for q in (0.06, h - 0.06): F.box('wood', -w / 2, w / 2, *sorted((s * d / 2, s * (d / 2 + 0.03))), y + q - 0.045, y + q + 0.045, dim(col, 0.9), 'b')
    hold(1.0); L.word(F, 0, d / 2 + 0.012, y + h * 0.36, word, min(0.2, h * 0.28), 0x5a3a34, font='slim', keep=0.6)
    if not y0: L.solid(T, -w / 2, w / 2, -d / 2, d / 2, y + LOW)
crate(19.2, 2.6, 8, 1.3, 0.9, 0.85, 'STIKLI'); crate(19.15, 2.55, 2, 1.1, 0.8, 0.6, 'UZMANĪGI', 0.85); crate(20.7, 2.2, -10, 1.1, 0.9, 0.7, 'LUKTURI'); crate(20.6, 3.6, 24, 0.8, 0.7, 0.55, 'ROKTURI'); A.do('pallets', 19.4, 4.8, D + 6, 3)

# ---- the master form in the middle: ribs and battens of light wood on a deck, lamps round it, flowers
T = A.T(11.6, 16.4, 62); F = T.small(); lo, y = L.foot(T, -1.6, 1.6, -3.0, 3.0); h = y + 0.24; hold(0.65); T.box('wood', -1.6, 1.6, -3.0, 3.0, lo - 0.1, h, 0xc9a983, 'b'); [F.box('wood', -1.6, 1.6, -3.0 + i * 0.5, -3.0 + i * 0.5 + 0.02, h, h + 0.004, 0x8a6a54, 'b') for i in range(1, 12)]
l = 4.7; prof = [(0.0, 0.2), (0.02, 0.62), (0.07, 0.98), (0.13, 1.09), (0.25, 1.13), (0.6, 1.13), (0.85, 1.1), (0.94, 1.02), (0.985, 0.7), (1.0, 0.24)]
def tall(t):
    for (a, p), (b, q) in zip(prof, prof[1:]):
        if t <= b: return p + (q - p) * (t - a) / (b - a)
    return prof[-1][1]
def body(t, a, k=1.0):                                              # (a point of the form: t along it from its nose, a round its section, k from its middle line outwards)
    top = tall(t) * 1.72; w = 0.87 * (1 - 0.3 * abs(2 * t - 1) ** 7); c, s = math.cos(a), math.sin(a); e = lambda q: math.copysign(abs(q) ** 0.42, q); m, r = 0.42 + (top - 0.42) / 2, (top - 0.42) / 2; return (k * w * e(c), (0.5 - t) * l, h + 0.12 + m + k * r * e(s))
n = 18; hold(0.55)
for i, t0 in enumerate((0.035, 0.1, 0.2, 0.31, 0.42, 0.53, 0.64, 0.75, 0.86, 0.94, 0.985)):
    d = 0.011
    for j in range(n):
        a0, a1 = TAU * j / n, TAU * (j + 1) / n; m = (a0 + a1) / 2
        for s, t in ((1, t0 - d), (-1, t0 + d)): F.face('wood', [body(t, a0), body(t, a1), body(t, a1, 0.86), body(t, a0, 0.86)], dim(PLY, 0.95 + 0.08 * (i % 2)), (0, s, 0))
        F.face('wood', [body(t0 - d, a0), body(t0 - d, a1), body(t0 + d, a1), body(t0 + d, a0)], dim(PLY, 1.04), (math.cos(m), 0, math.sin(m))); F.face('wood', [body(t0 - d, a0, 0.86), body(t0 - d, a1, 0.86), body(t0 + d, a1, 0.86), body(t0 + d, a0, 0.86)], dim(PLY, 0.8), (-math.cos(m), 0, -math.sin(m)))
S_ = [0.035 + 0.95 * i / 12 for i in range(13)]
for a in (-0.5, 0.0, 0.42, 0.8, 1.2, math.pi / 2, math.pi - 1.2, math.pi - 0.8, math.pi - 0.42, math.pi, math.pi + 0.5):
    for p, q in zip(S_, S_[1:]): T.bar('wood', body(p, a, 1.0), body(q, a, 1.0), 0.06, 0.035, 0xe6c79a)
for v in (-1.5, 1.5): T.box('wood', -0.75, 0.75, v - 0.07, v + 0.07, h, h + 0.55, 0xb98f66, 'b')
hold(1.0); L.solid(T, -1.3, 1.3, -2.6, 2.6, y + 2.2)
for s in (-1, 1): L.tube(T, [(s * 1.62, -3.0, h - 0.08), (s * 1.62, 3.0, h - 0.08)], AMBER, 0.022); L.pool(*L.xz(T, s * 1.9, 0), 2.2, AMBER, 0.18, oval=0.6, deg=D + 62)
easel(L, *L.xz(T, 2.3, 2.2), D + 62 - 60, [('KOKA FORMA', 0.14, 0xffe2a8), ('SKĀRDU KALA', 0.1, CREAM_), ('AR ROKĀM', 0.1, CREAM_)], 0.85, 0.85)
for a, b, s in ((-2.2, 3.3, 3), (2.2, -3.4, 9), (-2.2, -3.4, 14)): flowers(L, *L.xz(T, a, b), D + 62, w=0.9, seed=s, tub=0xc9a983)

# ---- the route taxi's stop: a pole with its plate, a bench, a clock; ice cream from a cart
T = A.T(16.6, 23.5, 180); F = T.small(); y = L.gy(T); hold(0.45); T.lathe('metal', 1.9, 0, [(0.05, y - 0.1), (0.045, y + 2.9)], CREAM_, 7); L.post(T, 1.9, 0, 0.12, 3)
for s in (-1, 1): F.face('paint', [(1.9 + 0.34 * math.cos(TAU * i / 16), s * 0.055, y + 2.62 + 0.34 * math.sin(TAU * i / 16)) for i in range(16)], 0xd9ad35, (0, s, 0)); F.face('paint', [(1.9 + 0.27 * math.cos(TAU * i / 16), s * 0.06, y + 2.62 + 0.27 * math.sin(TAU * i / 16)) for i in range(16)], CREAM_, (0, s, 0))
hold(1.0); L.word(F, 1.9, 0.064, y + 2.55, 'M', 0.17, 0x3a3550); L.word(F, 1.9, -0.064, y + 2.55, 'M', 0.17, 0x3a3550, back=True); hold(0.45); F.box('paint', 1.5, 2.3, 0.03, 0.06, y + 1.5, y + 2.1, BLUE_, ''); hold(1.0); L.word(F, 1.9, 0.064, y + 1.9, 'MARŠRUTA', 0.1, CREAM_, font='slim'); L.word(F, 1.9, 0.064, y + 1.76, 'TAKSIS', 0.1, CREAM_, font='slim'); L.word(F, 1.9, 0.064, y + 1.57, '15 KAP.', 0.12, 0xffe2a8, font='slim')
hold(0.6); [T.box('wood', -1.0, 1.0, -0.3 + 0.15 * i, -0.18 + 0.15 * i, y + 0.42, y + 0.46, PLY, '') for i in range(3)]; [T.box('wood', -1.0, 1.0, -0.38, -0.34, y + 0.6 + 0.16 * i, y + 0.72 + 0.16 * i, PLY, '') for i in range(2)]; [F.box('metal', s * 0.8 - 0.03, s * 0.8 + 0.03, -0.38, 0.1, y, y + 0.42, LEAF, 'b') for s in (-1, 1)]; [F.box('metal', s * 0.8 - 0.03, s * 0.8 + 0.03, -0.42, -0.38, y, y + 0.9, LEAF, 'b') for s in (-1, 1)]; hold(1.0)
T = A.T(18.6, 14.6, -80 + 0); F = T.small(); y = L.gy(T); hold(0.35); T.box('paint', -0.6, 0.6, -0.35, 0.35, y + 0.32, y + 1.0, 0xf7c9d6, ''); F.box('paint', -0.64, 0.64, -0.39, 0.39, y + 1.0, y + 1.05, WHITE, ''); [L.wheel(F, -0.35, s * 0.4, y + 0.27, 0.27, 0.07, 0xf4efe6, 8) for s in (-1, 1)]; F.bar('metal', (0.45, 0, y), (0.45, 0, y + 0.32), 0.05, 0.05, CHROME, skip='az'); F.tube('metal', [(-0.6, -0.3, y + 0.9), (-0.95, -0.3, y + 1.02), (-0.95, 0.3, y + 1.02), (-0.6, 0.3, y + 0.9)], 0.02, CHROME, 5); [F.lathe('metal', -0.3 + 0.3 * i, 0.0, [(0.12, y + 1.05), (0.12, y + 1.08), (0, y + 1.12)], CHROME, 9) for i in range(3)]
hold(1.0); L.word(F, 0, 0.355, y + 0.62, 'SALDĒJUMS', 0.15, 0xa8324a, font='diner'); L.solid(T, -0.7, 0.7, -0.45, 0.45, y + LOW); A.do('parasol', 18.0, 13.4, ROSE, CREAM_, 1.25, 2.4); A.dd('picnic', 19.6, 11.9, 20); A.do('rubbish', 17.2, 15.6, 0x8fb0a0)

# ---- lights over the yard, flags and a pylon by the way in
L.lights([(*A.w(6.9, 7.6), 4.4), (*A.w(9.8, 12.2), 4.4), (*A.w(15.2, 13.2), 4.4), (*A.w(16.0, 21.6), 4.4)], posts=(0, 1, 2, 3), step=0.75, glow=0.09)
A.dd('pylon', 21.6, 24.6, -70, 4.8, 2.7, 0x3b3158, [('BUSIŅU', 0.5, PINK, 'neon'), ('PAGALMS', 0.46, CYAN, 'neon'), ('IEEJA BRĪVA', 0.2, CREAM, True)], None, AMBER)
for u, v, c in ((20.9, 7.4, (0xf3b0be, CREAM_, 0x7fb3a6)), (5.6, 24.9, (0xf3d48a, CREAM_, 0xc8624a)), (14.2, 24.9, (0x8fb4d0, CREAM_, 0xf3b0be))): A.do('flags', u, v, 6.0, c, math.radians(D) + 0.6, 0.8, 2.4)
for u, v, s in ((9.9, 7.4, 4), (4.2, 28.6, 7)): blossom(L, *A.w(u, v), 3.7, 1.25, s, cols=(0xa9c48a, 0xbdd29a, 0x96b57c, 0xd3dfae), tub=0xd9c3a5, leaves=360, size=0.24, wide=0.52)
L.skid([A.w(20.5 - 0.9 * i, 19.5 + 0.7 * math.sin(i * 0.35)) for i in range(12)], 0.17, 0.62)
L.done()
