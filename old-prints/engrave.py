"""engrave.py: the other way round: turns a photograph, such as one made with prints.py, into a finely cut line engraving.
  python engrave.py new FOLDER PICTURE KIND   starts a job: copies the picture and writes engrave.json. KIND is portrait (a person with bare skin to be seen) or still-life
  python engrave.py draw FOLDER               the engraving, once per seed: engraved_s1.png ..., and engraved_look.png with every try beside the photograph
  python engrave.py wear FOLDER [SEED ...]    the engraving as if cut and printed by hand, at double size: worn_s1.png ..., and worn_look.png with each one before and after. Without a SEED: every try. Needs no graphics card
"draw" skips what is already there; --redo makes it again (after a change in engrave.json, for instance). "wear" always makes it again.

engrave.json, every text in whole sentences unless it says otherwise:
  "kind", "picture", "seeds"     portrait or still-life; the photograph; which tries to make
  "subject"                      how each thing in front is shaded: light or dark, which way its lines run, what stays bare paper
  "background" [what, reach]     two halves of a sentence about the part that gets even ruled lines: ["The whole wall behind", "from the left edge of the picture to the right edge, and from the top edge down to the table"]
  "ground"                       what the subject stands on, and anything else; may be empty
  "empty"                        what must stay empty, as half a sentence, such as "the empty sky stays empty, without clouds"; may be left out
  "wear" {...}                   for the command wear; everything in it can be left out. Strengths, 1 if not given, 0 for none, 2 for twice as much:
      "lines"                    how far the lines wander, swell and break
      "ink"                      uneven ink, and tiny unprinted specks in the darks
      "paper"                    the warm, slightly uneven paper; 0 for plain white
      "seed"                     a whole number: other flaws, equally strong
  for portraits also:
  "person" [who, whose]          ["The man", "His"]
  "skin"                         "fair, light skin", or whatever it is in the photograph

Portraits: lines that suit cloth and stone look like wrinkles on a face. So the picture is drawn twice, full_s1.png with lines everywhere and skin_s1.png with few on the skin, and only the skin is taken from the second.
Where the skin is comes from flesh_mask.png, which the model makes from the photograph. If it is wrong, paint it right by hand (white is skin) and delete the engraved_s... pictures: "draw" then makes only those again. --redo keeps the mask too; delete it for a new one."""
import json, os, sys
import prints as P      # first: it moves into the project's own Python
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as ndi
KINDS = {k: os.path.join(P.HERE, f'wording_engraving_{k}.txt') for k in ('portrait', 'still-life')}
LARGER = 1.5      # drawn this much larger than usual, for thinner lines: the most that was tried on an 8 GB card
SKIN = dict(full='{1} whole face and both hands are engraved with fine, thin, pale parallel curved lines, wrapping round the forehead, cheeks, nose, jaw and fingers. White paper shows between all the lines, and only the brightest spots of the forehead, nose and cheek are left bare.',
            skin='{1} face and hands are modelled with fine, thin, widely spaced curved lines that follow the round of the cheek, brow, nose, chin and fingers: open white paper on the lit side, closer lines on the shaded side, under the brow and under the cheekbone.')
GREEN = 'Keep this grey photograph exactly as it is, and paint only the bare skin in flat bright pure green: the whole face with the forehead, cheeks, nose, chin and throat, and both hands with the wrists. The hair, collar, shirt, cuffs, all clothes, everything that is held or worn and everything else stay grey, with no green at all.'


class Job:
    def __init__(s, folder):
        s.dir = os.path.abspath(folder); f = s.p('engrave.json')
        if not os.path.exists(f): sys.exit(f'no engrave.json in {s.dir}; start with: engrave.py new FOLDER PICTURE KIND')
        s.j = json.load(open(f, encoding='utf-8-sig')); need = ['kind', 'picture', 'seeds', 'subject', 'background'] + ['person', 'skin'] * (s.j.get('kind') == 'portrait')
        if s.j.get('kind') not in KINDS: sys.exit(f'engrave.json: unknown "kind" {s.j.get("kind")!r}; there is: ' + ', '.join(KINDS))
        for k in need:
            if not s.j.get(k): sys.exit(f'engrave.json: "{k}" is missing or empty')
            if '...' in json.dumps(s.j[k]): sys.exit(f'engrave.json: fill in "{k}" first')
        for k in ('background', 'person'):
            if k in need and not (isinstance(s.j[k], list) and len(s.j[k]) == 2): sys.exit(f'engrave.json: "{k}" must be a list of two texts')
        w = s.j.get('wear', {})
        if not isinstance(w, dict) or set(w) - {'lines', 'ink', 'paper', 'seed'}: sys.exit('engrave.json: "wear" can only hold "lines", "ink", "paper" and "seed"')
        if not all(type(v) in (int, float) and 0 <= v <= 3 for k, v in w.items() if k != 'seed'): sys.exit('engrave.json: the strengths in "wear" are numbers from 0 to 3')
        if type(w.get('seed', 0)) is not int or w.get('seed', 0) < 0: sys.exit('engrave.json: "seed" in "wear" must be a whole number, 0 or more')
        s.photo = ImageOps.exif_transpose(Image.open(s.p(s.j['picture']))).convert('L'); s.small = P.fitting(*s.photo.size); s.size = tuple(round(v * LARGER / 32) * 32 for v in s.small)

    def p(s, *n): return os.path.join(s.dir, *n)

    def words(s, way):
        j = s.j; skin = f'{j["person"][0]} has {j["skin"].rstrip(".")}. ' + SKIN[way].format(*j['person']) if j['kind'] == 'portrait' else ''
        t = open(KINDS[j['kind']], encoding='utf-8').read().format(empty=': ' + j['empty'].rstrip('.') if j.get('empty') else '', skin=skin, subject=j['subject'], what=j['background'][0], reach=j['background'][1].rstrip('.'), ground=j.get('ground', ''))
        return ' '.join(t.split())


def model(J, name, size, seeds, text):
    """one picture for each seed, from the photograph in the same size"""
    ref = J.p(f'photo_{size[0]}x{size[1]}.png'); J.photo.resize(size, Image.LANCZOS).save(ref); open(J.p(f'{name}_words.txt'), 'w', encoding='utf-8').write(text); todo = list(seeds)
    while todo:
        c = next((k for k in range(1, len(todo)) if todo[k] != todo[0] + k), len(todo)); P.A.take()      # seeds that follow each other share one start of the model
        try: r = P.A.reink.draw(J.p(name), *size, todo[0], c, text, [ref])[1]
        finally: P.A.drop(os.getpid())
        print(name, 'seed', *todo[:c], r, flush=True)
        if not all(os.path.exists(J.p(f'{name}_s{s}.png')) for s in todo[:c]): sys.exit(f'{name}: the picture was not made')
        todo = todo[c:]


def flesh(J):
    """flesh_mask.png: the model paints the skin green in a grey picture, where nothing else can be green"""
    if os.path.exists(J.p('flesh_mask.png')): return
    model(J, 'flesh', J.small, [1], GREEN); a = np.asarray(Image.open(J.p('flesh_s1.png')).convert('RGB'), float); m = (a[..., 1] - a[..., 0] > 120) & (a[..., 1] > 190)      # the second test leaves out hair, which takes on a little green
    at, n = ndi.label(ndi.binary_opening(m)); v = ndi.sum(at > 0, at, range(1, n + 1)); big = [i + 1 for i in range(n) if v[i] > max(600, .1 * max(v))]      # without crumbs; a shine on the hair that touches the forehead stays, and does no harm that shows
    m = ndi.binary_fill_holes(ndi.binary_closing(np.isin(at, big), iterations=5))
    if not big: sys.exit('no skin was found in the photograph. Paint flesh_mask.png yourself (white is skin), or use the kind still-life')
    Image.fromarray((m * 255).astype('uint8')).save(J.p('flesh_mask.png')); print(f'flesh_mask.png: {len(big)} parts, {m.mean():.1%} of the picture; look at it', flush=True)


def clean(a):
    """black ink on white paper: the faint wash between the lines goes, measured against the paper round it so that the palest lines stay; then the model's ragged rim is cut off"""
    paper = ndi.gaussian_filter(ndi.percentile_filter(ndi.maximum_filter(a, 5)[::4, ::4], 60, 13), 5).repeat(4, 0).repeat(4, 1)[:a.shape[0], :a.shape[1]]
    a = np.clip((a / np.maximum(paper, 165) - .05) / .92, 0, 1) ** 1.25 * 255; return Image.fromarray(a[9:-21, 9:-9].astype('uint8'))


def draw(J, redo):
    there = lambda n, s: os.path.exists(J.p(f'{n}_s{s}.png')); ways = ['full', 'skin'] if J.j['kind'] == 'portrait' else ['full']; fresh = set()
    if 'skin' in ways: flesh(J)
    for n in ways:
        todo = [s for s in sorted(set(J.j['seeds'])) if redo or not there(n, s)]; fresh |= set(todo)
        if todo: model(J, n, J.size, todo, J.words(n))
    for s in J.j['seeds']:
        if there('engraved', s) and s not in fresh: print(f'engraved_s{s}.png nothing to do'); continue
        a = np.asarray(Image.open(J.p(f'full_s{s}.png')).convert('L'), float)
        if 'skin' in ways:
            m = Image.open(J.p('flesh_mask.png')).convert('L').resize(a.shape[::-1], Image.LANCZOS); m = np.clip(ndi.gaussian_filter(np.asarray(m, float) / 255, 2), 0, 1)
            a = np.asarray(Image.open(J.p(f'skin_s{s}.png')).convert('L'), float) * m + a * (1 - m)
        clean(a).save(J.p(f'engraved_s{s}.png')); print(J.p(f'engraved_s{s}.png'))
    look(J, 'engraved_look.png', [('the photograph', J.photo)] + [(f'engraved_s{s}', Image.open(J.p(f'engraved_s{s}.png'))) for s in J.j['seeds']])


def look(J, name, q, h=1100):
    """pictures side by side, with their names"""
    q = [(t, x.convert('RGB').resize((round(x.width * h / x.height), h), Image.LANCZOS)) for t, x in q]; S = Image.new('RGB', (sum(x.width + 8 for _, x in q), h + 34), 'white'); d = ImageDraw.Draw(S); x0 = 0
    for t, x in q: d.text((x0 + 4, 4), t, fill='black', font=P.font(20)); S.paste(x, (x0, 30)); x0 += x.width + 8
    S.save(J.p(name)); print(J.p(name))


def wear(J, seeds):
    import printwear; q = []
    for s in seeds:
        if not os.path.exists(J.p(f'engraved_s{s}.png')): sys.exit(f'engraved_s{s}.png is not there yet; run draw')
    for s in seeds: a = Image.open(J.p(f'engraved_s{s}.png')); b = printwear.wear(a, J.j.get('wear', {})); b.save(J.p(f'worn_s{s}.png')); print(J.p(f'worn_s{s}.png'), b.size, flush=True); q += [(f'engraved_s{s}', a), (f'worn_s{s}', b)]
    look(J, 'worn_look.png', q)


def new(folder, picture, kind):
    f = os.path.join(folder, 'engrave.json'); n = 'to_engrave' + os.path.splitext(picture)[1].lower()
    if kind not in KINDS: sys.exit(f'unknown kind {kind!r}; there is: ' + ', '.join(KINDS))
    if os.path.exists(f): sys.exit(f'{f} is already there')
    Image.open(picture).load(); os.makedirs(folder, exist_ok=True)
    with open(picture, 'rb') as a: b = a.read()
    with open(os.path.join(folder, n), 'wb') as a: a.write(b)
    j = dict(kind=kind, picture=n, seeds=[1, 2], subject='The ... is dark, closely hatched, with the folds in white lines. ...', background=['The whole wall behind', 'from the left edge of the picture to the right edge, and from the top edge down to the ...'], ground='')
    if kind == 'portrait': j.update(person=['The man', 'His'], skin='... skin')
    json.dump(j, open(f, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(f'now fill in {f}')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) == 4 and a[0] == 'new': new(*a[1:])
    elif len(a) == 2 and a[0] == 'draw': draw(Job(a[1]), '--redo' in sys.argv)
    elif len(a) >= 2 and a[0] == 'wear' and all(x.isdigit() for x in a[2:]): J = Job(a[1]); wear(J, list(dict.fromkeys(map(int, a[2:]))) or J.j['seeds'])
    else: sys.exit(__doc__)
