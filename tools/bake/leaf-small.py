"""A phone's file of each picture of leaves that has its own smaller copies under it (src/world/leafpic.js): the same without the first and largest copy,
which a phone leaves out. A quarter of the file and of what it unpacks to.

  python3 tools/bake/leaf-small.py            (needs Pillow; some seconds)

Run it after tools/prn/blender/greens.py, tools/fin/blender/plants.py or creeper.py wrote a new one: light-lint asks for it. The hash of the file each was
made from is kept in public/data/leaf-small.json.
"""
import hashlib, json, os
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
# (the file, the size of its first copy)
FILES = {'public/data/prn/bake/greens.webp': (1024, 1280), 'public/data/hml/plants.webp': (1024, 768), 'public/data/nature/creeper.webp': (1024, 1024),
         'public/data/riga/bake/rxturf.webp': (1024, 2048), 'public/data/riga/bake/bikgear.webp': (1024, 2048), 'public/data/riga/bake/bikloop.webp': (1024, 2048)}
LIST = 'public/data/leaf-small.json'

made = {}
for path, (w, h) in FILES.items():
    whole = Image.open(os.path.join(ROOT, path)); whole.load()
    assert whole.mode == 'RGBA' and whole.size == (w, 2 * h), (path, whole.mode, whole.size)
    small = whole.crop((0, h, w // 2, 2 * h)); out = path.replace('.webp', '-s.webp')
    small.save(os.path.join(ROOT, out), quality=92, alpha_quality=100, method=6, exact=True)
    made[path] = hashlib.sha1(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()
    print(f'{out}: {small.width} x {small.height}, {os.path.getsize(os.path.join(ROOT, path)) // 1024} KB to {os.path.getsize(os.path.join(ROOT, out)) // 1024}')
with open(os.path.join(ROOT, LIST), 'w') as f: json.dump(made, f, indent=1); f.write('\n')
