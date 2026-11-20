from pathlib import Path
import json
import sys

import soundfile as sf
import torch

project = Path(sys.argv[1])
work = Path(__file__).resolve().parent
out = work / "voice-probes"
out.mkdir(exist_ok=True)
text = json.loads((project / "shorts_pipeline" / "blackout_infographic.json").read_text(encoding="utf-8"))["scenes"][0]["text"]
text += " Если сеть не удержит нагрузку, отключение пойдёт от района к району."

torch.set_num_threads(4)
checkpoint = Path.home() / ".cache/torch/hub/snakers4_silero-models_master/src/silero/model/v5_6_ru.pt"
with checkpoint.open("rb") as file:
    model = torch.package.PackageImporter(file).load_pickle("tts_models", "model")
model.to("cpu")
for speaker in ("eugene", "xenia"):
    try:
        audio = model.apply_tts(text=text, speaker=speaker, sample_rate=24000)
        sf.write(out / f"{speaker}.wav", audio.cpu().numpy(), 24000)
        print(f"Silero {speaker}: {len(audio) / 24000:.2f}s", flush=True)
    except (RuntimeError, ValueError, AssertionError) as error:
        print(f"Silero {speaker}: {error}", flush=True)
del model

from huggingface_hub import hf_hub_download
from f5_tts.model import DiT
from f5_tts.infer.utils_infer import infer_process, load_model, load_vocoder, preprocess_ref_audio_text

repo = "ESpeech/ESpeech-TTS-1_podcaster"
checkpoint = hf_hub_download(repo, "espeech_tts_podcaster.pt", local_files_only=True)
vocab = hf_hub_download(repo, "vocab.txt", local_files_only=True)
model = load_model(
    DiT, dict(dim=1024, depth=22, heads=16, ff_mult=2, text_dim=512, conv_layers=4),
    checkpoint, vocab_file=vocab, device="cuda",
)
vocoder = load_vocoder(device="cuda")
reference = project / "voice_samples" / "denis_reference"
ref_audio, ref_text = preprocess_ref_audio_text(
    str(reference.with_suffix(".wav")), reference.with_suffix(".txt").read_text(encoding="utf-8-sig").strip()
)
audio, sample_rate, _ = infer_process(
    ref_audio, ref_text, text, model, vocoder, speed=1.02, device="cuda",
)
sf.write(out / "denis.wav", audio, sample_rate)
print(f"F5 Denis: {len(audio) / sample_rate:.2f}s", flush=True)
