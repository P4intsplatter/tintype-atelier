"""kit.py: the shared drawing kit. Gathered from the approved Deadwood and Galveston layouts, plus new parts. Edit this file directly.
Everything stands in metres in one 3D space. layout.py sets the camera in engrave.py before this module is imported."""
import numpy as np
from scipy import ndimage as ndi
import engrave as G
from engrave import *
E = Plate(seed=getattr(G, 'SEED', 7)); R = np.random.default_rng(getattr(G, 'SEED', 7) + 4); FONT = 'C:/Windows/Fonts/'; SEA = -2.0
things = []
def add(z, f): things.append((z, f))
height = lambda X, Z: 0 * (np.asarray(X, float) + np.asarray(Z, float))
def gy(X, Z): return float(height(np.array([[X]], float), np.array([[Z]], float))[0, 0])
def P(X, Z, up=0.): return np.array([X, gy(X, Z) + up, Z], float)
creek = street = XL = XR = D = None


_t = ndi.gaussian_filter(np.random.default_rng(3).standard_normal((512, 512)), 4, mode='wrap'); _t /= _t.std()


def nz(X, Z, wl):
    X, Z = np.broadcast_arrays(np.asarray(X, float), np.asarray(Z, float)); sh = X.shape
    v = ndi.map_coordinates(_t, [np.atleast_1d(Z / wl * 14) % 511, np.atleast_1d(X / wl * 14) % 511], order=1)
    return v.reshape(sh) if sh else float(v[0])


def curve(zs, xs):
    zs, xs = np.array(zs, float), np.array(xs, float); zz = np.geomspace(12, 800, 600)
    s = ndi.gaussian_filter1d(np.interp(np.log(zz), np.log(zs), xs), 14, mode='nearest')
    return lambda Z: np.interp(Z, zz, s)


def landtone(x, z):
    e = .02 * z + .15; ex = 2.0 + 1.2 * sstep(50, 160, z)
    hx = (height(x + e, z) - height(x - e, z)) / (2 * e) * ex; hz = (height(x, z + e) - height(x, z - e)) / (2 * e) * ex
    lam = (-hx * LIGHT[0] + LIGHT[1] - hz * LIGHT[2]) / np.sqrt(hx * hx + hz * hz + 1)
    t = .84 - 1.02 * lam + .08 * nz(x, z, 5) + (.16 + .10 * (x < XL(z))) * nz(x, z, 15) + .10 * (x < XL(z) - 1) + .13 * sstep(45, 110, z) * sstep(.05, .3, np.hypot(hx, hz))
    t = np.where(x < XL(z) - .5, np.maximum(t, .24 + .10 * nz(x, z, 6)), t)
    return np.clip(t, 0, 1) * (1 - .62 * sstep(60, 330, z)), hx / ex, hz / ex


def landstrokes(gap, L, thr, turn=0., wmax=1.25, gain=1.0):
    gx, gyy = np.meshgrid(np.arange(-5, W + 5, gap), np.arange(20, H + 5, gap))
    p = np.stack([gx.ravel(), gyy.ravel()], 1) + R.uniform(-.5, .5, (gx.size, 2)) * gap
    ix = np.clip((p * S).astype(int), 0, (W * S - 1, H * S - 1)); z = D[ix[:, 1], ix[:, 0]].astype(float)
    p, z = p[z < 1e8], z[z < 1e8]; x = (p[:, 0] - CX) / F * z
    t, hx, hz = landtone(x, z)
    wet = np.abs(x - creek(z)) < 1.5; road = (np.abs(x - street(z)) < 2.3) & (z < 170)
    t = np.where(road, t * .3, t); keep = ~wet & (R.random(len(p)) < np.clip((t - thr) * 2.6, 0, 1))
    p, z, x, t, hx, hz = (a[keep] for a in (p, z, x, t, hx, hz))
    y = height(x, z)
    sl2 = hx * hx + hz * hz; dX, dY, dZ = -hx, -sl2, -hz * .5
    vx = F * (dX / z - x * dZ / z ** 2); vy = F * (-dY / z - (CAM - y) * dZ / z ** 2)
    n = np.hypot(vx, vy) + 1e-9; k = sstep(.10, .30, np.sqrt(sl2))
    s = np.where(vy < 0, -1, 1); vx, vy = vx / n * s, vy / n * s
    vx = vx * k + (1 - k) * .98 * np.where(vx < 0, -1, 1); vy = vy * k + (1 - k) * .10
    a = np.arctan2(vy, vx) + np.radians(turn) + R.normal(0, .05, len(p)); ln = R.uniform(.6, 1.35, len(p)) * L * np.clip(1.25 - z / 260, .5, 1.1)
    bow = R.normal(.10, .06, len(p)); u = np.linspace(-.5, .5, 7)
    q = np.stack([p[:, :1] + np.cos(a)[:, None] * ln[:, None] * u - np.sin(a)[:, None] * (bow * ln)[:, None] * (1 - 4 * u * u),
                  p[:, 1:] + np.sin(a)[:, None] * ln[:, None] * u + np.cos(a)[:, None] * (bow * ln)[:, None] * (1 - 4 * u * u)], -1)
    zz = np.quantile(z, np.linspace(0, 1, 25))
    w = np.clip(.45 + (t - thr) * 1.9 * gain, .4, wmax) * np.clip(1.1 - z / 500, .6, 1)
    for i in range(24):                                              # by depth, so no stroke runs over a nearer ridge
        s = (z >= zz[i]) & (z <= zz[i + 1])
        far = np.zeros(1); lo, hi = zz[i] * .80, zz[i + 1] * 1.25
        E.strokes(q[s], w[s], clip=(D > lo) & (D < hi))
    return len(p)


def pine(X, Z, h, seed, thin=.0, base=None):
    def go():
        r = np.random.default_rng(seed); g = gy(X, Z) if base is None else base; p0 = proj([X, g, Z]); s = F / Z; ht = h * s
        lean = r.normal(0, .02); tip = p0 + (lean * ht, -ht); fog = np.clip(1.15 - Z / 420, .55, 1)
        E.line([p0 + (0, 2), tip], max(.9, .028 * ht) * fog, Z, taper=(.0, .95), wob=.1)
        n = int(np.clip(ht / 3.6, 8, 34)); wid = r.uniform(.17, .27); q, w = [], []
        for i in range(n):
            t = (i + r.uniform(0, .8)) / n
            if t < .03: continue
            if t > .86 + r.uniform(-.08, .08): break
            c = tip + (p0 - tip) * t
            for sd in (-1, 1):
                if r.random() < thin + (.20 if sd < 0 else .03): continue
                L = ht * wid * t * r.uniform(.6, 1.2) + 1.0; dr = r.uniform(.15, .45)
                for j in range(3):
                    f = r.uniform(.55, 1.0); u = np.linspace(0, 1, 6)
                    x = c[0] + sd * L * f * u; y = c[1] + L * f * (dr + .22 * j) * u ** 1.4 - L * .10 * u ** 3 + j * .8
                    q.append(np.stack([x, y], 1)); w.append(np.clip(ht / 50, .8, 2.0) * (1.0 if sd > 0 else .62) * fog)
        if q: E.strokes(np.array(q), np.array(w), Z, taper=(.05, .7))
    add(Z, go)


def snag(X, Z, h, seed):
    def go():
        r = np.random.default_rng(seed); p0 = proj(P(X, Z)); ht = h * F / Z; tip = p0 + (r.normal(0, .07) * ht, -ht)
        E.line([p0 + (0, 2), (p0 + tip) / 2 + r.normal(0, .012 * ht, 2), tip], max(1.1, .035 * ht), Z, taper=(0, .9), wob=.3)
        for i in range(int(r.integers(5, 9))):
            t = r.uniform(.25, .9); c = p0 + (tip - p0) * t; sd = r.choice([-1, 1]); L = ht * r.uniform(.08, .22) * (1.2 - t)
            e = c + (sd * L, -L * r.uniform(.1, .7)); E.line([c, (c + e) / 2 + (0, L * .1), e], max(.7, .013 * ht), Z, taper=(0, .9), wob=.2)
    add(Z, go)


def stump(X, Z, r0, h, seed, slope=0.):
    def go():
        r = np.random.default_rng(seed); s = F / Z; p = proj(P(X, Z)); n = 13; sh = []
        for a, L in zip(np.linspace(.15, np.pi - .15, 5) + r.normal(0, .1, 5), r.uniform(1.5, 2.3, 5)):
            sh.append(('c', (np.cos(a) * r0 * .75, r0 * .30), (np.cos(a) * r0 * L, -r0 * .40 * np.sin(a) - .02), r0 * .30, r0 * .07))
        sh.append(('p', [(-r0 * 1.12, 0), (-r0 * .92, h * .5), (-r0 * .9, h), (r0 * .9, h * 1.0), (r0 * .95, h * .5), (r0 * 1.15, 0), (0, -r0 * .3)]))
        E.form(p, s, sh, .46, .62, 86, 3.6, 1.2, Z, .8, r0 * 1.5)
        ry = r0 * .9 * (CAM - gy(X, Z) - h) / Z * 1.35
        sawn(p + (0, -h * s), r0 * .92 * s, ry * s, seed + 11, Z)
        for q in range(9):                                             # bark cut white out of the black side
            u = r.uniform(.05, .85) * r0; y = r.uniform(.12, .7) * h; E.line([p + (u * s, -y * s), p + (u * 1.06 * s, -(y - h * .3) * s)], 1.0, Z, white=True)
    add(Z, go)


def sawn(c, rx, ry, seed, Z, out=1.2):
    """the sawn end of a log or stump, in picture pixels: never a clean circle. Uneven outline, a few broken rings round an off-centre heart, drying cracks, hatching on the side away from the light"""
    r = np.random.default_rng(seed); c = np.asarray(c, float); a = np.linspace(0, 2 * np.pi, 41)[:-1]; wob = lambda m: 1 + m * (np.sin(a * 2 + r.uniform(0, 6)) + .7 * np.sin(a * 3 + r.uniform(0, 6)) + .5 * np.sin(a * 5 + r.uniform(0, 6)))
    q = wob(.035); E.form(np.zeros(2), 1.0, [('p', np.stack([c[0] + np.cos(a) * rx * q, -(c[1] + np.sin(a) * ry * q)], 1))], .06, .30, 38, 3, out, Z, .2, min(rx, ry)); heart = np.array([-.16 * rx, -.10 * ry]) + r.normal(0, .04, 2) * (rx, ry)
    n = int(np.clip(min(rx, ry) / 3.4, 2, 7))
    for i in range(n):
        f = (i + .55 + r.uniform(-.18, .18)) / (n + .25); w = wob(.05); p = np.stack([c[0] + heart[0] * (1 - f) + np.cos(a) * rx * f * w, c[1] + heart[1] * (1 - f) + np.sin(a) * ry * f * w], 1); s = int(r.integers(0, 40))
        for g in range(int(r.integers(2, 4))): m = int(r.integers(8, 17)); j = (s + np.arange(m)) % 40; E.line(p[j], r.uniform(.6, 1.0), Z, wob=.25, taper=(.3, .4)); s += m + int(r.integers(2, 6))
    for i in range(int(r.integers(2, 5))): b = r.uniform(0, 2 * np.pi); l0, l1 = r.uniform(.05, .3), r.uniform(.6, .97); E.line(np.stack([c + heart * (1 - l) + np.array([np.cos(b + .12 * l) * rx, np.sin(b + .12 * l) * ry]) * l for l in np.linspace(l0, l1, 5)]), r.uniform(.8, 1.4), Z, wob=.4, taper=(.4, .1))
    h = []
    for u in np.arange(-.95, .96, 3.0 / max(rx, ry)):                                                     # short hatching, lower right
        v0 = .30 + .25 * u * u + r.uniform(-.08, .08) - .35 * max(u, 0); v1 = np.sqrt(max(0, 1 - u * u)) * .93
        if v1 - v0 > .12: h.append(np.stack([c + np.array([(u + .10 * t) * rx, (v0 + (v1 - v0) * t) * ry]) for t in np.linspace(0, 1, 5)]))
    if h: E.strokes(np.array(h), 1.0, Z, taper=(.5, .1))


def log(A, B, r0, dark=.42):
    def go():
        a, bb = proj(A), proj(B); Zm = (A[2] + B[2]) / 2; ra, rb = r0 * F / A[2], r0 * F / B[2]; o = np.zeros(2)
        ang = np.degrees(np.arctan2(bb[1] - a[1], bb[0] - a[0]))
        E.form(o, 1.0, [('c', (a[0], -a[1]), (bb[0], -bb[1]), ra, rb)], dark, .6, ang, 3.4, 1.1, Zm * .97, .3, max(ra, rb))
        sawn(a, ra * .78, ra, int(abs(a[0] * 7 + a[1] * 3)), Zm * .97)
    add((A[2] + B[2]) / 2, go)


def stone(X, Z, r0, seed):
    def go():
        r = np.random.default_rng(seed); a = np.sort(r.uniform(0, 2 * np.pi, 8)); rr = r0 * r.uniform(.75, 1.1, 8)
        E.form(proj(P(X, Z)), F / Z, [('p', np.stack([np.cos(a) * rr, np.maximum(-.1 * r0, np.sin(a) * rr * .62 + r0 * .22)], 1))], .20, .75, 35, 3.0, .9, Z, .6, r0 * .9)
    add(Z, go)


def tuft(X, Z, h, seed):
    def go():
        r = np.random.default_rng(seed); p = proj(P(X, Z)); s = F / Z; n = 11; a = r.normal(0, .42, n); L = h * s * r.uniform(.5, 1.1, n); u = np.linspace(0, 1, 6)
        q = np.stack([p[0] + r.uniform(-.13, .13, n)[:, None] * s + np.sin(a)[:, None] * L[:, None] * u ** 1.5, p[1] + 1 - L[:, None] * u], -1); E.strokes(q, 1.1, Z, taper=(0, .9))
    add(Z, go)


def shadow(pts3, Z, tone=.62):
    p = proj(np.array(pts3)); bb = E.box(p)
    if bb is None: return
    m = E.polymask([p], bb); X, Y = E.grid(bb); E.put(bb, m, E.rule(bb, Y - .10 * X, np.full(m.shape, tone, np.float32), 4.0, .5, .2), Z, clear=False)


def house(X, Z, yaw, w, d, h, rise, front=(), side=(), text=(), ff=0., style='board', fst=None, roof='board', pitch=.2, chimney=None, awning=0., tone=(.10, .60),
          post=True, cornice=False, along='u', smoke=0, lside=()):
    a = np.radians(yaw); n = np.array([-np.sin(a), 0, -np.cos(a)]); U = np.array([np.cos(a), 0, -np.sin(a)])
    C = np.array([X, 0, Z]); C[1] = min(gy(*(C + s * U * w / 2 - k * n * d)[[0, 2]]) for s in (-1, 1) for k in (0, 1)) + .15
    FL, FR = C - U * w / 2, C + U * w / 2; BR, BL = FR - n * d, FL - n * d; eye = np.array([0, CAM, 0.])
    Zc = Z + d * .5 * np.cos(a) * .6

    def go():
        top = max(h + rise * .8, ff); off = np.array([.55 * top, 0, .10 * top])
        shadow([FR - UP * .1, FR + off, BR + off, BR, BL, FL], Zc * .97)
        L = lambda N: N @ LIGHT
        if (eye - FL) @ -U > 0:                                       # left wall, facing the light
            E.face(BL, n, UP, [(0, -.3), (d, -.3), (d, h), (0, h)], .06 if -U @ LIGHT > .3 else .34, pitch, along, Zc, style, holes=lside, shadow_top=.35)
        rs, rv = np.hypot(w / 2, rise), None; ov = .3
        for sd in (1, -1):                                             # roof planes
            Vv = (-sd * U * w / 2 + rise * UP) / rs; O = (FR if sd > 0 else FL) + h * UP - Vv * ov + n * (.25 if not ff else -.05)
            Ux = -n; N = -np.cross(Ux, Vv) * sd
            if (eye - O) @ N > 0:
                lit = N @ LIGHT / np.linalg.norm(N) > .55
                E.face(O, Ux, Vv, [(0, 0), (d + .5, 0), (d + .5, rs + ov), (0, rs + ov)], (.04 if lit else .46) if roof == 'shingle' else (.02 if lit else .58), .30 if roof == 'shingle' else .42, 'u' if roof == 'shingle' else 'v', Zc, roof, 1.3)
        if (eye - FR) @ U > 0:                                        # right wall, turned from the light
            E.face(FR, -n, UP, [(0, -.3), (d, -.3), (d, h), (0, h)], tone[1], pitch, along, Zc, style, holes=side, shadow_top=.55)
        if chimney:
            c0 = C - n * d * chimney[0] + U * chimney[1]; y0 = h + rise * .55; r1 = .17 if chimney[2] == 'pipe' else .32
            c0 = c0 + UP * y0; hh = rise * .45 + (1.3 if chimney[2] == 'pipe' else .9)
            E.face(c0 - U * r1 + n * r1, U, UP, [(0, 0), (2 * r1, 0), (2 * r1, hh), (0, hh)], .35, .2, 'u', Zc, 'board', 1.0)
            E.face(c0 + U * r1 + n * r1, -n, UP, [(0, 0), (2 * r1, 0), (2 * r1, hh), (0, hh)], .8, .2, 'u', Zc, 'board', 1.0)
            if smoke:
                p = proj(c0 + UP * hh); s = F / Z; r = np.random.default_rng(int(Z * 10)); u = np.linspace(0, 1, 60)
                cx = p[0] + smoke * s * (.9 * u ** 1.3 + .09 * np.sin(u * 11) * u + .015 * np.sin(u * 27)); cy = p[1] - 2 * abs(smoke) * s * u
                wd = s * (.12 + .42 * u ** .8) * (1 + .3 * np.sin(u * 29)); bb = E.box(np.concatenate([np.stack([cx - wd, cy], 1), np.stack([cx + wd, cy], 1)]))
                if bb is None: bb = (0, 0, 1, 1)                      # smoke that falls outside the picture
                q = np.concatenate([np.stack([cx - wd, cy], 1), np.stack([cx + wd, cy], 1)[::-1]])
                m = E.polymask([q], bb) & (E.n_fine[E.sl(bb)] > np.linspace(1.6, -2.2, (bb[3] - bb[1]) * S)[::-1][::-1][:, None] * -1 - 1.2)
                E.put(bb, m, np.zeros_like(m), Zc * .9)
                for o in (-.75, .1, .8): E.line(np.stack([cx + o * wd, cy], 1)[4:int(r.integers(38, 56))], .75, Zc * .9, wob=.2, taper=(.2, .6))
        poly = [(0, -.3), (w, -.3), (w, ff), (0, ff)] if ff else [(0, -.3), (w, -.3), (w, h), (w / 2, h + rise), (0, h)]
        E.face(FL + n * .02, U, UP, poly, tone[0], pitch, along, Zc, fst or style, holes=front, text=text, shadow_top=0 if not ff else .12)
        if cornice:
            for y, th, out in ((ff, .20, .22), (ff - .42, .07, .1)):
                o = FL + n * out - U * .15 + UP * (y - .03); E.face(o, U, UP, [(0, 0), (w + .3, 0), (w + .3, th), (0, th)], .02, .5, 'u', Zc, 'board', 1.1)
                o = FR + n * out + U * .15 + UP * (y - .03); E.face(o, -n, UP, [(0, 0), (out, 0), (out, th), (0, th)], .8, .5, 'u', Zc, 'board', 1.0)
        # boardwalk
        o = FL + n * 1.7; E.face(FL + UP * .12, U, n, [(0, 0), (w, 0), (w, 1.7), (0, 1.7)], .10, .28, 'v', Zc * .995, 'board', 1.0)
        E.face(o - UP * .25, U, UP, [(0, 0), (w, 0), (w, .37), (0, .37)], .7, .4, 'u', Zc * .99, 'board', 1.0)
        if awning:
            hh = awning; Vv = (-n * 1.75 + UP * .55); ln = np.linalg.norm(Vv); Vv = Vv / ln
            E.face(FL + n * .03 + UP * (hh - .75), U, UP, [(0, 0), (w, 0), (w, .7), (0, .7)], .62, .22, 'u', Zc, 'board', 0)      # its shade
            for k in np.linspace(0.02, .98, 4 if w > 5 else 3):
                q = FL + U * w * k + n * 1.65; E.line(proj([q, q + UP * (hh - .1)]), max(1.6, .13 * F / Z), Zc * .98, wob=.05, taper=(0, 0.01))
            E.face(FL + n * 1.78 + UP * (hh - .12), U, Vv, [(-.15, 0), (w + .15, 0), (w + .15, ln), (-.15, ln)], .10, .3, 'v', Zc, 'board', 1.2)
            E.face(FL + n * 1.80 + UP * (hh - .24), U, UP, [(-.15, 0), (w + .15, 0), (w + .15, .13), (-.15, .13)], .85, .3, 'u', Zc, 'board', 1.0)
    add(Zc, go)
    return dict(C=C, U=U, n=n, w=w, FL=FL)


def tent(X, Z, yaw, w, d, h, wall=.5):
    a = np.radians(yaw); n = np.array([-np.sin(a), 0, -np.cos(a)]); U = np.array([np.cos(a), 0, -np.sin(a)]); C = P(X, Z)
    FL, FR = C - U * w / 2, C + U * w / 2; eye = np.array([0, CAM, 0.]); rs = np.hypot(w / 2, h - wall); Zc = Z + d * .3

    def go():
        shadow([FR, FR + (1.6, 0, .3), FR - n * d + (1.6, 0, .3), FR - n * d], Zc * .97)
        for sd in (1, -1):
            Vv = (-sd * U * w / 2 + (h - wall) * UP) / rs; O = (FR if sd > 0 else FL) + UP * wall; N = -np.cross(-n, Vv) * sd
            if (eye - O) @ N > 0:
                E.face(O - UP * wall, -n, UP, [(0, 0), (d, 0), (d, wall), (0, wall)], .5 if sd > 0 else .1, .4, 'v', Zc, 'canvas', 1.0)
                E.face(O, -n, Vv, [(0, -.12), (d, -.12), (d, rs), (0, rs)], .36 if sd > 0 else .04, .45, 'v', Zc, 'canvas', 1.2)
        E.face(FL, U, UP, [(0, 0), (w, 0), (w, wall), (w / 2, h), (0, wall)], .16, .4, 'v', Zc, 'canvas', 1.2)
        E.face(FL + n * .02, U, UP, [(w * .36, 0), (w * .68, 0), (w * .5, h * .80)], .93, .5, 'v', Zc, 'canvas', 1.0)
        q = proj([FL + U * w / 2 + UP * (h - .1), FL + U * w / 2 + UP * (h + .45)]); E.line(q, 1.5, Zc, wob=.05, taper=(0, .1))
        for sd, c in ((-1, FL), (1, FR)): E.line(proj([c + UP * wall, c + U * sd * .9 + n * .1]), .8, Zc, wob=.05)
    add(Zc, go)


def cap(a, b, r0, r1): return ('c', a, b, r0, r1)
def head(E_, o, s, c, tilt, face, Z, hat='slouch', beard=False, hatdark=.62, skin=.10):
    """face: +1 looks right, -1 left"""
    c = np.array(c, float); a = np.radians(tilt); M = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
    Q = lambda pts: [tuple(c + M @ (np.array(p, float) * (face, 1))) for p in pts]
    E.form(o, s, [('p', Q([(-.075, .07), (-.085, 0), (-.06, -.09), (.0, -.125), (.055, -.125), (.078, -.095), (.080, -.055), (.106, -.030), (.086, .015), (.088, .07)]))], skin, .45, 30, 2.6, .95, Z, .5, .08)
    E.form(o, s, [('p', Q([(-.095, .06), (-.10, -.03), (-.075, -.085), (-.035, -.03), (-.03, .06)]))], .80, .2, 70, 2.4, .6, Z, .5, .05)
    if beard: E.form(o, s, [('p', Q([(-.045, -.03), (.02, -.055), (.092, -.055), (.10, -.11), (.07, -.165), (.02, -.16), (-.04, -.10)]))], .74, .4, 75, 2.3, .8, Z, .5, .06)
    e = o + np.array(Q([(.052, .018)])[0]) * (s, -s); E.line([e, e + (2.2 * face, .4)], 1.4, Z, wob=0)
    if hat == 'slouch':
        E.form(o, s, [('p', Q([(-.108, .05), (-.102, .17), (-.06, .225), (.0, .20), (.055, .22), (.098, .16), (.108, .05)]))], hatdark + .12, .55, 60, 2.6, 1.0, Z, .6, .09)
        E.form(o, s, [('p', Q([(-.245, .025), (-.16, .078), (0, .088), (.15, .072), (.255, .005), (.14, .018), (0, .018), (-.14, .022)]))], .95 if hatdark > .3 else .04, .0, 60, 2.6, 1.0, Z, .2, .05)
    elif hat == 'bowler':
        E.form(o, s, [('p', Q([(-.10, .05), (-.095, .13), (-.05, .175), (0, .185), (.05, .175), (.095, .13), (.10, .05)]))], .72, .3, 10, 2.6, 1.0, Z, .6, .09)
        E.form(o, s, [('p', Q([(-.145, .06), (0, .045), (.145, .06), (.13, .035), (0, .025), (-.13, .035)]))], .9, 0, 0, 3, 1.0, Z, .2)
    elif hat == 'cap':
        E.form(o, s, [('p', Q([(-.10, .04), (-.09, .12), (-.03, .15), (.06, .13), (.095, .07), (.17, .045), (.09, .035)]))], .66, .35, 25, 2.6, 1.0, Z, .5, .08)


def boots(o, s, feet, face, Z):
    for f in feet:
        x, y = f; k = face
        E.form(o, s, [('p', [(x - .060 * k, y + .30), (x + .062 * k, y + .30), (x + .055 * k, y + .10), (x + .17 * k, y + .055), (x + .185 * k, y), (x - .07 * k, y), (x - .075 * k, y + .08)])], .74, .34, 15, 2.8, 1.0, Z, .5, .08)


def gshadow(X, Z, w=1.1):
    g = P(X, Z); shadow([g + (-.25, 0, -.12), g + (w, .0, .05), g + (w * 1.1, 0, .32), g + (0, 0, .2)], Z * .99, .5)


def shoveller(X, Z):
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.5)
    E.form(o, s, [cap((-.04, .92), (.33, .50), .115, .085), cap((.33, .50), (.34, .20), .082, .066)], .60, .50, 8, 3, 1.1, Z)                     # far leg
    boots(o, s, [(.34, 0)], 1, Z)
    E.form(o, s, [cap((.20, 1.36), (.40, 1.10), .062, .052), cap((.40, 1.10), (.66, 1.02), .050, .038)], .34, .5, 60, 3, 1.0, Z)                    # far arm
    E.form(o, s, [cap((-.08, .93), (-.10, .52), .125, .09), cap((-.10, .52), (-.30, .20), .085, .066)], .52, .55, 12, 3, 1.1, Z)                      # near leg
    boots(o, s, [(-.31, 0)], 1, Z)
    E.form(o, s, [('p', [(-.20, .86), (-.23, 1.02), (-.13, 1.24), (.03, 1.42), (.17, 1.47), (.29, 1.42), (.31, 1.30), (.20, 1.12), (.11, .92), (.05, .84)])], .10, .62, 62, 3, 1.1, Z, 1.2, .15)
    E.line([o + np.array(p) * (s, -s) for p in [(-.10, .98), (.0, 1.22), (.19, 1.42)]], 2.4, Z, wob=.1, taper=(0, .01))                              # braces
    E.form(o, s, [cap((-.20, .90), (.09, .875), .033, .033)], .85, 0, 0, 3, .8, Z, .2)
    E.form(o, s, [cap((.25, 1.42), (.33, 1.50), .06, .055)], .4, .3, 40, 2.6, .8, Z)
    head(E, o, s, (.385, 1.575), -14, 1, Z, 'slouch', True, .0)
    a, bb = np.array([.02, .86]), np.array([1.10, 1.13])
    E.form(o, s, [cap(a, bb, .021, .019)], .05, .5, 80, 3, 1.0, Z, .1, .03)                                                                         # shovel
    d = (bb - a) / np.linalg.norm(bb - a); nn = np.array([-d[1], d[0]])
    E.form(o, s, [('p', [bb + nn * .09, bb + d * .26 + nn * .10, bb + d * .36, bb + d * .26 - nn * .10, bb - nn * .09])], .62, .3, 20, 2.8, 1.1, Z, .5)
    E.form(o, s, [('e', bb + d * .15 + nn * .07, .15, .07, 14)], .45, .5, 40, 2.6, .9, Z, .8)
    E.form(o, s, [cap((.17, 1.36), (.16, 1.08), .072, .058), cap((.16, 1.08), (.33, .945), .054, .040)], .10, .62, 5, 3, 1.1, Z)                       # near arm
    for h in ((.36, .945), (.68, 1.025)): E.form(o, s, [('e', h, .046, .040)], .08, .4, 30, 2.6, .9, Z, .3)


def panner(X, Z):
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.2)
    E.form(o, s, [cap((-.20, .46), (.30, .56), .13, .10), cap((.30, .56), (.22, .22), .088, .066)], .62, .45, 70, 3, 1.1, Z); boots(o, s, [(.20, 0)], 1, Z)
    E.form(o, s, [cap((-.22, .44), (.20, .30), .14, .10), cap((.18, .26), (-.16, .10), .09, .062)], .52, .55, 80, 3, 1.1, Z)                               # knee down
    E.form(o, s, [('p', [(-.25, .055), (-.16, .14), (-.08, .05), (-.05, 0), (-.30, 0), (-.40, .02), (-.41, .07)])], .75, .3, 15, 2.8, 1.0, Z, .4)
    E.form(o, s, [cap((.14, .94), (.36, .72), .060, .050), cap((.36, .72), (.60, .56), .048, .036)], .45, .4, 60, 3, 1.0, Z)
    E.form(o, s, [('p', [(-.36, .42), (-.38, .58), (-.30, .80), (-.14, .99), (.02, 1.06), (.16, 1.03), (.20, .92), (.10, .72), (-.02, .52), (-.06, .40)])], .50, .52, 58, 3, 1.1, Z, 1.2, .15)   # waistcoat
    E.form(o, s, [cap((.11, 1.02), (.18, 1.09), .055, .05)], .3, .3, 40, 2.6, .8, Z)
    head(E, o, s, (.225, 1.165), -16, 1, Z, 'slouch', False, .02)
    E.form(o, s, [cap((.05, .95), (.17, .66), .074, .058), cap((.17, .66), (.50, .50), .054, .038)], .08, .62, 8, 3, 1.1, Z)
    E.form(o, s, [('p', [(.44, .50), (.53, .39), (.78, .39), (.87, .50)])], .66, .3, 5, 2.6, 1.1, Z, .4); E.form(o, s, [('e', (.655, .50), .215, .045)], .22, .4, 0, 2.6, 1.0, Z, .2)
    E.form(o, s, [('e', (.50, .49), .045, .038)], .08, .4, 30, 2.6, .9, Z, .3)
    for k in range(5): E.line([o + np.array(p) * (s, -s) for p in [(.76 + .02 * k, .42), (.79 + .024 * k, .22), (.80 + .028 * k, .03)]], .8, Z, wob=.4)


def packer(X, Z):
    """a man leading a loaded mule up the street, seen from behind-left"""
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.8); m = o + (1.52 * s, 0)
    for x, k in ((-.52, .05), (.50, -.06)): E.form(m, s, [cap((x, .72), (x + k, .38), .075, .042), cap((x + k, .38), (x + k * .4, .05), .040, .042)], .74, .25, 8, 2.8, .9, Z, .5)
    E.form(m, s, [('e', (0, .92), .62, .235), cap((-.50, .98), (-.84, 1.34), .165, .10), cap((.48, .92), (.56, .80), .20, .15)], .46, .55, 74, 3, 1.1, Z, 1.2, .2)
    for x, k in ((-.40, -.07), (.60, .07)): E.form(m, s, [cap((x, .74), (x + k, .38), .085, .044), cap((x + k, .38), (x + k * .6, .05), .042, .046)], .54, .45, 8, 2.8, 1.0, Z, .5)
    E.form(m, s, [cap((-.84, 1.36), (-1.12, 1.16), .105, .062), ('p', [(-.80, 1.42), (-.74, 1.70), (-.70, 1.66), (-.72, 1.40)]), ('p', [(-.88, 1.44), (-.90, 1.72), (-.84, 1.68), (-.80, 1.42)])], .44, .5, 60, 2.8, 1.0, Z, .6, .1)
    E.line([m + np.array(p) * (s, -s) for p in [(.70, .98), (.78, .72), (.74, .42)]], 2.6, Z, taper=(.1, .5))
    E.form(m, s, [('p', [(-.36, .80), (-.40, 1.14), (-.26, 1.32), (.0, 1.36), (.26, 1.30), (.38, 1.12), (.34, .80), (0, .74)])], .10, .60, 82, 3.2, 1.1, Z, 1.2, .22)       # canvas pack
    for q in ([(-.33, 1.18), (0, 1.05), (.34, 1.17)], [(-.12, 1.34), (-.05, 1.0), (-.10, .77)], [(.18, 1.32), (.15, 1.0), (.20, .78)]): E.line([m + np.array(p) * (s, -s) for p in q], 1.4, Z, wob=.1)
    E.line([m + np.array(p) * (s, -s) for p in [(-.42, 1.40), (.62, 1.30)]], 1.7, Z, wob=.05, taper=(0, .01))
    E.line([m + np.array(p) * (s, -s) for p in [(-1.14, 1.15), (-1.28, 1.02), (-1.43, 1.12)]], 1.2, Z, wob=0, taper=(0, .01), k=8)
    f = o + (-.35 * s, 0)
    E.form(f, s, [cap((.02, .90), (.14, .50), .10, .075), cap((.14, .50), (.24, .20), .072, .058)], .74, .3, 10, 2.8, 1.0, Z); boots(f, s, [(.25, 0)], -1, Z)
    E.form(f, s, [cap((-.02, .90), (-.12, .50), .105, .08), cap((-.12, .50), (-.16, .20), .074, .058)], .60, .4, 10, 2.8, 1.0, Z); boots(f, s, [(-.17, 0)], -1, Z)
    E.form(f, s, [('p', [(-.17, .80), (-.19, 1.10), (-.18, 1.38), (-.06, 1.47), (.10, 1.46), (.19, 1.36), (.17, 1.08), (.20, .76), (0, .72)])], .42, .55, 78, 3, 1.1, Z, 1.2, .16)
    E.form(f, s, [cap((.13, 1.36), (.24, 1.12), .066, .055), cap((.24, 1.12), (.42, 1.12), .050, .038)], .36, .55, 10, 3, 1.0, Z)
    E.form(f, s, [cap((-.02, 1.46), (-.03, 1.52), .05, .05)], .3, .3, 40, 2.6, .7, Z); head(E, f, s, (-.04, 1.62), 4, -1, Z, 'slouch', True, .30)


def walker(X, Z, k, pick=False, coat=False, skin=.10):
    """a man on foot, k = +1 going right, -1 left"""
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.3); q = lambda *pts: [(x * k, y) for x, y in pts]; c = lambda a, b, r0, r1: cap((a[0] * k, a[1]), (b[0] * k, b[1]), r0, r1)
    E.form(o, s, [c((-.02, .90), (-.10, .52), .10, .078), c((-.10, .52), (-.30, .22), .074, .06)], .74, .35, 12, 3, 1.0, Z); boots(o, s, [(-.31 * k, .03)], k, Z)
    E.form(o, s, [c((.12, 1.36), (.24, 1.08), .062, .052), c((.24, 1.08), (.35, .86), .05, .040)], .5, .5, 10, 3, 1.0, Z)
    if pick:
        E.form(o, s, [('p', q((.32, .86), (.36, .78), (.62, .78), (.68, .86)))], .55, .4, 5, 3, 1.0, Z, .3); E.form(o, s, [('e', (.50 * k, .86), .18, .036)], .15, .3, 0, 3, .9, Z, .2)
    E.form(o, s, [c((.02, .90), (.14, .52), .11, .085), c((.14, .52), (.20, .20), .08, .062)], .62, .5, 10, 3, 1.1, Z); boots(o, s, [(.21 * k, 0)], k, Z)
    hem = .52 if coat else .82
    E.form(o, s, [('p', q((-.19, hem), (-.18, 1.05), (-.20, 1.30), (-.12, 1.44), (.02, 1.48), (.14, 1.42), (.19, 1.25), (.17, 1.0), (.20, hem)))], .70 if coat else .10, .5 if coat else .62, 74, 3, 1.1, Z, 1.2, .16)
    if not coat:
        E.line([o + np.array(p) * (s, -s) for p in q((-.10, .92), (-.09, 1.2), (.02, 1.46))], 2.2, Z, wob=.1, taper=(0, .01)); E.line([o + np.array(p) * (s, -s) for p in q((.12, .92), (.13, 1.2), (.08, 1.44))], 2.0, Z, wob=.1, taper=(0, .01))
        E.form(o, s, [c((-.18, .88), (.18, .88), .034, .034)], .9, 0, 0, 3, .8, Z, .2)
        E.form(o, s, [('p', q((-.06, .90), (.03, .90), (.02, .72), (-.05, .66)))], .85, .2, 20, 3, .9, Z, .3)                                       # holster
    E.form(o, s, [c((.02, 1.46), (.04, 1.54), .055, .05)], skin + .2, .3, 40, 2.6, .8, Z)
    if pick:
        a, bb = np.array([.34 * k, 1.12]), np.array([-.50 * k, 1.60]); E.form(o, s, [cap(a, bb, .020, .020)], .05, .5, 80, 3, 1.0, Z, .1, .03)
        E.form(o, s, [('p', q((-.62, 1.94), (-.50, 1.78), (-.45, 1.60), (-.47, 1.44), (-.56, 1.26), (-.53, 1.46), (-.54, 1.62), (-.57, 1.78)))], .72, .3, 20, 3, 1.0, Z, .3)
    head(E, o, s, (.045 * k, 1.63), -3 * k, k, Z, 'bowler' if coat else 'slouch', pick, .5, skin)
    if pick: E.form(o, s, [c((-.10, 1.35), (.02, 1.10), .072, .058), c((.02, 1.10), (.28, 1.16), .054, .04)], .10, .62, 8, 3, 1.1, Z); E.form(o, s, [('e', (.31 * k, 1.17), .045, .042)], skin, .4, 30, 3, .9, Z, .3)
    else: E.form(o, s, [c((-.10, 1.35), (-.16, 1.08), .072, .058), c((-.16, 1.08), (-.06, .86), .054, .04)], .66, .5, 8, 3, 1.1, Z)


def rocker(X, Z):
    """a man bent over a rocker box, facing the creek"""
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.2)
    E.form(o, s, [cap((.08, .92), (-.10, .52), .11, .085), cap((-.10, .52), (-.06, .20), .078, .062)], .70, .4, 60, 3, 1.0, Z); boots(o, s, [(-.06, .02)], -1, Z)
    E.form(o, s, [cap((.12, .92), (.12, .52), .12, .088), cap((.12, .52), (.26, .20), .08, .062)], .60, .5, 60, 3, 1.1, Z); boots(o, s, [(.27, 0)], -1, Z)
    E.form(o, s, [('p', [(-.92, 0), (-.98, .20), (-1.02, .46), (-.42, .60), (-.40, .20), (-.46, 0), (-.68, .05)])], .30, .5, 4, 3, 1.2, Z, .3, .2)
    E.form(o, s, [('p', [(-.80, .50), (-.80, .74), (-.42, .82), (-.42, .58)])], .62, .3, 12, 3, 1.1, Z, .2)
    E.form(o, s, [('p', [(.22, .86), (.25, 1.05), (.16, 1.28), (-.02, 1.42), (-.18, 1.42), (-.26, 1.30), (-.16, 1.08), (-.06, .86)])], .56, .5, 118, 3, 1.1, Z, 1.2, .15)
    E.form(o, s, [cap((-.20, 1.40), (-.25, 1.47), .055, .05)], .4, .3, 40, 3, .8, Z); head(E, o, s, (-.29, 1.55), 14, -1, Z, 'cap', True, .6, .12)
    E.form(o, s, [cap((-.13, 1.34), (-.22, 1.06), .07, .056), cap((-.22, 1.06), (-.52, .92), .052, .038)], .08, .6, 40, 3, 1.1, Z)
    E.line([o + np.array(q) * (s, -s) for q in [(-.54, 1.06), (-.60, .60)]], 2.4, Z, wob=.05, taper=(0, .01)); E.form(o, s, [('e', (-.545, .93), .045, .04)], .08, .4, 30, 3, .9, Z, .3)


def heap(X, Z):
    """the pay dirt he is shovelling, and a bucket beside it"""
    o, s = proj(P(X, Z)), F / Z; r = np.random.default_rng(5)
    E.form(o, s, [('p', [(-.62, 0), (-.40, .16), (-.16, .33), (.05, .37), (.28, .26), (.52, .12), (.80, 0), (.1, -.06)])], .22, .75, 38, 3, 1.0, Z, .8, .3)
    for x, y in zip(r.uniform(-.5, .66, 26), r.uniform(-.02, .30, 26)):
        if y < .34 - abs(x - .05) * .5: E.form(o, s, [('e', (x, y), r.uniform(.025, .055), r.uniform(.02, .035))], .15, .7, 40, 3, .8, Z, .3)


def bucket(X, Z):
    o, s = proj(P(X, Z)), F / Z
    E.form(o, s, [('p', [(-.13, 0), (-.17, .30), (.17, .30), (.13, 0)])], .40, .55, 88, 3, 1.1, Z, .3, .15); E.form(o, s, [('e', (0, .30), .17, .038)], .8, .1, 0, 3, 1.0, Z, .2)
    a = np.linspace(0, np.pi, 16); E.line(np.stack([o[0] + np.cos(a) * .165 * s, o[1] - (.30 + .17 * np.sin(a)) * s], 1), 1.0, Z, wob=0, k=16)


def lady(X, Z):
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.2)
    E.form(o, s, [('p', [(-.11, 1.0), (-.24, .60), (-.42, .05), (-.30, 0), (.26, 0), (.32, .05), (.18, .60), (.11, 1.0)])], .44, .6, 84, 3, 1.1, Z, 1, .25)
    E.form(o, s, [('p', [(-.11, .96), (-.15, 1.22), (-.12, 1.36), (0, 1.41), (.12, 1.36), (.14, 1.22), (.11, .96)])], .5, .5, 70, 3, 1.0, Z, 1, .13)
    E.form(o, s, [cap((-.10, 1.30), (-.17, 1.08), .05, .045), cap((-.17, 1.08), (.02, .98), .045, .035)], .4, .5, 10, 3, .9, Z)
    E.form(o, s, [('e', (0, 1.50), .075, .10)], .08, .3, 30, 3, .8, Z, .3); E.form(o, s, [('p', [(-.06, 1.42), (-.13, 1.50), (-.10, 1.62), (.02, 1.65), (.09, 1.58), (.0, 1.55), (-.03, 1.46)])], .3, .5, 40, 3, .9, Z, .4)


def lounger(X, Z, up):
    o, s = proj(P(X, Z, up)), F / Z
    E.form(o, s, [cap((.05, .90), (.07, .30), .095, .065)], .66, .35, 8, 2.8, 1.0, Z); boots(o, s, [(.07, 0)], 1, Z)
    E.form(o, s, [cap((-.04, .90), (-.10, .30), .10, .068)], .44, .5, 8, 2.8, 1.0, Z); boots(o, s, [(-.10, 0)], -1, Z)
    E.form(o, s, [('p', [(-.18, .62), (-.20, 1.10), (-.21, 1.38), (-.08, 1.47), (.09, 1.47), (.21, 1.37), (.19, 1.08), (.20, .62), (.05, .66), (0, .92), (-.04, .66)])], .48, .5, 80, 3, 1.1, Z, 1.0, .15)
    E.form(o, s, [('p', [(-.05, 1.45), (.05, 1.45), (.02, 1.12), (-.02, 1.12)])], .0, .1, 30, 3, .8, Z, .3)
    E.form(o, s, [cap((-.18, 1.34), (-.30, 1.10), .062, .052), cap((-.30, 1.10), (-.16, .96), .050, .038)], .40, .55, 10, 3, 1.0, Z)
    E.form(o, s, [cap((.18, 1.34), (.26, 1.08), .062, .052), cap((.26, 1.08), (.25, .84), .050, .038)], .62, .4, 10, 3, 1.0, Z)
    head(E, o, s, (0, 1.61), 0, -1, Z, 'bowler', False)


def seated(X, Z, up):
    o, s = proj(P(X, Z, up)), F / Z
    E.form(o, s, [('p', [(-.24, 0), (-.27, .24), (-.24, .48), (.24, .48), (.27, .24), (.24, 0)])], .36, .5, 88, 3, 1.1, Z, .3, .2)                          # on a keg
    for y in (.12, .37): E.line([o + np.array(p) * (s, -s) for p in [(-.26, y), (0, y - .02), (.26, y)]], 1.8, Z, wob=0, taper=(0, .01))
    E.form(o, s, [cap((-.02, .58), (-.38, .54), .10, .08), cap((-.38, .54), (-.40, .22), .072, .06)], .58, .45, 80, 2.8, 1.0, Z); boots(o, s, [(-.40, 0)], -1, Z)
    E.form(o, s, [('p', [(-.15, .50), (-.18, .85), (-.14, 1.06), (-.02, 1.13), (.12, 1.10), (.19, .98), (.18, .50)])], .12, .6, 70, 3, 1.1, Z, 1.0, .15)
    E.form(o, s, [cap((.06, 1.02), (-.04, .78), .062, .052), cap((-.04, .78), (-.26, .70), .05, .038)], .14, .6, 10, 3, 1.0, Z)
    head(E, o, s, (-.05, 1.25), 6, -1, Z, 'cap', True)


def L_(o, s, pts, w, Z, **k): E.line([o + np.array(p) * (s, -s) for p in pts], w, Z, **{**dict(wob=0, taper=(0, .001)), **k})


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


def boxcar(Z, L, w, tone, door, x0=-10.4):
    """a wooden boxcar on the track: end toward us, side toward the wharf edge"""
    def go():
        A = np.array([x0, .95, Z]); ln = L; hh = 2.35
        shadow([(x0 + 2.7, 0, Z), (x0 + 4.5, 0, Z + .4), (x0 + 4.5, 0, Z + ln), (x0 + 2.7, 0, Z + ln)], Z * .99, .6)
        for zz in (Z + .9, Z + 2.2, Z + ln - 2.2, Z + ln - .9):
            q = proj([x0 + 2.65, .42, zz]); s = F / zz; E.form(q, s, [('e', (0, 0), .15 if zz > Z else .2, .42)], .8, .1, 0, 2, 1.0, zz * .97, .2)
        E.face(np.array([x0 + 2.7, .72, Z]), np.array([0, 0, 1.]), UP, [(0, 0), (ln, 0), (ln, .25), (0, .25)], .9, .3, 'u', Z + ln / 2, 'board', 1.0)
        E.face(np.array([x0 + 2.7, .95, Z]), np.array([0, 0, 1.]), UP, [(0, 0), (ln, 0), (ln, hh), (0, hh)], tone, .22, 'v', Z + ln / 2, 'board', 1.3, holes=[(ln * .36, .05, ln * .62, hh - .25, door)])
        E.face(A, np.array([1., 0, 0]), UP, [(0, 0), (w, 0), (w, hh), (w / 2, hh + .38), (0, hh)], .22, .2, 'v', Z, 'board', 1.3)
        E.face(np.array([x0 + 2.8, .95 + hh, Z - .1]), np.array([0, 0, 1.]), np.array([-1.35, .38, 0]) / 1.40, [(0, 0), (ln, 0), (ln, 1.4), (0, 1.4)], .12, .4, 'v', Z + ln / 2, 'board', 1.2)
        E.line(proj([[x0 + 1.35, .62, Z], [x0 + 1.35, .62, Z - .6]]), 3, Z, wob=0)
    add(Z + 1, go)


def shed(x=-13.2, z0=21.5, L=19.5, h=4.7):
    Zc = z0 + 8.5
    ho = [(1.2, .1, 4.0, 3.0, 'door'), (6.2, .1, 9.0, 3.0, 'win0'), (11.2, .1, 14.0, 3.0, 'door'), (15.9, .1, 18.6, 3.0, 'door')]
    shadow([(x, 0, z0), (x + 1.9, 0, z0 + .5), (x + 1.9, 0, z0 + L), (x, 0, z0 + L)], Zc * .99, .62)
    E.face(np.array([x, 0, z0]), np.array([0, 0, 1.]), UP, [(0, 0), (L, 0), (L, h), (0, h)], .60, .24, 'v', Zc, 'board', 1.4, holes=ho)
    E.face(np.array([x + .5, h - .12, z0 - .4]), np.array([0, 0, 1.]), np.array([-5.5, 1.9, 0]) / 5.82, [(0, 0), (L + .8, 0), (L + .8, 5.8), (0, 5.8)], .10, .5, 'v', Zc, 'board', 1.5)
    E.face(np.array([x - 12, 0, z0]), np.array([1., 0, 0]), UP, [(0, 0), (12, 0), (12, h), (6, h + 2.05), (0, h)], .16, .26, 'v', Zc, 'board', 1.5)


def schooner(X=18.7, Z=70.):
    s = F / Z; o = proj([X, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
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


def steamer(X=-20., Z=230.):
    s = F / Z; o = proj([X, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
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


def far_sail(X=231., Z=330.):
    s = F / Z; o = proj([X, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
    f([('p', [(6, 3), (6.3, 17), (12, 19), (14, 3)])], tone=.06, contrast=.4, angle=80, out=.9, soft=.2, rnd=2); f([('p', [(15, 3), (15.3, 18), (21, 20), (25, 3)])], tone=.10, contrast=.4, angle=80, out=.9, soft=.2, rnd=2); f([('p', [(-5, 4), (5.4, 17), (4.5, 3.4)])], tone=.04, contrast=.4, angle=80, out=.9, soft=.2)
    f([('p', [(-3, 3.2), (24, 2.8), (23, 0), (0, 0)])], tone=.9, contrast=0, out=1.0, soft=.1)


def bollard(X, Z, h, r):
    def go(): o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(-r, -.05), (-r * .92, h), (r * .92, h), (r, -.05)])], .46, .6, 86, 3, 1.2, Z, .3, r * 1.4); E.form(o, s, [('e', (0, h), r * .92, r * .30)], .05, .1, 0, 3, 1.1, Z, .2)
    add(Z, go)


def barrel(X, Z, h=.9):
    def go():
        o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(-.27, 0), (-.34, h * .5), (-.27, h), (.27, h), (.34, h * .5), (.27, 0)])], .34, .6, 88, 3, 1.1, Z, .3, .3); E.form(o, s, [('e', (0, h), .27, .07)], .05, .1, 0, 3, 1., Z, .2)
        for y in (.18, .78): L_(o, s, [(-.31, h * y), (0, h * y - .04), (.31, h * y)], 1.8, Z)
    add(Z, go)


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


def crew(X0=0., Z=16.8):
    """two men and a bale on a hand truck"""
    o, s = proj(P(X0 - .42, Z)), F / Z; f = lambda sh_, *a, **q: E.form(o, s, sh_, *a, **{**dict(Z=Z * .995), **q})
    man(X0 + .88, Z + .15, -1, (0, .90), (.02, 1.42), (.06, 1.63), ((.16, .50), (.20, 0)), ((-.16, .50), (-.36, .02)), ((.08, 1.10), (.22, .78)), ((.12, 1.12), (.27, .82)), top=.12, legs=.62, hat='cap', hatdark=.7, skin=.46, tilt=0)
    shadow([P(X0 - 1.27, Z), P(X0 + .53, Z), P(X0 + .93, Z + .5), P(X0 - .67, Z + .5)], Z, .6)
    c, u = np.array([-.10, .74]), np.array([np.cos(.36), np.sin(.36)]); v = np.array([-u[1], u[0]]); q = lambda a, b_: c + u * a + v * b_
    f([('p', [q(-.70, -.36), q(.70, -.36), q(.70, .36), q(-.70, .36)])], .07, .45, 20, 3, 1.3, soft=.8, rnd=.3)
    for a in (-.48, -.16, .16, .48): L_(o, s, [q(a, -.36), q(a + .02, 0), q(a, .36)], 2.0, Z * .99)
    L_(o, s, [q(-.80, -.41), q(1.25, -.42)], 3.6, Z * .99); L_(o, s, [q(-.80, -.41), q(-.80, -.05)], 3.2, Z * .99); f([('e', q(-.55, -.50), .17, .17)], .55, .3, 40, 2.4, 1.6, soft=.1); f([('e', q(-.55, -.50), .05, .05)], 0, 0, out=1.2, soft=.1)
    man(X0 - 1.82, Z - .1, 1, (0, .88), (.36, 1.27), (.52, 1.43), ((-.06, .48), (-.40, .02)), ((.28, .52), (.22, 0)), ((.50, 1.0), (.80, .98)), ((.56, 1.08), (.86, 1.10)), top=.06, legs=.52, hat='slouch', hatdark=.05, skin=.46, tilt=-10, sw=1.3)


def buyer(X, Z):
    man(X, Z, -1, (0, .92), (0, 1.43), (.03, 1.63), ((.05, .5), (.10, 0)), ((-.05, .5), (-.12, .02)), ((-.10, 1.14), (.12, .98)), ((.22, 1.16), (.30, .92)), top=.60, legs=.34, hat='slouch', hatdark=.02, skin=.08, beard=True, coat=.30)
    o, s = proj(P(X, Z)), F / Z; L_(o, s, [(-.31, .93), (-.40, 0)], 1.8, Z)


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


edge = lambda Z: 0 * np.asarray(Z, float) + 8.6


def wharf_ground(track=True, hx0=870, hx1=1255, shore=((700, 868), (1300, 1536))):
    """plank wharf with a straight edge, open water, ruled sky"""
    b = (0, 0, W, H); X, Y = E.grid(b); dy = np.maximum(Y - HY, .02)
    Zd = F * CAM / dy; Xd = (X - CX) / F * Zd; Zs = F * (CAM - SEA) / dy; Xs = (X - CX) / F * Zs
    below = Y > HY; deck = below & (Zd < 112) & (Xd < edge(Zd)); sea = below & ~deck
    E.TD = np.where(deck, Zd, np.where(sea, np.minimum(Zs, 5e4), 1e9)).astype(np.float32)
    cl = E._noise((6, 150)) + .4 * E._noise((3, 60)); E.put(b, ~below, E.rule(b, Y + 1.0 * np.sin(X / 300), (.20 - .0004 * Y) * sstep(-.2, .9, cl + .62 - .002 * Y), 3.7, .2, .25), clear=False)
    lod = lambda z, z0: 2.0 ** np.clip(np.round(np.log2(np.maximum(z / z0, 1e-3)) * 2) , 0, 40)
    zz = np.where(deck, Zd, 20.); ink = E.rule(b, zz / (.30 * lod(zz, 17)), np.where(deck, .22 + .02 * E.n_big + .10 * sstep(3, 0, edge(zz) - Xd), 0), 1.0, .015, .2)      # planks across the wharf
    E.put(b, deck, ink)
    hull = (X > hx0) & (X < hx1) & (Y > 342) & (Y < 396)
    wt = .13 + .15 * E.n_long + .05 * E.n_mid + .34 * sstep(2.6, 0, Xs - edge(np.minimum(Zs, 112)) - .3) * (Zs < 110) + .24 * ndi.gaussian_filter((hull & (E.n_long > -.9)).astype(np.float32), 14) + .10 * sstep(330, 268, Y)
    E.put(b, sea, E.rule(b, Y + .5 * E.n_mid, np.clip(wt + .05, .11, .56), 3.6, .25, .35))
    zz = np.geomspace(11, 112, 80); E.line(proj(np.stack([edge(zz), 0 * zz, zz], 1)), 2.6, wob=.1, taper=(0, .8)); zz2 = zz + .5; E.line(proj(np.stack([edge(zz) - .34, 0 * zz, zz], 1)), 1.2, wob=.1, taper=(0, .8))
    for a, c in (shore or ()): E.line([(a, HY - 1.5), (c, HY - 1.5)], 2.6, wob=.25, taper=(.2, .3), k=60)           # low far shore
    for x in ((-9.75, -8.25) if track else ()):                                                    # the track
        zz = np.geomspace(14.2, 108, 60); q = proj(np.stack([x + 0 * zz, .08 + 0 * zz, zz], 1)); E.line(q, 2.4, wob=0, taper=(0, .8)); E.line(q + (3, 0), 1.0, wob=0, taper=(0, .8))


# ================================================================== new parts, written for the scene types

def terrain(left=None, right=None, creek_x=None, street_x=None, far='hills', near=11, extra=None):
    """land for any inland town. left / right: a slope as (toe distance, steepness); far: flat, hills, mountains, mesa; extra: more height as a function of X, Z; creek_x may be a function of Z"""
    global height, creek, street, XL, XR, D
    creek = creek_x if callable(creek_x) else (lambda Z: creek_x + .30 * np.sin(np.asarray(Z, float) / 5.5) * np.clip((np.asarray(Z, float) - 13) / 20, 0, 1)) if creek_x is not None else (lambda Z: 0 * np.asarray(Z, float) + 1e5)
    street = lambda Z: 0 * np.asarray(Z, float) + (street_x if street_x is not None else 1e5)
    XL = curve([11, 20, 32, 45, 80, 160, 300], -np.array([1, 1.06, 1.3, 1.47, 1.67, 1.96, 2.9]) * left[0]) if left else (lambda Z: 0 * np.asarray(Z, float) - 1e5)
    XR = curve([11, 40, 80, 160, 300], np.array([1, 1, 1.03, 1.1, 1.4]) * right[0]) if right else (lambda Z: 0 * np.asarray(Z, float) + 1e5)

    def height(X, Z):
        h = .05 * nz(X, Z, 2.5) + .10 * nz(X, Z, 30) * sstep(30, 80, Z)
        if left:
            hl = left[1] * Z + 2.4; h = h + hl * (1 - np.exp(-np.maximum(0, XL(Z) - X) * .80 / hl)) * (1 + .20 * nz(X * .4, Z, 38) + .07 * nz(X, Z, 11) * sstep(170, 60, Z))
        if right:
            hr = right[1] * Z + 1.2; h = h + hr * (1 - np.exp(-np.maximum(0, X - XR(Z)) * .66 / hr)) * (1 + .22 * nz(X * .4 + 400, Z, 44) + .06 * nz(X, Z + 90, 12) * sstep(170, 60, Z))
        if creek_x is not None: h = h - .75 * np.exp(-((X - creek(Z)) / 1.45) ** 4)
        if far == 'hills': h = np.maximum(h, sstep(170, 420, Z) * (.074 * Z + 3.0 * nz(X, Z, 150)))
        if far == 'mountains': h = np.maximum(h, sstep(330, 640, Z) * (.105 * Z + 21 * np.abs(nz(X, Z * .3, 260)) + 5 * nz(X, Z, 70)))
        if far == 'mesa': h = np.maximum(h, sstep(420, 470, Z) * 34 * sstep(-.1, .15, nz(X, 0 * Z + 50, 420)) + sstep(250, 420, Z) * 6)
        if extra: h = h + extra(X, Z)
        return h
    globals()['height'] = height
    D = E.land(height, near=near); b = (0, 0, W, H); X, Y = E.grid(b); sky = D > 1e8
    cl = E._noise((7, 130)) + .45 * E._noise((3, 50)); E.put(b, sky, E.rule(b, Y + 1.2 * np.sin(X / 260), ((.25 - .0010 * Y) if far == 'hills' else (.36 - .0011 * Y)) * sstep(-.5, .7, cl + (.30 if far == 'hills' else .55) - .0026 * Y), 3.7, .25, .25), clear=False)
    landstrokes(5.3, 19, .10, 0, 1.15); landstrokes(5.6, 17, .40, 5, 1.1); landstrokes(5.6, 14, .60, 34, 1.05)
    lg = np.log(np.minimum(D, 5e3)); jump = np.zeros_like(sky); jump[1:] |= (lg[:-1] - lg[1:]) > .05 + np.minimum(D[1:], 5e3) / 5000; E.A[ndi.binary_dilation(jump, iterations=1) & (E.n_mid > -1.3)] = 0
    GX = (((np.arange(W * S) + .5) / S - CX) / F)[None] * np.minimum(D, 1e4)
    if creek_x is not None:
        zc = np.minimum(D, 790); c = GX - creek(zc); wet = (np.abs(c) < 1.45) & (D < 170); wv = np.zeros_like(D); wt = np.zeros_like(D); zw, cw = zc[wet], c[wet]
        wv[wet] = (cw + .035 * np.sin(zw * 1.3 + cw * 1.2) + .012 * nz(cw * 2, zw, 1.6)) * F / (15.5 * 1.3 ** np.round(np.log(zw / 15.5) / np.log(1.3)))
        wt[wet] = .17 + .20 * nz(cw * 6, zw, 6) + .15 * nz(cw * 4, zw, 1.5) + .55 * sstep(.55, 1.45, -cw) + .10 * sstep(.8, 1.4, cw); E.put(b, wet, E.rule(b, wv, np.clip(wt, 0, .82), 3.3, .1, .15))
        E.A[wet & ~ndi.binary_erosion(wet, iterations=4, border_value=1) & (E.n_mid > -.7)] = 0
    if street_x is not None:
        for off in (-1.5, -.7, .6, 1.4):
            z = np.geomspace(13, 120, 90); x = street(z) + off + .10 * nz(z * 0 + off * 50, z, 9); q = proj(np.stack([x, height(x[None], z[None])[0], z], 1)); i = 0
            while i < 84:
                k = int(R.integers(4, 11))
                if R.random() < .72 and i + k < 90: E.line(q[i:i + k], np.clip(20 / z[i], .5, 1.1), z[i] * .97, wob=.4, taper=(.3, .4))
                i += k + int(R.integers(0, 3))
    b = (0, 440, W, H); X, Y = E.grid(b); Zg = F * CAM / (Y - HY); Xg = (X - CX) / F * Zg; n = E.n_long[E.sl(b)]                         # ground shade in the front corners
    wt = (.30 * sstep(478, 560, Y) + .10 * n) * np.maximum(sstep(560, 180, X), sstep(960, 1180, X)) + .20 * sstep(470, 505, Y) * sstep(.2, 1.2, n)
    E.put(b, np.abs(Xg - creek(Zg)) > 1.75, E.rule(b, Y + 1.2 * np.sin(X / 90), np.clip(wt, 0, .5), 4.2, .4, .3), clear=False)


def timber(sides=(-1, 1), n=50, dead=0., z0=62, z1=300, tall=1., keep=None, tree=None):
    """standing trees on the slopes, or on flat ground beyond `keep` metres from the street"""
    seen = []; m = 0
    for _ in range(6000):
        if m >= n * len(sides): break
        Z = float(np.exp(R.uniform(np.log(z0), np.log(z1)))); sd = sides[int(R.integers(len(sides)))]; X = sd * R.uniform(.02, .98) * .72 * Z; d = (XL(Z) - X) if sd < 0 else (X - XR(Z))
        if (keep is None and d < .10 * Z) or (keep is not None and abs(X) < keep + .05 * Z): continue
        hh = R.uniform(5, 12) * (1 if Z > 95 else .66) * tall; q = proj(P(X, Z)); px = hh * F / Z
        if (q[1] - px < 4 and tall <= 1) or any(abs(q[0] - a) < .15 * (px + c) and abs(q[1] - bb) < .5 * (px + c) for a, bb, c in seen): continue
        seen.append((q[0], q[1], px)); m += 1; s_ = int(R.integers(1e9)); snag(X, Z, hh * .8, s_) if R.random() < dead else (tree or pine)(X, Z, hh, s_, R.uniform(0, .22))


def far_timber(n=90):
    for i in range(n):
        Z = R.uniform(260, 420); X = R.uniform(-.75, .5) * Z
        if nz(X, Z, 60) > -.1: pine(X, Z, R.uniform(6, 11), 5000 + i, .1)


def trunk(X, Z, r, h=30):
    """a big standing conifer trunk whose crown is out of the picture"""
    def go():
        o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, r * 3); E.form(o, s, [('p', [(-r * 1.5, 0), (-r * 1.05, r * 1.6), (-r * .9, h), (r * .9, h), (r * 1.05, r * 1.6), (r * 1.5, 0)])], .44, .55, 87, 3.4, 1.3, Z, .6, r * 1.3)
        q = np.random.default_rng(int(abs(X * 91 + Z * 7)))
        for _ in range(26): u, y = q.uniform(-.8, .85) * r, q.uniform(.4, min(h, 14)); L_(o, s, [(u, y), (u * 1.03, y + q.uniform(.4, 1.6))], 1.2, Z, white=q.random() < .5)
    add(Z, go)


# ------------------------------------------------------------------ buildings by kind, set out in rows square to the street
_w = lambda *xs, y=.95, t=2.4, w=1.1: [(x, y, x + w, t) for x in xs]
_d = lambda x, w=1.1, t=2.4: (x, .15, x + w, t, 'door')
KINDS = {
    'saloon': (8.4, dict(d=9, h=3.3, rise=1.7, front=_w(1.0, 6.2) + [_d(3.6, 1.2)], side=[(1.6, 1.0, 2.6, 2.3)], ff=5.5, cornice=True, awning=3.05, roof='shingle', chimney=(.22, .9, 'pipe'), smoke=1.4, tone=(.12, .40))),
    'store': (6.4, dict(d=8, h=3.2, rise=1.5, front=[_d(2.6)] + _w(.8, 4.4), ff=5.0, tone=(.28, .44))),
    'cabin': (5.6, dict(d=7, h=2.6, rise=1.8, front=[(.8, .9, 1.6, 1.8), _d(2.7, 1.0, 2.1)], side=[(2.6, 1.0, 3.4, 1.8)], style='log', pitch=.30, chimney=(.75, -.4, 'stack'), smoke=-1.2, tone=(.14, .42))),
    'hotel': (8.6, dict(d=9, h=6.2, rise=1.5, front=_w(.9, 6.4, w=1.2) + [_d(3.7, 1.2)] + _w(1.0, 3.8, 6.5, y=3.9, t=5.3, w=1.0), side=_w(2, 5.5, y=3.9, t=5.2, w=.9), ff=8.0, cornice=True, awning=3.1, roof='shingle', tone=(.18, .44))),
    'gable': (6.0, dict(d=8, h=3.2, rise=2.2, front=[_d(2.5, 1.0, 2.2)] + _w(.8, 4.3, t=2.1, w=.9), tone=(.08, .46), chimney=(.5, .4, 'stack'), smoke=1.4)),
    'livery': (10., dict(d=12, h=4.4, rise=3.0, front=[_d(3.4, 3.2, 3.3), (4.4, 4.7, 5.6, 5.8)], side=_w(2, 7), tone=(.34, .5))),
    'brick2': (7.6, dict(d=11, h=7.6, rise=.6, front=[_d(.8, 1.5, 3.2), _d(3.0, 1.5, 3.2), _d(5.2, 1.5, 3.2)] + _w(1, 3.2, 5.4, y=4.7, t=6.8, w=1.0), side=_w(2, 5, 8, y=4.7, t=6.6), ff=8.9, style='shingle', pitch=.3, cornice=True, tone=(.40, .46))),
    'brick3': (9.0, dict(d=11, h=11., rise=.6, front=[_d(.9, 1.5, 3.2), _d(3.7, 1.5, 3.2), _d(6.5, 1.5, 3.2)] + sum([_w(1.1, 3.9, 6.7, y=a, t=a + 1.8, w=1.0) for a in (4.5, 8.0)], []), side=sum([_w(2, 5, 8, y=a, t=a + 1.8) for a in (4.5, 8.0)], []), ff=12.2, style='shingle', pitch=.3, cornice=True, awning=3.6, tone=(.30, .5))),
    'frame3': (8.0, dict(d=10, h=9.0, rise=1.4, front=[_d(3.3, 1.4)] + _w(1, 5.8) + sum([_w(1, 3.5, 6, y=a, t=a + 1.5, w=1.0) for a in (3.9, 6.7)], []), side=sum([_w(2, 6, y=a, t=a + 1.5) for a in (3.9, 6.7)], []), ff=10.4, cornice=True, tone=(.10, .44))),
    'barracks': (16., dict(d=7, h=3.4, rise=2.0, front=sum([[_d(1 + 3.8 * i, 1.1, 2.3)] + _w(2.8 + 3.8 * i, t=2.2) for i in range(4)], []), side=_w(2.6, t=2.2), awning=2.9, roof='shingle', chimney=(.5, 0, 'stack'), tone=(.10, .40))),
    'officers': (9., dict(d=8, h=5.8, rise=2.4, front=[_d(4, 1.1)] + _w(1.2, 6.6) + _w(1.2, 4, 6.6, y=3.6, t=5.0), side=_w(2, 5) + _w(2, 5, y=3.6, t=5.0), awning=2.9, roof='shingle', chimney=(.5, .5, 'stack'), smoke=1.4, tone=(.06, .36))),
}


def row(kinds, side=1, x=6.3, z=19.4, gap=(1.4, 2.4)):
    """buildings one after another going away; side +1 right of the street, -1 left; x: distance of the fronts from the camera line. 'gap' leaves an opening"""
    r = np.random.default_rng(len(kinds) * 7 + int(x * 10))
    for i, k in enumerate(kinds):
        if k == 'gap': z += 6; continue
        if k == 'tent': tent(side * (x + .3), z + 2.5, 90 * side, 5, 6.5, 3.6, 1.2); z += 6.5; continue
        if k.startswith('adobe'): L = {'adobe': 8, 'adobe_long': 14, 'adobe2': 9}[k]; adobe(side, x + r.uniform(0, .6), z, L, h={'adobe': 3.7, 'adobe_long': 4.2, 'adobe2': 6.6}[k], portal=k == 'adobe_long', two=k == 'adobe2', tone=(.10, .22, .05)[i % 3]); z += L + r.uniform(.2, 1.6); continue
        w, q = KINDS[k]; q = dict(q)
        if side < 0: q['tone'] = (min(.5, q['tone'][0] + .24), .24)
        if i > 4: q.pop('smoke', None)
        house(side * (x + r.uniform(0, .5)), z + w / 2, 90 * side, w, rise=q.pop('rise'), h=q.pop('h'), d=q.pop('d'), **q); z += w + r.uniform(*gap)


def plaster(O, U, V, uv, tone, Z, holes=()):
    """a smooth mud wall: outline and openings, then even hatching"""
    E.face(O, U, V, uv, 0., .5, 'u', Z, 'canvas', 1.3, holes=holes)
    p = proj(np.asarray(O, float) + np.asarray(uv, float)[:, :1] * np.asarray(U, float) + np.asarray(uv, float)[:, 1:] * np.asarray(V, float)); b = E.box(p)
    if b is None or tone < .1: return
    X, Y = E.grid(b); m = E.polymask([p], b); E.put(b, m, E.rule(b, Y + .45 * X, np.full(m.shape, tone, np.float32), 4.2, .3, .15), Z, clear=False)


def adobe(side, x, z, L, d=8, h=3.8, portal=False, two=False, tone=.1):
    """a flat-roofed adobe block; its street face runs along the street"""
    x0, x1 = side * x, side * (x + d); Zc = z + L * .35
    def go():
        shadow([(x0, 0, z), (x0 + .5 * h, 0, z + .3), (x0 + .5 * h, 0, z + L), (x0, 0, z + L)], Zc * .97, .5)
        O = np.array([x0, -.2, z]); lit = side > 0; ho = [(L * .16, .2, L * .16 + 1.1, 2.4, 'door'), (L * .45, 1.0, L * .45 + .8, 2.1), (L * .74, .2, L * .74 + 1.2, 2.5, 'door')] + ([(L * u, 4.3, L * u + .9, 5.7) for u in (.2, .5, .78)] if two else [])
        r = np.random.default_rng(int(z * 10)); top = [(L - L * u, h + .2 + r.normal(0, .05)) for u in np.linspace(0, 1, 9)]
        plaster(O, np.array([0, 0, 1.]), UP, [(0, 0), (L, 0)] + top, tone + (0 if lit else .20), Zc, ho)
        w = abs(x1 - x0); xl = min(x0, x1); plaster(np.array([xl, -.2, z]), np.array([1., 0, 0]), UP, [(0, 0), (w, 0)] + [(w - w * u, h + .2 + r.normal(0, .05)) for u in np.linspace(0, 1, 6)], .30, Zc, [(w * .5, 1.0, w * .5 + .8, 2.1)])
        for u in np.arange(.7, L, 1.1): L_(proj([x0, h - .35, z + u]), F / (z + u), [(0, 0), (-side * .45, -.02)], max(1.6, .12 * F / (z + u)), Zc * .98)                                         # roof beam ends
        if portal:
            for u in np.linspace(.2, L - .2, 6): q = np.array([x0 - side * 1.9, 0, z + u]); E.line(proj([q, q + UP * 2.8]), max(1.8, .20 * F / (z + u)), Zc * .97, wob=.05, taper=(0, .01))
            E.face(np.array([x0 - side * 2.0, 2.75, z]), np.array([0, 0, 1.]), UP, [(0, 0), (L, 0), (L, .3), (0, .3)], .5, .3, 'u', Zc * .97, 'board', 1.1)
            E.face(np.array([x0 - side * 2.0, 3.05, z]), np.array([0, 0, 1.]), np.array([side * 1., .12, 0]), [(0, 0), (L, 0), (L, 2.0), (0, 2.0)], .08, .5, 'v', Zc * .97, 'board', 1.1)
    add(Zc, go)


def church(X, Z, w=11, h=8, towers=True):
    """an adobe mission church that closes the plaza, front toward us"""
    def go():
        U = np.array([1., 0, 0]); O = np.array([X - w / 2, -.2, Z]); shadow([(X + w / 2, 0, Z), (X + w / 2 + 4, 0, Z + 1), (X + w / 2 + 4, 0, Z + 9), (X + w / 2, 0, Z + 9)], Z * .98, .5)
        E.face(O, U, UP, [(0, 0), (w, 0), (w, h), (w * .62, h), (w * .5, h + 1.8), (w * .38, h), (0, h)], .08, .6, 'u', Z, 'canvas', 1.4, holes=[(w / 2 - 1, .2, w / 2 + 1, 3.4, 'door'), (w / 2 - .6, 5.0, w / 2 + .6, 6.6)])
        for s_ in ((0, w - 3.0) if towers else ()):
            E.face(O + U * s_ - np.array([0, 0, .4]), U, UP, [(0, 0), (3, 0), (3, h + 3.2), (1.5, h + 4.2), (0, h + 3.2)], .16 if s_ else .05, .6, 'u', Z * .99, 'canvas', 1.4, holes=[(1.0, h + .8, 2.0, h + 2.6, 'door')])
        c = proj([X, h + 1.6 - .2, Z]); L_(c, F / Z, [(0, 0), (0, 1.8)], 2.4, Z * .98); L_(c, F / Z, [(-.5, 1.2), (.5, 1.2)], 2.2, Z * .98)
    add(Z, go)


def stockade(x0, x1, Z, h=3.6, gate=True):
    def go():
        L = x1 - x0; n = int(L / .45); top = sum([[(L - i * .45, h), (L - i * .45 - .22, h + .35)] for i in range(n)], []); E.face(np.array([x0, 0, Z]), np.array([1., 0, 0]), UP, [(0, 0), (L, 0)] + top + [(0, h)], .34, .45, 'v', Z, 'board', 1.2, holes=[(L / 2 - 1.8, .1, L / 2 + 1.8, 3.2, 'door')] if gate else [])
    add(Z, go)


def blockhouse(X, Z):
    add(Z + 1, lambda: block(X, Z, 0, 5.0, 5.0, 3.2, 0, (.24, .5), pitch=.32, style='log', out=1.3)); add(Z + .5, lambda: block(X, Z - .5, 0, 6.2, 6.2, 2.6, 3.2, (.18, .46), pitch=.32, style='log', out=1.4))


def flagpole(X, Z, h=17):
    def go():
        o, s = proj(P(X, Z)), F / Z; L_(o, s, [(0, 0), (0, h)], max(2.4, .16 * s), Z); w, t = 5.2, 2.8; u = np.linspace(0, 1, 12); wave = .25 * np.sin(u * 7)
        E.form(o, s, [('p', list(zip(.1 + w * u, h - .3 + wave)) + list(zip((.1 + w * u)[::-1], (h - .3 - t + wave)[::-1])))], .02, .1, 0, 3, 1.2, Z, .2)
        for k in range(1, 7, 1): L_(o, s, np.stack([.1 + w * u, h - .3 - t * k / 6.6 + wave], 1), 1.5, Z, k=20)
        E.form(o, s, [('p', [(.1, h - .3), (2.1, h - .15), (2.1, h - 1.8), (.1, h - 1.85)])], .85, .1, 0, 2.4, .8, Z, .2)
    add(Z, go)


# ------------------------------------------------------------------ rail
def disc(x, y, z, r, tone=.5, hub=True, spokes=0, axis='x', Z=None):
    """a wheel standing in space, its axle along x (or z)"""
    Z = Z or z; a = np.linspace(0, 2 * np.pi, 36); f = lambda k: proj(np.stack([x + (0 * a if axis == 'x' else k * r * np.cos(a)), y + k * r * np.sin(a), z + (k * r * np.cos(a) if axis == 'x' else 0 * a)], 1)); o = np.zeros(2); q = f(1.) * (1, -1)
    E.form(o, 1., [('p', q)], tone, .3, 40, 2.6, 1.8, Z, .2, 4)
    if spokes:
        E.form(o, 1., [('p', f(.80) * (1, -1))], .0, .1, 40, 3, 1.2, Z, .2, 4)
        for i in range(spokes): t = np.pi * 2 * i / spokes; e = f(.8)[int(35 * i / spokes)]; E.line([proj([x, y, z]), e], 1.8, Z, wob=0, taper=(0, .01))
    if hub: E.form(o, 1., [('p', f(.18) * (1, -1))], .8, .1, 0, 3, 1.0, Z, .2, 3)


def rails(xc, z1=112, z0=12.5):
    for x in (xc - .75, xc + .75):
        zz = np.geomspace(z0, z1, 60); q = proj(np.stack([x + 0 * zz, .12 + 0 * zz, zz], 1)); E.line(q, 2.4, wob=0, taper=(0, .8)); E.line(q + (3, 0), 1.0, wob=0, taper=(0, .8))
    for z in np.geomspace(z0, 70, 46): E.line(proj([[xc - 1.25, .03, z], [xc - .8, .03, z]]), max(1., 3.4 * 14 / z), wob=.1, taper=(0, .01), k=4); E.line(proj([[xc - .68, .03, z], [xc + .68, .03, z]]), max(1., 3.4 * 14 / z), wob=.1, taper=(0, .01), k=4); E.line(proj([[xc + .82, .03, z], [xc + 1.25, .03, z]]), max(1., 3.4 * 14 / z), wob=.1, taper=(0, .01), k=4)


def locomotive(xc, Z, smoke=2.4):
    """an 1870s American-type engine coming toward us, seen from its left-hand (our right) side"""
    def go():
        o0 = np.zeros(2); z_ = np.array([0, 0, 1.]); Zp = Z * 1.0; face = lambda x, y0, y1, a, b_, tone, holes=(): E.face(np.array([x, y0, Z + a]), z_, UP, [(0, 0), (b_ - a, 0), (b_ - a, y1 - y0), (0, y1 - y0)], tone, .3, 'u', Zp, 'board', 1.3, holes=holes)
        front = lambda x0, x1, y0, y1, a, tone, holes=(): E.face(np.array([x0, y0, Z + a]), np.array([1., 0, 0]), UP, [(0, 0), (x1 - x0, 0), (x1 - x0, y1 - y0), (0, y1 - y0)], tone, .3, 'v', Zp, 'board', 1.3, holes=holes)
        shadow([(xc + 1.3, 0, Z), (xc + 3.2, 0, Z + .3), (xc + 3.2, 0, Z + 13), (xc + 1.3, 0, Z + 13)], Zp, .55)
        face(xc + 1.25, 1.0, 2.5, 8.2, 12.6, .55); front(xc - 1.25, xc + 1.25, 1.0, 2.5, 8.2, .6)                                                                   # tender
        face(xc + 1.3, 1.3, 3.7, 5.6, 7.7, .34, [(.35, 1.1, 1.0, 2.0), (1.15, 1.1, 1.8, 2.0)]); front(xc - 1.3, xc + 1.3, 1.3, 3.7, 5.6, .42, [(.2, 1.3, .75, 2.1), (1.85, 1.3, 2.4, 2.1)])      # cab
        E.face(np.array([xc - 1.5, 3.7, Z + 5.3]), np.array([1., 0, 0]), UP, [(0, 0), (3.0, 0), (2.4, .35), (.6, .35)], .7, .3, 'u', Zp, 'board', 1.2)
        for z in (3.5, 5.3): disc(xc + .80, .80, Z + z, .78, .55, True, 10, Z=Zp)
        for z in (1.0, 1.9): disc(xc + .80, .42, Z + z, .40, .5, True, Z=Zp)
        a = np.linspace(0, 2 * np.pi, 30); r = .66; c1, c2 = proj([xc, 2.1, Z + .9]), proj([xc, 2.1, Z + 5.6]); s1, s2 = r * F / (Z + .9), r * F / (Z + 5.6)
        E.form(o0, 1., [('c', (c1[0], -c1[1]), (c2[0], -c2[1]), s1, s2)], .62, .5, 0, 2.4, 1.3, Zp, .2, s1); disc(xc, 2.1, Z + .9, r, .40, False, axis='z', Z=Zp); disc(xc, 2.1, Z + .88, r * .5, .55, False, axis='z', Z=Zp)      # boiler, smokebox door
        o, s = proj([xc, 0, Z + 1.4]), F / (Z + 1.4); E.form(o, s, [('p', [(-.20, 2.7), (-.22, 3.3), (-.55, 4.0), (-.36, 4.5), (.36, 4.5), (.55, 4.0), (.22, 3.3), (.20, 2.7)])], .7, .35, 88, 2.4, 1.3, Zp, .3, .4)               # diamond stack
        for z, h in ((3.0, 3.25), (4.3, 3.35)): q, t = proj([xc, 0, Z + z]), F / (Z + z); E.form(q, t, [('p', [(-.26, 2.6), (-.26, h - .15), (0, h), (.26, h - .15), (.26, 2.6)])], .3, .5, 88, 2.4, 1.1, Zp, .4, .2)
        q, t = proj([xc, 0, Z + .8]), F / (Z + .8); E.form(q, t, [('p', [(-.28, 2.82), (.28, 2.82), (.28, 3.4), (-.28, 3.4)])], .5, .3, 0, 2.4, 1.2, Zp, .2); E.form(q, t, [('e', (0, 3.1), .18, .18)], .0, .1, 0, 3, 1.2, Zp, .2)       # headlamp
        front(xc - 1.2, xc + 1.2, .95, 1.25, .4, .45); q, t = proj([xc, 0, Z]), F / Z; E.form(q, t, [('p', [(-.75, .95), (.75, .95), (1.25, .12), (-1.25, .12)])], .25, .2, 88, 3, 1.4, Zp, .2)
        for u in np.linspace(-1, 1, 9): L_(q, t, [(u * .72, .93), (u * 1.2, .14)], 1.8, Zp)
        if smoke:
            u = np.linspace(0, 1, 40); cx, cy = 7.5 * smoke / 2.4 * u ** 1.2, 4.6 + 4.2 * u ** .7 + .25 * np.sin(u * 14); wd = .3 + 1.2 * u
            for k in np.linspace(-1, 1, 7): L_(o, s, np.stack([cx + .2 * np.sin(u * 21 + k * 3), cy + k * wd], 1)[: int(R.integers(24, 40))], 1.1, Zp, wob=.3, taper=(.1, .7))
    add(Z, go)


def depot(x=5.4, z=24, L=17):
    """a board railroad depot with a wide platform along the track"""
    E_ = lambda: None
    def deck(): E.face(np.array([x - 3.4, .55, z - 4]), np.array([0, 0, 1.]), np.array([1., 0, 0]), [(0, 0), (L + 14, 0), (L + 14, 12), (0, 12)], .10, .34, 'v', z - 4, 'board', 1.1); E.face(np.array([x - 3.4, 0, z - 4]), np.array([0, 0, 1.]), UP, [(0, 0), (L + 14, 0), (L + 14, .55), (0, .55)], .62, .28, 'u', z - 4, 'board', 1.2); E.face(np.array([x - 3.4, 0, z - 4]), np.array([1., 0, 0]), UP, [(0, 0), (12, 0), (12, .55), (0, .55)], .4, .28, 'u', z - 4, 'board', 1.2)
    add(z + L + 14, deck)
    house(x, z + L / 2, 90, L, 7, 4.0, 2.6, [(1.2, 1, 2.3, 2.6), (3.6, .15, 5.0, 2.7, 'door'), (6.4, 1, 7.5, 2.6), (8.8, 1, 9.9, 2.6), (11.3, .15, 13.6, 3.0, 'door'), (14.8, 1, 15.9, 2.6)], [(2, 1, 3, 2.6), (4.4, 1, 5.4, 2.6)], [], awning=3.3, roof='shingle', chimney=(.5, 1.2, 'stack'), tone=(.14, .42), along='v')


def water_tank(X, Z):
    def go():
        o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 5)
        for x in (-1.9, -.65, .65, 1.9): L_(o, s, [(x, 0), (x * .9, 4.6)], max(2.5, .26 * s), Z)
        L_(o, s, [(-1.9, .4), (1.7, 4.3)], 2., Z); L_(o, s, [(1.9, .4), (-1.7, 4.3)], 2., Z)
        E.form(o, s, [('p', [(-2.3, 4.6), (-2.15, 8.0), (2.15, 8.0), (2.3, 4.6)])], .30, .6, 88, 2.8, 1.3, Z, .2, 1.6); E.form(o, s, [('p', [(-2.5, 8.0), (0, 9.7), (2.5, 8.0)])], .30, .5, 60, 2.8, 1.3, Z, .2, 1.5)
        for y in (5.1, 6.0, 6.9, 7.7): L_(o, s, [(-2.25, y), (0, y - .12), (2.25, y)], 1.8, Z)
        L_(o, s, [(1.9, 5.4), (3.6, 4.4)], 4, Z)
    add(Z, go)


# ------------------------------------------------------------------ boats
def sternwheeler(X=12., Z=75.):
    """an upper-river sternwheel packet, side on, bow to the left"""
    s = F / Z; o = proj([X, SEA, Z]); f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k})
    for x in (7.0, 8.6): f([('c', (x, 5), (x, 15.5), .38, .36)], tone=.78, contrast=.25, angle=88, out=1.0, soft=.1, rnd=.4); f([('p', [(x - .6, 15.2), (x + .6, 15.2), (x + .45, 16.2), (x - .45, 16.2)])], tone=.7, contrast=.2, angle=0, out=1.0, soft=.1)
    r = np.random.default_rng(3); u = np.linspace(0, 1, 40); cx, cy = 7.8 + 13 * u ** 1.2, 16.4 + 3.4 * u ** .7 + .3 * np.sin(u * 14); wd = .5 + 1.4 * u
    for k in np.linspace(-1, 1, 6): L_(o, s, np.stack([cx + .3 * np.sin(u * 21 + k * 3), cy + k * wd], 1)[: int(r.integers(24, 40))], 1.0, Z, wob=.3, taper=(.1, .7))
    f([('p', [(11, 8.4), (15, 8.4), (15, 11.0), (11, 11.0)])], tone=.06, contrast=.1, angle=0, out=1.2, soft=.1); f([('p', [(11.5, 9.3), (14.5, 9.3), (14.5, 10.5), (11.5, 10.5)])], tone=.85, contrast=.1, angle=88, out=1.0, soft=.1); f([('p', [(10.6, 11.0), (15.4, 11.0), (13, 11.6)])], tone=.4, contrast=.2, out=1.0, soft=.1)       # pilot house
    for y, a, c in ((5.2, 6, 30), (2.0, 3, 32)):
        f([('p', [(a, y), (c, y), (c, y + 2.9), (a, y + 2.9)])], tone=.04, contrast=.1, angle=0, out=1.1, soft=.1)
        for x in np.arange(a + 1.2, c - 1, 2.1): f([('p', [(x, y + .3), (x + .9, y + .3), (x + .9, y + 2.1), (x, y + 2.1)])], tone=.8, contrast=.1, angle=88, out=.8, soft=.1)
        L_(o, s, [(a - 1.6, y + 3.0), (c + 1.0, y + 3.0)], 2.6, Z)
        for x in np.arange(a - 1.4, c + .9, 2.1): L_(o, s, [(x, y), (x, y + 3.0)], 1.1, Z)
        L_(o, s, [(a - 1.4, y + 1.0), (c + .8, y + 1.0)], .9, Z)
    f([('p', [(-3.5, 2.2), (34, 1.9), (39.5, 1.7), (39.5, .9), (34, .3), (33, 0), (0, 0), (-2.6, .8)])], tone=.70, contrast=.25, angle=2, out=1.3, soft=.3)
    c = np.array([36.6, 2.6]); f([('e', c, 2.9, 2.9)], tone=.12, contrast=.2, angle=0, out=1.6, soft=.1)
    for t in np.linspace(0, np.pi, 7)[:-1]: L_(o, s, [c + 2.8 * np.array([np.cos(t), np.sin(t)]), c - 2.8 * np.array([np.cos(t), np.sin(t)])], 1.8, Z)
    f([('e', c, 1.9, 1.9)], tone=.0, contrast=.1, angle=0, out=.8, soft=.1) if False else None


def bluffs(h=16, trees=True, x0=640, x1=1536):
    """the far bank of a river or sound"""
    xs = np.linspace(x0, x1, 120); k = ndi.gaussian_filter1d(np.random.default_rng(5).normal(0, 1, 120), 6); k = k / k.std(); y = HY - h * (1 + .35 * k) * np.minimum(1, np.minimum((xs - x0) / 160 + .15, 1)); q = np.concatenate([np.stack([xs, y], 1), [(x1, HY + 1), (x0, HY + 1)]])
    E.form(np.zeros(2), 1., [('p', q * (1, -1))], .20, .3, 78, 3.6, 1.0, 600, .3, 20)
    if trees:
        for x, yy in zip(xs[::2], y[::2]): L_(np.array([x, yy + 3]), 1., [(0, 0), (.4, 7 + 3 * np.sin(x))], 3.2, 590, taper=(.0, .9))


# ------------------------------------------------------------------ loads and props
def lumber(X, Z, n=3):
    for i in range(n): add(Z + .02 - i * .05, lambda i=i: block(X + .06 * (i % 2), Z, 0, 2.6, 4.2, .42, .44 * i, (.10 + .06 * (i % 2), .44), pitch=.09, style='board', out=1.2))


def crates(X, Z):
    for dx, dz, y, w in ((0, 0, 0, .95), (1.15, .3, 0, .8), (.35, .1, .78, .75)): add(Z + dz + .02 - y * .05, lambda dx=dx, dz=dz, y=y, w=w: block(X + dx, Z + dz, 6 - 9 * dx, w, w, .78, y, (.12, .46), pitch=.16, style='board', out=1.2))


def logpile(X, Z, L=5.5, r=.34):
    for i, (dx, y) in enumerate([(0, 0), (2.1 * r, 0), (4.2 * r, 0), (1.05 * r, 1.75 * r), (3.15 * r, 1.75 * r), (2.1 * r, 3.5 * r)]): log(P(X + dx, Z + y * .1, r + y), P(X + dx, Z + L, r + y), r * (.9 + .06 * (i % 3)))


def wagon(X, Z, cover=True):
    """a freight wagon, side on, two draft horses at the left"""
    o, s = proj(P(X, Z)), F / Z; f = lambda sh, *a, **k: E.form(o, s, sh, *a, **{**dict(Z=Z), **k}); shadow([P(X - 4.6, Z), P(X + 3.2, Z), P(X + 3.8, Z + .7), P(X - 4, Z + .7)], Z * .995, .5)
    for hx, dk in ((-3.55, .62), (-3.15, .44)): beast(o + np.array([hx, 0]) * s, s, Z, dk)
    L_(o, s, [(-2.4, 1.0), (.2, .8)], 2.4, Z)
    if cover: f([('p', [(-.35, 1.4), (-.55, 2.5), (-.1, 2.95), (1.3, 3.0), (2.7, 2.95), (3.15, 2.5), (2.95, 1.4)])], .04, .35, 88, 3, 1.3, soft=.6, rnd=.8); [L_(o, s, [(x, 1.45), (x + .02, 2.96)], .9, Z) for x in (.55, 1.3, 2.05)]
    f([('p', [(-.4, .95), (3.0, .95), (3.1, 1.55), (-.5, 1.55)])], .42, .4, 0, 2.8, 1.3, soft=.2)
    for cx, r in ((.25, .55), (2.45, .68)):
        c = np.array([cx, r]); a = np.linspace(0, 2 * np.pi, 40)
        for q in (r, r * .85): L_(o, s, np.stack([cx + q * np.cos(a), r + q * np.sin(a)], 1), 2.2 if q == r else 1.1, Z, k=40)
        for t in np.linspace(0, np.pi, 6)[:-1]: L_(o, s, [c + .85 * r * np.array([np.cos(t), np.sin(t)]), c - .85 * r * np.array([np.cos(t), np.sin(t)])], 1.5, Z)


def beast(o, s, Z, dark=.5, kind='horse', k=1):
    """a horse (or a steer) side on, head to the left when k = 1"""
    q = lambda *p: tuple(np.array(p) * (k, 1)); f = lambda sh, *a, **q_: E.form(o, s, sh, *a, **{**dict(Z=Z), **q_}); c = lambda a, b, r0, r1: cap(q(*a), q(*b), r0, r1)
    for x, d in ((-.52, .05), (.56, -.07)): f([c((x, .85), (x + d, .45), .085, .05), c((x + d, .45), (x + d * .4, .05), .046, .05)], min(.9, dark + .22), .25, 66)
    body = [('e', q(.02, 1.12), .74, .29), c((-.54, 1.18), (-.92, 1.58), .20, .12), c((.52, 1.15), (.64, .98), .25, .18)] if kind == 'horse' else [('e', q(.02, 1.02), .80, .33), c((-.60, 1.10), (-.92, 1.14), .22, .14), c((.55, 1.05), (.70, .90), .28, .20)]
    f(body, dark, .5, 74, soft=1.2, rnd=.24)
    for x, d in ((-.42, -.07), (.66, .08)): f([c((x, .90), (x + d, .45), .10, .052), c((x + d, .45), (x + d * .6, .05), .048, .054)], dark, .4, 66)
    if kind == 'horse':
        f([c((-.92, 1.60), (-1.24, 1.40), .12, .07), ('p', [q(-.88, 1.68), q(-.86, 1.86), q(-.80, 1.80), q(-.80, 1.66)])], dark, .5, 60, soft=.6); L_(o, s, [q(-.62, 1.50), q(-.80, 1.72)], 3.4, Z); L_(o, s, [q(.76, 1.24), q(.88, .95), q(.84, .55)], 4.0, Z, taper=(.1, .5))
    else:
        f([c((-.96, 1.16), (-1.24, .94), .13, .08)], dark, .5, 60, soft=.6); L_(o, s, [q(-1.02, 1.26), q(-1.22, 1.42), q(-1.16, 1.62)], 3.0, Z, taper=(0, .6)); L_(o, s, [q(-.94, 1.27), q(-.80, 1.44), q(-.84, 1.62)], 3.0, Z, taper=(0, .6)); L_(o, s, [q(.84, 1.16), q(.92, .8), q(.90, .45)], 2.4, Z, taper=(.1, .5))


def cattle(X, Z, n=5):
    for i in range(n): x, z = X + R.uniform(-1, 1) * (1 + n * .7), Z + R.uniform(-4, 7); add(z, lambda x=x, z=z, i=i: beast(proj(P(x, z)), F / z, z, (.12, .5, .3, .62, .2)[i % 5], 'steer', 1 if i % 3 else -1))


# ------------------------------------------------------------------ people for the front: each pose is one clear action
def _hold(X, Z, k, pts, w=3.0, **q): o, s = proj(P(X, Z)), F / Z; L_(o, s, [(x * k, y) for x, y in pts], w, Z, **q)


def stand(X, Z, k=1, **q):
    man(X, Z, k, (0, .92), (0, 1.43), (.03, 1.63), ((.06, .5), (.11, 0)), ((-.06, .5), (-.13, .02)), ((-.08, 1.14), (.10, .94)), ((.14, 1.14), (.20, .92)), **{**dict(top=.12, legs=.55, hat='slouch', hatdark=.5, skin=.12), **q})


def soldier(X, Z, k=1):
    """a Union regular: forage cap, dark blouse, light trousers, rifle at the shoulder"""
    man(X, Z, k, (0, .92), (0, 1.45), (.03, 1.65), ((.05, .5), (.09, 0)), ((-.05, .5), (-.11, .02)), ((.02, 1.12), (.20, 1.02)), ((.12, 1.14), (.20, 1.0)), top=.72, legs=.26, hat='cap', hatdark=.8, skin=.10, coat=.14, braces=False)
    _hold(X, Z, k, [(.17, .98), (.10, 2.12)], 3.6, wob=0); _hold(X, Z, k, [(.18, .92), (.145, 1.25)], 6.0, wob=0); _hold(X, Z, k, [(-.15, 1.38), (.12, .96)], 2.2, white=True)


def carrier(X, Z, k=1, load='sack'):
    man(X, Z, k, (0, .90), (.05, 1.41), (.13, 1.59), ((.16, .52), (.24, 0)), ((-.14, .52), (-.32, .04)), ((.14, 1.52), (-.02, 1.72)), ((.22, 1.14), (.30, .94)), top=.10, legs=.58, hat='cap', hatdark=.6, skin=.2, tilt=-6)
    o, s = proj(P(X, Z)), F / Z
    if load == 'sack': E.form(o, s, [('p', [(-.52 * k, 1.52), (-.50 * k, 1.80), (-.10 * k, 1.90), (.12 * k, 1.80), (.06 * k, 1.60), (-.20 * k, 1.48)])], .08, .5, 20, 3, 1.2, Z, 1.2, .2)
    else: E.form(o, s, [('p', [(-1.5 * k, 1.60), (1.3 * k, 1.78), (1.3 * k, 1.90), (-1.5 * k, 1.72)])], .20, .4, 4, 2.6, 1.2, Z, .1)
    E.form(o, s, [('e', (-.02 * k, 1.72), .046, .042)], .2, .4, 30, 3, .9, Z, .3)


def axeman(X, Z, k=1, tool='axe'):
    """a man at the top of his swing; the log or spike lies in front of him"""
    man(X, Z, k, (0, .90), (.06, 1.42), (.14, 1.60), ((.22, .52), (.34, 0)), ((-.14, .52), (-.34, .02)), ((-.02, 1.58), (-.10, 1.80)), ((.08, 1.62), (-.04, 1.86)), top=.08, legs=.58, hat='slouch', hatdark=.4, skin=.12, beard=True, tilt=-8)
    _hold(X, Z, k, [(-.02, 1.72), (-.62, 2.12)], 3.2, wob=0); o, s = proj(P(X, Z)), F / Z
    E.form(o, s, [('p', [(-.58 * k, 2.02), (-.52 * k, 2.20), (-.70 * k, 2.32), (-.84 * k, 2.18)] if tool == 'axe' else [(-.56 * k, 1.98), (-.50 * k, 2.10), (-.72 * k, 2.26), (-.78 * k, 2.14)])], .7, .3, 20, 2.6, 1.2, Z, .3)


def sawyers(X, Z):
    """two men with a crosscut saw on a big log"""
    lg = [('p', [(-1.5, .15), (1.5, .17), (1.56, .35), (1.56, .75), (1.5, .93), (-1.5, .95)])]
    def far(): man(X + 1.12, Z + .55, -1, (0, .84), (.30, 1.20), (.42, 1.38), ((.10, .48), (.02, 0)), ((-.16, .46), (-.36, .02)), ((.52, 1.02), (.72, .98)), ((.50, 1.04), (.70, 1.0)), top=.55, legs=.6, hat='cap', hatdark=.6, skin=.12, beard=True, tilt=-8)
    def lay(): o, s = proj(P(X, Z + .3)), F / (Z + .3); shadow([P(X - 1.5, Z), P(X + 1.6, Z), P(X + 1.9, Z + .7), P(X - 1.2, Z + .7)], Z, .55); E.form(o, s, lg, .40, .6, 0, 2.8, 1.3, Z, .3, .4); E.form(o, s, [('e', (-1.5, .55), .16, .40)], .02, .15, 40, 3, 1.2, Z, .2)
    def near(): man(X - 1.02, Z - .3, 1, (0, .84), (.30, 1.20), (.42, 1.38), ((.12, .48), (.04, 0)), ((-.16, .46), (-.38, .02)), ((.52, 1.02), (.74, 1.0)), ((.50, 1.04), (.72, 1.02)), top=.08, legs=.5, hat='slouch', hatdark=.05, skin=.12, tilt=-10); o, s = proj(P(X, Z - .3)), F / (Z - .3); E.form(o, s, [('p', [(-.34, 1.00), (.40, 1.0), (.36, .86), (0, .78), (-.30, .86)])], .12, .1, 0, 3, 1.4, Z - .3, .1)
    add(Z + .55, far); add(Z + .3, lay); add(Z - .3, near)


def rider(X, Z, k=-1):
    """a rider sitting a standing horse; k = -1 faces left"""
    o, s = proj(P(X, Z)), F / Z; gshadow(X, Z, 1.8); beast(o, s, Z, .40, 'horse', -k); f = lambda sh, *a, **q: E.form(o, s, sh, *a, **{**dict(Z=Z), **q}); u = lambda *p: tuple(np.array(p) * (k, 1))
    f([('p', [u(-.36, 1.38), u(-.20, 1.52), u(.22, 1.50), u(.34, 1.36), u(.10, 1.05), u(-.20, 1.05)])], .66, .4, 60, soft=.6); f([cap(u(.02, 1.46), u(.26, 1.08), .11, .085), cap(u(.26, 1.08), u(.16, .76), .08, .06)], .5, .5, 66); boots(o, s, [u(.14, .56)], k, Z)
    f([('p', [u(-.17, 1.42), u(-.19, 1.70), u(-.14, 1.95), u(0, 2.04), u(.14, 1.94), u(.16, 1.66), u(.14, 1.42)])], .10, .62, 74, soft=1.2, rnd=.16); f([cap(u(.0, 1.94), u(.14, 1.66), .066, .054), cap(u(.14, 1.66), u(.36, 1.62), .05, .038)], .12, .6, 40); head(E, o, s, u(.04, 2.20), 0, k, Z, 'slouch', True, .5, .12); L_(o, s, [u(.36, 1.62), u(1.10, 1.46)], 1.4, Z)


def roper(X, Z, k=1):
    stand(X, Z, k, top=.10, legs=.50, beard=False, hatdark=.05); o, s = proj(P(X, Z)), F / Z; a = np.linspace(0, 2 * np.pi, 30)
    for i in range(4): L_(o, s, np.stack([(.18 + .03 * i) * k + .15 * np.cos(a), .72 - .02 * i + .22 * np.sin(a)], 1), 1.6, Z, k=30)


def woman(X, Z, k=1):
    lady(X, Z); o, s = proj(P(X, Z)), F / Z; E.form(o, s, [('p', [(.05 * k, .98), (.42 * k, .98), (.37 * k, .76), (.10 * k, .76)])], .4, .4, 20, 2.4, 1.2, Z, .4); L_(o, s, [(.06 * k, .98), (.23 * k, 1.18), (.41 * k, .98)], 1.6, Z)


# name: (people as boxes in metres (x0, x1, top) round X, how to draw it)
POSES = {
    'shovel': ([(-.42, 1.45, 1.80)], lambda X, Z, k: add(Z, lambda: shoveller(X, Z))), 'pan': ([(-.45, .92, 1.42)], lambda X, Z, k: add(Z - 1.4, lambda: panner(X, Z))), 'rocker': ([(-1.0, .5, 1.78)], lambda X, Z, k: add(Z, lambda: rocker(X, Z))),
    'walk_pick': ([(-.72, .72, 2.0)], lambda X, Z, k: add(Z, lambda: walker(X, Z, k, pick=True, skin=.12))), 'walk': ([(-.42, .42, 1.88)], lambda X, Z, k: add(Z, lambda: walker(X, Z, k))), 'gentleman': ([(-.45, .45, 1.88)], lambda X, Z, k: add(Z, lambda: walker(X, Z, k, coat=True))),
    'merchant': ([(-.45, .35, 1.88)], lambda X, Z, k: add(Z, lambda: buyer(X, Z))), 'stand': ([(-.35, .35, 1.88)], lambda X, Z, k: add(Z, lambda: stand(X, Z, k))), 'soldier': ([(-.35, .35, 2.14)], lambda X, Z, k: add(Z, lambda: soldier(X, Z, k))),
    'sack': ([(-.62, .5, 1.95)], lambda X, Z, k: add(Z, lambda: carrier(X, Z, k, 'sack'))), 'plank': ([(-1.5, 1.4, 1.95)], lambda X, Z, k: add(Z, lambda: carrier(X, Z, k, 'plank'))), 'axe': ([(-.9, .55, 2.34)], lambda X, Z, k: add(Z, lambda: axeman(X, Z, k))), 'maul': ([(-.9, .55, 2.30)], lambda X, Z, k: add(Z, lambda: axeman(X, Z, k, 'maul'))),
    'roper': ([(-.4, .5, 1.88)], lambda X, Z, k: add(Z, lambda: roper(X, Z, k))), 'woman': ([(-.45, .5, 1.68)], lambda X, Z, k: add(Z, lambda: woman(X, Z, k))), 'rider': ([(-1.3, 1.0, 2.46)], lambda X, Z, k: add(Z, lambda: rider(X, Z, k))), 'seated': ([(-.6, .35, 1.50)], lambda X, Z, k: add(Z, lambda: seated(X, Z, 0.))),
    'sawyers': ([(-1.45, -.28, 1.66), (.36, 1.55, 1.66)], lambda X, Z, k: sawyers(X, Z)), 'hand_truck': ([(-2.35, -.90, 1.68), (.40, 1.30, 1.86)], lambda X, Z, k: add(Z, lambda: crew(X, Z))),
}
FAR = {'walk': lambda X, Z: walker(X, Z, 1), 'gentleman': lambda X, Z: walker(X, Z, -1, coat=True), 'stand': lambda X, Z: stand(X, Z, -1), 'woman': lambda X, Z: lady(X, Z), 'soldier': lambda X, Z: soldier(X, Z, -1), 'pack_mule': lambda X, Z: packer(X, Z), 'cart': lambda X, Z: dray(X, Z), 'rider': lambda X, Z: rider(X, Z, 1), 'wagon': lambda X, Z: wagon(X, Z), 'open_wagon': lambda X, Z: wagon(X, Z, False)}


def paint():
    for z, f in sorted(things, key=lambda t: -t[0]): f()
