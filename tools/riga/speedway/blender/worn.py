"""What a meeting and a day of cars have made of the speedway's shale (Martin, 29 Dec 2026: "add speedway worn ideal line and gravel and sand thron out of the
csar tracks and perhaps some car tracks use blender if needed and go for realism"): the packed dark groove of the ideal line, single cars' wheel tracks that
wander off it and slide out of the bends, all of them as wide as a car's tyres (he, that night: "we are going around with cars and not motos"), the sand and gravel all of them throw out, lying in ridges beside the tracks, in fans on the outside of the
bends and against the fence, and the holes spun before the tapes. The whole oval is one height field on the course itself, 9 cm by 3 cm a point, lit in Blender
from where the game's sun stands, so a rut's light side is the right one all the way round.

  /tmp/bv/bin/python tools/riga/speedway/blender/worn.py [draft: its light guessed, not rendered] [fine: a computer's picture alone]
      -> public/data/riga/bake/speedway-worn.webp     4096 x 256: along the lap by 16 m out from the white strip. Red the light on the relief (0.5 flat ground), green how
                                                       packed and damp it is (0 dry sand), blue how much lies loose there
         public/data/riga/bake/speedway-loose.bin      stones and clods to lie there one by one (src/world/riga/speedloose.js): u16 along (1/65536 of the lap), u8 out (1/16 m), u8 kind and size
         public/data/riga/bake/speedway-ruts.bin       the same ground as a tyre feels it (src/world/riga/speedruts.js): 2048 x 128 heights of half a millimetre, gzip
  with `fine` (some minutes; the same tracks to the centimetre, twice as fine along and four times across, with crumbled edges and grooves of its own)
      -> public/data/riga/bake/speedway-worn-fine.bin  8192 x 1024 twice, grey (tools/sky/pack.py's way): the light, and how packed (`sharpen` in src/world/riga/speedway.js)
"""
import gzip
import json
import math
import os
import struct
import sys

import bpy
from mathutils import Vector
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
from scipy.optimize import minimize

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..', '..'))
BAKE = os.path.join(ROOT, 'public', 'data', 'riga', 'bake')
SW = json.load(open(os.path.join(ROOT, 'src', 'race', 'speedway.json')))
DRAFT = 'draft' in sys.argv
OUT_W = 16.0                                    # m across the picture, from the white strip out
FINE = 'fine' in sys.argv
S0, Q0 = 4096, 512; K = 2 if FINE else 1         # points along and across that the dice are thrown for: the same with `fine`, so its tracks are the same ones
S, Q = S0 * K, Q0 * K                            # the field's own
PS, PQ = (S, Q) if FINE else (4096, 256)         # the picture's
SUN_AZ, SUN_UP = 310, 20                        # src/world/sky.js, Riga's
GAIN = 2.4                                      # how much of the light's own contrast is kept: the game lays its sun and shade over it again, and a picture 6 cm a point has lost the sharpest of it
r = np.random.default_rng(1229)

P, L, R = (np.array(SW[k], float) for k in ('pts', 'L', 'R')); N = len(P); LEN = float(SW['length'])
wide = np.hypot(*(R - L).T); out = (R - L) / wide[:, None]
ds, dq = LEN / S, OUT_W / Q
u = np.arange(S) * N / S                         # course points along, as the mesh's rows count them
i0 = u.astype(int) % N; i1 = (i0 + 1) % N; f = (u - np.floor(u))
lerp = lambda a: a[i0] * (1 - f[:, None]) + a[i1] * f[:, None] if a.ndim == 2 else a[i0] * (1 - f) + a[i1] * f
W = lerp(wide)
q = (np.arange(Q) + .5) * dq
QQ = np.broadcast_to(q[:, None], (Q, S))
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))


def finer(a):
    """What was thrown for the coarse points at the field's own (along by a curve through them, across half way between)."""
    if K == 1: return a
    b = np.empty((a.shape[0], S), a.dtype); b[:, ::2] = a; b[:, 1::2] = (9 * (a + np.roll(a, -1, 1)) - np.roll(a, 1, 1) - np.roll(a, -2, 1)) / 16
    if a.shape[0] != Q0: return b
    e = np.concatenate([b[:1], b, b[-1:]]); o = np.empty((Q, S), a.dtype); o[::2] = .75 * b + .25 * e[:-2]; o[1::2] = .75 * b + .25 * e[2:]
    return o


def smooth(along, across, seed=None):
    """Noise `along` by `across` metres, the lap's ends meeting; spread 1."""
    a = gaussian_filter((np.random.default_rng(seed) if seed else r).normal(size=(Q0, S0)).astype('f4'), (across / dq / K, along / ds / K), mode=('reflect', 'wrap'))
    return finer(a / a.std())


own = np.random.default_rng(77)
def small(along, across):
    """Noise finer than the coarse points have, for `fine` alone, from dice of its own; spread 1."""
    a = gaussian_filter(own.normal(size=(Q, S)).astype('f4'), (across / dq, along / ds), mode=('reflect', 'wrap'))
    return a / a.std()


def sway(m, n=1):
    """A slow wander along the lap, m metres long; spread 1."""
    a = gaussian_filter(r.normal(size=(n, S0)), (0, m / ds / K), mode='wrap')
    return finer(a / a.std(axis=1, keepdims=True))


# ---- the ideal line: the least bent way round between the strip and the fence, a car's width off each
def line(inn, fence):
    lo, hi = np.full(N, inn), wide - fence
    D = lambda c: np.roll(c, -1, 0) - 2 * c + np.roll(c, 1, 0)
    def cost(c):
        p = L + out * c[:, None]; d = D(p); g = 2 * (D(d) * out).sum(1)
        return (d ** 2).sum() * 1e3, g * 1e3
    return minimize(cost, (lo + hi) / 2, jac=True, method='L-BFGS-B', bounds=list(zip(lo, hi)), options=dict(maxiter=20000, maxfun=20000, ftol=1e-14)).x


even = lambda c, k: gaussian_filter(c, k, mode='wrap')
ideal = even(line(1.35, 1.7), 3)
way = lerp(ideal)
mid = L + out * ideal[:, None]; a = np.roll(mid, -4, 0) - mid; b = mid - np.roll(mid, 4, 0)
bend = np.clip(-(np.arctan2(a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0], (a * b).sum(1))) / 4 * -1, None, None); bend = lerp(even(np.abs(bend), 5)); bend = np.clip(bend / np.percentile(bend, 90), 0, 1)
print('the line lies', ideal.min().round(1), 'to', ideal.max().round(1), 'm out; bend', [round(float(bend[int(k * S / 8)]), 2) for k in range(8)])

high = np.zeros((Q, S), 'f4'); pack = np.zeros((Q, S), 'f4'); loose = np.zeros((Q, S), 'f4')


crumb = small(.09, .024) if FINE else None         # (what is crumbled off a track's edge)
groove = small(.9, .013) if FINE else None         # (the fine lines a tyre draws along its way)


def track(c, w, deep, throw, much, soft=.03, side=0):
    """One tyre's way: its middle c (m out, a value along), width w, how deep, how much lies thrown up beside it, how much of it there is along (0 to 1)."""
    lo, hi = max(0, int((c.min() - 1) / dq)), min(Q, int((c.max() + 1) / dq) + 1)
    if hi <= lo: return
    d = QQ[lo:hi] - c[None]; e = np.abs(d) - w / 2
    if FINE: e = e + .006 * crumb[lo:hi]; soft = soft * .6
    inn = step(soft, -soft, e) * much; rim = np.exp(-((e - .05) / .055) ** 2) * (d * side > -.02 if side else 1) * much
    high[lo:hi] += (-deep * inn + throw * rim).astype('f4')
    pack[lo:hi] = np.maximum(pack[lo:hi], (inn * min(1, deep / .012)).astype('f4'))
    loose[lo:hi] = np.maximum(loose[lo:hi] * (1 - .8 * inn), (rim * min(1, throw / .012)).astype('f4'))


# ---- the groove: where nearly all of them go, two wheels' width of it, broken where the drag last went over
patchy = lambda m, lo=.25: np.clip(.62 + .4 * sway(m)[0], lo, 1)
d = QQ - (way + .12 * sway(14)[0])[None]
band = np.exp(-(np.abs(d) / 1.25) ** 3) * (.72 + .28 * patchy(9)) ; wheels = np.exp(-((np.abs(d) - .76) / .34) ** 2)
worn = np.clip(.55 * band + .5 * wheels * patchy(6), 0, 1)
worn *= np.clip(1 + .16 * smooth(1.1, .12) + .12 * smooth(.35, .05), .3, 1.4)
high -= (.016 * wheels * band + .012 * band).astype('f4')
pack = np.clip(worn, 0, 1).astype('f4')
# the riders' own band further out round the bends: broader, fainter
ride = way + (1.6 + 1.7 * np.clip(bend, 0, 1)); d2 = QQ - ride[None]
pack = np.maximum(pack, .34 * np.exp(-(d2 / 1.5) ** 2) * (.4 + .6 * bend[None]) * np.clip(.8 + .3 * smooth(2.2, .15), .2, 1.3)).astype('f4')

# ---- what is thrown out: past the line's outer side, in the bends the most, in ridges that come and go; a shelf of it against the fence, dry sand swept in to the strip
o = QQ - way[None] - 1.15
ridge = sum(k * np.exp(-((o - m - .22 * sway(7)[0][None]) / w) ** 2) * np.clip(.6 + .6 * sway(8)[0], 0, 1.5)[None] for m, w, k in ((.35, .28, 1.0), (1.3, .36, .75), (2.6, .5, .7), (4.2, .6, .5)))
heap = ridge * (.5 + .75 * bend[None]) * np.clip(.9 + .35 * smooth(.5, .09), .1, 1.8)
high += (.036 * heap).astype('f4'); loose = np.maximum(loose, np.clip(heap, 0, 1)).astype('f4')
berm = step(1.5, .05, W[None] - QQ) * np.clip(.75 + .35 * sway(11)[0], .3, 1.3)[None]
high += (.075 * berm ** 1.6).astype('f4'); loose = np.maximum(loose, .85 * berm).astype('f4')
strip = step(1.0, .1, QQ) * np.clip(.45 + .4 * sway(10)[0], 0, 1)[None] * np.clip(.9 + .25 * smooth(.6, .12), .2, 1.4)
high += (.012 * strip).astype('f4'); loose = np.maximum(loose, .55 * strip).astype('f4')
# fans: the spray itself, fine streaks away from the track, on and outwards, thinning as they go
AL = np.broadcast_to(np.arange(S)[None], (Q, S)); fan = smooth(.10, .10, 7)
shear = 1.9                                      # m on for each metre out
lines = np.zeros((Q, S), 'f4')
streak = gaussian_filter(np.random.default_rng(8).normal(size=(Q0, S0)).astype('f4'), (.55 / dq / K, .05 / ds / K), mode=('reflect', 'wrap')); streak = finer(streak / streak.std())
for k in range(Q): lines[k] = np.roll(streak[k], int(q[k] * shear / ds))
# (four times as fine they stood as a comb across the tracks: fainter there)
fans = step(-.2, .5, o) * step(5.2, .6, o) * (.35 + .75 * bend[None]) * np.clip(.6 + .5 * sway(5)[0], 0, 1.4)[None]
high += ((.002 if FINE else .007) * fans * lines).astype('f4'); loose = np.maximum(loose, np.clip(.55 * fans * (.45 + .5 * lines), 0, .9)).astype('f4')

# ---- single cars and riders over all that
HALF = .76
for k in range(44):             # a car on its way round: near the line, wider now and then, four tyres where its tail hangs out
    off = r.normal(0, .55) + (.5 + .45 * r.random()) * sway(26 + 30 * r.random())[0] + (r.random() < .45) * r.uniform(.8, 4.5) * np.clip(bend, 0, 1)
    c = np.clip(way + off, .5, W - .55); there = step(.35, 1.0, sway(17)[0] + r.uniform(-.15, .75)) * patchy(2.2, .1)
    if r.random() < .22: c = np.clip(way + (r.uniform(1.4, W.min() - 1.4) - way) * step(.55, .15, bend) + off * .4, .6, W - .55)      # (the odd one down the straights' inside)
    slide = np.clip(sway(20)[0] - .1 + .5 * bend, 0, 1.6) * r.uniform(.15, .75)
    deep, throw = r.uniform(.004, .013), r.uniform(.005, .016)
    for s in (-1, 1):
        track(c + s * HALF, r.uniform(.23, .30), deep, throw, there, side=0)
        if slide.max() > .25: track(np.minimum(c + s * HALF + slide, W - .2), .28 + .10 * r.random(), deep * 1.3, throw * 1.6, there * step(.12, .4, slide), side=1)
for k in range(30):             # and those who take the bends wide, out to the fence: both tyres of a side show where the tail hangs out, or one pair
    c = np.clip(way + r.uniform(-1.4, 1.2) + (.3 + r.random() * 8.0) * np.clip(bend, 0, 1) * (.8 + .25 * sway(24)[0]) + .3 * sway(9)[0] + (r.uniform(1.4, 9.0) - way) * step(.6, .1, bend) * r.uniform(0, .9), 1.15, W - r.uniform(1.15, 1.6))
    deep, throw, there, w = r.uniform(.005, .014), r.uniform(.006, .016), step(.1, .9, sway(12)[0] + r.uniform(-.2, .6)), r.uniform(.24, .33)
    for s in (-1, 1): track(c + s * HALF, w, deep * r.uniform(.7, 1), throw, there, side=1)
# slides that end: a car's four tyres swept out of the bend's way, short and deep, the heap where they stopped
for k in range(15):
    at = int(r.choice(S0, p=(bend[::K] + .02) / (bend[::K] + .02).sum())) * K; n = int(r.uniform(9, 22) / ds); t = (np.arange(S) - at) % S / n; on = step(0, .35, t) * step(1.0, .8, t) * r.uniform(.45, .9)
    go = r.uniform(1.2, 3.4) * np.clip(t, 0, 1) ** 2.2
    for s, w in ((-.8, 0), (.75, 0), (-.8, .9), (.75, .9)):
        c = np.minimum(way + r.normal(0, .15) + s + go + w * np.clip(t * 2, 0, 1), W - .3)
        track(c, .27 + .16 * np.clip(t.mean(), 0, 1), .014, .024, on * np.clip(.8 + .3 * sway(1.5)[0], .2, 1), side=1)

# (the newest of what is thrown lies over the older tracks; and where all go, the rubbed ground shows through all of them)
again = np.clip(heap * np.clip(.75 + .45 * smooth(.8, .14), 0, 1.5) - .22, 0, 1)
high += (.018 * again).astype('f4'); loose = np.maximum(loose, again).astype('f4'); pack = (np.maximum(pack, .8 * worn) * (1 - .8 * again)).astype('f4')
loose = (loose * (1 - .45 * np.clip(worn * wheels * 1.6, 0, 1))).astype('f4')

# ---- before the tapes: four places, where the cars roll up out of the groove, spin a shallow hole and go. No two stand as far on or dug as hard, and each one's tracks come in from
# behind it and lead on, so nothing begins or ends straight across the track (Martin, 30 Dec 2026, of the band of thrown sand there was: "fairly sharp cut to the speedway tracks on the line")
F = int(SW['finish'] * S / N); st = np.random.default_rng(31)       # (dice of its own: the rest of the lap stays as it was thrown)
for k in range(4):
    c0 = .4 + (k + .5) * (W[F] - .9) / 4
    for j in range(3):
        c1 = np.clip(c0 + r.normal(0, .25), 1.2, W[F] - 1.3); r.uniform(); long = r.uniform(.4, .75)
        back_, hard, turn, come = (.8, 2.6, 5.2)[j] + st.uniform(-.6, 1.6), st.uniform(.35, .9), st.uniform(24, 40), st.uniform(16, 34)
        at = F - int(back_ / ds); s = ((np.arange(S) - at + S // 2) % S - S // 2) * ds
        for h_ in (-HALF, HALF):                 # (a car's two driven tyres)
            c = c1 + h_; to = way + h_ - c; there = np.where(s > 0, step(turn, turn * .3, s), step(-come, -come * .35, s) * .8) * np.clip(.8 + .3 * sway(3)[0], .25, 1)
            way_ = np.clip(c + to * np.where(s > 0, step(0, 34, s), step(-2, -come - 8, s)), .4, W - .4); dd = QQ - way_[None]
            hole = hard * np.exp(-(dd / .19) ** 4 - (np.abs(s)[None] / (long * np.where(s > 0, 3.2, 1.3))) ** 2)
            back = .55 * hard * np.exp(-(dd / (.20 + .10 * np.clip(-s[None], 0, 4))) ** 2) * (step(-.2, -.9, s) * step(-3.6 - 1.6 * long, -1.2, s))[None] * np.clip(.35 + .75 * smooth(.35, .10), 0, 1.3)
            track(way_, .26, .009, .009, there, side=0)
            high += (-.018 * hole + .012 * back).astype('f4'); pack = np.maximum(pack, hole).astype('f4'); loose = np.maximum(loose * (1 - hole), back).astype('f4')

# ---- the stuff itself: loose ground is lumpy, packed ground is smooth with fine lines along it
clods = np.clip(smooth(.09, .035) - 1.1, 0, 1.8)
high += (loose * (.0045 * smooth(.09, .035) + .012 * clods) + (1 - .8 * pack) * .0022 * smooth(.12, .05) + pack * .0016 * smooth(1.2, .035)).astype('f4')
if FINE:                                         # (crumbs and small stones of 3 to 6 cm where it lies loose, fine lines where it is packed)
    lump = np.clip(small(.035, .017) - 1.2, 0, 1.6)
    high += (loose * (.0010 * crumb + .006 * lump) + (1 - loose) * (.0004 * crumb + .003 * np.clip(lump - .7, 0, 1)) + pack * .0005 * groove).astype('f4')
    pack = np.clip(pack * (1 + .09 * groove + .05 * crumb), 0, 1).astype('f4')
high = np.where(QQ > W[None] + .1, high[np.clip(((W + .1) / dq).astype(int), 0, Q - 1), np.arange(S)][None], high).astype('f4')
# (the ground between: here a little damper, there dusted over)
broad = np.clip(.13 + .10 * smooth(3.4, .8) + .05 * smooth(.7, .25), 0, .5)
pack = np.clip(np.maximum(pack, broad + .75 * pack) - .55 * loose, 0, 1)

# ---- lit where it lies: the lap in the world, its heights the field's own, a picture laid out along it
C0, OO = lerp(L), lerp(out)
az, up = math.radians(SUN_AZ), math.radians(SUN_UP)      # (the game: x sin, z -cos; Blender's y is -z)
if DRAFT:                                        # (a guess by the slopes alone, in seconds)
    tx, tz = np.gradient(C0[:, 0], ds), np.gradient(C0[:, 1], ds); gq, gs = np.gradient(high, dq, ds)
    toq, tos = OO[:, 0] * math.sin(az) - OO[:, 1] * math.cos(az), tx * math.sin(az) - tz * math.cos(az)
    lit = .55 + 1.02 * np.clip(math.sin(up) - math.cos(up) * (gq * toq[None] + gs * tos[None]), 0, None) / np.sqrt(1 + gq ** 2 + gs ** 2)
    light = lit.reshape(PQ, Q // PQ, PS, 1).mean((1, 3)) * .5
else:
    # (a stretch of the lap at a time, each with some of its neighbours round it for the shade they throw)
    def stretch(a, b, pad):
        SP = np.arange(a - pad, b + pad + 1) % S; n = len(SP); X = C0[SP, 0][None] + OO[SP, 0][None] * q[:, None]; Y = -(C0[SP, 1][None] + OO[SP, 1][None] * q[:, None])
        cx, cy = X.mean(), Y.mean(); H = high[:, SP]; wide_, tall_ = (b - a) * PS // S, PQ
        bpy.ops.wm.read_factory_settings(use_empty=True)
        me = bpy.data.meshes.new('worn'); me.vertices.add(Q * n); me.vertices.foreach_set('co', np.stack([X - cx, Y - cy, H], -1).astype('f4').ravel())
        v = (np.arange(Q - 1)[:, None] * n + np.arange(n - 1)[None]).ravel(); quad = np.stack([v, v + n, v + n + 1, v + 1], -1)
        me.loops.add(quad.size); me.loops.foreach_set('vertex_index', quad.ravel().astype('i4')); me.polygons.add(len(quad)); me.polygons.foreach_set('loop_start', np.arange(len(quad), dtype='i4') * 4); me.update()
        uu = np.broadcast_to((np.arange(n) - pad) / (b - a), (Q, n)); vv = np.broadcast_to((q / OUT_W)[:, None], (Q, n)); uv = np.stack([uu, vv], -1).reshape(-1, 2)
        me.uv_layers.new(name='uv').data.foreach_set('uv', uv[quad.ravel()].astype('f4').ravel())
        if me.polygons[0].normal.z < 0: me.flip_normals()
        me.polygons.foreach_set('use_smooth', np.ones(len(quad), bool)); me.update()
        m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; b_ = nt.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (.5, .5, .5, 1); b_.inputs['Roughness'].default_value = 1; b_.inputs['Specular IOR Level'].default_value = 0
        img = bpy.data.images.new('b', wide_, tall_, float_buffer=True); img.colorspace_settings.name = 'Non-Color'; t = nt.nodes.new('ShaderNodeTexImage'); t.image = img; nt.nodes.active = t; me.materials.append(m)
        sc = bpy.context.scene; ob = bpy.data.objects.new('worn', me); sc.collection.objects.link(ob)
        sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 96; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 1
        w = bpy.data.worlds.new('w'); w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; sc.world = w
        s = bpy.data.lights.new('s', 'SUN'); s.energy = 3.2; s.angle = .12; so = bpy.data.objects.new('s', s); sc.collection.objects.link(so)
        so.rotation_euler = Vector((math.sin(az) * math.cos(up), math.cos(az) * math.cos(up), math.sin(up))).to_track_quat('Z', 'Y').to_euler()
        bpy.context.view_layer.objects.active = ob; ob.select_set(True)
        bpy.ops.object.bake(type='COMBINED', margin=4 if not pad else 0)
        px = np.empty(wide_ * tall_ * 4, 'f4'); img.pixels.foreach_get(px); return px.reshape(tall_, wide_, 4)[..., 0]
    many = 8 if FINE else 1
    light = np.concatenate([stretch(k * S // many, (k + 1) * S // many, 24 if FINE else 0) for k in range(many)], 1)
    if FINE:                                     # (the first and last half point lie past the outermost corners)
        light[0], light[-1] = light[1], light[-2]
print('light', light.mean().round(3), light.std().round(3), light.min().round(3), light.max().round(3))
half = np.median(light); g = np.clip(.5 * (light / half) ** GAIN, 0, 1)

if FINE:
    if not DRAFT: np.save('/tmp/worn-fine.npy', np.stack([light, pack]).astype('f2'))
    sys.path.insert(0, os.path.join(ROOT, 'tools', 'sky')); import pack as skypack
    v = {k: skypack.webp((np.clip(a, 0, 1) * 255 + .5).astype('uint8'), 78) for k, a in (('light', g), ('packed', pack))}
    head = json.dumps({'pics': [[k, len(b)] for k, b in v.items()], 'pairs': [['worn', 'light', 'packed']], 'info': None}, separators=(',', ':')).encode()
    with open(os.path.join(BAKE, 'speedway-worn-fine.bin'), 'wb') as o_: o_.write(struct.pack('<I', len(head)) + head + b''.join(v.values()))
    print('speedway-worn-fine.bin', os.path.getsize(os.path.join(BAKE, 'speedway-worn-fine.bin')) // 1024, 'KB')
    sys.exit()

shrink = lambda a: a.reshape(PQ, Q // PQ, PS, S // PS).mean((1, 3))
pic = np.stack([g, np.clip(shrink(pack), 0, 1), np.clip(shrink(loose), 0, 1)], -1)
Image.fromarray((pic * 255 + .5).astype('uint8')).save(os.path.join(BAKE, 'speedway-worn.webp'), quality=90, method=6)       # (its first row the strip's side)

# ---- as the wheels feel it: evened over a tyre's own foot, so every edge is as soft as sand's, and pressed together, 5 cm from the deepest to the highest; all of it over 0, let out to nothing at the strip (what is drawn may not sink under the map's ground)
foot = gaussian_filter(high, (.06 / dq, .16 / ds), mode=('nearest', 'wrap')).reshape(128, Q // 128, 2048, S // 2048).mean((1, 3))
qf = (np.arange(128) + .5) * OUT_W / 128; felt = .026 * (1 + np.tanh((foot - np.median(foot)) / .045)) * step(0, .7, qf)[:, None]
print('ruts: mean %.1f mm, spread %.1f, most %.1f' % tuple(1000 * v for v in (felt.mean(), felt.std(), felt.max())))
with open(os.path.join(BAKE, 'speedway-ruts.bin'), 'wb') as o_: o_.write(gzip.compress((felt * 2000 + .5).astype('u1').tobytes(), 9, mtime=0))

# ---- the coarse ones, one by one: where it lies loose, most in the ridges
keep = (QQ > .35) & (QQ < W[None] - .12); p = np.where(keep, np.clip(loose - .22, 0, 1) ** 1.6 + .004 * (1 - pack), 0).astype('f8'); p /= p.sum()
MANY = 11000; got = r.choice(p.size, MANY, replace=False, p=p.ravel()); qi, si = np.divmod(got, S)
kind = r.choice(4, MANY, p=(.44, .20, .06, .30)); size = np.clip((r.random(MANY) ** 2.4 * 63), 0, 63).astype(int)          # stone, pebble, clod, soil
row = np.zeros(MANY, np.dtype([('s', '<u2'), ('q', 'u1'), ('k', 'u1')])); row['s'] = ((si + r.random(MANY)) / S * 65536) % 65536; row['q'] = np.clip((q[qi] + (r.random(MANY) - .5) * .06) * 16, 0, 255); row['k'] = kind * 64 + size
row.tofile(os.path.join(BAKE, 'speedway-loose.bin'))
for n_ in ('speedway-worn.webp', 'speedway-ruts.bin', 'speedway-loose.bin'): print(n_, os.path.getsize(os.path.join(BAKE, n_)) // 1024, 'KB')
