"""Writes src/world/tln/tartumntsidedata.js from side.json (the roadside of Tartu mnt out of town, 1 Dec 2026).

side.json was measured by hand on the strips of strip.py (0.2 m a pixel) and the Land Board's oblique air photos:
  rail:  the median's guard rail, a point every 8 m (the middle of the grass between the carriageways)
  twins: the twin-arm lamps on the median, [x, z, bearing]
  clear: the map's own single lamps that stood where the twins are, [x, z]
  signs: the LED speed signs, [x, z, face bearing, triangle lit]; a pair over each carriageway's two sides
  walls: the noise walls at Mõigu, {k: 0 grey with the green band, 1 clear sheet, p: [[x, z], ...]}
Run: python3 side.py side.json ../../../src/world/tln/tartumntsidedata.js
"""
import json, sys

d = json.load(open(sys.argv[1]))
r = lambda v: round(v, 2)
out = ['// Made by tools/tln/tartumnt/side.py from side.json: Tartu mnt out of town, the median and the roadside.']
out.append('export const RAIL = ' + json.dumps([[r(x), r(z)] for x, z in d['rail']], separators=(',', ':')) + ';')
out.append('export const TWINS = ' + json.dumps([[r(x), r(z), round(b)] for x, z, b in d['twins']], separators=(',', ':')) + ';')
out.append('export const CLEAR = ' + json.dumps([[r(x), r(z)] for x, z in d['clear']], separators=(',', ':')) + ';')
out.append('export const SIGNS = ' + json.dumps([[r(x), r(z), round(b), int(t)] for x, z, b, t in d['signs']], separators=(',', ':')) + ';')
out.append('export const WALLS = ' + json.dumps([{'k': w['k'], 'p': [[r(x), r(z)] for x, z in w['p']]} for w in d['walls']], separators=(',', ':')) + ';')
open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
