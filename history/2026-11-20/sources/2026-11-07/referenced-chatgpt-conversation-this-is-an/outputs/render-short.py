"""Render one generated picture with a slow zoom, local narration and subtitles."""
import argparse
import importlib.util
import math
from pathlib import Path
import shutil
import subprocess
import tempfile
import wave

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('speech_stage', HERE / 'speech-stage.py')
speech = importlib.util.module_from_spec(spec)
spec.loader.exec_module(speech)


def render(image, speech_dir, output):
    image, speech_dir, output = Path(image).resolve(), Path(speech_dir).resolve(), Path(output).resolve()
    if output.exists():
        raise FileExistsError(output)
    wav = speech_dir / 'narration.wav'
    srt = speech_dir / 'subtitles.srt'
    for source in (image, wav, srt):
        if not source.is_file():
            raise FileNotFoundError(source)
    with wave.open(str(wav), 'rb') as source:
        duration = source.getnframes() / source.getframerate()
    frames = math.ceil(duration * 30)
    output.parent.mkdir(parents=True, exist_ok=True)
    filters = (
        'scale=1200:2134:force_original_aspect_ratio=increase,crop=1200:2134,'
        "zoompan=z='min(zoom+0.0004,1.10)':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':"
        f'd={frames}:s=1080x1920:fps=30,'
        "subtitles=subtitles.srt:charenc=UTF-8:force_style='FontName=Arial,FontSize=12,"
        'PrimaryColour=&H00FFFFFF,OutlineColour=&H00202020,BorderStyle=1,Outline=2,'
        "Shadow=0,Alignment=2,MarginV=48'"
    )
    with tempfile.TemporaryDirectory(prefix='render-', dir=HERE.parent / 'work') as temp:
        shutil.copyfile(srt, Path(temp) / 'subtitles.srt')
        subprocess.run([speech.ffmpeg_path(), '-hide_banner', '-loglevel', 'error', '-n',
                        '-i', str(image), '-i', str(wav), '-vf', filters, '-t', str(duration),
                        '-c:v', 'libx264', '-preset', 'fast', '-crf', '21', '-pix_fmt', 'yuv420p',
                        '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart', str(output)],
                       cwd=temp, check=True)
    print(f'Video ready: {output}', flush=True)
    return output


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--image', type=Path, required=True)
    parser.add_argument('--speech-dir', type=Path, required=True)
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    render(args.image, args.speech_dir, args.output)
