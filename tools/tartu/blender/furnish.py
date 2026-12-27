"""What the real rooms of Pärnu's and Rapla's sights have in them, seen on photographs of each (27 Dec 2026, Martin: "do a realism update to all the insides
you are building or alreaedy built, use whatever tools needed to get photos or layouts"): spot lamps, glazed doors, niches, shutters, baths, instruments,
framed pictures, folded walls, country chairs, antlers. On top of halls.py and sights.py; a recipe says `from furnish import *` and has all three. No photograph and no
person of one is in here: a portrait is a soft field of colour."""
from shapely import affinity                                             # noqa: F401
from sights import *                                                   # noqa: F401,F403

INKY, SMOKE, CLAY = 0x2c2a2b, 0x4a4643, 0xb98a6c


_finish = finish                                                         # noqa: F405
def finish(**o):                                                         # noqa: F811
    """What is of wood here is sawn and planed: oiled wood shows its fine staves (`strips`), painted wood its paint alone. (`wood` is the grain of rough planks out of doors: on
    a pew or a table it is waves a hand wide.)"""
    for f in kit('in').f:
        if f.part == 'lit wood': r, g, b = np.mean([c[:3] for c in f.c], 0); f.part = 'lit strips' if r > g > b and b < 0.55 * r else 'lit render'
    _finish(**o)


def framed(line, s, w): return Line(line.p(s - w / 2), line.p(s + w / 2), line.n)
def back(line, o=0.0):
    """The same wall looked at from its other side, o behind it."""
    return Line(line.p(line.L, -o), line.p(0, -o), (-line.n[0], -line.n[1]))
def lamp(u, v, y, power): H.lamps.append((u, v, y, power))


# ---------------------------------------------------------------- lamps
def can(k, u, v, y, power=1.6, col=INKY, r=0.07, h=0.18, glow=0xffe9c4, up=None):
    """A spot lamp: a small dark tube, bright underneath (up: the height of what it hangs from, by a thin rod)."""
    k.lathe('lit render', u, v, [(r, y), (r, y + h), (0.0, y + h)], col, 6, cap=False); k.face('lamp', [(u + r * math.cos(a), v + r * math.sin(a), y + 0.01) for a in (0.5, 1.55, 2.6, 3.64, 4.7, 5.76)][::-1], glow, (0, 0, -1), True)
    if up: k.bar('lit render', (u, v, y + h), (u, v, up), 0.02, 0.02, col, 'az')
    if power: lamp(u, v, y - 0.12, power)
def track(k, a, b, y, n, power=1.6, col=INKY, up=None):
    """A dark rail under the ceiling with n spots on it."""
    k.bar('lit render', (*a, y), (*b, y), 0.05, 0.05, col, 'az')
    for i in range(n): t = (i + 0.5) / n; u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; can(k, u, v, y - 0.2, power, col)
    if up:
        for t in (0.08, 0.92): u, v = a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t; k.bar('lit render', (u, v, y), (u, v, up), 0.02, 0.02, col, 'az')
def tube(k, u, v, y, h, r=0.09, up=None, col=0xfff3df, power=1.2):
    """A long white lamp that hangs upright."""
    k.lathe('lamp', u, v, [(0.0, y), (r, y + 0.02), (r, y + h), (0.0, y + h)], col, 6, cap=False)
    if up: k.bar('lit render', (u, v, y + h), (u, v, up), 0.015, 0.015, SMOKE, 'az')
    if power: lamp(u, v, y - 0.2, power)
def sconce(k, line, s, y, o=0.0, power=1.2, w=0.42, col=WHITE):
    """A lamp on a wall that throws its light up."""
    line.block(k, 'lit render', s - w / 2, s + w / 2, o, o + 0.14, y, y + 0.07, col, 'it'); line.sheet(k, 'lamp', s - w * 0.4, s + w * 0.4, y + 0.09, y + 0.34, 0xffe2b0, o + 0.012, True); lamp(*line.p(s, o + 0.35), y + 0.4, power)
def bell(k, u, v, y, up, r=0.2, col=0xf1ede2, power=1.8, rod=SMOKE):
    """A small lamp with a shade like a bell, on a rod."""
    k.lathe('lit render', u, v, [(r, y), (r * 0.8, y + r * 0.45), (r * 0.25, y + r * 0.8), (0.03, y + r * 1.3)], col, 8, cap=False); k.lathe('lamp', u, v, [(0.0, y - 0.03), (r * 0.5, y + 0.01), (r * 0.86, y + 0.02)], 0xffe6ba, 8, cap=False); k.bar('lit render', (u, v, y + r * 1.2), (u, v, up), 0.02, 0.02, rod, 'az'); lamp(u, v, y - 0.15, power)
def gantry(k, a, b, y, n, up, power=2.7, col=0xb9bec2):
    """A truss of steel tubes with n lamps hung from it."""
    q = Line(a, b, (0, 1) if abs(b[0] - a[0]) > 1 else (1, 0)); m = round(q.L / 0.55); bar = lambda s0, o0, h0, s1, o1, h1, w: k.bar('lit render', q.P(s0, o0, y + h0), q.P(s1, o1, y + h1), w, w, col, 'az')
    for o, h in ((-0.2, 0.0), (0.2, 0.0), (0.0, 0.36)): bar(0, o, h, q.L, o, h, 0.05)
    for j in range(m): x0, x1, o = q.L * j / m, q.L * (j + 1) / m, -0.2 if j % 2 else 0.2; bar(x0, o, 0, x1, 0, 0.36, 0.025); bar(x0, 0, 0.36, x1, -o, 0, 0.025)
    for j in range(n): can(k, *q.p(q.L * (j + 0.5) / n), y - 0.42, power, r=0.13, h=0.3)
    for x in (0.4, q.L - 0.4): k.bar('lit render', q.P(x, 0, y + 0.36), q.P(x, 0, up), 0.02, 0.02, INKY, 'az')
def cups(k, u, v, y, up, r=0.55, n=5, col=BRASS, glow=0xfff0d6, power=1.4, cup=0.11):
    """A lamp of bent arms with an open glass cup on each."""
    k.lathe('lit render', u, v, [(0.0, y - 0.22), (0.07, y - 0.14), (0.04, y), (0.06, y + 0.3), (0.0, y + 0.4)], col, 7, cap=False); k.bar('lit render', (u, v, y + 0.35), (u, v, up), 0.03, 0.03, col, 'az')
    for i in range(n):
        a = 2 * math.pi * (i + 0.25) / n; c, s = math.cos(a), math.sin(a); k.tube('lit render', [(u + c * 0.05, v + s * 0.05, y - 0.05), (u + c * r * 0.6, v + s * r * 0.6, y - 0.2), (u + c * r, v + s * r, y)], 0.018, col, 4); k.lathe('lamp', u + c * r, v + s * r, [(0.03, y), (cup, y + 0.06), (cup * 1.25, y + cup * 1.7)], glow, 7, cap=False)
    for i in range(2): lamp(u + r * 0.5 * (1 - 2 * i), v, y - 0.35, power)
def slatted(k, u, v, y, r=0.32, up=None, col=INKY, power=1.6, n=10, glow=0xffd9a0):
    """A lamp in a ball of dark slats."""
    k.lathe('lamp', u, v, [(0.0, y - 0.13), (0.12, y - 0.06), (0.13, y + 0.06), (0.0, y + 0.13)], glow, 6, cap=False)
    for i in range(n):
        a = math.pi * 2 * i / n; q = [(u + r * math.cos(t) * math.cos(a), v + r * math.cos(t) * math.sin(a), y + r * math.sin(t)) for t in (-1.3, -0.65, 0.0, 0.65, 1.3)]; [k.bar('lit render', b, c, 0.035, 0.012, col, 'az') for b, c in zip(q, q[1:])]
    if up: k.bar('lit render', (u, v, y + r), (u, v, up), 0.015, 0.015, col, 'az')
    lamp(u, v, y - r - 0.1, power)


# ---------------------------------------------------------------- on a wall
def fan(k, line, op, o, col, across=4, w=0.05, glow=None, part='lit render', rings=1, back=False):
    """The bars of a round arch's upper part, from its spring up (glow: a pane behind them)."""
    y, r = op.spring, op.w / 2; h = op.y1 - y; skip = 'baz' if back else 'taz'
    if glow is not None: sheet(k, 'lamp', line, op.poly().intersection(box(op.s - r, y, op.s + r, op.y1 + 1)), glow, o - 0.02, back, max(1.2, h), True)
    line.block(k, part, op.s - r, op.s + r, o - w / 2, o + w / 2, y - w, y + w, col, 'az')
    for i in range(1, across): a = math.pi * i / across; k.bar(part, line.P(op.s + 0.12 * r * math.cos(a), o, y + 0.12 * h * math.sin(a)), line.P(op.s + r * math.cos(a), o, y + h * math.sin(a)), w, w, col, 'az')
    for j in range(rings):
        t = (j + 1) / (rings + 1); P = [line.P(op.s + r * t * math.cos(math.pi * i / 8), o, y + h * t * math.sin(math.pi * i / 8)) for i in range(9)]; [k.bar(part, a, b, w, w, col, 'az') for a, b in zip(P, P[1:])]
def glazed(k, line, s, w, y, h, col=0xefeae0, o=0.0, glow=0xe7d6b4, leaves=2, rows=5, across=2, foot=0.55, frame=0.1):
    """A closed door of small panes with a lit room behind it, its panes o + 2 cm before the wall: its casing, its leaves, their boarded feet."""
    a, b = s - w / 2, s + w / 2; line.sheet(k, 'lamp', a, b, y + foot, y + h, glow, o + 0.02, True); line.sheet(k, 'lit render', a, b, y, y + foot, dim(col, 0.96), o + 0.04)
    for x0, x1, y0, y1 in ((a - frame, a, y, y + h + frame), (b, b + frame, y, y + h + frame), (a, b, y + h, y + h + frame)): line.block(k, 'lit wood', x0, x1, o, o + 0.09, y0, y1, col, 'ib')
    q = w / leaves
    for i in range(leaves):
        x = a + q * i
        for x0, x1 in ((x, x + 0.09), (x + q - 0.09, x + q)): line.block(k, 'lit wood', x0, x1, o + 0.02, o + 0.06, y + foot, y + h, col, 'itb')
        for j in range(1, across): line.block(k, 'lit render', x + q * j / across - 0.018, x + q * j / across + 0.018, o + 0.02, o + 0.04, y + foot, y + h, col, 'itb')
    for j in range(rows + 1): z = y + foot + (h - foot) * j / rows; end = j in (0, rows); line.block(k, 'lit render', a, b, o + 0.02, o + (0.065 if end else 0.045), z - (0.05 if end else 0.018), z + (0.05 if end else 0.018), col, 'iaz')
def leafdoor(k, line, s, w, y, h, col=OAK2, frame=None, o=0.03, panes=0, handle=BRASS, leaves=1, panels=3):
    """A closed wooden door (panes: how much of its height, from the top, is glass)."""
    a, b = s - w / 2, s + w / 2; f = dim(col, 0.86) if frame is None else frame
    line.sheet(k, 'lit wood', a, b, y, y + h, col, o)
    for x0, x1, y0, y1 in ((a - 0.1, a, y, y + h + 0.1), (b, b + 0.1, y, y + h + 0.1), (a, b, y + h, y + h + 0.1)): line.block(k, 'lit wood', x0, x1, 0.0, o + 0.05, y0, y1, f, 'ib')
    q = w / leaves; g = (h - 0.3) / panels
    for i in range(leaves):
        x = a + q * i
        for j in range(panels):
            lit = panes and (j + 1) / panels > 1 - panes; line.sheet(k, 'lamp' if lit else 'lit wood', x + 0.14, x + q - 0.14, y + 0.2 + g * j, y + 0.08 + g * (j + 1), 0xe2cda6 if lit else dim(col, 0.88), o + 0.015, bool(lit))
        if i: line.block(k, 'lit wood', x - 0.015, x + 0.015, o, o + 0.02, y, y + h, dim(col, 0.7), 'itb')
        z = x + (q - 0.1 if i < leaves - 1 or leaves == 1 else 0.1); line.block(k, 'lit render', z - 0.02, z + 0.02, o, o + 0.07, y + 1.0, y + 1.16, handle, 'i')
def niche(k, line, op, deep, col, part='lit render'):
    """A hollow in a wall whose face has been left out there: its cheeks and its back."""
    edge(k, part, line, op.pts(), 0.0, -deep, dim(col, 0.96), foot=op.y0 > H.floor + 0.1); sheet(k, part, line, op.poly(), col, -deep); a, b = op.s - op.w / 2, op.s + op.w / 2
    if op.y0 < H.floor + 0.1: k.face('lit slabs', [line.P(a, 0, op.y0), line.P(b, 0, op.y0), line.P(b, -deep, op.y0), line.P(a, -deep, op.y0)], dim(col, 0.8), (0, 0, 1))
def cornice(k, line, y, prof, col, s0=None, s1=None, part='lit render', step=2.4):
    """A moulding along a wall inside, prof [(how far out, how high)...] from y up; it stops short of the corners by its own depth, or its ends would lie in the next one's and be dark."""
    d = max(o for o, _ in prof); s0, s1 = d if s0 is None else s0, line.L - d if s1 is None else s1; n = max(1, round((s1 - s0) / step))
    for o, h in prof:
        for j in range(n): line.block(k, part, s0 + (s1 - s0) * j / n, s0 + (s1 - s0) * (j + 1) / n, 0.0, o, y, y + h, col, 'i' + ('a' if j else '') + ('z' if j < n - 1 else ''))
        y += h
def patches(k, line, n, y0, y1, col, ops=(), part='lit render', big=0.8):
    """What is left of the plaster on a wall of bare brick."""
    out = Polygon()
    for _ in range(n):
        s, y, r = rnd.uniform(0, line.L), rnd.uniform(y0, y1), big * rnd.uniform(0.3, 1.0); m = 9; out = out.union(unary_union([Polygon([(s + dx + r * q * (0.7 + 0.5 * rnd.random()) * math.cos(2 * math.pi * i / m), y + dy + r * q * 0.55 * (0.7 + 0.5 * rnd.random()) * math.sin(2 * math.pi * i / m)) for i in range(m)]).buffer(0) for dx, dy, q in ((0, 0, 1.0), (r * 0.9, r * 0.25, 0.6), (-r * 0.7, -r * 0.3, 0.7))]))
    out = out.intersection(box(0.05, y0, line.L - 0.05, y1)); out = out.difference(unary_union([o.poly(0.12) for o in ops])) if ops else out; sheet(k, part, line, out.simplify(0.03), lambda u, v, y: dim(col, 0.97 + 0.07 * math.sin(u * 1.7 + v * 1.3 + y * 2.1)), 0.012, size=1.6)
def shutters(k, line, s0, s1, y0, y1, o=0.02, col=0xefece2, n=None, slat=0.13, glow=0xfff4dc, light=0.7):
    """A window behind white wooden shutters: bright lines between their slats."""
    n = n or max(1, round((s1 - s0) / 0.75)); q = (s1 - s0) / n; m = max(3, round((y1 - y0 - 0.2) / slat)); line.sheet(k, 'lamp', s0, s1, y0, y1, glow, o, True)
    for i in range(n):
        a, b = s0 + q * i, s0 + q * (i + 1)
        for x0, x1 in ((a, a + 0.06), (b - 0.06, b)): line.block(k, 'lit render', x0, x1, o, o + 0.05, y0, y1, col, 'itb')
        for j in range(m): z = y0 + 0.1 + (y1 - y0 - 0.2) * j / m; line.sheet(k, 'lit render', a + 0.06, b - 0.06, z, z + (y1 - y0 - 0.2) / m * 0.66, dim(col, 0.97 + 0.05 * (j % 2)), o + 0.03)
    for z0, z1 in ((y0, y0 + 0.1), (y1 - 0.1, y1)): line.block(k, 'lit render', s0, s1, o, o + 0.055, z0, z1, col, 'iaz')
    lamp(*line.p((s0 + s1) / 2, o + 0.35), (y0 + y1) / 2, light * (s1 - s0))
def pictures(k, line, s0, s1, y, h=0.6, w=0.45, gap=0.3, cols=(0xc9b79a, 0x8fa3a6, 0xd9c7a8, 0x9a8f86), frame=INKY, o=0.0, mat=0xf2eee4, vary=0.0):
    """A row of framed pictures: a mat and a soft field of colour in each."""
    n = max(1, int((s1 - s0 + gap) / (w + gap))); x = (s0 + s1 - n * (w + gap) + gap) / 2
    for i in range(n):
        d = vary * (rnd.random() - 0.5); a, b, z = x, x + w, y + d; line.block(k, 'lit render', a, b, o, o + 0.03, z, z + h, frame, 'i'); m = min(w, h) * 0.08; line.sheet(k, 'lit render', a + m, b - m, z + m, z + h - m, mat, o + 0.034)
        c = rnd.choice(cols); m *= 2.4; t = z + m + (h - 2 * m) * (0.35 + 0.3 * rnd.random()); line.sheet(k, 'lit render', a + m, b - m, z + m, t, dim(c, 0.8), o + 0.038); line.sheet(k, 'lit render', a + m, b - m, t, z + h - m, dim(c, 1.12), o + 0.038); x += w + gap
def folds(k, line, s0, s1, y0, y1, col, o=0.0, step=1.3, deep=0.3, part='lit boards', shade=0.9):
    """A wall of plywood in folds, for the sound."""
    n = max(2, round((s1 - s0) / step)); n += n % 2; drape(k, line, s0, s1, y0, y1, col, o, (s1 - s0) / n, deep, part)
def slats(k, line, s0, s1, y0, y1, col, o=0.0, step=0.3, w=0.13, deep=0.07, part='lit wood', behind=None):
    """Upright slats on a wall (behind: the colour between them)."""
    if behind is not None: line.sheet(k, 'lit render', s0, s1, y0, y1, behind, o)
    for i in range(max(1, int((s1 - s0) / step))): a = s0 + step * i + (step - w) / 2; line.block(k, part, a, a + w, o, o + deep, y0, y1, dim(col, 0.95 + 0.1 * rnd.random()), 'itb')
def netting(k, line, s0, s1, y0, y1, o=0.0, col=0xd9d6cf, step=0.9): 
    """A railing's crossed wires."""
    n = max(1, round((s1 - s0) / step)); q = (s1 - s0) / n
    for i in range(n): a = s0 + q * i; k.bar('lit render', line.P(a, o, y0), line.P(a + q, o, y1), 0.018, 0.018, col, 'az'); k.bar('lit render', line.P(a + q, o, y0), line.P(a, o, y1), 0.018, 0.018, col, 'az')
def balusters(k, line, s0, s1, y, h=0.9, o=0.0, col=WOOD, step=0.24, r=0.045, turned=True):
    """A railing of turned posts."""
    line.block(k, 'lit wood', s0, s1, o - 0.06, o + 0.06, y + h - 0.08, y + h, col); line.block(k, 'lit wood', s0, s1, o - 0.05, o + 0.05, y, y + 0.08, col, 'b')
    for i in range(max(1, round((s1 - s0) / step))):
        p = line.p(s0 + (i + 0.5) * (s1 - s0) / max(1, round((s1 - s0) / step)), o); k.lathe('lit wood', *p, [(r * 0.6, y + 0.08), (r, y + 0.28), (r * 0.5, y + 0.5), (r, y + h - 0.2), (r * 0.6, y + h - 0.08)] if turned else [(r * 0.5, y + 0.08), (r * 0.5, y + h - 0.08)], dim(col, 1.08), 5, cap=False)


def antlers(k, line, s, y, w=0.7, col=0xcdb894, shield=0x5a3b2c):
    """A stag's antlers on their wooden shield."""
    line.block(k, 'lit wood', s - 0.09, s + 0.09, 0.0, 0.04, y - 0.16, y + 0.12, shield, 'i')
    for e in (-1, 1):
        q = [(0.04, 0.05, 0.08), (0.3, 0.22, 0.12), (0.46, 0.3, 0.36), (0.42, 0.34, 0.62)]; P = [line.P(s + e * a * w, b * w, y + h * w) for a, b, h in q]; [k.bar('lit render', a, b, 0.035, 0.035, col, 'az') for a, b in zip(P, P[1:])]
        for j, (a, b, h) in ((1, (0.34, 0.42, 0.34)), (2, (0.62, 0.4, 0.5))): k.bar('lit render', P[j], line.P(s + e * a * w, b * w, y + h * w), 0.026, 0.026, col, 'az')
def bottles(k, line, s0, s1, y, rows=4, step=0.44, o=0.3, col=0x6b4430, cols=(0x6d5630, 0x4a6a4a, 0xa0652f, 0xe0cb90, 0x3a4646, 0xece6d6, 0x8a3a32), each=0.15):
    """A bar's shelves with bottles before a warm light."""
    line.sheet(k, 'lamp', s0, s1, y, y + rows * step, 0xcf9f58, 0.02, True)
    for r in range(rows):
        z = y + r * step; line.block(k, 'lit wood', s0, s1, 0.0, o, z - 0.04, z, col, 'i')
        for j in range(int((s1 - s0 - 0.06) / each)):
            if rnd.random() < 0.08: continue
            a, h, w, c = s0 + 0.07 + each * j, step * (0.55 + 0.25 * rnd.random()), each * 0.3, rnd.choice(cols); line.sheet(k, 'lit render', a - w, a + w, z, z + h * 0.66, c, o * 0.7, True if r % 2 else False); line.sheet(k, 'lit render', a - w * 0.4, a + w * 0.4, z + h * 0.66, z + h, dim(c, 0.8), o * 0.7)
    for s in (s0, s1): line.block(k, 'lit wood', s - 0.04, s + 0.04, 0.0, o + 0.03, y - 0.04, y + rows * step + 0.06, col, 'i')
def ledge(k, line, s0, s1, y, col=WOOD, things=(0xd8cdb6, 0xb9a488, 0x8f7a63, 0xe7dfce), o=0.22, each=0.26):
    """A shelf on two brackets with mugs and jugs on it."""
    line.block(k, 'lit wood', s0, s1, 0.0, o, y, y + 0.05, col, 'i'); [line.block(k, 'lit wood', s, s + 0.05, 0.0, o * 0.8, y - 0.16, y, dim(col, 0.8), 'it') for s in (s0 + 0.1, s1 - 0.15)]
    for j in range(int((s1 - s0 - 0.1) / each)): h = 0.12 + 0.12 * rnd.random(); k.lathe('lit render', *line.p(s0 + 0.18 + j * each, o * 0.55), [(0.06, y + 0.05), (0.07, y + 0.05 + h * 0.5), (0.05, y + 0.05 + h)], rnd.choice(things), 6, cap=False)


def party(line, t, ops, y0, one, two, stop=None, jamb=None):
    """A wall between two rooms that look different: one and two are (surface, colour, how high) of its face on the line and of the other; jamb: its openings' cheeks."""
    i = kit('in'); inner(line, ops, y0, one[2], one[1], part=one[0]); l = back(line, t); inner(l, [Op(line.L - o.s, o.w, o.y0, o.y1, o.kind, o.n) for o in ops], y0, two[2], two[1], part=two[0]); x = 0.0
    for o in ops: edge(i, 'lit render', line, o.pts(), 0, -t, jamb or one[1], foot=False)
    for a, b in sorted((o.s - o.w / 2, o.s + o.w / 2) for o in ops if o.y0 < y0 + 0.5) + [(line.L, line.L)]:
        if a - x > 0.05: post(*line.p((x + a) / 2, -t / 2), (a - x) / 2, t / 2, stop or max(one[2], two[2]), line.d)
        x = b
    return l
def rubble(k, line, y0, y1, col=0xa08d7a, ops=(), n=None, stones=(0x9a9084, 0xb3a692, 0x8f7d6d, 0xa89885), big=0.24):
    """Field stones showing in an old brick wall, a few courses of them in stretches."""
    keep = unary_union([o.poly(0.1) for o in ops]) if ops else Polygon()
    for _ in range(n or int(line.L * (y1 - y0) * 0.7)):
        s, y, r = rnd.uniform(0.3, line.L - 0.3), rnd.uniform(y0 + 0.2, y1 - 0.2), big * rnd.uniform(0.6, 1.4)
        if math.sin(s * 0.9 + 1.3 * math.sin(y * 1.1)) < -0.15: continue
        q = Polygon([(s + r * rnd.uniform(0.75, 1.1) * math.cos(a), y + r * 0.72 * rnd.uniform(0.75, 1.1) * math.sin(a)) for a in np.arange(0, 6.2, 1.047)])
        if not q.intersects(keep): c = rnd.choice(stones); k.face('lit render', [line.P(a, 0.03, b) for a, b in list(q.exterior.coords)[:-1]], dim(c, 0.85 + 0.3 * rnd.random()), line.N)
def words(k, line, s, y, w, n, col=0xcfc8bc, o=0.02, h=0.035, step=0.075):
    """Lines of small print, as bars."""
    for j in range(n): line.sheet(k, 'lit render', s, s + w * (0.55 + 0.4 * rnd.random() if j % 6 == 5 else 0.92 + 0.08 * rnd.random()), y - step * j - h, y - step * j, col, o) if j % 6 != 0 or j == 0 else None
def wheel(k, c, r, way, col=0x3a3230, n=12, spokes=6, w=0.04):
    """A spoked wheel upright at c (u, v, its middle's height), rolling along `way`."""
    q = lambda a, t: (c[0] + way[0] * t * math.cos(a), c[1] + way[1] * t * math.cos(a), c[2] + t * math.sin(a)); P = [q(2 * math.pi * i / n, r) for i in range(n)]
    for a, b in zip(P, P[1:] + P[:1]): k.bar('lit render', a, b, w, w, col, 'az')
    for i in range(spokes): k.bar('lit render', c, q(2 * math.pi * i / spokes, r), w * 0.6, w * 0.6, col, 'az')


# ---------------------------------------------------------------- what stands on the floor
def covered(k, u, v, col, r=0.42, h=1.1, waist=0.0, glass=True):
    """A round table under a cloth to the floor (waist: a stretch cloth drawn in half way down)."""
    y = H.floor; k.lathe('lit render', u, v, [(r + 0.02, y), (r - 0.05 - waist, y + h * 0.5), (r - 0.03, y + h - 0.12), (r, y + h)], col, 14, cap=False); tiles(k, 'lit render', Point(u, v).buffer(r, 4), y + h, 1.5, dim(col, 1.1), 1); post(u, v, r, r, y + h)
    if glass: k.lathe('lit render', u, v, [(0.05, y + h), (0.06, y + h + 0.12), (0.02, y + h + 0.2)], 0xe8efef, 6)
def pews(k, u0, u1, v0, v1, look, step=1.0, col=0xece3cc, trim=0x7d5438, high=1.12):
    """Rows of church pews with shaped ends, those who sit there looking `look`; trim: the edge on their ends and backs."""
    along = abs(look[0]) > 0.5; w = 1 if look[0] + look[1] > 0 else -1; L = (u1 - u0) if along else (v1 - v0); y = H.floor
    END = [(-0.36, 0.0), (0.3, 0.0), (0.27, 0.3), (0.33, 0.52), (0.2, 0.66), (-0.08, 0.72), (-0.16, 0.95), (-0.12, high), (-0.25, high + 0.09), (-0.37, high)]
    for j in range(int(L / step + 0.1)):
        x = 0.42 + step * j if w > 0 else L - 0.42 - step * j; a, b = ((u0 + x, v0), (u0 + x, v1)) if along else ((u0, v0 + x), (u1, v0 + x)); l = Line(a, b, look)
        l.block(k, 'lit wood', 0.04, l.L - 0.04, -0.2, 0.25, y + 0.42, y + 0.47, dim(trim, 1.1), 'baz'); l.block(k, 'lit wood', 0.04, l.L - 0.04, -0.29, -0.23, y + 0.12, y + high - 0.06, col, 'baz'); l.block(k, 'lit wood', 0.0, l.L, -0.32, -0.19, y + high - 0.06, y + high, trim, 'az')
        for s in (0.0, l.L):
            for e in (-1, 1): k.face('lit wood', [l.P(s + e * 0.035, o, y + h) for o, h in END], col, (e * l.d[0], e * l.d[1], 0))
            for (o, h), (p, g) in zip(END[2:], END[3:]): k.face('lit wood', [l.P(s - 0.04, o, y + h), l.P(s + 0.04, o, y + h), l.P(s + 0.04, p, y + g), l.P(s - 0.04, p, y + g)], trim, (l.n[0] * (g - h), l.n[1] * (g - h), o - p + 0.01))
        post(*l.p(l.L / 2), l.L / 2, 0.26, y + 1.0, l.d)
def carpet(k, poly, y, col=0xb8353a, hem=0xd9b98a, w=0.12):
    """A runner with a pale stripe along its edges."""
    a, b, c, d = poly.bounds; tiles(k, 'lit render', poly, y, 1.4, lambda u, v: dim(col, 0.95 + 0.1 * rnd.random()), 1); wide = c - a > d - b
    for e in (0, 1): q = (b + 0.16 if e == 0 else d - 0.16 - w) if wide else (a + 0.16 if e == 0 else c - 0.16 - w); tiles(k, 'lit render', box(a, q, c, q + w) if wide else box(q, b, q + w, d), y + 0.006, 3.0, hem, 1)
def country(k, u, v, way, col=0x8a5a38, y=None):
    """A country chair: a thick seat on four splayed legs, a board for its back with a heart cut out; whoever sits in it looks along -way."""
    f = fy(u, v) if y is None else y; l = Line((u + way[1] * 0.22, v - way[0] * 0.22), (u - way[1] * 0.22, v + way[0] * 0.22), way); l.block(k, 'lit wood', 0, 0.44, -0.21, 0.2, f + 0.42, f + 0.47, col, 'b')
    for s, o in ((0.07, -0.15), (0.37, -0.15), (0.07, 0.14), (0.37, 0.14)): k.bar('lit wood', l.P(s, o, f + 0.43), l.P(s + (s - 0.22) * 0.45, o * 1.5, f), 0.045, 0.045, dim(col, 0.85), 'az')
    q = [(0.14, 0.47), (0.3, 0.47), (0.27, 0.62), (0.4, 0.82), (0.33, 0.98), (0.22, 0.93), (0.11, 0.98), (0.04, 0.82), (0.17, 0.62)]; b = back(l)
    for r, o, side in ((l, 0.2, 1), (b, -0.16, -1)): sheet(k, 'lit wood', r, Polygon([(s if side > 0 else 0.44 - s, f + h) for s, h in q]).buffer(0), col, o, size=9); k.face('lit wood', [r.P(0.22 + a, o + 0.008, f + h) for a, h in ((0, 0.72), (0.05, 0.79), (0.025, 0.83), (-0.025, 0.83), (-0.05, 0.79))], dim(col, 0.35), r.N)
def tub(k, u, v, way, L=1.75, w=0.8, col=0xf4f2ec, fill=None, y=None, h=0.62, solid=True):
    """A free-standing white bath, its length along `way`."""
    f = fy(u, v) if y is None else y; x, z = way; n = 14
    ring_ = lambda s, t, y_: [(u + x * L / 2 * s * math.cos(a) - z * w / 2 * t * math.sin(a), v + z * L / 2 * s * math.cos(a) + x * w / 2 * t * math.sin(a), y_) for a in (2 * math.pi * q / n for q in range(n))]
    A, T, I, W = ring_(0.8, 0.62, f + 0.02), ring_(1.0, 1.0, f + h), ring_(0.93, 0.88, f + h), ring_(0.8, 0.7, f + (h - 0.12 if fill is not None else 0.16))
    for q in range(n):
        p = (q + 1) % n; m = 2 * math.pi * (q + 0.5) / n; out = (x * math.cos(m) - z * math.sin(m), z * math.cos(m) + x * math.sin(m))
        k.face('lit render', [A[q], A[p], T[p], T[q]], col, (*out, -0.2)); k.face('lit render', [T[q], T[p], I[p], I[q]], dim(col, 1.03), (0, 0, 1)); k.face('lit render', [I[q], I[p], W[p], W[q]], dim(col, 0.94), (-out[0], -out[1], 0.3))
    k.face('lit render', W, dim(col, 0.9) if fill is None else fill, (0, 0, 1))
    if solid: post(u, v, L / 2, w / 2, f + 0.8, way)
def pot(k, u, v, h=2.0, r=0.32, col=CLAY, crown=0.7, solid=True, leaf=0x6f8f58):
    """A tall clay pot with a small tree in it: a stem and a round crown of broad leaves."""
    f = fy(u, v); k.lathe('lit render', u, v, [(r * 0.6, f), (r, f + 0.35), (r * 0.95, f + 0.6), (r * 0.7, f + 0.78), (0.0, f + 0.74)], col, 9, cap=False); k.bar('lit wood', (u, v, f + 0.7), (u + 0.04, v, f + h - crown * 0.4), 0.05, 0.05, 0x6e5a45, 'az')
    for i in range(26):
        a, t = i * 2.4, (i % 7) / 7; q = crown * (0.35 + 0.65 * rnd.random()); c, s = math.cos(a), math.sin(a); z = f + h - crown * 0.7 + crown * 1.3 * t; b = 0.17 + 0.08 * rnd.random(); g = dim(leaf, 0.75 + 0.55 * rnd.random())
        F = [(u + c * 0.06, v + s * 0.06, z), (u + c * q * 0.55 - s * b, v + s * q * 0.55 + c * b, z + 0.16), (u + c * q, v + s * q, z + 0.05), (u + c * q * 0.55 + s * b, v + s * q * 0.55 - c * b, z + 0.16)]
        for T in (F[:3], [F[0], F[2], F[3]]):                             # (folded along its middle; as one bent face its two sides would shade one another black)
            for up in (1, -1): k.face('lit render', T, g if up > 0 else dim(g, 0.7), (c * 0.01, s * 0.01, up))
    if solid: post(u, v, r, r, f + 1.4)
def lounger(k, u, v, way, col=0xe9e1d2, y=None, L=1.9, w=0.8, frame=0x6a4a34):
    """A low couch to lie on, its raised head at the end `way` points to."""
    f = fy(u, v) if y is None else y; l = Line((u - way[0] * L / 2, v - way[1] * L / 2), (u + way[0] * L / 2, v + way[1] * L / 2), (-way[1], way[0]))
    l.block(k, 'lit wood', 0.05, L - 0.05, -w / 2, w / 2, f + 0.1, f + 0.18, frame, 'b'); l.block(k, 'lit render', 0.0, L * 0.68, -w / 2, w / 2, f + 0.18, f + 0.36, col, 'bz')
    a, b = L * 0.68, L; T = [l.P(a, -w / 2, f + 0.36), l.P(a, w / 2, f + 0.36), l.P(b, w / 2, f + 0.78), l.P(b, -w / 2, f + 0.78)]; U = [(p[0], p[1], p[2] - 0.18) for p in T]
    k.face('lit render', T, dim(col, 1.03), (-way[0] * 0.8, -way[1] * 0.8, 1)); k.face('lit render', U, dim(col, 0.7), (way[0], way[1], -1))
    for i, n_ in ((0, l.I), (1, l.d + (0,)), (2, l.N)): p, q = T[i], T[(i + 1) % 4]; k.face('lit render', [p, q, U[(i + 1) % 4], U[i]], dim(col, 0.9), n_)
def piano(k, u, v, way, col=0x1f1d1e, y=None, solid=True):
    """A grand piano, its keys at the end that `way` points to, the lid up on its stick."""
    f = fy(u, v) if y is None else y; l = Line((u - way[0] * 0.95, v - way[1] * 0.95), (u + way[0] * 0.95, v + way[1] * 0.95), (-way[1], way[0])); P = [(1.9, -0.74), (1.9, 0.74), (0.75, 0.74), (0.35, 0.45), (0.08, 0.1), (0.0, -0.3), (0.12, -0.74)]
    at = lambda s, o, z: l.P(s, o, z); k.face('lit render', [at(s, o, f + 0.98) for s, o in P], 0x8f6d3f, (0, 0, 1))
    for (a, b), (c, d) in zip(P, P[1:] + P[:1]): n_ = (d - b, a - c); m = ((a + c) / 2 - 0.95, (b + d) / 2); n_ = n_ if n_[0] * m[0] + n_[1] * m[1] > 0 else (-n_[0], -n_[1]); k.face('lit render', [at(a, b, f + 0.68), at(c, d, f + 0.68), at(c, d, f + 1.02), at(a, b, f + 1.02)], col, (l.d[0] * n_[0] + l.n[0] * n_[1], l.d[1] * n_[0] + l.n[1] * n_[1], 0))
    l.block(k, 'lit render', 1.9, 2.12, -0.72, 0.72, f + 0.66, f + 0.74, col, 'a'); l.block(k, 'lit render', 1.92, 2.08, -0.64, 0.64, f + 0.74, f + 0.76, 0xf2efe6, 'bi')
    q = math.cos(0.62); Q = [(s, -0.74 + (o + 0.74) * q, f + 1.03 + (o + 0.74) * math.sin(0.62)) for s, o in P if s < 1.5] + [(1.45, -0.74, f + 1.03), (1.45, -0.74 + 1.48 * q, f + 1.03 + 1.48 * math.sin(0.62))]
    Q = [Q[-2], Q[-1]] + Q[:-2]; Q = [at(*p) for p in Q]; k.face('lit render', Q, col, (l.n[0] * -0.6, l.n[1] * -0.6, 0.8)); k.face('lit render', Q, dim(col, 1.4), (l.n[0] * 0.6, l.n[1] * 0.6, -0.8)); k.bar('lit render', at(0.9, 0.62, f + 1.0), at(0.9, 0.62 * q, f + 1.75), 0.025, 0.025, BRASS, 'az')
    for s, o in ((1.7, -0.6), (1.7, 0.6), (0.3, -0.2)): p = l.p(s, o); k.lathe('lit render', *p, [(0.05, f), (0.045, f + 0.1), (0.075, f + 0.68)], col, 5, cap=False)
    p = l.p(2.55); k.box('lit render', p[0] - 0.3, p[0] + 0.3, p[1] - 0.2, p[1] + 0.2, f + 0.42, f + 0.5, col, 'b'); k.box('lit render', p[0] - 0.04, p[0] + 0.04, p[1] - 0.04, p[1] + 0.04, f, f + 0.42, col, 'tb')
    if solid: post(*l.p(1.2), 1.4, 0.8, f + 1.4, l.d)
def seat(k, u, v, way, col=INKY, wood=None, y=None, w=0.46):
    """A light chair on thin legs, whoever sits in it looking along -way (as halls.py's chair)."""
    f = fy(u, v) if y is None else y; l = Line((u + way[1] * w / 2, v - way[0] * w / 2), (u - way[1] * w / 2, v + way[0] * w / 2), way)
    l.block(k, 'lit render', 0, w, -0.22, 0.22, f + 0.43, f + 0.47, col, 'b'); l.block(k, 'lit render', 0, w, 0.19, 0.23, f + 0.6, f + 0.9, col, '')
    for s in (0.02, w - 0.05):
        for o in (-0.2, 0.19): l.block(k, 'lit render', s, s + 0.03, o, o + 0.03, f, f + (0.43 if o < 0 else 0.62), wood or SMOKE, 'tb')
def chairs(k, u0, u1, v0, v1, look, step=(0.62, 0.95), col=INKY, wood=None, y=None, solid=True):
    """Rows of single chairs that look `look`."""
    nu, nv = ((step[0], step[1]) if abs(look[1]) > 0.5 else (step[1], step[0]))
    for i in range(max(1, int((u1 - u0) / nu))):
        for j in range(max(1, int((v1 - v0) / nv))): seat(k, u0 + nu * (i + 0.5), v0 + nv * (j + 0.5), (-look[0], -look[1]), col, wood, y)
    if solid: post((u0 + u1) / 2, (v0 + v1) / 2, (u1 - u0) / 2, (v1 - v0) / 2, H.floor + 1.0)
def pool(poly, water=0x7fc4d6, wall_=0xa9d6e0, rim=0.35, h=0.35, y=None, col=0xe6e6e2, lights=2.5, tint=None):
    """A basin with a raised rim: water nearly at its edge, lit from within, and what stops a car."""
    k = kit('in'); f = H.floor if y is None else y; P = poly if hasattr(poly, 'area') else Polygon(poly); Q = P.buffer(-rim, join_style=2); tiles(k, 'lit pavers', P.difference(Q), f + h, 1.2, col, 1)
    for l in sides([tuple(p) for p in orient(P).exterior.coords[:-1]]): l.sheet(k, 'lit pavers', 0, l.L, f, f + h, dim(col, 0.94)); both(l.a, l.b, l.n, f + h + 0.9)
    tiles(k, 'pool', Q, f + h - 0.1, 1.5, water, 1)
    c = Q.centroid; n = max(1, round(math.sqrt(Q.area) / 3))
    for i in range(n): lamp(c.x + (i - (n - 1) / 2) * 2.4, c.y, f + h + 0.5, lights / n)
def easel(k, u, v, way, w=0.9, h=1.7, col=INKY, face_=0xe9e4da):
    """A standing panel of an exhibition."""
    l = Line((u - way[0] * w / 2, v - way[1] * w / 2), (u + way[0] * w / 2, v + way[1] * w / 2), (-way[1], way[0])); f = fy(u, v); l.block(k, 'lit render', 0, w, -0.03, 0.03, f + 0.15, f + h + 0.15, col); l.block(k, 'lit render', 0.05, w - 0.05, -0.2, 0.2, f, f + 0.04, col, 'b')
    for z in (0.92, 0.62): l.sheet(k, 'lit render', 0.1, w - 0.1, f + 0.15 + h * (z - 0.24), f + 0.15 + h * z, dim(face_, 0.8 + 0.25 * rnd.random()), 0.034)
    for j in range(5): l.sheet(k, 'lit render', 0.1, w - 0.1 - 0.2 * rnd.random(), f + 0.3 + 0.09 * j, f + 0.33 + 0.09 * j, 0xbdb8ae, 0.034)
    post(u, v, w / 2, 0.08, f + h, way)
def boulder(k, u, v, r, h, col=0x8f8a84, solid=True):
    """A stone from the field."""
    f = fy(u, v); n = 9; R = [[(u + r * q * (0.82 + 0.3 * rnd.random()) * math.cos(2 * math.pi * i / n), v + r * q * (0.7 + 0.25 * rnd.random()) * math.sin(2 * math.pi * i / n), f + h * z) for i in range(n)] for q, z in ((0.95, 0.0), (1.05, 0.35), (0.85, 0.75), (0.4, 0.98))]
    for A, B in zip(R, R[1:]):
        for i in range(n): j = (i + 1) % n; a = 2 * math.pi * (i + 0.5) / n; k.face('lit render', [A[i], A[j], B[j], B[i]], dim(col, 0.85 + 0.3 * rnd.random()), (math.cos(a), math.sin(a), 0.4))
    k.face('lit render', R[-1], dim(col, 1.1), (0, 0, 1))
    if solid: post(u, v, r * 0.9, r * 0.8, f + max(h, 0.8))
