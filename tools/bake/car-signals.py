"""The amber of a scanned car's turn signals taken out of its lamp picture (Martin, 26 Dec 2026: "do no tlet braek lights and regular rear
ligths go over the corner signal lights").

A scan's rear lamps glow by a picture of their own, the emissive one in its GLB (`applyLights` in src/cars/models/kit.js turns it up on the
brakes). On two of the cars it had been painted over the whole lamp, the amber glass too: the Audi 200's whole upper row and a hand's breadth of
the LFA's lamp went red with every brake. What lies in a car's boxes here goes dark in that picture, the margin round it with it; the body's own
picture stays as it was (so its KTX2 does too).

  python3 tools/bake/car-signals.py [check]        (needs numpy and PIL; a second a car; run again it finds nothing left to do)

A new scan whose signals light up gets a line: metres out from the car's middle from .. to, and up from the road from .. to, measured on its rear
seen square on (the amber of the body's own picture there).
"""
import io, json, struct, sys
from pathlib import Path
import numpy as np
from PIL import Image

MODELS = Path(__file__).resolve().parents[2] / 'public/models'
AMBER = {
    'audi200': [(0.0, 0.69, 0.769, 1.0), (0.69, 0.81, 0.7755, 1.0), (0.81, 1.0, 0.779, 1.0)],      # (the row over the red one, from the plate's panel round the corner; the reverse lamp in it was dark already)
    'lfa': [(0.745, 0.806, 0.70, 1.0)],                                                          # (between the red corner and the red round lamps' panel)
}
MARGIN = 10      # (px of the picture round each lit piece that are painted for its mipmaps)
KINDS = {5120: np.int8, 5121: np.uint8, 5122: np.int16, 5123: np.uint16, 5125: np.uint32, 5126: np.float32}


def read(path):
    b = path.read_bytes()
    n = struct.unpack('<I', b[12:16])[0]
    j, at = json.loads(b[20:20 + n]), 20 + n
    return j, b[at + 8:at + 8 + struct.unpack('<I', b[at:at + 4])[0]]


def write(path, j, parts):
    """the GLB again, `parts` its buffer views' bytes in their order"""
    data = b''
    for view, part in zip(j['bufferViews'], parts):
        data += b'\0' * (-len(data) % 4)
        view['byteOffset'], view['byteLength'] = len(data), len(part)
        data += part
    data += b'\0' * (-len(data) % 4)
    j['buffers'][0]['byteLength'] = len(data)
    head = json.dumps(j, separators=(',', ':'), ensure_ascii=False).encode()
    head += b' ' * (-len(head) % 4)
    path.write_bytes(struct.pack('<4sII', b'glTF', 2, 28 + len(head) + len(data)) + struct.pack('<I4s', len(head), b'JSON') + head + struct.pack('<I4s', len(data), b'BIN\0') + data)


def numbers(j, data, i):
    a = j['accessors'][i]
    v, kind, k = j['bufferViews'][a['bufferView']], KINDS[a['componentType']], {'SCALAR': 1, 'VEC2': 2, 'VEC3': 3, 'VEC4': 4}[a['type']]
    size = np.dtype(kind).itemsize * k
    step, at = v.get('byteStride', size), v.get('byteOffset', 0) + a.get('byteOffset', 0)
    raw = np.frombuffer(data, np.uint8, (a['count'] - 1) * step + size, at)
    rows = np.lib.stride_tricks.as_strided(raw, (a['count'], size), (step, 1)).copy()
    out = rows.view(kind).reshape(-1, k).astype(np.float64)
    return np.maximum(out / np.iinfo(kind).max, -1) if a.get('normalized') else out


def places(prim, j, data, lit):
    """where on the car each texel lies that is lit (metres; nan where no part of the car reads it)"""
    at, uv = numbers(j, data, prim['attributes']['POSITION']), numbers(j, data, prim['attributes']['TEXCOORD_0']) * lit.shape[::-1]
    out = np.full(lit.shape + (3,), np.nan)
    for t in numbers(j, data, prim['indices']).astype(int).reshape(-1, 3):
        a, b, c = uv[t]
        x0, y0 = np.maximum(np.floor(uv[t].min(0)).astype(int) - 1, 0)
        x1, y1 = np.ceil(uv[t].max(0)).astype(int) + 1
        full = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(full) < 1e-9 or not lit[y0:y1, x0:x1].any():
            continue
        y, x = np.mgrid[y0:min(y1, lit.shape[0]), x0:min(x1, lit.shape[1])] + 0.5
        v = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / full
        w = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / full
        inside = (v > -0.02) & (w > -0.02) & (v + w < 1.02)
        spot = (1 - v - w)[..., None] * at[t[0]] + v[..., None] * at[t[1]] + w[..., None] * at[t[2]]
        out[y0:y1, x0:x1][inside] = spot[inside]
    for _ in range(MARGIN):
        for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            beside, none = np.roll(out, by, axis), np.isnan(out[..., 0])
            out[none] = beside[none]
    return out


def main(check):
    left = 0
    for car, boxes in AMBER.items():
        path = MODELS / f'{car}.glb'
        j, data = read(path)
        prim = next(p for m in j['meshes'] for p in m['primitives'] if 'emissiveTexture' in j['materials'][p['material']])
        image = j['images'][j['textures'][j['materials'][prim['material']]['emissiveTexture']['index']]['source']]
        parts = [data[v.get('byteOffset', 0):v.get('byteOffset', 0) + v['byteLength']] for v in j['bufferViews']]
        picture = np.array(Image.open(io.BytesIO(parts[image['bufferView']])).convert('RGB'))
        lit = picture.max(2) > 0
        spot = places(prim, j, data, lit)
        out, up = np.abs(spot[..., 0]), spot[..., 1]
        amber = lit & np.any([(out >= x0) & (out < x1) & (up >= y0) & (up < y1) for x0, x1, y0, y1 in boxes], axis=0)
        print(f'{car}: {amber.sum()} of {lit.sum()} lit pixels lie on its amber')
        if check or not amber.any():
            left += int(amber.sum())
            continue
        picture[amber] = 0
        png = io.BytesIO()
        Image.fromarray(picture).save(png, 'PNG', optimize=True)
        was, parts[image['bufferView']] = len(parts[image['bufferView']]), png.getvalue()
        write(path, j, parts)
        print(f'  written, its lamp picture {was / 1000:.1f} -> {len(png.getvalue()) / 1000:.1f} KB')
    return left


if __name__ == '__main__':
    sys.exit(1 if main('check' in sys.argv[1:]) else 0)
