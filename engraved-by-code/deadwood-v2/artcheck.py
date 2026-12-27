"""artcheck.py PICTURE PLAN.json [SHEET.png]: measures a town picture against RULES.md and draws a check sheet.
PLAN holds, in 1536 x 576 units: focus [x,y], figures {name: [x,y,w,h]} (foreground only), vanish [x,y], leads {name: [x0,y0,x1,y1]}."""
import itertools, json, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy import ndimage as ndi
W, H = 1536, 576; P = json.load(open(sys.argv[2], encoding='utf-8-sig')); src = Image.open(sys.argv[1]).convert('L'); im = src.resize((W, H), Image.LANCZOS); a = np.asarray(im, float); ok = lambda b: 'PASS' if b else 'LOOK'; out = []
say = lambda b, t: (out.append((ok(b), t)), print(ok(b), t))
# focal point: distance to the nearest thirds or golden-section crossing, as a share of the width
fx, fy = P['focus']; pts = [(W * u, H * v, n) for n, U in (('thirds', (1 / 3, 2 / 3)), ('golden', (.382, .618))) for u in U for v in U]; q = min(pts, key=lambda p: np.hypot(p[0] - fx, p[1] - fy)); dist = np.hypot(q[0] - fx, q[1] - fy) / W * 100
say(dist <= 4, f'focal point {dist:.1f}% of the width from a {q[2]} point (limit 4%)')
# negative space: open white paper, only patches big enough to read as space
open_ = ndi.gaussian_filter(a, 6) > 244; lab, n = ndi.label(open_); size = ndi.sum(open_, lab, np.arange(1, n + 1)) if n else np.array([]); keep = np.isin(lab, 1 + np.flatnonzero(size > 400)); neg = 100 * keep.mean()
say(5 <= neg <= 15, f'negative space {neg:.0f}% (5 to 15%)')
say(len(P['figures']) <= 3, f"planned foreground figures {len(P['figures'])} (limit 3; count again by eye)")
top, bot = min(b[1] for b in P['figures'].values()), max(b[1] + b[3] for b in P['figures'].values()); say(top >= 104 and bot <= 476, f'foreground figures inside the game strip: y {top} to {bot} (104 to 472)')
# detail hierarchy: fine line energy per area, figures against everything else; measured at full resolution
b_ = np.asarray(src, float); k = b_.shape[1] / W; hp = np.abs(b_ - ndi.gaussian_filter(b_, 1.6 * k / 1.33)); E = np.asarray(Image.fromarray(ndi.gaussian_filter(hp, 9 * k).astype('float32')).resize((W, H)))
m = np.zeros((H, W), bool)
for x, y, w, h in P['figures'].values(): m[y:y + h, x:x + w] = True
sky = E[20:200, 340:940].mean(); r = E[m].mean() / np.median(E[~m]); say(r >= 1.15, f'detail on the figures {r:.2f}x the rest of the picture, {E[m].mean() / sky:.2f}x the sky (at least 1.15x)')
# lead lines: find each drawn line near its planned place, then see where they really meet
def dark(p0, p1):
    n_ = 160; t = np.linspace(0, 1, n_); x, y = p0[0] + (p1[0] - p0[0]) * t, p0[1] + (p1[1] - p0[1]) * t; s = lambda d: ndi.map_coordinates(a, [y + d, x], order=1, mode='nearest'); return (np.minimum(s(-4), s(4)) - s(0)).mean()
found = {}
for name, (x0, y0, x1, y1) in P['leads'].items():
    best = max(((dark((x0, y0 + i), (x1, y1 + j)), i, j) for i in range(-14, 15, 1) for j in range(-14, 15, 1))); found[name] = ((x0, y0 + best[1]), (x1, y1 + best[2]))
def meet(l, m_):
    (x1, y1), (x2, y2) = l; (x3, y3), (x4, y4) = m_; d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4); a_, c = x1 * y2 - y1 * x2, x3 * y4 - y3 * x4; return ((a_ * (x3 - x4) - (x1 - x2) * c) / d, (a_ * (y3 - y4) - (y1 - y2) * c) / d) if abs(d) > 1e-6 else (1e9, 1e9)
vx, vy = P['vanish']; worst = 0
for (n1, l1), (n2, l2) in itertools.combinations(found.items(), 2):
    s1, s2 = ((l[0][1] - l[1][1]) / (l[0][0] - l[1][0]) for l in (l1, l2))
    if abs(np.degrees(np.arctan(s1) - np.arctan(s2))) > 6: worst = max(worst, np.hypot(*(np.array(meet(l1, l2)) - (vx, vy))) / W * 100)
say(worst <= 4, f'lead lines meet within {worst:.1f}% of the vanishing point (limit 4%)')
heads = [n for n, (x, y, w, h) in P['figures'].items() for l in found.values() if min(l[0][0], l[1][0]) < x + w / 2 < max(l[0][0], l[1][0]) and y <= np.interp(x + w / 2, *zip(*sorted(l))) <= y + .22 * h]
say(not heads, 'no lead line passes behind a foreground head' + (f': {heads}' if heads else ''))
ph = np.asarray(im.resize((800, 300), Image.LANCZOS).resize((400, 150), Image.BOX), float); dk = 100 * (ph < 110).mean(); say(20 <= dk <= 25, f'darkness at phone size {dk:.0f}% (20 to 25%)')
print('BY EYE: figures counted, limbs whole, no text, no three alike, right period, bales square')
if len(sys.argv) > 3:
    S = Image.new('RGB', (W, H + 230), 'white'); S.paste(im, (0, 0)); ov = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(ov); t = np.zeros((H, W, 4), np.uint8); t[keep] = (70, 150, 255, 90); ov = Image.alpha_composite(ov, Image.fromarray(t)); d = ImageDraw.Draw(ov)
    for u in (1 / 3, 2 / 3): d.line([(W * u, 0), (W * u, H)], (220, 30, 30, 200), 2); d.line([(0, H * u), (W, H * u)], (220, 30, 30, 200), 2)
    for l in found.values(): d.line([l[0], (vx, vy)], (0, 150, 60, 230), 3)
    d.ellipse((vx - 7, vy - 7, vx + 7, vy + 7), (0, 150, 60, 255)); d.ellipse((fx - 13, fy - 13, fx + 13, fy + 13), outline=(255, 120, 0, 255), width=5)
    for x, y, w, h in P['figures'].values(): d.rectangle((x, y, x + w, y + h), outline=(255, 120, 0, 255), width=3)
    S.paste(Image.alpha_composite(im.convert('RGBA'), ov).convert('RGB'), (0, 0)); d = ImageDraw.Draw(S); f = ImageFont.truetype('C:/Windows/Fonts/arial.ttf', 20)
    d.text((12, H + 6), 'red: thirds   blue: negative space   green: lead lines and vanishing point   orange: foreground figures and focal point', (90, 90, 90), f)
    for i, (r_, t_) in enumerate(out): d.text((12 + i % 2 * 770, H + 40 + i // 2 * 40), r_ + '  ' + t_, (0, 120, 40) if r_ == 'PASS' else (200, 60, 0), f)
    S.save(sys.argv[3])
