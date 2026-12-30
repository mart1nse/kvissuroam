"""The clouds of stars over Riga's STAR SILK (src/sky/starclouds.js), made in Blender (headless `bpy`, Cycles):

    python3 tools/sky/stars.py [--draft] [--seed 5]        (bpy, numpy, scipy, pillow; some 2 minutes)

Martin, 30 Dec 2026: "enhance the stars a bit ... some brighter around them when they gather more to one place and perhaps even more stars ...
use blender for stars". Two pictures, each two greys:

    D   the dome over one's head, laid flat so that a circle stays a circle (stereographic: the horizon is the circle of nine tenths of it): how
        brightly the gas between the stars glows there, dark dust before it; and which way that place breathes (an even field, 0 to 1), so that a whole
        formation comes up and goes down together
    T   a tile that goes on over its edges: fine bright threads, which draw the gas and the Milky Way finer than their own pictures are, and next to it
        fine torn wisps, by which the edges of the clouds are frayed

The stars themselves were in both for a morning, and soft: a picture's star is several of the screen's dots wide (Martin, the same day: "make all it (so
basically hole sky) sharper, with better reso"). They are worked out in the pixel since, as many as this gas is bright.

Out: public/data/sky/stars.bin and stars-s.bin for phones.
"""
import argparse, math, os, tempfile
import numpy as np
from scipy.ndimage import gaussian_filter, map_coordinates
from pack import write
from volume import fbm
from numba import njit, prange

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
RIM = 0.9          # (where the horizon stands, of half the picture)


@njit(parallel=True, cache=True)
def field(n, f, seed, o):
    v = np.zeros((n // 2, n, n), np.float32)
    for k in prange(n // 2):
        for j in range(n):
            for i in range(n): v[k, j, i] = fbm(i / n * f, j / n * f, k / n * f, seed, o)
    return v


def scene(W, H, samples):
    import bpy
    bpy.utils.expose_bundled_modules(); bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; r = sc.render
    r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.film_transparent = False; r.threads_mode = 'AUTO'
    c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = False; c.use_denoising = False; c.volume_max_steps = 512; c.max_bounces = 0; c.pixel_filter_type = 'BLACKMAN_HARRIS'; c.filter_width = 1.5
    sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGB'; r.image_settings.color_depth = '32'
    w = bpy.data.worlds.new('night'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    return bpy, sc


def shot(bpy, sc, W, H):
    sc.render.filepath = os.path.join(tempfile.mkdtemp(), 'r.exr'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(sc.render.filepath); px = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(px); return px.reshape(H, W, 4)[::-1, :, 0].copy()


def dome(S, rng, seed, draft):
    n = 160 if draft else 256
    # where the clouds of stars stand: (degrees round, degrees up, how far away, half its length and width in degrees, how it leans, how bright). None straight over
    # one's head alone: from a car one looks some 5 to 45 degrees up
    clouds = [(8, 30, 0.70, 21, 9, 35, 1.0), (52, 22, 0.75, 17, 9, -30, 0.95), (88, 38, 0.72, 24, 9, 50, 0.9), (131, 20, 0.70, 19, 8, 20, 1.0), (170, 34, 0.75, 22, 10, -40, 0.95),
              (212, 22, 0.72, 18, 9, 30, 1.0), (247, 40, 0.70, 22, 9, -55, 0.85), (285, 21, 0.75, 19, 9, -20, 1.0), (322, 34, 0.72, 20, 9, 45, 0.95), (40, 66, 0.72, 20, 11, 10, 0.7), (200, 68, 0.72, 20, 10, 70, 0.7)]
    ax = (np.arange(n) + 0.5) / n * 2 - 1; az = (np.arange(n // 2) + 0.5) / n * 2; Z, Y, X = np.meshgrid(az, ax, ax, indexing='ij'); P = np.stack([X, Y, Z], -1).astype(np.float32)
    broad, mid, fine = field(n, 5.0, seed, 6), field(n, 11.0, seed + 9, 6), field(n, 9.0, seed + 21, 7)
    ridge = 1 - np.abs(2 * field(n, 6.0, seed + 33, 7) - 1)
    thread = 1 - np.abs(2 * field(n, 13.0, seed + 47, 6) - 1)
    P = P + 0.22 * (np.stack([broad, mid, fine], -1) - 0.5)
    gas = np.zeros(X.shape, np.float32)
    for a, e, far, long, wide, lean, k in clouds:
        a, e, lean = map(math.radians, (a, e, lean)); d = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); r = np.array([-math.sin(a), math.cos(a), 0]); u = np.cross(d, r)
        l, w = r * math.cos(lean) + u * math.sin(lean), -r * math.sin(lean) + u * math.cos(lean); L, B = far * math.radians(long), far * math.radians(wide)
        q = P - (d * far).astype(np.float32); x, y, z = (q @ l.astype(np.float32)) / L, (q @ w.astype(np.float32)) / B, (q @ d.astype(np.float32)) / 0.12
        # (a bent cloud with heads in it, brightest off its middle)
        y = y + 0.55 * np.sin(2.3 * x + a) * 0.6
        body = np.exp(-(x * x + y * y + z * z) * 1.15) + 0.9 * np.exp(-(((x - 0.35) / 0.30) ** 2 + ((y - 0.1) / 0.42) ** 2 + z * z)) + 0.7 * np.exp(-(((x + 0.42) / 0.22) ** 2 + ((y + 0.15) / 0.36) ** 2 + z * z))
        gas += k * body * np.clip(0.15 + 3.0 * (broad - 0.36), 0, 2) * np.clip(0.30 + 3.4 * (mid - 0.38), 0.02, 2.2)
    # (gas lies in threads and knots, and dark dust in long lanes before it)
    gas = gas * (0.30 + 1.9 * np.clip(thread - 0.60, 0, 1) * 2.5) * np.clip(0.45 + 3.0 * (fine - 0.42), 0.1, 1.8)
    dust = np.clip(ridge - 0.74, 0, 1) * 6 * np.clip(3 * (mid - 0.36), 0, 1.5) * np.clip(gas * 3.0, 0, 1)
    bpy, sc = scene(S, S, 12 if draft else 40); import openvdb as vdb; tmp = tempfile.mkdtemp()
    grids = []
    for name, v in (('glow', gas), ('dust', dust)):
        g = vdb.FloatGrid(); g.name = name; g.gridClass = vdb.GridClass.FOG_VOLUME; g.copyFromArray(np.ascontiguousarray(v.transpose(2, 1, 0)).astype(np.float32), tolerance=2e-3)
        s = 2 / n; g.transform = vdb.createLinearTransform([[s, 0, 0, 0], [0, s, 0, 0], [0, 0, s, 0], [-1, -1, 0, 1]]); grids.append(g)
    vdb.write(tmp + '/c.vdb', grids=grids); bpy.ops.object.volume_import(filepath=tmp + '/c.vdb', location=(0, 0, 0)); vol = bpy.context.object; vol.location = (0, 0, 0); vol.data.render.step_size = 0; vol.data.grids.load()
    m = bpy.data.materials.new('gas'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); new = t.nodes.new
    e, ab, add = new('ShaderNodeEmission'), new('ShaderNodeVolumeAbsorption'), new('ShaderNodeAddShader'); ab.inputs['Color'].default_value = (0, 0, 0, 1)
    for name, k, to in (('glow', 5.0, e.inputs['Strength']), ('dust', 26.0, ab.inputs['Density'])):
        q, x = new('ShaderNodeAttribute'), new('ShaderNodeMath'); q.attribute_name = name; x.operation = 'MULTIPLY'; x.inputs[1].default_value = k; t.links.new(q.outputs['Fac'], x.inputs[0]); t.links.new(x.outputs[0], to)
    t.links.new(e.outputs[0], add.inputs[0]); t.links.new(ab.outputs[0], add.inputs[1]); t.links.new(add.outputs[0], new('ShaderNodeOutputMaterial').inputs['Volume']); vol.data.materials.clear(); vol.data.materials.append(m)
    cam = bpy.data.cameras.new('eye'); cam.type = 'PANO'; cam.panorama_type = 'FISHEYE_EQUIDISTANT'; cam.fisheye_fov = math.pi * 1.1; cam.clip_start = 0.001; eye = bpy.data.objects.new('eye', cam); eye.rotation_euler = (math.pi, 0, 0); sc.collection.objects.link(eye); sc.camera = eye
    im = shot(bpy, sc, S, S)
    # laid flat anew: game x is the picture's right, game z its down
    yy, xx = np.mgrid[0:S, 0:S]; x, y = (xx + 0.5) / S * 2 - 1, (yy + 0.5) / S * 2 - 1; q = np.hypot(x, y) / RIM; th = 2 * np.arctan(q); k = th / (math.pi * 0.55) / (np.hypot(x, y) + 1e-9)
    flat = map_coordinates(im, ((y * k + 1) * S / 2 - 0.5, (x * k + 1) * S / 2 - 0.5), order=1); flat *= np.clip((1.10 - q) / 0.10, 0, 1)
    flat = np.where(np.isfinite(flat), flat, 0); soft = gaussian_filter(flat, S / 190); out = 1 - np.exp(-(0.62 * flat + 0.55 * soft) * 1.35 / np.percentile(soft, 97))
    ph = gaussian_filter(rng.normal(size=(S, S)), S / 22, mode='wrap'); ph = (ph - ph.min()) / np.ptp(ph)
    return out.astype(np.float32), ph.astype(np.float32)


def tile(S, rng):
    blur = lambda v, s: gaussian_filter(v, s, mode='wrap')
    # the wisps: torn threads, drawn out by a field of their own; whole round the tile's edges
    f = np.fft.fftfreq(S) * S; k = np.hypot(*np.meshgrid(f, f)); k[0, 0] = 1
    def noise(p, lo): v = np.fft.ifft2(np.fft.fft2(rng.normal(size=(S, S))) * k ** -p * (k > lo)).real; return v / v.std()
    yy, xx = np.mgrid[0:S, 0:S]; a, b = noise(2.6, 1), noise(2.6, 1); v = map_coordinates(noise(1.75, 2), (yy + 26 * a * S / 1024, xx + 26 * b * S / 1024), order=1, mode='grid-wrap'); r = 1 - np.abs(map_coordinates(noise(1.9, 2), (yy + 30 * b * S / 1024, xx - 30 * a * S / 1024), order=1, mode='grid-wrap'))
    w = 0.6 * v + 0.6 * r; w = np.argsort(np.argsort(w.ravel())).reshape(S, S) / S ** 2
    # the threads: fine bright lines where a field is just half, three sizes of them, each bent by the one before; what gives the gas and the Milky Way their fine drawing
    at, t = (yy + 34 * a * S / 1024, xx + 34 * b * S / 1024), np.zeros((S, S))
    for lo, much, p in ((3, 0.50, 2.1), (9, 0.32, 1.8), (26, 0.18, 1.6)): v = map_coordinates(noise(p, lo), at, order=1, mode='grid-wrap'); t += much * np.exp(-np.abs(v) * 1.9); at = (at[0] + 0.6 * lo ** 0.5 * v * S / 1024, at[1] - 0.6 * lo ** 0.5 * v * S / 1024)
    t = np.argsort(np.argsort(t.ravel())).reshape(S, S) / S ** 2
    return t.astype(np.float32), w.astype(np.float32)


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--draft', action='store_true'); ap.add_argument('--seed', type=int, default=5); ap.add_argument('--sheet', default=''); a = ap.parse_args()
    rng = np.random.default_rng(a.seed); g, ph = dome(1024, rng, a.seed, a.draft); s, w = tile(1024, rng)
    write(os.path.join(ROOT, 'public/data/sky/stars'), {'glow': g ** 0.5, 'way': ph, 'thread': s, 'wisp': w}, [('D', 'glow', 'way'), ('T', 'thread', 'wisp')], {'rim': RIM})
    if a.sheet:
        from PIL import Image
        Image.fromarray((np.clip(np.vstack([np.hstack([g, ph]), np.hstack([s, w])]), 0, 1) ** 0.5 * 255).astype(np.uint8)).save(a.sheet)
