# a small studio in Cycles to look at the pieces before the game has them (view.py)
import bpy,numpy as np,sys,math
def scene(w=960,h=600,spp=24):
    bpy.ops.wm.read_factory_settings(use_empty=True); sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.device='CPU'; sc.cycles.samples=spp; sc.cycles.use_denoising=True; sc.cycles.max_bounces=5
    sc.render.resolution_x=w; sc.render.resolution_y=h; sc.view_settings.view_transform='AgX'
    W=bpy.data.worlds.new('w'); sc.world=W; W.use_nodes=True; nt=W.node_tree; bg=nt.nodes['Background']; tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); cr=nt.nodes.new('ShaderNodeValToRGB')
    nt.links.new(tc.outputs['Generated'],sx.inputs[0]); mp=nt.nodes.new('ShaderNodeMapRange'); mp.inputs[1].default_value=-1; nt.links.new(sx.outputs[2],mp.inputs[0]); nt.links.new(mp.outputs[0],cr.inputs[0]); nt.links.new(cr.outputs[0],bg.inputs[0])
    e=cr.color_ramp.elements; e[0].position=.0; e[0].color=(.16,.15,.14,1); e[1].position=1; e[1].color=(.18,.32,.62,1)
    for p,c in((.495,(.2,.19,.18,1)),(.5,(.05,.07,.05,1)),(.53,(.07,.1,.06,1)),(.535,(.95,.82,.7,1)),(.62,(.75,.78,.85,1))): q=e.new(p); q.color=c
    bg.inputs[1].default_value=.9
    L=bpy.data.lights.new('s','SUN'); L.energy=3.2; L.angle=.02; o=bpy.data.objects.new('s',L); o.rotation_euler=(math.radians(48),0,math.radians(-140)); sc.collection.objects.link(o)
    bpy.ops.mesh.primitive_plane_add(size=60); bpy.context.object.data.materials.append(mat('g',(.22,.21,.2),.9))
    cam=bpy.data.cameras.new('c'); co=bpy.data.objects.new('c',cam); sc.collection.objects.link(co); sc.camera=co
    return sc
def mat(n,c,r=.5,m=0,coat=0,tr=0,em=0):
    M=bpy.data.materials.new(n); M.use_nodes=True; b=M.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.02; b.inputs['Transmission Weight'].default_value=tr; return M
# the game's x right, y up, z back -> blender x right, y forwards, z up
G=lambda V:np.stack([V[:,0],-V[:,2],V[:,1]],1)
def add(name,V,F,N,M):
    me=bpy.data.meshes.new(name); me.from_pydata(G(np.asarray(V,float)).tolist(),[],np.asarray(F).tolist()); me.materials.append(M)
    if N is not None: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.normals_split_custom_set_from_vertices(G(np.asarray(N,float)).tolist())
    o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def shoot(c,t,fov,out):
    from mathutils import Vector
    sc=bpy.context.scene; o=sc.camera; a=Vector((c[0],-c[2],c[1])); b=Vector((t[0],-t[2],t[1])); o.location=a; o.rotation_euler=(b-a).to_track_quat('-Z','Y').to_euler(); o.data.angle=math.radians(fov); sc.render.filepath=out; sc.render.image_settings.file_format='JPEG'; bpy.ops.render.render(write_still=True)
VIEWS={'f34':((3.9,1.5,-5.2),(0,.5,-.15),30),'r34':((3.8,1.6,5.4),(0,.5,.15),30),'side':((8.5,1.0,.1),(0,.55,.1),28),'front':((-1.2,1.5,-5.6),(0,.5,-.4),28),'back':((-.8,1.9,4.9),(0,.5,.6),27),'in':((-2.0,2.3,1.9),(.0,.75,.15),36),'inf':((1.6,2.4,-2.2),(0,.75,.25),34),'rb':((2.6,.75,1.0),(.75,.40,1.75),26),'rb2':((1.9,.9,3.6),(.55,.42,1.8),24),'fl':((1.3,.75,-3.4),(.6,.5,-1.6),22),'wh':((2.6,.55,-1.5),(.72,.32,-1.05),20),'hood':((1.9,1.55,2.6),(.15,.8,.6),32)}
