"""Ahvenisto's stadium buildings made in Blender with real depth and baked contact shade (Martin, 22 Dec 2026, of
ChatGPT's brief in agents/from-chatgpt.md: "Target is to increase film like realism"; stage one: race control (FID 8334)
and the long garage row (FID 8466)).

    /path/to/python-with-bpy tools/fin/blender/build.py [--pilot stadium] [--samples 32]

(bpy 5.3 from PyPI runs Blender headless; `pip install bpy==5.3.1` in a Python 3.13 venv.) Footprints come from
src/world/hml/paddock.js itself (TOWER, GARAGES): each building is made in its own frame, u metres along its face a -> b,
v across (+v out of the face, the building on -v), y up from its foot, and the game puts it where paddock.js put its
boxes (`frame(a, b)`, the foot's height), so footprints, heights and collisions are the shipped ones.
Writes public/data/hml/bake/<name>.bin (meshes) and <name>-ao.png (the contact shade, a picture under a megapixel),
and manifest.json (sizes, hashes, triangles, the recipe's version). Seeded: the same input gives the same files.
"""
import hashlib
import json
import math
import os
import re
import struct
import sys

import bpy
import bmesh

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..', '..'))
OUT = os.path.join(ROOT, 'public', 'data', 'hml', 'bake')
RECIPE = 1
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
SAMPLES = int(args[args.index('--samples') + 1]) if '--samples' in args else 32

src = open(os.path.join(ROOT, 'src', 'world', 'hml', 'paddock.js')).read()
def outline(name):
    m = re.search(r'const %s = \[\[([-\d.]+), ([-\d.]+)\], \[([-\d.]+), ([-\d.]+)\], ([-\d.]+)\]' % name, src)
    ax, az, bx, bz, d = map(float, m.groups())
    return math.hypot(bx - ax, bz - az), d

COL = {  # the shipped colours of paddock.js (sRGB hex), so the baked buildings keep its look
    'wall': 0xe6e3df, 'wallGrey': 0xc9c7c6, 'base': 0x8d8c90, 'glass': 0x232b35, 'door': 0x6f7a86, 'doorDark': 0x4d5560,
    'roofLight': 0xd4d4d2, 'blue': 0x4f78b8, 'white': 0xeef0f2, 'steel': 0x9aa0a8, 'steelDark': 0x55595f,
    'frame': 0x3a3e44, 'inside': 0x3c3f44, 'concrete': 0xb5b2b0,
}


class Kit:
    """Boxes and prisms in a building's frame, kept as two groups (walls: plaster grain, metal: metal grain)."""
    def __init__(self):
        self.parts = {'wall': [], 'metal': [], 'slats': []}   # (slats: too fine for the shade's picture, not baked)

    def box(self, kind, u0, u1, v0, v1, y0, y1, col):
        self.parts[kind].append(('box', (min(u0, u1), max(u0, u1), min(v0, v1), max(v0, v1), min(y0, y1), max(y0, y1)), col))

    def poly(self, kind, quads, col):
        self.parts[kind].append(('quads', quads, col))


def race_control(k, L, D):
    # ground floor: a concrete body set back 0.25 m behind piers, so the doors stand in real reveals
    k.box('wall', 0, L, -D, -0.25, -0.5, 2.9, COL['wallGrey'])
    doors = [u for u in [2.0 + 4.5 * i for i in range(10)] if u < L - 1]
    edges = [0.0]
    for u in doors: edges += [u - 0.55, u + 0.55]
    edges.append(L)
    for i in range(0, len(edges), 2):
        if edges[i + 1] - edges[i] > 0.02: k.box('wall', edges[i], edges[i + 1], -0.25, 0, -0.5, 2.9, COL['wallGrey'])
    for u in doors:
        k.box('wall', u - 0.55, u + 0.55, -0.25, 0, 2.2, 2.9, COL['wallGrey'])                   # the lintel
        k.box('metal', u - 0.5, u + 0.5, -0.22, -0.18, -0.02, 2.2, COL['door'])                     # the door in its reveal
        k.box('metal', u + 0.3, u + 0.38, -0.18, -0.12, 0.95, 1.05, COL['steel'])                   # its handle
        k.box('metal', u - 0.75, u + 0.75, -0.02, 0.6, 2.45, 2.55, COL['steelDark'])                # a small hood over it
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.5, 0.35, COL['base'])                        # the plinth
    # the floor's edge: a slab that runs out over the balcony
    k.box('wall', -0.1, L + 0.1, -D - 0.1, 0.15, 2.9, 3.15, COL['base'])
    # upper floor: white walls, the glazing set 0.35 m back behind a head band and a sill, mullions in front of it
    k.box('wall', 0.2, L - 0.2, -D + 0.2, -0.6, 3.15, 5.65, COL['wall'])
    k.box('metal', 0.45, L - 0.45, -0.36, -0.34, 3.35, 5.35, COL['glass'])
    k.box('metal', 0.45, L - 0.45, -0.6, -0.36, 3.35, 5.35, COL['inside'])                          # the room behind
    k.box('wall', 0.2, L - 0.2, -0.6, -0.2, 3.15, 3.35, COL['white'])                               # sill
    k.box('wall', 0.2, L - 0.2, -0.6, -0.2, 5.35, 5.65, COL['white'])                               # head
    for u in (0.2, L - 0.45): k.box('wall', u, u + 0.25, -0.6, -0.2, 3.35, 5.35, COL['white'])
    n = max(2, round((L - 0.9) / 1.25))
    for i in range(1, n): u = 0.45 + (L - 0.9) * i / n; k.box('metal', u - 0.04, u + 0.04, -0.34, -0.26, 3.35, 5.35, COL['frame'])
    k.box('metal', 0.45, L - 0.45, -0.34, -0.27, 4.55, 4.61, COL['frame'])                         # a transom
    # windows on the back and the ends, in frames standing out of the wall
    for u in [1.5 + 3.0 * i for i in range(8) if 1.5 + 3.0 * i < L - 1.5]:
        k.box('metal', u - 0.6, u + 0.6, -D + 0.16, -D + 0.2, 3.6, 4.8, COL['glass'])
        for (a, b, c, d) in ((u - 0.66, u + 0.66, 4.8, 4.88), (u - 0.66, u + 0.66, 3.52, 3.6)): k.box('metal', a, b, -D + 0.14, -D + 0.22, c, d, COL['white'])
    # the roof: a slab with a deep fascia, a low parapet and two boxes of plant on it
    k.box('wall', -0.4, L + 0.4, -D - 0.4, 0.4, 5.65, 6.0, COL['white'])
    k.box('wall', -0.4, L + 0.4, -D - 0.4, 0.4, 5.6, 5.65, COL['base'])                            # the fascia's shadow line
    for (a, b, c, d) in ((-0.4, L + 0.4, 0.3, 0.4), (-0.4, L + 0.4, -D - 0.4, -D - 0.3), (-0.4, -0.3, -D - 0.4, 0.4), (L + 0.3, L + 0.4, -D - 0.4, 0.4)):
        k.box('wall', a, b, c, d, 6.0, 6.25, COL['white'])
    k.box('metal', L * 0.3, L * 0.3 + 1.6, -D * 0.6, -D * 0.6 + 1.0, 6.0, 6.8, COL['steel'])
    k.box('metal', L * 0.65, L * 0.65 + 1.0, -D * 0.5, -D * 0.5 + 1.0, 6.0, 6.5, COL['steel'])
    # the balcony over the pit wall: a slab on brackets, posts, a top rail, a mid rail and glass between
    k.box('metal', 0, L, 0, 1.1, 2.95, 3.07, COL['steel'])
    k.box('metal', 0, L, 1.02, 1.1, 2.88, 3.07, COL['steelDark'])                                   # its edge
    u = 0.6
    while u < L:
        k.box('metal', u - 0.03, u + 0.03, 1.02, 1.08, 3.07, 4.07, COL['steelDark'])
        u += 1.6
    for u in [0.8 + 3.2 * i for i in range(8) if 0.8 + 3.2 * i < L]:
        k.poly('metal', [[(u - 0.04, 0.02, 2.95), (u + 0.04, 0.02, 2.95), (u + 0.04, 0.02, 2.3), (u - 0.04, 0.02, 2.3)],
                         [(u - 0.04, 1.0, 2.95), (u + 0.04, 1.0, 2.95), (u + 0.04, 0.02, 2.3), (u - 0.04, 0.02, 2.3)]], COL['steelDark'])
    k.box('metal', 0, L, 1.0, 1.1, 4.04, 4.1, COL['steel'])
    k.box('metal', 0, L, 1.03, 1.07, 3.5, 3.54, COL['steel'])


def garages(k, L, D):
    H = 2.55
    # the body set back 0.3 m on the paddock side (-D): piers between the doors and a lintel over them
    k.box('wall', 0, L, -D + 0.3, 0, -0.4, H, COL['wall'])
    doors, u = [], 2.4
    while u < L - 2: doors.append(u); u += 4.35
    edges = [0.0]
    for u in doors: edges += [u - 1.65, u + 1.65]
    edges.append(L)
    for i in range(0, len(edges), 2):
        if edges[i + 1] - edges[i] > 0.02: k.box('wall', edges[i], edges[i + 1], -D, -D + 0.3, -0.4, H, COL['wall'])
    for i, u in enumerate(doors):
        k.box('wall', u - 1.65, u + 1.65, -D, -D + 0.3, 2.2, H, COL['wall'])
        k.box('metal', u - 1.68, u + 1.68, -D - 0.05, -D, 2.2, 2.34, COL['blue'])                      # the blue band
        # a roller door 0.22 m in, its slats as a fine ridged surface (75 mm pitch)
        col = COL['door'] if i % 2 else COL['doorDark']
        y, quads = 0.0, []
        while y < 2.2 - 1e-6:
            y1 = min(2.2, y + 0.075)
            ym = (y + y1) / 2
            quads.append([(u - 1.6, -D + 0.2, y), (u + 1.6, -D + 0.2, y), (u + 1.6, -D + 0.17, ym), (u - 1.6, -D + 0.17, ym)])
            quads.append([(u - 1.6, -D + 0.17, ym), (u + 1.6, -D + 0.17, ym), (u + 1.6, -D + 0.2, y1), (u - 1.6, -D + 0.2, y1)])
            y = y1
        k.poly('slats', quads, col)
        k.box('metal', u - 1.6, u + 1.6, -D + 0.17, -D + 0.24, 2.05, 2.2, COL['steelDark'])          # the roll's box
        k.box('metal', u - 0.25, u + 0.25, -D + 0.14, -D + 0.17, 0.02, 0.1, COL['steelDark'])          # the bottom rail's grip
    k.box('wall', -0.02, L + 0.02, -D - 0.02, 0.02, -0.4, 0.25, COL['base'])                           # the plinth
    # the roof: a slab with a fascia, out 0.25 m at the ends and 0.6 over the doors
    k.box('wall', -0.25, L + 0.25, -D - 0.6, 0.3, H, H + 0.18, COL['roofLight'])
    k.box('wall', -0.25, L + 0.25, -D - 0.6, 0.3, H + 0.18, H + 0.24, COL['white'])
    # downpipes at every third pier
    for u in doors[1::3]:
        p = u - 2.17
        k.box('metal', p - 0.05, p + 0.05, -D - 0.12, -D - 0.02, -0.02, H, COL['steelDark'])
    # windows on the back (+v, to the stadium), set in frames
    u = 6.0
    while u < L - 4:
        k.box('metal', u - 0.8, u + 0.8, -0.02, 0.0, 0.8, 1.6, COL['glass'])
        for (a, b, c, d) in ((u - 0.86, u + 0.86, 1.6, 1.68), (u - 0.86, u + 0.86, 0.72, 0.8), (u - 0.86, u - 0.8, 0.8, 1.6), (u + 0.8, u + 0.86, 0.8, 1.6)):
            k.box('metal', a, b, 0.0, 0.06, c, d, COL['frame'])
        k.box('metal', u - 0.9, u + 0.9, 0.0, 0.12, 0.66, 0.72, COL['white'])                           # sill
        u += 9


BUILDINGS = [('racecontrol', 'TOWER', race_control, 512), ('garages', 'GARAGES', garages, 1024)]


def srgb(hexv):
    c = [((hexv >> s) & 255) / 255 for s in (16, 8, 0)]
    return c


def make_object(name, parts):
    bm = bmesh.new()
    colours = bm.loops.layers.color.new('col')
    for kind, geo, col in parts:
        c = srgb(col) + [1.0]
        if kind == 'box':
            u0, u1, v0, v1, y0, y1 = geo
            P = lambda u, v, y: bm.verts.new((u, -v, y))       # Blender: x = u, y = -v, z = up
            vs = [P(u0, v0, y0), P(u1, v0, y0), P(u1, v1, y0), P(u0, v1, y0), P(u0, v0, y1), P(u1, v0, y1), P(u1, v1, y1), P(u0, v1, y1)]
            faces = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
            for f in faces:
                face = bm.faces.new([vs[i] for i in f])
                for l in face.loops: l[colours] = c
        else:
            for q in geo:
                vs = [bm.verts.new((u, -v, y)) for u, v, y in q]
                face = bm.faces.new(vs)
                for l in face.loops: l[colours] = c
    # nothing that can never be seen takes room in the shade's picture: faces wholly under the ground, and undersides
    # at the foot
    bmesh.ops.recalc_face_normals(bm, faces=list(bm.faces))
    bm.normal_update()
    if name.endswith('-slats'):          # (an open strip has no inside to go by: the slats face the paddock, -v = Blender +y)
        for f in bm.faces:
            if f.normal.y < 0: f.normal_flip()
        bm.normal_update()
    gone = [f for f in bm.faces if max(v.co.z for v in f.verts) < 0.02 or (f.normal.z < -0.9 and f.calc_center_median().z < 0.1)]
    bmesh.ops.delete(bm, geom=gone, context='FACES_ONLY')
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if not v.link_faces], context='VERTS')
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.scene.collection.objects.link(ob)
    return ob


def bake(obs, size, name):
    """Short-range ambient occlusion (1.2 m) into one shared lightmap UV of the building's pieces."""
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'
    sc.cycles.device = 'CPU'
    sc.cycles.samples = SAMPLES
    sc.cycles.seed = 42
    sc.world = sc.world or bpy.data.worlds.new('w')
    sc.world.light_settings.distance = 1.2
    # the ground under it, as an occluder only (contact shade at the foot)
    bpy.ops.mesh.primitive_plane_add(size=200, location=(0, 0, 0))
    ground = bpy.context.active_object
    for ob in obs:
        ob.data.uv_layers.new(name='bake')
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    bpy.context.view_layer.objects.active = obs[0]
    bpy.ops.object.mode_set(mode='EDIT')
    bpy.ops.mesh.select_all(action='SELECT')
    bpy.ops.uv.lightmap_pack(PREF_CONTEXT='ALL_FACES', PREF_PACK_IN_ONE=True, PREF_NEW_UVLAYER=False, PREF_MARGIN_DIV=0.3)
    bpy.ops.object.mode_set(mode='OBJECT')
    img = bpy.data.images.new(name + '-ao', size, size, alpha=False, float_buffer=False)
    img.colorspace_settings.name = 'Non-Color'
    for ob in obs:
        mat = bpy.data.materials.new(ob.name + '-m'); mat.use_nodes = True
        node = mat.node_tree.nodes.new('ShaderNodeTexImage'); node.image = img
        mat.node_tree.nodes.active = node
        ob.data.materials.append(mat)
        ob.data.uv_layers.active = ob.data.uv_layers['bake']
    bpy.ops.object.select_all(action='DESELECT')
    for ob in obs: ob.select_set(True)
    sc.render.bake.margin = 6
    sc.render.bake.use_clear = True
    bpy.ops.object.bake(type='AO')
    path = os.path.join(OUT, name + '-ao.png')
    img.filepath_raw = path; img.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'BW'
    img.save()
    bpy.data.objects.remove(ground)
    return path


def export(obs, path):
    """Triangles as the game reads them: per piece a count, then per corner Int16 position (1/200 m: u, y, v),
    Int8 normal, Uint8 colour (sRGB), Uint16 bake UV."""
    out = bytearray(struct.pack('<I', len(obs)))
    tris = 0
    for ob in obs:
        me = ob.data
        me.calc_loop_triangles()
        uv = me.uv_layers['bake'].data
        col = me.color_attributes['col'].data
        rows = []
        for t in me.loop_triangles:
            n = t.normal
            for li in t.loops:
                l = me.loops[li]; p = me.vertices[l.vertex_index].co
                c = col[li].color
                q = uv[li].uv
                rows.append(struct.pack('<hhhh bbbb BBBB HH',
                    round(p.x * 200), round(p.z * 200), round(-p.y * 200), 0,
                    round(n.x * 127), round(n.z * 127), round(-n.y * 127), 0,
                    *(round(min(1, max(0, x)) * 255) for x in (c[0], c[1], c[2])), 255,
                    round(min(1, max(0, q.x)) * 65535), round(min(1, max(0, q.y)) * 65535)))
        tris += len(me.loop_triangles)
        out += struct.pack('<I', len(rows)) + b''.join(rows)
    open(path, 'wb').write(out)
    return tris


def main():
    os.makedirs(OUT, exist_ok=True)
    man = {'recipe': RECIPE, 'samples': SAMPLES, 'blender': bpy.app.version_string, 'buildings': {}}
    for name, const, fn, size in BUILDINGS:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        L, D = outline(const)
        k = Kit(); fn(k, L, D)
        obs = [make_object(name + '-' + kind, k.parts[kind]) for kind in ('wall', 'metal')]
        fine = [make_object(name + '-slats', k.parts['slats'])] if k.parts['slats'] else []
        # (Blender's colour attribute keeps the sRGB numbers as given: the game reads them as paddock.js's hex)
        ao = bake(obs, size, name)
        bin_path = os.path.join(OUT, name + '.bin')
        for ob in fine: ob.data.uv_layers.new(name='bake')
        tris = export(obs + fine, bin_path)
        h = hashlib.sha1(open(bin_path, 'rb').read() + open(ao, 'rb').read()).hexdigest()[:12]
        man['buildings'][name] = {'len': round(L, 3), 'depth': D, 'tris': tris, 'bin': os.path.getsize(bin_path), 'ao': os.path.getsize(ao), 'aoSize': size, 'hash': h}
        print(name, man['buildings'][name], flush=True)
    json.dump(man, open(os.path.join(OUT, 'manifest.json'), 'w'), indent=1)


main()
