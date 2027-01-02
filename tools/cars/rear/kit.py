"""What the finer pictures of the scanned cars' backs are drawn with (Martin, 2 Jan 2027, of the GT3 RS's: "looks good, add to other cars too"; cars.py has each car's own).

The back is laid out as seen from behind and 20 degrees up, some 1000 dots a metre, where the scan's picture has 150 to 290. First every edge the scan has is drawn
together (`crisp`: whatever lies between two colours goes over to the nearer one, and edges run smooth along their own way); where there is only a fine pattern or soft
shading the scan stays as it is. Gaps, badges, plates and whatever else the blur took are drawn over that by their places.
"""
import base64, hashlib, io, json, struct
import numpy as np
from scipy.ndimage import distance_transform_edt as edt, gaussian_filter as blur, maximum_filter, minimum_filter
from PIL import Image, ImageDraw, ImageFont

SIZE, TILT = 2048, 20
ca, sa = np.cos(np.radians(TILT)), np.sin(np.radians(TILT))
step = lambda d, w=1.0: np.clip(d / w + .5, 0, 1)            # an edge a dot wide, d dots from it
yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype('f4') + .5


def load(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]

    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]
        t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5122: '<i2', 5121: 'u1', 5120: 'i1'}[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or t.itemsize * k
        raw = np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=o), (a['count'], t.itemsize * k), (s, 1)).copy()
        r = np.frombuffer(raw.tobytes(), t).reshape(-1, k).astype(float)
        return r / np.iinfo(t).max if a.get('normalized') else r

    def picture(mat, which='base'):
        M = J['materials'][mat]; t = M['pbrMetallicRoughness'].get('baseColorTexture') if which == 'base' else M.get('emissiveTexture')
        if not t: return None, None
        i = J['images'][J['textures'][t['index']]['source']]; v = J['bufferViews'][i['bufferView']]; raw = B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        return np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')).astype('f4'), hashlib.sha1(raw).hexdigest()
    return J, acc, picture


def draw(Q, I, keep):                                       # which triangle each dot sees first, and where in it
    Z = np.full((SIZE, SIZE), -9.0); T = np.full((SIZE, SIZE), -1, int); W = np.zeros((SIZE, SIZE, 3), 'f4')
    for t in np.nonzero(keep)[0]:
        a = Q[I[t]]; x, y = a[:, 0], a[:, 1]
        mx, Mx = int(max(0, np.floor(x.min()))), int(min(SIZE, np.ceil(x.max()) + 1)); my, My = int(max(0, np.floor(y.min()))), int(min(SIZE, np.ceil(y.max()) + 1))
        d = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
        if mx >= Mx or my >= My or abs(d) < 1e-9: continue
        gx, gy = np.meshgrid(np.arange(mx, Mx) + .5, np.arange(my, My) + .5)
        u = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / d; v = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / d; w = 1 - u - v
        z = u * a[0, 2] + v * a[1, 2] + w * a[2, 2]; k = (u >= -1e-4) & (v >= -1e-4) & (w >= -1e-4) & (z > Z[my:My, mx:Mx])
        Z[my:My, mx:Mx][k] = z[k]; T[my:My, mx:Mx][k] = t; W[my:My, mx:Mx][k] = np.stack([u, v, w], -1)[k]
    return T, W


def sample(img, uv):
    h, w = img.shape[:2]; x = np.clip(uv[:, 0] * w - .5, 0, w - 1.001); y = np.clip(uv[:, 1] * h - .5, 0, h - 1.001); i, j = x.astype(int), y.astype(int); f, g = (x - i)[:, None], (y - j)[:, None]
    return (img[j, i] * (1 - f) + img[j, i + 1] * f) * (1 - g) + (img[j + 1, i] * (1 - f) + img[j + 1, i + 1] * f) * g


def together(C, pre=1.6, sig=2, rho=3.5, n=14, dt=.45):     # edges drawn together: dark grows on its side of an edge, light on the other, across the way the edge runs
    U = np.stack([blur(C[..., c], pre) for c in range(3)], -1).astype('f4')
    for _ in range(n):
        gy, gx = zip(*[np.gradient(blur(U[..., c], sig)) for c in range(3)])
        a, b, d = (blur(sum(p * q for p, q in zip(u, v)), rho) for u, v in ((gx, gx), (gx, gy), (gy, gy))); th = .5 * np.arctan2(2 * b, a - d); co, si = np.cos(th), np.sin(th)
        for k in range(3):
            v = co * co * np.gradient(gx[k], axis=1) + 2 * co * si * np.gradient(gx[k], axis=0) + si * si * np.gradient(gy[k], axis=0); I = U[..., k]
            d4 = [I - np.roll(I, 1, 1), I - np.roll(I, -1, 1), I - np.roll(I, 1, 0), I - np.roll(I, -1, 0)]; t = np.tanh(-4 * v)
            U[..., k] = I + dt * (np.maximum(t, 0) * np.sqrt(sum(np.minimum(x, 0) ** 2 for x in d4)) + np.minimum(t, 0) * np.sqrt(sum(np.maximum(x, 0) ** 2 for x in d4)))
    return np.stack([blur(U[..., c], .5) for c in range(3)], -1)


def smooth(p, close, n=3):
    p = np.array(p, float)
    for _ in range(n):                                      # (corners cut)
        q = np.roll(p, -1, 0) if close else p[1:]; a = p if close else p[:-1]
        c = np.stack([a * .75 + q * .25, a * .25 + q * .75], 1).reshape(-1, 2); p = c if close else np.r_[p[:1], c, p[-1:]]
    return p


def shape(points, width=0, n=3, both=True):                 # an outline filled, or a line `width` dots wide, through points in dots; the other side's too
    im = Image.new('L', (SIZE * 2, SIZE * 2)); d = ImageDraw.Draw(im); p = smooth(points, not width, n)
    for s in (p, np.c_[SIZE - p[:, 0], p[:, 1]])[:2 if both else 1]:
        xy = [tuple(v) for v in s * 2]
        if width: d.line(xy, fill=255, width=max(1, round(width * 2)), joint='curve')
        else: d.polygon(xy, fill=255)
    return np.asarray(im.resize((SIZE, SIZE), Image.BOX)).astype('f4') / 255


class Back:
    def __init__(s, path, box):
        s.path, s.box = path, box; J, acc, picture = load(path); X0, X1, V0, V1 = box
        pr = [q for m in J['meshes'] for q in m['primitives']]; body = next(p for p in pr if J['materials'][p['material']]['name'].endswith('body'))
        P, N, U = (acc(body['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); I = acc(body['indices']).astype(int).reshape(-1, 3); img, s.made = picture(body['material']); lit = picture(body['material'], 'glow')[0]
        s.P, s.I = P, I; s.mid = mid = P[I].mean(1)
        fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; fn *= np.sign((fn * N[I].mean(1)).sum(1))[:, None]
        face = fn[:, 1] * sa + fn[:, 2] * ca
        Q = np.stack([(P[:, 0] - X0) / (X1 - X0) * SIZE, (V1 - P[:, 1] * ca + P[:, 2] * sa) / (V1 - V0) * SIZE, P[:, 1] * sa + P[:, 2] * ca], 1)
        s.T, W = draw(Q, I, mid[:, 2] > .1); s.m = m = s.T >= 0
        e1, e2 = Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]]; area = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
        inside = ((Q[I][..., :2] > 2) & (Q[I][..., :2] < SIZE - 2)).all((1, 2))
        s.may = (mid[:, 2] > .2) & inside & (face > .12); s.seen = np.bincount(s.T[m], minlength=len(I)) / np.maximum(area, 1); s.Q, s.U, s.img = Q, U, img
        at = lambda A: (A[I[s.T[m]]] * W[m][..., None]).sum(1)
        s.C = np.zeros((SIZE, SIZE, 3), 'f4'); s.C[m] = sample(img, at(U)); s.G = np.zeros((SIZE, SIZE, 3), 'f4'); s.G[m] = at(P)     # the scan's colours, and each dot's place on the car
        s.E = np.zeros((SIZE, SIZE, 3), 'f4')
        if lit is not None: s.E[m] = sample(lit, at(U))
        s.C = s.C[tuple(edt(~m, return_indices=True)[1])]   # (what no dot saw is filled from beside it)
        s.O = s.C.copy(); s.glow = s.E.copy(); s.sure = []

    # soft: outlines in which the scan's own pattern stays (a lamp's dots, a mesh); from, to: how much of a step in colour makes an edge
    def crisp(s, soft=(), near=18, far=50, more=.6):
        C = s.C; R = together(C); jump = max((maximum_filter(C[..., c], 9) - minimum_filter(C[..., c], 9) for c in range(3)), key=lambda x: x.sum())
        w = blur(maximum_filter(np.clip((blur(jump, 1.5) - near) / (far - near), 0, 1), 5), 2)
        for p in soft: w = w * (1 - blur(shape(p), 2) * (1 - np.clip((8 - edt(shape(p) > .5)) / 6, 0, 1)))
        w = w[..., None]; fine = C + (C - np.stack([blur(C[..., c], 3) for c in range(3)], -1)) * more
        s.O = np.clip(fine * (1 - w) + R * w, 0, 255)
        if s.E.max() > 30: s.glow = s.E * (1 - w) + together(s.E) * w

    def like(s, rgb, tol=40): return blur((np.abs(s.C - np.array(rgb, 'f4')).max(-1) < tol).astype('f4'), 1.2)     # where the scan is of a colour
    def even(s, pts, size=30, both=True, n=3, soft=2):       # a patch whose blotches go: its surroundings' own shading drawn in over it
        a = shape(pts, 0, n, both); m = 1 - (a > .05).astype('f4'); w = blur(m, size); a = blur(a, soft)[..., None]
        s.O = s.O * (1 - a) + np.stack([blur(s.O[..., c] * m, size) / np.maximum(w, 1e-4) for c in range(3)], -1) * a

    def paint(s, a, rgb, k=1.0): a = (a * k)[..., None]; s.O = s.O * (1 - a) + np.array(rgb, 'f4') * a      # a colour laid on by a mask
    def dim(s, a, k): s.O = s.O * (1 - (a * (1 - k))[..., None])                                          # darkened by a mask
    def gap(s, pts, w=4, deep=.9, lit=.2, both=True, n=3, only=None):   # a shut line: dark, with a bright lower lip (the paint's mirror takes a faint one away)
        a = shape(pts, w, n, both); b = np.clip(shape([(x + .7 * w * np.sign(1e-6 + (1024 - x)) * .5, y + w * .8) for x, y in pts], 2.2, n, both) - a, 0, 1); k = 1 if only is None else only
        s.O = s.O * (1 + (b * lit * k)[..., None]); s.O = s.O * (1 - (a * deep * k)[..., None])

    def glowing(s, a): s.glow = s.glow * a[..., None]

    def text(s, t, x, y, h, rgb, font, k=1.0, lean=0, spread=0, wide=1.0):    # letters, their middle at x, y, h dots high
        f = ImageFont.truetype(font, 400); l, u, r, d = f.getbbox(t); im = Image.new('L', (r - l + 40, d - u + 40)); ImageDraw.Draw(im).text((20 - l, 20 - u), t, 255, f)
        if spread: im = im.resize((int(im.width * spread), im.height))
        H = h * im.height / (d - u); W2 = H * im.width / im.height * wide; q = im.resize((max(1, round(W2)), max(1, round(H))), Image.LANCZOS); a = Image.new('L', (SIZE, SIZE)); a.paste(q, (round(x - W2 / 2), round(y - H / 2)))
        s.paint(np.asarray(a).astype('f4') / 255, rgb, k)

    def wearers(s):                                         # the triangles that wear it: those seen whole, and those partly behind something where it is of their own colour there as well
        I = s.I; w = np.array([(a, b, 7 - a - b) for a in range(8) for b in range(8 - a)], 'f4') * .97 / 7 + .01; far = np.zeros(len(I), 'f4'); mean = far.copy(); O = np.stack([blur(s.O[..., c], 2) for c in range(3)], -1)
        own, here = [], []
        for a in w:
            p = (s.Q[I][..., :2] * a[None, :, None]).sum(1); i, j = np.clip(p[:, 0], 0, SIZE - 1).astype(int), np.clip(p[:, 1], 0, SIZE - 1).astype(int)
            own.append(sample(s.img, (s.U[I] * a[None, :, None]).sum(1))); here.append(O[j, i])
        own, here = np.stack(own, 1), np.stack(here, 1); d = np.abs(own - here).max(-1)
        like = (d.mean(1) < 9) & (np.sort(d, 1)[:, -4] < 30)
        q = s.Q[I][..., :2]; sure = np.zeros(len(I), bool)
        for x0, y0, x1, y1 in s.sure: sure |= ((q > (x0, y0)) & (q < (x1, y1))).all((1, 2)) & (s.seen > .5)     # (drawn anew here, and nothing of it lies behind anything that shows)
        return s.may & (sure | (s.seen > .93) | (s.seen > .05) & like)

    def write(s, out, name):
        s.mine = s.wearers(); O = s.O.round().clip(0, 255); Image.fromarray(O.astype('u1')).save(f'{out}/{name}.rear.png')
        sees = s.m & s.mine[s.T]; Image.fromarray(np.where(sees[..., None], (O * 1.6).clip(0, 255), (O * .4)).astype('u1')).save(f'{out}/{name}.look.png')
        plan = {'of': s.made, 'box': list(s.box), 'tilt': TILT, 'n': int(len(s.I))}; lit = s.glow[sees].max() > 30 if sees.any() else False
        if lit: plan['glow'] = 1; Image.fromarray(s.glow.round().clip(0, 255).astype('u1')).resize((1024, 1024), Image.BOX).save(f'{out}/{name}.glow.png')
        plan['tris'] = base64.b64encode(np.packbits(s.mine, bitorder='little').tobytes()).decode(); json.dump(plan, open(s.path.replace('.glb', '.rear.json'), 'w'))
        print(name, 'triangles', int(s.mine.sum()), 'of', len(s.I), 'glow' if lit else '')
