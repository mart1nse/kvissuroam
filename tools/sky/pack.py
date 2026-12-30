"""The sky's pictures as the game fetches them (src/sky/skypics.js): grey WebP pictures one after another in one file, the list of them
at its head, two and two for the graphics card (a cover with a light, or two lights). A half-size file beside each is a phone's."""
import io, json, os, struct
import numpy as np
from PIL import Image


def webp(v, q):
    b = io.BytesIO(); Image.fromarray(v, 'L').save(b, 'WEBP', quality=q, method=6); return b.getvalue()


def half(v): return ((v[::2, ::2].astype(np.uint16) + v[1::2, ::2] + v[::2, 1::2] + v[1::2, 1::2] + 2) // 4).astype(np.uint8)


def write(path, pics, pairs, info, q=90, small=True):
    """pics: {name: float picture 0..1}; pairs: [(the pair's name, first, second)]"""
    v = {k: np.clip(p * 255 + 0.5, 0, 255).astype(np.uint8) for k, p in pics.items()}
    for end, less in (('', False), ('-s', True)) if small else (('', False),):
        blobs = [(k, webp(half(p) if less else p, q)) for k, p in v.items()]
        head = json.dumps({'pics': [[k, len(b)] for k, b in blobs], 'pairs': [list(p) for p in pairs], 'info': info}, separators=(',', ':')).encode()
        with open(path + end + '.bin', 'wb') as f:
            f.write(struct.pack('<I', len(head)) + head)
            for _, b in blobs: f.write(b)
        print(f'{os.path.basename(path)}{end}.bin: {os.path.getsize(path + end + ".bin") / 1e3:.0f} KB')
