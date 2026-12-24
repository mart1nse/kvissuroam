"""The boards, banners and cloths of the Helsinki Thunder circuit as they stood in 1997, painted into one picture (Martin, 23 Dec 2026:
"use the same streets and barriers and logos etc"). Drawn anew from what his recording of the race shows; no frame of it is in here.

    python3 tools/hel/thunder/boards.py            # -> public/data/hel/bake/thunder-ads.jpg
    basisu -ktx2 -q 255 -mipmap -y_flip ... (tools/hel/thunder/README.md)          -> thunder-ads.ktx2 beside it

1024 x 1024: where each board lies in it is ADS (pixels: x, y, wide, high), which tools/hel/thunder/blender/things.py reads for its faces.
Every board is printed cloth or painted plywood that has hung outdoors for a race weekend: seams, folds, dust along the foot.
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
S = 1024
ADS = {'warst': (0, 0, 1024, 196), 'erics': (0, 200, 1024, 148), 'd2row': (0, 352, 512, 156), 'partek': (516, 352, 508, 156), 'poseidon': (0, 512, 1024, 92),
       'd2big': (0, 608, 480, 236), 'vision': (484, 608, 540, 60), 'screen': (484, 672, 256, 172), 'd2road': (744, 672, 280, 172),
       'cloth': (0, 848, 320, 176), 'belt': (324, 848, 256, 60), 'crest': (584, 848, 100, 176), 'small': (324, 912, 256, 112), 'slats': (688, 848, 336, 176)}
FONT = {'serif': '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf', 'sans': '/usr/share/fonts/truetype/crosextra/Carlito-Bold.ttf', 'grot': '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf',
        'grotit': '/usr/share/fonts/truetype/liberation/LiberationSans-BoldItalic.ttf'}
NAVY, RED, INK = (38, 42, 104), (206, 58, 60), (34, 32, 36)
rng = np.random.default_rng(1997)


def words(text, font, h, wide, col, up=4, track=0.0, lean=0.0):
    """Letters h pixels high (a capital's height), drawn out or pressed to `wide` pixels: an RGBA picture just as big as they are."""
    f = ImageFont.truetype(FONT[font], 400); cap = f.getbbox('H'); q = 400 / 400
    x = 60; im = Image.new('L', (int(400 * (len(text) + 2) * (1 + track)), 700)); d = ImageDraw.Draw(im)
    for ch in text: d.text((x, 100), ch, font=f, fill=255); x += f.getlength(ch) * q + track * 400
    if lean: im = im.transform(im.size, Image.AFFINE, (1, lean, -lean * 350, 0, 1, 0), Image.BICUBIC)
    a, b = 100 + cap[1], 100 + cap[3]; bb = im.getbbox(); im = im.crop((bb[0], a, bb[2], b)).resize((max(1, round(wide)), max(1, round(h))), Image.LANCZOS)
    out = Image.new('RGBA', im.size, col + (0,)); out.putalpha(im); return out


def noise(w, h, step, seed=0):
    r = np.random.default_rng(seed + 7); a = r.random((max(2, h // step + 2), max(2, w // step + 2)))
    return np.asarray(Image.fromarray((a * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - 0.5


def worn(im, seed, seams=0, folds=0.05, dirt=0.12, warm=(1.0, 0.99, 0.965)):
    """What a weekend outdoors does to it: folds, a seam where two lengths were joined, eyelets, dust at the foot."""
    w, h = im.size; a = np.asarray(im.convert('RGB'), float); y = np.linspace(0, 1, h)[:, None]; x = np.arange(w)[None, :]
    f = 1 + folds * (noise(w, h, 46, seed) * 1.3 + noise(w, h, 17, seed + 1) * 0.7) + 0.02 * noise(w, h, 5, seed + 2)
    f = f - dirt * np.clip((y - 0.72) / 0.28, 0, 1) ** 1.6 * (0.75 + noise(w, h, 30, seed + 3)) - 0.03 * np.clip(0.06 - y, 0, 1) / 0.06
    for i in range(1, seams + 1):
        s = w * i / (seams + 1); f = f - 0.09 * np.exp(-((x - s) / 1.4) ** 2) + 0.035 * np.exp(-((x - s - 4) / 3) ** 2)
    a = a * f[:, :, None] * np.array(warm); return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def crest(h, back=(236, 234, 228)):
    """The brewery's arms: a crown over an oval with an eagle's dark shape, a ribbon under it."""
    k = 4; H = h * k; W = round(H * 0.6); im = Image.new('RGBA', (W, H), back + (0,)); d = ImageDraw.Draw(im); g, dk = (166, 152, 118), (74, 74, 78); X = lambda u: W * u; Y = lambda v: H * v
    d.polygon([(X(0.24), Y(0.24)), (X(0.17), Y(0.06)), (X(0.36), Y(0.14)), (X(0.5), Y(0.01)), (X(0.64), Y(0.14)), (X(0.83), Y(0.06)), (X(0.76), Y(0.24))], fill=g + (255,))
    for u in (0.17, 0.5, 0.83): d.ellipse([X(u - 0.05), Y(0.045 if u == 0.5 else 0.05) - W * 0.05, X(u + 0.05), Y(0.045 if u == 0.5 else 0.05) + W * 0.05], fill=dk + (255,))
    d.ellipse([X(0.06), Y(0.26), X(0.94), Y(0.86)], fill=dk + (255,)); d.ellipse([X(0.11), Y(0.285), X(0.89), Y(0.835)], fill=(214, 208, 192, 255)); d.ellipse([X(0.17), Y(0.32), X(0.83), Y(0.8)], outline=g + (255,), width=k * 2)
    d.polygon([(X(0.5), Y(0.36)), (X(0.6), Y(0.44)), (X(0.8), Y(0.42)), (X(0.74), Y(0.58)), (X(0.6), Y(0.64)), (X(0.5), Y(0.77)), (X(0.4), Y(0.64)), (X(0.26), Y(0.58)), (X(0.2), Y(0.42)), (X(0.4), Y(0.44))], fill=dk + (255,))
    d.polygon([(X(0.0), Y(0.82)), (X(1.0), Y(0.82)), (X(0.9), Y(0.9)), (X(1.0), Y(0.98)), (X(0.0), Y(0.98)), (X(0.1), Y(0.9))], fill=g + (255,)); d.line([(X(0.15), Y(0.9)), (X(0.85), Y(0.9))], fill=dk + (255,), width=k * 3)
    return im.resize((W // k, h), Image.LANCZOS)


def warst(w, h, crests=2):
    im = Image.new('RGB', (w, h), (240, 238, 232)); H = h * 0.6
    x0 = w * (0.15 if crests == 2 else 0.2 if crests else 0.05); x1 = w * (0.85 if crests == 2 else 0.95)
    big = words('W', 'serif', H * 1.16, (x1 - x0) * 0.165, INK); rest = words('ARSTEINER', 'serif', H * 0.86, (x1 - x0) * 0.845, INK); foot = round(h * 0.8)
    im.paste(big, (round(x0), foot - big.size[1]), big); im.paste(rest, (round(x0 + (x1 - x0) * 0.155), foot - rest.size[1]), rest)
    c = crest(round(h * 0.76))
    if crests: im.paste(c, (round(w * 0.035), round(h * 0.12)), c)
    if crests == 2: im.paste(c, (round(w * 0.965) - c.size[0], round(h * 0.12)), c)
    d = ImageDraw.Draw(im); d.rectangle([0, 0, w - 1, h - 1], outline=(176, 172, 166), width=2); return im


def d2(w, h):
    """The two letters leaning into each other: dark blue, the upper half of the 2 red."""
    k = 3; W, H = w * k, h * k; a = words('D', 'grotit', H, W * 0.54, NAVY, lean=0.12); b = words('2', 'grotit', H, W * 0.52, NAVY, lean=0.12)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0)); im.paste(a, (0, 0), a)
    c = np.asarray(b).copy(); y = np.arange(c.shape[0])[:, None] / c.shape[0]; top = (y < 0.47)[:, :, None]; cut = (np.abs(y - 0.485) < 0.022)
    c[:, :, :3] = np.where(top, np.array(RED), c[:, :, :3]); c[:, :, 3] = np.where(cut, 0, c[:, :, 3]); b = Image.fromarray(c); im.paste(b, (round(W * 0.48), 0), b)
    return im.resize((w, h), Image.LANCZOS)


def privat(w, h, back, k=0.56, wide=0.62):
    im = Image.new('RGB', (w, h), back); m = d2(round(w * wide), round(h * k)); im.paste(m, (round(w * (1 - wide) / 2), round(h * 0.13)), m)
    n = 6; fw = w * 0.055
    for i, ch in enumerate('PRIVAT'):
        t = words(ch, 'grotit', h * 0.11, fw * (0.36 if ch == 'I' else 1), NAVY, lean=0.12); im.paste(t, (round(w * (0.19 + 0.62 * i / (n - 1)) - t.size[0] / 2), round(h * 0.78)), t)
    return im


def ericsson(w, h):
    y = np.linspace(0, 1, w)[None, :]; pale, blue = np.array((236, 243, 248)), np.array((178, 214, 238)); t = np.exp(-((y - 0.62) / 0.3) ** 2)[:, :, None] * 0.75
    im = Image.fromarray(np.broadcast_to(pale * (1 - t) + blue * t, (h, w, 3)).astype(np.uint8)); c = (34, 104, 172)
    t = words('ERICSSON', 'sans', h * 0.42, w * 0.56, c, track=0.03); im.paste(t, (round(w * 0.1), round(h * 0.29)), t)
    k = 4; L = Image.new('RGBA', (round(w * 0.12) * k, h * k), c + (0,)); d = ImageDraw.Draw(L); W, H = L.size
    for i in range(3):
        y0 = H * (0.36 + 0.19 * i); d.polygon([(W * 0.14, y0 + H * 0.05), (W * 0.86, y0 - H * 0.17), (W * 0.92, y0 - H * 0.13), (W * 0.84, y0 - H * 0.03), (W * 0.12, y0 + H * 0.18), (W * 0.06, y0 + H * 0.13)], fill=c + (255,))
    L = L.resize((round(w * 0.12), h), Image.LANCZOS); im.paste(L, (round(w * 0.76), 0), L); return im


def partek(w, h):
    im = Image.new('RGB', (w, h), (238, 238, 236)); t = words('PARTEK', 'grot', h * 0.56, w * 0.74, (92, 108, 146), track=0.05); im.paste(t, (round(w * 0.13), round(h * 0.22)), t); return im


def poseidon(w, h):
    im = Image.new('RGB', (w, h), (240, 240, 238)); d = ImageDraw.Draw(im); c = (40, 44, 58)
    d.polygon([(w * 0.045, h * 0.26), (w * 0.095, h * 0.26), (w * 0.07, h * 0.76)], fill=c); a = words('FINNCARRIERS', 'grot', h * 0.44, w * 0.36, c); b = words('POSEIDON', 'grot', h * 0.44, w * 0.3, c, track=0.07)
    im.paste(a, (round(w * 0.11), round(h * 0.29)), a); im.paste(b, (round(w * 0.62), round(h * 0.29)), b); return im


def vision(w, h):
    im = Image.new('RGB', (w, h), (206, 208, 212)); d = ImageDraw.Draw(im); r = h * 0.2; cx, cy = w * 0.075, h * 0.54
    for a in (-90, 30, 150):
        t = math.radians(a); u = (math.cos(t), math.sin(t)); v = (-u[1] * 0.577, u[0] * 0.577)
        d.polygon([(cx, cy), (cx + r * (u[0] + v[0]), cy + r * (u[1] + v[1])), (cx + 2 * r * u[0], cy + 2 * r * u[1]), (cx + r * (u[0] - v[0]), cy + r * (u[1] - v[1]))], fill=(196, 44, 50))
    t = words('DIAMOND VISION', 'grot', h * 0.44, w * 0.72, (30, 34, 52), track=0.08); im.paste(t, (round(w * 0.17), round(h * 0.28)), t); return im


def screen(w, h):
    """The big screen's picture: the course and the lap's name in lamps, seen dot by dot."""
    k = 4; im = Image.new('RGB', (w, h), (18, 30, 66)); g = np.linspace(0.6, 1.5, h)[:, None, None]; im = Image.fromarray(np.clip(np.asarray(im, float) * g, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    cj = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'course.json')))
    if cj['mid']:
        P = cj['mid']; X = [p[0] for p in P]; Z = [p[1] for p in P]; s = min(w * 0.86 / (max(X) - min(X)), h * 0.6 / (max(Z) - min(Z)))
        Q = [(w / 2 + (x - (max(X) + min(X)) / 2) * s, h * 0.62 + (z - (max(Z) + min(Z)) / 2) * s) for x, z in P]; d.line(Q + [Q[0]], fill=(236, 240, 250), width=4, joint='curve')
    a = words('HELSINKI THUNDER', 'grot', h * 0.1, w * 0.8, (255, 214, 92)); im.paste(a, (round(w * 0.1), round(h * 0.08)), a)
    b = words('LAP 1', 'grot', h * 0.09, w * 0.2, (120, 220, 170)); im.paste(b, (round(w * 0.74), round(h * 0.84)), b)
    x, y = np.arange(w)[None, :], np.arange(h)[:, None]; m = 0.8 + 0.2 * ((x % k != 0) & (y % k != 0)); return Image.fromarray(np.clip(np.asarray(im, float) * m[:, :, None], 0, 255).astype(np.uint8))


def belt(w, h):
    """Conveyor belt screwed to the tyres: a yellow length and a black one, scuffed by cars."""
    a = np.zeros((h, w, 3)); a[:, :w // 2] = (230, 198, 84); a[:, w // 2:] = (50, 50, 54); q = 1 + 0.14 * noise(w, h, 9, 5) + 0.14 * noise(w, h, 3, 6); y = np.arange(h)[:, None] / h
    q = q - 0.3 * np.clip(noise(w, h, 24, 8) - 0.02, 0, 1) * (y > 0.3); a = a * q[:, :, None]
    im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for x in range(10, w, 32):
        for yy in (h * 0.16, h * 0.84): d.ellipse([x - 2, yy - 2, x + 2, yy + 2], fill=(150, 148, 142))
    return im


def cloth(w, h):
    """White tarpaulin lashed to poles: creases running down and across it, seams, eyelets, a little grey at its foot."""
    y = np.arange(h)[:, None] / h; up = np.asarray(Image.fromarray(((noise(w, 6, 9, 31) + 0.5) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - 0.5
    lie = np.asarray(Image.fromarray(((noise(10, h, 12, 33) + 0.5) * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC), float) / 255 - 0.5
    f = 0.97 + 0.07 * up + 0.05 * lie + 0.05 * noise(w, h, 60, 35) + 0.02 * noise(w, h, 4, 36) - 0.07 * np.clip((y - 0.8) / 0.2, 0, 1); im = Image.fromarray(np.clip(np.array((240, 240, 237)) * f[:, :, None], 0, 255).astype(np.uint8)); d = ImageDraw.Draw(im)
    for s in range(1, 4): d.line([(w * s / 4, 0), (w * s / 4, h)], fill=(212, 212, 208), width=1); d.line([(w * s / 4 + 2, 0), (w * s / 4 + 2, h)], fill=(246, 246, 243), width=1)
    for x in range(8, w, 20): d.ellipse([x - 1, 3, x + 1, 5], fill=(150, 150, 146)); d.ellipse([x - 1, h - 6, x + 1, h - 4], fill=(150, 150, 146))
    return im


def slats(w, h):
    """The clear corrugated plastic of the hoarding along the start: pale green-grey ribs, streaks, what is behind it a dim shape."""
    x = np.arange(w)[None, :]; y = np.arange(h)[:, None] / h; r = 0.5 + 0.5 * np.cos(x * 2 * math.pi / 12); base = np.array((190, 206, 206), float)
    q = 0.9 + 0.16 * r + 0.1 * noise(w, h, 40, 21) + 0.1 * np.repeat(noise(w, 2, 6, 22)[:1], h, 0) - 0.12 * np.clip(0.25 - y, 0, 1) * 4 * 0.4 - 0.16 * np.clip(y - 0.8, 0, 1) * 5
    for s in range(84, w, 84): q = q - 0.16 * np.exp(-((x - s) / 1.6) ** 2)
    return Image.fromarray(np.clip(base * q[:, :, None], 0, 255).astype(np.uint8))


def main():
    out = Image.new('RGB', (S, S), (214, 212, 206)); put = lambda n, im: out.paste(im, ADS[n][:2]); z = lambda n: ADS[n][2:]
    put('warst', worn(warst(*z('warst')), 1, seams=3)); put('erics', worn(ericsson(*z('erics')), 11, seams=4, folds=0.09, warm=(1, 1, 1))); put('d2row', worn(privat(*z('d2row'), (242, 238, 230)), 21, seams=1, folds=0.08))
    put('partek', worn(partek(*z('partek')), 31, folds=0.05)); put('poseidon', worn(poseidon(*z('poseidon')), 41, seams=5, folds=0.07, dirt=0.05)); put('d2big', worn(privat(*z('d2big'), (238, 230, 208), 0.6, 0.7), 51, seams=2, dirt=0.06))
    put('vision', vision(*z('vision'))); put('screen', screen(*z('screen'))); r = Image.new('RGB', z('d2road'), (112, 110, 114)); m = d2(236, 128); r.paste(m, (22, 22), m); put('d2road', worn(r, 61, folds=0.2, dirt=0))
    put('cloth', cloth(*z('cloth'))); put('belt', belt(*z('belt')))
    c = Image.new('RGB', z('crest'), (240, 238, 232)); q = crest(150); c.paste(q, (5, 13), q); put('crest', worn(c, 81)); put('small', worn(warst(*z('small'), 0), 91)); put('slats', slats(*z('slats')))
    f = os.path.join(ROOT, 'public', 'data', 'hel', 'bake', 'thunder-ads.jpg'); os.makedirs(os.path.dirname(f), exist_ok=True); out.save(f, quality=90, subsampling=0); print(f, os.path.getsize(f) // 1024, 'KB')


if __name__ == '__main__': main()
