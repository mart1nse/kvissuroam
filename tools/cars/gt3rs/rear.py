#!/usr/bin/env python3
"""A finer picture for the back of the player's own GT3 RS (Martin, 2 Jan 2027: "any options for fully sharp car from the near chase visible parts").

The scan's body picture has some 170 dots a metre there, the near chase view at 1440p shows 410 to 470. So the back is laid out once more, as seen from
behind and 20 degrees up, at 1024 dots a metre: its soft shading is the scan's own, every edge between paint, plastic, glass and grille is drawn anew
along the scan's own edge, both sides alike, and what was lost in the blur (panel gaps, seams, the tow eye's cover, the grille's ribs, the tailpipes'
rims) is drawn by its place on the car. Where a dot lies is worked out from the shape, so the page needs no new shape: a list of the triangles that
wear it, and a place in the picture that is arithmetic (glbbody.js, `rear`).

    <venv python> tools/cars/gt3rs/rear.py public/models/gt3rs.glb <dir>     -> <dir>/gt3rs.rear.png and public/models/gt3rs.rear.json
    basisu -ktx2 -mipmap -q 255 -comp_level 2 <dir>/gt3rs.rear.png -output_file public/models/gt3rs.rear.ktx2

Needs numpy, scipy and Pillow. Run both again after any change to the GLB's body (the JSON keeps its hash; light-lint says so).
"""
import base64, hashlib, io, json, struct, sys
import numpy as np
import scipy.sparse as sp
from scipy.ndimage import distance_transform_edt, gaussian_filter as blur
from scipy.sparse.csgraph import connected_components
from PIL import Image, ImageDraw

SIZE, TILT = 2048, 20
X0, X1, V0, V1 = -1.0, 1.0, -0.66, 1.18                     # what the picture holds, m: across, and up it
ca, sa = np.cos(np.radians(TILT)), np.sin(np.radians(TILT))


def load(path):
    b = open(path, 'rb').read(); n = struct.unpack('<I', b[12:16])[0]; J = json.loads(b[20:20 + n]); B = b[28 + n:]

    def acc(i):
        a = J['accessors'][i]; v = J['bufferViews'][a['bufferView']]
        t = np.dtype({5126: '<f4', 5123: '<u2', 5125: '<u4', 5122: '<i2', 5121: 'u1', 5120: 'i1'}[a['componentType']]); k = {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
        o = v.get('byteOffset', 0) + a.get('byteOffset', 0); s = v.get('byteStride', 0) or t.itemsize * k
        raw = np.lib.stride_tricks.as_strided(np.frombuffer(B, 'u1', offset=o), (a['count'], t.itemsize * k), (s, 1)).copy()
        r = np.frombuffer(raw.tobytes(), t).reshape(-1, k).astype(float)
        return r / np.iinfo(t).max if a.get('normalized') else r

    def picture(mat):
        i = J['images'][J['textures'][J['materials'][mat]['pbrMetallicRoughness']['baseColorTexture']['index']]['source']]; v = J['bufferViews'][i['bufferView']]
        raw = B[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']]
        return np.asarray(Image.open(io.BytesIO(raw)).convert('RGB')).astype('f4'), hashlib.sha1(raw).hexdigest()
    return J, acc, picture


def lay(P):                                                 # a point of the car in the picture's dots, and how near it stands to the eye
    v = P[:, 1] * ca - P[:, 2] * sa
    return np.stack([(P[:, 0] - X0) / (X1 - X0) * SIZE, (V1 - v) / (V1 - V0) * SIZE, P[:, 1] * sa + P[:, 2] * ca], 1)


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


step = lambda d, w=1.0: np.clip(d / w + .5, 0, 1)            # an edge a dot wide, d dots from it
mirror = lambda a: a[:, ::-1]


def within(C, mask, s):                                     # the soft shading of one kind of surface, nothing of its neighbours in it
    m = mask.astype('f4'); out = np.zeros_like(C) + C[mask].mean(0)
    for r in (s * 9, s * 3, s):                             # (from far to near, each only where enough of it is near)
        w = blur(m, r); k = np.clip(w * 5 - .1, 0, 1)
        for c in range(3): out[..., c] += (blur(C[..., c] * m, r) / np.maximum(w, 1e-4) - out[..., c]) * k
    return out


def shape(points, close=True, width=0, n=3):                # a smooth outline (or a line `width` dots wide) through points given in dots, half the car: its mirror too
    im = Image.new('L', (SIZE * 2, SIZE * 2)); d = ImageDraw.Draw(im); p = np.array(points, float)
    for _ in range(n):                                      # (corners cut)
        q = np.roll(p, -1, 0) if close else p[1:]; a = p if close else p[:-1]
        c = np.stack([a * .75 + q * .25, a * .25 + q * .75], 1).reshape(-1, 2); p = c if close else np.r_[p[:1], c, p[-1:]]
    for s in (p, np.c_[SIZE - p[:, 0], p[:, 1]]):
        xy = [tuple(v) for v in s * 2]
        if width: d.line(xy, fill=255, width=max(1, round(width * 2)), joint='curve')
        else: d.polygon(xy, fill=255)
    return np.asarray(im.resize((SIZE, SIZE), Image.BOX)).astype('f4') / 255


def main(path, out):
    J, acc, picture = load(path); pr = J['meshes'][0]['primitives']; names = [J['materials'][p['material']]['name'] for p in pr]; body = pr[names.index('body')]
    P, N, U = (acc(body['attributes'][k]) for k in ('POSITION', 'NORMAL', 'TEXCOORD_0')); I = acc(body['indices']).astype(int).reshape(-1, 3); img, made = picture(body['material'])
    # the body and the tailpipes, without the wing and its legs: the piece that is largest, and the one between the pipes
    key = np.unique(np.round(P, 4), axis=0, return_inverse=True)[1].ravel()[I]; n = key.max() + 1
    lab = connected_components(sp.coo_matrix((np.ones(len(I) * 2), (np.r_[key[:, 0], key[:, 1]], np.r_[key[:, 1], key[:, 2]])), (n, n)), False)[1][key[:, 0]]
    mid = P[I].mean(1); count = np.bincount(lab); pipes = [l for l in range(len(count)) if count[l] > 100 and (abs(mid[lab == l][:, 0]) < .12).all() and mid[lab == l][:, 2].min() > 1.8 and mid[lab == l][:, 1].max() < .4]
    part = (lab == count.argmax()) | np.isin(lab, pipes)
    fn = np.cross(P[I[:, 1]] - P[I[:, 0]], P[I[:, 2]] - P[I[:, 0]]); fn /= np.linalg.norm(fn, axis=1)[:, None] + 1e-12; fn *= np.sign((fn * N[I].mean(1)).sum(1))[:, None]
    face = fn[:, 1] * sa + fn[:, 2] * ca
    Q = lay(P); T, W = draw(Q, I, part & (mid[:, 2] > .1)); m = T >= 0
    e1, e2 = Q[I[:, 1]] - Q[I[:, 0]], Q[I[:, 2]] - Q[I[:, 0]]; area = abs(e1[:, 0] * e2[:, 1] - e1[:, 1] * e2[:, 0]) / 2
    mine = part & (mid[:, 2] > .2) & (face > .12) & (np.bincount(T[m], minlength=len(I)) > .93 * np.maximum(area, 1))
    at = lambda A: (A[I[T[m]]] * W[m][..., None]).sum(1)
    C = np.zeros((SIZE, SIZE, 3), 'f4'); C[m] = sample(img, at(U)); G = np.zeros((SIZE, SIZE, 3), 'f4'); G[m] = at(P)     # the scan's colours, and each dot's place on the car
    both = (m & mirror(m))[..., None]; C = np.where(both, (C + mirror(C)) / 2, C)
    x, y, z = G[..., 0], G[..., 1], G[..., 2]; yy, xx = np.mgrid[0:SIZE, 0:SIZE].astype('f4') + .5

    lamp = pr[names.index('lamps')]; LP = acc(lamp['attributes']['POSITION']); lit = draw(lay(LP), acc(lamp['indices']).astype(int).reshape(-1, 3), np.ones(lamp and J['accessors'][lamp['indices']]['count'] // 3, bool))[0] >= 0
    lit |= mirror(lit); toLamp = distance_transform_edt(~lit)

    # ---- paint or not: the scan's own edge between the two, sharp
    f = m.astype('f4'); L = C @ np.array([.3, .59, .11], 'f4'); S = blur(L * f, 3.5) / np.maximum(blur(f, 3.5), 1e-3)
    slope = np.maximum(np.hypot(*np.gradient(S)), .6); paint = step((S - 76) / slope)
    # the glass and the black grille under it, one outline (the scan's edge ran in teeth there), and the roof's and the lid's gaps, which it broke up
    top = (yy < 1180) & (abs(xx - 1024) < 560)
    hole = np.maximum(shape([(1124, 361), (1024, 361), (880, 359), (700, 364), (628, 374), (600, 412), (599, 560), (599, 740), (606, 782), (640, 806), (1024, 806), (1124, 806)]),
                      shape([(1124, 788), (1024, 788), (760, 791), (600, 801), (511, 808), (515, 860), (521, 950), (532, 1030), (549, 1078), (556, 1112), (575, 1133), (640, 1138), (820, 1141), (1024, 1143), (1124, 1143)]))
    paint = np.where(top & (yy > 150), np.where(paint < 1, 1, paint), paint); paint = np.where(top, np.minimum(paint, 1 - hole), paint)
    lid = (yy > 1168) & (yy < 1240) & (abs(xx - 1024) < 480) & ~((S < 20) | ~m); paint = np.where(lid, 1, paint)                     # (the shade under the lid's lip, in teeth as well)
    ink = [(shape([(1090, 1198), (1024, 1198), (760, 1196), (610, 1188), (590, 1184)], False, 8), 42), (shape([(811, 146), (800, 215), (786, 290), (780, 342)], False, 8), 24), (shape([(786, 170), (772, 260), (757, 352)], False, 4), 40),
           (shape([(497, 60), (499, 250), (503, 420), (506, 640), (511, 810)], False, 4.5), 20), (shape([(600, 372), (545, 392), (512, 430), (506, 480)], False, 3.5), 30)]

    sure = (S > 96) & m & (toLamp > 3); fair = within(C, sure, 9)
    # the plastic: the scan's shading without its dirt round the reflectors and the stop lamp's old place
    low = yy > 1400; dirt = (toLamp < 26) & low
    dark = m & (S < 62) & ~dirt; black = within(C, dark, 4); far = within(C, dark, 18)
    k = step(toLamp - 30, 24)[..., None]; black = np.where(low[..., None], black * k + far * (1 - k), black)

    # ---- glass and grille
    glass = np.array([15, 16, 20], 'f4'); line = 798 - 9 * (1 - ((xx - 1024) / 430) ** 2)
    edge = distance_transform_edt(hole > .5); g = np.broadcast_to(glass, C.shape).copy()
    g += (step(edge - 20) - step(edge - 23))[..., None] * 26                                   # the black band round the glass ends here
    t = np.clip((yy - line) / 340, 0, 1); tray = (30 + 9 * t)[..., None] * np.array([.97, .99, 1.06], 'f4')
    dx = abs(xx - 1024); side = np.clip(edge / 46, 0, 1); tray = tray * (.55 + .45 * side[..., None])
    for r in (150, 214, 278, 342, 406):                                                        # the ribs: a lit top, a dark foot on both sides
        reach = step(yy - line - 54, 3) * step(1096 - yy, 3); w = 1 + (yy - line) * .00018; d = abs(dx - r * w)
        tray += (reach * (step(5.5 - d, 1.5) * 34 - (step(11 - d, 4) - step(5.5 - d, 1.5)) * 26))[..., None]
    lip = (step(yy - line - 40, 2) - step(yy - line - 44, 2)) * step(430 - dx, 3); tray += lip[..., None] * 44 - ((step(yy - line - 44, 2) - step(yy - line - 54, 6)) * step(430 - dx, 3) * 12)[..., None]
    seam = np.exp(-((yy - line) / 2.2) ** 2); inner = (g * (1 - step(yy - line)[..., None]) + tray * step(yy - line)[..., None]) * (1 - .75 * seam[..., None])
    black = np.where((top & (yy > 340))[..., None], inner, black)

    O = fair * paint[..., None] + black * (1 - paint[..., None])
    for a, v in ink: a = a * (hole < .5) * m; O = O * (1 - a[..., None]) + v * a[..., None]

    # ---- gaps and seams, by their place on the car
    def cut(d, w, deep=.72, lit=.10):                       # a gap w dots wide, d dots from its middle (d signed: the far lip catches the light)
        nonlocal O
        a = step(w / 2 - abs(d)) * deep; b = np.exp(-((d - w / 2 - 1.5) / 1.6) ** 2) * lit
        O = O * (1 - (a * m)[..., None]) * (1 + (b * m)[..., None])
    # (deep and with a bright lip: the paint's mirror lies over whatever is drawn here and takes most of a faint line away)
    cut(np.where((abs(y - .664) < .02) & (abs(x) < .8) & (paint > .5), (.664 - y) / (V1 - V0) * SIZE * ca, 99), 4.2, .95, .22)                     # the bumper's upper edge, across the paint
    plastic = (paint < .5) & (y < .66) & (y > .44)
    for s in (-1, 1): cut(np.where(plastic, (x - s * .36) * 1024 * s, 99), 4, .95, .7)
    r = np.hypot(xx - 1462, (yy - 1625) * 1.02); cut(np.where(plastic, r - 25, 99), 4, .95, .7)                                              # the tow eye's cover

    # ---- the tailpipes: a bright rim, a dark throat
    for s in (-1, 1):
        d = np.hypot(x - s * .0535, y - .2725) * 1024; near = np.isin(T, np.nonzero(np.isin(lab, pipes))[0]) & (z > 2.0) & (d < 62)
        rim = np.exp(-((d - 47) / 4.2) ** 2); ring = np.stack([rim * 98 + 16, rim * 97 + 16, rim * 95 + 17], -1) * (.72 + .28 * np.clip((y - .2725) / .05, -1, 1))[..., None]
        O = np.where(near[..., None], ring, O)

    # what no dot saw is filled from beside it, so a smaller copy never draws the background in
    i = distance_transform_edt(~m, return_indices=True)[1]; O = O[i[0], i[1]]
    Image.fromarray(O.round().clip(0, 255).astype('u1')).save(f'{out}/gt3rs.rear.png')
    Image.fromarray(np.where((m & mine[T])[..., None], (O * 1.6).clip(0, 255), 0).astype('u1')).save(f'{out}/look.png')
    bits = np.packbits(mine, bitorder='little')
    json.dump({'of': made, 'box': [X0, X1, V0, V1], 'tilt': TILT, 'n': int(len(I)), 'tris': base64.b64encode(bits.tobytes()).decode()}, open(path.replace('.glb', '.rear.json'), 'w'))
    print('triangles', int(mine.sum()), 'of', len(I))


if __name__ == '__main__': main(sys.argv[1], sys.argv[2])
