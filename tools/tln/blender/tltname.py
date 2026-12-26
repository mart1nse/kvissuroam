"""Tallinna Transport's badge and name for the trams' paint (Martin, 26 Dec 2026: "remmeber the tallinna transport logo we added to the bus. perhaps add to the
trams"): the same drawing as the buses' (drawTltName in src/cars/models/bus.js), the double T cut out of the disc so the paint under it shows."""
import functools

import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage

H = 400                                                   # (the disc's dots; brought down to the paint's own size where it is laid on)
FONTS = ('LiberationSans-Bold.ttf', 'Arial Bold.ttf', 'FreeSansBold.ttf')


def font(px):
    for f in FONTS:
        try:
            return ImageFont.truetype(f, px)
        except OSError:
            pass
    raise OSError('no bold sans for the name: ' + ', '.join(FONTS))


def bend(p0, p1, p2, n=48):
    t = np.linspace(0, 1, n)[:, None]
    return (1 - t) ** 2 * np.array(p0) + 2 * t * (1 - t) * np.array(p1) + t * t * np.array(p2)


@functools.lru_cache(None)
def picture(lines):
    """How much of each dot is ink; its height is the disc's. lines 1: the name beside the disc, 2: in two rows, 0: the disc alone."""
    im = Image.new('L', (H * 8, H), 0)
    d = ImageDraw.Draw(im)
    d.ellipse((0, 0, H - 1, H - 1), fill=255)
    k = H / 900
    at = lambda q: [((x - 492) * k + H / 2, (y - 500) * k + H / 2) for x, y in q]
    bar = lambda yt, yb, xl, xr: d.polygon(at([(xl + 55, yt), (xr + 55, yt), (xr, yb), (xl, yb)]), fill=0)

    def band(way, wide, ink):
        q = np.array(way, float)
        g = np.gradient(q, axis=0); g /= np.hypot(*g.T)[:, None]
        n = np.stack([-g[:, 1], g[:, 0]], -1) * wide / 2
        d.polygon(at(np.concatenate([q + n, (q - n)[::-1]])), fill=ink)

    low = np.concatenate([[(300, 399)], bend((325, 399), (417, 399), (417, 485)), [(417, 735)]])
    high = np.concatenate([[(330, 292.5)], bend((350, 292.5), (530, 292.5), (530, 475)), [(530, 735)]])
    bar(373, 425, 215, 700); band(low, 54, 0)
    band(high, 86, 255)                                   # (a thin edge of ink where the upper T passes over the lower)
    bar(373, 425, 500, 700); band(high, 56, 0); bar(265, 320, 215, 712)
    end = H
    if lines == 1:
        f = font(round(H * 0.62))
        d.text((H * 1.28, H * 0.53), 'Tallinna Transport', fill=255, font=f, anchor='lm')
        end = H * 1.28 + f.getlength('Tallinna Transport')
    elif lines == 2:
        f = font(round(H * 0.50))
        for y, w in ((0.27, 'Tallinna'), (0.76, 'Transport')):
            d.text((H * 1.22, H * y), w, fill=255, font=f, anchor='lm')
            end = max(end, H * 1.22 + f.getlength(w))
    return np.asarray(im, np.float32)[:, :int(end) + 2] / 255


def wide(lines):
    return picture(lines).shape[1] / H


def name(s, u, y, h, col, lines=1, way=1, k=1.0):
    """Lays it on a sheet of paint, its middle at (u, y), the disc h high; way: which way along the sheet it reads."""
    p = picture(lines)
    p = ndimage.gaussian_filter(p, 0.42 * H / (h * s.ppm))        # (what one dot of the paint takes in)
    x = (s.a - u) * way * H / h + p.shape[1] / 2 - 0.5
    m = ndimage.map_coordinates(p, [(y - s.b) * H / h + H / 2 - 0.5, x], order=1, cval=0.0)
    s.fill(np.clip(m, 0, 1), col, k)
