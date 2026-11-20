from pathlib import Path
import soundfile as sf
import sys
import torch
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from huggingface_hub import snapshot_download

torch.manual_seed(42)
device = "cuda"
ckpt = snapshot_download("ResembleAI/chatterbox", local_files_only=True)
model = ChatterboxMultilingualTTS.from_local(ckpt, device)
text = "Представьте: вечер, вы едете домой. И вдруг в городе гаснет свет. Что произойдёт дальше?"
for label, weight, emotion in (("natural", 0.35, 0.45), ("lively", 0.25, 0.62)):
    audio = model.generate(text, language_id="ru", cfg_weight=weight, exaggeration=emotion, temperature=0.58)
    sf.write(Path(sys.argv[1]) / (label + ".wav"), audio.squeeze().cpu().numpy(), model.sr)
