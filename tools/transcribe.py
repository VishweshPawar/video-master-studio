#!/usr/bin/env python3
"""Words with times from any audio or video, free and on this computer (faster-whisper).
  tools/venv/bin/python tools/transcribe.py FILE [OUT] [--model small]      writes OUT.json (each word: w, start, end) and OUT.srt
--model medium for noisy sound or Hindi. The first run downloads the model (small: 0.5 GB) from huggingface.co."""
import argparse, json, os
def clock(s): ms = round(s * 1000); return f'{ms // 3600000:02}:{ms // 60000 % 60:02}:{ms // 1000 % 60:02},{ms % 1000:03}'
if __name__ == '__main__':
    P = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); P.add_argument('file'); P.add_argument('out', nargs='?'); P.add_argument('--model', default='small'); A = P.parse_args()
    from faster_whisper import WhisperModel
    out = A.out or os.path.splitext(A.file)[0]; segments, _ = WhisperModel(A.model, device='cpu', compute_type='int8').transcribe(A.file, word_timestamps=True); segments = list(segments)
    words = [dict(w=w.word.strip(), start=round(w.start, 3), end=round(w.end, 3)) for s in segments for w in s.words]
    json.dump(words, open(out + '.json', 'w', encoding='utf8'), indent=1, ensure_ascii=False)
    open(out + '.srt', 'w', encoding='utf8').write('\n'.join(f'{i}\n{clock(s.start)} --> {clock(s.end)}\n{s.text.strip()}\n' for i, s in enumerate(segments, 1)))
    print(f'{len(words)} words, {len(segments)} captions -> {out}.json, {out}.srt')
