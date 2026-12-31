"""reink.py: the one place that starts FLUX.2 klein on this computer. It redraws a picture as the text says: a finished layout as line engraving, or an engraving as a photograph.
From other scripts: draw(...). By hand: reink.py OUTPREFIX WxH SEED COUNT TEXTFILE REF [REF2]   makes OUTPREFIX_s<seed>.png and so on, one for each seed from SEED."""
import glob, os, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); M = os.path.join(R, 'models')


def draw(dst, w, h, seed, count, text, refs, mark='_s'):
    """makes dst + mark + seed + .png for count seeds; gives their paths and a line about how it went (with the end of the program's log if any is missing)"""
    t = time.time(); raw = lambda: sorted(glob.glob(glob.escape(dst) + '_raw*.png'), key=lambda p: (len(p), p)); [os.remove(p) for p in raw()]      # left over from a run that was stopped
    a = [os.path.join(R, 'bin', 'sd-cli.exe'), '--llm', os.path.join(M, 'Qwen3-4B-Q6_K.gguf'), '--offload-to-cpu', '--vae-tiling', '--cfg-scale', '1.0', '--sampling-method', 'euler', '--steps', '4', '-W', str(w), '-H', str(h), '-s', str(seed), '-b', str(count),
         '-o', dst + '_raw.png', '-p', ' '.join(text.split()), '--vae', os.path.join(M, 'flux2-vae.safetensors'), '--diffusion-model', os.path.join(M, 'flux-2-klein-4b-Q8_0.gguf')] + [x for p in refs for x in ('-r', p)]
    try: r = subprocess.run(a, capture_output=True, text=True, errors='replace', timeout=300 + 300 * count); log = r.stdout + r.stderr      # a picture takes about 40 s; the limit is only for a program that hangs
    except subprocess.TimeoutExpired: log = 'stopped: it took far too long'
    out = [f'{dst}{mark}{seed + k}.png' for k in range(len(raw()))]
    for p, q in zip(raw(), out): os.replace(p, q)
    return out, f'{len(out)} pictures {time.time() - t:.0f} s' + ('' if len(out) >= count else '\n' + log[-1200:])


if __name__ == '__main__': w, h = sys.argv[2].split('x'); print(draw(sys.argv[1], w, h, int(sys.argv[3]), int(sys.argv[4]), open(sys.argv[5], encoding='utf-8-sig').read(), sys.argv[6:])[1])
