"""reink.py OUTPREFIX WxH SEED COUNT TEXTFILE REF [REF2]: FLUX.2 klein redraws a finished layout as line engraving, on this computer"""
import glob, os, subprocess, sys, time
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); M = os.path.join(R, 'models'); dst, size, seed, count, text = sys.argv[1:6]; w, h = size.split('x'); t = time.time()
a = [os.path.join(R, 'bin', 'sd-cli.exe'), '--llm', os.path.join(M, 'Qwen3-4B-Q6_K.gguf'), '--offload-to-cpu', '--vae-tiling', '--cfg-scale', '1.0', '--sampling-method', 'euler', '--steps', '4', '-W', w, '-H', h, '-s', seed, '-b', count,
     '-o', dst + '_raw.png', '-p', ' '.join(open(text, encoding='utf-8-sig').read().split()), '--vae', os.path.join(M, 'flux2-vae.safetensors'), '--diffusion-model', os.path.join(M, 'flux-2-klein-4b-Q8_0.gguf')] + [x for p in sys.argv[6:] for x in ('-r', p)]
r = subprocess.run(a, capture_output=True, text=True, errors='replace', timeout=500); f = sorted(glob.glob(dst + '_raw*.png'), key=lambda p: (len(p), p))
for k, p in enumerate(f): os.replace(p, f'{dst}_s{int(seed) + k}.png')
print(len(f), 'pictures', '%.0f s' % (time.time() - t)); 
if not f: print((r.stdout + r.stderr)[-1200:])
