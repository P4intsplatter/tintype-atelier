"""Fetch the approved files in parallel ranges, resume after a stop, and check each SHA-256."""
import concurrent.futures as cf, hashlib, json, os, subprocess, sys, threading, time, urllib.request

ROOT = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'curl/8'}
CHUNK = 32 * 1024 * 1024
CONNECTIONS = 12
GH = 'https://github.com/leejet/stable-diffusion.cpp/releases/download/master-1307-0a45f1e/'
HF = 'https://huggingface.co/'
FILES = [  # local path, url, (hugging face repo, path) or a sha256
    ('downloads/sd-master-0a45f1e-bin-win-cuda12-x64.zip', GH + 'sd-master-0a45f1e-bin-win-cuda12-x64.zip', 'b5af0f0f6ef5e758646ff217bada1ac2a922890c9ffab1871120efcd1a9f51c7'),
    ('downloads/cudart-sd-bin-win-cu12-x64.zip', GH + 'cudart-sd-bin-win-cu12-x64.zip', 'fe20366827d357c00797eebb58244dddab7fd9a348d70090c3871004c320f38d'),
    ('models/flux2-vae.safetensors', None, ('Comfy-Org/flux2-klein-4B', 'split_files/vae/flux2-vae.safetensors')),
    ('models/flux-2-klein-4b-Q8_0.gguf', None, ('leejet/FLUX.2-klein-4B-GGUF', 'flux-2-klein-4b-Q8_0.gguf')),
    ('models/Qwen3-4B-Q6_K.gguf', None, ('unsloth/Qwen3-4B-GGUF', 'Qwen3-4B-Q6_K.gguf')),
    ('models/ae.safetensors', None, ('Comfy-Org/z_image_turbo', 'split_files/vae/ae.safetensors')),
    ('models/z_image_turbo-Q6_K.gguf', None, ('leejet/Z-Image-Turbo-GGUF', 'z_image_turbo-Q6_K.gguf')),
]
lock = threading.Lock()


def opened(url, headers=None, timeout=60):
    return urllib.request.urlopen(urllib.request.Request(url, headers={**UA, **(headers or {})}), timeout=timeout)


def describe(url, check):
    if isinstance(check, tuple):
        repo, path = check
        tree = json.load(opened(f'{HF}api/models/{repo}/tree/main?recursive=true'))
        entry = next(e for e in tree if e['path'] == path)
        return f'{HF}{repo}/resolve/main/{path}', entry['size'], entry['lfs']['oid']
    with opened(url, {'Range': 'bytes=0-0'}) as r:
        return url, int(r.headers['Content-Range'].split('/')[1]), check


def part(job):
    path, url, size, i, state = job
    start, end = i * CHUNK, min(size, (i + 1) * CHUNK) - 1
    for attempt in range(8):
        try:
            with opened(url, {'Range': f'bytes={start}-{end}'}) as r:
                if r.status != 206:
                    raise OSError(f'status {r.status}')
                with open(path + '.part', 'r+b') as f:
                    f.seek(start)
                    got = 0
                    while block := r.read(1 << 18):
                        f.write(block)
                        got += len(block)
            if got != end - start + 1:
                raise OSError('short read')
            with lock:
                state['done'].append(i)
                with open(path + '.state', 'w') as f:
                    json.dump(state, f)
            return got
        except Exception as e:  # retry any network fault, give up after the last attempt
            if attempt == 7:
                raise
            time.sleep(2 * (attempt + 1))


def main():
    jobs, files = [], []
    for rel, url, check in FILES:
        path = os.path.join(ROOT, rel)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        url, size, sha = describe(url, check)
        files.append((path, size, sha))
        if os.path.exists(path):
            continue
        state = {'size': size, 'done': []}
        if os.path.exists(path + '.state') and os.path.exists(path + '.part'):
            state = json.load(open(path + '.state'))
        else:
            open(path + '.part', 'wb').close()  # sparse, so Windows does not fill the whole file with zeros first
            subprocess.run(['fsutil', 'sparse', 'setflag', path + '.part'], check=True, stdout=subprocess.DEVNULL)
            with open(path + '.part', 'r+b') as f:
                f.seek(size - 1)
                f.write(b'\0')
        jobs += [(path, url, size, i, state) for i in range((size + CHUNK - 1) // CHUNK) if i not in state['done']]
    total, got, t0, last = sum(min(j[2], (j[3] + 1) * CHUNK) - j[3] * CHUNK for j in jobs), 0, time.time(), 0
    print(f'{total / 2**30:.2f} GB to fetch in {len(jobs)} parts', flush=True)
    with cf.ThreadPoolExecutor(CONNECTIONS) as pool:
        for n in cf.as_completed([pool.submit(part, j) for j in jobs]):
            got += n.result()
            if time.time() - last > 20:
                last = time.time()
                rate = got / (last - t0)
                print(f'{got / 2**30:.2f} GB, {rate / 2**20:.1f} MB/s, {(total - got) / rate / 60:.0f} min left', flush=True)

    def verify(item):
        path, size, sha = item
        src = path if os.path.exists(path) else path + '.part'
        with open(src, 'rb') as f:
            ok = hashlib.file_digest(f, 'sha256').hexdigest() == sha and os.path.getsize(src) == size
        if ok and src != path:
            os.replace(src, path)
            os.remove(path + '.state')
        return ok, os.path.basename(path)
    with cf.ThreadPoolExecutor(3) as pool:
        results = list(pool.map(verify, files))
    for ok, name in results:
        print('OK ' if ok else 'BAD', name, flush=True)
    sys.exit(0 if all(ok for ok, _ in results) else 1)


main()
