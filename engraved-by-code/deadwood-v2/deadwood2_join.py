"""deadwood2_join.py BASE.png SPOT.png OUT.png: 2048 x 768 base with the zoomed redraw of the two miners set in, and one far smudge cleared"""
import sys, numpy as np
from PIL import Image, ImageDraw, ImageFilter
K = 4 / 3; B = Image.open(sys.argv[1]).convert('L').resize((2048, 768), Image.LANCZOS); S = Image.open(sys.argv[2]).convert('L').resize((533, 200), Image.LANCZOS)
s = np.clip((np.asarray(S, float) - 10) / 225, 0, 1) ** 1.05 * 255; P = B.copy(); P.paste(Image.fromarray(s.astype('uint8')), (533, 433))
def mask(poly, soft): m = Image.new('L', B.size); ImageDraw.Draw(m).polygon([(x * K, y * K) for x, y in poly], fill=255); return m.filter(ImageFilter.GaussianBlur(soft))
B.paste(P, (0, 0), mask([(456, 331), (532, 331), (560, 348), (660, 350), (712, 352), (716, 376), (742, 398), (750, 436), (742, 468), (456, 468)], 4))
B.paste(246, (0, 0), mask([(964, 246), (995, 246), (995, 294), (966, 294)], 3)); B.save(sys.argv[3])
