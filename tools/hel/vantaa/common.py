"""What the tools of the Vantaa kart track share: where their sources lie, the frame, the air photos and the heights.

The frame is Helsinki's own (tools/hel): x = E - 386000, z = 6682000 - N (EPSG:3067), height in metres over the sea (N2000).
The tools themselves work in local metres east and north of (386000, 6690000), so z = -8000 - n.

The sources, all CC BY 4.0, fetched by fetch.py into VK (a scratch folder):
 - the City of Vantaa's air photo of spring 2026 and Helsinki region's of June 2023 (HSY), some 7 cm a pixel, round the track;
 - the National Land Survey's air photo of 2020 (0.5 m, the painted lines new that year) and its 2 m height model.
"""
import os

import cv2
import numpy as np
from scipy.interpolate import splev, splprep
from scipy.ndimage import map_coordinates

VK = os.environ.get('VK', '/tmp/vk')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', '..')
HERE = os.path.dirname(os.path.abspath(__file__))
E0, E1, N0, N1 = -450.0, 550.0, 0.0, 800.0      # the box, local metres
NEAR = (-60.0, 240.0, 130.0, 470.0)             # the box of the fine photos round the track


class Photo:
    """an air photo, a patch of local metres: what is seen at a place, by px metres a pixel"""

    def __init__(self, name, box, px, shrink=1):
        im = cv2.imread(f'{VK}/{name}')[:, :, ::-1]
        if shrink > 1:
            im = cv2.resize(im, None, fx=1 / shrink, fy=1 / shrink, interpolation=cv2.INTER_AREA)
        self.im, self.box, self.px = im, box, px * shrink

    def __call__(self, e, n):
        x, y = (e - self.box[0]) / self.px - 0.5, (self.box[3] - n) / self.px - 0.5
        return np.stack([map_coordinates(self.im[:, :, k].astype(np.float32), [y, x], order=1, mode='nearest') for k in range(3)], -1)


def photo(year):
    if year == 2020:
        return Photo('w2020.png', (E0, E1, N0, N1), 0.5)
    return Photo({2026: 'k26hd.jpg', 2023: 'k23hd.jpg'}[year], NEAR, 0.05, 2)


def heights():
    """the height model, 2 m a cell, row 0 the northmost"""
    return np.load(f'{VK}/dem.npy').astype(float)


def height(dem, e, n):
    e, n = np.asarray(e, float), np.asarray(n, float)
    return map_coordinates(dem, [(N1 - n) / 2 - 0.5, (e - E0) / 2 - 0.5], order=1, mode='nearest')


def game(p):
    """local metres to the game's x, z"""
    p = np.asarray(p, float)
    return np.stack([p[..., 0], -8000 - p[..., 1]], -1)


def closed(P, s, n=None, step=0.5):
    """a smooth closed line through the points, evenly spaced; its length"""
    P = np.vstack([P, P[:1]])
    tck, _ = splprep(P.T, s=s, per=1, k=3)
    f = np.array(splev(np.linspace(0, 1, 20001), tck)).T
    L = np.r_[0, np.cumsum(np.hypot(*np.diff(f, axis=0).T))]
    n = n or int(round(L[-1] / step))
    q = np.linspace(0, L[-1], n, endpoint=False)
    return np.stack([np.interp(q, L, f[:, 0]), np.interp(q, L, f[:, 1])], 1), L[-1]


def lefts(C):
    """the way to the left at each point of a closed line (east, north)"""
    T = np.roll(C, -1, 0) - np.roll(C, 1, 0)
    T /= np.hypot(*T.T)[:, None]
    return np.stack([-T[:, 1], T[:, 0]], 1)


def straightened(img, C, reach=10.0, dv=0.1):
    """the photo along the line: a row a point, a column every dv metres from reach to the right (first) to reach to the left"""
    n = lefts(C)
    v = np.arange(-reach, reach + dv / 2, dv)
    return img(C[:, 0:1] + n[:, 0:1] * v, C[:, 1:2] + n[:, 1:2] * v), v
