# precise bar grid: locate low-frequency (kick) attack at section starts and across drops
import numpy as np, soundfile as sf
from scipy.signal import butter, sosfiltfilt
y,sr=sf.read('audio/music_full.wav'); y=y.mean(1)
d=sr//1000
# broadband "click" of the kick: 1.5-6k energy, 1ms frames
hp=sosfiltfilt(butter(4,[60,200],'band',fs=sr,output='sos'),y)
n=len(y)//d
e=np.log(np.add.reduceat(y[:n*d]**2,np.arange(0,n*d,d))+1e-5)
rise=np.maximum(0,(e[4:]-e[:-4])); rise=np.concatenate([[0,0],rise,[0,0]])
t=np.arange(n)/1000.
from itertools import product
best=[]
mask=np.zeros(n,bool)
for a,b in [(18.2,35),(46,53.4),(55,71.5),(82.4,100),(109.6,126),(146,164),(173.5,186.5)]: mask|=(t>a)&(t<b)
for beat in np.arange(.5690,.5712,.00002):
    ph=np.floor((t[mask]%beat)/.004).astype(int)
    f=np.bincount(ph,weights=rise[mask],minlength=150)
    best.append((f.max()/f.sum(),beat,f.argmax()*4))
best.sort(reverse=True); print(best[:6])
beat=best[0][1]
f=np.bincount(np.floor((t[mask]%beat)/.004).astype(int),weights=rise[mask],minlength=150)
print('beat',beat,'bar',beat*4,'bpm',60/beat,'top phases ms',[(int(i*4),round(f[i],1)) for i in np.argsort(-f)[:8]])
# first kick positions right after each break
for a in [0.0,9.1,18.2,36.4,45.55,54.7,72.9,82.0,109.4,127.6,136.7,145.85,164.05,173.2,186.85]:
    i0=int(a*1000); seg=rise[i0:i0+400]; j=np.argsort(-seg)[:3]; print(a,[(round(a+k/1000,3),round(seg[k],2)) for k in sorted(j)])
