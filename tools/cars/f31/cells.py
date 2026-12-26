# where each drawn thing stands in the one picture (1024 x 512) and how it is laid on the body: straight from before it, 900 dots a metre.
# name: (left, top, dots a metre, the way across in (x, z), its least, the highest y)
import numpy as np
from lines import LAMP, TAIL, KIDNEY, SIDE_IN, MID_IN
W, H = 1024, 512
def cell(left, top, k, way, line=None, pad=.004, box=None):
    s = [x * way[0] + z * way[1] for x, _, z in line] if line else box[:2]; y = [q[1] for q in line] if line else box[2:]
    return (left, top, k, way, min(s) - pad, max(y) + pad, max(s) - min(s) + 2 * pad, max(y) - min(y) + 2 * pad)
CELL = {'lamp': cell(4, 4, 890, (.73, .68), LAMP), 'tail': cell(516, 4, 890, (.75, -.66), TAIL), 'kidney': cell(4, 200, 900, (1, 0), KIDNEY), 'sidein': cell(312, 200, 880, (.91, .41), SIDE_IN),
        'midin': cell(4, 344, 900, (1, 0), [q for q in MID_IN if q[0] >= 0]), 'plate': cell(312, 344, 900, (1, 0), box=(-.26, .26, 0, .11), pad=0), 'roundel': cell(752, 200, 1150, (1, 0), box=(-.041, .041, -.041, .041), pad=0), 'badge': cell(856, 200, 960, (1, 0), box=(0, .165, 0, .036), pad=0)}
def place(name, V):
    l, t, k, (a, b), s0, y1, *_ = CELL[name]; V = np.asarray(V, float); return np.stack([(l + (V[:, 0] * a + V[:, 2] * b - s0) * k) / W, 1 - (t + (y1 - V[:, 1]) * k) / H], 1)
