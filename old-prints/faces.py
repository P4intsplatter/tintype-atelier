"""faces.py: redraws small faces enlarged and sets them back into an engraving. Used by "engrave.py faces".
In the whole picture a small face gets only some fifty pixels, too few for eyes and a mouth made of lines. Here each one is cut out of the photograph with a little of what is round it, engraved on its own several times larger, and only the head is set back."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
import cutmerge
ROOM = 2.6      # the cut-out is this many heads wide
GOOD = .7      # how much of the old and the new head has to lie on each other, of all that either covers
WORDS = ('Redraw this exact picture as a finely cut 19th-century wood engraving from an illustrated book. Change only the drawing technique. Every shape stays exactly where it is and at the same size, and nothing is added. Pure black ink on white paper, no grey wash, no colour. '
         'In the middle is {who}. {looks} The face keeps its exact proportions, expression and direction of gaze, with both eyes alike. It is drawn with few, clear, slightly bold lines, because it will be printed small: open white paper on the lit side, separate parallel curved lines on the shaded side. '
         'Everything stays as light or as dark as in the picture. Nothing is written anywhere, no signature. The drawing fills the picture to every edge.')
HEAD = 'only the head of {who}, in the middle of the picture: the face, the ears, the hair, the beard and what is worn on the head'


def place(J, at, size):
    """a square round the head, in pixels of the engraving, and the same square in the photograph. The engraving is the photograph at J.size without the rim that clean cuts off"""
    kx, ky = J.size[0] / J.photo.width, J.size[1] / J.photo.height; x, y, h = at; n = min(round(ROOM * h * ky), *size); x0 = min(max(0, round(x * kx - 9 - n / 2)), size[0] - n); y0 = min(max(0, round(y * ky - 9 - n / 2)), size[1] - n)
    return (x0, y0, x0 + n, y0 + n), ((x0 + 9) / kx, (y0 + 9) / ky, (x0 + n + 9) / kx, (y0 + n + 9) / ky), min(1024, max(512, round(2.2 * n / 32) * 32))


def middle(green, drawing):
    """the painted head: of all that is green, what lies in the middle of the cut-out"""
    m, k = cutmerge.solid(green)
    if not k: return None
    g = np.asarray(green.convert('RGB'), float); m = ndi.binary_fill_holes(m | ndi.binary_opening(ndi.gaussian_filter(g[..., 1] - g[..., [0, 2]].max(2), 2) > 25, iterations=3))      # pale skin often gets only a breath of green, which solid leaves out
    m = cutmerge.settle(m, green, drawing); at, n = ndi.label(m); N = len(m); near = at[round(.38 * N):round(.62 * N), round(.38 * N):round(.62 * N)]; v = np.bincount(near[near > 0], minlength=n + 1)
    return ndi.binary_fill_holes(at == v.argmax()) if v.any() else None


def fit(new, old):
    """scale and shift that lay the mask new over the mask old as well as possible; also how well, from 0 to 1. The scale stays near 1, because both come from the same cut-out"""
    c = lambda m: np.array(ndi.center_of_mass(m)); cn, co = c(new), c(old); a, o = new[::4, ::4].astype('float32'), old[::4, ::4]; best = (-1,)
    for s in np.linspace(.92, 1.08, 9):
        for dy in range(-32, 33, 4):
            for dx in range(-32, 33, 4):
                t = co + (dy, dx); w = ndi.affine_transform(a, [1 / s] * 2, (cn - t / s) / 4, order=0) > .5; q = (w & o).sum() / (w | o).sum()
                if q > best[0]: best = (q, s, t)
    q, s, t = best; return q, s, cn - t / s


def bolder(a, k):
    """k: how many times smaller it will be. Lines are softened first and then made crisp again, with as much ink as before, so that the finest neither vanish nor run together"""
    b = ndi.gaussian_filter(a, .25 * k); lo, hi = 0., 1.
    for _ in range(12):
        c = (lo + hi) / 2; lo, hi = (c, hi) if np.clip((b - c) / .45 + .5, 0, 1).mean() > a.mean() else (lo, c)
    return np.clip((b - c) / .45 + .5, 0, 1)


def setin(base, new, new_mask, old_mask, box):
    """base with the head from new (both masks and new are as large as each other), how well the heads match, and the scale. If they do not match, base stays as it is"""
    n = box[2] - box[0]; k = len(new) / n; q, s, off = fit(new_mask, old_mask)
    if q < GOOD: return base, q, s
    put = lambda v, order: ndi.affine_transform(v.astype('float32'), [1 / s] * 2, off, order=order, mode='nearest'); small = lambda v: np.asarray(Image.fromarray(v.astype('float32')).resize((n, n), Image.LANCZOS))
    pic = np.clip(small(put(bolder(new, k / s), 1)), 0, 1) * 255; m = ndi.binary_dilation(small(put(new_mask, 1)) > .5, iterations=1) | ndi.binary_dilation(small(old_mask) > .5, iterations=1)      # where the old head stuck out, such as over the neck, the new drawing goes on
    m = ndi.binary_fill_holes(ndi.binary_closing(np.pad(m, 4), iterations=3))[4:-4, 4:-4]; a = base.copy(); S = np.s_[box[1]:box[3], box[0]:box[2]]; w = ndi.gaussian_filter(m.astype(float), .6); a[S] = pic * w + a[S] * (1 - w); return a, q, s


def redraw(J, model, part, im, t, todo, redo):
    """im with every head in todo set in; t is the name of the try. The enlarged heads are shared by all tries, only the place of the old head is looked for in each"""
    a = np.asarray(im.convert('L'), float); rows = []
    for f in todo:
        name, use = f'face_{f["name"]}', f.get('use', 1); box, cut, N = place(J, f['at'], im.size); n = f'{name}_s{use}'; what = f.get('part') or HEAD.format(who=f['who']); seeds = f.get('seeds', [1, 2])
        photo = J.photo.resize((N, N), Image.LANCZOS, box=cut); missing = [s for s in sorted({*seeds, use}) if redo or not os.path.exists(J.p(f'{name}_s{s}.png'))]
        if missing: model(J, name, (N, N), missing, ' '.join(WORDS.format(who=f['who'], looks=f.get('looks', '')).split()), photo)
        new = Image.open(J.p(n + '.png')).convert('L'); old = im.crop(box).resize((N, N), Image.LANCZOS); masks = []
        for pic, g, again in ((new, n + '_head', use in missing), (old, f'{name}_head_{t}', redo)):
            if again or not os.path.exists(J.p(g + '.png')):
                model(J, g + '_green', (N, N), [1], part.format(what, ''), pic); m = middle(Image.open(J.p(g + '_green_s1.png')), pic)
                if m is None: print(f'{f["name"]}: no head was found in {g}_green_s1.png; say "who" more plainly, or paint {g}.png yourself (white is the head)', flush=True); break
                Image.fromarray((m * 255).astype('uint8')).save(J.p(g + '.png'))
            masks.append(np.asarray(Image.open(J.p(g + '.png')).convert('L').resize((N, N))) > 127)
        if len(masks) < 2: continue
        before = Image.fromarray(a[box[1]:box[3], box[0]:box[2]].astype('uint8')); a, q, s = setin(a, np.asarray(new, float) / 255, *masks, box); after = Image.fromarray(a[box[1]:box[3], box[0]:box[2]].clip(0, 255).astype('uint8'))
        print(f'{f["name"]}: ' + (f'set in at {s:.2f} times its size, outlines match {q:.0%}' if q >= GOOD else f'NOT set in, the outlines match only {q:.0%}. Look at {n}_head.png and {name}_head_{t}.png; paint the wrong one right (white is the head), or list two heads that touch as one face'), flush=True); rows.append([photo] + [Image.open(J.p(f'{name}_s{v}.png')).convert('L') for v in sorted({*seeds, use})] + [before, after])
    return Image.fromarray(a.clip(0, 255).astype('uint8')), rows
