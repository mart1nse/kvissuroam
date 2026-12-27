"""What the painted pictures of Tallinn's halls are painted with (Martin, 27 Dec 2026: "do a realism update to all the insides you are building or
alreaedy built, use whatever tools needed to get photos or layouts"): icons, carved and gilded wood, painted vines, tiled floors, carpets. A place's
picture is painted by code after photographs of the real room, which are for looking at only: nothing of a photograph is ever in it.

A Sheet is one picture of 1024 by 1024 with its pieces side by side. What is carved is drawn twice, its colour and how far it stands out, and the light on
it is worked out from that at the end. `python3 tools/tln/blender/<place>art.py` paints public/data/tln/bake/halls/<place>art.webp; the recipe reads the
pieces' places from the same file (R) and lays them with `lay` of insides.py."""
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..'))
SS = 3                                                                    # (drawn so many times as large)
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'


def rgb(c): return (c >> 16 & 255, c >> 8 & 255, c & 255) if isinstance(c, int) else tuple(int(q) for q in c)
def mix(a, b, t): a, b = rgb(a), rgb(b); return tuple(round(p + (q - p) * t) for p, q in zip(a, b))
def dark(c, k): return tuple(min(255, round(q * k)) for q in rgb(c))


class Sheet:
    def __init__(self, w=1024, h=1024, col=0x808080):
        self.w, self.h = w, h; self.im = Image.new('RGB', (w * SS, h * SS), rgb(col)); self.hi = Image.new('L', (w * SS, h * SS), 128); self.d, self.e = ImageDraw.Draw(self.im), ImageDraw.Draw(self.hi)
        self.rnd = np.random.default_rng(5); self.o, self.r = (0, 0), None

    def at(self, r):
        """From here on the figures are a piece's own pixels, and nothing goes past its edge; its last pixels are drawn on round it, for the smaller copies."""
        self.end(); self.r = r; self.big, self.im, self.hi, self.o = (self.im, self.hi), Image.new('RGB', ((r[2] + 40) * SS, (r[3] + 40) * SS)), Image.new('L', ((r[2] + 40) * SS, (r[3] + 40) * SS), 128), (20, 20)
        self.d, self.e = ImageDraw.Draw(self.im), ImageDraw.Draw(self.hi); return r[2], r[3]
    def end(self):
        if not self.r: return
        (x, y, w, h), m = self.r, 4 * SS; box = (20 * SS, 20 * SS, (20 + w) * SS, (20 + h) * SS); self.r = None
        for big, a in zip(self.big, (self.im, self.hi)): a = np.asarray(a.crop(box)); big.paste(Image.fromarray(np.pad(a, ((m, m), (m, m), (0, 0))[:a.ndim], mode='edge')), (x * SS - m, y * SS - m))
        self.im, self.hi = self.big; self.o = (0, 0); self.d, self.e = ImageDraw.Draw(self.im), ImageDraw.Draw(self.hi)
    def q(self, p): return [((x + self.o[0]) * SS, (y + self.o[1]) * SS) for x, y in p]
    # col: the colour (None: as it is), up: how far it stands out, 0 to 255 (None: as it is)
    def poly(self, p, col=None, up=None):
        p = self.q(p)
        if col is not None: self.d.polygon(p, fill=rgb(col))
        if up is not None: self.e.polygon(p, fill=int(up))
    def rect(self, x0, y0, x1, y1, col=None, up=None): self.poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)], col, up)
    def ell(self, x, y, rx, ry=None, col=None, up=None):
        ry = rx if ry is None else ry; (a, b), = self.q([(x, y)]); box = [a - rx * SS, b - ry * SS, a + rx * SS, b + ry * SS]
        if col is not None: self.d.ellipse(box, fill=rgb(col))
        if up is not None: self.e.ellipse(box, fill=int(up))
    def ring(self, x, y, r, w, col=None, up=None):
        (a, b), = self.q([(x, y)]); box = [a - r * SS, b - r * SS, a + r * SS, b + r * SS]; w = max(1, round(w * SS))
        if col is not None: self.d.ellipse(box, outline=rgb(col), width=w)
        if up is not None: self.e.ellipse(box, outline=int(up), width=w)
    def line(self, p, w, col=None, up=None):
        p = self.q(p); w = max(1, round(w * SS))
        if col is not None: self.d.line(p, fill=rgb(col), width=w, joint='curve')
        if up is not None: self.e.line(p, fill=int(up), width=w, joint='curve')
    def grade(self, x0, y0, x1, y1, a, b, side=False):
        """A field that goes from colour a (top, or left) to b."""
        (X0, Y0), (X1, Y1) = [(round(p), round(q)) for p, q in self.q([(x0, y0), (x1, y1)])]
        if X1 <= X0 or Y1 <= Y0: return
        a, b = np.array(rgb(a), float), np.array(rgb(b), float); n = X1 - X0 if side else Y1 - Y0; t = np.linspace(0, 1, n)[:, None]; g = (a + (b - a) * t).astype(np.uint8)
        g = np.broadcast_to(g[None] if side else g[:, None], (Y1 - Y0, X1 - X0, 3)); self.im.paste(Image.fromarray(g.copy()), (X0, Y0))
    def field(self, a):
        """The whole piece out of numbers: an array of colours, 0 to 255, its first row the piece's top."""
        x, y, w, h = self.r; self.im.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((w * SS, h * SS), Image.BICUBIC), (self.o[0] * SS, self.o[1] * SS))
    def text(self, x, y, s, h, col, wide=1.0, font=FONT, up=None):
        """Letters h high from the left at x, their foot at y; wide: drawn out."""
        f = ImageFont.truetype(font, round(h * SS * 1.37)); b = f.getbbox(s); m = Image.new('L', (b[2] - b[0] + 4, b[3] - b[1] + 4)); ImageDraw.Draw(m).text((2 - b[0], 2 - b[1]), s, fill=255, font=f)
        m = m.resize((max(1, round(m.width * wide)), m.height)); (X, Y), = self.q([(x, y)]); at = (round(X), round(Y - m.height)); self.im.paste(rgb(col), at, m)
        if up is not None: self.hi.paste(int(up), at, m)
        return m.width / SS

    # ---- ornament
    def curl(self, x, y, r, a, turn, w, col=None, up=None, n=1.25, leaf=True):
        """A tendril that rolls itself up: from a point on its rim (angle a) inwards, turn 1 or -1."""
        p = [(x + r * (1 - 0.78 * t) * math.cos(a + turn * t * n * 2 * math.pi), y + r * (1 - 0.78 * t) * math.sin(a + turn * t * n * 2 * math.pi)) for t in np.linspace(0, 1, 22)]
        self.line(p, w, col, up); self.ell(*p[-1], w * 1.25, None, col, up)
        if leaf:
            for t in (0.12, 0.3, 0.5): b = a + turn * t * n * 2 * math.pi; q = r * (1 - 0.78 * t); c = (x + (q + w * 1.5) * math.cos(b), y + (q + w * 1.5) * math.sin(b)); self.ell(*c, w * 1.15, w * 0.85, col, up)
    def vine(self, x0, y0, x1, y1, w, cols, up=None, waves=None, flower=None):
        """A vine up a field, its curls to the left and right in turn. cols: stem and leaves, a second colour."""
        W, L = x1 - x0, y1 - y0; n = waves or max(2, round(L / (W * 0.62))); c = (x0 + x1) / 2; s = L / n
        self.line([(c + W * 0.2 * math.sin(math.pi * (y - y0) / s), y) for y in np.linspace(y0, y1, n * 14)], w, cols[0], up)
        for i in range(n):
            g = 1 if i % 2 else -1; y = y0 + s * (i + 0.5); r = min(W * 0.27, s * 0.47); x = c + g * W * 0.19
            self.curl(x, y, r, math.pi / 2 if g > 0 else math.pi / 2, g, w, cols[i % len(cols)], up)
            for t in (0.25, 0.8): b = (c - g * W * (0.30 + 0.08 * t), y0 + s * (i + t)); self.poly([(b[0] - g * W * 0.1, b[1] - s * 0.1), (b[0] + g * W * 0.04, b[1] - s * 0.12), (b[0] + g * W * 0.12, b[1] + s * 0.06), (b[0] - g * W * 0.02, b[1] + s * 0.1)], cols[(i + 1) % len(cols)], up)
            if flower is not None: self.ell(x, y, r * 0.3, None, flower, up); self.ell(x, y, r * 0.13, None, cols[0], up)
    def filled(self, x0, y0, x1, y1, r, w, col=None, up=None):
        """A field covered with small curls, as carved wood is."""
        nx, ny = max(1, round((x1 - x0) / (r * 1.9))), max(1, round((y1 - y0) / (r * 1.9))); a, b = (x1 - x0) / nx, (y1 - y0) / ny
        for j in range(ny):
            for i in range(nx): self.curl(x0 + a * (i + 0.5), y0 + b * (j + 0.5), min(a, b) * 0.47, math.pi * ((i + j) % 2) + 0.5, 1 if (i + j) % 2 else -1, w, col, up, 1.0)
    def keel(self, x, y, r, h, n=9, bulge=1.12):
        """The outline of an arch that swells and ends in a point (a kokoshnik): from its left foot over its point to its right foot, r half its width, h its height."""
        L = [(-1.0, 0.0), (-bulge * 0.985, 0.2), (-0.95, 0.42), (-0.7, 0.62), (-0.4, 0.745), (-0.17, 0.84), (-0.05, 0.93), (0.0, 1.0)]
        return [(x + a * r, y - b * h) for a, b in L] + [(x - a * r, y - b * h) for a, b in L[-2::-1]]

    # ---- people of paint: icons
    def saint(self, x0, y0, x1, y1, robe=0x3f5f8d, cloak=0x8d3f4d, sky=(0x5f8790, 0xb9a676), seed=0, angel=False, two=False, throne=False, stand=True, halo=0xe9c564):
        """A saint in the field, on a painted ground: a halo, a head, a robe with its folds, a cloak over one shoulder."""
        W, L = x1 - x0, y1 - y0; self.grade(x0, y0, x1, y1, *sky); robe, cloak = (mix(q, mix(*sky, 0.5), 0.22) for q in (robe, cloak)); r = np.random.default_rng(seed + 11)
        if stand: self.grade(x0, y1 - 0.13 * L, x1, y1, 0x8a7a52, 0x5f5338)
        def one(c, k, robe, cloak, low):
            T, S = y1 - low * L, k * L; P = lambda a, b: (c + a * S, T - b * S)                  # (a: to the right, b: up, in heights of the figure)
            if angel: [self.poly([P(g * 0.08, 0.78), P(g * 0.24, 0.86), P(g * 0.27, 0.6), P(g * 0.2, 0.28), P(g * 0.11, 0.45)], 0xe9dcc4) for g in (-1, 1)]
            self.ell(*P(0, 0.9), 0.115 * S, None, dark(halo, 0.72)); self.ell(*P(0, 0.9), 0.102 * S, None, halo)
            self.poly([P(-0.1, 0.0), P(-0.135, 0.3), P(-0.15, 0.62), P(-0.12, 0.76), P(-0.04, 0.81), P(0.04, 0.81), P(0.12, 0.76), P(0.15, 0.62), P(0.13, 0.3), P(0.11, 0.0)], robe)
            for i in range(5): a = -0.085 + 0.042 * i; self.line([P(a, 0.02), P(a * 1.1 + 0.012 * math.sin(i * 2 + seed), 0.3), P(a * 0.9, 0.55)], 0.012 * S, dark(robe, 1.35 if i % 2 else 0.62))
            self.poly([P(-0.155, 0.6), P(-0.12, 0.765), P(-0.03, 0.8), P(0.05, 0.6), P(0.15, 0.44), P(0.145, 0.24), P(0.05, 0.3), P(-0.06, 0.16), P(-0.12, 0.2)], cloak)
            for i in range(4): self.line([P(-0.11 + 0.03 * i, 0.72 - 0.06 * i), P(-0.05 + 0.045 * i, 0.46 - 0.03 * i), P(0.0 + 0.04 * i, 0.27)], 0.011 * S, dark(cloak, 1.4 if i % 2 else 0.6))
            self.rect(*P(-0.022, 0.84), *P(0.022, 0.78), 0xb98a68); hair = (0x4a3226, 0x8d8078, 0x2f2420, 0x6a4a30)[int(r.integers(4))]
            self.ell(*P(0, 0.905), 0.052 * S, 0.064 * S, hair); self.ell(*P(0, 0.895), 0.036 * S, 0.05 * S, 0xc99a74)
            if not angel and r.random() < 0.75: self.ell(*P(0, 0.862), 0.032 * S, 0.034 * S, hair); self.ell(*P(0, 0.9), 0.031 * S, 0.034 * S, 0xc99a74)
            self.ell(*P(-0.013, 0.905), 0.006 * S, None, 0x3a2820); self.ell(*P(0.013, 0.905), 0.006 * S, None, 0x3a2820)
            self.ell(*P(0.075, 0.56), 0.022 * S, 0.03 * S, 0xc99a74); b = P(-0.05, 0.6); self.rect(b[0] - 0.045 * S, b[1] - 0.02 * S, b[0] + 0.045 * S, b[1] + 0.09 * S, 0xb5873a); self.line([(b[0] - 0.03 * S, b[1] + 0.035 * S), (b[0] + 0.03 * S, b[1] + 0.035 * S)], 0.01 * S, 0x5b3a24)
        if throne:
            c = (x0 + x1) / 2; self.poly([(c - 0.3 * W, y1), (c - 0.3 * W, y0 + 0.42 * L), (c, y0 + 0.2 * L), (c + 0.3 * W, y0 + 0.42 * L), (c + 0.3 * W, y1)], 0xa8854a); self.poly([(c - 0.24 * W, y1), (c - 0.24 * W, y0 + 0.45 * L), (c, y0 + 0.26 * L), (c + 0.24 * W, y0 + 0.45 * L), (c + 0.24 * W, y1)], 0x7d5f38)
            one(c, 0.82, robe, cloak, 0.05); one(x0 + 0.15 * W, 0.66, 0x7a4a3a, 0x4a6a5a, 0.06); one(x1 - 0.15 * W, 0.66, 0x5a5478, 0x9a7a4a, 0.06)
        elif two: one(x0 + 0.32 * W, 0.84, robe, cloak, 0.05); one(x1 - 0.32 * W, 0.8, cloak if isinstance(cloak, int) else 0x5a6a8a, 0x6a7a5a if seed % 2 else 0x9a6a4a, 0.04)
        else: one((x0 + x1) / 2, 0.88, robe, cloak, 0.05)

    # ---- the light on what is carved, the wear of what is painted
    def done(self, path, relief=1.0, noise=2.0, quality=86, only=None):
        """only: rectangles where the light is worked out (none: all over)."""
        self.end(); h = np.asarray(self.hi.filter(ImageFilter.GaussianBlur(SS * 0.45)), np.float32); low = np.asarray(self.hi.resize((self.w, self.h), Image.BOX).filter(ImageFilter.GaussianBlur(4)).resize(self.hi.size, Image.BILINEAR), np.float32)
        k = SS; g = np.zeros_like(h); g[k:-k, k:-k] = (h[k:-k, k:-k] - h[:-2 * k, k:-k]) * 1.0 + (h[k:-k, k:-k] - h[k:-k, :-2 * k]) * 0.6       # (the light from above and a little from the left)
        s = np.clip(1 + relief * (g * 0.0042 + (h - low) * 0.0052), 0.28, 1.75); im = np.asarray(self.im, np.uint8); out = np.empty_like(im)
        for c in range(3): out[..., c] = np.clip(im[..., c] * s + np.maximum(0, s - 1.3) * 60, 0, 255)
        im = Image.fromarray(out).resize((self.w, self.h), Image.BOX)
        if noise:
            r = np.random.default_rng(3); a = np.asarray(im, np.int16); soft = np.asarray(Image.fromarray(r.integers(0, 255, (self.h // 16, self.w // 16), np.uint8)).resize((self.w, self.h), Image.BICUBIC), np.int16) - 128
            a = a + (r.normal(0, noise, (self.h, self.w, 1)) + soft[..., None] * 0.035 * noise).astype(np.int16); im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
        os.makedirs(os.path.dirname(path), exist_ok=True); im.save(path, quality=quality, method=6); print(path, os.path.getsize(path) // 1024, 'KB')


def cloud(w, h, cells, seed=0, wrap=True):
    """A soft noise of 0 to 1 over w by h dots: cells [(across, down, how much) ...]; wrap: it goes on over its own edges."""
    r = np.random.default_rng(seed); out = np.zeros((h, w), np.float32); m = 0.0
    for a, b, k in cells:
        g = r.random((b, a), np.float32); x, y = np.arange(w) * a / w, np.arange(h) * b / h; i, j = x.astype(int), y.astype(int); s = lambda t: t * t * (3 - 2 * t); fx, fy = s(x - i)[None], s(y - j)[:, None]
        n = (lambda q, c: (q + 1) % c) if wrap else (lambda q, c: np.minimum(q + 1, c - 1)); I, J = n(i, a), n(j, b); at = lambda p, q: g[p][:, q]
        out += k * ((at(j, i) * (1 - fx) + at(j, I) * fx) * (1 - fy) + (at(J, i) * (1 - fx) + at(J, I) * fx) * fy); m += k
    return out / m


def oiled(path, pieces):
    """Paintings as oil on old cloth: no edge quite straight, soft strokes, the light on the middle of the matter and brown shade round it, a varnish gone yellow. pieces: [(where it is, the matter's
    place in shares across and down, or None for one that is light all over) ...]."""
    im = np.asarray(Image.open(path).convert('RGB'), np.float32).copy(); q = np.random.default_rng(12)
    soft = lambda w, h, c: np.asarray(Image.fromarray(q.integers(0, 255, (max(2, h // c), max(2, w // c)), np.uint8)).resize((w, h), Image.BICUBIC), np.float32) / 127.5 - 1
    for (x, y, w, h), m in pieces:
        a, b = m or (0.5, 0.45); x, y, w, h = x - 4, y - 4, w + 8, h + 8; P = im[y:y + h, x:x + w]; U, V = np.meshgrid(np.arange(w), np.arange(h)); du, dv = 2.4 * soft(w, h, 7) + 1.0 * soft(w, h, 3), 2.4 * soft(w, h, 7) + 1.0 * soft(w, h, 3)
        L = np.zeros_like(P)                                               # (each dot the mean of a short stroke along a way that wanders)
        for s in (-2, -1, 0, 1, 2): g = 1.9 * soft(w, h, 26) if s == -2 else g; L += P[np.clip(V + dv + s * np.sin(g * 1.6), 0, h - 1).astype(int), np.clip(U + du + s * np.cos(g * 1.6), 0, w - 1).astype(int)] / 5
        d = np.hypot((U / w - a) * 1.25, (V / h - b)); k = np.clip(1.16 - 1.0 * d ** 1.5 + 0.05 * soft(w, h, 3), 0.3, 1.2) if m else 1.03 + 0.05 * soft(w, h, 3); L = 255 * (L / 255 * k[..., None]) ** (1.22 if m else 1.0)
        im[y:y + h, x:x + w] = L * (np.array((1.05, 0.98, 0.84), np.float32) if m else 1.0)
    Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(path, quality=86, method=6); print(os.path.getsize(path) // 1024, 'KB with the paintings oiled')
