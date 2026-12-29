"""ONE-TIME helper (already run; results are in sound/assets). Needs the fluidsynth CLI + MuseScore_General.sf3 (MIT licence).
   python build_assets.py /path/MuseScore_General.sf3
Renders single notes to small FLAC banks, so music.py / sfx.py later need numpy + scipy + soundfile only (works on Windows)."""
import sys, struct, subprocess, json, os, tempfile, numpy as np, soundfile as sf
from dsp import *
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
# name: (bank, program, notes, velocities, hold seconds, tail seconds, stereo)
I = {
 'piano': (0, 0, range(33, 97, 3), (45, 80, 110), 3.2, .8, 1), 'marimba': (0, 12, range(45, 97, 3), (60, 105), .3, 1.4, 0),
 'xylo': (0, 13, range(65, 101, 4), (90,), .2, .8, 0), 'pizz': (0, 45, range(36, 88, 3), (60, 105), .3, 1.0, 1),
 'celesta': (0, 8, range(60, 102, 4), (80,), 1.2, 1.2, 0), 'glock': (0, 9, range(72, 104, 4), (80,), 1.0, 1.6, 0),
 'strings': (0, 49, range(36, 90, 3), (80,), 6.0, 1.6, 1), 'spicc': (0, 48, range(36, 90, 3), (90,), .16, .7, 1),
 'trem': (0, 44, range(40, 90, 4), (80,), 6.0, 1.0, 1), 'harp': (0, 46, range(40, 96, 4), (85,), 1.5, 1.6, 1),
 'bassoon': (0, 70, range(34, 64, 3), (85,), 1.4, .3, 0), 'clarinet': (0, 71, range(50, 86, 3), (80,), 1.8, .3, 0),
 'flute': (0, 73, range(60, 96, 4), (80,), 2.0, .4, 0), 'horns': (0, 60, range(40, 74, 4), (85,), 4.0, 1.0, 1),
 'choir': (0, 52, range(48, 80, 4), (75,), 5.0, 1.2, 1), 'timp': (0, 47, range(36, 56, 4), (70, 115), 1.5, 1.6, 0),
 'woodblock': (0, 115, (60, 67, 72, 77), (95,), .1, .5, 0), 'temple': (1, 115, (60, 64, 67, 72), (95,), .1, .5, 0),
 'uke': (8, 24, range(55, 82, 3), (80,), .8, .8, 0), 'contrabass': (50, 45, range(28, 55, 3), (90,), .4, 1.0, 0),
 'revcym': (0, 119, (60,), (90,), 3.0, .5, 1), 'applause': (0, 126, (60, 64, 67), (100,), 5.0, 1.0, 1), 'taiko': (0, 116, (40, 48, 55), (100,), .5, 1.6, 0),
 'kit': (128, 0, (35, 37, 39, 42, 46, 49, 51, 54, 55, 56, 69, 70, 75, 76, 77, 81), (100,), .2, 2.2, 1), 'brush': (128, 40, (36, 38, 39, 40, 42), (90,), .3, .9, 1),
 'orchkit': (128, 48, (35, 36, 57, 59), (100,), .3, 3.0, 1),
}
def vlq(n):
    b = [n & 127]; n >>= 7
    while n: b.append((n & 127) | 128); n >>= 7
    return bytes(reversed(b))
def render(sf2, bank, prog, notes, vels, hold, tail):
    ev = b''; ch = 9 if bank == 128 else 0; tpq = 480; tk = lambda s: int(round(s * 960))   # 120 bpm
    if bank != 128: ev += b'\0' + bytes([0xB0, 0, bank]) + b'\0' + bytes([0xB0, 32, 0])
    ev += b'\0' + bytes([0xC0 | ch, prog]); d = tk(.5); seq = [(n, v) for n in notes for v in vels]
    for n, v in seq: ev += vlq(d) + bytes([0x90 | ch, n, v]) + vlq(tk(hold)) + bytes([0x80 | ch, n, 0]); d = tk(tail)
    ev += vlq(tk(tail + 1)) + b'\xff\x2f\0'
    mid = b'MThd' + struct.pack('>IHHH', 6, 0, 1, tpq) + b'MTrk' + struct.pack('>I', len(ev)) + ev
    with tempfile.TemporaryDirectory() as t:
        open(t + '/a.mid', 'wb').write(mid)
        subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '.5', '-r', '48000', '-o', 'synth.midi-bank-select=gm' if bank == 128 else 'synth.midi-bank-select=gs', '-F', t + '/a.wav', sf2, t + '/a.mid'], check=True, capture_output=True)
        x, _ = sf.read(t + '/a.wav')
    return x, seq
if __name__ == '__main__':
    idx = {}
    for name, (b, p, notes, vels, hold, tail, st) in I.items():
        x, seq = render(sys.argv[1], b, p, list(notes), vels, hold, tail); segs = []; pos = 0; meta = []
        for k, (n, v) in enumerate(seq):
            a = N(.5 + k * (hold + tail)); s = x[a:a + N(hold + tail)]
            if not st: s = s.mean(1, keepdims=True)
            m = np.abs(s).max(1); on = int(np.argmax(m > m.max() * .02)) if m.max() > 1e-5 else 0      # trim MIDI/sample latency so hits land exactly
            if m.max() < 1e-5: print('silent', name, n, v); continue
            on = max(0, on - 24); s = s[on:]; m = m[on:]; end = len(m) - int(np.argmax(m[::-1] > m.max() * .0012)); s = fade(s[:end], .0003, min(.05, end / SR / 4))
            meta.append([n, v, pos, len(s)]); segs.append(s); pos += len(s)
        y = np.concatenate(segs); g = .95 / np.abs(y).max(); sf.write(f'{OUT}/{name}.flac', y * g, SR, subtype='PCM_16'); idx[name] = dict(hold=hold, notes=meta)
        print(name, len(meta), 'notes', round(pos / SR, 1), 's', y.shape)
    for k in ['pizz', 'contrabass', 'spicc', 'strings', 'trem', 'choir', 'horns', 'flute']:        # fine tuning table in cents, measured on the first 3 harmonics
        x, _ = sf.read(f'{OUT}/{k}.flac', always_2d=True); c = {}
        for n, v, p, l in idx[k]['notes']:
            s = x[p:p + l].mean(1)[N(.03):N(.9)]; f0 = 440 * 2 ** ((n - 69) / 12); X = np.abs(np.fft.rfft(s * np.hanning(len(s)), 1 << 18)); fr = np.fft.rfftfreq(1 << 18, 1 / SR); b = []
            for h in (1, 2, 3): w = (fr > f0 * h * .965) & (fr < f0 * h * 1.035); b.append((X[w].max(), 1200 * np.log2(fr[w][X[w].argmax()] / (f0 * h))))
            c[str(n)] = round(float(np.average([q[1] for q in b], weights=[q[0] for q in b])), 1)
        idx[k]['cents'] = c
    json.dump(idx, open(OUT + '/bank.json', 'w'))
