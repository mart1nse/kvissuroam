"""The rallycross track's printed cloths and boards as they hang there (Martin, 30 Dec 2026: "redo them with high immersion and quality in blender"): rx/banners.py paints
the print, here Blender hangs each banner up by its eyelets, sews its hem, throws the track's dust at its foot and renders it.

    /path/to/python-with-bpy tools/riga/bikernieki/blender/rxcloth.py     (some 2 minutes)
        -> public/data/riga/bake/bik-rx.jpg (2048 x 1024), bik-rx-s.jpg (a phone's, half as fine)"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.join(HERE, '..', 'rx')]
import banners
from banners import CELLS, W, H, OUT
from studio import *
from PIL import Image

S, F = 2, 2                                                      # the picture so many times banners.py's own size; meshes so much finer than that
STEP = 23                                                        # a banner's eyelets, dots of banners.py's size apart


def eyelets(nx, ny):
    def held(i, j): return j in (0, ny) and min(i % 8, 8 - i % 8) == 0 or (i in (0, nx) and j % 4 == 0)
    held.__name__ = f'eyelets{nx}'; return held


def cloth(n, c, seed, dust):
    x0, y0, x1, y1 = CELLS[n]; w, h = (x1 - x0) * S, (y1 - y0) * S; dot = 5.0 / 1024 if w == 1024 else 3.0 / 512; X, Y = sheet(w, h, F); L, T = w, h
    P = lin(np.asarray(c.im.resize((w * F, h * F), Image.LANCZOS), np.float32) / 255); banner = w == 1024
    nx, ny = (176, 32) if banner else (72, 24); Z = spread(hang(nx, ny, w * dot, h * dot, eyelets(nx, ny), 0.03, 0, 45, seed, 2.0), w * F, h * F)
    d = np.minimum(np.minimum(X, L - X), np.minimum(Y, T - Y)); hem = 1 - ease(d, 15, 17.5); Z = Z + 0.0022 * hem - 0.0016 * np.exp(-((d - 13.5) / 0.9) ** 2) * (0.6 + 0.4 * np.sin((X + Y) * 1.9))
    Z = Z + 0.0009 * (rough(L, T, 60, seed + 7, X, Y, 3) - 0.5)                 # (creases of having been folded up in a car)
    for q in (0.25, 0.5, 0.75): Z += 0.0022 * np.exp(-((X - q * L) / 2.2) ** 2) * (1 if q == 0.5 else -1)
    C = P * (0.93 + 0.14 * rough(L, T, 12, seed, X, Y)[..., None]); C = C * (1 - 0.12 * hem[..., None])
    for x in np.arange(nx // 8 + 1) * L / (nx / 8):
        x = np.clip(x, 8, L - 8)
        for y in (7.0, T - 7.0): r = np.hypot(X - x, Y - y); ring = ease(r, 2.0, 2.6) * (1 - ease(r, 4.6, 5.2)); C = mix(C, hx(0xc9c7c2), ring); C = mix(C, hx(0x26242a), 1 - ease(r, 1.7, 2.3)); Z += 0.004 * ring
    t = Y / T; g = rough(L, T, 26, seed + 3, X, Y); k = np.clip(dust * (ease(t + 0.5 * (g - 0.5), 0.45, 1.05) * (0.45 + 0.9 * rough(L, T, 110, seed + 5, X, Y, 3)) + 0.10 * g), 0, 0.85); C = mix(C, hx(0xb7a688), k)
    spat = np.clip(field(L, T, 210, seed + 9, X, Y) * 5 - 4.15 + 0.9 * (t - 0.7), 0, 1); C = mix(C, hx(0x8a7860), 0.7 * spat * (dust > 0)); run = np.clip(field(L, T, 64, seed + 11, X, Y * 0.05) * 3 - 2.2, 0, 1) * (1 - t); C = C * (1 - 0.14 * run[..., None])
    return Z, C, w, h, dot


def board(n, c, seed, dust):
    """A sheet of aluminium screwed on, its print worn at the edges; the pole's sleeve, the big screen's lamps."""
    x0, y0, x1, y1 = CELLS[n]; w, h = (x1 - x0) * S, (y1 - y0) * S; dot = 0.004; X, Y = sheet(w, h, F); P = lin(np.asarray(c.im.resize((w * F, h * F), Image.LANCZOS), np.float32) / 255); Z = 0 * X; C = P.copy()
    if n == 'screen':                                            # (one lamp every four dots, dark between, seams of its cabinets)
        a = np.exp(-(((X % 4) - 2) ** 2 + ((Y % 4) - 2) ** 2) / 2.6); C = P * (0.62 + 0.55 * a)[..., None]; seam = np.minimum(np.minimum(X % 128, 128 - X % 128), np.minimum(Y % 107, 107 - Y % 107)); return Z, C * (0.6 + 0.4 * ease(seam, 0.4, 1.4))[..., None], w, h, dot
    d = np.minimum(np.minimum(X, w - X), np.minimum(Y, h - Y)); Z += 0.006 * ease(d, 0, 3) + 0.004 * (rough(w, h, 3, seed, X, Y, 2) - 0.5); g = rough(w, h, 9, seed + 1, X, Y); C *= (0.9 + 0.2 * g)[..., None]
    if n != 'wire':
        for x in (10, w - 10):
            for y in (10, h - 10): r = np.hypot(X - x, Y - y); C = mix(C, hx(0x8b8d90), 1 - ease(r, 3.4, 4.2)); C = mix(C, hx(0x35343a), (r < 3) * (np.abs((X - x) * 0.8 + (Y - y) * 0.6) < 0.7)); Z += 0.004 * (1 - ease(r, 2.6, 4.2)); C = mix(C, hx(0x8a5a3c), 0.4 * (np.abs(X - x) < 2.0) * (Y > y) * (1 - ease(Y - y, 6, 30)) * g)
    chip = np.clip(rough(w, h, 26, seed + 2, X, Y, 3) * 7 - 4.35 - ease(d, 0, 14) * 0.9, 0, 1); C = mix(C, hx(0xa7a6a2), chip * 0.85); Z -= 0.0015 * chip
    scr = np.clip(1 - np.abs(field(w, h, 5, seed + 4, X + Y * 0.6, Y) - 0.5) * 60, 0, 1) * (field(w, h, 7, seed + 5, X, Y) > 0.62); C = mix(C, hx(0xb9b6ae), 0.45 * scr)
    C = mix(C, hx(0xb09f82), np.clip(0.5 * ease(Y / h + 0.6 * (g - 0.5), 0.5, 1.1) * (0.4 + field(w, h, 120, seed + 6, X, Y)) + 0.09 * g, 0, 0.7)); return Z, C, w, h, dot


def main():
    studio(1.0); rnd = {}; out = np.zeros((H * S, W * S, 3), np.float32)
    for i, (n, c) in enumerate(list(banners.cloths()) + list(banners.boards())):
        x0, y0, x1, y1 = (q * S for q in CELLS[n]); soft = n in ('split', 'tent') or y0 < 352 * S; a = (cloth if soft else board)(n, c, 11 + i, 0.75 if soft and n not in ('tent', 'split') else 0.2); got = render(*a, samples=32)[0]; out[y0:y1, x0:x1] = got; print(n, np.round(got.mean((0, 1)), 2), flush=True)
    im = Image.fromarray((np.clip(srgb(out), 0, 1) * 255 + 0.5).astype(np.uint8))
    big = im.resize((1440, 720), Image.LANCZOS)                 # (under a megapixel: it goes to the card as it is, a JPG)
    big.save(OUT, quality=90, subsampling=0); p = OUT.replace('.jpg', '-s.jpg'); im.resize((W, H), Image.LANCZOS).save(p, quality=88, subsampling=0); print(os.path.getsize(OUT) // 1024, 'KB', os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__': main()
