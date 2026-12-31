"""aging.py: a joined photograph made to look like a badly kept plate; run it as: prints.py age FOLDER. The settings are explained at the top of prints.py.
Every effect, and every single stain, splash and scratch, has its own chance (R): changing one leaves all the others where they are."""
import zlib
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
KNOWN = {'seed', 'from', 'faces', 'hands', 'clear', 'stains', 'scratches', 'darken'}


def G(x, s):
    """a blur; the wide ones are made on a smaller picture, which is much faster and looks the same"""
    k = int(s // 8)
    if k < 2: return ndi.gaussian_filter(x, s)
    h, w = x.shape; q = Image.fromarray(x.astype('float32')).resize((max(1, w // k), max(1, h // k)), Image.BOX); return np.asarray(Image.fromarray(ndi.gaussian_filter(np.asarray(q), s / k)).resize((w, h), Image.BICUBIC))


def tone(a, warm=0):
    v, c = [0, .5, 1], ((30, 19, 12), (150, 121, 92), (238, 223, 196)); return Image.fromarray(np.clip(np.stack([np.interp(a, v, [k[i] for k in c]) for i in range(3)], -1) + warm * np.array([3, -2, -9]), 0, 255).astype('uint8'))


def age(im, C, at):
    """im: the grey photograph. C: "age" from job.json. at: turns a point of grid.png into a pixel of im. Gives the aged picture."""
    if set(C) - KNOWN: raise SystemExit('job.json, "age": unknown ' + ', '.join(sorted(set(C) - KNOWN)) + '; there are: ' + ', '.join(sorted(KNOWN)))
    W, H = im.size; L = max(W, H); a = np.asarray(im.convert('L'), 'float32') / 255; lo, hi = np.percentile(a, (.3, 99.7)); a = np.clip((a - lo) / max(hi - lo, .01), 0, 1); Y, X = np.mgrid[0:H, 0:W].astype('float32')
    R = lambda *n: np.random.default_rng([C.get('seed', 1880), zlib.crc32(repr(n).encode())])

    def cloud(s, *n):
        """soft random blotches about s pixels wide"""
        k = max(1, int(s / 4)); q = ndi.gaussian_filter(R('cloud', s, *n).normal(0, 1, (H // k + 8, W // k + 8)), s / k); return np.asarray(Image.fromarray(((q - q.mean()) / q.std()).astype('float32')).resize((W, H), Image.BICUBIC))

    def spots(q, size):
        """1 on the faces or hands, 0 away from them; size: the radius on grid.png if none is given"""
        m = np.zeros((H, W), 'float32')
        for x, y, *r in q: x, y = at(x, y); r = 2 * (r[0] if r else size); m = np.maximum(m, np.exp(-(((X - x) ** 2 + (Y - y) ** 2) / r ** 2) ** 2))
        return m
    face = spots(C.get('faces', []), 68); man = np.maximum(face, spots(C.get('hands', []), 50)); u, v = X / W, Y / H
    # softer lens towards the edges, but the faces keep their eyes
    a = np.clip(a + C.get('clear', .5) * face * ((a - G(a, 5)) + .5 * (a - G(a, 14))), 0, 1); r = np.clip(np.hypot((u - .5) / .62, (v - .52) / .78) - .56, 0, 1) * (1 - .7 * man); a = G(a, 1.1) * (1 - r) + G(a, 5) * r
    for x, y, w, h in C.get('darken', []): (x, y), w, h = at(x, y), 2 * w, 2 * h; a = a - 1.6 * np.clip(G(a, 14) - a, 0, .2) * np.exp(-(((X - x) / w) ** 2 + ((Y - y) / h) ** 2) ** 3) * np.clip((a - .3) / .2, 0, 1)
    # harder plate, deep shadows, pale sky bleeding a little
    a = np.clip(a, 0, 1); a = a * .6 + (a * a * (3 - 2 * a)) * .4; k = np.clip(a / .45, 0, 1); a = a * (1 - .32 * (1 - k * k * (3 - 2 * k)))
    hot = np.clip(a - .74, 0, 1) * (1 - .8 * man) * (1 - .8 * np.clip((v - .64) / .06, 0, 1)); a = a + (.35 * G(hot, 14) + .35 * G(hot, 60)) * (1 - .5 * face); a = np.where(a > .78, .78 + .20 * np.tanh((a - .78) / .30), a)
    # uneven coating and fog, stronger in the sky and at the rim; faint pour lines
    edge = np.minimum(np.minimum(X, W - X), np.minimum(Y, H - Y)) / L; rim = np.exp(-(edge / .07) ** 1.3); sky = np.clip((.38 - v) / .2, 0, 1)
    a = a + (.024 * cloud(170) + .016 * cloud(45)) * (1 + .5 * sky) * (1 - .6 * man); f = np.clip(.55 * cloud(190) + .25 * cloud(60) + 2.2 * rim - 1.1, 0, 1.3); a = a * (1 - .20 * f * (1 - .5 * man))
    q = ndi.gaussian_filter1d(R('pour').normal(0, 1, (H, 1)), 14, axis=0); a = a * (1 + .010 * q / q.std() * sky)
    # water stains with a dark tide line; on dark things the line shows pale
    stains = C.get('stains', 4)
    if isinstance(stains, int):
        n, stains = stains, []
        for i in range(n): q = R('place stain', i); side = q.random(); r = q.uniform(.035, .07) * L; stains.append(((q.uniform(.05, .95) * W, q.uniform(.03, .14) * H) if side < .6 else (q.choice([.04, .96]) * W, q.uniform(.6, .95) * H), r, q.uniform(.5, .9)))
    else: stains = [(at(x, y), 2 * r, d) for x, y, r, d in stains]
    for i, ((x, y), s, d) in enumerate(stains):
        t = np.hypot(X - x, Y - y) / s + .09 * cloud(38, i) + .12 * cloud(80, i) + .015 * cloud(9, i); line = np.exp(-((t - 1) / .05) ** 2)
        a = a * (1 - d * (.18 * np.clip((1 - t) * 6, 0, 1) + .5 * line * np.clip(.7 + .5 * cloud(60, i), .1, 1)) * (1 - man)); a = a + d * .13 * line * np.clip(1 - a / .3, 0, 1) * (1 - man)
    # developer splashes, none on faces and hands
    for i in range(60):
        q = R('splash', i); cx, cy = int(q.uniform(0, W)), int(q.uniform(0, H)); s = q.uniform(2.5, 8) * (1 if q.random() < .87 else 2.5)
        if man[cy, cx] > .02: continue
        n = int(4 * s); y0, y1, x0, x1 = max(cy - n, 0), min(cy + n, H), max(cx - n, 0), min(cx + n, W); yy, xx = np.mgrid[y0:y1, x0:x1]; g = ndi.gaussian_filter(q.normal(0, 1, yy.shape), s / 2.2); g /= g.std() + 1e-6
        t = np.hypot(xx - cx, (yy - cy) * q.uniform(.7, 1.4)) / s + .22 * g; m = np.clip((1.1 - t) * 3, 0, 1) * q.uniform(.2, .65); a[y0:y1, x0:x1] = a[y0:y1, x0:x1] * (1 - m) + m * (.9 if q.random() < .6 else .22)
    # scratches: fine rubbing everywhere, then the long ones, dark on bright things and pale on dark ones
    def lines(todo, value, spare=0):
        S = Image.new('L', (W, H)); d = ImageDraw.Draw(S)
        for q, x, y, turn, n, light, wide in todo:
            m = max(4, int(n / 7)); fade = np.interp(np.arange(m), np.linspace(0, m, 9), q.uniform(.25, 1, 9)) * np.minimum(1, np.minimum(np.arange(m), m - np.arange(m)) / (m * .15 + 1))
            for f in fade: turn += q.normal(0, .012); x2, y2 = x + 7 * np.cos(turn), y + 7 * np.sin(turn); d.line([(x, y), (x2, y2)], fill=int(255 * light * f), width=wide); x, y = x2, y2
        s = np.asarray(S.filter(ImageFilter.GaussianBlur(.8)), 'float32') / 255 * (1 - spare); return a * (1 - .8 * s) + .8 * s * value
    rub = [[], []]
    for i in range(12):
        q = R('rubbing', i); x, y, g = q.uniform(0, W), q.uniform(0, H), q.uniform(0, 3.1)
        for j in range(5): rub[(i + j) % 2].append((q, x + q.normal(0, 28), y + q.normal(0, 28), g + q.normal(0, .05), q.uniform(60, 260), q.uniform(.25, .5), 1))
    a = lines(rub[0], .9); a = lines(rub[1], .25); long = C.get('scratches', 5); spare = face if isinstance(long, int) else 0
    if isinstance(long, int):
        n, long = long, []
        for i in range(n): q = R('place scratch', i); long.append((R('scratch', i), q.uniform(.04, .96) * W, q.uniform(0, .4) * H, np.radians(q.normal(90, 6)), q.uniform(.12, .36) * L, q.uniform(.6, .85), int(q.integers(2, 4))))
    else: long = [(R('scratch', i), *at(x, y), np.radians(g), 2 * n, d, int(w)) for i, (x, y, g, n, d, w) in enumerate(long)]
    a = lines(long, np.where(G(a, 3) > .5, .20, .92), spare)
    # coating flaked off along the rim and corners, held back from the faces; then grain
    worn = np.clip(.5 + .6 * cloud(260), 0, 1.4); c = edge / (.0008 + .0045 * worn ** 2) - 1 - .25 * cloud(3) - .3 * cloud(8) - .5 * cloud(50)
    for x, y, q in ((0, 0, .045), (W, H, .055), (W, 0, .025)): c = np.minimum(c, (np.hypot(X - x, Y - y) / L / q - 1) * 6 + .7 * cloud(45, 'corner') + .3 * cloud(12) + .15 * cloud(4))
    flake = np.clip(-(c + 6 * face) * 3, 0, 1); a = a * (1 - flake) + .06 * flake
    a = np.clip(a, 0, 1); a = np.clip(a + (.034 * cloud(1.6) + .014 * cloud(4, 'grain')) * (.35 + 2.6 * a * (1 - a)), 0, 1); return tone(a, np.clip(cloud(200), 0, 2)[..., None] * a[..., None])
