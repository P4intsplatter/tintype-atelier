"""more6.py: pieces added for the sixth batch of towns (Bismarck, Elko, Eureka, Los Angeles, Omaha), and the shared pieces later batches use: ships and boats at any angle, bridges, wagons and teams. Same units and rules as kit.py."""
import numpy as np
from scipy import ndimage as ndi
import kit as K
from kit import *
import more as MORE
import more2 as M2
import more3 as M3
import more4 as M4
import more5 as M5
from more import ZZ, XX, rect, one, px_shape, _S
from more3 import poly_px, U0
from more5 import A3, fm, hand

pl = lambda pts, w, Z, m=1.2, **q: E.line(proj(np.array(pts, float)), max(m, w * F / np.mean([p[2] for p in pts])), Z, **{**dict(wob=.05, taper=(0, .01)), **q})      # a pole or rope between points in space, w metres thick


# ------------------------------------------------------------------ boxes, ships and boats at any angle
def axes(yaw): a = np.radians(yaw); return A3(np.cos(a), 0, np.sin(a)), A3(-np.sin(a), 0, np.cos(a))      # along (0 = pointing right, 90 = pointing away) and across


def ybox(C, yaw, L, B, y0, y1, tone=(.10, .42, .06), Z=None, pitch=.24, along='u', style='board', side=(), end=(), out=1.2):
    """a box turned by yaw, C = middle of its foot; draws only the faces we can see. tone: long side, short end, top"""
    d, n = axes(yaw); C = A3(*C); eye = A3(0, CAM, 0.); T = Z or C[2]
    if CAM > y1: q = np.array([C + d * a * L / 2 + n * b * B / 2 + UP * y1 for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]); poly_px(proj(q), tone[2], T, .1, 0, out)
    for ax, l, w, t, ho in ((d, L, B, tone[0], side), (n, B, L, tone[1], end)):
        nn = n if ax is d else d
        for sd in (-1, 1):
            c = C + nn * sd * w / 2
            if (eye - c) @ (nn * sd) > 0: E.face(c - ax * l / 2 + UP * y0, ax, UP, rect(l, y1 - y0), t, pitch, along, T * .999, style, out, holes=ho)


def ship(X, Z, yaw=75, L=34., B=8., free=2.6, masts=((.34, 21), (.70, 20)), rig='schooner', tone=.66, bowsprit=6., cargo=False, house=(.10, .24), band=True, seed=1, rake=1.6, sheer=1.1, lights=0):
    """a wooden sailing ship moored, its sails furled. yaw: bow pointing right 0, away 90, toward us -90. masts: (place along the hull from the stern 0 to the bow 1, height over the water)"""
    d, n = axes(yaw); C = A3(X, SEA, Z); t = np.linspace(0, 1, 41); r = np.random.default_rng(seed); Zn = max(12., Z - abs(d[2]) * L / 2 - 1); T = Zn
    hb = B / 2 * np.interp(t, [0, .10, .30, .60, .80, .92, 1.], [.66, .82, 1., 1., .84, .50, .03]); g = free + sheer * (np.abs(2 * t - .9) ** 2.2); ax = lambda v: C + d * (np.asarray(v, float)[..., None] - .5) * L
    top = lambda sd, dy=0.: ax(t + .0) + n * (sd * hb)[:, None] + UP * (g + dy)[:, None] + d * (rake * t ** 8)[:, None]; wl = lambda sd: ax(.04 + .93 * t) + n * (sd * hb * .86)[:, None] + UP * .0; near = 1 if (A3(0, CAM, 0) - C) @ n > 0 else -1

    def go():
        LW = lambda z, w: max(1., w * F / z)
        px_shape(np.concatenate([proj(top(-near)), proj(wl(-near))[::-1]]), min(.8, tone + .1), T, .2, 3, 1.3, 14)
        poly_px(np.concatenate([proj(top(near)), proj(top(-near))[::-1]]), .16, T * .999, .1, 4, 1.2); a, b = proj(top(-near)), proj(top(-near, -.8)); poly_px(np.concatenate([a, b[::-1]]), .42, T * .998, .1, 4, .9)
        if house: c = ax(np.mean(house)); ybox((c[0], 0, c[2]), yaw, (house[1] - house[0]) * L, B * .5, SEA + free - .5, SEA + free + 1.5, (.12, .32, .05), T * .997, side=[(.8 + 2 * i, 1.0, 1.4 + 2 * i, 1.6) for i in range(int((house[1] - house[0]) * L / 2.2))])
        if cargo: c = ax(.52); [ybox((c[0], 0, c[2]), yaw, L * .26 - .5 * i, B * .74 - .3 * i, SEA + free - .5 + .55 * i, SEA + free + .05 + .55 * i, (.14, .30, .05), T * (.996 - .0005 * i), .14) for i in range(4)]
        tops = []
        for i, (v, h) in enumerate(masts):
            m = ax(np.array(v)); y = lambda u: m + UP * (h * u) + d * (-.02 * h * u); z = m[2]; w0 = LW(z, .46)
            q = proj(np.array([y(.05), y(1.)])); k = np.array([1., 0]); poly_px([q[0] - k * w0 / 2, q[1] - k * w0 * .2, q[1] + k * w0 * .2, q[0] + k * w0 / 2], .55, T * .99, .4, 86, 1.0, 4); tops.append((v, h, y, z))
            sh = np.interp(v, t, hb); gl = np.interp(v, t, g)
            for sd in (-1, 1):                                                       # shrouds with a few ratlines
                ft = [m + n * sd * sh + d * e + UP * gl for e in (-1.7, -.8, .1)]; hd = y(.62 if rig == 'square' else .74); [E.line(proj([a, hd]), LW(z, .035), T * .989, wob=.05) for a in ft]
                for u in np.linspace(.1, .85, 9): E.line(proj([ft[0] + (hd - ft[0]) * u, ft[2] + (hd - ft[2]) * u]), .8, T * .989, wob=.03)
            if rig == 'square' and not (i == len(masts) - 1 and False):
                for u, l in ((.40, .54), (.58, .44), (.74, .34), (.88, .24)):         # yards across the ship, each with its sail furled in a long uneven roll
                    c = y(u); w = h * l / 2 * 1.06; e = proj(np.array([c - n * w, c, c + n * w])); s = F / z; uu = np.linspace(-.93, .93, 24); base = np.stack([np.interp(uu, [-1, 0, 1], e[:, 0]), np.interp(uu, [-1, 0, 1], e[:, 1])], 1); th = s * (.16 + .20 * (1 - uu ** 2)) * (1 + .22 * np.sin(uu * 21 + i + u * 9))
                    poly_px(np.concatenate([base + (0, -1), (base + np.stack([0 * th, th], 1))[::-1]]), .08, T * .988, .5, 20, 1., 4); E.line(e, max(1.6, .16 * s), T * .987, wob=.05, taper=(.15, .15), k=20); [E.line([base[j] - (0, 1.5), base[j] + (0, th[j] + 1)], 1.2, T * .986, wob=0) for j in range(3, 22, 4)]; [E.line(proj([y(min(1., u + .14)), c + n * sd * w * .96]), .8, T * .987, wob=.05) for sd in (-1, 1)]
            elif rig == 'schooner':                                                  # boom and gaff, the sail rolled on the boom
                bl = (L * .30, L * .26)[i % 2]; a, b = y(.16), y(.16) - d * bl + UP * .7; u = np.linspace(.04, .96, 22)[:, None]; p = proj(np.array([a + (b - a) * v for v in u[:, 0]])); s = F / np.linspace(a[2], b[2], 22); th = s * (.34 + .22 * np.sin(np.pi * u[:, 0])) * (1 + .18 * np.sin(u[:, 0] * 30)); poly_px(np.concatenate([p, (p - np.stack([0 * th, th], 1))[::-1]]), .07, T * .986, .5, 24, 1.1, 5); E.line(proj([a, b]), LW(z, .16), T * .985, wob=.05); c = y(.24) - d * bl * .72 + UP * 1.2; E.line(proj([y(.22), c]), LW(z, .12), T * .985, wob=.05); E.line(proj([y(.95), b]), .8, T * .985, wob=.05)
        bw = top(near)[-1]; tip = bw + d * bowsprit + UP * bowsprit * .34
        if bowsprit: pl([bw - d * 1.5 - UP * .3, tip], .30, T * .985, 2., taper=(0, .4))
        for i, (v, h, y, z) in enumerate(tops):
            if i + 1 < len(tops): E.line(proj([y(.97), tops[i + 1][2](.94)]), .9, T * .986, wob=.05); E.line(proj([y(.70), tops[i + 1][2](.70)]), .8, T * .986, wob=.05)
        if bowsprit: [E.line(proj([tops[-1][2](u), bw + (tip - bw) * w]), .9, T * .986, wob=.05) for u, w in ((.97, 1.), (.74, .72), (.60, .35))]
        a, b = proj(top(near)), proj(wl(near)); px_shape(np.concatenate([a, b[::-1]]), tone, T * .98, .28, 3, 1.6, 16)
        if band: E.line(a + (b - a) * .17, 1.7, T * .979, white=True, wob=.05, taper=(.02, .02)); E.line(a + (b - a) * .30, 1.0, T * .979, white=True, wob=.05, taper=(.02, .02))
        if d @ (A3(0, CAM, 0) - ax(0.)) < 0:                                          # the stern faces us
            c = ax(0.); w = hb[0]; gy_ = g[0]; v = lambda e, y: c + n * w * e + UP * gy_ * y; px_shape(proj(np.array([v(1, 1), v(-1, 1), v(-.98, .74), v(-.72, .42), v(-.26, .16), v(-.06, -.12), v(.06, -.12), v(.26, .16), v(.72, .42), v(.98, .74)])), .46, T * .978, .3, 4, 1.8, 14); E.line(proj(np.array([v(1, .78), v(-1, .78)])), 1.6, T * .977, white=True, wob=.05, taper=(.02, .02)); E.line(proj(np.array([v(1.02, 1.0), v(-1.02, 1.0)])), 2.4, T * .977, wob=.05, taper=(.02, .02)); pl([v(0, .52) - d * .1, v(0, -.2) - d * .1], .22, T * .977, 2.)
            for e in np.linspace(-.55, .55, lights) if lights else (): poly_px(proj(np.array([v(e - .10, .56), v(e + .10, .56), v(e + .10, .72), v(e - .10, .72)])), .92, T * .977, 0, 88, 1.0)
        w_ = np.concatenate([b, proj(wl(-near))]); lo = w_[:, 1].max(); x0, x1 = w_[:, 0].min(), w_[:, 0].max()                    # broken reflection
        for i in range(16): v = r.uniform(0, 1); y_ = np.interp(v, [0, 1], [b[0, 1], b[-1, 1]] if b[0, 0] < b[-1, 0] else [b[-1, 1], b[0, 1]]) + 3 + r.uniform(0, 30); x = x0 + (x1 - x0) * v; l = r.uniform(18, 60); E.line([(x - l / 2, y_), (x + l / 2, y_ + r.uniform(-1, 1))], r.uniform(1.0, 2.0), T * .98, wob=.5, taper=(.3, .3))
    add(Zn, go)


# ------------------------------------------------------------------ bridges
def truss_bridge(A, B, n=11, deck=14., h=7.5, w=5.5, base=None, seed=2):
    """a long iron railroad bridge on paired iron tubes: A and B are its two ends (X, Z); the trusses stand on the deck"""
    A, B = A3(A[0], 0, A[1]), A3(B[0], 0, B[1]); u = (B - A) / np.linalg.norm(B - A); v = A3(-u[2], 0, u[0]); L = np.linalg.norm(B - A); base = SEA if base is None else base; at = lambda t, s=0., y=0.: A + u * L * t + v * s * w / 2 + UP * (deck + y)
    for i in range(n):
        def span(i=i):
            t0, t1 = i / n, (i + 1) / n; T = min(at(t0)[2], at(t1)[2]); m = at((t0 + t1) / 2)[2]; lw = lambda q, lo=.9: max(lo, q * F / m)
            for s in (-1, 1):                                                      # pier: two tubes tied together, a little uneven
                c = at(t0, s * 1.05); q = proj(np.array([c - UP * .4, A3(c[0], base, c[2])])); r = lw(1.0, 1.6); poly_px([q[0] - (r, 0), q[0] + (r, 0), q[1] + (r * 1.15, 0), q[1] - (r * 1.15, 0)], .46, T, .6, 87, 1., 5)
            a, b = proj(np.array([at(t0, -1.05, -3.), at(t0, 1.05, -3.)])); E.line([a, b], lw(.5), T, wob=0)
            near = -1 if (at((t0 + t1) / 2, -1) - A3(0, CAM, 0)) @ v * -1 < 0 else 1
            for s in (-near, near):
                k = 6; tt = t0 + (t1 - t0) * np.linspace(.015, .985, k + 1); sh = 1.0 if s == near else .62; ln = lambda p, q, wd: E.line(proj([p, q]), lw(wd * sh, .8), T * (.999 if s == near else 1), wob=.03, taper=(0, .01))
                ln(at(tt[0], s), at(tt[-1], s), .85); ln(at(tt[1], s, h), at(tt[-2], s, h), .62); ln(at(tt[0], s), at(tt[1], s, h), .62); ln(at(tt[-1], s), at(tt[-2], s, h), .62)
                for j in range(1, k): ln(at(tt[j], s), at(tt[j], s, h), .34); (ln(at(tt[j], s, h), at(tt[j + 1], s), .20) if j < k / 2 else None); (ln(at(tt[j], s, h), at(tt[j - 1], s), .20) if j > k / 2 else None)
            for t in (t0 + (t1 - t0) * .18, t0 + (t1 - t0) * .82): E.line(proj([at(t, -1, h), at(t, 1, h)]), lw(.3), T, wob=0)
        add(at((i + .5) / n)[2], span)


def trestle(A, B, y=12., n=12, w=3.4, ground=None, rail_=True, brace=True, piles=4):
    """a timber trestle: bents of leaning piles with crossed braces, stringers and ties. A, B: ends (X, Z)"""
    A, B = A3(A[0], 0, A[1]), A3(B[0], 0, B[1]); u = (B - A) / np.linalg.norm(B - A); v = A3(-u[2], 0, u[0]); L = np.linalg.norm(B - A); gr = ground or (lambda p: gy(p[0], p[2])); ds = sorted(range(n), key=lambda i: -(A + u * L * i / (n - 1))[2]); Zm = (A[2] + B[2]) / 2
    for i in range(n):
        def bent(i=i):
            c = A + u * L * i / (n - 1); g = gr(c) - .2; z = c[2]
            for s, lean in ((-1, .16), (-.35, .04), (.35, -.04), (1, -.16)) if piles == 4 else ((-1, .16), (1, -.16)): pl([c + v * s * w / 2 + UP * y, c + v * s * (w / 2 + abs(lean) * (y - g)) + UP * g], .30, z, 1.4)
            for a, b in ((.06, .5), (.5, .97)) if y - g > 6 else ((.08, .95),):
                p = lambda s, q: c + v * s * (w / 2 + .16 * (y - g) * q) + UP * (y - (y - g) * q); (pl([p(-1, a), p(1, b)], .15, z, 1.), pl([p(1, a), p(-1, b)], .15, z, 1.)) if brace else None; pl([p(-1.05, b), p(1.05, b)], .22, z, 1.)
            pl([c - v * (w / 2 + .3) + UP * (y - .1), c + v * (w / 2 + .3) + UP * (y - .1)], .36, z, 1.6)
        add((A + u * L * i / (n - 1))[2], bent)
    def deck():
        near = 1 if (A3(0, CAM, 0) - (A + B) / 2) @ v > 0 else -1; O = A + v * near * w / 2 + UP * (y - .1); E.face(O, u, UP, rect(L, .55), .34, .28, 'u', Zm, 'board', 1.3)
        if CAM > y: E.face(A - v * w / 2 + UP * (y + .45), u, v, rect(L, w), .12, .35, 'v', Zm, 'board', 1.0)
        elif rail_: [E.line(proj([O + u * a + UP * .55, O + u * a + UP * .85]), 1.6, Zm, wob=0) for a in np.arange(.3, L, .75)]; E.line(proj([O + UP * .95, O + u * L + UP * .95]), 1.8, Zm, wob=.05)
    add(min(A[2], B[2]) - .1, deck)


# ------------------------------------------------------------------ wagons and teams
def wheel(o, s, Z, cx, r, n=12, w=2.4, seed=1, y=None):
    """a wooden wagon wheel side on, a little out of round, with tapering spokes"""
    q = np.random.default_rng(seed); c = np.array([cx, r if y is None else y]); a = np.linspace(0, 2 * np.pi, 40); g = r * (1 + .012 * np.sin(2 * a + seed) + .008 * np.sin(5 * a)); [L_(o, s, np.stack([c[0] + v * g * np.cos(a), c[1] + v * g * np.sin(a)], 1), ww, Z, k=60) for v, ww in ((1, w), (.86, w * .45))]
    for i in range(n): t = 2 * np.pi * i / n + q.uniform(-.03, .03); e = np.array([np.cos(t), np.sin(t)]); L_(o, s, [c + e * r * .12, c + e * r * .86], w * .72, Z)
    E.form(o, s, [('e', tuple(c), r * .15, r * .15)], .5, .4, 40, 2.4, 1.2, Z, .1)


def team(X, Z, k, spec, s1=1.):
    """animals in harness side on, facing left when k = 1. spec: (dx, dark, kind[, depth behind]); dx counted along the way they face"""
    for dx, dk, kd, *dz in spec:
        z = Z + (dz[0] if dz else 0)
        def go(dx=dx, dk=dk, kd=kd, z=z):
            x = X - dx * k; o, s = proj(P(x, z)), F / z * s1; gshadow(x, z, 1.7); beast(o, s, z, dk, 'steer' if kd == 'ox' else 'horse', k); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=z), **q}); u = lambda *p: (p[0] * k, p[1])
            if kd == 'mule': [f([('p', [u(-.80 + d, 1.64), u(-.76 + d * 1.6, 1.98), u(-.72 + d, 1.68)])], .5, .3, 80) for d in (-.09, .02)]
            if kd == 'ox': f([cap(u(-.62, 1.38), u(-.98, 1.46), .075, .065)], .5, .5, 20, 3, 1.3, soft=.2); L_(o, s, [u(-.70, 1.38), u(-.74, .86), u(-.92, .90), u(-.90, 1.42)], 2.2, z)
            else: L_(o, s, [u(-.58, 1.44), u(-.50, .84)], 4.0, z); L_(o, s, [u(-.54, 1.06), u(.95, .92)], 2.2, z); L_(o, s, [u(.05, 1.40), u(.08, .84)], 1.8, z)
        add(z, go)


def big_wagon(X, Z, k=1, L=3.6, h=1.15, cover=1.9, load=None, wheels=(.62, .84), tongue=2.2, seed=1, tone=.34, rack=0):
    """a heavy high-sided freight wagon side on; X: its front, the bed runs away from the way it faces (left when k = 1). cover: height of the canvas over the box, 0 for none; load: 'sacks', 'boxes', 'ore'"""
    def go():
        o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: (p[0] * k, p[1]); r = np.random.default_rng(seed); shadow([P(X - .5 * k, Z), P(X + (L + .5) * k, Z), P(X + (L + 1.0) * k, Z + 1.0), P(X, Z + 1.0)], Z * .995, .5); y0 = wheels[0] * 1.25 + .18; y1 = y0 + h
        L_(o, s, [u(-tongue, .92), u(.2, y0 - .06)], 3.4, Z)
        if cover:
            m = r.uniform(-.06, .06); top_ = y1 + cover; f([('p', [u(-.12, y1 - .1), u(-.62, y1 + cover * .62), u(-.34, top_ - .06), u(.4, top_ - .10 + m), u(L * .5, top_ - .22), u(L - .3, top_ - .06 - m), u(L + .42, top_ + .02), u(L + .72, y1 + cover * .60), u(L + .08, y1 - .1)])], .04, .38, 86, 3, 1.4, soft=.7, rnd=.9)
            for v in np.linspace(.04, .96, 5): x = L * v; b = (v - .5) * .5; L_(o, s, [u(x, y1), u(x + b * .7, y1 + cover * .6), u(x + b, top_ - .16)], 1.0, Z, taper=(.1, .2))
            for _ in range(16): x = r.uniform(0, L); y = y1 + r.uniform(.1, .8) * cover; L_(o, s, [u(x, y), u(x + r.uniform(-.1, .1), y - r.uniform(.15, .4))], 1.0, Z, taper=(.2, .6))
        if load == 'ore': q = np.linspace(.05, L - .05, 15); f([('p', [u(0, y1 - .1)] + [u(x, y1 + .10 + .34 * np.sin(np.pi * x / L) + r.normal(0, .035)) for x in q] + [u(L, y1 - .1)])], .52, .4, 40, 2.4, 1.2, soft=.2); [f([('p', [u(x + a, y + b) for a, b in ((-.10, 0), (-.05, .10), (.07, .09), (.11, .0))])], r.uniform(.1, .6), .6, 40, soft=.2) for x, y in [(x, y1 + .04 + .26 * np.sin(np.pi * x / L)) for x in np.linspace(.4, L - .4, 9)]]
        if load == 'boxes': [f([('p', [u(x, y), u(x + w, y), u(x + w, y + q), u(x, y + q)])], t, .35, 2, 3, 1.2, soft=.2) for x, y, w, q, t in ((.2, y1 - .1, 1.0, .75, .10), (1.3, y1 - .1, .9, .60, .24), (2.3, y1 - .1, 1.0, .82, .08), (.8, y1 + .55, 1.0, .5, .16))]
        if load == 'sacks': [f([('p', [u(x - .42, y), u(x - .44, y + .17), u(x - .32, y + .29), u(x, y + .32), u(x + .33, y + .29), u(x + .45, y + .15), u(x + .42, y)])], t, .55, 20, 3, 1.2, soft=.7, rnd=.12) for i in range(3) for x, y, t in [(.5 + .86 * j + .2 * (i % 2), y1 - .16 + .27 * i, (.08, .2, .12)[(i + j) % 3]) for j in range(int(L / .9) - i)]]
        f([('p', [u(-.02, y0), u(L - .02, y0), u(L + .26, y1), u(-.26, y1)])], tone, .4, 0, 2.8, 1.5, soft=.2); n = max(3, int(h / .28)); [L_(o, s, [u(-.02 - .24 * j / n, y0 + h * j / n), u(L - .02 + .28 * j / n, y0 + h * j / n)], 1.2, Z) for j in range(1, n)]
        for v in (.10, .36, .64, .90): x = L * v; L_(o, s, [u(x, y0 - .06), u(x + (v - .5) * .5, y1 + .06)], 3.0, Z)
        L_(o, s, [u(.0, y0 - .12), u(L, y0 - .12)], 4.0, Z)
        for cx, q, sd in ((.42, wheels[0], 3), (L - .62, wheels[1], 5)): wheel(o, s, Z * .998, cx * k, q, 12, 2.6, sd + seed)
    add(Z, go)


# ------------------------------------------------------------------ far land
def soft_hills(pts, Z=600, tone=.10, seed=3, n=80, tufts=0):
    """rounded grassy or bare hills: points in picture pixels above the horizon; short curved strokes follow the slopes"""
    def go():
        HY_ = K.G.HY; r = np.random.default_rng(seed); x, y = np.array(pts, float).T; u = np.linspace(x[0], x[-1], 240); h = ndi.gaussian_filter1d(np.interp(u, x, y) + np.interp(u, np.linspace(x[0], x[-1], 30), r.normal(0, 1.6, 30)), 4); px_shape(np.concatenate([np.stack([u, HY_ - h], 1), [(x[-1], HY_ + 3), (x[0], HY_ + 3)]]), tone, Z, .3, 76, 1.2, 18)
        for _ in range(n):
            i = int(r.integers(4, 232)); v0 = r.uniform(.05, .6); sl = (h[min(i + 6, 239)] - h[max(i - 6, 0)]) * .5; l = r.uniform(.15, .4); w = np.linspace(0, 1, 6); E.line(np.stack([u[i] + (6 - sl) * w * r.uniform(.4, 1.6), HY_ - h[i] * (1 - v0 - l * w) - 1], 1), r.uniform(.8, 1.5), Z * .99, wob=.3, taper=(.2, .6))
    add(Z, go)


def peaks(pts, Z=640, seed=5, tone=.10, snow=0., woods=0., rough=1.):
    """a high broken mountain range: every summit throws down crooked spurs, each shaded on the side away from the light. pts in picture pixels above the horizon; snow: share of the height left white at the top; woods: how thickly the foot is dotted with trees"""
    def go():
        HY_ = K.G.HY; r = np.random.default_rng(seed); x, y = np.array(pts, float).T; N = 420; u = np.linspace(x[0], x[-1], N); n = sum(np.interp(u, np.linspace(x[0], x[-1], m), r.normal(0, a, m)) for m, a in ((34, 5.5), (90, 3.2), (210, 1.4))) * rough; h = np.maximum(np.interp(u, x, y) + n, 6); H_ = lambda q: np.interp(q, u, h)
        px_shape(np.concatenate([np.stack([u, HY_ - h], 1), [(x[-1], HY_ + 4), (x[0], HY_ + 4)]]), tone * (0 if snow else 1), Z, .1, 74, 1.4, 14); hs = ndi.gaussian_filter1d(h, 5); tops = [i for i in range(6, N - 6) if hs[i] == hs[i - 6:i + 7].max()]; spurs = [(u[i], h[i], 1.) for i in tops] + [(u[i], h[i], r.uniform(.35, .7)) for i in range(5, N - 5, 9) if min(abs(i - t) for t in tops) > 5]
        for x0, y0, g in spurs:
            for sd in ((-1, 1) if g == 1. else (r.choice([-1, 1]),)):
                m = 26; v = np.linspace(0, 1, m); L = y0 * g * r.uniform(.72, .95); px = x0 + sd * L * r.uniform(.25, .75) * v + ndi.gaussian_filter1d(np.cumsum(r.normal(0, 1.5, m)), 1.2); py = np.minimum(y0 - 1 - L * v, H_(px) - 1); E.line(np.stack([px, HY_ - py], 1), (1.8 if g == 1 else 1.2) * (1 if not snow else .9), Z * .99, wob=.5, taper=(.02, .5), k=m)
                for j in range(1, m - 3):                                          # the shaded facet falls away to the right of each spur
                    f = py[j] / max(y0, 1); w = L * r.uniform(.07, .15) * (1.15 - .5 * v[j]) * (1. if g == 1 else .7)
                    if r.random() < (.92 if f < 1 - snow else .45): q = np.array([[px[j], py[j]], [px[j] + w * .45, py[j] - w * .55], [px[j] + w * .8, py[j] - w * 1.25]]); q[:, 1] = np.minimum(q[:, 1], H_(q[:, 0]) - 1); E.line(np.stack([q[:, 0], HY_ - np.maximum(q[:, 1], 0)], 1), r.uniform(.9, 1.7) * (1 if f < 1 - snow else .8), Z * .989, wob=.2, taper=(.05, .7), k=6)
        for i in range(int((x[-1] - x[0]) * woods)): q = r.uniform(x[0], x[-1]); t = H_(q); yy = t * r.random() ** 1.4 * (1 - snow) * .8; E.strokes(np.array([[(q, HY_ - yy + 2), (q, HY_ - yy - 2), (q, HY_ - yy - r.uniform(4, 7))]]), r.uniform(1.6, 2.8), Z * .985, taper=(.05, .9))
    add(Z, go)


def forest_hills(pts, Z=620, tone=.14, seed=4, dens=1., th=9, fade=1.):
    """steep evergreen hills: a pale mass with ranks of small pointed trees; fade below 1 thins them into fog"""
    def go():
        HY_ = K.G.HY; r = np.random.default_rng(seed); x, y = np.array(pts, float).T; u = np.linspace(x[0], x[-1], 300); h = np.interp(u, x, y) + np.interp(u, np.linspace(x[0], x[-1], 50), r.normal(0, 2.0, 50)); px_shape(np.concatenate([np.stack([u, HY_ - h], 1), [(x[-1], HY_ + 3), (x[0], HY_ + 3)]]), tone * fade, Z, .2, 80, .9 * fade, 18); n = int((x[-1] - x[0]) * dens * .55)
        for i in range(n):
            q = r.uniform(x[0], x[-1]); H_ = np.interp(q, u, h); v = r.random() ** 1.5; yb = HY_ - H_ * (1 - v * .93) + 2; t = th * r.uniform(.6, 1.3) * (.7 + .6 * v)
            E.strokes(np.array([[(q, yb), (q + .2, yb - t * .5), (q, yb - t)]]), t * r.uniform(.22, .42) * fade ** .5, Z * .99, taper=(.05, .95)) if r.random() < fade else None
    add(Z, go)


def iron_stack(X, Z, h=11., r=.34, y0=0., smoke=1.2, stays=True):
    """one plain sheet-iron stack with stay wires and a little smoke"""
    def go():
        o, s = proj(P(X, Z, y0)), F / Z; f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); f([('p', [(-r * 1.1, 0), (-r, h), (r, h), (r * 1.1, 0)])], .62, .4, 87, 2.6, 1.3, soft=.1, rnd=r); f([('p', [(-r * 1.4, h - .1), (-r * 1.3, h + .35), (r * 1.3, h + .35), (r * 1.4, h - .1)])], .5, .4, 87, 2.6, 1.2, soft=.1); [L_(o, s, [(0, h * .86), (d, h * .30)], .9, Z) for d in ((-h * .34, h * .30) if stays else ())]
        if smoke:
            q = np.random.default_rng(int(Z)); u = np.linspace(0, 1, 40); cx, cy = smoke * 7 * u ** 1.3, h + .5 + 2.8 * u ** .7 + .25 * np.sin(u * 12); w = .3 + 1.2 * u; [L_(o, s, np.stack([cx + .3 * np.sin(u * 19 + g * 3), cy + g * w], 1)[: int(q.integers(20, 38))], 1.0, Z, wob=.3, taper=(.1, .7)) for g in np.linspace(-1, 1, 5)]
    add(Z, go)


def board_stack(X, Z, w=2.4, d=4., n=6, seed=1, long_=0.):
    """sawn boards stacked in the open with thin sticks between the courses; no two courses quite flush"""
    r = np.random.default_rng(seed)
    for i in range(n): dx, dw = r.uniform(-.07, .07), r.uniform(-.10, .06); add(Z + .02 - i * .05, lambda i=i, dx=dx, dw=dw, t=(.08, .20, .12)[int(r.integers(3))]: block(X + w / 2 + dx, Z, 0, w + dw, d + long_ * (i % 2), .27, .31 * i, (t, .46), pitch=.09, style='board', out=1.2))


def platform(x0, x1, z0, z1, h=1.1, Z=None):
    """a low plank freight platform on short posts"""
    def go():
        T = Z or z1; E.face(A3(x0, h, z0), XX, ZZ, rect(x1 - x0, z1 - z0), .10, .3, 'v', T, 'board', 1.2)
        for x, sd in ((x1, 1), (x0, -1)):
            if x * sd < 0: E.face(A3(x, h - .3, z0), ZZ, UP, rect(z1 - z0, .3), .42, .2, 'u', T, 'board', 1.2); poly_px(proj(np.array([(x, 0, z0), (x, 0, z1), (x, h - .3, z1), (x, h - .3, z0)])), .80, T * 1.0, .1, 80, .8); [pl([(x, 0, z), (x, h - .2, z)], .22, T * .999, 1.6, white=False) for z in np.arange(z0 + .1, z1, 2.2)]
        E.face(A3(x0, h - .3, z0), XX, UP, rect(x1 - x0, .3), .14, .2, 'u', T * .999, 'board', 1.4); poly_px(proj(np.array([(x0, 0, z0), (x1, 0, z0), (x1, h - .3, z0), (x0, h - .3, z0)])), .76, T * .999, .1, 80, .8); [E.face(A3(x - .1, 0, z0 - .02), XX, UP, rect(.22, h - .2), .16, .2, 'v', T * .998, 'board', 1.1) for x in np.linspace(x0 + .15, x1 - .15, max(3, int((x1 - x0) / 1.8)))]
    add(Z or z1, go)


def up_prop(f, up, Z=None):
    """lift a standing prop (barrel, crates) onto a platform: f draws at ground level"""
    old = K.gy
    n = len(things); f()
    for i in range(n, len(things)):
        z, g = things[i]
        def go(g=g):
            sv = K.height; K.height = lambda X, Z_: sv(X, Z_) + up
            try: g()
            finally: K.height = sv
        things[i] = (Z or z, go)


# ------------------------------------------------------------------ people
def _u(k): return lambda *p: (p[0] * k, p[1])


def _mf(o, s, Z): return lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q})


def vest(f, u, dark=.62): f([('p', [u(-.13, .95), u(-.16, 1.20), u(-.08, 1.42), u(.04, 1.42), u(.02, 1.18), u(.03, .95)])], dark, .4, 76, soft=.7, rnd=.12)


def plank_pair(X, Z, k=1):
    """two mill hands walking in step with one long plank on their far shoulders"""
    o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(-3.3, 1.43), (3.4, 1.55), (3.4, 1.63), (-3.3, 1.51)])], .16, .4, 1, 2.6, 1.4, Z, .1); L_(o, s, [(-3.3, 1.455), (3.4, 1.575)], 1.0, Z)
    for dx, hat, dk, top, leg, b in ((-1.75, 'slouch', .10, .10, .60, True), (1.75, 'cap', .62, .34, .46, False)):
        g = 1 if dx > 0 else -1; oo, ss, m = man(X + dx, Z - .02, k, (0, .90), (.03, 1.40), (.10, 1.63), ((.18, .50), (.30, .02)) if g > 0 else ((-.10, .52), (-.32, .05)), ((-.14, .52), (-.34, .05)) if g > 0 else ((.20, .50), (.30, 0)), ((.22, 1.24), (.20, 1.52)), ((.20, 1.22), (.30, 1.50)), **_S(top=top, legs=leg, hat=hat, hatdark=dk, beard=b, tilt=-2))


def box_lifter(X, Z, k=1):
    """a teamster heaving a wooden box up to the wagon bed"""
    o, s, m = man(X, Z, k, (0, .88), (.06, 1.39), (.08, 1.59), ((.20, .50), (.30, 0)), ((-.14, .50), (-.30, .02)), ((.28, 1.16), (.44, 1.26)), ((.30, 1.18), (.48, 1.28)), **_S(top=.08, legs=.60, hatdark=.42, beard=True, tilt=8)); f, u = _mf(o, s, Z), _u(k)
    f([('p', [u(.38, 1.20), u(1.02, 1.30), u(.96, 1.72), u(.33, 1.62)])], .12, .4, 8, 3, 1.4, soft=.2); [L_(o, s, [u(.37 - .02 * j, 1.20 + .14 * j), u(1.00 - .02 * j, 1.30 + .14 * j)], 1.1, Z) for j in (1, 2)]; L_(o, s, [u(.52, 1.22), u(.47, 1.64)], 2.0, Z); L_(o, s, [u(.86, 1.28), u(.81, 1.69)], 2.0, Z); hand(f, u(.45, 1.22), u(.56, 1.23))


def crate_truck(X, Z, k=1):
    """a porter tipping back a two-wheeled hand truck with one wooden crate on it"""
    o, s, f = fm(X, Z); u = _u(k); gshadow(X + .5 * k, Z, 1.3); d = np.array([-.62, .785]); n = np.array([.785, .62]); c = np.array([1.12, .20]); g = lambda a, b_: u(*(c + d * a + n * b_)); f([('p', [g(.04, .03), g(.04, .74), g(.92, .74), g(.92, .03)])], .10, .45, 50, soft=.2, out=1.5); [L_(o, s, [g(a, .03), g(a, .74)], 1.2, Z) for a in (.26, .48, .70)]; [L_(o, s, [g(.04, b), g(.92, b)], 2.0, Z) for b in (.16, .62)]
    L_(o, s, [g(0, 0), g(1.62, 0)], 4.0, Z); L_(o, s, [g(0, -.02), g(0, .60)], 3.4, Z); a = np.linspace(0, 2 * np.pi, 16)[:-1]; f([('p', np.stack([(1.04 + .155 * np.cos(a) * (1 + .05 * np.sin(2 * a))) * k, .155 + .150 * np.sin(a)], 1))], .6, .3, 40, out=1.4)
    man(X, Z - .03, k, (-.12, .90), (-.06, 1.41), (.0, 1.60), ((.10, .50), (.16, 0)), ((-.24, .50), (-.42, .02)), ((-.02, 1.12), (.16, 1.24)), ((.04, 1.14), (.18, 1.40)), **_S(top=.10, legs=.60, hat='cap', hatdark=.62, tilt=-2))


def barrel_brace(X, Z, k=1):
    """a freight clerk in a waistcoat bracing an upright barrel with both hands"""
    o, s, f = fm(X, Z); u = _u(k); bx = .66 * k; gshadow(X + bx, Z, .8); f([('p', [(bx - .28, 0), (bx - .36, .46), (bx - .27, .92), (bx + .27, .94), (bx + .35, .46), (bx + .28, 0)])], .30, .6, 88, soft=.3, rnd=.3, out=1.3); f([('e', (bx, .93), .27, .065)], .05, .1, 0, soft=.2); [L_(o, s, [(bx - .33, y), (bx, y - .035), (bx + .33, y + .01)], 2.0, Z) for y in (.18, .34, .60, .76)]
    o, s, m = man(X, Z - .03, k, (-.06, .90), (.10, 1.38), (.19, 1.57), ((.06, .50), (.06, 0)), ((-.18, .50), (-.34, .02)), ((.24, 1.12), (.48, .97)), ((.34, 1.14), (.60, .98)), **_S(top=.05, legs=.50, hatdark=.30, braces=False, tilt=-8)); f = _mf(o, s, Z); f([('p', [u(-.17, .95), u(-.17, 1.20), u(-.02, 1.40), u(.10, 1.40), u(.06, 1.18), u(.02, .95)])], .62, .4, 76, soft=.7, rnd=.12); f([cap(u(.10, 1.33), u(.24, 1.12), .062, .052), cap(u(.24, 1.12), u(.48, .98), .05, .036)], .05, .6, 40); hand(f, u(.50, .97))


def signal_man(X, Z, k=1):
    """a railroad hand in a cap, one arm raised high, the other holding a folded flag at his side"""
    o, s, m = man(X, Z, k, (0, .92), (0, 1.43), (.03, 1.62), ((.07, .5), (.12, 0)), ((-.07, .5), (-.16, .02)), ((-.10, 1.14), (.02, .88)), ((.24, 1.62), (.34, 1.92)), **_S(top=.38, legs=.50, hat='cap', hatdark=.66, coat=.10, braces=False, tilt=4)); L_(o, s, [(.02 * k, .92), (.10 * k, .38)], 2.6, Z); E.form(o, s, [('p', [(.05 * k, .66), (.12 * k, .64), (.15 * k, .36), (.07 * k, .34)])], .10, .4, 80, 3, 1.1, Z, .4)


def lasher(X, Z, k=1):
    """a freighter hauling down on the lashing rope of a high load, both hands on it"""
    o, s, m = man(X, Z, k, (-.06, .88), (-.06, 1.40), (.02, 1.60), ((.20, .52), (.28, 0)), ((-.18, .50), (-.34, .02)), ((.20, 1.26), (.36, 1.44)), ((.16, 1.52), (.38, 1.70)), **_S(top=.08, legs=.60, hatdark=.40, beard=True, tilt=10)); L_(o, s, [(.46 * k, 3.05), (.385 * k, 1.72), (.36 * k, 1.42), (.30 * k, .96), (.38 * k, .5), (.30 * k, .10)], 2.4, Z, wob=.3); hand(_mf(o, s, Z), (.38 * k, 1.70), (.36 * k, 1.44))


def goad_man(X, Z, k=1):
    """an ox driver walking beside his team with a long goad over his shoulder"""
    o, s, m = man(X, Z, k, (0, .91), (.04, 1.42), (.10, 1.61), ((.18, .5), (.28, 0)), ((-.13, .52), (-.34, .03)), ((.10, 1.12), (.26, 1.22)), ((.14, 1.12), (.20, .90)), **_S(top=.12, legs=.58, hatdark=.22, beard=True)); L_(o, s, [(.52 * k, .86), (-.02 * k, 1.56), (-.95 * k, 2.62)], 3.0, Z, wob=.1, taper=(0, .4)); hand(_mf(o, s, Z), (.27 * k, 1.21))


def gate_lifter(X, Z, k=1):
    """a gardener bent over a small wooden water gate, drawing the board up with both hands"""
    o, s, f = fm(X, Z); u = _u(k); bx = .88
    f([('p', [u(bx - .52, -.35), u(bx - .52, .72), u(bx + .52, .72), u(bx + .52, -.35)])], .20, .4, 88, soft=.2, out=1.2); [L_(o, s, [u(bx + a, -.35), u(bx + a, .70)], 1.1, Z) for a in (-.30, -.08, .14, .34)]
    for a in (-.62, .62): f([('p', [u(bx + a - .07, -.45), u(bx + a - .07, 1.12), u(bx + a + .07, 1.12), u(bx + a + .07, -.45)])], .34, .5, 88, soft=.2, out=1.3)
    f([('p', [u(bx - .76, .98), u(bx - .76, 1.12), u(bx + .76, 1.12), u(bx + .76, .98)])], .16, .4, 2, soft=.2, out=1.3); f([('p', [u(bx - .05, .70), u(bx - .05, 1.34), u(bx + .05, 1.34), u(bx + .05, .70)])], .10, .4, 88, soft=.2); [L_(o, s, [u(bx + a, -.02 - .10 * j), u(bx + a + .5, -.03 - .10 * j)], 1.3, Z) for j, a in ((1, -.4), (2, -.1), (3, -.5))]
    o, s, m = man(X, Z - .03, k, (0, .86), (.32, 1.22), (.48, 1.38), ((.16, .48), (.14, 0)), ((-.12, .48), (-.30, .02)), ((.50, .98), (.80, 1.16)), ((.56, 1.0), (.84, 1.26)), **_S(top=.05, legs=.52, hatdark=.10, tilt=-8)); hand(_mf(o, s, Z), u(.86, 1.27), u(.84, 1.15))


def grove_woman(X, Z, k=1):
    """a woman in a long skirt and sunbonnet reaching up into a tree with one arm, a wicker basket on the other"""
    o, s, f = fm(X, Z); u = _u(k); gshadow(X, Z, 1.2)
    f([('p', [u(-.12, .98), u(-.26, .56), u(-.36, .06), u(-.22, .02), u(.24, .02), u(.32, .08), u(.20, .56), u(.12, .98)])], .28, .5, 84, soft=1, rnd=.24); [L_(o, s, [u(a, .88), u(b, .12)], 1.1, Z) for a, b in ((-.07, -.22), (-.01, -.06), (.05, .08), (.09, .20))]; f([('p', [u(-.02, .96), u(-.06, .30), u(.18, .28), u(.13, .96)])], .02, .3, 84, soft=.5, out=.9)
    f([cap(u(.08, 1.34), u(.28, 1.52), .052, .046), cap(u(.28, 1.52), u(.42, 1.82), .044, .034)], .16, .5, 40); hand(f, u(.44, 1.86))
    f([('p', [u(-.13, .95), u(-.14, 1.22), u(-.04, 1.40), u(.12, 1.41), u(.19, 1.28), u(.18, 1.10), u(.13, .95)])], .12, .5, 70, soft=1, rnd=.13); head(E, o, s, u(.09, 1.56), 8 * k, k, Z, 'none', False, .5, .12); f([('p', [u(.13, 1.72), u(-.02, 1.72), u(-.10, 1.60), u(-.09, 1.46), u(-.15, 1.36), u(-.01, 1.38), u(.05, 1.46), u(.05, 1.58), u(.17, 1.66)])], .04, .5, 74, soft=.6, rnd=.09, out=1.2)
    M4._basket(o, s, Z, [u(-.08, .70), u(-.14, .98), u(.40, .98), u(.34, .70)], .30); L_(o, s, [u(-.10, .98), u(.13, 1.20), u(.37, .98)], 2.0, Z); f([cap(u(-.03, 1.32), u(-.06, 1.10), .058, .050), cap(u(-.06, 1.10), u(.12, 1.14), .046, .036)], .10, .6, 40); hand(f, u(.13, 1.16))


K.POSES.update({
    'plank_pair': ([(-2.15, -1.30, 1.88), (1.35, 2.20, 1.86)], one(plank_pair)), 'box_lifter': ([(-.36, 1.02, 1.84)], one(box_lifter)), 'crate_truck': ([(-.55, 1.75, 1.84)], one(crate_truck)), 'barrel_brace': ([(-.40, 1.02, 1.82)], one(barrel_brace)),
    'signal_man': ([(-.35, .45, 1.98)], one(signal_man)), 'lasher': ([(-.42, .48, 1.86)], one(lasher)), 'goad_man': ([(-.42, .50, 1.86)], one(goad_man)), 'gate_lifter': ([(-.40, 1.0, 1.60)], one(gate_lifter)), 'grove_woman': ([(-.36, .50, 1.90)], one(grove_woman))})


# ------------------------------------------------------------------ the scenes
def redwood_wharf(o):
    """a lumber wharf in fog: a long plank sawmill with one stack at the left, stacks of sawn boards along the edge, a two-masted schooner moored with her stern to us, dim evergreen hills"""
    wharf_ground(track=False, hx0=0, hx1=1, shore=()); forest_hills([(560, 6), (700, 40), (860, 58), (1010, 50), (1180, 74), (1330, 62), (1460, 84), (1570, 78)], 640, .10, 4, 1.0, 9, .55); forest_hills([(980, 2), (1140, 20), (1290, 34), (1420, 30), (1570, 44)], 600, .16, 9, 1.0, 10, .9)
    add(30, lambda: K.shed(*o.get('mill', (-13.2, 23, 25, 5.0)))); iron_stack(*o.get('stack', (-15.2, 41, 11.0)))
    for i, a in enumerate(o.get('stacks', [])): board_stack(*a, seed=i + 2)
    for a in o.get('ships', []): ship(**a)
    [barrel(*a) for a in o.get('barrels', [])]; row(o.get('left', ['store', 'gable']), -1, x=13.6, z=o.get('left_from', 56))
    for z, h, q in ((13.6, 1.0, .24), (20.4, .9, .2), (44, .8, .2)): bollard(8.2, z, h, q)
    return [('wharf edge', (8.6, 0, 14), (8.6, 0, 40)), ('foot of the mill', (-13.2, 0, 24), (-13.2, 0, 46))]


def railhead(o):
    """where the track stops at a wide river: a standing boxcar and a plank platform at the left, a covered mule wagon on the bare bank, open water and low round treeless bluffs"""
    M2.bank_ground(); soft_hills(o.get('bluffs', [(560, 8), (680, 30), (800, 44), (930, 36), (1060, 58), (1200, 50), (1320, 68), (1450, 54), (1570, 60)]), 620, .09, 3, 110)
    rails(-10.2, z1=o.get('track_end', 46)); [K.boxcar(z, 8.6, 2.7, t, dr, x0=-11.55) for z, t, dr in o.get('cars', [(24, .42, 'door')])]; platform(*o.get('platform', (-8.4, -5.4, 23.5, 34)))
    for f_, a, up in ((barrel, (-7.6, 24.4), 1.1), (barrel, (-6.9, 24.8), 1.1), (crates, (-7.4, 27.5), 1.1)): up_prop(lambda: f_(*a), up, 23.4 + .1 * (a[1] - 24))
    w = o.get('wagon', {}); big_wagon(**w); team(w['X'], w['Z'], w.get('k', 1), [tuple(a) for a in o.get('team', [])]); [crates(*a) for a in o.get('crates', [])]; row(o.get('left', []), -1, x=13.5, z=o.get('left_from', 52)); [tent(*a) for a in o.get('tents', [])]
    return [('edge of the platform', (-5.4, 1.1, 23.5), (-5.4, 1.1, 34))]


def bridge_landing(o):
    """a river landing under a long iron bridge: a plank platform with barrels and crates at the left, a wide river, the bridge running away across it, a timber approach, brick and board warehouses under a bluff at the right"""
    terrain(right=o.get('right', (22, .16)), far='flat'); M4.shallow(lambda z: 0 * z - 1e4, lambda z: np.where(z < 46, -1e4, np.minimum(K.XR(z) - 4, 14 + .10 * z)), 9, 420, 9, .15); soft_hills(o.get('bluffs', [(-40, 26), (90, 34), (220, 24), (360, 30), (500, 20), (640, 26), (780, 18), (900, 14)]), 640, .10, 6, 90)
    A, B = o.get('bridge', ((34, 84), (-172, 330))); dk = o.get('deck', 14.); truss_bridge(A, B, o.get('spans', 11), dk, o.get('truss', 7.5), base=-1.); trestle((A[0] + 40, A[1] - 34), A, dk, 9, 4.)
    row(o.get('right_row', ['brick2', 'store', 'livery']), 1, x=o.get('right_x', 11), z=o.get('right_from', 33)); platform(*o.get('platform', (-15.5, -9.2, 19.5, 33)), h=.9)
    for i, (n_, X, Z) in enumerate(o.get('goods', [])): up_prop({'barrel': lambda: barrel(X, Z), 'crates': lambda: crates(X, Z)}[n_], .9, 19.4 + .01 * Z)
    return [('edge of the platform', (-9.2, .9, 19.5), (-9.2, .9, 33)), ('foot of the warehouses', (o.get('right_x', 11) + .2, 0, 34), (o.get('right_x', 11) + .2, 0, 56))]


def freight_road(o):
    """a railroad town in open sage country: great covered freight wagons at the left, a long board depot with a plank platform across the middle, a two-storey frame hotel at the right, bare ranges"""
    terrain(far='flat'); MORE.ridge(o['ridge'], .10, 640); soft_hills(o.get('hills', [(-40, 18), (160, 30), (380, 22), (600, 32), (860, 20), (1100, 28), (1340, 18), (1570, 26)]), 560, .10, 5, 60)
    MORE.freight_cars(*o.get('cars', (-34, 92, ('box', 'box')))); MORE.depot_far(*o.get('depot', (-3, 60, 22, 8, 4.0))); row(o.get('right', ['hotel', 'store', 'gable']), 1, x=o.get('right_x', 7.4), z=o.get('right_from', 22)); row(o.get('left', []), -1, x=22, z=70)
    for w in o['wagons']: q = dict(w); tm = q.pop('team', []); big_wagon(**q); team(q['X'], q['Z'], q.get('k', 1), [tuple(a) for a in tm])
    r = np.random.default_rng(3)
    for i in range(54): Z = float(np.exp(r.uniform(np.log(15), np.log(80)))); X = r.uniform(-.75, .45) * Z; (M5.sage(X, Z, r.uniform(.35, .75), 60 + i) if abs(X - 1) > 4.5 and X < 5.5 and not (X > -14 and Z < 24) and not (abs(X + 3) < 15 and Z > 50) else None)
    return [('porch base', (o.get('right_x', 7.4) - 1.6, .15, 22.2), (o.get('right_x', 7.4) - 1.6, .15, 31))]


def orange_grove(o):
    """rows of round dark orange trees at the left, a long earth ditch with a wooden water gate in the middle, a low whitewashed house with a porch at the right, a high steep mountain wall behind"""
    terrain(far='flat'); peaks(o['ridge'], 640, 21, .08); M3.cottonwoods(150, -60, 70, 9, 7)
    for i, (X, Z, h) in enumerate(o['trees']): M3.apple_tree(X, Z, h, 25 + i, Z < 60)
    M3.ditch(*o.get('ditch', (.9, 11.5, 110, 1.3)))
    for a in o.get('houses', []): M5.flat_house(*a)
    if o.get('church'): church(*o['church'])
    row(o.get('right', []), 1, x=o.get('right_x', 9.6), z=o.get('right_from', 26)); [M4.mud_wall(*a) for a in o.get('walls', [])]
    for i in range(30): Z = float(np.exp(R.uniform(np.log(13), np.log(44)))); tuft(R.uniform(-.6, .34) * Z, Z, R.uniform(.12, .28), 700 + i)
    return [('left edge of the ditch', (.25, 0, 20), (.25, 0, 60))]


SCENES = dict(redwood_wharf=redwood_wharf, railhead=railhead, bridge_landing=bridge_landing, freight_road=freight_road, orange_grove=orange_grove)
SLOTS = {n: dict(main=(-5.6, 17.5), main2=(-3.4, 17.9), side=(1.6, 18.2)) for n in SCENES}
