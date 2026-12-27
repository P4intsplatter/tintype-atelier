"""Galveston wharf, 1876, second layout, from briefs/galveston.md and RULES.md: one vanishing point on the left third, 3 figures in front, no lettering. Reuses house, head and boots from deadwood.py."""
import sys, time, os
import engrave as G
G.HY, G.CAM, G.CX = 250.0, 3.1, 560.0
import numpy as np
from scipy import ndimage as ndi
from engrave import *
OUT = sys.argv[1]; E = Plate(seed=5); R = np.random.default_rng(4); FONT = 'C:/Windows/Fonts/'; T0 = time.time()
SEA = -2.0
edge = lambda Z: 0 * np.asarray(Z, float) + 8.6
gy = lambda X, Z: 0.0
P = lambda X, Z, up=0.: np.array([X, up, Z], float)
things = []
def add(z, f): things.append((z, f))
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'deadwood.py'), encoding='utf8').read()
exec(src[src.index('def shadow('):src.index('def tent(')]); exec(src[src.index('def cap('):src.index('def shoveller(')])

# ------------------------------------------------------------------ deck, water, sky
b = (0, 0, W, H); X, Y = E.grid(b); dy = np.maximum(Y - HY, .02)
Zd = F * CAM / dy; Xd = (X - CX) / F * Zd; Zs = F * (CAM - SEA) / dy; Xs = (X - CX) / F * Zs
below = Y > HY; deck = below & (Zd < 112) & (Xd < edge(Zd)); sea = below & ~deck
E.TD = np.where(deck, Zd, np.where(sea, np.minimum(Zs, 5e4), 1e9)).astype(np.float32)
cl = E._noise((6, 150)) + .4 * E._noise((3, 60)); E.put(b, ~below, E.rule(b, Y + 1.0 * np.sin(X / 300), (.20 - .0004 * Y) * sstep(-.2, .9, cl + .62 - .002 * Y), 3.7, .2, .25), clear=False)
lod = lambda z, z0: 2.0 ** np.clip(np.round(np.log2(np.maximum(z / z0, 1e-3)) * 2) , 0, 40)
zz = np.where(deck, Zd, 20.); ink = E.rule(b, zz / (.30 * lod(zz, 17)), np.where(deck, .22 + .02 * E.n_big + .10 * sstep(3, 0, edge(zz) - Xd), 0), 1.0, .015, .2)      # planks across the wharf
E.put(b, deck, ink)
hull = (X > 870) & (X < 1255) & (Y > 342) & (Y < 396)
wt = .13 + .15 * E.n_long + .05 * E.n_mid + .34 * sstep(2.6, 0, Xs - edge(np.minimum(Zs, 112)) - .3) * (Zs < 110) + .24 * ndi.gaussian_filter((hull & (E.n_long > -.9)).astype(np.float32), 14) + .10 * sstep(330, 268, Y)
E.put(b, sea, E.rule(b, Y + .5 * E.n_mid, np.clip(wt + .05, .11, .56), 3.6, .25, .35))
zz = np.geomspace(11, 112, 80); E.line(proj(np.stack([edge(zz), 0 * zz, zz], 1)), 2.6, wob=.1, taper=(0, .8)); zz2 = zz + .5; E.line(proj(np.stack([edge(zz) - .34, 0 * zz, zz], 1)), 1.2, wob=.1, taper=(0, .8))
for a, c in ((700, 868), (1300, 1536)): E.line([(a, HY - 1.5), (c, HY - 1.5)], 2.6, wob=.25, taper=(.2, .3), k=60)           # low far shore
for x in (-9.75, -8.25):                                                    # the track
    zz = np.geomspace(14.2, 108, 60); q = proj(np.stack([x + 0 * zz, .08 + 0 * zz, zz], 1)); E.line(q, 2.4, wob=0, taper=(0, .8)); E.line(q + (3, 0), 1.0, wob=0, taper=(0, .8))


# ------------------------------------------------------------------ boxes: bales, boxcars
def block(X, Z, yaw, w, d, h, up=0., tone=(.06, .42), bands=0, style='canvas', pitch=.2, along='u', out=1.1, front=None, shade=True, cap_=True):
    """a box standing at X, Z (near face centre); front turned by yaw from facing us, + to our left"""
    a = np.radians(yaw); n = np.array([-np.sin(a), 0, -np.cos(a)]); U = np.array([np.cos(a), 0, -np.sin(a)]); C = P(X, Z, up); FL, FR = C - U * w / 2, C + U * w / 2; eye = np.array([0, CAM, 0.])
    if shade and up < .05: shadow([FL, FR, FR + (.6 * h, 0, .1), FR - n * d + (.7 * h, 0, .15), FR - n * d], Z * .99, .6)
    full = lambda a_, c_: [(0, 0), (a_, 0), (a_, c_), (0, c_)]
    def bnd(O, A, B, L, M):
        for i in range(bands):
            s = L * (i + .7) / (bands + .4); E.line(proj(np.array([O + A * s, O + A * s + B * M])), max(1.2, .035 * F / Z), Z * .97, wob=.05, taper=(0, .001), k=6)
    if cap_ and CAM > up + h: E.face(FL + UP * h, U, -n, full(w, d), .02, pitch * 1.4, along, Z, style, out); bnd(FL + UP * h, U, -n, w, d)
    if (eye - FR) @ U > 0: E.face(FR, -n, UP, full(d, h), tone[1], pitch, along, Z, style, out)
    if (eye - FL) @ -U > 0: E.face(FL - n * d, n, UP, full(d, h), .10, pitch, along, Z, style, out)
    E.face(FL, U, UP, full(w, h), tone[0], pitch, along, Z, style, out); bnd(FL, U, UP, w, h)
    if front: front(FL, U, n)


def bale(X, Z, yaw, up=0., end=False, w=1.42, h=.72, d=.76, t=.10): add(Z + .02 - up * .05, lambda: block(X, Z, yaw, h if end else w, d, w if end else h, up, (t, .50), 0 if end else 4, pitch=.17, along='u'))


# near stack at the right, built loosely; a second one farther back
for a in [(5.6, 21.3, 5), (7.1, 21.7, -6), (6.1, 22.5, 2)]: bale(*a)
bale(6.5, 21.5, 11, .73, t=.05)
for a in [(-11.7, 35.5, 8), (-11.5, 37.5, -5)]: bale(*a)


def boxcar(Z, L, w, tone, door):
    """a wooden boxcar on the track: end toward us, side toward the wharf edge"""
    def go():
        A = np.array([-10.4, .95, Z]); ln = L; hh = 2.35
        shadow([(-7.7, 0, Z), (-5.9, 0, Z + .4), (-5.9, 0, Z + ln), (-7.7, 0, Z + ln)], Z * .99, .6)
        for zz in (Z + .9, Z + 2.2, Z + ln - 2.2, Z + ln - .9):
            q = proj([-7.75, .42, zz]); s = F / zz; E.form(q, s, [('e', (0, 0), .15 if zz > Z else .2, .42)], .8, .1, 0, 2, 1.0, zz * .97, .2)
        E.face(np.array([-7.7, .72, Z]), np.array([0, 0, 1.]), UP, [(0, 0), (ln, 0), (ln, .25), (0, .25)], .9, .3, 'u', Z + ln / 2, 'board', 1.0)
        E.face(np.array([-7.7, .95, Z]), np.array([0, 0, 1.]), UP, [(0, 0), (ln, 0), (ln, hh), (0, hh)], tone, .22, 'v', Z + ln / 2, 'board', 1.3, holes=[(ln * .36, .05, ln * .62, hh - .25, door)])
        E.face(A, np.array([1., 0, 0]), UP, [(0, 0), (w, 0), (w, hh), (w / 2, hh + .38), (0, hh)], .22, .2, 'v', Z, 'board', 1.3)
        E.face(np.array([-7.6, .95 + hh, Z - .1]), np.array([0, 0, 1.]), np.array([-1.35, .38, 0]) / 1.40, [(0, 0), (ln, 0), (ln, 1.4), (0, 1.4)], .12, .4, 'v', Z + ln / 2, 'board', 1.2)
        E.line(proj([[-9.05, .62, Z], [-9.05, .62, Z - .6]]), 3, Z, wob=0)
    add(Z + 1, go)


boxcar(43, 8.4, 2.7, .62, 'door'); boxcar(53, 8.8, 2.7, .50, 'win')

# ------------------------------------------------------------------ buildings
ROCK = FONT + 'ROCKB.TTF'


def shed():
    x, z0, L, h = -13.2, 21.5, 19.5, 4.7; Zc = 30.
    ho = [(1.2, .1, 4.0, 3.0, 'door'), (6.2, .1, 9.0, 3.0, 'win0'), (11.2, .1, 14.0, 3.0, 'door'), (15.9, .1, 18.6, 3.0, 'door')]
    shadow([(x, 0, z0), (x + 1.9, 0, z0 + .5), (x + 1.9, 0, z0 + L), (x, 0, z0 + L)], Zc * .99, .62)
    E.face(np.array([x, 0, z0]), np.array([0, 0, 1.]), UP, [(0, 0), (L, 0), (L, h), (0, h)], .60, .24, 'v', Zc, 'board', 1.4, holes=ho)
    E.face(np.array([x + .5, h - .12, z0 - .4]), np.array([0, 0, 1.]), np.array([-5.5, 1.9, 0]) / 5.82, [(0, 0), (L + .8, 0), (L + .8, 5.8), (0, 5.8)], .10, .5, 'v', Zc, 'board', 1.5)
    E.face(np.array([x - 12, 0, z0]), np.array([1., 0, 0]), UP, [(0, 0), (12, 0), (12, h), (6, h + 2.05), (0, h)], .16, .26, 'v', Zc, 'board', 1.5)
add(30, shed)
win = lambda xs, y0, y1, w: [(x, y0, x + w, y1) for x in xs]
dr = lambda xs, w=1.5, h=3.2: [(x, .15, x + w, h, 'door') for x in xs]
house(-21, 51.5, -90, 12, 10, 8.6, .6, dr([.8, 3.7, 6.6, 9.5]) + win([1, 3.9, 6.8, 9.7], 5.0, 7.3, 1.1), [], ff=9.6, style='shingle', pitch=.3, cornice=True, awning=4.0, tone=(.46, .4), chimney=(.5, 1, 'stack'))
house(-21, 65.5, -90, 14, 10, 12.4, .6, dr([.8, 3.5, 6.2, 8.9, 11.6]) + sum([win([1.1, 3.8, 6.5, 9.2, 11.9], a, a + 1.7, 1.0) for a in (4.4, 7.0, 9.7)], []), [], ff=13.4, style='board', pitch=.6, cornice=True, tone=(.24, .4))
house(-21.5, 79, -90, 11, 10, 9.6, .6, dr([.8, 3.6, 6.4, 8.6]) + win([1, 3.8, 6.6, 8.7], 5.2, 7.6, 1.2), [], ff=10.6, style='shingle', pitch=.3, cornice=True, awning=4.0, tone=(.55, .4))
house(-21, 95, -90, 18, 10, 12.4, .6, dr([1, 4.5, 8, 11.5, 15]) + win([1, 4.5, 8, 11.5, 15], 5.0, 7.0, 1.3) + win([1, 4.5, 8, 11.5, 15], 8.6, 10.6, 1.3), [], ff=13.2, style='shingle', pitch=.4, cornice=True, tone=(.4, .4))


# ------------------------------------------------------------------ ships, side on
def L_(o, s, pts, w, Z, **k): E.line([o + np.array(p) * (s, -s) for p in pts], w, Z, **{**dict(wob=0, taper=(0, .001)), **k})


def schooner():
    Z = 70.; s = F / Z; o = proj([18.7, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
    top = [(-1.6, 3.35), (2, 2.75), (6, 2.35), (12, 2.15), (17, 2.35), (21.4, 2.95)]
    # masts, sails brailed and half lowered, then hull over their feet
    m1, m2 = 6.4, 13.6
    for m, h in ((m1, 16.6), (m2, 17.4)): f([('c', (m, 1), (m + .25, h), .21, .09)], tone=.5, contrast=.4, angle=80, out=.9, soft=.2, rnd=.2)
    f([('p', [(m2 + .4, 3.6), (m2 + .55, 10.6), (m2 + 5.2, 12.6), (m2 + 8.3, 3.9), (m2 + 6, 3.4), (m2 + 3, 3.3)])], tone=.05, contrast=.28, angle=82, spacing=3.4, out=1.1, soft=.6, rnd=.9)                    # mainsail set to dry
    for u in (.25, .5, .75): L_(o, s, [(m2 + .5 + 6.6 * u, 3.5), (m2 + .55 + 4.4 * u, 10.8 + 1.7 * u)], .8, Z, taper=(.2, .4))
    L_(o, s, [(m2 + .3, 3.45), (m2 + 9.0, 3.8)], 2.6, Z); L_(o, s, [(m2 + .3, 10.4), (m2 + 5.6, 12.8)], 2.2, Z)
    f([('p', [(m1 + .3, 3.5), (m1 + .3, 4.3), (m1 + 3, 4.5), (m1 + 5.9, 4.25), (m1 + 6.2, 3.6), (m1 + 3, 3.3)])], tone=.12, contrast=.55, angle=20, out=1.1, soft=.8, rnd=.4)                                    # foresail furled on its boom
    L_(o, s, [(m1 + .3, 3.35), (m1 + 6.6, 3.55)], 2.4, Z)
    L_(o, s, [(0, 3.1), (-6.4, 4.7)], 3.4, Z, taper=(0, .5)); f([('p', [(-5.8, 4.75), (-1, 3.7), (-.8, 4.25), (-3, 4.9), (-5.4, 5.15)])], tone=.1, contrast=.5, angle=20, out=.9, soft=.6, rnd=.3)                  # bowsprit, jib stowed on it
    for a, c in (((-6.3, 4.7), (m1 + .2, 15.8)), ((-3.6, 4.0), (m1 + .2, 13.2)), ((m1 + .25, 16.3), (m2 + .25, 16.9)), ((m2 + .2, 13.8), (m2 + 5.6, 12.7)), ((m2 + 5.6, 12.7), (m2 + 8.9, 3.9))): L_(o, s, [a, c], .9, Z)
    for m in (m1, m2):
        for u in (-1.3, -.6, .9, 1.5): L_(o, s, [(m + u, 2.2), (m + .2, 12.4)], .8, Z)
        for yy in np.arange(3.2, 11.5, .75): t = (yy - 2.2) / 10.2; L_(o, s, [(m - 1.3 * (1 - t) + .2 * t, yy), (m + 1.5 * (1 - t) + .2 * t, yy)], .6, Z)
    for i, (x, y, w, h) in enumerate([(8.2, 2.1, 1.5, .8), (9.9, 2.1, 1.4, .8), (9.0, 2.9, 1.45, .75), (15.9, 2.2, 1.4, .8)]): f([('p', [(x, y), (x + w, y), (x + w, y + h), (x, y + h)])], tone=.06, contrast=.3, angle=0, out=1.0, soft=.1, rnd=.3)
    f([('p', [(17.6, 2.2), (20.2, 2.4), (20.2, 3.55), (17.6, 3.45)])], tone=.25, contrast=.3, angle=0, out=1.0, soft=.1, rnd=.3)                                                                                   # cabin
    f([('p', top + [(20.9, 1.0), (19.8, 0), (.9, 0), (-.2, 1.2)])], tone=.74, contrast=.28, angle=2, spacing=2.6, out=1.4, soft=.4, rnd=1.0)
    L_(o, s, [(p[0], p[1] - .42) for p in top], 1.5, Z, white=True, wob=.05); L_(o, s, [(p[0] + .2, p[1] - .95) for p in top], .9, Z, white=True, wob=.05)
    L_(o, s, [(-.9, 2.75), (-5.5, 2.0), (-10.0, 2.7)], 1.2, Z)                                  # mooring line to the wharf
add(70, schooner)


def steamer():
    Z = 230.; s = F / Z; o = proj([-20, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
    for m, h in ((8.5, 17.5), (37, 16.5)): f([('c', (m, 4), (m + .3, h), .24, .12)], tone=.7, contrast=.2, out=.8, soft=.1); L_(o, s, [(m + .2, h - .5), (m - 7, 5)], .7, Z); L_(o, s, [(m + .2, h - .5), (m + 7, 5)], .7, Z)
    r = np.random.default_rng(3); u = np.linspace(0, 1, 40); cx, cy = 19.6 + 17 * u ** 1.2, 17.8 + 5.0 * u ** .7 + .5 * np.sin(u * 14); wd = .7 + 2.0 * u
    for k in np.linspace(-1, 1, 6): L_(o, s, np.stack([cx + .3 * np.sin(u * 21 + k * 3), cy + k * wd], 1)[: int(r.integers(24, 40))], 1.0, Z, wob=.3, taper=(.1, .7))
    f([('p', [(18.6, 6), (18.8, 17.6), (20.4, 17.6), (20.6, 6)])], tone=.80, contrast=.3, angle=88, out=1.0, soft=.1, rnd=.7)                                                                                      # funnel
    f([('p', [(5, 3.6), (40, 3.6), (40, 6.3), (5, 6.3)])], tone=.02, contrast=.1, angle=0, out=1.1, soft=.1); L_(o, s, [(4, 6.5), (41, 6.5)], 1.8, Z)
    f([('p', [(11, 6.5), (16.5, 6.5), (16.5, 8.6), (11, 8.6)])], tone=.04, contrast=.1, angle=0, out=1.0, soft=.1)                                                                                               # pilot house
    for x in np.arange(6.5, 39.5, 1.9): L_(o, s, [(x, 4.4), (x, 5.5)], 1.8, Z)
    f([('p', [(-1.5, 4.7), (6, 3.9), (22, 3.5), (40, 3.7), (45, 4.5), (44, 1.4), (42.4, 0), (1.2, 0), (0, 1.6)])], tone=.88, contrast=.1, angle=2, out=1.2, soft=.3)
    a = np.linspace(0, np.pi, 24); f([('p', np.vstack([np.stack([25.2 - 5.2 * np.cos(a), 1.6 + 5.4 * np.sin(a)], 1), [(30.4, .3), (20, .3)]]))], tone=.08, contrast=.3, angle=0, out=1.5, soft=.1, rnd=.6)         # paddle box
    for t in np.linspace(.35, np.pi - .35, 7): L_(o, s, [(25.2 + 1.4 * np.cos(t), 1.8 + 1.4 * np.sin(t)), (25.2 + 4.5 * np.cos(t), 1.8 + 4.6 * np.sin(t))], 1.0, Z)
add(230, steamer)


def far_sail():
    Z = 330.; s = F / Z; o = proj([231, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
    f([('p', [(6, 3), (6.3, 17), (12, 19), (14, 3)])], tone=.06, contrast=.4, angle=80, out=.9, soft=.2, rnd=2); f([('p', [(15, 3), (15.3, 18), (21, 20), (25, 3)])], tone=.10, contrast=.4, angle=80, out=.9, soft=.2, rnd=2); f([('p', [(-5, 4), (5.4, 17), (4.5, 3.4)])], tone=.04, contrast=.4, angle=80, out=.9, soft=.2)
    f([('p', [(-3, 3.2), (24, 2.8), (23, 0), (0, 0)])], tone=.9, contrast=0, out=1.0, soft=.1)
add(330, far_sail)


def bollard(X, Z, h, r):
    def go(): o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(-r, -.05), (-r * .92, h), (r * .92, h), (r, -.05)])], .46, .6, 86, 3, 1.2, Z, .3, r * 1.4); E.form(o, s, [('e', (0, h), r * .92, r * .30)], .05, .1, 0, 3, 1.1, Z, .2)
    add(Z, go)


for z, h, r in ((14.2, 1.0, .24), (26, .8, .2), (70, .8, .2)): bollard(edge(z) - .35, z, h, r)


def barrel(X, Z, h=.9):
    def go():
        o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(-.27, 0), (-.34, h * .5), (-.27, h), (.27, h), (.34, h * .5), (.27, 0)])], .34, .6, 88, 3, 1.1, Z, .3, .3); E.form(o, s, [('e', (0, h), .27, .07)], .05, .1, 0, 3, 1., Z, .2)
        for y in (.18, .78): L_(o, s, [(-.31, h * y), (0, h * y - .04), (.31, h * y)], 1.8, Z)
    add(Z, go)




# ------------------------------------------------------------------ people, jointed: each pose is given in metres
def man(X, Z, k, hip, sh, hd, nl, fl, na, fa, top=.10, legs=.60, hat='slouch', hatdark=.6, skin=.1, beard=False, coat=None, tilt=0, up=0., braces=True, sw=1.1):
    o, s = proj(P(X, Z, up)), F / Z; m = lambda p: np.array([p[0] * k, p[1]]); f = lambda sh_, *a, **q: E.form(o, s, sh_, *a, **{**dict(Z=Z), **q}); hip, sh, hd = map(m, (hip, sh, hd))
    if not up: gshadow(X, Z, sw)
    def leg(kn, ft, d): kn, ft = m(kn), m(ft); f([cap(hip, kn, .115 + d, .085 + d), cap(kn, ft + (0, .2), .08 + d, .064)], legs + (.12 if d == 0 else 0), .5, 66); boots(o, s, [tuple(ft)], k, Z)
    def arm(el, ha, d): S_ = sh + (0, -.05); el, ha = m(el), m(ha); f([cap(S_, el, .064 + d, .053 + d), cap(el, ha, .05 + d, .037)], top + (.22 if d == 0 else 0), .6, 40); f([('e', ha, .046, .042)], skin, .4, 30, soft=.3)
    leg(*fl, 0); arm(*fa, 0); leg(*nl, .008)
    a = sh - hip; L = np.hypot(*a); a = a / L; n = np.array([a[1], -a[0]]) * k; q = lambda t, w: hip + a * L * t + n * w
    f([('p', [q(-.06, -.15), q(.2, -.16), q(.6, -.19), q(.92, -.17), q(1.07, -.05), q(1.05, .08), q(.85, .16), q(.55, .165), q(.2, .145), q(-.06, .14)])], top, .62, 74, soft=1.2, rnd=.16)
    if coat: f([('p', [q(.35, -.18), q(.1, -.19), q(0, -.20) + (0, -coat), q(0, .19) + (0, -coat), q(.1, .17), q(.35, .165)])], top, .62, 80, soft=.8, rnd=.2)
    else:
        f([cap(q(0, -.12), q(0, .12), .032, .032)], .9, 0, 0, out=.8, soft=.2)
        if braces: L_(o, s, [q(.05, -.06), q(.6, -.08), q(1.02, -.02)], 2.2, Z)
    f([cap(sh + (0, .02), sh + (hd - sh) * .5, .056, .052)], skin + .2, .3, 40, out=.8); head(E, o, s, tuple(hd), tilt * k, k, Z, hat, beard, hatdark, skin); arm(*na, .006)
    return o, s, m


def crew():
    """two men and a bale on a hand truck"""
    Z = 16.8; o, s = proj(P(-.42, Z)), F / Z; f = lambda sh_, *a, **q: E.form(o, s, sh_, *a, **{**dict(Z=Z * .995), **q})
    man(.88, Z + .15, -1, (0, .90), (.02, 1.42), (.06, 1.63), ((.16, .50), (.20, 0)), ((-.16, .50), (-.36, .02)), ((.08, 1.10), (.22, .78)), ((.12, 1.12), (.27, .82)), top=.12, legs=.62, hat='cap', hatdark=.7, skin=.46, tilt=0)
    shadow([P(-1.27, Z), P(.53, Z), P(.93, Z + .5), P(-.67, Z + .5)], Z, .6)
    c, u = np.array([-.10, .74]), np.array([np.cos(.36), np.sin(.36)]); v = np.array([-u[1], u[0]]); q = lambda a, b_: c + u * a + v * b_
    f([('p', [q(-.70, -.36), q(.70, -.36), q(.70, .36), q(-.70, .36)])], .07, .45, 20, 3, 1.3, soft=.8, rnd=.3)
    for a in (-.48, -.16, .16, .48): L_(o, s, [q(a, -.36), q(a + .02, 0), q(a, .36)], 2.0, Z * .99)
    L_(o, s, [q(-.80, -.41), q(1.25, -.42)], 3.6, Z * .99); L_(o, s, [q(-.80, -.41), q(-.80, -.05)], 3.2, Z * .99); f([('e', q(-.55, -.50), .17, .17)], .55, .3, 40, 2.4, 1.6, soft=.1); f([('e', q(-.55, -.50), .05, .05)], 0, 0, out=1.2, soft=.1)
    man(-1.82, Z - .1, 1, (0, .88), (.36, 1.27), (.52, 1.43), ((-.06, .48), (-.40, .02)), ((.28, .52), (.22, 0)), ((.50, 1.0), (.80, .98)), ((.56, 1.08), (.86, 1.10)), top=.06, legs=.52, hat='slouch', hatdark=.05, skin=.46, tilt=-10, sw=1.3)
add(16.8, crew)
add(18.4, lambda: buyer(7.44, 18.4))
def buyer(X, Z):
    man(X, Z, -1, (0, .92), (0, 1.43), (.03, 1.63), ((.05, .5), (.10, 0)), ((-.05, .5), (-.12, .02)), ((-.10, 1.14), (.12, .98)), ((.22, 1.16), (.30, .92)), top=.60, legs=.34, hat='slouch', hatdark=.02, skin=.08, beard=True, coat=.30)
    o, s = proj(P(X, Z)), F / Z; L_(o, s, [(-.31, .93), (-.40, 0)], 1.8, Z)
add(75, lambda: man(1.6, 75, 1, (0, .92), (.04, 1.43), (.08, 1.62), ((.14, .5), (.22, 0)), ((-.12, .5), (-.28, .02)), ((-.08, 1.12), (.10, .92)), ((.12, 1.12), (.22, .95)), top=.15, legs=.6, hat='slouch'))
add(55, lambda: man(-3.1, 55, 1, (0, .92), (.02, 1.43), (.05, 1.62), ((.10, .5), (.16, 0)), ((-.10, .5), (-.22, .02)), ((.10, 1.18), (.12, 1.46)), ((.12, 1.12), (.20, .92)), top=.10, legs=.65, hat='cap'))
add(47, lambda: man(-6.0, 47, -1, (0, .92), (0, 1.43), (.05, 1.62), ((-.03, .5), (-.06, 0)), ((.05, .5), (.10, .02)), ((-.04, 1.12), (.22, 1.14)), ((.12, 1.12), (.28, 1.12)), top=.7, legs=.5, hat='bowler', coat=.12, tilt=-6))


def dray(X, Z):
    """a mule and a two-wheeled dray going right to left, the drayman at its head"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh_, *a, **q: E.form(o, s, sh_, *a, **{**dict(Z=Z), **q}); shadow([P(X - 1.2, Z), P(X + 4.4, Z), P(X + 5.0, Z + .7), P(X - .6, Z + .7)], Z * .995, .5)
    for x, k in ((-.52, .05), (.50, -.06)): f([cap((x, .80), (x + k, .42), .08, .045), cap((x + k, .42), (x + k * .4, .05), .043, .045)], .74, .25, 66)
    f([('e', (0, 1.02), .68, .26), cap((-.52, 1.08), (-.90, 1.46), .18, .11), cap((.50, 1.02), (.60, .88), .22, .16)], .52, .5, 74, soft=1.2, rnd=.22)
    for x, k in ((-.40, -.07), (.60, .07)): f([cap((x, .82), (x + k, .42), .09, .047), cap((x + k, .42), (x + k * .6, .05), .045, .05)], .58, .4, 66)
    f([cap((-.90, 1.48), (-1.20, 1.27), .112, .066), ('p', [(-.86, 1.55), (-.80, 1.86), (-.75, 1.80), (-.77, 1.52)]), ('p', [(-.95, 1.57), (-.97, 1.88), (-.91, 1.83), (-.86, 1.55)])], .48, .5, 60, soft=.6)
    L_(o, s, [(-.62, 1.34), (-.50, .82)], 3.0, Z); L_(o, s, [(-.60, 1.02), (1.1, .92), (4.0, .86)], 3.2, Z); L_(o, s, [(.1, 1.28), (.12, .78)], 1.8, Z)
    f([('p', [(1.05, .82), (4.1, .82), (4.1, .98), (1.05, .98)])], .3, .3, 0, soft=.1)
    for x, y, t in ((1.3, .98, .05), (2.75, .98, .12), (2.0, 1.70, .04)):
        f([('p', [(x, y), (x + 1.36, y), (x + 1.36, y + .70), (x, y + .70)])], t, .4, 0, 3, 1.1, soft=.5, rnd=.3)
        for a in (.25, .68, 1.1): L_(o, s, [(x + a, y), (x + a, y + .70)], 1.5, Z)
    c = np.array([2.6, .62]); a = np.linspace(0, 2 * np.pi, 40)
    for r_ in (.62, .54): L_(o, s, np.stack([c[0] + r_ * np.cos(a), c[1] + r_ * np.sin(a)], 1), 2.4 if r_ > .6 else 1.2, Z, k=40)
    for t in np.linspace(0, np.pi, 6)[:-1] + .2: L_(o, s, [c + .54 * np.array([np.cos(t), np.sin(t)]), c - .54 * np.array([np.cos(t), np.sin(t)])], 1.6, Z)
    f([('e', c, .1, .1)], .8, 0, soft=.1)
    man(X - 1.75, Z - .1, -1, (0, .92), (.02, 1.43), (.05, 1.63), ((.12, .50), (.18, 0)), ((-.12, .52), (-.30, .03)), ((-.14, 1.12), (-.36, 1.16)), ((.14, 1.12), (.20, .90)), top=.46, legs=.66, hat='slouch', hatdark=.6, skin=.12, beard=True)
add(48, lambda: dray(4.0, 48))

for z, f in sorted(things, key=lambda t: -t[0]): f()
im = E.image(); im.save(OUT); a = np.asarray(im.resize((800, 300), Image.LANCZOS).resize((400, 150), Image.BOX), float); print('dark %.0f%%  %.1fs' % (100 * (a < 110).mean(), time.time() - T0))
