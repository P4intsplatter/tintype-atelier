"""layout.py TOWN.json OUTDIR: draw a town's layout from its scene type, and write the plan the art check uses (people boxes, focal point, lead lines).
Writes OUTDIR/layout.png and OUTDIR/plan.json. No image model."""
import json, os, sys, time
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
import engrave as G
T = json.load(open(sys.argv[1], encoding='utf-8-sig')); out = sys.argv[2]; os.makedirs(out, exist_ok=True); t0 = time.time()
CAMERA = {}; src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'scenes.py'), encoding='utf-8').read(); exec(next(l for l in src.splitlines() if l.startswith('CAMERA')))
G.HY, G.CAM, G.CX = map(float, CAMERA[T['scene']]); G.SEED = T.get('seed', 7)                    # the camera must be set before the kit loads
import numpy as np
from PIL import Image, ImageOps
import kit as K, scenes
leads = scenes.BUILD[T['scene']](T.get('options', {})); scenes.extras(T.get('extras', [])); slots = scenes.SLOTS[T['scene']]; boxes, main = {}, []
if any(w in json.dumps(T).lower() for w in ('locomotive', 'steam train', 'steam engine', '"engine', '"train')): sys.exit(f"{T['id']}: no railroad engines in any town picture (house rule); use standing freight cars")
people = sum(len(K.POSES[f['pose']][0]) for f in T['foreground'])
if people > 3: sys.exit(f"{T['id']}: {people} people in front; the rule is 3 at most")
for f in T['foreground']:
    X, Z = f.get('at') or slots[f['slot']]; k = f.get('face', -1 if f['slot'] == 'side' else 1); b, draw = K.POSES[f['pose']]; draw(X, Z, k)
    for i, (x0, x1, top) in enumerate(b):
        if k < 0: x0, x1 = -x1, -x0
        (a, c), (d, e) = K.proj([X + x0, K.gy(X, Z) + top, Z]), K.proj([X + x1, K.gy(X, Z) - .02, Z]); q = [int(a), int(c), int(d - a), int(e - c)]; boxes[f['pose'].replace('_', ' ') + (f' {i + 1}' if len(b) > 1 else '') + ('' if f['slot'] != 'side' else ' (side)')] = q
        if f['slot'].startswith('main'): main.append(q)
for n, X, Z in T.get('background', []): K.add(Z, lambda n=n, X=X, Z=Z: K.FAR[n](X, Z))
K.paint(); im = K.E.image()
u = [min(q[0] for q in main), min(q[1] for q in main), max(q[0] + q[2] for q in main), max(q[1] + q[3] for q in main)]
def clip(q):                                                                                     # only the part inside the picture can be measured
    x0, y0, x1, y1 = map(float, q)
    if abs(x1 - x0) < 1: return [int(v) for v in q]
    a, b = (min(max(x, 6), K.W - 7) for x in (x0, x1)); return [int(a), int(y0 + (y1 - y0) * (a - x0) / (x1 - x0)), int(b), int(y0 + (y1 - y0) * (b - x0) / (x1 - x0))]
plan = dict(swell=.5, focus=(lambda q: [q[0] + q[2] // 2, q[1] + q[3] // 2])(main[0]) if T.get('focus') == 'main' else [(u[0] + u[2]) // 2, (u[1] + u[3]) // 2], group=u, figures=boxes, vanish=[int(G.CX), int(G.HY)], leads={n: clip((*K.proj(a), *K.proj(b))) for n, a, b in leads})
if T.get('mirror'):                                                                              # flip the finished layout, so towns of one type do not all face the same way
    W = K.W; im = ImageOps.mirror(im); fx = lambda q: [W - q[0] - q[2], q[1], q[2], q[3]]; plan.update(focus=[W - plan['focus'][0], plan['focus'][1]], group=[W - u[2], u[1], W - u[0], u[3]], figures={n: fx(q) for n, q in boxes.items()}, vanish=[W - plan['vanish'][0], plan['vanish'][1]], leads={n: [W - q[0], q[1], W - q[2], q[3]] for n, q in plan['leads'].items()})
im.save(os.path.join(out, 'layout.png')); json.dump(plan, open(os.path.join(out, 'plan.json'), 'w'), indent=1); print(f"{T['id']}: layout {time.time() - t0:.0f} s")
