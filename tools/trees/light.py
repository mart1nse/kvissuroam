"""Blender lights a spray and takes its pictures (sprays.py says what they are)."""
import numpy as np
import bpy

W, H, WIDE, HIGH = 384, 512, 1.5, 2.0            # a spray's cell in pixels and in metres


def _scene(w, h, wide, high):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; s.cycles.device = 'CPU'; s.cycles.use_denoising = False
    s.cycles.max_bounces = 5; s.cycles.transparent_max_bounces = 4; s.render.film_transparent = True
    s.render.resolution_x, s.render.resolution_y = w, h; s.view_settings.view_transform = 'Raw'; s.cycles.pixel_filter_type = 'BLACKMAN_HARRIS'; s.cycles.filter_width = 1.3
    s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'; s.render.image_settings.color_mode = 'RGBA'
    c = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); s.collection.objects.link(c); s.camera = c
    c.data.type = 'ORTHO'; c.data.ortho_scale = max(wide, high); c.location = (0, high / 2, 5); c.data.clip_end = 20
    w0 = bpy.data.worlds.new('w'); s.world = w0; w0.use_nodes = True
    return s


def _look(s, path, spp):
    s.cycles.samples = spp; s.render.filepath = path; bpy.ops.render.render(write_still=True)
    im = bpy.data.images.load(path); a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a)
    a = a.reshape(im.size[1], im.size[0], 4)[::-1].copy(); bpy.data.images.remove(im); return a


def pictures(v, f, a, w=W, h=H, wide=WIDE, high=HIGH, tmp='/tmp/trees/look.exr', spp=48):
    """v: corners, f: triangles, a: a corner's (tone, brightness, place across and along its leaf). Returns cover, light, tone, tilt."""
    s = _scene(w, h, wide, high)
    m = bpy.data.meshes.new('m'); m.vertices.add(len(v)); m.vertices.foreach_set('co', v.astype(np.float32).ravel())
    m.loops.add(len(f) * 3); m.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    m.polygons.add(len(f)); m.polygons.foreach_set('loop_start', np.arange(len(f), dtype=np.int32) * 3)
    m.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); m.update()
    for i, n in enumerate(('tone', 'bright', 'lx', 'ly')):
        m.attributes.new(n, 'FLOAT', 'POINT').data.foreach_set('value', a[:, i].astype(np.float32))
    o = bpy.data.objects.new('o', m); s.collection.objects.link(o)
    mat = bpy.data.materials.new('leaf'); mat.use_nodes = True; m.materials.append(mat)
    N, K = mat.node_tree.nodes, mat.node_tree.links
    def fresh():
        N.clear(); return N.new('ShaderNodeOutputMaterial')
    def attr(n): x = N.new('ShaderNodeAttribute'); x.attribute_name = n; return x.outputs['Fac']
    def math_(op, x, y=None):
        t = N.new('ShaderNodeMath'); t.operation = op
        for i, q in enumerate((x, y)):
            if q is None: continue
            if isinstance(q, (int, float)): t.inputs[i].default_value = q
            else: K.new(q, t.inputs[i])
        return t.outputs[0]
    bg = s.world.node_tree.nodes['Background']
    # its light: a leaf lets a third of it through; the veins: a pale rib and faint side ribs running up from it
    out = fresh(); lx, ly = math_('ABSOLUTE', attr('lx')), attr('ly')
    rib = math_('MAXIMUM', 0.0, math_('SUBTRACT', 1.0, math_('MULTIPLY', lx, 26.0)))
    side = math_('SINE', math_('MULTIPLY', math_('SUBTRACT', ly, math_('MULTIPLY', lx, 0.75)), 48.0))
    b = math_('MULTIPLY', attr('bright'), math_('ADD', math_('ADD', 0.44, math_('MULTIPLY', rib, 0.13)), math_('MULTIPLY', side, 0.025)))
    back = N.new('ShaderNodeNewGeometry').outputs['Backfacing']; b = math_('MULTIPLY', b, math_('ADD', 1.0, math_('MULTIPLY', back, 0.22)))      # (paler from under)
    rgb = N.new('ShaderNodeCombineColor'); [K.new(b, rgb.inputs[i]) for i in range(3)]
    d, t, mix = N.new('ShaderNodeBsdfDiffuse'), N.new('ShaderNodeBsdfTranslucent'), N.new('ShaderNodeMixShader'); mix.inputs[0].default_value = 0.32
    K.new(rgb.outputs[0], d.inputs[0]); K.new(rgb.outputs[0], t.inputs[0]); K.new(d.outputs[0], mix.inputs[1]); K.new(t.outputs[0], mix.inputs[2]); K.new(mix.outputs[0], out.inputs[0])
    # (the sky before the spray is brighter than what is behind it, which is the crown)
    wn, wl = s.world.node_tree.nodes, s.world.node_tree.links
    tc, sep, mr = wn.new('ShaderNodeTexCoord'), wn.new('ShaderNodeSeparateXYZ'), wn.new('ShaderNodeMapRange')
    wl.new(tc.outputs['Generated'], sep.inputs[0]); wl.new(sep.outputs['Z'], mr.inputs['Value']); mr.inputs['From Min'].default_value = -0.5; mr.inputs['From Max'].default_value = 0.6
    mr.inputs['To Min'].default_value = 0.25; mr.inputs['To Max'].default_value = 1.25; wl.new(mr.outputs['Result'], bg.inputs['Strength']); bg.inputs[0].default_value = (1, 1, 1, 1)
    im = _look(s, tmp, spp); cover = im[..., 3]; light = im[..., 0] / np.maximum(cover, 0.02)
    # what it is, and how it is turned: its own number shining
    out = fresh(); e = N.new('ShaderNodeEmission'); K.new(e.outputs[0], out.inputs[0])
    g = N.new('ShaderNodeNewGeometry'); sp = N.new('ShaderNodeSeparateXYZ'); K.new(g.outputs['Normal'], sp.inputs[0])       # (turned to the eye by Blender)
    cc = N.new('ShaderNodeCombineColor'); K.new(attr('tone'), cc.inputs[0]); K.new(math_('ADD', 0.5, math_('MULTIPLY', sp.outputs['Y'], 0.5)), cc.inputs[1]); K.new(cc.outputs[0], e.inputs[0])
    bg.inputs['Strength'].default_value = 0; [wl.remove(x) for x in list(bg.inputs['Strength'].links)]
    im = _look(s, tmp, 24); q = np.maximum(im[..., 3], 0.02)
    return cover, light, im[..., 0] / q, im[..., 1] / q
