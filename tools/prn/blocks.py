#!/usr/bin/env python3
"""The map's own building blocks round a point in Pärnu, for hand work: python3 tools/prn/blocks.py X Z [R=60] [--walls]
Prints each block's square key, base id (what setHouseColours / addHouseColours hides or paints), box, ground, eaves
and top; --walls adds its wall lines (x1 z1 x2 z2, height over the base)."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'realism'))
os.environ.setdefault('CITY', 'parnu')
import world  # noqa

x, z = float(sys.argv[1]), float(sys.argv[2])
r = float(sys.argv[3]) if len(sys.argv) > 3 and not sys.argv[3].startswith('-') else 60.0
S, G0 = world.S, world.G0
seen = set()
for sx in range(int((x - r - G0) // S), int((x + r - G0) // S) + 1):
    for sz in range(int((z - r - G0) // S), int((z + r - G0) // S) + 1):
        try: B, H = world.buildings(sx, sz)
        except FileNotFoundError: continue
        for b in B:
            if b['x1'] < x - r or b['x0'] > x + r or b['z1'] < z - r or b['z0'] > z + r: continue
            print(f"{sx}_{sz} base {b['bq']:6d}  x {b['x0']:.1f}..{b['x1']:.1f}  z {b['z0']:.1f}..{b['z1']:.1f}  ground {b['base']:.1f} eaves +{b['eaves']:.1f} top +{b['h']:.1f}  walls {len(b['walls'])}")
            if '--walls' in sys.argv:
                for w in sorted(b['walls'].tolist(), key=lambda w: -((w[0] - w[2]) ** 2 + (w[1] - w[3]) ** 2))[:14]:
                    print('      %.1f %.1f  %.1f %.1f  n %.2f %.2f  h %.1f  len %.1f' % (*w, ((w[0] - w[2]) ** 2 + (w[1] - w[3]) ** 2) ** 0.5))
