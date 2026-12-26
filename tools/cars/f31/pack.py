# the whole car in one small file for the game: src/cars/models/f31.js reads it. A piece and its mirror image are written once, the wheel and its
# caliper once for all four.   python pack.py trim.pkl f31.bin
#   gzip( u32 length of the head | head (JSON) | the lists )     head: { box, groups: [[material, palette colour or '', mirrored too, corners, triangle corners]] }
import pickle, json, gzip, struct, sys, numpy as np
WIDE = 1.02            # (shape.py's: the lines were taken a fiftieth narrow)
PIC = ('atlas', 'head', 'tail')
def main(src, out):
    P = pickle.load(open(src, 'rb')); W = [p for p in P if hasattr(p, 'wheel') and not hasattr(p, 'src') and p.wheel[2] < 0]; P = [p for p in P if not hasattr(p, 'wheel')]; lists = {}; twins = {id(p.src) for p in P if hasattr(p, 'src')}
    for p in P:
        if hasattr(p, 'src') or not len(p.F): continue
        kind, _, name = p.mat.partition(':'); m = {'lamp': 'head', 'tail': 'tail'}.get(name, 'atlas') if kind == 'art' else kind; p.V = p.V * [WIDE, 1, 1]; lists.setdefault((m, name if m == 'pal' else '', int(id(p) in twins)), []).append(p)
    for p in W: p.V = p.V - np.array(p.wheel); lists.setdefault(('caliper' if hasattr(p, 'fixed') else 'wheel', p.mat[4:], 0), []).append(p)
    allV = np.concatenate([p.V for l in lists.values() for p in l]); lo, hi = allV.min(0), allV.max(0); groups, VV, NN, UU, II = [], [], [], [], []
    for (m, name, mir), l in sorted(lists.items()):
        V, N, U, F, n = [], [], [], [], 0
        for p in l: V.append(p.V); N.append(p.N); U.append(p.uv if m in PIC else np.zeros((len(p.V), 2))); F.append(p.F + n); n += len(p.V)
        V, N, U, F = (np.concatenate(q) for q in (V, N, U, F)); q = np.c_[np.round((V - lo) / (hi - lo) * 65535), np.round(N / np.linalg.norm(N, axis=1, keepdims=True) * 127), np.round(np.clip(U, 0, 1) * 65535)].astype(np.int64)
        u, w = np.unique(q, axis=0, return_inverse=True); F = w.ravel()[F]; F = F[(F[:, 0] != F[:, 1]) & (F[:, 1] != F[:, 2]) & (F[:, 0] != F[:, 2])]; order, first = np.unique(F.ravel(), return_index=True); order = order[np.argsort(first)]; back = np.zeros(len(u), int); back[order] = np.arange(len(order)); u = u[order]; F = back[F]
        assert len(u) < 65536; groups.append([m, name, mir, len(u), F.size]); VV.append(u[:, :3]); NN.append(u[:, 3:6]); II.append(F.ravel())
        if m in PIC: UU.append(u[:, 6:])
    def delta(l, bits):         # (steps from the corner before: small figures pack well; low bytes, then high ones)
        q = np.concatenate([np.diff(a, axis=0, prepend=np.zeros((1, *a.shape[1:]), a.dtype)) for a in l]); q = (q if q.ndim > 1 else q[:, None]).T & (2 ** bits - 1)
        return b''.join((c & 255).astype(np.uint8).tobytes() + ((c >> 8).astype(np.uint8).tobytes() if bits == 16 else b'') for c in q)
    head = json.dumps({'box': [round(float(q), 5) for q in (*lo, *hi)], 'groups': groups}, separators=(',', ':')).encode(); raw = struct.pack('<I', len(head)) + head + delta(VV, 16) + delta(NN, 8) + delta(UU, 16) + delta(II, 16); z = gzip.compress(raw, 9, mtime=0); open(out, 'wb').write(z)
    of = lambda g: g[4] // 3 * (4 if g[0] in ('wheel', 'caliper') else 1 + g[2]); per = {}
    for g in groups: per[g[0]] = per.get(g[0], 0) + of(g)
    print(f'{len(raw) / 1024:.0f} KB, {len(z) / 1024:.0f} packed; box {np.round(np.r_[lo, hi], 3).tolist()}; {sum(map(of, groups))} triangles {per}')
if __name__ == '__main__': main(*sys.argv[1:3])
