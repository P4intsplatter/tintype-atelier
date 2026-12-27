"""coachwheel.py: a wooden coach wheel cut in black line on an inked picture (units 1536 x 576): thin iron tyre, jointed rim, tapered spokes, banded hub, hatching on the shaded side; nothing compass-round"""
import math
import numpy as np
from PIL import Image, ImageDraw

SH = math.radians(48)                                                             # the shaded side: lower right


def wheel(im, cx, cy, rx, ry, spokes, behind=None, seed=1, turn=.13):
    """behind(d, P): draws what is seen through the spokes, on white"""
    k = im.width / 1536; Z = 5; r = np.random.default_rng(seed); p1, p2, p3 = r.uniform(0, 6.28, 3); R = max(rx, ry); m = 5; b = [int(cx - rx - m), int(cy - ry - m), int(cx + rx + m) + 1, int(cy + ry + m) + 1]
    size = (round((b[2] - b[0]) * k * Z), round((b[3] - b[1]) * k * Z)); fx, fy = size[0] / (b[2] - b[0]), size[1] / (b[3] - b[1]); P = lambda x, y: ((x - b[0]) * fx, (y - b[1]) * fy); px = lambda w: max(1, round(w * fx))
    wob = lambda a, t: 1 + .0065 * math.sin(2 * a + p1) + .0045 * math.sin(3 * a + p2) + .0030 * math.sin(7 * a + p3 + t)
    at = lambda a, q, t=0.: (cx + rx * q * wob(a, t) * math.cos(a), cy + ry * q * wob(a, t) * math.sin(a)); A = np.linspace(0, 2 * math.pi, 181); ring = lambda q, t=0.: [P(*at(a, q, t)) for a in A]
    L = Image.new('L', size, 255); d = ImageDraw.Draw(L); lit = lambda a: .5 + .5 * math.cos(a - SH)
    def cut(pts, w0, w1):                                                         # one tapering stroke
        n = len(pts) - 1
        for i in range(n): d.line([P(*pts[i]), P(*pts[i + 1])], fill=0, width=px(w0 + (w1 - w0) * i / max(1, n - 1)))
    if behind: behind(d, P, cut, r)
    hx, hy = cx - .022 * rx, cy + .008 * ry; H = .150 * R                         # the hub stands a little off the middle: a dished wheel
    for i in range(spokes):
        a = 2 * math.pi * i / spokes + turn + r.uniform(-.018, .018); ex, ey = at(a, .895); l = math.hypot(ex - hx, ey - hy); ux, uy = (ex - hx) / l, (ey - hy) / l; nx, ny = -uy, ux; w0, w1 = .046 * R, .030 * R; bow = r.uniform(-.25, .25)
        side = lambda s: [(hx + ux * l * t + nx * s * (w0 + (w1 - w0) * t + .35 * math.sin(t * 9)) + nx * bow * math.sin(math.pi * t), hy + uy * l * t + ny * s * (w0 + (w1 - w0) * t) + ny * bow * math.sin(math.pi * t)) for t in np.linspace(.10, 1.02, 9)]
        q1, q2 = side(1), side(-1); d.polygon([P(*v) for v in q1 + q2[::-1]], fill=255); dark = nx * math.cos(SH) + ny * math.sin(SH) > 0; cut(q1, 1.65 if dark else .75, 1.3 if dark else .65); cut(q2, .75 if dark else 1.65, .65 if dark else 1.3)
        f = side(.25 if dark else -.25); cut(f[1:5], .5, .25)                     # grain along the shaded face
    inner = .878; band = Image.new('L', size, 0); bd = ImageDraw.Draw(band); bd.polygon(ring(1), fill=255); bd.polygon(ring(inner, 1.), fill=0); L.paste(255, (0, 0), band); d = ImageDraw.Draw(L)
    for i in range(180):                                                          # tyre and inner edge swell toward the shade
        a0, a1 = A[i], A[i + 1]; w = 1.25 + 1.55 * lit(a0) ** 1.5 + r.uniform(-.10, .10); q = 1 - w / 2 / R; d.line([P(*at(a0, q)), P(*at(a1, q))], fill=0, width=px(w)); u = .75 + .65 * (1 - lit(a0)) + r.uniform(-.08, .08); d.line([P(*at(a0, inner, 1.)), P(*at(a1, inner, 1.))], fill=0, width=px(u))
    for i in range(spokes // 2): a = 2 * math.pi * (i + .5) * 2 / spokes + turn; cut([at(a, inner + .005), at(a + .012, .985)], .8, .7)      # joints of the rim pieces
    for a in np.arange(0, 2 * math.pi, 2.3 / R):                                  # short cuts across the rim, only where it turns from the light
        g = lit(a)
        if g > .58 and r.random() < .92: q = inner + (.985 - inner) * (1 - (g - .58) / .42 * .72 - r.uniform(0, .12)); cut([at(a, .985), at(a + r.uniform(.004, .02), max(inner + .02, q))], .75, .35)
    e = lambda q, sx=.92: [P(hx + H * q * sx * (1 + .03 * math.sin(3 * a + p1)) * math.cos(a), hy + H * q * (1 + .03 * math.sin(2 * a + p2)) * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 61)]
    d.polygon(e(1), fill=255); d.line(e(1), fill=0, width=px(1.1)); d.line(e(.70), fill=0, width=px(.65)); d.polygon(e(.34), fill=0)
    for a in np.arange(-.55, 2.2, .24): cut([(hx + H * .95 * .92 * math.cos(a), hy + H * .95 * math.sin(a)), (hx + H * .72 * .92 * math.cos(a), hy + H * .72 * math.sin(a))], .7, .4)
    hole = Image.new('L', size, 0); ImageDraw.Draw(hole).polygon(ring(1.004), fill=255); box = [round(v * k) for v in b]; to = (box[2] - box[0], box[3] - box[1]); out = im.copy(); out.paste(L.resize(to, Image.BOX), box[:2], hole.resize(to, Image.BOX)); return out

