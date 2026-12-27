"""water.py: level engraved strokes laid on the re-inked picture, because the re-inking bleaches rivers and wet flats.
picks.json: "ink_water": [{"area": [[x, y], ...], "keep": [[[x, y], ...], ...], "tone": .5, "far": 3.0, "near": 6.5, "glint": .35}]   (units 1536 x 576)
area = the water; keep = people, animals and sandbars that stay clear; tone = how much of the paper is cut (0 to 1); far / near = space between lines at the top and bottom of the area; glint = share left as bright water."""
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def smooth(r, h, w, cy, cx):
    a = Image.fromarray(np.float32(r.random((cy + 3, cx + 3)))); a = np.asarray(a.resize((w, h), Image.BICUBIC)); return (a - a.min()) / (a.max() - a.min())


def water(im, spec, seed=5):
    k = im.width / 1536; W, H = im.size; r = np.random.default_rng(seed); m = Image.new('L', im.size); d = ImageDraw.Draw(m); d.polygon([(x * k, y * k) for x, y in spec['area']], fill=255)
    for q in spec.get('keep', []): d.polygon([(x * k, y * k) for x, y in q], fill=0)
    M = np.asarray(m.filter(ImageFilter.GaussianBlur(1.6 * k)), np.float32) / 255; ys = [y for _, y in spec['area']]; y0, y1 = min(ys) * k, min(max(ys) * k, H - 1); n = smooth(r, H, W, 16, 9); lim = np.quantile(n[M > .5], spec.get('glint', .35)); T = np.clip((n - lim) / .22, 0, 1) * M * spec.get('tone', .5) * 1.6
    Z = 3; L = Image.new('L', (W * Z, H * Z), 255); d = ImageDraw.Draw(L); y = y0 + 2; far, near = spec.get('far', 3.0) * k, spec.get('near', 6.5) * k
    while y < y1:
        u = (y - y0) / (y1 - y0); x = r.uniform(-60, 0); ph = r.uniform(0, 6.28); wl = (17 + 26 * u) * k; am = (.35 + .95 * u) * k
        while x < W:
            ln = r.uniform(30, 95) * (1 + u) * k; xs = np.linspace(x, x + ln, 22); yy = y + am * np.sin(xs / wl + ph) + r.uniform(-.25, .25) * k
            for i in range(21):
                q = (i + .5) / 21; a, b = int(min(H - 1, max(0, yy[i]))), int(xs[i]); t = T[a, b] if 0 <= b < W else 0
                if t > .10: w = (.55 + 1.15 * t) * (1 + .7 * u) * k * math.sin(math.pi * q) ** .45; d.line([xs[i] * Z, yy[i] * Z, xs[i + 1] * Z, yy[i + 1] * Z], fill=0, width=max(1, round(w * Z)))
            x += ln + r.uniform(1.5, 9) * (1 + u) * k
        y += far + (near - far) * u
    return Image.fromarray(np.minimum(np.asarray(im), np.uint8(255 - (255 - np.asarray(L.resize(im.size, Image.BOX), np.float32)) * np.clip(M * 1.2, 0, 1))))


def slope(im, poly, fall=.22, seed=8):
    """clears poly to paper and sets loose grass strokes on it that follow a hillside (fall = drop per step to the left), so that no ruled sky line lands there"""
    k = im.width / 1536; Z = 4; r = np.random.default_rng(seed); m = Image.new('L', im.size); ImageDraw.Draw(m).polygon([(x * k, y * k) for x, y in poly], fill=255); im = im.copy(); im.paste(255, (0, 0, *im.size), m.filter(ImageFilter.GaussianBlur(1)))
    xs, ys = zip(*poly); M = m.load(); L = Image.new('L', (im.width * Z, im.height * Z), 255); d = ImageDraw.Draw(L); y = min(ys) - 20.
    while y < max(ys) + 20:
        x = min(xs) + r.uniform(-6, 2)
        while x < max(xs):
            yy = y - (x - min(xs)) * fall + r.uniform(-1.2, 1.2); n = int(r.integers(2, 6))
            for i in range(n):
                a, b = x + i * 1.9, yy - i * 1.9 * fall; h = r.uniform(2.0, 4.6); e = (a + h * .55, b - h)
                if all(0 <= int(p * k) < im.width and 0 <= int(q * k) < im.height and M[int(p * k), int(q * k)] for p, q in ((a, b), e)): d.line([a * k * Z, b * k * Z, e[0] * k * Z, e[1] * k * Z], fill=0, width=round(Z * r.uniform(.8, 1.5)))
            x += n * 1.9 + r.uniform(3, 13)
        y += r.uniform(6.5, 9)
    return Image.fromarray(np.minimum(np.asarray(im), np.asarray(L.resize(im.size, Image.BOX))))
