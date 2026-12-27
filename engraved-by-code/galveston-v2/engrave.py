"""engrave - 1800s wood-engraving look, drawn by code (numpy + Pillow + scipy). No image model.

Black line on white paper. Tone is only ever line: thin lines in light, swelling lines in shade, crossed lines in
deeper shade, and black with white lines left in it in the darkest parts. Everything stands in one 3D space in
metres, seen by one camera, so sizes always agree. Objects are painted far to near; each clears its own silhouette.
"""
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi

W, H, S = 1536, 576, 3
F, CX, HY, CAM = 1200.0, 768.0, 215.0, 5.0
LIGHT = np.array([-0.60, 0.62, -0.50]); LIGHT = LIGHT / np.linalg.norm(LIGHT)
UP = np.array([0., 1., 0.])


def sstep(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def proj(P):
    P = np.asarray(P, float)
    return np.stack([CX + F * P[..., 0] / P[..., 2], HY + F * (CAM - P[..., 1]) / P[..., 2]], -1)


class Plate:
    def __init__(self, seed=1):
        self.r = np.random.default_rng(seed)
        self.A = np.full((H * S, W * S), 255, np.uint8)
        self.TD = np.full((H * S, W * S), 1e9, np.float32)
        self.n_fine = self._noise(5); self.n_mid = self._noise(18); self.n_big = self._noise(60)
        self.n_long = self._noise((3, 40))              # stretched left-right: breaks in ruled lines

    def _noise(self, sig):
        """smooth noise, mean 0 sd 1, feature size in master px"""
        sig = (sig, sig) if np.isscalar(sig) else sig
        k = max(1, int(min(sig) // 2))
        a = self.r.standard_normal((H // k + 2, W // k + 2)).astype(np.float32)
        a = ndi.gaussian_filter(a, [s / k for s in sig], mode='wrap'); a /= a.std()
        return np.asarray(Image.fromarray(a).resize((W * S, H * S), Image.BICUBIC), np.float32)

    # ---------------------------------------------------------------- helpers
    def box(self, pts, pad=3):
        p = np.asarray(pts).reshape(-1, 2)
        x0, y0 = np.floor(p.min(0) - pad); x1, y1 = np.ceil(p.max(0) + pad)
        x0, y0 = int(np.clip(x0, 0, W)), int(np.clip(y0, 0, H)); x1, y1 = int(np.clip(x1, 0, W)), int(np.clip(y1, 0, H))
        return None if x1 <= x0 or y1 <= y0 else (x0, y0, x1, y1)

    def sl(self, b):
        return slice(b[1] * S, b[3] * S), slice(b[0] * S, b[2] * S)

    def grid(self, b):
        """master-px coordinates of every fine pixel in the box"""
        x = (np.arange(b[0] * S, b[2] * S, dtype=np.float32) + .5) / S
        y = (np.arange(b[1] * S, b[3] * S, dtype=np.float32) + .5) / S
        return np.meshgrid(x, y)

    def polymask(self, polys, b):
        im = Image.new('1', ((b[2] - b[0]) * S, (b[3] - b[1]) * S)); d = ImageDraw.Draw(im)
        for p in polys:
            q = (np.asarray(p, float) - (b[0], b[1])) * S
            d.polygon([tuple(v) for v in q], fill=1)
        return np.array(im)

    def front(self, b, Z):
        return self.TD[self.sl(b)] > Z * 0.985

    def rule(self, b, v, tone, spacing, wob=.35, breaks=.25):
        """engraved lines along v = const (master px); line width swells with tone. -> bool ink"""
        s = self.sl(b)
        v = v + self.n_mid[s] * wob
        t = tone * (1 + breaks * self.n_mid[s] + .10 * self.n_fine[s])
        fr = np.abs((v / spacing) % 1 - .5) * 2             # 0 on the line, 1 between
        return (fr < np.clip(t, 0, .93)) & (t > .085)

    def tint(self, b, angle, tone, spacing=4.0, cross=52, wob=.5, breaks=.25):
        """hatch at an angle, crossed where the tone is deep"""
        X, Y = self.grid(b); a = np.radians(angle)
        ink = self.rule(b, -np.sin(a) * X + np.cos(a) * Y, np.minimum(tone, .60), spacing, wob, breaks)
        a = np.radians(angle + cross)
        return ink | self.rule(b, -np.sin(a) * X + np.cos(a) * Y, (tone - .5) * 1.15, spacing * 1.1, wob, breaks)

    def put(self, b, mask, ink, Z=None, clear=True):
        a = self.A[self.sl(b)]
        if Z is not None: mask = mask & self.front(b, Z)
        if clear: a[mask] = 255
        a[mask & ink] = 0

    # ---------------------------------------------------------------- strokes
    def strokes(self, P, w, Z=None, white=False, clip=None, taper=(.25, .4), ok=None):
        """P (n,k,2) polylines, w (n,) max width in px: burin strokes that swell and run out"""
        P = np.asarray(P, float)
        if P.ndim == 2: P = P[None]
        if not len(P): return
        n, k = P.shape[:2]; w = np.broadcast_to(np.asarray(w, float), (n,))
        t = np.linspace(0, 1, k)
        prof = np.minimum(1, t / max(taper[0], 1e-3) * .85 + .15) * np.minimum(1, (1 - t) / max(taper[1], 1e-3) * .9 + .1)
        g = np.gradient(P, axis=1); g /= np.linalg.norm(g, axis=2, keepdims=True) + 1e-9
        nr = np.stack([-g[..., 1], g[..., 0]], -1) * (w[:, None] * prof / 2)[..., None]
        Q = np.concatenate([P + nr, (P - nr)[:, ::-1]], 1)
        b = self.box(Q)
        if b is None: return
        im = Image.new('1', ((b[2] - b[0]) * S, (b[3] - b[1]) * S)); d = ImageDraw.Draw(im)
        Q = (Q - (b[0], b[1])) * S
        for q in Q: d.polygon(q.ravel().tolist(), fill=1)
        m = np.array(im)
        if Z is not None: m &= self.front(b, Z)
        if clip is not None: m &= clip[self.sl(b)]
        self.A[self.sl(b)][m] = 255 if white else 0

    def line(self, pts, w=1.0, Z=None, white=False, wob=.3, taper=(.05, .1), k=None):
        p = np.asarray(pts, float)
        s = np.r_[0, np.cumsum(np.hypot(*np.diff(p, axis=0).T))]
        k = k or max(3, int(s[-1] / 5)); t = np.linspace(0, s[-1], k)
        q = np.stack([np.interp(t, s, p[:, 0]), np.interp(t, s, p[:, 1])], 1)
        if wob and k > 3: q += ndi.gaussian_filter1d(self.r.normal(0, 1, (k, 2)), 1.5, axis=0) * wob
        self.strokes(q[None], w, Z, white, taper=taper)

    # ---------------------------------------------------------------- land
    def land(self, height, near=13.5, far=700, nz=1000):
        """ray the height field -> depth, ground X and slope under every pixel"""
        zs = np.geomspace(near, far, nz)
        xs = (np.arange(W * S) + .5) / S
        X = (xs[None] - CX) / F * zs[:, None]; Z = np.repeat(zs[:, None], W * S, 1)
        Y = height(X, Z); yp = HY + F * (CAM - Y) / Z
        m = np.minimum.accumulate(yp, 0)
        ys = (np.arange(H * S) + .5) / S
        D = np.full((H * S, W * S), 1e9, np.float32)
        for c in range(W * S):
            i = np.searchsorted(-m[:, c], -ys, side='left')
            ok = i < nz; j = np.clip(i, 1, nz - 1)
            a, bb = m[j - 1, c], m[j, c]; f = np.clip((a - ys) / (a - bb + 1e-6), 0, 1)
            D[ok, c] = (zs[j - 1] + (zs[j] - zs[j - 1]) * f)[ok]
        self.TD = D
        return D

    # ---------------------------------------------------------------- flat faces in space
    def face(self, O, U, V, uv, tone, pitch=.2, along='u', Z=None, style='board', out=1.1, base=0., holes=(), text=(),
             shadow_top=0., grain=1.0):
        """a plane polygon `uv` (metres) at O with axes U, V; boards ruled along u or v"""
        O, U, V = (np.asarray(a, float) for a in (O, U, V)); uv = np.asarray(uv, float)
        P3 = O + uv[:, :1] * U + uv[:, 1:] * V; p = proj(P3); b = self.box(p)
        if b is None: return
        Zm = P3[:, 2].mean() if Z is None else Z
        m = self.polymask([p], b); X, Y = self.grid(b)
        n = np.cross(U, V); C = np.array([0, CAM, 0.])
        dx, dy = (X - CX) / F, -(Y - HY) / F
        t = (n @ (O - C)) / (n[0] * dx + n[1] * dy + n[2] + 1e-9)
        qx, qy, qz = t * dx - O[0], CAM + t * dy - O[1], t - O[2]
        u = qx * U[0] + qy * U[1] + qz * U[2]; v = (qx * V[0] + qy * V[1] + qz * V[2]) / (V @ V)
        ppm = F / Zm; run, crs = (u, v) if along == 'u' else (v, u)
        c = P3.mean(0); ru, cr = (U, V) if along == 'u' else (V, U)              # true px per metre across the boards
        a, k = proj(c + ru * .1) - proj(c - ru * .1), (proj(c + cr * .1) - proj(c - cr * .1)) / .2
        ppm = max(2., abs(a[0] * k[1] - a[1] * k[0]) / (np.hypot(*a) + 1e-9))
        while pitch * ppm < 3.4: pitch *= 1.5
        s = self.sl(b); nf, nm = self.n_fine[s], self.n_mid[s]
        T = np.full(m.shape, tone, np.float32) + .06 * nm
        if shadow_top:
            vt = uv[:, 1].max(); T += .55 * sstep(shadow_top, 0, vt - v)
        fr = (crs / pitch) % 1; lw = min(.30, 1.0 / (pitch * ppm))
        if style == 'log':
            k = max(1, int(pitch * ppm / 2.3)); f2 = (crs / pitch * k + .06 * nm) % 1
            ink = (fr < lw * 1.35) | (f2 < np.clip(T * 1.15 + .75 * (.42 - fr) + .12 * nf, 0, .86)) & (T + .6 * (.42 - fr) > .1)
        elif style == 'canvas':
            ink = self.rule(b, crs * ppm, T, 3.0, .5, .4)
        else:
            row = np.floor(crs / pitch); jig = np.sin(row * 12.9898) * .5
            sub = max(1, int(pitch * ppm / 2.3))
            fr2 = (crs / pitch * sub + .04 * nm) % 1
            ink = fr < lw * (1.0 + .3 * nf)
            ink |= (fr2 < np.clip(T * 1.05 + .22 * jig * T + .10 * nf, 0, .86)) & (T + .10 * jig + .05 * nm > .12)
            if style == 'shingle': ink |= (((run / .22 + row * .37) % 1) < .10) & (fr < .75) & (ppm > 24)
        for h in holes:
            u0, v0, u1, v1 = h[:4]; kind = h[4] if len(h) > 4 else 'win'; fw = .09
            fm = (u > u0 - fw) & (u < u1 + fw) & (v > v0 - (fw if kind == 'win' else 0)) & (v < v1 + fw)
            inn = (u > u0) & (u < u1) & (v > v0) & (v < v1); e = 1.0 / ppm
            rim = fm & ~((u > u0 - fw + e) & (u < u1 + fw - e) & (v > v0 - fw + e) & (v < v1 + fw - e))
            hk = np.ones_like(ink)
            if kind == 'win':
                mu = max(.025, .7 / ppm)
                hk = ~((np.abs(u - (u0 + u1) / 2) < mu) | (np.abs(v - (v0 + v1) / 2) < mu))
                hk &= ~((np.abs((u - u0) - (v - v0) * .6 - .12) < .045) & (v > (v0 + v1) / 2))
            elif kind == 'door':
                hk = ((u * 9) % 1 < .55 + .1 * nf) | (v > v1 - .14)
            elif kind == 'blank':
                hk = np.zeros_like(ink)
            ink = np.where(fm, rim, ink); ink = np.where(inn, hk, ink)
        for txt, u0, v0, u1, v1, font in text:
            f = ImageFont.truetype(font, 200); bb = f.getbbox(txt)
            im = Image.new('L', (bb[2] - bb[0] + 20, bb[3] - bb[1] + 20)); ImageDraw.Draw(im).text((10 - bb[0], 10 - bb[1]), txt, font=f, fill=255)
            g = np.asarray(im, np.float32) / 255
            g = ndi.gaussian_filter(g, g.shape[0] / ((v1 - v0) * ppm * S) * .4)
            gu = (u - u0) / (u1 - u0) * (g.shape[1] - 1); gv = (v1 - v) / (v1 - v0) * (g.shape[0] - 1)
            tm = ndi.map_coordinates(g, [gv, gu], order=1, cval=0) > .5
            pd = .16; q = (u > u0 - pd) & (u < u1 + pd) & (v > v0 - pd) & (v < v1 + pd); e = 1.1 / ppm      # a painted board
            ink = np.where(q, tm | ~((u > u0 - pd + e) & (u < u1 + pd - e) & (v > v0 - pd + e) & (v < v1 + pd - e)), ink)
        self.put(b, m, ink, Zm)
        if out: self.line(np.vstack([p, p[:1]]), out, Zm, wob=.12, taper=(.001, .001), k=max(12, int(np.hypot(*np.diff(p, axis=0).T).sum() / 6)))

    # ---------------------------------------------------------------- rounded forms (figures, animals, stones)
    def form(self, org, ppm, shapes, tone=.3, contrast=.6, angle=20, spacing=2.2, out=1.1, Z=None, soft=1.0, rnd=.09,
             follow=False):
        """union of capsules ('c',p0,p1,r0,r1), ellipses ('e',c,rx,ry,rot) and outlines ('p',pts) in metres, rounded
        together, shaded from the upper left"""
        o = np.asarray(org, float); T = lambda p: o + np.asarray(p, float) * (ppm, -ppm)
        polys = []
        for sh in shapes:
            if sh[0] == 'c':
                p0, p1 = T(sh[1]), T(sh[2]); r0, r1 = sh[3] * ppm, sh[4] * ppm
                a = np.linspace(0, 2 * np.pi, 20); cs = np.stack([np.cos(a), np.sin(a)], 1)
                d = p1 - p0; L = np.hypot(*d) + 1e-6; nn = np.array([-d[1], d[0]]) / L
                polys += [p0 + cs * r0, p1 + cs * r1, np.array([p0 + nn * r0, p1 + nn * r1, p1 - nn * r1, p0 - nn * r0])]
            elif sh[0] == 'e':
                a = np.linspace(0, 2 * np.pi, 30); rot = np.radians(sh[4] if len(sh) > 4 else 0)
                x, y = sh[2] * np.cos(a), sh[3] * np.sin(a)
                polys.append(T(np.stack([sh[1][0] + x * np.cos(rot) - y * np.sin(rot), sh[1][1] + x * np.sin(rot) + y * np.cos(rot)], 1)))
            else:
                polys.append(T(sh[1]))
        b = self.box(np.concatenate(polys), 5)
        if b is None: return
        m = self.polymask(polys, b)
        if soft: m = ndi.gaussian_filter(m.astype(np.float32), soft * S * .6) > .5
        dist = ndi.distance_transform_edt(m) / S
        sm = ndi.gaussian_filter(dist, S * .9); gy, gx = np.gradient(sm); g = np.hypot(gx, gy) + 1e-6
        R = max(2.0, rnd * ppm); edge = 1 - np.clip(dist / R, 0, 1) * .85
        lit = (gx * LIGHT[0] - gy * LIGHT[1]) / g                # +1 where the surface turns from the light
        spacing = min(spacing, 2.1); angle = 66 if (angle < 20 and tone > .4) else angle; t = tone + contrast * lit * edge
        ang = angle
        ink = self.tint(b, ang, np.clip(t, 0, .97), spacing, breaks=.12, wob=.25)
        w = out * np.where(lit > 0, 1.25, .85)
        ink |= dist < w
        self.put(b, m, ink, Z)

    # ---------------------------------------------------------------- output
    def image(self):
        return Image.fromarray(self.A).resize((W, H), Image.LANCZOS)
