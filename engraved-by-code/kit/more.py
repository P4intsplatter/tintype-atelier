"""more.py: pieces added for the first batch of towns (Dodge City, Fort Laramie, Santa Fe, Cheyenne, Prescott). Loaded by scenes.py after kit.py.
Same units and rules as kit.py: metres, X right, Z away; add(z, draw) paints far things first."""
import numpy as np
import kit as K
from kit import *

ZZ, XX = np.array([0, 0, 1.]), np.array([1., 0, 0])
rect = lambda a, b, c=0, d=0: [(c, d), (a, d), (a, b), (c, b)]
def px_shape(pts, tone, Z, contrast=.2, angle=78, out=1.0, rnd=12): E.form(np.zeros(2), 1., [('p', np.asarray(pts, float) * (1, -1))], tone, contrast, angle, 3.6, out, Z, .3, rnd)      # a far shape given in picture pixels


# ------------------------------------------------------------------ far land
def butte(cx=700, top=88, w=300):
    """Thumb Butte: broad wooded slopes rising to one blunt, crooked rock knob"""
    def go():
        b = K.G.HY - 40; px_shape([(cx - w, b), (cx - w * .66, b - 16), (cx - w * .34, top + 46), (cx - 52, top + 26), (cx + 34, top + 24), (cx + w * .30, top + 44), (cx + w * .62, b - 18), (cx + w, b)], .16, 690, .35, 58, 1.1, 40)
        px_shape([(cx - 40, top + 30), (cx - 33, top + 13), (cx - 25, top + 9), (cx - 18, top + 1), (cx - 3, top - 2), (cx + 7, top + 3), (cx + 13, top + 14), (cx + 24, top + 18), (cx + 31, top + 30)], .24, 689, .6, 80, 1.3, 9)
        for x, y in ((-20, 6), (-7, 3), (4, 8)): E.line([(cx + x, top + y), (cx + x + 2, top + 26)], 1.5, 688, wob=.8, taper=(.2, .5))
        r = np.random.default_rng(6)
        for _ in range(70): x = r.uniform(-.72, .72) * w; y = top + 34 + abs(x) / w * 62 + r.uniform(2, 22); E.line([(cx + x, y), (cx + x + r.uniform(-1, 1), y - r.uniform(5, 9))], 2.6, 687, wob=.1, taper=(.01, .8))
    add(690, go)


def ridge(pts, tone=.10, Z=640):
    """a far mountain ridge: points in picture pixels, height above the horizon"""
    def go():
        x, y = np.array(pts, float).T; u = np.linspace(x[0], x[-1], 220); r = np.random.default_rng(12); n = sum(np.interp(u, np.linspace(x[0], x[-1], m), r.normal(0, a, m)) for m, a in ((30, 3.), (90, 1.3))); h = np.maximum(np.interp(u, x, y) + n, 0)
        px_shape(np.concatenate([np.stack([u, K.G.HY - h], 1), [(x[-1], K.G.HY + 4), (x[0], K.G.HY + 4)]]), tone, Z, .4, 58, 1.1, 24)
        for i in range(8, 212, 7):
            if h[i] > 20: d = 1 if n[i] > 0 else -1; L = h[i] * r.uniform(.3, .6); E.line([(u[i], K.G.HY - h[i] + 2), (u[i] + d * L * .5, K.G.HY - h[i] + L * .5), (u[i] + d * L * .6, K.G.HY - h[i] + L)], 1.3, Z * .99, wob=.8, taper=(.1, .7))
    add(Z, go)


def low_hill(x0, x1, h, Z=520):
    u = np.linspace(0, 1, 40); add(Z, lambda: px_shape(np.concatenate([np.stack([x0 + (x1 - x0) * u, K.G.HY - h * np.sin(np.pi * u) ** .8 * (1 + .06 * np.sin(u * 17))], 1), [(x1, K.G.HY + 3), (x0, K.G.HY + 3)]]), .13, Z, .3, 12, 1.1, 20))


def river_strip(x0, x1, y=9): add(740, lambda: px_shape([(x0, K.G.HY + y), (x1, K.G.HY + y - 2), (x1, K.G.HY + y + 2), (x0, K.G.HY + y + 6)], 0, 600, 0, 0, 1.0))


def leafy(X, Z, h=9, seed=1, spread=.36):
    """a broadleaf tree: forked trunk, round crown of many small scalloped leaf masses, sky showing between some"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, h * .5); E.form(o, s, [cap((0, 0), (.1, h * .42), h * .026, h * .017), cap((.1, h * .38), (-h * .13, h * .64), h * .016, h * .008), cap((.1, h * .38), (h * .15, h * .68), h * .016, h * .008), cap((.1, h * .40), (h * .02, h * .75), h * .014, h * .007)], .55, .4, 86, 2.6, 1.1, Z, .5)
        m = []
        while len(m) < 34:
            x, y = r.uniform(-1, 1, 2)
            if x * x + y * y < 1: m.append((x * spread * h, h * (.68 + .25 * y)))
        for x, y in sorted(m, key=lambda q: -q[1]):
            R_ = h * r.uniform(.055, .095); a = np.linspace(0, 2 * np.pi, 49)[:-1]; q = R_ * (.86 + .24 * np.abs(np.sin(a * 3.5 + r.uniform(0, 3)))); E.form(o, s, [('p', np.stack([x + q * np.cos(a) * 1.25, y + q * np.sin(a) * .85], 1))], .30, .72, 30 + r.uniform(-12, 12), 2.4, .8, Z, .5, R_ * .9)
    add(Z, go)


def ponderosa(X, Z, h, seed, thin=0.):
    """a ponderosa pine: straight plated trunk, bare for nearly half its height, then an open, uneven crown of rounded needle clumps on short crooked limbs"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; lean = r.normal(0, .015) * h; ax = lambda t: np.array([lean * t, h * t]); fog = np.clip(1.15 - Z / 420, .55, 1)
        E.form(o, s, [cap((0, 0), ax(.55), h * .021, h * .015), cap(ax(.5), ax(.96), h * .015, h * .004)], .50, .5, 86, 2.6, 1.0, Z, .5)
        t0 = r.uniform(.40, .52); n = int(np.clip(h * s / 11, 7, 17)); C = []
        for i in range(n):
            t = t0 + (.97 - t0) * (i + r.uniform(.1, .8)) / n; sd = 1 if (i + int(seed)) % 2 else -1; v = (t - t0) / (.97 - t0); L = h * r.uniform(.6, 1.1) * (.055 + .13 * np.sin(np.pi * (.22 + .74 * v)))
            if r.random() < thin * .6: continue
            a = ax(t); b = a + (sd * L, h * r.uniform(-.012, .035)); L_(o, s, [a, (a + b) / 2 - (0, h * .008), b], max(.9, .0065 * h * s) * fog, Z); C += [(b, h * r.uniform(.040, .062)), (a + (b - a) * r.uniform(.45, .7) + (0, h * .018), h * r.uniform(.034, .052))]
        C += [(ax(.97), h * .045), (ax(.92) + (h * .03, 0), h * .042), (ax(.90) - (h * .035, 0), h * .04)]
        for c, R_ in sorted(C, key=lambda q: -q[0][1]):
            a = np.linspace(0, 2 * np.pi, 33)[:-1]; q = R_ * (.80 + .30 * np.abs(np.sin(a * 3.5 + r.uniform(0, 3))) + .06 * r.normal(size=32)); E.form(o, s, [('p', np.stack([c[0] + q * np.cos(a) * 1.35, c[1] + q * np.sin(a) * .80], 1))], .48, .60, 60 + r.uniform(-15, 15), 2.5, .8, Z, .5, R_ * .8)
            m = int(np.clip(R_ * s * 1.1, 5, 22)); b = r.uniform(-.3, np.pi + .3, m); l = R_ * r.uniform(.35, .65, m); p0 = np.stack([c[0] + np.cos(b) * R_ * 1.0, c[1] + np.sin(b) * R_ * .55], 1); p1 = p0 + np.stack([np.cos(b) * l, np.sin(b) * l], 1); E.strokes(np.stack([o + p0 * (s, -s), o + (p0 + p1) / 2 * (s, -s), o + p1 * (s, -s)], 1), np.clip(.05 * R_ * s, .8, 1.5) * fog, Z, taper=(.05, .8))
    add(Z, go)


# ------------------------------------------------------------------ fences and stock yard
def fence_x(x0, x1, Z, h=1.8, n=5):
    def go():
        for x in np.arange(x0, x1 + .1, 2.2): E.face(np.array([x - .09, 0, Z + .05]), XX, UP, rect(.18, h + .12), .5, .2, 'v', Z, 'board', 1.0)
        for i in range(n): E.face(np.array([x0, .22 + i * (h - .3) / (n - 1), Z]), XX, UP, rect(x1 - x0, .17), .16, .2, 'u', Z, 'board', 1.1)
    add(Z, go)


def fence_z(x, z0, z1, h=1.8, n=5):
    def go():
        for z in np.arange(z0, z1 + .1, 2.4): E.line(proj([[x, 0, z], [x, h + .1, z]]), max(2, .16 * F / z), z0 + 1, wob=.05, taper=(0, .01))
        for i in range(n): E.face(np.array([x, .22 + i * (h - .3) / (n - 1), z0]), ZZ, UP, rect(z1 - z0, .17), .34, .2, 'u', z0 + 1, 'board', 1.0)
    add(z0 + 1, go)


def stock_yard(x0=2.7, x1=15.5, z0=21.6, z1=37):
    fence_x(x0 + 1.2, x1, z0); fence_z(x0 + 5.5, z0 + .1, z1); fence_x(x0, x1 + 6, z1)
    for x, z, d, k in ((6.4, 26.5, .15, 1), (10.4, 25.0, .5, -1), (12.6, 29.5, .30, 1), (5.2, 33.0, .58, -1)): add(z, lambda x=x, z=z, d=d, k=k: beast(proj(P(x, z)), F / z, z, d, 'steer', k))


def chute(xa=3.9, xb=-2.45, z=21.6, w=1.3, top=1.15, steer=-.35):
    """plank loading chute rising from the pens at the right to the car door at the left, one longhorn on it"""
    L = np.hypot(xa - xb, top); U = np.array([xb - xa, top, 0]) / L; at = lambda x: top * (xa - x) / (xa - xb)
    def side(zz, near=False):
        for x in np.linspace(xa - .2, xb + .25, 5): E.line(proj([[x, 0, zz], [x, at(x) + (.92 if near else 1.35), zz]]), .13 * F / zz, zz, wob=.05, taper=(0, .01))
        for v, h in (((-.12, .20), (.42, .11), (.80, .12)) if near else ((-.12, .20), (.48, .13), (.92, .13), (1.24, .14))): E.face(np.array([xa, v, zz]), U, UP, rect(L, h), .14 if v > 0 else .42, .2, 'u', zz, 'board', 1.1)
    def floor(): E.face(np.array([xa, .05, z]), U, ZZ, rect(L, w), .12, .3, 'v', z + w, 'board', 1.0)
    add(z + w, floor); add(z + w - .01, lambda: side(z + w)); zz = z + w / 2
    def cow(): o, s = proj([steer, at(steer) + .06, zz]), F / zz; beast(o, s, zz, .30, 'steer', 1)
    add(zz, cow); add(z, lambda: side(z, True))


def stock_car(x0=-5.2, Z=19.3, L=8.6, w=2.7, door=(2.35, 3.75)):
    """a slatted cattle car on a siding, its near end and right side seen, the door open at the chute"""
    def go():
        y, hh, x = .95, 2.4, x0 + w; shadow([(x, 0, Z), (x + 1.2, 0, Z + .3), (x + 1.2, 0, Z + L), (x, 0, Z + L)], Z * .99, .5)
        for zz in (Z + 1.0, Z + 2.0, Z + L - 2.0, Z + L - 1.0): K.disc(x - .1, .42, zz, .42, .7, True, Z=zz * .97)
        E.face(np.array([x, .68, Z]), ZZ, UP, rect(L, .27), .85, .3, 'u', Z + 1, 'board', 1.0); E.face(np.array([x0, .68, Z]), XX, UP, rect(w, .27), .6, .3, 'u', Z, 'board', 1.0)
        for O, A, ln, dr in ((np.array([x, y, Z]), ZZ, L, door), (np.array([x0, y, Z]), XX, w, None)):
            E.face(O, A, UP, rect(ln, hh), .86, .3, 'u', Z + (1 if dr else 0), 'canvas', 1.2)                                       # dark inside, then the slats over it
            for i in range(7):
                for a, b in (((0, dr[0]), (dr[1], ln)) if dr else ((0, ln),)): E.face(O + UP * (.06 + i * .345), A, UP, rect(b, .215, a), .06, .3, 'u', Z + (.9 if dr else -.1), 'board', .9)
            for u in ([.06, ln * .5, ln - .06] if not dr else [.08, 1.2, dr[0], dr[1], 5.4, 7.0, ln - .08]): E.line(proj([O + A * u, O + A * u + UP * hh]), .11 * F / (Z + (u if dr else 0)), Z * .98, wob=.03, taper=(0, .01))
        E.face(np.array([x + .15, y + hh, Z - .12]), ZZ, np.array([-1.5, .36, 0]) / 1.543, rect(L + .2, 1.55), .12, .4, 'v', Z + .8, 'board', 1.2); E.face(np.array([x0 - .1, y + hh, Z - .1]), XX, UP, [(0, 0), (w + .2, 0), (w / 2 + .1, .38)], .3, .2, 'v', Z * .99, 'board', 1.2)
    add(Z + .9, go)


def hides(X, Z):
    """a chest-high heap of dried buffalo hides: limp, uneven, furry layers hanging over one another"""
    def go():
        o, s = proj(P(X, Z)), F / Z; r = np.random.default_rng(3); gshadow(X, Z, 3.4); y = 0.
        for i in range(11):
            w = 1.62 - .055 * i + r.uniform(-.14, .14); c = r.uniform(-.12, .12); h = r.uniform(.12, .17); u = np.linspace(-1, 1, 26); up = y + h + .035 * np.sin(u * r.uniform(2, 5) + i) - .10 * np.abs(u) ** 5; lo = y - .02 - .16 * np.abs(u) ** 6 * r.uniform(.4, 1.2) + .025 * np.sin(u * 9 + i * 2)
            E.form(o, s, [('p', np.concatenate([np.stack([c + u * w, np.maximum(up, 0)], 1), np.stack([c + u[::-1] * (w + .03), np.maximum(lo[::-1], -.02)], 1)]))], (.62, .34, .50)[i % 3], .5, 78, 2.4, 1.1, Z, .4, .07)
            for _ in range(24): x = c + r.uniform(-.96, .96) * w; L_(o, s, [(x, y + r.uniform(.0, .06)), (x + r.uniform(-.03, .03), y - r.uniform(.02, .09))], 1.3, Z)
            y += h * .92
    add(Z, go)


def freight_cars(X, Z, kinds=('box', 'box')):
    """wooden freight cars standing on a far track, side on, with nothing pulling them. X: left end of the first. No engines in any town picture (house rule)"""
    def go():
        o, s = proj([X, 0, Z]), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z, soft=.1, out=1.0), **q}); b = lambda x0, x1, y0, y1, t, **q: f([('p', rect(x1, y1, x0, y0))], t, .2, 88, **q)
        L_(o, s, [(-5, .06), (len(kinds) * 10.6 + 5, .06)], 1.6, Z)
        for i, kd in enumerate(kinds):
            a = i * 10.6; q = [(.34, .52), (.16, .40), (.44, .20)][i % 3]
            for x in (1.2, 2.5, 7.3, 8.6): f([('e', (a + x, .46), .40, .42)], .62, .2, 40)
            b(a, a + 9.8, .92, 1.16, .7)
            if kd == 'flat': [b(a + .8 + .1 * j, a + 9.0 - .15 * j, 1.16 + .30 * j, 1.44 + .30 * j, (.10, .30)[j % 2]) for j in range(4)]; continue
            b(a + .1, a + 9.7, 1.16, 3.5, q[0]); b(a + 3.6, a + 5.9, 1.2, 3.3, q[1]); L_(o, s, [(a + 3.3, 3.34), (a + 8.2, 3.34)], 1.5, Z); L_(o, s, [(a + 3.6, 1.2), (a + 5.9, 3.3)], 1.1, Z)
            f([('p', [(a - .15, 3.5), (a + 9.95, 3.5), (a + 9.8, 3.84), (a, 3.84)])], .14, .2, 0); L_(o, s, [(a + .4, 3.98), (a + 9.4, 3.98)], 1.4, Z)
            for x in (.45, .95): L_(o, s, [(a + x, 1.2), (a + x, 3.45)], .9, Z)
            for y in np.arange(1.5, 3.4, .42): L_(o, s, [(a + .45, y), (a + .95, y)], .9, Z)
    add(Z, go)


def train_side(X, Z, cars=2):
    """a small far train, side on, engine at the left"""
    def go():
        o, s = proj([X, 0, Z]), F / Z; f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z, soft=.1, out=1.0), **k}); b = lambda x0, x1, y0, y1, t: f([('p', rect(x1, y1, x0, y0))], t, .3, 0)
        f([('c', (1.0, 2.2), (6.2, 2.2), .72, .72)], .7, .3, 0); b(6.0, 8.4, 1.2, 3.9, .5); b(5.7, 8.7, 3.9, 4.15, .7); f([('p', [(1.3, 2.9), (1.1, 4.4), (1.9, 4.4), (1.7, 2.9)])], .75, .2, 88); f([('p', [(3.6, 2.8), (3.6, 3.4), (3.95, 3.6), (4.3, 3.4), (4.3, 2.8)])], .4, .3, 0); f([('p', [(.6, 1.0), (-.8, .2), (.6, .2)])], .4, .2, 60); b(9.0, 13.2, 1.1, 2.7, .6)
        for x, r in ((1.2, .45), (2.3, .45), (4.3, .85), (6.4, .85), (9.8, .45), (12.3, .45)): f([('e', (x, r), r, r)], .55, .2, 40, out=1.4)
        for i in range(cars):
            a = 14 + i * 10.5; b(a, a + 9.8, 1.0, 3.5, (.34, .52, .22)[i % 3]); b(a + 3.8, a + 5.8, 1.1, 3.2, .1); f([('p', [(a - .1, 3.5), (a + 9.9, 3.5), (a + 9.7, 3.85), (a + .1, 3.85)])], .15, .2, 0)
            for x in (1.3, 2.4, 7.4, 8.5): f([('e', (a + x, .45), .42, .42)], .6, .2, 40)
        u = np.linspace(0, 1, 30); r = np.random.default_rng(3)
        for k in np.linspace(-1, 1, 6): L_(o, s, np.stack([1.5 + 13 * u ** 1.2, 4.6 + 4.2 * u ** .7 + .3 * np.sin(u * 14) + k * (.3 + 1.1 * u)], 1)[: int(r.integers(18, 30))], 1.0, Z, wob=.3, taper=(.1, .7))
    add(Z, go)


# ------------------------------------------------------------------ buildings that belong to one place
def long_house(X, Z, w, d, h, rise, front=(), side=(), tone=.16, dark=.42, chimneys=(), along='u', hip=0.):
    """a building whose ridge runs along its front, so the front wall is a plain rectangle under a wide roof slope. X: middle of the front"""
    def go():
        x0, x1, T = X - w / 2, X + w / 2, Z + 1; shadow([(x1, 0, Z), (x1 + .5 * h, 0, Z + .5), (x1 + .5 * h, 0, Z + d), (x1, 0, Z + d)], T * .99, .5)
        gb = [(0, 0), (d, 0), (d, h)] + ([] if hip else [(d / 2, h + rise)]) + [(0, h)]
        if x1 < 0: E.face(np.array([x1, -.2, Z]), ZZ, UP, gb, dark, .2, along, T, 'board', 1.2, holes=side)
        if x0 > 0: E.face(np.array([x0, -.2, Z]), ZZ, UP, gb, .08, .2, along, T, 'board', 1.2, holes=side)
        rl = np.hypot(d / 2 + .3, rise); E.face(np.array([x0 - .3, h - .2, Z - .3]), XX, np.array([0, rise, d / 2 + .3]) / rl, [(0, 0), (w + .6, 0), (w + .6 - hip, rl), (hip, rl)], .14, .34, 'u', T, 'shingle', 1.3)
        if hip and x1 < 0: E.face(np.array([x1 + .3, h - .2, Z - .3]), ZZ, np.array([-hip, rise, 0]) / rise, [(0, 0), (d + .6, 0), (d / 2 + .3, rise)], .5, .34, 'u', T, 'shingle', 1.1)
        for u in chimneys: E.face(np.array([x0 + w * u - .4, h + rise * .7, Z + d / 2 - .4]), XX, UP, rect(.8, rise * .3 + 1.1), .35, .22, 'u', T * .999, 'board', 1.0); E.face(np.array([x0 + w * u + .4, h + rise * .7, Z + d / 2 - .4]), ZZ, UP, rect(.8, rise * .3 + 1.1), .75, .22, 'u', T * .999, 'board', 1.0) if x0 + w * u < 0 else None
        E.face(np.array([x0, -.2, Z]), XX, UP, rect(w, h), tone, .22, along, T * .999, 'board', 1.3, holes=front, shadow_top=.5)
    add(Z + 1, go)


def depot_far(X, Z, L=30, d=9, h=4.2):
    """a long low board depot across the view, platform and shed roof in front"""
    n = max(3, int(L / 3.4)); fr = [(L * (i + .5) / n - .6, .2 if i % 3 == 1 else 1.1, L * (i + .5) / n + .6, 2.8 if i % 3 == 1 else 2.6, 'door' if i % 3 == 1 else 'win') for i in range(n)]
    long_house(X, Z, L, d, h, 2.6, fr, (), .20, .42, (.3,), 'v'); x0 = X - L / 2; T = Z * .97
    def go():
        E.face(np.array([x0 - 3, 0, Z - 4]), XX, UP, rect(L + 6, .6), .5, .3, 'u', T, 'board', 1.1)
        for x in np.linspace(.3, L - .3, max(4, int(L / 4))): E.line(proj([[x0 + x, .6, Z - 2.8], [x0 + x, 3.0, Z - 2.8]]), max(1.4, .16 * F / Z), T, wob=0, taper=(0, .01), k=3)
        E.face(np.array([x0 - .4, 3.0, Z - 3]), XX, np.array([0, .8, 3.0]) / 3.105, rect(L + .8, 3.0), .10, .5, 'v', T, 'board', 1.1)
    add(Z - 2, go)


def store_front(kinds, x, Z, gap=.8):
    """a far row of buildings facing us, left to right, each one different"""
    for i, kd in enumerate(kinds):
        w, q = K.KINDS[kd]; q = dict(q); q.pop('smoke', None) if i else None; house(x + w / 2, Z + 3 * (i % 2), 0, w, rise=q.pop('rise'), h=q.pop('h'), d=q.pop('d'), **q); x += w + gap * (1 + i % 3)


def bedlam(X=-17., Z=56., w=19., d=9., h=6.6):
    """Old Bedlam: two-storey frame quarters, a full double veranda across the front"""
    fr = [(w * (i + .5) / 7 - .5, .2 if i == 3 else .9, w * (i + .5) / 7 + .5, 2.5, 'door' if i == 3 else 'win') for i in range(7)] + [(w * (i + .5) / 7 - .5, 4.1, w * (i + .5) / 7 + .5, 5.7) for i in range(7)]
    long_house(X, Z, w, d, h, 2.7, fr, [(2, 1, 3, 2.6), (5.5, 1, 6.5, 2.6), (2, 4.2, 3, 5.8), (5.5, 4.2, 6.5, 5.8)], .22, .42, (.24, .76), hip=4.2)
    def veranda():
        z = Z - 2.6; x0 = X - w / 2; T = Z * .985
        E.face(np.array([x0, 0, z]), XX, UP, rect(w, .45), .5, .3, 'u', T, 'board', 1.0); E.face(np.array([x0, 3.1, z]), XX, UP, rect(w, .32), .12, .3, 'u', T, 'board', 1.2)
        for x in np.linspace(.1, w - .1, 8): E.face(np.array([x0 + x - .13, .4, z]), XX, UP, rect(.26, 5.9), .03, .3, 'v', T, 'board', 1.1)
        for y in (.45, 3.42):
            for v in (.42, .85): E.line(proj([[x0, y + v, z], [x0 + w, y + v, z]]), 1.7, T, wob=.03, taper=(0, .01))
            for x in np.arange(.4, w, .42): E.line(proj([[x0 + x, y, z], [x0 + x, y + .85, z]]), 1.0, T, wob=0, taper=(0, .01), k=3)
        E.face(np.array([x0 - .3, 6.3, z - .2]), XX, np.array([0, .9, 2.9]) / 3.04, rect(w + .6, 3.0), .16, .4, 'v', T, 'shingle', 1.3); E.face(np.array([x0 - .3, 6.12, z - .2]), XX, UP, rect(w + .6, .2), .5, .3, 'u', T, 'board', 1.0)
    add(Z - 1.5, veranda)


def grout_barracks(x=8.4, z=34., L=42., d=9., h=6.4, rise=2.6):
    """the 1874 lime-grout barracks: long, two storeys, plain openings, gabled shingle roof, no porch. Gable end toward us, long side running away"""
    n = 10; Zc = z + 4; ho = sum([[(L * (i + .5) / n - .5, .3 if i % 4 == 1 else 1.1, L * (i + .5) / n + .5, 2.7, 'door' if i % 4 == 1 else 'win'), (L * (i + .5) / n - .5, 4.0, L * (i + .5) / n + .5, 5.5)] for i in range(n)], [])
    def go():
        shadow([(x, 0, z), (x - 1.2, 0, z + .5), (x - 1.2, 0, z + L), (x, 0, z + L)], Zc * .99, .4); K.plaster(np.array([x, -.2, z]), ZZ, UP, rect(L, h), .12, Zc, ho)
        E.face(np.array([x - .3, h - .3, z - .3]), ZZ, np.array([d / 2, rise, 0]) / np.hypot(d / 2, rise), rect(L + .6, np.hypot(d / 2, rise)), .30, .34, 'u', Zc, 'shingle', 1.3)
        K.plaster(np.array([x, -.2, z]), XX, UP, [(0, 0), (d, 0), (d, h), (d / 2, h + rise), (0, h)], .34, Zc, [(1.9, 1.1, 2.9, 2.7), (6.1, 1.1, 7.1, 2.7), (1.9, 4.0, 2.9, 5.5), (6.1, 4.0, 7.1, 5.5)])
        for zz in (z + 9, z + 27): E.face(np.array([x + d / 2 - .4, h + rise - .6, zz]), XX, UP, rect(.8, 1.7), .4, .25, 'u', Zc * .999, 'board', 1.0)
    add(Zc, go)


def palace(X=-11., Z=62., w=46., h=4.7):
    """Palace of the Governors: one long low adobe front, deep shaded portal on plain posts, a closed room at each end"""
    def wall():
        O = np.array([X - w / 2, -.1, Z]); r = np.random.default_rng(4); n = 11; ho = [(4.5 + (w - 9) * (i + .5) / n - (.6 if i % 3 else .7), .2 if i % 3 == 1 else 1.0, 4.5 + (w - 9) * (i + .5) / n + .6, 2.8 if i % 3 == 1 else 2.5, 'door' if i % 3 == 1 else 'win') for i in range(n)]
        K.plaster(O, XX, UP, [(0, 0), (w, 0)] + [(w - w * u, h + .1 + r.normal(0, .05)) for u in np.linspace(0, 1, 14)], .46, Z, ho)
    def front():
        z = Z - 3.6; x0 = X - w / 2; T = Z * .98
        E.face(np.array([x0 + 4.4, 3.35, z]), XX, UP, rect(w - 8.8, 1.25), .06, .5, 'u', T, 'canvas', 1.4); E.face(np.array([x0 + 4.4, 3.05, z]), XX, UP, rect(w - 8.8, .32), .55, .3, 'u', T, 'board', 1.1)
        for x in np.linspace(4.6, w - 4.6, 15): E.face(np.array([x0 + x - .16, 0, z]), XX, UP, rect(.32, 3.05), .06, .3, 'v', T, 'board', 1.3)
        for x in np.arange(5.2, w - 4.6, 1.1): E.line(proj([[x0 + x, 3.62, z - .05], [x0 + x + .12, 3.60, z - .4]]), 2.4, T, wob=0, taper=(0, .01), k=3)
        for a in (0, w - 4.6): K.plaster(np.array([x0 + a, -.1, z - .1]), XX, UP, [(0, 0), (4.6, 0), (4.6, h + .3), (2.2, h + .36), (0, h + .28)], .10, T, [(1.9, 1.0, 2.8, 2.5)])
    add(Z, wall); add(Z - 2, front)


# ------------------------------------------------------------------ people: one clear action each
_S = lambda **q: {**dict(top=.10, legs=.56, hat='slouch', hatdark=.45, skin=.12), **q}


def corporal(X, Z, k=1):
    """infantry corporal at ease: dark sack coat, forage cap, light trousers, arms relaxed"""
    o, s, m = man(X, Z, k, (0, .92), (0, 1.45), (.03, 1.65), ((.06, .5), (.12, 0)), ((-.05, .5), (-.14, .02)), ((-.06, 1.13), (.02, .86)), ((.10, 1.13), (.14, .88)), top=.70, legs=.16, hat='cap', hatdark=.8, skin=.10, coat=.16, braces=False)
    for y in (1.36, 1.22, 1.08, .94): E.form(o, s, [('e', (.115 * k, y), .016, .016)], 0, 0, 0, 3, .6, Z, .1)
    for y in (1.18, 1.13): L_(o, s, [(-.10 * k, y + .04), (-.05 * k, y), (.0, y + .045)], 1.3, Z, white=True)


def box_soldier(X, Z, k=1):
    o, s, m = man(X, Z, k, (0, .90), (-.03, 1.42), (.02, 1.61), ((.18, .5), (.24, 0)), ((-.12, .52), (-.32, .03)), ((.04, 1.08), (.30, 1.0)), ((.10, 1.10), (.34, 1.02)), top=.66, legs=.20, hat='cap', hatdark=.75, skin=.12, coat=.14, braces=False, tilt=4)
    E.form(o, s, [('p', [(.14 * k, .94), (.66 * k, .94), (.66 * k, 1.28), (.14 * k, 1.28)])], .10, .3, 0, 3, 1.3, Z, .1)
    for y in (1.05, 1.17): L_(o, s, [(.14 * k, y), (.66 * k, y)], 1.0, Z)
    E.form(o, s, [('e', (.32 * k, .96), .05, .042)], .12, .4, 30, 3, .9, Z, .3)


def firewood(X, Z, k=-1):
    """a man leading a burro loaded with split logs; k = the way they walk"""
    zb = Z + .35; o, s = proj(P(X - 1.75 * k, zb)), F / zb * .86; gshadow(X - 1.75 * k, zb, 1.7); beast(o, s, zb, .34, 'horse', -k); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=zb), **q})
    for d in (-.05, .05): f([('p', [((.86 * k) + d, 1.66), ((.84 * k) + d * 1.6, 1.98), ((.80 * k) + d, 1.70)])], .3, .4, 80)                                                                                         # long ears
    r = np.random.default_rng(8)
    for i in range(13): y = .98 + (i % 5) * .125 + .02 * r.normal(); x = -.02 + .05 * r.normal(); l = r.uniform(.42, .56); f([cap((x - l, y + .03), (x + l, y - .02), .062, .058)], .16 + .2 * (i % 3 == 0), .55, 4, out=1.0); f([('e', (x - l * 1.0, y + .03), .036, .060)], .02, .1, 0, out=.9)
    L_(o, s, [(-.25, 1.62), (-.20, .90)], 2.2, zb); L_(o, s, [(.25, 1.60), (.22, .90)], 2.2, zb)
    ho, hs, m = man(X, Z, k, (0, .90), (.03, 1.42), (.09, 1.61), ((.18, .5), (.26, 0)), ((-.13, .52), (-.33, .03)), ((-.14, 1.12), (-.30, .98)), ((.14, 1.12), (.20, .92)), **_S(hat='slouch', hatdark=.10, legs=.34, beard=True))
    E.form(ho, hs, [('p', [(-.24 * k, .72), (-.25 * k, 1.20), (-.15 * k, 1.44), (.10 * k, 1.46), (.22 * k, 1.28), (.22 * k, .74), (0, .68)])], .22, .5, 84, 3, 1.2, Z, .8, .2)                                                # serape
    for y in (.84, .92, 1.06): L_(ho, hs, [(-.24 * k, y), (0, y - .03), (.22 * k, y)], 2.2, Z)
    E.form(ho, hs, [('e', (-.31 * k, .98), .046, .042)], .15, .4, 30, 3, .9, Z, .3); q = proj(P(X, Z)); a, b = q + np.array([-.31 * k * F / Z, -.98 * F / Z]), o + np.array([1.14 * k * s, -1.32 * s]); E.line([a, (a + b) / 2 + (0, 9), b], 1.4, Z, wob=0, taper=(0, .01))


def jar_woman(X, Z, k=1):
    """a woman with a clay water jar on her shoulder"""
    lady(X, Z); o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(-.17, 1.06), (-.19, 1.34), (-.12, 1.58), (0, 1.63), (.09, 1.56), (.04, 1.46), (.16, 1.30), (.15, 1.08)])], .52, .5, 70, 3, 1.1, Z, .8, .14); E.form(o, s, [('e', (.045 * k, 1.52), .052, .07)], .08, .3, 30, 3, .7, Z, .3)
    E.form(o, s, [('p', [(-.36 * k, 1.44), (-.42 * k, 1.58), (-.36 * k, 1.72), (-.26 * k, 1.76), (-.28 * k, 1.82), (-.14 * k, 1.82), (-.16 * k, 1.76), (-.08 * k, 1.70), (-.06 * k, 1.56), (-.14 * k, 1.44)])], .14, .6, 40, 3, 1.3, Z, .7, .14); E.form(o, s, [cap((-.10 * k, 1.32), (-.30 * k, 1.38), .048, .042), cap((-.30 * k, 1.38), (-.30 * k, 1.52), .042, .036)], .30, .5, 10, 3, 1.0, Z)


def shawl_woman(X, Z, k=1):
    """a woman seen from behind at an angle, dark shawl over her head, basket on her arm"""
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.2); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([('p', [(-.14, 1.0), (-.26, .55), (-.36, .04), (.38, .02), (.30, .55), (.14, 1.0)])], .16, .5, 86, soft=1, rnd=.24); [L_(o, s, [(x, .86), (x * 2.1, .10)], 1.2, Z) for x in (-.10, -.02, .07, .13)]
    f([('p', [(-.20, .82), (-.24, 1.18), (-.14, 1.42), (-.10, 1.60), (.0, 1.67), (.10, 1.60), (.13, 1.42), (.24, 1.18), (.16, .78), (0, .62)])], .58, .45, 72, soft=1, rnd=.16); f([('e', (.105 * k, 1.53), .028, .055)], .08, .2, 30, out=.7)
    f([('p', [(.18 * k, .90), (.52 * k, .90), (.46 * k, .68), (.22 * k, .68)])], .32, .4, 20, soft=.4); L_(o, s, [(.19 * k, .90), (.34 * k, 1.12), (.51 * k, .90)], 1.8, Z)


def ledger(X, Z, k=1):
    """a cattle buyer in a frock coat, an open ledger on his palm"""
    o, s, m = man(X, Z, k, (0, .92), (0, 1.44), (.03, 1.63), ((.05, .5), (.11, 0)), ((-.05, .5), (-.12, .02)), ((-.02, 1.12), (.22, 1.10)), ((.12, 1.14), (.30, 1.20)), top=.62, legs=.40, hat='slouch', hatdark=.30, skin=.10, beard=True, coat=.34, braces=False, tilt=6)
    E.form(o, s, [('p', [(.15 * k, 1.12), (.40 * k, 1.13), (.52 * k, 1.36), (.27 * k, 1.35)])], .02, .1, 0, 3, 1.5, Z, .1); [L_(o, s, [((.20 + j * .035) * k, 1.17 + j * .05), ((.40 + j * .035) * k, 1.175 + j * .05)], .9, Z) for j in range(3)]; E.form(o, s, [('e', (.24 * k, 1.11), .045, .04)], .1, .4, 30, 3, .9, Z, .3); L_(o, s, [(.30 * k, 1.17), (.31 * k, 1.23)], 1.2, Z)


def rail(X, Z, w=2.6, h=1.08):
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a: E.form(o, s, sh, *a, Z=Z, soft=.2)
    for x in (-w / 2 + .12, w / 2 - .12): f([('p', [(x - .06, 0), (x - .06, h + .08), (x + .06, h + .08), (x + .06, 0)])], .34, .5, 86)
    f([cap((-w / 2, h), (w / 2, h), .05, .05)], .20, .6, 2)


def leaner(X, Z, k=-1):
    """a rancher leaning on a hitch rail"""
    add(Z + .25, lambda: rail(X + .5 * k, Z + .25)); add(Z, lambda: man(X, Z, k, (0, .90), (.16, 1.38), (.22, 1.57), ((.04, .48), (-.02, 0)), ((-.10, .5), (-.22, .02)), ((.30, 1.13), (.50, 1.12)), ((.32, 1.12), (.58, 1.12)), **_S(top=.24, coat=.10, braces=False, legs=.60, hatdark=.12, beard=True, tilt=4)))


def horse_hand(X, Z, k=-1):
    """a stable hand holding the reins of one saddled horse; the horse stands behind him"""
    zb = Z + .3; o, s = proj(P(X - 1.7 * k, zb)), F / zb; gshadow(X - 1.7 * k, zb, 1.9); beast(o, s, zb, .46, 'horse', -k); E.form(o, s, [('p', [(-.30, 1.36), (-.26 * 1, 1.52), (0, 1.44), (.26, 1.52), (.30, 1.36), (.16, 1.0), (-.16, 1.0)])], .72, .4, 60, 2.6, 1.2, zb, .5); L_(o, s, [(.02, 1.05), (.02, .74)], 2.6, zb); E.form(o, s, [('e', (.02, .68), .07, .06)], .2, .2, 0, 3, 1.3, zb, .2)
    ho, hs, m = man(X, Z, k, (0, .91), (0, 1.43), (.02, 1.62), ((.05, .5), (.09, 0)), ((-.06, .5), (-.14, .02)), ((-.12, 1.13), (-.28, 1.18)), ((.12, 1.13), (.16, .90)), **_S(top=.08, legs=.58, hat='cap'))
    q = proj(P(X, Z)); a, b = q + np.array([-.28 * k * hs, -1.18 * hs]), o + np.array([1.20 * k * s, -1.42 * s]); E.line([a, (a + b) / 2 + (0, 7), b], 1.5, Z, wob=0, taper=(0, .01))


def prodder(X, Z, k=-1):
    """a cattle hand urging a steer on with a long pole"""
    o, s, m = man(X, Z, k, (0, .90), (.12, 1.40), (.20, 1.59), ((.24, .50), (.34, 0)), ((-.14, .52), (-.36, .02)), ((.12, 1.12), (.40, 1.14)), ((.32, 1.16), (.62, 1.26)), **_S(top=.08, legs=.62, hatdark=.12, beard=True, tilt=-4))
    L_(o, s, [(-.10 * k, 1.00), (2.15 * k, 1.62)], 4.2, Z); E.form(o, s, [('p', [(.10 * k, 1.36), (.02 * k, .92), (-.12 * k, .94), (-.10 * k, 1.36)])], .60, .3, 70, 3, 1.0, Z, .4)
    for q in ((.40, 1.14), (.62, 1.21)): E.form(o, s, [('e', (q[0] * k, q[1]), .046, .042)], .12, .4, 30, 3, .9, Z, .3)


def door_hand(X, Z, k=-1):
    """a rail hand hauling a sliding door open, both arms out"""
    man(X, Z, k, (-.06, .88), (-.14, 1.40), (-.08, 1.59), ((.16, .48), (.22, 0)), ((-.22, .50), (-.40, .02)), ((.12, 1.24), (.42, 1.30)), ((.14, 1.32), (.44, 1.46)), **_S(top=.12, legs=.56, hat='cap', hatdark=.6, tilt=6))


def ox_logger(X, Z, k=1):
    """a logger walking behind a yoked ox pair that drags a pine log on a chain; k = the way they go"""
    zo = Z + .55
    def ox(dx, z, d):
        def go(): o, s = proj(P(X + (2.05 + dx) * k, z)), F / z * 1.08; gshadow(X + (2.05 + dx) * k, z, 2.0); beast(o, s, z, d, 'steer', -k)
        add(z, go)
    ox(.32, zo + .9, .62); ox(0, zo, .20)
    def yoke(): o, s = proj(P(X + 2.05 * k, zo)), F / zo * 1.08; E.form(o, s, [cap((.62 * k, 1.42), (.98 * k, 1.52), .075, .065)], .5, .5, 20, 3, 1.3, zo, .2); L_(o, s, [(.66 * k, 1.36), (.70 * k, .86), (.88 * k, .90), (.86 * k, 1.42)], 2.2, zo);
    def chain():                                                     # a slack drag chain, link by link, from between the oxen to the log
        o, s = proj(P(X + 2.05 * k, zo)), F / zo * 1.08; u = np.linspace(0, 1, 27); x = -.80 - 1.72 * u; y = .60 * (1 - u) + .37 * u - .30 * np.sin(np.pi * u) ** .9
        for i in range(26): p, q = np.array([x[i] * k, y[i]]), np.array([x[i + 1] * k, y[i + 1]]); L_(o, s, [p, (p + q) / 2, q], 3.6 if i % 2 else 1.3, zo)
    add(zo - .05, yoke); add(zo - .04, chain); a, b = P(X - .80 * k, Z + .75, .33), P(X - 5.1 * k, Z + 1.0, .33); log(a, b, .33, .40)
    def go():
        o, s, m = man(X, Z, k, (0, .91), (.05, 1.43), (.11, 1.62), ((.20, .5), (.30, 0)), ((-.14, .52), (-.36, .03)), ((.14, 1.16), (.36, 1.10)), ((.02, 1.12), (-.06, .90)), **_S(top=.08, legs=.58, hatdark=.42, beard=True)); L_(o, s, [(.22 * k, .96), (.90 * k, 1.38), (1.55 * k, 1.72)], 1.7, Z); E.form(o, s, [('e', (.36 * k, 1.08), .046, .042)], .12, .4, 30, 3, .9, Z, .3)
    add(Z, go)


def chain_man(X, Z, k=1):
    """a logger bent over the drag chain"""
    man(X, Z, k, (0, .86), (.36, 1.20), (.52, 1.34), ((.16, .46), (.06, 0)), ((-.10, .46), (-.24, .02)), ((.46, .84), (.60, .56)), ((.52, .86), (.70, .60)), **_S(top=.46, legs=.62, hat='slouch', hatdark=.6, tilt=-14, braces=False))


def sack_holder(X, Z, k=-1):
    """a miner standing at a hitch post, a small sack in his arms"""
    add(Z + .2, lambda: E.form(proj(P(X + .62 * k, Z + .2)), F / Z, [('p', [(-.08, 0), (-.07, 1.25), (.07, 1.25), (.08, 0)])], .36, .5, 86, 3, 1.3, Z + .2, .3))
    def go():
        o, s, m = man(X, Z, k, (0, .92), (-.02, 1.43), (.02, 1.62), ((.05, .5), (.09, 0)), ((-.06, .5), (-.14, .02)), ((.02, 1.10), (.22, 1.04)), ((.10, 1.12), (.24, 1.12)), **_S(top=.12, legs=.60, hatdark=.35, beard=True, braces=False)); E.form(o, s, [('p', [(-.13 * k, 1.38), (-.14 * k, .94), (.10 * k, .94), (.03 * k, 1.36)])], .62, .4, 74, 3, 1.0, Z, .4)
        E.form(o, s, [('p', [(.10 * k, .94), (.36 * k, .94), (.40 * k, 1.14), (.30 * k, 1.32), (.34 * k, 1.42), (.18 * k, 1.42), (.20 * k, 1.32), (.08 * k, 1.14)])], .06, .5, 40, 3, 1.3, Z, .8, .2); E.form(o, s, [('e', (.24 * k, 1.04), .05, .042)], .12, .4, 30, 3, .9, Z, .3)
    add(Z, go)


one = lambda f: (lambda X, Z, k: add(Z, lambda: f(X, Z, k)))
K.POSES.update({
    'corporal': ([(-.35, .35, 1.86)], one(corporal)), 'box_soldier': ([(-.45, .70, 1.84)], one(box_soldier)), 'firewood': ([(-2.9, .45, 1.86)], one(firewood)), 'jar_woman': ([(-.48, .42, 1.86)], one(jar_woman)), 'shawl_woman': ([(-.42, .55, 1.72)], one(shawl_woman)),
    'ledger': ([(-.35, .55, 1.86)], one(ledger)), 'leaner': ([(-.40, .70, 1.82)], leaner), 'horse_hand': ([(-2.8, .35, 1.92)], one(horse_hand)), 'prodder': ([(-.55, .95, 1.84)], one(prodder)), 'door_hand': ([(-.58, .55, 1.84)], one(door_hand)),
    'ox_logger': ([(-.50, .60, 1.86)], ox_logger), 'chain_man': ([(-.40, .85, 1.56)], one(chain_man)), 'sack_holder': ([(-.35, .75, 1.86)], sack_holder)})
