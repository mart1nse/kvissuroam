# the one small picture: the cockpit's leather, cloth and carpet with the soft shade of the open sky in them (Cycles), and at its foot the
# plate, the lamps' glass and a dial. Writes trim.pkl (every piece with its place in the picture) and p356.webp
import bpy, pickle, sys, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from cyc import add, mat
S, FOOT, SS = 512, 76, 2                                            # (the picture's side, the drawn strip at its foot, texels a side worked out for one)
COL = {'leather': (128, 74, 44), 'card': (122, 70, 41), 'seat': (134, 78, 46), 'carpet': (62, 52, 46), 'cloth': (190, 166, 130), 'pad': (38, 37, 38), 'dash': (39, 50, 94)}
SIZE = {'carpet': .55, 'pad': .8, 'dash': .8, 'cloth': .95, 'seat': 1.15}
def load(): return [pickle.load(open(f, 'rb')) for f in ('body.pkl', 'parts.pkl', 'inside.pkl')]
def unwrap(own):
    """each piece laid flat (Blender's smart projection), all in one square"""
    obs = []
    for i, p in enumerate(own): o = add(f't{i}', p.V * SIZE.get(p.mat[5:], 1), p.F, None, bpy.data.materials.get('m') or mat('m', (1, 1, 1))); o.data.uv_layers.new(name='u'); obs.append(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in obs: o.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=np.radians(62), island_margin=.006, area_weight=.6, correct_aspect=False, scale_to_bounds=False)
    bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.uv.pack_islands(margin=.006, rotate=True, shape_method='CONCAVE'); bpy.ops.object.mode_set(mode='OBJECT'); out = []
    for o in obs: u = np.zeros(len(o.data.loops) * 2); o.data.uv_layers['u'].data.foreach_get('uv', u); out.append(u.reshape(-1, 3, 2))
    hi = max(u.max() for u in out); lo = min(u.min() for u in out); print('uv', lo, hi); k = 1 - FOOT / S
    for o in obs: bpy.data.objects.remove(o)
    return [np.stack([u[..., 0], u[..., 1] * k + FOOT / S], -1) for u in out]
def split(p, uv):
    """corners made anew where two triangles lay them at different places in the picture"""
    seen, V, N, U, F = {}, [], [], [], np.zeros_like(p.F)
    for f in range(len(p.F)):
        for c in range(3):
            v = p.F[f, c]; k = (v, *np.round(uv[f, c] * 4096).astype(int))
            if k not in seen: seen[k] = len(V); V.append(p.V[v]); N.append(p.N[v]); U.append(uv[f, c])
            F[f, c] = seen[k]
    p.V, p.N, p.uv, p.F = np.array(V), np.array(N), np.array(U), F
def texels(own, n):
    """which piece and which spot of it each texel shows"""
    who = np.full((n, n), -1); X = np.zeros((n, n, 3)); M = np.zeros((n, n, 3))
    for k, p in enumerate(own):
        for f in p.F:
            t = p.uv[f] * n - .5; lo = np.maximum(np.floor(t.min(0)).astype(int), 0); hi = np.minimum(np.ceil(t.max(0)).astype(int) + 1, n); x, y = np.meshgrid(np.arange(lo[0], hi[0]), np.arange(lo[1], hi[1])); e = t[1:] - t[0]; d = e[0, 0] * e[1, 1] - e[0, 1] * e[1, 0]
            if abs(d) < 1e-9: continue
            a, b = x - t[0, 0], y - t[0, 1]; u = (a * e[1, 1] - b * e[1, 0]) / d; v = (b * e[0, 0] - a * e[0, 1]) / d; m = (u > -.02) & (v > -.02) & (u + v < 1.02); w = np.stack([1 - u - v, u, v], -1)[m]; who[y[m], x[m]] = k; X[y[m], x[m]] = w @ p.V[f]; M[y[m], x[m]] = w @ p.N[f]
    return who, X, M
def shade(all_, own, n):
    """the light an open grey sky sends to each spot"""
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 48; sc.cycles.max_bounces = 3; sc.cycles.use_denoising = False
    W = bpy.data.worlds.new('w'); sc.world = W; W.use_nodes = True; W.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); im = bpy.data.images.new('b', n, n, float_buffer=True, is_data=True); g = mat('g', (.35, .3, .27), 1); M = {}
    t = g.node_tree.nodes.new('ShaderNodeTexImage'); t.image = im; g.node_tree.nodes.active = t; sel = []; ids = {id(p) for p in own}; r = mat('r', (.3, .3, .3), 1)
    for i, p in enumerate(all_):
        if p.mat == 'glass' or not len(p.F): continue
        o = add(f'o{i}', p.V, p.F, p.N, g if id(p) in ids else r)
        if id(p) in ids: l = o.data.uv_layers.new(name='u'); l.data.foreach_set('uv', p.uv[p.F].astype(np.float32).ravel()); sel.append(o)
    bpy.ops.mesh.primitive_plane_add(size=40); bpy.context.object.data.materials.append(r); bpy.ops.object.select_all(action='DESELECT')
    for o in sel: o.select_set(True)
    bpy.context.view_layer.objects.active = sel[0]; sc.render.bake.margin = 6; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=6); px = np.zeros(n * n * 4, np.float32); im.pixels.foreach_get(px); return px.reshape(n, n, 4)[..., 0]
def noise(X, s, seed=0):
    """a smooth value noise of the place, 0 to 1, its grain s metres"""
    P = X / s + seed * 17.3; i = np.floor(P).astype(np.int64); f = P - i; f = f * f * (3 - 2 * f); out = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): h = (i[..., 0] + a) * 73856093 ^ (i[..., 1] + b) * 19349663 ^ (i[..., 2] + c) * 83492791; h = ((h ^ (h >> 13)) * 1274126177 & 0xffff) / 65535; out = out + h * np.abs(1 - a - f[..., 0]) * np.abs(1 - b - f[..., 1]) * np.abs(1 - c - f[..., 2])
    return out
def paint(own, who, X, N, L):
    n = len(who); C = np.zeros((n, n, 3)); names = [p.mat[5:] for p in own]; m1, m2 = noise(X, .16), noise(X, .035, 1); ss = lambda a, b, x: np.clip((x - a) / (b - a), 0, 1) ** 2 * (3 - 2 * np.clip((x - a) / (b - a), 0, 1))
    for k, nm in enumerate(names):
        m = who == k; c = np.array(COL[nm], float) / 255; x = X[m]; f = 1 + .10 * (m1[m] - .5) + .06 * (m2[m] - .5)
        if nm in ('seat',):                                     # (pleats up the middle, a plain border round them, worn paler where one sits)
            dx = np.abs(x[:, 0] - .335); inn = ss(.185, .178, dx); g = np.abs(((x[:, 0] - .335) / .030 + .5) % 1 - .5) * 2; f = f * (1 - .30 * inn * ss(.72, 1., g)) * (1 + .10 * inn * ss(.7, 0, g)) * (1 - .30 * ss(.0045, 0, np.abs(dx - .182))) * (1 + .10 * ss(.16, 0, dx))
        if nm in ('leather', 'card'): f = f * (1 - .16 * ss(.62, .50, x[:, 1])) * (1 + .08 * (noise(x, .012, 3) - .5))
        if nm == 'card': f = f * (1 - .32 * ss(.004, 0, np.abs(x[:, 1] - .735))) * (1 - .30 * ss(.004, 0, np.abs(x[:, 1] - .555)))
        if nm == 'carpet': f = f * (1 + .30 * (noise(x, .009, 4) - .5) + .16 * (m1[m] - .5))
        if nm == 'cloth': f = f * (1 + .05 * (noise(x, .006, 5) - .5)) * (1 - .10 * ss(.5, 0, N[m][:, 1]))
        if nm == 'pad': f = f * (1 + .14 * (noise(x, .008, 6) - .5))
        l = np.clip(L[m] / .92, 0, 1.05) ** .8; C[m] = c * (f * (.42 + .58 * l))[:, None]
    return np.clip(C, 0, 1)
def spread(C, ok, n=10):
    """the colours carried out past the pieces' edges, so nothing of the ground shows in the small levels"""
    C, ok = C.copy(), ok.copy()
    for _ in range(n):
        s = np.zeros_like(C); w = np.zeros(ok.shape)
        for a, b in ((0, 1), (0, -1), (1, 0), (-1, 0)): q = np.roll(ok, (a, b), (0, 1)); s += np.roll(C, (a, b), (0, 1)) * q[..., None]; w += q
        m = ~ok & (w > 0); C[m] = s[m] / w[m][:, None]; ok |= m
    C[~ok] = C[ok].mean(0); return C
def foot():
    """the strip along the picture's foot: a plate no car can have, a lamp's fluted glass, a dial"""
    q = 4; im = Image.new('RGB', (S * q, FOOT * q), (30, 30, 32)); d = ImageDraw.Draw(im); f = lambda s: ImageFont.truetype('/usr/share/fonts/truetype/freefont/FreeSansBold.ttf', s * q)
    d.rounded_rectangle((2 * q, 2 * q, 332 * q, 74 * q), 8 * q, fill=(196, 194, 186)); d.rounded_rectangle((5 * q, 5 * q, 329 * q, 71 * q), 6 * q, fill=(20, 20, 22)); d.text((167 * q, 38 * q), '0 - 356', fill=(222, 220, 210), font=f(58), anchor='mm')
    y, x = np.mgrid[0:FOOT * q, 0:FOOT * q] / q - FOOT / 2 + .5 / q; r = np.hypot(x, y) / 37; v = 196 + 46 * np.exp(-((x + 7) ** 2 + (y + 9) ** 2) / 260) - 78 * np.clip((r - .55) / .45, 0, 1) ** 1.6; v = v * (1 - .13 * (np.abs((x / 5.2 + .5) % 1 - .5) < .10)) * (1 - .10 * (np.abs(np.abs(y + 1) - 12) < .8)); v = np.where(r < .15, v * .82, v); lamp = np.clip(np.stack([v * .97, v, v * 1.02], -1), 0, 255).astype(np.uint8); im.paste(Image.fromarray(lamp), (336 * q, 0))
    c = (451 * q, 38 * q); d.rectangle((413 * q, 0, 490 * q, FOOT * q), fill=(17, 18, 18)); d.ellipse((c[0] - 36 * q, c[1] - 36 * q, c[0] + 36 * q, c[1] + 36 * q), fill=(17, 19, 18))
    for i in range(25):
        a = np.radians(135 + 270 * i / 24); l = 27 if i % 4 == 0 else 30; d.line([(c[0] + np.cos(a) * k * q, c[1] + np.sin(a) * k * q) for k in (l, 34)], fill=(150, 190, 140), width=(2 if i % 4 == 0 else 1) * q)
    a = np.radians(150); d.line([c, (c[0] + np.cos(a) * 28 * q, c[1] + np.sin(a) * 28 * q)], fill=(205, 120, 60), width=2 * q); d.ellipse((c[0] - 4 * q, c[1] - 4 * q, c[0] + 4 * q, c[1] + 4 * q), fill=(60, 60, 58)); return im.resize((S, FOOT), Image.LANCZOS)
def cellUV(p, x0):
    """a round piece laid over its drawing: seen from outside, upright"""
    c = p.V.mean(0); n = p.N.mean(0); n = n / np.linalg.norm(n); r = np.cross([0, 1, 0], n); r = r / np.linalg.norm(r); up = np.cross(n, r); d = p.V - c; R = np.abs(d @ np.stack([r, up], 1)).max(); a = d @ r / R; b = d @ up / R; p.uv = np.stack([(x0 + 38 + a * 36.5) / S, (38 + b * 36.5) / S], 1)
if __name__ == '__main__':
    bpy.ops.wm.read_factory_settings(use_empty=True); sets = load(); all_ = [p for s in sets for p in s]; import backs; Q = backs.turn(all_); backs.tell(Q); own = [p for p in all_ if p.mat.startswith('trim:') and not hasattr(p, 'src')]
    for p, uv in zip(own, unwrap(own)): split(p, uv)
    for p in all_:
        if hasattr(p, 'src') and p.mat.startswith('trim:'): q = p.src; p.V, p.N, p.F, p.uv = q.V * [-1, 1, 1], q.N * [-1, 1, 1], q.F[:, ::-1], q.uv
        if p.mat == 'art:lamp': cellUV(p, 336)
        if p.mat == 'art:dial': cellUV(p, 413)
        if p.mat == 'art:plate': p.uv = np.stack([(2 + p.uv[:, 0] * 330) / S, (2 + p.uv[:, 1] * 72) / S], 1)
    n = S * SS; who, X, N = texels(own, n); print('filled', (who >= 0).mean()); L = shade(all_, own, n); C = spread(paint(own, who, X, N, L), who >= 0, 12)[::-1]
    im = Image.fromarray((C * 255).astype(np.uint8)).resize((S, S), Image.BOX); im.paste(foot(), (0, S - FOOT)); im.save('p356.webp', quality=88, method=6); im.save('p356.png'); pickle.dump(all_, open('trim.pkl', 'wb')); import os; print('picture', os.path.getsize('p356.webp'))
