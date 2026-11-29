#!/usr/bin/env python3
"""Put map squares' street furniture, signs, wall colours, lids, measured lines and facades into their sv files.

split_sv.py moves a square's roads and areas out of the whole-map files once; what is found later for those
squares (the Mapillary pass over the Tallinn suburbs ring, 29 Nov 2026) is baked into a separate data folder
(the tools write whole-map files there: props.json, signs.json, walls.json, lines.json, marks.json,
facades.json) and then added here to the squares' own files, which keep their roads and areas.

  python3 tools/bake/add_sv.py EXTRA_DIR DATA_DIR SQUARES

EXTRA_DIR  the folder the tools wrote into (only the squares in SQUARES are taken from it)
DATA_DIR   the city's data (public/data/tln): sv/ files are added to or made, meta.json lists them
SQUARES    a file with one "sx_sz" per line, or a JSON list of [sx, sz]

A square's keys from EXTRA_DIR replace the same keys in its sv file (running again gives the same files). The
streets OpenStreetMap has as setts or pavers (marks.json `stone`) are drawn as stone; the
streets lines.py looked at (lines.json `seen`) decide, as in split_sv.py and centre.js, whether the made-up lines
stay: on the roads in the sv files here, and for the roads still in vectors.json through DATA_DIR's lines.json.
"""
import json
import os
import sys

CLEAR = 0.45       # as in centre.js


def load(d, f):
    p = os.path.join(d, f)
    return json.load(open(p)) if os.path.exists(p) else None


def dump(p, v):
    with open(p, 'w') as fh:
        json.dump(v, fh, separators=(',', ':'), ensure_ascii=False)


def key_of(r):
    a, b = r['pts'][0], r['pts'][-1]
    return '%.1f,%.1f,%.1f,%.1f' % (a[0], a[1], b[0], b[1])


def nomark(r, seen):
    k = seen.get(key_of(r))
    return bool(k and k['clear'] >= CLEAR and (k['lines'] > 0 or (k['lines'] == 0 and k['clear'] >= 0.7 and r['w'] < 9)))


def main():
    extra, data, which = sys.argv[1:4]
    txt = open(which).read().strip()
    if txt.startswith('['):
        chosen = {f'{a}_{b}' for a, b in json.loads(txt)}
    else:
        chosen = {l.strip() for l in txt.splitlines() if l.strip()}
    meta = load(data, 'meta.json')
    chosen &= {f'{a[0]}_{a[1]}' for a in meta['sector']['list']}

    props = load(extra, 'props.json') or {'sectors': {}}
    signs = load(extra, 'signs.json') or {'sectors': {}}
    walls = load(extra, 'walls.json') or {'sectors': {}}
    lines = load(extra, 'lines.json') or {}
    marks = load(extra, 'marks.json') or {}
    facades = load(extra, 'facades.json') or {}
    seen = lines.get('seen', {})
    stone = set(marks.get('stone', []))
    base_props = load(data, 'props.json')
    if base_props and props.get('faces') and props['faces'] != base_props.get('faces'):
        sys.exit('props.json faces differ between the folders')

    svdir = os.path.join(data, 'sv')
    os.makedirs(svdir, exist_ok=True)
    made, counts, total = 0, {}, 0
    for k in sorted(chosen):
        p = os.path.join(svdir, f'{k}.json')
        sq = load(svdir, f'{k}.json') or {'roads': [], 'areas': []}
        if not os.path.exists(p):
            made += 1
        add = {}
        if props['sectors'].get(k):
            add['props'] = props['sectors'][k]
        if signs['sectors'].get(k):
            a, st, texts, idx = list(signs['sectors'][k]), signs['stride'], [], {}
            for i in range(0, len(a), st):
                t = a[i + 7]
                if t not in idx:
                    idx[t] = len(texts)
                    texts.append(signs['texts'][t])
                a[i + 7] = idx[t]
            add['signs'] = {'list': a, 'texts': texts}
        if walls['sectors'].get(k):
            add['colours'] = walls['sectors'][k]
        if marks.get('holes', {}).get(k):
            add['holes'] = marks['holes'][k]
        if facades.get(k):
            add['facades'] = facades[k]
        bars = []
        for src in (lines.get('sectors', {}), marks.get('bars', {})):
            a = src.get(k) or []
            for i in range(0, len(a) - 4, 5):
                bars += [a[i], a[i + 1], a[i + 2], a[i + 3], 0, a[i + 4]]
        if bars:
            add['marks'] = bars
        for kk in ('props', 'signs', 'colours', 'holes', 'facades', 'marks'):
            sq.pop(kk, None)
        sq.update(add)
        for kk in add:
            counts[kk] = counts.get(kk, 0) + 1
        for r in sq['roads']:
            if not r.get('pts'):
                continue
            if stone and not r.get('s') and key_of(r) in stone:
                r['s'] = 1                                 # (OpenStreetMap has it as setts or pavers: no lines)
                r['nomark'] = True
            if not r.get('nomark') and nomark(r, seen):
                r['nomark'] = True
        if not any(sq.values()):
            continue
        dump(p, sq)
        total += os.path.getsize(p)
        meta['sector']['sv'] = sorted(set(meta['sector'].get('sv', [])) | {k})
    # the streets still in vectors.json (they reach squares outside the chosen ones): centre.js reads `seen`
    if seen:
        vec = load(data, 'vectors.json')
        whole = load(data, 'lines.json') or {'sectors': {}}
        keys = {key_of(r) for r in vec['roads'] if r.get('pts')}
        add = {kk: v for kk, v in seen.items() if kk in keys and kk not in whole.setdefault('seen', {})}
        whole['seen'].update(add)
        dump(os.path.join(data, 'lines.json'), whole)
        print(len(add), 'streets of vectors.json looked at')
    dump(os.path.join(data, 'meta.json'), meta)
    print(f'{len(chosen)} squares ({made} new sv files): {counts}; their sv files now {total / 1e6:.1f} MB')


if __name__ == '__main__':
    main()
