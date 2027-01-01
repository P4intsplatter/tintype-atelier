"""walls.py: rules fine level lines over walls that the model left as blank paper. Used by "engrave.py draw" for a scene with "walls" in its engrave.json.
Neither the wording nor a darker photograph makes the model shade a pale wall, so the tone is cut in here, as water.py does for bleached rivers. Only what is missing is added: where the engraving is already as dark as it should be, nothing changes."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
Z = 4      # drawn this much larger, then shrunk, for clean thin lines


def rule(im, photo, mask, strength=1., gap=4.6, seed=7):
    """im: the engraving; photo: the photograph in the same size and place; mask: True on walls; gap: pixels from line to line"""
    a = np.asarray(im.convert('L'), 'float32') / 255; p = np.asarray(photo.convert('L'), 'float32'); H, W = a.shape; r = np.random.default_rng(seed)
    far = lambda m, n: ndi.distance_transform_edt(np.pad(m, 1, mode='edge'))[1:-1, 1:-1] > n      # inside m, more than n pixels from its edge
    m = ~far(~far(mask, 12), 12) & mask; at, n = ndi.label(m); big = np.flatnonzero(ndi.sum(m, at, range(1, n + 1)) > .008 * m.size) + 1; m = np.isin(at, big)      # without the scraps that the model finds between small people far away
    lo, hi = np.percentile(p, [.5, 99.5]); M = m.astype('float32'); deep = far(m, 28).astype('float32') + 1e-4 * M; soft = lambda v, w, s: ndi.gaussian_filter(v * w, s) / np.maximum(ndi.gaussian_filter(w, s), 1e-9)
    want = .62 * strength * np.clip(1 - (soft(p, deep, 30) - lo) / (hi - lo), 0, 1); have = soft(1 - a, M, 14)      # the photograph is measured well inside the walls: outlines move when the model draws, and a dark coat must not leave a dark ring
    miss = np.clip(want - have, 0, .34); miss[miss < .02] = 0
    near = ndi.gaussian_filter(1 - a, 2.5); miss = miss * np.clip(1.25 - 2.6 * near, 0, 1) * ndi.gaussian_filter(far(m, 2).astype('float32'), 1)      # lines thin out beside what is drawn already, so that windows, joints and small things stay clear

    def cloud(sy, sx): n = ndi.gaussian_filter(r.normal(0, 1, (H // 4 + 1, W // 4 + 1)).astype('float32'), (sy / 4, sx / 4)); return np.asarray(Image.fromarray(n / n.std()).resize((W * Z, H * Z), Image.BICUBIC))
    full = np.asarray(Image.fromarray(miss.astype('float32')).resize((W * Z, H * Z), Image.BILINEAR)); y = np.arange(H * Z, dtype='float32')[:, None] / Z + .5 * cloud(6, 60)      # the hand wavers a little
    off = np.abs((y / gap + .5) % 1 - .5); width = full * (1 + .25 * cloud(4, 14)) / 2 * (cloud(4, 30) > -1.7)      # share of the gap that is ink; here and there a line breaks off
    line = ((off < width) & (full > .03)).astype('float32').reshape(H, Z, W, Z).mean((1, 3))
    return Image.fromarray((np.minimum(a, 1 - line) * 255).astype('uint8'))
