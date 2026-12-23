"""What grows and what fences it in, cut into the map's squares, for Pärnu and Rapla (CITY=rapla before it):

    python3 tools/prn/greensquares.py                # public/data/<city>/green/<sx>_<sz>.bin and list.json

from the whole town's two files, tools/prn/town/<city>-greens.bin (the land's kinds, greens_zones.py) and <city>-yards.bin (fences and hedges,
yards.py): both tools end by running this. A square's file comes to the game with the square and goes with it, as its kerbs do
(src/world/tln/greenfile.js, which reads Tallinn's the same way; Martin, 23 Dec 2026, of the ideas of Pärnu's optimization): the whole town's
lines as objects and its cells were some 10 MB on a phone's page.
A square, gzip: 4 Uint16: lines, 0, 0, 1; 160 x 160 cells of 4 m, a byte each; a line: Int32 x, z (cm), Uint16 points, Uint8 kind, Uint8 its colour
or width; a point: Int16 x, z from the point before (cm), Uint8 its height (2 cm). A line that runs through several squares is whole in each: the
game takes from it what has its middle in the square.
"""
import gzip, json, os, struct, sys
import numpy as np
os.environ.setdefault('CITY', 'parnu')
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'tartu'))
import frame

CITY = os.environ['CITY']
TOWN = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'town')
S, W, C = 640, 160, 4


def cut():
    meta = json.load(open(os.path.join(frame.DATA, 'meta.json')))['sector']
    G0 = meta['grid0']
    squares = frame.SQUARES if frame.TOWN else [k[:2] for k in meta['list'] if frame.mine(k)]
    raw = gzip.decompress(open(os.path.join(TOWN, f'{CITY}-greens.bin'), 'rb').read())
    w, h = struct.unpack('<2H', raw[:4])
    grid = np.frombuffer(raw[4:], 'uint8').reshape(h, w)
    X0, Z0 = frame.GREEN[:2]
    lines = {}
    raw = gzip.decompress(open(os.path.join(TOWN, f'{CITY}-yards.bin'), 'rb').read())
    assert raw[:4] == b'PYD1'
    o = 8
    for _ in range(struct.unpack('<I', raw[4:8])[0]):
        x, z, n, kind, v = struct.unpack('<2iH2B', raw[o:o + 12])
        end = o + 12 + n * 5
        p = np.frombuffer(raw[o + 12:end], np.dtype([('x', '<i2'), ('z', '<i2'), ('h', 'u1')]))
        px, pz = (x + np.cumsum(p['x'].astype(int))) / 100, (z + np.cumsum(p['z'].astype(int))) / 100
        # (2.5 m past a square's edge too: no shrub is planted into a fence just over it, and the ground knows it stands there)
        for sx in range(int((px.min() - 2.5 - G0) // S), int((px.max() + 2.5 - G0) // S) + 1):
            for sz in range(int((pz.min() - 2.5 - G0) // S), int((pz.max() + 2.5 - G0) // S) + 1):
                lines.setdefault((sx, sz), []).append(raw[o:end])
        o = end
    folder = os.path.join(frame.DATA, 'green')
    os.makedirs(folder, exist_ok=True)
    # (a town at the end of a city's road, or the city, has its squares in the same folder and list)
    at, theirs = os.path.join(folder, 'list.json'), dict(files=[], bare=[])
    not_mine = lambda n: not frame.mine(tuple(int(v) for v in n.split('_')))
    if os.path.exists(at): theirs = {k: [n for n in v if not_mine(n)] for k, v in json.load(open(at)).items()}
    for f in os.listdir(folder):
        if f[:-4] not in theirs['files']: os.remove(os.path.join(folder, f))
    files, bare, total = theirs['files'], theirs['bare'], 0
    for sx, sz in squares:
        z = np.zeros((W, W), 'uint8')
        a, b = round((G0 + sx * S - X0) / C), round((G0 + sz * S - Z0) / C)
        x0, x1, z0, z1 = max(0, a), min(w, a + W), max(0, b), min(h, b + W)
        if x1 > x0 and z1 > z0: z[z0 - b:z1 - b, x0 - a:x1 - a] = grid[z0:z1, x0:x1]
        l = lines.get((sx, sz), [])
        if not z.any() and not l: bare.append(f'{sx}_{sz}'); continue
        t = gzip.compress(struct.pack('<4H', len(l), 0, 0, 1) + z.tobytes() + b''.join(l), 9, mtime=0)
        open(os.path.join(folder, f'{sx}_{sz}.bin'), 'wb').write(t)
        files.append(f'{sx}_{sz}'); total += len(t)
    open(os.path.join(folder, 'list.json'), 'w').write(json.dumps(dict(files=files, bare=bare), separators=(',', ':')) + '\n')
    print(CITY, len(files), 'squares', total // 1024, 'KB,', len(bare), 'bare; the fullest', max(map(len, lines.values())), 'lines')


if __name__ == '__main__': cut()
