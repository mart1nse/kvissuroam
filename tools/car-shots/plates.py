# tools/car-shots/plates.py [dir]: the garage's car pictures with Finland's and Latvia's plates (Martin, 27 Dec 2026: "location specific number
# plates"). Each stays the picture it is (public/cars/<id>.webp, the ones he picked): the car is rendered with each country's plate, and only
# where those renders differ is the picture changed. public/cars/<fi|lv>/<id>.webp and .../s/<id>.webp, shown by src/cars/carpic.js.
# First the renders (dev server; the figures of the pictures in the game):
#   Q='env=white&lit=0.5&sat=1&coat=3&base=0.7'; IDS="w201 audi200 ..."
#   node tools/car-shots/run.cjs /tmp/car-plates/ee $IDS "--q=$Q"; .../fi $IDS "--q=$Q&city=helsinki"; .../lv $IDS "--q=$Q&city=riga&riga=1"
# After a new picture of a car (make.py) or a change to its own plate (OWN_PLATE in src/cars/plate.js) run all of it for that car.
# Estonia's own (29 Dec 2026, its new lettering): the renders before the change in <dir>/ee, after it in <dir>/new, then `plates.py <dir> own` changes public/cars itself.
import glob, os, sys
import numpy as np
from PIL import Image, ImageFilter
D = sys.argv[1] if len(sys.argv) > 1 else '/tmp/car-plates'
OWN = 'own' in sys.argv[2:]
P = 17                                                    # (make.py's margin)
for src in sorted(glob.glob(f'{D}/ee/*.png')):
    cid = os.path.basename(src)[:-4]
    ee = Image.open(src).convert('RGBA'); x0, y0, x1, y1 = ee.getchannel('A').getbbox()
    cut = lambda im, size: (lambda t: (t.thumbnail(size, Image.LANCZOS), t)[1])(im.crop((x0 - P, y0 - P, x1 + P, y1 + P)))
    for c in (('new',) if OWN else ('fi', 'lv')):
        im = Image.open(f'{D}/{c}/{cid}.png').convert('RGBA')
        for size, sub in (((560, 350), ''), ((288, 180), 's/')):
            pic = Image.open(f'public/cars/{sub}{cid}.webp').convert('RGBA')
            a, b = cut(ee, size), cut(im, size)
            assert a.size == pic.size, f'{cid}: the render is {a.size}, the picture {pic.size}'
            diff = np.abs(np.asarray(a).astype(np.int16) - np.asarray(b)).max(2)
            hard = np.argwhere(diff > 40)
            if len(hard) < 20:                             # (no plate in the picture: NO_PLATE in src/cars/carpic.js)
                print(cid, c, 'shows no plate'); break
            m = np.zeros(diff.shape, np.uint8); (t, l), (d, r) = hard.min(0) - 2, hard.max(0) + 3
            m[max(0, t):d, max(0, l):r] = (diff[max(0, t):d, max(0, l):r] > 6) * 255
            mask = Image.fromarray(m).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.MinFilter(3))
            pic.paste(b, (0, 0), mask)
            out = f'public/cars/{sub}{cid}.webp' if OWN else f'public/cars/{c}/{sub}{cid}.webp'; os.makedirs(os.path.dirname(out), exist_ok=True)
            pic.save(out, 'WEBP', quality=84)
