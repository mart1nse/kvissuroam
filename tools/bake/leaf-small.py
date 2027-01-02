"""A phone's file of each picture of leaves that has its own smaller copies under it (src/world/leafpic.js): the same without the first and largest copy,
which a phone leaves out. A quarter of the file and of what it unpacks to. And of each picture a phone draws half as fine, a file half as wide and high: an
iPhone's browser unpacks the whole of a picture before it makes it smaller (the trams' and trains' of Riga 29 MB, in the middle of a jump into its Old Town, 2 Jan 2027).

  python3 tools/bake/leaf-small.py            (needs Pillow; some seconds)

Run it after tools/prn/blender/greens.py, tools/fin/blender/plants.py or creeper.py wrote a new one, or the trams and trains were painted anew
(tools/riga/blender/trams.py and trains.py, railcars.py of Helsinki and Tallinn): light-lint asks for it. The hash of the file each was made from is kept in
public/data/leaf-small.json.
"""
import hashlib, json, os
from PIL import Image

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')
# (the file, the size of its first copy)
FILES = {'public/data/prn/bake/greens.webp': (1024, 1280), 'public/data/hml/plants.webp': (1024, 768), 'public/data/nature/creeper.webp': (1024, 1024),
         'public/data/riga/bake/rxturf.webp': (1024, 2048), 'public/data/riga/bake/bikgear.webp': (1024, 2048), 'public/data/riga/bake/bikloop.webp': (1024, 2048)}
HALVED = ['public/data/riga/bake/trams.webp', 'public/data/riga/bake/trains.webp', 'public/data/hel/bake/railcars.webp', 'public/data/tln/bake/railcars.webp']
LIST = 'public/data/leaf-small.json'

made = {}
def put(path, small):
    out = path.replace('.webp', '-s.webp')
    small.save(os.path.join(ROOT, out), quality=92, alpha_quality=100, method=6, exact=True)
    made[path] = hashlib.sha1(open(os.path.join(ROOT, path), 'rb').read()).hexdigest()
    print(f'{out}: {small.width} x {small.height}, {os.path.getsize(os.path.join(ROOT, path)) // 1024} KB to {os.path.getsize(os.path.join(ROOT, out)) // 1024}')
for path, (w, h) in FILES.items():
    whole = Image.open(os.path.join(ROOT, path)); whole.load()
    assert whole.mode == 'RGBA' and whole.size == (w, 2 * h), (path, whole.mode, whole.size)
    put(path, whole.crop((0, h, w // 2, 2 * h)))
for path in HALVED:
    whole = Image.open(os.path.join(ROOT, path)); whole.load()
    assert whole.mode == 'RGB' and not (whole.width | whole.height) & 1, (path, whole.mode, whole.size)
    put(path, whole.resize((whole.width // 2, whole.height // 2), Image.LANCZOS))
with open(os.path.join(ROOT, LIST), 'w') as f: json.dump(made, f, indent=1); f.write('\n')
