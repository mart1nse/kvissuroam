"""Makes the trees of a page with the new look (src/trees/), one file a kind: public/data/trees/<kind>.bin and <kind>-s.bin, the phone's and
the lower levels', at half the picture and a lighter crown.
  /tmp/bv/bin/python tools/trees/build.py lime oak        (about a minute a kind; a few side by side, one kind each)
  <kind>-open, -full, -old, -great: the same leaves on another crown; its file is the tree alone and takes the pictures of <kind>'s
  --draft  fewer rays, to look at a shape    --mesh  the crowns again on the leaves already drawn (/tmp/trees/<kind>.npz)
What is in a file: four pictures in grey WebP, two and two for a texture of two channels (rgpack.js packs them for the card):
  a  cover, light     b  tone, tilt        (sprays.py and bark.py say what they are; the sprays stand in the left 768 px, two and two, bark in the right 256)
and the tree: place (three signed 16 bit figures over `big`), picture place (two of 16 bit), light from +x, -x, +z, -z and above and the sky's (square roots
in bytes), leaf or wood, which way the crown faces there, the mark of a wood's spruce, and its triangles."""
import sys, os, json, struct, io
import numpy as np
from PIL import Image
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprays, bark, crown

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '../../public/data/trees'); TMP = '/tmp/trees'
KINDS = ['lime', 'birch', 'oak', 'aspen', 'spruce', 'pine', 'maple', 'rowan', 'elm', 'ash', 'lime-open', 'birch-open', 'oak-open', 'maple-open', 'pine-full', 'pine-half', 'spruce-full', 'lime-old', 'oak-old', 'maple-old', 'lime-great', 'oak-great', 'chestnut', 'lilac']


def leaves(kind, spp):
    import light
    a = {k: np.zeros((1024, 1024), np.float32) for k in ('cover', 'light', 'tone', 'tilt')}; a['tilt'][:] = 0.5
    for v in range(4):
        g = sprays.spruce(v) if kind == 'spruce' else sprays.pine(v) if kind == 'pine' else sprays.blooms(kind) if kind in sprays.BLOOM and v == 3 else sprays.broad(kind, v)
        p = light.pictures(*g, spp=spp, tmp=f'{TMP}/{kind}.exr'); x, y = (v % 2) * 384, (v // 2) * 512
        for k, q in zip(('cover', 'light', 'tone', 'tilt'), p): a[k][y:y + 512, x:x + 384] = q
    # the clear pixels take what the leaves nearest them are, or the smaller copies mix black into every edge
    from scipy.ndimage import distance_transform_edt
    for v in range(4):
        x, y = (v % 2) * 384, (v // 2) * 512; s = (slice(y, y + 512), slice(x, x + 384)); c = a['cover'][s]; i = distance_transform_edt(c < 0.5, return_distances=False, return_indices=True); w = np.clip(c * 1.6, 0, 1)
        for k in ('light', 'tone', 'tilt'): q = a[k][s]; a[k][s] = q * w + q[i[0], i[1]] * (1 - w)
    l, t, n = bark.bark(kind); a['cover'][:, 768:] = 1; a['light'][:, 768:] = l * 0.5; a['tone'][:, 768:] = t * 0.12; a['tilt'][:, 768:] = n
    return a


def grey(a, q):
    b = io.BytesIO(); Image.fromarray(np.clip(np.rint(a * 255), 0, 255).astype(np.uint8), 'L').save(b, 'WEBP', quality=q, method=6); return b.getvalue()


def write(path, a, m, small, own=True):
    if small:
        half = lambda x: x.reshape(512, 2, 512, 2).mean((1, 3)); c = np.maximum(a['cover'], 1e-3); b = {k: half(a[k] * c) / half(c) for k in ('light', 'tone', 'tilt')}; b['cover'] = half(a['cover']); a = b
    # (light: a leaf in the open is some 0.4 here; twice that uses the byte better. Square root, as the clouds': dark leaves keep their steps)
    pics = [grey(a['cover'], 88), grey(np.sqrt(np.clip(a['light'] * 2, 0, 1)), 80), grey(a['tone'], 82), grey(a['tilt'], 50)] if own else []
    V, big = m['V'], float(np.abs(m['V']).max()); n = len(V); b8 = lambda x: np.clip(np.rint(x * 255), 0, 255).astype(np.uint8)
    pos = np.zeros((n, 4), np.int16); pos[:, :3] = np.rint(V / big * 32767); uv = m['UV'].copy(); uv = np.rint(np.stack([uv[:, 0], uv[:, 1] / 8 + 0.0], 1) * 65535).astype(np.uint16)      # (up the picture's height eight times over: the bark repeats)
    nor = np.zeros((n, 4), np.int8); nor[:, :3] = np.rint(m['N'] * 127); la = b8(np.sqrt(m['L'][:, :4])); lb = np.stack([b8(np.sqrt(m['L'][:, 4])), b8(np.sqrt(m['S'])), b8(m['K']), np.clip(np.rint(128 + 127 * m['W']), 0, 255).astype(np.uint8)], 1)
    blobs = [pos, uv, nor, la, lb, m['F'].astype(np.uint16)]; names = ['pos', 'uv', 'nor', 'la', 'lb', 'idx']
    data = [*pics, *[x.tobytes() for x in blobs]]; data = [d + b'\0' * (-len(d) % 4) for d in data]; np_ = len(pics)
    head = dict(size=1024 if not small else 512, pics=[len(d) for d in data[:np_]], mesh={k: [len(d), len(x)] for k, d, x in zip(names, data[np_:], blobs)}, big=big, half=round(m['half'], 4), wood=bool(m['marked']), top=round(m['top'], 4), H=m['H'], C=m['C'], stem=[[round(float(q), 5) for q in p] for p in m['stem']])
    h = json.dumps(head).encode(); h += b' ' * (-(len(h) + 4) % 4)
    open(path, 'wb').write(struct.pack('<I', len(h)) + h + b''.join(data)); print(os.path.basename(path), round(os.path.getsize(path) / 1024), 'KB', [round(len(d) / 1024) for d in data], m['stats'], flush=True)


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); os.makedirs(TMP, exist_ok=True); draft = '--draft' in sys.argv
    for kind in [k for k in sys.argv[1:] if k[0] != '-'] or KINDS:
        base = kind.split('-')[0]; f = f'{TMP}/{base}.npz'
        if ('--mesh' in sys.argv or base != kind) and os.path.exists(f): a = dict(np.load(f))
        else: a = leaves(base, 24 if draft else 96); np.savez(f, **a)
        cover = [float(a['cover'][(v // 2) * 512:(v // 2) * 512 + 512, (v % 2) * 384:(v % 2) * 384 + 384].mean()) for v in range(4)]
        for small in (False, True): write(f'{OUT}/{kind}{"-s" if small else ""}.bin', a, crown.build(kind, small, cover, a['cover']), small, base == kind)
