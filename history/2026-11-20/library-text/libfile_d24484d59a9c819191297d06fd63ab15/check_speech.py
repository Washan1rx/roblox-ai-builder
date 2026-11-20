import json
from pathlib import Path
import sys
import numpy as np
import librosa
import torch
from transformers import WhisperForConditionalGeneration, WhisperProcessor

torch.set_num_threads(4)
cache = Path(__file__).resolve().parent / "asr-cache"
processor = WhisperProcessor.from_pretrained("openai/whisper-small", cache_dir=cache)
model = WhisperForConditionalGeneration.from_pretrained("openai/whisper-small", cache_dir=cache).eval()
print("ASR ready", flush=True)
for folder in sys.argv[1:]:
    run = Path(folder)
    if not (run / "voice.wav").exists():
        print("Audio not ready:", folder, flush=True)
        continue
    audio, sr = librosa.load(run / "voice.wav", sr=16000)
    timings = json.loads((run / "timing.json").read_text(encoding="utf-8"))
    scenes = json.loads((run / "plan.json").read_text(encoding="utf-8"))["scenes"]
    report = []
    for index, (scene, timing) in enumerate(zip(scenes, timings)):
        chunk = audio[round(timing["start"]*sr):round(timing["end"]*sr)]
        inputs = processor(chunk, sampling_rate=sr, return_tensors="pt", return_attention_mask=True)
        with torch.inference_mode():
            tokens = model.generate(input_features=inputs.input_features,
                                    attention_mask=inputs.attention_mask,
                                    language="ru", task="transcribe", max_new_tokens=180)
        transcript = processor.batch_decode(tokens, skip_special_tokens=True)[0]
        item = {"scene":index+1,"expected":scene["text"],"heard":transcript}
        report.append(item)
        print(json.dumps(item, ensure_ascii=False), flush=True)
    (run / "speech-check.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
