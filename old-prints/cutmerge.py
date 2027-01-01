"""cutmerge.py: puts a part of one engraving into another one of the same scene. Used by engrave.py merge"""
import numpy as np
from scipy import ndimage as ndi
from scipy.signal import fftconvolve


def solid(a):
    """where the model painted: full green, and the bright pale green that skin gets, but not the duller glow that it leaves on things next to it. White things, such as a shirt or cuffs, often stay white: they count when green surrounds most of them"""
    a = np.asarray(a.convert('RGB'), float); g = a[..., 1]; o = a[..., [0, 2]].max(2); m = ndi.binary_opening((g > 60) & (o < .36 * g) | (g > 225) & (g - o > 80), iterations=2)
    at, n = ndi.label(ndi.binary_dilation(m, iterations=6)); v = ndi.sum(m, at, range(1, n + 1)); big = [i + 1 for i in range(n) if v[i] > max(600, .02 * max(v))]      # dark outlines cut handles and feet off from the rest: what lies next to each other belongs together
    m = ndi.binary_fill_holes(m & np.isin(at, big)); green = m.copy()
    at, n = ndi.label(ndi.binary_opening((a.min(2) > 232) & ~m, iterations=2))
    for i, s in enumerate(ndi.find_objects(at)):
        s = tuple(slice(max(0, q.start - 12), q.stop + 12) for q in s); w = at[s] == i + 1
        if not 300 < w.sum() < .1 * green.sum(): continue
        w = ndi.binary_fill_holes(ndi.binary_closing(w, iterations=4)); rim = ndi.binary_dilation(w, iterations=9) & ~ndi.binary_dilation(w, iterations=7)
        if green[s][rim].mean() > .5: m[s] |= w
    return ndi.binary_fill_holes(ndi.binary_closing(np.pad(m, 9), iterations=7))[9:-9, 9:-9], len(big)


def settle(mask, paint, drawing, size=130, far=12):
    """the green picture is stretched a little against the engraving, by up to ten pixels and not the same everywhere. This measures it in squares along the edge, by the lines that both have, and bends the mask to fit"""
    line = lambda x: (lambda d: ndi.gaussian_filter(d, 1) - ndi.gaussian_filter(d, 8))(1 - np.asarray(x, 'float32') / 255)
    p = line(np.asarray(paint.convert('RGB')).max(2)); q = np.pad(line(drawing.convert('L').resize(paint.size)), far); edge = ndi.binary_dilation(mask, iterations=4) & ~ndi.binary_erosion(mask, iterations=4); H, W = mask.shape; at, move = [], []
    for y in range(0, H - size, size // 2):
        for x in range(0, W - size, size // 2):
            if edge[y:y + size, x:x + size].sum() < 200: continue
            a = p[y:y + size, x:x + size]; a = a - a.mean(); w = q[y:y + size + 2 * far, x:x + size + 2 * far]; mean = lambda v: ndi.uniform_filter(v, size, mode='constant')[size // 2:size // 2 + 2 * far + 1, size // 2:size // 2 + 2 * far + 1]
            r = fftconvolve(w, a[::-1, ::-1], 'valid') / (size * np.sqrt((a * a).sum() * np.maximum(mean(w * w) - mean(w) ** 2, 1e-9))); i = np.unravel_index(r.argmax(), r.shape)
            if r[i] > .35 and 0 < min(i) and max(i) < 2 * far: at.append((y + size / 2, x + size / 2, r[i])); move.append((i[0] - far, i[1] - far))
    if len(at) < 3: return mask
    at, move = np.array(at), np.array(move, float); gy, gx = np.mgrid[0:H + 32:32, 0:W + 32:32]; field = np.zeros((2,) + gy.shape)
    for k in np.ndindex(gy.shape):
        w = np.exp(-((at[:, 0] - gy[k]) ** 2 + (at[:, 1] - gx[k]) ** 2) / (2 * 90 ** 2)) * at[:, 2] + 1e-9
        for c in (0, 1): o = move[:, c].argsort(); u = w[o].cumsum(); mid = move[o[np.searchsorted(u, u[-1] / 2)], c]; near = w * (abs(move[:, c] - mid) < 3.5); field[c][k] = (near * move[:, c]).sum() / near.sum()      # the middle one of those close by, so that a wrong measurement does no harm
    Y, X = np.mgrid[0:H, 0:W].astype(float); d = [ndi.map_coordinates(ndi.gaussian_filter(v, 1), [Y / 32, X / 32], order=1) for v in field]; return ndi.map_coordinates(mask.astype('float32'), [Y - d[0], X - d[1]], order=1, mode='nearest') > .5


def fill(a, gap, bad, size=41, reach=90):
    """draws the gap again with pieces of the same engraving from close by, each chosen to carry on the lines that are already there. Nothing is taken from "bad" """
    a = a.copy(); known = ~(gap | bad); own = known.copy(); r = size // 2; todo = gap.copy(); H, W = a.shape; conv = lambda s, k: fftconvolve(s, k[::-1, ::-1], 'valid')
    while todo.any():
        edge = np.argwhere(todo); near = ndi.uniform_filter(known.astype('float32'), size)[todo]; y, x = edge[near.argmax()]; y, x = min(max(y, r), H - r - 1), min(max(x, r), W - r - 1); P = np.s_[y - r:y + r + 1, x - r:x + r + 1]; w = known[P].astype(float)
        for far in (reach, 3 * reach):
            y0, x0 = max(0, y - r - far), max(0, x - r - far); S = np.s_[y0:y + r + far + 1, x0:x + r + far + 1]; src = a[S] / 255; cost = conv(src ** 2, w) - 2 * conv(src, w * a[P] / 255); miss = conv((~own[S]).astype(float), todo[P].astype(float))      # only the piece that is used has to be clean
            cost[miss > .5] = np.inf
            if np.isfinite(cost).any(): break
        if not np.isfinite(cost).any(): a[P][todo[P]] = 255      # nothing suitable near: bare paper
        else: i, j = np.unravel_index(cost.argmin(), cost.shape); new = src[i:i + size, j:j + size] * 255; t = todo[P]; a[P] = np.where(t, new, a[P])
        known[P] |= todo[P]; todo[P] = False
    return a


def less(mask, other):
    """mask without other, and without the slivers that are left along its edge"""
    a = mask & ~other; core = ndi.binary_opening(mask & ~ndi.binary_dilation(other, iterations=9), iterations=9); return ndi.binary_dilation(core, iterations=18) & a


def merge(base, other, in_base, in_other, keep=None, rim=6):
    """base, with the part "in_other" taken from "other". Where the part was in base but is not in other, the background is drawn again. What is in "keep" stays as it is in base"""
    new = ndi.binary_dilation(in_other, iterations=rim); old = ndi.binary_dilation(in_base, iterations=rim + 7); gap = old & ~new
    if keep is not None: keep = ndi.binary_dilation(keep, iterations=rim); new &= ~keep; gap &= ~keep
    a = fill(base, gap, new) if gap.any() else base; m = ndi.gaussian_filter(new.astype(float), .8); return other * m + a * (1 - m), gap
