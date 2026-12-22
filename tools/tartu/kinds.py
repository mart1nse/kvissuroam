"""What was read off the whole town's sheets of house fronts (tools/tartu/fronts.py ... all), made into the lines houses.py
takes (22 Dec 2026).

    python3 tools/tartu/kinds.py <workdir of fronts.py>

tools/tartu/kinds.txt has the codes, a line for ten houses: the first one's number on the sheets, then a word a house:
  its kind    t timber  c cottage  s stonetimber  k classic  p plaster  b block  i silicate  r redbrick  e element
              m modern  w modernwood  h hall  o office  x shed  (looks.txt says what each is)
  its colour  a capital of COLOUR below, as the eye reads the paint in daylight: most of the photographs are a car's camera
              under a dull sky, so a colour taken off the picture comes out grey or brown
  storeys     a figure, only where the height would say another
or - where nothing can be read (a tree, a fence, the wrong house). Without a colour houses.py gives the house the one seen.py
has for it, or one of its kind near by. Two houses of one colour differ a little. Writes tools/tartu/looks-city.txt."""
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
KIND = dict(t='timber', c='cottage', s='stonetimber', k='classic', p='plaster', b='block', i='silicate', r='redbrick', e='element', m='modern', w='modernwood', h='hall', o='office', x='shed')
COLOUR = dict(Y='dcc071', O='c8925a', G='99a78c', L='c8d1b2', E='aca57f', D='5b6c5d', R='94504a', B='8c6d53', W='e6e3dc',
              C='e5d9b8', P='d8ab9d', S='a6a8a7', K='666a6d', U='92a6ba', T='cbb798', N='cb8a5e')
work = sys.argv[1]
idx = json.load(open(os.path.join(work, 'town.json')))
out, n, no = {}, 0, []
for ln in open(os.path.join(HERE, 'kinds.txt')):
    first, *words = ln.split()
    for i, w in enumerate(words):
        if w == '-':
            continue
        m = re.fullmatch(r'([tcskpbiremwhox])([A-Z]?)(\d?)', w)
        if not m or (m[2] and m[2] not in COLOUR):
            no.append(f'{int(first) + i}: {w}')
            continue
        h = idx[int(first) + i]
        c = '-'
        if m[2]:
            q = (h['base'] * 7919 + h['a']) % 1021 / 1020 - 0.5                    # (-0.5 to 0.5, the house's own)
            full = m[2] in 'RND' and m[1] in 'pbemoh'                               # (a big plastered or panelled wall in a boarded house's deep red shouts under the evening sun)
            c = ''.join('%02x' % max(0, min(255, round((int(COLOUR[m[2]][k:k + 2], 16) * (0.6 if full else 1) + (0.4 * 190 if full else 0)) * (1 + 0.10 * q) + 6 * q * (k - 2)))) for k in (0, 2, 4))
        out.setdefault(h['sq'], []).append(f"{h['x']:.0f} {h['z']:.0f} {KIND[m[1]]} {m[3] or '-'} {c}")
        n += 1
if no:
    sys.exit('what are ' + ', '.join(no))
with open(os.path.join(HERE, 'looks-city.txt'), 'w') as f:
    f.write('# The rest of Tartu: kinds and colours read by eye off street photographs (tools/tartu/kinds.py writes this from kinds.txt).\n')
    for k in sorted(out, key=lambda k: [int(q) for q in k.split('_')]):
        f.write(f'[{k}]\n' + '\n'.join(out[k]) + '\n')
print(n, 'houses read, in', len(out), 'squares')
