# python view.py body.pkl,parts.pkl,inside.pkl <view,...> [w,h,samples]: pictures r_<view>.jpg in the work folder
import pickle, sys; from cyc import *
LOOK = {'card': ((.19, .065, .02), .5, 0, .2), 'seat': ((.21, .075, .024), .45, 0, .2), 'lamp': ((.6, .62, .65), .2, .3, 1), 'dial': ((.01, .01, .01), .3, 0, 1),'paint': ((.012, .022, .075), .32, 0, 1), 'line': ((0, 0, 0), 1, 0, 0), 'well': ((.002, .002, .002), 1, 0, 0), 'chrome': ((.9, .9, .9), .07, 1, 0), 'rubber': ((.005, .005, .005), .9, 0, 0), 'gloss': ((.003, .003, .003), .2, 0, 0), 'silver': ((.6, .62, .65), .3, .9, 0), 'plastic': ((.005, .005, .005), .6, 0, 0),
    'reflector': ((.25, .003, .003), .2, 0, 1), 'amber': ((.6, .16, 0), .25, 0, 1), 'lens': ((.75, .78, .8), .12, .6, 0), 'steel': ((.27, .28, .29), .22, 1, 0), 'clad': ((.02, .021, .024), .78, 0, 0), 'cloth': ((.45, .33, .2), .85, 0, 0), 'leather': ((.19, .065, .02), .45, 0, .2), 'carpet': ((.04, .032, .027), .95, 0, 0), 'dash': ((.012, .022, .075), .4, 0, .6), 'pad': ((.01, .01, .011), .6, 0, 0)}
def load(files):
    M = {}
    for f in files:
        for i, p in enumerate(pickle.load(open(f, 'rb'))):
            k = p.mat.split(':')[-1]
            if not len(p.F): continue
            if k not in M:
                if k == 'glass': M[k] = mat(k, (.8, .9, .9), .02, 0, 0, 0); b = M[k].node_tree.nodes['Principled BSDF']; b.inputs['Alpha'].default_value = .16
                else: M[k] = mat(k, *LOOK.get(k, ((.5, 0, .5), .5, 0, 0)))
            add(f'{k}{i}', p.V, p.F, p.N, M[k])
if __name__ == '__main__':
    fs, vs = sys.argv[1].split(','), sys.argv[2].split(','); w, h, spp = (int(q) for q in (sys.argv[3] if len(sys.argv) > 3 else '900,540,16').split(',')); scene(w, h, spp); load(fs)
    for v in vs:
        q = VIEWS[v] if v in VIEWS else None
        shoot(*q, f'r_{v}.jpg')
