"""What a lamp's light meets on its way out through a crown (Martin, 26 Dec 2026, for Helsinki's and Hämeenlinna's northern lights: a street lamp's light
through the trees, "leaf shadows"): a metre or two of boughs, twigs and leaves as the lamp sees them, 3.6 m a side, every edge wraps. The leaves are
Blender's: the very sprays the game's limes are made of (tools/trees/sprays.py), hung in two layers. A lamp's head is a hand's breadth or two wide, so the
leaves close to it throw a soft shade and those further out a sharp one: each layer is blurred by how near it hangs.
One grey picture, 512 px: 255 the light goes by, 0 a bough stops it. src/lamplight.js reads it twice, one over the other, and moves them by the wind.
  /tmp/bv/bin/python tools/north/leafshade.py        (bpy 5.3.1; some 20 s) -> public/data/north/leafshade.webp"""
import math, os, sys
import numpy as np
import bpy
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..', '..')
sys.path.insert(0, os.path.join(HERE, '..', 'trees'))
import sprays
from PIL import Image

SIDE, PX, BIG = 3.6, 512, 1024          # metres a side; the picture's pixels, and those it is taken at
OUT = os.path.join(ROOT, 'public/data/north/leafshade.webp')


def turned(v, yaw, tilt, roll, at):
    c, s = math.cos(roll), math.sin(roll); v = v @ np.array([[c, 0, -s], [0, 1, 0], [s, 0, c]])
    c, s = math.cos(tilt), math.sin(tilt); v = v @ np.array([[1, 0, 0], [0, c, s], [0, -s, c]])
    c, s = math.cos(yaw), math.sin(yaw); v = v @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    return v + at


def layer(seed, limbs, each):
    """Boughs across the tile, sprays along both sides of each: corners and triangles, and the same once more over every edge."""
    rng = np.random.default_rng(seed); V, F, n = [], [], 0
    kit = [sprays.broad('lime', k)[:2] for k in range(4)]
    def put(v, f):
        nonlocal n
        for i in (-1, 0, 1):
            for j in (-1, 0, 1):
                w = v + [i * SIDE, j * SIDE, 0]
                lo, hi = w.min(0), w.max(0)
                if hi[0] < 0 or hi[1] < 0 or lo[0] > SIDE or lo[1] > SIDE: continue
                V.append(w); F.append(f + n); n += len(w)
    for b in range(limbs):
        yaw = rng.uniform(0, math.tau); at = np.array([*rng.uniform(0, SIDE, 2), 0]); d = np.array([math.sin(-yaw), math.cos(yaw), 0.0])
        k = sprays.Kit(seed * 100 + b); L = rng.uniform(2.0, 3.0); line = np.array([at + d * L * t + np.array([d[1], -d[0], 0]) * 0.12 * math.sin(3 * t + b) for t in np.linspace(0, 1, 9)])
        # (the bough itself: `twig` cuts at a spray's cell, so its ring is laid here)
        u = np.array([d[1], -d[0], 0]); r = np.linspace(0.028, 0.010, 9)[:, None]
        ring = np.concatenate([line - u * r, line + u * r]); f = np.array([t for i in range(8) for t in ((i, i + 1, i + 10), (i, i + 10, i + 9))]); put(ring, f)
        for e in range(each):
            t = (e + rng.uniform(0.2, 0.8)) / each; v, f = kit[rng.integers(0, 4) if rng.random() < 0.6 else rng.integers(2, 4)]
            side = 1 if e % 2 else -1; p = at + d * L * t
            put(turned(v * rng.uniform(0.6, 0.95), yaw + side * rng.uniform(0.6, 1.2), rng.uniform(-0.5, 0.5), rng.uniform(-0.6, 0.6), p + [0, 0, rng.uniform(-0.2, 0.2)]), f)
    return np.vstack(V), np.vstack(F)


def cover(v, f):
    """How much of each pixel something stands in (Cycles, looked at straight through the layer)."""
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False; s.cycles.samples = 12; s.cycles.max_bounces = 0
    s.render.film_transparent = True; s.render.resolution_x = s.render.resolution_y = BIG; s.view_settings.view_transform = 'Raw'
    s.render.image_settings.file_format = 'PNG'; s.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c
    c.data.type = 'ORTHO'; c.data.ortho_scale = SIDE; c.location = (SIDE / 2, SIDE / 2, 6); c.data.clip_end = 20
    m = bpy.data.meshes.new('m'); m.from_pydata(v.tolist(), [], f.tolist()); m.update()
    s.collection.objects.link(bpy.data.objects.new('o', m))
    s.render.filepath = '/tmp/leafshade.png'; bpy.ops.render.render(write_still=True)
    return np.asarray(Image.open('/tmp/leafshade.png'))[..., 3] / 255.0


def soft(a, px):
    """A round blur that goes over the edges to the other side."""
    k = np.fft.fftfreq(BIG)[:, None] ** 2 + np.fft.fftfreq(BIG)[None] ** 2
    return np.fft.ifft2(np.fft.fft2(a) * np.exp(-2 * math.pi ** 2 * px * px * k)).real


near, far = cover(*layer(11, 3, 4)), cover(*layer(29, 3, 5))
go = np.clip((1 - soft(near, 9)) * (1 - soft(far, 2.6)), 0, 1)
print('goes by', round(float(go.mean()), 3), 'covers', near.mean().round(3), far.mean().round(3))
go = np.sqrt(go)                                       # (the darks keep their steps in eight bits: the game squares it)
small = go.reshape(PX, 2, PX, 2).mean((1, 3))
os.makedirs(os.path.dirname(OUT), exist_ok=True)
Image.fromarray((small * 255 + 0.5).astype(np.uint8)).convert('RGB').save(OUT, quality=82, method=6)
print(OUT, os.path.getsize(OUT))
