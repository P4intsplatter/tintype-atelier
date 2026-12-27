"""patch.py JOBS.json: redraw single spots enlarged with Z-Image (one model load for all of them), then use them as parts in picks.json.
Each job: {"town": "dodge_city", "name": "x1", "from": "layout" | "v13" | "joined", "box": [x0, y0, x1, y1], "text": "what is there", "strength": .5, "seed": 1}   (units 1536 x 576; the box is widened to 8 : 3)
Writes towns/<town>/versions/<name>.png: the "from" picture with only that box redrawn, and towns/_patches.png with every spot side by side."""
import json, os, sys, time
import run as R
from PIL import Image, ImageDraw, ImageFilter
R.REDO, R.cmd = False, 'patch'; root = os.path.join(R.HOME, 'towns'); jobs = R.rj(sys.argv[1]); cells = []; t0 = time.time()
with R.Gpu(), R.Zimage() as z:
    for j in jobs:
        t = R.Town(root, j['town']); f = j['from']; src = Image.open(t.p(f + '.png') if f in ('layout', 'joined') else t.p('versions', f + '.png')).convert('L').resize((R.W, R.H), Image.LANCZOS); x0, y0, x1, y1 = j['box']
        w = max(x1 - x0, (y1 - y0) * 8 / 3); h = w * 3 / 8; x = min(max(0, (x0 + x1 - w) / 2), R.W - w); y = min(max(0, (y0 + y1 - h) / 2), R.H - h); b = [round(v) for v in (x, y, x + w, y + h)]
        im = src.crop(b).resize((R.W, R.H), Image.LANCZOS); im = im.filter(ImageFilter.GaussianBlur(2.5)) if f == 'layout' else im; out = t.p('versions', j['name'] + '.png'); z.draw(im, j['text'].rstrip('. ') + '. ' + R.PLAIN, j['strength'], j['seed'], out)
        new = R.norm(Image.open(out)); src = R.norm(src); src.paste(new.resize((b[2] - b[0], b[3] - b[1]), Image.LANCZOS), b[:2]); src.save(out); cells += [(f"{j['town']} {j['name']} {b}", new.resize((766, 287), Image.LANCZOS))]; print(j['town'], j['name'], b, flush=True)
S = Image.new('L', (R.W, 316 * ((len(cells) + 1) // 2)), 255); d = ImageDraw.Draw(S)
for i, (n, c) in enumerate(cells): S.paste(c, (i % 2 * 770, i // 2 * 316 + 26)); d.text((i % 2 * 770 + 4, i // 2 * 316 + 2), n, fill=0, font=R.F(18))
S.save(os.path.join(root, '_patches.png')); print(f'{len(jobs)} spots, {time.time() - t0:.0f} s')
