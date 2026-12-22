#!/usr/bin/env python3
"""The ground photo round the Ahvenisto circuit as a guide to what lies where, not as a picture: no shadows in it, no pixels.

Martin, 22 Dec 2026: "ahvenisto map layer that is taken from ortho has a lot painted in shades on the photo itself. some
parts are very dark, but in our game the sun is from another angle ... i think we should remove the darkess from the map
layer", then "the general grass paint is seens threw to an extent as it is so low resultion pohoto from the air, then it
makes the sceenery and grass a bit square-y ... lets perhaps use the ortophoto more of an indication of what is there ,but
add soem more realistic layering on it (of course all the grass and wood litter and 3d grass - everything on that end
looks perfect)".

The photo has half a metre a pixel and was flown in a low afternoon sun, so the woods' shadows lie over the track and the
grass, near black and navy. What this does, once, to the tiles within REACH m of the lap's box (nothing at run time):
- open ground takes the photo's colour where the photo shows it lit, evened over a metre and a half (so no pixel of it is
  seen; the game's own litter, blades and grain are the detail), and in a shadow the colour of the lit ground nearest to
  it, with the lit ground's own unevenness made up from noise;
- grey in the photo where the map has grass (a tarmac's crumbled edge, a car, a roof) is left out the same way, so an
  apron's edge is the painted one alone;
- under the crowns, where the photo shows the crowns from above, a wood's floor;
- tarmac keeps the photo, its shadows lifted the same way.
Then `node tools/bake/ortho-ktx2.mjs public/data/hml/ortho` packs the tiles again, and ahvenisto-grass.py takes the blades'
colours from the new ground.

  python3 tools/fin/ahvenisto-photo.py [--dry dir] [--from dir]    (after tools/fin/bake.py and ahvenisto-aprons.py; refuses
      a second run: meta.json `ortho.calm`; --from: the tiles as the bake wrote them, kept in another folder)
"""
import gzip, json, os, struct, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import YARD

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
HML = os.path.join(ROOT, 'public/data/hml')
arg = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
dry, SRC = arg('--dry'), arg('--from') or f'{HML}/ortho'
raw_meta = open(f'{HML}/meta.json').read(); meta = json.loads(raw_meta)
if meta['ortho'].get('calm') and not dry and not arg('--from'):
    sys.exit('already done (meta.json ortho.calm): give the bake\'s own tiles with --from')
FULL, REACH = 70.0, 140.0          # m past the lap's box: whole, and none
R = 0.5                            # m a cell
TUFT = 0.2                         # how uneven the grass is from tuft to tuft (its brightness, one part in five)
LM = np.array([0.2126, 0.7152, 0.0722], 'float32')
G0, SIZE = meta['sector']['grid0'], meta['sector']['size']
PER = {(a, b): n for a, b, n in meta['sector']['list']}
pts = np.array(json.load(open(f'{ROOT}/src/race/ahvenisto.json'))['pts'])[:, :2]
bx0, bz0 = pts.min(0); bx1, bz1 = pts.max(0)
X0, Z0 = np.floor((np.array([bx0, bz0]) - REACH) / 8) * 8; X1, Z1 = np.ceil((np.array([bx1, bz1]) + REACH) / 8) * 8
W, H = int((X1 - X0) / R), int((Z1 - Z0) / R)
gx, gz = X0 + (np.arange(W) + 0.5) * R, Z0 + (np.arange(H) + 0.5) * R


def tiles():
    for (sx, sz), n in PER.items():
        t = SIZE / n
        for i in range(n):
            for j in range(n):
                x, z = G0 + sx * SIZE + i * t, G0 + sz * SIZE + j * t
                if x < X1 and x + t > X0 and z < Z1 and z + t > Z0: yield f'{sx}_{sz}_{i}_{j}.jpg', x, z, t


def rast(rings, holes=()):
    im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
    T = lambda ps: [((x - X0) / R - 0.5, (z - Z0) / R - 0.5) for x, z in ps]
    for o in rings: d.polygon(T(o), fill=1)
    for o in holes: d.polygon(T(o), fill=0)
    return np.array(im) > 0


# ---- the photo and the map over the box
img = np.zeros((H, W, 3), 'uint8')
for f, x, z, t in tiles():
    a = cv2.cvtColor(cv2.imread(f'{SRC}/{f}'), cv2.COLOR_BGR2RGB)
    a = cv2.resize(a, (int(t / R),) * 2, interpolation=cv2.INTER_AREA if t / R < a.shape[0] else cv2.INTER_CUBIC)
    c, r = int((x - X0) / R), int((z - Z0) / R)
    c0, r0, c1, r1 = max(0, c), max(0, r), min(W, c + a.shape[1]), min(H, r + a.shape[0])
    img[r0:r1, c0:c1] = a[r0 - r:r1 - r, c0 - c:c1 - c]
surf = np.zeros((H, W), 'uint8'); trees = []
for (sx, sz) in PER:
    x, z = G0 + sx * SIZE, G0 + sz * SIZE
    if not (x < X1 and x + SIZE > X0 and z < Z1 and z + SIZE > Z0): continue
    raw = gzip.decompress(open(f'{HML}/sec/{sx}_{sz}.kvs', 'rb').read())
    hn, sn, dn, nv, nt = struct.unpack('<5I', raw[4:24]); o = 32 + hn * hn * 2
    s = np.repeat(np.repeat(np.frombuffer(raw, 'uint8', sn * sn, o).reshape(sn, sn), 2, 0), 2, 1)
    c, r = int((x - X0) / R), int((z - Z0) / R)
    c0, r0, c1, r1 = max(0, c), max(0, r), min(W, c + s.shape[1]), min(H, r + s.shape[0])
    surf[r0:r1, c0:c1] = s[r0 - r:r1 - r, c0 - c:c1 - c]
    trees.append(np.frombuffer(raw, '<f4', nt * 6, o + sn * sn + dn * dn + nv * 15).reshape(-1, 6))
trees = np.concatenate(trees)
V = json.load(open(f'{HML}/vectors.json')); S = json.load(open(f'{ROOT}/src/world/hml/ahvenisto-shape.json')); L_, R_ = S['L'], S['R']
lap = rast([[L_[i], L_[(i + 1) % len(L_)], R_[(i + 1) % len(L_)], R_[i]] for i in range(len(L_))])
near = [a for a in V['areas'] if min(p[0] for p in a['outer']) < X1 and max(p[0] for p in a['outer']) > X0 and min(p[1] for p in a['outer']) < Z1 and max(p[1] for p in a['outer']) > Z0]
paved = lap | (surf == 1)
for a in near: paved |= rast([a['outer']], a.get('holes', []))
water = ndi.binary_dilation(surf == 4, iterations=2)
hard = paved | (surf == 2)
im = Image.new('L', (W, H)); d = ImageDraw.Draw(im)
for x, y, z, h, c, k in trees:
    if X0 - 9 < x < X1 + 9 and Z0 - 9 < z < Z1 + 9:
        q = max(1.0, c * 0.5) + 0.6; d.ellipse([(x - q - X0) / R, (z - q - Z0) / R, (x + q - X0) / R, (z + q - Z0) / R], fill=1)
crown = np.array(im) > 0
wood = np.clip(cv2.GaussianBlur(ndi.binary_closing(crown, iterations=6).astype('float32'), (0, 0), 2.5 / R) * 1.25 - 0.15, 0, 1)

def disc_(m): n = int(m / R); y, x = np.mgrid[-n:n + 1, -n:n + 1]; return x * x + y * y <= n * n + 0.5


lin = (img.astype('float32') / 255) ** 2.2
lum = lin @ LM
mx, mn = lin.max(-1), lin.min(-1)
G = lambda v, m: cv2.GaussianBlur(v.astype('float32'), (0, 0), m / R, borderType=cv2.BORDER_REFLECT)


def lit_level(ok):                                       # how bright lit ground of this kind is round each place: the bright half's mean
    big = G(ok, 30); m = G(lum * ok, 30) / np.maximum(big, 1e-4)
    m = np.where(big > 0.01, m, np.median(lum[ok]))
    for _ in range(3):
        b = ok & (lum > 0.8 * m); g = G(b, 30); q = G(lum * b, 30) / np.maximum(g, 1e-5); m = np.where(g > 0.003, q, np.median(lum[b]))
    return m


# one kind of ground's colour everywhere from where the photo shows it lit: fine where there is enough of it, else from further off
def spread(ok, scales):
    out = None
    for m in scales[::-1]:
        g = G(ok, m); v = np.stack([G(lin[..., k] * ok, m) for k in range(3)], -1) / np.maximum(g, 1e-6)[..., None]
        if out is None: out = np.where(g[..., None] > 1e-4, v, np.median(lin[ok], 0)); conf = np.zeros_like(g); continue
        w = np.clip((g - 0.12) / 0.4, 0, 1); w = w * w * (3 - 2 * w)
        if m == scales[0]: conf = w
        out = out * (1 - w[..., None]) + v * w[..., None]
    return out, conf


# ---- open ground: lit, off the crowns, and not grey (tarmac's crumbs, cars, roofs, concrete)
opn = ~hard & ~water
grey = (mx - mn < 0.16 * mx) | (lin[..., 2] > lin[..., 1] * 1.02)
hall = (np.hypot(gx[None] - 172, gz[:, None] - 150) < 24)      # (the green hall's roof, pale: the model stands there)
own = opn & ~ndi.binary_dilation(hard, iterations=1) & ~crown & ~hall
lev = lit_level(own & ~grey & (lum > 0.02))
good = own & ~grey & (lum > 0.5 * lev) & (lum < 3.2 * lev)
good = ndi.binary_opening(good, iterations=1)
green = good & (lin[..., 1] > lin[..., 0] * 1.03) & (lin[..., 1] > lin[..., 2] * 1.2)
gl = lit_level(green); green &= lum < 1.7 * gl
# (bare ground in pieces of 40 m2 and more: less is a stem's gap, a stone, a hut's corner)
lb, n = ndi.label(ndi.binary_closing(good & ~green, iterations=2)); big = ndi.sum(good & ~green, lb, np.arange(1, n + 1)) * R * R
good &= green | ~ndi.binary_dilation(hard, disc_(3.0))   # (and a tarmac's dusty rim is no ground of its own: an apron stood in a pale glow)
good &= green | np.isin(lb, np.arange(1, n + 1)[big >= 40])
# (near by, whatever lies there, a sand cut or trodden earth too; what a shadow hides is filled from the grass alone)
coarse, _ = spread(green, [8.0, 20.0, 60.0])
sheet = np.median(lin[green & (lin[..., 1] > lin[..., 2] * 1.7)], 0); coarse = coarse * 0.7 + sheet * 0.3
g1 = G(good, 3.0); v1 = np.stack([G(lin[..., k] * good, 3.0) for k in range(3)], -1) / np.maximum(g1, 1e-6)[..., None]
g0 = G(good, 1.3); v0 = np.stack([G(lin[..., k] * good, 1.3) for k in range(3)], -1) / np.maximum(g0, 1e-6)[..., None]
st = lambda g: (lambda w: w * w * (3 - 2 * w))(np.clip((g - 0.12) / 0.45, 0, 1))
conf = st(g1); ground = coarse + (v1 - coarse) * conf[..., None]; ground += (v0 - ground) * st(g0)[..., None]
band = np.log(np.maximum(v0 @ LM, 1e-4)) - np.log(np.maximum(coarse @ LM, 1e-4))
sd = float(band[green & (conf > 0.9)].std())
rng = np.random.default_rng(7)


def noise(sizes):
    v = np.zeros((H, W), 'float32')
    for m, a in sizes: n = G(rng.standard_normal((H, W)), m); v += a * n / n.std()
    return v / v.std()


n1, n2 = noise(((0.55, 1.0), (1.3, 0.8), (3.0, 0.7), (6.0, 0.4))), noise(((5.0, 0.6), (12.0, 1.0)))
# (made-up ground gets the lit ground's own unevenness, calmer, and drier and deeper green stretches as a meadow has)
mix_ = np.clip(n2 * 0.5, -1, 1)[..., None]
tint = np.where(mix_ > 0, 1 + mix_ * np.array([0.15, 0.05, -0.08]), 1 - mix_ * np.array([-0.16, -0.06, -0.12])).astype('float32')
fill = (1 - conf)[..., None]
# (and all of it the tufts' own small unevenness, which the evening took: the game's litter ends some 90 m off, and past that
# a bank was as smooth as felt; from half a metre up, soft, so it shows no pixel)
uneven = np.exp(TUFT * n1)[..., None]
ground = ground * uneven * (1 + (tint - 1) * fill)
# the wood's floor: a quarter darker than the grass, browner, uneven
floor_ = (sheet * 0.7 + coarse * 0.3) * 0.74 * np.array([1.2, 0.93, 0.92], 'float32') * uneven * tint
ground = ground * (1 - wood[..., None]) + floor_ * wood[..., None]
# ---- tarmac and gravel: the photo, its shadows and the grass in it given the lit tarmac's colour
# (the lap by itself: its tarmac is newer and darker than the paddock's, and what is dark on it was judged by the paddock's)
hb, k_ = np.zeros_like(lin), np.zeros((H, W), 'float32')
yard = rast([YARD])
for kind in (hard & ~lap, lap):
    ok = kind & ~crown & (mx - mn < 0.3 * mx) & (lum > 0.05)
    hlev = lit_level(ok); r_ = G(lum, 0.6) / hlev
    ok &= (lum > 0.6 * hlev) & (lum < 1.5 * hlev)
    q, _ = spread(ok, [1.3, 4.0, 15.0, 60.0])
    k = np.clip((0.55 - r_) / 0.2, 0, 1)
    k = np.maximum(k, ndi.maximum_filter(k, size=5) * np.clip((0.95 - r_) / 0.15, 0, 1))      # (a shadow's own rim with it)
    # and the cars that stood in the paddock that day: a patch much brighter than its tarmac, or coloured (a painted line is too thin)
    car = (G(lum, 0.7) > 1.3 * hlev) | (G(mx - mn, 0.7) > 0.35 * G(mx, 0.7))
    if kind is not lap: k = np.maximum(k, G(ndi.binary_dilation(car & kind, iterations=3), 0.5))
    hb[kind], k_[kind] = q[kind], k[kind]
# (the yard round the south building was full of trailers and containers: its tarmac's colour alone)
k_[yard & hard] = 1
k_ = np.maximum(k_, wood * 0.9 * hard)
road = lin * (1 - k_[..., None]) + hb * k_[..., None]
soft = G(hard, 0.45)[..., None]
comp = ground * (1 - soft) + road * soft
wk = G(water, 0.7)[..., None]; comp = comp * (1 - wk) + lin * wk
out = (np.clip(comp, 0, 1) ** (1 / 2.2) * 255 + 0.5).astype('uint8')
dx = np.maximum(np.maximum(bx0 - gx, gx - bx1), 0)[None]; dz = np.maximum(np.maximum(bz0 - gz, gz - bz1), 0)[:, None]
A = np.clip((REACH - np.hypot(dx, dz)) / (REACH - FULL), 0, 1); A = (A * A * (3 - 2 * A)).astype('float32')
print(f'{W} x {H} cells; lit open ground {good.sum() * R * R:.0f} m2 (grass {green.sum() * R * R:.0f}, {np.round(255 * sheet ** (1 / 2.2))}) of {opn.sum() * R * R:.0f}; brightness lit {np.median(lum[good]):.3f}, '
      f'open ground before {np.percentile(lum[opn & (A > 0.9)], [5, 25, 50]).round(3)}, after {np.percentile((comp @ LM)[opn & (A > 0.9)], [5, 25, 50]).round(3)}; unevenness {sd:.2f}')
if dry:
    os.makedirs(dry, exist_ok=True)
    cv2.imwrite(f'{dry}/before.jpg', img[..., ::-1]); cv2.imwrite(f'{dry}/after.jpg', out[..., ::-1])
    sys.exit()


def lay(a, x, z, t, blur=0):                              # the new ground into one picture of t metres with its corner at x, z
    n = a.shape[0]; s = t / n
    mx_ = np.tile(((x + (np.arange(n) + 0.5) * s - X0) / R - 0.5).astype('float32'), (n, 1)); mz_ = np.tile(((z + (np.arange(n) + 0.5) * s - Z0) / R - 0.5).astype('float32')[:, None], (1, n))
    src, al = (cv2.GaussianBlur(out, (0, 0), blur), cv2.GaussianBlur(A, (0, 0), blur)) if blur else (out, A)
    q = cv2.remap(src, mx_, mz_, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    w = cv2.remap(al, mx_, mz_, cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)[..., None]
    return (a * (1 - w) + q * w + 0.5).clip(0, 255).astype('uint8'), float(w.max())


for f, x, z, t in tiles():
    a = np.asarray(Image.open(f'{SRC}/{f}').convert('RGB'))
    b, w = lay(a, x, z, t)
    if w > 0.01: Image.fromarray(b).save(f'{HML}/ortho/{f}', quality=88); print('  wrote', f)
C = meta['coarse']; a = np.asarray(Image.open(f'{SRC}/overview.jpg').convert('RGB'))
s = (C['x1'] - C['x0']) / a.shape[1]
b, _ = lay(a, C['x0'], C['z0'], C['x1'] - C['x0'], blur=s / R / 2.5)
Image.fromarray(b).save(f'{HML}/ortho/overview.jpg', quality=85)
if not meta['ortho'].get('calm'):
    open(f'{HML}/meta.json', 'w').write(raw_meta.replace('"ortho": {', '"ortho": {"calm": 1, ', 1).replace('"ortho":{', '"ortho":{"calm":1,', 1))
