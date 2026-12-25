"""A place in Riga measured for its Blender recipe (tools/riga/blender): the laser scan's returns, the city's own 3D model of the houses and the air photo.

    python3 -I tools/riga/measure.py plan X Z R OUT.png                          the place from above: the photo, the scan's heights and the 3D model's edges with a metre grid
    python3 -I tools/riga/measure.py side X0 Z0 X1 Z1 DEPTH OUT.png [--both]     from the side: every return within DEPTH m behind the line (on the left of the way from the first point
                                                                               to the second; --both: on either side of it), along the line and by height
    python3 -I tools/riga/measure.py faces X Z R                                 the 3D model's faces there as text: corners (x, z, y), one a line, the biggest first

OF=<neighbourhood> says whose 3D models to read (the folders of RIGA_SRC/lod2: vecpilseta the Old Town, centrs, latgale the market's, kipsala, salas,
tornakalns the library's ...); without it none are, all of them take minutes. Heights are the game's (LAS-2000.5). The scan is of 2015 to 2018 with 5 to 7 returns a square metre, the models are of 2021 and 2022.
"""
import glob
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C  # noqa: E402

OF = os.environ.get('OF', 'none')


def returns(x0, z0, x1, z1):
    import scan
    out = []
    for e in range(int((C.E0 + x0) // 1000), int((C.E0 + x1) // 1000) + 1):
        for n in range(int((C.N0 - z1) // 1000), int((C.N0 - z0) // 1000) + 1):
            if not os.path.exists(os.path.join(C.SRC, 'laz', f'{e}_{n}.laz')):
                print('no scan for', e, n); continue
            x, z, y, k = scan.points(e, n)
            m = (x >= x0) & (x <= x1) & (z >= z0) & (z <= z1) & (k != 7)
            out.append(np.c_[x[m], z[m], y[m], k[m]])
    return np.concatenate(out) if out else np.zeros((0, 4))


def faces(x, z, r):
    """The 3D models' faces whose middle lies within r of a place: arrays of (x, z, y)."""
    import lod2 as L
    out = []
    e, n = C.E0 + x, C.N0 - z
    for h in sorted(glob.glob(os.path.join(C.SRC, 'lod2', f'{OF}_lod2', '*.gdb'))):
        for w in L.layer_of(h):
            if w is None:
                continue
            w = bytes(w)
            for f in every(w):
                m = f.mean(0)
                if math.hypot(m[0] - e, m[1] - n) < r:
                    out.append(np.c_[f[:, 0] - C.E0, C.N0 - f[:, 1], f[:, 2] - C.H0])
    return out


def every(b):
    import struct
    pos = [0]

    def u():
        v = struct.unpack_from('<I', b, pos[0])[0]; pos[0] += 4; return v

    def geom():
        pos[0] += 1; t = u(); base = t & 0xffff if t & 0x80000000 else (t & 0xffff) % 1000
        if base in (3, 17):
            for k in range(u()):
                m = u(); a = np.frombuffer(b, '<f8', m * 3, pos[0]).reshape(-1, 3); pos[0] += m * 24
                if k == 0: yield a[:-1] if len(a) > 3 and np.allclose(a[0], a[-1]) else a
        else:
            for _ in range(u()):
                yield from geom()
    yield from geom()


def plan(x, z, r, out):
    import photo
    n = 1000; s = n / (2 * r)
    try: a = Image.fromarray(photo.crop('rgb', x - r, z - r, x + r, z + r, n))
    except Exception as e: print('no photo:', e); a = Image.new('RGB', (n, n))
    P = returns(x - r, z - r, x + r, z + r); H = np.full((n // 4, n // 4), np.nan)
    o = np.argsort(P[:, 2]); H[np.clip(((P[o, 1] - z + r) * s / 4).astype(int), 0, n // 4 - 1), np.clip(((P[o, 0] - x + r) * s / 4).astype(int), 0, n // 4 - 1)] = P[o, 2]
    lo, hi = np.nanpercentile(H, 2), np.nanpercentile(H, 99.7); import cv2
    c = cv2.applyColorMap(np.nan_to_num(np.clip((H - lo) / max(hi - lo, 1), 0, 1) * 255).astype(np.uint8), cv2.COLORMAP_TURBO)[..., ::-1].copy(); c[np.isnan(H)] = 0
    b = Image.fromarray(c).resize((n, n), 0)
    for im in (a, b):
        d = ImageDraw.Draw(im); step = 10 if r <= 60 else 20 if r <= 120 else 50
        for f in F: d.polygon([((p[0] - x + r) * s, (p[1] - z + r) * s) for p in f], outline=(255, 0, 255))
        for v in range(math.ceil((x - r) / step) * step, int(x + r) + 1, step): d.line([((v - x + r) * s, 0), ((v - x + r) * s, n)], fill=(255, 255, 255, 60)); d.text(((v - x + r) * s + 2, 2), str(v), fill=(255, 255, 0))
        for v in range(math.ceil((z - r) / step) * step, int(z + r) + 1, step): d.line([(0, (v - z + r) * s), (n, (v - z + r) * s)], fill=(255, 255, 255, 60)); d.text((2, (v - z + r) * s + 2), str(v), fill=(255, 255, 0))
    W = Image.new('RGB', (2 * n, n)); W.paste(a, (0, 0)); W.paste(b, (n, 0)); W.save(out)
    print(f'heights {lo:.1f} (blue) to {hi:.1f} (red); highest return {P[:, 2].max():.1f}, ground about {np.median(P[P[:, 3] == 2, 2]) if (P[:, 3] == 2).any() else float("nan"):.1f}; {len(F)} faces of the 3D model -> {out}')


def side(x0, z0, x1, z1, depth, out, both=False):
    L = math.hypot(x1 - x0, z1 - z0); u, w = (x1 - x0) / L, (z1 - z0) / L; k = depth + 1
    P = returns(min(x0, x1) - k, min(z0, z1) - k, max(x0, x1) + k, max(z0, z1) + k)
    s, v = (P[:, 0] - x0) * u + (P[:, 1] - z0) * w, (P[:, 0] - x0) * w - (P[:, 1] - z0) * u       # (v: to the left of the way, from above with z down)
    m = (s > -2) & (s < L + 2) & (v < depth) & (v > (-depth if both else -0.5)); s, v, y, c = s[m], v[m], P[m, 2], P[m, 3]
    lo, hi = math.floor(y.min()) - 1, math.ceil(y.max()) + 1; q = min(1900 / (L + 4), 1300 / (hi - lo)); n, h = int((L + 4) * q), int((hi - lo) * q)
    a = np.full((h, n, 3), 255, np.uint8); o = np.argsort(-v)
    col = np.where(np.isin(c[o], (3, 4, 5))[:, None], [120, 190, 120], np.where((c[o] == 2)[:, None], [170, 140, 100], np.stack([np.clip(v[o] / depth, 0, 1) * 170, np.clip(v[o] / depth, 0, 1) * 170, 90 + np.clip(v[o] / depth, 0, 1) * 130], 1)))
    i, j = np.clip(((hi - y[o]) * q).astype(int), 0, h - 2), np.clip(((s[o] + 2) * q).astype(int), 0, n - 2)
    for a0 in (0, 1):
        for b0 in (0, 1): a[i + a0, j + b0] = col
    im = Image.fromarray(a); d = ImageDraw.Draw(im); st = 1 if hi - lo < 25 else 5
    for g in range(lo, hi + 1): (g % st == 0) and (d.line([(0, (hi - g) * q), (n, (hi - g) * q)], fill=(225, 225, 235) if g % 5 else (190, 190, 210)), d.text((2, (hi - g) * q - 10), str(g), fill=(200, 0, 0)))
    for g in range(0, int(L) + 1, 5): d.line([((g + 2) * q, 0), ((g + 2) * q, h)], fill=(225, 225, 235)); d.text(((g + 2) * q + 2, h - 12), str(g), fill=(200, 0, 0))
    im.save(out); print(f'{len(y)} returns, heights {y.min():.2f} to {y.max():.2f} -> {out}')


if __name__ == '__main__':
    k, *a = sys.argv[1:]
    if k == 'plan': F = faces(*map(float, a[:3])); plan(*map(float, a[:3]), a[3])
    elif k == 'side': side(*map(float, a[:5]), a[5], '--both' in a)
    else:
        F = faces(*map(float, a[:3])); area = lambda f: np.linalg.norm(sum((np.cross(f[i] - f[0], f[(i + 1) % len(f)] - f[0]) for i in range(len(f))), np.zeros(3))) / 2
        for f in sorted(F, key=area, reverse=True): print(f'{area(f):8.1f} m2', ' '.join('(%.2f %.2f %.2f)' % tuple(p) for p in f))
