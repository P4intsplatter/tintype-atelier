"""Let Z-Image redraw the surface of a code-drawn engraving, on this computer.
Usage: mix.py SOURCE.png OUTDIR job [job ...]     job = softness:strength:seed   (softness = blur in px before redrawing)"""
import base64, io, json, os, subprocess, sys, time, urllib.request
from PIL import Image, ImageFilter
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); M = os.path.join(ROOT, 'models'); PORT = '8371'; URL = 'http://127.0.0.1:' + PORT
TEXT = (
    "Deadwood, Dakota Territory, 1876, in a narrow Black Hills gulch. At the left a steep grassy hillside in deep shadow, with two tree stumps and "
    "scattered dark pines. In front of it a bearded miner in a pale hat and braces bends to shovel gravel into a long wooden plank sluice on "
    "trestles, with a small heap of gravel and a wooden bucket beside him. At the creek a miner in a pale hat and dark waistcoat kneels and "
    "dips a gold pan in the water. A shallow rocky creek runs from the far town to the front. On its right bank an old miner in a cap leans "
    "over a wooden rocker box. A man in a slouch hat leads one pack mule loaded with a canvas bundle. In front at the right a bearded "
    "prospector in a broad black hat walks to the left with a pickaxe on his shoulder and a pan in his hand. A canvas tent and a log cabin "
    "stand by the creek. A muddy rutted street lined with rough plank buildings winds away. At the right a large false-front wooden saloon "
    "with a porch, its painted sign reads \"No. 10 SALOON\"; one townsman in a bowler hat stands on the porch and one man sits on a keg. "
    "Beyond it a log cabin and a two-storey wooden building with a sign that reads \"HOTEL\". Dry summer grass and pines on the hills behind, thin chimney smoke. ")
STYLE = ("Black ink on white paper, an 1870s wood engraving from an illustrated newspaper, fine engraved lines, crisp hatching that follows the "
         "form, weathered wood grain, natural folds in the clothes, deep black shadows, open white paper in the sunlit ground and sky. Monochrome.")


def b64(im):
    f = io.BytesIO(); im.save(f, 'PNG'); return base64.b64encode(f.getvalue()).decode()


if __name__ == '__main__':
    src, out = Image.open(sys.argv[1]).convert('RGB').resize((1536, 576)), sys.argv[2]; os.makedirs(out, exist_ok=True)
    log = open(os.path.join(out, 'server.log'), 'w')
    server = subprocess.Popen([os.path.join(ROOT, 'bin', 'sd-server.exe'), '--listen-port', PORT, '--diffusion-model', os.path.join(M, 'z_image_turbo-Q6_K.gguf'),
                               '--vae', os.path.join(M, 'ae.safetensors'), '--llm', os.path.join(M, 'Qwen3-4B-Q6_K.gguf'), '--offload-to-cpu'], stdout=log, stderr=log)
    try:
        for _ in range(120):
            try: urllib.request.urlopen(URL + '/sdcpp/v1/capabilities', timeout=5).read(); break
            except OSError: time.sleep(1)
        for job in sys.argv[3:]:
            soft, st, seed = job.split(':'); t0 = time.time()
            im = src.filter(ImageFilter.GaussianBlur(float(soft))) if float(soft) else src
            body = {'prompt': TEXT + STYLE, 'init_images': [b64(im)], 'denoising_strength': float(st), 'width': 1536, 'height': 576, 'steps': 12,
                    'cfg_scale': 1.0, 'sampler_name': 'euler', 'seed': int(seed), 'batch_size': 1}
            r = urllib.request.urlopen(urllib.request.Request(URL + '/sdapi/v1/img2img', json.dumps(body).encode(), {'Content-Type': 'application/json'}), timeout=400)
            Image.open(io.BytesIO(base64.b64decode(json.load(r)['images'][0]))).convert('L').save(os.path.join(out, f'mix_b{soft}_d{st}_s{seed}.png'))
            print(job, '%.0f s' % (time.time() - t0), flush=True)
    finally:
        server.terminate(); server.wait(20)
