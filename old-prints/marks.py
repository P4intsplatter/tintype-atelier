"""marks.py: lifts small lettering, carved or written, from the photograph into an engraving. Used by "engrave.py marks".
In the whole picture such marks are too small for the model, and when it is asked to write it writes like a typeface. So nothing is drawn or read here: the strokes are the dark ones of the photograph itself, with their uneven width and gaps. Lighter marks lose their shallow places first, as worn cuts do. Needs no graphics card."""
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
Z = 3      # worked out this much larger than the engraving


def piece(J, photo, b, move, z):
    """what the photograph has in the box b of the engraving, z times as large. photo has a rim of 60 pixels added; move: how far the engraving lies beside the photograph"""
    kx, ky = J.size[0] / J.photo.width, J.size[1] / J.photo.height; dx, dy = move; f = lambda v, d, k: (v - d + 9) / k + 60
    return np.asarray(photo.resize((round((b[2] - b[0]) * z), round((b[3] - b[1]) * z)), Image.LANCZOS, box=(f(b[0], dx, kx), f(b[1], dy, ky), f(b[2], dx, kx), f(b[3], dy, ky))), 'float32')


def beside(J, photo, a, b, far=14):
    """how far this engraving lies beside the photograph round the box b, by the light and dark of both"""
    H, W = a.shape; b = (max(0, b[0] - 90), max(0, b[1] - 90), min(W, b[2] + 90), min(H, b[3] + 90)); e = lambda v: ndi.gaussian_gradient_magnitude(v, 3); p = e(piece(J, photo, (b[0] - far, b[1] - far, b[2] + far, b[3] + far), (0, 0), 1)); o = e(a[b[1]:b[3], b[0]:b[2]]); h, w = o.shape; best = (-1, 0, 0)
    for dy in range(-far, far + 1):
        for dx in range(-far, far + 1):
            q = np.corrcoef(o[::2, ::2].ravel(), p[far - dy:far - dy + h:2, far - dx:far - dx + w:2].ravel())[0, 1]
            if q > best[0]: best = (q, dx, dy)
    return best[1:] if best[0] > .3 else (0, 0)


def lift(J, im, todo):
    """im with the marks of every box in todo; also rows of pictures to look at"""
    a = np.asarray(im.convert('L'), 'float32').copy(); H, W = a.shape; kx, ky = J.size[0] / J.photo.width, J.size[1] / J.photo.height; photo = Image.fromarray(np.pad(np.asarray(J.photo), 60, mode='edge')); rows = []; u = kx * Z      # u: one pixel of the photograph
    for q in todo:
        x0, y0, x1, y1 = q['in']; b = [round(v) for v in (x0 * kx - 9, y0 * ky - 9, x1 * kx - 9, y1 * ky - 9)]; b = (max(0, b[0]), max(0, b[1]), min(W, b[2]), min(H, b[3])); share = q.get('strength', .75); move = beside(J, photo, a, b); r = 40
        p = piece(J, photo, (b[0] - r, b[1] - r, b[2] + r, b[3] + r), move, Z); deep = (ndi.gaussian_filter(p, 4.4 * u) - ndi.gaussian_filter(p, .23 * u))[r * Z:-r * Z, r * Z:-r * Z]; peak = np.percentile(deep, 99.5)      # how much darker than its surroundings
        at, n = ndi.label(deep > .33 * peak); v = np.bincount(at.ravel(), minlength=n + 1); v[0] = 0; rim = np.unique(np.concatenate([at[0], at[-1], at[:, 0], at[:, -1]])); out = [i for i in rim if i and v[i] > 3.6 * u * u]; v[rim] = 0; m = np.isin(at, np.flatnonzero(v > 3.6 * u * u))      # without specks, and without what reaches out of the box
        if peak < 12 or not m.any(): print(f'{q["name"]}: no marks were found that are darker than what is round them; nothing was changed', flush=True); continue
        near = ndi.binary_dilation(m, iterations=max(1, round(.8 * u))); all_of_it = (np.clip((deep - .19 * peak) / (.29 * peak), 0, 1) * near).sum(); lo, hi = 0., float(peak)
        for _ in range(16):
            t = (lo + hi) / 2; ink = np.clip((deep - t) / (.17 * peak), 0, 1) * near; lo, hi = (t, hi) if ink.sum() > share * all_of_it else (lo, t)
        S = np.s_[b[1]:b[3], b[0]:b[2]]; h, w = b[3] - b[1], b[2] - b[0]; small = lambda x: x.reshape(h, Z, w, Z).mean((1, 3)); old = a[S].copy(); zone = ndi.binary_dilation(small(m.astype('float32')) > .3, iterations=9)
        at, n = ndi.label(old < 225, np.ones((3, 3))); c = np.bincount(at.ravel(), minlength=n + 1); inside = np.bincount(at[zone], minlength=n + 1); gone = inside > .6 * np.maximum(c, 1); gone[np.concatenate([at[0], at[-1], at[:, 0], at[:, -1]])] = False; gone[0] = False; base = np.where(ndi.binary_dilation(gone[at], iterations=2) & zone, 255, old)      # what the model had half drawn there goes; shading lines that run on beyond the box stay
        a[S] = np.minimum(base, 255 * (1 - small(ink))); print(f'{q["name"]}: {len(np.unique(ndi.label(m)[0])) - 1} strokes lifted at {share:.0%}; engraving lies {move[0]}, {move[1]} beside the photograph' + (f'; {len(out)} dark things that reach out of the box were left out' if out else ''), flush=True)
        s = np.dstack([small(p[r * Z:-r * Z, r * Z:-r * Z])] * 3); s[small(m.astype('float32')) > .5] = (220, 30, 30); rows.append([Image.fromarray(x.clip(0, 255).astype('uint8')).convert('RGB') for x in (small(p[r * Z:-r * Z, r * Z:-r * Z]), s, old, a[S])])
    return Image.fromarray(a.clip(0, 255).round().astype('uint8')), rows
