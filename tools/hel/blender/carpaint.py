"""What is painted on a city's trams and trains whose shapes are made with carkit.py, and the shade where their shapes meet. The paint is worked out dot by dot
from where each dot lies on the body, as Riga's (tools/riga/blender/trampaint.py, whose sheet, noise, bake and studio these are): the sill under a window runs on
round the corner to the front by itself. A city's own module (`C`: Helsinki's railcars.py, Tallinn's) has the bodies, the picture's size and the liveries' colours;
its paint module says by the first letter of a body's name what is painted on it (`kinds`: the paint, the glass, a door, the roof)."""
import os

import numpy as np
from PIL import Image

import trampaint as P
from parts import hold, soft
from trampaint import Sheet, enc, noise, ramp

SHADE, SAMPLES = 0.86, 72
RUBBER, SEAM = 0x26262a, 0x55555c
GREY = (0.86, 0.86, 0.87)                                 # (what is pale in a glass chart and none of the livery's)


class Paint(Sheet):
    """A piece of a body's paint."""

    def __init__(self, body, key, o):
        super().__init__(body.c[key], body.skin, o)
        self.body, self.o, self.front = body, o, body.c[key].at == 'front'
        self.x = np.abs(self.v)                           # (how far out of the middle)

    def free(self, u, r=0.0):
        return all(abs(u - d) > self.body.kind(self.o, d)[0] + 0.03 + r for d in self.body.doors.get(self.o, ()))

    def band(self, y0, y1, col, k=1.0):
        self.fill(self.cov(y0 - self.y) * self.cov(self.y - y1), col, k)

    def seams(self, us, col=0x2b2b31, light=0.35):
        for u in us:
            if self.free(u):
                self.line(self.a - u, 0.010, col, 0.6); self.line(self.a - u - 0.009, 0.006, 0xffffff, light)

    def door(self, r=0.02, col=RUBBER, w=0.02):
        """The dark edge round each door on what lies beside its own piece."""
        for d in self.body.doors.get(self.o, ()):
            h, y0, y1 = self.body.kind(self.o, d)
            self.ring(self.rr(d - h, d + h, y0, y1 + 0.4, r) - w, w, col, 0.9)


class Pane(Paint):
    """A piece of a body's glass: `clear` how much one sees through, `pale` how light what does not let through is, `hue` whose colour that has (1 the livery's
    first, a half its second, 0 plain)."""

    def __init__(self, body, key, o, pale=0.05, hue=0.0):
        super().__init__(body, key, o)
        n = np.ones_like(self.y)
        self.clear, self.pale, self.hue = n * 0.0, n * pale, n * hue

    def on(self, m, pale, hue=0.0, k=1.0):
        """Something that lets no light through, by its cover m."""
        m = m * k
        self.clear *= 1 - m; self.pale += (pale - self.pale) * m; self.hue += (hue - self.hue) * np.minimum(1, m * 1.6)

    def stripe(self, d, w, pale, hue=0.0, k=1.0):
        w2 = max(w, 1 / self.ppm)
        self.on(self.cov(np.abs(d) - w2 / 2), pale, hue, k * w / w2)

    def pane(self, d, rubber=0.03, dots=0.05, frame=None):
        """A clear pane where d is under 0, a rubber round it; dots: a dark fringe inside; frame: a pale one of that width."""
        if rubber: self.on(self.cov(d - rubber), 0.05)
        if frame: self.on(self.cov(d) * (1 - self.cov(d + frame)), 0.62)
        c = self.cov(d + (frame or 0))
        if dots: c = c * (1 - 0.5 * ramp(d + (frame or 0), -dots, 0.0))
        self.clear = np.maximum(self.clear, c); self.pale += (0.05 - self.pale) * c

    def flap(self, a0, a1, b0, b1, r=0.04, pale=0.42, mid=True):
        """A narrow window to open, in a pale frame."""
        e = self.rr(a0, a1, b0, b1, r)
        self.on(self.cov(np.abs(e) - 0.010), pale)
        if mid: self.on(self.cov(np.abs(self.a - (a0 + a1) / 2) - 0.010) * self.cov(e), pale)

    def done(self):
        self.c = np.stack([self.clear, self.pale, self.hue], -1)
        return self


def dirt(s, k, y0, col=0x6f675f):
    """What lies on a roof: soft stains, thin runs down over its edge."""
    n = (noise(s.a, s.b, 0.9, 1) + noise(s.a, s.b, 0.37, 3) * 0.6 + noise(s.a, s.b, 0.13, 2) * 0.35 + noise(s.a, s.b, 0.05, 0) * 0.2) / 2.15
    s.fill(np.clip((n - 0.38) * k, 0, 0.42) * ramp(s.y, y0, y0 + 0.3), col)
    runs = noise(s.a, s.b * 0.08, 0.05, 2) * noise(s.a, s.b * 0.2, 0.5, 1)
    ends = 1 - ramp(s.a, s.body.skin.ub - 0.5, s.body.skin.ub) if s.body.skin.nose else 1.0          # (none over its brow)
    s.fill(np.clip((runs - 0.34) * 0.6 * k, 0, 0.18) * ends, 0x6f6a66)


# ---------------------------------------------------------------- together
def painted(C, kinds):
    """[(chart, its colours)...]: paint as light, glass as it is told apart."""
    hold(C.SOFT)
    out = []
    for b in C.BODIES:
        paint, glass, door, roof = kinds[b.name[0]]
        for key in b.want:
            ch = b.c[key]
            o = -1 if key.endswith('-1') else 1
            if key[0] == 'D':
                h = b.want[key][1] - 0.03
                s = Pane(b, key, 1); door(s, h)
            elif ch.glass:
                s = Pane(b, key, o); glass(s)
            else:
                s = Paint(b, key, o); (roof if key == 'R' else paint)(s)
            out.append((ch, s.c))
    return out


def together(C, kinds, ao=None):
    from scipy import ndimage
    pic, own = np.ones((C.TALL, C.WIDE, 3)), np.zeros((C.TALL, C.WIDE), bool)
    for ch, c in painted(C, kinds):
        box = (slice(ch.y, ch.y + ch.h), slice(ch.x, ch.x + ch.w))
        k = 1.0
        if ao is not None and (ao[box] >= 0).any():      # (what no shape shows takes the nearest dot's)
            a = ao[box]
            i = ndimage.distance_transform_edt(a < 0, return_distances=False, return_indices=True)
            k = (1 - SHADE * (1 - np.clip(ndimage.gaussian_filter(a[tuple(i)], 0.7), 0, 1)))
        if ch.glass:                                      # (its pale is squared where it is read)
            c = c.copy(); c[..., 1] *= np.sqrt(k); pic[box] = np.clip(c, 0, 1)
        else:
            pic[box] = enc(np.clip(c * (k[..., None] if np.ndim(k) else k), 0, 1))
        own[box] = True
    return P.whole(pic, own, C.SPOTS)


def view(C, pic, to, names, views, cars):
    """Each kind for itself in the studio (a thread each would only stand in the other's way: Cycles takes all the cores). views {kind: {name: a camera}}; cars(kind, its
    livery): what stands there."""
    hold(C.SOFT)
    livery = {q: (GREY, soft(c[0]), soft(c[1])) for q, c in C.LOOKS.items()}
    for q, looks in views.items():
        looks = {n: l for n, l in looks.items() if not names or n in names or q * 2 in names}
        if looks:
            P.ONLY = ()
            P.studio(pic, to, C.SPOT, cars(q, livery[q]), looks, (1120, 630))


def main(args, C, kinds, out, sets, views, cars):
    """view <dir> [plain] [names]: in the studio (plain: the paint without its shade). paint: the picture without the shade. to <file>: elsewhere than `out`."""
    if 'view' in args:
        rest = args[args.index('view') + 1:]
        return view(C, np.array(Image.open(out).convert('RGB')) if os.path.exists(out) and 'plain' not in rest else together(C, kinds), rest[0], [a for a in rest[1:] if a != 'plain'], views, cars)
    ao = None if 'paint' in args else P.shades(sets(), lambda f: True, SAMPLES)
    im = Image.fromarray(together(C, kinds, ao))
    to = args[args.index('to') + 1] if 'to' in args else out
    im.save(to, quality=92, method=6) if to.endswith('.webp') else im.save(to)
    print(to, os.path.getsize(to) // 1024, 'KB', flush=True)
