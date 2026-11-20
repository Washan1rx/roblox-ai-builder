"""Local Russian narration and subtitles. Uses installed models; never downloads."""
import argparse
from difflib import SequenceMatcher
import gc
import json
import os
import re
from pathlib import Path
import shutil
import subprocess
import time
import wave

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / 'work' / 'models'
os.environ['HF_HUB_OFFLINE'] = '1'


def timestamp(seconds):
    ms = max(0, round(seconds * 1000))
    hours, ms = divmod(ms, 3600000)
    minutes, ms = divmod(ms, 60000)
    seconds, ms = divmod(ms, 1000)
    return f'{hours:02}:{minutes:02}:{seconds:02},{ms:03}'


def ffmpeg_path():
    found = shutil.which('ffmpeg')
    if found:
        return found
    roots = [Path(os.environ['LOCALAPPDATA']), Path.home() / 'AppData' / 'Local']
    for root in roots:
        packages = root / 'Microsoft' / 'WinGet' / 'Packages'
        matches = list(packages.glob('Gyan.FFmpeg.Essentials*/**/bin/ffmpeg.exe'))
        if matches:
            return str(matches[0])
    raise FileNotFoundError('FFmpeg is not installed')


def source_words_with_timings(text, recognized_words, duration):
    """Use the known narration for captions; ASR supplies approximate word timing."""
    normalize = lambda value: re.sub(r'[^\w]', '', value.lower().replace('ё', 'е'))
    source = []
    for token in text.split():
        if normalize(token):
            source.append(token)
        elif source:
            source[-1] += ' ' + token
    recognized_words = [word for word in recognized_words if normalize(word['text'])]
    if not source or not recognized_words:
        raise RuntimeError('No usable words for subtitle alignment')
    matcher = SequenceMatcher(None, [normalize(t) for t in source],
                              [normalize(w['text']) for w in recognized_words], autojunk=False)
    aligned = []
    for operation, first, last, rec_first, rec_last in matcher.get_opcodes():
        if operation == 'insert':
            continue
        if operation == 'equal':
            for index, recognized in zip(range(first, last), recognized_words[rec_first:rec_last]):
                aligned.append(dict(start=recognized['start'], end=recognized['end'], text=source[index]))
            continue
        if rec_first < rec_last:
            start, end = recognized_words[rec_first]['start'], recognized_words[rec_last - 1]['end']
        else:
            start = recognized_words[rec_first - 1]['end'] if rec_first else 0.0
            end = recognized_words[rec_first]['start'] if rec_first < len(recognized_words) else duration
        weights = [max(1, len(normalize(token))) for token in source[first:last]]
        total, elapsed = sum(weights), 0
        for token, weight in zip(source[first:last], weights):
            begin = start + max(0, end - start) * elapsed / total
            elapsed += weight
            finish = start + max(0, end - start) * elapsed / total
            aligned.append(dict(start=begin, end=finish, text=token))
    return aligned


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('text_file', type=Path)
    parser.add_argument('--output-dir', type=Path, default=ROOT / 'outputs' / 'speech-demo')
    parser.add_argument('--video', action='store_true', help='Create a plain-background vertical preview')
    args = parser.parse_args()
    text = args.text_file.read_text(encoding='utf-8-sig').strip()
    if not text:
        parser.error('The text file is empty')
    out = args.output_dir.resolve()
    out.mkdir(parents=True, exist_ok=True)
    for name in ('narration.wav', 'subtitles.srt', 'timing.json', 'narration.txt', 'preview.mp4'):
        if (out / name).exists():
            parser.error(f'Output already exists: {out / name}. Choose a new --output-dir.')
    voice_file = MODELS / 'piper' / 'ru_RU-irina-medium.onnx'
    whisper_dir = MODELS / 'whisper-small'
    for model_file in (voice_file, Path(str(voice_file) + '.json'), whisper_dir / 'model.bin'):
        if not model_file.exists():
            raise FileNotFoundError(f'Missing local model: {model_file}')

    from piper import PiperVoice
    start = time.perf_counter()
    print('Synthesizing Russian narration on CPU...', flush=True)
    voice = PiperVoice.load(voice_file, use_cuda=False)
    with wave.open(str(out / 'narration.wav'), 'wb') as wav:
        voice.synthesize_wav(text, wav)
    del voice
    gc.collect()
    with wave.open(str(out / 'narration.wav'), 'rb') as wav:
        duration = wav.getnframes() / wav.getframerate()
    tts_seconds = time.perf_counter() - start
    print(f'Narration: {duration:.2f}s; generated in {tts_seconds:.2f}s', flush=True)

    from faster_whisper import WhisperModel
    start = time.perf_counter()
    print('Recognizing words on CPU (int8)...', flush=True)
    model = WhisperModel(str(whisper_dir), device='cpu', compute_type='int8',
                         cpu_threads=4, num_workers=1, local_files_only=True)
    segments, _ = model.transcribe(str(out / 'narration.wav'), language='ru',
                                   beam_size=5, word_timestamps=True,
                                   condition_on_previous_text=False)
    words, recognized = [], []
    for segment in segments:
        recognized.append(segment.text.strip())
        for word in segment.words or []:
            words.append(dict(start=word.start, end=word.end, text=word.word.strip()))
    if not words:
        raise RuntimeError('No words recognized; check narration.wav')
    raw_words = words
    words = source_words_with_timings(text, raw_words, duration)
    cues, group = [], []
    for word in words:
        group.append(word)
        line = ' '.join(item['text'] for item in group)
        if len(group) >= 5 or len(line) >= 32 or word['text'].endswith(('.', '!', '?')):
            cues.append(group)
            group = []
    if group:
        cues.append(group)
    srt = []
    for number, cue in enumerate(cues, 1):
        begin = cue[0]['start']
        end = max(begin + 0.02, cue[-1]['end'])
        srt.append(f'{number}\n{timestamp(begin)} --> {timestamp(end)}\n' +
                   ' '.join(word['text'] for word in cue) + '\n')
    (out / 'subtitles.srt').write_text('\n'.join(srt), encoding='utf-8')
    (out / 'narration.txt').write_text(text + '\n', encoding='utf-8')
    report = dict(duration=duration, tts_seconds=tts_seconds,
                  recognition_seconds=time.perf_counter() - start,
                  recognized_text=' '.join(recognized), words=words, asr_words=raw_words,
                  subtitle_method='source_text_with_approximate_asr_timings')
    (out / 'timing.json').write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding='utf-8')
    del model
    gc.collect()
    if args.video:
        print('Rendering vertical preview...', flush=True)
        subtitle_filter = ("subtitles=subtitles.srt:charenc=UTF-8:force_style="
                           "'FontName=Arial,FontSize=12,PrimaryColour=&H00FFFFFF,"
                           "OutlineColour=&H00202020,BorderStyle=1,Outline=2,"
                           "Shadow=0,Alignment=2,MarginV=48'")
        subprocess.run([ffmpeg_path(), '-hide_banner', '-loglevel', 'error', '-n',
                        '-f', 'lavfi', '-i', 'color=c=0x142238:s=1080x1920:r=30',
                        '-i', 'narration.wav', '-t', str(duration),
                        '-vf', subtitle_filter, '-c:v', 'libx264', '-preset', 'veryfast',
                        '-crf', '23', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '128k',
                        '-movflags', '+faststart', 'preview.mp4'], cwd=out, check=True)
    print(json.dumps(report, ensure_ascii=False, indent=2), flush=True)
    print(f'Finished: {out}', flush=True)


if __name__ == '__main__':
    main()
