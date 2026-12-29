"""python cue_report.py ../episodes/shorter   -> readable cue list with the picture event each impact sits on, loop check, ambience and licence check"""
import sys, json, os, soundfile as sf, numpy as np
from dsp import *
H = os.path.dirname(os.path.abspath(__file__)); d = sys.argv[1]; C = json.load(open(d + '/cues.json')); x, _ = sf.read(d + '/mix.wav'); bad = []
print('time    cue             dB    visual offset / event')
for e in C['events']:
    o = None if e.get('visual_t') is None else (e['visual_t'] - e['t'] - (e['dur'] if e['cue'] in ('riser', 'grow_rise', 'grow_rise_np') else 0)) * 1000
    if o is not None and abs(o) > 33.4: bad.append(e)
    print(f"{e['t']:6.2f}  {e['cue']:15s} {e['mix_db']:5.1f}  {'' if o is None else f'{o:+4.0f} ms '}{e.get('visual') or ''} [{e['src']} {e['shot']}]")
L = [e for e in C['events'] if e.get('visual_t') is not None]; print(f"{len(C['events'])} cues, {len(L)} tied to a picture event, {len(bad)} of those more than one frame off", [(b['cue'], b['t']) for b in bad] or '')
i = N(.05); print(f'loop: last 50 ms {todb(rms(x[-i:])):.1f} dB, first 50 ms {todb(rms(x[:i])):.1f} dB, step at the join {np.abs(x[0] - x[-1]).max():.4f}')
need = {f for f in os.listdir(H + '/assets') if f.endswith('.flac')}; src = open(H + '/SOURCES.md', encoding='utf8').read(); print('assets covered by SOURCES.md:', 'yes' if 'assets/*.flac' in src and 'crowdsrc' in src and os.path.exists(H + '/assets/licences/MuseScore_General_LICENSE.md') else 'NO', f'({len(need)} note banks, {len(os.listdir(H + "/assets/crowdsrc"))} crowd clips)')
