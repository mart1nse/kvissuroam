# a quick picture of pieces while working: look(path, [(V, F, colour)], ...); Cycles, a soft sky and one low sun
import bpy, numpy as np
from mathutils import Vector
import garment
def look(path, parts, eye=(1.6, 1.4, -3.2), at=(0, .95, 0), size=(700, 1000), lens=60, samples=24, shade=True, pic=None):
    garment.clear(); sc = bpy.context.scene
    for c in list(bpy.data.cameras) + list(bpy.data.lights): (bpy.data.cameras if hasattr(c, 'lens') else bpy.data.lights).remove(c)
    for p in parts:
        V, F, col = p[:3]; o = garment.mesh('p', V, F); m = bpy.data.materials.new('m'); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8
        if len(p) > 3:      # (a picture: corners' places in it, and the file)
            uv = o.data.uv_layers.new(name='u'); uv.data.foreach_set('uv', np.asarray(p[3], np.float32).ravel()); t = m.node_tree.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(p[4], check_existing=False); m.node_tree.links.new(t.outputs[0], b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value = (*[((q / 255) ** 2.2) for q in (col >> 16, col >> 8 & 255, col & 255)], 1)
        o.data.materials.append(m)
        if len(p) > 5: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); o.data.normals_split_custom_set_from_vertices([tuple(q) for q in p[5]])
        elif shade: o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
    g = garment.mesh('g', [(-20, 0, -20), (20, 0, -20), (20, 0, 20), (-20, 0, 20)], [(0, 2, 1), (0, 3, 2)]); m = bpy.data.materials.new('g'); m.use_nodes = True; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.35, .36, .38, 1); g.data.materials.append(m)
    cd = bpy.data.cameras.new('c'); cd.lens = lens; cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); cam.location = eye
    z = (Vector(eye) - Vector(at)).normalized(); x = Vector((0, 1, 0)).cross(z).normalized(); y = z.cross(x); from mathutils import Matrix; cam.matrix_world = Matrix((( x.x, y.x, z.x, eye[0]), (x.y, y.y, z.y, eye[1]), (x.z, y.z, z.z, eye[2]), (0, 0, 0, 1))); sc.camera = cam
    ld = bpy.data.lights.new('s', 'SUN'); ld.energy = 3; ld.angle = .05; ld.color = (1, .93, .82); s = bpy.data.objects.new('s', ld); sc.collection.objects.link(s); s.rotation_mode = 'QUATERNION'; s.rotation_quaternion = Vector((.55, .6, -.6)).to_track_quat('Z', 'Y')
    w = sc.world or bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes.get('Background'); bg.inputs[0].default_value = (.72, .78, .95, 1); bg.inputs[1].default_value = .75
    sc.render.engine = 'CYCLES'; sc.cycles.samples = samples; sc.cycles.use_denoising = True; sc.cycles.device = 'CPU'; sc.cycles.max_bounces = 3; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.view_settings.view_transform = 'Standard'
    sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 90; sc.render.filepath = path; bpy.ops.render.render(write_still=True); garment.clear()
