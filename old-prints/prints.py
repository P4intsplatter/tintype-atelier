"""prints.py: turns a real old engraving into an antique photograph, in enlarged pieces.
  python prints.py new FOLDER PICTURE       starts a job: copies the picture, writes job.json and grid.png (the print with coordinates, for choosing pieces)
  python prints.py whole FOLDER             the whole print as a photograph, once per seed: whole_s1.png ...
  python prints.py pieces FOLDER [NAME ...] each piece enlarged to a full-size photograph, once per seed: NAME_s1.png ...
  python prints.py look FOLDER              look.png: every try beside the drawing it came from
  python prints.py join FOLDER              fits the chosen tries onto the print and joins them at double size: photo.png and before_and_after.png
  python prints.py age FOLDER               the joined photograph as a badly kept old plate: aged.png, and aged_faces.png with every face before and after
"whole" and "pieces" skip what is already there; --redo makes it again, --used makes only the tries that "join" names.

job.json:
  "picture", "crop" [x0, y0, x1, y1]   the scan, and the part of it to use, without the paper margin (in the scan's own pixels)
  "title"                              written above the print in before_and_after.png
  "scene", "seeds"                     what the whole picture shows, in words; which tries to make
  "subject"                            "still-life" for objects without people or sky; its wording is in wording_still-life.txt. Without it: the usual wording, for people and places
  "pieces" {name: {"box", "text"}}     box: [x0, y0, x1, y1] as on grid.png. "seeds" is optional. "drawing": another picture to cut from, such as a retouched print, the size of plate.png
  "base"                               the whole-picture try that everything else is laid on, such as "whole_s2"
  "join" [{"use": "tower_s2"}, ...]    laid on in this order. "area": outlines [[[x, y], ...], ...] of what to take, as on grid.png (without it: the whole piece). "soft": width of the edge, 10 if not given.
                                       "grow" [1.1, x, y]: that part 1.1 times larger, measured from the point x, y
                                       "low": the light of this part follows the picture under it, so that no edge shows; 50 suits most, smaller follows more closely (30 for a face).
                                       "match": how much of the light is taken over, 0 to 1 (1 if not given with "low", otherwise .6)
  "low"                                the same for every entry of "join" that has none of its own and no "grow" (an enlarged part no longer covers what lies under it, and its rim would fade); 0 turns it off; new jobs start with 50. Without any "low", one change of light is made for the whole try
  "fit"                                "pieces": the pictures are moved and stretched to match the drawing only when "join" has entries; a base on its own is used exactly as it came. New jobs start with this. Without it: always
  "trim" [left, top, right, bottom]    cut off the joined photograph, in its own (double-size) pixels; [8, 8, 8, 16] if not given
  "age" {...}                          for the command age; everything in it can be left out. Places and sizes as on grid.png:
      "faces", "hands" [[x, y], ...]   where the damage thins out; a third number is the radius (68 and 50 if not given). The faces also get more contrast: "clear", .5 if not given, 0 for none
      "stains"                         how many water stains (0 for none, 4 if not given), or [[x, y, radius, strength 0 to 1], ...]
      "scratches"                      how many long scratches (5 if not given), or [[x, y, direction in degrees (0 right, 90 down), length, strength 0 to 1, width in pixels], ...]
      "darken" [[x, y, w, h], ...]     round thin pale things, such as a rope against the sky, that would drown
      "seed", "from"                   other damage; another picture than joined.png, such as one you retouched (its top left corner must be the same)"""
import hashlib, json, math, os, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps
from scipy import ndimage as ndi
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); sys.path.insert(0, os.path.join(ROOT, 'antique-photo')); import photo as A
SIZE = 1120 * 1440      # pixels in one model picture; more does not fit on an 8 GB card
SMALL = 'Faces are small, soft and slightly blurred by the long exposure.'      # right for the towns, wrong for the big faces of a print
FACES = dict(whole='Real human faces with natural proportions, slightly softened by the long exposure.', piece='Real human faces with natural proportions, natural skin with small wrinkles, slightly softened by the long exposure. Clothes of matte rough wool and linen.')
SUBJECTS = {'still-life': os.path.join(HERE, 'wording_still-life.txt')}      # a job without "subject" keeps the wording of the towns, so older jobs give the same pictures as before
font = lambda s: ImageFont.truetype('arial.ttf', s)


def fitting(w, h):
    """the model's picture size for this shape: about SIZE pixels, sides in steps of 32"""
    k = math.sqrt(SIZE * w / h); return max(256, round(k / 32) * 32), max(256, round(SIZE / k / 32) * 32)


class Job:
    def __init__(s, folder):
        s.dir = os.path.abspath(folder); f = s.p('job.json')
        if not os.path.exists(f): sys.exit(f'no job.json in {s.dir}; start with: prints.py new FOLDER PICTURE')
        s.j = json.load(open(f, encoding='utf-8-sig')); s.pieces = s.j.get('pieces', {})
        if 'subject' in s.j and s.j['subject'] not in SUBJECTS: sys.exit(f'job.json: unknown "subject" {s.j["subject"]!r}; there is: ' + ', '.join(SUBJECTS) + ' (leave the line out for people and places)')
        if s.j.get('fit', 'pieces') != 'pieces': sys.exit(f'job.json: unknown "fit" {s.j["fit"]!r}; it can only be "pieces", or left out')
        im = Image.open(s.p(s.j['picture'])).convert('L').crop(s.j['crop']); s.size = fitting(*im.size); s.plate = im.resize(s.size, Image.LANCZOS)
        for n, q in s.pieces.items():
            b = q['box']
            if not (0 <= b[0] < b[2] <= s.size[0] and 0 <= b[1] < b[3] <= s.size[1]): sys.exit(f'{n}: the box must lie inside 0, 0, {s.size[0]}, {s.size[1]}')

    def p(s, *n): return os.path.join(s.dir, *n)
    def box(s, n): return s.pieces[n]['box'] if n != 'whole' else [0, 0, *s.size]
    def seeds(s, n): return s.pieces.get(n, {}).get('seeds', s.j.get('seeds', [1, 2]))

    def drawing(s, n):
        """what the model gets to see for this piece"""
        d = s.pieces.get(n, {}).get('drawing'); im = Image.open(s.p(d)).convert('L') if d else s.plate
        if im.size != s.size: sys.exit(f'{d} must be {s.size[0]} x {s.size[1]}, the size of plate.png')
        b = s.box(n); return im.crop(b).resize(fitting(b[2] - b[0], b[3] - b[1]), Image.LANCZOS) if n != 'whole' else im

    def words(s, n):
        if 'subject' in s.j:
            t = open(SUBJECTS[s.j['subject']], encoding='utf-8').read(); x = s.pieces[n].get('text', '') if n != 'whole' else s.j.get('scene', ''); assert 'Real photographic surfaces' in t
            return ' '.join(t.replace('Real photographic surfaces', x + ' Real photographic surfaces').split())
        t = open(os.path.join(ROOT, 'antique-photo', 'wording.txt'), encoding='utf-8').read(); x = s.pieces[n].get('text', '') if n != 'whole' else s.j.get('scene', ''); assert SMALL in t and 'Real photographic surfaces' in t
        return ' '.join(t.replace(SMALL, FACES['whole' if n == 'whole' else 'piece']).replace('Real photographic surfaces', x + ' Real photographic surfaces').split())


def split(t):
    n, _, s = t.rpartition('_s')
    if not n or not s.isdigit(): sys.exit(f'"{t}" is not the name of a try; it should look like tower_s2')
    return n, int(s)


def render(J, names, redo, used):
    want = {}
    for t in [J.j.get('base', '')] + [q['use'] for q in J.j.get('join', [])] if used else []: n, s = split(t); want.setdefault(n, set()).add(s)
    for n in names:
        if n != 'whole' and n not in J.pieces: sys.exit(f'no piece "{n}" in job.json; there are: ' + ', '.join(J.pieces))
        todo = [s for s in sorted(want.get(n, []) if used else J.seeds(n)) if redo or not os.path.exists(J.p(f'{n}_s{s}.png'))]
        if not todo: print(n, 'nothing to do'); continue
        im = J.drawing(n); im.save(J.p(f'{n}_drawing.png')); open(J.p(f'{n}_words.txt'), 'w', encoding='utf-8').write(J.words(n))
        while todo:
            c = next((k for k in range(1, len(todo)) if todo[k] != todo[0] + k), len(todo)); A.take()      # seeds that follow each other share one start of the model
            try: r = A.reink.draw(J.p(n), *im.size, todo[0], c, J.words(n), [J.p(f'{n}_drawing.png')])[1]
            finally: A.drop(os.getpid())
            print(n, 'seed', *todo[:c], r, flush=True)
            if not all(os.path.exists(J.p(f'{n}_s{s}.png')) for s in todo[:c]): sys.exit(f'{n}: the picture was not made')
            todo = todo[c:]


def look(J, h=560):
    rows = []
    for n in ['whole', *J.pieces]:
        q = [('the drawing', J.drawing(n))] + [(f'{n}_s{s}', Image.open(J.p(f'{n}_s{s}.png'))) for s in J.seeds(n) if os.path.exists(J.p(f'{n}_s{s}.png'))]
        if len(q) > 1: rows.append([(t, im.convert('RGB').resize((round(im.width * h / im.height), h), Image.LANCZOS)) for t, im in q])
    if not rows: sys.exit('nothing to look at yet; run whole or pieces first')
    S = Image.new('RGB', (max(sum(im.width + 8 for _, im in r) for r in rows), len(rows) * (h + 34)), 'white'); d = ImageDraw.Draw(S)
    for i, r in enumerate(rows):
        x = 0
        for t, im in r: d.text((x + 4, i * (h + 34) + 4), t, fill='black', font=font(20)); S.paste(im, (x, i * (h + 34) + 30)); x += im.width + 8
    S.save(J.p('look.png')); print(J.p('look.png'))


def edges(im): a = ndi.gaussian_filter(np.asarray(im, float), 3); return np.hypot(ndi.sobel(a, 0), ndi.sobel(a, 1))


def fit(ref, im):
    """the slide and stretch (affine) from the drawing to the photograph, from the best match of many blocks; in half-size pixels"""
    w, h = im.width // 2, im.height // 2; P, Q = (edges(x.resize((w, h), Image.LANCZOS)) for x in (ref, im)); S, D, V = [], [], []
    for y in range(20, h - 90, 60):
        for x in range(20, w - 90, 60):
            a = P[y:y + 90, x:x + 90]; a = a - a.mean(); best = (-9, 0, 0)
            if a.std() < 6: continue      # bare ground or sky: nothing to hold on to
            for dy in range(-14, 15, 2):
                for dx in range(-14, 15, 2):
                    b = Q[y + dy:y + dy + 90, x + dx:x + dx + 90]
                    if b.shape == a.shape: b = b - b.mean(); best = max(best, ((a * b).sum() / (np.sqrt((a * a).sum() * (b * b).sum()) + 1e-6), dx, dy))
            if best[0] > .5: S.append((x + 45, y + 45, 1)); D.append((x + 45 + best[1], y + 45 + best[2])); V.append(best[0])
    if len(S) < 6: return np.array([[1., 0, 0], [0, 1, 0]]), len(S), 0.      # too little to measure: leave it where it is
    S, D, V = map(np.array, (S, D, V)); keep = np.ones(len(S), bool)
    for _ in range(4): M = np.linalg.lstsq(S[keep] * V[keep, None], D[keep] * V[keep, None], rcond=None)[0]; e = np.hypot(*(S @ M - D).T); keep = e < max(3, 1.5 * np.median(e))
    return M.T, int(keep.sum()), float(np.median(e[keep])) * 2


def fits(J, ims):
    """fit() for every try, remembered in fits.json until the drawing or the try changes"""
    f = J.p('fits.json'); old = json.load(open(f)) if os.path.exists(f) else {}
    def one(t):
        d = J.drawing(split(t)[0]); k = hashlib.sha256(repr((d.size, ims[t].size)).encode() + d.tobytes() + ims[t].tobytes()).hexdigest()
        if old.get(t, {}).get('of') == k: return old[t]
        M, n, e = fit(d, ims[t]); return dict(of=k, M=M.tolist(), spots=n, left=e)
    with ThreadPoolExecutor(4) as ex: new = dict(zip(ims, ex.map(one, ims)))
    json.dump({**old, **new}, open(f, 'w'), indent=1); return {t: (np.array(q['M']), q['spots'], q['left']) for t, q in new.items()}


def onto(im, M, box, size, grow=(1, 0, 0)):
    """the photograph laid on a sheet twice the size of the plate"""
    z, cx, cy = grow; kx, ky = im.width / 2 / (box[2] - box[0]), im.height / 2 / (box[3] - box[1]); ox, oy = cx * (1 - 1 / z) - box[0], cy * (1 - 1 / z) - box[1]
    return im.transform((2 * size[0], 2 * size[1]), Image.AFFINE, [2 * v for a, b, c in M for v in (a * kx / 2 / z, b * ky / 2 / z, c + a * ox * kx + b * oy * ky)], Image.BICUBIC)


def outline(size, area, soft):
    m = Image.new('L', (2 * size[0], 2 * size[1])); d = ImageDraw.Draw(m)
    for q in area: d.polygon([(2 * x, 2 * y) for x, y in q], fill=255)
    return np.asarray(m.filter(ImageFilter.GaussianBlur(soft)), float) / 255


def near(out, a, m, box, size, s, k, grow=(1, 0, 0)):
    """a laid on out through m, with the broad light (wider than about s) of what lies under it"""
    W, H = size; z, cx, cy = grow; x0, x1 = (2 * (cx + (v - cx) * z) for v in box[::2]); y0, y1 = (2 * (cy + (v - cy) * z) for v in box[1::2]); Y, X = np.mgrid[0:2 * H, 0:2 * W]
    def G(x): x = Image.fromarray(x.astype('float32')).resize((W // 2, H // 2), Image.BOX); return np.asarray(Image.fromarray(ndi.gaussian_filter(np.asarray(x), s / 4)).resize((2 * W, 2 * H), Image.BICUBIC), float)
    known = ((X > x0 + 16) & (X < x1 - 16) & (Y > y0 + 16) & (Y < y1 - 16)).astype(float); d = (G(out * known) - G(a * known)) / (G(known) + 1e-3)      # the light is measured only where the piece has a picture
    m = m * (((X > x0 + 16) | (box[0] <= 0)) & ((X < x1 - 16) | (box[2] >= W)) & ((Y > y0 + 16) | (box[1] <= 0)) & ((Y < y1 - 16) | (box[3] >= H))); return out * (1 - m) + np.clip(a + d * k, 0, 255) * m


def join(J):
    W, H = J.size; todo = [dict(use=J.j['base'])] + J.j.get('join', []); tries = list(dict.fromkeys(q['use'] for q in todo))
    for t in tries:
        if split(t)[0] not in ('whole', *J.pieces): sys.exit(f'no piece "{split(t)[0]}" in job.json')
        if not os.path.exists(J.p(t + '.png')): sys.exit(f'{t}.png is not there yet; run whole or pieces')

    def area(q):
        """the outlines; a side that lies on the edge of the print runs past it, so the soft edge does not fade there"""
        b, s = J.box(split(q['use'])[0]), 2 * q.get('soft', 10); x0, y0, x1, y1 = (b[0] + s if b[0] else -s), (b[1] + s if b[1] else -s), (b[2] - s if b[2] < W else W + s), (b[3] - s if b[3] < H else H + s)
        return q.get('area') or [[[x0, y0], [x1, y0], [x1, y1], [x0, y1]]]
    ims = {t: Image.open(J.p(t + '.png')).convert('L') for t in tries}
    alone = J.j.get('fit') == 'pieces' and not J.j.get('join')      # nothing has to line up with it, and a poor match would only skew it or leave a dark edge
    at = {t: (np.array([[1., 0, 0], [0, 1, 0]]), 0, 0.) for t in tries} if alone else fits(J, ims)
    for t in tries: print(f'{t}: used as it came, not fitted' if alone else f'{t}: fitted on {at[t][1]} spots, {at[t][2]:.1f} px left over')
    lay = lambda q: np.asarray(onto(ims[q['use']], at[q['use']][0], J.box(split(q['use'])[0]), J.size, q.get('grow', (1, 0, 0))), float)
    out = lay(todo[0]); base = out; light = {}; qs = np.linspace(2, 98, 25); low = lambda q: q.get('low', None if 'grow' in q else J.j.get('low'))
    for t in dict.fromkeys(q['use'] for q in todo[1:] if not low(q)):      # one change of light for each try, however many outlines are taken from it
        a = np.concatenate([lay(q)[outline(J.size, area(q), 0) > .5] for q in todo[1:] if q['use'] == t and not low(q)]); b = np.concatenate([base[outline(J.size, area(q), 0) > .5] for q in todo[1:] if q['use'] == t and not low(q)]); light[t] = np.percentile(a, qs), np.percentile(b, qs)
    for q in todo[1:]:
        a = lay(q); m = outline(J.size, area(q), q.get('soft', 10))
        if low(q): out = near(out, a, m, J.box(split(q['use'])[0]), J.size, low(q), q.get('match', 1), q.get('grow', (1, 0, 0))); continue
        k = q.get('match', .6); out = out * (1 - m) + (a * (1 - k) + np.interp(a, *light[q['use']]) * k) * m
    c = trim(J); im = Image.fromarray(np.clip(out, 0, 255).astype('uint8')).crop((c[0], c[1], 2 * W - c[2], 2 * H - c[3])); im.save(J.p('joined.png')); im = ImageOps.colorize(ImageOps.autocontrast(im, cutoff=.3), (32, 20, 12), (236, 220, 192), (150, 121, 92)); im.save(J.p('photo.png'))
    h = 1300; pair = [(J.j.get('title', 'The print'), J.plate.convert('RGB')), ('The same scene as a photograph, made by computer', im)]; pair = [(t, x.resize((round(x.width * h / x.height), h), Image.LANCZOS)) for t, x in pair]
    S = Image.new('RGB', (sum(x.width for _, x in pair) + 12, h + 44), 'white'); d = ImageDraw.Draw(S); x0 = 0
    for t, x in pair: S.paste(x, (x0, 44)); d.text((x0 + 6, 8), t, fill='black', font=font(26)); x0 += x.width + 12
    S.save(J.p('before_and_after.png')); print(J.p('photo.png'), im.size)


def trim(J): return J.j.get('trim', [8, 8, 8, 16])


def age(J):
    import aging
    C = J.j.get('age', {}); n = C.get('from', 'joined.png'); c = trim(J); at = lambda x, y: (2 * x - c[0], 2 * y - c[1])
    if not os.path.exists(J.p(n)): sys.exit(f'{n} is not there yet; run join')
    im = Image.open(J.p(n)).convert('L'); out = aging.age(im, C, at); out.save(J.p('aged.png')); print(J.p('aged.png'), out.size)
    if not C.get('faces'): print('no "faces" in "age": the damage may fall on them'); return
    S = Image.new('RGB', (min(len(C['faces']), 3) * 808, -(-len(C['faces']) // 3) * 408), 'white')      # aging can wash out a face, so each one is shown before and after
    for i, (x, y, *r) in enumerate(C['faces']):
        x, y = at(x, y); r = 2.2 * (r[0] if r else 68); b = [round(v) for v in (x - r, y - r, x + r, y + r)]
        for k, p in enumerate((im.convert('RGB'), out)): S.paste(p.crop(b).resize((398, 398), Image.LANCZOS), (i % 3 * 808 + k * 400, i // 3 * 408))
    S.save(J.p('aged_faces.png')); print(J.p('aged_faces.png'))


def grid(J):
    g = Image.blend(J.plate.convert('RGB'), Image.new('RGB', J.size, 'white'), .35); d = ImageDraw.Draw(g)
    for v in range(0, J.size[0], 100): d.line([(v, 0), (v, J.size[1])], fill=(200, 40, 40), width=1); d.text((v + 3, 2), str(v), fill=(200, 0, 0), font=font(18))
    for v in range(100, J.size[1], 100): d.line([(0, v), (J.size[0], v)], fill=(200, 40, 40), width=1); d.text((3, v + 2), str(v), fill=(200, 0, 0), font=font(18))
    for n, q in J.pieces.items(): d.rectangle(q['box'], outline=(20, 60, 200), width=3); d.text((q['box'][0] + 8, q['box'][1] + 22), n, fill=(20, 60, 200), font=font(24))
    g.save(J.p('grid.png')); J.plate.save(J.p('plate.png')); print(f'the print is {J.size[0]} x {J.size[1]} here; see {J.p("grid.png")}')


def new(folder, picture):
    f = os.path.join(folder, 'job.json')
    if os.path.exists(f): sys.exit(f'{f} is already there')
    os.makedirs(folder, exist_ok=True); n = 'original' + os.path.splitext(picture)[1].lower(); im = Image.open(picture); im.load()
    with open(picture, 'rb') as a, open(os.path.join(folder, n), 'wb') as b: b.write(a.read())
    json.dump(dict(title='Title, artist, year', picture=n, crop=[0, 0, *im.size], scene='The place is ... about 1600 and everybody wears the clothes of that time, exactly as drawn. ...', seeds=[1, 2], pieces={}, base='whole_s1', low=50, fit='pieces', join=[], age={}), open(f, 'w', encoding='utf-8'), indent=1); grid(Job(folder))


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]; redo, used = '--redo' in sys.argv, '--used' in sys.argv
    if len(a) < 2 or a[0] not in ('new', 'whole', 'pieces', 'look', 'join', 'age', 'grid') or (a[0] == 'new' and len(a) != 3): sys.exit(__doc__)
    if a[0] == 'new': new(a[1], a[2]); sys.exit()
    J = Job(a[1])
    if a[0] == 'whole': render(J, ['whole'], redo, used)
    elif a[0] == 'pieces': render(J, a[2:] or list(J.pieces), redo, used)
    else: dict(look=look, join=join, age=age, grid=grid)[a[0]](J)
