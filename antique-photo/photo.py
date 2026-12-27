"""photo.py: turns the finished town engravings into antique photographs. Reads the engravings, never changes them.
  python photo.py render TOWN [TOWN ...] [--seed N]   FLUX.2 klein redraw, one at a time, into raw/ (skips a town already there unless --seed is given)
  python photo.py tone [TOWN ...]                     one shared brown: toned/<town>.png (full size) and game/<town>.webp (800 x 300, under 60 KB)
  python photo.py sheet NAME TOWN [TOWN ...]          review/<NAME>.png: engraving on the left, toned photo on the right
picks.json says which raw picture is used for each town."""
import hashlib, io, json, os, subprocess, sys, time
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from PIL import Image, ImageDraw, ImageFont, ImageOps
H = os.path.dirname(os.path.abspath(__file__)); E = os.path.join(os.path.dirname(H), 'engraved-by-code'); P = os.path.join(H, 'picks.json')
TOWNS = ['albuquerque', 'boise', 'carson_city', 'cheyenne', 'deadwood', 'denver', 'dodge_city', 'el_paso', 'fargo', 'fort_benton', 'fort_laramie', 'fort_worth', 'galveston', 'helena',
         'kettle_falls', 'laramie', 'olympia', 'prescott', 'redding', 'sacramento', 'salt_lake_city', 'san_antonio', 'san_francisco', 'santa_fe', 'silver_city', 'tucson', 'virginia_city_mt',
         # added 27 Dec 2026; new towns go at the end, because a town's place in the list sets its seed
         'baker_city', 'bismarck', 'elko', 'eureka', 'evanston', 'fort_kearny', 'los_angeles', 'north_platte', 'omaha', 'portland', 'pueblo', 'seattle', 'silver_city_nm', 'the_dalles',
         'walla_walla', 'wichita', 'yankton', 'yuma']
DEEPER = {'fort_benton': 1.55}  # pictures that came out pale: over 1 is darker
for d in ('raw', 'toned', 'game', 'review'): os.makedirs(os.path.join(H, d), exist_ok=True)


def engraving(t): return f'{t}-v2/{t}.png' if t in ('deadwood', 'galveston') else f'towns/{t}/{t}.png'


def source(t):
    rel = engraving(t); p = os.path.join(E, *rel.split('/'))
    lists = [os.path.join(E, 'kit', n) for n in ('approved.json', 'approved_unpublished.json')]; want = next((h for h in (json.load(open(q)).get(rel) for q in lists if os.path.exists(q)) if h), None)      # the second one: see run.py
    if want and hashlib.sha256(open(p, 'rb').read()).hexdigest() != want: sys.exit(f'{t}: engraving differs from the approved one')
    if not want: print(t, 'is not in approved.json', flush=True)
    return p


def picks(): return json.load(open(P)) if os.path.exists(P) else {}


LOCK = os.path.join(E, 'kit', 'gpu.lock')  # shared with the engraving kit's run.py: one graphics job at a time


def drop(pid):
    """takes the lock away only if it still belongs to pid; another waiting job may have taken it over in the meantime"""
    try:
        if open(LOCK).read() == str(pid): os.remove(LOCK)
    except OSError: pass


def take():
    while True:
        try: f = os.open(LOCK, os.O_CREAT | os.O_EXCL | os.O_WRONLY); os.write(f, str(os.getpid()).encode()); os.close(f); return
        except FileExistsError:
            try: pid = int(open(LOCK).read() or 0)
            except (OSError, ValueError): pid = 0
            if pid and f' {pid} ' not in subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True).stdout + ' ': drop(pid); continue  # its owner is gone
            time.sleep(2)


def render(towns, seed):
    for t in towns:
        if seed is None and t in picks(): continue
        s = str(seed or 500 + 13 * TOWNS.index(t))
        words = os.path.join(H, 'wording.txt'); x = json.load(open(os.path.join(H, 'extras.json'))).get(t) if os.path.exists(os.path.join(H, 'extras.json')) else None
        if x: b = open(words, encoding='utf-8').read().replace('Real photographic surfaces', x + ' Real photographic surfaces'); words = os.path.join(H, 'raw', t + '_wording.txt'); open(words, 'w', encoding='utf-8').write(b)
        take()
        try: r = subprocess.run([sys.executable, os.path.join(E, 'galveston-v2', 'reink.py'), os.path.join(H, 'raw', t), '2048x768', s, '1', words, source(t)], capture_output=True, text=True)
        finally: drop(os.getpid())
        ok = os.path.exists(os.path.join(H, 'raw', f'{t}_s{s}.png')); print(t, s, 'ok' if ok else 'FAILED', r.stdout.strip(), r.stderr[-400:], flush=True)
        if ok: k = picks(); k[t] = f'{t}_s{s}.png'; json.dump(k, open(P, 'w'), indent=1, sort_keys=True)


def tone(towns):
    for t in towns:
        g = ImageOps.grayscale(Image.open(os.path.join(H, 'raw', picks()[t]))); k = DEEPER.get(t, 1); g = g.point([round(255 * (v / 255) ** k) for v in range(256)]); im =ImageOps.colorize(g, (32, 20, 12), (236, 220, 192), (150, 121, 92)); im.save(os.path.join(H, 'toned', t + '.png'))
        small = im.resize((800, 300), Image.LANCZOS)
        for q in range(88, 30, -3):
            b = io.BytesIO(); small.save(b, 'WEBP', quality=q, method=6)
            if b.tell() < 60 * 1024: break
        open(os.path.join(H, 'game', t + '.webp'), 'wb').write(b.getvalue()); dark = sum(g.resize((400, 150)).histogram()[:85]) / 600
        print(f'{t}: {b.tell() // 1024} KB at quality {q}, {dark:.0f}% dark')


def sheet(name, towns, w=1000):
    h, L = w * 3 // 8, 34; im = Image.new('RGB', (w * 2 + 12, (h + L) * len(towns)), 'white'); d = ImageDraw.Draw(im); f = ImageFont.truetype('arial.ttf', 24)
    for i, t in enumerate(towns):
        y = i * (h + L); d.text((8, y + 3), t, fill='black', font=f)
        for x, p in ((0, source(t)), (w + 12, os.path.join(H, 'toned', t + '.png'))): im.paste(Image.open(p).convert('RGB').resize((w, h), Image.LANCZOS), (x, y + L))
    im.save(os.path.join(H, 'review', name + '.png'))


def overview(w=660, cols=4):
    """review/all.png: every game picture, in the size the game loads scaled down a little"""
    h, L = w * 3 // 8, 30; here = 0; rows = -(-len(TOWNS) // cols); im = Image.new('RGB', ((w + 10) * cols, (h + L) * rows), 'white'); d = ImageDraw.Draw(im); f = ImageFont.truetype('arial.ttf', 20)
    for i, t in enumerate(TOWNS):
        if os.path.exists(os.path.join(E, engraving(t))): source(t); here += 1
        x, y = (i % cols) * (w + 10), (i // cols) * (h + L); g = Image.open(os.path.join(H, 'game', t + '.webp')); assert g.size == (800, 300), t
        assert os.path.getsize(os.path.join(H, 'game', t + '.webp')) < 60 * 1024, t
        d.text((x + 5, y + 4), t.replace('_', ' ').title().replace(' Mt', ' MT').replace(' Nm', ' NM'), fill='black', font=f); im.paste(g.convert('RGB').resize((w, h), Image.LANCZOS), (x, y + L))
    im.save(os.path.join(H, 'review', 'all.png')); print(len(TOWNS), 'pictures, all 800 x 300 and under 60 KB;', here, 'engravings here, unchanged')


if __name__ == '__main__':
    if sys.argv[1] == 'overview': overview()
    a = sys.argv[2:]; seed = None
    if '--seed' in a: i = a.index('--seed'); seed = int(a[i + 1]); a = a[:i] + a[i + 2:]
    if sys.argv[1] == 'render': render(a, seed)
    elif sys.argv[1] == 'tone': tone(a or sorted(picks()))
    elif sys.argv[1] == 'sheet': sheet(a[0], a[1:])
