"""run.py: draws towns in batches from their settings files (towns/<town>.json). Work goes to towns/<town>/, one folder per town.

  run.py layout  town ...     layouts three at a time, art check, one sheet. Stops a town whose composition fails.
  run.py draw    town ...     Z-Image: 5 versions of the scene, one model load for the whole batch. Makes choose.png.
     -> look at choose.png and write "base" and "parts" in towns/<town>/picks.json. Do not trust the suggestion: it cannot see an extra person
  run.py close   town ...     joins the picks and redraws the front people enlarged: 3 of the main group, 2 of the person at the side. Makes close.png.
     -> look at close.png and add "main" and "side" to picks.json
  run.py finish  town ...     sets the close-ups in, tones the base, re-inks once with FLUX (2 pictures), finishes, checks, writes review.png
     -> look at review.png; "ink" in picks.json overrides the picture it chose
  run.py all     town ...     everything with the suggested picks (a first look, not a final picture)
  run.py status               where every town is

Options: --root DIR (another towns folder), --redo (do a step again). A step is skipped when its result was made from exactly the same inputs (made_from.json).
Changing the kit does not redraw towns that are already laid out; use "layout --redo" for that.
picks.json: {"base": "v13", "parts": [["v11", [x0, y0, x1, y1]], ["v12", [[x, y], [x, y], [x, y]]]], "main": "m22" or false, "side": "s32" or false, "ink": "i44"}   (units: 1536 x 576)
            "clone": [[x0, y0, x1, y1, dx, dy]] covers a small fault with that box moved by dx, dy. "main_only": ["firewood"] uses the close-up for those people only.
            "ink": "i44", "ink_parts": [["i43", [x0, y0, x1, y1]]] takes that box from the other re-inked picture. "ink_clone" is "clone" on the inked picture, an oval instead of a box. A part may be "layout" (my own drawing) or a spot redrawn with patch.py.
            "ink_water": level engraved strokes on a bleached river or wet flat after the re-inking; see water.py. "ink_slope": [[[x, y], ...]] puts loose grass strokes there instead, for ruled sky lines that landed on a hill.
Nothing here writes to the game, and approved pictures are never written to (approved.json)."""
import base64, glob, hashlib, io, json, os, subprocess, sys, time, urllib.request
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from concurrent.futures import ThreadPoolExecutor
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy import ndimage as ndi
KIT = os.path.dirname(os.path.abspath(__file__)); HOME = os.path.dirname(KIT); ROOT = os.path.dirname(HOME); M = os.path.join(ROOT, 'models'); BIN = os.path.join(ROOT, 'bin'); sys.path.insert(0, KIT)
import check, tone, water
PORT = '8371'; URL = 'http://127.0.0.1:' + PORT; W, H = 1536, 576; LOCK = os.path.join(KIT, 'gpu.lock')
VERSIONS = [('v11', .42, 11), ('v12', .42, 12), ('v13', .46, 13), ('v14', .46, 14), ('v15', .50, 15)]; CLOSE = dict(main=[('m21', .45, 21), ('m22', .55, 22), ('m23', .55, 23)], side=[('s31', .45, 31), ('s32', .55, 32)])
DARK = {'wharf': 26, 'fish_wharf': 26, 'street': 24}                                                                              # darkness of the base; FLUX lightens ruled water and planks by about 5 points, hatched ground hardly at all
STYLE = ("Black ink on white paper, an 1870s wood engraving from an illustrated newspaper, fine engraved lines, crisp hatching that follows the form, weathered wood grain, natural folds in the clothes, "
         "deep black shadows, open white paper in the sunlit ground and sky. Monochrome.")
PLAIN = 'Plain bare walls with no writing, no signs, no letters. '
F = lambda s: ImageFont.truetype('C:/Windows/Fonts/arial.ttf', s)
rj = lambda p: json.load(open(p, encoding='utf-8-sig'))
key = lambda *x: hashlib.sha256(b'|'.join(open(v[1:], 'rb').read() if isinstance(v, str) and v.startswith('@') else json.dumps(v, sort_keys=True).encode() for v in x)).hexdigest()[:16]      # '@path' = the file's content


class Town:
    def __init__(s, root, id):
        s.id, s.file, s.dir = id, os.path.join(root, id + '.json'), os.path.join(root, id)
        if not os.path.exists(s.file): sys.exit(f'no settings file {s.file}')
        s.T = rj(s.file); os.makedirs(s.dir, exist_ok=True)
        if s.T.get('id') != id: sys.exit(f'{s.file}: "id" must be "{id}"')

    def p(s, *n): return os.path.join(s.dir, *n)
    def plan(s): return rj(s.p('plan.json'))
    def done(s, step, key, *outs):
        """is this step's result there, and made from exactly these inputs?"""
        p = s.p('made_from.json'); return not (REDO and cmd == step) and os.path.exists(p) and rj(p).get(step) == key and all(os.path.exists(s.p(o)) for o in outs)

    def made(s, step, key): p = s.p('made_from.json'); d = rj(p) if os.path.exists(p) else {}; d[step] = key; json.dump(d, open(p, 'w'), indent=1)
    def tonal(s): return dict(s.plan(), land=s.picks().get('land', []))
    def picks(s): d = rj(s.p('suggested.json')); d.update(rj(s.p('picks.json')) if os.path.exists(s.p('picks.json')) else {}); return d

    def took(s, step, t0):
        p = s.p('times.json'); d = rj(p) if os.path.exists(p) else {}; d[step] = round(time.time() - t0, 1); json.dump(d, open(p, 'w'), indent=1); print(f'  {s.id}: {step} {d[step]:.0f} s', flush=True)


# ------------------------------------------------------------------ layout
def layout(t):
    k = key({n: t.T.get(n) for n in ('scene', 'seed', 'options', 'extras', 'background', 'mirror', 'focus')}, [{n: v for n, v in f.items() if n != 'text'} for f in t.T['foreground']])
    if not t.done('layout', k, 'layout.png', 'plan.json'):
        t0 = time.time(); r = subprocess.run([sys.executable, os.path.join(KIT, 'layout.py'), t.file, t.dir], capture_output=True, text=True)
        if r.returncode: return False, [f'layout failed: {(r.stderr or r.stdout)[-400:]}']
        t.took('layout', t0); t.made('layout', k)
    P = t.plan(); out, v = check.measure(Image.open(t.p('layout.png')), P); check.sheet(Image.open(t.p('layout.png')), P, out, v, t.p('layout_check.png'))
    must = [x for ok, x in out if not ok and x.split()[0] in ('focal', 'planned', 'foreground', 'lead', 'no')]                         # tone, blank paper and detail are set by later steps
    return not must, must


# ------------------------------------------------------------------ Z-Image
def drop(pid):
    """takes the lock away only if it still belongs to pid; another waiting job may have taken it over in the meantime"""
    try:
        if open(LOCK).read() == str(pid): os.remove(LOCK)
    except OSError: pass


class Gpu:
    """one job on the graphics card at a time, across every copy of this runner"""
    def __enter__(s):
        for _ in range(1800):
            try: f = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f, str(os.getpid()).encode()); os.close(f); return s
            except FileExistsError:
                try: pid = int(open(LOCK).read() or 0)
                except (OSError, ValueError): pid = 0
                if pid and f' {pid} ' not in subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout + ' ': drop(pid)      # its owner is gone
                else: time.sleep(2)
        sys.exit('the graphics card stayed busy for an hour')
    def __exit__(s, *a): drop(os.getpid())


class Zimage:
    def __enter__(s):
        try: urllib.request.urlopen(URL, timeout=1); sys.exit(f'something else already answers on port {PORT}; close it first')
        except urllib.error.HTTPError: sys.exit(f'something else already answers on port {PORT}; close it first')
        except OSError: pass
        s.log = open(os.path.join(KIT, 'server.log'), 'w')
        s.x = subprocess.Popen([os.path.join(BIN, 'sd-server.exe'), '--listen-port', PORT, '--diffusion-model', os.path.join(M, 'z_image_turbo-Q6_K.gguf'), '--vae', os.path.join(M, 'ae.safetensors'), '--llm', os.path.join(M, 'Qwen3-4B-Q6_K.gguf'), '--offload-to-cpu'], stdout=s.log, stderr=s.log)
        for _ in range(180):
            if s.x.poll() is not None: sys.exit('the Z-Image server stopped; see server.log')
            try: urllib.request.urlopen(URL + '/sdcpp/v1/capabilities', timeout=5).read(); return s
            except OSError: time.sleep(.5)
        s.__exit__(); sys.exit('the Z-Image server did not start; see server.log')

    def __exit__(s, *a): s.x.terminate(); s.x.wait(20); s.log.close()

    def draw(s, im, text, strength, seed, out):
        f = io.BytesIO(); im.convert('RGB').save(f, 'PNG'); body = {'prompt': text + STYLE, 'init_images': [base64.b64encode(f.getvalue()).decode()], 'denoising_strength': strength, 'width': W, 'height': H, 'steps': 12, 'cfg_scale': 1.0, 'sampler_name': 'euler', 'seed': seed, 'batch_size': 1}
        r = urllib.request.urlopen(urllib.request.Request(URL + '/sdapi/v1/img2img', json.dumps(body).encode(), {'Content-Type': 'application/json'}), timeout=400); Image.open(io.BytesIO(base64.b64decode(json.load(r)['images'][0]))).convert('L').save(out)


def crops(t):
    """the area round the main group, and round the person at the side, in the shape of the picture (8 : 3)"""
    P = t.plan(); main = P['group']; side = [q for n, q in P['figures'].items() if n.endswith('(side)')]; out = {}
    for k, b in (('main', main), ('side', [side[0][0], side[0][1], side[0][0] + side[0][2], side[0][1] + side[0][3]] if side else None)):
        if not b: continue
        h = max((b[3] - b[1]) * 1.22, (b[2] - b[0] + 60) * 3 / 8, 144); w = h * 8 / 3; cx, cy = (b[0] + b[2]) / 2, (b[1] + b[3]) / 2; x, y = min(max(0, cx - w / 2), W - w), min(max(0, cy - h / 2), H - h); out[k] = [round(v) for v in (x, y, x + w, y + h)]
    return out


def words(t):
    T = t.T
    if not T.get('text') or any('text' not in f for f in T['foreground']): sys.exit(f'{t.id}: no wording yet. The settings file needs "text" for the place and for each person in "foreground" (see examples/test-gulch.json)')
    m = ' '.join(f['text'].rstrip('. ') + '.' for f in T['foreground'] if f['slot'].startswith('main')); s = ' '.join(f['text'].rstrip('. ') + '.' for f in T['foreground'] if f['slot'] == 'side')
    return dict(scene=f"{T['text'].strip()} In front at the {'right' if T.get('mirror') != bool(T.get('side_left')) else 'left'}: {m} {('In front at the ' + ('left' if T.get('mirror') != bool(T.get('side_left')) else 'right') + ', alone: ' + s) if s else ''} {T.get('far_text', '').strip()} {PLAIN}", main=f"{m} {T.get('ground', 'Bare ground')}, 1870s. Sunlight falls on the faces below the hat brims, eyes and nose are clearly seen. {PLAIN}", side=f"One person alone. {s} {T.get('ground', 'Bare ground')}, 1870s. Sunlight falls on the face below the hat brim, eyes and nose are clearly seen. {PLAIN}")


def nearness(im, ref):
    """how closely a version keeps the layout: 1 = same light and dark in the same places; a big invented or lost thing pulls it down"""
    a, b = (ndi.gaussian_filter(np.asarray(x.convert('L').resize((384, 144), Image.BOX), float), 2.5) for x in (im, ref)); a, b = (a - a.mean()) / a.std(), (b - b.mean()) / b.std(); d = ndi.gaussian_filter(np.abs(a - b), 4); return float((a * b).mean() - .15 * d.max())


def wipe(t, names):
    for n in names:
        if os.path.exists(t.p('versions', n + '.png')): os.remove(t.p('versions', n + '.png'))


def draw(towns):
    names = [n for n, *_ in VERSIONS]; jobs = []; need = lambda t: [n for n in names if not os.path.exists(t.p('versions', n + '.png'))]
    for t in towns:
        os.makedirs(t.p('versions'), exist_ok=True); k = key('@' + t.p('layout.png'), words(t)['scene'])
        if not t.done('draw', k):                                                                     # another layout or other wording: the old versions and picks no longer fit
            wipe(t, names); t.made('draw', k)
            if os.path.exists(t.p('picks.json')): os.replace(t.p('picks.json'), t.p('picks_old.json')); print(f'  {t.id}: the scene changed, so picks.json is now picks_old.json')
        if need(t): jobs.append(t)
    if jobs:
        with Gpu(), Zimage() as z:
            for t in jobs:
                t0 = time.time(); src = Image.open(t.p('layout.png')).convert('L').resize((W, H), Image.LANCZOS); soft = src.filter(ImageFilter.GaussianBlur(1.2)); text = words(t)['scene']; todo = need(t)
                for n, st, seed in VERSIONS:
                    if n in todo: z.draw(soft, text, st, seed, t.p('versions', n + '.png'))
                t.took('versions', t0); suggest(t, src); choose_sheet(t)
    for t in towns: print(f"  {t.id}: look at {t.p('choose.png')}")


def wanted(t): s = t.picks(); return {c: b for c, b in crops(t).items() if s.get(c) is not False}      # "main": false or "side": false in picks.json means the joined picture is already good there


def closekey(t):
    """everything the joined picture is made from. Patches and joins made by hand can change under the same name, so their contents count too"""
    s = t.picks(); w = words(t); own = sorted({n for n in [s['base']] + [q[0] for q in s['parts']] if n != 'layout' and n[0] != 'v'})
    return key(s['base'], s['parts'], s.get('clone', []), s.get('line', []), rj(t.p('made_from.json')).get('draw'), w['main'], w['side'], *['@' + t.p('versions', n + '.png') for n in own])


def close(towns):
    jobs = []; names = [n for n, *_ in sum(CLOSE.values(), [])]
    for t in towns:
        k = closekey(t)
        if not t.done('close', k, 'joined.png'): join(t); wipe(t, names); t.made('close', k)
        if any(not os.path.exists(t.p('versions', n + '.png')) for c in wanted(t) for n, *_ in CLOSE[c]): jobs.append(t)
    if jobs:
        with Gpu(), Zimage() as z:
            for t in jobs:
                t0 = time.time(); w = words(t); J = Image.open(t.p('joined.png'))
                for c, box in wanted(t).items():
                    im = J.crop(box).resize((W, H), Image.LANCZOS)
                    for n, st, seed in CLOSE[c]:
                        if not os.path.exists(t.p('versions', n + '.png')): z.draw(im, w[c], st, seed, t.p('versions', n + '.png'))
                t.took('close-ups', t0); close_sheet(t)
    for t in towns: print(f"  {t.id}: look at {t.p('close.png')}")


def suggest(t, src):
    v = {n: Image.open(t.p('versions', n + '.png')) for n, *_ in VERSIONS}; score = {n: round(nearness(im, src), 3) for n, im in v.items()}; d = dict(base=max(score, key=score.get), parts=[], main='m22', side='s32', scores=score); json.dump(d, open(t.p('suggested.json'), 'w'), indent=1); return d


def choose_sheet(t):
    s = t.picks(); S = Image.new('L', (W, 960), 255); d = ImageDraw.Draw(S)
    for i, (n, p) in enumerate([('layout', t.p('layout.png'))] + [(n, t.p('versions', n + '.png')) for n, *_ in VERSIONS]): x, y = i % 2 * 770, i // 2 * 318; S.paste(Image.open(p).convert('L').resize((766, 287), Image.LANCZOS), (x, y + 26)); d.text((x + 4, y + 2), n + (f"  keeps layout {s['scores'][n]:.2f}" if n in s['scores'] else ''), fill=0, font=F(18))
    S.save(t.p('choose.png'))


def close_sheet(t):
    J = Image.open(t.p('joined.png')); S = Image.new('L', (W, 1300), 255); d = ImageDraw.Draw(S); S.paste(J.resize((766, 287), Image.LANCZOS), (770, 1004)); cells = [(c, n) for c in wanted(t) for n in [None] + [n for n, *_ in CLOSE[c]]]; y = 0
    for i, (c, n) in enumerate(cells): x, y = i % 2 * 770, i // 2 * 316; im = Image.open(t.p('versions', n + '.png')) if n else J.crop(crops(t)[c]); S.paste(im.convert('L').resize((766, 287), Image.LANCZOS), (x, y + 26)); d.text((x + 4, y + 2), f"{c}: {n or 'as it is (false)'}", fill=0, font=F(18))
    S.save(t.p('close.png'))


# ------------------------------------------------------------------ join, re-ink, finish
def norm(im): a = np.asarray(im.convert('L'), float); lo, hi = np.percentile(a, 1), np.percentile(a, 97); return Image.fromarray((np.clip((a - lo) / (hi - lo), 0, 1) * 243 + 6).astype('uint8'))


def join(t):
    s = t.picks(); V = lambda n: norm(Image.open(t.p('layout.png') if n == 'layout' else t.p('versions', n + '.png')).convert('L').resize((W, H), Image.LANCZOS)); A = V(s['base'])                # a part named "layout" takes my own drawing
    for n, area in s['parts']:
        q = [(area[0], area[1]), (area[2], area[1]), (area[2], area[3]), (area[0], area[3])] if not isinstance(area[0], list) else [tuple(p) for p in area]; m = Image.new('L', (W, H)); ImageDraw.Draw(m).polygon(q, fill=255); A.paste(V(n), (0, 0), m.filter(ImageFilter.GaussianBlur(4)))
    for x0, y0, x1, y1, dx, dy in s.get('clone', []):                                             # cover a small fault (a sign, a stain) with the same wall or sky from next to it
        m = Image.new('L', (W, H)); ImageDraw.Draw(m).rectangle((x0 + dx, y0 + dy, x1 + dx, y1 + dy), fill=255); B = A.copy(); B.paste(A.crop((x0, y0, x1, y1)), (x0 + dx, y0 + dy)); A.paste(B, (0, 0), m.filter(ImageFilter.GaussianBlur(1.5)))
    for w, *q in s.get('line', []):                                                               # a missing thin thing, such as a lead rope: [width, [x, y], [x, y], ...]
        big = Image.new('L', (W * 4, H * 4)); ImageDraw.Draw(big).line([(x * 4, y * 4) for x, y in q], fill=255, width=round(w * 4), joint='curve'); A.paste(20, (0, 0), big.resize((W, H), Image.LANCZOS))
    A.save(t.p('joined.png'))


def base(t):
    s = t.picks(); V = lambda n: norm(Image.open(t.p('versions', n + '.png'))); A = Image.open(t.p('joined.png')); P = t.plan(); t0 = time.time()
    B = A.resize((2048, 768), Image.LANCZOS); k = 4 / 3
    for part, box in crops(t).items():
        if not s.get(part): continue
        x0, y0, x1, y1 = [round(v * k) for v in box]; old = np.asarray(B.crop((x0, y0, x1, y1)), float); z = np.asarray(V(s[part]).resize((x1 - x0, y1 - y0), Image.LANCZOS), float); z = np.clip(255 * (z / 255) ** (np.log(max(.05, old.mean() / 255)) / np.log(max(.05, z.mean() / 255))), 0, 255)      # same overall lightness as the place it goes into
        m = Image.new('L', B.size); d = ImageDraw.Draw(m)
        for n, (x, y, w, h) in P['figures'].items():
            if n.endswith('(side)') == (part == 'side') and (part == 'side' or n in s.get('main_only', [n])): d.rounded_rectangle([int(v * k) for v in (x - 10, y - 9, x + w + 10, y + h + 6)], 18, fill=255)
        lim = Image.new('L', B.size); ImageDraw.Draw(lim).rectangle((x0 + 6, y0 + 6, x1 - 6, y1 - 6), fill=255); m = Image.fromarray(np.minimum(np.asarray(m.filter(ImageFilter.GaussianBlur(5))), np.asarray(lim.filter(ImageFilter.GaussianBlur(3)))))
        Z = B.copy(); Z.paste(Image.fromarray(z.astype('uint8')), (x0, y0)); B.paste(Z, (0, 0), m)
    B, note = tone.base(B, t.tonal(), DARK.get(t.T['scene'], 22)); B.save(t.p('base.png')); print(f'  {t.id}: base {note}'); t.took('base', t0)


def inkfile(t): p = os.path.join(KIT, f"ink_{t.T['scene']}.txt"); return p if os.path.exists(p) else os.path.join(KIT, 'ink.txt')      # a wharf needs ruled water and planks, a dirt street needs open paper


def inkseed(t): return t.T.get('ink_seed', 43)                                                                  # settings file: "ink_seed" for another pair of pictures, "ink_text" for one more instruction


def ink(t, count=2):
    seed = inkseed(t); t0 = time.time(); os.makedirs(t.p('inked'), exist_ok=True); [os.remove(p) for p in glob.glob(t.p('inked', 'raw*.png'))]; text = ' '.join((open(inkfile(t), encoding='utf-8-sig').read() + ' ' + t.T.get('ink_text', '')).split())
    a = [os.path.join(BIN, 'sd-cli.exe'), '--llm', os.path.join(M, 'Qwen3-4B-Q6_K.gguf'), '--offload-to-cpu', '--vae-tiling', '--cfg-scale', '1.0', '--sampling-method', 'euler', '--steps', '4', '-W', '2048', '-H', '768', '-s', str(seed), '-b', str(count), '-o', t.p('inked', 'raw.png'), '-p', text,
         '--vae', os.path.join(M, 'flux2-vae.safetensors'), '--diffusion-model', os.path.join(M, 'flux-2-klein-4b-Q8_0.gguf'), '-r', t.p('base.png')]
    r = subprocess.run(a, capture_output=True, text=True, errors='replace', timeout=600); f = sorted(glob.glob(t.p('inked', 'raw*.png')), key=lambda p: (len(p), p))
    if len(f) < count: raise RuntimeError(f'{t.id}: FLUX made {len(f)} of {count} pictures: ' + (r.stdout + r.stderr)[-600:])
    for i, p in enumerate(f): os.replace(p, t.p('inked', f'i{seed + i}.png'))
    t.took('re-ink', t0)


def finish(t):
    t0 = time.time(); P = t.plan(); s = t.picks(); res = {}; bs = Image.open(t.p('base.png'))
    for p in [t.p('inked', f'i{inkseed(t) + i}.png') for i in range(2)]:
        n = os.path.basename(p)[:-4]; im = Image.open(p).convert('L')
        for other, (x0, y0, x1, y1) in s.get('ink_parts', []) if n == s.get('ink') else []: m = Image.new('L', im.size); ImageDraw.Draw(m).rectangle([v * 4 / 3 for v in (x0, y0, x1, y1)], fill=255); im.paste(Image.open(t.p('inked', other + '.png')).convert('L'), (0, 0), m.filter(ImageFilter.GaussianBlur(5)))
        for x0, y0, x1, y1, dx, dy in s.get('ink_clone', []) if n == s.get('ink') else []: q = [round(v * 4 / 3) for v in (x0, y0, x1, y1, dx, dy)]; m = Image.new('L', im.size); ImageDraw.Draw(m).ellipse((q[0] + q[4], q[1] + q[5], q[2] + q[4], q[3] + q[5]), fill=255); c = im.copy(); c.paste(im.crop([v + d for v, d in zip(q[:4], (-9, -9, 9, 9))]), (q[0] + q[4] - 9, q[1] + q[5] - 9)); im.paste(c, (0, 0), m.filter(ImageFilter.GaussianBlur(3)))
        for q in s.get('ink_slope', []) if n == s.get('ink') else []: im = water.slope(im, q)
        for i, q in enumerate(s.get('ink_water', []) if n == s.get('ink') else []): im = water.water(im, q, 5 + i)
        res[n] = tone.finish(im, t.tonal(), t.p('finished'), n) + (nearness(im, bs),)
    best = s.get('ink') or max(res, key=lambda n: (sum(ok for ok, _ in res[n][1]), res[n][4])); B, out, v, note, near = res[best]
    for e in ('png', 'webp'): open(t.p(f'{t.id}.{e}'), 'wb').write(open(t.p('finished', f'{best}.{e}'), 'rb').read())
    check.sheet(B, P, out, v, t.p('check.png')); S = Image.new('L', (W, 1500), 255); d = ImageDraw.Draw(S); d.text((4, 3), f"{t.T['name']}: {best}   ({note})", fill=0, font=F(18)); S.paste(B.resize((W, H), Image.LANCZOS), (0, 28)); y = 604
    for i, (ok, tx) in enumerate(out): d.text((6 + i % 2 * 770, y + i // 2 * 21), ('PASS  ' if ok else 'LOOK  ') + tx, fill=0, font=F(16))
    y += 112
    for i, (k, box) in enumerate(crops(t).items()): c = B.crop([round(q * 4 / 3) for q in box]); S.paste(c.resize((766, round(766 * c.height / c.width)), Image.LANCZOS), (i * 770, y))
    y += 294; S.paste(Image.open(t.p(t.id + '.webp')).convert('L').resize((400, 150), Image.LANCZOS).crop((0, 27, 400, 123)), (0, y + 22)); d.text((4, y), 'as the game shows it on a phone', fill=0, font=F(16))
    for i, n in enumerate(n for n in res if n != best): S.paste(res[n][0].resize((560, 210), Image.LANCZOS), (420 + i * 565, y + 22)); d.text((420 + i * 565, y), f"other: {n}, {sum(ok for ok, _ in res[n][1])} of {len(out)} checks", fill=0, font=F(16))
    S.crop((0, 0, W, y + 236)).save(t.p('review.png')); t.took('finish', t0); print(f"  {t.id}: {sum(ok for ok, _ in out)} of {len(out)} checks passed; look at {t.p('review.png')}"); [print('     LOOK', x) for ok, x in out if not ok]


def approved():
    """fingerprints of the approved pictures; the second file is only there on a computer with towns that are not published"""
    return {f: h for n in ('approved.json', 'approved_unpublished.json') if os.path.exists(os.path.join(KIT, n)) for f, h in rj(os.path.join(KIT, n)).items()}


def approved_safe():
    """the approved pictures must stay exactly as they were"""
    for f, h in approved().items():
        p = os.path.join(HOME, f)
        if not os.path.exists(p) or hashlib.sha256(open(p, 'rb').read()).hexdigest() != h: print('WARNING: an approved picture has changed:', p)


def overview(towns, name, src):
    src = src and [src]; have = [t for t in towns if os.path.exists(t.p(*(src or [t.id + '.png'])))]; S = Image.new('L', (W, 320 * ((len(have) + 1) // 2)), 255); d = ImageDraw.Draw(S)
    for i, t in enumerate(have): x, y = i % 2 * 770, i // 2 * 320; S.paste(Image.open(t.p(*(src or [t.id + '.png']))).convert('L').resize((766, 287), Image.LANCZOS), (x, y + 26)); d.text((x + 4, y + 2), t.T['name'], fill=0, font=F(18))
    if have: S.save(name); print('sheet:', name)


if __name__ == '__main__':
    a = sys.argv[1:]; REDO = '--redo' in a; a = [x for x in a if x != '--redo']; root = os.path.join(HOME, 'towns')
    if '--root' in a: i = a.index('--root'); root = os.path.abspath(a[i + 1]); del a[i:i + 2]
    if not a or a[0] not in ('layout', 'draw', 'close', 'finish', 'all', 'status'): sys.exit(__doc__)
    cmd, ids = a[0], a[1:] or [os.path.basename(f)[:-5] for f in sorted(glob.glob(root + '/*.json')) if not os.path.basename(f).startswith('_')]
    if not a[1:] and cmd != 'status': sys.exit('name the towns to draw: ' + ' '.join(ids))
    locked = {f.split('/')[1] for f in approved() if f.startswith('towns/')} if cmd != 'status' else set(); [print(f'  {i}: approved, so it is left alone') for i in ids if i in locked]; ids = [i for i in ids if i not in locked]
    towns = [Town(root, i) for i in ids]; t0 = time.time()
    if cmd == 'status':
        for t in towns: print(f"{t.id:24s}", next((w for f, w in ((t.id + '.png', 'finished, waiting for review'), ('close.png', 'close-ups drawn'), ('choose.png', 'waiting for picks'), ('layout.png', 'layout drawn')) if os.path.exists(t.p(f))), 'not started'))
        sys.exit()
    with ThreadPoolExecutor(3) as ex: res = list(ex.map(layout, towns))
    for t, (ok, why) in zip(towns, res): print(f"{t.id}: layout {'ok' if ok else 'STOPPED: ' + '; '.join(why)}", flush=True)
    good = [t for t, (ok, _) in zip(towns, res) if ok]
    if cmd == 'layout': overview(towns, os.path.join(root, '_layouts.png'), 'layout.png')
    if cmd in ('draw', 'all') and good: draw(good)
    need = [t.id for t in good if not os.path.exists(t.p('suggested.json'))]
    if cmd in ('close', 'finish') and need: sys.exit('run "draw" first for: ' + ' '.join(need))
    if cmd in ('close', 'finish', 'all') and good: close(good)                                      # finish: only what is missing or no longer fits the picks
    if cmd in ('finish', 'all') and good:
        with ThreadPoolExecutor(1) as ex:                                                             # the last town is finished on the processor while the next one is re-inked
            fin = []
            for t in good:
                pk = {n: v for n, v in t.picks().items() if n in ('base', 'parts', 'main', 'side', 'main_only')}; kb = key(pk, rj(t.p('made_from.json')).get('close'), t.plan())
                if not t.done('finish', kb, 'base.png'): base(t); t.made('finish', kb)
                ki = key('@' + t.p('base.png'), '@' + inkfile(t), *[t.T[q] for q in ('ink_seed', 'ink_text') if q in t.T])
                if not t.done('finish_ink', ki, *[f'inked/i{inkseed(t) + i}.png' for i in range(2)]):
                    with Gpu(): ink(t)
                    t.made('finish_ink', ki)
                fin.append(ex.submit(finish, t))
            [f.result() for f in fin]
        overview(good, os.path.join(root, '_review.png'), None)
    approved_safe(); print(f'{cmd}: {len(good)} of {len(towns)} towns, {(time.time() - t0) / 60:.1f} min')
    sys.exit(0 if len(good) == len(towns) else 1)
