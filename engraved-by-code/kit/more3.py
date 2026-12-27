"""more3.py: pieces added for the third batch of towns (Laramie, Boise, Carson City, San Antonio, Salt Lake City). Same units and rules as kit.py."""
import numpy as np
import kit as K
from kit import *
import more as MORE
import more2 as M2
from more import ZZ, XX, rect, one, px_shape, _S

_w, _d = K._w, K._d
K.KINDS.update({
    'lime1': (9.0, dict(d=10, h=4.0, rise=.4, front=[_d(1.0, 1.4, 2.9), (3.5, 1.0, 4.5, 2.6), _d(6.4, 1.4, 2.9)], side=_w(2, 6), lside=[(1.6, 1.0, 2.6, 2.6), (6.0, 1.0, 7.0, 2.6)], ff=4.9, style='shingle', pitch=.44, tone=(.10, .36))),
    'lime2': (8.6, dict(d=11, h=7.0, rise=.4, front=[_d(.9, 1.4, 3.0), _d(3.6, 1.4, 3.0), _d(6.3, 1.4, 3.0)] + _w(1.1, 3.8, 6.4, y=4.4, t=6.2, w=1.0), side=_w(2.4, 6.4, y=4.4, t=6.0), lside=_w(1.6, 6.8, y=1.0, t=2.6) + _w(1.6, 6.8, y=4.4, t=6.0), ff=8.0, style='shingle', pitch=.46, cornice=True, tone=(.18, .40))),
    'farm': (8.0, dict(d=7, h=3.0, rise=2.2, front=[_d(3.4, 1.0, 2.2)] + _w(1.1, 5.6, t=2.2), lside=_w(1.4, 4.6, t=2.2), side=_w(1.4, 4.6, t=2.2), awning=2.8, roof='shingle', chimney=(.5, .4, 'stack'), smoke=1.2, tone=(.06, .40)))})
U0 = np.zeros(2)
poly_px = lambda pts, tone, Z, contrast=.3, angle=0, out=1.1, rnd=6, sp=3.2: E.form(U0, 1., [('p', np.asarray(pts, float) * (1, -1))], tone, contrast, angle, sp, out, Z, .3, rnd)


# ------------------------------------------------------------------ Laramie: sheep range
def sheep(X, Z, k=1, seed=1):
    """one sheep side on, head to the left when k = 1: a lumpy pale fleece, dark face and legs"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X - .2, Z, .7); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); c = lambda a, b, r0, r1: cap((a[0] * k, a[1]), (b[0] * k, b[1]), r0, r1)
        for x in (-.25, -.15, .20, .29): f([c((x, .34), (x + r.uniform(-.03, .03), .02), .038, .030)], .74, .2, 80, out=.9)
        a = np.linspace(0, 2 * np.pi, 49)[:-1]; q = 1 + .07 * np.abs(np.sin(a * 5.5 + r.uniform(0, 3))); graze = r.random() < .6
        f([('p', np.stack([.47 * np.cos(a) * q * k, .53 + .255 * np.sin(a) * q], 1))], .05, .58, 40, 3.2, 1.2, soft=.6, rnd=.22)
        for _ in range(9): x, y = r.uniform(-.34, .34), r.uniform(.40, .70); E.line([o + np.array([x * k, y]) * (s, -s), o + np.array([(x + .05) * k, y + .035]) * (s, -s), o + np.array([(x + .10) * k, y]) * (s, -s)], .9, Z, wob=.1)
        if graze: f([c((-.42, .60), (-.60, .22), .088, .055)], .72, .3, 70, out=1.0); f([c((-.44, .52), (-.35, .46), .035, .020)], .6, .2, 0, out=.8)
        else: f([c((-.40, .66), (-.50, .80), .11, .085), c((-.50, .80), (-.68, .74), .078, .052)], .70, .3, 70, out=1.0); f([c((-.46, .84), (-.36, .83), .035, .018)], .6, .2, 0, out=.8)
    add(Z, go)


def dog(X, Z, k=1):
    """a shepherd dog lying down, head up, looking left when k = 1"""
    def go():
        o, s = proj(P(X, Z)), F / Z; gshadow(X - .4, Z, .9); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); c = lambda a, b, r0, r1: cap((a[0] * k, a[1]), (b[0] * k, b[1]), r0, r1)
        f([c((.44, .10), (.78, .06), .06, .03)], .60, .3, 0); f([c((-.24, .20), (.36, .17), .15, .17), c((.30, .12), (.12, .05), .10, .05)], .52, .5, 20, soft=.7, rnd=.14)
        f([c((-.26, .10), (-.58, .04), .055, .040)], .30, .4, 0); f([c((-.26, .24), (-.36, .44), .115, .090)], .20, .5, 60); f([c((-.38, .52), (-.58, .47), .088, .045)], .44, .4, 20); f([c((-.34, .60), (-.30, .70), .04, .012)], .7, .2, 80, out=.9)
    add(Z, go)


def herder(X, Z, k=1):
    """a sheep herder in a long wool coat, both hands on a tall staff"""
    o, s, m = man(X, Z, k, (0, .92), (.02, 1.43), (.07, 1.62), ((.06, .5), (.10, 0)), ((-.06, .5), (-.15, .02)), ((.10, 1.12), (.34, 1.14)), ((.18, 1.18), (.35, 1.26)), top=.54, legs=.40, hat='slouch', hatdark=.36, skin=.10, beard=True, coat=.40, braces=False)
    L_(o, s, [(.40 * k, 0), (.36 * k, .9), (.35 * k, 1.82)], 3.6, Z, wob=.1); E.form(o, s, [('e', (.355 * k, 1.17), .046, .05)], .12, .4, 30, 3, .9, Z, .3)


def roundhouse(X0=2., Z0=88., R_=32., n=11, half=68, h=5.6):
    """a stone roundhouse seen from the turntable side: an arc of tall wooden doors under a low roof"""
    def go():
        t = np.radians(np.linspace(-half, half, n + 1)); p = np.stack([X0 + R_ * np.sin(t), 0 * t, Z0 + R_ * np.cos(t)], 1); T = Z0 + 26; bk = np.stack([X0 + (R_ + 12) * np.sin(t), 0 * t, Z0 + (R_ + 12) * np.cos(t)], 1)
        for i in range(n):
            a, b = p[i], p[i + 1]; L = np.linalg.norm(b - a); U = (b - a) / L; q = [a + UP * h, b + UP * h, (b + bk[i + 1]) / 2 + UP * (h + 2.5), (a + bk[i]) / 2 + UP * (h + 2.5)]
            poly_px(proj(np.array(q)), .16 + .05 * (i % 2), T, .2, 2, 1.1, 20)
            E.face(a, U, UP, rect(L, h), .16 if i > n / 2 else .30, .5, 'u', T * .999, 'shingle', 1.2, holes=[(L * .16, .1, L * .84, 4.5, 'door')]); m = proj(np.array([a + U * L / 2, a + U * L / 2 + UP * 4.4])); E.line(m, 1.6, T * .998, wob=0, white=True)
            if i % 3 == 1: v = proj((a + bk[i]) / 2 + UP * (h + 2.2)); s = F / T; poly_px([v + (-.5 * s, 0), v + (-.4 * s, -1.5 * s), v + (.4 * s, -1.5 * s), v + (.5 * s, 0)], .5, T * .998, .2, 88, 1.0)
    add(Z0 + 26, go)


def brick_stack(X, Z, h=19, w=1.5, smoke=1.):
    """a tall tapered masonry mill stack with a plain cap"""
    def go():
        o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z, soft=.2), **q}); f([('p', [(-w, 0), (-w * .62, h), (w * .62, h), (w, 0)])], .36, .55, 2, 2.8, 1.2, rnd=1.2); f([('p', [(-w * .8, h - .2), (-w * .8, h + .7), (w * .8, h + .7), (w * .8, h - .2)])], .3, .5, 2, out=1.1)
        if smoke:
            u = np.linspace(0, 1, 40); r = np.random.default_rng(3); cx, cy = 12 * smoke * u ** 1.2, h + 1.2 + 4.6 * u ** .7 + .4 * np.sin(u * 14); wd = .6 + 1.6 * u
            for k in np.linspace(-1, 1, 6): L_(o, s, np.stack([cx + .3 * np.sin(u * 21 + k * 3), cy + k * wd], 1)[: int(r.integers(20, 38))], 1.0, Z, wob=.3, taper=(.1, .7))
    add(Z, go)


# ------------------------------------------------------------------ Boise: orchard and ditch
def apple_tree(X, Z, h=3.8, seed=1, fruit=True):
    """a small round apple tree: short forked trunk, low crown of leaf masses, apples showing pale"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X - .4, Z, h * .55); E.form(o, s, [cap((0, 0), (.04, h * .30), h * .036, h * .026), cap((.04, h * .27), (-h * .20, h * .56), h * .022, h * .010), cap((.04, h * .27), (h * .20, h * .58), h * .022, h * .010), cap((.04, h * .28), (h * .02, h * .66), h * .018, h * .008)], .50, .5, 86, 2.6, 1.1, Z, .5); m = []
        while len(m) < 30:
            x, y = r.uniform(-1, 1, 2)
            if x * x + y * y < 1: m.append((x * .40 * h, h * (.66 + .27 * y)))
        for x, y in sorted(m, key=lambda q: -q[1]):
            R_ = h * r.uniform(.070, .110); a = np.linspace(0, 2 * np.pi, 49)[:-1]; q = R_ * (.84 + .26 * np.abs(np.sin(a * 3.5 + r.uniform(0, 3)))); E.form(o, s, [('p', np.stack([x + q * np.cos(a) * 1.15, y + q * np.sin(a) * .9], 1))], .32, .70, 30 + r.uniform(-12, 12), 2.5, .8, Z, .5, R_ * .9)
        if fruit:
            for x, y in m[::2]: x, y = x + r.uniform(-.1, .1), y + r.uniform(-.12, .06); E.form(o, s, [('e', (x, y), .062, .058)], .02, .35, 40, 3, 1.2, Z, .1, .05)
    add(Z, go)


def ditch(x=0.8, z0=11., z1=90., w=1.3, gate=None):
    """an open earthen ditch running away from us, with uneven banks and grass; gate: distance of a small wooden sluice gate"""
    def go():
        zz = np.geomspace(z0, z1, 70); a, b = x - w / 2 + .10 * nz(zz * 0 + 7, zz, 6), x + w / 2 + .10 * nz(zz * 0 + 57, zz, 7); g = lambda e, y: proj(np.stack([e, 0 * zz + y, zz], 1)); B0 = (0, 0, W, H); q = np.concatenate([g(a, 0), g(b, 0)[::-1]]); bb = E.box(q)
        X, Y = E.grid(bb); m = E.polymask([q], bb); E.put(bb, m, E.rule(bb, Y, np.clip(.26 + .10 * E.n_long[E.sl(bb)], .1, .5), 3.4, .25, .3))
        q2 = np.concatenate([g(a, 0), g(a + .30, -.22)[::-1]]); bb = E.box(q2); X, Y = E.grid(bb); E.put(bb, E.polymask([q2], bb), E.rule(bb, X + .3 * Y, np.full(X.shape, .55, np.float32), 3.4, .3, .2))
        E.line(g(a, 0), 2.0,  wob=.4, taper=(0, .8)); E.line(g(b, 0), 1.6,  wob=.4, taper=(0, .8))
    add(z1, go); r = np.random.default_rng(int(abs(x) * 10) + 40)
    for i in range(30): z = float(np.exp(r.uniform(np.log(13), np.log(48)))); sd = 1 if i % 2 else -1; tuft(x + sd * (w / 2 + r.uniform(.05, .35)), z, r.uniform(.12, .34), 900 + i)
    if gate:
        def gt():
            z = gate
            for v in (x - w / 2 - .12, x + w / 2 + .12): E.line(proj([[v, -.1, z], [v, 1.35, z]]), .15 * F / z, z, wob=.05, taper=(0, .01))
            E.face(np.array([x - w / 2 - .3, 1.12, z]), XX, UP, rect(w + .6, .16), .3, .2, 'u', z, 'board', 1.2); E.face(np.array([x - w / 2, .02, z]), XX, UP, rect(w, .62), .22, .16, 'v', z, 'board', 1.2); E.line(proj([[x, .5, z - .02], [x, 1.5, z - .02]]), .09 * F / z, z, wob=0, taper=(0, .01))
        add(gate, gt)


def cottonwoods(z=120, x0=-20, x1=40, n=9, seed=4):
    r = np.random.default_rng(seed)
    for i in range(n): MORE.leafy(x0 + (x1 - x0) * (i + r.uniform(.2, .8)) / n, z + r.uniform(-8, 12), r.uniform(8, 12), 60 + i)


def apple_picker(X, Z, k=1):
    """a woman in a long skirt and apron standing low on a leaning wooden ladder, one arm up to an apple"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); up = .42; u = lambda x, y: (x * k, y + up); gshadow(X, Z, 1.2); lad = lambda t, off: np.array([(off + .10 + .62 * t) * k, 3.0 * t])
    for off in (-.02, .34): f([cap(tuple(lad(0, off)), tuple(lad(1, off - .04)), .034, .030)], .14, .5, 80, 3, 1.1)
    for t in np.linspace(.12, .92, 8): L_(o, s, [lad(t, -.02), lad(t, .32)], 3.0, Z)
    f([cap(u(.06, .10), u(.05, -.02), .05, .05), cap(u(.05, -.01), u(.17, -.02), .045, .03)], .74, .3, 15, 2.8, 1.0, soft=.4)
    f([('p', [u(-.11, .98), u(-.22, .56), u(-.33, .10), u(-.20, .04), u(.18, .05), u(.24, .12), u(.17, .58), u(.12, .98)])], .46, .55, 84, 3, 1.1, soft=1, rnd=.22)
    f([('p', [u(.02, .98), (0.0 * k, .52 + up), u(.02, .20), u(.20, .20), u(.17, .58), u(.13, .98)])], .02, .25, 84, 3, 1.1, soft=.6)
    f([cap(u(.10, 1.32), u(.30, 1.16), .052, .046), cap(u(.30, 1.16), u(.46, 1.24), .044, .034)], .34, .4, 20, 3, 1.0); f([('p', [u(-.13, .95), u(-.16, 1.20), u(-.11, 1.36), u(.02, 1.42), u(.13, 1.35), u(.14, 1.18), u(.13, .95)])], .10, .55, 70, 3, 1.1, soft=1, rnd=.13)
    f([cap(u(.04, 1.36), u(.05, 1.44), .045, .045)], .3, .3, 40, out=.8); head(E, o, s, u(.07, 1.55), 10 * k, k, Z, 'none', False, .5, .08); f([('p', [u(-.10, 1.40), u(-.10, 1.58), u(-.03, 1.70), u(.09, 1.72), u(.18, 1.64), u(.13, 1.61), u(.03, 1.57), u(-.01, 1.44)])], .08, .5, 40, 3, 1.1, soft=.5)
    f([cap(u(.03, 1.34), u(.20, 1.52), .056, .048), cap(u(.20, 1.52), u(.30, 1.82), .045, .034)], .08, .6, 60, 3, 1.1); f([('e', u(.31, 1.86), .04, .045)], .1, .3, 30, out=.9); f([('e', u(.33, 1.95), .06, .056)], .03, .4, 40, 3, 1.3, soft=.1)


def basket_boy(X, Z, k=1):
    """a boy carrying a round wicker basket of apples in both arms"""
    o, s, m = man(X, Z, k, (0, .74), (-.03, 1.13), (.0, 1.31), ((.06, .42), (.12, 0)), ((-.06, .42), (-.18, .03)), ((.04, .92), (.20, .82)), ((.10, .94), (.22, .84)), **_S(top=.10, legs=.58, hat='cap', hatdark=.62, tilt=2)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([('p', [(.10 * k, .98), (.52 * k, .98), (.46 * k, .72), (.16 * k, .72)])], .30, .5, 20, 2.8, 1.3, soft=.4); [L_(o, s, [(.13 * k, y), (.49 * k, y)], 1.0, Z) for y in (.80, .88)]
    for x, y in ((.19, 1.00), (.30, 1.03), (.41, 1.00)): f([('e', (x * k, y), .062, .056)], .03, .4, 40, 3, 1.2, soft=.1)
    f([('e', (.17 * k, .84), .046, .040)], .12, .4, 30, 3, .9, soft=.3)


def horse_soldier(X, Z, k=-1):
    """a Union soldier on foot leading one saddled horse; k = the way he faces"""
    zb = Z + .3; o, s = proj(P(X - 1.7 * k, zb)), F / zb; gshadow(X - 1.7 * k, zb, 1.9); beast(o, s, zb, .42, 'horse', -k); E.form(o, s, [('p', [(-.30, 1.36), (-.26, 1.52), (0, 1.44), (.26, 1.52), (.30, 1.36), (.16, 1.0), (-.16, 1.0)])], .72, .4, 60, 2.6, 1.2, zb, .5); L_(o, s, [(.02, 1.05), (.02, .74)], 2.6, zb); E.form(o, s, [('e', (.02, .68), .07, .06)], .2, .2, 0, 3, 1.3, zb, .2)
    ho, hs, m = man(X, Z, k, (0, .92), (0, 1.45), (.03, 1.65), ((.12, .5), (.18, 0)), ((-.10, .5), (-.26, .03)), ((-.12, 1.13), (-.28, 1.18)), ((.12, 1.13), (.16, .90)), top=.70, legs=.18, hat='cap', hatdark=.8, skin=.10, coat=.14, braces=False)
    L_(ho, hs, [(-.15 * k, 1.38), (.12 * k, .96)], 2.0, Z, white=True); q = proj(P(X, Z)); a, b = q + np.array([-.28 * k * hs, -1.18 * hs]), o + np.array([1.20 * k * s, -1.42 * s]); E.line([a, (a + b) / 2 + (0, 7), b], 1.5, Z, wob=0, taper=(0, .01))


# ------------------------------------------------------------------ Carson City: lumber flume
def flume(A=(-52., 19., 150.), B=(-3.1, 1.55, 19.2), n=22):
    """a V-shaped plank flume on uneven trestles, coming down from the hills at the left and ending near us, one squared timber riding out of it"""
    A, B = np.array(A), np.array(B); at = lambda t: A + (B - A) * t; Zs = np.geomspace(A[2], B[2], n * 3); t = (A[2] - Zs) / (A[2] - B[2]); c = np.stack([at(v) for v in t]); c[:, 1] += 1.0 * np.sin(np.pi * t) ** 2; r = np.random.default_rng(9)
    lo, nr, fr = c, c + (.55, .62, 0), c + (-.55, .62, 0)
    for u in np.arange(.015, .97, .052):
        i = int(u * 1000); p = at(1 - u) + (0, 1.0 * np.sin(np.pi * u) ** 2, 0); z = p[2]; w = max(1.3, .115 * F / z)
        def leg(p=p, z=z, w=w, i=i):
            for sd in (-1, 1): b = p[0] + sd * (.42 + .16 * max(p[1] - gy(p[0], z), 0) + r.uniform(-.05, .1)); E.line(proj([[p[0] + sd * .34, p[1] + .12, z], [b, gy(b, z) - .05, z]]), w, z, wob=.15, taper=(0, .01))
            hh = p[1] - gy(p[0], z); E.line(proj([[p[0] - .62, p[1] + .05, z], [p[0] + .62, p[1] + .05, z]]), w, z, wob=.05, taper=(0, .01))
            if hh > 2: y = p[1] - hh * .5; k = .42 + .16 * hh * .5; E.line(proj([[p[0] - k, y, z], [p[0] + k, y, z]]), w * .7, z, wob=.1); E.line(proj([[p[0] - .36, p[1], z], [p[0] + k, y, z]]), w * .5, z, wob=.1); E.line(proj([[p[0] + .36, p[1], z], [p[0] - k, y, z]]), w * .5, z, wob=.1)
        add(z + .02, leg)
    def trough():
        T = 20.5; poly_px(np.concatenate([proj(nr), proj(fr)[::-1]]), .10, T, .2, 0, 1.2); q = proj(c + (0, .40, 0)); E.line(q + (-1.5, 0), 1.0, T, wob=.3); E.line(q + (2.5, 1), .9, T, wob=.3)
        poly_px(np.concatenate([proj(lo), proj(nr)[::-1]]), .34, T, .25, 60, 1.5, sp=3.0)
        for v in (.33, .67): E.line(proj(lo + (nr - lo) * v), 1.0, T, wob=.05)
        for i in range(1, n * 3, 2): E.line(proj([lo[i], nr[i]]), max(.8, .05 * F / c[i][2]), T, wob=0, taper=(0, .01))
        e = proj([fr[-1], lo[-1], nr[-1]]); poly_px(e, .78, T, .1, 70, 1.6)
    add(20.5, trough)
    def beam(): d = (A - B) / np.linalg.norm(A - B); O = B + (-.17, .30, 0) - d * 1.5; U = np.array([1., 0, 0]); E.face(O + U * .34, d, UP, rect(4.6, .30), .22, .12, 'u', 19.0, 'board', 1.4); E.face(O + UP * .30, d, U, rect(4.6, .34), .04, .2, 'u', 19.0, 'board', 1.2); E.face(O, U, UP, [(0, 0), (.33, .01), (.34, .29), (.01, .30)], .10, .12, 'v', 18.9, 'board', 1.5)
    add(18.9, beam)


def cordwood(X, Z, w=2.6, h=1.25, seed=2):
    """a rick of split firewood, cut ends toward us: wedges, halves and rounds, none the same"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X - w * .3, Z, w * .8); E.face(np.array([X - w / 2, 0, Z]), XX, UP, [(0, 0), (w, 0), (w - .05, h * .92), (w * .5, h), (.06, h * .9)], .86, .3, 'u', Z, 'canvas', 1.2); y = .02
        while y < h - .12:
            x = -w / 2 + .1 + r.uniform(0, .08); hh = r.uniform(.15, .19)
            while x < w / 2 - .06:
                a = r.uniform(.10, .15); kd = int(r.integers(3)); q = [(-a, 0), (a, .01), (a * .8, hh * .7), (0, hh), (-a * .85, hh * .65)] if kd == 0 else [(-a, .01), (a, 0), (r.uniform(-.3, .3) * a, hh)] if kd == 1 else [(-a, hh), (a, hh * .97), (a * .7, hh * .35), (0, 0), (-a * .7, hh * .3)]
                E.form(o, s, [('p', [(x + p[0], y + p[1]) for p in q])], .05, .35, r.uniform(20, 70), 3, 1.1, Z, .2, .06); x += a * 2 + .02
            y += hh + .01
    add(Z, go)


def wood_stacker(X, Z, k=1):
    """a yard hand laying one short split of wood on a rick in front of him"""
    o, s, m = man(X, Z, k, (0, .89), (.17, 1.36), (.28, 1.53), ((.16, .50), (.14, 0)), ((-.14, .50), (-.30, .02)), ((.28, 1.06), (.54, 1.12)), ((.36, 1.10), (.60, 1.20)), **_S(top=.08, legs=.60, hat='cap', hatdark=.62, tilt=-8)); E.form(o, s, [('p', [(.44 * k, 1.16), (.98 * k, 1.26), (.99 * k, 1.40), (.45 * k, 1.29)])], .08, .5, 8, 3, 1.3, Z, .2); E.form(o, s, [('e', (.56 * k, 1.17), .048, .042)], .12, .4, 30, 3, .9, Z, .3)


def flume_hand(X, Z, k=1):
    """a lumber worker guiding a timber with a long pike pole"""
    o, s, m = man(X, Z, k, (0, .90), (.10, 1.41), (.18, 1.60), ((.22, .50), (.32, 0)), ((-.14, .52), (-.34, .02)), ((.10, 1.12), (.36, 1.20)), ((.30, 1.20), (.60, 1.36)), **_S(top=.10, legs=.62, hatdark=.36, beard=True, tilt=-2))
    L_(o, s, [(-.42 * k, .86), (2.10 * k, 1.98)], 4.0, Z); L_(o, s, [(2.06 * k, 1.96), (2.24 * k, 2.04)], 2.0, Z)
    for q in ((.36, 1.20), (.61, 1.32)): E.form(o, s, [('e', (q[0] * k, q[1]), .046, .042)], .12, .4, 30, 3, .9, Z, .3)


# ------------------------------------------------------------------ San Antonio: Main Plaza
def cathedral(X=4., Z=118.):
    """San Fernando as it stood in the 1870s: a Gothic limestone front, the right-hand tower finished, the left one stopped short at roof height with a rough top"""
    def go():
        T = Z; O = lambda x, y=-.2: np.array([X + x, y, Z]); o, s = proj([X, 0, Z]), F / Z; r = np.random.default_rng(5); arch = lambda x, y, w, h, t=.86, Z_=T * .99: E.form(o, s, [('p', [(x - w / 2, y), (x - w / 2, y + h * .62), (x - w * .30, y + h * .86), (x, y + h), (x + w * .30, y + h * .86), (x + w / 2, y + h * .62), (x + w / 2, y)])], t, .1, 88, 2.8, 1.2, Z_, .1)
        E.face(O(-4.6), XX, UP, [(0, 0), (9.2, 0), (9.2, 10.4), (4.6, 14.2), (0, 10.4)], .10, .62, 'u', T, 'shingle', 1.4)
        for x, w, h in ((0, 2.6, 5.2), (-3.0, 1.5, 3.8), (3.0, 1.5, 3.8)): arch(x, 0, w, h)
        arch(0, 6.6, 1.9, 4.2); [L_(o, s, [(x, 6.6), (x, 9.8)], 1.0, T * .98, white=True) for x in (-.32, .32)]; L_(o, s, [(-4.6, 6.0), (4.6, 6.0)], 1.6, T * .98)
        tw = lambda x, h, t: (E.face(O(x) - (0, 0, .5), XX, UP, [(0, 0), (4.4, 0), (4.4, h), (0, h)], t, .62, 'u', T * .985, 'shingle', 1.4), [E.face(O(x + u) - (0, 0, .9), XX, UP, rect(.6, h - .8), .04, .7, 'u', T * .98, 'shingle', 1.0) for u in (-.1, 3.9)])
        tw(4.7, 18.2, .16); arch(6.9, 1.6, 1.2, 3.0, Z_=T * .97); arch(6.9, 7.4, 1.2, 3.0, Z_=T * .97); [arch(x, 13.0, .95, 3.5, Z_=T * .97) for x in (6.1, 7.7)]
        for y in (6.0, 12.0, 17.2): L_(o, s, [(4.5, y), (9.3, y)], 1.8, T * .97)
        for x in (4.7, 5.9, 7.1, 8.3): E.face(O(x, 18.0) - (0, 0, .6), XX, UP, rect(.8, .8), .10, .5, 'u', T * .97, 'shingle', 1.1)
        for x in (4.7, 9.1): E.form(o, s, [('p', [(x - .35, 18.0), (x, 20.4), (x + .35, 18.0)])], .3, .3, 80, 3, 1.1, T * .965, .1)
        top = [(4.4 - 4.4 * u, 10.6 + (.9 if j % 2 else 0) * (1 - u) + r.uniform(-.2, .2)) for j, u in enumerate(np.linspace(0, 1, 8))]; E.face(O(-9.1) - (0, 0, .5), XX, UP, [(0, 0), (4.4, 0)] + top, .20, .62, 'u', T * .985, 'shingle', 1.4); arch(-6.9, 1.6, 1.2, 3.0, Z_=T * .97); arch(-6.9, 6.8, 1.2, 2.8, Z_=T * .97); L_(o, s, [(-9.1, 6.0), (-4.7, 6.0)], 1.6, T * .97)
        L_(o, s, [(0, 14.2), (0, 16.4)], 2.0, T * .98); L_(o, s, [(-.6, 15.6), (.6, 15.6)], 1.8, T * .98)
    add(Z, go)


def market_stand(X, Z, w=3.4):
    """a rough trestle table with melons and baskets of peppers under a small canvas awning on poles"""
    def go():
        o, s = proj(P(X, Z)), F / Z; r = np.random.default_rng(4); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); shadow([(X - w / 2, 0, Z), (X + w / 2 + .5, 0, Z), (X + w / 2 + .7, 0, Z + 1.4), (X - w / 2, 0, Z + 1.4)], Z * .99, .55)
        for x in (-w / 2, w / 2): L_(o, s, [(x, 0), (x * .99, 2.55)], 4.4, Z)
        f([('p', [(-w / 2 - .25, 2.42), (-w / 2 + .1, 3.0), (0, 2.94), (w / 2 - .1, 3.02), (w / 2 + .25, 2.44), (w * .22, 2.36), (0, 2.42), (-w * .24, 2.35)])], .05, .4, 86, 3.2, 1.3, soft=.5)
        for x in (-w / 2 + .35, w / 2 - .35): L_(o, s, [(x - .22, 0), (x, .80), (x + .22, 0)], 3.6, Z)
        f([('p', rect(w / 2 - .12, .88, -w / 2 + .12, .78))], .14, .3, 0, soft=.1)
        for x, a, b in ((-1.15, .19, .14), (-.78, .17, .15), (-.96, .16, .13)): yy = .88 + b + (.22 if x == -.96 else 0); f([('e', (x, yy), a, b)], .22, .6, 86, 2.8, 1.2, soft=.5); L_(o, s, [(x - .03, yy + b), (x, yy), (x - .02, yy - b)], .9, Z)
        for x in (.05, .95): f([('p', [(x - .30, 1.14), (x + .30, 1.14), (x + .23, .88), (x - .23, .88)])], .34, .4, 14, 2.6, 1.2, soft=.3); [f([cap((x + r.uniform(-.2, .2), 1.15), (x + r.uniform(-.24, .24), 1.25), .045, .018)], .46, .4, 40, out=1.0) for _ in range(8)]
        f([('p', [(1.35, 0), (1.30, .34), (1.82, .34), (1.77, 0)])], .28, .5, 14, 2.6, 1.2, soft=.3)
    add(Z, go)


def ox_cart(X, Z, k=1):
    """a cart driver with one hand on the rail of a heavy two-wheeled ox cart loaded with dry hay; the oxen point the way k says"""
    zb = Z + .5; cx = X + 2.05 * k; o, s = proj(P(cx, zb)), F / zb; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=zb), **q}); u = lambda x, y: (x * k, y); r = np.random.default_rng(6)
    shadow([P(cx - 1.6, zb), P(cx + 1.8, zb), P(cx + 2.2, zb + .7), P(cx - 1.2, zb + .7)], zb * .995, .5)
    for dx, zz, d in ((3.30, zb + .9, .62), (3.0, zb, .24)): oo = proj(P(cx + dx * k, zz)); gshadow(cx + dx * k, zz, 1.9); beast(oo, F / zz * 1.06, zz, d, 'steer', -k)
    f([cap(u(3.72, 1.40), u(4.06, 1.44), .08, .07)], .5, .4, 10); L_(o, s, [u(.9, .86), u(3.8, 1.30)], 4.0, zb)
    a = np.linspace(0, np.pi, 26); q = 1 + .05 * np.abs(np.sin(a * 7)); f([('p', [u(-1.28, 1.05)] + [u(-x, y) for x, y in zip(1.42 * np.cos(a) * q, 1.22 + 1.18 * np.sin(a) ** .8 * q)] + [u(1.28, 1.05)])], .10, .55, 62, 3, 1.3, soft=1, rnd=.5)
    for _ in range(46): x, y = r.uniform(-1.1, 1.1), r.uniform(1.25, 2.2); t = r.uniform(.4, 1.6); (abs(x) / 1.3) ** 2 + ((y - 1.2) / 1.15) ** 2 < .9 and L_(o, s, [u(x, y), u(x + .2 * np.cos(t), y - .2 * np.sin(t))], 1.1, zb, taper=(.2, .5))
    f([('p', [u(-1.35, .84), u(1.35, .84), u(1.35, 1.02), u(-1.35, 1.02)])], .40, .3, 0, 2.8, 1.2, soft=.1)
    for x in (-1.22, -.62, .62, 1.22): f([cap(u(x, .95), u(x * 1.04, 1.86), .036, .030)], .30, .4, 86, 3, 1.1)
    f([cap(u(-1.30, 1.52), u(1.30, 1.50), .035, .033)], .20, .4, 2, 3, 1.1)
    a = np.linspace(0, 2 * np.pi, 41)[:-1]; w = 1 + .018 * np.sin(a * 2 + 1) + .014 * np.sin(a * 3) + .010 * np.sin(a * 7); R_ = .72; f([('p', np.stack([R_ * w * np.cos(a), .72 + R_ * w * np.sin(a)], 1))], .26, .5, 84, 3, 1.7, soft=.2, rnd=.2)
    for x in (-.30, .27): h = np.sqrt(R_ ** 2 - x ** 2) * .96; L_(o, s, [(x, .72 - h), (x + .015, .72 + h)], 1.8, zb)
    for y in (.44, 1.02): f([('p', [(-.48, y - .05), (.50, y - .04), (.48, y + .05), (-.47, y + .04)])], .12, .3, 0, 3, 1.0, soft=.1)
    f([('p', [(-.11, .64), (.10, .63), (.12, .80), (-.09, .81)])], .7, .2, 20, out=1.2, soft=.2)
    man(X, Z, k, (0, .91), (0, 1.43), (.03, 1.62), ((.06, .5), (.10, 0)), ((-.07, .5), (-.17, .02)), ((-.10, 1.14), (.02, .92)), ((.26, 1.26), (.66, 1.40)), **_S(top=.05, legs=.46, hatdark=.10, beard=True, braces=False))


# ------------------------------------------------------------------ Salt Lake City
def tabernacle(X=26., Z=165., w=66., h=24.):
    """the Tabernacle side on: a long smooth turtle-back shingle roof on a row of plain sandstone piers"""
    def go():
        o, s = proj([X, 0, Z]), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); E.face(np.array([X - w * .46, -.2, Z]), XX, UP, rect(w * .92, 7.4), .52, .4, 'u', Z, 'canvas', 1.0)
        n = 15
        for i in range(n): x = -w * .46 + w * .92 * (i + .5) / n; E.face(np.array([X + x - .75, -.2, Z - .4]), XX, UP, rect(1.5, 7.2), .06, .5, 'u', Z * .995, 'shingle', 1.0)
        a = np.linspace(0, np.pi, 60); rf = np.stack([w / 2 * np.sign(np.cos(a)) * np.abs(np.cos(a)) ** .80, 6.6 + (h - 6.6) * np.sin(a) ** .86], 1); f([('p', list(map(tuple, rf)) + [(-w / 2 - .4, 6.2), (w / 2 + .4, 6.2)])], .14, .55, 4, 3.0, 1.5, soft=.4, rnd=11)
        for v in np.linspace(.16, .84, 6): L_(o, s, [(x * (1 - .10 * v), 6.6 + (y - 6.6) * v) for x, y in rf[4:-4]], .8, Z * .99, wob=.2, taper=(.1, .2))
        L_(o, s, [(-w / 2 - .5, 6.4), (w / 2 + .5, 6.4)], 2.4, Z * .99)
    add(Z, go)


def poplar(X, Z, h=12, seed=1):
    """a tall thin Lombardy poplar: feathered upright boughs"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, h * .15); L_(o, s, [(0, 0), (.03 * h * .1, h * .9)], max(1.6, .022 * h * s), Z, taper=(0, .8)); n = int(np.clip(h * s / 4, 24, 70))
        for i in range(n): t = (i + r.random()) / n; y = h * (.12 + .84 * (1 - t)); wd = h * .085 * np.sin(np.pi * np.clip(.12 + .80 * t, 0, 1)) ** .7; x = r.uniform(-1, 1) * wd; l = h * r.uniform(.05, .09); E.form(o, s, [('p', [(x - l * .22, y - l * .5), (x - l * .20, y + l * .3), (x + l * .02, y + l * .9), (x + l * .22, y + l * .25), (x + l * .18, y - l * .5)])], .40, .65, 84, 2.6, .8, Z, .5, l * .3)
    add(Z, go)


def garden_wall(x=-9.6, z0=22., L=26., h=1.7):
    """a plastered garden wall along the street, fruit trees looking over it"""
    def go(): Zc = z0 + 2; r = np.random.default_rng(8); K.plaster(np.array([x, -.1, z0]), ZZ, UP, [(0, 0), (L, 0)] + [(L - L * u, h + r.normal(0, .035)) for u in np.linspace(0, 1, 14)], .22, Zc, [(9.0, .1, 10.1, 1.5, 'door')]); E.face(np.array([x - .22, h, z0]), ZZ, np.array([1., 0, 0]), rect(L, .5), .04, .3, 'u', Zc, 'canvas', 1.3); K.plaster(np.array([x - 12, -.1, z0]), XX, UP, rect(12, h), .10, Zc)
    add(z0 + 2, go)


def hay_wagon(X, Z):
    """a light hay wagon behind one pair of horses, side on, going left, the farmer sitting up in front with the reins"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k}); shadow([P(X - 4.6, Z), P(X + 3.2, Z), P(X + 3.8, Z + .7), P(X - 4, Z + .7)], Z * .995, .5); r = np.random.default_rng(4)
    for hx, dk in ((-3.05, .60), (-2.75, .30)): beast(o + np.array([hx, 0]) * s, s, Z, dk)
    L_(o, s, [(-2.4, 1.0), (.2, .85)], 2.4, Z); a = np.linspace(0, np.pi, 24); q = 1 + .05 * np.abs(np.sin(a * 6)); f([('p', [(3.1, 1.3)] + [(1.75 + x, y) for x, y in zip(1.55 * np.cos(a) * q, 1.4 + 1.15 * np.sin(a) ** .7 * q)] + [(.2, 1.3)])], .10, .55, 60, 3, 1.3, soft=1, rnd=.5)
    for _ in range(30): x, y = r.uniform(.6, 2.9), r.uniform(1.4, 2.3); L_(o, s, [(x, y), (x + r.uniform(-.1, .2), y - .18)], 1.0, Z, taper=(.2, .5))
    f([('p', [(-.4, 1.0), (3.2, 1.0), (3.3, 1.35), (-.45, 1.35)])], .34, .4, 0, 2.8, 1.3, soft=.2)
    for cx, q_ in ((.35, .52), (2.5, .64)):
        c = np.array([cx, q_]); a = np.linspace(0, 2 * np.pi, 24); w = q_ * (1 + .03 * np.sin(a * 2 + cx)); [L_(o, s, np.stack([cx + v * w * np.cos(a), q_ + v * w * np.sin(a)], 1), 2.0 if v == 1 else 1.0, Z, k=40) for v in (1, .84)]
        for t in np.linspace(0, np.pi, 6)[:-1]: L_(o, s, [c + .85 * q_ * np.array([np.cos(t), np.sin(t)]), c - .85 * q_ * np.array([np.cos(t), np.sin(t)])], 1.4, Z)
    f([cap((-.05, 1.50), (-.42, 1.46), .10, .08), cap((-.42, 1.46), (-.46, 1.12), .07, .06)], .6, .4, 60); f([('p', [(-.17, 1.40), (-.19, 1.78), (-.10, 2.02), (.04, 2.04), (.15, 1.92), (.15, 1.40)])], .10, .6, 74, soft=1, rnd=.15); f([cap((.0, 1.92), (-.20, 1.68), .06, .05), cap((-.20, 1.68), (-.44, 1.70), .045, .035)], .14, .5, 20); head(E, o, s, (-.04, 2.20), 0, -1, Z, 'slouch', True, .4, .12); L_(o, s, [(-.46, 1.70), (-2.0, 1.42), (-3.5, 1.42)], 1.1, Z)


K.POSES.update({
    'herder': ([(-.38, .48, 1.86)], one(herder)), 'apple_picker': ([(-.40, .60, 2.45)], one(apple_picker)), 'basket_boy': ([(-.32, .54, 1.54)], one(basket_boy)), 'horse_soldier': ([(-2.9, .40, 1.92)], one(horse_soldier)),
    'wood_stacker': ([(-.45, .98, 1.78)], one(wood_stacker)), 'flume_hand': ([(-.50, .70, 1.86)], one(flume_hand)), 'cart_driver': ([(-.36, .62, 1.86)], one(ox_cart))})
K.FAR.update({'hay_wagon': hay_wagon})
