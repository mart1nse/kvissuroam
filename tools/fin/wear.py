"""The wear on Ahvenisto's kerbs, walls and rails, one small picture for all of them (Martin, 22 Dec 2026: "add some wear
and tear on the kerbs. then find a few places where the barriers might also have some more wear and perhaps some impact
stripes"; his photos of the circuit show it: paint gone in flakes from the pit wall's blocks, rust running down from their
lifting holes, moss at their feet, kerbs whose blue is scrubbed pale by tyres and barred with rubber).

  wear.webp   1024 x 512, four strips of 128 (from the top), each tiling along:
    0 the wall     9 m by 1.1 m   red: paint chipped off    green: rust and rain run down it   blue: rubber   cover: soil and moss
    1 the rails    8 m by 1.1 m   the same four
    2 the kerbs    9 m by 1 m     the same four, the track's side at the top
    3 impacts      9 m by 1.1 m   as it looks: long scrapes in other cars' paint, tyre smears, gouges, with their cover
src/world/hml/wear.js reads it. Everything is made here from numbers: no photograph.

  python3 tools/fin/wear.py [out folder, public/data/hml]
"""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, gaussian_filter1d

OUT = sys.argv[1] if len(sys.argv) > 1 else 'public/data/hml'
S = 2; W, H = 1024 * S, 128 * S                   # (drawn at twice the size)
rng = np.random.default_rng(1967)
U = (np.arange(W) + 0.5) / W; V = 1 - (np.arange(H) + 0.5) / H     # (V: 0 at the foot)


def noise(su, sv, seed=None):
    """Smooth noise of 0..1, tiling along, blurred by su, sv dots."""
    n = gaussian_filter(rng.random((H, W)), (sv, su), mode=('reflect', 'wrap'))
    lo, hi = np.percentile(n, [1, 99]); return np.clip((n - lo) / (hi - lo), 0, 1)


def step(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)


def near(us, w):
    """How near each column is to one of the places us (metres over the tile's), falling off over w."""
    d = np.min([np.abs((U - u + 0.5) % 1 - 0.5) for u in us], 0); return np.clip(1 - d / w, 0, 1)


def flakes(more):
    """Paint off in flakes of 1 to 8 cm with hard edges: more (0..1, by place) says how readily it goes."""
    n = 0.55 * noise(9, 7) + 0.3 * noise(3.2, 2.6) + 0.15 * noise(1.1, 1.1)
    return step(0, 0.05, n - (0.9 - 0.42 * more))


def runs(tops, length, width):
    """Rust and rain running down from (u, v) places."""
    out = np.zeros((H, W))
    for u, v, k in tops:
        d = (U - u + 0.5) % 1 - 0.5; L = length * (0.5 + 0.8 * rng.random())
        for _ in range(3):
            c = (rng.random() - 0.5) * width * 1.4; w = width * (0.25 + 0.4 * rng.random())
            fall = np.clip((v - V) / L, 0, 1)[:, None]
            out = np.maximum(out, k * np.exp(-((d - c - 0.15 * width * np.sin(fall * 7)) / (w * (1 - 0.5 * fall))) ** 2) * np.where((v - V)[:, None] >= 0, (1 - fall) ** 1.3, 0))
    return out


def wall():
    m = 1 / 9; joints = [i * m for i in range(9)]; v = V[:, None]
    big = noise(90, 26)
    more = 0.26 + 0.55 * step(0.5, 0.95, big) + 0.34 * near(joints, 0.006)[None] + 0.45 * step(0.955, 1, v) + 0.3 * step(0.16, 0, v)
    chip = flakes(np.clip(more, 0, 1))
    holes = [((i + f) * m, 0.76, 0.55 + 0.45 * rng.random()) for i in range(9) for f in (0.27, 0.73) if rng.random() < 0.8]
    rain = noise(3.5, 90) * noise(1.5, 60)
    run = np.clip(runs(holes, 0.55, 0.0032) + 0.75 * step(0.3, 0.75, rain) * step(0.1, 1.0, v) + 0.3 * near(joints, 0.0022)[None], 0, 1)
    rub = step(0.62, 0.95, noise(70, 1.4)) * np.exp(-((v - 0.4) / 0.2) ** 2) * step(0.35, 0.8, noise(60, 20)) * 0.75
    soil = np.clip(step(0.3, 0.0, v + 0.16 * (noise(14, 8) - 0.5)) * (0.55 + 0.6 * noise(5, 5)), 0, 1)
    return chip, run, rub, soil


def rail():
    m = 1 / 8; joints = [i * 2 * m for i in range(4)]; v = V[:, None]; chip = np.zeros((H, W)); run = np.zeros((H, W)); rub = np.zeros((H, W))
    long = 0.6 * noise(60, 1.6) + 0.4 * noise(16, 1.0)
    for y0 in (0.28, 0.52, 0.76):
        a, b = y0 / 1.1, (y0 + 0.22) / 1.1; mid = np.exp(-((v - (a + b) / 2) / 0.045) ** 2); inn = (v > a) & (v < b)
        chip = np.where(inn, np.maximum(step(0.6, 0.7, long * (0.45 + 0.75 * mid) + 0.18 * near(joints, 0.02)[None]), flakes(np.clip(0.12 + 0.5 * near(joints, 0.018)[None] + 0.3 * (np.abs(v - a) < 0.015), 0, 1))), chip)
        rub = np.where(inn, mid * step(0.45, 0.9, noise(110, 2.2)) * step(0.3, 0.7, noise(90, 30)), rub)
        run = np.maximum(run, runs([(u + s, b - 0.02, 0.5 + 0.5 * rng.random()) for u in joints for s in (-0.006, 0.006)], 0.2, 0.004))
    run = np.clip(run + 0.4 * step(0.55, 0.9, noise(5, 40)), 0, 1)
    soil = np.clip(step(0.62, 0.2, v + 0.35 * (noise(10, 9) - 0.5)) * (0.35 * step(0.45, 0.8, noise(16, 12)) + 0.5 * step(0.6, 0.85, 0.6 * noise(2.2, 2.2) + 0.4 * noise(12, 10))), 0, 1)
    return chip, run, rub * 0.9, soil


def kerb():
    v = V[:, None]                                 # (1 at the track's side, 0 at the grass)
    path = np.exp(-((v - 0.72) / 0.26) ** 2)       # (where the tyres go over it, on the crown and the side to the track)
    fine = 0.5 * noise(34, 1.6) + 0.3 * noise(9, 1.5) + 0.2 * noise(1.2, 1.2)
    chip = np.clip(step(0.56, 0.74, fine * (0.6 + 0.6 * path) + 0.2 * (noise(120, 40) - 0.5)) * 0.95 + flakes(np.full((H, W), 0.12)), 0, 1)
    rub = np.zeros((H, W))
    for _ in range(46):                            # (tyres crossing it at a slant, a pair of edges each)
        u0, v0, L, sl, w = rng.random(), 0.35 + 0.62 * rng.random(), 0.05 + 0.2 * rng.random(), (rng.random() - 0.35) * 0.5, 0.02 + 0.05 * rng.random()
        d = (U - u0) % 1; t = d / L; on = (t < 1) * np.sin(np.pi * np.clip(t, 0, 1)) ** 0.6
        line = v0 + sl * (t - 0.5) * 0.6
        rub = np.maximum(rub, np.clip(1.25 - np.abs(V[:, None] - line[None]) / w, 0, 1) ** 0.7 * on[None] * (0.35 + 0.65 * rng.random()))
    rub *= 0.55 + 0.6 * noise(26, 0.9)
    run = 0.6 * step(0.5, 0.95, noise(20, 9)) * step(0.7, 0.1, v)
    soil = np.clip(step(0.32, 0.0, v + 0.3 * (noise(9, 7) - 0.5)) + 0.5 * step(0.72, 0.95, noise(3, 3)) * step(0.6, 0.2, v), 0, 1)
    return chip, run, np.clip(rub, 0, 1), soil


def impacts():
    rgb = np.zeros((H, W, 3)); al = np.zeros((H, W))

    def lay(a, c):
        nonlocal rgb, al
        a = np.clip(a, 0, 1); rgb = rgb * (1 - a[..., None]) + np.array(c) / 255 * a[..., None]; al = al + (1 - al) * a

    def scrape(u0, L, v0, v1, w, c, k):
        t = (U - u0) / L; on = np.clip(np.minimum(t * 9, (1 - t) * 2.6), 0, 1) ** 0.8; line = v0 + (v1 - v0) * np.clip(t, 0, 1) ** 0.7 + 0.004 * np.sin(t * 31 + v0 * 90)
        hair = 0.35 + 0.65 * step(0.3, 0.7, gaussian_filter1d(rng.random((H, W)), 0.7, axis=0)[:, [0]] * 0.0 + noise(120, 0.8)); gaps = step(0.12, 0.3, noise(26, 3))
        lay(np.clip(1.35 - np.abs(V[:, None] - line[None]) / (w * 1.9), 0, 1) * on[None] * hair * gaps * k, c)

    def smear(u0, L, v0, h, k):                     # (a tyre along the wall: a broad black band, its tread's ribs, rising as it climbs)
        t = (U - u0) / L; on = np.clip(np.minimum(t * 6, (1 - t) * 1.8), 0, 1); mid = v0 + 0.1 * np.sin(np.clip(t, 0, 1) * np.pi)
        d = np.abs(V[:, None] - mid[None]) / h; ribs = 0.72 + 0.28 * np.cos(d * 26)
        lay(np.clip(1.4 - 1.1 * d, 0, 1) * on[None] * ribs * (0.45 + 0.6 * noise(40, 2)) * k, (17, 16, 18))

    smear(0.04, 0.42, 0.24, 0.11, 0.92); smear(0.3, 0.5, 0.36, 0.07, 0.7); smear(0.62, 0.3, 0.2, 0.12, 0.6)
    for u0, L, v0, v1, w, c, k in [(0.08, 0.5, 0.56, 0.5, 0.02, (168, 38, 42), 0.95), (0.1, 0.36, 0.62, 0.6, 0.009, (168, 38, 42), 0.9), (0.16, 0.7, 0.48, 0.42, 0.012, (214, 214, 216), 0.9),
                                   (0.22, 0.42, 0.7, 0.66, 0.016, (206, 170, 64), 0.85), (0.4, 0.46, 0.54, 0.52, 0.01, (24, 24, 28), 0.95), (0.5, 0.34, 0.62, 0.58, 0.022, (70, 86, 74), 0.8),
                                   (0.05, 0.3, 0.44, 0.45, 0.008, (30, 30, 34), 0.95), (0.55, 0.4, 0.76, 0.74, 0.007, (220, 220, 220), 0.8), (0.12, 0.78, 0.33, 0.3, 0.006, (30, 30, 32), 0.9)]:
        scrape(u0, L, v0, v1, w, c, k)
    # gouges: the paint and a skin of concrete or zinc gone, pale with a dark lip
    for _ in range(34):
        u, v, r = 0.08 + 0.62 * rng.random() ** 1.3, 0.3 + 0.42 * rng.random() ** 1.3, 0.0012 + 0.0042 * rng.random() ** 2
        d = np.hypot((U[None] - u) * (0.18 + 0.3 * rng.random()), (V[:, None] - v) / 8 * 1.1) / r + 0.8 * (noise(2.4, 2.4) - 0.5)
        lay(step(1.25, 1.05, d) * 0.7, (58, 54, 52)); lay(step(1.0, 0.85, d), (168, 162, 156))
    return rgb, al


out = np.zeros((4 * H, W, 4))
for k, f in enumerate((wall, rail, kerb)):
    for c, a in enumerate(f()): out[k * H:(k + 1) * H, :, c] = a
rgb, al = impacts(); out[3 * H:, :, :3] = rgb; out[3 * H:, :, 3] = al
# (averaged down by hand: the strips' colours are not weighted by their cover, three of the four hold no colour)
o = out.reshape(512, S, 1024, S, 4).mean((1, 3))
c3 = (out[3 * H:, :, :3] * (out[3 * H:, :, 3:] + 1e-3)).reshape(128, S, 1024, S, 3).sum((1, 3)) / (out[3 * H:, :, 3:] + 1e-3).reshape(128, S, 1024, S, 1).sum((1, 3))
o[384:, :, :3] = c3
im = Image.fromarray((np.clip(o, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA'); p = os.path.join(OUT, 'wear.webp')
im.save(p, quality=90, alpha_quality=90, method=6, exact=True); print(p, im.size, os.path.getsize(p) // 1024, 'KB', [round(float(o[k * 128:(k + 1) * 128, :, c].mean()), 3) for k in range(4) for c in range(4)])
