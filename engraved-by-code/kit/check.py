"""check.py PICTURE PLAN.json [SHEET.png]: measures a town picture against RULES.md. Same measurements as the artcheck.py used for the approved towns, usable from other scripts.
The figure count and focal point come from the plan: someone must still count the people."""
import itertools, json, os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
W, H = 1536, 576


def small(im): return im.convert('L').resize((W, H), Image.LANCZOS)
def darkness(im): return 100 * (np.asarray(im.convert('L').resize((800, 300), Image.LANCZOS).resize((400, 150), Image.BOX), float) < 110).mean()


def open_paper(im):
    a = np.asarray(small(im), float); lab, n = ndi.label(ndi.gaussian_filter(a, 6) > 244); size = ndi.sum(lab > 0, lab, np.arange(1, n + 1)) if n else np.array([]); return np.isin(lab, 1 + np.flatnonzero(size > 400))


def too_round(im):
    """round shapes too perfect to be cut by hand: closed outlines, 7 to 80 px in radius, whose edge stays within 3.2% of a true circle or ellipse. -> [(x, y, radius x, radius y, how far off in %)]"""
    a = np.asarray(im.convert('L').resize((2 * W, 2 * H), Image.LANCZOS), float); found = []
    for ink in (a < 128, a >= 128):
        lab, n = ndi.label(ink)
        for i, sl in enumerate(ndi.find_objects(lab)):
            h, w = (s.stop - s.start for s in sl)
            if not (10 <= min(h, w) and max(h, w) <= 320 and max(h, w) < 3.2 * min(h, w)) or sl[0].start == 0 or sl[1].start == 0 or sl[0].stop >= 2 * H or sl[1].stop >= 2 * W: continue
            m = ndi.binary_fill_holes(np.pad(lab[sl] == i + 1, 2)); area = m.sum(); y, x = np.nonzero(m); c = np.array([x.mean(), y.mean()]); v, U = np.linalg.eigh(np.cov(x, y)); r = 2 * np.sqrt(np.maximum(v, .01))
            if r.min() / 2 < 7 or abs(area / (np.pi * r[0] * r[1]) - 1) > .05: continue
            ey, ex = np.nonzero(m & ~ndi.binary_erosion(m)); q = (np.stack([ex, ey], 1) - c) @ U / (r - .35); d = np.hypot(*q.T); off = 100 * np.sqrt(((d - 1) ** 2).mean())
            if off < 3.2: found.append((round((sl[1].start - 2 + c[0]) / 2), round((sl[0].start - 2 + c[1]) / 2), round(float(np.sqrt((U[0] ** 2 * r ** 2).sum())) / 2, 1), round(float(np.sqrt((U[1] ** 2 * r ** 2).sum())) / 2, 1), round(float(off), 1)))
    return found


def detail(im, P):
    b = np.asarray(im.convert('L'), float); k = b.shape[1] / W; hp = np.abs(b - ndi.gaussian_filter(b, 1.6 * k / 1.33)); E = np.asarray(Image.fromarray(ndi.gaussian_filter(hp, 9 * k).astype('float32')).resize((W, H))); m = np.zeros((H, W), bool)
    for x, y, w, h in P['figures'].values(): m[max(0, y):y + h, max(0, x):x + w] = True
    return E[m].mean() / np.median(E[~m]), E[m].mean() / E[20:200, 340:940].mean()


def lead_lines(a, P):
    def dark(p0, p1):
        t = np.linspace(0, 1, 160); x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t; s = lambda d: ndi.map_coordinates(a, [y + d, x], order=1, mode='nearest'); return (np.minimum(s(-4), s(4)) - s(0)).mean()
    found = {}
    for n, (x0, y0, x1, y1) in P['leads'].items(): b = max((dark((x0, y0 + i), (x1, y1 + j)), i, j) for i in range(-14, 15) for j in range(-14, 15)); found[n] = ((x0, y0 + b[1]), (x1, y1 + b[2]))
    def meet(l, m):
        (x1, y1), (x2, y2) = l; (x3, y3), (x4, y4) = m; d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4); p, q = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4; return ((p * (x3 - x4) - (x1 - x2) * q) / d, (p * (y3 - y4) - (y1 - y2) * q) / d) if abs(d) > 1e-6 else (1e9, 1e9)
    worst, who = 0, ''; sl = lambda l: np.degrees(np.arctan((l[0][1] - l[1][1]) / (l[0][0] - l[1][0] + 1e-9)))
    for (n1, l1), (n2, l2) in itertools.combinations(found.items(), 2):
        if abs(sl(l1) - sl(l2)) > 6: worst, who = max((worst, who), (np.hypot(*(np.array(meet(l1, l2)) - P['vanish'])) / W * 100, f'{n1} / {n2}'))
    return found, worst, who


def measure(im, P, leads=True):
    """-> (list of (passed, text), numbers)"""
    a = np.asarray(small(im), float); out = []; v = {}; say = lambda k, x, ok, t: (v.__setitem__(k, float(x)), out.append((bool(ok), t)))
    fx, fy = P['focus']; pts = [(W * u, H * w, n) for n, U in (('thirds', (1 / 3, 2 / 3)), ('golden', (.382, .618))) for u in U for w in U]; q = min(pts, key=lambda p: np.hypot(p[0] - fx, p[1] - fy)); d = np.hypot(q[0] - fx, q[1] - fy) / W * 100
    say('focal', d, d <= 4, f'focal point {d:.1f}% of the width from a {q[2]} point (limit 4%)'); neg = 100 * open_paper(im).mean(); say('negative', neg, 5 <= neg <= 15.5, f'negative space {neg:.0f}% (5 to 15%)')
    n = len(P['figures']); say('people', n, n <= 3, f'planned foreground figures {n} (limit 3; count again by eye)')
    top, bot = min(b[1] for b in P['figures'].values()), max(b[1] + b[3] for b in P['figures'].values()); say('strip', bot, top >= 104 and bot <= 476, f'foreground figures inside the game strip: y {top} to {bot} (104 to 472)')
    r, sky = detail(im, P); say('detail', r, r >= 1.15, f'detail on the figures {r:.2f}x the rest of the picture, {sky:.2f}x the sky (at least 1.15x)')
    if leads:
        found, worst, who = lead_lines(a, P); say('leads', worst, worst <= 4, f'lead lines meet within {worst:.1f}% of the vanishing point (limit 4%)' + (f': {who}' if worst > 4 else '')); v['found'] = found
        heads = [n for n, (x, y, w, h) in P['figures'].items() for l in found.values() if min(l[0][0], l[1][0]) < x + w / 2 < max(l[0][0], l[1][0]) and y <= np.interp(x + w / 2, *zip(*sorted(l))) <= y + .22 * h]; say('heads', len(heads), not heads, 'no lead line passes behind a foreground head' + (f': {heads}' if heads else ''))
    rd = too_round(im); say('round', len(rd), not rd, 'no shape is too perfectly round' if not rd else f'{len(rd)} too perfectly round: ' + ', '.join(f'x {x} y {y}' for x, y, *_ in rd[:4]))
    dk = darkness(im); say('dark', dk, 17.5 <= dk <= 25.4, f'darkness at phone size {dk:.0f}% (18 to 25%)')            # 18: the approved Galveston
    return out, v


def sheet(im, P, out, v, path):
    s = small(im); S = Image.new('RGB', (W, H + 230), 'white'); ov = Image.new('RGBA', (W, H)); t = np.zeros((H, W, 4), np.uint8); t[open_paper(im)] = (70, 150, 255, 90); ov = Image.alpha_composite(ov, Image.fromarray(t)); d = ImageDraw.Draw(ov); vx, vy = P['vanish']; fx, fy = P['focus']
    for u in (1 / 3, 2 / 3): d.line([(W * u, 0), (W * u, H)], (220, 30, 30, 200), 2); d.line([(0, H * u), (W, H * u)], (220, 30, 30, 200), 2)
    for l in v.get('found', {}).values(): d.line([l[0], (vx, vy)], (0, 150, 60, 230), 3)
    d.ellipse((vx - 7, vy - 7, vx + 7, vy + 7), (0, 150, 60, 255)); d.ellipse((fx - 13, fy - 13, fx + 13, fy + 13), outline=(255, 120, 0, 255), width=5)
    for x, y, w, h in P['figures'].values(): d.rectangle((x, y, x + w, y + h), outline=(255, 120, 0, 255), width=3)
    for x, y, rx, ry, _ in too_round(im): d.ellipse((x - rx - 7, y - ry - 7, x + rx + 7, y + ry + 7), outline=(230, 0, 160, 255), width=4)
    S.paste(Image.alpha_composite(s.convert('RGBA'), ov).convert('RGB'), (0, 0)); d = ImageDraw.Draw(S); f = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20); d.text((12, H + 6), 'red: thirds   blue: negative space   green: lead lines and vanishing point   orange: foreground figures and focal point   pink: too perfectly round', (90, 90, 90), f)
    for i, (ok, tx) in enumerate(out): d.text((12 + i % 2 * 770, H + 40 + i // 2 * 40), ('PASS  ' if ok else 'LOOK  ') + tx, (0, 120, 40) if ok else (200, 60, 0), f)
    S.save(path)


if __name__ == '__main__':
    im = Image.open(sys.argv[1]); P = json.load(open(sys.argv[2], encoding='utf-8-sig')); out, v = measure(im, P)
    for ok, t in out: print('PASS' if ok else 'LOOK', t)
    if len(sys.argv) > 3: sheet(im, P, out, v, sys.argv[3])
