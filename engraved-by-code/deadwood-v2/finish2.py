"""finish2.py IN OUTDIR NAME ZOOMFILE PLAN.json [x,y,w,h,dx,dy ...]: patch small marks (2048 x 768 units), deepen shaded areas only, write the picture and the game file"""
import json, os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
src, out, name, zoom, plan = sys.argv[1:6]; os.makedirs(out, exist_ok=True); A = Image.open(src).convert('L')
for q in sys.argv[6:]:
    x, y, w, h, dx, dy = map(int, q.split(',')); p = A.crop((x + dx - 6, y + dy - 6, x + dx + w + 6, y + dy + h + 6)); m = Image.new('L', p.size); ImageDraw.Draw(m).rectangle((6, 6, w + 6, h + 6), fill=255); A.paste(p, (x - 6, y - 6), m.filter(ImageFilter.GaussianBlur(2)))
a = np.clip((np.asarray(A, float) - 8) / 238, 0, 1); shade = np.clip((.80 - ndi.gaussian_filter(a, 7)) / .35, 0, 1); shade = ndi.gaussian_filter(shade, 3); thick = ndi.minimum_filter(a, 3)
safe = Image.new('L', A.size); d = ImageDraw.Draw(safe); fig = json.load(open(plan, encoding='utf-8-sig'))['figures'].values()      # people keep their fine drawing
for x, y, w, h in fig: d.rounded_rectangle([int(v * 4 / 3) for v in (x - 18, y - 14, x + w + 18, y + h + 10)], 40, fill=255)
shade = shade * (1 - np.asarray(safe.filter(ImageFilter.GaussianBlur(9)), float) / 255)
for o in json.load(open(plan, encoding='utf-8-sig')).get('open', []):                                      # optional: thin the black lines inside an area (amount 0 to 1) and keep the swell out of it
    m = Image.new('L', A.size); ImageDraw.Draw(m).polygon([(x * 4 / 3, y * 4 / 3) for x, y in o['poly']], fill=255); m = np.asarray(m.filter(ImageFilter.GaussianBlur(10)), float) / 255
    a = a * (1 - m * o['amount']) + ndi.maximum_filter(a, 3) * m * o['amount']; shade = shade * (1 - m)
thick = ndi.minimum_filter(a, 3)
swell = json.load(open(plan, encoding='utf-8-sig')).get('swell')
dark = lambda im: 100 * (np.asarray(im.resize((800, 300), Image.LANCZOS).resize((400, 150), Image.BOX), float) < 110).mean()
for k in ([swell] if swell is not None else np.arange(0, 6.1, .25)):                                   # in shade the black lines swell; lit areas keep their fine line
    s = np.clip(shade * k / 3, 0, .85); b = (a * (1 - s) + thick * s) ** (1 + .5 * k * shade); B = Image.fromarray((b * 255).astype('uint8'))
    if dark(B) >= 20.5: break
print('swell %.1f dark %.1f%%' % (k, dark(B))); B.save(os.path.join(out, name + '.png')); g = os.path.join(out, name + '.webp')
for Q in range(92, 20, -3):
    B.resize((800, 300), Image.LANCZOS).save(g, quality=Q, method=6); n = os.path.getsize(g)
    if n < 60000: break
print('webp', n, 'quality', Q)
Z = Image.new('L', (1560, 1110), 255); y = 0
for box in ((500, 440, 900, 660), (1080, 430, 1480, 630)): c = B.crop(box); c = c.resize((1040, int(c.height * 2.6)), 1); Z.paste(c, (0, y)); y += c.height + 8
Z.paste(B.crop((570, 210, 1080, 460)), (1046, 0)); Z.paste(B.crop((1560, 560, 1900, 768)).resize((510, 312), 1), (1046, 258)); Z.paste(Image.open(g).convert('L').resize((400, 150), 1).crop((0, 27, 400, 123)), (1046, 600)); Z.save(zoom)
