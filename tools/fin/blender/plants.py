"""The plants of Ahvenisto's banks and woods, modelled leaf by leaf in Blender and rendered into the two small pictures
the game draws them with (Martin, 22 Dec 2026: "can blender be als used here to shapre the grass and other shrubbery?").

The game's plants are a few crossed sheets a plant, a leaf's outline cut from a picture: their shape is as good as that
picture. Until now it was painted in code (fernTexture, berryTexture in src/world/rpl/woodfloor.js). Here every blade,
leaf and stalk is a small mesh of its own, lit by an even sky with a little more from above, so leaves shade each other
as they do in a real plant; the light has no side, because a plant stands turned any way in the game.

  ferns.webp   512 wide    two fronds of lady fern seen from above, foot at the bottom, tip at the top
  plants.webp  1024 wide   three rows of cells of 256, each a plant from the side, foot at the bottom (CELLS below)
(each with its smaller copies under it, made here: `save`)

  /tmp/bv/bin/python tools/fin/blender/plants.py [--samples 64] [--out public/data/hml] [--only ferns|plants]

Everything is made here from numbers: no photograph, no scan, no bought model.
"""
import argparse, math, os, random, sys, tempfile
import numpy as np
import bpy
from mathutils import Vector, Matrix
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ap = argparse.ArgumentParser()
ap.add_argument('--samples', type=int, default=64)
ap.add_argument('--out', default='public/data/hml')
ap.add_argument('--only', default='')
A = ap.parse_args(sys.argv[1:] if __name__ == '__main__' else [])      # (tools/prn/blender/greens.py takes its leaves and blades from here)


def lin(c):
    return tuple(((v / 12.92) if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4) for v in c)


def hsl(h, s, l):
    import colorsys
    return colorsys.hls_to_rgb((h % 360) / 360, max(0, min(1, l)), max(0, min(1, s)))


class Plant:
    """Leaves and stalks gathered into one mesh, a colour a corner."""
    def __init__(self, seed):
        self.v, self.f, self.c = [], [], []
        self.r = random.Random(seed)

    def leaf(self, o, d, n, L, W, col, belly=0.4, bend=0.0, teeth=0, tipcol=None):
        """A leaf from o along d, its face to n: widest at `belly` of its length, folded a little along the middle, its
        tip bent towards the ground by `bend`; teeth: a lobed edge (a fern's leaflet)."""
        d = d.normalized(); s = d.cross(n)
        if s.length < 1e-6: s = Vector((1, 0, 0)).cross(d)
        s.normalize(); n = s.cross(d).normalized()
        N = 7 if teeth else 5
        i0 = len(self.v)
        for k in range(N + 1):
            t = k / N
            w = W * 0.5 * (math.sin(math.pi * t ** (math.log(0.5) / math.log(belly))) if 0 < t < 1 else 0.0)
            if teeth and 0 < t < 1: w *= 1.0 if k % 2 else 0.72
            p = o + d * (L * t) - Vector((0, 0, 1)) * (bend * L * t * t)
            self.v += [p + s * w + n * (w * 0.35), p, p - s * w + n * (w * 0.35)]
            cc = col if tipcol is None else tuple(a + (b - a) * t for a, b in zip(col, tipcol))
            self.c += [cc, tuple(x * 0.9 for x in cc), cc]
        for k in range(N):
            a = i0 + k * 3
            self.f += [(a, a + 1, a + 4, a + 3), (a + 1, a + 2, a + 5, a + 4)]

    def stalk(self, pts, r0, r1, col, sides=5):
        i0 = len(self.v); n = len(pts)
        for k, p in enumerate(pts):
            t = k / max(1, n - 1); r = r0 + (r1 - r0) * t
            d = (pts[min(n - 1, k + 1)] - pts[max(0, k - 1)]).normalized()
            a = d.cross(Vector((0.3, 1, 0.2))).normalized(); b = d.cross(a)
            for s in range(sides):
                an = s / sides * 2 * math.pi
                self.v.append(p + a * (math.cos(an) * r) + b * (math.sin(an) * r)); self.c.append(col)
        for k in range(n - 1):
            for s in range(sides):
                s2 = (s + 1) % sides
                self.f.append((i0 + k * sides + s, i0 + k * sides + s2, i0 + (k + 1) * sides + s2, i0 + (k + 1) * sides + s))

    def ball(self, o, r, col, squash=1.0):
        i0 = len(self.v)
        for j in range(4):
            la = -math.pi / 2 + math.pi * (j + 0.5) / 4
            for s in range(6):
                an = s / 6 * 2 * math.pi
                self.v.append(o + Vector((math.cos(la) * math.cos(an) * r, math.cos(la) * math.sin(an) * r, math.sin(la) * r * squash))); self.c.append(col)
        for j in range(3):
            for s in range(6):
                s2 = (s + 1) % 6
                self.f.append((i0 + j * 6 + s, i0 + j * 6 + s2, i0 + (j + 1) * 6 + s2, i0 + (j + 1) * 6 + s))

    def build(self, name):
        me = bpy.data.meshes.new(name)
        me.from_pydata([tuple(p) for p in self.v], [], self.f); me.update()
        at = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
        at.data.foreach_set('color', np.array([(*lin(c), 1.0) for c in self.c], np.float32).ravel())
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        ob = bpy.data.objects.new(name, me); me.materials.append(leafmat())
        bpy.context.collection.objects.link(ob)
        return ob


def leafmat():
    m = bpy.data.materials.get('leaf')
    if m: return m
    m = bpy.data.materials.new('leaf'); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'
    df = nt.nodes.new('ShaderNodeBsdfDiffuse'); tr = nt.nodes.new('ShaderNodeBsdfTranslucent')
    mx = nt.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = 0.35
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    nt.links.new(at.outputs[0], df.inputs[0]); nt.links.new(at.outputs[0], tr.inputs[0])
    nt.links.new(df.outputs[0], mx.inputs[1]); nt.links.new(tr.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs[0])
    return m


def setup():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = A.samples; sc.cycles.seed = 7
    sc.cycles.use_denoising = False
    sc.render.film_transparent = True
    sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'
    w = bpy.data.worlds.new('sky'); sc.world = w; w.use_nodes = True
    # (an even sky, brighter overhead: what is deep in the plant is darker, no side is the lit one)
    nt = w.node_tree; nt.nodes.clear()
    tc = nt.nodes.new('ShaderNodeTexCoord'); sp = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange')
    bg = nt.nodes.new('ShaderNodeBackground'); out = nt.nodes.new('ShaderNodeOutputWorld')
    mr.inputs['From Min'].default_value = -0.2; mr.inputs['From Max'].default_value = 1.0
    mr.inputs['To Min'].default_value = 0.35; mr.inputs['To Max'].default_value = 1.7
    nt.links.new(tc.outputs['Generated'], sp.inputs[0]); nt.links.new(sp.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs[0], bg.inputs['Strength']); nt.links.new(bg.outputs[0], out.inputs[0])
    return sc


def shoot(sc, ob, view, w, h, px, py, path, scale=2):
    """One picture of ob, w x h metres: view 'top' (y up the picture) or 'side' (z up the picture)."""
    cam = bpy.data.objects.get('cam')
    if not cam:
        cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam)
        cam.data.type = 'ORTHO'; sc.camera = cam
    cam.data.sensor_fit = 'HORIZONTAL'; cam.data.ortho_scale = w
    if view == 'top': cam.location = (0, h / 2, 5); cam.rotation_euler = (0, 0, 0)
    else: cam.location = (0, -5, h / 2); cam.rotation_euler = (math.pi / 2, 0, 0)
    # (a cell is square in dots though a plant's box is not: the picture's own dots are taken square and squeezed after)
    sc.render.resolution_x = px * scale; sc.render.resolution_y = round(px * scale * h / w); sc.render.resolution_percentage = 100
    for o in bpy.context.scene.objects:
        if o.type == 'MESH': o.hide_render = o is not ob
    sc.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = Image.open(path).convert('RGBA')
    a = np.asarray(im).astype(np.float32) / 255
    # (averaged down by cover, so an edge keeps its leaf's colour)
    pre = np.dstack([a[..., :3] * a[..., 3:], a[..., 3]])
    chan = [np.asarray(Image.fromarray(pre[..., k]).resize((px, py), Image.BOX if im.width % px == 0 and im.height % py == 0 else Image.LANCZOS)) for k in range(4)]
    al = np.clip(chan[3], 0, 1); rgb = np.dstack(chan[:3]) / np.maximum(al[..., None], 1e-3)
    return np.clip(rgb, 0, 1), al


def bleed(rgb, al, steps=24):
    """The leaves' colour carried out into what is see-through, so no smaller copy of the picture picks up black."""
    from scipy.ndimage import uniform_filter
    w = (al > 0.3).astype(np.float32); c = rgb * w[..., None]
    out = np.where(w[..., None] > 0, rgb, 0); have = w > 0
    for k in range(steps):
        s = 3 + 2 * (k // 4)
        cw = uniform_filter(w, s); cc = np.dstack([uniform_filter(c[..., i], s) for i in range(3)])
        new = (~have) & (cw > 1e-4)
        out[new] = (cc / np.maximum(cw, 1e-4)[..., None])[new]
        have |= new; w = have.astype(np.float32); c = out * w[..., None]
    if (~have).any(): out[~have] = rgb[al > 0.5].mean(0)
    return out


# ---------------------------------------------------------------- the plants

def frond(seed):
    """One frond of lady fern, 1 m long in a box half as wide, seen from above: a bare foot, some 24 pairs of side
    leaves, each with its own rows of toothed leaflets, the longest a third of the way up."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))
    bow = (r.random() - 0.5) * 0.05
    at = lambda t: Vector((bow * math.sin(math.pi * t), 0.01 + 0.965 * t, 0.05 * math.sin(math.pi * t)))
    P.stalk([at(k / 24) for k in range(25)], 0.0065, 0.0012, hsl(66, 0.42, 0.34))
    n = 25
    for k in range(n):
        t = 0.12 + 0.86 * (k / (n - 1)) ** 0.92
        fine = 1 - 0.75 * max(0, (t - 0.86) / 0.12)       # (the frond runs out in a fine tip)
        L = 0.238 * (math.sin(math.pi * min(1, 0.2 + 0.72 * ((t - 0.12) / 0.88) ** 0.8)) ** 0.85) * (1 - 0.55 * max(0, (t - 0.55) / 0.45)) + 0.006
        L *= (0.93 + 0.12 * r.random()) * fine
        for side in (-1, 1):
            o = at(t + 0.006 * side); ang = math.radians(74 - 30 * t + 7 * (r.random() - 0.5))
            d0 = Vector((side * math.sin(ang), math.cos(ang), -0.02))
            tilt = 0.16 * (r.random() - 0.5)
            old = r.random() < 0.05 + 0.1 * (1 - t)          # (a leaf going over in the autumn)
            pts = [o + d0 * (L * s) + Vector((0, 1, 0)) * (0.16 * L * s * s) + up * (-0.10 * L * s * s + tilt * L * s) for s in [j / 8 for j in range(9)]]
            P.stalk(pts, 0.0022, 0.0006, hsl(72, 0.4, 0.36), 4)
            m = max(3, round(L / 0.0135))
            P.leaf(pts[-2], (pts[-1] - pts[-2]), up, 0.016 * fine + 0.004, 0.007, hsl(86, 0.5, 0.42), belly=0.4)
            for j in range(m):
                s = (j + 0.5) / (m + 0.4); p = o + d0 * (L * s) + Vector((0, 1, 0)) * (0.16 * L * s * s) + up * (-0.10 * L * s * s + tilt * L * s)
                dd = (d0 + Vector((0, 0.32 * s, 0))).normalized()
                l = (0.034 * (L / 0.24) ** 0.45) * (1 - 0.72 * s ** 1.4) * (0.9 + 0.2 * r.random())
                for q in (-1, 1):
                    a2 = math.radians(62 - 18 * s); perp = Vector((-dd.y, dd.x, 0)) * q
                    ld = dd * math.cos(a2) + perp * math.sin(a2) + up * (0.12 * (r.random() - 0.5))
                    nn = (up + perp * 0.28 + Vector((r.random() - 0.5, r.random() - 0.5, 0)) * 0.35).normalized()
                    c = hsl(52 + 16 * r.random(), 0.5, 0.42 + 0.08 * r.random()) if old else hsl(80 + 16 * r.random() - 8 * t, 0.36 + 0.14 * r.random(), 0.33 + 0.15 * r.random() + 0.05 * t)
                    P.leaf(p, ld, nn, l, l * 0.52, c, belly=0.38, bend=0.15, teeth=1)
    return P


def bilberry(seed):
    """A metre of bilberry from the side, 36 cm high: thin green angular stems that fork, small oval leaves in two
    rows, denser towards the top, a few gone red."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))

    def shoot_(o, d, L, depth):
        n = max(3, round(L / (0.017 + 0.008 * r.random()))); p = o; pts = [p]; zig = 1; bare = 0.1 + 0.4 * r.random() if depth == 2 else 0.05
        for k in range(n):
            d = (d + Vector((zig * 0.22 + 0.2 * (r.random() - 0.5), 0.3 * (r.random() - 0.5), 0.10))).normalized(); zig = -zig
            p = p + d * (L / n); pts.append(p)
            if depth and 0.25 < k / n < 0.8 and r.random() < 0.42:
                shoot_(p, (d + Vector((r.random() - 0.5, 0.7 * (r.random() - 0.5), 0.1)) * 1.5).normalized(), L * (0.32 + 0.25 * r.random()), depth - 1)
            if k / n > bare:
                red = r.random() < 0.07
                c = hsl(8 + 22 * r.random(), 0.5, 0.36 + 0.1 * r.random()) if red else hsl(80 + 24 * r.random(), 0.46 + 0.18 * r.random(), 0.32 + 0.17 * r.random())
                ld = (d * 0.35 + Vector((zig * 0.9, 0.9 * (r.random() - 0.5), 0.25 * r.random()))).normalized()
                P.leaf(p, ld, (up + Vector((0, -0.5, 0)) + Vector((r.random() - 0.5, r.random() - 0.5, 0)) * 0.6).normalized(), 0.021 + 0.011 * r.random(), 0.013 + 0.006 * r.random(), c, belly=0.45, bend=0.12)
        P.stalk(pts, 0.0026 if depth == 2 else 0.0018, 0.0012, hsl(88, 0.36, 0.33), 4)
    for k in range(120):
        x = -0.46 + 0.92 * r.random(); e = 1 - abs(x) / 0.5
        shoot_(Vector((x, 0.22 * (r.random() - 0.5), 0)), Vector((0.5 * (r.random() - 0.5) + 0.15 * x, 0.3 * (r.random() - 0.5), 1)), (0.13 + 0.16 * r.random()) * (0.62 + 0.38 * min(1, e * 2.2)), 2)
    return P


def bilberry_top(seed):
    """The same from above, a metre across, thinning to the edge."""
    P = Plant(seed); r = P.r
    for k in range(5200):
        rr = 0.485 * math.sqrt(r.random()); a = r.random() * 7
        if rr > 0.33 and r.random() < (rr - 0.33) / 0.17 * 0.92: continue
        p = Vector((math.cos(a) * rr, 0.5 + math.sin(a) * rr, 0.10 * r.random() * (1 - rr * 1.2) + 0.03 * math.sin(p_ := rr * 40)))
        red = r.random() < 0.06; b = r.random() * 7
        c = hsl(8 + 22 * r.random(), 0.5, 0.36 + 0.1 * r.random()) if red else hsl(80 + 24 * r.random(), 0.46 + 0.18 * r.random(), 0.31 + 0.19 * r.random())
        P.leaf(p, Vector((math.cos(b), math.sin(b), 0.3 * (r.random() - 0.4))), Vector((0.6 * (r.random() - 0.5), 0.6 * (r.random() - 0.5), 1)), 0.022 + 0.011 * r.random(), 0.014 + 0.005 * r.random(), c, belly=0.45, bend=0.12)
    return P


def blade(P, o, az, lean, L, W, col, tip, droop):
    """One grass blade: rises from o, leans out to az and bends over by droop."""
    r = P.r; n = 7; i0 = len(P.v); out = Vector((math.cos(az), math.sin(az), 0)); s = Vector((-math.sin(az), math.cos(az), 0))
    # (a blade twists, so from any side some show their face and some their edge)
    tw = r.random() * 3.1; p = o; th = lean
    for k in range(n + 1):
        t = k / n; w = W * 0.5 * (1 - t ** 2.2) * (0.75 + 0.25 * math.sin(math.pi * min(1, t * 1.6)))
        a = tw + 0.9 * t; d = out * math.sin(th) + Vector((0, 0, 1)) * math.cos(th); f = d.cross(s)
        ws = s * math.cos(a) + f * math.sin(a)
        cc = tuple(x + (y - x) * (t ** 1.3) for x, y in zip(col, tip))
        P.v += [p + ws * w, p - ws * w]; P.c += [cc, cc]
        p = p + d * (L / n); th += droop / n * (0.4 + 1.6 * t)
    for k in range(n):
        a = i0 + k * 2; P.f.append((a, a + 1, a + 3, a + 2))
    return p


def edge(r, half):
    """A place across a strip of grass 2 x half wide, thinning out to its ends."""
    while True:
        x = (r.random() * 2 - 1) * half
        if r.random() < 1 - max(0, (abs(x) / half - 0.55) / 0.45) ** 1.6: return x


def sward(seed, dry_share=0.16, heads=16):
    """A strip of unmown bank, 1.3 m long: fescue and bent of every height leaning over one another, last summer's straw
    among the green, a few stalks with narrow heads. Its blades are drawn as wide as a small copy of the picture can still
    hold (a centimetre: real ones of 3 mm were gone ten metres off and left the tuft's foot alone), and strips laid a step
    apart grow into one another."""
    P = Plant(seed); r = P.r
    for k in range(330):
        x = edge(r, 0.6); o = Vector((x, 0.16 * (r.random() - 0.5), -0.01)); dry = r.random() < dry_share; e = 1 - 0.55 * max(0, abs(x) / 0.6 - 0.4) / 0.6
        L = (0.13 + 0.36 * r.random() ** 1.7) * e; az = r.random() * 6.283
        c0 = hsl(42, 0.3, 0.34) if dry else hsl(96 + 12 * r.random(), 0.38, 0.23)
        c1 = hsl(43 + 8 * r.random(), 0.4, 0.6 + 0.08 * r.random()) if dry else hsl(80 + 30 * r.random(), 0.42 + 0.14 * r.random(), 0.36 + 0.14 * r.random())
        blade(P, o, az, 0.04 + 0.4 * r.random(), L, 0.008 + 0.006 * r.random(), c0, c1, 0.3 + 1.5 * r.random())
    for k in range(heads):
        x = edge(r, 0.55); o = Vector((x, 0.1 * (r.random() - 0.5), 0)); az = r.random() * 6.283
        H = 0.32 + 0.15 * r.random(); lean = 0.04 + 0.22 * r.random()
        pts = [o + Vector((math.cos(az) * lean * H * t * t, math.sin(az) * lean * H * t * t, H * t)) for t in [j / 6 for j in range(7)]]; tip = pts[-1]
        P.stalk(pts, 0.0034, 0.0024, hsl(48, 0.34, 0.52), 3)
        for j in range(18):
            q = tip + Vector((0.007 * (r.random() - 0.5), 0.007 * (r.random() - 0.5), 0.012 - 0.0056 * j)); b = r.random() * 6.283
            P.leaf(q, Vector((math.cos(b) * 0.45, math.sin(b) * 0.45, 1)), Vector((math.cos(b), math.sin(b), 0.2)), 0.02, 0.009, hsl(36 + 12 * r.random(), 0.36, 0.55 + 0.14 * r.random()))
    return P


def sward2(seed): return sward(seed, 0.3, 26)


def hairgrass(seed):
    """Wavy and tufted hair-grass gone to seed, a strip of 1.1 m, 80 cm high: a low sward and over it a haze of fine open
    heads, straw with a touch of rose, as on a sunny bank in August."""
    P = Plant(seed); r = P.r
    for k in range(190):
        x = edge(r, 0.5); o = Vector((x, 0.14 * (r.random() - 0.5), -0.01)); dry = r.random() < 0.24
        c0 = hsl(42, 0.3, 0.34) if dry else hsl(98, 0.38, 0.24); c1 = hsl(44, 0.38, 0.6) if dry else hsl(82 + 26 * r.random(), 0.42, 0.37 + 0.1 * r.random())
        blade(P, o, r.random() * 6.283, 0.05 + 0.45 * r.random(), 0.12 + 0.26 * r.random() ** 1.4, 0.0085 + 0.005 * r.random(), c0, c1, 0.4 + 1.4 * r.random())
    for k in range(30):
        x = edge(r, 0.46); a = r.random() * 6.283; o = Vector((x, 0.1 * (r.random() - 0.5), 0)); H = 0.46 + 0.32 * r.random(); lean = 0.03 + 0.2 * r.random()
        pts = [o + Vector((math.cos(a) * math.sin(lean) * H * t * (0.5 + 0.8 * t), math.sin(a) * math.sin(lean) * H * t * (0.5 + 0.8 * t), H * t * (1 - 0.05 * t))) for t in [j / 9 for j in range(10)]]
        P.stalk(pts, 0.0034, 0.0018, hsl(66, 0.34, 0.46), 3)
        rose = r.random() < 0.15
        for j in range(20):
            t = 0.55 + 0.45 * r.random(); i = min(8, int(t * 9)); p = pts[i].lerp(pts[i + 1], t * 9 - i); b = r.random() * 6.283; l = (0.085 * (1 - t) / 0.45 + 0.02) * (0.7 + 0.5 * r.random())
            e = p + Vector((math.cos(b), math.sin(b), 0.8)).normalized() * l
            P.stalk([p, e], 0.0011, 0.0008, hsl(44, 0.34, 0.54), 3)
            for m in range(4):
                g = p.lerp(e, 0.4 + 0.6 * r.random()) + Vector((r.random() - 0.5, r.random() - 0.5, r.random() - 0.5)) * 0.012
                P.leaf(g, Vector((r.random() - 0.5, r.random() - 0.5, 0.7)), Vector((r.random() - 0.5, -1, 0.3)), 0.0135, 0.0075, hsl(352 if rose else 34 + 12 * r.random(), 0.2 if rose else 0.32, 0.62 + 0.12 * r.random()))
    return P


def willowherb(seed):
    """Rosebay willowherb, maitohorsma, 1.1 m: red-brown stems with narrow leaves all round, the last pink flowers at the top
    and the thin red pods under them, some already open with white down."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))
    for k in range(13):
        a = r.random() * 6.283; o = Vector((math.cos(a) * 0.19 * r.random() ** 0.5 * 1.3, math.sin(a) * 0.13, 0)); H = 0.72 + 0.34 * r.random(); lean = 0.12 * r.random(); w = (r.random() - 0.5) * 0.03
        at = lambda t: o + Vector((math.cos(a) * lean * H * t + w * math.sin(4 * t), math.sin(a) * lean * H * t, H * t))
        P.stalk([at(j / 12) for j in range(13)], 0.0036, 0.0018, hsl(16, 0.3, 0.42), 5)
        for j in range(46):
            t = 0.05 + 0.63 * j / 46; b = j * 2.4 + r.random() * 0.5; l = (0.115 - 0.05 * abs(t - 0.35) / 0.35) * (0.8 + 0.35 * r.random())
            turn = r.random() < 0.07 + 0.3 * max(0, 0.3 - t)
            c = hsl(14 + 26 * r.random(), 0.52, 0.42) if turn else hsl(98 + 16 * r.random(), 0.38 + 0.1 * r.random(), 0.32 + 0.12 * r.random())
            P.leaf(at(t), Vector((math.cos(b), math.sin(b), 0.42 - 0.3 * r.random())), up + Vector((0, -0.4, 0)), l, 0.024, c, belly=0.4, bend=0.42)
        for j in range(44):
            t = 0.66 + 0.33 * j / 44; b = j * 2.4; d = Vector((math.cos(b), math.sin(b), 0.7)).normalized(); p = at(t)
            if t < 0.83:
                e = p + d * 0.055; P.stalk([p, e], 0.0017, 0.0012, hsl(350, 0.42, 0.44), 3)
                if r.random() < 0.26:
                    for m in range(7): P.leaf(e, Vector((r.random() - 0.5, r.random() - 0.5, r.random() - 0.1)), Vector((r.random(), -1, 0)), 0.02, 0.002, hsl(40, 0.2, 0.86))
            else:
                e = p + d * (0.03 * (1.0 - t) / 0.17 + 0.008); P.stalk([p, e], 0.001, 0.0008, hsl(345, 0.4, 0.42), 3)
                if t < 0.95 and r.random() < 0.85:
                    f = d; s = f.cross(up).normalized(); u2 = s.cross(f)
                    for m in range(4):
                        an = m * 1.571 + 0.4; dd = s * math.cos(an) + u2 * math.sin(an) + f * 0.35
                        P.leaf(e, dd, f, 0.0155, 0.0135, hsl(316 + 12 * r.random(), 0.5, 0.7 + 0.08 * r.random()), belly=0.62)
                else: P.ball(e, 0.0035, hsl(335, 0.45, 0.42), 1.7)
    return P


def willow(seed):
    """A young grey willow and birch bush, 1.2 m: a dozen stems from the ground that fork, small leaves along the thin
    ones, darker inside, a few yellow."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))

    def branch(o, d, L, rad, depth):
        n = 7; p = o; pts = [p]
        for k in range(n):
            d = (d + Vector((r.random() - 0.5, r.random() - 0.5, 0.15 + 0.2 * (r.random() - 0.5))) * 0.35).normalized(); p = p + d * (L / n); pts.append(p)
            if depth and k >= 1:
                for _ in range(1 if r.random() < 0.8 else 2):
                    b = r.random() * 6.283; branch(p, (d * 0.75 + Vector((math.cos(b), math.sin(b), 0.25)) * 0.8).normalized(), L * (0.36 + 0.2 * r.random()), rad * 0.5, depth - 1)
            if depth < 2:
                for _ in range(3):
                    b = r.random() * 6.283; yel = r.random() < 0.07
                    c = hsl(44 + 12 * r.random(), 0.56, 0.46 + 0.08 * r.random()) if yel else hsl(78 + 18 * r.random(), 0.32 + 0.14 * r.random(), 0.39 + 0.16 * r.random())
                    q = pts[-2].lerp(p, r.random())
                    P.leaf(q, (d * 0.5 + Vector((math.cos(b), math.sin(b), 0.15 * (r.random() - 0.2)))).normalized(), (up + Vector((r.random() - 0.5, r.random() - 0.7, 0))).normalized(), 0.034 + 0.016 * r.random(), 0.017 + 0.007 * r.random(), c, belly=0.48, bend=0.25)
        P.stalk(pts, rad, rad * 0.45, hsl(24, 0.16, 0.36), 4)
    for k in range(13):
        a = r.random() * 6.283; sp = 0.75 * r.random()
        branch(Vector((math.cos(a) * 0.07, math.sin(a) * 0.07, 0)), Vector((math.cos(a) * sp, math.sin(a) * sp, 1)).normalized(), 0.62 + 0.3 * r.random(), 0.007, 2)
    return P


def moor(seed):
    """Heather and lingonberry on a dry pine floor, 70 cm across, 30 high: stiff brown stems, scale leaves, lilac bells in
    spikes, a few red berries low down."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))
    for k in range(150):
        a = r.random() * 6.283; rr = 0.27 * math.sqrt(r.random()); o = Vector((math.cos(a) * rr, math.sin(a) * rr * 0.8, 0)); H = (0.15 + 0.13 * r.random()) * (1 - 0.6 * (rr / 0.3) ** 2)
        d = Vector((math.cos(a) * rr * 1.7 + 0.3 * (r.random() - 0.5), math.sin(a) * rr * 1.7 + 0.3 * (r.random() - 0.5), 1)).normalized()
        pts = [o + d * (H * t) + Vector((0.012 * math.sin(6 * t + k), 0, 0)) for t in [j / 6 for j in range(7)]]
        P.stalk(pts, 0.0014, 0.0008, hsl(22, 0.25, 0.28), 3)
        bloom = r.random() < 0.72
        for j in range(34):
            t = 0.18 + 0.82 * j / 34; i = min(5, int(t * 6)); p = pts[i].lerp(pts[i + 1], t * 6 - i); b = r.random() * 6.283
            dd = Vector((math.cos(b), math.sin(b), 0.7))
            if bloom and t > 0.45: P.leaf(p, dd, Vector((math.cos(b), math.sin(b) - 0.6, 0.4)), 0.0095, 0.0068, hsl(312 + 16 * r.random(), 0.3 + 0.12 * r.random(), 0.58 + 0.12 * r.random()), belly=0.5)
            else: P.leaf(p, dd, up, 0.0105, 0.0042, hsl(84 + 18 * r.random(), 0.32, 0.34 + 0.12 * r.random()))
    for k in range(320):
        a = r.random() * 6.283; rr = 0.3 * math.sqrt(r.random()); p = Vector((math.cos(a) * rr, math.sin(a) * rr * 0.8, 0.015 + 0.075 * r.random())); b = r.random() * 6.283
        P.leaf(p, Vector((math.cos(b), math.sin(b), 0.3)), up, 0.017, 0.0095, hsl(100 + 12 * r.random(), 0.42, 0.23 + 0.12 * r.random()), belly=0.5)
        if k % 14 == 0: P.ball(p + Vector((0, -0.02, 0.01)), 0.0048, hsl(356, 0.6, 0.42))
    return P


def tansy(seed):
    """Tansy and St John's wort by a rail's foot, 0.8 m: stiff stems, feathered dark leaves, flat heads of yellow buttons."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))
    for k in range(15):
        a = r.random() * 6.283; rr = 0.34 * math.sqrt(r.random()); o = Vector((math.cos(a) * rr, math.sin(a) * rr * 0.5, 0)); H = (0.5 + 0.28 * r.random()) * (1 - 0.35 * rr / 0.34); lean = 0.25 * r.random()
        at = lambda t: o + Vector((math.cos(a) * lean * H * t * t, math.sin(a) * lean * H * t * t, H * t))
        P.stalk([at(j / 8) for j in range(9)], 0.0042, 0.0026, hsl(62, 0.22, 0.36), 4)
        for j in range(17):
            t = 0.05 + 0.75 * j / 17; b = j * 2.4 + r.random(); d = Vector((math.cos(b), math.sin(b), 0.45)); L = 0.13 * (1 - 0.55 * t) * (0.8 + 0.4 * r.random())
            P.leaf(at(t), d, up, L, L * 0.42, hsl(94 + 12 * r.random(), 0.32, 0.3 + 0.12 * r.random()), belly=0.45, bend=0.35, teeth=1)
        for j in range(3 + int(3 * r.random())):
            b = r.random() * 6.283; l = 0.03 + 0.05 * r.random(); e = at(1) + Vector((math.cos(b) * l, math.sin(b) * l, 0.02 + 0.02 * r.random())); P.stalk([at(0.86), e], 0.002, 0.0015, hsl(66, 0.25, 0.4), 3)
            for m in range(8):
                c = r.random() * 6.283; q = 0.028 * math.sqrt(r.random())
                P.ball(e + Vector((math.cos(c) * q, math.sin(c) * q, 0.004 * r.random())), 0.0085, hsl(47 + 6 * r.random(), 0.6, 0.55 + 0.08 * r.random()), 0.6)
    return P


def umbels(seed):
    """Cow parsley and angelica, 1.1 m: most still green in the stem with white wheels and cut leaves, the rest gone to seed,
    rust and straw."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))

    def wheel(p, d, R, white):
        n = 15; f = d.normalized(); s = f.cross(Vector((0.2, 1, 0.1))).normalized(); u = s.cross(f)
        for k in range(n):
            a = k / n * 6.283 + r.random() * 0.3; q = R * (0.45 + 0.55 * r.random()); e = p + s * (math.cos(a) * q) + u * (math.sin(a) * q) + f * (0.42 * R * (1.15 - 0.4 * q / R))
            P.stalk([p, e], 0.0016, 0.0013, hsl(88, 0.28, 0.42) if white else hsl(28, 0.3, 0.42), 3)
            for m in range(8):
                g = e + Vector((r.random() - 0.5, r.random() - 0.5, 0.25 * r.random())) * 0.034
                P.leaf(g, Vector((r.random() - 0.5, r.random() - 0.5, 0.3)), Vector((r.random() - 0.5, -1, 0.7)), 0.014, 0.0105, hsl(70, 0.12, 0.84) if white else hsl(28 + 10 * r.random(), 0.24, 0.42 + 0.14 * r.random()))
    for k in range(8):
        a = r.random() * 6.283; rr = 0.3 * math.sqrt(r.random()); o = Vector((math.cos(a) * rr, math.sin(a) * rr * 0.4, 0)); H = 0.62 + 0.4 * r.random(); lean = 0.18 * r.random(); white = r.random() < 0.62
        at = lambda t: o + Vector((math.cos(a) * lean * H * t, math.sin(a) * lean * H * t, H * t)); c = hsl(92 + 10 * r.random(), 0.3, 0.36) if white else hsl(28 + 14 * r.random(), 0.24, 0.42)
        P.stalk([at(j / 8) for j in range(9)], 0.0058, 0.003, c, 5); wheel(at(1), Vector((math.cos(a) * 0.2, math.sin(a) * 0.2, 1)), 0.085 + 0.03 * r.random(), white)
        for j in range(3):
            t = 0.5 + 0.15 * j; b = a + 2.1 * j + r.random(); e = at(t) + Vector((math.cos(b) * 0.12, math.sin(b) * 0.05, 0.2 + 0.06 * r.random())); P.stalk([at(t), at(t).lerp(e, 0.5) + Vector((math.cos(b) * 0.03, 0, -0.02)), e], 0.003, 0.002, c, 3)
            wheel(e, Vector((math.cos(b) * 0.4, math.sin(b) * 0.4, 1)), 0.05 + 0.02 * r.random(), white)
        # (the leaves: a stalk out from the stem's lower half with toothed leaflets along both sides)
        for j in range(5 if white else 2):
            t = 0.1 + 0.11 * j + 0.04 * r.random(); b = a + 2.4 * j + r.random(); d = Vector((math.cos(b), 0.5 * math.sin(b), 0.5)).normalized(); l = 0.2 * (1 - 0.5 * t) * (0.8 + 0.4 * r.random())
            P.stalk([at(t), at(t) + d * l], 0.0028, 0.0014, hsl(96, 0.3, 0.36), 3); s = d.cross(up).normalized()
            for m in range(9):
                q = (m // 2 + 1.5) / 6; g = 0 if m == 8 else (1 if m % 2 else -1)
                P.leaf(at(t) + d * (l * min(1, q)), d * 0.6 + s * g + Vector((0, 0, 0.1)), up + Vector((0, -0.5, 0)), 0.1 * (1.25 - 0.6 * q), 0.045 * (1.25 - 0.6 * q), hsl(94 + 16 * r.random(), 0.4, 0.31 + 0.12 * r.random()), belly=0.4, bend=0.35, teeth=1)
    for k in range(60):
        x = edge(r, 0.36); blade(P, Vector((x, 0.1 * (r.random() - 0.5), -0.01)), r.random() * 6.283, 0.05 + 0.4 * r.random(), 0.12 + 0.26 * r.random(), 0.01, hsl(94, 0.36, 0.28), hsl(80 + 26 * r.random(), 0.42, 0.39 + 0.1 * r.random()), 0.4 + 1.2 * r.random())
    return P


def reeds(seed):
    """Common reed at the pond and in the wet ditches, 1.8 m: canes with long leaves all blown one way, brown-violet plumes.
    Green, a cane in ten gone to straw (Martin, 23 Dec 2026: "bring back more the green in it": two in five were, and the
    evening's light took the rest there too); where a stretch is to stand golden the game tints it."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))
    for k in range(40):
        x = edge(r, 0.52); o = Vector((x, 0.2 * (r.random() - 0.5), 0)); H = (1.0 + 0.68 * r.random()) * (1 - 0.3 * abs(x) / 0.52); lean = 0.05 + 0.1 * r.random(); dry = r.random() < 0.1
        at = lambda t: o + Vector((lean * H * t * t, 0.03 * t, H * t)); c = hsl(48, 0.3, 0.52) if dry else hsl(86, 0.3, 0.39)
        P.stalk([at(j / 8) for j in range(9)], 0.0052, 0.0034, c, 4)
        for j in range(9):
            t = 0.16 + 0.68 * j / 9; b = (0.3 if r.random() < 0.72 else 2.8) + (r.random() - 0.5); L = 0.3 + 0.14 * r.random()
            P.leaf(at(t), Vector((math.cos(b), math.sin(b) * 0.7, 0.9)), Vector((0.2, -1, 0.3)), L, 0.02, hsl(46 + 8 * r.random(), 0.34, 0.5) if dry or r.random() < 0.05 else hsl(86 + 20 * r.random(), 0.34, 0.33 + 0.13 * r.random()), belly=0.3, bend=0.75)
        if r.random() < 0.72:
            for j in range(60):
                t = r.random(); q = at(1) + Vector((0.06 * t * t + 0.02 * (r.random() - 0.5), 0.02 * (r.random() - 0.5), 0.2 * t - 0.03)); b = r.random() * 6.283
                P.leaf(q, Vector((0.7 + 0.4 * math.cos(b), 0.4 * math.sin(b), 0.8)), Vector((0, -1, 0.2)), 0.05 * (1.1 - t), 0.0095, hsl(350 + 24 * r.random(), 0.18, 0.4 + 0.14 * r.random()), bend=0.5)
    return P


def birchling(seed):
    """A birch sapling, 2.2 m: two or three thin pale stems, hanging twigs, small leaves turning gold from the top."""
    P = Plant(seed); r = P.r; up = Vector((0, 0, 1))
    for k in range(3):
        a = k * 2.1 + r.random(); o = Vector((math.cos(a) * 0.05, math.sin(a) * 0.05, 0)); H = [2.05, 1.6, 1.25][k]; sp = [0.05, 0.2, 0.28][k]; w = r.random() * 6
        at = lambda t: o + Vector((math.cos(a) * sp * H * t + 0.03 * math.sin(5 * t + w), math.sin(a) * sp * H * t, H * t))
        P.stalk([at(j / 12) for j in range(13)], 0.013, 0.003, hsl(26, 0.1, 0.62), 5)
        for j in range(24):
            t = 0.2 + 0.79 * j / 24; b = j * 2.4 + r.random() * 0.8; L = (0.5 * (1 - t) + 0.16) * (0.7 + 0.5 * r.random()); d = Vector((math.cos(b), math.sin(b), 0.75)); p = at(t)
            pts = [p + d.normalized() * (L * q) - up * (0.42 * L * q * q) for q in [m / 6 for m in range(7)]]
            P.stalk(pts, 0.0034, 0.0014, hsl(14, 0.22, 0.32), 3)
            for m in range(int(16 + 50 * L)):
                i = min(5, int(r.random() * 6)); q = pts[i].lerp(pts[i + 1], r.random()); g = r.random() * 6.283; gold = r.random() < 0.05 + 0.4 * t * t
                c = hsl(42 + 9 * r.random(), 0.62, 0.48 + 0.08 * r.random()) if gold else hsl(84 + 20 * r.random(), 0.42, 0.35 + 0.13 * r.random())
                P.leaf(q, Vector((math.cos(g), math.sin(g), -0.5)), Vector((r.random() - 0.5, -1, 0.5)), 0.042 + 0.014 * r.random(), 0.031, c, belly=0.36, bend=0.2)
    return P


# name, builder, seed, view, the box in metres (w, h), how much its cover is thickened, its mean brightness
CELLS = [
    ('bilberry', bilberry, 3, 'side', 1.0, 0.36, 1.2, 0.2), ('bilberry from above', bilberry_top, 4, 'top', 1.0, 1.0, 1.0, 0.24),
    ('heather', moor, 9, 'side', 0.7, 0.34, 1.3, 0.2), ('willow bush', willow, 12, 'side', 1.5, 1.3, 1.3, 0.2),
    ('sward', sward, 5, 'side', 1.3, 0.56, 1.35, 0.2), ('sward gone to seed', sward2, 26, 'side', 1.3, 0.56, 1.35, 0.2),
    ('hair-grass', hairgrass, 7, 'side', 1.14, 0.84, 1.5, 0.2), ('willowherb', willowherb, 8, 'side', 0.72, 1.12, 1.4, 0.2),
    ('tansy', tansy, 31, 'side', 0.9, 0.86, 1.3, 0.2), ('umbels', umbels, 14, 'side', 0.98, 1.16, 1.4, 0.2),
    ('reeds', reeds, 15, 'side', 1.24, 1.86, 1.4, 0.2), ('birch sapling', birchling, 16, 'side', 1.5, 2.2, 1.3, 0.2),
]


def level_out(rgb, al, target):
    """The plant's colours brought to one mean brightness (linear, Rec. 709), so the game can set each beside its ground."""
    L = lambda c: np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    S = lambda c: np.where(c <= 0.0031308, c * 12.92, 1.055 * np.maximum(c, 1e-9) ** (1 / 2.4) - 0.055)
    lin_ = L(rgb); w = al > 0.5
    k = target / max(1e-4, float((lin_[w] @ np.array([0.2126, 0.7152, 0.0722])).mean()))
    return np.clip(S(lin_ * k), 0, 1)


def footless(rgb, al, seed):
    """A grass's foot: its rows brought most of the way to one brightness (the dark foot of a tuft stood on the pale ground as a
    drawn line, a wedge where a sheet was seen along itself), and its lowest eighth frayed, each blade starting where it likes."""
    h, w = al.shape; L = rgb @ np.array([0.2126, 0.7152, 0.0722]); row = (L * al).sum(1) / np.maximum(al.sum(1), 1e-3)
    ok = al.sum(1) > 2; mean = (L * al).sum() / al.sum(); row = gaussian_filter1d(np.where(ok, row, mean), 6)
    rgb = np.clip(rgb * (1 + 0.8 * (mean / np.maximum(row, 0.05) - 1))[:, None, None], 0, 1)
    r = np.random.default_rng(seed); cut = gaussian_filter1d(r.random(w), 0.8) * 0.6 + gaussian_filter1d(r.random(w), 7) * 1.4 - 0.5
    up = (h - 1 - np.arange(h))[:, None] / h
    return rgb, np.where(up < 0.15 * np.clip(cut, 0, 1)[None], 0, al)


def smaller(rgb, al):
    h, w = al.shape; a = al.reshape(h // 2, 2, w // 2, 2)
    c = (rgb * (al + 0.02)[..., None]).reshape(h // 2, 2, w // 2, 2, 3).sum((1, 3)) / (al + 0.02).reshape(h // 2, 2, w // 2, 2).sum((1, 3))[..., None]
    return c, a.mean((1, 3))


def save(rgb, al, path, cw, ch, levels=7):
    """The picture and its smaller copies one under the other (each half the last). The game cuts a leaf out at half cover,
    and a plain smaller copy of thin blades never reaches it: a tuft lost its blades a few metres off and stood as a dark
    bowl. So each copy's cover is stretched, cell by cell (cw x ch dots), until as much of the cell is leaf as in the first.
    After it: python3 tools/bake/leaf-small.py, the phone's file of the same (all but ferns.webp)."""
    H, W = al.shape; rgb = bleed(rgb, al).astype(np.float32); al = al.astype(np.float32)
    want = {(y, x): (al[y * ch:(y + 1) * ch, x * cw:(x + 1) * cw] >= 0.5).mean() for y in range(H // ch) for x in range(W // cw)}
    out = np.zeros((2 * H, W, 4), np.float32); y0 = 0; c, a = rgb, al
    for k in range(levels):
        show = a.copy(); hh, ww = ch >> k, cw >> k
        if k:
            for (y, x), f in want.items():
                cell = show[y * hh:(y + 1) * hh, x * ww:(x + 1) * ww]; t = np.quantile(cell, max(0.0, 1 - f))
                cell *= min(6.0, 0.5 / max(t, 1e-3))
        out[y0:y0 + a.shape[0], :a.shape[1]] = np.dstack([c, np.clip(show, 0, 1)]); y0 += a.shape[0]
        c, a = smaller(c, a)
    im = Image.fromarray((np.clip(out, 0, 1) * 255 + 0.5).astype(np.uint8), 'RGBA')
    im.save(path, quality=88, alpha_quality=92, method=6, exact=True)
    print(f'{path}: {im.width} x {im.height}, {os.path.getsize(path) / 1024:.0f} KB, cover {(al > 0.5).mean():.2f}')


def main():
    sc = setup(); tmp = os.path.join(tempfile.mkdtemp(), 'shot.png')
    if A.only != 'plants':
        rgb = np.zeros((512, 512, 3)); al = np.zeros((512, 512))
        for f in range(2):
            P = frond(7 + 11 * f); ob = P.build(f'frond{f}'); print('frond', f, len(P.f), 'faces')
            c, a = shoot(sc, ob, 'top', 0.5, 1.0, 256, 512, tmp)
            rgb[:, f * 256:f * 256 + 256] = level_out(c, a, 0.25); al[:, f * 256:f * 256 + 256] = a
        save(rgb, al, os.path.join(A.out, 'ferns.webp'), 256, 512)
    if A.only != 'ferns':
        rgb = np.zeros((768, 1024, 3)); al = np.zeros((768, 1024))
        for i, (name, fn, seed, view, w, h, thick, bright) in enumerate(CELLS):
            P = fn(seed); ob = P.build(name); print(name, len(P.f), 'faces')
            c, a = shoot(sc, ob, view, w, h, 256, 256, tmp)
            # (nothing may touch the sides or the top of its cell: it would show in the next one)
            a[:2] = 0; a[:, :2] = 0; a[:, -2:] = 0
            a = np.clip(a * thick, 0, 1)       # (thin blades: more than their cover, or the cut-out loses them)
            if i in (4, 5, 6): c, a = footless(c, a, seed)
            y, x = (i // 4) * 256, (i % 4) * 256
            rgb[y:y + 256, x:x + 256] = level_out(c, a, bright); al[y:y + 256, x:x + 256] = a
        save(rgb, al, os.path.join(A.out, 'plants.webp'), 256, 256)


if __name__ == '__main__': main()
