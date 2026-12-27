"""tone.py: the toning that was done by hand on Deadwood, now automatic. base() runs before the re-ink so one round is enough; finish() runs after it."""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
import check as C
step = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))
im8 = lambda a: Image.fromarray((np.clip(a, 0, 1) * 255).astype('uint8'))


def people_mask(size, P, pad, soft):
    k = size[0] / 1536; m = Image.new('L', size); d = ImageDraw.Draw(m)
    for x, y, w, h in P['figures'].values(): d.rounded_rectangle([int(v * k) for v in (x - pad, y - pad * .8, x + w + pad, y + h + pad * .55)], int(30 * k), fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(soft * k)), float) / 255


def land_mask(size, P, soft=3):
    """bare hills that rise above the horizon ("land" in picks.json: polygons in units 1536 x 576): no ruled sky lines there"""
    k = size[0] / 1536; m = Image.new('L', size); [ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in q], fill=255) for q in P.get('land', [])]; return np.asarray(m.filter(ImageFilter.GaussianBlur(soft * k)), float) / 255


def base(im, P, target=22., neg=12.):
    """grey picture in, evenly toned base out: dark masses opened, overall darkness set, some blank paper ruled. -> (image, note)"""
    a0 = np.clip((np.asarray(im.convert('L'), float) - 12) / 224, 0, 1); k = im.width / 1536; lo, hi = .55, 2.4
    def tone(g):
        a = a0 ** g; d = ndi.gaussian_filter(1 - a, 14 * k); return a ** (1 - .44 * step(.52, .74, d))
    for _ in range(9):
        g = (lo + hi) / 2; dk = C.darkness(im8(tone(g))); lo, hi = (g, hi) if dk < target else (lo, g)
    a = tone(g); H, W = a.shape; yy, xx = np.mgrid[0:H, 0:W].astype(float); yy /= k; xx /= k; r = np.random.default_rng(3); N = lambda s: (lambda q: q / q.std())(ndi.gaussian_filter(r.normal(size=(H, W)), [s[0] * k, s[1] * k])); n, big = N((4, 70)), N((14, 150))
    gap = np.where(yy < 250, 4.8, 4.0 + 2.4 * np.clip((yy - 250) / 326, 0, 1)); ph = np.cumsum(1 / (gap * k), axis=0) + .10 * np.sin(xx / 70 + yy / 23); line = np.clip(.52 + .26 * n - np.abs(ph % 1 - .5) * gap + .5, 0, 1)
    bot = max(b[1] + b[3] for b in P['figures'].values()); where = np.maximum(step(P['vanish'][1] - 70, P['vanish'][1] - 110, yy) * (1 - land_mask(im.size, P)), step(bot + 6, bot + 34, yy)) * (1 - people_mask(im.size, P, 30, 10)); blank = np.clip((ndi.gaussian_filter(a, 3 * k) - .80) / .12, 0, 1) * where; amt = 0; b = a
    for amt in (0, .15, .3, .45, .6):                                              # rule level lines into blank sky and ground until enough is covered
        b = a * (1 - amt * blank * line * np.clip(.45 + 1.4 * big + amt, 0, 1)); ng = 100 * C.open_paper(im8(b)).mean()
        if ng <= neg: break
    return im8(b), f'gamma {g:.2f}, dark {C.darkness(im8(b)):.0f}%, open paper {ng:.0f}%, ruling {amt:.2f}'


def hatch_bare(B, P, neg=14.6):
    """where more than `neg` % of the picture is bare paper: in the sky, faint ruled lines like those already there; on the ground, small loose clusters of short fine strokes, as a burin leaves them. Never on or beside the front people"""
    if 100 * C.open_paper(B).mean() <= neg: return B, 0.
    a = np.asarray(B, float) / 255; H, W = a.shape; k = W / 1536; yy, xx = np.mgrid[0:H, 0:W].astype(float); yy /= k; xx /= k; r = np.random.default_rng(5); N = lambda s: (lambda q: q / q.std())(ndi.gaussian_filter(r.normal(size=(H, W)), [s[0] * k, s[1] * k])); hor = P['vanish'][1]; b = B
    gs = 4.1; ps = yy / gs + .22 * np.sin(xx / 210 + 1) + .05 * N((4, 60)); sky = np.clip((.30 + .13 * N((1.6, 70)) - np.abs(ps % 1 - .5) * gs) * k + .5, 0, 1) * step(-.9, -.2, N((1.7, 60))) * step(hor - 12, hor - 40, yy) * (1 - land_mask(B.size, P)); bs = N((18, 210))
    down = np.clip((yy - hor) / 330, 0, 1); gg = 3.6 + 2.6 * down; warp = .24 * N((10, 46)); pg = yy / gg + warp; row = np.floor(pg); L = 9 + 13 * down; ph = np.sin(row * 12.9898) * 43758.5; seg = xx / L + (ph - np.floor(ph)) * 7; cell = np.floor(seg); u = seg - cell; h = np.sin(row * 78.233 + cell * 37.719) * 43758.5; h = h - np.floor(h)
    thick = (.19 + .24 * h) * np.clip(np.minimum(u / .18, (1 - u) / .45), 0, 1); ground = np.clip((thick - .08 - np.abs(pg % 1 - .5) * gg) * k * 2 + .5, 0, 1) * (h > .40) * step(hor + 26, hor + 60, yy); bg = N((9, 40)) + .5 * N((20, 120))
    room = np.clip((ndi.gaussian_filter(a, 5 * k) - .965) / .02, 0, 1) * (1 - people_mask(B.size, P, 14, 5))
    for t in np.arange(1.7, -1.6, -.12):
        b = im8(a * (1 - room * np.maximum(.9 * sky * np.clip((bs - t) * 2, 0, 1), .95 * ground * np.clip((bg - t) * 2.5, 0, 1))))
        if 100 * C.open_paper(b).mean() <= neg: break
    return b, float(t)


def finish(im, P, folder, name, limit=60000):
    """re-inked picture in; swell the shade (strength P["swell"]), keep people and dense ground out of it, thin dense ground to 60% ink, quiet the rest until the people stand out"""
    a = np.clip((np.asarray(im.convert('L'), float) - 8) / 238, 0, 1); k = im.width / 2048; safe = people_mask(im.size, P, 18, 7); ink = ndi.gaussian_filter(1 - a, 38 * k); dense = step(.52, .66, ink) * (1 - safe)              # wide blur: only broad dark ground counts, not a hull or a doorway
    shade = ndi.gaussian_filter(np.clip((.80 - ndi.gaussian_filter(a, 7 * k)) / .35, 0, 1), 3 * k) * (1 - safe) * (1 - .85 * dense); wide = ndi.maximum_filter(a, 3); core = dense > .6; t = 0.
    def ink_up(b): s = np.clip(shade * P.get('swell', .5) / 3, 0, .85); return im8((b * (1 - s) + ndi.minimum_filter(b, 3) * s) ** (1 + .5 * P.get('swell', .5) * shade))
    if core.sum() > 4000:                                                          # thin broad dark ground only as far as the whole picture needs it; past .45 it goes soft and grey
        for t in np.arange(0, .46, .05):
            if C.darkness(ink_up(a * (1 - dense * t) + wide * dense * t)) <= 22.5: break
    best = None
    for q in (0., .2, .35, .5):
        rest = q * (1 - safe) * (1 - dense) * (1 - np.clip(shade * 1.5, 0, 1)); m = np.clip(dense * t + rest, 0, 1); b = a * (1 - m) + wide * m; B = ink_up(b); out, v = C.measure(B, P, leads=False); score = sum(ok for ok, _ in out) + .9 * min(v['detail'] / 1.15, 1)                 # when nothing passes everything, take the nearest
        if best is None or score > best[0]: best = (score, B, q)
        if all(ok for ok, _ in out): break
    B, q = best[1:]; B, _ = hatch_bare(B, P)
    for more in (.06,) * 8:                                                    # still a little light: deepen the shaded sides only
        if C.darkness(B) >= 17.6: break
        b = np.asarray(B, float) / 255; s = np.clip(shade * more, 0, .8) * np.clip((ndi.gaussian_filter(b, 5) - .42) / .2, 0, 1); B = im8(b * (1 - s) + ndi.minimum_filter(b, 3) * s)
    os.makedirs(folder, exist_ok=True); B.save(os.path.join(folder, name + '.png')); g = os.path.join(folder, name + '.webp')
    for Q in range(92, 20, -3):
        B.resize((800, 300), Image.LANCZOS).save(g, quality=Q, method=6)
        if os.path.getsize(g) < limit: break
    out, v = C.measure(B, P); return B, out, v, f'dense ground thinned {t:.2f}, rest quieted {q:.2f}, game file {os.path.getsize(g) / 1000:.0f} KB at quality {Q}'
