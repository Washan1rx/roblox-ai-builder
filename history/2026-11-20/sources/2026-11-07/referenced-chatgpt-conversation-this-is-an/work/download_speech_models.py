import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
plan = json.loads((ROOT / 'speech-install-plan.json').read_text(encoding='utf-8'))
package_bytes = 125_000_000  # Conservative allowance for cached wheel downloads and metadata.
jobs = [
    ('rhasspy/piper-voices', 'ru/ru_RU/irina/medium', 'piper',
     ['ru_RU-irina-medium.onnx', 'ru_RU-irina-medium.onnx.json', 'MODEL_CARD']),
    ('Systran/faster-whisper-small', '', 'whisper-small',
     ['config.json', 'model.bin', 'tokenizer.json', 'vocabulary.txt', 'README.md']),
]
downloads = []
for repo, folder, local, names in jobs:
    with urllib.request.urlopen(f'https://huggingface.co/api/models/{repo}?blobs=true', timeout=30) as response:
        info = json.load(response)
    files = {item['rfilename']: item for item in info['siblings']}
    for name in names:
        remote = f'{folder}/{name}' if folder else name
        item = files[remote]
        size = item.get('size', item.get('lfs', {}).get('size'))
        if size is None:
            raise RuntimeError(f'Unknown size: {remote}')
        downloads.append(dict(repo=repo, revision=info['sha'], remote=remote,
                              local=str(ROOT / 'models' / local / name), size=size,
                              sha256=item.get('lfs', {}).get('sha256')))
total = package_bytes + sum(item['size'] for item in downloads)
print(f'Planned total including packages: {total / 1e6:.1f} MB', flush=True)
if total > 1_000_000_000:
    raise RuntimeError('The approved 1 GB budget would be exceeded')
for item in downloads:
    target = Path(item['local'])
    target.parent.mkdir(parents=True, exist_ok=True)
    if target.exists() and target.stat().st_size == item['size']:
        if not item['sha256'] or hashlib.sha256(target.read_bytes()).hexdigest() == item['sha256']:
            print(f'Already present: {target.name}', flush=True)
            continue
    print(f'Downloading {target.name}: {item["size"] / 1e6:.1f} MB', flush=True)
    url = f'https://huggingface.co/{item["repo"]}/resolve/{item["revision"]}/{item["remote"]}'
    count = 0
    digest = hashlib.sha256()
    partial = target.with_name(target.name + '.partial')
    with urllib.request.urlopen(url, timeout=60) as response, partial.open('wb') as output:
        while chunk := response.read(1024 * 1024):
            count += len(chunk)
            if count > item['size']:
                raise RuntimeError('Download larger than declared size')
            digest.update(chunk)
            output.write(chunk)
    if count != item['size']:
        raise RuntimeError('Incomplete download')
    if item['sha256'] and digest.hexdigest() != item['sha256']:
        raise RuntimeError('Model checksum mismatch')
    partial.replace(target)
(ROOT / 'models' / 'speech-models.json').write_text(json.dumps(downloads, indent=2), encoding='utf-8')
print('Models ready; no GPU libraries downloaded.', flush=True)
