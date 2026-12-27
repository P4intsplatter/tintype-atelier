"""spot.py: changes one spot of a finished engraving and leaves every other pixel as it was.
  spot.py try JOB.json                     redraws the job's box with FLUX.2 klein, enlarged to 2048 x 768, once per seed; makes review/<name>_tries.png
  spot.py place JOB.json SEED              pastes that try back through the job's area with a soft edge; writes the job's "out"
Job: {"name": "yankton_stacks", "from": "...png", "out": "...png", "box": [x0, y0, x1, y1], "seeds": [1, 2], "text": "what to change", "area": [[[x, y], ...], ...], "keep": [[[x, y], ...]], "refs": []}
File names are counted from the top folder. Everything is in 2048 x 768 pixels. "area": what may change; "keep": holes in it (a person). "refs": more pictures for the model to look at, already 2048 x 768. "onto": the picture to paste into, when it is not "from"."""
import json, os, subprocess, sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); import setup_python; setup_python.enter()      # into the project's own Python (.venv), before numpy and Pillow load
from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont
import photo as A
H = A.H; j = json.load(open(sys.argv[2], encoding='utf-8')); n = j['name']; S = os.path.join(H, 'spots'); os.makedirs(S, exist_ok=True); box = j['box']; at = lambda p: os.path.join(os.path.dirname(H), p); src = Image.open(at(j['from'])).convert('L'); assert src.size == (2048, 768), src.size
tried = lambda s: os.path.join(S, f'{n}_s{s}.png')


def attempt():
    c = os.path.join(S, n + '_crop.png'); w = os.path.join(S, n + '.txt'); src.crop(box).resize((2048, 768), Image.LANCZOS).save(c); open(w, 'w', encoding='utf-8').write(j['text'])
    for s in j['seeds']:
        if os.path.exists(tried(s)): continue
        A.take()
        try: r = subprocess.run([sys.executable, os.path.join(A.E, 'galveston-v2', 'reink.py'), os.path.join(S, n), '2048x768', str(s), '1', w, c, *map(at, j.get('refs', []))], capture_output=True, text=True)
        finally: A.drop(os.getpid())
        print(n, s, r.stdout.strip()[-300:], r.stderr.strip()[-300:], flush=True)
    have = [None] + [s for s in j['seeds'] if os.path.exists(tried(s))]; w_ = 1000; h = 375; f = ImageFont.truetype('arial.ttf', 22); T = Image.new('L', (w_ * 2 + 10, (h + 30) * -(-len(have) // 2)), 255); d = ImageDraw.Draw(T)
    for i, s in enumerate(have): x, y = i % 2 * (w_ + 10), i // 2 * (h + 30); d.text((x + 5, y + 2), f'seed {s}' if s else 'before', fill=0, font=f); T.paste(Image.open(tried(s) if s else c).convert('L').resize((w_, h), Image.LANCZOS), (x, y + 28))
    T.save(os.path.join(H, 'review', n + '_tries.png'))


def place(seed):
    src = Image.open(at(j.get('onto', j['from']))).convert('L')
    new = Image.open(tried(seed)).convert('L').resize((box[2] - box[0], box[3] - box[1]), Image.LANCZOS); full = src.copy(); full.paste(new, box[:2]); m = Image.new('L', src.size); d = ImageDraw.Draw(m)
    for q in j['area']: d.polygon([tuple(p) for p in q], fill=255)
    for q in j.get('keep', []): d.polygon([tuple(p) for p in q], fill=0)
    lim = Image.new('L', src.size); ImageDraw.Draw(lim).rectangle((box[0] + 4 if box[0] else 0, box[1] + 4 if box[1] else 0, box[2] - 5 if box[2] < 2048 else 2048, box[3] - 5 if box[3] < 768 else 768), fill=255)
    m = ImageChops.darker(m.filter(ImageFilter.GaussianBlur(j.get('soft', 4))), lim.filter(ImageFilter.GaussianBlur(1.5))); out = src.copy(); out.paste(full, (0, 0), m); out.save(at(j['out']))
    df = ImageChops.difference(src, out).point(lambda v: 255 if v else 0); print(n, seed, 'changed only inside', df.getbbox(), f'{100 * df.histogram()[255] / 2048 / 768:.1f}% of the picture')


if __name__ == '__main__': attempt() if sys.argv[1] == 'try' else place(int(sys.argv[3]))
