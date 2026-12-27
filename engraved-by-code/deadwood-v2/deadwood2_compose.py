"""compose: join the best parts of the Deadwood Z-Image versions (one layout, one style). deadwood2_compose.py MIXDIR OUT [GAMMA]"""
import glob, sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as ndi
W, H = sz = (1536, 576); V = {p[-6:-4]: Image.open(p).convert('L') for p in glob.glob(sys.argv[1] + '/mix_*.png')}; A = V['15'].copy(); GAM = float(sys.argv[3]) if len(sys.argv) > 3 else 1.2
def mask(poly, soft):
    m = Image.new('L', (W * 2, H * 2)); ImageDraw.Draw(m).polygon([(a * 2, b * 2) for a, b in poly], fill=255); return m.resize(sz, Image.LANCZOS).filter(ImageFilter.GaussianBlur(soft))
box = lambda x0, y0, x1, y1: [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
PARTS = [('13', [(0, 0), (560, 0), (548, 200), (540, 330), (455, 372), (330, 412), (250, 470), (120, 500), (0, 500)], 5, (0, 0)),        # cut-over slope with dead trees, stump
         ('11', [(552, 60), (760, 60), (1000, 90), (1010, 200), (1002, 300), (985, 326), (880, 326), (800, 346), (545, 346), (540, 240)], 4, (0, 0)),      # tent, cabins, far street with the pack mule
         ('12', [(452, 322), (528, 322), (560, 345), (690, 348), (706, 372), (716, 420), (700, 470), (452, 472)], 4, (0, 0)),               # shoveller and the long sluice
         ('13', [(641, 386), (668, 380), (706, 384), (728, 404), (735, 430), (728, 474), (690, 474), (655, 472), (616, 466), (616, 448), (650, 440)], 2, (24, 0)),   # the man with the pan
         ('11', box(638, 312, 668, 342), 2, (-43, -1)),
         ('16', box(891, 248, 964, 286), 2, (0, 0)),                                                                                        # a mule that reads as a mule, and the man leading it
         ('13', box(18, 112, 38, 142), 2, (-20, 0)),
         ('16', [(966, 300), (1030, 300), (1046, 326), (1078, 372), (1082, 476), (966, 476)], 3, (0, 0)),                                               # prospector
         ('14', [(1080, 424), (1225, 424), (1536, 414), (1536, 576), (1080, 576)], 6, (0, 0)),                                             # plain ground at the right
         ('14', box(1424, 516, 1476, 546), 3, (-68, 0)),                                                                                  # over a scribble that looked like a signature
         ('14', box(1232, 374, 1306, 416), 2, (0, 0))]                                                                                     # porch floor without the basket
for k, poly, soft, (dx, dy) in PARTS:
    src = V[k] if not (dx or dy) else V[k].transform(sz, Image.AFFINE, (1, 0, -dx, 0, 1, -dy)); A.paste(src, (0, 0), mask([(x + dx, y + dy) for x, y in poly], soft))
a = np.clip((np.asarray(A, float) - 14) / (238 - 14), 0, 1) ** GAM * 255
M = lambda poly, soft: np.asarray(mask(poly, soft), float) / 255
slope = M([(0, 62), (230, 72), (420, 130), (556, 180), (546, 330), (455, 384), (330, 418), (230, 470), (0, 486)], 8); a = a * (1 - slope) + 255 * (a / 255) ** .58 * slope      # open the shaded slope so it cannot go solid black
yy, xx = np.mgrid[0:H, 0:W].astype(float); r = np.random.default_rng(3); N = lambda sg: (lambda q: q / q.std())(ndi.gaussian_filter(r.normal(size=(H, W)), sg)); n, big = N((4, 70)), N((14, 150))
gap = np.where(yy < 250, 4.8, 4.0 + 2.4 * np.clip((yy - 250) / 326, 0, 1)); ph = np.cumsum(1 / gap, axis=0) + .10 * np.sin(xx / 70 + yy / 23); line = np.clip(.52 + .26 * n - np.abs(ph % 1 - .5) * gap + .5, 0, 1)
sky = M([(520, 0), (1536, 0), (1536, 70), (1340, 70), (1180, 80), (1080, 76), (1060, 120), (720, 124), (690, 80), (560, 40)], 6) * np.clip(.5 + 1.5 * big, 0, 1)
dirt = np.maximum(M([(930, 484), (1300, 470), (1536, 480), (1536, 576), (930, 576)], 8), M([(180, 500), (560, 500), (600, 540), (600, 576), (0, 576), (0, 520)], 8)) * np.clip(.7 + 1.5 * big, 0, 1)
blank = np.clip((ndi.gaussian_filter(a, 3) - 205) / 30, 0, 1) * np.maximum(sky, dirt); a = a * (1 - .42 * blank * line)                                                         # rule lines into some of the blank paper
Image.fromarray(a.astype('uint8')).save(sys.argv[2]); P = np.asarray(Image.fromarray(a.astype('uint8')).resize((400, 150), Image.BOX), float); print('dark %.0f%%' % (100 * (P < 110).mean()))
