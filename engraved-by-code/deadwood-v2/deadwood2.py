"""Deadwood, 1876, second layout, from briefs/deadwood.md and RULES.md: one vanishing point on the right third, 3 figures in front, no lettering.
Reuses land, trees, houses and people from deadwood_base.py.   deadwood2.py OUT.png"""
import sys, time, os
import engrave as G
G.HY, G.CAM, G.CX = 235.0, 3.4, 930.0
import numpy as np
from scipy import ndimage as ndi
from engrave import *
OUT = sys.argv[1]; T0 = time.time(); E = Plate(seed=7); R = np.random.default_rng(11); FONT = 'C:/Windows/Fonts/'
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deadwood_base.py'), encoding='utf-8-sig').read()
cut = lambda a, b: src[src.index(a):src.index(b)]
def sub(t, *pairs):
    for a, b in pairs:
        assert a in t, a
        t = t.replace(a, b)
    return t


# ------------------------------------------------------------------ land: straight creek and street, steep slope on the left
exec(cut('_t = ndi', 'creek = curve('))
creek = lambda Z: -1.80 + .30 * np.sin(np.asarray(Z, float) / 5.5) * np.clip((np.asarray(Z, float) - 13) / 20, 0, 1)
street = lambda Z: 0 * np.asarray(Z, float) + 2.4
XL = curve([11, 20, 32, 45, 80, 160, 300], [-10.2, -10.8, -13.2, -15, -17, -20, -30])
XR = curve([11, 40, 80, 160, 300], [15.5, 15.5, 16, 17, 22])
exec(sub(cut('def height(', '# ------------------------------------------------------------------ trees'),
         ('h = h + .55 *', 'h = h + .12 *'), ('E.land(height)', 'E.land(height, near=11)'), ('.098 * Z + 1.8', '.118 * Z + 2.4'),
         ('z = R.uniform(14.9, 18.5); x = R.uniform(-9, -2.2)', 'z = R.uniform(12.5, 16.5); x = R.uniform(-8, -4.6)')))
exec(sub(cut('def pine(', '# ------------------------------------------------------------------ stumps'),
         ('pine(X, Z, hh, int(R.integers(1e9)), R.uniform(0, .22)); m += 1', '(snag(X, Z, hh * .8, int(R.integers(1e9))) if R.random() < .38 else pine(X, Z, hh, int(R.integers(1e9)), R.uniform(0, .22))); m += 1'),
         ('(90 if side < 0 else 60)', '(58 if side < 0 else 40)')))
exec(cut('def stump(', 'stump(-10.2, 16.8'))
for a in [(-10.4, 16.4, .40, .60, 1), (-13.6, 24.0, .36, .6, 3), (-22, 40, .4, .8, 7)]: stump(*a)
for i in range(60):
    Z = float(np.exp(R.uniform(np.log(12.5), np.log(44)))); sd = R.choice([-1, 1]); stone(creek(Z) + sd * (1.45 + abs(R.normal(0, .35))), Z, R.uniform(.07, .24), 100 + i)
for i, (X, Z) in enumerate([(-1.5, 15.4), (-2.5, 22.5)]): stone(X, Z, .24, 300 + i)
exec(cut('def tuft(', 'for i in range(70)'))
for i in range(26): Z = float(np.exp(R.uniform(np.log(13), np.log(40)))); tuft(XL(Z) - R.uniform(-.8, 5), Z, R.uniform(.16, .42), 700 + i)

# ground shade in the front corners, so the empty dirt is not all bare paper
b = (0, 440, W, H); X, Y = E.grid(b); Zg = F * CAM / (Y - HY); Xg = (X - CX) / F * Zg; dry = (np.abs(Xg - creek(Zg)) > 1.75)
wt = (.30 * sstep(478, 560, Y) + .10 * E.n_long[E.sl(b)]) * np.maximum(sstep(560, 180, X), sstep(960, 1180, X)) + .20 * sstep(470, 505, Y) * sstep(.2, 1.2, E.n_long[E.sl(b)])
E.put(b, dry, E.rule(b, Y + 1.2 * np.sin(X / 90), np.clip(wt, 0, .5), 4.2, .4, .3), clear=False)

# ------------------------------------------------------------------ buildings
exec(cut('def shadow(', 'ROCK, PLAY, BOD'))
W_ = lambda *xs, y=.95, t=2.4, w=1.1: [(x, y, x + w, t) for x in xs]; D_ = lambda x, w=1.1, t=2.4: (x, .15, x + w, t, 'door')
# east side of Main Street, near to far: every one built differently; all face the street square on
house(6.3, 23.6, 90, 8.4, 9, 3.3, 1.7, W_(1.0, 6.2) + [D_(3.6, 1.2)], [(1.6, 1.0, 2.6, 2.3)], [], ff=5.5, cornice=True, awning=3.05, roof='shingle', chimney=(.22, .9, 'pipe'), smoke=1.4, tone=(.12, .40))
house(7.2, 33.0, 90, 5.6, 7, 2.6, 1.8, [(.8, .9, 1.6, 1.8), D_(2.7, 1.0, 2.1)], [(2.6, 1.0, 3.4, 1.8)], style='log', pitch=.30, chimney=(.75, -.4, 'stack'), smoke=-1.2, tone=(.14, .42))
house(6.3, 42.2, 90, 8.6, 9, 6.2, 1.5, W_(.9, 6.4, w=1.2) + [D_(3.7, 1.2)] + W_(1.0, 3.8, 6.5, y=3.9, t=5.3, w=1.0), W_(2, 5.5, y=3.9, t=5.2, w=.9), [], ff=8.0, cornice=True, awning=3.1, roof='shingle', tone=(.18, .44))
house(6.5, 52.6, 90, 6.0, 8, 3.2, 2.2, [D_(2.5, 1.0, 2.2)] + W_(.8, 4.3, t=2.1, w=.9), [], tone=(.08, .46), chimney=(.5, .4, 'stack'), smoke=1.4)
house(6.3, 61.6, 90, 7.6, 9, 3.6, 1.6, [D_(3, 1.2)] + W_(1, 5.2, w=1.3), [], ff=6.0, awning=2.9, tone=(.30, .5))
tent(6.6, 70, 90, 5, 6.5, 4.0, 1.6)
house(6.3, 80, 90, 9, 9, 6.4, 1.6, [D_(4)] + W_(1, 7) + W_(1, 4, 7, y=4, t=5.4), [], ff=8.4, cornice=True, tone=(.16, .5))
house(6.3, 93, 90, 7, 8, 3.6, 2.2, [D_(3)], [], tone=(.34, .5), chimney=(.5, .4, 'pipe'), smoke=1.6)
house(6.3, 106, 90, 9, 8, 5, 2, [], [], ff=7, tone=(.14, .5))
# across the creek, under the slope
tent(-7.4, 38, -58, 3.6, 4.6, 2.6)
house(-9.2, 49, -90, 5.4, 5, 2.4, 1.7, [(.7, .9, 1.5, 1.7), D_(2.3, 1.0, 2.0)], [], style='log', pitch=.30, chimney=(.8, 1.1, 'stack'), smoke=1.3, tone=(.40, .24))
house(-7.9, 60, -90, 6.4, 6, 3.2, 1.5, [D_(2.6, 1.1, 2.3)] + W_(.8, 4.4), [], ff=5.2, tone=(.46, .24))
tent(-8.6, 71, -80, 5, 6, 3.8, 1.4)
house(-8.4, 84, -90, 8, 7, 4.4, 1.6, [D_(3)] + W_(1, 5.6), [], ff=6.4, tone=(.48, .3))
house(-8.6, 102, -90, 8, 7, 3.6, 2.2, [], [], tone=(.4, .3), chimney=(.5, .4, 'pipe'), smoke=1.7)
# one cabin up the slope behind Main Street
house(24, 74, 40, 5, 5, 2.5, 1.5, [(1, .9, 1.8, 1.8), D_(2.6, .9, 2.0)], [], style='log', pitch=.36, tone=(.14, .5))


# ------------------------------------------------------------------ the sluice: a level plank trough on trestles, running to the vanishing point
def sluice():
    x0, x1, z0, z1, h = -5.45, -4.65, 16.6, 21.6, .52; L = z1 - z0; ZZ = z0; Zv, Xv = np.array([0, 0, 1.]), np.array([1., 0, 0]); g = lambda x, z: gy(x, z)
    shadow([(x1, g(x1, z0), z0), (x1 + .7, g(x1, z0), z0 + .1), (x1 + .7, g(x1, z1), z1), (x1, g(x1, z1), z1)], ZZ, .5)
    for z in np.linspace(z1 - .4, z0 + .45, 3):
        for x in (x0, x1):
            for s in (-.0, .30 if x == x1 else -.30): E.line(proj([[x, h + .02, z], [x + s, g(x, z) - .03, z]]), max(2.0, .075 * F / z), ZZ, wob=.1, taper=(0, .01))
        E.line(proj([[x0 - .05, h * .5, z], [x1 + .05, h * .5, z]]), max(1.6, .05 * F / z), ZZ, wob=.05, taper=(0, .01))
    E.face(np.array([x0, h, z0]), Zv, UP, [(0, 0), (L, 0), (L, .34), (0, .34)], .62, .17, 'u', ZZ, 'board', 1.0)          # inside of the far board
    E.face(np.array([x0, h + .06, z0]), Zv, Xv, [(0, 0), (L, 0), (L, x1 - x0), (0, x1 - x0)], .22, .11, 'u', ZZ, 'board', .8)      # water in the trough
    for z in np.arange(z0 + .5, z1, .62): E.line(proj([[x0, h + .08, z], [x1, h + .08, z]]), max(1., .03 * F / z), ZZ, wob=.05, taper=(0, .01))
    E.face(np.array([x1, h, z0]), Zv, UP, [(0, 0), (L, 0), (L, .20), (0, .20)], .30, .10, 'u', ZZ, 'board', 1.5)          # near board
    for z in np.arange(z0 + .15, z1, 1.3): E.line(proj([[x1 + .02, h - .05, z], [x1 + .02, h + .22, z]]), max(1.4, .06 * F / z), ZZ, wob=.05, taper=(0, .01))
    e = proj([(x0 + x1) / 2, h + .05, z0]); f = proj([(x0 + x1) / 2, g(x0, z0 - .5) + .02, z0 - .5])                       # tail water
    for o in np.linspace(-13, 13, 7): E.line([e + (o, 0), (e + f) / 2 + (o * 1.05, -4), f + (o * 1.25, 0)], 1.1, ZZ, wob=.3)
add(16.6, sluice)

# ------------------------------------------------------------------ people
exec(cut('def cap(', 'add(16.0, lambda: panner').replace('X, Z = -5.75, 16.6', 'X, Z = -8.0, 17.2').replace('proj(P(-8.35, 16.3)), F / 16.3', 'proj(P(-7.6, 20.5)), F / 20.5').replace('1.1, 16.3', '1.1, 20.5').replace('1.0, 16.3', '1.0, 20.5'))
add(17.5, lambda: shoveller(-6.45, 17.5)); add(17.6, heap); add(16.5, lambda: panner(-3.55, 17.9)); add(18.0, lambda: walker(1.35, 18.0, -1, pick=True, skin=.12))
add(39, lambda: packer(.25, 39)); add(58, lambda: walker(3.6, 58, 1, coat=True)); add(74, lambda: walker(1.4, 74, -1))

for z, f in sorted(things, key=lambda t: -t[0]): f()
im = E.image(); im.save(OUT); a = np.asarray(im.resize((800, 300), Image.LANCZOS).resize((400, 150), Image.BOX), float); print('dark %.0f%%  %.1fs' % (100 * (a < 110).mean(), time.time() - T0))
