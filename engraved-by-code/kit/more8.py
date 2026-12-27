"""more8.py: pieces added for the last two batches of towns (North Platte, Silver City in New Mexico, The Dalles, Walla Walla; Portland, Seattle, Yankton, Yuma). Same units and rules as kit.py."""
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
import more7 as M7
from more import ZZ, XX, rect, one, px_shape, _S
from more3 import poly_px, U0
from more5 import A3, fm, hand
from more6 import _u, _mf, pl, vest, axes, ybox


# ------------------------------------------------------------------ boats
def steamboat(X, Z, yaw=-100, L=32., B=8.4, hull=1.2, stack_h=13.5, stack_at=.82, pilot=(.60, .72), wheel_r=2.5, smoke=1., posts=2.6):
    """an upper-river sternwheel boat at any angle: yaw as in ship(). Seen bow-on (about -100) or from behind (about 80), never side-on"""
    d, n = axes(yaw); C = A3(X, SEA, Z); eye = A3(0, CAM, 0.); t = np.linspace(0, 1, 31); T = max(12., Z - abs(d[2]) * L / 2 - 1); ax = lambda v: C + d * (np.asarray(v, float)[..., None] - .5) * L; hb = B / 2 * np.interp(t, [0, .08, .55, .80, .93, 1.], [.86, 1., 1., .88, .50, .10]); near = 1 if (eye - C) @ n > 0 else -1; bow = d @ (eye - C) > 0; yd = SEA + hull

    def slab(a, b, y, w, th=.22, tone=.06, z=T): c = ax((a + b) / 2); ybox((c[0], 0, c[2]), yaw, (b - a) * L, w, y, y + th, (.5, .5, tone), z, .3, out=1.3)
    def cabin(a, b, y, w, h, z, st=2.3):
        c = ax((a + b) / 2); l = (b - a) * L; side = [(u, .9, u + .85, 2.0) if i % 3 else (u, .1, u + .95, 2.1, 'door') for i, u in enumerate(np.arange(.8, l - 1.2, st))]; ybox((c[0], 0, c[2]), yaw, l, w, y, y + h, (.10, .14, .06), z, .28, side=side, end=[(w * .16, .9, w * .16 + .8, 2.0), (w * .5 - .5, .1, w * .5 + .5, 2.1, 'door'), (w * .84 - .8, .9, w * .84, 2.0)])
    def rail_posts(a, b, y, w, h, z):
        for e in np.arange(0, 1.0001, posts / ((b - a) * L)): p = ax(a + (b - a) * e) + n * near * w / 2; pl([A3(p[0], y, p[2]), A3(p[0], y + h, p[2])], .12, z, 1.2)
        q = ax(b if bow else a); [pl([A3(*(q + n * w * u)[[0]], y, (q + n * w * u)[2]), A3(*(q + n * w * u)[[0]], y + h, (q + n * w * u)[2])], .12, z, 1.2) for u in (-.5, -.17, .17, .5)]
        for v in (.45, .95):
            i0, i1 = ax(a) + n * near * w / 2, ax(b) + n * near * w / 2; E.line(proj([A3(i0[0], y + v, i0[2]), A3(i1[0], y + v, i1[2])]), 1.0, z, wob=.05); j0, j1 = q - n * w / 2, q + n * w / 2; E.line(proj([A3(j0[0], y + v, j0[2]), A3(j1[0], y + v, j1[2])]), 1.0, z, wob=.05)

    def stacks(z):
        for s_ in (-1, 1):
            c = ax(np.array(stack_at)) + n * s_ * B * .21; o, s = proj([c[0], yd, c[2]]), F / c[2]; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=z), **q}); f([('p', [(-.40, 2.8), (-.34, stack_h), (.34, stack_h), (.40, 2.8)])], .72, .35, 88, 2.6, 1.1, soft=.2, rnd=.5); f([('p', [(-.58, stack_h - .1), (-.50, stack_h + .7), (.50, stack_h + .7), (.58, stack_h - .1)])], .55, .3, 88, 2.6, 1.0, soft=.1)
            if smoke and s_ > 0: r = np.random.default_rng(3); u = np.linspace(0, 1, 40); cx, cy = 12 * smoke * u ** 1.2, stack_h + .9 + 3. * u ** .7 + .3 * np.sin(u * 14); wd = .4 + 1.4 * u; [L_(o, s, np.stack([cx + .3 * np.sin(u * 21 + g * 3), cy + g * wd], 1)[: int(r.integers(22, 38))], 1.0, z, wob=.3, taper=(.1, .7)) for g in np.linspace(-1, 1, 6)]
        a, b = (ax(np.array(stack_at)) + n * s_ * B * .21 for s_ in (-1, 1)); pl([A3(a[0], yd + stack_h * .82, a[2]), A3(b[0], yd + stack_h * .82, b[2])], .12, z, 1.2)

    def paddles(z):
        c = ax(np.array(-.075)); c[1] = SEA + wheel_r * .74; w = B * .36; o = [c + n * w * s_ for s_ in (-1, 1)]; ang = np.linspace(0, 2 * np.pi, 13)[:-1] + .15; sg = 1 if (d @ (eye - C)) < 0 else -1
        ring = lambda e, q: np.array([e + d * np.cos(a) * wheel_r * q + UP * np.sin(a) * wheel_r * q for a in np.linspace(0, 2 * np.pi, 34)]); hull_ = np.concatenate([proj(ring(o[0], 1.)), proj(ring(o[1], 1.))])
        for s_ in (0, 1): poly_px(proj(ring(o[s_], 1.)), .80, z, .1, 40, 1.2)
        for a in sorted(ang, key=lambda a: -(c + d * np.cos(a))[2]):
            e = d * np.cos(a) + UP * np.sin(a); k = c + e * wheel_r * .88
            if k[1] < SEA + .15: continue
            poly_px(proj(np.array([k + n * w - e * wheel_r * .13, k - n * w - e * wheel_r * .13, k - n * w + e * wheel_r * .13, k + n * w + e * wheel_r * .13])), .10 + .20 * (np.sin(a) < .2), z * (.9995 - .001 * abs(np.cos(a))), .2, 0, 1.3)
        for u in (-1, -.33, .33, 1): E.line(proj(np.array([q for q in ring(c + n * w * u, .80) if q[1] > SEA])), 1.4, z * .998, wob=.05)

    def go():
        g = lambda sd, y: ax(t) + n * (sd * hb)[:, None] + UP * y; low = lambda sd: ax(.02 + .95 * t) + n * (sd * hb * .92)[:, None]
        for sd in (-near, near): px_shape(np.concatenate([proj(g(sd, hull)), proj(low(sd))[::-1]]), .62, T, .25, 2, 1.5, 12)
        poly_px(np.concatenate([proj(g(near, hull)), proj(g(-near, hull))[::-1]]), .14, T * .999, .1, 2, 1.4)
        if not bow: q = ax(np.array(0.)); poly_px(proj(np.array([q + n * hb[0] + UP * hull, q - n * hb[0] + UP * hull, q - n * hb[0], q + n * hb[0]])), .60, T * .9988, .2, 2, 1.4)
        cabin(.10, .78, yd, B * .72, 2.7, T * .998); rail_posts(.06, .84, yd, B * .98, 2.75, T * .997); slab(.04, .87, yd + 2.75, B * 1.02, z=T * .996)
        cabin(.16, .74, yd + 2.95, B * .60, 2.4, T * .995, 2.0); rail_posts(.08, .82, yd + 2.95, B * .92, 2.4, T * .994); slab(.06, .85, yd + 5.35, B * .98, z=T * .993)
        def house_(): a, b = pilot; c = ax((a + b) / 2); l = (b - a) * L; ybox((c[0], 0, c[2]), yaw, l, 2.9, yd + 5.5, yd + 7.9, (.08, .10, .05), T * .992, .3, side=[(.4, .9, l / 2 - .2, 2.0), (l / 2 + .2, .9, l - .4, 2.0)], end=[(.3, .9, 1.3, 2.0), (1.6, .9, 2.6, 2.0)]); slab(a - .01, b + .01, yd + 7.9, 3.5, .2, z=T * .991)
        if bow: house_(); stacks(T * .990)
        else: stacks(T * .9925); house_(); paddles(T * .989)
        if bow: q = ax(np.array(.97)); pl([A3(q[0], yd, q[2]), A3(q[0], yd + 4.6, q[2])], .16, T * .989, 1.8)
        r = np.random.default_rng(5); w_ = np.concatenate([proj(low(near)), proj(low(-near))]); x0, x1 = w_[:, 0].min(), w_[:, 0].max()
        for i in range(14): x = r.uniform(x0, x1); y = np.interp(x, *np.sort(w_, 0).T) + r.uniform(2, 26); l = r.uniform(18, 70); E.line([(x - l / 2, y), (x + l / 2, y + r.uniform(-1, 1))], r.uniform(1., 2.), T * .989, wob=.5, taper=(.3, .3))
    add(T, go)


def wharfboat(X=16.5, Z=35., L=17., B=7.4, h=3.1, ramp_z=27.5):
    """a floating wharfboat: a flat timber hull with a plain board shed on it, a railed ramp down to it from the bank"""
    def go():
        T = Z - L / 2; ybox((X, 0, Z), 90, L, B, SEA - .1, SEA + 1.0, (.55, .5, .10), T, .3, out=1.5); y = SEA + 1.0; ybox((X + .4, 0, Z + .8), 90, L - 3.4, B - 2.2, y, y + h, (.24, .12, .10), T * .998, .26, 'v', side=[(1.2, .1, 3.8, 2.4, 'door'), (6.4, 1.0, 7.6, 2.1), (9.4, .1, 12.0, 2.4, 'door')], end=[(1.6, .1, 3.8, 2.4, 'door')])
        z0, z1, x0, x1 = Z + .8 - (L - 3.4) / 2 - .4, Z + .8 + (L - 3.4) / 2 + .4, X + .4 - (B - 2.2) / 2 - .4, X + .4 + (B - 2.2) / 2 + .4; m = (x0 + x1) / 2; Yr = y + h; poly_px(proj(np.array([(x0, Yr, z0), (m, Yr + 1.3, z0), (m, Yr + 1.3, z1), (x0, Yr, z1)])), .16, T * .997, .2, 2, 1.3); E.face(A3(x0 + .4, Yr - .05, z0 + .4), XX, UP, [(0, 0), (x1 - x0 - .8, 0), ((x1 - x0) / 2 - .4, 1.25)], .20, .26, 'v', T * .9965, 'board', 1.3)
        [pl([A3(X - B / 2 + .1, y - .1, z), A3(X - B / 2 + .1, y + 1.0, z)], .16, T * .996, 1.6) for z in np.linspace(Z - L / 2 + .3, Z + L / 2 - .3, 6)]
    add(Z - L / 2 + .01, go)
    def ramp():
        a, b = A3(7.6, .06, ramp_z), A3(X - B / 2 + .4, SEA + 1.05, ramp_z); d = (b - a) / np.linalg.norm(b - a); l = np.linalg.norm(b - a); T = ramp_z - 1.4; E.face(a, d, ZZ, rect(l, 2.6), .10, .3, 'v', T, 'board', 1.4); E.face(a - UP * .3, d, UP, rect(l, .3), .5, .2, 'u', T * .999, 'board', 1.2)
        for z, k in ((ramp_z + 2.6, T), (ramp_z, T * .998)): [pl([a + d * u + ZZ * (z - ramp_z), a + d * u + ZZ * (z - ramp_z) + UP * 1.0], .12, k, 1.5) for u in np.linspace(.2, l - .2, 4)]; pl([a + ZZ * (z - ramp_z) + UP * .95, b + ZZ * (z - ramp_z) + UP * .95], .10, k, 1.5)
    add(ramp_z - 1.4, ramp)


def canoe(X, Z, yaw=14., L=8.2, B=1.25, y0=0.):
    """a long Coast Salish cedar dugout canoe: a slim carved hull with a high forward-reaching prow. yaw: its bow turned from pointing right"""
    def go():
        d, n = axes(yaw); C = P(X, Z, y0); t = np.linspace(0, 1, 41); hb = B / 2 * np.sin(np.pi * np.clip(t, .003, .997)) ** .55; g = .50 + .16 * (2 * t - 1) ** 2 + .52 * np.clip((t - .84) / .16, 0, 1) ** 1.5 + .22 * np.clip((.10 - t) / .10, 0, 1); ax = lambda v: C + d * (np.asarray(v)[..., None] - .5) * L; rk = .55 * np.clip((t - .86) / .14, 0, 1) ** 1.4; near = 1 if (A3(0, CAM, 0) - C) @ n > 0 else -1; T = Z
        G_ = lambda sd, f=1., y=None: ax(t) + d * rk[:, None] + n * (sd * hb * f)[:, None] + UP * (g if y is None else y)[:, None]; far_, nr = proj(G_(-near)), proj(G_(near)); wl = proj(ax(.03 + .92 * t) + n * (near * hb * .62)[:, None] + UP * .02)
        shadow([P(X - L * .46, Z), P(X + L * .46, Z + 1.2 * np.sin(np.radians(yaw))), P(X + L * .46, Z + 1.6), P(X - L * .4, Z + .8)], T * 1.0, .5); poly_px(np.concatenate([far_, nr[::-1]]), .12, T, .1, 4, 1.2); inn = proj(G_(-near, .88, g - .34)); poly_px(np.concatenate([far_[2:-3], inn[2:-3][::-1]]), .40, T * .999, .2, 3, .9); poly_px(np.concatenate([inn[2:-3], proj(G_(near, .92, g - .30))[2:-3][::-1]]), .70, T * .999, .2, 80, .7)
        for v in (.22, .42, .62, .78): h_ = np.interp(v, t, g) - .10; b_ = np.interp(v, t, hb); c = ax(np.array(v)); poly_px(proj(np.array([c + n * b_ - d * .07 + UP * h_, c - n * b_ - d * .07 + UP * h_, c - n * b_ + d * .07 + UP * h_, c + n * b_ + d * .07 + UP * h_])), .08, T * .998, .1, 0, 1.1)
        poly_px(np.concatenate([nr, wl[::-1]]), .42, T * .995, .45, 3, 1.7, 10); E.line(nr + (wl - nr) * .10, 1.3, T * .994, white=True, wob=.05, taper=(.02, .02)); r = np.random.default_rng(4)
        for _ in range(26): i = int(r.integers(2, 34)); v = r.uniform(.25, .9); a = nr[i] + (wl[i] - nr[i]) * v; b = nr[min(i + 4, 40)] + (wl[min(i + 4, 40)] - nr[min(i + 4, 40)]) * v; E.line([a, b], r.uniform(.8, 1.4), T * .994, wob=.2, taper=(.2, .5))
    add(Z, go)


def scow(X, Z, L=12.5, B=4.8, yaw=4.):
    """a flat square-ended rope ferry: a low timber hull, a plank deck with post-and-rail sides, a hinged landing flap at each end"""
    d, n = axes(yaw); C = A3(X, 0, Z)
    def go():
        T = Z - B / 2; at = lambda a, b, y: C + d * a + n * b + UP * y; q = [at(-L / 2 - .5, -B / 2, .62), at(L / 2 + .5, -B / 2, .62), at(L / 2 - .5, -B / 2, -.35), at(-L / 2 + .5, -B / 2, -.35)]; E.face(at(-L / 2, -B / 2, .62), d, n, rect(L, B), .08, .3, 'v', T, 'board', 1.3); px_shape(proj(np.array(q)), .42, T * .999, .3, 1, 1.6, 10)
        for y in (.30, .02): E.line(proj([at(-L / 2, -B / 2, y), at(L / 2, -B / 2, y)]), 1.1, T * .998, wob=.05)
        for s_ in (-1, 1): c = [at(s_ * L / 2, -B / 2, .66), at(s_ * L / 2, B / 2, .66), at(s_ * (L / 2 + 1.7), B / 2, 1.15), at(s_ * (L / 2 + 1.7), -B / 2, 1.15)]; poly_px(proj(np.array(c)), .22, T * .998, .1, 2, 1.4)
    def side(b, z): at = lambda a, y: C + d * a + n * b + UP * y; [pl([at(a, .6), at(a, 1.75)], .13, z, 1.6) for a in np.linspace(-L / 2 + .2, L / 2 - .2, 7)]; [pl([at(-L / 2, y), at(L / 2, y)], .10, z, 1.6) for y in (1.18, 1.70)]
    add(Z + B / 2 + .1, go); add(Z + B / 2, lambda: side(B / 2, Z)); add(Z - B / 2, lambda: side(-B / 2, Z - B / 2 - .3))
    r = np.random.default_rng(3)
    def rip():
        for i in range(12): x = X + r.uniform(-.55, .55) * L; z = Z - B / 2 - .4 - r.uniform(0, 2.2); p = proj([x, -.3, z]); l = r.uniform(20, 80); E.line([p - (l / 2, 0), p + (l / 2, r.uniform(-1, 1))], r.uniform(1., 2.), z * .97, wob=.5, taper=(.3, .3))
    add(Z - B / 2 - 2.4, rip)


# ------------------------------------------------------------------ rock, hills, sacks
def basalt(layers, Z=60., seed=6):
    """dark layered basalt benches: level steps of rough upright columns, each step set back from the one below, a narrow broken grassy ledge between. layers: (left X, right X, bottom, top), lowest first"""
    def go():
        r = np.random.default_rng(seed); s = F / Z
        for i, (x0, x1, y0, y1) in list(enumerate(layers)):
            T = Z * (1 - .001 * i); n = 150; X = np.linspace(x0, x1, n); w = .30 * nz(X, 0 * X + 5 + 7 * i, 3.) + .16 * np.repeat(r.normal(size=n // 5 + 1), 5)[:n]; e = (X - x1) / (y1 - y0); fall = np.clip(-e / .55, 0, 1) ** .45; top = y0 + (y1 - y0) * (fall + .0) + w * fall; bot = y0 - .5 + .25 * nz(X, 0 * X + 90 + i, 2.); pt = lambda y, dx=0.: proj(np.stack([X + dx, y, 0 * X + T], 1)); up, lo = pt(top), pt(bot)
            sh = pt(np.minimum(top + .1, bot + .9)); px_shape(np.concatenate([up, lo[::-1]]), .54, T, .30, 88, 1.7, 5); j = 1
            while j < n - 3:
                E.line([up[j] + (0, 1), up[j] + (lo[j] - up[j]) * r.uniform(.55, 1.) + (r.uniform(-1, 1), 0)], r.uniform(1.4, 3.0), T * .9995, wob=.4, taper=(.02, .3)); k = min(j + 1, n - 1)
                if r.random() < .55: E.line([up[k] + (0, 2), up[k] + (lo[k] - up[k]) * r.uniform(.3, .8)], r.uniform(1., 2.2), T * .9994, white=True, wob=.3, taper=(.05, .3))
                j += int(r.integers(1, 4))
            led = pt(top - .02); E.line(led[: int(n * .93)], 2.2, T * .9993, wob=.4)                       # the lit ledge, with grass and fallen blocks
            for _ in range(int((x1 - x0) * 1.4)): j = int(r.integers(2, n - 6)); q = up[j]; l = r.uniform(4, 11); E.line([q + (0, 1), q + (r.uniform(-3, 3), -l * .6)], 1.1, T * .9992, wob=.3, taper=(.02, .8))
            for _ in range(int((x1 - x0) * .9)): j = int(r.integers(2, n - 2)); q = lo[j] - (0, r.uniform(-2, 5)); v = r.uniform(3, 9); E.form(U0, 1., [('p', [(q[0] - v, -q[1]), (q[0] - v * .4, -q[1] + v), (q[0] + v * .7, -q[1] + v * .7), (q[0] + v, -q[1])])], .25, .6, 40, 2.4, 1.0, T * .9991, .1)
    add(Z, go)


def wool_sack(X, Z, L=1.9, r0=.46, yaw=0., up=0., seed=1, stand_=False):
    """one very big stuffed wool sack, lying or standing: bulging burlap, a sewn seam, two gathered corners"""
    def go():
        r = np.random.default_rng(seed); o, s = proj(P(X, Z, up)), F / Z; f = _mf(o, s, Z); gshadow(X, Z, L * .7) if not up else None; w, h = (r0 * 2, L) if stand_ else (L * (.35 + .65 * abs(np.cos(np.radians(yaw)))), r0 * 2); b = lambda a: r.uniform(-.03, .03) * a
        if stand_: f([('p', [(-w * .42, 0), (-w * .54, h * .22), (-w * .50 + b(1), h * .5), (-w * .55, h * .76), (-w * .44, h * .96), (-w * .50, h * 1.07), (-w * .30, h * 1.0), (0, h * 1.02), (w * .30, h * .99), (w * .50, h * 1.06), (w * .44, h * .95), (w * .53, h * .74), (w * .49, h * .5), (w * .55, h * .24), (w * .42, 0)])], .07, .65, 78, 3, 1.5, soft=.8, rnd=.30); L_(o, s, [(w * .06, h * .98), (w * .10, h * .5), (w * .05, .04)], 1.4, Z)
        else: f([('p', [(-w * .48, h * .10), (-w * .58, h * .02), (-w * .52, h * .30), (-w * .53, h * .62), (-w * .46, h * .90), (-w * .22, h * 1.0), (0, h * .96), (w * .24, h * 1.01), (w * .46, h * .90), (w * .54, h * .60), (w * .52, h * .28), (w * .57, h * .04), (w * .46, h * .06), (0, 0)])], .07, .65, 20, 3, 1.5, soft=.8, rnd=.30); L_(o, s, [(-w * .47, h * .62), (0, h * .70 + b(1)), (w * .48, h * .60)], 1.4, Z); [L_(o, s, [(x, h * .66), (x + .02, h * .74)], 1., Z) for x in np.linspace(-w * .4, w * .4, 9)]
        for _ in range(12): x, y = r.uniform(-.4, .4) * w, r.uniform(.1, .85) * h; L_(o, s, [(x, y), (x + r.uniform(-.14, .14), y + r.uniform(-.10, .10))], 1.0, Z, taper=(.3, .5))
    add(Z - up * .1, go)


def wool_pile(X, Z, seed=1): [wool_sack(X + a, Z + b, 1.9 + .1 * (i % 2), .46, 0, u, seed + i) for i, (a, b, u) in enumerate(((0, .5, 0), (2.0, .3, 0), (.9, .4, .84), (1.1, -.3, 0)))]


def juniper_dots(pts, n=90, seed=5, Z=600, th=(4, 9)):
    """low round dark bushes scattered over far hills; pts as in soft_hills"""
    def go():
        r = np.random.default_rng(seed); x, y = np.array(pts, float).T
        for _ in range(n): q = r.uniform(x[0], x[-1]); v = r.random(); yy = K.G.HY - np.interp(q, x, y) * v * .92 + 2; t = r.uniform(*th) * (1.25 - .5 * v); a = np.linspace(0, 2 * np.pi, 12)[:-1]; g = t * (1 + .2 * r.normal(size=11)); poly_px(np.stack([q + g * .62 * np.cos(a), yy - g * .4 + g * .46 * np.sin(a)], 1), .66, Z * .98, .3, 60, .8)
    add(Z * .985, go)


# ------------------------------------------------------------------ buildings and machines
def depot_two(x=7.4, z=25., wing=15.):
    """a railroad depot with a two-storey middle block, a low freight wing beyond it and a wide plank platform along the track"""
    L = wing + 14
    def deck(): E.face(A3(x - 3.6, .5, z - 3), ZZ, XX, rect(L + 8, 13), .10, .34, 'v', z - 3, 'board', 1.1); E.face(A3(x - 3.6, 0, z - 3), ZZ, UP, rect(L + 8, .5), .62, .28, 'u', z - 3, 'board', 1.2); E.face(A3(x - 3.6, 0, z - 3), XX, UP, rect(13, .5), .4, .28, 'u', z - 3, 'board', 1.2)
    add(z + L + 8, deck); house(x, z + 5, 90, 10, 9, 6.6, 2.4, [(1.0, 1, 2.1, 2.6), (3.4, .15, 4.7, 2.7, 'door'), (6.2, 1, 7.3, 2.6), (1.4, 4.2, 2.4, 5.7), (4.4, 4.2, 5.4, 5.7), (7.4, 4.2, 8.4, 5.7)], [(1.6, 1, 2.6, 2.6), (5.4, 1, 6.4, 2.6), (1.6, 4.2, 2.6, 5.7), (5.4, 4.2, 6.4, 5.7)], awning=3.3, roof='shingle', chimney=(.5, 1.2, 'stack'), smoke=1.0, tone=(.12, .40)); house(x + .3, z + 11 + wing / 2, 90, wing, 7, 3.8, 1.8, [(1.2, .15, 3.6, 3.0, 'door'), (6.2, 1, 7.3, 2.4), (9.6, .15, 12.0, 3.0, 'door')], awning=3.2, roof='shingle', tone=(.22, .44), along='v')


def grain_house(x=-12.6, z0=22., L=27., h=7.4):
    """a big two-floor board grain warehouse along the wharf: wide freight doors below, small shutters and a hoisting beam above"""
    def go():
        Zc = z0 + 8; ho = sum([[(2.0 + 6.4 * i, .1, 5.0 + 6.4 * i, 3.1, 'door'), (2.9 + 6.4 * i, 4.4, 4.2 + 6.4 * i, 6.1, 'door' if i % 2 == 0 else 'win')] for i in range(4)], []); shadow([(x, 0, z0), (x + 2.4, 0, z0 + .5), (x + 2.4, 0, z0 + L), (x, 0, z0 + L)], Zc * .99, .6)
        E.face(A3(x, 0, z0), ZZ, UP, rect(L, h), .42, .24, 'v', Zc, 'board', 1.4, holes=ho); E.face(A3(x + .6, h - .15, z0 - .5), ZZ, A3(-6, 2.7, 0) / 6.58, rect(L + 1, 6.6), .12, .5, 'v', Zc, 'board', 1.5); E.face(A3(x - 12, 0, z0), XX, UP, [(0, 0), (12, 0), (12, h), (6, h + 2.7), (0, h)], .14, .26, 'v', Zc, 'board', 1.5)
        for i in (0, 2): z = z0 + 3.5 + 6.4 * i; pl([A3(x, 6.7, z), A3(x + 1.7, 6.7, z)], .26, Zc * .99, 2.4); pl([A3(x + 1.55, 6.6, z), A3(x + 1.55, 4.9 - .6 * i, z)], .05, Zc * .99, 1.)
        E.face(A3(x + .02, 3.45, z0), ZZ, UP, rect(L, .22), .75, .2, 'u', Zc * .995, 'board', 1.0); E.face(A3(x + .1, 0, z0), ZZ, UP, rect(L, .0001 + .55), .6, .2, 'u', Zc * .994, 'board', 1.0) if False else None
    add(z0 + 8, go)


def small_mill(X=-17., Z=44.):
    """a small board stamp mill in two steps against a low rise, one plain iron stack, a heap of pale tailings"""
    M6.iron_stack(X + 1.5, Z + 5, 12.5, .34, gy(X, Z), 1.1); y = gy(X, Z) - .3
    def go():
        O = lambda a, b=0., c=0.: A3(X + a, y + b, Z + c); T = Z
        for x0, w, b, h, rise, t, zz in ((-9.5, 8.6, 1.9, 4.6, 2.4, .26, 1.2), (-1.4, 8.2, 0., 4.2, 2.1, .14, 0.)):
            E.face(O(x0 + w, b - 2, zz), ZZ, UP, rect(9, h + 2), .42, .28, 'v', T, 'board', 1.2, holes=[(2, 3.0, 3.2, 4.4), (5.6, 3.0, 6.8, 4.4)]) if X + x0 + w < 0 else None; rl = np.hypot(w / 2 + .4, rise + .2); E.face(O(x0 + w + .4, b + h - .2, zz - .4), ZZ, A3(-(w / 2 + .4), rise + .2, 0) / rl, rect(9.6, rl), .34, .4, 'v', T * .999, 'board', 1.3)
            E.face(O(x0, b - 2, zz - .01), XX, UP, [(0, 0), (w, 0), (w, h + 2), (w / 2, h + rise + 2), (0, h + 2)], t, .28, 'v', T * .998, 'board', 1.4, holes=[(1.0, 3.2, 2.2, 4.7), (w * .42, 2.2, w * .42 + 1.9, 4.8, 'door') if b == 0 else (w * .5, 3.2, w * .5 + 1.2, 4.7), (w - 2.0, 3.2, w - .9, 4.7), (w * .5 - .5, h + 2.3, w * .5 + .5, h + 3.3)])
        E.face(O(-13.6, 3.8, .6), XX, UP, rect(5.4, .4), .4, .3, 'u', T * .997, 'board', 1.2); [pl([O(x, 3.9, .8), O(x + .1, 0, .8)], .24, T * .997, 1.6) for x in (-13.2, -11.2, -9.7)]
    add(Z, go); M4.tailings(X + 9.8, Z - 4, 5.4, 1.5, 3)


def thresher(X, Z, k=1, S=1.):
    """a wooden threshing machine standing on its iron-tyred wheels: a long boarded body with belts and pulleys on its side, a sloping straw carrier at one end, a feeding table at the other"""
    def go():
        o, s, f = fm(X, Z); s = s * S; u = _u(k); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); gshadow(X, Z, 5.5); b = lambda pts, t, c=.3, a=88, **q: f([('p', [u(*p) for p in pts])], t, c, a, 2.8, **{**dict(out=1.4, soft=.2), **q})
        b([(2.6, 1.7), (5.7, 3.55), (5.6, 3.95), (2.4, 2.3)], .30, .3, 30); [L_(o, s, [u(2.6 + 3.0 * v, 1.95 + 1.75 * v), u(2.5 + 3.0 * v, 2.30 + 1.72 * v)], 1.4, Z) for v in np.linspace(.05, .95, 9)]; L_(o, s, [u(4.6, 3.0), u(4.9, .0)], 3.0, Z); L_(o, s, [u(4.6, 3.0), u(3.4, 1.0)], 2.0, Z)
        b([(-2.6, .75), (-2.6, 2.15), (-1.5, 2.65), (1.2, 2.65), (2.7, 2.15), (2.7, .85)], .16, .35, 2); [L_(o, s, [u(-2.55, y), u(2.65, y + .02)], 1.0, Z) for y in (1.05, 1.35, 1.65, 1.95)]; [L_(o, s, [u(x, .8), u(x, 2.1 if abs(x) > 2 else 2.6)], 2.4, Z) for x in (-2.5, -1.3, .1, 1.4, 2.6)]
        b([(-4.0, 1.55), (-2.6, 1.75), (-2.6, 1.95), (-4.0, 1.72)], .22, .3, 2); L_(o, s, [u(-3.9, 1.58), u(-3.7, .0)], 2.4, Z)
        for x, y, q in ((-1.7, 1.75, .40), (-.3, 2.05, .24), (.9, 1.35, .32), (2.0, 1.85, .22)): f([('e', u(x, y), q, q)], .30, .4, 40, 2.6, 1.6, soft=.1); f([('e', u(x, y), q * .28, q * .28)], .8, .1, 0, soft=.1)
        for a, b_ in (((-1.7, 2.15), (.9, 1.67)), ((-1.7, 1.35), (.9, 1.03)), ((.9, 1.67), (2.0, 2.07)), ((.9, 1.03), (2.0, 1.63))): L_(o, s, [u(*a), u(*b_)], 2.2, Z)
        M6.wheel(o, s, Z * .999, -1.9 * k, .50, 12, 2.6, 4); M6.wheel(o, s, Z * .999, 1.9 * k, .62, 12, 2.6, 7); b([(.2, .55), (.2, .95), (.75, .95), (.62, .55)], .12, .3, 88)
    add(Z, go)


def straw_heap(X, Z, w=7., h=3.0, seed=2):
    """a big loose heap of threshed straw"""
    def go():
        r = np.random.default_rng(seed); o, s, f = fm(X, Z); gshadow(X, Z, w * .6); u = np.linspace(-1, 1, 23); top = h * np.sqrt(np.maximum(0, 1 - np.abs(u) ** 2.3)) * (1 + .05 * r.normal(size=23)); f([('p', list(zip(u * w / 2, top)) + [(w / 2, -.05), (-w / 2, -.05)])], .05, .55, 70, 3, 1.2, soft=.6, rnd=1.1)
        n = 190; v = r.uniform(-.97, .97, n); y = h * np.sqrt(np.maximum(0, 1 - np.abs(v) ** 2.3)) * r.random(n) ** .8; a = np.pi / 2 - v * 1.1 + r.normal(0, .5, n); l = r.uniform(.12, .34, n); p = np.stack([v * w / 2, y], 1); e = np.stack([np.cos(a) * l, np.sin(a) * l], 1); E.strokes(np.stack([o + (p + e * t) * (s, -s) for t in (-.5, 0, .5)], 1), 1.3, Z * .999, taper=(.2, .6))
    add(Z, go)


def horse_sweep(X, Z, R_=4.2, turn=20., n=4):
    """a horse power: a low geared turntable with long wooden arms, one horse walking at the end of each, a man standing on the middle, a rod running along the ground to the machine"""
    pr = np.array([(np.cos(a), np.sin(a)) for a in np.radians(turn) + np.arange(n) * 2 * np.pi / n])
    for i, (c, s_) in enumerate(pr):
        x, z = X + c * R_, Z + s_ * R_ * 1.15; k = 1 if s_ < 0 else -1; add(z, lambda x=x, z=z, k=k, i=i: (gshadow(x, z, 1.7), beast(proj(P(x, z)), F / z, z, (.54, .22, .62, .38)[i % 4], 'horse', k)))
        add(z + (.3 if s_ > 0 else 1.2), lambda x=x, z=z: pl([(X, 1.05, Z), (x, 1.15, z + .2)], .16, min(z, Z) + .1, 2.))
    def go(): o, s, f = fm(X, Z); gshadow(X, Z, 1.6); f([('p', [(-1.0, 0), (-.85, .62), (.85, .62), (1.0, 0)])], .44, .5, 88, soft=.2, out=1.4); f([('e', (0, .66), .95, .17)], .14, .1, 0, soft=.2, out=1.3); f([('p', [(-.5, .70), (-.5, .92), (.5, .92), (.5, .70)])], .22, .4, 0, soft=.2, out=1.3)
    add(Z, go); add(Z - .05, lambda: man(X, Z - .02, 1, (0, 1.80), (0, 2.31), (.03, 2.50), ((.06, 1.4), (.11, .92)), ((-.06, 1.4), (-.13, .92)), ((-.08, 2.02), (.10, 1.84)), ((.22, 2.16), (.44, 2.24)), **_S(top=.10, hatdark=.10)))


def bluff_adobe(X, Z, y0, w=10., h=3.0, posts=5):
    """a long low adobe army building with a deep shaded veranda, standing on a bluff"""
    def go():
        T = Z; O = lambda a, b=0., c=0.: A3(X + a, y0 + b, Z + c); (E.face(O(w), ZZ, UP, rect(6, h), .40, .5, 'u', T, 'canvas', 1.1) if X + w < 0 else E.face(O(0), ZZ, UP, rect(6, h), .10, .5, 'u', T, 'canvas', 1.1)); K.plaster(O(0), XX, UP, rect(w, h), .12, T * .999, [(w * u, .2, w * u + 1.0, 2.2, 'door') if i % 2 else (w * u, 1.0, w * u + .9, 2.1) for i, u in enumerate((.10, .30, .52, .72, .86))])
        s = F / Z; poly_px(proj(np.array([O(-.6, h + 1.3, 3), O(w + .6, h + 1.3, 3), O(w + .9, h - .3, -2.4), O(-.9, h - .3, -2.4)])), .20, T * .998, .2, 2, 1.2); [pl([O(a, h - .35, -2.3), O(a, 0, -2.3)], .22, T * .997, 1.4) for a in np.linspace(-.6, w + .6, posts + 1)]
    add(Z, go)


# ------------------------------------------------------------------ people
def oil_man(X, Z, k=1):
    """a rail hand in a cap and short work jacket, a long-spouted oil can in one hand and a rag in the other"""
    o, s, m = man(X, Z, k, (0, .92), (.02, 1.43), (.06, 1.62), ((.10, .5), (.18, 0)), ((-.08, .5), (-.18, .02)), ((-.10, 1.12), (-.02, .88)), ((.16, 1.10), (.42, 1.06)), **_S(top=.36, legs=.52, hat='cap', hatdark=.66, braces=False, coat=.06, beard=True)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(.36, .84), u(.40, 1.02), u(.52, 1.02), u(.58, .84)])], .40, .5, 88, soft=.2, out=1.3); L_(o, s, [u(.52, 1.00), u(.74, 1.16), u(.92, 1.18)], 2.2, Z); hand(f, u(.44, 1.06)); f([('p', [u(-.06, .90), u(.04, .90), u(.06, .68), u(-.02, .64)])], .04, .4, 70, soft=.4)


def seat_driver(X, Z, k=1):
    """a teamster sitting up on the high front seat of a wagon with the reins in both hands; X, Z: the front of the wagon bed"""
    o, s, f = fm(X, Z); u = lambda *p: (p[0] * k, p[1]); f([('p', [u(-.80, 2.02), u(-.80, 2.14), u(.02, 2.14), u(.02, 2.02)])], .24, .4, 2, soft=.2, out=1.3); L_(o, s, [u(-.62, 2.02), u(-.50, 1.5)], 2.4, Z)
    f([cap(u(-.34, 2.24), u(.04, 2.28), .115, .09), cap(u(.04, 2.28), u(.16, 1.88), .082, .062)], .62, .45, 80); boots(o, s, [u(.18, 1.68)], k, Z); f([cap(u(-.32, 2.24), u(-.02, 2.24), .115, .09), cap(u(-.02, 2.24), u(.04, 1.86), .080, .062)], .48, .5, 80); boots(o, s, [u(.06, 1.66)], k, Z)
    f([cap(u(-.24, 2.66), u(-.04, 2.46), .058, .048), cap(u(-.04, 2.46), u(.18, 2.48), .046, .036)], .40, .5, 20); f([('p', [u(-.50, 2.16), u(-.52, 2.46), u(-.44, 2.72), u(-.30, 2.80), u(-.17, 2.72), u(-.15, 2.50), u(-.18, 2.16)])], .14, .62, 72, soft=1.1, rnd=.15); head(E, o, s, u(-.26, 2.97), 0, k, Z, 'slouch', True, .34, .12)
    f([cap(u(-.32, 2.70), u(-.12, 2.44), .062, .052), cap(u(-.12, 2.44), u(.14, 2.42), .05, .038)], .12, .6, 20); hand(f, u(.18, 2.42), u(.21, 2.48)); L_(o, s, [u(.20, 2.42), u(1.1, 1.80), u(2.0, 1.44)], 1.3, Z); L_(o, s, [u(.22, 2.48), u(1.2, 1.92), u(2.2, 1.56)], 1.2, Z)


def ore_carrier(X, Z, k=1):
    """an ore worker in a wide straw hat and loose cotton shirt walking with one small full sack on his shoulder"""
    o, s, m = man(X, Z, k, (0, .90), (.04, 1.41), (.12, 1.59), ((.18, .5), (.28, 0)), ((-.14, .52), (-.34, .04)), ((.16, 1.34), (.02, 1.58)), ((.18, 1.14), (.26, .92)), **_S(top=.04, legs=.42, hatdark=.04, skin=.30, braces=False, tilt=-6)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(-.34, 1.50), u(-.38, 1.66), u(-.28, 1.78), u(-.06, 1.80), u(.04, 1.70), u(.0, 1.52), u(-.16, 1.46)])], .16, .6, 24, soft=.8, rnd=.12, out=1.3); f([('p', [u(-.18, .98), u(-.20, .78), u(.14, .78), u(.16, .96)])], .06, .5, 80, soft=.5); f([cap(u(.03, 1.36), u(.17, 1.34), .062, .052), cap(u(.17, 1.34), u(.03, 1.58), .048, .036)], .04, .6, 40); hand(f, u(.0, 1.60))


def wheel_checker(X, Z, k=1):
    """a teamster down on one knee by a wagon wheel, one hand on its hub, a wrench in the other"""
    o, s, f = fm(X, Z); u = _u(k); gshadow(X, Z, 1.2); f([cap(u(-.10, .56), u(.08, .12), .11, .08), cap(u(.08, .10), u(-.42, .07), .078, .06)], .66, .45, 80); boots(o, s, [u(-.46, 0)], k, Z); f([cap(u(-.08, .56), u(.34, .56), .115, .09), cap(u(.34, .56), u(.36, .20), .080, .064)], .52, .5, 80); boots(o, s, [u(.38, 0)], k, Z)
    f([cap(u(.10, .98), u(.34, .92), .058, .048), cap(u(.34, .92), u(.60, .98), .046, .036)], .36, .5, 20); f([('p', [u(-.24, .48), u(-.24, .78), u(-.10, 1.04), u(.08, 1.12), u(.20, 1.02), u(.20, .80), u(.10, .50)])], .12, .62, 70, soft=1.1, rnd=.15); L_(o, s, [u(-.16, .56), u(-.06, 1.02)], 2.0, Z); f([cap(u(.12, 1.08), u(.17, 1.16), .05, .05)], .3, .3, 40, out=.8); head(E, o, s, u(.21, 1.26), -6 * k, k, Z, 'slouch', True, .52, .12)
    f([cap(u(.02, 1.0), u(.20, .76), .062, .052), cap(u(.20, .76), u(.44, .72), .05, .038)], .10, .6, 20); hand(f, u(.47, .72), u(.62, .98)); L_(o, s, [u(.46, .74), u(.62, .58)], 3.0, Z)


def wool_roller(X, Z, k=1):
    """a freight laborer bent low, rolling one very big stuffed wool sack ahead of him"""
    wool_sack(X + 1.38 * k, Z + .05, 1.55, .50, 0, 0, 7); add(Z - .02, lambda: man(X, Z - .02, k, (-.10, .86), (.26, 1.24), (.42, 1.40), ((.12, .48), (.04, 0)), ((-.28, .48), (-.50, .03)), ((.44, .96), (.68, .84)), ((.50, 1.02), (.76, .98)), **_S(top=.08, legs=.58, hatdark=.40, beard=True, tilt=-12)))


def bale_steadier(X, Z, k=1):
    """a porter in a dark coat and cap with both hands on a tall standing wool sack"""
    wool_sack(X + .86 * k, Z + .10, 1.65, .44, 0, 0, 11, True); add(Z, lambda: man(X, Z, k, (-.04, .91), (.06, 1.42), (.13, 1.61), ((.06, .5), (.08, 0)), ((-.14, .5), (-.28, .02)), ((.22, 1.16), (.46, 1.20)), ((.26, 1.32), (.50, 1.42)), **_S(top=.50, legs=.44, hat='cap', hatdark=.70, coat=.18, braces=False, tilt=-4)))


def sack_sewer(X, Z, k=1):
    """a harvest hand sitting on a full grain sack, sewing the mouth of another one closed between his knees"""
    o, s, f = fm(X, Z); u = _u(k); gshadow(X, Z, 1.4); f([('p', [u(-.46, 0), u(-.52, .18), u(-.44, .40), u(-.14, .46), u(.12, .40), u(.16, .16), u(.10, 0)])], .10, .6, 24, soft=.8, rnd=.14, out=1.3)
    f([cap(u(-.10, .54), u(.28, .60), .115, .09), cap(u(.28, .60), u(.34, .20), .08, .064)], .58, .45, 80); boots(o, s, [u(.36, 0)], k, Z); f([('p', [u(.40, 0), u(.36, .34), u(.40, .72), u(.46, .82), u(.50, .74), u(.62, .74), u(.68, .84), u(.72, .72), u(.78, .34), u(.74, 0)])], .06, .6, 78, soft=.7, rnd=.15, out=1.4); L_(o, s, [u(.46, .74), u(.68, .75)], 1.6, Z)
    f([cap(u(.08, 1.02), u(.28, .86), .058, .048), cap(u(.28, .86), u(.50, .84), .046, .036)], .30, .5, 20); f([('p', [u(-.26, .46), u(-.28, .80), u(-.18, 1.05), u(-.01, 1.13), u(.13, 1.05), u(.15, .84), u(.09, .46)])], .06, .62, 72, soft=1.1, rnd=.15); L_(o, s, [u(-.10, .50), u(-.06, 1.06)], 2.0, Z); f([cap(u(.03, 1.10), u(.07, 1.18), .052, .05)], .3, .3, 40, out=.8); head(E, o, s, u(.11, 1.28), -12 * k, k, Z, 'slouch', True, .04, .12)
    f([cap(u(-.04, 1.02), u(.18, .84), .062, .052), cap(u(.18, .84), u(.46, .96), .05, .038)], .06, .6, 20); hand(f, u(.49, .98), u(.53, .84)); L_(o, s, [u(.50, .98), u(.60, .78)], 1.1, Z); f([cap(u(-.06, .52), u(.22, .52), .115, .09), cap(u(.22, .52), u(.16, .18), .08, .064)], .46, .5, 80); boots(o, s, [u(.18, 0)], k, Z)


def sack_holder2(X, Z, k=1):
    """a second harvest hand holding a grain sack open by its mouth with both hands"""
    o, s, m = man(X, Z, k, (0, .90), (.08, 1.39), (.14, 1.58), ((.06, .5), (.08, 0)), ((-.12, .5), (-.24, .02)), ((.14, 1.10), (.34, .98)), ((.22, 1.14), (.46, 1.04)), **_S(top=.12, legs=.56, hat='cap', hatdark=.62, tilt=-8)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(.24, 0), u(.18, .30), u(.22, .70), u(.28, 1.00), u(.62, 1.02), u(.66, .70), u(.68, .30), u(.60, 0)])], .06, .6, 80, soft=.7, rnd=.16, out=1.4); f([('e', u(.45, 1.0), .17, .045)], .72, .1, 0, soft=.2); [L_(o, s, [u(a, .92), u(b, .50)], 1.0, Z) for a, b in ((.34, .30), (.46, .47), (.56, .58))]; hand(f, u(.31, .99), u(.58, 1.02))


def canoe_hauler(X, Z, k=-1):
    """a Duwamish man leaning back and hauling the bow of a canoe ashore with both hands; k = toward the canoe"""
    o, s, m = man(X, Z, k, (-.10, .84), (-.22, 1.34), (-.18, 1.53), ((.16, .48), (.32, 0)), ((-.06, .46), (-.16, .02)), ((.06, 1.12), (.36, 1.02)), ((.10, 1.20), (.42, 1.10)), **_S(top=.08, legs=.50, hatdark=.44, skin=.34, braces=False, tilt=4)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(-.24, .92), u(-.22, .72), u(.08, .72), u(.06, .90)])], .08, .5, 80, soft=.5); hand(f, u(.38, 1.02), u(.44, 1.10))


def canoe_steadier(X, Z, k=1):
    """a second man bent forward with both hands on the gunwale"""
    o, s, m = man(X, Z, k, (-.02, .88), (.26, 1.28), (.38, 1.44), ((.10, .48), (.08, 0)), ((-.16, .48), (-.30, .02)), ((.34, .98), (.50, .78)), ((.40, 1.00), (.60, .80)), **_S(top=.30, legs=.44, hatdark=.14, skin=.34, braces=False, tilt=-8)); hand(_mf(o, s, Z), (.52 * k, .77), (.61 * k, .79))


def sack_taker(X, Z, k=1):
    """a grain porter with both arms out, taking hold of a full wheat sack"""
    o, s, m = man(X, Z, k, (-.02, .90), (.04, 1.41), (.10, 1.60), ((.12, .5), (.20, 0)), ((-.14, .5), (-.30, .02)), ((.22, 1.12), (.40, 1.02)), ((.28, 1.24), (.52, 1.30)), **_S(top=.06, legs=.56, hatdark=.14, beard=True, tilt=4)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(.30, 1.02), u(.32, 1.32), u(.42, 1.42), u(.78, 1.44), u(1.02, 1.36), u(1.06, 1.14), u(.94, 1.00), u(.56, .97)])], .08, .6, 20, soft=.9, rnd=.15, out=1.4); L_(o, s, [u(.36, 1.34), u(.44, 1.18), u(.36, 1.04)], 1.1, Z); hand(f, u(.42, 1.00), u(.46, 1.42))


def flour_porter(X, Z, k=1):
    """a wharf porter bent under a flour sack held across his shoulders with both hands"""
    o, s, m = man(X, Z, k, (-.02, .89), (.14, 1.34), (.26, 1.48), ((.18, .5), (.28, 0)), ((-.16, .52), (-.38, .04)), ((.24, 1.36), (.10, 1.54)), ((.34, 1.30), (.22, 1.56)), **_S(top=.06, legs=.58, hatdark=.42, beard=False, tilt=-14)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(-.40, 1.40), u(-.44, 1.58), u(-.34, 1.72), u(-.06, 1.78), u(.14, 1.70), u(.18, 1.56), u(.08, 1.46), u(-.16, 1.38)])], .05, .6, 24, soft=.9, rnd=.14, out=1.4); L_(o, s, [u(-.36, 1.44), u(-.30, 1.56), u(-.36, 1.68)], 1.1, Z); hand(f, u(.10, 1.55), u(.16, 1.66))


def plank_steadier(X, Z, k=1):
    """a boat hand in a cap crouching to steady the near end of a gangplank with both hands"""
    man(X, Z, k, (-.12, .66), (.18, 1.06), (.30, 1.22), ((.22, .50), (.18, 0)), ((-.02, .36), (-.34, .03)), ((.34, .74), (.50, .44)), ((.42, .76), (.62, .46)), **_S(top=.40, legs=.54, hat='cap', hatdark=.66, tilt=-10, braces=False))


def line_man(X, Z, k=1):
    """a Quechan river worker in a plain cotton shirt and brimmed hat, leaning back on a ferry rope with both hands"""
    o, s, m = man(X, Z, k, (-.12, .85), (-.20, 1.35), (-.14, 1.54), ((.16, .48), (.34, 0)), ((-.08, .46), (-.18, .02)), ((.06, 1.10), (.34, 1.14)), ((.12, 1.20), (.52, 1.20)), **_S(top=.04, legs=.36, hatdark=.10, skin=.36, braces=False, tilt=4)); f, u = _mf(o, s, Z), _u(k); f([('p', [u(-.26, .94), u(-.24, .70), u(.08, .70), u(.06, .92)])], .04, .5, 80, soft=.5); L_(o, s, [u(-.42, .60), u(-.30, .92), u(.34, 1.13), u(.52, 1.19), u(1.5, 1.45)], 2.8, Z, wob=.1); hand(f, u(.36, 1.14), u(.53, 1.20)); [L_(o, s, np.stack([(-.50 + .05 * i) * k + (.20 - .01 * i) * np.cos(np.linspace(0, 6.3, 24)), .06 + .02 * i + .05 * np.sin(np.linspace(0, 6.3, 24))], 1), 1.6, Z, k=26) for i in range(3)]


def bundle_man(X, Z, k=1):
    """a second Quechan resident seen from behind, a small tied bundle under one arm"""
    o, s, m = man(X, Z, k, (0, .91), (.02, 1.42), (.05, 1.61), ((.10, .5), (.16, 0)), ((-.10, .5), (-.22, .03)), ((-.06, 1.12), (.12, 1.04)), ((.14, 1.12), (.20, .90)), **_S(top=.06, legs=.30, hat='none', skin=.36, braces=False)); f, u = _mf(o, s, Z), _u(k); M5._hair(f, u, .05, 1.61); f([('p', [u(-.28, 1.00), u(-.30, 1.16), u(-.16, 1.26), u(.06, 1.24), u(.14, 1.12), u(.06, .98), u(-.12, .94)])], .20, .6, 30, soft=.8, rnd=.12, out=1.3); L_(o, s, [u(-.10, .95), u(-.06, 1.10), u(-.10, 1.25)], 1.4, Z); hand(f, u(.10, 1.03))


def mule_hand(X, Z, k=-1):
    """a teamster holding the reins of one harnessed mule that stands behind him"""
    M6.team(X - 1.75 * k, Z + .35, -k, [(0, .44, 'mule')]); o2, s2 = proj(P(X - 1.75 * k, Z + .35)), F / (Z + .35)
    def go(): ho, hs, m = man(X, Z, k, (0, .92), (0, 1.43), (.03, 1.62), ((.06, .5), (.11, 0)), ((-.06, .5), (-.14, .02)), ((-.12, 1.13), (-.28, 1.18)), ((.12, 1.13), (.17, .90)), **_S(top=.36, legs=.56, hatdark=.30, beard=True, coat=.10, braces=False)); a, b = ho + np.array([-.28 * k * hs, -1.18 * hs]), o2 + np.array([1.16 * k * s2, -1.42 * s2]); E.line([a, (a + b) / 2 + (0, 7), b], 1.5, Z, wob=0, taper=(0, .01)); hand(_mf(ho, hs, Z), (-.29 * k, 1.18))
    add(Z, go)


K.POSES.update({
    'oil_man': ([(-.36, .92, 1.84)], one(oil_man)), 'seat_driver': ([(-.60, .30, 3.16)], one(seat_driver)), 'ore_carrier': ([(-.42, .42, 1.86)], one(ore_carrier)), 'wheel_checker': ([(-.55, .66, 1.48)], one(wheel_checker)), 'wool_roller': ([(-.55, 2.2, 1.64)], wool_roller), 'bale_steadier': ([(-.36, 1.36, 1.86)], bale_steadier),
    'sack_sewer': ([(-.52, .80, 1.50)], one(sack_sewer)), 'sack_holder2': ([(-.32, .70, 1.82)], one(sack_holder2)), 'canoe_hauler': ([(-.42, .48, 1.78)], one(canoe_hauler)), 'canoe_steadier': ([(-.36, .66, 1.66)], one(canoe_steadier)), 'sack_taker': ([(-.36, 1.06, 1.84)], one(sack_taker)), 'flour_porter': ([(-.46, .46, 1.80)], one(flour_porter)),
    'plank_steadier': ([(-.40, .68, 1.44)], one(plank_steadier)), 'line_man': ([(-.62, .60, 1.78)], one(line_man)), 'bundle_man': ([(-.36, .34, 1.78)], one(bundle_man)), 'mule_hand': ([(-.40, .36, 1.86)], mule_hand)})


# ------------------------------------------------------------------ the scenes
def teams(o):
    for w in o.get('wagons', []): q = dict(w); tm = q.pop('team', []); M6.big_wagon(**q); M6.team(q['X'], q['Z'], q.get('k', 1), [tuple(a) for a in tm])


def rail_shops(o):
    """a division point on the open prairie: a two-storey depot along a plank platform, a parked car on a siding, a brick roundhouse and a machine shop beyond, a water tank on legs"""
    terrain(far='flat'); r = np.random.default_rng(3); [MORE.leafy(X, 300 + r.uniform(-20, 30), r.uniform(5, 9), 160 + i, .5) for i, X in enumerate(np.linspace(*o.get('tree_line', (-250, -60, 26))))]
    M7.stone_roundhouse(**o.get('roundhouse', {})); MORE.long_house(*o.get('shop', (4, 104, 26, 12, 6, 2.6)), [(1.6 + 4.2 * i, 1.2, 3.4 + 4.2 * i, 4.4) for i in range(6)], (), .30, .44); M3.brick_stack(*o.get('chimney', (13, 108, 15, 1.1)))
    rails(o.get('track', 2.6)); xs = o.get('siding', -2.6); rails(xs, z1=70, z0=20.); [K.boxcar(z, 8.6, 2.7, t, dr, x0=xs - 1.35) for z, t, dr in o.get('cars', [(27, .44, 'door')])]; depot_two(*o.get('depot', (7.6, 26, 15))); water_tank(*o.get('tank', (-15.5, 38)))
    for i in range(40): Z = float(np.exp(r.uniform(np.log(13), np.log(50)))); tuft(-r.uniform(.12, .74) * Z, Z, r.uniform(.12, .32), 700 + i)
    x = o.get('track', 2.6); return [('left rail', (x - .75, .12, 14), (x - .75, .12, 40)), ('edge of the platform', (o.get('depot', (7.6,))[0] - 3.6, .5, 24), (o.get('depot', (7.6,))[0] - 3.6, .5, 46))]


def ore_road(o):
    """a dry mining street: a small board mill with one iron stack on a rise at the left, a loaded ore wagon and mules on a rocky road, adobe, brick and stone shops at the right, low hills dotted with juniper"""
    h = o.get('hills', [(-40, 70), (120, 96), (290, 78), (450, 104), (620, 84), (780, 98), (940, 72), (1100, 88), (1300, 66), (1570, 76)]); terrain(left=o.get('left_slope', (22, .055)), far='flat', street_x=1.2); M6.soft_hills(h, 620, .09, 17, 110); juniper_dots(h, 150, 5, 620); small_mill(*o.get('mill', (-19, 48)))
    teams(o); row(o.get('right', ['adobe', 'brick2', 'stone2', 'adobe2']), 1, x=o.get('right_x', 8.6), z=o.get('right_from', 24)); r = np.random.default_rng(6)
    for i in range(54): Z = float(np.exp(r.uniform(np.log(12.6), np.log(50)))); stone(r.uniform(-.7, .36) * Z, Z, r.uniform(.05, .20), 300 + i)
    for i in range(22): Z = float(np.exp(r.uniform(np.log(18), np.log(60)))); X = -r.uniform(.30, .74) * Z; M5.brush(X, Z, r.uniform(.6, 1.6), 60 + i)
    x, z = o.get('right_x', 8.6), o.get('right_from', 24); return [('foot of the shops', (x + .3, 0, z + .2), (x + .3, 0, z + 18))]


def wool_landing(o):
    """a river landing under dark basalt benches: a low board depot, a floating wharfboat with a ramp, a sternwheel boat going away, big stuffed wool sacks on the bank, long bare hills"""
    M2.bank_ground(); h = o.get('hills', [(430, 20), (560, 56), (700, 84), (850, 72), (1000, 104), (1150, 88), (1300, 118), (1440, 96), (1580, 108)]); M6.soft_hills(h, 640, .09, 23, 150)
    def ledges():
        r = np.random.default_rng(7); x, y = np.array(h, float).T
        for v in (.28, .44, .60, .76):
            q = x[0]
            while q < x[-1]: l = r.uniform(30, 120); u = np.linspace(q, q + l, 14); yy = K.G.HY - np.interp(u, x, y) * (v + .02 * np.sin(u / 40)); (E.line(np.stack([u, yy], 1), r.uniform(1.4, 3.0), 630, wob=.6, taper=(.1, .2)) if r.random() < .62 else None); q += l + r.uniform(8, 50)
    add(638, ledges); basalt([tuple(a) for a in o['bench']], o.get('bench_z', 62.)); MORE.long_house(*o.get('depot', (-11, 40, 15, 7, 3.4, 2.0)), [(1.2, .2, 3.4, 2.6, 'door'), (5, 1, 6.1, 2.3), (8.2, .2, 10.4, 2.6, 'door'), (12.4, 1, 13.5, 2.3)], [(2, 1, 3, 2.3)], .16, .42)
    if o.get('boat'): steamboat(**o['boat'])
    wharfboat(*o.get('wharfboat', ())); [wool_pile(*a) for a in o.get('wool', [])]; [barrel(*a) for a in o.get('barrels', [])]
    return [('edge of the landing', (8.6, 0, 14), (8.6, 0, 26))]


def threshing(o):
    """harvest on rolling ground: wheat shocks at the left, a wooden threshing machine driven by a horse power in the middle, a loose straw heap, a board shed and a farmhouse at the right, long low blue mountains"""
    terrain(left=o.get('left_slope', (30, .035)), far='flat'); MORE.ridge(o['ridge'], .16, 640); M6.soft_hills(o.get('hills', [(-40, 40), (150, 56), (330, 44), (520, 34), (700, 26), (900, 30), (1100, 22), (1330, 34), (1570, 28)]), 560, .07, 29, 90); M4.stubble(46)
    for i, (X, Z, h) in enumerate(o['shocks']): M4.shock(X, Z, h, 30 + i, 5 + i % 3)
    a, b = o.get('sweep', (-1.6, 33)), o.get('machine', (3.4, 25.5, 1)); (add(min(a[1], b[1]) + .4, lambda: pl([A3(a[0], .22, a[1]), A3(b[0] - .6, .30, b[1] + .4)], .13, min(a[1], b[1]) + .4, 1.8)), horse_sweep(*a)) if a else None; straw_heap(*o.get('straw', (10.5, 31, 7., 3.0))); thresher(*o.get('machine', (3.4, 25.5, 1))); [M2.sack_pile(*a, seed=i + 1) for i, a in enumerate(o.get('sacks', []))]; row(o.get('right', ['farm', 'gable']), o.get('right_side', 1), x=o.get('right_x', 14), z=o.get('right_from', 40))
    return []


def mill_cove(o):
    """a raw sawmill town on salt water: a beach in front, a long mill shed and wharf on piles with one slim chimney at the left, a coal bunker trestle with a ship behind it, plain houses among stumps and tall firs on a steep hill at the right"""
    terrain(right=o.get('right', (17, .17)), far='flat'); M4.shallow(lambda z: 0 * z - 1e4, K.curve(*o.get('shore', ([12, 19.5, 21, 24, 30, 45, 80, 200], [-60, -30, -9, -1.5, 3.5, 9, 15, 26]))), 9, 1e4, 9, .16); add(900, lambda: K.bluffs(15, True, -60, 1000)); M4.firs(o.get('firs', 66), tuple(map(tuple, o.get('clear', []))), 60, 260, 5, .20)
    for a in o.get('houses', []): M2.hill_house(*a)
    for i, a in enumerate(o.get('stumps', [])): stump(*a, i + 2)
    x, z = o.get('mill', (-26, 64)); M6.trestle((x - 14, z + 3), (x + 17, z + 3), 1.4, 12, 10, lambda p: -1.2, False, False); M6.iron_stack(x + 3, z + 5, 17, .42, 1.4, 1.4)
    MORE.long_house(x, z, 26, 11, 6.2, 3.4, [(1.5 + 4.1 * i, 2.0, 3.6 + 4.1 * i, 4.6, 'door' if i % 3 == 1 else 'win') for i in range(6)], [(2, 2, 3.4, 4)], .20, .44); MORE.long_house(x + 18, z + 6, 9, 9, 4.8, 2.4, [(1, 2, 3, 4.4, 'door'), (5, 2.2, 6.4, 4)], [(2, 2, 3, 4)], .12, .42)
    if o.get('ship'): M6.ship(**o['ship'])
    A, B, y = o.get('bunker', ((14, 92), (-14, 84), 7.)); M6.trestle(A, B, y, 11, 6., lambda p: -1.2, True); c = (np.array(A, float) + np.array(B)) / 2; MORE.long_house(c[0] - 6, c[1] - 3.2, 13, 6, y + 4.6, 1.6, [(1 + 3 * i, y + .6, 2.6 + 3 * i, y + 2.8, 'door') for i in range(4)], [], .30, .46)
    canoe(*o.get('canoe', (-3.4, 20.2, 12.))); r = np.random.default_rng(8)
    for i in range(70): Z = float(np.exp(r.uniform(np.log(12.6), np.log(26)))); stone(r.uniform(-.7, .46) * Z, Z, r.uniform(.04, .14), 300 + i)
    for i in range(3): X, Z = ((5.4, 15.4), (-10.8, 15.0), (9.4, 23.5))[i]; log(P(X, Z, .16), P(X + (2.4, -2.2, 1.6)[i], Z + (1.0, .8, 3.0)[i], .16), .17, .30)
    return []


def grain_wharf(o):
    """a river grain wharf: a big two-floor board warehouse at the left, stacked wheat sacks, a three-masted square-rigged ship moored bow toward us, a gangplank, one far snow mountain over a low bank"""
    wharf_ground(track=False, hx0=0, hx1=1, shore=()); add(900, lambda: K.bluffs(12, True, 470, 1580)); M6.peaks(o.get('hood', [(500, 2), (590, 14), (660, 40), (704, 74), (722, 71), (762, 48), (840, 18), (930, 3)]), 800, 9, .03, .85, 0, .25); grain_house(*o.get('house', ())); row(o.get('left', ['brick2', 'store']), -1, x=13.4, z=o.get('left_from', 53))
    for a in o.get('ships', []): M6.ship(**a)
    for i, a in enumerate(o.get('sacks', [])): M2.sack_pile(*a, seed=i + 1)
    def gang(): a, b = A3(7.4, .05, o.get('gang', 31)), A3(*o.get('gang_to', (12.6, 2.1, 33))); d = b - a; l = np.linalg.norm(d); E.face(a, d / l, ZZ, rect(l, 1.1), .12, .3, 'v', a[2] - .5, 'board', 1.5); [pl([a + d * u, a + d * u + UP * .95], .08, a[2] - .5, 1.3) for u in (.02, .34, .66, .98)]; pl([a + UP * .92, b + UP * .92], .06, a[2] - .5, 1.2)
    add(o.get('gang', 31) - .5, gang); [barrel(*a) for a in o.get('barrels', [])]
    for z, h, q in ((13.8, 1.0, .24), (21.5, .9, .2), (46, .8, .2)): bollard(8.2, z, h, q)
    return [('wharf edge', (8.6, 0, 14), (8.6, 0, 40)), ('foot of the warehouse', (-12.6, 0, 23), (-12.6, 0, 46))]


def levee(o):
    """a bare earth levee on a wide river bend: two board freight sheds, a sternwheel boat with her bow run up to the bank and a plank ashore, a pale sand bar, open grassy bluffs"""
    M2.bank_ground(); M6.soft_hills(o.get('bluffs', [(520, 6), (640, 26), (780, 40), (900, 32), (1040, 50), (1200, 40), (1360, 56), (1580, 46)]), 640, .09, 13, 120); [add(630 - i, lambda a=a: px_shape(a, .0, 600, 0, 0, 1.2)) for i, a in enumerate(o.get('bars', []))]; x, z = o.get('left_at', (12.4, 25)); row(o.get('left', ['livery', 'gable']), -1, x=x, z=z)
    if o.get('boat'): steamboat(**o['boat'])
    def gang(): a, b = (A3(*v) for v in o.get('plank', ((6.6, .06, 21.4), (10.4, -.72, 24.8)))); d = b - a; l = np.linalg.norm(d); d = d / l; n = np.cross(d, UP); n = n / np.linalg.norm(n); T = a[2] - .3; E.face(a - n * .6, d, n, rect(l, 1.3), .10, .3, 'v', T, 'board', 1.5); E.line(proj([a - n * .6 - UP * .1, b - n * .6 - UP * .1]), 2.6, T, wob=.05)
    add(o.get('plank', ((0, 0, 21.4),))[0][2] - .3, gang)
    for i, a in enumerate(o.get('sacks', [])): M2.sack_pile(*a, seed=i + 1)
    [barrel(*a) for a in o.get('barrels', [])]; [crates(*a) for a in o.get('crates', [])]; teams(o)
    return [('edge of the landing', (8.6, 0, 14), (8.6, 0, 24)), ('foot of the sheds', (-x, 0, z + 1), (-x, 0, z + 18))]


def rope_ferry(o):
    """a wide desert river crossed by a flat rope ferry: a scow with a covered wagon and mules in the middle, adobe army buildings with verandas on a low rocky bluff across the water, pale sand at the left, a brush shade at the right"""
    terrain(far='flat'); MORE.ridge(o['ridge'], .12, 640); M4.shallow(lambda z: 0 * z - 1e4, lambda z: np.where(z < 21.5 + 1.2 * nz(0 * z + 3, z, 9), -1e4, 1e4), o.get('bars', 1.5), 100, 11, .18); prof = [tuple(a) for a in o.get('bluff', [(-30, .3), (-18, 2.0), (-6, 5.2), (8, 8.2), (24, 9.4), (42, 9.0), (60, 8.2), (76, 7.4)])]; M5.limestone_bluff(prof, 104., 5); yb = lambda X, Z: np.interp(X * 104 / Z, *np.array(prof, float).T) - .4
    for X, Z, w, n in o.get('post', [(6, 112, 13, 5), (24, 116, 16, 6), (46, 113, 12, 4)]): bluff_adobe(X, Z, yb(X + w / 2, Z) + (CAM - yb(X + w / 2, Z)) * (1 - Z / 104) + .5, w, 3.1, n)
    X, Z = o.get('scow', (-2.2, 32)); scow(X, Z, 12.5, 4.8, 3.); up = .62; q = dict(o.get('wagon', dict(X=X - 1.2, Z=Z, k=1, L=3.3, h=.62, cover=1.65, wheels=[.52, .66], tongue=2.0, seed=12))); M6.up_prop(lambda: (M6.big_wagon(**q), M6.team(q['X'], q['Z'], q.get('k', 1), [tuple(a) for a in o.get('team', [(2.1, .56, 'mule'), (1.85, .28, 'mule', .9)])])), up)
    def rope(): a, b = A3(*o.get('rope', ((-19, 3.4, 30), (26, 3.6, 36)))[0]), A3(*o.get('rope', ((-19, 3.4, 30), (26, 3.6, 36)))[1]); u = np.linspace(0, 1, 30)[:, None]; c = a + (b - a) * u - UP * (1.3 * np.sin(np.pi * u)); E.line(proj(c), 1.9, 25., wob=.1, taper=(.01, .01), k=60); [pl([(p[0], -.2, p[2]), (p[0], p[1] + .3, p[2])], .24, 25., 2.) for p in (a, b)]; [pl([c[i], (X + dx, 1.7, Z - 2.4)], .05, 25., 1.1) for i, dx in ((9, -5.6), (17, 4.6))]
    add(25., rope); (add(18.6, lambda: pl([A3(*o['tow'][0]), A3(*o['tow'][1])], .06, 18.6, 1.9)) if o.get('tow') else None); (M2.ramada(*o['ramada']) if o.get('ramada') else None); r = np.random.default_rng(4)
    for i, a in enumerate(o.get('willows', [])): M4.willow(*a, 10 + i)
    for i in range(40): Zz = float(np.exp(r.uniform(np.log(12.6), np.log(21)))); stone(r.uniform(-.7, .5) * Zz, Zz, r.uniform(.04, .13), 300 + i)
    return []


SCENES = dict(rail_shops=rail_shops, ore_road=ore_road, wharfboat=wool_landing, threshing=threshing, mill_cove=mill_cove, grain_wharf=grain_wharf, levee=levee, rope_ferry=rope_ferry)
SLOTS = {n: dict(main=(-5.6, 17.5), main2=(-3.4, 17.9), side=(1.6, 18.2)) for n in SCENES}
