"""The one picture of what stands beside Biķernieki's two tracks (Martin, 30 Dec 2026: "redo them with high immersion and quality in blender. aim for the same
realism as was with th erx inner corner tires and grass"): tent cloth, flags, worn paint, zinc, old boards, plastic, a cabinet's door, lamps, each a sheet
of heights or a cloth Blender let hang, rendered by Cycles (studio.py).

    /path/to/python-with-bpy tools/riga/bikernieki/blender/gear.py [names]     (some 4 minutes)    then python3 tools/bake/leaf-small.py
        -> public/data/riga/bake/bikgear.webp (1024 x 2048 with its smaller copies under it: src/world/leafpic.js), bikgear-n.webp (which way it leans, half as fine)

ROWS come round on themselves along x, so many metres wide; CELLS are single things. Nearly all of it is pale and grey: a corner's colour paints it. dress.py lays it on
a model: it takes the plain paint, wood, zinc and concrete there and gives each face its place in the rows."""
import math, os, sys

W, H = 1024, 2048
# from, to (dots from the top), metres along x
ROWS = {'metal': (1032, 1208, 2.0), 'zinc': (1216, 1312, 1.5), 'planks': (1320, 1448, 2.4), 'crete': (1456, 1584, 1.6), 'hazard': (1592, 1648, 1.2), 'bands': (1656, 1712, 1.52), 'weave': (1720, 1848, 2.0), 'plastic': (1856, 1944, 1.0), 'louvre': (1952, 2040, 0.9)}
# x0, y0, x1, y1
CELLS = {'pink': (8, 8, 232, 1016), 'teal': (248, 8, 472, 1016), 'roof': (488, 8, 1016, 392), 'valance': (488, 408, 1016, 472), 'door': (488, 488, 680, 808), 'panel': (696, 488, 1016, 728), 'crate': (696, 744, 856, 840), 'flood': (872, 744, 1016, 888),
         'bag': (488, 824, 680, 920), 'box': (696, 904, 1016, 1016), 'foot': (488, 936, 584, 1016), 'horn': (600, 936, 680, 1016), 'heater': (696, 856, 856, 888)}
def row(n, s, t): a, b, _ = ROWS[n]; return (s, 1 - (a + 1 + (b - a - 2) * t) / H)
def cell(n, s, t): x0, y0, x1, y1 = CELLS[n]; return ((x0 + 1 + (x1 - x0 - 2) * s) / W, 1 - (y0 + 1 + (y1 - y0 - 2) * t) / H)
def tall(n): a, b, m = ROWS[n]; return (b - a) * m / W                      # how many metres a row is high


def make():
    HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'rx')]
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    import studio as st
    from studio import hx, mix, ease, flat, field, rough, sheet, lin, srgb, spread, KEEP
    OUT = os.path.join(HERE, '..', '..', '..', '..', 'public/data/riga/bake'); F = 2
    DUST, RUST, BARE, GRIME = hx(0xb7a688), hx(0x8a5233), hx(0x9a9c9c), hx(0x4b4640); font = lambda px, kind='BlackItalic': ImageFont.truetype(f'/usr/share/fonts/opentype/inter/InterDisplay-{kind}.otf', int(px))
    # ---- rows
    def base(n): a, b, m = ROWS[n]; h = b - a; X, Y = sheet(W, h, F); return X, Y, h, m / W
    N = lambda h, c, s, X, Y: field(W, h, c, s, X, Y); G = lambda h, c, s, X, Y, n=4: rough(W, h, c, s, X, Y, n)
    def scratches(h, X, Y, s, n=90):
        im = Image.new('L', (W * F, h * F), 0); d = ImageDraw.Draw(im); r = np.random.default_rng(s)
        for _ in range(n): x, y, l, a = r.random() * W * F, r.random() * h * F, 10 + 90 * r.random() ** 2, r.normal(0, 0.5); [d.line([x + o, y, x + o + l * math.cos(a), y + l * math.sin(a)], fill=int(110 + 140 * r.random()), width=1 + (r.random() < 0.2)) for o in (0, -W * F)]
        return np.asarray(im, np.float32) / 255
    def metal():                                                 # paint on steel, knocked about: chips to the primer, rust that ran, dust
        X, Y, h, m = base('metal'); g = G(h, 9, 1, X, Y); C = flat(0xe9e7e2, X) * (0.90 + 0.16 * g)[..., None]; Z = 0.0012 * (N(h, 6, 2, X, Y) - 0.5) + 0.00012 * N(h, 330, 3, X, Y)
        chip = np.clip((G(h, 64, 4, X, Y, 3) + 0.30 * (N(h, 9, 5, X, Y) - 0.5)) * 11 - 9.1, 0, 1); C = mix(C, hx(0xb5a89a), np.clip(chip * 2, 0, 1) * 0.7); C = mix(C, hx(0x857260), 0.8 * np.clip(chip * 2 - 0.9, 0, 1)); Z -= 0.0006 * chip
        run = np.clip(N(h, 80, 6, X, Y * 0.06) * 3 - 2.15, 0, 1) * N(h, 9, 7, X, Y); C = mix(C, hx(0xa9805f), 0.42 * run); C = mix(C, hx(0xc6c4bf), 0.75 * scratches(h, X, Y, 8)); C = mix(C, DUST, 0.26 * np.clip(G(h, 14, 9, X, Y) * 2 - 0.75, 0, 1)); return Z, C, h, m
    def zinc():
        X, Y, h, m = base('zinc'); r = np.random.default_rng(3); P = np.c_[r.random(900) * W, r.random(900) * h]
        from scipy.spatial import cKDTree
        k = cKDTree(np.concatenate([P, P + [W, 0], P - [W, 0]])).query(np.c_[X.ravel() + 6 * N(h, 60, 5, X, Y).ravel(), Y.ravel()])[1].reshape(X.shape) % 900; v = r.random(900)[k]
        C = flat(0xc4c8ca, X) * (0.84 + 0.26 * v)[..., None]; C = mix(C, hx(0xe4e4e0), 0.4 * np.clip(G(h, 16, 6, X, Y) * 3 - 1.7, 0, 1)); C = mix(C, hx(0x9b7b60), 0.5 * np.clip(G(h, 24, 7, X, Y) * 6 - 4.2, 0, 1)); C = mix(C, GRIME, 0.3 * scratches(h, X, Y, 9, 60)); return 0.0005 * N(h, 20, 8, X, Y), C, h, m
    def planks():                                                # four old boards, one over the other, grain along them
        X, Y, h, m = base('planks'); n = 4; b = np.floor(Y / h * n); y = (Y / h * n) % 1; wob = 5 * (field(W, h * 9, 10, 11, X, Y + 300 * b) - 0.5); grain = field(W, h * 9, 14, 12, X, (Y * 9 + wob * 9 + b * 57) % (h * 9)) * 0.55 + field(W, h * 24, 30, 13, X, (Y * 24 + wob * 20) % (h * 24)) * 0.45
        C = mix(flat(0xb9b0a4, X), hx(0x8b7f73), grain); C *= (0.86 + 0.07 * ((b * 5) % 4))[..., None]; Z = 0.0010 * (1 - grain) + 0.0016 * ((b * 3) % 2); d = np.minimum(y, 1 - y) * h / n; Z -= 0.012 * (1 - ease(d, 0.6, 1.8)); C = mix(C, hx(0x2c2622), 0.85 * (1 - ease(d, 0.5, 1.5)))
        for q in range(n):
            for x in (60 + 7 * q, 480 + 9 * q, 820 - 11 * q): r = np.hypot((X - x), (y - 0.5) * h / n + (4 if q % 2 else -4)); C = mix(C, hx(0x4a3a30), 1 - ease(r, 1.4, 2.4)); C = mix(C, hx(0x6e5442), 0.55 * (np.abs(X - x) < 1.6 + 1.0 * N(h, 200, 3, X, Y)) * np.exp(-np.maximum(0, r) / 9)); Z -= 0.0012 * (1 - ease(r, 1, 2.4))
            x, yy = (190 + 260 * q) % W, (q + 0.45) * h / n; r = np.hypot((X - x) / 1.7, Y - yy); C = mix(C, hx(0x5d4a3c), 0.8 * (1 - ease(r, 2.6, 5.0)))
        C = mix(C, hx(0x7f8562), 0.4 * np.clip(G(h, 11, 14, X, Y) * 3 - 1.8, 0, 1)); return Z, C, h, m
    def crete():
        X, Y, h, m = base('crete'); g = G(h, 8, 21, X, Y); C = mix(flat(0xc6c2b8, X), hx(0xa29d92), g); f = N(h, 300, 22, X, Y); C *= (0.93 + 0.14 * f)[..., None]; hole = np.clip(field(W, h, 150, 23, X, Y) * 6 - 5.1, 0, 1); C = mix(C, hx(0x4c4842), 0.8 * hole); Z = 0.0006 * f - 0.004 * hole
        c = 1 - ease(np.abs(field(W, h, 9, 24, X, Y) - 0.5) * 60, 0, 1.0); c *= field(W, h, 5, 25, X, Y) > 0.58; C = mix(C, hx(0x56504a), 0.7 * c); Z -= 0.002 * c; C = mix(C, hx(0x7d7a63), 0.45 * np.clip(G(h, 7, 26, X, Y) * 3 - 1.75, 0, 1)); run = np.clip(N(h, 60, 27, X, Y * 0.06) * 3 - 2.0, 0, 1); C = mix(C, hx(0x77736a), 0.4 * run); return Z, C, h, m
    def worn(C, X, Y, h, s, k=1.0):
        chip = np.clip((G(h, 34, s, X, Y, 3)) * 8 - 5.3, 0, 1); C = mix(C, hx(0xa09c96), 0.8 * k * chip); C = mix(C, hx(0xc9c4ba), 0.55 * k * scratches(h, X, Y, s + 1, 110)); return mix(C, DUST, 0.32 * k * np.clip(G(h, 12, s + 2, X, Y) * 2 - 0.7, 0, 1)), -0.0005 * chip
    def hazard(): X, Y, h, m = base('hazard'); p = W / 8; q = ((X + Y) % p) / p; e = ease(np.minimum(np.abs(q - 0.5), np.minimum(q, 1 - q)) * p, 0, 0.8); C = np.where((q < 0.5)[..., None], hx(0xf0c23e), hx(0x36343a)) * (0.92 + 0.08 * e)[..., None]; C, Z = worn(C, X, Y, h, 31); return Z, C, h, m
    def bands():                                                 # red and white tape that throws light back: its small honeycomb
        X, Y, h, m = base('bands'); p = W / 4; q = (X % p) / p; C = np.where((q < 0.5)[..., None], hx(0xdb4a48), hx(0xf3f1ec)); a, b = X / 6, Y / 5.2; cell_ = np.minimum(np.abs(((a + 0.5 * np.floor(b)) % 1) - 0.5), np.abs((b % 1) - 0.5)); C = C * (0.90 + 0.14 * ease(cell_, 0.0, 0.14))[..., None]; edge = np.minimum(np.abs(q - 0.5), np.minimum(q, 1 - q)) * p; C = C * (0.75 + 0.25 * ease(edge, 0.3, 1.6))[..., None]; C, Z = worn(C, X, Y, h, 41); return Z + 0.0004 * ease(edge, 0.3, 1.2), C, h, m
    def weave():                                                 # plain cloth, its folds
        X, Y, h, m = base('weave'); Z = 0.022 * (G(h, 7, 51, X, Y * 0.35, 3) - 0.5) + 0.004 * (N(h, 40, 52, X, Y * 0.5) - 0.5) + 0.00018 * (np.sin(X * math.pi) * np.sin(Y * math.pi)); C = flat(0xeeece6, X) * (0.94 + 0.10 * G(h, 14, 53, X, Y))[..., None]; return Z, mix(C, DUST, 0.3 * np.clip(G(h, 10, 54, X, Y) * 2 - 0.8, 0, 1)), h, m
    def plastic(): X, Y, h, m = base('plastic'); C = flat(0xeae8e4, X) * (0.93 + 0.1 * G(h, 10, 61, X, Y))[..., None]; C, Z = worn(C, X, Y, h, 62, 0.8); C = mix(C, hx(0x55504a), 0.35 * scratches(h, X, Y, 66, 70)); return Z + 0.0003 * N(h, 200, 65, X, Y), C, h, m
    def louvre():
        X, Y, h, m = base('louvre'); p = h / 6; q = (Y % p) / p; x = np.abs(((X % 256) - 128)) - 112; slot = 1 - ease(x, -2, 1.5); Z = 0.009 * slot * ease(q, 0.05, 0.8) * (1 - ease(q, 0.86, 0.94)); C = flat(0xe4e2dd, X) * (0.94 + 0.08 * G(h, 9, 71, X, Y))[..., None]; C = mix(C, hx(0x2e2c2e), 0.85 * slot * ease(q, 0.84, 0.94)); C, z = worn(C, X, Y, h, 72, 0.7); return Z + z, C, h, m
    # ---- single things
    def at(n): x0, y0, x1, y1 = CELLS[n]; w, h = x1 - x0, y1 - y0; X, Y = sheet(w, h, F); return X, Y, w, h
    def flag(n, ground, deep, other, word):
        X, Y, w, h = at(n); S = 3; im = Image.new('RGB', (w * S, h * S), ground); d = ImageDraw.Draw(im)
        for i in range(h * S): t = max(0, min(1, (i / S / h - 0.25) / 0.75)); d.line([0, i, w * S, i], fill=tuple(int(a + (b - a) * t) for a, b in zip(ground, deep)))
        for i, c in enumerate((other, (246, 241, 234), other)): y = 0.835 + 0.036 * i; d.polygon([(0, (y + 0.05) * h * S), (w * S, (y - 0.02) * h * S), (w * S, (y + 0.008) * h * S), (0, (y + 0.078) * h * S)], fill=c)
        for i in range(8):
            for j in range(4):
                if (i + j) % 2: d.rectangle([i * w / 8 * S, h * S - (j + 1) * w / 8 * S, (i + 1) * w / 8 * S, h * S - j * w / 8 * S], fill=(48, 45, 58))
        f = font((132 if len(word) < 10 else 126) * S * w / 224); L = int(f.getlength(word)) + 40; t = Image.new('L', (L, int(200 * S * w / 224)), 0); ImageDraw.Draw(t).text((L / 2, t.height * 0.5), word, font=f, fill=255, anchor='mm'); t = t.rotate(90, expand=True); im.paste((246, 241, 234), (int(w * S * 0.55 - t.width / 2), int(h * S * 0.49 - t.height / 2)), t)
        P = lin(np.asarray(im.resize((w * F, h * F), Image.LANCZOS), np.float32) / 255); m = 0.72 / w
        def pole(i, j): return i == 0 or (j == 0) or (i == 24 and j % 36 == 0)
        Z = spread(st.hang(24, 108, 0.72, 3.4, pole, 0.035, 0, 60, 5 + len(word), 1.2), w * F, h * F); Z = Z - spread(Z[::40, ::20], w * F, h * F) * 0.0
        d = np.minimum(w - X, h - Y); sleeve = 1 - ease(X, 21, 23); Z += 0.018 * np.sqrt(np.clip(1 - ((X - 11) / 11.5) ** 2, 0, 1)) - 0.0012 * np.exp(-((d - 7) / 0.8) ** 2) - 0.002 * np.exp(-((X - 24.5) / 0.9) ** 2); C = P * (0.95 + 0.1 * rough(w, h, 5, 81, X, Y)[..., None]); C = mix(C, hx(0x3a3844), 0.8 * sleeve)
        return Z, mix(C, DUST, 0.35 * ease(Y / h + 0.3 * (rough(w, h, 9, 82, X, Y) - 0.5), 0.8, 1.05)), w, h, m
    def roof():                                                  # one side of a tent's roof, eave at the foot: strained to its corners and its peak, its seams, a pole pressing from under
        X, Y, w, h = at('roof'); m = 3.0 / w; u, t = X / w - 0.5, Y / h; half = 0.5 * t + 1e-3; q = np.clip(u / half, -1.3, 1.3); C = flat(0xeeece7, X); Z = 0.05 * (1 - q ** 2) * t * (t - 1) * 0.0
        a = np.arctan2(u, t + 0.02); r = np.hypot(u, t); Z += 0.010 * (field(1.6, 1.0, 26, 91, a + 0.8, r * 0.4) - 0.5) * (1 - ease(r, 0.1, 0.8))                   # (pleats out of the peak)
        for s in (-1, 1): b = np.arctan2(1.02 - t, (0.52 - s * u)); e = np.hypot(1.02 - t, 0.52 - s * u); Z += 0.013 * (field(1.7, 1.0, 19, 92 + s, b, e * 0.35) - 0.5) * (1 - ease(e, 0.05, 0.75)); Z += 0.010 * np.exp(-((np.abs(q) - 0.985) / 0.02) ** 2)    # (pleats out of the corners; the rafter under its edge)
        Z += 0.012 * (rough(w, h, 5, 95, X, Y, 3) - 0.5) * ease(1 - np.abs(q), 0, 0.3); Z -= 0.0016 * np.exp(-((X - w / 2) / 1.0) ** 2) + 0.0014 * np.exp(-((Y - h + 9) / 0.9) ** 2)
        C = C * (0.94 + 0.09 * rough(w, h, 7, 96, X, Y))[..., None]; C = mix(C, hx(0xc9c3b6), 0.4 * np.clip(rough(w, h, 6, 97, X, Y) * 3 - 1.6, 0, 1)); needle = np.clip(field(w, h, 170, 98, X, Y * 0.5) * 7 - 6.0, 0, 1) * ease(t, 0.2, 0.9); C = mix(C, hx(0x7a6248), 0.6 * needle); return Z, C, w, h, m
    def valance():
        X, Y, w, h = at('valance'); S = 3; im = Image.new('RGB', (w * S, h * S), (201, 72, 80)); d = ImageDraw.Draw(im); d.rectangle([0, (h - 9) * S, w * S, (h - 6) * S], fill=(246, 241, 234)); f = font(43 * S); s = 'LINNARING'; L = sum(f.getlength(c) for c in s) + 8 * 5 * S; x = (w * S - L) / 2
        for c in s: d.text((x, h * S * 0.47), c, font=f, fill=(246, 241, 234), anchor='lm'); x += f.getlength(c) + 5 * S
        P = lin(np.asarray(im.resize((w * F, h * F), Image.LANCZOS), np.float32) / 255); m = 3.0 / w
        def top(i, j): return j == 0
        Z = spread(st.hang(160, 18, 3.0, 0.34, top, 0.03, 0, 45, 9, 1.0), w * F, h * F); return Z - 0.001 * np.exp(-((Y - h + 5) / 0.8) ** 2), P * (0.94 + 0.1 * rough(w, h, 12, 101, X, Y))[..., None], w, h, m
    def door():                                                  # a cabinet's: a pressed panel, hinges, a lock, a yellow sign with a bolt, louvres at its foot
        X, Y, w, h = at('door'); m = 0.6 / w; d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); Z = -0.010 * (1 - ease(d, 1.2, 2.4)) * ease(d, 0, 0.8) + 0.004 * ease(d, 12, 16); C = flat(0xe8e6e1, X) * (0.92 + 0.13 * rough(w, h, 6, 111, X, Y))[..., None]; C = mix(C, hx(0x2c2a2c), 0.8 * (1 - ease(np.abs(d - 1.4), 0.4, 1.0)))
        for i in range(7): y = 244 + 8 * i; s = ease(X, 38, 41) * (1 - ease(X, w - 41, w - 38)); q = (Y - y) / 8; k = s * (q > 0) * (q < 1); Z += 0.006 * k * q; C = mix(C, hx(0x2a282a), 0.85 * k * ease(q, 0.72, 0.9))
        for y in (40, 160, 270): k = (X > 1) * (X < 9) * (np.abs(Y - y) < 11); Z += 0.008 * k; C = mix(C, hx(0xa9a8a4), 0.6 * k)
        k = (np.abs(X - 172) < 5) * (np.abs(Y - 150) < 17); Z += 0.012 * k; C = mix(C, hx(0x47464a), 0.9 * k); r = np.hypot(X - 172, Y - 140); C = mix(C, hx(0xc9c9c6), 1 - ease(r, 2, 3))
        ty = (Y - 74) / 46; tri = ease(np.minimum(ty, 1 - ty) * 46, 0, 1) * ease((ty * 27 - np.abs(X - 96)), 0, 1) * (ty > 0) * (ty < 1); C = mix(C, hx(0x2b292c), tri); inn = ease(np.minimum(ty - 0.16, 0.93 - ty) * 46, 0, 1) * ease((ty * 27 - np.abs(X - 96)) - 4.5, 0, 1); C = mix(C, hx(0xf2c53a), inn); bx = 96 + np.where(ty < 0.62, 4 - (ty - 0.35) * 30, 5 - (ty - 0.62) * 30); C = mix(C, hx(0x2b292c), (np.abs(X - bx) < 1.8) * (ty > 0.36) * (ty < 0.86))
        chip = np.clip(rough(w, h, 16, 112, X, Y, 3) * 7 - 4.9 - ease(d, 0, 20), 0, 1); C = mix(C, hx(0x857260), 0.7 * chip); run = np.clip(field(w, h, 40, 113, X, Y * 0.05) * 3 - 2.1, 0, 1) * ease(Y, 40, 260); C = mix(C, hx(0xa08468), 0.4 * run); return Z, mix(C, DUST, 0.4 * ease(Y / h + 0.4 * (rough(w, h, 8, 114, X, Y) - 0.5), 0.72, 1.05)), w, h, m
    def panel():                                                 # a marshals' lamp panel: 16 x 12 lenses in a dark frame, a hood over each row
        X, Y, w, h = at('panel'); m = 0.84 / w; C = flat(0x4a4950, X); Z = 0 * X; d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); fr = 1 - ease(d, 9, 11); Z += 0.02 * fr; C = mix(C, hx(0x77767c), 0.7 * fr); i, j = (X - 16) / 18, (Y - 12) / 18; r = np.hypot((i % 1) - 0.5, (j % 1) - 0.5) * 18; ins = (d > 13); k = (1 - ease(r, 5.2, 6.2)) * ins
        C = mix(C, mix(flat(0xb98a3c, X), hx(0xf2d48a), np.clip(1 - r / 4.5, 0, 1)), k); Z += 0.006 * k * np.sqrt(np.clip(1 - (r / 6.2) ** 2, 0, 1)) + 0.012 * ins * np.exp(-(((j % 1) - 0.06) * 9) ** 2); C = mix(C, hx(0x2c2b30), ins * 0.5 * np.exp(-(((j % 1) - 0.06) * 9) ** 2))
        for x in (6, w / 2, w - 6):
            for y in (6, h - 6): r = np.hypot(X - x, Y - y); C = mix(C, hx(0xb6b5b2), 1 - ease(r, 1.8, 2.6))
        return Z, mix(C, DUST, 0.22 * rough(w, h, 9, 121, X, Y)), w, h, m
    def crate():
        X, Y, w, h = at('crate'); m = 0.6 / w; x, y = X % 20, (Y - 26) % 14; d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); hole = ease(np.minimum(np.minimum(x, 20 - x) - 2.2, np.minimum(y, 14 - y) - 2.0), 0, 1) * (Y > 26) * (Y < h - 14) * (d > 9); grip = ease(26 - np.abs(X - w / 2), 0, 2) * ease(6 - np.abs(Y - 13), 0, 2)
        k = np.maximum(hole, grip); C = flat(0xe6e4df, X) * (0.92 + 0.12 * rough(w, h, 6, 131, X, Y))[..., None]; C = mix(C, hx(0x232225), 0.9 * k); Z = -0.012 * k + 0.006 * (1 - ease(d, 5, 7)); return Z, mix(C, DUST, 0.3 * rough(w, h, 7, 132, X, Y)), w, h, m
    def flood():                                                 # a floodlight's face: glass before a dimpled mirror, a lamp across it, a cage of four bars
        X, Y, w, h = at('flood'); m = 0.42 / w; d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); C = mix(flat(0x6e7178, X), hx(0xe9e6dc), ease(d, 12, 40)); C *= (0.8 + 0.25 * (0.5 + 0.5 * np.sin(X * 0.9) * np.sin(Y * 0.9)))[..., None]; k = np.exp(-((Y - h / 2) / 7) ** 2) * ease(d, 16, 26); C = mix(C, hx(0xfffaf0), 0.9 * k); fr = 1 - ease(d, 9, 11); C = mix(C, hx(0x55565c), fr); Z = 0.02 * fr - 0.02 * ease(d, 11, 45)
        for x in (w * 0.33, w * 0.67): b = 1 - ease(np.abs(X - x), 1.2, 2.2); C = mix(C, hx(0x4a4b50), b); Z = np.maximum(Z, 0.022 * b)
        return Z, C, w, h, m
    def bag():
        X, Y, w, h = at('bag'); m = 0.55 / w; u, v = X / w * 2 - 1, Y / h * 2 - 1; e = 1 - np.clip(np.abs(u) ** 3 + np.abs(v) ** 3, 0, 1); Z = 0.09 * e ** 0.45 + 0.012 * (rough(w, h, 6, 141, X, Y, 3) - 0.5) + 0.0005 * np.sin(X * 1.6) * np.sin(Y * 1.6); C = flat(0xd8d2c4, X) * (0.86 + 0.2 * rough(w, h, 9, 142, X, Y))[..., None]; C *= (0.92 + 0.08 * np.sin(X * 1.6) * np.sin(Y * 1.6))[..., None]; return Z, mix(C, hx(0x857763), 0.5 * ease(v + 0.6 * (rough(w, h, 6, 143, X, Y) - 0.5), 0.0, 1.0)), w, h, m
    def box():                                                   # the flame's box: hazard stripes round a black grille, screws, a plate
        X, Y, w, h = at('box'); m = 0.84 / w; d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); q = ((X + Y) % 28) / 28; C = np.where((q < 0.5)[..., None], hx(0xeebe3c), hx(0x35333a)); inn = ease(d, 14, 15.5); g = flat(0x6c6e76, X); C = mix(C, g, inn); Z = 0.004 * (1 - inn); k = inn * (X > 40) * (X < 170) * (Y > 30) * (Y < h - 30); s = (X % 9) / 9; C = mix(C, hx(0x1e1d20), k * ease(0.28 - np.abs(s - 0.5), 0, 0.06)); Z -= 0.01 * k * ease(0.28 - np.abs(s - 0.5), 0, 0.06)
        im = Image.new('L', (w * F, h * F), 0); dr = ImageDraw.Draw(im); dr.rounded_rectangle([196 * F, 34 * F, 290 * F, 76 * F], 4 * F, fill=255); pl = np.asarray(im, np.float32) / 255; im2 = Image.new('L', (w * F, h * F), 0); ImageDraw.Draw(im2).text((243 * F, 55 * F), 'HOT', font=font(26 * F, 'Black'), fill=255, anchor='mm'); C = mix(C, hx(0xd9534c), pl); C = mix(C, hx(0xf6f1ea), np.asarray(im2, np.float32) / 255); Z += 0.002 * pl
        C, z = worn(C, X, Y, h, 151, 0.9) if False else (C, 0); chip = np.clip(rough(w, h, 22, 151, X, Y, 3) * 7 - 4.5, 0, 1); return Z, mix(mix(C, BARE, 0.8 * chip), DUST, 0.35 * ease(Y / h + 0.4 * (rough(w, h, 9, 152, X, Y) - 0.5), 0.6, 1.1)), w, h, m
    def foot():                                                  # a tent's or a flag's ballast plate from above
        X, Y, w, h = at('foot'); m = 0.36 / w; d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); r = np.hypot(X - w / 2, Y - h / 2); Z = 0.01 * ease(d, 0, 6) + 0.012 * (1 - ease(r, 12, 14)); C = flat(0xbdb9b2, X) * (0.85 + 0.25 * rough(w, h, 6, 161, X, Y))[..., None]; C = mix(C, hx(0x37353a), 0.8 * (1 - ease(np.hypot(X - w / 2 - 26, Y - h / 2), 4, 6))); return Z, mix(C, DUST, 0.4 * rough(w, h, 5, 162, X, Y)), w, h, m
    def horn(): X, Y, w, h = at('horn'); r = np.hypot(X - w / 2, Y - h / 2) / (w / 2); C = mix(flat(0x3a383c, X), hx(0xe2e0da), ease(r, 0.18, 0.95)); C = mix(C, hx(0xc9c7c2), 1 - ease(np.abs(r - 0.22), 0.02, 0.06)); return 0.05 * ease(r, 0.2, 1.0) + 0.05 * (1 - ease(r, 0.18, 0.24)), C, w, h, 0.4 / w
    def heater(): X, Y, w, h = at('heater'); C = mix(flat(0xd8d6d0, X), hx(0x55545a), (np.abs((X % 10) - 5) < 2) * 1.0); return 0.004 * (np.abs((X % 10) - 5) > 2), C, w, h, 0.4 / w

    jobs = {n: (lambda n=n: (lambda q: st.render(q[0], q[1], W, q[2], q[3], True))(locals_[n]())) for n in ROWS}
    locals_ = dict(metal=metal, zinc=zinc, planks=planks, crete=crete, hazard=hazard, bands=bands, weave=weave, plastic=plastic, louvre=louvre, roof=roof, valance=valance, door=door, panel=panel, crate=crate, flood=flood, bag=bag, box=box, foot=foot, horn=horn, heater=heater,
                   pink=lambda: flag('pink', (240, 160, 196), (226, 96, 140), (243, 207, 85), 'LINNARING'), teal=lambda: flag('teal', (122, 204, 200), (70, 158, 160), (238, 139, 116), 'BIĶERNIEKI'))
    for n in CELLS: jobs[n] = lambda n=n: (lambda q: st.render(*q))(locals_[n]())
    st.studio(0.8); path = lambda n: os.path.join(KEEP, n + '.npz')
    for n in sys.argv[1:] or list(jobs):
        if n == 'none': continue
        c, q = jobs[n](); np.savez(path(n), c=c, n=q); print(n, 'mean', np.round(srgb(c.mean((0, 1))) * 255), flush=True)
    rgb = np.full((H, W, 3), 0.4, np.float32); nm = np.tile(np.float32([0.5, 0.5, 1.0]), (H, W, 1))
    def lay(n, x0, y0, whole):                                   # (with a rim of its own dots round it, for its smaller copies)
        g = np.load(path(n)); p = 4 if whole else 8; k = ((p, p), (0, 0), (0, 0)) if whole else ((p, p), (p, p), (0, 0)); x = 0 if whole else x0 - p
        for to, a in ((rgb, g['c']), (nm, g['n'])): a = np.pad(a, k, 'edge'); to[y0 - p:y0 - p + a.shape[0], x:x + a.shape[1]] = a[:H - y0 + p]
    for n, (a, b, _) in ROWS.items(): lay(n, 0, a, True)
    for n, (x0, y0, _, _) in CELLS.items(): lay(n, x0, y0, False)
    out = np.ones((2 * H, W, 4), np.float32); c = rgb; y0 = 0
    for k in range(7): hh, ww = c.shape[:2]; out[y0:y0 + hh, :ww, :3] = srgb(c); y0 += hh; c = c.reshape(hh // 2, 2, ww // 2, 2, 3).mean((1, 3))
    p = os.path.join(OUT, 'bikgear.webp'); a = (np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8); a[-1, -1, 3] = 0; Image.fromarray(a, 'RGBA').save(p, quality=86, alpha_quality=60, method=6, exact=True)
    n = nm.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3)); q = os.path.join(OUT, 'bikgear-n.webp'); Image.fromarray((np.clip(n, 0, 1) * 255 + 0.5).astype(np.uint8)).save(q, quality=88, method=6); print(os.path.getsize(p) // 1024, 'KB', os.path.getsize(q) // 1024, 'KB')


if __name__ == '__main__': make()
