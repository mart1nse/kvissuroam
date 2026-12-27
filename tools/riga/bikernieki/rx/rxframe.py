"""The rallycross track's own frame (tools/riga/bikernieki/README.md, "The rallycross track"): as frame.py for the circuit, m metres from the line
the way the rallycross is driven, q metres to the right of its middle."""
import json
import os
import subprocess
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.dirname(HERE))
import frame as F  # noqa: E402

RX = F.Track(f'{F.ROOT}/src/world/riga/bikrx-shape.json')
SQUARES = ['13_-2', '13_-1']
BASE = '9c1cc354'                                # the commit whose squares and ground pictures had the circuit's and the speedway's ground and nothing of this track


def base(path):
    """A file as it was before anything of this track was in it, so each tool here gives the same however often it runs."""
    return subprocess.run(['git', '-C', F.ROOT, 'show', f'{BASE}:{path}'], capture_output=True, check=True).stdout


def speedway():
    """The piece of these squares that is the speedway's (tools/riga/speedway/oval.py): nothing here touches it."""
    import shapely
    sys.path.append(f'{F.ROOT}/tools/riga/speedway')
    from oval import OUTLINE
    return shapely.Polygon(OUTLINE)


def outline(past):
    """The course and `past` metres round it, less the speedway's own ground."""
    import shapely
    ring = sorted((shapely.Polygon(r).buffer(0) for r in (RX.L, RX.R)), key=lambda p: p.area)
    return ring[1].difference(ring[0]).buffer(past).difference(speedway())


def plan():
    f = f'{F.ROOT}/src/world/riga/bikrx-plan.json'
    return json.load(open(f)) if os.path.exists(f) else {}


def smooth(t):
    t = np.clip(t, 0, 1)
    return t * t * (3 - 2 * t)
