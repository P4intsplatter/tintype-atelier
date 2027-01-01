"""engrave.py: the other way round: turns a photograph, such as one made with prints.py, into a finely cut line engraving.
  python engrave.py new FOLDER PICTURE        starts a job: copies the picture and writes engrave.json. Nothing has to be filled in; go on with draw
  python engrave.py new FOLDER PICTURE KIND   the same with longer wording, to be filled in by hand. KIND is portrait (a person with bare skin to be seen), still-life, or scene (several people, buildings, a street)
  python engrave.py draw FOLDER               the engraving, once per seed: engraved_s1.png ..., and engraved_look.png with every try beside the photograph
  python engrave.py clay FOLDER               recommended for the three kinds, not for jobs without one: the photograph as a smooth, untextured clay model, once per seed: clay_s1.png ..., and clay_look.png
  python engrave.py draw FOLDER --clay        the engraving from the clay instead: engraved_clay_s1.png ..., and engraved_clay_look.png. Fewer, thicker locks of hair, broader folds, no reflections
  python engrave.py merge FOLDER              optional: one engraving with parts from others, such as the man from the clay and everything else from the photograph: engraved_merged.png, and merged_look.png
  python engrave.py faces FOLDER [TRY ...]    optional, for small faces: each one listed under "faces" is redrawn enlarged from the photograph and set back: engraved_s1_faces.png ..., and faces_look.png. Without "faces" it only draws faces_grid.png, the photograph with coordinates. TRY as for wear
  python engrave.py marks FOLDER [TRY ...]    optional, for small lettering on a fairly plain surface, such as a date cut into a stone: the strokes listed under "marks" are lifted from the photograph as they are, never written anew: engraved_s1_marks.png ..., and marks_look.png. Run it after "faces". TRY as for wear. Needs no graphics card
  python engrave.py wear FOLDER [TRY ...]     the engraving as if cut and printed by hand, at double size: worn_s1.png ..., and worn_look.png with each one before and after. TRY is a seed, clay_s1, merged, or one of these with its faces redrawn, such as s1_faces or merged_faces, each also with _marks at the end; without one: every try from the photograph. Needs no graphics card
"clay", "draw" and the masks of "merge" skip what is already there; --redo makes it again (after a change in engrave.json, for instance; after new clay also for what follows from it). "wear" and the joining in "merge" are always made again.

engrave.json, every text in whole sentences unless it says otherwise:
  "kind", "picture", "seeds"     any, portrait, still-life or scene; the photograph; which tries to make
  "note"                         only for the kind any, and may be left out: one or two sentences about what came out wrong, such as "The walls of the room are light grey, covered with fine level lines." The kind any uses none of the texts below, from "subject" to "empty"
  "subject"                      how each thing in front is shaded: light or dark, which way its lines run, what stays bare paper
  "background" [what, reach]     two halves of a sentence about the part that gets even ruled lines: ["The whole wall behind", "from the left edge of the picture to the right edge, and from the top edge down to the table"]
                                 not used for a scene, which has "buildings" instead
  "ground"                       what the subject stands on, and anything else; may be empty
  "empty"                        what must stay empty, as half a sentence, such as "the empty sky stays empty, without clouds"; may be left out
  "wear" {...}                   for the command wear; everything in it can be left out. Strengths, 1 if not given, 0 for none, 2 for twice as much:
      "lines"                    how far the lines wander, swell and break
      "ink"                      uneven ink, and tiny unprinted specks in the darks
      "paper"                    the warm, slightly uneven paper; 0 for plain white
      "seed"                     a whole number: other flaws, equally strong
  "clay" {...}                   for clay and draw --clay; new jobs start with wording that suits their kind, and everything in it can be left out:
      "shapes"                   how things are sculpted, such as "The hair is a few large, thick, smooth locks."
      "shading"                  put before "subject" for draw --clay. Clay is grey all over, so say here what is dark and what is light
      "seeds", "use"             which clay tries to make, [1] if not given; the one to engrave, 1 if not given
  "merge" {...}                  for merge:
      "base"                     the try that gives everything else, such as "s1"
      "parts" [{...}, ...]       put in one after another, each with "name" (one word), "from" (a try, such as "clay_s1") and "what": the thing, a colon, and all that belongs to it ("the whole seated man: his hair, face, hands, clothes and shoes"). "without" can name what touches it and must stay as it is in the base ("the hat beside him on the bench")
  "faces" [{...}, ...]           for the command faces, one for each face, each with
      "name", "at"               one word; [x, y, height]: the middle of the head and its height with hair or hat, in pixels as on faces_grid.png
      "who", "looks"             "the bearded man in the hooded cap"; "He looks to the left." The second may be left out
      "seeds", "use"             which drawings of the face to make, [1, 2] if not given; the one to set in, 1 if not given
      "part"                     what to cut out, if it is not simply the head, such as "only the head of the baby and the small hand in front of it"
  "marks" [{...}, ...]           for the command marks, one for each group of marks, each with
      "name", "in"               one word; [left, top, right, bottom]: a box round the marks with a little room, in pixels of the photograph
      "strength"                 how much of their ink they keep, from 0.2 to 1; 0.75 if not given. Less is fainter and more broken
  for portraits also:
  "person" [who, whose]          ["The man", "His"]
  "skin"                         "fair, light skin", or whatever it is in the photograph
  for a scene instead of "background" and "person":
  "buildings"                    walls, columns, towers and what is behind the people: light or dark, which way the lines run
  "walls" [what, strength]       may be left out: ["every stone and brick wall, the column and the arch", 1]. The model leaves pale walls blank whatever it is told, so level lines are ruled over them afterwards, as dark as in the photograph; 0.5 for half of that. walls_mask_s1.png shows where (white); paint it right by hand if needed and delete engraved_s1.png
  "skin"                         as above, for everybody; leave it out if no face is big enough to matter, and the picture is drawn only once

Portraits: lines that suit cloth and stone look like wrinkles on a face. So the picture is drawn twice, full_s1.png with lines everywhere and skin_s1.png with few on the skin, and only the skin is taken from the second.
Where the skin is comes from flesh_mask.png, which the model makes from the photograph. If it is wrong, paint it right by hand (white is skin) and delete the engraved_s... pictures: "draw" then makes only those again. --redo keeps the mask too; delete it for a new one.
The parts of "merge" are found the same way, in each engraving: NAME_mask_s1.png, NAME_mask_clay_s1.png, and NAME_without_mask_... for what stays out. They can be painted right by hand too; then run "merge" again, without --redo. After a change of "what" or "without", or new engravings, use --redo."""
import json, os, re, sys
import prints as P      # first: it moves into the project's own Python
import numpy as np
from PIL import Image, ImageDraw, ImageOps
from scipy import ndimage as ndi
KINDS = {k: os.path.join(P.HERE, f'wording_engraving_{k}.txt') for k in ('any', 'portrait', 'still-life', 'scene')}
LARGER = 1.5      # drawn this much larger than usual, for thinner lines: the most that was tried on an 8 GB card
SKIN = dict(full='{1} whole face and both hands are engraved with fine, thin, pale parallel curved lines, wrapping round the forehead, cheeks, nose, jaw and fingers. White paper shows between all the lines, and only the brightest spots of the forehead, nose and cheek are left bare.',
            skin='{1} face and hands are modelled with fine, thin, widely spaced curved lines that follow the round of the cheek, brow, nose, chin and fingers: open white paper on the lit side, closer lines on the shaded side, under the brow and under the cheekbone.')
CROWD = dict(full='The people have {0}. Every face and hand is engraved with fine, thin, pale parallel curved lines that wrap round the forehead, cheeks, nose, jaw and fingers. White paper shows between all the lines, and only the brightest spots are left bare.',
             skin='The people have {0}. Every face and hand, of grown-ups and children alike, is modelled with fine, thin, widely spaced curved lines that follow its round: open white paper on the lit side, closer lines on the shaded side, under the brow and under the cheekbone. Both eyes of every face are clear and look the same way as in the picture. The cheeks of children are smooth.')      # SKIN for a scene
CLAY = 'Turn this photograph into a plain 3D clay render: an untextured sculpted model of the same scene, everything made of the same smooth matte light grey clay, seen from the same place. {} Every surface is smooth and simplified, without grain, pattern, colour, print, gloss or reflections. Soft light from the upper left, soft shadows, plain light grey background.'
SHAPES = {'portrait': ('The hair is sculpted as a few large, thick, smooth locks. The clothes are smooth cloth with a few broad folds. The face and hands are softly and simply modelled.', 'The hair is in a few thick smooth locks, each shaded with long lines that run along the lock.'),
          'still-life': ('Every thing is sculpted in simple, clear, smooth shapes, with the same parts as in the picture.', ''),
          'scene': ('The clothes are smooth cloth with a few broad folds. The hair is sculpted as a few thick, smooth locks. The faces and hands are softly and simply modelled.', '')}      # what "clay" starts with in a new job: shapes, shading
PART = 'Keep this grey picture exactly as it is, and paint {} in flat bright pure green{}. Everything else stays grey, with no green at all.'
GREEN = 'Keep this grey photograph exactly as it is, and paint only the bare skin in flat bright pure green: the whole face with the forehead, cheeks, nose, chin and throat, and both hands with the wrists. The hair, collar, shirt, cuffs, all clothes, everything that is held or worn and everything else stay grey, with no green at all.'

GREENS = 'Keep this grey photograph exactly as it is, and paint only the bare skin of every person in flat bright pure green, the people in front and the people behind, grown-ups and children alike: every face with its ears and neck, every hand. Hair, beards, hats, hoods, all clothes, sleeves, skirts, legs, feet, walls, stones, everything that is held or worn and everything else stay grey, with no green at all.'      # GREEN for a scene


class Job:
    def __init__(s, folder):
        s.dir = os.path.abspath(folder); f = s.p('engrave.json')
        if not os.path.exists(f): sys.exit(f'no engrave.json in {s.dir}; start with: engrave.py new FOLDER PICTURE KIND')
        s.j = json.load(open(f, encoding='utf-8-sig')); scene = s.j.get('kind') == 'scene'; short = s.j.get('kind') == 'any'; need = ['kind', 'picture', 'seeds'] + ['subject', 'buildings' if scene else 'background'] * (not short) + ['person', 'skin'] * (s.j.get('kind') == 'portrait')
        if s.j.get('kind') not in KINDS: sys.exit(f'engrave.json: unknown "kind" {s.j.get("kind")!r}; there is: ' + ', '.join(KINDS))
        for k in need:
            if not s.j.get(k): sys.exit(f'engrave.json: "{k}" is missing or empty')
            if '...' in json.dumps(s.j[k]): sys.exit(f'engrave.json: fill in "{k}" first')
        extra = [k for k in ('subject', 'background', 'buildings', 'ground', 'empty', 'walls', 'skin', 'person') if s.j.get(k)]
        if short and extra: sys.exit(f'engrave.json: the kind any does not use "{extra[0]}"; say it in "note", or choose another kind')
        if not isinstance(s.j.get('note', ''), str) or s.j.get('note') and not short: sys.exit('engrave.json: "note" is a text, and only for the kind any')
        if '...' in str(s.j.get('skin', '')): sys.exit('engrave.json: fill in "skin" first, or take it out')
        s.skin = s.j['kind'] == 'portrait' or scene and bool(s.j.get('skin'))      # drawn a second time for the skin
        for k in ('background', 'person'):
            if k in need and not (isinstance(s.j[k], list) and len(s.j[k]) == 2): sys.exit(f'engrave.json: "{k}" must be a list of two texts')
        w = s.j.get('walls')
        if scene and w and not (isinstance(w, list) and len(w) == 2 and isinstance(w[0], str) and w[0] and type(w[1]) in (int, float) and 0 <= w[1] <= 2): sys.exit('engrave.json: "walls" must be a text and a strength from 0 to 2')
        w = s.j.get('wear', {})
        if not isinstance(w, dict) or set(w) - {'lines', 'ink', 'paper', 'seed'}: sys.exit('engrave.json: "wear" can only hold "lines", "ink", "paper" and "seed"')
        if not all(type(v) in (int, float) and 0 <= v <= 3 for k, v in w.items() if k != 'seed'): sys.exit('engrave.json: the strengths in "wear" are numbers from 0 to 3')
        if type(w.get('seed', 0)) is not int or w.get('seed', 0) < 0: sys.exit('engrave.json: "seed" in "wear" must be a whole number, 0 or more')
        c = s.j.get('clay', {}); whole = lambda v: type(v) is int and v >= 0
        if not isinstance(c, dict) or set(c) - {'shapes', 'shading', 'seeds', 'use'}: sys.exit('engrave.json: "clay" can only hold "shapes", "shading", "seeds" and "use"')
        s.clay = dict(dict(shapes='', shading='', seeds=[1], use=1), **c)
        if not (isinstance(s.clay['seeds'], list) and s.clay['seeds'] and all(map(whole, s.clay['seeds'])) and whole(s.clay['use'])): sys.exit('engrave.json: "seeds" in "clay" must be a list of whole numbers, and "use" one of them')
        for q in s.j.get('faces', []):
            ok = isinstance(q, dict) and not set(q) - {'name', 'at', 'who', 'looks', 'seeds', 'use', 'part'} and re.fullmatch(r'\w+', str(q.get('name', ''))) and q.get('who') and isinstance(q.get('at'), list) and len(q['at']) == 3 and all(type(v) in (int, float) and v > 0 for v in q['at'])
            if not (ok and whole(q.get('use', 1)) and isinstance(q.get('seeds', []), list) and all(map(whole, q.get('seeds', [])))): sys.exit('engrave.json: every face needs "name" (one word), "who" and "at" [x, y, height]; "looks", "part", "seeds" and "use" are optional')
        if len({q['name'] for q in s.j.get('faces', [])}) < len(s.j.get('faces', [])): sys.exit('engrave.json: two faces have the same name')
        num = lambda v: type(v) in (int, float)
        for q in s.j.get('marks', []):
            if not (isinstance(q, dict) and not set(q) - {'name', 'in', 'strength'} and re.fullmatch(r'\w+', str(q.get('name', ''))) and isinstance(q.get('in'), list) and len(q['in']) == 4 and all(map(num, q['in'])) and num(q.get('strength', 1)) and .2 <= q.get('strength', 1) <= 1): sys.exit('engrave.json: everything in "marks" needs "name" (one word) and "in" [left, top, right, bottom]; "strength" (0.2 to 1) is optional')
        if len({q['name'] for q in s.j.get('marks', [])}) < len(s.j.get('marks', [])): sys.exit('engrave.json: two things in "marks" have the same name')
        s.photo = ImageOps.exif_transpose(Image.open(s.p(s.j['picture']))).convert('L'); s.small = P.fitting(*s.photo.size); s.size = tuple(round(v * LARGER / 32) * 32 for v in s.small)
        for q in s.j.get('marks', []):
            b = q['in']
            if not (0 <= b[0] < b[2] <= s.photo.width and 0 <= b[1] < b[3] <= s.photo.height and min(b[2] - b[0], b[3] - b[1]) >= 10): sys.exit(f'engrave.json: "in" of {q["name"]} must be [left, top, right, bottom] inside the photograph, which is {s.photo.width} x {s.photo.height}, and at least 10 wide and high')

    def p(s, *n): return os.path.join(s.dir, *n)

    def source(s, clay):
        """the picture to engrave from"""
        f = s.p(f'clay_s{s.clay["use"]}.png')
        if clay and not os.path.exists(f): sys.exit(f'{os.path.basename(f)} is not there yet; run clay')
        return Image.open(f).convert('L') if clay else s.photo

    def words(s, way, clay=False):
        j = s.j
        if j['kind'] == 'any': return ' '.join(open(KINDS['any'], encoding='utf-8').read().format(note=(s.clay['shading'] + ' ' if clay else '') + j.get('note', '')).split())
        skin = f'{j["person"][0]} has {j["skin"].rstrip(".")}. ' + SKIN[way].format(*j['person']) if j['kind'] == 'portrait' else CROWD[way].format(j['skin'].rstrip('.')) if s.skin else ''
        t = open(KINDS[j['kind']], encoding='utf-8').read().format(empty=': ' + j['empty'].rstrip('.') if j.get('empty') else '', skin=skin, subject=(s.clay['shading'] + ' ' if clay else '') + j['subject'], what=j.get('background', [''])[0], reach=j.get('background', [''])[-1].rstrip('.'), buildings=j.get('buildings', ''), ground=j.get('ground', ''))
        return ' '.join(t.split())


def model(J, name, size, seeds, text, picture=None):
    """one picture for each seed, from the photograph, or another picture, in the same size"""
    ref = J.p(f'photo_{size[0]}x{size[1]}.png'); (picture or J.photo).resize(size, Image.LANCZOS).save(ref); open(J.p(f'{name}_words.txt'), 'w', encoding='utf-8').write(text); todo = list(seeds)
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
    scene = J.j['kind'] == 'scene'; model(J, 'flesh', J.small, [1], GREENS if scene else GREEN); a = np.asarray(Image.open(J.p('flesh_s1.png')).convert('RGB'), float); m = (a[..., 1] - a[..., 0] > 120) & (a[..., 1] > 190)      # the second test leaves out hair, which takes on a little green
    at, n = ndi.label(ndi.binary_opening(m)); v = ndi.sum(at > 0, at, range(1, n + 1)); big = [i + 1 for i in range(n) if v[i] > (250 if scene else max(600, .1 * max(v)))]      # without crumbs; a shine on the hair that touches the forehead stays, and does no harm that shows. In a scene small faces count too
    m = ndi.binary_fill_holes(ndi.binary_closing(np.isin(at, big), iterations=5))
    if not big: sys.exit('no skin was found in the photograph. Paint flesh_mask.png yourself (white is skin), or use the kind still-life')
    Image.fromarray((m * 255).astype('uint8')).save(J.p('flesh_mask.png')); print(f'flesh_mask.png: {len(big)} parts, {m.mean():.1%} of the picture; look at it', flush=True)


def clean(a):
    """black ink on white paper: the faint wash between the lines goes, measured against the paper round it so that the palest lines stay; then the model's ragged rim is cut off"""
    paper = ndi.gaussian_filter(ndi.percentile_filter(ndi.maximum_filter(a, 5)[::4, ::4], 60, 13), 5).repeat(4, 0).repeat(4, 1)[:a.shape[0], :a.shape[1]]
    a = np.clip((a / np.maximum(paper, 165) - .05) / .92, 0, 1) ** 1.25 * 255; return Image.fromarray(a[9:-21, 9:-9].astype('uint8'))


def walls(J, im, t, redo):
    """the cleaned engraving with level lines on the walls. The model finds them in this very engraving, because outlines move a little whenever it draws"""
    import cutmerge, walls as R; what, strength = J.j['walls']; f = J.p(f'walls_mask{t}.png')
    if redo or not os.path.exists(f):
        n = f'walls{t}_green'; model(J, n, J.small, [1], PART.format(what.strip().rstrip('.'), ''), im); g = Image.open(J.p(n + '_s1.png')); m, k = cutmerge.solid(g)
        if not k: sys.exit(f'{os.path.basename(f)}: no walls were found. Say it more plainly in "walls", or paint it yourself (white is wall)')
        Image.fromarray((cutmerge.settle(m, g, im) * 255).astype('uint8')).save(f); print(f'{os.path.basename(f)}: look at it', flush=True)
    m = np.asarray(Image.open(f).convert('L').resize(im.size, Image.LANCZOS)) > 127; W, H = J.size
    return R.rule(im, J.photo.resize(J.size, Image.LANCZOS).crop((9, 9, W - 9, H - 21)), m, strength)      # the same rim as in clean


def sculpt(J, redo):
    todo = [s for s in sorted(set(J.clay['seeds'])) if redo or not os.path.exists(J.p(f'clay_s{s}.png'))]
    if todo: model(J, 'clay', J.small, todo, ' '.join(CLAY.format(J.clay['shapes']).split()))
    else: print('clay: nothing to do')
    look(J, 'clay_look.png', [('the photograph', J.photo)] + [(f'clay_s{s}', Image.open(J.p(f'clay_s{s}.png'))) for s in J.clay['seeds']])


def draw(J, redo, clay=False):
    c = '_clay' * clay; source = J.source(clay); there = lambda n, s: os.path.exists(J.p(f'{n}{c}_s{s}.png')); ways = ['full', 'skin'] if J.skin else ['full']; fresh = set()
    if 'skin' in ways: flesh(J)
    for n in ways:
        todo = [s for s in sorted(set(J.j['seeds'])) if redo or not there(n, s)]; fresh |= set(todo)
        if todo: model(J, n + c, J.size, todo, J.words(n, clay), source)
    for s in J.j['seeds']:
        if there('engraved', s) and s not in fresh: print(f'engraved{c}_s{s}.png nothing to do'); continue
        a = np.asarray(Image.open(J.p(f'full{c}_s{s}.png')).convert('L'), float)
        if 'skin' in ways:
            m = Image.open(J.p('flesh_mask.png')).convert('L').resize(a.shape[::-1], Image.LANCZOS); m = np.clip(ndi.gaussian_filter(np.asarray(m, float) / 255, 2), 0, 1)
            a = np.asarray(Image.open(J.p(f'skin{c}_s{s}.png')).convert('L'), float) * m + a * (1 - m)
        im = clean(a)
        if J.j['kind'] == 'scene' and J.j.get('walls'): im.save(J.p(f'unruled{c}_s{s}.png')); im = walls(J, im, f'{c}_s{s}', s in fresh)
        im.save(J.p(f'engraved{c}_s{s}.png')); print(J.p(f'engraved{c}_s{s}.png'))
    look(J, f'engraved{c}_look.png', [('the photograph', J.photo)] + [('the clay', source)] * clay + [(f'engraved{c}_s{s}', Image.open(J.p(f'engraved{c}_s{s}.png'))) for s in J.j['seeds']])


def drawing(J, t):
    f = f'engraved_{t}.png'
    if not os.path.exists(J.p(f)): sys.exit(f'{f} is not there yet; run ' + ('marks' if t.endswith('_marks') else 'faces' if t.endswith('_faces') else 'merge' if t == 'merged' else 'draw --clay' if 'clay' in t else 'draw'))
    return Image.open(J.p(f)).convert('L')


def merge(J, redo):
    import cutmerge; M = J.j.get('merge'); ok = lambda t: isinstance(t, str) and re.fullmatch(r'(clay_)?s\d+', t)
    if not (isinstance(M, dict) and not set(M) - {'base', 'parts'} and ok(M.get('base')) and isinstance(M.get('parts'), list) and M['parts']): sys.exit('engrave.json: "merge" needs "base", such as "s1", and a list of "parts"')
    for q in M['parts']:
        if not (isinstance(q, dict) and not set(q) - {'name', 'what', 'without', 'from'} and ok(q.get('from')) and all(isinstance(q.get(k, ''), str) for k in ('name', 'what', 'without')) and re.fullmatch(r'\w+', q.get('name', '')) and q.get('what')): sys.exit('engrave.json: every part needs "name" (one word), "what" and "from", such as "clay_s1"; "without" is optional')
    if len({q['name'] for q in M['parts']}) < len(M['parts']): sys.exit('engrave.json: two parts have the same name')
    tries = list(dict.fromkeys([M['base']] + [q['from'] for q in M['parts']])); pics = {t: drawing(J, t) for t in tries}; a = np.asarray(pics[M['base']], float)
    if len({x.size for x in pics.values()}) > 1: sys.exit('the tries differ in size; draw them again with --redo')

    def mask(n, what, t):
        """where something is in one of the tries: the model paints it green in the engraving itself, because outlines move a little whenever it draws"""
        n = f'{n}_mask_{t}'; f = J.p(n + '.png')
        if redo or not os.path.exists(f):
            head, _, rest = what.strip().rstrip('.').partition(':'); model(J, n + '_green', J.small, [1], PART.format(head, ':' + rest if rest else ''), pics[t]); m, k = cutmerge.solid(Image.open(J.p(n + '_green_s1.png')))
            if not k: sys.exit(f'{n}: nothing was found. Say it more plainly in engrave.json, or paint {n}.png yourself (white is the part)')
            m = cutmerge.settle(m, Image.open(J.p(n + '_green_s1.png')), pics[t]); Image.fromarray((m * 255).astype('uint8')).save(f); print(f'{n}.png: {m.mean():.1%} of the picture; look at it', flush=True)
        return np.asarray(Image.open(f).convert('L').resize(a.shape[::-1], Image.LANCZOS)) > 127
    for q in M['parts']:
        two = (M['base'], q['from']); m = [mask(q['name'], q['what'], t) for t in two]; out = [mask(q['name'] + '_without', q['without'], t) for t in two] if q.get('without') else []
        if out: m = [cutmerge.less(x, y) for x, y in zip(m, out)]
        a, gap = cutmerge.merge(a, np.asarray(pics[q['from']], float), *m, *out[:1]); print(f'{q["name"]} from {q["from"]}; background drawn again: {gap.mean():.1%} of the picture', flush=True)
    Image.fromarray(a.clip(0, 255).astype('uint8')).save(J.p('engraved_merged.png')); print(J.p('engraved_merged.png')); look(J, 'merged_look.png', [(f'engraved_{t}', pics[t]) for t in tries] + [('engraved_merged', Image.open(J.p('engraved_merged.png')))])


def faces(J, tries, redo):
    if not J.j.get('faces'):
        k = 1600 / max(J.photo.size); g = J.photo.convert('RGB').resize([round(v * k) for v in J.photo.size], Image.LANCZOS); d = ImageDraw.Draw(g); step = next(v for v in (10, 20, 50, 100, 200, 500, 1000) if v * k >= 70)
        for v in range(0, max(J.photo.size), step): d.line((v * k, 0, v * k, g.height), fill='red'); d.line((0, v * k, g.width, v * k), fill='red'); d.text((v * k + 3, 2), str(v), fill='red', font=P.font(16)); d.text((2, v * k + 2), str(v), fill='red', font=P.font(16))
        g.save(J.p('faces_grid.png')); sys.exit(f'{J.p("faces_grid.png")}: now list the small faces under "faces" in engrave.json, with their places as on this picture')
    import faces as F; rows = []
    for t in tries: im, r = F.redraw(J, model, PART, drawing(J, t), t, J.j['faces'], redo); im.save(J.p(f'engraved_{t}_faces.png')); print(J.p(f'engraved_{t}_faces.png')); rows += r
    if not rows: return
    c = 400; S = Image.new('L', (max(map(len, rows)) * (c + 8), len(rows) * (c + 8)), 255)
    for i, r in enumerate(rows):
        for k, x in enumerate(r): S.paste(x.resize((c, c), Image.LANCZOS), (k * (c + 8), i * (c + 8)))
    S.save(J.p('faces_look.png')); print(J.p('faces_look.png') + ': the photograph, the new drawings, the engraving before and after')


def marks(J, tries):
    if not J.j.get('marks'): sys.exit('engrave.json: list the lettering under "marks" first')
    import marks as K; rows = []
    for t in tries: im, r = K.lift(J, drawing(J, t), J.j['marks']); im.save(J.p(f'engraved_{t}_marks.png')); print(J.p(f'engraved_{t}_marks.png')); rows += r
    if not rows: return
    c = 480; rows = [[x.resize([round(v * c / max(x.size)) for v in x.size], Image.LANCZOS) for x in r] for r in rows]; S = Image.new('RGB', (4 * (c + 8), sum(r[0].height + 8 for r in rows)), 'white'); y = 0
    for r in rows:
        for k, x in enumerate(r): S.paste(x, (k * (c + 8), y))
        y += r[0].height + 8
    S.save(J.p('marks_look.png')); print(J.p('marks_look.png') + ': the photograph, the strokes that were found (red), the engraving before and after')


def look(J, name, q, h=1100):
    """pictures side by side, with their names"""
    q = [(t, x.convert('RGB').resize((round(x.width * h / x.height), h), Image.LANCZOS)) for t, x in q]; S = Image.new('RGB', (sum(x.width + 8 for _, x in q), h + 34), 'white'); d = ImageDraw.Draw(S); x0 = 0
    for t, x in q: d.text((x0 + 4, 4), t, fill='black', font=P.font(20)); S.paste(x, (x0, 30)); x0 += x.width + 8
    S.save(J.p(name)); print(J.p(name))


def wear(J, tries):
    import printwear; q = []; pics = [(t, drawing(J, t)) for t in tries]
    for t, a in pics: b = printwear.wear(a, J.j.get('wear', {})); b.save(J.p(f'worn_{t}.png')); print(J.p(f'worn_{t}.png'), b.size, flush=True); q += [(f'engraved_{t}', a), (f'worn_{t}', b)]
    look(J, 'worn_look.png', q)


def new(folder, picture, kind='any'):
    f = os.path.join(folder, 'engrave.json'); n = 'to_engrave' + os.path.splitext(picture)[1].lower()
    if kind not in KINDS: sys.exit(f'unknown kind {kind!r}; there is: ' + ', '.join(KINDS))
    if os.path.exists(f): sys.exit(f'{f} is already there')
    Image.open(picture).load(); os.makedirs(folder, exist_ok=True)
    with open(picture, 'rb') as a: b = a.read()
    with open(os.path.join(folder, n), 'wb') as a: a.write(b)
    j = dict(kind=kind, picture=n, seeds=[1, 2], note='')
    if kind == 'any': json.dump(j, open(f, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(f'{f} is ready; go on with: engrave.py draw {folder}'); return
    j = dict(kind=kind, picture=n, seeds=[1, 2], subject='The ... is dark, closely hatched, with the folds in white lines. ...', background=['The whole wall behind', 'from the left edge of the picture to the right edge, and from the top edge down to the ...'], ground='')
    if kind == 'portrait': j.update(person=['The man', 'His'], skin='... skin')
    if kind == 'scene': del j['background']; j.update(subject='The people in front ... The people far away ...', buildings='The wall behind ...', skin='... skin')
    j['clay'] = dict(zip(('shapes', 'shading'), SHAPES[kind])); json.dump(j, open(f, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); print(f'now fill in {f}')


if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if not x.startswith('--')]
    if len(a) in (3, 4) and a[0] == 'new': new(*a[1:])
    elif len(a) == 2 and a[0] == 'draw': draw(Job(a[1]), '--redo' in sys.argv, '--clay' in sys.argv)
    elif len(a) == 2 and a[0] == 'clay': sculpt(Job(a[1]), '--redo' in sys.argv)
    elif len(a) == 2 and a[0] == 'merge': merge(Job(a[1]), '--redo' in sys.argv)
    elif len(a) >= 2 and a[0] in ('wear', 'faces', 'marks') and all(re.fullmatch(r'\d+|((clay_)?s\d+|merged)' + '(_faces)?' * (a[0] != 'faces') + '(_marks)?' * (a[0] == 'wear'), x) for x in a[2:]):
        J = Job(a[1]); tries = list(dict.fromkeys(f's{int(x)}' if x.isdigit() else x for x in a[2:])) or [f's{s}' for s in J.j['seeds']]
        if a[0] == 'wear': wear(J, tries)
        elif a[0] == 'marks': marks(J, tries)
        else: faces(J, tries, '--redo' in sys.argv)
    else: sys.exit(__doc__)
