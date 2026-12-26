"""The full moon's own face for the sky under northern lights (Martin, 26 Dec 2026: "is it possible for the moon to have its real life
patchiness of hills and oceans?"): public/data/sky/moon.bin, read by src/sky/realsky.js on the disc that stood there before.

The maps are the whole moon's, both NASA's and free to use (the Scientific Visualization Studio's CGI Moon Kit): how light its ground is,
from the photographs of the Lunar Reconnaissance Orbiter, and how high it lies, from that craft's laser. Here they are looked at from the
Earth: the near side alone, as a ball. A true full moon is lit straight from the front and shows no hill at all, only light and dark
ground; so that its mountains and craters are seen the ground is lit a little from the side as well (RELIEF), as some days before.

It is turned as it stands over Helsinki where the game has it, in the north-west and going down: its north leans to the right (`turn`).

    python3 tools/sky/moon.py <light map> <height map> [--sheet out.png]          # some seconds; numpy, scipy, Pillow

Two pictures: how light the ground is (the highlands some 0.75, the seas 0.4, the rays of the young craters up to 1), and how warm its
grey is (0.5 none: the Sea of Tranquillity is bluish, the old highlands brownish; the eye hardly sees it, a photograph does)."""
import os, sys
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter, map_coordinates
sys.path.insert(0, os.path.dirname(__file__))
from pack import write
Image.MAX_IMAGE_PIXELS = None

N, R = 512, 0.965                 # the picture's side; the disc's radius in it (of half a side: realsky.js reads by the same figure)
RELIEF, LAMP = 0.85, (-0.62, 0.55, 0.56)      # how much of the side light; where it comes from: left, up, to us
AZ, UP, LAT = 310.0, 21.0, 60.4   # where the game's moon stands (src/world/sky.js), and the town


def turn():
    """how far the moon's north leans to the right there: the way to the pole of the sky as seen beside the way up"""
    a, h, p = np.radians([360 - AZ, UP, LAT])
    return np.arctan2(np.sin(a) * np.cos(p), np.sin(p) * np.cos(h) - np.cos(p) * np.sin(h) * np.cos(a))


def ball(size, lean):
    """for each pixel of the disc the longitude and latitude it shows, and the way out of the ground there (right, up, to us)"""
    v = (np.arange(size) + 0.5) / size * 2 - 1
    x, y = np.meshgrid(v / R, -v / R)
    r = np.hypot(x, y); k = np.where(r > 0.999, 0.999 / np.maximum(r, 1e-6), 1.0)      # (past the rim: the rim's own, for the smaller copies)
    x, y = x * k, y * k; z = np.sqrt(1 - x * x - y * y)
    c, s = np.cos(lean), np.sin(lean)
    e, n = x * c - y * s, x * s + y * c             # (as with north up)
    return np.arctan2(e, z), np.arcsin(np.clip(n, -1, 1)), (x, y, z), (c, s)


def look(m, lon, lat, soft=0.0):
    h, w = m.shape
    if soft: m = gaussian_filter(m, soft, mode=('nearest', 'wrap'))
    return map_coordinates(m, [(0.5 - lat / np.pi) * h - 0.5, (0.5 + lon / (2 * np.pi)) * w - 0.5], order=1, mode='grid-wrap')


def main():
    light, high = sys.argv[1:3]
    big = 2 * N
    lon, lat, (x, y, z), (c, s) = ball(big, turn())
    im = Image.open(light).convert('RGB').resize((4096, 2048), Image.LANCZOS)
    rgb = np.asarray(im, np.float32) / 255
    g = look(rgb.mean(2), lon, lat, 0.6); red, blue = look(rgb[..., 0], lon, lat, 2.0), look(rgb[..., 2], lon, lat, 2.0)
    # the hills: how the ground leans, out of the heights; by the sine of the latitude, or the poles' rows would lean too much
    hm = np.asarray(Image.open(high).convert('F').resize((2048, 1024), Image.BICUBIC), np.float32)
    hm = gaussian_filter(hm, 1.3, mode=('nearest', 'wrap'))
    phi = (0.5 - (np.arange(1024) + 0.5) / 1024) * np.pi
    east = (np.roll(hm, -1, 1) - np.roll(hm, 1, 1)) / np.maximum(np.cos(phi), 0.12)[:, None]; north = -np.gradient(hm, axis=0) * 2
    de, dn = look(east, lon, lat), look(north, lon, lat)
    # the ways east and north at each place, turned as the disc is, seen from here (right, up, to us)
    E = np.stack([np.cos(lon), np.zeros_like(lon), -np.sin(lon)]); A = np.stack([-np.sin(lat) * np.sin(lon), np.cos(lat), -np.sin(lat) * np.cos(lon)])
    lean = lambda v: np.stack([v[0] * c + v[1] * s, -v[0] * s + v[1] * c, v[2]])
    L = np.array(LAMP) / np.linalg.norm(LAMP)
    tilt = -(np.tensordot(L, lean(E), 1) * de + np.tensordot(L, lean(A), 1) * dn)      # (how much more, or less, of the side light than level ground has)
    side = np.tanh(tilt / 26.0)
    # near the rim the ground is seen so flat that its lean is all noise: less of it there
    side *= np.clip(z / 0.35, 0, 1) ** 0.7
    lo, hi = 0.235, 0.80              # (the darkest sea and the brightest ray of the map)
    v = np.clip((g - lo) / (hi - lo), 0, 1.05) ** 0.92
    v = 0.33 + 0.70 * v
    v = v * (1 + RELIEF * 0.36 * side)
    v *= 1 - 0.10 * (1 - z) ** 2      # (a full moon is as light at its rim as in its middle; a touch less, so it reads as a ball)
    warm = 0.5 + 3.2 * ((red - blue) - np.median((red - blue)[z > 0.3]))
    small = lambda p: p.reshape(N, 2, N, 2).mean((1, 3))
    A8, B8 = np.clip(small(v), 0, 1), np.clip(gaussian_filter(small(warm), 1.2), 0, 1)
    print('north leans', round(float(np.degrees(turn())), 1), 'degrees; mean', A8[small(z) > 0.05].mean().round(3))
    write(os.path.join(os.path.dirname(__file__), '../../public/data/sky/moon'), {'a': A8, 'b': B8}, [('N', 'a', 'b')], {}, q=88)
    if '--sheet' in sys.argv:
        on = np.hypot(*np.meshgrid(*[(np.arange(N) + 0.5) / N * 2 - 1] * 2)) < R
        t = (B8 - 0.5)[..., None] * np.array([0.5, 0.1, -0.5]); col = A8[..., None] * (1 + t) * on[..., None]
        Image.fromarray((np.clip(np.concatenate([col, np.repeat((B8 * on)[..., None], 3, 2)], 1), 0, 1) * 255).astype(np.uint8)).save(sys.argv[sys.argv.index('--sheet') + 1])


if __name__ == '__main__': main()
