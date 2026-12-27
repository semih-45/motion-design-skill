import numpy as np, librosa, soundfile as sf, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
y, sr = librosa.load('audio/music_full.wav', sr=22050, mono=True)
print('dur', len(y)/sr)
hop=512
oenv = librosa.onset.onset_strength(y=y, sr=sr, hop_length=hop)
tempo, beats = librosa.beat.beat_track(onset_envelope=oenv, sr=sr, hop_length=hop)
bt = librosa.frames_to_time(beats, sr=sr, hop_length=hop)
print('tempo', tempo, 'n beats', len(bt), 'median ibi', np.median(np.diff(bt)))
tg = librosa.feature.tempogram(onset_envelope=oenv, sr=sr, hop_length=hop)
ac = librosa.autocorrelate(oenv, max_size=400)
lag = np.arange(400)*hop/sr
pk = [i for i in range(8,399) if ac[i]>ac[i-1] and ac[i]>=ac[i+1]]
pk = sorted(pk, key=lambda i:-ac[i])[:14]
print('autocorr peaks (s, bpm, val):', [(round(lag[i],3), round(60/lag[i],1), round(ac[i]/ac[0],2)) for i in pk])
S = np.abs(librosa.stft(y, n_fft=2048, hop_length=hop))
f = librosa.fft_frequencies(sr=sr, n_fft=2048)
def band(a,b): return np.sqrt((S[(f>=a)&(f<b)]**2).mean(0))
low, mid, high = band(20,120), band(200,2000), band(4000,11000)
t = np.arange(S.shape[1])*hop/sr
rms = librosa.feature.rms(y=y, hop_length=hop)[0]
fig, ax = plt.subplots(4,1, figsize=(26,16), sharex=True)
D = librosa.amplitude_to_db(librosa.feature.melspectrogram(y=y, sr=sr, hop_length=hop, n_mels=128), ref=np.max)
ax[0].imshow(D, aspect='auto', origin='lower', extent=[0,t[-1],0,128], cmap='magma')
def sm(x,n=43): return np.convolve(x, np.ones(n)/n, 'same')
ax[1].plot(t[:len(rms)], sm(rms), label='rms'); ax[1].legend()
ax[2].plot(t, sm(low)/low.max(), label='low'); ax[2].plot(t, sm(mid)/mid.max(), label='mid'); ax[2].plot(t, sm(high)/high.max(), label='high'); ax[2].legend()
ax[3].plot(librosa.frames_to_time(np.arange(len(oenv)), sr=sr, hop_length=hop), oenv, lw=.5)
for a in ax: a.set_xticks(np.arange(0, t[-1], 4)); a.grid(alpha=.3)
plt.tight_layout(); plt.savefig('audio/structure.png', dpi=60)
