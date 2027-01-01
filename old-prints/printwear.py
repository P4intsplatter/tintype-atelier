"""printwear.py: makes a clean line engraving look cut and printed by hand: uneven lines, then ink, then a little paper. No stains, scratches or tears (those are in aging.py, for photographs).
Used by "engrave.py wear", with "wear" in engrave.json; the sizes here are pixels of the finished picture, twice the size of the engraving, and suit the thin lines that engrave.py draws."""
import zlib
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
blur = ndi.gaussian_filter


def wear(im, C):
    """the engraving, worn. C: "lines", "ink", "paper" are strengths, 1 if not given; "seed" gives other flaws"""
    L, I, B = (float(C.get(k, 1)) for k in ('lines', 'ink', 'paper')); W, H = 2 * im.width, 2 * im.height; a = np.asarray(im.convert('L').resize((W, H), Image.LANCZOS), 'float32') / 255

    def cloud(s, n):
        """soft random blotches about s pixels wide, spread 1"""
        k = max(1, int(s / 4)); q = blur(np.random.default_rng([C.get('seed', 1726), zlib.crc32(n.encode())]).normal(0, 1, (H // k + 8, W // k + 8)).astype('float32'), s / k)
        return np.asarray(Image.fromarray((q - q.mean()) / q.std()).resize((W, H), Image.BICUBIC))
    # the hand: lines wander a little and are never quite the same width; thin ones break here and there
    tone = blur(1 - a, 12); Y, X = np.mgrid[0:H, 0:W].astype('float32')
    a = ndi.map_coordinates(a, [Y + L * (1.9 * cloud(46, 'y1') + .9 * cloud(11, 'y2')), X + L * (1.9 * cloud(46, 'x1') + .9 * cloud(11, 'x2'))], order=1, mode='nearest'); del X, Y
    lo, hi = (blur(g(a, 17), 5) for g in (ndi.minimum_filter, ndi.maximum_filter)); mid = blur(a, 9); some = np.clip((hi - lo - .10) / .12, 0, 1)
    thin = some * np.clip((hi - .80) / .1, 0, 1); pale = some * np.clip((.30 - mid) / .12, 0, 1)      # 1 where fine dark lines stand on open paper, such as on a face, and where fine white lines stand in the black, such as the folds of a coat
    cut = .33 + .36 * mid; cut = cut + thin * np.clip(np.minimum(lo + .58 * (hi - lo), .86) - cut, 0, 1); cut = cut - pale * np.clip(cut - np.maximum(lo + .42 * (hi - lo), .10), 0, 1)
    cut = cut + L * (.050 * cloud(34, 'width') + .050 * cloud(9, 'nicks') + .02 * cloud(200, 'pressure'))      # measured against the tone round it, so the white lines in the darks and the thin lines in the lights both stay
    # the ink: it creeps into the paper, closes the narrowest gaps in the darks, and prints unevenly
    soft = blur(a, .8); cut = cut + I * .05 * cloud(3, 'creep'); cut = cut - thin * np.clip(cut - (lo + .66 * (hi - lo)), 0, 1)      # however uneven the ink, fine lines standing close together never run into one another
    near = np.clip((.90 - ndi.minimum_filter(soft, 9)) / .08, 0, 1); lay = lambda c: np.clip((c - soft) / (.16 - .07 * thin) + .5, 0, 1) * near      # no ink where the engraving has no line near
    for _ in range(3): cut = cut - .8 * (blur(lay(cut), 12) - tone)      # as much ink as in the engraving, so that no part prints darker or paler than it was drawn
    ink = lay(cut); del cut, soft, near, lo, hi, mid, some, thin, pale
    press = np.clip(.97 - I * .0275 * np.clip(cloud(2.2, 'grain') + .8 * cloud(6, 'grain2') + .5 * cloud(120, 'where'), 0, 3), .6, 1)      # a grainy film of ink, not a soft haze
    salt = np.clip((cloud(2.4, 'salt') + .35 * cloud(40, 'saltwhere') - 2.15) * 1.6, 0, 1) * np.clip((blur(ink, 5) - .45) * 3, 0, 1)      # tiny unprinted specks, only inside the darks
    ink = np.clip(ink * press * (1 - np.clip(I * .375, 0, 1) * salt) + I * .12 * np.clip(ink - blur(ink, 2.2), 0, 1), 0, 1); del press, salt      # the last part: ink squeezed to the edge of each line
    # the paper: a little warm and uneven, with short fibres; faint, because published prints are usually cleaned up and only their lines stay rough
    q = np.random.default_rng([C.get('seed', 1726), 5]); f = np.zeros((H, W), 'float32')
    for turn in (0, 35, 80, 125) if B else (): n = blur(q.normal(0, 1, (H, W)).astype('float32'), (.6, 5)); f += np.asarray(Image.fromarray(n).rotate(turn, Image.BICUBIC)) / n.std()
    flaw = 1 + B * (.0052 * cloud(320, 'paper') + .0037 * cloud(70, 'paper2') + .0024 * f + .0031 * cloud(1.5, 'tooth')); white = 255 - np.minimum(B * np.array([6, 10.5, 20.5]), 90); black = np.array([38, 32, 29.])
    return Image.fromarray(np.stack([np.clip(flaw * p * (1 - ink) + k * ink, 0, 255).astype('uint8') for p, k in zip(white, black)], -1))
