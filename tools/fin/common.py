"""Shared pieces of the Finnish (Hämeenlinna / Ahvenisto) offline tools.

Source frame: ETRS-TM35FIN (EPSG:3067) east/north metres, heights N2000.
Game frame (as every city's, tools/bake/config.py): x = E - E0, z = N0 - N, y = H - H0.
SRC is the folder the supplied pack was unzipped into (never inside the repo).
"""
import os
import numpy as np

E0, N0, H0 = 360365.0, 6765950.0, 100.0


def to_game(e, n):
    return np.asarray(e) - E0, N0 - np.asarray(n)


def to_en(x, z):
    return np.asarray(x) + E0, N0 - np.asarray(z)


def src_dir():
    d = os.environ.get('FIN_SRC', '/tmp/fin/zip')
    assert os.path.isdir(d), 'set FIN_SRC to the unzipped Linnaring-Finland pack'
    return d


def lidar(year, src=None):
    """(xyz, classification, intensity normalised per survey) of one open survey: its identity kept by the caller."""
    import laspy
    l = laspy.read(f'{src or src_dir()}/Ahvenisto/geo/lidar{year}.laz')
    xyz = np.asarray(l.xyz)
    cls = np.asarray(l.classification)
    it = np.asarray(l.intensity).astype('float64')
    g = it[cls == 2]
    lo, hi = np.percentile(g, [2, 98])                # robust, per survey: raw values differ between sensors
    return xyz, cls, np.clip((it - lo) / (hi - lo), 0, 1.5)


def raster(name, src=None):
    import rasterio
    d = rasterio.open(f'{src or src_dir()}/Ahvenisto/geo/{name}.tif')
    return d.read(), d.bounds, d.res[0]


def arclen(p):
    return np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]


def crossing_widths(tr, reach=26.0, even=True):
    """The track's widths as the game uses them: the scan's edge where crowns hide the photo's, and those within `reach` m
    of the crossing carried over from outside it, both roads.

    At the bridge the photo's and the scan's edges are the deck's shadow, its parapets and the other road's tarmac,
    not the road's own edge (the upper road read 14.8 m wide on a deck the scan has 11 m across)."""
    import numpy as np
    n = len(tr['p']); step = tr['step']
    L, R = np.array(tr['L'], float), np.array(tr['R'], float)
    if tr.get('refit'):
        # ahvenisto-refit.py has read both edges again from six years of photos as one smooth line a side, the scan,
        # the crossing and the evening already in it
        return L, R
    k = np.arange(n)
    # Under overhanging crowns the photo shows less tarmac than there is (it can only read short: a crown is never
    # tarmac), and the scan sees the surface between the branches. So on the wooded lap, where the scan's edge on a side
    # is over a metre further out than the photo's, the scan's is taken, with the 0.4 m a side it reads short by
    # elsewhere, unless that would make the track wider than 11 m. (Stations 1198 to 1222: 5.3 m of tarmac in the photo
    # under the northern crowns, 9.5 by the scan, as the lap is before and after.)
    f = lambda key: np.array([np.nan if v is None else v for v in tr[key]], float)
    wood = (k >= 385) & (k < 1312)
    for w, rgb, it, other in ((L, f('rgbL'), f('intL'), R), (R, f('rgbR'), f('intR'), L)):
        short = wood & np.isfinite(it) & (it + 0.4 - w > 1.0) & (it + 0.4 + other <= 11.0)
        grown = np.where(short, it + 0.4, w)
        # (evened over 10 m, never under what was measured)
        sm = np.convolve(np.r_[grown[-2:], grown, grown[:2]], np.ones(5) / 5, 'valid')
        w[:] = np.maximum(w, np.where(short | np.roll(short, 1) | np.roll(short, -1) | np.roll(short, 2) | np.roll(short, -2), sm, w))
    for at in (tr['crossing']['upper'], tr['crossing']['lower']):
        far = np.abs(((k - at + n // 2) % n) - n // 2) * step
        ok = far > reach
        for w in (L, R):
            w[~ok] = np.interp(k[~ok], k[ok], w[ok])
    if even:
        L, R = even_edge(L), even_edge(R)
    return L, R


def even_edge(w, med=7, sigma=4.0):
    """An edge's distance from the trace, evened along the lap (Martin, 20 Dec 2026, of the first drive: "review as i
    feel it was zigzaggy"). Each station's edge was read by itself, from the photo here and the scan there, so the
    width stepped by up to 1.7 m between stations 2 m apart (0.39 m at the 95th percentile). A real edge is laid by a
    paver: a median over 14 m takes the single misreads out, a Gaussian of 8 m the steps between sources. A change of
    width that is really there (the pit lane's mouth, the stadium's loop) is tens of metres long and stays."""
    import numpy as np
    from scipy import ndimage
    m = ndimage.median_filter(np.asarray(w, float), size=med, mode='wrap')
    return ndimage.gaussian_filter1d(m, sigma, mode='wrap')


# Ahvenisto's yard round the south building, to the bank's crest: tarmac under the trailers and containers that stood there
# in the 2026 photo (ahvenisto-aprons.py paves it, ahvenisto-photo.py gives it the tarmac's own colour)
YARD = [(40, 168), (34, 195), (30, 208), (34, 225), (42, 240), (55, 251), (72, 255), (92, 256), (103, 252), (101, 222), (64, 208), (50, 196)]
