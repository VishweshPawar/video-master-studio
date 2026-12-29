"""The patient voice maker: waits when busy, keeps finished lines, stops when waiting cannot help. No network.  python tests/test_patient.py"""
import os, sys, tempfile
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))) + '/studio/voice'); import hf_clone as h
L = [dict(id=f'L0{i}', voice='dad', text='Hello.') for i in (1, 2, 3)]; clock = [0.0]; h.time.time = lambda: clock[0]; h.time.sleep = lambda s: clock.__setitem__(0, clock[0] + s)
def run(answers, hours, out):
    todo = list(answers); made = []; clock[0] = 0.0
    def clone(name, text, f):
        a = todo.pop(0) if todo else None
        if a: raise RuntimeError(a)
        open(f, 'w').write('x'); made.append(os.path.basename(f))
    h.clone = clone; return h.batch(L, out, hours), made
QUOTA = 'You have exceeded your free GPU quota (60s requested vs. 0s left). Try again in 5:10:00'
with tempfile.TemporaryDirectory() as t:
    assert run(['No GPU was available after 60s'] * 4, 2, t + '/a') == (0, ['L01.wav', 'L02.wav', 'L03.wav']), 'busy: keeps trying'
    assert run([None, QUOTA], 2, t + '/b') == (3, ['L01.wav']), 'allowance gone: stops, keeps the finished line'
    assert run([], 2, t + '/b') == (0, ['L02.wav', 'L03.wav']), 'same command: only the missing lines'
    assert run([QUOTA], 6, t + '/c')[0] == 0 and clock[0] == 18600, 'reset inside the time: waits for it'
    assert run([QUOTA.replace('5:10:00', '0:00:00')] * 3, 2, t + '/z')[0] == 0 and clock[0] == 60 + 120 + 240, 'reset in 0 s: waits longer each time, never hammers'
    assert run(['InvalidAccessToken'] * 9, 9, t + '/d') == (1, []), 'refused: gives up after three'
    assert run(['request failed: curl: (28) timed out'] * 99, 1, t + '/e') == (4, []) and clock[0] <= 3600, 'busy too long: says so'
    assert h.batch([dict(id='../x', voice='dad', text='a')], t, 1) == 1 and h.batch(L + L[:1], t, 1) == 1, 'bad list refused'
print('patient: 8/8')
