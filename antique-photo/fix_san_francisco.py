"""fix_san_francisco.py: seed 344 grew a dark block at the right edge; cover it with the sky and water beside it, shaded to match the picture's darker edge"""
import os
from statistics import median
from PIL import Image, ImageFilter
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'raw'); im = Image.open(os.path.join(R, 'san_francisco_s344.png')).convert('L')
soft = im.filter(ImageFilter.GaussianBlur(12)); a, s = im.load(), soft.load(); out = im.copy(); o = out.load(); W, H = im.size
x0, y0, y1 = 1970, 236, 628; w = W - x0
base = median(s[x, y] for x in range(x0 - 6, x0) for y in range(185, 232)); fall = [median(s[x, y] for y in range(185, 232)) / base for x in range(x0, W)]  # how the sky above darkens to the edge
for y in range(y0, y1):
    near = sum(s[x, y] for x in range(x0 - 14, x0)) / 14; up = min(1, (y - y0) / 40) * min(1, (y1 - y) / 16)
    for x in range(x0, W):  # texture from the strip to the left, moved over and two rows down, so it is no mirror image
        i = x - x0; p = (near + a[x - w, y + 2] - s[x - w, y + 2]) * min(1.02, max(.6, fall[i])); m = up * min(1, (i + 1) / 8)
        o[x, y] = max(0, min(255, round(a[x, y] * (1 - m) + p * m)))
out.save(os.path.join(R, 'san_francisco_s344_fixed.png')); print('edge darkening', [round(fall[i], 2) for i in (0, w // 2, -1)])
