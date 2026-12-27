"""Bruitages synthetises (aucun sample externe)."""
import numpy as np
from scipy.signal import butter, sosfilt, sosfiltfilt, fftconvolve
SR = 48000
rng = np.random.default_rng(31)
def n_(d): return int(round(d*SR))
def tt(d): return np.arange(n_(d))/SR
def noise(d): return rng.standard_normal(n_(d))
def bp(x,a,b,o=2): return sosfilt(butter(o,[max(20,a),min(b,SR*.49)],'band',fs=SR,output='sos'),x)
def lp(x,f,o=2): return sosfilt(butter(o,min(f,SR*.49),'low',fs=SR,output='sos'),x)
def hp(x,f,o=2): return sosfilt(butter(o,f,'high',fs=SR,output='sos'),x)
def norm(x,p=1.): return x*(p/(np.abs(x).max()+1e-9))
def sat(x,g=1.5): return np.tanh(x*g)/np.tanh(g)
def fade(x,a=.002,b=.01):
    x=x.copy(); na,nb=n_(a),n_(b)
    if na: x[:na]*=np.linspace(0,1,na)
    if nb: x[-nb:]*=np.linspace(1,0,nb)[...]
    return x
def st(x,pan=0.):
    """mono -> stereo, pan constant (-1..1) ou tableau"""
    p=(np.asarray(pan)+1)*np.pi/4
    return np.stack([x*np.cos(p),x*np.sin(p)],1)*1.2
def sweepbp(x,f0,f1,q=1.2,curve=1.,blocks=64):
    """bruit filtre passe-bande dont le centre glisse f0->f1 (overlap-add)"""
    N=len(x); w=max(512,N//blocks); hop=w//2; out=np.zeros(N+w); win=np.hanning(w)
    f=np.fft.rfftfreq(w,1/SR)
    for i in range(0,N,hop):
        s=np.zeros(w); seg=x[i:i+w]; s[:len(seg)]=seg
        u=min(1,(i+hop)/N)**curve; fc=f0*(f1/f0)**u
        H=1/np.sqrt(1+(q*(f/fc-fc/np.maximum(f,1)))**2)
        out[i:i+w]+=np.fft.irfft(np.fft.rfft(s*win)*H,w)
    return out[:N]
def make_ir(d=1.8,decay=.45,bright=7000,seed=1,pre=.012):
    r=np.random.default_rng(seed); n=n_(d); t=np.arange(n)/SR
    ir=np.stack([lp(r.standard_normal(n),bright) for _ in range(2)],1)*np.exp(-t/decay)[:,None]
    ir=np.concatenate([np.zeros((n_(pre),2)),ir]); return ir/np.sqrt((ir**2).sum(0))
IR_BIG=make_ir(2.6,.75,5200,3); IR_ROOM=make_ir(.9,.18,8000,5)
def rev(x,ir=IR_BIG,wet=.35):
    if x.ndim==1: x=st(x)
    w=np.stack([fftconvolve(x[:,c],ir[:,c]) for c in range(2)],1); y=np.zeros_like(w); y[:len(x)]=x
    return y+wet*w
def glide(f0,f1,d,curve=1.):
    u=np.linspace(0,1,n_(d))**curve; f=f0*(f1/f0)**u; return np.sin(2*np.pi*np.cumsum(f)/SR)

def fuse(d):
    x=hp(noise(d),3500)*.25; mod=np.interp(np.arange(n_(d)),np.linspace(0,n_(d),int(d*60)),rng.uniform(.25,1,int(d*60)))
    x*=mod; pops=np.zeros(n_(d)); idx=rng.integers(0,n_(d)-400,int(d*70)); pops[idx]=rng.uniform(.4,1.6,len(idx))*rng.choice([-1,1],len(idx))
    k=np.exp(-np.arange(260)/38.)*rng.standard_normal(260); x+=hp(fftconvolve(pops,k)[:n_(d)],2200)*.55
    return st(norm(x,.5),.25)
def ignition():
    d=1.3; t=tt(d); a=np.exp(-t/.28)
    x=sweepbp(noise(d),700,2600,.8)*a*1.4+lp(noise(d),160)*np.exp(-t/.35)*2.2+glide(75,34,d)*np.exp(-t/.22)*1.1
    return rev(norm(sat(x,1.6),.9),IR_ROOM,.3)
def rocket_whistle(d):
    t=tt(d); u=t/d; f=620*(3300/620)**(u**.8); f*=1+.012*np.sin(2*np.pi*(9+10*u)*t); ph=2*np.pi*np.cumsum(f)/SR
    s=np.sin(ph)+.35*np.sin(2*ph+.4)+.12*np.sin(3*ph); env=np.clip(u/.12,0,1)*np.clip((1-u)/.10,0,1)*(.55+.45*u)
    air=sweepbp(noise(d),900,5200,1.1)*(.5+.5*u)
    return st(norm((s*.34+air*1.0)*env,.7),np.sin(u*5)*.35)
def riser(d,f0=300,f1=9000):
    t=tt(d); u=t/d; x=sweepbp(noise(d),f0,f1,1.6)*(u**2.2)
    tone=sum(np.sin(2*np.pi*np.cumsum(110*k*(2**(u*2)))/SR+k) for k in (1,1.503,2.01))*u**2*.12
    return np.stack([x*(1-.3*np.sin(6*t))+tone,x*(1+.3*np.sin(6*t))+tone],1)*.55
def boom(d=2.6,g=1.):
    t=tt(d); sub=glide(105,30,d,.35)*np.exp(-t/.55); body=lp(noise(d),900)*np.exp(-t/.16)*1.5; cr=hp(noise(d),1800)*np.exp(-t/.035)*1.1
    tail=sweepbp(noise(d),1100,140,.9)*np.exp(-t/.5)*.8
    return rev(norm(sat(sub*1.2+body+cr+tail,1.8),.95*g),IR_BIG,.45)
def distant_boom(g=.5):
    x=boom(1.8,1.)[:n_(2.2)]; return np.stack([lp(x[:,c],520) for c in (0,1)],1)*g
def crackle(d,density=170,g=.5):
    N=n_(d); out=np.zeros((N,2)); m=int(d*density); idx=(rng.beta(1.1,2.2,m)*(N-600)).astype(int)
    for i in idx:
        k=np.exp(-np.arange(420)/rng.uniform(14,60))*rng.standard_normal(420); k=k*rng.uniform(.15,1)*(1-i/N)**.7
        p=(rng.uniform(-1,1)+1)*np.pi/4; out[i:i+420,0]+=k*np.cos(p); out[i:i+420,1]+=k*np.sin(p)
    out=np.stack([hp(out[:,c],2400) for c in (0,1)],1); return rev(norm(out,g),IR_BIG,.25)
def whoosh(d=.45,f0=350,f1=3800,g=.7,direction=1):
    t=tt(d); u=t/d; env=np.sin(np.pi*u**.75)**2; x=sweepbp(noise(d),f0,f1,1.)*env+lp(noise(d),240)*env*.8
    return st(norm(x,g),direction*np.linspace(-.8,.8,n_(d)))
def impact(g=.8,f=170):
    d=.5; t=tt(d); x=glide(f,46,d,.3)*np.exp(-t/.11)+hp(noise(d),1500)*np.exp(-t/.012)*.8+bp(noise(d),200,900)*np.exp(-t/.05)*.7
    return rev(norm(sat(x,2.),g),IR_ROOM,.22)
def pop(f=520,g=.5):
    d=.11; t=tt(d); x=glide(f,f*2.1,d,.6)*np.exp(-t/.032)+hp(noise(d),4000)*np.exp(-t/.004)*.4; return st(fade(norm(x,g),.0005))
def tick(g=.35,f=2400):
    d=.06; t=tt(d); x=np.sin(2*np.pi*f*t)*np.exp(-t/.006)+.5*np.sin(2*np.pi*f*.52*t)*np.exp(-t/.012)+hp(noise(d),5000)*np.exp(-t/.002)*.7
    return rev(norm(x,g),IR_ROOM,.35)
def shutter(g=.5):
    d=.16; x=np.zeros(n_(d))
    for o,a in ((0,1),(.062,.75)):
        i=n_(o); k=hp(noise(.05),1800)*np.exp(-tt(.05)/.007); x[i:i+len(k)]+=k*a
    return rev(norm(x,g),IR_ROOM,.12)
def sparkle(d=1.2,g=.3):
    N=n_(d); out=np.zeros((N,2))
    for i in range(26):
        f=rng.choice([2093,2637,3136,3951,4186,5274,6272])*rng.uniform(.995,1.005); o=int(rng.uniform(0,.55)*N); L=N-o; t=np.arange(L)/SR
        s=np.sin(2*np.pi*f*t)*np.exp(-t/rng.uniform(.08,.3))*rng.uniform(.3,1); p=(rng.uniform(-1,1)+1)*np.pi/4; out[o:,0]+=s*np.cos(p); out[o:,1]+=s*np.sin(p)
    return rev(norm(out,g),IR_BIG,.3)
def ding(g=.35,f=1318.5):
    d=.9; t=tt(d); x=sum(a*np.sin(2*np.pi*f*r*t)*np.exp(-t/dc) for r,a,dc in ((1,1,.25),(2.0,.45,.16),(3.01,.2,.09)))
    return rev(fade(norm(x,g),.001,.05),IR_ROOM,.25)
def honk(g=.5,f=415.,d=.17):
    t=tt(d); x=sum(np.sign(np.sin(2*np.pi*fr*t))*.5+np.sin(2*np.pi*fr*2*t)*.3 for fr in (f,f*1.2599)); x=bp(x,350,3200)
    return rev(fade(norm(sat(x,1.4),g),.006,.03),IR_ROOM,.3)
def switch_off(g=.7):
    d=.9; t=tt(d); clk=hp(noise(d),1400)*np.exp(-t/.006); hum=(glide(190,38,d,.5)+.4*glide(380,76,d,.5))*np.exp(-t/.25)
    return rev(norm(clk*1.2+hum*.8,g),IR_BIG,.3)
def switch_on(g=.6):
    d=.35; t=tt(d); x=hp(noise(d),1200)*np.exp(-t/.008)+bp(noise(d),300,900)*np.exp(-t/.02)*.8+np.sin(2*np.pi*100*t)*np.exp(-t/.09)*.35
    return rev(norm(x,g),IR_BIG,.28)
def engine(d=2.4,g=.55):
    """demarreur puis montee en regime"""
    t=tt(d); N=len(t); crank=.42; f=np.where(t<crank,14+6*np.sin(2*np.pi*7*t),0)
    r=np.clip((t-crank)/(d-crank),0,1); f=np.where(t<crank,f,34+18*np.exp(-r*14)+74*r**2.4); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(k*ph+k*k*.7)/k**.8 for k in range(1,15)); x=sat(x*.7,2.2)+lp(noise(d),500)*.25*(1+np.sin(ph))
    env=np.where(t<crank,.45*(.6+.4*np.sin(2*np.pi*11*t)),.55+.45*r); x=lp(x,2600)*env; return rev(fade(norm(x,g),.01,.06),IR_ROOM,.25)
def subdrop(d=1.1,g=.8):
    t=tt(d); return st(fade(norm(glide(88,27,d,.6)*np.exp(-t/.5),g),.002,.1))
def glitch(d=.28,g=.5):
    N=n_(d); x=np.zeros(N); i=0
    while i<N:
        L=min(N-i,n_(rng.uniform(.012,.035))); f=rng.choice([180,360,720,1440,2880]); s=np.sign(np.sin(2*np.pi*f*np.arange(L)/SR))*rng.uniform(.3,1)
        if rng.random()<.35: s=rng.standard_normal(L)*.7
        x[i:i+L]=s; i+=L
    return st(fade(norm(bp(x,200,7000),g)),rng.uniform(-.4,.4))
def scratch(d=.5,g=.5):
    """trait de marqueur"""
    t=tt(d); x=bp(noise(d),1800,6500)*(.5+.5*np.abs(np.sin(2*np.pi*7*t)))*np.sin(np.pi*t/d)**.5; return st(norm(x,g),np.linspace(-.5,.5,n_(d)))
def tape_stop(x,power=1.6):
    """ralentit le signal (N,2) jusqu'a l'arret"""
    N=len(x); u=np.arange(N)/N; pos=np.cumsum((1-u)**power); idx=pos; i=np.minimum(idx.astype(int),N-2); fr=(idx-i)[:,None]
    return (x[i]*(1-fr)+x[i+1]*fr)*np.clip((1-u)*6,0,1)[:,None]
