"""more2.py: pieces added for the second batch of towns (Denver, Fort Benton, Helena, Tucson, Sacramento). Same units and rules as kit.py."""
import numpy as np
import kit as K
from kit import *
import more as MORE
from more import ZZ, XX, rect, one, px_shape, rail, _S

_w, _d = K._w, K._d
K.KINDS.update({
    'outfitter': (8.0, dict(d=9, h=3.4, rise=1.4, front=[_d(3.0, 1.9, 2.7)] + _w(.7, 5.6, w=1.6, y=.8, t=2.5), side=[(2.0, 1.0, 3.0, 2.4), (5.4, 1.0, 6.4, 2.4)], ff=5.6, cornice=True, awning=3.15, roof='shingle', tone=(.14, .40))),
    'arcade': (11., dict(d=13, h=10.6, rise=.5, front=[_d(.7, 1.6, 3.3), _d(3.4, 1.6, 3.3), _d(6.1, 1.6, 3.3), _d(8.8, 1.4, 3.3)] + sum([_w(.9, 3.0, 5.1, 7.2, 9.2, y=a, t=a + 2.0, w=.95) for a in (4.6, 7.8)], []), side=sum([_w(2, 5.5, 9, y=a, t=a + 1.9) for a in (4.6, 7.8)], []), lside=sum([_w(1.6, 5.8, 10, y=a, t=a + 1.9) for a in (1.0, 4.6, 7.8)], []), ff=11.6, style='shingle', pitch=.3, cornice=True, tone=(.26, .46))),
    'stone2': (8.4, dict(d=11, h=6.8, rise=.6, front=[_d(1.0, 1.5, 3.0), _d(3.5, 1.4, 3.0), _d(5.9, 1.5, 3.0)] + _w(1.6, 5.4, y=4.3, t=6.1, w=1.1), side=_w(2.4, 6.4, y=4.3, t=6.0), lside=_w(1.6, 7.6, y=1.0, t=2.6) + _w(1.6, 4.6, 7.6, y=4.3, t=6.0), ff=7.9, style='shingle', pitch=.44, cornice=True, awning=3.3, tone=(.16, .40)))})


# ------------------------------------------------------------------ Helena
def fire_tower(X, Z, h=7.6):
    """a bare braced timber lookout tower: four leaning legs, crossed braces, an open platform with a rail"""
    def go():
        g = gy(X, Z); b, t = 1.9, .95; T = Z
        c = lambda sx, sz, v: np.array([X + sx * (b + (t - b) * v), g + h * v * .86, Z + sz * (b + (t - b) * v)]); ln = lambda p, q, w, tn=(0, .01): E.line(proj([p, q]), max(1.3, w * F / Z), T, wob=.12, taper=tn)
        for sz in (1, -1):
            for i in range(3):
                a, d = i / 3, (i + 1) / 3
                for sx in (1, -1): ln(c(sx, sz, a), c(-sx, sz, d), .10)
                ln(c(-1, sz, d), c(1, sz, d), .13)
            for sx in (1, -1): ln(c(sx, sz, -.05), c(sx, sz, 1), .24)
        for sx in (1, -1):
            for i in range(3): ln(c(sx, 1, i / 3), c(sx, -1, (i + 1) / 3), .09)
        y = g + h * .86; w = 1.45
        E.face(np.array([X - w, y, Z - w]), XX, UP, rect(2 * w, .22), .55, .2, 'u', T * .99, 'board', 1.2)
        for x in (-w, -w / 2, 0, w / 2, w): ln(np.array([X + x, y, Z - w]), np.array([X + x, y + 1.05, Z - w]), .09)
        for v in (.55, 1.05): ln(np.array([X - w, y + v, Z - w]), np.array([X + w, y + v, Z - w]), .10)
    add(Z, go)


def hill_house(X, Z, yaw=0, kind='cabin', w=None):
    ww, q = K.KINDS[kind]; q = dict(q); q.pop('smoke', None); house(X, Z, yaw, w or ww, rise=q.pop('rise'), h=q.pop('h'), d=q.pop('d'), **q)


def stone_sitter(X, Z, k=1):
    """a laborer sitting on a hillside stone, lunch pail beside him"""
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.3); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: tuple(np.array(p) * (k, 1))
    f([('p', [u(-.52, 0), u(-.56, .20), u(-.42, .40), u(-.20, .47), u(.10, .45), u(.24, .33), u(.30, .12), u(.26, 0)])], .30, .7, 35, soft=.8, rnd=.25)
    f([cap(u(-.06, .56), u(.36, .54), .11, .085), cap(u(.36, .54), u(.40, .20), .078, .062)], .56, .5, 80); boots(o, s, [u(.41, 0)], k, Z)
    f([('p', [u(-.24, .48), u(-.27, .80), u(-.20, 1.03), u(-.04, 1.10), u(.10, 1.05), u(.13, .85), u(.10, .48)])], .12, .62, 72, soft=1.1, rnd=.15); L_(o, s, [u(-.12, .52), u(-.12, .82), u(.02, 1.08)], 2.2, Z)
    f([cap(u(-.02, 1.00), u(.10, .76), .062, .052), cap(u(.10, .76), u(.32, .68), .05, .038)], .14, .6, 10); f([('e', u(.35, .67), .045, .04)], .12, .4, 30, soft=.3)
    head(E, o, s, u(.05, 1.23), 0, k, Z, 'cap', False, .6, .12)
    f([('p', [u(.62, 0), u(.60, .24), u(.86, .24), u(.84, 0)])], .30, .5, 88, soft=.3, rnd=.1); L_(o, s, [u(.62, .24), u(.66, .40), u(.80, .40), u(.85, .24)], 1.3, Z)


def watchman(X, Z, k=1):
    """a fire watchman in a wool coat, one hand at his brow, looking over the roofs"""
    man(X, Z, k, (0, .92), (0, 1.44), (.03, 1.64), ((.07, .5), (.14, 0)), ((-.06, .5), (-.14, .02)), ((-.10, 1.14), (-.02, .88)), ((.24, 1.42), (.16, 1.63)), top=.56, legs=.44, hat='slouch', hatdark=.4, skin=.10, beard=True, coat=.28, braces=False, tilt=4)


# ------------------------------------------------------------------ Denver
def mule_packer(X, Z, k=1):
    """a prospector tying a blanket roll on a standing pack mule; the mule's head points the way k says"""
    zb = Z + .45; mx = X + 1.05 * k
    def mule():
        o, s = proj(P(mx, zb)), F / zb * .96; gshadow(mx, zb, 1.9); beast(o, s, zb, .46, 'horse', -k); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=zb), **q}); u = lambda *p: tuple(np.array(p) * (k, 1))
        for d in (-.05, .05): f([('p', [u(.86 + d, 1.68), u(.84 + d * 1.6, 2.02), u(.80 + d, 1.72)])], .42, .4, 80)
        f([('p', [u(-.40, .86), u(-.44, 1.22), u(-.30, 1.46), u(.0, 1.52), u(.30, 1.44), u(.40, 1.20), u(.36, .86), u(0, .80)])], .10, .6, 82, soft=1.1, rnd=.22)
        f([cap(u(-.42, 1.58), u(.34, 1.60), .12, .115)], .50, .6, 86, soft=.6); [L_(o, s, [u(x, 1.70), u(x + .03, 1.47)], 2.0, zb) for x in (-.22, .14)]
        for q in ([(-.36, 1.24), (0, 1.12), (.36, 1.24)], [(-.10, 1.48), (-.06, 1.1), (-.10, .82)], [(.18, 1.46), (.14, 1.1), (.18, .82)]): L_(o, s, [u(*p) for p in q], 1.5, zb)
    add(zb, mule)
    def go():
        o, s, m = man(X, Z, k, (0, .91), (.07, 1.43), (.12, 1.62), ((.12, .5), (.18, 0)), ((-.12, .5), (-.28, .02)), ((.22, 1.30), (.46, 1.42)), ((.30, 1.36), (.60, 1.52)), **_S(top=.46, coat=.10, legs=.58, hatdark=.12, beard=True, braces=False, tilt=2))
        L_(o, s, [(.46 * k, 1.42), (.62 * k, 1.60), (.70 * k, 1.44)], 1.6, Z)
    add(Z, go)


def lead_man(X, Z, k=-1):
    """a traveler in a long coat holding the mule's lead rope; k = toward the mule"""
    o, s, m = man(X, Z, k, (0, .92), (0, 1.44), (.03, 1.64), ((.05, .5), (.10, 0)), ((-.05, .5), (-.12, .02)), ((.10, 1.14), (.30, 1.10)), ((-.10, 1.13), (-.06, .88)), top=.62, legs=.40, hat='slouch', hatdark=.40, skin=.10, coat=.46, braces=False)
    q = proj(P(X, Z)); a = q + np.array([.31 * k * s, -1.10 * s]); zb = Z + .3; b = proj(P(X + .95 * k, zb)) + (0, -1.30 * F / zb); E.line([a, (a + b) / 2 + (0, 10), b], 1.5, Z, wob=0, taper=(0, .01))


def shop_man(X, Z, k=-1):
    """an outfitter in an apron with a sack in his arms"""
    o, s, m = man(X, Z, k, (0, .92), (-.02, 1.43), (.02, 1.62), ((.05, .5), (.09, 0)), ((-.06, .5), (-.14, .02)), ((.02, 1.10), (.22, 1.04)), ((.10, 1.12), (.24, 1.12)), top=.10, legs=.60, hat='bowler', hatdark=.7, skin=.12, beard=True, braces=False)
    E.form(o, s, [('p', [(-.02 * k, 1.20), (-.10 * k, .90), (-.12 * k, .42), (.20 * k, .42), (.18 * k, .90), (.13 * k, 1.20)])], .02, .25, 84, 3, 1.1, Z, .5)
    E.form(o, s, [('p', [(.08 * k, .94), (.40 * k, .94), (.45 * k, 1.16), (.36 * k, 1.36), (.40 * k, 1.46), (.20 * k, 1.46), (.23 * k, 1.36), (.06 * k, 1.16)])], .08, .5, 40, 3, 1.3, Z, .8, .2); E.form(o, s, [('e', (.25 * k, 1.04), .05, .042)], .12, .4, 30, 3, .9, Z, .3)


# ------------------------------------------------------------------ Tucson
def saguaro(X, Z, h, seed):
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; w = .045 * h + .06; sh = [cap((0, 0), (.02 * h, h), w, w * .85)]
        for sd in ((-1, 1) if seed % 3 else (1,)): y = h * r.uniform(.38, .56); x = sd * h * r.uniform(.13, .19); sh += [cap((0, y), (x, y + .03 * h), w * .7, w * .7), cap((x, y + .03 * h), (x * 1.04, y + h * r.uniform(.22, .36)), w * .72, w * .6)]
        E.form(o, s, sh, .52, .5, 88, 2.4, 1.1, Z, .5, w)
    add(Z, go)


def palo_verde(X, Z, h, seed):
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z
        for i in range(7): a = r.uniform(-.8, .8); L_(o, s, [(0, 0), (a * h * .3, h * .4), (a * h * .7, h * r.uniform(.6, .85))], max(1.0, .05 * s), Z, wob=.3, taper=(0, .6))
        for i in range(16): x = r.uniform(-.7, .7) * h; E.form(o, s, [('e', (x, h * (.80 - .25 * (x / h) ** 2) + r.uniform(-.1, .1) * h), h * r.uniform(.09, .15), h * r.uniform(.05, .08))], .22, .5, 40, 2.4, .5, Z, .6, .1 * h)
    add(Z, go)


def old_wall(x0=-20., x1=-9., Z=35., h=2.6, th=1.0):
    """a broken, weathered piece of the old presidio wall across the view: crumbled top, one fallen gap, rubble at its foot"""
    def go():
        r = np.random.default_rng(6); L = x1 - x0; n = 60; u = np.linspace(0, 1, n); top = h * (.80 + .14 * np.sin(u * 7 + .8) + .05 * np.sin(u * 23) - .52 * np.exp(-((u - .66) / .055) ** 4) - .45 * np.exp(-(u / .05) ** 2) - .35 * np.exp(-((u - 1) / .04) ** 2)) + np.repeat(r.normal(0, .07, n // 3), 3)
        shadow([(x0, 0, Z), (x1 + 1.4, 0, Z), (x1 + 1.8, 0, Z + 1.2), (x0, 0, Z + 1)], Z * .99, .5)
        K.plaster(np.array([x0, -.1, Z]), XX, UP, [(0, 0), (L, 0)] + list(zip((L * u)[::-1], top[::-1])), .24, Z); K.plaster(np.array([x1, -.1, Z]), ZZ, UP, [(0, 0), (th, 0), (th, top[-1] * .8), (0, top[-1])], .5, Z)
        o, s = proj([x0, 0, Z]), F / Z
        for y in np.arange(.35, h, .32):
            for a in np.arange(r.uniform(0, .5), L, .62):
                k = int(a / L * (n - 1))
                if y < top[k] - .22 and r.random() < .55: L_(o, s, [(a, y), (a + r.uniform(.25, .55), y + r.uniform(-.02, .02))], 1.1, Z * .99, wob=.3, taper=(.1, .3))
        for a in np.concatenate([r.uniform(0, L, 16), r.uniform(.58, .76, 9) * L]): w = r.uniform(.12, .3); E.form(o, s, [('p', [(a - w, -.05), (a - w * .8, w * .5), (a + w * .2, w * .75), (a + w * .9, w * .45), (a + w, -.05)])], .2, .6, 35, 2.8, .9, Z * .98, .5, .15)
    add(Z, go)


def ramada(X, Z, w=4.6, d=3.2, h=2.5):
    """a rough pole shade with a brush roof"""
    def go():
        shadow([(X - w / 2, 0, Z), (X + w / 2 + .8, 0, Z), (X + w / 2 + 1.0, 0, Z + d), (X - w / 2, 0, Z + d)], Z * .99, .6)
        for z in (Z + d, Z):
            for x in (-.5, 0, .5): E.line(proj([[X + x * w, 0, z], [X + x * w * .98, h, z]]), max(1.8, .13 * F / z), Z, wob=.3, taper=(0, .01))
        E.face(np.array([X - w / 2 - .3, h, Z - .2]), XX, UP, rect(w + .6, .34), .62, .4, 'u', Z * .99, 'board', 1.1); o, s = proj([X, h + .3, Z]), F / Z; r = np.random.default_rng(3)
        for i in range(46): x = r.uniform(-.55, .55) * w; L_(o, s, [(x, -.1), (x + r.uniform(-.3, .3), r.uniform(.05, .26))], 1.2, Z * .98, wob=.2, taper=(.05, .6))
    add(Z, go)


def water_seller(X, Z, k=-1):
    """a water seller leading a burro with a wooden water keg roped to each side"""
    zb = Z + .35; bx = X - 1.75 * k; o, s = proj(P(bx, zb)), F / zb * .86; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=zb), **q})
    gshadow(bx, zb, 1.7); beast(o, s, zb, .36, 'horse', -k)
    for d in (-.05, .05): f([('p', [((.86 * k) + d, 1.66), ((.84 * k) + d * 1.6, 1.98), ((.80 * k) + d, 1.70)])], .3, .4, 80)
    f([('p', [(-.44, 1.36), (-.38, 1.50), (.38, 1.50), (.44, 1.36)])], .5, .4, 10, soft=.4)
    f([('p', [(-.42, .86), (-.47, 1.08), (-.42, 1.32), (.42, 1.34), (.48, 1.10), (.42, .88)])], .20, .65, 2, soft=.7, rnd=.2)
    for x in (-.33, -.14, .14, .33): L_(o, s, [(x, .86), (x * 1.04 - .012, 1.10), (x, 1.34)], 2.0, zb)
    for x in (-.22, .22): L_(o, s, [(x, 1.52), (x + .02, .84)], 1.5, zb)
    ho, hs, m = man(X, Z, k, (0, .90), (.03, 1.42), (.09, 1.61), ((.18, .5), (.26, 0)), ((-.13, .52), (-.33, .03)), ((-.14, 1.12), (-.30, .98)), ((.14, 1.12), (.20, .92)), **_S(top=.04, legs=.08, hatdark=.10, braces=False))
    q = proj(P(X, Z)); a, b = q + np.array([-.31 * k * F / Z, -.98 * F / Z]), o + np.array([1.14 * k * s, -1.32 * s]); E.line([a, (a + b) / 2 + (0, 9), b], 1.4, Z, wob=0, taper=(0, .01))


# ------------------------------------------------------------------ river landings: Fort Benton, Sacramento
def bank_ground():
    """a bare earth levee sloping to the river: uneven waterline, open water, ruled sky"""
    r = np.random.default_rng(getattr(G, 'SEED', 7)); base = curve([12, 18, 27, 40, 60, 112], 8.6 + np.array([.3, -.25, .35, -.4, .3, 0])); K.edge = lambda Z: base(np.asarray(Z, float)) + .16 * nz(0 * np.asarray(Z, float) + 9, Z, 5)
    b = (0, 0, W, H); X, Y = E.grid(b); dy = np.maximum(Y - K.G.HY, .02); Zd = F * CAM / dy; Xd = (X - K.G.CX) / F * Zd; Zs = F * (CAM - SEA) / dy; below = Y > K.G.HY; ed = K.edge(np.minimum(Zd, 600)); deck = below & (Zd < 600) & (Xd < ed); sea = below & ~deck
    E.TD = np.where(deck, Zd, np.where(sea, np.minimum(Zs, 5e4), 1e9)).astype(np.float32)
    cl = E._noise((6, 150)) + .4 * E._noise((3, 60)); E.put(b, ~below, E.rule(b, Y + 1.0 * np.sin(X / 300), (.22 - .0004 * Y) * sstep(-.2, .9, cl + .55 - .002 * Y), 3.7, .2, .25), clear=False)
    wt = (.04 + .13 * np.clip(E.n_long, 0, 2) + .10 * sstep(1.4, 0, ed - Xd) + .16 * sstep(500, 575, Y)) * (E.n_long > -.2); E.put(b, deck, E.rule(b, Y + 1.4 * np.sin(X / 110) + .8 * E.n_mid, np.clip(wt, 0, .4), 4.4, .4, .3))
    sw = .15 + .15 * E.n_long + .05 * E.n_mid + .10 * sstep(330, 262, Y) + .25 * sstep(1.8, 0, Xd - ed) * (Zd < 300); E.put(b, sea, E.rule(b, Y + .5 * E.n_mid, np.clip(sw + .05, .11, .52), 3.6, .25, .35))
    zz = np.geomspace(11, 500, 160); E.line(proj(np.stack([K.edge(zz), 0 * zz, zz], 1)), 2.0, wob=.5, taper=(0, .8))
    for i in range(46): z = float(np.exp(r.uniform(np.log(13), np.log(48)))); stone(float(K.edge(z)) - r.uniform(-.1, 1.0), z, r.uniform(.05, .17), 300 + i)
    for i in range(16): z = float(np.exp(r.uniform(np.log(13.4), np.log(40)))); tuft(r.uniform(-12, -4.5), z, r.uniform(.12, .3), 600 + i)
    for off in (-1.2, .4):                                                    # wagon ruts along the levee
        z = np.geomspace(13, 90, 70); q = proj(np.stack([off + .5 + .25 * nz(z * 0 + off * 30, z, 14), 0 * z, z], 1)); i = 0
        while i < 64: k = int(r.integers(4, 11)); (E.line(q[i:i + k], np.clip(20 / z[i], .5, 1.1), z[i] * .97, wob=.4, taper=(.3, .4)) if r.random() < .7 else None); i += k + int(r.integers(0, 3))


def clay_bluffs(top=62, x0=600, x1=1560, seed=5):
    """high dry clay bluffs on the far bank: uneven flat-shouldered tops, gullies running down to the water"""
    def go():
        r = np.random.default_rng(seed); u = np.linspace(x0, x1, 200); HY_ = K.G.HY; prof = .78 + .14 * np.sin((u - x0) / 170 + .6) + .09 * np.sin((u - x0) / 71) + np.interp(u, np.linspace(x0, x1, 40), r.normal(0, .06, 40)); h = top * np.clip(prof, .25, 1.05) * np.minimum(1, (u - x0) / 170 + .08)
        px_shape(np.concatenate([np.stack([u, HY_ - h], 1), [(x1, HY_ + 2), (x0, HY_ + 2)]]), .13, 640, .4, 74, 1.2, 26)
        x = x0 + 60
        while x < x1: i = int((x - x0) / (x1 - x0) * 199); H_ = h[i]; d = r.uniform(-9, 9); E.line([(x, HY_ - H_ + r.uniform(1, 8)), (x + d * .5, HY_ - H_ * .55), (x + d, HY_ - 2)], r.uniform(1.0, 2.0), 636, wob=1.0, taper=(.1, .3)); [E.line([(x + d * .5 + j * 3.4, HY_ - H_ * r.uniform(.5, .8)), (x + d + j * 4.2, HY_ - 4)], .9, 636, wob=.5, taper=(.2, .4)) for j in (1, 2)]; x += r.uniform(13, 34)
    add(640, go)


def packet(X=12., Z=74., stacks=((7.0, 15.0), (8.8, 15.2)), L=36., pilot=12., smoke=1., look=0):
    """a shallow-draft sternwheel river boat, side on, bow to the left. The wheel hangs behind the cabin, its top under the deck overhang and its foot in the water"""
    s = F / Z; o = proj([X, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k}); b = lambda x0, x1, y0, y1, t, **q: f([('p', rect(x1, y1, x0, y0))], t, .15, 0, **{**dict(out=1.1, soft=.1), **q}); r = np.random.default_rng(4 + look)
    for x, h in stacks: f([('p', [(x - .42, 5), (x - .36, h), (x + .36, h), (x + .42, 5)])], .74, .35, 88, out=1.0, soft=.2, rnd=.5); f([('p', [(x - .62, h - .1), (x - .5, h + .8), (x + .5, h + .8), (x + .62, h - .1)])], .6, .3, 88, out=1.0, soft=.1)
    if smoke:
        u = np.linspace(0, 1, 40); x, h = stacks[0]; cx, cy = x + .4 + 14 * smoke * u ** 1.2, h + 1.0 + 3.2 * u ** .7 + .3 * np.sin(u * 14); wd = .5 + 1.4 * u
        for k in np.linspace(-1, 1, 6): L_(o, s, np.stack([cx + .3 * np.sin(u * 21 + k * 3), cy + k * wd], 1)[: int(r.integers(22, 38))], 1.0, Z, wob=.3, taper=(.1, .7))
    c = np.array([L + .9, 1.9]); R_ = 2.7                                                                          # the wheel: paddle boards on arms, drawn board by board
    for j in range(12):
        t = 2 * np.pi * j / 12 + .2; e = np.array([np.cos(t), np.sin(t)]); n = np.array([-e[1], e[0]]); L_(o, s, [c, c + e * R_ * .98], 1.8, Z)
        f([('p', [c + e * R_ * .80 - n * .16, c + e * R_ * 1.02 - n * .20, c + e * R_ * 1.03 + n * .17, c + e * R_ * .81 + n * .15])], .55, .3, 30, out=1.0, soft=.1)
        e2 = np.array([np.cos(t + np.pi / 6), np.sin(t + np.pi / 6)]); L_(o, s, [c + e * R_ * .72, c + e2 * R_ * .72], 1.4, Z)
    b(L - 2.6, L + 4.0, 1.6, 2.0, .35); b(L - 2.4, L + 2.6, 4.2, 4.6, .3)                                            # wheel beam, deck overhang
    b(pilot, pilot + 3.6, 8.3, 10.6, .08); b(pilot + .5, pilot + 3.1, 9.1, 10.1, .8); f([('p', [(pilot - .4, 10.6), (pilot + 4.0, 10.6), (pilot + 3.4, 11.1), (pilot + .2, 11.1)])], .4, .2, 0, out=1.0, soft=.1)
    for i, (y, a, e) in enumerate(((5.2, 6, L - 5 - 3 * look), (2.0, 3 + 3 * look, L - 2.4))):
        b(a, e, y, y + 2.9, .06); st = (2.1, 2.9)[look] if i else (2.1, 2.4)[look]
        for j, x in enumerate(np.arange(a + 1.0, e - 1.2, st)): tall = (j + i) % 4 == 1; b(x, x + (.95 if tall else .75), y + (.15 if tall else .9), y + 2.15, .78, out=.9)
        b(a - 1.8, e + 1.0, y + 2.92, y + 3.14, .25)
        for x in np.arange(a - 1.5, e + .9, 2.1 + .3 * look): L_(o, s, [(x, y), (x, y + 2.95)], 1.2, Z)
        for v in (.55, .95): L_(o, s, [(a - 1.5, y + v), (e + .8, y + v)], .9, Z)
    f([('p', [(-3.0, 2.25), (L - 2, 1.95), (L - 1.6, .5), (L - 2.6, 0), (0, 0), (-2.2, .8)])], .66, .3, 2, out=1.3, soft=.3); L_(o, s, [(-2.6, 1.75), (L - 2, 1.5)], 1.3, Z, white=True)
    L_(o, s, [(-2.2, 2.2), (-3.2, 5.2)], 2.2, Z); L_(o, s, [(-3.0, 2.2), (-9.0, 1.9)], 2.6, Z)                      # jackstaff, gangplank


def adobe_post(X=-25., Z=52.):
    """what is left of the old adobe fort: a square two-storey corner blockhouse with loopholes, and a low broken wall"""
    def wall(): r = np.random.default_rng(8); L = 15.; u = np.linspace(0, 1, 20); K.plaster(np.array([X + 6.4, -.1, Z + 3]), XX, UP, [(0, 0), (L, 0)] + list(zip((L * u)[::-1], (2.9 - 1.9 * u + .25 * np.sin(u * 19) + r.normal(0, .08, 20))[::-1])), .20, Z + 3, [(3.0, .1, 4.6, 2.0, 'door')])
    def bh():
        T = Z; w = 6.6; shadow([(X + w, 0, Z), (X + w + 2.5, 0, Z + .4), (X + w + 2.5, 0, Z + w), (X + w, 0, Z + w)], T * .99, .5)
        K.plaster(np.array([X + w, -.1, Z]), ZZ, UP, rect(w, 6.3), .46, T, [(2.8, 3.9, 3.4, 4.7)]); K.plaster(np.array([X, -.1, Z]), XX, UP, [(0, 0), (w, 0), (w, 6.2), (w * .6, 6.35), (w * .2, 6.25), (0, 6.3)], .18, T, [(1.4, 4.0, 1.9, 4.8), (4.6, 4.0, 5.1, 4.8), (2.8, .1, 3.9, 2.2, 'door')])
        E.face(np.array([X - .4, 6.2, Z - .4]), XX, np.array([0, .42, .91]), [(0, 0), (w + .8, 0), (w * .75, w * .5), (w * .25, w * .5)], .20, .4, 'u', T * .99, 'shingle', 1.3); E.line(proj([[X - .3, 3.35, Z - .02], [X + w, 3.35, Z - .02]]), 1.4, T * .99, wob=.3)
    add(Z + 3, wall); add(Z, bh)


def ox_wagon(X, Z):
    """a covered freight wagon behind one yoked pair of oxen, side on, going left"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k}); shadow([P(X - 4.6, Z), P(X + 3.2, Z), P(X + 3.8, Z + .7), P(X - 4, Z + .7)], Z * .995, .5)
    for hx, dk in ((-3.60, .60), (-3.25, .18)): beast(o + np.array([hx, 0]) * s, s * 1.05, Z, dk, 'steer')
    f([cap((-4.35, 1.42), (-3.95, 1.46), .07, .07)], .5, .4, 10); L_(o, s, [(-3.9, 1.05), (-.2, .85)], 2.4, Z)
    f([('p', [(-.35, 1.5), (-.75, 2.6), (-.2, 3.05), (1.3, 2.92), (2.8, 3.05), (3.35, 2.6), (2.95, 1.5)])], .04, .35, 88, 3, 1.3, soft=.6, rnd=.8); [L_(o, s, [(x, 1.5), (x + .02, 2.96)], .9, Z) for x in (.45, 1.3, 2.1)]
    f([('p', [(-.5, .95), (3.0, .95), (3.15, 1.58), (-.65, 1.58)])], .42, .4, 0, 2.8, 1.3, soft=.2)
    for cx, q in ((.25, .55), (2.45, .68)):
        c = np.array([cx, q]); a = np.linspace(0, 2 * np.pi, 24); w = q * (1 + .03 * np.sin(a * 2 + cx) + .02 * np.sin(a * 5)); [L_(o, s, np.stack([cx + v * w * np.cos(a), q + v * w * np.sin(a)], 1), 2.2 if v == 1 else 1.1, Z, k=40) for v in (1, .84)]
        for t in np.linspace(0, np.pi, 6)[:-1]: L_(o, s, [c + .85 * q * np.array([np.cos(t), np.sin(t)]), c - .85 * q * np.array([np.cos(t), np.sin(t)])], 1.5, Z)


def sack_pile(X, Z, cols=4, rows=3, seed=1, w=.92, h=.30):
    """plump grain sacks stacked in courses, each a little different"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z)), F / Z; gshadow(X - cols * w * .2, Z, cols * w * .8)
        for row_ in range(rows):
            n = cols - row_ // 2
            for i in range(n):
                x = (i - (n - 1) / 2 + (.22 if row_ % 2 else -.06)) * w + r.normal(0, .03); y = row_ * h * .92; a = w * r.uniform(.46, .53); q = h * r.uniform(.95, 1.12)
                E.form(o, s, [('p', [(x - a, y + .05), (x - a * 1.02, y + q * .55), (x - a * .80, y + q * .94), (x, y + q * 1.03), (x + a * .82, y + q * .93), (x + a * 1.03, y + q * .5), (x + a * .96, y + .03), (x, y - .01)])], (.10, .22, .05)[int(r.integers(3))], .6, 20 + r.uniform(-10, 10), 3, 1.2, Z, .8, .13)
                L_(o, s, [(x - a * .9, y + q * .78), (x - a * .72, y + q * .5), (x - a * .88, y + q * .2)], 1.0, Z)
    add(Z, go)


def barrel_roller(X, Z, k=1):
    """a porter bent over a barrel lying on its side, both hands on it"""
    o, s = proj(P(X, Z)), F / Z; bx = .92 * k; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); gshadow(X + bx - .3, Z, 1.2)
    f([('p', [(bx - .36, .02), (bx - .42, .34), (bx - .33, .66), (bx - .02, .74), (bx + .34, .68), (bx + .56, .52), (bx + .60, .26), (bx + .46, .04), (bx + .1, -.02)])], .36, .65, 12, soft=.7, rnd=.3)
    a = np.linspace(0, 2 * np.pi, 22)[:-1]; q = 1 + .04 * np.sin(a * 2 + .5) + .03 * np.sin(a * 3); f([('p', np.stack([bx - .06 + .27 * q * np.cos(a), .35 + .33 * q * np.sin(a)], 1))], .10, .35, 86, soft=.2, rnd=.2)
    for u in (-.14, -.02, .10): L_(o, s, [(bx - .06 + u, .08), (bx - .05 + u, .62)], 1.1, Z)
    L_(o, s, [(bx + .16, .72), (bx + .38, .40), (bx + .26, .02)], 2.0, Z)
    man(X, Z - .02, k, (-.10, .86), (.28, 1.22), (.44, 1.36), ((.16, .48), (.10, 0)), ((-.26, .48), (-.46, .03)), ((.46, .92), (.66, .72)), ((.52, .94), (.80, .74)), **_S(top=.08, legs=.58, hat='cap', hatdark=.6, tilt=-12))


def sack_truck(X, Z, k=1):
    """a wharf laborer tipping back a two-wheeled hand truck with grain sacks on it"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); gshadow(X + .5 * k, Z, 1.3)
    d = np.array([-.62, .785]); n = np.array([.785, .62]); c = np.array([1.12, .20]); g = lambda a, b_: u(*(c + d * a + n * b_))
    for i, t in enumerate((.10, .20, .06)): a = .06 + i * .30; f([('p', [g(a, .03), g(a - .01, .60), g(a + .06, .70), g(a + .24, .70), g(a + .30, .58), g(a + .29, .03)])], t, .55, 30, soft=.7, rnd=.13)
    L_(o, s, [g(0, 0), g(1.62, 0)], 4.0, Z); L_(o, s, [g(0, -.02), g(0, .60)], 3.4, Z); a = np.linspace(0, 2 * np.pi, 16)[:-1]; f([('p', np.stack([(1.04 + .155 * np.cos(a) * (1 + .05 * np.sin(2 * a))) * k, .155 + .150 * np.sin(a)], 1))], .6, .3, 40, out=1.4)
    man(X, Z - .03, k, (-.12, .90), (-.06, 1.41), (.0, 1.60), ((.10, .50), (.16, 0)), ((-.24, .50), (-.42, .02)), ((-.02, 1.12), (.16, 1.24)), ((.04, 1.14), (.18, 1.40)), **_S(top=.08, legs=.60, hatdark=.12, beard=True, tilt=-2))


K.POSES.update({
    'stone_sitter': ([(-.58, .90, 1.44)], one(stone_sitter)), 'watchman': ([(-.35, .45, 1.88)], one(watchman)), 'mule_packer': ([(-.42, .62, 1.86)], mule_packer), 'lead_man': ([(-.35, .45, 1.86)], one(lead_man)), 'shop_man': ([(-.35, .55, 1.86)], one(shop_man)),
    'water_seller': ([(-2.9, .45, 1.86)], one(water_seller)), 'barrel_roller': ([(-.55, 1.5, 1.60)], one(barrel_roller)), 'sack_truck': ([(-.55, 1.6, 1.84)], one(sack_truck))})
K.FAR.update({'ox_wagon': ox_wagon})
