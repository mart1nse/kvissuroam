"""Where Biķernieki has dried under the cars (27 Dec 2026; Martin: "mainly dry driven ideal line"): the middle of its worn line.

  python3 tools/riga/bikernieki/dryline.py       writes src/world/riga/bikdry.json, a point every 8 m of the lap

After line.py. The ground's program and the wheels' spray read it by way of src/world/riga/dry.js.
"""
import base64, json, os, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '../../../')
sys.path.insert(0, ROOT + 'tools/race')
from made_line import load_bake

B, d = load_bake('bikernieki'), json.load(open(ROOT + 'public/data/riga/bikernieki-line.json'))
worn = np.frombuffer(base64.b64decode(d['band']), np.uint8).reshape(d['rows'], d['cols']).astype(float)
q = (worn ** 2 * (np.arange(d['cols']) * d['od'] - d['e'])).sum(1) / np.maximum((worn ** 2).sum(1), 1)
n = 9                                                            # (evened over some 9 m: where it is darkest goes from side to side a little)
q = np.convolve(np.concatenate([q[-n:], q, q[:n]]), np.hanning(n + 2)[1:-1] / np.hanning(n + 2)[1:-1].sum(), 'same')[n:-n]
s = np.arange(0, len(q), 8.0)
x, z = B.centre(s); tx, tz = B.frame(s); at = q[s.astype(int)]
line = [[round(float(a), 1), round(float(b), 1)] for a, b in zip(x - tz * at, z + tx * at)]
json.dump({'line': line}, open(ROOT + 'src/world/riga/bikdry.json', 'w'), separators=(',', ':'))
print(len(line), 'points; off the middle by', np.round(np.percentile(at, [0, 10, 50, 90, 100]), 1))
