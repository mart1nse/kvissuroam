"""Where the Audru circuit is damp, and the puddles in the grass beside it: Rapla's damp patches and puddles
(tools/race/rapla-damp.py) carried to Audru for the trial of the richer look there (?rich=1 on a Pärnu page; Martin,
14 Dec 2026: "taking all the current features in rapla ... implementing them in some other track, perhaps starting
from audru racetrack").

  python3 tools/race/audru-damp.py [drives' dir] [picture to look at]

Writes public/data/prn/audru-damp.png, 1024 px over 800 m (X0, Z0 below; src/main.js DAMP_PIC gives the same frame
to src/world/terrain.js): red the damp tarmac, green the puddles in the grass, blue the rallycross's damp gravel
(Martin, 15 Dec 2026: "one thing more to add to audru would also be the gravel dampness for the rallycross track"):
broad patches over the gravel between the course's borders and water standing in a few dozen hollows, as Rapla's
supermoto loop has them.
The tarmac dries where the cars run (the logged drives, the same as the worn line's: tools/race/lap-line-bake.py),
so the damp lies off the line in broad patches. The puddles: some hundred blobs 2 to 12 m outside the edge, larger
than Rapla's (a circuit's verges in open fields; at 0.8 m a dot a small one would be a speck).
"""
import base64, gzip, json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../')
DIR = sys.argv[1] if len(sys.argv) > 1 else '/mnt/project-files/audru-lines'
X0, Z0, SIZE, N = -335.0, -190.0, 800.0, 1024
PX = N / SIZE
LAP = json.load(open(ROOT + 'src/race/audru.json'))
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
near = blur(track, 5.0)
ring = (track < 0.02) & (near > 0.04) & (near < 0.4)
ys, xs = np.nonzero(ring)
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for k in rng.choice(len(xs), 130, replace=False):
    x, y, a = xs[k], ys[k], rng.random() * 3.14
    for _ in range(3):      # (two or three round blobs run together: no puddle is a circle)
        rr = (0.6 + 1.1 * rng.random()) * PX
        ox, oy = np.cos(a) * rr * 0.9 * rng.random(), np.sin(a) * rr * 0.9 * rng.random()
        dr.ellipse([x + ox - rr, y + oy - rr * 0.7, x + ox + rr, y + oy + rr * 0.7], fill=255); a += 2.2
pud = blur(arr(im) * (track < 0.02), 0.22)

# the rallycross's gravel (src/race/audrurx.json: its borders L and R, gravel from metre gravel[0] to gravel[1])
RX = json.load(open(ROOT + 'src/race/audrurx.json'))
XL, XR, g0, g1 = RX['L'], RX['R'], int(RX['gravel'][0]), int(RX['gravel'][1])
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for i in range(g0, g1):
    dr.polygon([px(*XL[i][:2]), px(*XL[i + 1][:2]), px(*XR[i + 1][:2]), px(*XR[i][:2])], fill=255)
gravel = arr(im) * (track < 0.02)
gpatch = sstep(0.4, 0.58, 0.6 * noise(16) + 0.4 * noise(5))
gdamp = blur(gravel, 0.4) * (0.2 + 0.5 * gpatch)
ys, xs = np.nonzero(blur(gravel, 0.8) > 0.9)
im = Image.new('L', (N, N), 0); dr = ImageDraw.Draw(im)
for k in rng.choice(len(xs), 44, replace=False):
    x, y, a = xs[k], ys[k], rng.random() * 3.14
    for _ in range(3):
        rr = (0.6 + 1.0 * rng.random()) * PX
        ox, oy = np.cos(a) * rr * rng.random(), np.sin(a) * rr * rng.random()
        dr.ellipse([x + ox - rr, y + oy - rr * 0.7, x + ox + rr, y + oy + rr * 0.7], fill=255); a += 2.2
gdamp = np.maximum(gdamp, blur(arr(im), 0.3) * blur(gravel, 0.3))

out = np.zeros((N, N, 3), np.uint8)
out[..., 0] = np.uint8(np.clip(damp, 0, 1) * 255); out[..., 1] = np.uint8(np.clip(pud, 0, 1) * 255); out[..., 2] = np.uint8(np.clip(gdamp, 0, 1) * 255)
dst = ROOT + 'public/data/prn/audru-damp.png'
Image.fromarray(out).save(dst, optimize=True)
print(f'{runs} drives; damp on {100 * (damp > 0.5).sum() / max(1, (track > 0.5).sum()):.0f} % of the tarmac; {os.path.getsize(dst) // 1024} KB')
if len(sys.argv) > 2:
    show = np.zeros((N, N, 3), np.uint8); show[..., 0] = out[..., 0]; show[..., 1] = out[..., 1]; show[..., 2] = np.maximum(out[..., 2], np.uint8(track * 90))  # (blue: the gravel's damp, and the tarmac faintly)
    Image.fromarray(show).resize((1024, 1024)).save(sys.argv[2])
