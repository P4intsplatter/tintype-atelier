"""compose: join the best parts of Z-Image versions that share one layout and one style, then rule the blank sky and water. compose.py MIXDIR OUT"""
import glob, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
W, H = sz = (1536, 576); V = {p[-6:-4]: Image.open(p).convert('L') for p in glob.glob(sys.argv[1] + '/mix_*.png')}; A = V['14'].copy()
def mask(poly, soft):
    m = Image.new('L', (W * 2, H * 2)); ImageDraw.Draw(m).polygon([(a * 2, b * 2) for a, b in poly], fill=255); return m.resize(sz, Image.LANCZOS).filter(ImageFilter.GaussianBlur(soft))
PARTS = [('13', [(500, 80), (645, 80), (645, 160), (604, 186), (572, 186), (556, 190), (500, 190)], 4),      # smoke and plain sky behind it
         ('13', [(258, 228), (420, 228), (420, 316), (350, 342), (258, 342)], 2),                            # two boxcars
         ('13', [(609, 277), (786, 277), (786, 340), (609, 340)], 3),                                        # horse and cart
         ('15', [(376, 336), (680, 336), (680, 484), (376, 484)], 4),                                        # the workers and their bale
         ('12', [(822, 336), (1012, 340), (1014, 326), (1078, 326), (1078, 478), (822, 478)], 3),            # square stack and the buyer
         ('15', [(1292, 0), (1536, 0), (1536, 576), (1292, 576)], 5)]                                        # open water, far schooner
for k, poly, soft in PARTS: A.paste(V[k], (0, 0), mask(poly, soft))
a = np.clip((np.asarray(A, float) - 14) / (238 - 14), 0, 1) ** 1.9 * 255
# quiet the wharf: smooth along the planks only, so specks and smudges go and the plank lines stay
wharf = np.asarray(mask([(0, 470), (170, 392), (376, 330), (600, 344), (812, 344), (812, 440), (1010, 440), (1010, 484), (1225, 515), (1440, 576), (0, 576)], 4), float) / 255
crew = np.asarray(mask([(376, 330), (690, 330), (690, 484), (376, 484)], 4), float) / 255; wharf = wharf * (1 - crew); a = a * (1 - wharf) + ndi.median_filter(a, size=(1, 151), mode='nearest') * wharf
yy, xx = np.mgrid[0:H, 0:W].astype(float); r = np.random.default_rng(3); N = lambda sg: (lambda q: q / q.std())(ndi.gaussian_filter(r.normal(size=(H, W)), sg)); n, big = N((4, 70)), N((20, 150))
gap = np.where(yy < 250, 4.8, 3.6 + 2.6 * np.clip((yy - 250) / 326, 0, 1)); ph = np.cumsum(1 / gap, axis=0) + .10 * np.sin(xx / 70 + yy / 23); line = np.clip(np.where(yy < 250, .50, .66) + .26 * n - np.abs(ph % 1 - .5) * gap + .5, 0, 1)
water = np.asarray(mask([(1084, 346), (1256, 342), (1290, 292), (1385, 276), (1536, 280), (1536, 576), (1474, 576), (1284, 508), (1284, 428), (1230, 428), (1230, 480), (1084, 436)], 2), float) / 255
nosky = np.asarray(mask([(0, 34), (118, 20), (224, 66), (224, 102), (270, 98), (328, 120), (328, 260), (0, 260)], 3).point(lambda v: v), float) / 255
for p in ([(1112, 150), (1230, 100), (1280, 280), (1112, 285)], [(915, 275), (940, 225), (1000, 275)], [(1390, 190), (1500, 190), (1500, 262), (1390, 262)], [(440, 180), (700, 180), (700, 262), (440, 262)]): nosky = np.maximum(nosky, np.asarray(mask(p, 3), float) / 255)
sky = (yy < 236) * np.clip(.55 + 1.6 * (big - .1), 0, 1) * np.clip((236 - yy) / 40, 0, 1) * (1 - nosky)
blank = np.clip((ndi.gaussian_filter(a, 3) - 205) / 30, 0, 1) * np.maximum(water, sky); Image.fromarray((a * (1 - .9 * blank * line)).astype('uint8')).save(sys.argv[2])
