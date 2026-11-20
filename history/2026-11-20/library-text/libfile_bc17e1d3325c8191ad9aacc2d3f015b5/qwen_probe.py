from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent / "qwen-runtime"))
import torch
import soundfile as sf
from qwen_tts import Qwen3TTSModel
from huggingface_hub import snapshot_download
torch.set_num_threads(4)
torch.manual_seed(42)
folder=snapshot_download("Qwen/Qwen3-TTS-12Hz-1.7B-Base")
print("Downloaded model",flush=True)
model=Qwen3TTSModel.from_pretrained(folder,device_map="cuda:0",dtype=torch.bfloat16,attn_implementation="sdpa")
root=Path(r"C:\Users\vladr\AI-Cartoon-Studio")
wavs,sr=model.generate_voice_clone(
 text="Представьте: вечер, вы едете домой. И вдруг в городе гаснет свет. Что произойдёт дальше?",
 language="Russian",ref_audio=str(root/"voice_samples/reference_f5.wav"),
 ref_text=(root/"voice_samples/reference_f5.txt").read_text(encoding="utf-8-sig").strip(),
 max_new_tokens=1024,
)
sf.write(Path(__file__).parent/"qwen-probe.wav",wavs[0],sr)
print("Qwen sample ready",sr,len(wavs[0])/sr,flush=True)
