# A person's shape for the game's local heroes, out of MakeHuman's own base mesh and targets (CC0; the ones shipped inside the `anny` package on PyPI,
# HUMAN says where they lie). Nothing of it is drawn as it is: a figure takes the head, the neck, the hands and what its clothes leave bare from here
# (`bare`), and everything else is only what the clothes are laid over (garment.py).
#   metres, y up, the person looks to -z and has the left hand at -x, as every figure of the game does
import gzip, json, os, itertools
import numpy as np

HUMAN = os.environ.get('HUMAN', '/root/bl/mh')
AXES = {
    'gender': (['female', 'male'], [0, 1]), 'age': (['baby', 'child', 'young', 'old'], [0, .1875, .5, 1]),
    'muscle': (['minmuscle', 'averagemuscle', 'maxmuscle'], [0, .5, 1]), 'weight': (['minweight', 'averageweight', 'maxweight'], [0, .5, 1]),
    'height': (['minheight', '', 'maxheight'], [0, .5, 1]), 'proportions': (['uncommonproportions', '', 'idealproportions'], [0, .5, 1]),
    'cupsize': (['mincup', 'averagecup', 'maxcup'], [0, .5, 1]), 'firmness': (['minfirmness', 'averagefirmness', 'maxfirmness'], [0, .5, 1]),
}
# the game's bones: parent, and which of the rig's bones belong to each (their weights are summed)
BONES = ['pelvis', 'belly', 'chest', 'neck', 'head', 'uarmL', 'farmL', 'handL', 'uarmR', 'farmR', 'handR', 'thighL', 'shinL', 'footL', 'toeL', 'thighR', 'shinR', 'footR', 'toeR']
RIG = {'pelvis': ['Root', 'pelvis'], 'belly': ['spine_01', 'spine_02'], 'chest': ['spine_03', 'clavicle_l', 'clavicle_r'], 'neck': ['neck_01'], 'head': ['head']}
for g, s in (('L', 'l'), ('R', 'r')):
    RIG |= {'uarm' + g: ['upperarm_' + s], 'farm' + g: ['lowerarm_' + s], 'thigh' + g: ['thigh_' + s], 'shin' + g: ['calf_' + s], 'foot' + g: ['foot_' + s], 'toe' + g: ['ball_' + s],
            'hand' + g: ['hand_' + s] + [f'{f}_0{k}_{s}' for f in ('thumb', 'index', 'middle', 'ring', 'pinky') for k in (1, 2, 3)]}

def _obj():
    v, vt, f, ft, grp, g = [], [], [], [], [], ''
    for l in open(f'{HUMAN}/3dobjs/base.obj'):
        if l.startswith('v '): v.append([float(q) for q in l.split()[1:4]])
        elif l.startswith('vt '): vt.append([float(q) for q in l.split()[1:3]])
        elif l.startswith('g '): g = l.split()[1]
        elif l.startswith('f '):
            c = [q.split('/') for q in l.split()[1:]]; f.append([int(q[0]) - 1 for q in c]); ft.append([int(q[1]) - 1 for q in c]); grp.append(g)
    return np.array(v), np.array(vt), f, ft, np.array(grp)
def _target(path):
    p = f'{HUMAN}/targets/{path}.target.gz'
    if not os.path.exists(p): return None
    a = np.array([[float(q) for q in l.split()] for l in gzip.open(p, 'rt') if l.strip() and l[0] != '#']).reshape(-1, 4)
    return a[:, 0].astype(int), a[:, 1:]
def _mix(axis, x):
    names, at = AXES[axis]; x = float(np.clip(x, 0, 1)); i = min(int(np.searchsorted(at, x, 'right')) - 1, len(at) - 2); t = (x - at[i]) / (at[i + 1] - at[i])
    return [(n, w) for n, w in ((names[i], 1 - t), (names[i + 1], t)) if w > 1e-6]

def unit(v): return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-12)
def rot(axis, a):
    x, y, z = unit(np.asarray(axis, float)); c, s = np.cos(a), np.sin(a); C = 1 - c
    return np.array([[c + x * x * C, x * y * C - z * s, x * z * C + y * s], [y * x * C + z * s, c + y * y * C, y * z * C - x * s], [z * x * C - y * s, z * y * C + x * s, c + z * z * C]])

class Human:
    """tall: metres from the sole to the crown; the rest 0 to 1 as MakeHuman counts them (age: .1875 a child, .5 grown, 1 old); more: {target: amount}"""
    def __init__(s, tall, gender=1., age=.6, muscle=.5, weight=.5, height=.5, proportions=.6, cupsize=.4, firmness=.6, more={}):
        V, s.VT, F, FT, s.group = _obj(); have = dict(gender=gender, age=age, muscle=muscle, weight=weight, height=height, proportions=proportions, cupsize=cupsize, firmness=firmness); m = {k: _mix(k, v) for k, v in have.items()}
        def add(path, w):
            t = _target(path)
            if t is not None and abs(w) > 1e-5: V[t[0]] += w * t[1]
            return t is not None
        for (g, a), (ag, b) in itertools.product(m['gender'], m['age']):
            add(f'macrodetails/caucasian-{g}-{ag}', a * b)
            for (mu, c), (we, d) in itertools.product(m['muscle'], m['weight']):
                w = a * b * c * d; add(f'macrodetails/universal-{g}-{ag}-{mu}-{we}', w)
                for h, e in m['height']: h and add(f'macrodetails/height/{g}-{ag}-{mu}-{we}-{h}', w * e)
                for p, e in m['proportions']: p and add(f'macrodetails/proportions/{g}-{ag}-{mu}-{we}-{p}', w * e)
                if g == 'female' and ag != 'baby':
                    for (cu, e), (fi, f) in itertools.product(m['cupsize'], m['firmness']): add(f'breast/{g}-{ag}-{mu}-{we}-{cu}-{fi}', w * e * f)
        for path, w in more.items():
            both = [path.replace('/*', '/l'), path.replace('/*', '/r')] if '/*' in path else [path]
            for p in both: assert add(p, w), p
        body = V[:13380]; k = tall / (body[:, 1].max() - body[:, 1].min()); V = (V - [0, body[:, 1].min(), 0]) * k * [-1, 1, -1]
        s.V, s.F, s.FT = V, F, FT; idx = json.load(open(f'{HUMAN}/mesh_metadata/basemesh_vertex_groups.json')); s.groups = {n: np.concatenate([np.arange(a, b + 1) for a, b in r]) for n, r in idx.items()}
        w = json.load(open(f'{HUMAN}/rigs/standard/weights.game_engine.json'))['weights']; s.rigW = {}
        for n, l in w.items():
            a = np.zeros(len(V))
            if l: q = np.array(l); a[q[:, 0].astype(int)] = q[:, 1]
            s.rigW[n] = a
        s.W = np.stack([sum(s.rigW[r] for r in RIG[b]) for b in BONES], 1); t = s.W.sum(1, keepdims=True); s.W = np.where(t > 0, s.W / np.maximum(t, 1e-9), np.eye(len(BONES))[0])
        s.places()
    def cube(s, n): return s.V[s.groups['joint-' + n]].mean(0)
    def places(s):
        """where each bone turns, and the ends of the hands, feet and head"""
        j = {'pelvis': s.cube('pelvis'), 'belly': s.cube('spine-3'), 'chest': s.cube('spine-1'), 'neck': s.cube('neck'), 'head': s.cube('head')}
        for g, a in (('L', 'l'), ('R', 'r')): j |= {'uarm' + g: s.cube(a + '-shoulder'), 'farm' + g: s.cube(a + '-elbow'), 'hand' + g: s.cube(a + '-hand'), 'thigh' + g: s.cube(a + '-upper-leg'), 'shin' + g: s.cube(a + '-knee'), 'foot' + g: s.cube(a + '-ankle'), 'toe' + g: s.cube(a + '-foot-1'), 'palm' + g: s.cube(a + '-finger-3-1') * .6 + s.cube(a + '-hand') * .4, 'eye' + g: s.cube(a + '-eye')}
        for g, a in (('L', 'l'), ('R', 'r')): w = s.cube(a + '-hand'); j['out' + g] = unit(np.cross(s.cube(a + '-finger-2-1') - w, s.cube(a + '-finger-5-1') - w)) * (-1 if g == 'R' else 1)       # (no place: the way the back of the hand looks)
        s.J = j; s.top = s.V[:13380, 1].max(); s.headk = (s.top - j['eyeR'][1]) / .11; return j      # (headk: how big the head is beside a man's of 1.75 m)

    def sit(s, thigh, shin, spread=(0., 0.), foot_=(0., 0.)):
        """the legs of somebody sitting: how far each thigh is raised, each shin let down again and each foot's toes raised (left, right), radians; s.sat: a foot's whole turn"""
        s.sat = {}
        for i, (g, a) in enumerate((('L', 'l'), ('R', 'r'))):
            foot = [f'foot_{a}', f'ball_{a}']
            for bones, at, A in (([f'thigh_{a}', f'calf_{a}'] + foot, f'{a}-upper-leg', thigh[i]), ([f'calf_{a}'] + foot, f'{a}-knee', -shin[i]), (foot, f'{a}-ankle', foot_[i])):       # (the joints' own cubes go with the bones: they have their weights)
                R = rot([1, 0, 0], A); R = (rot([0, 1, 0], spread[i]) @ R) if 'thigh' in bones[0] else R; s.turn(bones, s.cube(at), R); s.sat[g] = R @ s.sat.get(g, np.eye(3))
        s.places()
    def turn(s, rigbones, at, R, soft=None):
        """turn what hangs on some of the rig's own bones about a point (before anything is made of it: fingers to a grip, a head to the side)"""
        w = np.clip(sum(s.rigW[b] for b in rigbones), 0, 1)[:, None]; at = np.asarray(at); s.V = s.V + w * ((s.V - at) @ np.asarray(R).T + at - s.V)
    def fingers(s, side, curl, thumb=(0, 0), spread=0.):
        """curl: how far each finger's three joints close, radians (one number, or four of three); thumb: across the palm, and closing"""
        a = 'lr'[side == 'R']; C = np.broadcast_to(np.asarray(curl, float), (4, 3)); wrist = s.cube(a + '-hand'); k1, k4 = s.cube(f'{a}-finger-2-1'), s.cube(f'{a}-finger-5-1')
        # (the palm's own way: out of the back of the hand)
        out = unit(np.cross(k1 - wrist, k4 - wrist)) * (-1 if side == 'R' else 1); names = ['index', 'middle', 'ring', 'pinky']
        for f, n in enumerate(names):
            for k in range(3):
                p = s.cube(f'{a}-finger-{f + 2}-{k + 1}'); q = s.cube(f'{a}-finger-{f + 2}-{k + 2}'); ax = unit(np.cross(q - p, out)); ch = [f'{n}_0{m}_{a}' for m in range(k + 1, 4)]
                cubes = np.concatenate([s.groups[f'joint-{a}-finger-{f + 2}-{m}'] for m in range(k + 2, 5)]); R = rot(ax, -C[f, k])
                if k == 0 and spread: R = rot(out, spread * (f - 1.5) * (1 if side == 'R' else -1)) @ R
                s.turn(ch, p, R); s.V[cubes] = (s.V[cubes] - p) @ R.T + p
        for k, t in enumerate((thumb[0], thumb[1], thumb[1])):
            p = s.cube(f'{a}-finger-1-{k + 1}'); q = s.cube(f'{a}-finger-1-{k + 2}'); R = rot(unit(np.cross((k1 + k4) / 2 - wrist, out)), -t) if k == 0 else rot(unit(np.cross(q - p, out)), -t)
            cubes = np.concatenate([s.groups[f'joint-{a}-finger-1-{m}'] for m in range(k + 2, 5)]); s.turn([f'thumb_0{m}_{a}' for m in range(k + 1, 4)], p, R); s.V[cubes] = (s.V[cubes] - p) @ R.T + p

    def faces(s, *groups): return [i for i, g in enumerate(s.group) if g in groups]
    def bone(s, *names): return s.W[:, [BONES.index(n) for n in names]].sum(1)
