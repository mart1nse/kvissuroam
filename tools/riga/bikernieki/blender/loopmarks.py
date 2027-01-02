"""The picture of the drift loop's long concrete wall (Martin, 2 Jan 2027: "the long conrete barrier in the clipping zone has quite a bit of tire marks and rubber
laying inthe corner etc. again see the pics and videos and detail that part with high realism and texture in blender"): its blocks from nearly clean to wholly black with
rubber, their worn top, and the crumbled rubber that lies heaped along the foot. Each row is a sheet of heights and colours, lit by Cycles (studio.py).

    /path/to/python-with-bpy tools/riga/bikernieki/blender/loopmarks.py [names]     (a minute)    then python3 tools/bake/leaf-small.py
        -> public/data/riga/bake/bikloop.webp (1024 x 2048 with its smaller copies under it: src/world/leafpic.js), bikloop-n.webp (which way it leans, half as fine)
           public/data/riga/bake/bikwire.webp (256 x 256: one tile of the chain link that stands on the concrete, its wires hooked round one another), bikrope.webp (a twisted
           rope of wire over a zinc pipe, each along the middle of a clear band: from afar they fade, where a thin tube would blink)

           public/data/riga/bake/bikspray.webp (1024 x 512: what an event sprays on the loop's tarmac, `spray`; src/world/riga/bikrx.js lays it)

Every row comes round on itself after 4 m, a block's length, so a smear runs on over the joint into a block of the same kind. loop.py lays them on the models."""
import os, sys

W, H, LONG = 1024, 2048, 4.0                                       # (dots across and down, metres across: 256 dots a metre)
# from, to (dots from the top). The faces are 0.95 m high, their top edge first; the top's first line is its edge towards the track; a heap's first line lies on the wall, its last on the tarmac
ROWS = {'clean': (8, 252), 'fleck': (260, 504), 'streak': (512, 756), 'smear': (764, 1008), 'black': (1016, 1260), 'top': (1268, 1364), 'heap1': (1372, 1564), 'heap2': (1572, 1764), 'heap3': (1772, 1964)}
ROPE = 0.4                                                         # (metres of wire rope along its picture, whose band is a quarter as high; the pipe's beside it is twice that each way)
WIRE = 0.115                                                       # a tile of the chain link, metres each way: four wires across, which make diamonds 57 mm wide and 115 high
def row(n, s, t): a, b = ROWS[n]; return (s, 1 - (a + 1 + (b - a - 2) * t) / H)


def make():
    HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE]
    import numpy as np
    from PIL import Image, ImageDraw
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    import studio as st
    from studio import hx, mix, ease, flat, field, rough, sheet, srgb, KEEP
    OUT = os.path.join(HERE, '..', '..', '..', '..', 'public/data/riga/bake'); F, M = 2, LONG / W          # (so many of our dots a finished one, metres a finished one)
    PALE, CONC, CONC2, GRIME, DUST = hx(0xd9d4c8), hx(0xc4bfb3), hx(0xa19b8f), hx(0x6a645c), hx(0xb9ad98)
    BLACK, SMOKE, SOIL2 = hx(0x24252a), hx(0x3e4149), hx(0x4b443d)
    N = lambda h, c, s, X, Y: field(W, h, c, s, X, Y); G = lambda h, c, s, X, Y, n=4: rough(W, h, c, s, X, Y, n)
    drawn = lambda h, c, s, X, Y, k: field(W, h * k, c, s, X, Y * k)                                          # (a noise drawn out along the wall, k times as long as high)
    def cloud(h, sx, sy, s):
        """Noise without a lattice, for whatever is cut off at a level: grains sx dots long and sy high; 0 its mean, 1 its usual swing."""
        z = gaussian_filter(np.random.default_rng(s).standard_normal((h * F + 8 * int(sy * F + 1), W * F)).astype(np.float32), (sy * F, sx * F), mode=('reflect', 'wrap')); z = z[4 * int(sy * F + 1):][:h * F]; return (z - z.mean()) / z.std()
    up = lambda h, Y: (h - Y) * M                                                                             # (metres over the foot)

    def concrete(h, X, Y, s, pale=0.0):
        """A precast block's face: cement in clouds, the boards of its mould, pores, what ran down from the top, an edge knocked about."""
        g = G(h, 7, s, X, Y); C = mix(flat(0xc4bfb3, X), CONC2, 0.75 * g); C = mix(C, PALE, np.clip(pale + 0.5 * (N(h, 5, s + 1, X, Y) - 0.45), 0, 1))
        C *= (0.93 + 0.13 * N(h, 340, s + 2, X, Y))[..., None]; Z = 0.0016 * (G(h, 24, s + 3, X, Y) - 0.5) + 0.0005 * N(h, 340, s + 2, X, Y)
        pore = np.clip((cloud(h, 0.9, 0.9, s + 4) + 0.25 * cloud(h, 30, 20, s + 14) - 2.75) * 2.2, 0, 1); C = mix(C, GRIME, 0.7 * pore); Z -= 0.003 * pore
        run = np.clip(N(h, 84, s + 5, X, Y * 0.07) * 3.2 - 2.0, 0, 1) * (1 - ease(Y, 30, 190)) * N(h, 11, s + 6, X, Y); C = mix(C, GRIME, 0.5 * run)
        C = mix(C, GRIME, 0.34 * np.clip(G(h, 9, s + 7, X, Y) * 2.6 - 1.2, 0, 1) * ease(Y / h, 0.35, 1.0))
        # (the edge at the top: worn pale, bits out of it)
        g = cloud(h, 9, 3.4, s + 8) + 0.55 * cloud(h, 2.2, 1.6, s + 9); worn = np.clip((g + 3.1 - Y / 2.6) * 1.1, 0, 1); C = mix(C, hx(0xe6e1d6), 0.6 * worn); Z -= 0.005 * worn * np.clip(g, 0, 1)
        return Z, C

    def along(h, X, Y, s, n, long, tall, lo, hi, dark):
        """Level smears laid one over another by tyres and bumpers: sudden where they begin, thinning to a tail, streaky. How dark the wall is with them, 0 to 1."""
        r = np.random.default_rng(s); T = np.ones_like(X); y = up(h, Y)
        fib = 0.55 * drawn(h, 9, s + 1, X, Y, 44) + 0.45 * drawn(h, 22, s + 2, X, Y, 30)
        for i in range(n):
            x0, y0, l, t, lean, a = r.random() * W, lo + (hi - lo) * r.random(), long * (0.35 + 0.9 * r.random()), tall * (0.35 + 0.9 * r.random() ** 1.5), r.normal(0, 0.014), dark * (0.45 + 0.55 * r.random())
            u = (((X - x0) % W) * M) / l; v = (y - y0 - lean * (u - 0.4) * l - 0.02 * np.sin(u * 5 + i)) / (t / 2); way = ease(u, 0, 0.05) * (1 - ease(u, 0.35, 1.0))
            T *= 1 - np.clip(a * way * (1 - ease(np.abs(v) + 0.5 * (fib - 0.5), 0.45, 1.05)) * np.clip(0.35 + 1.15 * fib, 0, 1), 0, 0.97)
        return 1 - T, fib

    def marks(C, h, X, Y, s, n, lo, hi, col, a, long=0.5, thick=1.0):
        """Scrapes: thin level lines, broken, of metal and stones."""
        im = Image.new('L', (W * F, h * F), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(s)
        for _ in range(n):
            x, y, l, lean = r.random() * W * F, (h - (lo + (hi - lo) * r.random()) / M) * F, (long * r.random() ** 2 + 0.03) / M * F, r.normal(0, 0.03); w = max(1, int(thick * (1 + 2.4 * r.random() ** 3))); g = int(90 + 165 * r.random())
            for o in (0, -W * F): d.line([x + o, y, x + o + l, y + lean * l], fill=g, width=w)
        k = np.asarray(im, np.float32) / 255 * np.clip(N(h, 120, s + 1, X, Y) * 3.2 - 0.9, 0, 1); return mix(C, col, a * k), k

    def crumbs(Z, tone, got, thick, r, n, lo, hi, longer, high, least):
        """n bits of rubber, lo to hi metres half across, where thick (0 to 1) lets them lie; the higher ones over the lower. `longer`: shreds so many times as long."""
        k, px, (hh, w) = 0, F / M, Z.shape
        while k < n:
            x, y = r.random() * w, r.random() * hh; t = thick[int(y), int(x) % w]
            if t < least * 0.02 or r.random() > 0.08 + t: k += t < least * 0.02 and r.random() < 0.2; continue
            k += 1; R = (lo + (hi - lo) * r.random() ** 2.2) * px; l = R * (1 + longer * r.random()); an = r.random() * np.pi; c, e = np.cos(an), np.sin(an); m = int(l) + 2; j, g = np.mgrid[-m:m + 1, -m:m + 1]; bend, f1, f2 = r.normal(0, 0.35), r.random() * 6.3, r.random() * 6.3
            u, v = (g * c + j * e) / l, (-g * e + j * c) / R; v = v + bend * (u * u - 0.4); q = np.arctan2(v, u); d = 1 + 0.22 * np.sin(3 * q + f1) + 0.16 * np.sin(5 * q + f2) - u * u - v * v; J, K = (j + int(y)), (g + int(x)) % w; ok = (d > 0) & (J >= 0) & (J < hh); J, K = J[ok], K[ok]
            z = high * R / px * np.sqrt(d[ok]) + 0.55 * Z[int(y), int(x) % w]; over = z > Z[J, K]; J, K = J[over], K[over]; Z[J, K] = z[over]; tone[J, K] = r.random() ** 1.6; got[J, K] = True

    def rubbery(tone, X, Y, h, s): C = mix(flat(0x2a2829, X), SOIL2, np.clip(1.15 * tone - 0.1, 0, 1)) * (0.82 + 0.34 * N(h, 420, s, X, Y))[..., None]; return mix(C, DUST, 0.20 * np.clip(G(h, 13, s + 1, X, Y) * 3 - 1.5, 0, 1) + 0.25 * (tone > 0.93))

    def spit(C, Z, h, X, Y, s, to, k=1.0):
        """Crumbs thrown up that stuck: whole at the foot, a ragged shore some way up (to: metres), single bits over it."""
        y = up(h, Y); shore = to * np.clip(0.60 + 0.20 * cloud(h, 95, 3, s)[-1:] + 0.13 * cloud(h, 22, 3, s + 1)[-1:] + 0.07 * cloud(h, 5, 3, s + 5)[-1:], 0.10, 1.25); thick = np.clip((1 - ease(y, shore * 0.75, shore * 1.05)) + 0.10 * (1 - ease(y, shore, shore * 1.7 + 0.05)), 0, 1) * k
        z, tone, got = np.zeros_like(Z), np.zeros_like(Z), np.zeros(Z.shape, bool); solid = ((thick + 0.17 * cloud(h, 5, 5, s + 2)) > 0.66) | (y < 0.03); z[solid] = (0.003 + 0.008 * G(h, 26, s + 6, X, Y))[solid]; tone[solid] = 0.25 * N(h, 120, s + 7, X, Y)[solid]; got |= solid; r = np.random.default_rng(s + 3); n = int(11000 * to + 300)
        crumbs(z, tone, got, thick, r, n, 0.003, 0.009, 0.9, 0.55, 1); crumbs(z, tone, got, thick, r, n // 5, 0.006, 0.014, 1.5, 0.6, 2); crumbs(z, tone, got, thick, r, n // 12, 0.004, 0.0075, 5.5, 0.8, 2); c = rubbery(tone, X, Y, h, s + 4); return np.where(got[..., None], c, C), Z + 0.8 * z

    def face(n):
        h = ROWS[n][1] - ROWS[n][0]; X, Y = sheet(W, h, F); s = {'clean': 100, 'fleck': 200, 'streak': 300, 'smear': 400, 'black': 500}[n]; y = up(h, Y)
        Z, C = concrete(h, X, Y, s, 0.55 if n == 'fleck' else 0.2); film = lambda m, fib: mix(flat(0x24252a, X), SMOKE, np.clip(1.25 * fib - 0.25 + 0.5 * (1 - m), 0, 1))
        grain = 0.7 * cloud(h, 34, 1.5, s + 50) + 0.55 * cloud(h, 11, 0.9, s + 51) + 0.45 * cloud(h, 60, 9, s + 52)                      # (what stands out of the face, drawn out along it: rubber sits on that, and metal bares it)
        if n == 'clean':
            m, fib = along(h, X, Y, s + 20, 9, 1.5, 0.07, 0.12, 0.72, 0.5); C = mix(C, film(m, fib), 0.75 * m); C = mix(C, SMOKE, 0.7 * np.clip((grain - 2.1 + 0.6 * ease(y, 0.0, 0.5)) * 1.5, 0, 1))
            C, k = marks(C, h, X, Y, s + 31, 90, 0.05, 0.9, hx(0xeae6dc), 0.7, 0.4); Z -= 0.001 * k; C, Z = spit(C, Z, h, X, Y, s + 40, 0.07, 0.9)
        if n == 'fleck':                                         # (scraped pale, black in lines on what stands out, denser towards the foot)
            soft, fib = along(h, X, Y, s + 23, 7, 2.2, 0.16, 0.18, 0.62, 0.55); C = mix(C, SMOKE, 0.5 * soft); m = np.clip((grain - 1.75 + 2.1 * (1 - ease(y, 0.10, 0.85)) ** 1.5) * 1.5, 0, 1); C = mix(C, film(m, fib), 0.9 * m); Z += 0.0016 * m
            C, k = marks(C, h, X, Y, s + 31, 300, 0.08, 0.9, hx(0xefebe2), 0.85, 0.5, 1.4); Z -= 0.0015 * k; C, Z = spit(C, Z, h, X, Y, s + 40, 0.34)
        if n == 'streak':                                        # (long smears with the concrete between them)
            m, fib = along(h, X, Y, s + 20, 17, 2.6, 0.20, 0.14, 0.70, 0.9); m = 1 - (1 - m) * (1 - 0.85 * np.clip((grain - 1.9 + 0.9 * (1 - ease(y, 0.15, 0.8))) * 1.4, 0, 1)); C = mix(C, film(m, fib), 0.95 * m); C, _ = marks(C, h, X, Y, s + 30, 120, 0.1, 0.9, hx(0x2c2d32), 0.8, 0.7)
            C, k = marks(C, h, X, Y, s + 31, 200, 0.08, 0.9, hx(0xe6e2d8), 0.8, 0.45, 1.2); Z += 0.0008 * m * fib - 0.0012 * k; C, Z = spit(C, Z, h, X, Y, s + 40, 0.24)
        if n == 'smear':                                         # (one broad smear to half way up, frayed out in long level wisps, pale concrete over it)
            m, fib = along(h, X, Y, s + 20, 24, 3.0, 0.20, 0.10, 0.62, 0.85); rim = 0.47 + 0.05 * cloud(h, 80, 2, s + 21)[-1:] + 0.10 * cloud(h, 150, 1.5, s + 22) + 0.04 * cloud(h, 44, 0.9, s + 26); broad = (1 - ease(y, rim - 0.10, rim + 0.05)) * np.clip(0.50 + 0.55 * fib, 0, 1)
            m = 1 - (1 - 0.9 * m) * (1 - 0.90 * broad); m = 1 - (1 - m) * (1 - 0.8 * np.clip((grain - 1.9) * 1.4, 0, 1)); bare = np.clip((cloud(h, 110, 1.0, s + 24) + 0.6 * cloud(h, 40, 0.8, s + 25) + 0.35 * cloud(h, 9, 3, s + 27) - 1.7) * 1.3, 0, 1); C = mix(C, film(m, fib), 0.97 * m * (1 - 0.7 * bare))
            C, k = marks(C, h, X, Y, s + 31, 230, 0.10, 0.92, hx(0xa9a79f), 0.7, 0.7, 1.1); Z += 0.0010 * m * fib - 0.0010 * k - 0.0012 * bare; C, Z = spit(C, Z, h, X, Y, s + 40, 0.28)
        if n == 'black':                                         # (rubbed over and over: black to two thirds up, shiny lanes in it, the concrete bare in long scrapes and where a wheel's rim bit)
            m, fib = along(h, X, Y, s + 20, 30, 3.2, 0.26, 0.10, 0.80, 0.9); rim = 0.66 + 0.04 * cloud(h, 70, 2, s + 21)[-1:] + 0.09 * cloud(h, 170, 1.6, s + 22) + 0.04 * cloud(h, 50, 0.9, s + 28); broad = 1 - ease(y, rim - 0.08, rim + 0.05)
            m = 1 - (1 - 0.85 * m) * (1 - 0.96 * broad); lane = np.clip(0.5 + 0.5 * cloud(h, 190, 3.5, s + 23) + 0.25 * cloud(h, 60, 1.2, s + 29), 0, 1); bare = np.clip((cloud(h, 120, 1.0, s + 24) + 0.6 * cloud(h, 44, 0.8, s + 25) + 0.5 * cloud(h, 12, 4, s + 27) - 1.9) * 1.2, 0, 1); C = mix(C, mix(film(m, fib), hx(0x5d5e60), 0.5 * lane), 0.98 * m * (1 - 0.75 * bare))
            C, k = marks(C, h, X, Y, s + 31, 260, 0.12, 0.9, hx(0x8f9096), 0.65, 0.9); Z += 0.0012 * m * fib - 0.0010 * k - 0.0016 * bare; C, Z = spit(C, Z, h, X, Y, s + 40, 0.32)
        return Z, C, None, h

    def top():
        h = ROWS['top'][1] - ROWS['top'][0]; X, Y = sheet(W, h, F); s = 600; g = G(h, 9, s, X, Y); C = mix(flat(0xcdc8bc, X), CONC2, 0.7 * g) * (0.92 + 0.14 * N(h, 330, s + 1, X, Y))[..., None]; Z = 0.0014 * (G(h, 30, s + 2, X, Y) - 0.5)
        C = mix(C, GRIME, 0.5 * np.clip(G(h, 14, s + 3, X, Y) * 3 - 1.7, 0, 1) * ease(Y / h, 0.2, 1.0)); C = mix(C, hx(0x7c7a5f), 0.35 * np.clip(G(h, 20, s + 4, X, Y) * 3 - 1.9, 0, 1) * ease(Y / h, 0.5, 1.0))      # (moss to the back)
        fl = np.clip((cloud(h, 20, 1.5, s + 5) + 0.6 * cloud(h, 7, 1, s + 6) - 1.5 - 1.6 * ease(Y, 4, 40)) * 1.5, 0, 1); C = mix(C, hx(0x33353c), 0.85 * fl)                                                         # (bumpers rode up on it)
        pore = np.clip((cloud(h, 0.9, 0.9, s + 8) - 2.9) * 2.2, 0, 1); C = mix(C, GRIME, 0.7 * pore); g = cloud(h, 9, 3.4, s + 9) + 0.55 * cloud(h, 2.2, 1.6, s + 10); worn = np.clip((g + 2.2 - Y / 2.6) * 1.1, 0, 1); C = mix(C, hx(0xe6e1d6), 0.6 * worn); Z -= 0.004 * worn * np.clip(g, 0, 1)
        C, k = marks(C, h, X, Y, s + 7, 60, 0.02, 0.36, hx(0xe8e4da), 0.6, 0.3); return Z - 0.001 * k, C, None, h

    def heap(i):
        """Rubber in crumbs and torn shreds: nearly soil where it lies thick, single bits where it ends. Its cover goes with it."""
        h = ROWS['heap1'][1] - ROWS['heap1'][0]; X, Y = sheet(W, h, F); r = np.random.default_rng(700 + i); s = 700 + 50 * i; w, hh = W * F, h * F
        # (how thick it lies there: creeping up the wall in places, whole on the ridge, thinning out over the tarmac)
        a = 0.055 + 0.15 * (1 - N(h, 7, s, X, Y * 0)) + 0.05 * (N(h, 19, s + 1, X, Y * 0) - 0.5); b = 0.50 + 0.13 * (N(h, 6, s + 2, X, Y * 0) - 0.5) * 2 + 0.06 * (N(h, 22, s + 3, X, Y * 0) - 0.5); q = Y * M
        thick = ease(q, a - 0.05, a + 0.10) * (1 - ease(q, b - 0.10, b + 0.15)); Z = np.zeros((hh, w), np.float32); tone = np.zeros((hh, w), np.float32); got = np.zeros((hh, w), bool)
        solid = (thick + 0.14 * cloud(h, 6, 6, s + 4)) > 0.66; Z[solid] = (0.004 + 0.012 * G(h, 26, s + 5, X, Y))[solid]; got |= solid; tone[solid] = 0.25 * N(h, 120, s + 6, X, Y)[solid]
        for a in ((5200, 0.0035, 0.009, 0.8, 0.9, 1), (1500, 0.007, 0.018, 0.9, 0.8, 2), (620, 0.004, 0.0085, 5.5, 1.0, 2), (120, 0.014, 0.030, 0.7, 0.7, 8)): crumbs(Z, tone, got, thick, r, *a)
        return Z, rubbery(tone, X, Y, h, s + 8), got, h

    def chain(d=0.0031, N=256, F=4):
        """Chain link: every wire runs up in a zigzag, in front on its way right and behind on its way left, so at each bend it hooks round its neighbour's."""
        import bpy; w = WIRE / 4; a = w / 2 + 0.62 * d; y = np.linspace(-0.6 * WIRE, 0.6 * WIRE, 260); rings = []
        for i in range(-3, 5):
            th = 2 * np.pi * y / WIRE + np.pi * (i % 2); x = (i - 0.5) * w + a * np.arcsin(0.985 * np.sin(th)) / np.arcsin(0.985); z = 0.58 * d * np.tanh(3.2 * np.cos(th)); P = np.stack([x, y, z], 1); t = np.gradient(P, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]
            u = np.cross(t, [0, 0, 1.0]); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(t, u); q = np.linspace(0, 2 * np.pi, 15)[:-1]; R = P[:, None] + d / 2 * (u[:, None] * np.cos(q)[None, :, None] + v[:, None] * np.sin(q)[None, :, None]); rings.append(R)
        V, Q = [], []
        for R in rings: n, m = R.shape[:2]; k = np.arange(n * m).reshape(n, m) + sum(map(len, V)); V.append(R.reshape(-1, 3)); Q.append(np.stack([k[:-1], np.roll(k, -1, 1)[:-1], np.roll(k, -1, 1)[1:], k[1:]], -1).reshape(-1, 4))
        V, Q = np.concatenate(V), np.concatenate(Q); g = np.random.default_rng(5); C = np.ones((len(V), 3)) * (0.60 + 0.05 * g.random((len(V), 1))) * [0.97, 0.99, 1.0]; ob = st.mesh('wire', V, Q, C); ob.data.materials.append(bpy.data.materials['sheet'])
        sc = st.sc; cam = sc.camera; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = WIRE; sc.render.resolution_x = sc.render.resolution_y = N * F; sc.render.resolution_percentage = 100; sc.cycles.samples = 64; f = os.path.join(KEEP, f'wire{os.getpid()}.exr'); sc.render.filepath = f
        sc.view_layers[0].material_override = None; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; p = np.empty((N * F) ** 2 * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); bpy.data.objects.remove(ob)
        p = p.reshape(N * F, N * F, 4)[::-1].reshape(N, F, N, F, 4).mean((1, 3)); al = np.clip(p[..., 3], 0, 1); c = p[..., :3] / np.maximum(al, 1e-3)[..., None]; near = distance_transform_edt(al < 0.35, return_distances=False, return_indices=True); c = c[near[0], near[1]]
        far = np.clip(distance_transform_edt(al < 0.35) / 10, 0, 1)[..., None]; mean = (c * al[..., None]).sum((0, 1)) / al.sum(); c = c * (1 - far) + mean * far                       # (between the wires their own mean, or the smaller copies change colour)
        o = os.path.join(OUT, 'bikwire.webp'); Image.fromarray((np.clip(np.dstack([srgb(c), al]), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(o, quality=90, alpha_quality=95, method=6, exact=True); print('wire: covers', round(float(al.mean()), 3), 'mean', np.round(srgb(mean) * 255), os.path.getsize(o) // 1024, 'KB')

    def strings(N=(256, 64), F=4):
        """A rope of six twisted wires and a thin zinc pipe, each across the middle of a wide clear band: a line thinner than a pixel blinks as one drives by, a band that fades does not."""
        import bpy; rows = []
        for no, (long, d) in enumerate(((ROPE, 0.0135), (2 * ROPE, 0.048))):
            x = np.linspace(-0.55 * long, 0.55 * long, 700); V, Q = [], []; g = np.random.default_rng(11 + no); q = np.linspace(0, 2 * np.pi, 25 if no else 13)[:-1]
            for i in range(1 if no else 7):
                r = d / 2 if no else d / 6; th = 2 * np.pi * x / (long / 5) + i * np.pi / 3; o = 0 if no or i == 6 else d / 3; P = np.stack([x, o * np.cos(th), o * np.sin(th)], 1); R = P[:, None] + r * 1.04 * np.stack([0 * q, np.cos(q), np.sin(q)], 1)[None]; n, m = R.shape[:2]
                k = np.arange(n * m).reshape(n, m) + sum(map(len, V)); V.append(R.reshape(-1, 3)); Q.append(np.stack([k[:-1], np.roll(k, -1, 1)[:-1], np.roll(k, -1, 1)[1:], k[1:]], -1).reshape(-1, 4))
            V, Q = np.concatenate(V), np.concatenate(Q); wave = sum(np.sin(2 * np.pi * (k * V[:, 0] / long + g.random())) / k for k in (1, 2, 3, 5, 9)); C = (0.60 + (0.03 if no else 0.02) * wave + 0.03 * g.random(len(V)))[:, None] * [0.97, 0.99, 1.0]; ob = st.mesh('string', V, Q, C); ob.data.materials.append(bpy.data.materials['sheet'])
            for f in ob.data.polygons: f.use_smooth = True
            sc = st.sc; cam = sc.camera; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = long; sc.render.resolution_x, sc.render.resolution_y = N[0] * F, N[1] * F; sc.render.resolution_percentage = 100; sc.cycles.samples = 64; f = os.path.join(KEEP, f'string{os.getpid()}.exr'); sc.render.filepath = f
            sc.view_layers[0].material_override = None; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = 'Non-Color'; p = np.empty(N[0] * N[1] * F * F * 4, np.float32); im.pixels.foreach_get(p); bpy.data.images.remove(im); bpy.data.objects.remove(ob)
            p = p.reshape(N[1] * F, N[0] * F, 4)[::-1].reshape(N[1], F, N[0], F, 4).mean((1, 3)); al = np.clip(p[..., 3], 0, 1); c = p[..., :3] / np.maximum(al, 1e-3)[..., None]; near = distance_transform_edt(al < 0.35, return_distances=False, return_indices=True); rows.append(np.dstack([srgb(c[near[0], near[1]]), al])); print('string', no, 'covers', round(float(al.mean()), 3), np.round(srgb((c * al[..., None]).sum((0, 1)) / al.sum()) * 255))
        o = os.path.join(OUT, 'bikrope.webp'); Image.fromarray((np.clip(np.concatenate(rows), 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(o, quality=92, alpha_quality=100, method=6, exact=True); print(os.path.getsize(o) // 1024, 'KB')

    def spray(N=(1024, 128), F=3, long=6.0, across=1.2, mid=0.28):
        """What is sprayed on the loop's tarmac for an event: four strips, each 6 m long and 1.2 m across (the track's side at its foot, the line's middle 0.28 m up). The clip zone's line with the faint streaks
        tyres drew along it on the wall's side; its last 12 m, two strips, where they dragged the wet paint off towards the wall, a rung a tyre; and a line by itself. All else is clear: a line in a clear band fades."""
        w, h = N[0] * F, N[1] * F; x, y = (np.arange(w) + 0.5) / w * long, ((np.arange(h) + 0.5) / h * across)[:, None]; soft = lambda a, b, v: np.clip((v - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((v - a) / (b - a), 0, 1))
        def n2(sx, sy, s, k=1): z = gaussian_filter(np.random.default_rng(s).standard_normal((h, w * k)).astype(np.float32), (sy / across * h, sx / long * w), mode=('reflect', 'wrap')); return (z - z.mean()) / z.std()
        def n1(sx, s, k=1): z = gaussian_filter(np.random.default_rng(s).standard_normal(w * k), sx / long * w, mode='wrap'); return (z - z.mean()) / z.std()
        stones = np.clip(0.66 + 0.24 * n2(0.0065, 0.0065, 1), 0.15, 1.1)                                            # (paint lies on the stones' tops: the gaps between them stay black)
        def line(s, full):
            d = np.abs(y - mid - 0.005 * n1(0.5, s) - 0.003 * n1(0.05, s + 1)); edge = 0.056 + 0.006 * n1(0.16, s + 2) + 0.008 * n2(0.010, 0.010, s + 3)
            on = np.clip(full + 0.13 * n1(0.45, s + 4) + 0.08 * n2(0.22, 0.03, s + 5), 0.25, 1); return on * (soft(0.022, -0.022, d - edge) * (0.60 + 0.42 * stones) + 0.46 * np.exp(-(d / 0.115) ** 2) * stones * (0.8 + 0.25 * n2(0.05, 0.05, s + 6)))
        out = lambda a, b: 1 - (1 - np.clip(a, 0, 1)) * (1 - np.clip(b, 0, 1)); g = np.random.default_rng(2026); off = y - mid
        # the streaks along it
        along = 0
        for k in range(11): along = along + g.uniform(0.05, 0.17) * np.exp(-((off - g.uniform(0.09, 0.66) - 0.012 * n1(0.9, 60 + k)) / g.uniform(0.010, 0.032)) ** 2) * np.clip(0.55 + 0.6 * n1(0.55, 80 + k), 0, 1.3)
        along = (along + 0.05 * soft(0.0, 0.08, off) * soft(0.72, 0.45, off)) * stones
        # the rungs: twelve metres in one, cut in two
        X = np.concatenate([x, x + long]); grow = soft(0.4, 8.5, X) * soft(12.0, 11.75, X); wide = 0.30 + 0.33 * soft(0, 9, X) + 0.022 * n1(0.5, 7, 2); rungs, at = np.zeros((h, 2 * w), np.float32), 0.2
        while at < 11.7:
            at += g.uniform(0.09, 0.25); th, lean, bow, reach = g.uniform(0.022, 0.06), g.normal(-0.10, 0.10), g.normal(0.12, 0.10), g.uniform(0.55, 1.05); i0, i1 = (max(0, int((at + s * 0.45) / long * w)) for s in (-1, 1)); q = X[i0:i1] - at - lean * off - bow * off ** 2
            rungs[:, i0:i1] = np.maximum(rungs[:, i0:i1], g.uniform(0.35, 1) * np.exp(-(q / th) ** 2) * soft(0.0, 0.05, off) * soft(0.10, -0.06, off - reach * wide[i0:i1]))
        S2 = np.concatenate([stones, stones], 1); far = off / wide; fill = soft(0.0, 0.06, off) * soft(1.06, 0.84, far) * (1 - 0.45 * far)
        band = grow * (S2 * (0.27 * fill * (0.8 + 0.2 * n2(0.3, 0.08, 9, 2)) + 0.46 * rungs * (1 - 0.35 * far)) + 0.17 * S2 * np.exp(-((off - wide) / 0.022) ** 2) * np.clip(0.6 + 0.5 * n1(0.4, 11, 2), 0, 1.2))
        L, P = line(20, 0.86), line(40, 0.80); fade = 1 - soft(0, 6, X); rows = []
        for top, under in ((L, along), (L, out(band[:, :w], along * fade[:w])), (L, band[:, w:]), (P, 0 * P)):
            al = out(top, under); share = np.clip(top, 0, 1) / np.maximum(al, 1e-3); c = np.stack([190 + 40 * share, 187 + 41 * share, 181 + 42 * share], -1); rows.append(np.dstack([c, 255 * al])[::-1].reshape(N[1], F, N[0], F, 4).mean((1, 3)))
        o = os.path.join(OUT, 'bikspray.webp'); im = np.concatenate(rows); Image.fromarray((np.clip(im, 0, 255) + 0.5).astype(np.uint8), 'RGBA').save(o, quality=60, alpha_quality=62, method=6, exact=True); print('spray:', im.shape, 'covers', round(float(im[..., 3].mean() / 255), 3), os.path.getsize(o) // 1024, 'KB')

    if 'spray' in sys.argv or len(sys.argv) < 2: spray()
    if sys.argv[1:] == ['spray']: return
    jobs = {**{n: (lambda n=n: face(n)) for n in ('clean', 'fleck', 'streak', 'smear', 'black')}, 'top': top, **{f'heap{i}': (lambda i=i: heap(i)) for i in (1, 2, 3)}}
    st.studio(0.8)
    if 'wire' in sys.argv or len(sys.argv) < 2: chain()
    if 'rope' in sys.argv or len(sys.argv) < 2: strings()
    if sys.argv[1:] in (['wire'], ['rope']): return
    path = lambda n: os.path.join(KEEP, f'loop-{n}.npz')
    for n in [a for a in sys.argv[1:] if a in jobs] or ([] if 'none' in sys.argv else list(jobs)):
        Z, C, a, h = jobs[n]()
        if a is not None: near = distance_transform_edt(~a, return_distances=False, return_indices=True); C = C[near[0], near[1]]                         # (the colour goes on past the last crumb, or its smaller copies go pale there)
        c, q = st.render(Z, C, W, h, M, True); a = np.ones((h, W), np.float32) if a is None else a.reshape(h, F, W, F).astype(np.float32).mean((1, 3)); np.savez(path(n), c=c, n=q, a=a); print(n, 'mean', np.round(srgb(c.mean((0, 1))) * 255), 'cover', round(float(a.mean()), 2), flush=True)

    rgb, al, nm = np.full((H, W, 3), 0.2, np.float32), np.ones((H, W), np.float32), np.tile(np.float32([0.5, 0.5, 1.0]), (H, W, 1))
    for n, (a, b) in ROWS.items():
        g = np.load(path(n)); p = 4
        for to, v, how in ((rgb, g['c'], 'edge'), (nm, g['n'], 'edge'), (al, g['a'], 'edge')): v = np.pad(v, ((p, p),) + ((0, 0),) * (v.ndim - 1), how); to[a - p:a - p + len(v)] = v[:H - a + p]
    # each heap's cover, kept in every smaller copy strip by strip, or its crumbs are gone some metres off
    cells = [(ROWS[n][0] + 16 * i, 16) for n in ('heap1', 'heap2', 'heap3') for i in range(12)]; share = [(al[y:y + h] >= 0.5).mean() for y, h in cells]; out = np.ones((2 * H, W, 4), np.float32); c, a, y0 = rgb, al, 0
    for k in range(7):
        s = a.copy(); hh, ww = a.shape
        if k:
            for (y, h), f in zip(cells, share): q = s[y >> k:max((y + h) >> k, (y >> k) + 1)]; t = np.quantile(q, max(0.0, 1 - f)); q *= min(6.0, 0.5 / max(t, 1e-3))
        out[y0:y0 + hh, :ww] = np.dstack([srgb(c), np.clip(s, 0, 1)]); y0 += hh; c, a = c.reshape(hh // 2, 2, ww // 2, 2, 3).mean((1, 3)), a.reshape(hh // 2, 2, ww // 2, 2).mean((1, 3))
    p = os.path.join(OUT, 'bikloop.webp'); Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA').save(p, quality=86, alpha_quality=90, method=6, exact=True)
    n = nm.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3)); q = os.path.join(OUT, 'bikloop-n.webp'); Image.fromarray((np.clip(n, 0, 1) * 255 + 0.5).astype(np.uint8)).save(q, quality=88, method=6); print(os.path.getsize(p) // 1024, 'KB', os.path.getsize(q) // 1024, 'KB')


if __name__ == '__main__': make()
