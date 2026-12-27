"""The printed cloths and boards of the rallycross track (Martin, 27 Dec 2026: "go frame by frame in the videos and build everythign with high detail
in blender"): eight banners of 5 m, two high boards, a big screen's picture, signs and numbers in one picture of 1024 x 512. Every word on it is
made up here (LINNARING, the track's and the city's names, what the sport is called): no firm, no club, no championship. The recordings were
looked at for how long, high and bright such cloths are, how they hang and how the dust lies on them.

    python3 tools/riga/bikernieki/rx/banners.py        (Pillow and numpy; the font Inter)  -> public/data/riga/bake/bik-rx.jpg

The recipes (rxwalls.py, rxthings.py) read CELLS: where each lies, x0, y0, x1, y1 in pixels."""
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', '..', 'public', 'data', 'riga', 'bake', 'bik-rx.jpg')
W, H, K = 1024, 512, 3                                          # painted this many times larger
FONT = '/usr/share/fonts/opentype/inter/InterDisplay-%s.otf'
CELLS = {n: ((i % 2) * 512, (i // 2) * 88, (i % 2 + 1) * 512, (i // 2 + 1) * 88) for i, n in enumerate(('pink', 'yellow', 'blue', 'violet', 'white', 'teal', 'coral', 'night'))}
CELLS |= {'screen': (0, 352, 256, 512), 'split': (256, 352, 352, 448), 'crest': (352, 352, 512, 448), 'tent': (256, 448, 512, 512), 'one': (512, 352, 640, 432), 'two': (640, 352, 768, 432),
          'three': (768, 352, 896, 432), 'four': (896, 352, 1024, 432), 'wire': (512, 432, 768, 512), 'finish': (768, 432, 1024, 512)}
INK, CREAM, PINK, HOT, YELLOW, BLUE, DEEP, VIOLET, TEAL, CORAL, NIGHT = '#2d2b3c', '#f6f1ea', '#f0a3c6', '#d9558f', '#f3cf55', '#5d93d8', '#3d63ae', '#8d78cf', '#68bfc0', '#ee8b74', '#33304a'


def font(px, kind='BlackItalic'): return ImageFont.truetype(FONT % kind, int(px * K))


class Cloth:
    def __init__(self, name, ground):
        x0, y0, x1, y1 = CELLS[name]
        self.w, self.h = x1 - x0, y1 - y0
        self.im = Image.new('RGB', (self.w * K, self.h * K), ground); self.d = ImageDraw.Draw(self.im)

    def poly(self, pts, c): self.d.polygon([(x * K, y * K) for x, y in pts], fill=c)

    def text(self, x, y, s, px, c, kind='BlackItalic', anchor='mm', gap=0.0):
        f = font(px, kind)
        if not gap: self.d.text((x * K, y * K), s, font=f, fill=c, anchor=anchor); return
        long = sum(f.getlength(q) for q in s) + gap * K * (len(s) - 1); at = x * K - (long / 2 if anchor[0] == 'm' else 0)
        for q in s: self.d.text((at, y * K), q, font=f, fill=c, anchor='l' + anchor[1]); at += f.getlength(q) + gap * K

    def slashes(self, x, n, c, step=13, wide=7, lean=26):
        for i in range(n): self.poly([(x + i * step + lean, 0), (x + i * step + wide + lean, 0), (x + i * step + wide - lean, self.h), (x + i * step - lean, self.h)], c)

    def check(self, x0, x1, size, a, b, y0=0, y1=None):
        y1 = y1 or self.h
        for i in range(int((x1 - x0) / size) + 1):
            for j in range(int((y1 - y0) / size) + 1): self.d.rectangle([(x0 + i * size) * K, (y0 + j * size) * K, min(x1, x0 + (i + 1) * size) * K, min(y1, y0 + (j + 1) * size) * K], fill=a if (i + j) % 2 else b)

    def done(self, rnd, dust=0.32, folds=0.05):
        """Down to size, then what the weather and the cars did: soft folds, dust thrown up from the foot, a lit hem, eyelets."""
        a = np.asarray(self.im.resize((self.w, self.h), Image.LANCZOS), np.float32)
        n = np.asarray(Image.fromarray((rnd.random((4, max(3, self.w // 18))) * 255).astype(np.uint8)).resize((self.w, self.h), Image.BICUBIC), np.float32) / 127.5 - 1
        g = np.asarray(Image.fromarray((rnd.random((max(3, self.h // 5), max(3, self.w // 7))) * 255).astype(np.uint8)).resize((self.w, self.h), Image.BICUBIC), np.float32) / 255
        a = a * (1 + folds * n)[..., None]
        y = np.linspace(0, 1, self.h)[:, None]; k = np.clip(dust * np.clip((y - 0.45) / 0.55, 0, 1) ** 1.5 * (0.5 + g) + 0.05 * g, 0, 0.75)[..., None]
        a = a + (np.float32((188, 174, 148)) - a) * k
        for x in range(10, self.w, 46):
            for q in (3, self.h - 4): a[q - 1:q + 1, x - 1:x + 1] = (120, 118, 120)
        a[0] *= 1.06; a[-1] *= 0.8
        return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))


def cloths():
    y = 45
    c = Cloth('pink', PINK); c.slashes(20, 5, HOT); c.slashes(415, 5, HOT); c.text(256, y, 'LINNARING', 56, CREAM, gap=2); yield 'pink', c
    c = Cloth('yellow', YELLOW); c.poly([(0, 0), (120, 0), (84, 88), (0, 88)], INK); c.text(52, y, 'RX', 50, YELLOW); c.text(300, y, 'BIĶERNIEKI', 54, INK, gap=1); yield 'yellow', c
    c = Cloth('blue', BLUE); c.poly([(330, 0), (512, 0), (512, 88), (286, 88)], DEEP); c.text(160, y, 'RALLYCROSS', 44, CREAM, gap=1); c.text(412, y, 'RĪGA', 50, CREAM, gap=3); yield 'blue', c
    c = Cloth('violet', VIOLET); c.check(0, 66, 11, CREAM, NIGHT); c.check(446, 512, 11, CREAM, NIGHT); c.text(256, y, 'LINNARING RX', 46, CREAM, gap=1); yield 'violet', c
    c = Cloth('white', CREAM); c.slashes(-8, 3, PINK, 16, 9); c.slashes(40, 3, BLUE, 16, 9); c.text(300, y, 'LINNARING', 54, INK, gap=2); yield 'white', c
    c = Cloth('teal', TEAL); c.text(92, y, 'FULL', 48, CREAM, gap=1); c.text(326, y, 'SIDEWAYS', 48, NIGHT, gap=1); yield 'teal', c
    c = Cloth('coral', CORAL); c.poly([(392, 0), (512, 0), (512, 88), (356, 88)], CREAM); c.text(186, y, 'BIĶERNIEKI', 48, CREAM, gap=2); c.text(446, y, '1966', 40, CORAL); yield 'coral', c
    c = Cloth('night', NIGHT)
    for i, q in enumerate((PINK, CORAL, YELLOW, TEAL)): c.poly([(0, 76 + 3 * i), (512, 76 + 3 * i), (512, 79 + 3 * i), (0, 79 + 3 * i)], q)
    c.text(256, 40, 'PINE FOREST RX', 46, PINK, gap=2); yield 'night', c


def boards():
    c = Cloth('screen', '#232038')
    for i in range(40): c.d.rectangle([0, i * 2.6 * K, 256 * K, (i + 1) * 2.6 * K], fill=tuple(int(a + (b - a) * i / 39) for a, b in zip((70, 52, 120), (246, 150, 140))))
    c.d.ellipse([92 * K, 30 * K, 164 * K, 102 * K], fill='#ffd97a')
    for i in range(5): c.d.rectangle([80 * K, (66 + 8 * i) * K, 176 * K, (68 + 8 * i + i * .6) * K], fill='#f0907f')
    rnd = np.random.default_rng(3)
    for x in range(-4, 260, 9):
        q = 18 + 22 * rnd.random(); c.poly([(x, 110), (x + 7, 110 - q), (x + 14, 110)], '#352c52')
    c.d.rectangle([0, 108 * K, 256 * K, 160 * K], fill='#232038'); c.text(128, 134, 'LINNARING RX', 30, '#f6d3e4'); yield 'screen', c
    c = Cloth('split', CREAM); c.poly([(48, 6), (90, 48), (48, 90), (6, 48)], INK); c.poly([(48, 16), (80, 48), (48, 80), (16, 48)], CREAM); c.text(48, 49, 'RX', 28, INK); yield 'split', c
    c = Cloth('crest', CREAM); c.text(80, 36, 'JUMP', 44, HOT); c.poly([(14, 84), (62, 84), (92, 64), (146, 64), (146, 70), (95, 70), (66, 90), (14, 90)], INK); yield 'crest', c
    c = Cloth('tent', '#cf5558'); c.text(128, 33, 'LINNARING', 34, CREAM, gap=1); yield 'tent', c
    for n, s in (('one', '1'), ('two', '2'), ('three', '3'), ('four', '4')): c = Cloth(n, YELLOW if s in '13' else CREAM); c.d.rectangle([4 * K, 4 * K, 124 * K, 76 * K], outline=INK, width=4 * K); c.text(62, 42, s, 62, INK); yield n, c
    c = Cloth('wire', INK)
    for i in range(-2, 12): c.poly([(i * 26, 80), (i * 26 + 13, 80), (i * 26 + 53, 0), (i * 26 + 40, 0)], CREAM)
    yield 'wire', c
    c = Cloth('finish', CREAM); c.check(0, 256, 10, INK, CREAM, 0, 20); c.check(0, 256, 10, INK, CREAM, 60, 80); c.d.rectangle([0, 20 * K, 256 * K, 60 * K], fill=CREAM); c.text(128, 41, 'BIĶERNIEKI RX', 30, HOT); yield 'finish', c


def main():
    rnd = np.random.default_rng(1294); S = Image.new('RGB', (W, H), '#8a8680')
    for n, c in list(cloths()) + list(boards()): S.paste(c.done(rnd, 0.0 if n == 'screen' else 0.12 if CELLS[n][1] >= 352 else 0.32), CELLS[n][:2])
    os.makedirs(os.path.dirname(OUT), exist_ok=True); S.save(OUT, quality=88, subsampling=0); print(OUT, os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
