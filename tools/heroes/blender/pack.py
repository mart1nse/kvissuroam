# From $WORK/<name>.npz, .png, .json (people.py) to what the game reads (src/world/figure.js): public/data/heroes/<name>.bin and .webp. `python pack.py [names]`
#   <name>.bin: u32 length of the head | the head, JSON, spaces to a multiple of 4 | places 4 x int16 | normals 4 x int8 | places on the picture 2 x uint16, from its foot up |
#   bones 4 x uint8 | their shares 4 x uint8, 255 in all | triangles uint16: the whole figure's, then two thinner lists over the same points
#   head: n (points), lists [[first, how many corners], ...], bones, J (the joints as modelled, m), scale + at (a place = figure * scale + at), top
# At a shoulder, an elbow, a hip and a knee a bone of its own stands half way between the two it joins, or the limb would pinch flat where it bends.
import json, os, sys
import numpy as np
import garment as G
from PIL import Image
WORK = os.environ.get('WORK', '/root/bl/w'); OUT = os.path.join(os.path.dirname(__file__), '../../../public/data/heroes')
HALF = {'shoulder': ('chest', 'uarm'), 'elbow': ('uarm', 'farm'), 'hip': ('pelvis', 'thigh'), 'knee': ('thigh', 'shin')}
FAR = (.30, .085)

def halves(W, bones):
    W, bones = [w for w in W.T], list(bones); at = {b: i for i, b in enumerate(bones)}
    for h, (a, b) in HALF.items():
        for g in 'LR':
            i, j = at[a if a in at else a + g], at[b + g]; t = np.minimum(W[i], W[j]); W[i] = W[i] - t; W[j] = W[j] - t; W.append(2 * t); bones.append(h + g)
    return np.stack(W, 1), bones
def four(W):
    """the four bones that hold a point most, their shares in 255ths"""
    i = np.argsort(-W, axis=1)[:, :4]; w = np.take_along_axis(W, i, 1); w = w / w.sum(1, keepdims=True) * 255; q = np.floor(w).astype(int); d = np.argsort(-(w - q), axis=1)
    for r in range(4): q[np.arange(len(q)), d[:, r]] += (q.sum(1) < 255)
    return np.where(q > 0, i, 0), q
def hem(V, W, bones, shirt, J):
    """a shirt's hem hangs over both legs at once: how much of it goes with the thighs is a matter of its height alone, and which of them a soft one from side to side,
    or its front stands in a point between two legs that run, and they come through it beside that"""
    W = W.copy(); p, l, r = (bones.index(b) for b in ('pelvis', 'thighL', 'thighR')); i = np.flatnonzero(shirt); t = W[i, l] + W[i, r]; y = V[i, 1]; low = y < J['thighL'][1] + .12
    if not low.any(): return W
    side = np.sign(J['thighL'][0]); wide = abs(J['thighL'][0]) * 1.15; order = np.argsort(y); ys = np.linspace(y.min(), y[low].max(), 24); step = ys[1] - ys[0]
    share = np.array([np.percentile(t[np.abs(y - q) < step * 1.5], 80) if (np.abs(y - q) < step * 1.5).any() else 0 for q in ys]); share = np.minimum.accumulate(np.convolve(np.pad(share, 2, 'edge'), np.ones(5) / 5, 'valid'))
    to = np.where(low, np.interp(y, ys, share) * KEEP, t); k = np.clip(V[i, 0] * side / wide, -1, 1); k = .5 + .5 * k * (1.5 - .5 * k * k); part = 1 - t; body = W[i].copy(); body[:, [l, r]] = 0
    body *= ((1 - to) / np.maximum(part, 1e-4))[:, None]; body[part < 1e-3] = 0; body[part < 1e-3, p] = (1 - to)[part < 1e-3]; body[:, l] = to * k; body[:, r] = to * (1 - k); W[i] = np.where(low[:, None], body, W[i]); return W
KEEP = .85
def pack(name):
    m = np.load(f'{WORK}/{name}.npz'); j = json.load(open(f'{WORK}/{name}.json')); V, N, uv, F = m['V'], m['N'], m['uv'], m['F']; shirt = [p == 'top' for p in j['parts']]; W, bones = halves(hem(V, m['W'], j['bones'], np.array(shirt)[m['part']], j['J']), j['bones']); B, w = four(W)
    lists, tris, at = [], [], 0
    for f in (F, *(G.fewer(V, F, int(len(F) * k), turn=.004) for k in FAR)): lists.append([at, len(f) * 3]); at += len(f) * 3; tris.append(f)
    mid = (V.max(0) + V.min(0)) / 2; s = 32000 / np.abs(V - mid).max(); q = np.zeros((len(V), 4), '<i2'); q[:, :3] = np.round((V - mid) * s); n = np.zeros((len(V), 4), 'i1'); n[:, :3] = np.round(N * 127); u = np.round(np.clip(np.stack([uv[:, 0], 1 - uv[:, 1]], 1), 0, 1) * 65535).astype('<u2')
    head = json.dumps(dict(n=len(V), lists=lists, bones=bones, J={k: [round(x, 4) for x in v] for k, v in (j['J'] | dict(lip=j['lip'])).items()}, scale=1 / s, at=[round(float(x), 5) for x in mid], top=j['top']), separators=(',', ':')).encode(); head += b' ' * (-len(head) % 4)
    b = len(head).to_bytes(4, 'little') + head + q.tobytes() + n.tobytes() + u.tobytes() + B.astype('u1').tobytes() + w.astype('u1').tobytes() + np.concatenate(tris).astype('<u2').tobytes()
    os.makedirs(OUT, exist_ok=True); open(f'{OUT}/{name}.bin', 'wb').write(b); Image.open(f'{WORK}/{name}.png').convert('RGB').save(f'{OUT}/{name}.webp', quality=86, method=6); print(name, len(V), 'points', [l[1] // 3 for l in lists], 'triangles', len(b) // 1024, 'KB and', os.path.getsize(f'{OUT}/{name}.webp') // 1024, 'KB')
if __name__ == '__main__':
    for n in sys.argv[1:] or ['lifter', 'jogger', 'mint', 'lilac', 'dad', 'boy8', 'boy6', 'mum']: pack(n)
