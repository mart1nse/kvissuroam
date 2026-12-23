"""The bare ground of Tapa's autocross track from the Land Board's laser flights, for ground.py and paint.py.

Two flights show the track as it was raced on in May 2023: the low one of 2021 (some 30 ground points a square metre) and
the leaf-off one of spring 2022, the last before the race. Where they agree within 0.4 m the ground is their mean, else the
later one's. Heights come in the game's own frame: x = E - 596193, z = 6573785 - N, y = height - 47.25 (Tapa is moved, not
turned, to the end of Tallinn's map).

The files are fetched once into the cache folder (200 MB, /tmp/laz unless TAPA_LAZ says another); needs laspy[lazrs].
"""
import os
import urllib.request

import numpy as np
from scipy import ndimage

E0, N0, H0 = 596193.0, 6573785.0, 47.25
X0, Z0, W, H, R = 13080, 3230, 520, 470, 0.25          # the box, metres, and the cell
CACHE = os.environ.get('TAPA_LAZ', '/tmp/laz')
SHEET = 570609


def flight(year, kind):
    f = f'{CACHE}/{SHEET}_{year}_{kind}.laz'
    if not os.path.exists(f):
        os.makedirs(CACHE, exist_ok=True)
        print('fetching', f)
        urllib.request.urlretrieve(f'https://geoportaal.maaruum.ee/index.php?lang_id=1&plugin_act=otsing&page_id=614&dl=1'
                                   f'&kaardiruut={SHEET}&andmetyyp=lidar_laz_{kind}&f={SHEET}_{year}_{kind}.laz', f)
    import laspy
    q = laspy.read(f)
    x, z, h, c = np.asarray(q.x) - E0, N0 - np.asarray(q.y), np.asarray(q.z) - H0, np.asarray(q.classification)
    i, j = np.floor((x - X0) / R).astype(int), np.floor((z - Z0) / R).astype(int)
    nx, nz = int(W / R), int(H / R)
    m = (c == 2) & (i >= 0) & (j >= 0) & (i < nx) & (j < nz)
    k = j[m] * nx + i[m]
    s, n = np.bincount(k, h[m], nx * nz), np.bincount(k, minlength=nx * nz)
    g = np.where(n > 0, s / np.maximum(n, 1), np.nan).reshape(nz, nx)
    near = ndimage.distance_transform_edt(np.isnan(g), return_distances=False, return_indices=True)
    return g[tuple(near)]


def ground():
    """the ground's height at the middle of each 0.25 m cell, from (X0, Z0), rows going south"""
    f = f'{CACHE}/tapa-ground.npy'
    if os.path.exists(f):
        return np.load(f)
    a, b = flight(2021, 'madal'), flight(2022, 'tava')
    g = np.where(np.abs(a - b) < 0.4, (a + b) / 2, b).astype('float32')
    np.save(f, g)
    return g


def at(g, x, z):
    """read between the cells"""
    return ndimage.map_coordinates(g, [(np.asarray(z, float) - Z0) / R - 0.5, (np.asarray(x, float) - X0) / R - 0.5], order=1, mode='nearest')
