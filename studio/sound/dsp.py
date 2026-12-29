"""Small DSP toolbox shared by the sound worker's scripts. numpy/scipy only."""
import numpy as np
from scipy import signal
SR = 48000
def polite(need_mb=900):
    """shared machine: if memory runs out the kernel should stop THIS script, never another worker; and do not start without room"""
    import os, sys
    try:
        open('/proc/self/oom_score_adj', 'w').write('1000'); free = int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) / 1024
        import time; t0 = time.time()
        while free < need_mb:
            if time.time() - t0 > 540: sys.exit(f'only {free:.0f} MB memory free, need about {need_mb} MB: try again later')
            time.sleep(5); free = int(next(l for l in open('/proc/meminfo') if l.startswith('MemAvailable')).split()[1]) / 1024
    except OSError: pass                                                          # Windows / mac: nothing to do

def T(n): return np.arange(int(n)) / SR
def N(s): return int(round(s * SR))
def db(x): return 10 ** (np.asarray(x, float) / 20)
def todb(x): return 20 * np.log10(np.maximum(x, 1e-9))
def rms(x): return float(np.sqrt(np.mean(np.square(x)) + 1e-18))

def _sos(kind, f, order):
    f = np.clip(np.asarray(f, float), 10, SR / 2 * .98)
    return signal.butter(order, f, kind, fs=SR, output='sos')
def bp(x, lo, hi, order=2): return signal.sosfilt(_sos('band', [lo, hi], order), x, axis=0)
def lp(x, f, order=2): return signal.sosfilt(_sos('low', f, order), x, axis=0)
def hp(x, f, order=2): return signal.sosfilt(_sos('high', f, order), x, axis=0)

def _lf(b, a, x):
    if x.ndim == 1: return signal.lfilter(b, a, x).astype(x.dtype)
    o = np.empty_like(x)
    for c in range(x.shape[1]): o[:, c] = signal.lfilter(b, a, x[:, c])
    return o
def peq(x, f, gain_db, q=1.0):
    """RBJ peaking EQ."""
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / (2 * q)
    b = [1 + al * A, -2 * np.cos(w), 1 - al * A]; a = [1 + al / A, -2 * np.cos(w), 1 - al / A]
    return _lf(np.array(b) / a[0], np.array(a) / a[0], x)
def shelf(x, f, gain_db, high=True):
    A = 10 ** (gain_db / 40); w = 2 * np.pi * f / SR; al = np.sin(w) / 2 * np.sqrt(2); c = np.cos(w); s = 2 * np.sqrt(A) * al
    k = 1 if high else -1
    b = [A * ((A + 1) + k * (A - 1) * c + s), -2 * k * A * ((A - 1) + k * (A + 1) * c), A * ((A + 1) + k * (A - 1) * c - s)]
    a = [(A + 1) - k * (A - 1) * c + s, 2 * k * ((A - 1) - k * (A + 1) * c), (A + 1) - k * (A - 1) * c - s]
    return _lf(np.array(b) / a[0], np.array(a) / a[0], x)

def exp_env(n, a=.002, tau=.1):
    t = T(n); return np.minimum(1, t / max(a, 1e-5)) * np.exp(-np.maximum(0, t - a) / tau)
def hump(n, peak=.5, p=1.5):
    """0 -> 1 -> 0, top at `peak` (fraction)."""
    u = np.linspace(0, 1, int(n)); x = np.where(u < peak, u / peak, (1 - u) / (1 - peak)); return np.sin(np.pi / 2 * np.clip(x, 0, 1)) ** p
def fade(x, i=.002, o=.01):
    x = np.array(x, float); a, b = N(i), N(o); sh = (-1,) + (1,) * (x.ndim - 1)
    a, b = min(a, len(x)), min(b, len(x))
    if a: x[:a] *= np.linspace(0, 1, a).reshape(sh)
    if b: x[-b:] *= np.linspace(1, 0, b).reshape(sh)
    return x
def osc(freq, phase=0):
    """sine with a per-sample frequency array."""
    return np.sin(2 * np.pi * np.cumsum(freq) / SR + phase)
def smooth_noise(rng, n, rate):
    """slow random curve in -1..1 (rate = changes per second)."""
    k = max(4, int(n / SR * rate) + 4); y = rng.uniform(-1, 1, k)
    return np.interp(np.linspace(0, k - 1, int(n)), np.arange(k), signal.savgol_filter(y, 3, 1) if k > 4 else y)
def tvbp(x, fc, q=2.0, block=256):
    """band-pass with a moving centre: overlap-add of short filtered blocks (state-free, clean)."""
    n = len(x); out = np.zeros(n + 8 * block); w = signal.get_window('hann', 2 * block)
    for i in range(0, n, block):
        s = x[max(0, i - block):i + block]; f = float(fc[min(i, n - 1)]); pre = np.zeros(2 * block); pre[-len(s):] = s
        X = np.fft.rfft(pre * w, 4 * block); fr = np.fft.rfftfreq(4 * block, 1 / SR)
        H = 1 / np.sqrt(1 + (q * (fr / f - f / np.maximum(fr, 1))) ** 2)
        y = np.fft.irfft(X * H); a = i; out[a:a + 4 * block] += y[:len(out) - a][:4 * block]
    return out[block:block + n]
def formants(x, fs_, bw, g):
    out = np.zeros_like(x)
    for f, b, a in zip(fs_, bw, g): out += a * bp(x, max(60, f - b / 2), f + b / 2, 1)
    return out
def place(buf, x, at, g=1.0):
    i = int(round(at * SR)); s = 0
    if i < 0: s, i = -i, 0
    m = min(len(x) - s, len(buf) - i)
    if m > 0: buf[i:i + m] += x[s:s + m] * g
def norm(x, peak=.9): return x * (peak / max(np.max(np.abs(x)), 1e-9))
def pan(x, p):
    """mono -> stereo, constant power, p in -1..1."""
    a = (np.clip(p, -1, 1) + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)], 1) * np.sqrt(2) ** 0
def stereo(x, p=0.0): return x if x.ndim == 2 else pan(x, p)

def room_ir(rt=.35, pre=.008, bright=5000, er=6, seed=1, size=1.0):
    """stereo room impulse (wet only): early reflections + decaying diffuse tail, dry sound not included."""
    r = np.random.default_rng(seed); n = N(rt * 1.4 + pre); t = T(n); ir = np.zeros((n, 2))
    for c in range(2):
        tail = r.standard_normal(n) * np.exp(-6.9 * t / rt); tail[:N(pre + .012 * size)] = 0
        ir[:, c] = lp(tail, bright, 1) * .35
        for k in range(er):
            d = pre + size * (.004 + .006 * k + r.uniform(0, .004)); i = N(d)
            if i < n: ir[i, c] += (.8 ** k) * r.choice([-1, 1]) * 2.2
    ir = hp(ir, 160, 1); return ir / np.sqrt(np.sum(ir ** 2) / 2)
def convolve(x, ir):
    x = stereo(x) if x.ndim == 1 else x
    ir = ir.astype(np.float32); out = np.empty((len(x) + len(ir) - 1, 2), np.float32)
    for c in range(2): out[:, c] = signal.oaconvolve(x[:, c].astype(np.float32), ir[:, c])
    return out

def env_follow(x, att=.005, rel=.08, hop=48):
    """peak-ish envelope at 1 kHz control rate, returned per sample."""
    m = np.abs(x if x.ndim == 1 else x.max(1)); k = len(m) // hop + 1
    m = np.pad(m, (0, k * hop - len(m))).reshape(k, hop); e = np.sqrt((m ** 2).mean(1)); out = np.zeros(k); s = 0
    ca, cr = np.exp(-hop / SR / att), np.exp(-hop / SR / rel)
    for i, v in enumerate(e): s = v + (s - v) * (ca if v > s else cr); out[i] = s
    return out
def ctl_to_audio(c, n, hop=48): return np.interp(np.arange(n), np.arange(len(c)) * hop + hop / 2, c).astype(np.float32)

# ---- loudness (ITU-R BS.1770-4) ----
def _kw(x):
    # coefficients of the K filter at 48 kHz from the standard
    y = signal.lfilter([1.53512485958697, -2.69169618940638, 1.19839281085285], [1, -1.69065929318241, .73248077421585], x, axis=0)
    return signal.lfilter([1, -2, 1], [1, -1.99004745483398, .99007225036621], y, axis=0)
def lufs(x, gate=True):
    b, h = N(.4), N(.1); m = max(b, len(x)); m = m // h * h; e = np.zeros(m // h)
    for c in range(2 if x.ndim == 2 else 1):                                      # energy per 100 ms, one channel at a time
        y = _kw(x[:, c] if x.ndim == 2 else x); y = np.pad(y, (0, max(0, m - len(y))))[:m]; e += np.square(y).reshape(-1, h).sum(1)
    p = np.convolve(e, np.ones(4), 'valid') / b; L = -.691 + 10 * np.log10(p + 1e-12)
    if not gate: return float(-.691 + 10 * np.log10(p.mean() + 1e-12))
    p1 = p[L > -70]
    if not len(p1): return -99.
    r = -.691 + 10 * np.log10(p1.mean()) - 10; p2 = p[(L > -70) & (L > r)]
    return float(-.691 + 10 * np.log10(p2.mean()))
def true_peak_db(x):
    x = stereo(x) if x.ndim == 1 else x
    m = 0
    for i in range(0, len(x), SR * 4): m = max(m, np.abs(signal.resample_poly(x[max(0, i - 200):i + SR * 4 + 200], 4, 1, axis=0)).max())
    return float(todb(m))
def limiter(x, ceil_db=-1.6, look=.004, rel=.09):
    """look-ahead true-peak limiter (4x oversampled detector)."""
    c = db(ceil_db); up = np.empty(len(x), np.float32); B = SR * 5; p = 256
    for i in range(0, len(x), B):                                                 # in blocks, to stay small in memory
        a = max(0, i - p); y = np.abs(signal.resample_poly(x[a:i + B + p], 4, 1, axis=0)).max(1).reshape(-1, 4).max(1); up[i:i + B] = y[i - a:i - a + len(up[i:i + B])]
    g = np.minimum(1, c / np.maximum(up, 1e-9)); L = N(look)
    from scipy.ndimage import minimum_filter1d
    g = minimum_filter1d(g, 2 * L + 1); hop = 16; k = len(g) // hop + 1
    gg = np.pad(g, (0, k * hop - len(g)), constant_values=1).reshape(k, hop).min(1); o = np.empty(k); s = 1.; cr = np.exp(-hop / SR / rel)
    for i, v in enumerate(gg): s = v if v < s else v + (s - v) * cr; o[i] = s
    g = np.minimum(np.interp(np.arange(len(x)), np.arange(k) * hop + hop / 2, o), 1)
    w = signal.get_window('hann', L + 1); g = np.convolve(np.pad(g, (L // 2, L - L // 2), mode='edge'), w / w.sum(), 'valid')[:len(x)]
    return (x * g[:, None]).astype(np.float32), float(todb(g.min()))
