"""One cloud lit by Blender's own renderer (Cycles, headless `bpy`): a grid of densities in, how bright it is by light from six ways out.

    from blendclouds import render; im, A = render(rho, sig, W, H, samples)        (sig: how much one cell of full density stops)

Three suns shine at once, a red, a green and a blue one, so two renders hold all six ways (right, left, above; below, the eye's side, behind).
"""
import math, os, tempfile, time
import numpy as np


def render(rho, sig, W, H, samples=64, bounces=24, g=0.55):
    import bpy
    bpy.utils.expose_bundled_modules()
    import openvdb as vdb
    from mathutils import Vector
    nz, ny, nx = rho.shape; s = 1.0 / 64          # (a cell in Blender's metres)
    grid = vdb.FloatGrid(); grid.name = 'density'; grid.gridClass = vdb.GridClass.FOG_VOLUME
    grid.copyFromArray(np.ascontiguousarray(rho.transpose(2, 0, 1)).astype(np.float32), tolerance=1e-3)          # (x, away from the eye, up)
    grid.transform = vdb.createLinearTransform([[s, 0, 0, 0], [0, s, 0, 0], [0, 0, s, 0], [-nx * s / 2, 0, -ny * s / 2, 1]])
    path = os.path.join(tempfile.mkdtemp(), 'c.vdb'); vdb.write(path, grids=[grid])
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
    bpy.ops.object.volume_import(filepath=path, location=(0, 0, 0), rotation=(0, 0, 0)); vol = bpy.context.object
    vol.data.render.step_size = 0; vol.data.grids.load()
    m = bpy.data.materials.new('cloud'); m.use_nodes = True; n = m.node_tree.nodes; n.clear()
    p = n.new('ShaderNodeVolumePrincipled'); p.inputs['Color'].default_value = (0.9999, 0.9999, 0.9999, 1); p.inputs['Anisotropy'].default_value = g
    # (the density by an Attribute node: the shader's own 'Density Attribute' reads nothing from a grid made here, and the picture stays empty)
    a = n.new('ShaderNodeAttribute'); a.attribute_name = 'density'; k = n.new('ShaderNodeMath'); k.operation = 'MULTIPLY'; k.inputs[1].default_value = sig / s
    m.node_tree.links.new(a.outputs['Fac'], k.inputs[0]); m.node_tree.links.new(k.outputs[0], p.inputs['Density'])
    m.node_tree.links.new(p.outputs[0], n.new('ShaderNodeOutputMaterial').inputs['Volume']); vol.data.materials.clear(); vol.data.materials.append(m)
    cam = bpy.data.cameras.new('eye'); cam.type = 'ORTHO'; cam.ortho_scale = max(W, H) * s * (nx / W); cam.clip_end = 1000; eye = bpy.data.objects.new('eye', cam); sc.collection.objects.link(eye)
    eye.location = (0, -20, 0); eye.rotation_euler = (math.pi / 2, 0, 0); sc.camera = eye
    r = sc.render; r.engine = 'CYCLES'; r.resolution_x, r.resolution_y, r.resolution_percentage = W, H, 100; r.film_transparent = True; r.threads_mode = 'AUTO'
    c = sc.cycles; c.device = 'CPU'; c.samples = samples; c.use_adaptive_sampling = True; c.adaptive_threshold = 0.02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'
    c.max_bounces = c.volume_bounces = bounces; c.sample_clamp_indirect = 8; c.volume_max_steps = 512
    sc.view_settings.view_transform = 'Raw'; r.image_settings.file_format = 'OPEN_EXR'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'
    out = np.zeros((H, W, 6), np.float32); A = None
    # (each a few degrees off the straight way, as the tracer's are: a little from above, or a flat front is lit evenly)
    ways = (((1, -0.25, 0.25), (-1, -0.25, 0.25), (0, -0.2, 1)), ((0, -0.2, -1), (0.12, -1, 0.35), (0.0, 1, 0.12)))
    for k, three in enumerate(ways):
        suns = []
        for i, w in enumerate(three):
            l = bpy.data.lights.new(f's{i}', 'SUN'); l.energy = 3.14; l.angle = 0.06; l.color = [float(i == j) for j in range(3)]
            o = bpy.data.objects.new(f's{i}', l); o.rotation_euler = Vector(w).to_track_quat('Z', 'Y').to_euler(); sc.collection.objects.link(o); suns.append(o)
        r.filepath = os.path.join(os.path.dirname(path), f'r{k}.exr'); bpy.ops.render.render(write_still=True)
        img = bpy.data.images.load(r.filepath); px = np.empty(W * H * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(H, W, 4)[::-1]
        out[..., 3 * k:3 * k + 3] = px[..., :3]; A = px[..., 3] if A is None else (A + px[..., 3]) / 2
        for o in suns: bpy.data.objects.remove(o)
    return out, np.ascontiguousarray(A)
