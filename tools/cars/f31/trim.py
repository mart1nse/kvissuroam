# the one picture (1024 x 512): lamps, grilles and intakes modelled here and photographed straight on in Cycles, the prints (plate, roundel,
# type) drawn. Writes f31.webp and trim.pkl (every piece with its place in the picture).      python trim.py [samples]
import bpy, pickle, sys, math, numpy as np
from PIL import Image, ImageDraw, ImageFont
from cells import *
from lines import *
from kit import *
SS = 2 if len(sys.argv) < 2 else 1                                  # (a quick look: python trim.py 16; the picture that is there: python trim.py keep)
def scene(spp):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = spp; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 6
    sc.render.resolution_x, sc.render.resolution_y = W * SS, H * SS; sc.view_settings.view_transform = 'Standard'; w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']
    # (a pale sky above, a dark ground below, a bright band where they meet: what a chromed bowl shows)
    tc = nt.nodes.new('ShaderNodeTexCoord'); sx = nt.nodes.new('ShaderNodeSeparateXYZ'); cr = nt.nodes.new('ShaderNodeValToRGB'); mp = nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value = -1
    nt.links.new(tc.outputs['Generated'], sx.inputs[0]); nt.links.new(sx.outputs[1], mp.inputs[0]); nt.links.new(mp.outputs[0], cr.inputs[0]); nt.links.new(cr.outputs[0], bg.inputs[0]); e = cr.color_ramp.elements; e[0].color = (.05, .05, .055, 1); e[1].color = (.62, .70, .82, 1)
    for p, c in ((.46, (.10, .10, .10, 1)), (.52, (.35, .36, .38, 1)), (.60, (1.0, .98, .95, 1))): q = e.new(p); q.color = c
    bg.inputs[1].default_value = 1.15; cam = bpy.data.cameras.new('c'); cam.type = 'ORTHO'; cam.ortho_scale = W / 100; cam.clip_end = 50; o = bpy.data.objects.new('c', cam); o.location = (W / 200, -H / 200, 10); sc.collection.objects.link(o); sc.camera = o
    l = bpy.data.lights.new('k', 'SUN'); l.energy = 1.6; l.angle = .3; o = bpy.data.objects.new('k', l); o.rotation_euler = (math.radians(38), math.radians(-14), 0); sc.collection.objects.link(o); return sc
MATS = {}
def mat(c, r=.5, m=0., em=0., coat=0.):
    k = (c, r, m, em, coat)
    if k not in MATS:
        M = MATS[k] = bpy.data.materials.new('m'); M.use_nodes = True; b = M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; b.inputs['Metallic'].default_value = m; b.inputs['Coat Weight'].default_value = coat
        if em: b.inputs['Emission Color'].default_value = (*c, 1); b.inputs['Emission Strength'].default_value = em
    return MATS[k]
class Cell:
    """a drawn thing's own place: (across, up, towards us) in metres"""
    def __init__(s, name): s.l, s.t, s.k, s.w, s.s0, s.y1, s.ww, s.hh = CELL[name]
    def to(s, X): X = np.asarray(X, float); return np.stack([(s.l + (X[:, 0] - s.s0) * s.k) / 100, -(s.t + (s.y1 - X[:, 1]) * s.k) / 100, X[:, 2] * s.k / 100], 1)
    def flat3(s, P): P = A(P); return P[:, 0] * s.w[0] + P[:, 2] * s.w[1], P[:, 1]
    def add(s, p, m):
        me = bpy.data.meshes.new('p'); me.from_pydata(s.to(p.V).tolist(), [], p.F.tolist()); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(np.asarray(p.N).tolist()); o = bpy.data.objects.new('p', me); bpy.context.scene.collection.objects.link(o)
    def fill(s, xy, z, m):
        from mathutils.geometry import tessellate_polygon
        xy = A(xy, float); V = np.c_[xy, np.full(len(xy), z)]; F = A(tessellate_polygon([[tuple(v) for v in V]])); f = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]])[:, 2]; F[f < 0] = F[f < 0][:, ::-1]; s.add(Piece('', V, F, np.tile([0, 0, 1.], (len(V), 1))), m)
    def floor(s, z, m, pad=.02): s.fill([(s.s0 - pad, s.y1 - s.hh - pad), (s.s0 + s.ww + pad, s.y1 - s.hh - pad), (s.s0 + s.ww + pad, s.y1 + pad), (s.s0 - pad, s.y1 + pad)], z, m)
    def bar(s, xy, z, w, h, m, n=40, sm=True):
        """a rounded strip along a line, w wide, h high"""
        xy = A(xy, float); X = spline(xy, n) if sm and len(xy) > 2 else line(xy, .02); X = np.c_[X, np.full(len(X), z)] if X.shape[1] == 2 else X; a = np.linspace(0, np.pi, 7); sec = np.c_[-np.cos(a) * w / 2, np.sin(a) * h]; p = sweep('', X, sec, up=(0, 0, 1), shut=False, caps=False, deg=70); p.N *= np.sign(p.N[:, 2].sum()); f = (np.cross(p.V[p.F[:, 1]] - p.V[p.F[:, 0]], p.V[p.F[:, 2]] - p.V[p.F[:, 0]]) * p.N[p.F].mean(1)).sum(1) < 0; p.F[f] = p.F[f][:, ::-1]; s.add(p, m)
    def turn(s, prof, at, m, n=48): p = turned('', prof, n, at=at, deg=50); s.add(p, m)
BLACK, DARK, CHROME, SATIN, GLASS = ((.006, .006, .007), .35), ((.018, .019, .021), .45), ((.86, .88, .9), .12, 1.), ((.55, .57, .6), .28, 1.), ((.01, .012, .016), .03, 0., 0., 1.)
def inset(xy, d):
    """an outline drawn in by d"""
    xy = A(xy, float); T = unit(np.roll(xy, -1, 0) - np.roll(xy, 1, 0)); B = np.c_[-T[:, 1], T[:, 0]]; a = np.roll(xy, -1, 0); sg = np.sign((xy[:, 0] * a[:, 1] - a[:, 0] * xy[:, 1]).sum()); return xy + B * sg * d
def lamp():
    c = Cell('lamp'); s, y = c.flat3(LAMP); o = np.c_[s, y]; c.floor(-.09, mat(*BLACK)); c.fill(o, -.05, mat((.16, .167, .18), .38, .45)); c.fill([(-.70, .60), (-.70, .74), (-.55, .74), (-.55, .60)], -.046, mat((.42, .44, .47), .3, .6)); top, low = o[:17], o[16:]                                          # (its upper edge from the kidney's end to the tip, the lower one back)
    c.bar(inset(o, .0016), -.004, .0045, .004, mat(*BLACK), 220)
    r1, r2 = A([-.752, .647]), A([-.874, .634])
    for (x, yy), r in ((r1, .049), (r2, .044)):                                                                       # (each lens in its bright ring, a chromed bowl round it)
        c.turn([(r * 1.16, -.03), (r * 1.08, -.012), (r * .99, -.030), (r * .80, -.046)], (x, yy, 0), mat(*SATIN)); c.turn([(r * 1.05, -.012), (r * 1.02, -.002), (r * .93, -.002), (r * .90, -.012)], (x, yy, 0), mat((.93, .95, 1.), .25, 0, .30))
        c.turn([(r * .80, -.046), (r * .70, -.040), (r * .66, -.028)], (x, yy, 0), mat(*DARK)); a = np.linspace(0, np.pi / 2, 9); c.turn(np.c_[np.cos(a) * r * .66, -.028 + np.sin(a) * r * .45], (x, yy, 0), mat(*GLASS))
    c.bar(inset(o, .0125)[4:16], -.012, .0125, .007, mat((.88, .91, .95), .3, .3, .12), 80)                              # (the brow of light over them)
    e = inset(o, .010); k = [i for i in range(17, len(o)) if e[i, 0] < -.60]; c.bar(e[k[0]:k[-1] - 1], -.010, .0052, .005, mat(*CHROME), 90)
    for d in (.0, .0135): c.bar([(o[0, 0] + .012, .628 + d), (o[0, 0] + .07, .628 + d), (o[0, 0] + .105, .622 + d * .7)], -.010, .0042, .004, mat(*CHROME), 24)
    for i in range(9):                                                                                                   # (the indicator's fluted corner)
        x = -.690 + .0125 * i; a, b = .655 + (x + .69) * .62, .708 + (x + .69) * .10; c.bar([(x, a), (x + .004, b)], -.022, .0115, .008, mat((.80, .81, .82), .2, .8), 6, False)
def tail():
    c = Cell('tail'); s, y = c.flat3(TAIL); o = np.c_[s, y]; gx, _ = c.flat3([(.600, .85, 2.262)]); gx = float(gx[0]); RED = mat((.19, .004, .006), .3, 0, .06, .25); c.floor(-.06, mat(*BLACK)); c.fill(o, -.02, RED); lo, hi = o.min(0), o.max(0)
    c.bar(np.r_[inset(o, .0016)], -.004, .005, .006, mat((.05, .002, .003), .3), 220); LIT = mat((.80, .018, .016), .25, 0, .25, .3); ORG = mat((.55, .055, .012), .3, 0, .12, .3)
    c.fill([(gx + .008, .905), (gx + .012, .955), (gx + .075, .948), (gx + .150, .928), (gx + .186, .912), (gx + .10, .905)], -.016, ORG)
    for y0, y1 in ((.872, .882), (.800, .796)):                                                                         # (the two bars of light, running round the corner and turning up at its end)
        c.bar([(lo[0] + .022, y0 - .004), (gx - .010, y0 + .002)], -.008, .024, .009, LIT, 12); c.bar([(gx + .012, y0 + .002), (gx + .09, y0 + .006), (gx + .135, y0 + .014), (gx + .160, y0 + .034)] if y0 > .85 else [(gx + .012, y0), (gx + .07, y0 + .004), (gx + .11, y0 + .016), (gx + .135, y0 + .042)], -.008, .023, .009, LIT, 30)
    for i in range(6): yy = .815 + i * .0085; c.bar([(lo[0] + .03, yy), (hi[0] - .05, yy + .004)], -.017, .0035, .003, mat((.45, .010, .010), .2, 0, .06), 6, False)
    c.bar([(gx - .118, .894), (gx - .032, .902)], -.010, .015, .005, mat((.82, .84, .86), .2, .4, .1), 8); c.bar([(gx, lo[1] - .01), (gx - .004, .86), (gx + .006, hi[1] + .01)], -.004, .0055, .006, mat(*BLACK), 12)
def kidney():
    c = Cell('kidney'); c.floor(-.07, mat((.002, .002, .002), .9))
    for i in range(11): x = .042 + i * .0288; c.bar([(x, .50), (x + .003, .59), (x + .001, .68)], -.028, .0085, .026, mat((.045, .047, .05), .28), 12)
    c.bar([(.0, .59), (.37, .592)], -.045, .006, .006, mat(*DARK), 6)
def sidein():
    c = Cell('sidein'); c.floor(-.09, mat((.003, .003, .003), .9)); s = lambda x, z: x * .91 + z * .41; f = s(.715, -1.992), .356
    c.fill([(f[0] - .075, .26), (f[0] - .058, .43), (f[0] + .14, .43), (f[0] + .14, .26)], -.030, mat(*DARK))
    for i in range(4): yy = .298 + i * .0225; c.bar([(c.s0 - .01, yy + .006), (f[0] - .06, yy)], -.022, .0085, .012, mat((.03, .031, .033), .45), 12)
    for x in (-.50, -.40, -.30): c.bar([(x, .26), (x + .004, .43)], -.034, .005, .008, mat(*DARK), 6, False)
    c.turn([(.056, -.032), (.054, -.012), (.046, -.012), (.043, -.030)], (*f, 0), mat(*BLACK)); c.turn([(.043, -.022), (.036, -.034), (.012, -.050), (.0, -.050)], (*f, 0), mat(*CHROME)); c.turn([(.013, -.050), (.012, -.018), (.0, -.014)], (*f, 0), mat((.75, .78, .8), .1, .8))
    c.bar([(f[0] - .036, f[1]), (f[0] + .036, f[1])], -.022, .0035, .003, mat(*SATIN), 4, False)
def midin():
    c = Cell('midin'); c.floor(-.09, mat((.003, .003, .003), .9))
    for i in range(3): c.bar([(-.01, .296 + i * .0235), (.36, .296 + i * .0235)], -.020, .0085, .012, mat((.03, .031, .033), .45), 6)
    for x in (.0, .06, .12, .18, .24, .30): c.bar([(x, .26), (x, .38)], -.028, .0055, .008, mat(*DARK), 4, False)
FONT = '/usr/share/fonts/truetype/freefont/FreeSansBold.ttf'
def prints(im):
    """laid over the photograph: the plate the car has had in the game, the roundel, its type"""
    q = 4
    def paste(name, f):
        l, t, k, *_ , w, h = CELL[name]; w, h = int(round(w * k)), int(round(h * k)); a = Image.new('RGBA', (w * q, h * q), (0, 0, 0, 0)); f(ImageDraw.Draw(a), w * q, h * q, a); im.paste(a.resize((w, h), Image.LANCZOS), (l, t))
    def plate(d, w, h, a):
        d.rounded_rectangle((0, 0, w - 1, h - 1), h * .07, fill=(24, 24, 26)); d.rounded_rectangle((h * .035, h * .035, w - h * .035, h - h * .035), h * .05, fill=(236, 237, 236)); d.rounded_rectangle((h * .035, h * .035, h * .43, h - h * .035), h * .05, fill=(22, 66, 160))
        f = ImageFont.truetype(FONT, int(h * .19)); d.text((h * .235, h * .76), 'EST', fill='white', font=f, anchor='mm')
        for i in range(12): r = h * .12; x, y = h * .235 + math.cos(i * math.pi / 6) * r, h * .32 + math.sin(i * math.pi / 6) * r; d.ellipse((x - h * .016, y - h * .016, x + h * .016, y + h * .016), fill=(250, 205, 40))
        t = Image.new('L', (w * 2, h * 2), 0); f = ImageFont.truetype(FONT, int(h * .98)); td = ImageDraw.Draw(t); td.text((10, 10), '320 JNS', fill=255, font=f); b = t.getbbox(); t = t.crop(b).resize((int(w * .765), int(h * .69)), Image.LANCZOS); a.paste(Image.new('RGBA', t.size, (18, 18, 20, 255)), (int(w * .165), int(h * .155)), t)
    def roundel(d, w, h, a):
        c, r = w / 2, w / 2; e = lambda k, f: d.ellipse((c - r * k, c - r * k, c + r * k, c + r * k), fill=f); d.rectangle((0, 0, w, h), fill=(150, 153, 158)); e(1., (196, 199, 204)); e(.94, (16, 17, 19)); e(.60, (200, 203, 208)); b = (c - r * .555, c - r * .555, c + r * .555, c + r * .555)
        for i in range(4): d.pieslice(b, i * 90, i * 90 + 90, fill=(236, 239, 242) if i % 2 == 0 else (34, 116, 196))
        for i, ch in enumerate('BMW'):
            g = Image.new('L', (int(r * .5),) * 2, 0); ImageDraw.Draw(g).text((r * .25, r * .25), ch, fill=255, font=ImageFont.truetype(FONT, int(r * .36)), anchor='mm'); an = (i - 1) * 43; g = g.rotate(-an, Image.BICUBIC); x, y = c + math.sin(math.radians(an)) * r * .77, c - math.cos(math.radians(an)) * r * .77; a.paste((240, 242, 244, 255), (int(x - r * .25), int(y - r * .25)), g)
    def badge(d, w, h, a):
        t = Image.new('L', (w * 3, h * 3), 0); ImageDraw.Draw(t).text((10, 10), '320d', fill=255, font=ImageFont.truetype(FONT, int(h * 1.2))); t = t.crop(t.getbbox()).resize((w - 4, h - 4), Image.LANCZOS); g = Image.new('RGBA', t.size); gd = ImageDraw.Draw(g)
        for y in range(g.height): v = int(232 - 74 * y / g.height); gd.line((0, y, g.width, y), fill=(v, v + 2, v + 5, 255))
        g.putalpha(t); a.paste(g, (2, 2))
    for n, f in (('plate', plate), ('roundel', roundel), ('badge', badge)): paste(n, f)
    return im
def picture(samples):
    sc = scene(samples)
    for f in (lamp, tail, kidney, sidein, midin): f()
    sc.render.filepath = 'art.png'; sc.render.image_settings.file_format = 'PNG'; bpy.ops.render.render(write_still=True)
    im = Image.open('art.png').convert('RGB').resize((W, H), Image.LANCZOS).convert('RGBA'); im = prints(im); im.save('f31.webp', quality=90, alpha_quality=100, exact=True); im.convert('RGB').save('art.jpg', quality=92)
def pieces():
    """every piece of the car, those that wear the picture with their place in it"""
    out = []
    for f in ('body.pkl', 'parts.pkl'):
        for p in pickle.load(open(f, 'rb')):
            k, _, n = p.mat.partition(':')
            if k == 'art' and p.uv is None: V = p.V * [-1, 1, 1] if hasattr(p, 'src') else p.V; p.uv = place(n, V)
            out.append(p)
    pickle.dump(out, open('trim.pkl', 'wb'))
if __name__ == '__main__':
    if 'keep' not in sys.argv: picture(int(sys.argv[1]) if len(sys.argv) > 1 else 64)
    pieces()
