# Number One's only word: a mountain saying "Shhh". Own synthesis: breath noise through a big throat, gravel and a deep chest under it.
import numpy as np, soundfile as sf
from scipy import signal
SR=48000; rng=np.random.default_rng(7); d=1.75; n=int(d*SR); t=np.arange(n)/SR
def bp(x,a,b,o=2): return signal.sosfilt(signal.butter(o,[a,b],'bp',fs=SR,output='sos'),x)
env=np.interp(t,[0,.10,.45,.9,1.35,d],[0,.55,1,.85,.35,0])**1.2
w=rng.standard_normal(n); sh=1.0*bp(w,1500,3200)+.75*bp(w,2600,5200)+.35*bp(rng.standard_normal(n),5000,8500)
sh*=1+.10*bp(rng.standard_normal(n),3,14)*6
gr=np.zeros(n); k=0
while k<n: gr[k]=rng.uniform(.4,1); k+=int(SR/rng.uniform(26,40))
gravel=signal.fftconvolve(gr,np.exp(-np.arange(2400)/420)*rng.standard_normal(2400))[:n]; gravel=bp(gravel,90,900)
chest=np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.4,d],[62,56,44]))/SR)*(1+.4*np.sin(2*np.pi*11*t)); chest=chest+.4*np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.4,d],[124,112,88]))/SR)
nz=lambda x:x/np.sqrt(np.mean(x**2)+1e-12)
y=env*(nz(sh)*.62+nz(gravel)*.34+nz(chest)*.30)
ir=np.exp(-np.arange(int(.5*SR))/(.11*SR))*rng.standard_normal(int(.5*SR)); ir=bp(ir,200,5000); wet=signal.fftconvolve(y,ir/np.sqrt((ir**2).sum()))[:n]
y=y+.22*wet; y*=np.interp(t,[0,.03,d-.12,d],[0,1,1,0]); y=y/np.abs(y).max()*.6
sf.write('refs/nine_one_shhh.wav',y.astype(np.float32),SR); print(d)
