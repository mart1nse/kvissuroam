"""Where Rapla's kart track is damp, and the puddles in the grass beside it (Martin 14 Dec 2026, with a drone still of
the track on a damp day: "on tarmac some wet patches and dampness that could be used as reflections in strategic off
the main line areas ... perhaps then afew puddles seen between the grass straws").

  python3 tools/race/rapla-damp.py [drives' dir] [picture to look at]

Writes public/data/rpl/kart-damp.png, 512 px over 320 m (X0, Z0 below; src/world/terrain.js DAMP reads it): red the
damp tarmac, green the puddles in the grass, blue the supermoto loop's damp gravel (he, the same evening: "for the
gravel part, perhaps also add some dampness to it to get a nice mirroring"): broad patches over the gravel between
its borders, deepest in a few dozen hollows where water stands, none on the bridge. The tarmac dries where the cars run, so the damp is what the logged
drives leave alone (their paths summed and blurred: the same drives as the worn line's, tools/race/lap-line-bake.py),
in broad patches, never on the line. The puddles: a few dozen small blobs 1.5 to 7 m outside the track's edge.
Run it again with the line's bake when the track has seen more laps.
"""
import base64, gzip, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
DIR = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/rapla-lines'
X0, Z0, SIZE, N = -110.0, -190.0, 320.0, 512
PX = N / SIZE
LAP = json.load(open(ROOT + 'src/race/rapla.json'))
P = np.array(LAP['pts'], float); HW = np.array(LAP['hw'], float)
POSE_DEC = [2, 2, 2, 3, 3, 3, 2, 2, 3, 0, 0, 2, 2, 2, 0, 1, 1, 1, 1, 1, 0]
SC = np.array([10.0 ** d for d in POSE_DEC])
rng = np.random.default_rng(14)
px = lambda x, z: ((x - X0) * PX, (z - Z0) * PX)
arr = lambda im: np.asarray(im, np.float32) / 255
blur = lambda a, m: arr(Image.fromarray(np.uint8(np.clip(a, 0, 1) * 255)).filter(ImageFilter.GaussianBlur(m * PX)))
sstep = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

# the track
T = np.roll(P, -1, 0) - np.roll(P, 1, 0); T /= np.hypot(T[:, 0], T[:, 1])[:, None]
NR = np.c_[-T[:, 1], T[:, 0]]
L, R = P - NR * HW[:, None], P + NR * HW[:, None]
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for i in range(len(P)):
    j = (i + 1) % len(P)
    dr.polygon([px(*L[i]), px(*L[j]), px(*R[j]), px(*R[i])], fill=255)
track = arr(im)

# where the cars run
im = Image.new('F', (N, N), 0); dr = ImageDraw.Draw(im); acc = np.zeros((N, N), np.float32); runs = 0
for l in open(os.path.join(DIR, 'runs.ndjson')):
    r = json.loads(l)
    try: a = np.array(gzip.decompress(base64.b64decode(r['z'])).decode().split(','), dtype=np.float64)
    except Exception: continue
    v, f, ms, n = a[:4].astype(int)
    if v != 1 or f != 21 or a.size != 4 + n * 21: continue
    D = np.cumsum(a[4:].reshape(n, 21), axis=0) / SC
    one = Image.new('L', (N, N), 0)
    ImageDraw.Draw(one).line([px(x, z) for x, z in D[:, :2]], fill=255, width=max(2, round(1.9 * PX)))
    acc += arr(one); runs += 1
driven = blur(acc / max(1, runs) * 4, 0.9)
dry = sstep(0.1, 0.45, driven)

# broad patches (two sizes of noise drawn out), and a little damp all over what is not driven
def noise(cell):
    k = int(SIZE / cell) + 2
    return arr(Image.fromarray(np.uint8(rng.random((k, k)) * 255)).resize((N, N), Image.BICUBIC))
patch = sstep(0.44, 0.56, 0.65 * noise(22) + 0.35 * noise(7))
damp = blur(track, 0.3) * (1 - dry) * (0.22 + 0.78 * patch)
damp = blur(damp, 0.5)

# puddles in the grass: small blobs in a ring 1.5 to 7 m outside the edge
near = blur(track, 3.0)
ring = (track < 0.02) & (near > 0.06) & (near < 0.42)
ys, xs = np.nonzero(ring)
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for k in rng.choice(len(xs), 46, replace=False):
    x, y, a = xs[k], ys[k], rng.random() * 3.14
    for _ in range(3):      # (two or three round blobs run together: no puddle is a circle)
        rr = (0.35 + 0.75 * rng.random()) * PX
        ox, oy = np.cos(a) * rr * 0.9 * rng.random(), np.sin(a) * rr * 0.9 * rng.random()
        dr.ellipse([x + ox - rr, y + oy - rr * 0.7, x + ox + rr, y + oy + rr * 0.7], fill=255); a += 2.2
pud = blur(arr(im) * (track < 0.02), 0.22)

# the supermoto loop's gravel (src/race/raplasm.json: its borders L and R, the bridge from deck.from to deck.to)
SM = json.load(open(ROOT + 'src/race/raplasm.json'))
SL, SR, n_sm = SM['L'], SM['R'], len(SM['pts'])
d0, d1 = SM['deck']['from'], SM['deck']['to']
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for i in range(n_sm):
    j = (i + 1) % n_sm
    if d0 - 2 <= i <= d1 + 2 or d0 - 2 <= j <= d1 + 2: continue
    dr.polygon([px(*SL[i][:2]), px(*SL[j][:2]), px(*SR[j][:2]), px(*SR[i][:2])], fill=255)
gravel = arr(im) * (track < 0.02)
gpatch = sstep(0.4, 0.58, 0.6 * noise(16) + 0.4 * noise(5))
gdamp = blur(gravel, 0.4) * (0.2 + 0.5 * gpatch)
# (the hollows only where the ground is lower than round it: water stands in a dip, never on a jump's top; Martin 16 Dec
# 2026, "one of the jups has a puddle on top, remove that one, puddle usually should appear on lower places")
def ground_here():
    meta = json.load(open(ROOT + 'public/data/rpl/meta.json'))
    hn, q, off = meta['height']['n'], meta['height']['scale'], meta['height']['offset']
    size, g0 = meta['sector']['size'], meta['sector']['grid0']
    hres = size / (hn - 1)
    hh = np.frombuffer(gzip.open(ROOT + 'public/data/rpl/sec/1_1.kvs').read(), '<u2', hn * hn, 32).reshape(hn, hn) * q + off
    gx = X0 + (np.arange(N) + 0.5) / PX
    fx, fz = (gx[None, :] - (g0 + size)) / hres, (gx[:, None] - X0 + Z0 - (g0 + size)) / hres
    fx, fz = np.broadcast_to(fx, (N, N)), np.broadcast_to(fz, (N, N))
    inside = (fx >= 0) & (fx < hn - 1) & (fz >= 0) & (fz < hn - 1)
    c, r = np.clip(np.floor(fx).astype(int), 0, hn - 2), np.clip(np.floor(fz).astype(int), 0, hn - 2)
    u, v = fx - c, fz - r
    g = (hh[r, c] * (1 - u) + hh[r, c + 1] * u) * (1 - v) + (hh[r + 1, c] * (1 - u) + hh[r + 1, c + 1] * u) * v
    return np.where(inside, g, np.nan)
from scipy import ndimage
gh = ground_here()
ghf = np.where(np.isnan(gh), np.nanmean(gh), gh)
rise = np.where(np.isnan(gh), 0, ghf - ndimage.gaussian_filter(ghf, 4.0 * PX))
low = (rise < -0.02) & ~np.isnan(gh)
gdamp = gdamp * (1 - 0.65 * sstep(0.04, 0.25, rise))          # (a crest dries: its damp patch too thin for a pool)
ys, xs = np.nonzero((blur(gravel, 0.8) > 0.9) & low)
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for k in rng.choice(len(xs), 34, replace=False):
    x, y, a = xs[k], ys[k], rng.random() * 3.14
    for _ in range(3):
        rr = (0.5 + 0.9 * rng.random()) * PX
        ox, oy = np.cos(a) * rr * rng.random(), np.sin(a) * rr * rng.random()
        dr.ellipse([x + ox - rr, y + oy - rr * 0.7, x + ox + rr, y + oy + rr * 0.7], fill=255); a += 2.2
gdamp = np.maximum(gdamp, blur(arr(im), 0.3) * blur(gravel, 0.3))

out = np.zeros((N, N, 3), np.uint8)
out[..., 0] = np.uint8(np.clip(damp, 0, 1) * 255); out[..., 1] = np.uint8(np.clip(pud, 0, 1) * 255); out[..., 2] = np.uint8(np.clip(gdamp, 0, 1) * 255)
dst = ROOT + 'public/data/rpl/kart-damp.png'
Image.fromarray(out).save(dst, optimize=True)
print(f'{runs} drives; damp on {100 * (damp > 0.5).sum() / max(1, (track > 0.5).sum()):.0f} % of the tarmac; {os.path.getsize(dst) // 1024} KB')
if len(sys.argv) > 2:
    show = np.zeros((N, N, 3), np.uint8); show[..., 0] = out[..., 0]; show[..., 1] = out[..., 1]; show[..., 2] = np.maximum(out[..., 2], np.uint8(track * 90))
    Image.fromarray(show).resize((1024, 1024)).save(sys.argv[2])
