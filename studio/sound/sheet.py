"""spectrogram contact sheet of lib/*.wav -> given png (visual check of the synthesis)"""
import sys, glob, os, numpy as np, soundfile as sf, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
L = sorted(f for f in glob.glob(os.path.dirname(os.path.abspath(__file__)) + '/lib/*_0.wav') if (len(sys.argv) < 3 or any(k in f for k in sys.argv[2:])))
c = 7; r = -(-len(L) // c); fig, ax = plt.subplots(r, c, figsize=(21, 2.7 * r)); ax = np.atleast_1d(ax).ravel()
for a in ax: a.axis('off')
for a, f in zip(ax, L):
    x, sr = sf.read(f, always_2d=True); a.specgram(x.mean(1)[:sr * 4] + 1e-9, 1024, sr, noverlap=768, vmin=-130, vmax=-35, cmap='magma'); a.set_ylim(60, 14000); a.set_yscale('symlog', linthresh=1000); a.set_title(os.path.basename(f)[:-6], fontsize=9); a.axis('on'); a.tick_params(labelsize=6)
plt.tight_layout(); plt.savefig(sys.argv[1], dpi=65)
