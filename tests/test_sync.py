"""The sync check on the benchmark video with the sound pushed late on purpose: the level must follow what a viewer notices.  python tests/test_sync.py VIDEO EPISODE_DIR"""
import json, os, subprocess, sys
from concurrent.futures import ThreadPoolExecutor
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); vid, ep = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2]); T = os.path.dirname(vid); O = 'PASS P3 P2 P1 P0'.split()
def run(d):
    f = f'{T}/late_{d}.mp4'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-itsoffset', str(d), '-i', vid, '-map', '0:v', '-map', '1:a', '-c', 'copy', f], check=True); j = f + '.json'
    r = subprocess.run([sys.executable, 'sync_check.py', f, ep, '--no-asr', '--small', '--json', j], cwd=R + '/studio/sound', capture_output=True, text=True); D = json.load(open(j)); return r.returncode, max((x[1] for x in D['rows'] if x[0].startswith(('stream start', 'voice position'))), key=O.index), r.stdout
bad = 0; W = [(0, 'PASS', 0), (.12, 'P3', 0), (.35, 'P2', 0), (1.2, 'P1', 1), (1.7, 'P0', 1)]
with ThreadPoolExecutor(2) as X:
    for (d, want, code), (rc, lv, out) in zip(W, X.map(lambda w: run(w[0]), W)):
        good = lv == want and rc == code; bad += not good; print('PASS' if good else 'FAIL', f'sound {d} s late -> {lv}, {"must be fixed" if rc else "may be released"}', '' if good else f'(wanted {want}, exit {code})\n' + '\n'.join(l for l in out.splitlines() if l.startswith('P') and not l.startswith('PASS')))
f = T + '/frozen.mp4'; subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', vid, '-vf', 'trim=0:4.4,tpad=stop_mode=clone:stop_duration=30', '-map', '0:v', '-map', '0:a', '-c:a', 'copy', '-preset', 'veryfast', '-shortest', f], check=True)
r = subprocess.run([sys.executable, 'sync_check.py', f, ep, '--no-asr', '--small'], cwd=R + '/studio/sound', capture_output=True, text=True); good = r.returncode == 1 and any(l.startswith('P0') and 'frozen' in l for l in r.stdout.splitlines()); bad += not good; print('PASS' if good else 'FAIL', 'picture frozen after 4.4 s -> P0', '' if good else r.stdout)
r = subprocess.run([sys.executable, 'sync_check.py', vid, ep, '--no-asr'], cwd=R + '/studio/sound', capture_output=True, text=True); good = r.returncode == 1 and 'not the size for release' in r.stdout; bad += not good; print('PASS' if good else 'FAIL', 'small test video is no release', '' if good else r.stdout)
sys.exit(1 if bad else 0)
