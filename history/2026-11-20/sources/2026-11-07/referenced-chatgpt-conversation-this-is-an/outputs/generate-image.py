"""Generate one local image through the installed ComfyUI API; no downloads."""
import argparse
import json
from pathlib import Path
import time
import urllib.parse
import urllib.request
import uuid

BASE = 'http://127.0.0.1:8188'
CHECKPOINT = 'v1-5-pruned-emaonly-fp16.safetensors'


def api(path, body=None):
    data = None if body is None else json.dumps(body).encode('utf-8')
    request = urllib.request.Request(BASE + path, data=data,
                                     headers={'Content-Type': 'application/json'})
    with urllib.request.urlopen(request, timeout=30) as response:
        payload = response.read()
        return json.loads(payload) if payload else {}


def generate(prompt, output, seed=42, steps=24, unload=True):
    output = Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    graph = {
        '4': {'class_type': 'CheckpointLoaderSimple', 'inputs': {'ckpt_name': CHECKPOINT}},
        '5': {'class_type': 'EmptyLatentImage', 'inputs': {'width': 512, 'height': 896, 'batch_size': 1}},
        '6': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['4', 1], 'text': prompt}},
        '7': {'class_type': 'CLIPTextEncode', 'inputs': {'clip': ['4', 1], 'text': 'text, watermark, logo, blurry, low quality, distorted'}},
        '3': {'class_type': 'KSampler', 'inputs': {'model': ['4', 0], 'positive': ['6', 0],
              'negative': ['7', 0], 'latent_image': ['5', 0], 'seed': seed, 'steps': steps,
              'cfg': 7.0, 'sampler_name': 'euler', 'scheduler': 'normal', 'denoise': 1.0}},
        '8': {'class_type': 'VAEDecode', 'inputs': {'samples': ['3', 0], 'vae': ['4', 2]}},
        '9': {'class_type': 'SaveImage', 'inputs': {'images': ['8', 0], 'filename_prefix': 'shorts/scene'}},
    }
    started = time.perf_counter()
    reply = api('/prompt', {'prompt': graph, 'client_id': str(uuid.uuid4())})
    if reply.get('node_errors'):
        raise RuntimeError(reply['node_errors'])
    prompt_id = reply['prompt_id']
    print(f'ComfyUI job: {prompt_id}', flush=True)
    deadline = time.monotonic() + 600
    while time.monotonic() < deadline:
        history = api('/history/' + prompt_id).get(prompt_id)
        if history:
            if history.get('status', {}).get('status_str') == 'error':
                raise RuntimeError(history['status'])
            images = history.get('outputs', {}).get('9', {}).get('images', [])
            if images:
                query = urllib.parse.urlencode(images[0])
                output.parent.mkdir(parents=True, exist_ok=True)
                with urllib.request.urlopen(BASE + '/view?' + query, timeout=30) as response:
                    output.write_bytes(response.read())
                metadata = dict(prompt=prompt, seed=seed, steps=steps,
                                seconds=time.perf_counter() - started, prompt_id=prompt_id,
                                checkpoint=CHECKPOINT, workflow=graph)
                output.with_suffix('.json').write_text(json.dumps(metadata, indent=2, ensure_ascii=False), encoding='utf-8')
                if unload:
                    api('/free', {'unload_models': True, 'free_memory': True})
                print(f'Image ready in {metadata["seconds"]:.1f}s: {output}', flush=True)
                return output
            if history.get('status', {}).get('completed'):
                raise RuntimeError('Job completed without an image')
        time.sleep(1)
    raise TimeoutError(f'ComfyUI job timed out: {prompt_id}')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prompt', required=True, help='English image description')
    parser.add_argument('--output', type=Path, required=True)
    parser.add_argument('--seed', type=int, default=42)
    parser.add_argument('--steps', type=int, default=24)
    args = parser.parse_args()
    generate(args.prompt, args.output, args.seed, args.steps)
