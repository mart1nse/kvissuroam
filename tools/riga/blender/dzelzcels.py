"""The railway bridge of 1914 as it was built again after both wars: five steel arches of 87 m, two trusses each, 20 m over the tracks they carry on their hangers.

    /tmp/bv/bin/python tools/riga/blender/dzelzcels.py

The two tracks' own slab, rails, wires and the railing beside them are tools/riga/rails.py's (src/world/hel/rails.js); here is what holds them up. Measured on the
laser scan: every node of the trusses (NODES, half an arch, the other half its mirror), the hangers, the cross frames, the piers. s runs from the Old Town's bank.
"""
from bridgekit import *

SPAN, W, DECK = 87.154, 5.1, 9.9                # an arch's length, its trusses' distance from the middle, the slab
TOP = [(0, 17.0), (9, 21.9), (18.2, 26.0), (28.2, 28.9), (38.3, 30.2), (43.577, 30.35)]
LOW = [(1.0, 10.2), (6.8, 15.0), (16.0, 19.3), (24.8, 22.4), (34.3, 24.3), (43.577, 24.7)]
WEB = [(0, 1), (1, 1), (1, 2), (2, 2), (2, 3), (3, 3), (3, 4), (4, 4), (4, 5)]          # top node, low node
STEEL, PALE, DARK = 0xb4babb, 0xc6cbcb, 0x9aa1a3


class Line(Bridge):
    """The railway's own line: no deck of the map lies there."""
    def __init__(self, name, a, d, long): self.name, self.first, self.a, self.d, self.len, self.sites, self.decks = name, 1, np.array(a, float), np.array(d) / math.hypot(*d), long, [], []
    def Y(self, s, o=0.0): return DECK


B = Line('dzelzcels', (652.6, 916.4), (-0.78528, 0.61914), 5 * SPAN)
low = lambda t: float(np.interp(t, *zip(*LOW)))

for i in range(5):
    S, m, f = B.area(SPAN * (i + 0.5), 0.0, 10.0); at = lambda t, h: SPAN * i + (t if h == 0 else SPAN - t)
    for h in (0, 1):
        for e in (-1, 1):
            o = e * W; N = lambda q: (at(q[0], h), o, q[1]); st = 1 if h == 0 else -1
            for L_, w, d, c in ((TOP, 0.62, 0.8, PALE), (LOW, 0.62, 0.85, STEEL)):
                for a, b in zip(L_, L_[1:]): m.bar('paint', N(a), N(b), w, d, c, 'az')
            for a, b in WEB: m.bar('paint', N(TOP[a]), N(LOW[b]), 0.4, 0.42, STEEL, 'az')
            for q in TOP[1:] + LOW[1:]:                                             # the plates where the bars meet
                s = at(q[0], h); m.k.face('paint', [m.P(s + a, o + e * 0.34, 0, q[1] + b) for a, b in ((-0.85, -0.5), (0.85, -0.5), (0.85, 0.5), (-0.85, 0.5))], PALE, m.way(0, e))
            # hangers, two a panel
            for t in (6.8, 11.4, 16.0, 20.4, 24.8, 29.5, 34.3, 39.0, 43.577):
                if t > 43 and h: continue
                s = at(t, h); m.box('paint', s - 0.16, s + 0.16, o - 0.2, o + 0.2, DECK - 0.6, low(t) - 0.35, STEEL, 'tb')
        # between the two trusses: beams at every node, crosses in the roof, the frames' knees
        for j, q in enumerate(TOP[1:]):
            if j == 4 and h: continue
            m.bar('paint', (at(q[0], h), -W, q[1]), (at(q[0], h), W, q[1]), 0.36, 0.5, STEEL, 'az')
        for a, b in zip(TOP[:-1], TOP[1:]):
            for e in (-1, 1): m.bar('paint', (at(a[0], h), -W * e, a[1]), (at(b[0], h), W * e, b[1]), 0.26, 0.26, DARK, 'az')
        for j, q in enumerate(LOW[2:]):
            if j == 3 and h: continue
            s = at(q[0], h); m.bar('paint', (s, -W, q[1]), (s, W, q[1]), 0.34, 0.45, STEEL, 'az')
            t = TOP[min(j + 2, 5)] if j < 3 else TOP[5]
            for e in (-1, 1): m.bar('paint', (at(t[0], h), e * (W - 0.4), t[1] - 0.2), (s, 0, q[1] + 0.15), 0.24, 0.24, DARK, 'az')
        # the portal a train goes in by, and the feet of the arch at the slab
        for e in (-1, 1): m.box('paint', at(0, h) - 0.9, at(0, h) + 0.9, e * W - 0.5, e * W + 0.5, 8.1, 10.5, DARK, 'b')
        m.bar('paint', (at(6.8, h), -W, 15.0), (at(6.8, h), W, 15.0), 0.4, 0.55, STEEL, 'az')
        for e in (-1, 1): m.bar('paint', (at(6.8, h), e * W, 13.4), (at(6.8, h), e * (W - 1.7), 15.0), 0.24, 0.3, STEEL, 'az')
    # the girders the slab lies on, their stiffeners, the cross beams under it
    a, b = SPAN * i, SPAN * (i + 1)
    for e in (-1, 1):
        m.box('paint', a, b, e * W - 0.28, e * W + 0.28, 8.25, 9.72, STEEL, 'we'); m.box('paint', a, b, e * W - 0.42, e * W + 0.42, 8.12, 8.26, PALE, 'we')
        for n in range(20): s = a + SPAN * (n + 0.5) / 20; f.box('paint', s - 0.06, s + 0.06, *sorted((e * (W + 0.28), e * (W + 0.42))), 8.26, 9.72, PALE, 'tb')
    for n in range(20): s = a + SPAN * (n + 0.5) / 20; f.box('paint', s - 0.15, s + 0.15, -W + 0.28, W - 0.28, 8.5, 9.4, DARK, 'lrt')
    m.top('paint', [a, b], lambda s: -W, lambda s: W, 9.4 - DECK, dim(DARK, 0.7))
    m.k.face('paint', [m.P(s, o, 0, 9.35) for s, o in ((a, -W), (b, -W), (b, W), (a, W))], dim(DARK, 0.8), (0, 0, -1))
    # its pier, granite, and beside two of them the stumps of the first bridge's
    for s in ([a] if i else [a, ]) + ([b] if i == 4 else []):
        masonry(m, s, -6.5, 6.5, 4.4, 3.0, -1.6, 7.6, 0x94928f, 6)
        for e in (-1, 1): m.box('paint', s - 1.7, s + 1.7, e * W - 0.55, e * W + 0.55, 7.6, 8.14, DARK, 'b')
    for s, o in ((B.so(624, 895)), (B.so(422, 1057))):
        if a <= s < b: masonry(m, s, o - 6, o + 6, 4.6, 2.6, -1.6, 5.2, 0x8b8986, 4)
B.save()
