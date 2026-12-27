"""more4.py: pieces added for the fourth batch of towns (El Paso, Fargo, Olympia, Redding, Virginia City). Same units and rules as kit.py."""
import numpy as np
from scipy import ndimage as ndi
import kit as K
from kit import *
import more as MORE
import more2 as M2
import more3 as M3
from more import ZZ, XX, rect, one, px_shape, _S
from more3 import poly_px, U0

_w, _d = K._w, K._d
K.KINDS.update({
    'logfront': (7.2, dict(d=9, h=3.3, rise=1.6, front=[(.8, .9, 2.2, 2.3), _d(2.9, 1.2, 2.5), (4.9, .9, 6.3, 2.3)], side=_w(2, 5.6), lside=[(3.0, 1.0, 3.9, 2.0)], ff=5.3, style='log', fst='board', pitch=.30, cornice=True, awning=3.05, roof='shingle', chimney=(.6, .8, 'pipe'), smoke=1.2, tone=(.10, .42))),
    'stonelow': (7.6, dict(d=10, h=3.9, rise=.4, front=[_d(.9, 1.4, 2.8), _d(3.1, 1.4, 2.8), _d(5.3, 1.4, 2.8)], side=_w(2, 6), lside=[(2.0, 1.0, 3.0, 2.4), (6.2, 1.0, 7.2, 2.4)], ff=5.0, style='shingle', pitch=.44, cornice=True, tone=(.14, .38)))})


# ------------------------------------------------------------------ water, sky and ground
def shallow(xl, xr, bars=.62, zmax=500, wl=9, tone=.17):
    """shallow moving water between two banks (functions of distance), broken by long sand bars. Call straight after terrain()"""
    b = (0, 0, W, H); X, Y = E.grid(b); zc = np.minimum(K.D, 790); gx = (X - K.G.CX) / F * zc; wb = np.minimum(1, zc / 30) * (.55 * nz(0 * zc + 21, zc, 5) + .9 * nz(0 * zc + 71, zc, 16)); a, c = xl(zc) + wb, xr(zc) + wb; wet = (gx > a) & (gx < c) & (K.D < zmax); wet &= ~(nz(gx * .34, zc, wl) + .22 * nz(gx, zc, wl * .28) > bars)
    t = tone + .15 * E.n_long + .05 * E.n_mid + .26 * sstep(1.0, 0, np.minimum(gx - a, c - gx)); E.put(b, wet, E.rule(b, Y + .5 * E.n_mid, np.clip(t, .09, .52), 3.6, .25, .35)); E.A[wet & ~ndi.binary_erosion(wet, iterations=4, border_value=1) & (E.n_mid > -.9)] = 0


def ripple(X, Z, half=1.0, seed=1):
    """the water round wading legs: hides what is below the surface and leaves broken rings"""
    p = proj(P(X, Z)); s = F / Z; r = np.random.default_rng(seed); b = E.box(np.array([p + (-half * s, 0), p + (half * s, .24 * s)])); XX_, Y = E.grid(b); m = np.abs((XX_ - p[0]) / (half * s)) ** 2 + ((Y - p[1] - .06 * s) / (.15 * s)) ** 2 < 1; m &= Y > p[1]; E.put(b, m, E.rule(b, Y, np.full(m.shape, .20, np.float32), 3.6, .25, .4), Z)
    for i in range(5): w = half * s * (.35 + .20 * i); y = p[1] + s * (.015 + .038 * i); x = p[0] + r.uniform(-.2, .2) * w; u = np.linspace(-.6, .6, 9); E.line(np.stack([x + u * w, y + .05 * s * (.3 - u * u)], 1), 1.6, Z * .99, wob=.2, taper=(.3, .4))


def cloud(cx, base, w, h, seed=1, Z=900):
    """a big heaped summer cloud, white against the ruled sky, shaded a little below"""
    def go():
        r = np.random.default_rng(seed); n = 15; x = np.linspace(-.5, .5, n); pk = r.uniform(-.25, .2); top = h * (.30 + .62 * np.exp(-((x - pk) / .20) ** 2) + .30 * np.exp(-((x - pk - .30) / .12) ** 2) + r.uniform(-.09, .09, n)) * np.clip((.5 - np.abs(x)) / .14 + .30, 0, 1); q = [(cx - w * .5, -base)]
        for i in range(n - 1):                                               # heaped outline: uneven lumps, each a short arc from one point of the outline to the next
            a, b = np.array([cx + x[i] * w, -base + top[i]]), np.array([cx + x[i + 1] * w, -base + top[i + 1]]); d = b - a; nn = np.array([-d[1], d[0]]); g = r.uniform(.22, .48); q += [tuple(a + d * t + nn * g * np.sin(np.pi * t) ** .7 + r.normal(0, .5, 2)) for t in np.linspace(.04, .96, 8)]
        q += [(cx + w * .5, -base)] + [(cx + w * t, -base - 2 * np.sin(t * 23) - 2) for t in np.linspace(.42, -.42, 14)]; E.form(U0, 1., [('p', q)], .02, .0, 8, 3.4, .9, Z, 1.2, h * .42); m = np.interp(x, x, top)
        for _ in range(34): v = r.uniform(-.44, .44); t = np.interp(v, x, m); y0 = r.uniform(.05, .72) * t; l = r.uniform(.05, .15) * w * (1.2 - y0 / t); u = np.linspace(-.5, .5, 9); E.line(np.stack([cx + v * w + u * l, base - y0 + (.10 * l) * (1 - 4 * u * u) * r.choice([-1, 1])], 1), r.uniform(.8, 1.3), Z * .99, wob=.4, taper=(.3, .5))
        for y in np.arange(3, h * .20, 3.6): a, b = sorted(r.uniform(-.46, .46, 2)); (b - a > .12) and E.line([(cx + a * w, base - y), (cx + b * w, base - y)], 1.3, Z * .99, wob=.5, taper=(.2, .3))
    add(Z, go)


def willow(X, Z, h=2.4, seed=1, n=30):
    """a river willow clump: many thin arching stems from one foot, small narrow leaves"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, h * .5); q, l = [], []
        for i in range(n):
            a = r.normal(0, .42); L = h * r.uniform(.6, 1.05); u = np.linspace(0, 1, 7); st = np.stack([o[0] + s * (r.uniform(-.12, .12) * h + np.sin(a) * L * u ** 1.4), o[1] - s * (np.cos(a) * L * u - .16 * h * abs(a) * u ** 3)], 1); q.append(st)
            for t in np.linspace(.3, 1, 7): j = min(int(t * 6), 5); p = st[j] + (st[j + 1] - st[j]) * r.random(); d = r.choice([-1, 1]) * r.uniform(.5, 1.1); m = s * h * r.uniform(.05, .09); l.append(np.stack([p, p + (np.sin(d) * m * .5, -np.cos(d) * m * .4), p + (np.sin(d) * m, -np.cos(d) * m * .6)]))
        E.strokes(np.array(q), max(1.0, .012 * h * s), Z, taper=(0, .7)); E.strokes(np.array(l), max(1.2, .016 * h * s), Z, taper=(.1, .6))
    add(Z, go)


# ------------------------------------------------------------------ El Paso
def mud_wall(x0, x1, Z, h=1.3, depth=40):
    """a low adobe field wall facing us, with one side running away"""
    def go():
        r = np.random.default_rng(int(Z)); w = x1 - x0; K.plaster(np.array([x0, -.1, Z]), XX, UP, [(0, 0), (w, 0)] + [(w - w * u, h + r.normal(0, .06)) for u in np.linspace(0, 1, 16)], .16, Z)
        for _ in range(16): x, y = r.uniform(.3, w - .3), r.uniform(.15, h * .8); a = proj([x0 + x, y, Z]); E.line([a, a + (r.uniform(5, 13), r.uniform(-1, 1))], 1.0, Z * .99, wob=.3, taper=(.2, .5))
    add(Z, go)


def vines(X0, X1, Z0, Z1, gap=2.3):
    """rows of small grape vines tied to stakes, running away from us"""
    def one_(X, Z, sd):
        def go():
            r = np.random.default_rng(sd); o, s = proj(P(X, Z)), F / Z; L_(o, s, [(0, 0), (0, 1.35)], max(1., .05 * s), Z); m = 7 if Z < 50 else 4
            for i in range(m): x, y = r.uniform(-.42, .42), r.uniform(.45, 1.15); R_ = r.uniform(.16, .24); a = np.linspace(0, 2 * np.pi, 25)[:-1]; q = R_ * (.8 + .3 * np.abs(np.sin(a * 2.5 + r.uniform(0, 3)))); E.form(o, s, [('p', np.stack([x + q * np.cos(a), y + q * np.sin(a) * .9], 1))], .34, .6, 40, 2.6, .8, Z, .4, R_)
        add(Z, go)
    for i, X in enumerate(np.arange(X0, X1, gap)):
        for j, Z in enumerate(np.geomspace(Z0, Z1, 13)): one_(X + .1 * np.sin(j * 2 + i), Z, i * 40 + j)


def burro_rider(X, Z, k=1):
    """a trader in a wide straw hat sitting on a small burro that wades the ford, a full sack hung on each side"""
    up = -.17; o, s = proj(P(X, Z, up)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); beast(o, s * .82, Z, .42, 'horse', -k)
    for d in (-.05, .05): f([('p', [u(.72 + d, 1.37), u(.71 + d * 1.7, 1.66), u(.65 + d, 1.40)])], .42, .4, 80)
    f([('p', [u(-.30, 1.16), u(-.20, 1.25), u(.20, 1.23), u(.30, 1.12), u(.26, .82), u(-.26, .82)])], .24, .4, 84, soft=.5); [L_(o, s, [u(-.28, y), u(.28, y)], 1.4, Z) for y in (.88, .94, 1.06)]
    f([('p', [u(-.60, 1.12), u(-.44, 1.20), u(-.24, 1.14), u(-.20, .84), u(-.28, .60), u(-.46, .56), u(-.60, .66), u(-.66, .90)])], .06, .55, 40, soft=.9, rnd=.16); L_(o, s, [u(-.52, 1.16), u(-.42, 1.05), u(-.30, 1.15)], 1.8, Z)
    f([cap(u(.0, 1.25), u(.30, .98), .108, .088), cap(u(.30, .98), u(.25, .62), .082, .058)], .52, .5, 66); boots(o, s, [u(.23, .42)], k, Z)
    f([('p', [u(-.15, 1.20), u(-.18, 1.50), u(-.13, 1.76), u(.0, 1.84), u(.13, 1.75), u(.15, 1.46), u(.13, 1.20)])], .05, .6, 74, soft=1.1, rnd=.16); f([cap(u(.0, 1.74), u(.13, 1.48), .064, .052), cap(u(.13, 1.48), u(.36, 1.44), .05, .037)], .08, .6, 40); f([('e', u(.38, 1.44), .046, .042)], .14, .4, 30, soft=.3)
    head(E, o, s, u(.04, 2.0), 0, k, Z, 'slouch', True, .10, .14); f([('p', [u(-.34, 2.01), u(-.18, 2.07), u(.02, 2.08), u(.22, 2.06), u(.37, 1.98), u(.18, 2.00), u(.0, 2.01), u(-.18, 2.00)])], .06, .3, 6, soft=.2)
    L_(o, s, [u(.40, 1.43), u(.66, 1.30), u(.96, 1.18)], 1.5, Z); ripple(X, Z, 1.15, 3)


def ford_walker(X, Z, k=1):
    """a companion wading behind with a tall staff, a tied bundle on his back"""
    o, s, m = man(X, Z, k, (0, .91), (.06, 1.42), (.13, 1.61), ((.16, .5), (.24, 0)), ((-.13, .52), (-.32, .03)), ((.18, 1.18), (.38, 1.18)), ((.10, 1.14), (.18, .94)), up=-.17, **_S(top=.12, legs=.44, hatdark=.42)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([('p', [(-.12 * k, 1.02), (-.36 * k, 1.00), (-.54 * k, 1.16), (-.55 * k, 1.38), (-.40 * k, 1.54), (-.16 * k, 1.52), (-.08 * k, 1.28)])], .20, .6, 30, soft=1, rnd=.18); [L_(o, s, [(a * k, b), (c * k, d)], 1.8, Z) for a, b, c, d in ((-.52, 1.36, -.12, 1.10), (-.50, 1.10, -.16, 1.50))]; L_(o, s, [(-.10 * k, 1.44), (.10 * k, 1.30), (.12 * k, 1.05)], 2.0, Z)
    L_(o, s, [(.36 * k, .02), (.40 * k, 1.90)], 3.6, Z); f([('e', (.385 * k, 1.18), .048, .044)], .14, .4, 30, soft=.3); ripple(X, Z, .62, 5)


# ------------------------------------------------------------------ Fargo
def stubble(z1=62):
    """cut wheat stubble in straight drill rows"""
    def go():
        r = np.random.default_rng(3); q, w = [], []
        for x in np.arange(-40, 24, .95):
            z = 13.
            while z < z1:
                z += .036 * z * r.uniform(.6, 1.5);
                if abs(x) > .85 * z or nz(x, z, 7) < -.75: continue
                p = proj([x + r.normal(0, .06), 0, z]); L = F / z * r.uniform(.10, .19); d = r.normal(0, .18); q.append(np.stack([p, p + (d * L * .5, -L * .5), p + (d * L, -L)])); w.append(np.clip(18 / z, .6, 1.3))
        E.strokes(np.array(q), np.array(w), taper=(.05, .7))
    add(300, go)


def _sheaf(o, s, Z, bx, tx, h, r, tone, y0=0., k=1):
    """one tied wheat sheaf standing: spread foot, tight band, loose drooping heads"""
    wx = bx + (tx - bx) * .62; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); Q = lambda x, y: (x, y + y0)
    f([('p', [Q(bx - .15, 0), Q(wx - .075, h * .60), Q(tx - .17, h * .90), Q(tx - .08, h * 1.02), Q(tx + .07, h * 1.03), Q(tx + .17, h * .90), Q(wx + .075, h * .60), Q(bx + .15, 0)])], tone, .5, 86, soft=.6, rnd=.13)
    for v in np.linspace(-.85, .85, 6): v += r.uniform(-.1, .1); L_(o, s, [Q(bx + v * .14, .02), Q(wx + v * .065, h * .60)], .9, Z, taper=(.05, .2)); L_(o, s, [Q(wx + v * .065, h * .62), Q(tx + v * .15, h * .93)], .9, Z, taper=(.05, .3))
    for i in range(11): v = r.uniform(-1, 1); a = Q(tx + v * .14, h * r.uniform(.86, 1.0)); L_(o, s, [a, (a[0] + v * .06, a[1] + .055), (a[0] + v * .12, a[1] + r.uniform(.03, .10))], 2.0, Z, taper=(.1, .5))
    L_(o, s, [Q(wx - .085, h * .605), Q(wx, h * .585), Q(wx + .085, h * .605)], 2.4, Z)


def shock(X, Z, h=1.25, seed=1, n=6):
    """a wheat shock: tied sheaves stood up leaning on one another"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.1); xs = np.linspace(-.50, .50, n) + r.uniform(-.04, .04, n)
        for x in sorted(xs, key=lambda v: -abs(v)): _sheaf(o, s, Z, x, x * .42, h * r.uniform(.93, 1.05), r, r.uniform(.06, .26))
    add(Z, go)


def shock_rows(o):
    r = np.random.default_rng(8)
    for o2 in o:
        x, z0 = o2[:2]; z, i = z0, 0
        while z < (o2[2] if len(o2) > 2 else 120): shock(x + r.uniform(-.4, .4), z, 1.25 * r.uniform(.92, 1.06), int(z * 7 + i), 6 if z < 45 else 4); z *= r.uniform(1.24, 1.42); i += 1


def rack(X, Z, k=1):
    """a flat harvest rack with tall slatted ends, sheaves laid across it, one pair of horses, the farmer walking at their heads"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); r = np.random.default_rng(6); shadow([P(X - 2.2, Z), P(X + 5.4, Z), P(X + 5.8, Z + .8), P(X - 1.8, Z + .8)], Z * .995, .5)
    for dx, d in ((4.15, .62), (3.85, .34)): beast(o + np.array([dx * k, 0]) * s, s, Z, d, 'horse', -k)
    L_(o, s, [u(1.9, .95), u(4.5, 1.02)], 1.8, Z)
    for x in (-2.0, 2.0):
        for d in (-.10, .10): L_(o, s, [u(x + d, 1.0), u(x * 1.06 + d, 2.75)], 2.2, Z)
        for y in (1.5, 1.95, 2.4): L_(o, s, [u(x * 1.02 - .16, y), u(x * 1.02 + .16, y)], 1.6, Z)
    for j in range(4):                                                   # sheaves lying lengthwise, tied in the middle, heads out
        for i in range(4 - j // 2):
            x = -1.45 + .92 * i + .30 * j + r.uniform(-.08, .08); y = 1.30 + .29 * j; d = 1 if (i + j) % 2 else -1; q = lambda a, b: u(x + a * d, y + b + .06 * a * r.uniform(-1, 1)); f([('p', [q(-.62, -.10), q(0, -.09), q(.52, -.17), q(.70, -.04), q(.68, .08), q(.50, .18), q(0, .10), q(-.62, .12)])], (.08, .26, .16)[(i + j) % 3], .5, 8, 2.6, 1.0, soft=.5, rnd=.14)
            for v in (-.6, 0, .6): L_(o, s, [q(-.58, v * .10), q(0, v * .07), q(.62, v * .14)], .8, Z, taper=(.05, .3))
            for v in r.uniform(-1, 1, 6): L_(o, s, [q(.52, v * .14), q(.82, v * .22)], 1.3, Z, taper=(.1, .5))
            L_(o, s, [q(0, -.10), q(.02, .11)], 1.8, Z)
    f([('p', rect(2.25, 1.12, -2.25, .92))], .40, .3, 0, soft=.1)
    for cx, q in ((-1.35, .62), (1.35, .50)):
        c = np.array([cx * k, q]); a = np.linspace(0, 2 * np.pi, 30); w = q * (1 + .02 * np.sin(a * 2 + cx)); [L_(o, s, np.stack([c[0] + v * w * np.cos(a), q + v * w * np.sin(a)], 1), 2.0 if v == 1 else 1.0, Z, k=40) for v in (1, .84)]
        for t in np.linspace(.2, np.pi + .2, 6)[:-1]: L_(o, s, [c + .85 * q * np.array([np.cos(t), np.sin(t)]), c - .85 * q * np.array([np.cos(t), np.sin(t)])], 1.3, Z)
    man(X + 5.85 * k, Z - .3, k, (0, .91), (.02, 1.43), (.05, 1.62), ((.14, .5), (.20, 0)), ((-.12, .52), (-.28, .03)), ((-.14, 1.16), (-.34, 1.22)), ((.12, 1.12), (.18, .90)), **_S(top=.34, legs=.60, hatdark=.10))


def poles(x, zs, h=6.3):
    """telegraph poles beside the track, one thin wire"""
    for z in zs:
        def go(z=z): o, s = proj(P(x, z)), F / z; L_(o, s, [(0, 0), (.04, h)], max(1.4, .115 * s), z); L_(o, s, [(-.62, h - .55), (.66, h - .50)], max(1.1, .075 * s), z); [L_(o, s, [(d, h - .5), (d, h - .28)], max(1.2, .08 * s), z) for d in (-.5, .54)]
        add(z, go)
    for a, b in zip(zs[:-1], zs[1:]): u = np.linspace(0, 1, 14); add(b + .5, lambda a=a, b=b, u=u: E.line(proj(np.stack([x + .54 + 0 * u, h - .30 - 2.0 * u * (1 - u), a + (b - a) * u], 1)), .8, b * .9, wob=0, taper=(0, .3)))


def sheaf_carrier(X, Z, k=1):
    """a field hand in a straw hat carrying one tied sheaf against his chest in both arms"""
    o, s, m = man(X, Z, k, (0, .91), (-.03, 1.43), (.0, 1.62), ((.17, .5), (.25, 0)), ((-.13, .52), (-.33, .03)), ((.02, 1.12), (.24, 1.02)), ((.10, 1.14), (.26, 1.16)), **_S(top=.08, legs=.60, hatdark=.08, beard=True, tilt=2)); r = np.random.default_rng(4)
    q = np.array([.26 * k, .52]); _sheaf(o + q * (s, -s), s, Z, 0, .10 * k, 1.12, r, .10); f = lambda sh, *a, **p: E.form(o, s, sh, *a, **{**dict(Z=Z), **p}); f([cap((.02 * k, 1.30), (.06 * k, 1.08), .062, .052), cap((.06 * k, 1.08), (.32 * k, 1.12), .05, .036)], .08, .6, 30); f([('e', (.36 * k, 1.12), .048, .044)], .14, .4, 30, soft=.3)


def stooker(X, Z, k=1):
    """a second hand bending to stand a sheaf against the shock"""
    man(X, Z, k, (0, .88), (.27, 1.28), (.42, 1.43), ((.14, .48), (.10, 0)), ((-.12, .48), (-.28, .02)), ((.42, .98), (.62, .90)), ((.44, 1.02), (.66, .98)), **_S(top=.42, legs=.42, hat='slouch', hatdark=.40, tilt=-10)); o, s = proj(P(X, Z)), F / Z; _sheaf(o + np.array([.76 * k * s, 0]), s, Z, 0, .16 * k, 1.22, np.random.default_rng(9), .10); [E.form(o, s, [('e', (a * k, b), .046, .042)], .14, .4, 30, 3, .9, Z, .3) for a, b in ((.66, .90), (.70, 1.0))]


# ------------------------------------------------------------------ Olympia
def pier(A=(13., 0., 104.), B=(-36., 0., 72.), h=4.4, n=17):
    """a long timber pier on tall thin piles over the mud, a small plain shed near its far end"""
    A, B = np.array(A, float), np.array(B, float); d = (B - A) / np.linalg.norm(B - A); L = np.linalg.norm(B - A); r = np.random.default_rng(5); T = min(A[2], B[2])
    def go():
        for i in range(n + 1):
            p = A + (B - A) * i / n; w = max(1.8, .24 * F / p[2])
            for off, t in ((1.6, .7), (-.4, 1.)): q = p + np.array([0, 0, off]); E.line(proj([[q[0] + r.uniform(-.1, .1), -.1, q[2]], [q[0], h, q[2]]]), w * t, T, wob=.12, taper=(0, .01))
            if i % 3 == 1 and i < n: q = A + (B - A) * (i + 1) / n; E.line(proj([p + UP * .8, q + UP * (h - .2)]), w * .5, T, wob=.1, taper=(0, .01)); E.line(proj([q + UP * .8, p + UP * (h - .2)]), w * .5, T, wob=.1, taper=(0, .01))
        E.face(A + UP * (h - .25), d, UP, rect(L, .55), .46, .28, 'u', T * .99, 'board', 1.3)
        for i in range(0, n, 2): p = A + (B - A) * i / n; E.line(proj([p + UP * h, p + UP * (h + 1.0)]), 1.3, T * .985, wob=.05, taper=(0, .01))
        E.line(proj([A + UP * (h + .95), B + UP * (h + .95)]), 1.2, T * .985, wob=.2, k=60); c = A + d * (L - 9.5) + UP * (h + .3); E.face(c, d, UP, rect(6.4, 2.7), .18, .24, 'v', T * .98, 'board', 1.3, holes=[(1.0, .1, 2.3, 2.2, 'door'), (3.8, 1.0, 4.8, 2.0)]); E.face(c + UP * 2.6 - d * .3, d, np.array([0, .62, .78]), rect(7.0, 2.4), .34, .3, 'u', T * .98, 'shingle', 1.3)
    add(T, go)


def capitol(X=32., Z=108., g=None):
    """the pioneer Capitol: a plain white two-storey frame hall, gable end with a pillared porch and balcony toward us, a small square cupola with no steeple"""
    y0 = (gy(X, Z) if g is None else g) - .4
    def go():
        T = Z; w, h, rise, dp = 12., 7.8, 3.0, 20.; O = lambda x, y=0., z=0.: np.array([X + x, y0 + y, Z + z])
        E.face(O(-w / 2), ZZ, UP, rect(dp, h), .16, .26, 'u', T * 1.0, 'board', 1.2, holes=[(2 + 4.2 * i, a, 3.2 + 4.2 * i, a + 2.0) for i in range(4) for a in (1.4, 5.0)])
        E.face(O(-w / 2 - .4, h - .2, -.4), ZZ, np.array([w / 2 + .4, rise + .2, 0]) / np.hypot(w / 2 + .4, rise + .2), rect(dp + .8, np.hypot(w / 2 + .4, rise + .2)), .40, .3, 'u', T, 'shingle', 1.2)
        E.face(O(-w / 2), XX, UP, [(0, 0), (w, 0), (w, h), (w / 2, h + rise), (0, h)], .03, .26, 'u', T * .998, 'board', 1.3, holes=[(x, a, x + 1.15, a + 2.0) for x in (1.2, 3.4, 7.5, 9.7) for a in (1.4, 5.0)] + [(5.3, .4, 6.7, 3.2, 'door'), (5.4, 4.6, 6.6, 6.9, 'door')])
        for a, b in (((-w / 2 - .3, h - .1), (0, h + rise + .1)), ((0, h + rise + .1), (w / 2 + .3, h - .1))): E.line(proj([O(*a), O(*b)]), 2.4, T * .996, wob=.05, taper=(0, .01))
        for x in (-3.6, -1.3, 1.3, 3.6): E.face(O(x - .18, 0, -1.8), XX, UP, rect(.36, 7.4), .06, .4, 'v', T * .99, 'board', 1.2)
        for y, t in ((3.55, .3), (7.3, .42)): E.face(O(-4.1, y, -1.9), XX, UP, rect(8.2, t), .10, .3, 'u', T * .988, 'board', 1.2)
        for x in np.linspace(-3.9, 3.9, 14): E.line(proj([O(x, 3.8, -1.9), O(x, 4.6, -1.9)]), .9, T * .985, wob=0)
        E.line(proj([O(-4, 4.62, -1.9), O(4, 4.62, -1.9)]), 1.3, T * .985, wob=.05); E.face(O(-4.4, 0, -2.2), XX, UP, rect(8.8, .5), .5, .3, 'u', T * .985, 'board', 1.1)
        for x0, x1, a, b, t in ((-1.5, 1.5, h + rise - 1.3, h + rise + 1.0, .06), (-1.15, 1.15, h + rise + 1.0, h + rise + 3.0, .10)): E.face(O(x0, a, 1.2), XX, UP, rect(x1 - x0, b - a), t, .26, 'u', T * .995, 'board', 1.2, holes=[(.6, .3, x1 - x0 - .6, b - a - .3)] if t > .08 else ()); E.face(O(x0, a, 1.2), ZZ, UP, rect(2.6, b - a), .34, .26, 'u', T * .996, 'board', 1.1)
        o, s = proj(O(0, 0, 1.2)), F / (Z + 1.2); E.form(o, s, [('p', [(-1.6, h + rise + 3.0), (-.9, h + rise + 3.7), (.9, h + rise + 3.7), (1.6, h + rise + 3.0)])], .4, .3, 0, 2.8, 1.2, T * .994, .1)
    add(Z, go)


def firs(n=70, clear=((1180, 1440, 112),), z0=66, z1=300, seed=5, x0=.18):
    """fir and cedar woods on the right-hand hill, with an open patch in front of what must be seen"""
    r = np.random.default_rng(seed); seen = []; m = 0
    for _ in range(5000):
        if m >= n: break
        Z = float(np.exp(r.uniform(np.log(z0), np.log(z1)))); X = r.uniform(x0, .56) * Z; d = X - float(K.XR(Z)); hh = r.uniform(9, 16) * (1 if Z > 90 else .8); q = proj(P(X, Z)); px = hh * F / Z
        if d < .02 * Z or any(a - .10 * px < q[0] < b + .10 * px and Z < c for a, b, c in clear) or any(abs(q[0] - a) < .085 * (px + c) and abs(q[1] - bb) < .35 * (px + c) for a, bb, c in seen): continue
        seen.append((q[0], q[1], px)); m += 1; pine(X, Z, hh, int(r.integers(1e9)), r.uniform(0, .15))


def shells(n=70, x=(-10.5, 3.5), z=(13.4, 30), seed=2):
    """small native oysters lying in clumps on the mud"""
    def go():
        r = np.random.default_rng(seed)
        for _ in range(n // 6):
            Z = float(np.exp(r.uniform(np.log(z[0]), np.log(z[1])))); X = r.uniform(*x) * Z / 18
            for _ in range(int(r.integers(4, 9))): zz = Z + r.normal(0, .22); xx = X + r.normal(0, .30); o, s = proj(P(xx, zz)), F / zz; a = np.sort(r.uniform(0, 6.28, 7)); R_ = r.uniform(.035, .065); E.form(o, s, [('p', np.stack([np.cos(a) * R_ * 1.3, np.sin(a) * R_ * .6 + .02], 1))], .10, .7, 30, 2.6, 1.0, zz, .2, .05)
    add(z[1], go)


def _basket(o, s, Z, q, tone=.26):
    """a woven basket: outline q in metres, its weave drawn as short crossing strokes"""
    E.form(o, s, [('p', q)], tone, .5, 4, 2.8, 1.3, Z, .3, .1); x0, x1 = min(p[0] for p in q), max(p[0] for p in q); y0, y1 = min(p[1] for p in q), max(p[1] for p in q)
    for i in range(1, 5): y = y0 + (y1 - y0) * i / 5; g = .10 * (x1 - x0) * (1 - i / 5); L_(o, s, [(x0 + g + .02, y), ((x0 + x1) / 2, y - .015), (x1 - g - .02, y)], 1.0, Z)
    for i in range(1, 7): x = x0 + (x1 - x0) * i / 7; L_(o, s, [((x0 + x1) / 2 + (x - (x0 + x1) / 2) * .84, y0 + .02), (x, y1 - .02)], .9, Z)


def oyster_picker(X, Z, k=1):
    """a woman in a long skirt and shawl bending to the mud with one arm down, a woven basket in front of her"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); gshadow(X, Z, 1.4)
    _basket(o, s, Z, [u(.86, .02), u(.78, .36), u(1.34, .36), u(1.26, .02)]); L_(o, s, [u(.80, .36), u(.94, .58), u(1.18, .58), u(1.32, .36)], 2.2, Z); r = np.random.default_rng(3); [f([('e', u(x, .38 + .02 * (i % 2)), .05, .03)], .08, .5, 30, soft=.2) for i, x in enumerate((.90, .99, 1.08, 1.17, 1.25))]
    f([cap(u(.36, 1.06), u(.30, .76), .055, .046), cap(u(.30, .76), u(.40, .52), .045, .036)], .42, .5, 40)
    f([('p', [u(-.18, 1.02), u(-.34, .92), u(-.40, .52), u(-.40, .05), u(-.10, .01), u(.26, .04), u(.24, .42), u(.14, .84), u(.02, .98)])], .18, .55, 84, soft=1, rnd=.24); [L_(o, s, [u(a, .86), u(b, .10)], 1.2, Z) for a, b in ((-.24, -.30), (-.14, -.12), (-.02, .06))]
    f([('p', [u(-.22, .98), u(-.06, 1.18), u(.20, 1.31), u(.44, 1.30), u(.56, 1.18), u(.50, 1.00), u(.28, .90), u(.02, .84)])], .54, .5, 20, soft=1, rnd=.16)
    f([cap(u(.46, 1.10), u(.54, .74), .062, .050), cap(u(.54, .74), u(.60, .34), .048, .036)], .08, .6, 60); f([('e', u(.61, .29), .046, .044)], .16, .4, 30, soft=.3)
    f([cap(u(.50, 1.22), u(.60, 1.20), .05, .048)], .3, .3, 40, out=.8); head(E, o, s, u(.70, 1.18), -34 * k, k, Z, 'none', False, .5, .14); f([('p', [u(.50, 1.24), u(.56, 1.36), u(.68, 1.40), u(.80, 1.34), u(.84, 1.27), u(.74, 1.28), u(.64, 1.20), u(.60, 1.10), u(.52, 1.12)])], .40, .5, 40, soft=.5)


def burden_woman(X, Z, k=1):
    """a woman walking with a large woven burden basket on her back, its band across her forehead, a digging stick in one hand"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); gshadow(X, Z, 1.3)
    f([('p', [u(-.10, .98), u(-.24, .56), u(-.38, .06), u(-.26, .02), u(.22, .02), u(.30, .08), u(.18, .56), u(.14, .98)])], .52, .5, 84, soft=1, rnd=.24); [L_(o, s, [u(a, .86), u(b, .12)], 1.1, Z, white=True) for a, b in ((-.06, -.20), (.03, -.02), (.10, .16))]
    f([('p', [u(-.10, .95), u(-.08, 1.22), u(.02, 1.40), u(.16, 1.42), u(.25, 1.32), u(.24, 1.14), u(.15, .95)])], .12, .5, 70, soft=1, rnd=.13)
    _basket(o, s, Z, [u(-.26, .78), u(-.60, 1.38), u(-.08, 1.50), u(.02, 1.36), u(-.10, .84)], .30); L_(o, s, [u(-.60, 1.38), u(-.34, 1.47), u(-.08, 1.50)], 2.2, Z)
    head(E, o, s, u(.20, 1.55), -8 * k, k, Z, 'none', False, .5, .14); f([('p', [u(.06, 1.42), u(.04, 1.58), u(.10, 1.70), u(.22, 1.72), u(.31, 1.65), u(.26, 1.62), u(.16, 1.60), u(.13, 1.46)])], .72, .4, 50, soft=.5); L_(o, s, [u(-.40, 1.44), u(.06, 1.64), u(.28, 1.64)], 2.6, Z)
    f([cap(u(.14, 1.32), u(.24, 1.08), .058, .048), cap(u(.24, 1.08), u(.42, 1.06), .046, .035)], .10, .6, 30); L_(o, s, [u(.44, 0), u(.43, 1.34)], 3.4, Z); f([('e', u(.435, 1.06), .046, .044)], .16, .4, 30, soft=.3)


# ------------------------------------------------------------------ Redding
def bumper(x, z):
    """the end of the track: two short posts and a heavy crossbeam over the rail ends, a low heap of earth behind"""
    def go():
        o, s = proj(P(x, z)), F / z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=z, soft=.2), **q}); f([('p', [(-1.5, 0), (-1.1, .34), (-.4, .50), (.5, .46), (1.2, .30), (1.6, 0)])], .24, .7, 30, soft=.8)
        for q in (-.86, .80): f([('p', [(q - .14, 0), (q - .13, 1.18), (q + .13, 1.20), (q + .14, 0)])], .34, .5, 86, soft=.2)
        f([('p', [(-1.30, .72), (-1.28, 1.06), (1.28, 1.02), (1.30, .69)])], .16, .5, 2, soft=.2); [L_(o, s, [(a, .80), (a + .5, .79)], 1.0, z) for a in (-1.1, -.3, .5)]
    add(z, go)


def coach(X, Z, k=1):
    """a Concord stagecoach side on with its four horses; k = the way they face. X: middle of the coach body"""
    def go():
        o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); a, b = sorted((X - 2 * k, X + 7 * k)); shadow([P(a, Z), P(b, Z), P(b + .5, Z + .9), P(a + .4, Z + .9)], Z * .995, .5)
        for dx, d, y in ((5.95, .66, .10), (3.50, .70, .10), (5.60, .20, 0), (3.15, .42, 0)):
            q = o + np.array([dx * k, -y]) * s; beast(q, s, Z, d, 'horse', -k); g = lambda *p, q=q: q + np.array([p[0] * k, -p[1]]) * s
            E.line([g(.60, .92), g(.70, 1.20), g(.62, 1.52)], 4.2, Z, wob=0, taper=(0, .01)); E.line([g(.66, 1.06), g(.0, 1.04), g(-.72, 1.02)], 1.8, Z, wob=0, taper=(0, .01), white=d > .5); E.line([g(.06, 1.42), g(.03, 1.10), g(.05, .86)], 1.8, Z, wob=0, taper=(0, .01), white=d > .5); E.line([g(1.05, 1.62), g(1.10, 1.40), g(.60, 1.44), g(-.72, 1.40)], 1.2, Z, wob=0, taper=(0, .01), white=d > .5)
        L_(o, s, [u(1.3, .72), u(4.9, .86)], 3.0, Z)
        L_(o, s, [u(-1.75, 1.02), u(-.8, .76), u(.6, .74), u(1.7, 1.0)], 4.0, Z)
        f([('p', [u(-1.22, 1.92), u(-1.62, 1.74), u(-1.98, 1.30), u(-1.92, .96), u(-1.16, .98)])], .56, .4, 30, soft=.5, rnd=.2)
        f([('p', [u(-1.10, 1.02), u(-1.27, 1.42), u(-1.30, 1.86), u(-1.22, 2.26), u(.0, 2.34), u(1.18, 2.26), u(1.27, 1.84), u(1.20, 1.40), u(1.02, 1.02), u(.55, .86), u(-.60, .86)])], .30, .5, 3, 3, 1.5, soft=.5, rnd=.5)
        for x0, x1 in ((-1.10, -.48), (-.26, .26), (.48, 1.10)): f([('p', [u(x0, 1.58), u(x0 + .02, 2.10), u(x1 - .02, 2.10), u(x1, 1.58)])], .88, .1, 60, 2.6, 1.6, soft=.4); L_(o, s, [u(x0 + .05, 1.64), u(x0 + .30, 2.04)], 1.0, Z, white=True)
        L_(o, s, [u(-.34, 2.18), u(-.36, 1.5), u(-.30, .96), u(.30, .96), u(.36, 1.5), u(.34, 2.18)], 1.8, Z); f([('e', u(.24, 1.40), .035, .03)], .1, .2, 0); L_(o, s, [u(-1.28, 1.48), u(0, 1.44), u(1.24, 1.46)], 1.4, Z)
        f([('p', [u(1.16, 1.42), u(1.86, 1.40), u(2.16, 1.18), u(2.22, 1.28), u(1.96, 1.62), u(1.74, 1.66), u(1.72, 2.02), u(1.58, 2.04), u(1.54, 1.74), u(1.18, 1.72)])], .42, .5, 20, soft=.3)
        for x in (-1.1, -.4, .4, 1.1): L_(o, s, [u(x, 2.30), u(x, 2.52)], 1.8, Z)
        for q, t in (([(-.95, 2.30), (-.95, 2.66), (-.18, 2.66), (-.18, 2.31)], .30), ([(.02, 2.32), (.0, 2.54), (.30, 2.64), (.66, 2.55), (.68, 2.31)], .10)): f([('p', [u(*p) for p in q])], t, .5, 10, soft=.3)
        for x in (-.76, -.38): L_(o, s, [u(x, 2.32), u(x, 2.65)], 1.3, Z)
        L_(o, s, [u(-1.2, 2.50), u(1.16, 2.50)], 2.0, Z); L_(o, s, [u(-1.3, 2.28), u(0, 2.35), u(1.26, 2.28)], 2.8, Z); L_(o, s, [u(-.20, .74), u(.20, .74)], 3.0, Z)
        for cx, q, n in ((-1.18, .76, 7), (1.34, .58, 6)):
            c = np.array([cx * k, q]); t = np.linspace(0, 2 * np.pi, 50); w = q * (1 + .012 * np.sin(t * 2 + cx) + .008 * np.sin(t * 5)); f([('p', np.stack([c[0] + w * np.cos(t), q + w * np.sin(t)], 1))], .0, .25, 40, 3, 1.0, soft=.1)
            for v, ww in ((1, 3.0), (.88, 1.3)): L_(o, s, np.stack([c[0] + v * w * np.cos(t), q + v * w * np.sin(t)], 1), ww, Z, k=60)
            for t_ in np.linspace(.15, np.pi + .15, n)[:-1]: d_ = np.array([np.cos(t_), np.sin(t_)]); L_(o, s, [c + .88 * q * d_, c - .88 * q * d_], 1.9, Z)
            f([('e', tuple(c), .09, .085)], .5, .3, 20, soft=.2)
    add(Z, go)


def trunk_lifter(X, Z, k=1):
    """the stage driver in a heavy coat heaving a trunk up toward the boot of the coach"""
    o, s, m = man(X, Z, k, (0, .90), (-.04, 1.42), (.02, 1.61), ((.18, .5), (.22, 0)), ((-.14, .52), (-.34, .03)), ((.06, 1.10), (.30, 1.02)), ((.12, 1.14), (.34, 1.10)), **_S(top=.46, legs=.60, hatdark=.40, beard=True, coat=.16, braces=False, tilt=4)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([('p', [(.20 * k, 1.04), (.92 * k, 1.12), (.90 * k, 1.52), (.18 * k, 1.44)])], .10, .4, 6, 3, 1.4, soft=.2); [L_(o, s, [(x * k, y), ((x - .015) * k, y + .40)], 2.2, Z) for x, y in ((.36, 1.06), (.74, 1.10))]; L_(o, s, [(.19 * k, 1.34), (.91 * k, 1.42)], 1.2, Z)
    f([cap((-.02 * k, 1.30), (.08 * k, 1.06), .072, .06), cap((.08 * k, 1.06), (.32 * k, 1.03), .056, .040)], .40, .5, 30); f([('e', (.36 * k, 1.03), .05, .044)], .12, .4, 30, soft=.3)


def prospector(X, Z, k=1):
    """a prospector waiting with his bedroll slung on his back and a pick in one hand"""
    o, s, m = man(X, Z, k, (0, .92), (0, 1.43), (.03, 1.63), ((.06, .5), (.12, 0)), ((-.06, .5), (-.14, .02)), ((.06, 1.14), (.24, 1.06)), ((.12, 1.13), (.16, .90)), **_S(top=.16, legs=.52, hatdark=.36, beard=True, braces=False)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([cap((-.30 * k, 1.02), (-.18 * k, 1.50), .105, .10)], .10, .6, 100, 3, 1.3, soft=.4, rnd=.1); [L_(o, s, [((-.40 + .12 * t) * k, 1.10 + .30 * t), ((-.18 + .10 * t) * k, 1.04 + .30 * t)], 1.8, Z) for t in (0, 1)]; L_(o, s, [(-.16 * k, 1.50), (.10 * k, 1.38), (.02 * k, 1.02), (-.24 * k, .98)], 2.0, Z)
    L_(o, s, [(.27 * k, .04), (.25 * k, 1.12)], 3.6, Z); f([('p', [(-.02 * k, .10), (.14 * k, .03), (.28 * k, .0), (.42 * k, .04), (.56 * k, .13), (.40 * k, .10), (.27 * k, .08), (.12 * k, .10)])], .7, .2, 0, soft=.2); f([('e', (.25 * k, 1.06), .048, .044)], .12, .4, 30, soft=.3)


def bag_porter(X, Z, k=-1):
    """a depot porter walking with a small carpet bag"""
    o, s, m = man(X, Z, k, (0, .91), (.02, 1.43), (.05, 1.62), ((.16, .5), (.22, 0)), ((-.13, .52), (-.32, .03)), ((.0, 1.12), (.08, .84)), ((.14, 1.13), (.22, .92)), **_S(top=.06, legs=.58, hat='cap', hatdark=.6)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([('p', [(-.10 * k, .42), (-.12 * k, .62), (-.04 * k, .72), (.24 * k, .72), (.32 * k, .62), (.30 * k, .42)])], .26, .5, 60, 2.8, 1.4, soft=.5, rnd=.1); L_(o, s, [(.02 * k, .71), (.06 * k, .82), (.14 * k, .82), (.18 * k, .71)], 2.0, Z); L_(o, s, [(-.10 * k, .56), (.31 * k, .56)], 1.2, Z); f([('e', (.09 * k, .83), .044, .04)], .12, .4, 30, soft=.3)


def oak(X, Z, h=7, seed=1): MORE.leafy(X, Z, h, seed, .52)


# ------------------------------------------------------------------ Virginia City, Montana
def tailings(X, Z, w=5., h=1.5, seed=1):
    """a hump of washed gravel and cobbles left by the placer diggings"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; u = np.linspace(-1, 1, 19); y = h * np.maximum(0, 1 - np.abs(u) ** 1.7) * (1 + .12 * np.sin(u * 7 + seed)) + r.normal(0, .03, 19) * h; gshadow(X, Z, w * .5); E.form(o, s, [('p', [(-w / 2, -.05)] + list(zip(u * w / 2, np.maximum(y, 0))) + [(w / 2, -.05)])], .20, .6, 30, 3.0, 1.1, Z, .6, h * .8)
        for _ in range(int(26 + 60 * min(1, 24 / Z))):
            v = r.uniform(-.94, .94); t = r.random() ** .8; yy = t * np.interp(v, u, y) * .94; R_ = r.uniform(.05, .15) * (1.15 - .5 * t); a = np.sort(r.uniform(0, 6.28, 7)); E.form(o, s, [('p', np.stack([v * w / 2 + np.cos(a) * R_, yy + np.sin(a) * R_ * .65], 1))], .12, .75, 35, 2.8, .9, Z, .3, R_)
    add(Z, go)


def print_shop(X=-12.5, Z=47., w=8.6):
    """an old log printing house: gable end toward us with a plain pointed door and windows, a low stone room at its side"""
    y0 = gy(X, Z) - .2
    def go():
        T = Z; O = lambda x, y=0., z=0.: np.array([X + x, y0 + y, Z + z]); h, rise, d = 3.9, 3.0, 11.; o, s = proj([X, y0, Z]), F / Z; shadow([O(w / 2), O(w / 2 + 3, 0, .5), O(w / 2 + 3, 0, d), O(w / 2, 0, d)], T * 1.01, .5)
        arch = lambda x, y, a, b, t=.88: E.form(o, s, [('p', [(x - a / 2, y), (x - a / 2, y + b * .62), (x - a * .28, y + b * .86), (x, y + b), (x + a * .28, y + b * .86), (x + a / 2, y + b * .62), (x + a / 2, y)])], t, .1, 88, 2.8, 1.4, T * .985, .1)
        E.face(O(w / 2 + 3.6, 0, 3.5), ZZ, UP, rect(7, 2.9), .40, .42, 'u', T, 'shingle', 1.2); E.face(O(w / 2, 0, 3.0), XX, UP, rect(3.6, 3.0), .14, .42, 'u', T * .999, 'shingle', 1.3, holes=[(1.3, .9, 2.3, 2.1)]); E.face(O(w / 2, 2.9, 2.7), XX, np.array([0, .5, .87]), rect(3.9, 3.2), .30, .3, 'u', T * .998, 'shingle', 1.2)
        E.face(O(w / 2), ZZ, UP, rect(d, h), .40, .30, 'u', T, 'log', 1.2, holes=[(2, 1.0, 3, 2.3), (6, 1.0, 7, 2.3)]); rv = np.array([-w / 2 - .4, rise + .3, 0]); E.face(O(w / 2 + .4, h - .3, -.3), ZZ, rv / np.linalg.norm(rv), rect(d + .6, np.linalg.norm(rv)), .46, .3, 'u', T, 'shingle', 1.3)
        E.face(O(-w / 2), XX, UP, [(0, 0), (w, 0), (w, h), (w / 2, h + rise), (0, h)], .12, .30, 'u', T * .99, 'log', 1.4)
        E.face(O(-.95, .1, -.05), XX, UP, rect(1.9, 2.5), .30, .24, 'v', T * .985, 'board', 1.8, holes=[(1.0, .02, 1.02, 2.48, 'blank')]); [arch(x, .9, 1.0, 2.2) for x in (-2.7, 2.7)]; E.face(O(-.5, 4.0, -.05), XX, UP, rect(1.0, 1.3), .55, .24, 'v', T * .985, 'board', 1.5); [L_(o, s, [(x, .95), (x, 2.9)], 1.0, T * .98, white=True) for x in (-2.7, 2.7)]
        for a, b in (((-w / 2 - .4, h - .3), (0, h + rise + .1)), ((0, h + rise + .1), (w / 2 + .4, h - .3))): L_(o, s, [a, b], 3.4, T * .98)
        E.form(o, s, [('p', [(1.5, h + 1.2), (1.5, h + rise + 1.4), (2.2, h + rise + 1.4), (2.2, h + 1.0)])], .34, .4, 0, 2.6, 1.2, T * 1.001, .1)
    add(Z, go)


def barrow_miner(X, Z, k=1):
    """an old miner in a rough wool coat pushing a wooden wheelbarrow with his bedroll, pick and gold pan in it"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); gshadow(X + .8 * k, Z, 1.4); t = np.linspace(0, 2 * np.pi, 34); w = .25 * (1 + .02 * np.sin(2 * t) + .015 * np.sin(5 * t))
    for v, ww in ((1, 3.0), (.80, 1.2)): L_(o, s, np.stack([1.62 * k + v * w * np.cos(t), .25 + v * w * np.sin(t)], 1), ww, Z, k=44)
    for a in (.3, 1.35, 2.4): L_(o, s, [u(1.62 + .2 * np.cos(a), .25 + .2 * np.sin(a)), u(1.62 - .2 * np.cos(a), .25 - .2 * np.sin(a))], 1.8, Z)
    L_(o, s, [u(1.06, 1.02), u(1.50, 1.30)], 3.2, Z); f([('p', [u(1.36, 1.38), u(1.46, 1.34), u(1.56, 1.22), u(1.62, 1.08), u(1.54, 1.20), u(1.44, 1.28)])], .7, .2, 0, soft=.2)
    f([cap(u(.74, .86), u(1.28, .92), .135, .13)], .10, .6, 84, 3, 1.3, soft=.4, rnd=.12); [L_(o, s, [u(x, 1.02), u(x + .03, .74)], 2.0, Z) for x in (.86, 1.14)]
    f([('p', [u(.66, .40), u(.55, .76), u(1.46, .82), u(1.32, .42)])], .30, .4, 4, 2.8, 1.5, soft=.2); L_(o, s, [u(.60, .58), u(1.40, .62)], 1.2, Z); L_(o, s, [u(.72, .42), u(.68, .02)], 3.2, Z); L_(o, s, [u(.36, .80), u(.80, .64), u(1.62, .27)], 3.6, Z)
    man(X, Z - .02, k, (0, .89), (.08, 1.39), (.17, 1.57), ((.18, .5), (.28, 0)), ((-.14, .52), (-.36, .03)), ((.12, 1.08), (.34, .82)), ((.18, 1.10), (.38, .84)), **_S(top=.36, legs=.56, hatdark=.40, beard=True, coat=.22, braces=False, tilt=-6))


def sweeper(X, Z, k=-1):
    """a storekeeper in a long white apron sweeping the boardwalk"""
    o, s, m = man(X, Z, k, (0, .92), (.06, 1.42), (.12, 1.60), ((.08, .5), (.14, 0)), ((-.08, .5), (-.20, .02)), ((.10, 1.12), (.24, 1.18)), ((.20, 1.12), (.38, .92)), up=.16, **_S(top=.34, legs=.58, hat='bowler', hatdark=.7, beard=True, braces=False, tilt=-6)); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})
    f([('p', [(.08 * k, 1.24), (-.02 * k, .92), (-.05 * k, .36), (.24 * k, .34), (.20 * k, .90), (.20 * k, 1.24)])], .02, .3, 84, soft=.5); L_(o, s, [(.20 * k, 1.30), (.66 * k, .24)], 3.4, Z); f([('p', [(.60 * k, .26), (.72 * k, .30), (.94 * k, .02), (.62 * k, .0)])], .30, .4, 70, 2.8, 1.3, soft=.3); [L_(o, s, [(.66 * k, .24), ((.66 + .08 * i) * k, .02)], 1.0, Z) for i in range(4)]
    for q in ((.25, 1.18), (.38, .90)): f([('e', (q[0] * k, q[1]), .046, .042)], .14, .4, 30, soft=.3)


K.POSES.update({
    'burro_rider': ([(-.70, 1.08, 2.10)], one(burro_rider)), 'ford_walker': ([(-.58, .46, 1.74)], one(ford_walker)), 'sheaf_carrier': ([(-.36, .62, 1.86)], one(sheaf_carrier)), 'stooker': ([(-.36, .98, 1.68)], one(stooker)),
    'oyster_picker': ([(-.42, 1.36, 1.42)], one(oyster_picker)), 'burden_woman': ([(-.62, .48, 1.74)], one(burden_woman)), 'trunk_lifter': ([(-.38, .94, 1.86)], one(trunk_lifter)), 'prospector': ([(-.42, .56, 1.86)], one(prospector)), 'bag_porter': ([(-.36, .36, 1.80)], one(bag_porter)),
    'barrow_miner': ([(-.42, 1.90, 1.82)], one(barrow_miner)), 'sweeper': ([(-.30, .96, 1.98)], one(sweeper))})
K.FAR.update({'rack': rack})
