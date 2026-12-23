#!/usr/bin/env python3
"""The far ground's photo (overview.jpg) as a small one of a megapixel, overview-s.jpg in the city's own folder (23 Dec 2026).

A phone made that megapixel itself out of the 5 to 13 it had fetched and unpacked (src/world/phonetex.js), and a computer
starts with it until its loading bar is done (src/world/terrain.js, farPhoto). Run it after any change to an overview.jpg:

  python3 tools/bake/overview-small.py [ortho dirs...]        (all cities by default; notes `ortho.small` in each meta.json)
"""
import json, os, sys
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'public', 'data')
for d in sys.argv[1:] or [os.path.join(ROOT, c, 'ortho') for c in ('', 'tln', 'prn', 'rpl', 'hml')]:
    im = Image.open(os.path.join(d, 'overview.jpg')).convert('RGB')
    k = min(1, (1024 * 1024 / (im.width * im.height)) ** 0.5)
    out = os.path.normpath(os.path.join(d, '..', 'overview-s.jpg'))
    im.resize((int(im.width * k), int(im.height * k)), Image.LANCZOS).save(out, quality=84, optimize=True, progressive=True)
    meta = os.path.join(d, '..', 'meta.json')
    text = open(meta).read()
    m = json.loads(text)
    if m['ortho'].get('small') != 1:
        at = text.index('"ortho"')
        at = text.index('{', at) + 1
        open(meta, 'w').write(text[:at] + '"small":1,' + text[at:])
        assert json.load(open(meta)) == {**m, 'ortho': {**m['ortho'], 'small': 1}}
    print(os.path.relpath(out), Image.open(out).size, os.path.getsize(out) // 1024, 'KB, was', os.path.getsize(os.path.join(d, 'overview.jpg')) // 1024)
