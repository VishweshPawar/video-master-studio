"""Fast checks of the rules themselves (no rendering).  python tests/test_rules.py"""
import json, os, sys, subprocess
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path[:0] = [R + '/studio/sound', R + '/studio/voice']; sys.argv = sys.argv[:1]
C = json.load(open(os.environ.get('YT_CONFIG') or R + '/config/approved.json')); n = [0, 0]
def ok(name, v, info=''): n[not v] += 1; print('PASS' if v else 'FAIL', name, '' if v else info)
import sync_check as sc
V, M, E = C['sync']['voice_s'], C['sync']['mouth_s'], C['sync']['effect_s']
ok('dialogue 0.1 s late: leave it', sc.level(.1, V) == 'P3'); ok('dialogue 0.8 s late: look once, no forced fix', sc.level(.8, V) == 'P2'); ok('dialogue 1.2 s late: fix', sc.level(1.2, V) == 'P1'); ok('dialogue 1.6 s late: critical', sc.level(1.6, V) == 'P0')
ok('mouth shape 0.2 s off never blocks', sc.level(.2, M) == 'P3'); ok('mouth can never be critical', sc.level(8, M) != 'P0'); ok('loud effect 0.5 s off: fix', sc.level(.5, E) == 'P1'); ok('effect 0.1 s off: leave it', sc.level(.1, E) == 'P3')
W = C['review']['weights']; ok('review weights add up to 100', sum(W.values()) == 100, W); ok('story weighs at least as much as anything else', W['story_hook_retention'] == max(W.values()))
v = C['voice']; ok('lively pace: voice up to 1.25 x, whole video 1.42 x normal talk', v['pace_factor'] == 1.42 and v['tempo_max'] == 1.25, v); ok('ElevenLabs is the default voice', v['provider'] == 'elevenlabs')
from align import guess
ok('unknown names get a pronunciation', guess('crumbleton').split()[0] == 'K' and guess('etta'))
import speech; ok('speech model installed', speech.ready())
p = lambda ep: json.loads(subprocess.run([sys.executable, R + '/studio/voice/pace.py', '--ep', f'{R}/studio/episodes/{ep}', '--json'], capture_output=True, text=True).stdout)
a, b = p('nine'), p('noon'); ok('pace tool calls "Nine" too slow', not a['ok'] and .95 < a['factor'] < 1.05, a); ok('pace tool accepts "I Trained at Noon"', b['ok'], b)
L = subprocess.run([sys.executable, R + '/.agents/skills/video-master/tools/learn.py', 'check'], capture_output=True, text=True); ok('learning databases are valid', L.returncode == 0, L.stdout[-600:] + L.stderr[-300:])
import shutil, tempfile
with tempfile.TemporaryDirectory() as t:
    os.mkdir(t + '/config'); shutil.copy(R + '/config/approved.json', t + '/config/'); Q = lambda *a: subprocess.run([sys.executable, R + '/.agents/skills/video-master/tools/quality_lock.py', *a], capture_output=True, text=True, env={**os.environ, 'YT_REPO': t}).stdout
    for k, own in {'voice.pace_max=2.0': 1, 'audio.lufs_tol=6': 1, 'voice.pace_factor=1.0': 1, 'sync.voice_s=[0.25,1.0]': 1, 'regression.ssim_min=0.9': 1, 'render.caption_y=0.5': 1, 'regression.ssim_min=0.99': 0, 'sync.voice_s=[0.2,0.9,1.5]': 0}.items(): ok(f'lock: {k} ' + ('needs the owner' if own else 'may be stricter without him'), ('NEEDS THE OWNER' in Q('propose', k, '--reason', 'test')) == bool(own))
g = subprocess.run([sys.executable, R + '/tests/regress.py', '--accept', 'x'], capture_output=True, text=True, env={**os.environ, 'YT_CONFIG': R + '/config/approved.json'}); ok('baseline: not accepted from a trial run', g.returncode != 0 and 'not' in g.stderr, g.stderr)
print(f'rules: {n[0]}/{sum(n)}'); sys.exit(1 if n[1] else 0)
