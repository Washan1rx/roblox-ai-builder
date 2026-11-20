"""Fetch one pinned checkpoint, enforce the approved total, and verify SHA256."""
from concurrent.futures import ThreadPoolExecutor, as_completed
import hashlib
import json
from pathlib import Path
import threading
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
info = json.loads((ROOT / 'comfy-model-info.json').read_text(encoding='utf-8-sig'))
filename = 'v1-5-pruned-emaonly-fp16.safetensors'
item = next(x for x in info['siblings'] if x['rfilename'] == filename)
size = item['size']
expected_hash = item['lfs']['sha256']
report = json.loads((ROOT / 'comfy-installed-report.json').read_text(encoding='utf-8'))


def wheel_size(entry):
    request = urllib.request.Request(entry['download_info']['url'], method='HEAD')
    with urllib.request.urlopen(request, timeout=40) as response:
        return int(response.headers['Content-Length'])


with ThreadPoolExecutor(max_workers=8) as executor:
    package_bytes = sum(executor.map(wheel_size, report['install']))
# Includes clone, resolver metadata, interrupted CPU wheel and protocol overhead.
allowance = 400_000_000
planned = package_bytes + size + allowance
print(f'Conservative total for this stage: {planned / 1e9:.2f} GB / 8 GB', flush=True)
if planned > 8_000_000_000:
    raise RuntimeError('Would exceed approved download budget')

target = ROOT / 'ComfyUI' / 'models' / 'checkpoints' / filename
partial = target.with_suffix('.safetensors.partial')
state_file = target.with_suffix('.download.json')
target.parent.mkdir(parents=True, exist_ok=True)


def checksum(path):
    result = hashlib.sha256()
    with path.open('rb') as source:
        while chunk := source.read(8 * 1024 * 1024):
            result.update(chunk)
    return result.hexdigest()


if target.exists() and target.stat().st_size == size and checksum(target) == expected_hash:
    print('Verified checkpoint already present', flush=True)
    raise SystemExit(0)

url = f'https://huggingface.co/Comfy-Org/stable-diffusion-1.5/resolve/{info["sha"]}/{filename}'
chunk_size = 32 * 1024 * 1024
ranges = [(start, min(size, start + chunk_size) - 1) for start in range(0, size, chunk_size)]
state = {'revision': info['sha'], 'size': size, 'sha256': expected_hash, 'completed': []}
if partial.exists() and state_file.exists():
    previous = json.loads(state_file.read_text(encoding='utf-8'))
    if all(previous.get(key) == state[key] for key in ('revision', 'size', 'sha256')):
        state = previous
if not partial.exists():
    with partial.open('wb') as output:
        output.truncate(size)
lock = threading.Lock()
last_log = 0


def download_range(bounds):
    global last_log
    start, end = bounds
    if start in state['completed']:
        return
    request = urllib.request.Request(url + f'?download=true&chunk={start}',
                                     headers={'Range': f'bytes={start}-{end}'})
    with urllib.request.urlopen(request, timeout=90) as response:
        expected_range = f'bytes {start}-{end}/{size}'
        if response.status != 206 or response.headers.get('Content-Range') != expected_range:
            raise RuntimeError(f'Server did not honor byte range {start}-{end}')
        count = 0
        with partial.open('r+b') as output:
            output.seek(start)
            while chunk := response.read(1024 * 1024):
                count += len(chunk)
                if count > end - start + 1:
                    raise RuntimeError('Unexpectedly large download')
                output.write(chunk)
        if count != end - start + 1:
            raise RuntimeError('Incomplete download range')
    with lock:
        state['completed'].append(start)
        state_file.write_text(json.dumps(state, indent=2), encoding='utf-8')
        done = sum(min(chunk_size, size - value) for value in state['completed'])
        if time.monotonic() - last_log > 10 or done == size:
            print(f'Checkpoint: {done / 1e6:.0f} / {size / 1e6:.0f} MB', flush=True)
            last_log = time.monotonic()


with ThreadPoolExecutor(max_workers=6) as executor:
    for future in as_completed([executor.submit(download_range, bounds) for bounds in ranges]):
        future.result()
print('Checking model SHA256...', flush=True)
if checksum(partial) != expected_hash:
    raise RuntimeError('Checkpoint checksum mismatch')
partial.replace(target)
summary = dict(repo='Comfy-Org/stable-diffusion-1.5', revision=info['sha'],
               filename=filename, sha256=expected_hash, size=size,
               package_bytes=package_bytes, conservative_total_bytes=planned)
(ROOT.parent / 'outputs' / 'comfy-model.json').write_text(json.dumps(summary, indent=2), encoding='utf-8')
print('Checkpoint verified and ready.', flush=True)
