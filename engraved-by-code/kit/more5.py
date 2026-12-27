"""more5.py: pieces added for the fifth batch of towns (Albuquerque, Fort Worth, Kettle Falls, San Francisco, Silver City in Idaho). Same units and rules as kit.py."""
import numpy as np
from scipy import ndimage as ndi
import kit as K
from kit import *
import more as MORE
import more2 as M2
import more3 as M3
import more4 as M4
from more import ZZ, XX, rect, one, px_shape, _S
from more3 import poly_px, U0

A3 = lambda *p: np.array(p, float)
fm = lambda X, Z, up=0., zz=None: (lambda o, s: (o, s, lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=zz or Z), **q})))(proj(P(X, Z, up)), F / Z)
hand = lambda f, *pts: [f([('e', p, .046, .042)], .14, .4, 30, soft=.3) for p in pts]


# ------------------------------------------------------------------ Albuquerque
def san_felipe(X, Z, w=13.):
    """San Felipe de Neri: a plain adobe nave between two square towers, each with a small wooden belfry and a steep pointed cap"""
    y0 = gy(X, Z) - .3
    def go():
        T = Z; O = lambda x, y=0., z=0.: A3(X - w / 2 + x, y0 + y, Z + z); o, s = proj(O(0)), F / Z
        if X - w / 2 > 0: K.plaster(O(0, 0, 3.5), ZZ, UP, [(0, 0), (26, 0), (26, 7.6), (0, 7.9)], .13, T, [(5, 3.6, 6.2, 5.6), (12, 3.6, 13.2, 5.6), (19, 3.6, 20.2, 5.6)])
        K.plaster(O(3.4), XX, UP, [(0, 0), (w - 6.8, 0), (w - 6.8, 8.6), ((w - 6.8) / 2, 10.3), (0, 8.6)], .0, T * .999, [((w - 6.8) / 2 - 1.1, .2, (w - 6.8) / 2 + 1.1, 3.8, 'door'), ((w - 6.8) / 2 - .6, 5.2, (w - 6.8) / 2 + .6, 7.2)])
        for x in (0., w - 3.4):
            if X - w / 2 + x > 0: K.plaster(O(x, 0, -.5), ZZ, UP, rect(4., 9.4), .16, T * .998)
            K.plaster(O(x, 0, -.5), XX, UP, rect(3.4, 9.4), .0, T * .997, [(1.2, 5.6, 2.2, 7.3)]); E.face(O(x - .15, 9.3, -.65), XX, UP, rect(3.7, .3), .3, .3, 'u', T * .996, 'board', 1.1)
            a, b, h = x + .45, x + 2.95, 2.9; E.face(O(a, 9.6, -.1), ZZ, UP, rect(2.5, h), .36, .24, 'u', T * .996, 'board', 1.1); E.face(O(a, 9.6, -.1), XX, UP, rect(b - a, h), .06, .24, 'u', T * .995, 'board', 1.2)
            m = (a + b) / 2; f = lambda q, t, c=.2, an=88: E.form(o, s, [('p', q)], t, c, an, 2.8, 1.1, T * .994, .1, .3); f([(m - .5, 9.9), (m - .5, 11.3), (m, 12.1), (m + .5, 11.3), (m + .5, 9.9)], .85, .1)
            f([(a - .2, 9.5 + h), (m, 9.5 + h + 4.0), (b + .2, 9.5 + h)], .22, .5, 80); f([(a - .2, 9.5 + h), (m, 9.5 + h + 4.0), (m - .35, 9.5 + h)], .05, .1, 80); L_(o, s, [(m, 9.4 + h + 4), (m, 9.4 + h + 5.1)], 1.6, T * .99); L_(o, s, [(m - .32, 9.4 + h + 4.75), (m + .32, 9.4 + h + 4.75)], 1.5, T * .99)
    add(Z, go)


def escarpment(pts, Z=640, seed=12):
    """a long steep mountain wall: ragged crest, bare buttresses and gullies running down, a band of low foothills. pts in picture pixels, height above the horizon"""
    def go():
        HY_ = K.G.HY; r = np.random.default_rng(seed); x, y = np.array(pts, float).T; u = np.linspace(x[0], x[-1], 420); n = sum(np.interp(u, np.linspace(x[0], x[-1], m), r.normal(0, a, m)) for m, a in ((26, 6.), (70, 4.5), (190, 2.2))); h = np.maximum(np.interp(u, x, y) + n, 8); px_shape(np.concatenate([np.stack([u, HY_ - h], 1), [(x[-1], HY_ + 4), (x[0], HY_ + 4)]]), .07, Z, .25, 78, 1.3, 20)
        i = 3
        while i < 414:                                                             # each buttress: a lit edge, then shade strokes on the side away from the light
            H_ = h[i]; l = r.uniform(.45, .85); lean = r.uniform(-.16, .10); w = r.uniform(5, 17); v = np.linspace(0, 1, 7); wob = np.cumsum(r.normal(0, 1.6, 7)); q = np.stack([u[i] + lean * H_ * v + wob, HY_ - H_ + 2 + H_ * l * v], 1); E.line(q, r.uniform(1.1, 2.0), Z * .99, wob=.6, taper=(.05, .6))
            for j in range(1, int(w / 2.6)): d = j * 2.6; k = min(i + int(d / (u[1] - u[0])), 419); E.line(np.stack([q[:, 0] + d * (1 + .3 * v), np.maximum(q[:, 1] + d * .5, HY_ - h[k] + 2)], 1)[: int(r.integers(3, 7))], r.uniform(.8, 1.3), Z * .99, wob=.4, taper=(.1, .7))
            i += int(r.integers(7, 19))
        for y0, a in ((.33, 10), (.16, 6)):                                         # foothills
            v = np.maximum(HY_ - h * y0 * 1.0 - ndi.gaussian_filter1d(r.normal(0, 1, 420), 7) * a * 3.2, HY_ - h * .5); q = np.stack([u, v], 1); [E.line(q[j:j + int(r.integers(14, 44))], r.uniform(1.0, 1.7), Z * .985, wob=.3, taper=(.1, .3)) for j in range(0, 400, 34)]
        for _ in range(420): j = int(r.integers(0, 419)); yy = HY_ - h[j] * r.uniform(.0, .26); E.line([(u[j], yy), (u[j] + r.uniform(3, 8), yy + r.uniform(-1, 1))], r.uniform(.8, 1.5), Z * .98, wob=.2, taper=(.2, .5))
    add(Z, go)


def flat_house(x0, x1, Z, h=3.4, d=8., holes=(), tone=.08):
    """a flat-roofed adobe house seen from the front, one side running away"""
    def go():
        r = np.random.default_rng(int(Z * 3 + abs(x0))); w = x1 - x0; T = Z + 1; top = [(w - w * u, h + r.normal(0, .05)) for u in np.linspace(0, 1, 9)]; shadow([(x1, 0, Z), (x1 + 1.8, 0, Z + .4), (x1 + 1.8, 0, Z + d), (x1, 0, Z + d)], T * .99, .5); hs = [(d * .42, 1.1, d * .42 + .8, 2.1)]
        if x1 < 0: K.plaster(A3(x1, -.2, Z), ZZ, UP, [(0, 0), (d, 0), (d, h), (0, h)], .40, T, hs)
        if x0 > 0: K.plaster(A3(x0, -.2, Z), ZZ, UP, [(0, 0), (d, 0), (d, h), (0, h)], .16, T, hs)
        K.plaster(A3(x0, -.2, Z), XX, UP, [(0, 0), (w, 0)] + top, tone, T * .999, holes or [(w * .18, 1.1, w * .18 + .8, 2.1), (w * .44, .2, w * .44 + 1.1, 2.3, 'door'), (w * .74, 1.1, w * .74 + .8, 2.1)])
        for u in np.arange(.7, w, 1.2): E.form(proj(A3(x0 + u, h - .45, Z)), F / Z, [('e', (0, 0), .10, .095)], .4, .4, 40, 2.4, 1.0, T * .99, .1)
    add(Z + 1, go)


def corn(X0, X1, Z0, Z1, gx=1.15, seed=3):
    """a plot of ripe corn in uneven rows: stalks, drooping leaves, tassels"""
    r = np.random.default_rng(seed)
    def stalk(X, Z, h, sd):
        def go():
            q = np.random.default_rng(sd); o, s, f = fm(X, Z); lean = q.normal(0, .07); L_(o, s, [(0, 0), (lean * .5, h * .5), (lean, h)], max(1.3, .045 * s), Z)
            for i in range(6 if Z < 50 else 4):
                y = h * (.22 + .13 * i + q.uniform(-.03, .03)); d = (-1) ** i * q.uniform(.7, 1.1); l = q.uniform(.45, .7); up = q.uniform(.12, .28); x = lean * y / h
                f([('p', [(x, y), (x + d * l * .45, y + up), (x + d * l, y - q.uniform(.0, .25)), (x + d * l * .45, y + up - .10)])], q.uniform(.0, .22), .3, 20, 2.6, .8, soft=.2)
            for a in (-.22, -.08, .06, .2): L_(o, s, [(lean, h - .05), (lean + a, h + .30)], 1.2, Z, taper=(.05, .4))
        add(Z, go)
    n = 0
    for Z in np.geomspace(Z0, Z1, 7):
        for X in np.arange(X0, X1, gx): n += 1; stalk(X * (1 + .12 * (Z / Z0 - 1)) + r.uniform(-.25, .25), Z + r.uniform(-.5, .5), r.uniform(1.75, 2.25), 100 + n)


def chile(rows=(3.6, 4.9, 6.2, 7.5, 8.8, 10.1, 11.4), Z0=14.6, Z1=36, seed=5):
    """rows of low chile plants with a few hanging pods, running away from us"""
    r = np.random.default_rng(seed)
    def plant(X, Z, sd):
        def go():
            q = np.random.default_rng(sd); o, s, f = fm(X, Z); gshadow(X, Z, .45); [L_(o, s, [(0, 0), (a, .32)], 1.2, Z) for a in (-.12, .0, .13)]
            for i in range(9 if Z < 26 else 6):
                x, y = q.uniform(-.26, .26), q.uniform(.18, .52); a = q.uniform(-1.2, 1.2); l = q.uniform(.12, .19); c, n_ = np.cos(a) * l, np.sin(a) * l; f([('p', [(x - c, y - n_), (x - n_ * .42, y + c * .42), (x + c, y + n_), (x + n_ * .42, y - c * .42)])], q.uniform(.06, .5), .5, 30, 2.4, .9, soft=.2)
            for _ in range(3): x, y = q.uniform(-.2, .2), q.uniform(.14, .30); L_(o, s, [(x, y), (x + .01, y - .12)], 2.4, Z, taper=(.05, .7))
        add(Z, go)
    n = 0
    for i, X in enumerate(rows):
        for Z in np.geomspace(Z0 + .4 * (i % 2), Z1, 15): n += 1; plant(X + r.uniform(-.1, .1), Z, 60 + n)
    for X in rows: E.line(proj(np.stack([np.full(30, X + .62), np.zeros(30), np.geomspace(13, Z1, 30)], 1)), 1.1, wob=.5, taper=(.1, .7))


def shepherd_boy(X, Z, k=1):
    """a boy walking behind his sheep with a tall crooked staff"""
    o, s, m = man(X, Z, k, (0, .80), (.04, 1.25), (.09, 1.42), ((.14, .44), (.21, 0)), ((-.11, .46), (-.30, .03)), ((-.10, .98), (.0, .80)), ((.17, 1.02), (.33, 1.07)), **_S(top=.05, legs=.46, hatdark=.10, braces=False)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    L_(o, s, [(-.13 * k, 1.20), (.10 * k, .92)], 2.2, Z); f([('p', [(.02 * k, .94), (.20 * k, .94), (.18 * k, .72), (.05 * k, .72)])], .36, .4, 30, soft=.5); L_(o, s, [(.40 * k, 0), (.37 * k, .9), (.33 * k, 1.62), (.36 * k, 1.78), (.45 * k, 1.80), (.49 * k, 1.70)], 3.4, Z); hand(f, (.355 * k, 1.07))


def chile_woman(X, Z, k=-1):
    """a farm woman in a long skirt with a shawl over her head, hoeing between the rows"""
    o, s, f = fm(X, Z); u = lambda *p: (p[0] * k, p[1]); gshadow(X, Z, 1.3)
    f([('p', [u(-.13, .96), u(-.28, .54), u(-.38, .06), u(-.24, .02), u(.20, .02), u(.28, .08), u(.18, .56), u(.12, .96)])], .30, .55, 84, soft=1, rnd=.24); [L_(o, s, [u(a, .86), u(b, .12)], 1.1, Z) for a, b in ((-.08, -.24), (.01, -.04), (.08, .14))]
    f([cap(u(.12, 1.26), u(.30, 1.02), .056, .046), cap(u(.30, 1.02), u(.50, .98), .044, .034)], .30, .5, 40)
    f([('p', [u(-.14, .93), u(-.12, 1.20), u(.02, 1.38), u(.17, 1.37), u(.25, 1.24), u(.22, 1.05), u(.13, .93)])], .06, .55, 70, soft=1, rnd=.13)
    f([cap(u(.17, 1.34), u(.23, 1.43), .046, .044)], .3, .3, 40, out=.8); head(E, o, s, u(.25, 1.52), -12 * k, k, Z, 'none', False, .5, .12)
    f([('p', [u(-.16, .98), u(-.18, 1.28), u(.02, 1.50), u(.14, 1.66), u(.27, 1.68), u(.36, 1.60), u(.28, 1.57), u(.20, 1.50), u(.18, 1.38), u(.14, 1.22), u(.02, 1.02)])], .56, .45, 62, soft=.8, rnd=.13)
    L_(o, s, [u(-.02, 1.26), u(.46, .82), u(.98, .10)], 3.2, Z); f([('p', [u(.90, .16), u(1.00, .20), u(1.12, .06), u(1.02, .0)])], .6, .3, 20, soft=.2)
    f([cap(u(.10, 1.28), u(.20, 1.02), .060, .050), cap(u(.20, 1.02), u(.36, .93), .046, .035)], .08, .6, 40); hand(f, u(.36, .92), u(.52, .75))


# ------------------------------------------------------------------ Fort Worth
def pecan(X, Z, h=11., seed=1, lean=0.):
    """a big old pecan in early spring: heavy forking limbs, fine twigs, thin new leaves with sky showing through"""
    def go():
        r = np.random.default_rng(seed); o, s, f = fm(X, Z); gshadow(X, Z, h * .4); tw, lv = [], []
        def limb(p, a, l, w, d):
            q = [np.array(p)]; b = a
            for _ in range(4): b += r.normal(0, .13); q.append(q[-1] + np.array([np.sin(b), np.cos(b)]) * l / 4)
            if w * s > 3.2: f([cap(tuple(q[i]), tuple(q[i + 1]), w * (1 - .12 * i) / 2, w * (1 - .12 * (i + 1)) / 2) for i in range(4)], .40, .55, 86, 2.6, 1.1, soft=.4, rnd=max(.05, w * .5))
            else: tw.append((np.array(q), max(.9, w * s)))
            if d == 0:
                for _ in range(9): c = q[int(r.integers(1, 5))] + r.normal(0, .034 * h, 2); lv.append((c, r.uniform(0, 6.28)))
                return
            for i in range(3 if d > 3 else 2 + (r.random() < .45)): limb(q[-1] if i < 2 else q[int(r.integers(2, 4))], b + (-1) ** i * r.uniform(.28, .62) + r.normal(0, .1), l * r.uniform(.66, .84), w * r.uniform(.58, .70), d - 1)
        limb((0, -.1), lean, h * .27, h * .062, 5)
        for q, w in tw: E.line(np.array([o + p * (s, -s) for p in q]), w, Z, wob=0, taper=(0, .2), k=6)
        if lv: c = np.array([o + p * (s, -s) for p, _ in lv]); a = np.array([v for _, v in lv]); l = r.uniform(3., 6., len(a)); d = np.stack([np.cos(a) * l, np.sin(a) * l * .8], 1); n = np.stack([-d[:, 1], d[:, 0]], 1) * .22; E.strokes(np.stack([c - d * .5, c + n, c + d * .5], 1), r.uniform(1.0, 2.2, len(a)), Z, taper=(.3, .4))
    add(Z, go)


def limestone_bluff(prof, Z=88., seed=4):
    """a low limestone river bluff across the view. prof: (X, height) in metres; broken level ledges, cracks, brush at the foot"""
    def go():
        r = np.random.default_rng(seed); s = F / Z; X = np.linspace(prof[0][0], prof[-1][0], 260); h = np.interp(X, *np.array(prof, float).T) * (1 + .07 * nz(X, 0 * X + 5, 14) + .05 * nz(X, 0 * X + 9, 3)); h = ndi.gaussian_filter1d(h, 1.2); top = proj(np.stack([X, h, 0 * X + Z], 1)); ft = proj(np.stack([X, 0 * X - .1, 0 * X + Z], 1))
        px_shape(np.concatenate([top, ft[::-1]]), .10, Z, .3, 82, 1.4, 14)
        for v in (.16, .30, .47, .62, .78, .90):                                                # ledges: broken level lines, each with a short shaded overhang
            y = top + (ft - top) * (v + .03 * nz(X, 0 * X + v * 90, 16))[:, None]; i = int(r.integers(0, 8))
            while i < 250:
                n = int(r.integers(4, 15)); j = min(i + n, 259); y = top + (ft - top) * np.clip(v + r.normal(0, .045) + .05 * nz(X, 0 * X + v * 90, 9), .06, .93)[:, None]
                if r.random() < .66 and j - i > 3:
                    E.line(y[i:j], r.uniform(1.0, 2.0), Z * .99, wob=.5, taper=(.1, .2))
                    for t in range(i, j, 2): E.line([y[t] + (0, 1), y[t] + (r.uniform(-1, 1), r.uniform(3, 8) * s / 13)], r.uniform(.8, 1.4), Z * .99, wob=.2, taper=(.02, .7))
                i = j + int(r.integers(1, 7))
        for _ in range(60): i = int(r.integers(4, 255)); a = r.uniform(.0, .7); b = a + r.uniform(.08, .28); E.line([top[i] + (ft[i] - top[i]) * a, top[i] + (ft[i] - top[i]) * b + (r.uniform(-3, 3), 0)], r.uniform(.8, 1.5), Z * .99, wob=.9, taper=(.1, .5))
        for i in range(0, 259, 3):                                                             # grass along the brink
            if r.random() < .6: p = top[i]; E.strokes(np.stack([np.stack([p[0] + d + np.array([0, .3, 1.]) * a * 5, p[1] + 1 - np.array([0, 3, 6.]) * r.uniform(.6, 1.2)], 1) for d, a in zip(r.uniform(-3, 3, 4), r.normal(0, .6, 4))]), 1.0, Z * .98, taper=(0, .8))
    add(Z, go); r = np.random.default_rng(seed + 1)
    for i in range(46): X = r.uniform(prof[0][0], prof[-1][0]); brush(X, Z - r.uniform(1, 6), r.uniform(1.0, 3.0), 40 + i)


def brush(X, Z, h=1.8, seed=1):
    """a low scrubby bush: many short strokes over a pale round mass"""
    def go():
        r = np.random.default_rng(seed); o, s, f = fm(X, Z); a = np.linspace(0, np.pi, 11); q = h * (.8 + .25 * r.random(11)); f([('p', list(zip(np.cos(a) * q * .9, np.sin(a) * q * .8)))], .26, .6, 40, 2.6, .8, soft=.8, rnd=h * .4)
        n = int(14 + 26 * min(1, 24 / Z)); t = r.uniform(.05, .95, n) * np.pi; R_ = h * r.uniform(.35, .85, n); p = np.stack([np.cos(t) * R_ * .95, np.sin(t) * R_ * .82], 1); d = r.normal(0, .5, n); l = h * .16; E.strokes(np.stack([np.stack([o[0] + s * p[:, 0], o[1] - s * p[:, 1]], 1), np.stack([o[0] + s * (p[:, 0] + np.sin(d) * l * .5), o[1] - s * (p[:, 1] + l * .5)], 1), np.stack([o[0] + s * (p[:, 0] + np.sin(d) * l), o[1] - s * (p[:, 1] + l)], 1)], 1), 1.2, Z, taper=(0, .7))
    add(Z, go)


def tarrant_courthouse(X, Z, y0, w=15., h=7.4):
    """the first stone courthouse: square, two storeys, steep pyramid roof and a small lantern on top"""
    def go():
        T = Z; O = lambda x, y=0., z=0.: A3(X + x, y0 + y, Z + z); hw = w / 2; wins = [(a, b, a + 1.15, b + 2.0) for a in (1.2, 3.9, 9.9, 12.6) for b in (1.0, 4.5)] + [(6.6, .1, 8.4, 3.1, 'door'), (6.9, 4.5, 8.1, 6.5)]
        if X - hw > 0: E.face(O(-hw), ZZ, UP, rect(w, h), .12, .45, 'u', T, 'shingle', 1.1, holes=wins)
        if X + hw < 0: E.face(O(hw), ZZ, UP, rect(w, h), .40, .45, 'u', T, 'shingle', 1.1, holes=wins)
        E.face(O(-hw), XX, UP, rect(w, h), .10, .45, 'u', T * .999, 'shingle', 1.3, holes=wins); E.face(O(-hw - .3, h - .1, -.3), XX, UP, rect(w + .6, .45), .05, .3, 'u', T * .998, 'board', 1.1)
        a, b, c = O(-hw - .4, h + .3, -.4), O(hw + .4, h + .3, -.4), O(0, h + 3.7, hw); p = proj(np.array([a, b, O(1.3, h + 3.4, hw - 1.3), O(-1.3, h + 3.4, hw - 1.3)])); px_shape(p, .34, T * .997, .3, 88, 1.3, 30)
        for t in np.linspace(.1, .9, 11): E.line([p[0] + (p[1] - p[0]) * t, p[3] + (p[2] - p[3]) * t], .9, T * .996, wob=.1, taper=(.02, .1))
        o, s = proj(O(0, 0, hw - 1.3)), F / (Z + hw - 1.3); f = lambda q, t, an=88, c=.2: E.form(o, s, [('p', q)], t, c, an, 2.8, 1.1, T * .99, .1, .3); f([(-1.15, h + 3.2), (-1.15, h + 5.4), (1.15, h + 5.4), (1.15, h + 3.2)], .06); [f([(x - .26, h + 3.7), (x - .26, h + 4.9), (x + .26, h + 4.9), (x + .26, h + 3.7)], .85) for x in (-.55, .55)]
        f([(-1.45, h + 5.4), (0, h + 6.9), (1.45, h + 5.4)], .5, 70, .4); L_(o, s, [(0, h + 6.8), (0, h + 7.9)], 1.3, T * .985)
    add(Z, go)


def bluff_house(X, Z, y0, w=6., h=2.8, rise=1.8, style='board', tone=.12, chim=True, gable=True):
    """a small plain building on top of the bluff"""
    def go():
        T = Z; O = lambda x, y=0., z=0.: A3(X + x, y0 + y, Z + z); d = 7.
        if X > 0: E.face(O(-w / 2), ZZ, UP, rect(d, h), .10, .3, 'u', T, style, 1.0)
        else: E.face(O(w / 2), ZZ, UP, rect(d, h), .42, .3, 'u', T, style, 1.0)
        if gable: E.face(O(-w / 2), XX, UP, [(0, 0), (w, 0), (w, h), (w / 2, h + rise), (0, h)], tone, .3, 'u', T * .999, style, 1.2, holes=[(w * .15, .9, w * .15 + .9, 2.0), (w * .55, .1, w * .55 + 1.1, 2.2, 'door')])
        else:
            E.face(O(-w / 2), XX, UP, rect(w, h), tone, .3, 'u', T * .999, style, 1.2, holes=[(w * .12, .9, w * .12 + .9, 2.0), (w * .42, .1, w * .42 + 1.1, 2.2, 'door'), (w * .74, .9, w * .74 + .9, 2.0)]); E.face(O(-w / 2 - .3, h - .1, -.3), XX, A3(0, rise, d / 2) / np.hypot(rise, d / 2), rect(w + .6, np.hypot(rise, d / 2)), .3, .3, 'u', T * .998, 'shingle', 1.1)
        if chim: E.face(O(w * .2, h + rise * .4, 1.5), XX, UP, rect(.8, rise * .6 + 1.0), .4, .22, 'u', T * .997, 'board', 1.0)
    add(Z, go)


def longhorn(X, Z, k=1, dark=.3, seed=1, up=-.2, patch=False):
    """a lean Texas longhorn walking, head to the left when k = 1, with very wide upswept horns; it wades when up is below 0"""
    def go():
        r = np.random.default_rng(seed); o, s, f = fm(X, Z, up); c = lambda a, b, r0, r1: cap((a[0] * k, a[1]), (b[0] * k, b[1]), r0, r1); u = lambda *p: (p[0] * k, p[1]); st = r.uniform(-.05, .05)
        for x, d in ((-.50, .08 + st), (.58, -.10 + st)): f([c((x, .85), (x + d, .45), .075, .045), c((x + d, .45), (x + d * .5, .03), .042, .046)], min(.9, dark + .25), .25, 66)
        f([('p', [u(-.78, 1.30), u(-.52, 1.34), u(-.10, 1.27), u(.36, 1.31), u(.66, 1.36), u(.84, 1.22), u(.86, .98), u(.66, .78), u(.30, .74), u(-.10, .66), u(-.48, .64), u(-.72, .84), u(-.86, 1.06)])], dark, .55, 74, soft=1.2, rnd=.22)
        for x, d in ((-.60, -.12 + st), (.72, .10 + st)): f([c((x, .92), (x + d, .46), .095, .05), c((x + d, .46), (x + d * .7, .03), .046, .05)], dark, .4, 66)
        if patch: f([('p', [u(-.20, 1.22), u(.10, 1.20), u(.22, 1.0), u(.06, .82), u(-.16, .90), u(-.26, 1.06)])], .0, .1, 30, 3, .4, soft=1.4)
        f([c((-.74, 1.12), (-1.06, 1.20), .20, .13)], dark, .5, 74, soft=.8, rnd=.16); f([c((-1.10, 1.24), (-1.34, .98), .115, .065)], dark * .8, .5, 60, soft=.6); f([c((-1.02, 1.22), (-.90, 1.16), .05, .025)], dark + .2, .3, 10, out=.8)
        for pts in ([(-1.08, 1.33), (-1.34, 1.42), (-1.62, 1.44), (-1.80, 1.62)], [(-1.06, 1.33), (-.84, 1.46), (-.62, 1.50), (-.50, 1.68)]): p = [u(*q) for q in pts]; f([cap(p[0], p[1], .042, .036), cap(p[1], p[2], .036, .026), cap(p[2], p[3], .026, .010)], .0, .35, 60, out=1.0, soft=.4)
        L_(o, s, [u(.86, 1.22), u(.97, .92), u(.94, .55)], 2.0, Z, taper=(.1, .2)); L_(o, s, [u(.94, .58), u(.97, .42)], 3.4, Z, taper=(.2, .7)); e = o + np.array(u(-1.17, 1.20)) * (s, -s); E.line([e, e + (2, .6)], 1.5, Z, wob=0)
        if up < 0: M4.ripple(X, Z, 1.25, seed)
        else: gshadow(X, Z, 1.4)
    add(Z, go)


def drover(X, Z, k=1):
    """a mounted drover in the shallows, one arm out toward the cattle, coiled quirt in his hand"""
    o, s, f = fm(X, Z, -.17); u = lambda *p: (p[0] * k, p[1]); beast(o, s, Z, .46, 'horse', -k)
    f([('p', [u(-.36, 1.38), u(-.22, 1.52), u(.22, 1.50), u(.34, 1.36), u(.12, 1.05), u(-.22, 1.05)])], .60, .4, 60, soft=.6); f([cap(u(-.50, 1.44), u(-.30, 1.46), .085, .085)], .12, .6, 84, soft=.4)
    f([cap(u(.02, 1.46), u(.27, 1.10), .115, .088), cap(u(.27, 1.10), u(.18, .76), .082, .062)], .30, .5, 66); boots(o, s, [u(.16, .56)], k, Z); L_(o, s, [u(.16, 1.06), u(.19, .60)], 1.6, Z); L_(o, s, [u(.36, 1.60), u(1.10, 1.46)], 1.4, Z)
    f([cap(u(.0, 1.92), u(.18, 1.70), .062, .05), cap(u(.18, 1.70), u(.38, 1.60), .046, .036)], .40, .5, 40)
    f([('p', [u(-.17, 1.42), u(-.19, 1.70), u(-.14, 1.95), u(0, 2.04), u(.14, 1.94), u(.16, 1.66), u(.14, 1.42)])], .10, .62, 74, soft=1.2, rnd=.16); f([('p', [u(-.08, 2.02), u(.10, 2.05), u(.15, 1.92), u(.03, 1.86)])], .62, .3, 20, soft=.4)
    head(E, o, s, u(.04, 2.20), 0, k, Z, 'slouch', True, .20, .12); f([cap(u(.02, 1.94), u(.30, 1.86), .064, .054), cap(u(.30, 1.86), u(.58, 1.98), .05, .036)], .08, .6, 40); hand(f, u(.62, 2.0)); a = np.linspace(0, 2 * np.pi, 20); L_(o, s, np.stack([.66 * k + .10 * np.cos(a), 1.86 + .13 * np.sin(a)], 1), 1.6, Z, k=22); M4.ripple(X, Z, 1.25, 7)


def coil_hand(X, Z, k=1):
    """a second cowboy on the bank in a short jacket, a coiled rope hanging from one hand"""
    o, s, m = man(X, Z, k, (0, .92), (-.01, 1.44), (.03, 1.64), ((.08, .5), (.15, 0)), ((-.08, .5), (-.18, .02)), ((-.12, 1.14), (-.02, .88)), ((.16, 1.14), (.30, 1.0)), **_S(top=.48, legs=.34, hatdark=.56, beard=False, braces=False, coat=.04)); a = np.linspace(0, 2 * np.pi, 34)
    for i in range(5): L_(o, s, np.stack([(-.03 + .022 * i) * k + (.13 + .01 * (i % 2)) * np.cos(a + i), .66 - .012 * i + (.23 + .012 * (i % 3)) * np.sin(a + i)], 1), 1.5, Z, k=36)
    hand(lambda sh, *b, **q: E.form(o, s, sh, *b, **{**dict(Z=Z), **q}), (-.02 * k, .88))


# ------------------------------------------------------------------ Kettle Falls
def cascades(tiers, x1=1130, rock=(), pool=430, seed=6):
    """broad falls over stepped bedrock, in picture pixels: each step is a dark layered rock face with white chutes of water pouring over it. tiers: (crest y at left, at right, foot y at left, at right, number of chutes). rock: the near rock edge, hiding what is in front of it"""
    r = np.random.default_rng(seed); b = (0, 0, W, H); X, Y = E.grid(b); N = 460; xs = np.linspace(0, x1, N); wv = lambda a, l, k: a * ndi.gaussian_filter1d(np.random.default_rng(k).normal(0, 1, N), l) * np.sqrt(l) * 1.9
    st = lambda a, m, k: a * np.random.default_rng(k).normal(0, 1, m)[np.clip((np.linspace(0, 1, N) * m + .35 * wv(1, 3, k + 1)).astype(int), 0, m - 1)]                            # broken steps
    cr = [np.interp(xs, [0, x1], [q[0], q[1]]) + st(2.5 + 2.2 * i, 17 - 3 * i, 90 + i) + wv(2, 5, 10 * i) for i, q in enumerate(tiers)]; ft = [np.interp(xs, [0, x1], [q[2], q[3]]) + wv(3 + i, 12, 10 * i + 5) for i, q in enumerate(tiers)]
    edge = np.interp(X[0], *np.array(rock, float).T); top = np.interp(X[0], xs, cr[0]); wet = (Y > top[None] - 7) & (X < x1 - 22 * np.clip((Y - 262) / 100, -1, 6)) & (Y < edge[None]); E.TD[wet] = np.clip(F * (CAM + 2) / np.maximum(Y[wet] - K.G.HY, 20), 24, 110).astype(np.float32)
    t = .19 + .16 * E.n_long + .05 * E.n_mid + .16 * sstep(pool + 20, 560, Y) - .14 * sstep(pool + 26, pool, Y); E.put(b, wet, E.rule(b, Y + 1.6 * np.sin(X / 26 + Y / 9) + .8 * E.n_mid, np.clip(t, .0, .5), 3.7, .4, .6))
    for i, q in enumerate(tiers):
        sc = (ft[i] - cr[i]).mean() / 60; P_ = lambda c: np.interp(c, xs, cr[i]); B_ = lambda c: np.interp(c, xs, ft[i]); m = E.polymask([np.concatenate([np.stack([xs, cr[i]], 1), np.stack([xs, ft[i]], 1)[::-1]])], b) & wet
        E.put(b, m, E.rule(b, X + .16 * Y, np.clip(.40 + .16 * E.n_mid, .15, .7), 3.1, .5, .4) | E.rule(b, Y + 3 * E.n_long, np.where((E.n_fine > -.6), .30, 0), 9 * sc + 3, .8, .3)); E.line(np.stack([xs, cr[i]], 1)[::2], 1.6, wob=.3, taper=(.01, .02))
        c = np.sort((np.arange(q[4]) + r.uniform(.12, .88, q[4])) / q[4]) * x1
        for cx in c:                                                                   # one chute: narrow at the lip, spreading and broken by ledges on its way down
            w0 = r.uniform(16, 58) * (.6 + .5 * sc); w1 = w0 * r.uniform(1.15, 1.7); sl = r.normal(0, 10) * sc; v = np.linspace(0, 1, 9); mid = lambda v: cx + sl * v ** 1.5; hw = lambda v: (w0 + (w1 - w0) * v ** .7) / 2 * (1 + .10 * np.sin(v * 9 + cx)); yy = lambda x, v: P_(x) - 1 + (B_(x) + 3 - P_(x)) * v
            L, Rr = np.stack([mid(v) - hw(v), yy(mid(v) - hw(v), v)], 1), np.stack([mid(v) + hw(v), yy(mid(v) + hw(v), v)], 1); g = E.polymask([np.concatenate([L, Rr[::-1]])], b) & wet; E.A[g] = 255
            for u in np.arange(-.96, .97, 5.2 / w1):
                if r.random() < .30: continue
                a, e = r.uniform(0, .45), r.uniform(.5, 1.0); z = np.linspace(a, e, 7); uu = u + r.normal(0, .02); x = mid(z) + uu * hw(z); E.strokes(np.stack([x, yy(x, z)], 1)[None], r.uniform(.7, 1.7) * (1.25 if u > .45 else 1), clip=wet, taper=(.15, .5))
            for _ in range(int(9 + w1 / 5)):                                             # spray and foam at the foot
                x = mid(1) + r.uniform(-.75, .75) * w1; y = B_(x) + r.uniform(-9, 9) * sc; w = r.uniform(5, 13) * (.6 + .5 * sc); a = np.linspace(np.pi * .95, 2.1 * np.pi, 9); E.A[E.polymask([np.stack([x + w * .55 * np.cos(np.linspace(0, 6.3, 16)), y + w * .34 * np.sin(np.linspace(0, 6.3, 16))], 1)], b) & wet] = 255; E.strokes(np.stack([x + w * .5 * np.cos(a), y + w * .30 * np.sin(a)], 1)[None], r.uniform(.8, 1.4), clip=wet, taper=(.3, .4))


def ledge_rock(x, y, w, h, seed=1, Z=40., tone=.34):
    """a low ragged mass of layered bedrock standing in the water, two or three broken steps high, in picture pixels: x, y = middle of its foot"""
    def go():
        r = np.random.default_rng(seed); k = int(r.integers(2, 4)); lv = np.sort(r.uniform(.35, .8, k - 1)).tolist() + [1.]; a, c = x - w * .5, x + w * .5; y0 = y
        for j, v in enumerate(lv):
            yt = y - h * v; n = 9; tx = np.linspace(a, c, n) + np.r_[0, r.uniform(-.03, .03, n - 2) * w, 0]; tp = yt + r.uniform(-.05, .09, n) * h + np.abs(np.linspace(-1, 1, n)) ** 5 * h * .16; d = r.uniform(.02, .05, 2) * w; poly_px([(a - d[0], y0)] + list(zip(tx, tp)) + [(c + d[1], y0)], tone + .05 * (j % 2), Z * (1 - .001 * j), .5, 80 + 6 * (-1) ** j, 1.3, max(4, h * .2), 2.8)
            lip = np.stack([tx, tp], 1); poly_px(np.concatenate([lip, (lip + (0, max(4, h * .10)))[::-1] * (1, 1)]), .02, Z * (.9995 - .001 * j), .1, 0, .8, 4)
            for _ in range(4): q = a + (c - a) * r.uniform(.05, .8); l = w * r.uniform(.08, .22); yy = max(yt + h * .10, y0 - 2 - r.random() * max(0, y0 - 2 - yt - h * .14)); E.line([(q, yy), (min(q + l, c), yy + r.uniform(-2, 2))], r.uniform(1.2, 2.2), Z * (.999 - .001 * j), wob=.9, taper=(.1, .4)); E.line([(q, yy), (q + r.uniform(-4, 4), min(y0, yy + h * r.uniform(.08, .2)))], 1.5, Z * (.999 - .001 * j), wob=.7, taper=(.1, .4))
            e = r.uniform(.10, .26, 2) * w; y0 = yt + h * .12; a, c = a + e[0], c - e[1]
    add(Z, go)


def shelf_cracks(edge, seed=2):
    """the worn bedrock we stand on: long broken cracks and shallow steps, flat with the ground. edge: the rock's water edge in picture pixels"""
    def go():
        r = np.random.default_rng(seed); e = lambda x: np.interp(x, *np.array(edge, float).T)
        for _ in range(26):
            x = r.uniform(0, 620); y = e(x) + 8 + r.random() ** .8 * (570 - e(x)); n = int(r.integers(4, 9)); st = (y - 380) / 190; q = np.stack([x + np.cumsum(r.uniform(10, 34, n)) * (.5 + st), y + np.cumsum(r.normal(0, 4.5, n)) * (.4 + st)], 1); q = q[q[:, 1] > e(q[:, 0]) + 5]
            if len(q) < 3: continue
            E.line(q, r.uniform(1.3, 2.6), wob=.6, taper=(.1, .3)); [E.line([p, p + (r.uniform(-6, 6), r.uniform(6, 16) * (.5 + st))], r.uniform(1.0, 1.8), wob=.5, taper=(.05, .6)) for p in q[1:] if r.random() < .7]
        xs = np.linspace(0, 655, 90); E.line(np.stack([xs, e(xs) + ndi.gaussian_filter1d(r.normal(0, 1, 90), 1.5) * 3], 1), 2.6, wob=.5, taper=(.01, .1))
    add(200, go)


def pines(n=60, z0=130, z1=330, x=(-.8, .5), seed=9):
    """open pine and fir woods on the hills across the river"""
    r = np.random.default_rng(seed)
    for i in range(n): Z = float(np.exp(r.uniform(np.log(z0), np.log(z1)))); X = r.uniform(*x) * Z; (pine if i % 3 else MORE.ponderosa)(X, Z, r.uniform(9, 17), 800 + i, r.uniform(0, .15))


def basket_trap(X, Z, y=-1.6):
    """the communal salmon trap: long poles lashed over the falling water, a very large woven willow basket hanging from them"""
    def go():
        o, s = proj([X, 0, Z]), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); w = lambda a, b, t=3.2: L_(o, s, [a, b], t, Z)
        for a, b in (((-2.5, y + .6), (-.5, 3.1)), ((-1.3, y + .9), (-1.0, 3.3)), ((2.5, y + .4), (1.0, 3.0)), ((1.6, y + .8), (1.45, 3.2))): w(a, b, 3.6)
        w((-2.9, 2.35), (2.9, 2.55), 4.2); w((-2.2, 1.2), (2.2, 1.0), 2.6); w((-1.9, 2.4), (1.7, 1.05), 2.0); [w((x - .10, 2.32 + .02 * x), (x + .10, 2.62 + .02 * x), 2.4) for x in (-1.05, -.80, 1.10, 1.38)]
        for x in (-.95, .95): w((x, 2.44), (x * .92, .55), 1.6)
        q = [(-1.05, .55), (-1.10, .05), (-.95, -.65), (-.45, -1.05), (.45, -1.05), (.95, -.65), (1.10, .05), (1.05, .55)]; f([('p', q)], .20, .5, 86, soft=.6, rnd=.6); f([('p', [(-1.05, .55), (-.5, .68), (.5, .68), (1.05, .55), (.5, .42), (-.5, .42)])], .7, .1, 0, soft=.4); L_(o, s, [(-1.06, .54), (-.5, .41), (.5, .41), (1.06, .54)], 2.4, Z)
        for v in np.linspace(.2, -.95, 6): h = np.interp(v, [-1.05, -.65, .05, .55], [.45, .95, 1.10, 1.05]); u = np.linspace(-1, 1, 11); L_(o, s, np.stack([u * h * .97, v - .10 * (1 - u * u)], 1), 1.3, Z, k=14)
        for x in np.linspace(-.92, .92, 13): L_(o, s, [(x * 1.02, .42 + .1 * x * x), (x * 1.08, 0), (x * .82, -.66), (x * .46, -1.03)], 1.1, Z)
    add(Z, go)


def split_salmon(o, s, Z, x, y, h=.62, sd=0):
    """one split salmon hanging by the tail: a long pointed leaf shape with a white rib line"""
    f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); d = .012 * np.sin(sd * 3.1); f([('p', [(x - .07, y), (x - .03, y - .07), (x - .10, y - .20), (x - .12, y - h * .62), (x - .05 + d, y - h), (x + .05 + d, y - h), (x + .12, y - h * .62), (x + .10, y - .20), (x + .03, y - .07), (x + .07, y)])], .28 + .12 * (sd % 3), .3, 4, 2.6, 1.0, soft=.4, rnd=.08); L_(o, s, [(x, y - .10), (x + d, y - h + .06)], 1.3, Z, white=True); [L_(o, s, [(x - .10, y - v), (x + .10, y - v - .01)], 1.0, Z, white=True) for v in (.28, .42)]


def dry_rack(X, Z, w=3.4, h=1.75, n=9):
    """a simple pole rack for drying salmon"""
    def go():
        o, s, f = fm(X, Z); shadow([P(X, Z), P(X + w, Z), P(X + w + .7, Z + .9), P(X + .6, Z + .9)], Z * .995, .35)
        for x in (.0, w):
            for d in (-.22, .22): L_(o, s, [(x + d, 0), (x - d * .25, h + .22)], 3.6, Z)
        for y, a in ((h, .0), (h * .56, .05)): L_(o, s, [(-.35, y + a), (w + .35, y - a)], 3.2, Z)
        for i, x in enumerate(np.linspace(.28, w - .28, n)): split_salmon(o, s, Z, x, h - .02, .60 + .05 * (i % 2), i)
        for i, x in enumerate(np.linspace(.9, w - .28, n - 2)): split_salmon(o, s, Z, x, h * .56, .58, i + 2)
    add(Z, go)


def mat_shelter(X, Z, L=5.2, h=2.3):
    """a long low summer shelter: a ridge pole on crossed poles, covered with rush mats laid like shingles"""
    def go():
        O = P(X, Z); s = F / Z; shadow([O, O + (L, 0, 0), O + (L + 1, 0, .8), O + (.8, 0, 2.4)], Z * .99, .5); V = A3(0, h, 1.5) / np.hypot(h, 1.5); ln = np.hypot(h, 1.5)
        if X > 0: q = proj(np.array([O + (0, 0, 0), O + (0, h, 1.5), O + (0, 0, 3.0)])); px_shape(q, .78, Z, .1, 86, 1.2)
        for i in range(3):
            for j in range(3): a = L * j / 3 - .06 * (i % 2); E.face(O + XX * a + V * (ln * i / 3) - ZZ * .02 * i, XX, V, rect(L / 3 + .1, ln / 3 + .08), .16 + .07 * ((i + 2 * j) % 3), .10, 'u', Z * (.999 - .001 * i), 'canvas', 1.3); [E.line(proj([O + XX * (a + L / 3 * t) + V * (ln * i / 3), O + XX * (a + L / 3 * t) + V * (ln * (i + 1) / 3)]), 1.0, Z * .99, wob=.2) for t in (.2, .5, .8)]
        for x in (0, L * .5, L): c = O + (x, h, 1.5); E.line(proj([c - (.12, .3, 0), c + (.22, .55, 0)]), 2.4, Z * .985, wob=.1, taper=(0, .1)); E.line(proj([c + (.12, -.3, 0), c + (-.22, .5, 0)]), 2.2, Z * .985, wob=.1, taper=(0, .1))
    add(Z + .5, go)


def _hair(f, u, x, y):
    """dark hair to the shoulder under a plain cloth band"""
    f([('p', [u(x - .02, y + .13), u(x - .10, y + .08), u(x - .12, y - .06), u(x - .11, y - .20), u(x - .03, y - .19), u(x - .035, y - .02), u(x + .06, y + .06), u(x + .07, y + .12)])], .80, .25, 74, soft=.5, rnd=.08); f([('p', [u(x - .105, y + .035), u(x + .085, y + .075), u(x + .085, y + .045), u(x - .105, y + .0)])], .02, .1, 0, soft=.2)


def dipnetter(X, Z, k=1):
    """a Salish fisherman at the rock edge working a long dip net down into the pool, both hands on the pole"""
    o, s, m = man(X, Z, k, (0, .87), (.12, 1.36), (.22, 1.53), ((.22, .50), (.28, 0)), ((-.14, .50), (-.34, .03)), ((.20, 1.06), (.44, 1.06)), ((.36, 1.20), (.76, .88)), **_S(top=.08, legs=.52, hat='none', skin=.22, braces=False, tilt=-8)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1])
    _hair(f, u, .22, 1.53); f([('p', [u(-.16, .92), u(.16, .84), u(.20, .66), u(-.16, .66)])], .10, .5, 80, soft=.6)
    L_(o, s, [u(-.46, 1.60), u(1.0, .70), u(2.55, -.26)], 3.8, Z); hand(f, u(.45, 1.05), u(.78, .85)); a = np.linspace(0, 2 * np.pi, 30); c = np.array([3.02, -.55]); hp = np.stack([(c[0] + .54 * np.cos(a)) * k, c[1] + .20 * np.sin(a) + .10 * np.cos(a) * -.6], 1)
    bag = [u(2.50, -.50), u(2.66, -.95), u(2.92, -1.22), u(3.20, -1.18), u(3.44, -.92), u(3.55, -.58)]; f([('p', bag)], .02, .1, 0, soft=.4, out=.9); [L_(o, s, [u(2.50 + .17 * i, -.55), u(2.62 + .13 * i, -.9), u(2.82 + .07 * i, -1.18)], .9, Z) for i in range(7)]; [L_(o, s, [u(2.50 + .06 * i, -.62 - .13 * i), u(3.02, -.74 - .13 * i), u(3.52 - .06 * i, -.62 - .13 * i)], .9, Z) for i in range(4)]; L_(o, s, hp, 2.6, Z, k=32)


def trap_tender(X, Z, k=1):
    """a second fisherman seen from behind, bracing a long pole against the trap"""
    o, s, m = man(X, Z, k, (0, .90), (.05, 1.42), (.10, 1.60), ((.12, .5), (.20, 0)), ((-.13, .5), (-.28, .02)), ((.18, 1.30), (.36, 1.46)), ((.22, 1.34), (.44, 1.62)), **_S(top=.36, legs=.44, hat='none', skin=.24, braces=False)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1])
    _hair(f, u, .10, 1.60); L_(o, s, [u(.12, .30), u(.38, 1.48), u(.86, 3.5)], 3.2, Z); hand(f, u(.37, 1.46), u(.42, 1.64))


def salmon_woman(X, Z, k=1):
    """a woman in a long skirt and shawl hanging a split salmon on the rack"""
    o, s, f = fm(X, Z); u = lambda *p: (p[0] * k, p[1]); gshadow(X, Z, 1.2)
    f([('p', [u(-.12, .98), u(-.24, .56), u(-.32, .06), u(-.20, .02), u(.20, .02), u(.27, .08), u(.18, .56), u(.12, .98)])], .46, .5, 84, soft=1, rnd=.24); [L_(o, s, [u(a, .88), u(b, .12)], 1.1, Z, white=True) for a, b in ((-.06, -.18), (.03, .0), (.09, .16))]
    f([('p', [u(-.13, .95), u(-.13, 1.22), u(-.02, 1.40), u(.12, 1.41), u(.20, 1.28), u(.19, 1.10), u(.13, .95)])], .08, .5, 70, soft=1, rnd=.13); f([cap(u(.12, 1.32), u(.32, 1.38), .052, .046), cap(u(.32, 1.38), u(.50, 1.58), .042, .034)], .30, .5, 40)
    f([cap(u(.05, 1.38), u(.07, 1.46), .046, .044)], .3, .3, 40, out=.8); head(E, o, s, u(.09, 1.57), 6 * k, k, Z, 'none', False, .5, .20); f([('p', [u(.07, 1.70), u(-.02, 1.67), u(-.05, 1.54), u(-.07, 1.30), u(-.12, 1.06), u(-.05, 1.05), u(.0, 1.30), u(.03, 1.50), u(.14, 1.60), u(.15, 1.67)])], .82, .2, 74, soft=.5, rnd=.08)
    f([('p', [u(-.19, .98), u(-.18, 1.26), u(-.03, 1.41), u(.10, 1.42), u(.06, 1.24), u(-.04, 1.04)])], .54, .4, 62, soft=.8, rnd=.12); split_salmon(o, s, Z, .56 * k, 1.60, .60, 1); f([cap(u(.02, 1.30), u(.24, 1.26), .056, .048), cap(u(.24, 1.26), u(.50, 1.50), .044, .034)], .08, .6, 30); hand(f, u(.52, 1.53))


# ------------------------------------------------------------------ San Francisco
def telegraph_hill(x0=-20, x1=660, peak=(150, 176), seed=8, n=(5, 8, 10, 12, 13)):
    """a steep rocky hill at the left crowded with small frame houses, a thin zigzag of wooden stairs; in picture pixels, heights above the horizon"""
    def go():
        r = np.random.default_rng(seed); HY_ = K.G.HY; u = np.linspace(x0, x1, 240); h = np.interp(u, [x0, 60, peak[0], 250, 330, 420, 500, 580, x1], [peak[1] * .80, peak[1] * .95, peak[1], peak[1] * .90, peak[1] * .70, peak[1] * .46, peak[1] * .25, peak[1] * .10, 0]) + ndi.gaussian_filter1d(r.normal(0, 1, 240), 3) * 11; h = np.maximum(h, 0); px_shape(np.concatenate([np.stack([u, HY_ - h], 1), [(x1, HY_ + 2), (x0, HY_ + 2)]]), .15, 420, .4, 66, 1.2, 40)
        for _ in range(230):                                                              # broken rock and scrub
            x = r.uniform(x0, x1 - 30); H_ = np.interp(x, u, h); y = HY_ - H_ * r.uniform(.05, .95); l = r.uniform(5, 15); E.line([(x, y), (x + l * .35, y + l * .7), (x + l * .5, y + l)], r.uniform(.9, 1.8), 418, wob=.9, taper=(.1, .6))
        q = [np.array([x, HY_ - np.interp(x, u, h) * v]) for x, v in [(452, .16), (408, .32), (428, .42), (372, .56), (388, .66), (326, .80), (338, .93)]]
        for a, b in zip(q[:-1], q[1:]): E.line([a, b], 2.4, 410, wob=.3); E.line([a + (0, -3), b + (0, -3)], .8, 410, wob=.2)
        sx = lambda y: np.interp(y, [c[1] for c in q[::-1]], [c[0] for c in q[::-1]]); spots = []
        for v, m in zip((.95, .78, .60, .42, .23), n):
            for _ in range(m * 9):
                if sum(1 for a in spots if a[2] == v) >= m: break
                x = r.uniform(12, 600 - 330 * v); H_ = np.interp(x, u, h); y = HY_ - H_ * (v + r.uniform(-.05, .05))
                if HY_ - y < 8 or any(abs(x - a) < 29 and abs(y - b) < 21 for a, b, _ in spots) or (q[-1][1] - 8 < y < q[0][1] + 8 and abs(sx(y) - x) < 22): continue
                spots.append((x, y, v))
        for x, y, _ in sorted(spots, key=lambda p: p[1]): px_house(x, y, r.uniform(15, 24), r.uniform(10, 17), int(r.integers(0, 4)), 405 - y * .1, r)
    add(420, go)


def px_house(x, y, w, h, kind, Z, r):
    """one very small far house, in picture pixels: gable end or long side toward us, a dark window or two"""
    side = w * r.uniform(.35, .6); t = (.02, .10, .16, .06)[kind]; rf = h * r.uniform(.36, .5); d = 1 if r.random() < .5 else -1
    X = lambda a: x + a * d
    if kind % 2 == 0: poly_px([(X(w * .5), y), (X(w * .5 + side), y - 1), (X(w * .5 + side), y - h), (X(w * .5), y - h)], .46, Z, .1, 0, .9); poly_px([(X(0), y - h - rf), (X(side), y - h - rf), (X(w * .5 + side), y - h), (X(w * .5), y - h)], .30, Z, .1, 70, .9); poly_px([(X(-w * .5), y), (X(-w * .5), y - h), (X(0), y - h - rf), (X(w * .5), y - h), (X(w * .5), y)], t, Z * .999, .1, 0, 1.0)
    else: poly_px([(X(-w * .7), y), (X(-w * .7), y - h), (X(w * .7), y - h), (X(w * .7), y)], t, Z, .1, 0, 1.0); poly_px([(X(-w * .75), y - h), (X(-w * .60), y - h - rf), (X(w * .60), y - h - rf), (X(w * .75), y - h)], .34, Z * .999, .1, 80, 1.0)
    for a in ((-.22, .22) if kind % 2 == 0 else (-.4, .05, .42)): poly_px([(X(w * a) - 1.5, y - h * .30), (X(w * a) - 1.5, y - h * .72), (X(w * a) + 1.5, y - h * .72), (X(w * a) + 1.5, y - h * .30)], .9, Z * .998, 0, 0, .4)
    if r.random() < .6: poly_px([(X(w * .2), y - h - rf * .4), (X(w * .2), y - h - rf - 4), (X(w * .2) + 3 * d, y - h - rf - 4), (X(w * .2) + 3 * d, y - h - rf * .3)], .6, Z * .997, .1, 0, .7)


def felucca(X, Z, yaw=35., L=8.4, B=2.5, sail='furled', seed=1):
    """an open double-ended fishing boat with one short mast and a long slanting yard. yaw: its bow turned from pointing right (0) to pointing away (90); X, Z: middle of the hull"""
    def go():
        a = np.radians(yaw); d = A3(np.cos(a), 0, np.sin(a)); n = A3(-np.sin(a), 0, np.cos(a)); C = A3(X, SEA, Z); t = np.linspace(0, 1, 23); r = np.random.default_rng(seed)
        hb = B / 2 * np.sin(np.pi * np.clip(t, .004, .996)) ** .62; g = .74 + .55 * (2 * t - 1) ** 2 + .12 * t; ax = lambda v: C + d * (np.asarray(v)[..., None] - .5) * L; G_ = lambda sd, f=1., y=None: ax(t) + n * (sd * hb * f)[:, None] + UP * (g if y is None else y)[:, None]
        near = -1 if n[2] > 0 else 1; T = Z; far_, nr = proj(G_(-near)), proj(G_(near)); wl = proj(G_(near, .80, 0 * t + .02))
        poly_px(np.concatenate([far_, nr[::-1]]), .10, T, .1, 4, 1.2); inn = proj(G_(-near, .86, g - .55)); poly_px(np.concatenate([far_[2:-2], inn[2:-2][::-1]]), .46, T * .999, .2, 3, .9); poly_px(np.concatenate([inn[2:-2], proj(G_(near, .9, g - .5))[2:-2][::-1]]), .62, T * .999, .2, 80, .7)
        for v in (.24, .46, .68): h_ = np.interp(v, t, g) - .16; b_ = np.interp(v, t, hb); c = ax(np.array(v)); q = [c + n * b_ - d * .13 + UP * h_, c - n * b_ - d * .13 + UP * h_, c - n * b_ + d * .13 + UP * h_, c + n * b_ + d * .13 + UP * h_]; poly_px(proj(np.array(q)), .05, T * .998, .1, 0, 1.1)
        poly_px(np.concatenate([nr, wl[::-1]]), .34, T * .995, .3, 3, 1.5, 12); [E.line(nr + (wl - nr) * v, 1.1 if v > .2 else 2.0, T * .994, wob=.05, taper=(.02, .02), white=v > .2) for v in (.12, .42, .70)]
        for v, e in ((0., -.12), (1., .14)): c = ax(np.array(v)); y = np.interp(v, t, g); E.line(proj([c + UP * .0, c + d * e + UP * (y + .42)]), max(2.6, .13 * F / Z), T * .993, wob=0, taper=(0, .01))
        m0, m1 = ax(np.array(.56)) + UP * .3, ax(np.array(.60)) + UP * 4.5; E.line(proj([m0, m1]), max(2.6, .15 * F / Z), T * .992, wob=.05, taper=(0, .1)); lo, hi = ax(np.array(1.10)) + UP * 1.25, ax(np.array(-.02)) + UP * 7.3; p, q = proj(lo), proj(hi)
        if sail == 'set': cl = proj(ax(np.array(.06)) + UP * 1.25); u = np.linspace(0, 1, 12)[:, None]; bel = lambda A, B_, k: A + (B_ - A) * u + np.array([0, k]) * np.sin(np.pi * u); poly_px(np.concatenate([bel(p, q, 5), bel(q, cl, -3)[1:], bel(cl, p, 10)[1:]]), .06, T * .991, .3, 70, 1.2, 30, 3.4); [E.line([p + (q - p) * v, p + (cl - p) * v + (0, 9 * np.sin(np.pi * v))], .9, T * .990, wob=.2, taper=(.1, .2)) for v in (.28, .46, .64, .82)]
        else: u = np.linspace(0, 1, 26); k = (q - p) / np.hypot(*(q - p)); nn = np.array([-k[1], k[0]]); nn = nn if nn[1] > 0 else -nn; w = F / Z * (.05 + .20 * np.sin(np.pi * np.clip(u * 1.05, 0, 1)) ** .8) * (1 + .22 * np.sin(u * 40)); c = p + (q - p) * (.05 + .88 * u)[:, None]; poly_px(np.concatenate([c, (c + nn * w[:, None])[::-1]]), .10, T * .991, .55, 20, 1.1, 5, 2.6); [E.line([c[i] - nn * 1.5, c[i] + nn * (w[i] + 1)], 1.6, T * .99, wob=0) for i in range(3, 25, 4)]
        E.line([p, q], max(2.2, .10 * F / Z), T * .989, wob=.1, taper=(.05, .3)); mt = proj(m1)
        for e in (ax(np.array(.98)) + UP * 1.2, ax(np.array(.30)) + n * near * B * .45 + UP * .8, ax(np.array(.05)) + UP * 1.2): E.line([mt, proj(e)], .8, T * .988, wob=.05)
        f0 = wl[:, 1].max()                                                                 # broken reflection
        for i in range(9): y = f0 + 3 + i * 4.2; a_, b_ = sorted(r.uniform(wl[:, 0].min(), wl[:, 0].max(), 2)); E.line([(a_, y), (b_, y + r.uniform(-1, 1))], 1.8 * (1 - i / 11), T * .99, wob=.5, taper=(.3, .3))
    add(Z, go)


def fog_ship(X=66., Z=330.):
    """a tall square-rigged ship at anchor, pale in the fog: thin lines only"""
    def go():
        o, s = proj([X, SEA, Z]), F / Z; w = lambda a, b, t=.9: L_(o, s, [a, b], t, Z, taper=(.05, .2))
        for m, h in ((7, 27), (17, 30), (27, 25)):
            w((m, 3), (m + .5, h), 1.3)
            for y, l in ((.42, 5.2), (.62, 4.2), (.80, 3.1)): w((m - l * .8, h * y), (m + l * .9, h * y + .4), 1.2)
            w((m + .4, h * .95), (m - 6, 4), .6); w((m + .4, h * .95), (m + 6, 4), .6)
        w((-7, 7.6), (0, 4.6), 1.1); w((-6.6, 7.5), (7.4, 24), .6); E.form(o, s, [('p', [(-1, 4.9), (10, 3.9), (25, 4.0), (35, 5.0), (34, .2), (1, 0)])], .30, .2, 2, 3.4, .9, Z, .3, 2)
    add(Z, go)


def netting(q, Z, gap=6., curl=5., tone=0., out=1.0, seed=1):
    """a hanging or lying fishing net filling a picture polygon: two crossing sets of thin curved lines over white"""
    q = np.asarray(q, float); b = E.box(q)
    if b is None: return
    X, Y = E.grid(b); m = E.polymask([q], b) & E.front(b, Z); d = curl * np.sin(X / 31 + seed) + curl * .7 * np.sin(Y / 17 + seed * 2) + .6 * E.n_mid[E.sl(b)]; a, c = ((X + Y + d) / gap) % 1, ((X - Y - d) / gap) % 1; lw = min(.34, .95 / gap + tone); E.A[E.sl(b)][m] = 255; E.A[E.sl(b)][m & ((a < lw) | (c < lw))] = 0
    if out: E.line(np.vstack([q, q[:1]]), out, Z * .999, wob=.2, taper=(.01, .01))


def net_rack(X, Z, w=5.2, h=1.7, seed=3):
    """nets hung to dry in deep loops over a rail on posts, cork floats along the edge"""
    def go():
        o, s, f = fm(X, Z); r = np.random.default_rng(seed); xs = np.linspace(0, w, 4); [f([('p', [(x - .07, 0), (x - .06, h + .12), (x + .06, h + .12), (x + .07, 0)])], .4, .5, 86, soft=.2) for x in xs]; L_(o, s, [(-.25, h), (w + .25, h + .03)], 4.2, Z)
        for i in range(3):
            a, b = xs[i] + .08, xs[i + 1] - .08; u = np.linspace(0, 1, 16); y0 = h + .04; dp = r.uniform(.85, 1.2); lo = y0 - .35 - dp * np.sin(np.pi * u) ** .6 * (1 + .12 * np.sin(u * 9)); q = np.stack([a + (b - a) * u, lo], 1); p = np.concatenate([[(a, y0)], q, [(b, y0)]]) * (s, -s) + o; netting(p, Z * .995, .115 * s, 4, .02, 1.1, seed + i); [f([('e', tuple(q[j] - (0, .02)), .055, .035)], .12, .5, 20, soft=.2) for j in range(1, 16, 2)]
            for v in (.3, .62): L_(o, s, [(a + (b - a) * v, y0), (a + (b - a) * (v + .05), y0 - .7)], 1.6, Z * .99, taper=(.05, .6))
    add(Z, go)


def fish_basket(X, Z, w=.62, h=.5):
    def go(): o, s, f = fm(X, Z); gshadow(X, Z, .8); M4._basket(o, s, Z, [(-w * .38, 0), (-w * .5, h), (w * .5, h), (w * .38, 0)], .28); f([('e', (0, h), w * .5, .07)], .5, .1, 0, soft=.2); [f([('p', [(x - .16, h + .03), (x, h + .09), (x + .16, h + .02), (x + .22, h + .08), (x + .20, h - .02), (x, h - .02)])], .12, .5, 10, soft=.3) for x in (-.08, .08)]
    add(Z, go)


def net_mender(X, Z, k=1):
    """a fisherman sitting on a low box, a net across his knees, one arm drawing the needle up"""
    o, s, f = fm(X, Z); u = lambda *p: (p[0] * k, p[1]); gshadow(X, Z, 1.4)
    f([('p', [u(-.36, 0), u(-.36, .42), u(.12, .42), u(.12, 0)])], .28, .4, 4, soft=.2); L_(o, s, [u(-.36, .21), u(.12, .21)], 1.4, Z)
    f([cap(u(-.08, .54), u(.34, .56), .115, .09), cap(u(.34, .56), u(.44, .20), .08, .064)], .58, .45, 80); boots(o, s, [u(.46, 0)], k, Z); f([cap(u(-.06, .54), u(.26, .54), .115, .09), cap(u(.26, .54), u(.24, .20), .08, .064)], .44, .5, 80); boots(o, s, [u(.25, 0)], k, Z)
    f([cap(u(.06, 1.02), u(.24, .84), .058, .048), cap(u(.24, .84), u(.46, .84), .046, .036)], .34, .5, 20)
    f([('p', [u(-.25, .46), u(-.28, .80), u(-.20, 1.05), u(-.04, 1.13), u(.10, 1.07), u(.13, .86), u(.09, .46)])], .10, .62, 72, soft=1.1, rnd=.15); [L_(o, s, [u(-.25, y), u(-.10, y - .03), u(.11, y + .01)], 1.0, Z) for y in (.60, .72, .84, .96)]
    P_ = lambda pts: np.array([u(*p) for p in pts]) * (s, -s) + o; netting(P_([(-.02, .66), (.12, .71), (.34, .70), (.52, .80), (.62, .72), (.60, .48), (.74, .24), (1.10, .10), (1.62, .04), (1.58, -.04), (.92, -.05), (.58, -.03), (.42, .20), (.16, .36), (.02, .50)]), Z * .995, .085 * s, 3, .03, 1.2, 4); [f([('e', u(*p), .05, .032)], .1, .5, 20, soft=.2, zz=None) if False else E.form(o, s, [('e', u(*p), .05, .032)], .1, .5, 20, 3, .9, Z * .99, .2) for p in ((.80, .22), (.98, .14), (1.16, .10), (1.34, .07), (1.52, .04))]
    f([cap(u(.0, 1.10), u(.03, 1.18), .052, .05)], .3, .3, 40, out=.8); head(E, o, s, u(.06, 1.27), -10 * k, k, Z, 'none', True, .6, .10); f([('p', [u(-.06, 1.27), u(-.07, 1.38), u(-.02, 1.46), u(.08, 1.45), u(.15, 1.37), u(.15, 1.32), u(.04, 1.31)])], .62, .4, 25, soft=.6, rnd=.08); L_(o, s, [u(-.06, 1.31), u(.05, 1.345), u(.155, 1.33)], 1.6, Z, white=True)
    f([cap(u(-.06, 1.02), u(.14, .82), .062, .052), cap(u(.14, .82), u(.38, 1.00), .05, .038)], .10, .6, 10); hand(f, u(.41, 1.03), u(.49, .84)); L_(o, s, [u(.41, 1.05), u(.50, 1.10)], 2.0, Z); L_(o, s, [u(.43, 1.02), u(.46, .82)], .9, Z)


def net_coiler(X, Z, k=-1):
    """a second fisherman standing, gathering a net in loops over one arm, the rest lying at his feet"""
    o, s, m = man(X, Z, k, (0, .91), (.05, 1.42), (.12, 1.60), ((.10, .5), (.17, 0)), ((-.10, .5), (-.24, .02)), ((.0, 1.10), (.24, 1.02)), ((.22, 1.14), (.42, 1.24)), **_S(top=.44, legs=.36, hat='cap', hatdark=.62, beard=False, coat=.08, braces=False, tilt=-6)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); P_ = lambda pts: np.array([u(*p) for p in pts]) * (s, -s) + o
    netting(P_([(.14, 1.12), (.34, 1.16), (.44, 1.02), (.46, .70), (.40, .44), (.28, .38), (.16, .46), (.12, .76)]), Z * .995, .080 * s, 3, .05, 1.2, 2); [L_(o, s, [u(a, 1.08), u(a + .02, .74), u(a + .01, .46)], 1.2, Z * .99, taper=(.05, .2)) for a in (.20, .28, .36)]
    netting(P_([(.36, .50), (.46, .46), (.60, .20), (.92, .22), (1.18, .14), (1.36, .02), (1.20, -.05), (.60, -.06), (.36, -.02)]), Z * .995, .085 * s, 3, .05, 1.2, 5); [E.form(o, s, [('e', u(*p), .05, .032)], .1, .5, 20, 3, .9, Z * .99, .2) for p in ((.62, .20), (.80, .22), (.98, .20), (1.16, .13))]
    f([cap(u(.03, 1.36), u(.04, 1.10), .066, .054), cap(u(.04, 1.10), u(.26, 1.06), .05, .038)], .40, .55, 40); hand(f, u(.29, 1.07), u(.44, 1.25))


# ------------------------------------------------------------------ Silver City, Idaho
def stamp_mill(X, Z, y0=None):
    """a timber quartz mill stepping down the hillside under three lean-to roofs, with one thin iron stack"""
    g = (gy(X - 8, Z) if y0 is None else y0) - .6
    def go():
        T = Z; O = lambda x, y=0., z=0.: A3(X + x, g + y, Z + z)
        o, s = proj(O(10.6, 0, 3)), F / (Z + 3); E.form(o, s, [('p', [(-.34, 9), (-.30, 18.2), (.30, 18.2), (.34, 9)])], .66, .3, 88, 2.6, 1.2, T * 1.0, .1); [L_(o, s, [(0, 17), (d, 11.5)], .8, T) for d in (-5, 4.4)]
        for i, (x, y, w, h) in enumerate(((5.2, 6.2, 9., 5.2), (-2.6, 3.0, 8.6, 5.4), (-10.2, 0., 8.4, 5.2))):
            t = T * (1 - .002 * i); ho = [(1.0 + 2.5 * j, 1.8, 2.2 + 2.5 * j, 3.6) for j in range(3)] if i < 2 else [(1.0, .2, 3.4, 3.2, 'door'), (5.0, 1.6, 6.4, 3.2)]
            E.face(O(x, y - 3), ZZ, UP, rect(11, h + 3), .16, .3, 'v', t, 'board', 1.1, holes=[(3, 4.4, 4.2, 6.0), (7, 4.4, 8.2, 6.0)]); E.face(O(x, y - 3), XX, UP, [(0, 0), (w, 0), (w, h + 5.2), (0, h + 3)], (.20, .28, .14)[i], .3, 'v', t * .999, 'board', 1.3, holes=[(a, b + 3, c, d + 3, *k_) for a, b, c, d, *k_ in ho])
            q = [O(x - .5, y + h - .1, -.5), O(x + w + .3, y + h + 2.3, -.5), O(x + w + .3, y + h + 2.6, -.5), O(x - .5, y + h + .22, -.5)]; px_shape(proj(np.array(q)), .5, t * .998, .1, 0, 1.2)
        for x in (-12.6, -10.6): E.line(proj([O(x, -2, -1), O(x, 1.4, -1)]), 2.2, T * .99, wob=.05)
        E.face(O(-14.6, 1.3, -2), XX, UP, rect(5.4, .4), .5, .3, 'u', T * .989, 'board', 1.1)
    add(Z, go)


def hill_trail(pts, w=.62):
    """a narrow pack trail zigzagging up a slope: a pale strip with a shaded lower edge"""
    p = [P(x, z, .05) for x, z in pts]
    def go():
        for a, b in zip(p[:-1], p[1:]):
            u = np.linspace(0, 1, 20); q = proj(np.array([P(a[0] + (b[0] - a[0]) * t, a[2] + (b[2] - a[2]) * t, .1) for t in u])); d = np.clip(w * F / np.linspace(a[2], b[2], 20) * .5, 1.8, 5)[:, None] * np.array([0, 1.]); bb = E.box(np.concatenate([q - d, q + d])); Zm = min(a[2], b[2]) * .97
            if bb is None: continue
            m = E.polymask([np.concatenate([q - d, (q + d)[::-1]])], bb); E.put(bb, m, np.zeros_like(m), Zm); E.line(q + d, 1.9, Zm, wob=.5, taper=(.05, .1)); E.line(q - d, .9, Zm, wob=.5, taper=(.1, .2))
    add(max(z for _, z in pts), go)


def sage(X, Z, h=.6, seed=1): brush(X, Z, h, seed)


def crate_mule(X, Z, k=1):
    """a packer walking ahead with the lead rope; a mule behind him carrying two wooden boxes and a canvas-covered load"""
    zb = Z + .35; mx = X - 1.75 * k
    o, s, f = fm(mx, zb); gshadow(mx, zb, 1.9); u = lambda *p: (p[0] * k, p[1]); beast(o, s * .95, zb, .52, 'horse', -k); f = (lambda f0: lambda sh, *a, **q: f0(sh, *a, **{**dict(Z=zb * .999), **q}))(f)
    for d in (-.05, .06): f([('p', [u(.80 + d, 1.58), u(.76 + d * 1.6, 1.94), u(.73 + d, 1.62)])], .5, .4, 80)
    f([('p', [u(-.46, 1.28), u(-.50, 1.62), u(-.30, 1.84), u(.02, 1.90), u(.30, 1.80), u(.42, 1.58), u(.38, 1.28)])], .05, .6, 40, soft=1, rnd=.2); f([('p', [u(-.44, .80), u(-.44, 1.30), u(.36, 1.30), u(.36, .80)])], .22, .4, 2, 2.8, 1.4, soft=.2); [L_(o, s, [u(-.44, y), u(.36, y)], 1.3, zb * .998) for y in (.96, 1.13)]
    for a, b in (((-.22, .80), (-.26, 1.82)), ((.14, .80), (.18, 1.84)), ((-.48, 1.56), (.40, 1.40))): L_(o, s, [u(*a), u(*b)], 1.9, zb * .997)
    L_(o, s, [u(-.44, 1.10), u(-.70, 1.02), u(-.72, 1.18)], 1.8, zb); b = o + np.array(u(1.10, 1.24)) * (s, -s)
    ho, hs, m = man(X, Z, k, (0, .91), (.05, 1.42), (.11, 1.61), ((.18, .5), (.28, -.03)), ((-.13, .52), (-.34, .04)), ((-.12, 1.10), (-.28, 1.02)), ((.14, 1.12), (.20, .90)), **_S(top=.12, legs=.60, hatdark=.44, beard=True, braces=False)); g = lambda sh, *a, **q: E.form(ho, hs, sh, *a, **{**dict(Z=Z), **q})
    g([('p', [u(-.13, .95), u(-.16, 1.20), u(-.08, 1.42), u(.04, 1.42), u(.02, 1.18), u(.03, .95)])], .66, .4, 76, soft=.7, rnd=.12); g([cap(u(.03, 1.36), u(-.12, 1.10), .064, .054), cap(u(-.12, 1.10), u(-.28, 1.02), .05, .038)], .10, .6, 40); a = ho + np.array(u(-.30, 1.0)) * (hs, -hs); E.line([a, (a + b) / 2 + (0, 9), b], 1.5, Z, wob=0, taper=(0, .01)); hand(g, u(-.30, 1.01))


def pack_steadier(X, Z, k=1):
    """a second packer in a work jacket walking behind the mule with one hand on the load"""
    o, s, m = man(X, Z, k, (0, .91), (.06, 1.42), (.11, 1.61), ((.14, .5), (.22, 0)), ((-.13, .52), (-.32, .03)), ((.24, 1.30), (.48, 1.34)), ((.14, 1.12), (.22, .92)), **_S(top=.50, legs=.46, hatdark=.24, coat=.08, braces=False)); L_(o, s, [(.02 * k, 1.40), (-.10 * k, .96)], 1.6, Z, white=True)


K.POSES.update({
    'shepherd_boy': ([(-.38, .50, 1.80)], one(shepherd_boy)), 'chile_woman': ([(-.40, 1.10, 1.70)], one(chile_woman)), 'drover': ([(-.95, 1.30, 2.30)], one(drover)), 'coil_hand': ([(-.36, .40, 1.88)], one(coil_hand)),
    'dipnetter': ([(-.48, .84, 1.70)], one(dipnetter)), 'trap_tender': ([(-.36, .52, 1.78)], one(trap_tender)), 'salmon_woman': ([(-.36, .68, 1.72)], one(salmon_woman)),
    'net_mender': ([(-.38, .70, 1.48)], one(net_mender)), 'net_coiler': ([(-.36, .60, 1.78)], one(net_coiler)), 'crate_mule': ([(-.42, .42, 1.86)], one(crate_mule)), 'pack_steadier': ([(-.40, .56, 1.86)], one(pack_steadier))})


# ------------------------------------------------------------------ the scenes
def acequia(o):
    """a farm lane by an open ditch: sheep on the left, corn and a flat-roofed farmhouse in the middle, chile rows on the right, a twin-towered church beyond them under a long steep mountain wall"""
    terrain(far='flat'); escarpment(o['ridge']); san_felipe(*o.get('church', (25, 112))); M3.ditch(*o.get('ditch', (.4, 11.5, 110, 1.3))); K.adobe(-1, *o.get('farm', (12.5, 36, 9.5))); corn(*o.get('corn', (-10.5, -1.6, 44, 62)))
    chile(tuple(o.get('chile', (4.4, 5.8, 7.2, 8.6, 10., 11.4)))); M4.mud_wall(*o.get('wall', (3.2, 40, 41, 1.5)))
    for a in o.get('houses', []): flat_house(*a)
    for i, a in enumerate(o.get('trees', [])): MORE.leafy(*a, 20 + i)
    for i, (X, Z, k) in enumerate(o['flock']): M3.sheep(X, Z, k, 10 + i)
    r = np.random.default_rng(6)
    for i in range(26): Z = float(np.exp(r.uniform(np.log(13), np.log(34)))); tuft(-r.uniform(.05, .62) * Z, Z, r.uniform(.12, .28), 700 + i)
    return [('left edge of the ditch', (-.25, 0, 14), (-.25, 0, 40)), ('foot of the farmhouse', (-o['farm'][0], 0, o['farm'][1] + .2), (-o['farm'][0], 0, o['farm'][1] + o['farm'][2]))]


def bluff_ford(o):
    """a shallow river crossing under a low limestone bluff: longhorns wading, a square stone courthouse and a few plain houses on the bluff, big pecan trees at the banks"""
    terrain(far='flat'); M4.shallow(lambda z: 0 * z - 1e4, K.curve(*o.get('bank', ([12, 16, 20, 27, 38, 60], [-8, -5.4, -2.2, 5, 20, 60]))), .80, 90, 9, .20); MORE.low_hill(-200, 1800, 14)
    prof = [tuple(a) for a in o.get('bluff', [(-75, 1.2), (-52, 2.6), (-36, 5.2), (-20, 6.4), (0, 6.8), (24, 6.2), (48, 7.0), (75, 6.6)])]; limestone_bluff(prof, 88.); yb = lambda X, Z: 3.4 + (np.interp(X * 88 / Z, *np.array(prof, float).T) - 3.4) / 88 * Z - .3
    X, Z = o.get('courthouse', (18, 172)); tarrant_courthouse(X, Z, yb(X, Z) + .4)
    for X, Z, *q in o.get('houses', []): bluff_house(X, Z, yb(X, Z), *q)
    for i, (X, Z, k, d, p) in enumerate(o['cattle']): longhorn(X, Z, k, d, 5 + i, -.2 if len(o['cattle']) > 0 else 0, bool(p))
    for i, a in enumerate(o.get('trees', [])): pecan(*a, 40 + i)
    for i, a in enumerate(o.get('brush', [])): brush(*a, 70 + i)
    r = np.random.default_rng(4)
    for i in range(50): Z = float(np.exp(r.uniform(np.log(12.6), np.log(30)))); x = float(np.interp(Z, [12, 16, 20, 27, 38], [-8, -5.4, -2.2, 5, 20])); stone(x + abs(r.normal(.2, .8)), Z, r.uniform(.05, .17), 300 + i)
    for i in range(18): Z = float(np.exp(r.uniform(np.log(13), np.log(26)))); tuft(r.uniform(.05, .5) * Z + 1, Z, r.uniform(.14, .34), 700 + i)
    return []


def falls(o):
    """a broad river dropping over stepped bedrock on the left, a timber fish trap with a great basket in the middle, a gravel bank with a drying rack and a mat shelter on the right, pine hills behind"""
    terrain(right=o.get('right', (15, .10)), far='hills'); pines(o.get('pines', 74)); M4.firs(16, ((0, 1, 0),), 70, 150, 6, .25)
    edge = o.get('rock', [(-5, 404), (150, 408), (330, 426), (480, 446), (590, 470), (640, 500), (668, 600)]); river = edge + [(900, 640), (1540, 640)]
    cascades(o.get('tiers', [(262, 268, 282, 288, 13), (296, 308, 338, 350, 9), (358, 374, 428, 440, 6)]), 1130, river, 440)
    shelf_cracks(edge)
    for i, (x, y, w, h, Z, t) in enumerate(o['rocks']): ledge_rock(x, y, w, h, 3 + i, Z, t)
    basket_trap(*o.get('trap', (.4, 30))); dry_rack(*o.get('rack', (6.3, 19.6))); mat_shelter(*o.get('shelter', (11.2, 29)))
    r = np.random.default_rng(4)
    for i in range(70): Z = float(np.exp(r.uniform(np.log(12.6), np.log(34)))); stone(1.8 + .10 * Z + abs(r.normal(0, 3.2)), Z, r.uniform(.05, .19), 300 + i)
    for i in range(16): Z = float(np.exp(r.uniform(np.log(12.4), np.log(16)))); stone(-r.uniform(.30, .72) * Z, Z, r.uniform(.05, .14), 400 + i)
    return []


def fish_wharf(o):
    """an old plank wharf under a steep hill of small houses: nets drying, two open fishing boats with slanting yards alongside, a tall ship pale in the fog"""
    wharf_ground(track=False, hx0=0, hx1=1, shore=()); telegraph_hill(**o.get('hill', {})); fog_ship(*o.get('ship', (66, 330))); row(o.get('left', ['gable', 'store', 'gap', 'livery', 'store']), -1, *o.get('left_at', (15.5, 37)))
    for a in o['boats']: felucca(**a)
    for a in o.get('nets', []): net_rack(*a)
    for a in o.get('baskets', []): fish_basket(*a)
    [barrel(*a) for a in o.get('barrels', [])]; [crates(*a) for a in o.get('crates', [])]
    for z, h, q in ((13.3, .95, .23), (24.5, .85, .2), (52, .8, .2)): bollard(8.2, z, h, q)
    return [('wharf edge', (8.6, 0, 14), (8.6, 0, 40)), ('foot of the sheds', (-15.5, 0, 38), (-15.5, 0, 62))]


def ravine(o):
    """looking down from a rocky pack trail into a steep bare ravine: a close wooden mining town along a creek, a stepped timber mill on the right-hand slope, sharp bare ridges behind"""
    r = np.random.default_rng(o.get('shelf_seed', 3)); top = o.get('shelf', 5.6); ed = lambda X: np.interp(X, [-30, -12, -3, 3, 9, 30], o.get('brink', [30, 25, 21.5, 17.5, 15, 13.5])) + 1.2 * nz(X, 0 * X + 3, 9)
    lt, soft = K.landtone, o.get('land', .66); K.landtone = lambda x, z: (lambda a, *b: (a * soft, *b))(*lt(x, z))
    terrain(left=o.get('left_slope', (16, .17)), right=o.get('right_slope', (20, .22)), creek_x=lambda Z: np.where(np.asarray(Z, float) < 34, 1e5, 2.2 + 2.2 * np.sin(np.asarray(Z, float) / 17)), far='flat', extra=lambda X, Z: top * (1 - sstep(0, 11, Z - ed(X))) - .5 * sstep(-1, 0, Z - ed(X)) * (Z < 40))
    K.landtone = lt
    if o.get('ridge'): escarpment(o['ridge'], 640, 5)
    for a in o['town']: M2.hill_house(*a)
    stamp_mill(*o.get('mill', (30, 104))); hill_trail(o.get('trail', [(-27, 78), (-41, 88), (-33, 99), (-50, 112), (-42, 126), (-62, 146)]))
    for i in range(70): Z = float(np.exp(r.uniform(np.log(12.6), np.log(24)))); X = r.uniform(-.68, .45) * Z; (stone(X, Z, r.uniform(.05, .24), 300 + i) if abs(X + .33 * Z) > .10 * Z or i % 5 == 0 else None) if Z < ed(X) else None
    for i in range(24): Z = float(np.exp(r.uniform(np.log(13), np.log(26)))); X = r.uniform(-.7, .44) * Z; sage(X, Z, r.uniform(.25, .6), 60 + i) if Z < ed(X) - .3 and abs(X + .33 * Z) > .13 * Z else None
    for i in range(60): Z = float(np.exp(r.uniform(np.log(60), np.log(170)))); sd = -1 if i % 2 else 1; X = (float(K.XL(Z)) - r.uniform(0, 40)) if sd < 0 else float(K.XR(Z)) + r.uniform(0, 30); sage(X, Z, r.uniform(.7, 1.6), 200 + i)
    for i, a in enumerate(o.get('crags', [])): crag(*a, 20 + i)
    return []


def crag(X, Z, w=6., h=4., seed=1):
    """a broken outcrop of bare rock on a slope: many angular blocks piled against each other"""
    def go():
        r = np.random.default_rng(seed); o, s, f = fm(X, Z, -.3); b = []
        for _ in range(26): v = r.uniform(-1, 1); b.append((v * w * .5, r.uniform(0, 1) * h * (1 - abs(v) ** 1.5) * .8, r.uniform(.10, .22) * w))
        for x, y, q in sorted(b, key=lambda p: -p[1]): a = np.sort(r.uniform(0, 6.28, 7)); f([('p', np.stack([x + np.cos(a) * q * .8, y + np.maximum(np.sin(a), -.5) * q * .75], 1))], r.uniform(.10, .34), .7, 74 + r.uniform(-14, 14), 2.6, 1.1, soft=.2, rnd=q * .5)
    add(Z, go)


SCENES = dict(acequia=acequia, bluff_ford=bluff_ford, falls=falls, fish_wharf=fish_wharf, ravine=ravine)
