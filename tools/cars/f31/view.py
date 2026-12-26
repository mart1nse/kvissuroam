# python view.py body.pkl,parts.pkl <view,...> [w,h,samples]: pictures r_<view>.jpg in the work folder (the small studio is the 356's)
import pickle, sys, os; sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../p356')); from cyc import *
LOOK = {'paint': ((.055, .06, .068), .3, .55, 1), 'line': ((0, 0, 0), 1, 0, 0), 'well': ((.002, .002, .002), 1, 0, 0), 'chrome': ((.8, .8, .82), .1, 1, 0), 'rubber': ((.006, .006, .006), .85, 0, 0), 'gloss': ((.004, .004, .005), .22, 0, 0), 'silver': ((.6, .62, .65), .3, .9, 0), 'plastic': ((.008, .008, .009), .6, 0, 0), 'alloy': ((.62, .64, .67), .28, .85, 0),
    'reflector': ((.28, .004, .004), .2, 0, 1), 'steel': ((.27, .28, .29), .3, 1, 0), 'disc': ((.35, .36, .38), .3, 1, 0), 'chmsl': ((.2, .004, .004), .2, 0, 1), 'gunmetal': ((.1, .1, .11), .4, .8, 0), 'roundel': ((.3, .4, .7), .2, 0, 1), 'plate': ((.8, .8, .8), .4, 0, 0), 'badge': ((.7, .7, .7), .3, 1, 0), 'lens': ((.75, .78, .8), .12, .6, 0), 'glass': ((.006, .008, .01), .03, 0, 1), 'lamp': ((.6, .65, .7), .08, .5, 1), 'tail': ((.4, .006, .004), .08, 0, 1), 'kidney': ((.004, .004, .004), .4, 0, 0), 'sidein': ((.006, .006, .006), .5, 0, 0), 'midin': ((.006, .006, .006), .5, 0, 0)}
VIEWS.update({'f34': ((3.9, 1.5, -5.4), (0, .55, -.15), 32), 'r34': ((3.8, 1.6, 5.6), (0, .55, .2), 32), 'side': ((9.5, 1.1, .1), (0, .66, .1), 28), 'front': ((-.9, 1.1, -6.6), (0, .6, -.4), 20), 'back': ((-.8, 1.3, 6.9), (0, .65, .6), 20), 'nose': ((1.6, 1.0, -4.0), (.35, .5, -2.0), 26), 'tail': ((1.9, 1.1, 4.3), (.4, .7, 2.1), 26), 'door': ((3.6, 1.3, -1.6), (.8, .75, .1), 34), 'arch': ((2.6, .6, -2.6), (.8, .4, -1.4), 30), 'top': ((2.6, 3.4, 2.6), (0, 1.0, .5), 36), 'lip': ((1.2, 1.9, 3.6), (.25, 1.3, 1.8), 24), 'mirror': ((1.9, 1.2, -1.6), (.85, .98, -.4), 26)})
def load(files):
    M = {}
    for f in files:
        for i, p in enumerate(pickle.load(open(f, 'rb'))):
            k = p.mat.split(':')[-1]
            if not len(p.F): continue
            if k not in M:
                M[k] = mat(k, *LOOK.get(k, ((.5, 0, .5), .5, 0, 0)))
                if p.uv is not None and p.mat[:3] == 'art':
                    t = M[k].node_tree; im = t.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(os.path.abspath('f31.webp'), check_existing=True); b = t.nodes['Principled BSDF']; t.links.new(im.outputs[0], b.inputs['Base Color']); t.links.new(im.outputs[1], b.inputs['Alpha']); b.inputs['Metallic'].default_value = 0
            o = add(f'{k}{i}', p.V, p.F, p.N, M[k])
            if p.uv is not None and p.mat[:3] == 'art': o.data.uv_layers.new(name='u').data.foreach_set('uv', p.uv[p.F].astype(np.float32).ravel())
if __name__ == '__main__':
    fs, vs = sys.argv[1].split(','), sys.argv[2].split(','); w, h, spp = (int(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '900,540,16').split(',')); scene(w, h, spp); load(fs)
    for v in vs: shoot(*VIEWS[v], f'r_{v}.jpg')
