"""more7.py: pieces added for the seventh batch of towns (Baker City, Evanston, Fort Kearny, Pueblo, Wichita). Same units and rules as kit.py."""
import numpy as np
from scipy import ndimage as ndi
import kit as K
from kit import *
import more as MORE
import more2 as M2
import more3 as M3
import more4 as M4
import more5 as M5
import more6 as M6
from more import ZZ, XX, rect, one, px_shape, _S
from more3 import poly_px, U0
from more5 import A3, fm, hand
from more6 import _u, _mf, pl, vest


# ------------------------------------------------------------------ bridges, fences, ground
def pile_bridge(A, B, n=16, y=2.4, w=4.6, base=-1.2, rail_=1.0):
    """a long low timber wagon bridge on bents of three piles, with a plain board handrail. A, B: ends (X, Z)"""
    A, B = A3(A[0], 0, A[1]), A3(B[0], 0, B[1]); u = (B - A) / np.linalg.norm(B - A); v = A3(-u[2], 0, u[0]); L = np.linalg.norm(B - A); near = 1 if (A3(0, CAM, 0) - (A + B) / 2) @ v > 0 else -1; r = np.random.default_rng(3)
    for i in range(n):
        c = A + u * L * i / (n - 1) + u * r.uniform(-.2, .2)
        def bent(c=c, i=i):
            z = c[2]; [pl([c + v * s * w * .42 + UP * y, c + v * s * (w * .42 + .22) + UP * base], .34, z, 1.6) for s in (-1, 0, 1)]; pl([c - v * w * .55 + UP * (y - .25), c + v * w * .55 + UP * (y - .25)], .34, z, 1.6); pl([c - v * w * .46 + UP * (y - .5), c + v * w * .5 + UP * (base + .4)], .14, z, 1.) if i % 2 else None
        add(c[2], bent)
    def deck(sd, last):
        O = A + v * sd * w / 2; T = min(A[2], B[2]) if last else (A[2] + B[2]) / 2
        E.face(O + UP * (y - .12), u, UP, rect(L, .42), .30 if last else .6, .2, 'u', T, 'board', 1.4)
        for a in np.arange(.4, L, 2.6): pl([O + u * a + UP * y, O + u * a + UP * (y + rail_ + .1)], .13, T, 1.1)
        for h in (rail_, rail_ * .52): E.line(proj(np.array([O + u * a + UP * (y + h) for a in np.linspace(0, L, 30)])), max(1.6, .12 * F / A[2]), T, wob=.15, taper=(.01, .4), k=60)
    add((A[2] + B[2]) / 2, lambda: deck(-near, False)); add(min(A[2], B[2]) - .1, lambda: deck(near, True))


def deep_ruts(xs=(-9.6, -8.0, -6.2, -4.7), z0=12.2, z1=150, bend=6., w=.42):
    """old deep-worn wagon ruts: sunken shaded tracks with a grass lip, curving away together"""
    def go():
        zz = np.geomspace(z0, z1, 80)
        for i, x in enumerate(xs):
            c = x + bend * np.sin((zz - z0) / 90) + .16 * nz(zz * 0 + i * 17, zz, 9) - (zz - z0) * .10; a, b = c - w / 2, c + w / 2; g = lambda e, y=0.: proj(np.stack([e, 0 * zz + y, zz], 1)); q = np.concatenate([g(a), g(b)[::-1]]); bb = E.box(q)
            if bb is None: continue
            X, Y = E.grid(bb); m = E.polymask([q], bb); E.put(bb, m, E.rule(bb, Y + .3 * X, np.clip(.30 + .06 * E.n_mid[E.sl(bb)], .1, .42), 3.6, .3, .3)); E.line(g(a), 1.9, wob=.6, taper=(.02, .8)); E.line(g(b), 1.1, wob=.6, taper=(.05, .8))
    add(z1, go)


def plank_gate(x0, x1, Z, h=1.35, swing=0.):
    """one plank farm gate, hung at x0, its free end swung toward us"""
    def go():
        a = np.radians(swing); d = A3(np.cos(a), 0, -np.sin(a)); L = x1 - x0; O = A3(x0, .12, Z); T = Z - L * np.sin(a) * .5
        for i in range(5): E.face(O + UP * (.06 + i * (h - .2) / 4), d, UP, rect(L, .15), .10, .2, 'u', T, 'board', 1.1)
        for a_, b_ in (((.05, .05), (L - .05, h)), ((.06, 0), (.06, h + .05)), ((L - .06, 0), (L - .06, h + .05))): p = lambda q: O + d * q[0] + UP * q[1]; pl([p(a_), p(b_)], .10, T * .999, 1.4)
        pl([A3(x0 - .06, 0, Z), A3(x0 - .06, h + .65, Z)], .20, T, 2.)
    add(Z, go)


def trough(X, Z, L=3.6, h=.55):
    """a long plank watering trough on two cross legs"""
    def go():
        o, s, f = fm(X, Z); gshadow(X + L / 2, Z, L * .7); [f([('p', [(x - .16, 0), (x - .12, h * .5), (x + .12, h * .5), (x + .16, 0)])], .5, .4, 80, soft=.2) for x in (.4, L - .4)]; f([('p', [(0, h * .30), (-.06, h + .04), (L + .06, h + .04), (L, h * .30)])], .22, .4, 0, soft=.2, out=1.4); f([('p', [(-.06, h + .04), (.10, h + .20), (L - .10, h + .20), (L + .06, h + .04)])], .42, .1, 0, soft=.2, out=1.1); L_(o, s, [(-.03, h * .66), (L + .03, h * .67)], 1.1, Z)
    add(Z, go)


def coal_heap(X, Z, w=6., h=1.7, seed=1):
    """a dark heap of lump coal: many small angular pieces, a few lit faces"""
    def go():
        r = np.random.default_rng(seed); o, s, f = fm(X, Z); gshadow(X, Z, w * .7); u = np.linspace(-1, 1, 25); top = h * (1 - np.abs(u) ** 1.7) * (1 + .06 * r.normal(size=25)); f([('p', list(zip(u * w / 2, np.maximum(top, 0))) + [(w / 2, -.05), (-w / 2, -.05)])], .70, .25, 40, 2.4, 1.3, soft=.3, rnd=.5); b = []
        for _ in range(int(70 * min(1.6, 20 / Z))): v = r.uniform(-.96, .96); yy = h * (1 - abs(v) ** 1.7) * r.random() ** .7; b.append((v * w / 2, yy, r.uniform(.06, .15)))
        b += [(r.uniform(-.62, .62) * w, r.uniform(0, .05), r.uniform(.05, .11)) for _ in range(16)]
        for x, y, q in sorted(b, key=lambda p: -p[1]): a = np.sort(r.uniform(0, 6.28, 6)); f([('p', np.stack([x + np.cos(a) * q, y + np.sin(a) * q * .7], 1))], (.08, .45, .75, .85)[int(r.integers(4))], .5, 40, 2.4, .9, soft=.1)
    add(Z, go)


def barrow(X, Z, k=1, load=False):
    """a wooden wheelbarrow with an iron-shod wheel, standing on its legs"""
    def go():
        o, s, f = fm(X, Z); u = _u(k); gshadow(X, Z, 1.0); M6.wheel(o, s, Z, .74 * k, .24, 8, 2.4, 3)
        if load: r = np.random.default_rng(5); f([('p', [u(-.40, .66), u(-.22, .84), u(.05, .93), u(.32, .86), u(.50, .70)])], .72, .3, 40, soft=.3); [f([('p', [u(x + a, y + b) for a, b in ((-.07, 0), (-.02, .07), (.07, .05), (.05, -.03))])], (.1, .6)[int(r.integers(2))], .5, 40, soft=.1) for x, y in ((-.2, .74), (.0, .84), (.2, .80), (.35, .72))]
        f([('p', [u(-.32, .34), u(-.46, .70), u(.56, .74), u(.38, .36)])], .26, .4, 4, 2.8, 1.4, soft=.2); L_(o, s, [u(-.40, .54), u(.48, .56)], 1.1, Z); L_(o, s, [u(-.26, .36), u(-.32, .0)], 3.0, Z); L_(o, s, [u(-1.0, .60), u(-.2, .44), u(.74, .24)], 3.2, Z)
    add(Z, go)


# ------------------------------------------------------------------ buildings
def saw_shed(X=-17., Z=36., w=10.5, d=13., h=3.7, rise=2.4):
    """an open-fronted plank sawmill shed, one log on the carriage running out in front, sawdust and slabs beside it"""
    def go():
        T = Z; O = lambda x, y=0., z=0.: A3(X + x, y, Z + z); shadow([O(w), O(w + 2, 0, .4), O(w + 2, 0, d), O(w, 0, d)], T * 1.0, .5)
        if X + w < 0: E.face(O(w), ZZ, UP, rect(d, h), .42, .28, 'v', T, 'board', 1.2, holes=[(3, 1.2, 4.4, 2.5), (8, .1, 10, 2.8, 'door')])
        rl = np.hypot(w / 2 + .4, rise + .2); rv = A3(-(w / 2 + .4), rise + .2, 0) / rl; E.face(O(w + .4, h - .2, -.5), ZZ, rv, rect(d + .8, rl), .30, .4, 'v', T * .999, 'board', 1.3)
        poly_px(proj(np.array([O(0), O(w), O(w, h), O(0, h)])), .88, T * .998, .05, 88, 1.0); E.face(O(0, h), XX, UP, [(0, 0), (w, 0), (w / 2, rise)], .16, .28, 'v', T * .997, 'board', 1.4, holes=[(w / 2 - .5, .5, w / 2 + .5, 1.4)]); E.line(proj([O(-.5, h - .3, -.3), O(w / 2, h + rise + .1, -.3), O(w + .5, h - .3, -.3)]), 3.2, T * .996, wob=.05)
        for x in (.12, w * .36, w * .68, w - .12): E.face(O(x - .14, 0, -.05), XX, UP, rect(.28, h), .16, .3, 'v', T * .996, 'board', 1.1)
        o, s = proj(O(w * .5, 1.25, 1.)), F / (Z + 1.); E.form(o, s, [('e', (0, 0), .62, .62)], .04, .3, 40, 3, 1.4, T * .995, .1); E.face(O(w * .1, .55, -.8), XX, UP, rect(w * .82, .25), .20, .3, 'u', T * .994, 'board', 1.2)
    add(Z, go); log(P(X + 1.6, Z - 1.2, 1.15), P(X + 7.2, Z - .4, 1.15), .42, .34)
    r = np.random.default_rng(3)
    for i in range(14): x, z = X + w + r.uniform(-1.5, 3.), Z - r.uniform(1.5, 4.5); add(z, lambda x=x, z=z, a=r.uniform(-.5, .5), l=r.uniform(.8, 1.6): pl([(x, .08, z), (x + l, .10 + .1 * a, z + a)], .12, z, 1.4))


def stone_roundhouse(X0=26., Z0=62., R_=30., n=12, a0=-74, a1=40, h=6.4, door=(.17, .83, 4.9), tones=(.14, .26), arch=.75):
    """an arc of a cut-stone roundhouse seen from the turntable yard: tall round-arched doorways with wooden doors, thick stone between them, a low roof with small smoke vents"""
    def go():
        t = np.radians(np.linspace(a0, a1, n + 1)); at = lambda r, y=0.: np.stack([X0 + r * np.sin(t), 0 * t + y, Z0 + r * np.cos(t)], 1); p, bk = at(R_), at(R_ + 16.); T = Z0 + R_ * .7; q = np.concatenate([proj(at(R_ - .3, h)), proj(at(R_ + 9, h + 2.6))[::-1]]); poly_px(q, .16, T, .2, 2, 1.3, 16)
        for i in range(n + 1): E.line(proj([p[i] + UP * h, at(R_ + 9, h + 2.6)[i]]), .9, T * .999, wob=.1)
        for i in sorted(range(n), key=lambda i: -(p[i] + p[i + 1])[2]):
            a, b = p[i], p[i + 1]; L = np.linalg.norm(b - a); U = (b - a) / L; E.face(a - UP * .2, U, UP, rect(L, h + .2), tones[0] if (i < n * .7) else tones[1], .62 if arch > .5 else .3, 'u', T * .998, 'shingle', 1.2); x0, x1, H_ = L * door[0], L * door[1], door[2]; c, w = (x0 + x1) / 2, (x1 - x0) / 2; th = np.linspace(np.pi, 0, 11); arc = lambda e: [(x0 - e, 0)] + [(c + (w + e) * np.cos(v), H_ - w * .55 + (w * arch + e) * np.sin(v)) for v in th] + [(x1 + e, 0)]; g = lambda pts: proj(np.array([a + U * x + UP * y for x, y in pts]))
            poly_px(g(arc(.34)), .02, T * .9975, .05, 0, 1.0); open_ = i % 5 == 2; poly_px(g(arc(0.)), .90 if open_ else .52, T * .997, .05, 88, 1.3)
            if not open_: E.line(g([(c, 0), (c, H_ + .1)]), 1.8, T * .9965, white=True, wob=0, taper=(0, .01)); [E.line(g([(x0 + .1, y), (x1 - .1, y)]), 1.0, T * .9965, white=True, wob=0) for y in (1.3, 2.9)]
            E.line(g([(0, h - .25), (L, h - .25)]), 1.4, T * .9965, wob=.05)
            if i % 2: v = (a + b) / 2 + A3(np.sin(t[i]), 0, np.cos(t[i])) * 5.; o, s = proj(v + UP * (h + 1.3)), F / v[2]; E.form(o, s, [('p', [(-.42, 0), (-.34, 1.7), (.34, 1.7), (.42, 0)])], .5, .4, 88, 2.6, 1.0, T * .996, .1)
    add(Z0 + R_ * .7, go)


def coal_stage(x=-9., z0=31., L=34., y=6.2, w=4.2):
    """a timber coaling stage: a tall trestle carrying bins, with plank chutes hanging out over the track at its right"""
    M6.trestle((x, z0), (x, z0 + L), y, 6, w, rail_=False, piles=2)
    def go():
        X1 = x + w / 2; T = z0 + 2.; E.face(A3(x - w / 2, y + .3, z0), XX, UP, [(0, 0), (w, 0), (w + .3, 2.1), (-.3, 2.1)], .16, .26, 'u', T, 'board', 1.4)
        E.face(A3(X1 + .1, y + .3, z0), ZZ, UP, rect(L, 2.1), .34, .26, 'u', T, 'board', 1.4); [pl([A3(X1 + .15, y + .3, z), A3(X1 + .25, y + 2.4, z)], .18, T * .999, 1.4) for z in np.arange(z0, z0 + L + .1, 3.4)]
        r = np.random.default_rng(4); q = np.array([A3(X1 + .1, y + 2.4 + .35 * abs(np.sin(z * .55)) + r.uniform(0, .15), z) for z in np.linspace(z0, z0 + L, 40)]); poly_px(np.concatenate([proj(q), proj(np.array([A3(X1 + .1, y + 2.35, z) for z in (z0 + L, z0)]))]), .80, T * .999, .1, 40, 1.1)
        for z in np.arange(z0 + 1.6, z0 + L - 2, 6.4):                                # chutes
            a = A3(X1 + .1, y + .4, z); d = A3(1.7, -1.3, 0) / np.hypot(1.7, 1.3); E.face(a, ZZ, d, rect(1.7, 2.3), .24, .2, 'v', T * .997, 'board', 1.3); E.face(a + ZZ * 0, d, UP, rect(2.3, .45), .08, .2, 'u', T * .9965, 'board', 1.2); pl([a + d * 2.1 + UP * .4, A3(X1 + .2, y + 2.2, z)], .05, T * .996, .9)
    add(z0 - .1, go)


def chimney_ruin(X, Z, h=3.4, seed=2):
    """a broken brick chimney standing alone on its foundation, fallen bricks round it"""
    def go():
        r = np.random.default_rng(seed); s_ = F / Z; T = Z; E.face(A3(X + .7, 0, Z), ZZ, UP, [(0, 0), (1.1, 0), (1.1, h * .72), (.5, h * .86), (0, h * .80)], .46, .17, 'u', T, 'shingle', 1.1); E.face(A3(X - .7, 0, Z), XX, UP, [(0, 0), (1.4, 0), (1.4, h * .80), (1.1, h * .84), (.95, h), (.55, h * .95), (.4, h * 1.02), (.12, h * .90), (0, h * .92)], .24, .17, 'u', T * .999, 'shingle', 1.4, holes=[(.35, .05, 1.05, 1.0, 'door')])
        for x0, x1, z in ((-3.4, 3.2, 1.4), (-3.4, -1.0, -.8)): u = np.linspace(0, 1, 9); E.face(A3(X + x0, 0, Z + z), XX, UP, [(0, 0), (x1 - x0, 0)] + list(zip((x1 - x0) * u[::-1], .55 + .22 * r.normal(size=9))), .26, .17, 'u', T * (1.001 if z > 0 else .998), 'shingle', 1.1)
    add(Z, go); r = np.random.default_rng(seed + 9)
    for i in range(34): stone(X + r.normal(0, 2.2), Z - r.uniform(-.6, 2.6), r.uniform(.08, .22), 500 + i)


# ------------------------------------------------------------------ people
def mounted(X, Z, k=1, hat='slouch', hatdark=.42, top=.10, legs=.34, horse=.46, arm='rein', coat=False, beard=True, kit_=None):
    """a rider on a standing horse. arm: 'rein' both hands low, 'out' one arm pointing ahead, 'pole' a long prod. kit_: 'army' adds a cross belt, a slung carbine and a blanket roll"""
    o, s, f = fm(X, Z); u = _u(k); gshadow(X, Z, 1.8); beast(o, s, Z, horse, 'horse', -k)
    f([('p', [u(-.36, 1.38), u(-.22, 1.52), u(.22, 1.50), u(.34, 1.36), u(.12, 1.05), u(-.22, 1.05)])], .60, .4, 60, soft=.6); f([cap(u(-.52, 1.45), u(-.30, 1.47), .09, .09)], .12 if kit_ != 'army' else .5, .6, 84, soft=.4)
    if kit_ == 'army': L_(o, s, [u(-.30, 1.62), u(.30, .92)], 4.4, Z, wob=0); L_(o, s, [u(-.30, 1.62), u(-.08, 1.36)], 6.4, Z, wob=0)
    f([cap(u(.02, 1.46), u(.27, 1.10), .115, .088), cap(u(.27, 1.10), u(.18, .76), .082, .062)], legs, .5, 66); boots(o, s, [u(.16, .56)], k, Z); L_(o, s, [u(.16, 1.06), u(.19, .60)], 1.6, Z); L_(o, s, [u(.36, 1.60), u(1.10, 1.46)], 1.4, Z)
    f([cap(u(.0, 1.92), u(.18, 1.70), .062, .05), cap(u(.18, 1.70), u(.38, 1.60), .046, .036)], min(.8, top + .28), .5, 40)
    f([('p', [u(-.17, 1.42), u(-.19, 1.70), u(-.14, 1.95), u(0, 2.04), u(.14, 1.94), u(.16, 1.66), u(.14, 1.42)])], top, .62, 74, soft=1.2, rnd=.16)
    if coat: f([('p', [u(-.18, 1.52), u(-.30, 1.18), u(.02, 1.16), u(.16, 1.50)])], top, .6, 80, soft=.6)
    if kit_ == 'army': L_(o, s, [u(-.12, 1.94), u(.13, 1.50)], 2.2, Z, white=True)
    head(E, o, s, u(.04, 2.20), 0, k, Z, hat, beard, hatdark, .12)
    if arm == 'out': f([cap(u(.02, 1.94), u(.30, 1.86), .064, .054), cap(u(.30, 1.86), u(.58, 1.98), .05, .036)], top, .6, 40); hand(f, u(.62, 2.0))
    elif arm == 'pole': f([cap(u(.0, 1.94), u(.16, 1.68), .064, .054), cap(u(.16, 1.68), u(.40, 1.72), .05, .036)], top, .6, 40); L_(o, s, [u(-.55, 2.05), u(.42, 1.72), u(1.9, 1.20)], 3.0, Z); hand(f, u(.43, 1.72))
    else: f([cap(u(.0, 1.94), u(.12, 1.66), .064, .054), cap(u(.12, 1.66), u(.36, 1.64), .05, .036)], top, .6, 40); hand(f, u(.38, 1.63))


def hip_man(X, Z, k=1):
    """a drover on foot in a long work coat, one hand on his hip, a coiled quirt in the other, looking ahead"""
    o, s, m = man(X, Z, k, (0, .92), (-.02, 1.44), (.02, 1.63), ((.08, .5), (.16, 0)), ((-.08, .5), (-.18, .02)), ((-.26, 1.18), (-.10, .96)), ((.12, 1.14), (.18, .90)), **_S(top=.40, legs=.52, hatdark=.18, coat=.30, braces=False)); L_(o, s, [(.18 * k, .90), (.24 * k, .62), (.17 * k, .44), (.26 * k, .30)], 2.0, Z)


def gate_opener(X, Z, k=1):
    """a yard hand swinging a plank gate open, both hands on its top board"""
    plank_gate(X + .55, X + 3.0, Z + .25, 1.35, 14) if k > 0 else None
    add(Z, lambda: man(X, Z, k, (-.06, .89), (.12, 1.39), (.20, 1.58), ((.14, .50), (.18, 0)), ((-.18, .50), (-.38, .02)), ((.30, 1.16), (.56, 1.26)), ((.32, 1.20), (.62, 1.36)), **_S(top=.08, legs=.58, hat='cap', hatdark=.62, tilt=-4)))


def coal_shoveler(X, Z, k=1):
    """a railroad laborer in a plain loose jacket and a broad practical hat tipping a shovel of coal into a wheelbarrow in front of him"""
    barrow(X + 1.75 * k, Z + .15, k, True)
    def go():
        o, s, m = man(X, Z, k, (-.04, .87), (.20, 1.32), (.32, 1.49), ((.18, .48), (.24, 0)), ((-.18, .48), (-.34, .02)), ((.24, 1.02), (.48, .92)), ((.42, 1.10), (.72, .98)), **_S(top=.34, legs=.50, hatdark=.08, braces=False, tilt=-6)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(-.18, .98), u(-.24, .76), u(.12, .72), u(.18, .92)])], .34, .5, 80, soft=.6)
        L_(o, s, [u(.10, .80), u(.50, .92), u(1.02, 1.04)], 3.6, Z); f([('p', [u(1.00, .98), u(1.06, 1.14), u(1.46, 1.18), u(1.50, 1.04), u(1.36, .98)])], .5, .4, 20, soft=.3, out=1.3); f([('p', [u(1.08, 1.12), u(1.18, 1.22), u(1.32, 1.24), u(1.42, 1.15)])], .82, .2, 30, soft=.2); hand(f, u(.49, .92), u(.74, .98))
    add(Z, go)


def barrow_hand(X, Z, k=1):
    """a second rail hand wheeling a loaded barrow"""
    barrow(X + 1.35 * k, Z + .02, k, True); add(Z, lambda: man(X, Z, k, (0, .89), (.08, 1.39), (.17, 1.57), ((.18, .5), (.28, 0)), ((-.14, .52), (-.36, .03)), ((.10, 1.06), (.32, .76)), ((.16, 1.08), (.36, .78)), **_S(top=.08, legs=.60, hat='cap', hatdark=.58, beard=False, braces=False, tilt=-6)))


def scoop_man(X, Z, k=1):
    """a railroad mechanic in a heavy coat, a big coal scoop standing upright under his hand"""
    o, s, m = man(X, Z, k, (0, .92), (0, 1.44), (.03, 1.63), ((.06, .5), (.12, 0)), ((-.07, .5), (-.16, .02)), ((-.10, 1.14), (.0, .90)), ((.20, 1.18), (.40, 1.12)), **_S(top=.52, legs=.44, hat='cap', hatdark=.72, coat=.26, braces=False, beard=True)); f, u = _mf(o, s, Z), _u(k); L_(o, s, [u(.44, .42), u(.42, 1.30)], 3.6, Z, wob=0); L_(o, s, [u(.34, 1.31), u(.50, 1.33)], 4.0, Z); f([('p', [u(.30, .44), u(.28, .10), u(.36, -.02), u(.54, -.02), u(.60, .12), u(.58, .44)])], .40, .5, 84, soft=.4, out=1.3); hand(f, u(.42, 1.14))


def bundle_woman(X, Z, k=1):
    """a settler in a long plain dress and sunbonnet lifting a tied cloth bundle down with both arms"""
    o, s, f = fm(X, Z); u = _u(k); gshadow(X, Z, 1.2)
    f([('p', [u(-.13, .98), u(-.26, .56), u(-.38, .06), u(-.24, .02), u(.22, .02), u(.30, .08), u(.19, .56), u(.12, .98)])], .38, .5, 84, soft=1, rnd=.24); [L_(o, s, [u(a, .88), u(b, .12)], 1.1, Z) for a, b in ((-.08, -.24), (-.02, -.09), (.04, .06), (.09, .18))]
    f([cap(u(.10, 1.32), u(.30, 1.22), .054, .046), cap(u(.30, 1.22), u(.52, 1.26), .044, .034)], .5, .4, 40); f([('p', [u(-.14, .95), u(-.15, 1.22), u(-.04, 1.40), u(.12, 1.41), u(.19, 1.28), u(.17, 1.08), u(.12, .95)])], .34, .5, 70, soft=1, rnd=.13)
    head(E, o, s, u(.10, 1.56), 4 * k, k, Z, 'none', False, .5, .12); f([('p', [u(.17, 1.70), u(.02, 1.74), u(-.09, 1.63), u(-.09, 1.48), u(-.15, 1.36), u(-.01, 1.38), u(.06, 1.47), u(.06, 1.58), u(.20, 1.64)])], .04, .5, 74, soft=.6, rnd=.09, out=1.2)
    f([('p', [u(.36, 1.16), u(.32, 1.34), u(.42, 1.50), u(.60, 1.54), u(.78, 1.46), u(.84, 1.28), u(.74, 1.14), u(.54, 1.10)])], .08, .65, 30, soft=1., rnd=.16, out=1.3); L_(o, s, [u(.50, 1.12), u(.56, 1.32), u(.52, 1.54)], 1.6, Z); L_(o, s, [u(.33, 1.32), u(.58, 1.30), u(.83, 1.36)], 1.6, Z); f([cap(u(.0, 1.32), u(.20, 1.14), .060, .050), cap(u(.20, 1.14), u(.46, 1.14), .046, .036)], .36, .5, 40); hand(f, u(.48, 1.14))


_m = lambda **q: one(lambda X, Z, k=1: mounted(X, Z, k, **q)); _b = [(-1.05, 1.30, 2.42)]
K.POSES.update({
    'cowboy': (_b, _m(hatdark=.16, arm='out', horse=.52)), 'stockman': (_b, _m(top=.48, legs=.42, hatdark=.10, arm='rein', coat=True, horse=.30)), 'trooper': (_b, _m(hat='cap', hatdark=.80, top=.70, legs=.18, horse=.44, kit_='army', beard=False)), 'trooper2': (_b, _m(hat='cap', hatdark=.80, top=.70, legs=.18, horse=.64, kit_='army', arm='out')),
    'hip_man': ([(-.36, .40, 1.86)], one(hip_man)), 'gate_opener': ([(-.46, .72, 1.82)], gate_opener), 'coal_shoveler': ([(-.40, 1.55, 1.74)], coal_shoveler), 'barrow_hand': ([(-.42, 2.2, 1.80)], barrow_hand), 'scoop_man': ([(-.36, .62, 1.86)], one(scoop_man)), 'bundle_woman': ([(-.40, .86, 1.76)], one(bundle_woman))})
K.FAR.update({'steer': lambda X, Z: M5.longhorn(X, Z, -1, .3, 3, 0)})


# ------------------------------------------------------------------ the scenes
def prairie_bridge(o):
    """a wide shallow prairie river with sand bars at the left, a very long low timber bridge running away across it, a few store fronts and a freight shed at the right, dead flat land"""
    terrain(far='flat'); M4.shallow(lambda z: 0 * z - 1e4, K.curve(*o.get('bank', ([12, 17, 22, 34, 60, 120, 400], [-9.5, -9.0, -8.4, -7.0, -10, -34, -200]))), o.get('bars', .50), 300, 10, .16); r = np.random.default_rng(3); [MORE.leafy(X, 300 + r.uniform(-20, 30), r.uniform(5, 9), 60 + i, .5) for i, X in enumerate(np.linspace(-230, 40, 34))]
    pile_bridge(*o.get('bridge', ((-4.5, 36), (-104, 150))), n=o.get('bents', 20)); row(o.get('right', ['store', 'brick2', 'gable', 'saloon']), 1, x=o.get('right_x', 9.4), z=o.get('right_from', 30))
    for i, (X, Z, k, d, p) in enumerate(o.get('cattle', [])): M5.longhorn(X, Z, k, d, 5 + i, 0, bool(p))
    for w in o.get('wagons', []): q = dict(w); tm = q.pop('team', []); M6.big_wagon(**q); M6.team(q['X'], q['Z'], q.get('k', 1), [tuple(a) for a in tm])
    for i, a in enumerate(o.get('willows', [])): M4.willow(*a, 10 + i)
    for i in range(30): Z = float(np.exp(r.uniform(np.log(13), np.log(50)))); tuft(r.uniform(-.4, .4) * Z, Z, r.uniform(.12, .30), 700 + i)
    return []


def cattle_pens(o):
    """a rail town on a dry terrace: a shallow river with sand bars under cottonwoods at the left, plank cattle pens and a water trough in the middle, a track with standing cars and a long freight shed at the right, low flat-topped hills"""
    terrain(far='flat'); M5.escarpment(o['mesas'], 640, 9); M4.shallow(K.curve(*o.get('left_bank', ([12, 24, 40, 80, 200], [-40, -46, -60, -100, -200]))), K.curve(*o.get('right_bank', ([12, 17.5, 24, 40, 80, 200], [-9.6, -10.2, -11.5, -16, -30, -70]))), o.get('bars', .46), 400, 9, .17)
    for i, a in enumerate(o.get('trees', [])): MORE.leafy(*a, 20 + i, .42)
    x0, x1, z0, z1 = o.get('pen', (-7.0, 3.2, 27, 40)); MORE.fence_x(x0, x1, z1); MORE.fence_z(x0, z0, z1); MORE.fence_z(x1, z0, z1); MORE.fence_x(x0, o.get('gate_at', (-1.5, 1.4))[0], z0); MORE.fence_x(o.get('gate_at', (-1.5, 1.4))[1], x1, z0)
    for i, (X, Z, k, d, p) in enumerate(o.get('cattle', [])): M5.longhorn(X, Z, k, d, 15 + i, 0, bool(p))
    if o.get('trough'): trough(*o['trough'])
    xr = o.get('track', 8.2); rails(xr, z0=13.); [K.boxcar(z, 8.6, 2.7, t, dr, x0=xr - 1.35) for z, t, dr in o.get('cars', [(44, .42, 'door'), (54, .28, 'win')])]; MORE.long_house(*o.get('shed', (22, 52, 20, 8, 3.8, 2.4)), [(1.2 + 3.6 * i, .2 if i % 2 else 1.1, 3.0 + 3.6 * i, 2.9, 'door' if i % 2 else 'win') for i in range(5)], (), .16, .42)
    for a in o.get('houses', []): M5.flat_house(*a)
    MORE.store_front(o.get('town', ['gable', 'store', 'saloon']), *o.get('town_at', (-4, 92)))
    return [('left rail', (xr - .75, .12, 14), (xr - .75, .12, 34)), ('right rail', (xr + .75, .12, 18), (xr + .75, .12, 34))]


def mill_road(o):
    """a mining supply town in a broad valley: a sawmill shed beside a small river at the left, heaps of cut pine logs along a wagon road, plain board store fronts at the right, a sharp lightly snowed mountain range behind"""
    terrain(far='flat', street_x=1.0); M6.peaks(o['ridge'], 640, 31, .08, .42, .10); M6.soft_hills(o.get('hills', [(-40, 12), (200, 22), (420, 14), (700, 24), (980, 14), (1240, 20), (1570, 16)]), 560, .12, 5, 50)
    M4.shallow(K.curve(*o.get('left_bank', ([12, 24, 40, 80, 200], [-15.5, -23, -34, -58, -120]))), K.curve(*o.get('right_bank', ([12, 24, 40, 80, 200], [-9.6, -15.4, -24, -44, -100]))), .95, 300, 8, .20); saw_shed(*o.get('mill', (-17.5, 38)))
    for a in o.get('piles', []): logpile(*a)
    for a, b, r_ in o.get('logs', []): log(P(a[0], a[1], r_), P(b[0], b[1], r_), r_)
    for w in o.get('wagons', []): q = dict(w); tm = q.pop('team', []); M6.big_wagon(**q); M6.team(q['X'], q['Z'], q.get('k', 1), [tuple(a) for a in tm])
    row(o.get('right', ['store', 'saloon', 'gable', 'livery', 'store']), 1, x=o.get('right_x', 8.4), z=o.get('right_from', 24)); r = np.random.default_rng(5); [MORE.ponderosa(X, Z, h, 70 + i, .1) for i, (X, Z, h) in enumerate(o.get('pines', []))]
    for i in range(34): Z = float(np.exp(r.uniform(np.log(13), np.log(46)))); tuft(r.uniform(-.6, -.05) * Z, Z, r.uniform(.12, .30), 700 + i)
    k = o.get('right', ['store'])[0]; w, q = K.KINDS[k]; x, z = o.get('right_x', 8.4), o.get('right_from', 24); return [('foot of the store fronts', (x + .2, 0, z + .2), (x + .2, 0, z + 14))]


def coal_yard(o):
    """a locomotive servicing yard without any locomotive: a black coal heap, a tall timber coaling stage beside the track, a long curve of a stone roundhouse with arched doors, a line of willows under open sage hills"""
    terrain(far='flat'); M6.soft_hills(o.get('hills', [(-40, 52), (120, 66), (300, 50), (480, 74), (660, 60), (840, 82), (1040, 62), (1230, 76), (1400, 58), (1570, 68)]), 620, .09, 11, 130); [M4.willow(X, Z, h, 10 + i) for i, (X, Z, h) in enumerate(o.get('willows', []))]
    stone_roundhouse(**o.get('roundhouse', {})); coal_stage(*o.get('stage', (-9., 31., 34.))); rails(o.get('track', -3.4), z1=84, z0=12.5); [coal_heap(*a) for a in o.get('heaps', [])]
    for a in o.get('flat_cars', []): MORE.freight_cars(*a)
    r = np.random.default_rng(6); [M5.sage(X, Z, r.uniform(.3, .6), 60 + i) for i, (X, Z) in enumerate([(9, 26), (11.5, 31), (7.4, 38), (-17, 34), (-22, 42), (13, 40), (4.2, 48)])]
    x = o.get('track', -3.4); return [('left rail', (x - .75, .12, 13.5), (x - .75, .12, 44)), ('right rail', (x + .75, .12, 13.5), (x + .75, .12, 44))]


def old_post(o):
    """an abandoned army post on the flat prairie: deep old wagon ruts at the left, a ring of big gnarled cottonwoods, a broken brick chimney in its rubble, one low adobe dwelling and a board shanty at the right"""
    terrain(far='flat', extra=lambda X, Z: .55 * np.exp(-(((X - 6) / 11) ** 2 + ((Z - 62) / 7) ** 2)) + .45 * np.exp(-(((X + 22) / 9) ** 2 + ((Z - 70) / 6) ** 2))); r = np.random.default_rng(3); [MORE.leafy(X, 330 + r.uniform(-20, 30), r.uniform(5, 9), 160 + i, .5) for i, X in enumerate(np.linspace(-300, 230, 44))]
    deep_ruts(*o.get('ruts', ()))
    for i, (X, Z, h, l) in enumerate(o['ring']): M5.pecan(X, Z, h, 30 + i, l); [tuft(X + r.uniform(-1.5, 1.5), Z - .3, r.uniform(.2, .5), 800 + i * 5 + j) for j in range(4)]
    chimney_ruin(*o.get('ruin', (3.4, 38))); [M5.flat_house(*a) for a in o.get('houses', [])]
    if o.get('shanty'): x, z, y = o['shanty']; house(x, z, y, 4.6, 5.5, 2.4, 1.1, [(.6, 1.0, 1.4, 1.9), (2.4, .15, 3.4, 2.1, 'door')], [(2, 1, 2.8, 1.9)], chimney=(.6, .8, 'pipe'), smoke=1.0, tone=(.16, .46))
    for w in o.get('wagons', []): q = dict(w); tm = q.pop('team', []); M6.big_wagon(**q); M6.team(q['X'], q['Z'], q.get('k', 1), [tuple(a) for a in tm])
    for i in range(90): Z = float(np.exp(r.uniform(np.log(12.6), np.log(60)))); tuft(r.uniform(-.72, .5) * Z, Z, r.uniform(.16, .42), 700 + i)
    return []


SCENES = dict(prairie_bridge=prairie_bridge, cattle_pens=cattle_pens, mill_road=mill_road, coal_yard=coal_yard, old_post=old_post)
SLOTS = {n: dict(main=(-5.6, 17.5), main2=(-3.4, 17.9), side=(1.6, 18.2)) for n in SCENES}
