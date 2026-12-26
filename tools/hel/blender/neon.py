"""The neon and the old painted shop signs of Helsinki and Hämeenlinna, lit, made in Blender (26 Dec 2026, Martin, of the northern lights
look of both: "shop signs and neon", "use blender").

    <venv python with bpy 5.3.1, numpy, pillow> tools/hel/blender/neon.py [workdir] [lang=et] [only=blade0,board3,...]      # some 5 minutes

One picture for both cities, public/data/hel/neon.webp (1024 x 1024; neon-s.webp half of it for phones), read by src/world/alive.js; `lang=et` the same signs with Estonian words for the
four cities there, public/data/ee/neon.webp:
    y 0..512     eight upright signs, 128 x 512 (0.62 x 2.48 m)
    y 512..640   eight signs that hang from an arm, 128 x 128 (0.8 m)
    y 640..832   eight words in tubes on a wall, 256 x 96 (2.4 x 0.9 m)
    y 832..1024  eight painted boards under their own two lamps, 256 x 96
What each shows is what every such street had, never a firm's name. The light is the signs' own: tubes on dark enamel, so the metal, its
rivets and its rust show only as far as the tubes reach.
"""
import math, os, sys
import bpy, numpy as np
from mathutils import Vector
from PIL import Image

ET = 'lang=et' in sys.argv
WORK = next((a for a in sys.argv[1:] if '=' not in a), '/tmp/neon-et' if ET else '/tmp/neon')
ONLY = next((a[5:].split(',') for a in sys.argv[1:] if a.startswith('only=')), None)
OUT = os.path.join(os.path.dirname(__file__), '../../../public/data', 'ee' if ET else 'hel')
F = '/usr/share/fonts/'
SANS, SERIF, ITAL, ROUND, HAND = (F + p for p in ('opentype/inter/InterDisplay-Bold.otf', 'truetype/crosextra/Caladea-Bold.ttf', 'truetype/crosextra/Caladea-BoldItalic.ttf', 'opentype/inter/InterDisplay-Medium.otf', 'truetype/crosextra/Caladea-BoldItalic.ttf'))
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)

# the tubes' colours (as light): neon's red, argon's blue, and the phosphors
RED, BLUE, ICE, PINK, GREEN, AMBER, WHITE, TURQ = (1.0, .1, .045), (.1, .22, 1.0), (.35, .75, 1.0), (1.0, .2, .42), (.12, 1.0, .35), (1.0, .5, .1), (1.0, .82, .58), (.1, .95, .8)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    S = bpy.context.scene
    S.render.engine = 'CYCLES'; S.cycles.device = 'CPU'; S.cycles.samples = 56; S.cycles.use_denoising = True; S.cycles.max_bounces = 4
    S.view_settings.view_transform = 'Raw'; S.render.image_settings.file_format = 'OPEN_EXR'; S.render.image_settings.color_mode = 'RGBA'
    S.render.film_transparent = True
    w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True
    w.node_tree.nodes['Background'].inputs[0].default_value = (.055, .085, .15, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55
    return S


def paint(col, rough=.45, metal=0.0, wear=.5, seed=0.0):
    m = bpy.data.materials.new('p'); m.use_nodes = True; T = m.node_tree; B = T.nodes['Principled BSDF']
    B.inputs['Roughness'].default_value = rough; B.inputs['Metallic'].default_value = metal
    co = T.nodes.new('ShaderNodeTexCoord'); mp = T.nodes.new('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed, seed * 1.7, 0); mp.inputs['Scale'].default_value = (1, 1, .35)
    T.links.new(co.outputs['Object'], mp.inputs[0])
    n = T.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 7; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .68; T.links.new(mp.outputs[0], n.inputs['Vector'])
    r = T.nodes.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .56 - wear * .1; r.color_ramp.elements[1].position = .7
    r.color_ramp.elements[0].color = (*col, 1); r.color_ramp.elements[1].color = tuple(c * .35 + d for c, d in zip(col, (.11 * wear, .045 * wear, .015 * wear))) + (1,)
    T.links.new(n.outputs[0], r.inputs[0]); T.links.new(r.outputs[0], B.inputs['Base Color'])
    return m


def glow(col, k):
    m = bpy.data.materials.new('g'); m.use_nodes = True; T = m.node_tree; T.nodes.clear()
    e = T.nodes.new('ShaderNodeEmission'); o = T.nodes.new('ShaderNodeOutputMaterial'); e.inputs[0].default_value = (*col, 1); e.inputs[1].default_value = k
    # (the eye sees the glass in its colour, the enamel gets the light of a tube)
    p = T.nodes.new('ShaderNodeLightPath'); q = T.nodes.new('ShaderNodeMapRange'); q.inputs['To Min'].default_value = k; q.inputs['To Max'].default_value = k * .32
    T.links.new(p.outputs['Is Camera Ray'], q.inputs['Value']); T.links.new(q.outputs[0], e.inputs[1])
    T.links.new(e.outputs[0], o.inputs[0]); return m


def box(x0, x1, z0, z1, d, mat, bevel=.012, y=0.0):
    bpy.ops.mesh.primitive_cube_add(size=1, location=((x0 + x1) / 2, y + d / 2, (z0 + z1) / 2)); o = bpy.context.object
    o.scale = (x1 - x0, d, z1 - z0); bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel: b = o.modifiers.new('b', 'BEVEL'); b.width = bevel; b.segments = 3
    o.data.materials.append(mat); return o


def disc(x, z, r, d, mat, y=0.0, n=64):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, vertices=n, location=(x, y + d / 2, z), rotation=(math.pi / 2, 0, 0)); o = bpy.context.object
    b = o.modifiers.new('b', 'BEVEL'); b.width = .01; b.segments = 2; b.limit_method = 'ANGLE'; o.data.materials.append(mat)
    for p in o.data.polygons: p.use_smooth = len(p.vertices) == 4
    return o


def tube(pts, col, r=.011, k=7.0, closed=False, y=-.035):
    """one glass tube along points (x, z), a hand's breadth before the enamel"""
    c = bpy.data.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 3; c.resolution_u = 6; c.use_fill_caps = True
    s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = closed
    for p, q in zip(s.points, pts): p.co = (q[0], y, q[1], 1)
    o = bpy.data.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(glow(col, k)); return o


def arc(cx, cz, rx, rz, a0, a1, n=16): return [(cx + rx * math.cos(math.radians(a0 + (a1 - a0) * i / n)), cz + rz * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)]


# letters as one bends them of a tube: strokes in a box 1 wide and 1 high
GLYPH = {
    'A': [[(0, 0), (.5, 1), (1, 0)], [(.2, .36), (.8, .36)]], 'B': [[(0, 0), (0, 1)] + arc(.45, .76, .45, .24, 90, -90) + [(0, .52)], [(.45, .52)] + arc(.5, .26, .5, .26, 90, -90) + [(0, 0)]],
    'D': [[(0, 0), (0, 1), (.35, 1)] + arc(.35, .5, .6, .5, 90, -90) + [(0, 0)]],
    'E': [[(.95, 1), (0, 1), (0, 0), (.95, 0)], [(0, .52), (.78, .52)]], 'G': [arc(.5, .5, .5, .5, 42, 330, 26) + [(.98, .44), (.56, .44)]], 'H': [[(0, 0), (0, 1)], [(1, 0), (1, 1)], [(0, .5), (1, .5)]],
    'I': [[(.5, 0), (.5, 1)]], 'J': [[(.9, 1), (.9, .3)] + arc(.5, .3, .4, .3, 0, -180)], 'K': [[(0, 0), (0, 1)], [(.95, 1), (.05, .46)], [(.32, .63), (1, 0)]], 'L': [[(0, 1), (0, 0), (.92, 0)]],
    'M': [[(0, 0), (0, 1), (.5, .32), (1, 1), (1, 0)]], 'N': [[(0, 0), (0, 1), (1, 0), (1, 1)]], 'O': [arc(.5, .5, .5, .5, 90, 446, 32)], 'P': [[(0, 0), (0, 1)] + arc(.5, .73, .48, .27, 90, -90) + [(0, .46)]],
    'R': [[(0, 0), (0, 1)] + arc(.5, .74, .46, .26, 90, -90) + [(0, .48)], [(.45, .48), (1, 0)]], 'S': [arc(.5, .75, .44, .25, 30, 270, 14) + arc(.5, .25, .46, .25, 90, -150, 14)[1:]], 'T': [[(0, 1), (1, 1)], [(.5, 1), (.5, 0)]],
    'U': [[(0, 1), (0, .38)] + arc(.5, .38, .5, .38, 180, 360) + [(1, 1)]], 'V': [[(0, 1), (.5, 0), (1, 1)]], 'Ä': [[(0, 0), (.5, .84), (1, 0)], [(.2, .3), (.8, .3)], arc(.28, .99, .05, .05, 0, 360, 8), arc(.72, .99, .05, .05, 0, 360, 8)],
}


def bent(ch, x, z, w, h, col, **q):
    for s in GLYPH[ch]: tube([(x + a * w, z + b * h) for a, b in s], col, **q)


def text(t, x, z, size, mat, font=SANS, y=-.012, depth=.012, align='CENTER', wide=None):
    c = bpy.data.curves.new('x', 'FONT'); c.body = t; c.font = bpy.data.fonts.load(font, check_existing=True); c.size = size; c.align_x = align; c.align_y = 'CENTER'; c.extrude = depth
    o = bpy.data.objects.new('x', c); bpy.context.collection.objects.link(o); o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(mat)
    if wide:
        bpy.context.view_layer.update(); k = min(1.15, wide / max(o.dimensions.x, .01)); o.scale = (k, k, 1)
    return o


def shoot(S, name, w, h, px):
    c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = max(w, h); o = bpy.data.objects.new('c', c); bpy.context.collection.objects.link(o)
    o.location = (0, -5, h / 2); o.rotation_euler = (math.pi / 2, 0, 0); S.camera = o
    S.render.resolution_x, S.render.resolution_y = px[0] * 2, px[1] * 2; S.render.filepath = os.path.join(WORK, name + '.exr'); bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(S.render.filepath); a = np.array(im.pixels[:], np.float32).reshape(px[1] * 2, px[0] * 2, 4)[::-1]
    a = (a[0::2, 0::2] + a[1::2, 0::2] + a[0::2, 1::2] + a[1::2, 1::2]) / 4
    x = a[..., :3] * 1.25; hot = np.maximum(x.max(-1, keepdims=True) - 1, 0); x = x + hot * .3                                # (a tube is nearly white in its middle)
    x = 1 - np.exp(-x * 1.5); x = np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, 1e-6), 1 / 2.4) - .055)
    np.save(os.path.join(WORK, name + '.npy'), x.astype(np.float32)); print('SIGN', name, flush=True)


def rivets(w, h, mat, inset=.035, step=.3):
    pts = [(sx * (w / 2 - inset), inset + i * (h - 2 * inset) / max(1, round((h - 2 * inset) / step))) for sx in (-1, 1) for i in range(max(1, round((h - 2 * inset) / step)) + 1)]
    for x, z in pts: disc(x, z, .008, .012, mat, y=-.01, n=10)


# ---------------------------------------------------------------- upright signs
# (word, enamel, letters' tube, edge's tube, what stands over the word)
BLADES = [('HOTELLI', (.02, .05, .09), WHITE, ICE, 'star'), ('APTEEKKI', (.015, .07, .04), GREEN, GREEN, 'cross'), ('KAHVILA', (.12, .035, .02), AMBER, RED, 'cup'), ('ELOKUVA', (.03, .02, .06), PINK, BLUE, 'reel'),
          ('RAVINTOLA', (.09, .015, .02), RED, AMBER, None), ('BAARI', (.02, .025, .06), TURQ, PINK, 'glass'), ('KUKKIA', (.02, .06, .045), PINK, GREEN, 'flower'), ('MUSIIKKI', (.05, .035, .02), ICE, AMBER, 'note')]


if ET: BLADES = [(w, *b[1:]) for w, b in zip(('HOTELL', 'APTEEK', 'KOHVIK', 'KINO', 'RESTORAN', 'BAAR', 'LILLED', 'MUUSIKA'), BLADES)]


def sign_of(kind, x, z, s, col, col2):
    if kind == 'cross': tube([(x + a * s, z + b * s) for a, b in ((-.3, -1), (.3, -1), (.3, -.3), (1, -.3), (1, .3), (.3, .3), (.3, 1), (-.3, 1), (-.3, .3), (-1, .3), (-1, -.3), (-.3, -.3))], col, closed=True, r=.013)
    if kind == 'star': tube([(x + (s if i % 2 == 0 else s * .42) * math.sin(i * math.pi / 5), z + (s if i % 2 == 0 else s * .42) * math.cos(i * math.pi / 5)) for i in range(10)], col, closed=True)
    if kind == 'cup':
        tube([(x - s * .8, z + s * .3), (x - s * .62, z - s * .55), (x + s * .4, z - s * .55), (x + s * .58, z + s * .3)], col, closed=True); tube(arc(x + s * .6, z, s * .38, s * .3, 80, -100), col)
        tube([(x - s * 1.0, z - s * .78), (x + s * .8, z - s * .78)], col)
        for i in (-.45, 0, .4): tube([(x + s * (i - .1) + s * .12 * math.sin(t * 1.1), z + s * (.52 + t * .13)) for t in range(6)], col2, r=.008)
    if kind == 'reel':
        tube(arc(x, z, s, s, 0, 360, 40), col, closed=True)
        for i in range(5): tube(arc(x + s * .56 * math.cos(i * 1.2566), z + s * .56 * math.sin(i * 1.2566), s * .22, s * .22, 0, 360, 14), col2, closed=True, r=.008)
    if kind == 'glass': tube([(x - s, z + s * .8), (x + s, z + s * .8), (x, z - s * .2)], col, closed=True); tube([(x, z - s * .2), (x, z - s)], col); tube([(x - s * .5, z - s), (x + s * .5, z - s)], col); tube(arc(x + s * .45, z + s * .92, s * .22, s * .22, 0, 360, 14), GREEN, closed=True, r=.009)
    if kind == 'flower':
        for i in range(6): tube(arc(x + s * .55 * math.cos(i * 1.0472), z + s * .25 + s * .55 * math.sin(i * 1.0472), s * .3, s * .3, 0, 360, 14), col, closed=True, r=.009)
        tube(arc(x, z + s * .25, s * .18, s * .18, 0, 360, 12), AMBER, closed=True); tube([(x, z - s * .55), (x - s * .06, z - s * 1.25)], GREEN); tube(arc(x - s * .3, z - s * 1.05, s * .27, s * .13, 0, 360, 14), GREEN, closed=True, r=.008)
    if kind == 'note': tube([(x - s * .25, z - s * .6), (x - s * .25, z + s * .9), (x + s * .75, z + s * .65), (x + s * .75, z - s * .8)], col, r=.013); [tube(arc(x + a, z + b, s * .24, s * .17, 0, 360, 14), col, closed=True, r=.012) for a, b in ((-s * .48, -s * .62), (s * .52, -s * .82))]


def blade(i):
    word, en, lt, et, top = BLADES[i]; S = reset(); W, H = .62, 2.48
    body = paint(en, .32, 0, .6, i * 3.1); steel = paint((.25, .25, .26), .4, .8, .7, i)
    box(-W / 2 + .004, W / 2 - .004, .004, H - .004, .16, body, .03); rivets(W, H, steel)
    m = .055; r = .09
    tube(arc(W / 2 - m - r, H - m - r, r, r, 90, 0, 6) + arc(W / 2 - m - r, m + r, r, r, 0, -90, 6) + arc(-W / 2 + m + r, m + r, r, r, 270, 180, 6) + arc(-W / 2 + m + r, H - m - r, r, r, 180, 90, 6), et, closed=True, r=.0095, k=5.5)
    z1 = H - .16
    if top: sign_of(top, 0, H - .37, .15, et if top != 'cross' else GREEN, lt); z1 = H - .64
    n = len(word); step = (z1 - .14) / n; h = min(step * .74, .28); w = max(.2, h * .84)
    for k, ch in enumerate(word):
        z = z1 - (k + .5) * step - h / 2; ww = w * (.3 if ch == 'I' else 1.0 if ch != 'M' else 1.15)
        bent(ch, -ww / 2 if ch != 'I' else -.5 * ww, z, ww, h, lt, r=.0125, k=8.0)
    shoot(S, f'blade{i}', W, H, (128, 512))


# ---------------------------------------------------------------- signs that hang from an arm
def hang(i):
    S = reset(); W = .8
    en = [(.09, .03, .015), (.1, .06, .02), (.015, .04, .07), (.03, .03, .035), (.06, .015, .03), (.045, .03, .015), (.02, .05, .04), (.03, .015, .06)][i]
    body = paint(en, .35, 0, .6, 40 + i); c = .4
    if i in (2, 5): box(-.38, .38, .1, .7, .1, body, .06)
    else: disc(0, c, .385, .1, body)
    ring = [AMBER, RED, ICE, WHITE, PINK, AMBER, GREEN, BLUE][i]
    if i in (2, 5): tube(arc(.27, .59, .06, .06, 90, 0, 5) + arc(.27, .21, .06, .06, 0, -90, 5) + arc(-.27, .21, .06, .06, 270, 180, 5) + arc(-.27, .59, .06, .06, 180, 90, 5), ring, closed=True, r=.009, k=5)
    else: tube(arc(0, c, .345, .345, 0, 360, 56), ring, closed=True, r=.0095, k=5)
    if i == 0: tube([((3.3 - .4 * t * t) * math.sin(t) * .083, c - .02 + (2.5 - .3 * t * t) * math.cos(t) * -.083) for t in np.linspace(-3.95, 3.95, 72)], AMBER, r=.018, k=6)      # (the baker's twisted ring)
    if i == 1: sign_of('cup', .02, c - .02, .2, WHITE, RED)
    if i == 2: [tube(arc(x, c - .02, .125, .115, 0, 360, 30), ICE, closed=True, r=.013) for x in (-.165, .165)]; tube(arc(0, c - .01, .045, .05, 0, 180, 8), ICE, r=.012); tube([(-.29, c + .02), (-.31, c + .1)], ICE); tube([(.29, c + .02), (.31, c + .1)], ICE)
    if i == 3:
        for k in range(12): a = k * math.pi / 6; tube([(.29 * math.sin(a), c + .29 * math.cos(a)), (.25 * math.sin(a), c + .25 * math.cos(a))], AMBER, r=.009)
        tube([(0, c), (.1, c + .11)], RED, r=.013); tube([(0, c), (-.07, c + .22)], RED, r=.011)
    if i == 4: [tube(arc(s * .1, c - .17, .065, .075, 0, 360, 18), PINK, closed=True, r=.012) for s in (-1, 1)]; [tube([(s * .07, c - .1), (-s * .12, c + .25)], ICE, r=.012) for s in (-1, 1)]
    if i == 5:      # the cobbler's boot
        tube(spline([(-.1, c + .23), (-.09, c + .05), (-.12, c - .1), (-.12, c - .2)]) + [(.2, c - .2)] + spline([(.2, c - .2), (.19, c - .1), (.08, c - .05), (.05, c + .05), (.07, c + .23)]), AMBER, closed=True, r=.013); tube([(-.12, c - .155), (.19, c - .155)], RED, r=.008)
        for k in range(3): tube([(.0, c + .0 + k * .06), (.06, c + .02 + k * .06)], WHITE, r=.007)
    if i == 6: tube(arc(0, c + .14, .1, .1, 0, 360, 24), GREEN, closed=True, r=.014); tube([(0, c + .04), (0, c - .24)], GREEN, r=.014); tube([(0, c - .24), (.09, c - .24), (.09, c - .17)], GREEN, r=.012); tube([(0, c - .13), (.08, c - .13)], GREEN, r=.012)
    if i == 7: sign_of('note', -.03, c, .19, BLUE, ICE)
    shoot(S, f'hang{i}', W, W, (128, 128))


def spline(p, n=8):
    p = [np.array(q, float) for q in p]; q = [2 * p[0] - p[1]] + p + [2 * p[-1] - p[-2]]; out = []
    for i in range(1, len(q) - 2):
        for k in range(n):
            t = k / n; out.append(tuple(.5 * (2 * q[i] + (q[i + 1] - q[i - 1]) * t + (2 * q[i - 1] - 5 * q[i] + 4 * q[i + 1] - q[i + 2]) * t * t + (3 * q[i] - q[i - 1] - 3 * q[i + 1] + q[i + 2]) * t ** 3)))
    return out + [tuple(p[-1])]


# ---------------------------------------------------------------- words in tubes on a wall
WORDS = [('Kahvila', AMBER, RED, (.07, .025, .015)), ('Baari', PINK, BLUE, (.02, .02, .05)), ('Kukkia', GREEN, PINK, (.015, .045, .03)), ('Leipomo', WHITE, AMBER, (.08, .04, .015)),
         ('Parturi', ICE, RED, (.03, .03, .04)), ('Kirjat', TURQ, AMBER, (.015, .035, .04)), ('Ravintola', RED, AMBER, (.05, .012, .015)), ('Tanssit', PINK, ICE, (.04, .015, .05))]

if ET: WORDS = [(w, *b[1:]) for w, b in zip(('Kohvik', 'Baar', 'Lilled', 'Pagar', 'Juuksur', 'Raamat', 'Restoran', 'Tants'), WORDS)]


def word(i):
    t, col, under, en = WORDS[i]; S = reset(); W, H = 2.4, .9
    box(-W / 2 + .004, W / 2 - .004, .004, H - .004, .1, paint(en, .3, 0, .6, 70 + i), .05)
    c = bpy.data.curves.new('x', 'FONT'); c.body = t; c.font = bpy.data.fonts.load(HAND, check_existing=True); c.size = .8; c.align_x = 'CENTER'; c.fill_mode = 'NONE'; c.bevel_depth = .0115; c.bevel_resolution = 2; c.space_character = 1.06
    o = bpy.data.objects.new('x', c); bpy.context.collection.objects.link(o); bpy.context.view_layer.update(); k = min(1.0, 1.95 / o.dimensions.x)
    o.scale = (k, k, k); o.location = (0, -.035, .33 if any(q in t for q in 'pjg') else .28); o.rotation_euler = (math.pi / 2, 0, 0); c.materials.append(glow(col, 6.5))
    text(t, 0, 0, .8, paint(tuple(.25 + .4 * v for v in col), .5, 0, .3, i), HAND, y=-.008, depth=.004).data.space_character = 1.06
    f = bpy.context.collection.objects[-1]; f.data.align_y = 'TOP_BASELINE'; f.scale = (k, k, 1); f.location = (0, -.008, o.location.z)
    w = 1.95 / 2 if k < 1 else o.dimensions.x / 2
    tube(spline([(-w, .15), (-w * .4, .12), (w * .3, .13), (w, .19)]), under, r=.011, k=6)
    shoot(S, f'word{i}', W, H, (256, 96))


# ---------------------------------------------------------------- painted boards under two lamps on arms
BOARDS = [('SEKATAVARA', (.5, .43, .3), (.09, .02, .015), SERIF), ('RÄÄTÄLI', (.03, .05, .045), (.6, .46, .2), SERIF), ('SUUTARI', (.28, .13, .05), (.75, .68, .5), SANS), ('LEIPOMO', (.6, .52, .38), (.12, .06, .03), ITAL),
          ('KIRJAKAUPPA', (.02, .055, .07), (.68, .6, .42), SERIF), ('KELLOJA', (.05, .05, .055), (.72, .6, .3), SANS), ('LAMPPUJA', (.1, .02, .03), (.75, .64, .45), SERIF), ('KUPPILA', (.035, .07, .035), (.75, .7, .52), ITAL)]

if ET: BOARDS = [(w, *b[1:]) for w, b in zip(('SEGAKAUP', 'RÄTSEP', 'KINGSEPP', 'PAGAR', 'RAAMATUD', 'KELLAD', 'LAMBID', 'KOHVIK'), BOARDS)]


def board(i):
    t, en, ink, font = BOARDS[i]; S = reset(); W, H = 2.4, .9
    box(-W / 2 + .004, W / 2 - .004, .004, H - .004, .06, paint(en, .55, 0, 1.0, 90 + i * 2.3), .008)
    pm = paint(ink, .55, 0, .8, 33 + i); text(t, 0, .37, .5, pm, font, y=-.002, depth=.002, wide=1.95)
    for a, b, c, d in ((-W / 2 + .05, W / 2 - .05, .05, .068), (-W / 2 + .05, W / 2 - .05, H - .068, H - .05), (-W / 2 + .05, -W / 2 + .068, .05, H - .05), (W / 2 - .068, W / 2 - .05, .05, H - .05)): box(a, b, c, d, .003, pm, 0, y=-.003)
    for x in (-.62, .62):
        l = bpy.data.lights.new('l', 'SPOT'); l.energy = 26; l.color = (1, .62, .3); l.spot_size = 1.9; l.spot_blend = 1; l.shadow_soft_size = .05
        o = bpy.data.objects.new('l', l); bpy.context.collection.objects.link(o); o.location = (x, -.42, H + .12); o.rotation_euler = (Vector((x, 0, .35)) - o.location).to_track_quat('-Z', 'Y').to_euler()
    shoot(S, f'board{i}', W, H, (256, 96))


KIND = {'blade': blade, 'hang': hang, 'word': word, 'board': board}
for k, f in KIND.items():
    for i in range(8):
        n = f'{k}{i}'
        if ONLY is not None and n not in ONLY or ONLY is None and os.path.exists(os.path.join(WORK, n + '.npy')): continue
        f(i)

A = np.zeros((1024, 1024, 3), np.float32)
for k, x0, y0, w, h, row in (('blade', 0, 0, 128, 512, 8), ('hang', 0, 512, 128, 128, 8), ('word', 0, 640, 256, 96, 4), ('board', 0, 832, 256, 96, 4)):
    for i in range(8):
        f = os.path.join(WORK, f'{k}{i}.npy')
        if os.path.exists(f): a = np.load(f); x, y = x0 + i % row * w, y0 + i // row * h; A[y:y + h, x:x + w] = a
im = Image.fromarray((np.clip(A, 0, 1) * 255 + .5).astype(np.uint8))
im.save(os.path.join(OUT, 'neon.webp'), quality=88, method=6); im.resize((512, 512), Image.BOX).save(os.path.join(OUT, 'neon-s.webp'), quality=86, method=6); im.save(os.path.join(WORK, 'neon.png'))
print('NEON', os.path.getsize(os.path.join(OUT, 'neon.webp')) // 1024, 'KB', flush=True)
