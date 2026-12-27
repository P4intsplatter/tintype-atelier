"""Deadwood, Dakota Territory, 1876: Whitewood Creek in its gulch, Main Street, placer miners, cut-over hills."""
import sys, time
import numpy as np
from scipy import ndimage as ndi
from engrave import *

OUT = sys.argv[1]; T0 = time.time()
E = Plate(seed=7); R = np.random.default_rng(11)
FONT = 'C:/Windows/Fonts/'

# ------------------------------------------------------------------ the ground, in metres
_t = ndi.gaussian_filter(np.random.default_rng(3).standard_normal((512, 512)), 4, mode='wrap'); _t /= _t.std()


def nz(X, Z, wl):
    X, Z = np.broadcast_arrays(np.asarray(X, float), np.asarray(Z, float)); sh = X.shape
    v = ndi.map_coordinates(_t, [np.atleast_1d(Z / wl * 14) % 511, np.atleast_1d(X / wl * 14) % 511], order=1)
    return v.reshape(sh) if sh else float(v[0])


def curve(zs, xs):
    zs, xs = np.array(zs, float), np.array(xs, float); zz = np.geomspace(12, 800, 600)
    s = ndi.gaussian_filter1d(np.interp(np.log(zz), np.log(zs), xs), 14, mode='nearest')
    return lambda Z: np.interp(Z, zz, s)


creek = curve([12, 15, 20, 27, 36, 48, 65, 90, 140, 300], [2.6, 1.7, .2, -1.6, -4.2, -7.0, -11, -16, -22, -30])
street = curve([12, 15, 22, 32, 45, 65, 90, 140, 300], [8.8, 8.1, 6.6, 4.7, 3.2, 1.2, -.6, -3.5, -10])
XL = curve([12, 15, 22, 36, 50, 70, 100, 160, 300], [-8.6, -10, -11.5, -14, -17, -22, -29, -40, -60])
XR = curve([12, 16, 26, 36, 50, 70, 100, 160, 300], [16, 16.5, 17.5, 17.5, 16.5, 16, 16, 16, 20])


def height(X, Z):
    hl, hr = .098 * Z + 1.8, .078 * Z + 1.2
    dl, dr = np.maximum(0, XL(Z) - X), np.maximum(0, X - XR(Z))
    gl = 1 + .20 * nz(X * .4, Z, 38) + .07 * nz(X, Z, 11) * sstep(170, 60, Z); gr = 1 + .22 * nz(X * .4 + 400, Z, 44) + .06 * nz(X, Z + 90, 12) * sstep(170, 60, Z)
    h = hl * (1 - np.exp(-dl * .80 / hl)) * gl + hr * (1 - np.exp(-dr * .66 / hr)) * gr
    h = h + .55 * sstep(1.2, 3.5, creek(Z) - X) * sstep(40, 18, Z)                     # the miners' bar, a little raised
    h = h - .75 * np.exp(-((X - creek(Z)) / (1.45 + .15 * nz(Z * 0, Z, 6))) ** 4)      # creek bed
    h = h + .05 * nz(X, Z, 2.5)
    return np.maximum(h, sstep(170, 420, Z) * (.074 * Z + 3.0 * nz(X, Z, 150)))                   # the gulch bends away: closing hills


def gy(X, Z): return float(height(np.array([[X]], float), np.array([[Z]], float))[0, 0])
def P(X, Z, up=0.): return np.array([X, gy(X, Z) + up, Z])


D = E.land(height); print('land %.1fs' % (time.time() - T0))
xs = (np.arange(W * S) + .5) / S
GX = ((xs - CX) / F)[None] * np.minimum(D, 1e4)

# ------------------------------------------------------------------ sky: ruled lines with clouds left white
b = (0, 0, W, H); X, Y = E.grid(b)
sky = D > 1e8
cl = E._noise((7, 130)) + .45 * E._noise((3, 50))
tone = (.25 - .0010 * Y) * sstep(-.5, .7, cl + .25 - .0030 * Y)
E.put(b, sky, E.rule(b, Y + 1.2 * np.sin(X / 260), tone, 3.7, .25, .25), clear=False)

# ------------------------------------------------------------------ shading of the land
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


n = landstrokes(5.3, 19, .10, 0, 1.15) + landstrokes(5.6, 17, .40, 5, 1.1) + landstrokes(5.6, 14, .60, 34, 1.05)
print(n, 'land strokes %.1fs' % (time.time() - T0))

# ridge lines: wherever the depth jumps
lg = np.log(np.minimum(D, 5e3)); jump = np.zeros_like(sky)
dv = lg[:-1] - lg[1:]; jump[1:] |= dv > .05
jump = ndi.binary_dilation(jump, iterations=1) & (E.n_mid > -1.3)
E.A[jump] = 0

# ------------------------------------------------------------------ water
wet = (np.abs(GX - creek(np.minimum(D, 790))) < 1.45) & (D < 170)
zc = np.minimum(D, 790); c = GX - creek(zc)
wv = np.zeros_like(D); wt = np.zeros_like(D); zw = zc[wet]; cw = c[wet]
wv[wet] = (cw + .035 * np.sin(zw * 1.3 + cw * 1.2) + .012 * nz(cw * 2, zw, 1.6)) * F / (15.5 * 1.3 ** np.round(np.log(zw / 15.5) / np.log(1.3)))
wt[wet] = .17 + .20 * nz(cw * 6, zw, 6) + .15 * nz(cw * 4, zw, 1.5) + .55 * sstep(.55, 1.45, -cw) + .10 * sstep(.8, 1.4, cw)
E.put(b, wet, E.rule(b, wv, np.clip(wt, 0, .82), 3.3, .1, .15))
rim = wet & ~ndi.binary_erosion(wet, iterations=4, border_value=1)
E.A[rim & (E.n_mid > -.7)] = 0

# ruts in the street
for off in (-1.5, -.7, .6, 1.4, 1.9):
    z = np.geomspace(15.6, 120, 90); x = street(z) + off + .16 * nz(z * 0 + off * 50, z, 9)
    q = proj(np.stack([x, height(x[None], z[None])[0], z], 1)); i = 0
    while i < 84:
        k = int(R.integers(4, 11))
        if R.random() < .72 and i + k < 90: E.line(q[i:i + k], np.clip(20 / z[i], .5, 1.1), z[i] * .97, wob=.4, taper=(.3, .4))
        i += k + int(R.integers(0, 3))

for i in range(34):
    z = R.uniform(14.9, 18.5); x = R.uniform(-9, -2.2); q = proj(P(x, z)); L = R.uniform(8, 30)
    E.line([q, q + (L * .5, R.uniform(-1.5, 1)), q + (L, R.uniform(-1, 1.5))], R.uniform(.6, 1.1), z * .97, wob=.3, taper=(.3, .5))
things = []                                                           # (distance, draw)
def add(z, f): things.append((z, f))

# ------------------------------------------------------------------ trees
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


for side in (-1, 1):                                                   # timber left on the high ground
    m = 0; seen = []
    for _ in range(6000):
        if m >= (90 if side < 0 else 60): break
        Z = float(np.exp(R.uniform(np.log(62), np.log(300)))); u = R.uniform(.02, .98)
        X = side * u * .66 * Z; d = (XL(Z) - X) if side < 0 else (X - XR(Z)); hm = .098 * Z if side < 0 else .078 * Z
        if d < hm * 1.35: continue
        if nz(X, Z, 34) < (-.35 if side < 0 else .15): continue
        hh = R.uniform(5.0, 12.0) * (1 if Z > 95 else .66); q = proj(P(X, Z)); px = hh * F / Z
        if q[1] - px < 6 or any(abs(q[0] - a) < .15 * (px + c) and abs(q[1] - bb) < .5 * (px + c) for a, bb, c in seen): continue
        seen.append((q[0], q[1], px)); pine(X, Z, hh, int(R.integers(1e9)), R.uniform(0, .22)); m += 1
for X, Z, h in [(-23, 58, 5.2), (-31, 78, 7.5), (30, 66, 6.0), (38, 92, 8), (24.5, 55, 3.6), (-27.5, 90, 6), (27, 84, 5.5)]: snag(X, Z, h, int(abs(X * Z)))
for X, Z, h in [(-20.5, 46, 4.4), (-17.5, 37, 3.0), (22.8, 47, 3.8)]: pine(X, Z, h, int(abs(X * Z)), .12)
for i in range(130):                                                   # far timber on the closing hills
    Z = R.uniform(260, 420); X = R.uniform(-.3, .32) * Z
    if nz(X, Z, 60) > -.1: pine(X, Z, R.uniform(6, 11), 5000 + i, .1)


# ------------------------------------------------------------------ stumps, logs, stones
def stump(X, Z, r0, h, seed, slope=0.):
    def go():
        r = np.random.default_rng(seed); s = F / Z; p = proj(P(X, Z)); n = 13; sh = []
        for a, L in zip(np.linspace(.15, np.pi - .15, 5) + r.normal(0, .1, 5), r.uniform(1.5, 2.3, 5)):
            sh.append(('c', (np.cos(a) * r0 * .75, r0 * .30), (np.cos(a) * r0 * L, -r0 * .40 * np.sin(a) - .02), r0 * .30, r0 * .07))
        sh.append(('p', [(-r0 * 1.12, 0), (-r0 * .92, h * .5), (-r0 * .9, h), (r0 * .9, h * 1.0), (r0 * .95, h * .5), (r0 * 1.15, 0), (0, -r0 * .3)]))
        E.form(p, s, sh, .46, .62, 86, 3.6, 1.2, Z, .8, r0 * 1.5)
        ry = r0 * .9 * (CAM - gy(X, Z) - h) / Z * 1.35
        E.form(p, s, [('e', (0, h), r0 * .92, ry)], .0, .0, 0, 3, 1.1, Z, .2)
        for k in (.66, .36):
            a = np.linspace(.3, 5.6, 26) + k * 3; c = p + (0, -h * s)
            E.line(np.stack([c[0] + np.cos(a) * r0 * k * s, c[1] + np.sin(a) * ry * k * s], 1), .7, Z, wob=.05, k=26)
        for q in range(9):                                             # bark cut white out of the black side
            u = r.uniform(.05, .85) * r0; y = r.uniform(.12, .7) * h; E.line([p + (u * s, -y * s), p + (u * 1.06 * s, -(y - h * .3) * s)], 1.0, Z, white=True)
    add(Z, go)


def log(A, B, r0, dark=.42):
    def go():
        a, bb = proj(A), proj(B); Zm = (A[2] + B[2]) / 2; ra, rb = r0 * F / A[2], r0 * F / B[2]; o = np.zeros(2)
        ang = np.degrees(np.arctan2(bb[1] - a[1], bb[0] - a[0]))
        E.form(o, 1.0, [('c', (a[0], -a[1]), (bb[0], -bb[1]), ra, rb)], dark, .6, ang, 3.4, 1.1, Zm * .97, .3, max(ra, rb))
        E.form(o, 1.0, [('e', (a[0], -a[1]), ra * .78, ra)], .02, .15, 40, 3, 1.0, Zm * .97, .2, ra)
        th = np.linspace(0, 5.4, 20); E.line(np.stack([a[0] + np.cos(th) * ra * .4, a[1] + np.sin(th) * ra * .52], 1), .7, Zm * .97, wob=.05, k=24)
    add((A[2] + B[2]) / 2, go)


def stone(X, Z, r0, seed):
    def go():
        r = np.random.default_rng(seed); a = np.sort(r.uniform(0, 2 * np.pi, 8)); rr = r0 * r.uniform(.75, 1.1, 8)
        E.form(proj(P(X, Z)), F / Z, [('p', np.stack([np.cos(a) * rr, np.maximum(-.1 * r0, np.sin(a) * rr * .62 + r0 * .22)], 1))], .20, .75, 35, 3.0, .9, Z, .6, r0 * .9)
    add(Z, go)


stump(-10.2, 16.8, .42, .62, 1); stump(6.2, 16.9, .36, .42, 2); stump(-15.5, 30, .36, .7, 3); stump(-12.8, 24.0, .30, .5, 4)
stump(20.5, 34, .34, .6, 6); stump(-20, 41, .4, .9, 7)
log(P(-19.5, 34, .2), P(-15.4, 37.5, .2), .24); log(P(7.4, 17.4, .16), P(10.2, 18.7, .16), .17)
log(P(20.5, 38, .25), P(24.5, 43, .25), .3)
for i in range(95):
    Z = float(np.exp(R.uniform(np.log(15.5), np.log(44)))); sd = R.choice([-1, 1]); stone(creek(Z) + sd * (1.45 + abs(R.normal(0, .5))), Z, R.uniform(.07, .26), 100 + i)
for i, (X, Z) in enumerate([(.9, 17.6), (-.5, 21.5), (-1.0, 25)]): stone(X, Z, .24, 300 + i)
for i in range(34): stone(-2.1 + R.normal(0, .45), 17.9 + R.normal(0, .4), R.uniform(.05, .13), 400 + i)   # tailings
for i in range(26): Z = R.uniform(24, 60); sd = R.choice([-1, 1]); stone((XL(Z) - R.uniform(1, 9)) if sd < 0 else XR(Z) + R.uniform(1, 9), Z, R.uniform(.12, .5), 500 + i)


def tuft(X, Z, h, seed):
    def go():
        r = np.random.default_rng(seed); p = proj(P(X, Z)); s = F / Z; n = 11; a = r.normal(0, .42, n); L = h * s * r.uniform(.5, 1.1, n); u = np.linspace(0, 1, 6)
        q = np.stack([p[0] + r.uniform(-.13, .13, n)[:, None] * s + np.sin(a)[:, None] * L[:, None] * u ** 1.5, p[1] + 1 - L[:, None] * u], -1); E.strokes(q, 1.1, Z, taper=(0, .9))
    add(Z, go)


for i in range(70):
    Z = float(np.exp(R.uniform(np.log(15.2), np.log(46)))); sd = R.choice([-1, 1]); X = creek(Z) + sd * R.uniform(1.6, 3.0) if R.random() < .5 else XL(Z) - R.uniform(-1, 6)
    tuft(X, Z, R.uniform(.16, .42), 700 + i)


# ------------------------------------------------------------------ buildings
def shadow(pts3, Z, tone=.62):
    p = proj(np.array(pts3)); bb = E.box(p)
    if bb is None: return
    m = E.polymask([p], bb); X, Y = E.grid(bb); E.put(bb, m, E.rule(bb, Y - .10 * X, np.full(m.shape, tone, np.float32), 4.0, .5, .2), Z, clear=False)


def house(X, Z, yaw, w, d, h, rise, front=(), side=(), text=(), ff=0., style='board', fst=None, roof='board', pitch=.2, chimney=None, awning=0., tone=(.10, .60),
          post=True, cornice=False, along='u', smoke=0):
    a = np.radians(yaw); n = np.array([-np.sin(a), 0, -np.cos(a)]); U = np.array([np.cos(a), 0, -np.sin(a)])
    C = np.array([X, 0, Z]); C[1] = min(gy(*(C + s * U * w / 2 - k * n * d)[[0, 2]]) for s in (-1, 1) for k in (0, 1)) + .15
    FL, FR = C - U * w / 2, C + U * w / 2; BR, BL = FR - n * d, FL - n * d; eye = np.array([0, CAM, 0.])
    Zc = Z + d * .5 * np.cos(a) * .6

    def go():
        top = max(h + rise * .8, ff); off = np.array([.55 * top, 0, .10 * top])
        shadow([FR - UP * .1, FR + off, BR + off, BR, BL, FL], Zc * .97)
        L = lambda N: N @ LIGHT
        if (eye - FL) @ -U > 0:                                       # left wall, facing the light
            E.face(BL, n, UP, [(0, -.3), (d, -.3), (d, h), (0, h)], .06 if -U @ LIGHT > .3 else .34, pitch, along, Zc, style, shadow_top=.35)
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


ROCK, PLAY, BOD = FONT + 'ROCKB.TTF', FONT + 'PLAYBILL.TTF', FONT + 'BOD_B.TTF'
# east side of Main Street, near to far: every one built differently
SAL = house(12.6, 27.5, 52, 7.0, 8.5, 3.3, 1.7, [(.9, .95, 2.0, 2.4), (2.95, .15, 4.05, 2.4, 'door'), (5.0, .95, 6.1, 2.4)], [(2.2, 1.1, 3.1, 2.3), (5.6, 1.1, 6.5, 2.3)],
            [('No. 10 SALOON', .55, 4.05, 6.45, 4.85, ROCK)], ff=5.35, cornice=True, awning=3.05, roof='shingle', chimney=(.55, .9, 'pipe'), smoke=1.6)
house(9.6, 39.5, 56, 5.2, 7, 2.6, 1.7, [(.7, .9, 1.5, 1.8), (2.4, .15, 3.4, 2.1, 'door')], [(2.6, 1.0, 3.4, 1.8)], style='log', pitch=.30, chimney=(.75, -.4, 'stack'), smoke=-1.3, tone=(.10, .58))
house(8.2, 49, 58, 6.4, 9, 5.6, 1.5, [(.6, .9, 1.7, 2.5), (2.6, .15, 3.7, 2.4, 'door'), (4.6, .9, 5.7, 2.5), (.8, 3.7, 1.6, 5.0), (2.8, 3.7, 3.6, 5.0), (4.7, 3.7, 5.5, 5.0)],
      [(2, 3.9, 2.9, 5.2), (5.5, 3.9, 6.4, 5.2), (3.6, 1, 4.5, 2.4)], [('HOTEL', 1.2, 5.55, 5.2, 6.5, ROCK)], ff=7.0, cornice=True, awning=3.1, roof='shingle')
house(6.9, 59.5, 58, 5.4, 7, 3.0, 1.4, [(.6, .9, 1.7, 2.2), (2.6, .15, 3.6, 2.2, 'door')], [(2.5, 1, 3.4, 2.1)], [('ASSAY', .35, 3.25, 2.75, 4.05, ROCK)], ff=4.6, chimney=(.6, .5, 'pipe'), tone=(.22, .66))
house(6.0, 69, 58, 5.6, 8, 3.2, 2.0, [(2.2, .1, 3.2, 2.2, 'door'), (.7, 1, 1.6, 2.1)], [], tone=(.08, .7), chimney=(.5, .4, 'stack'), smoke=1.5)
house(5.2, 79, 58, 7, 9, 4.8, 1.6, [(1, 1, 2, 2.4), (3, .1, 4, 2.4, 'door'), (5, 1, 6, 2.4), (1.4, 3.1, 2.3, 4.3), (4.6, 3.1, 5.5, 4.3)], [], ff=6.4, tone=(.30, .7))
tent(4.6, 90, 58, 5, 6.5, 4.0, 1.6)
house(3.6, 101, 58, 6, 8, 3.0, 2.2, [(2.5, .1, 3.5, 2.2, 'door')], [], style='log', pitch=.4, tone=(.3, .7), smoke=1.6, chimney=(.5, .4, 'pipe'))
house(2.2, 116, 58, 7, 8, 4, 2, [(3, .1, 4, 2.2, 'door')], [], tone=(.1, .7))
house(-1, 136, 50, 8, 8, 4, 1.8, [], [], ff=6, tone=(.2, .7))
# west side of the street, between it and the creek
house(-2.6, 56, -42, 5.4, 6, 3.0, 1.9, [(2.1, .1, 3.1, 2.1, 'door'), (.6, 1, 1.4, 1.9), (3.8, 1, 4.6, 1.9)], [], tone=(.40, .5), chimney=(.5, .3, 'pipe'), smoke=1.4)
house(-4.4, 69, -44, 5.6, 7, 3.4, 1.4, [(2.2, .1, 3.2, 2.3, 'door'), (.6, 1, 1.5, 2.2), (4, 1, 4.9, 2.2)], [], ff=5.4, tone=(.34, .5))
tent(-6.6, 81, -40, 5, 6, 3.6, 1.2)
house(-7.4, 95, -44, 6, 8, 4.6, 2.0, [(2.4, .1, 3.4, 2.3, 'door'), (1, 3, 2, 4), (4, 3, 5, 4)], [], tone=(.44, .5))
house(-9.6, 118, -44, 7, 8, 3.2, 2.2, [], [], tone=(.4, .5), smoke=1.7, chimney=(.5, .4, 'stack'))
# across the creek
house(-13.2, 46, 14, 4.8, 5, 2.3, 1.6, [(.7, .9, 1.4, 1.6), (2.3, .1, 3.2, 1.95, 'door')], [(1.8, .9, 2.5, 1.6)], style='log', pitch=.28, chimney=(.8, 1.1, 'stack'), smoke=1.3, tone=(.22, .62))
tent(-10.2, 34.5, 22, 3.6, 4.6, 2.5)
tent(-15.5, 60, 36, 4.2, 5, 3.0, .9)
house(-22, 76, 24, 5, 6, 2.6, 2.0, [(2, .1, 3, 2.0, 'door')], [], tone=(.3, .68), roof='board')
# cabins climbing the east slope behind Main Street
house(21, 72, 30, 5, 5, 2.5, 1.5, [(1, .9, 1.8, 1.8), (2.6, .1, 3.5, 2, 'door')], [], style='log', pitch=.36, tone=(.12, .66))
house(18.5, 96, 40, 6, 6, 3.4, 1.8, [(1, .9, 2, 2), (3, .1, 4, 2.2, 'door')], [], tone=(.18, .7), chimney=(.5, .4, 'pipe'), smoke=1.6)


# ------------------------------------------------------------------ the sluice: a plank trough on trestles
def sluice():
    A, B = np.array([-7.6, gy(-7.6, 19.2) + 1.15, 19.2]), np.array([-2.6, gy(-2.6, 18.1) + .50, 18.1]); U = (B - A); L = np.linalg.norm(U); U = U / L
    side = np.array([0, 0, 1.]); wd = .50; Z = 18.6
    shadow([A * (1, 0, 1) + (.5, gy(A[0], A[2]), .1), B * (1, 0, 1) + (.4, gy(B[0], B[2]), .1), B * (1, 0, 1) + (.6, gy(B[0], B[2]), 1.0), A * (1, 0, 1) + (1, gy(A[0], A[2]), 1.0)], Z)
    for k in (.10, .50, .86):
        for zz in (wd, 0):
            q = A + U * L * k + side * zz; g = gy(q[0], q[2])
            for s in (-.22, .22): E.line(proj([q + (0, -.05, 0), np.array([q[0] + s, g - .04, q[2]])]), 3.6 if zz == 0 else 2.6, Z, wob=.1, taper=(0, .01))
        q = A + U * L * k; g = gy(q[0], q[2]); hh = (q[1] - g) * .45; E.line(proj([[q[0] - .13, g + hh, q[2]], [q[0] + .13, g + hh, q[2]]]), 2.2, Z, wob=.05, taper=(0, .01))
    E.face(A + side * wd, U, UP, [(0, 0), (L, 0), (L, .36), (0, .36)], .85, .16, 'u', Z, 'board', 1.0)            # inside of the far board
    E.face(A + UP * .10, U, side, [(0, 0), (L, 0), (L, wd), (0, wd)], .20, .10, 'u', Z, 'board', .8)                # water in the trough
    E.face(A, U, UP, [(0, 0), (L, 0), (L, .27), (0, .27)], .06, .17, 'u', Z, 'board', 1.4)                         # near board
    for k in np.arange(.4, L, .85): E.line(proj([A + U * k - (0, .03, 0), A + U * k + UP * .28]), 1.8, Z, wob=.05, taper=(0, .01))
    e = proj(B + (0, .1, .2)); g = proj([B[0] + .55, gy(B[0] + .5, B[2]) + .02, B[2] + .2])
    for o in np.linspace(-7, 7, 6): E.line([e + (0, o * .3), (e + g) / 2 + (7 + o * .5, -7), g + (o, 0)], 1.0, Z, wob=.3)
add(18.6, sluice)


# ------------------------------------------------------------------ people. Metres, hips at .92, tall 1.72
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


def heap():
    """the pay dirt he is shovelling, and a bucket beside it"""
    X, Z = -5.75, 16.6; o, s = proj(P(X, Z)), F / Z; r = np.random.default_rng(5)
    E.form(o, s, [('p', [(-.62, 0), (-.40, .16), (-.16, .33), (.05, .37), (.28, .26), (.52, .12), (.80, 0), (.1, -.06)])], .22, .75, 38, 3, 1.0, Z, .8, .3)
    for x, y in zip(r.uniform(-.5, .66, 26), r.uniform(-.02, .30, 26)):
        if y < .34 - abs(x - .05) * .5: E.form(o, s, [('e', (x, y), r.uniform(.025, .055), r.uniform(.02, .035))], .15, .7, 40, 3, .8, Z, .3)


def bucket():
    o, s = proj(P(-8.35, 16.3)), F / 16.3
    E.form(o, s, [('p', [(-.13, 0), (-.17, .30), (.17, .30), (.13, 0)])], .40, .55, 88, 3, 1.1, 16.3, .3, .15); E.form(o, s, [('e', (0, .30), .17, .038)], .8, .1, 0, 3, 1.0, 16.3, .2)
    a = np.linspace(0, np.pi, 16); E.line(np.stack([o[0] + np.cos(a) * .165 * s, o[1] - (.30 + .17 * np.sin(a)) * s], 1), 1.0, 16.3, wob=0, k=16)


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


add(16.0, lambda: panner(-1.30, 16.0)); add(17.0, lambda: shoveller(-7.1, 17.0)); add(28, lambda: packer(3.0, 28)); add(17.6, lambda: walker(4.3, 17.6, -1, pick=True, skin=.42)); add(47, lambda: walker(2.4, 47, 1, coat=True)); add(42, lambda: lady(6.1, 43.6)); add(16.6, heap); add(16.3, bucket); add(24, lambda: rocker(1.75, 24))
fl = SAL['FL'] + SAL['n'] * 1.05
for t, f in ((.13, lounger), (.80, seated)):
    q = fl + SAL['U'] * SAL['w'] * t; add(q[2] - 1.6, lambda q=q, f=f: f(q[0], q[2], q[1] + .12 - gy(q[0], q[2])))

# ------------------------------------------------------------------ everything else, far to near
for z, f in sorted(things, key=lambda t: -t[0]): f()
print(len(things), 'things %.1fs' % (time.time() - T0))
im = E.image(); im.save(OUT)
a = np.asarray(im.resize((800, 300), Image.LANCZOS).resize((400, 150), Image.BOX), float); print('dark ink at phone size %.0f%%  %.1fs' % (100 * (a < 110).mean(), time.time() - T0))
