import sys; sys.path[:0]=['/work/burtos/b3d','/work/burtos/burtos']
import numpy as np, soundfile as sf; from sfx import *; from timeline import *; import fw
W0='/work/burtos/'
def T(b): return b*BEAT
def curve(pts,n):
    b=np.array([p[0] for p in pts],float); v=np.array([p[1] for p in pts],float); return np.interp(np.arange(n)/SR/BEAT,b,v)
def tvf(x,lo=None,hi=None,w=2048):
    """filtre passe-bas / passe-haut dont la fréquence suit une courbe (effet « filter sweep »)"""
    h=w//4; win=np.hanning(w+1)[:w]; f=np.fft.rfftfreq(w,1/SR); N=len(x); y=np.zeros((N+w,2)); X=np.concatenate([np.zeros((w//2,2)),x,np.zeros((w,2))])
    for i in range(0,N+w//2,h):
        c=min(N-1,max(0,i)); H=np.ones_like(f)
        if lo is not None: r=f/lo[c]; H=H/np.sqrt(1+r**6)*(1+.55*np.exp(-((r-1)/.22)**2)*(lo[c]<9000))
        if hi is not None and hi[c]>25: r=np.maximum(f,1)/hi[c]; H=H*r**2/np.sqrt(1+r**4)
        s=X[i:i+w]
        if len(s)<w: break
        o=np.fft.irfft(np.fft.rfft(s*win[:,None],axis=0)*H[:,None],w,axis=0)*win[:,None]; a=i-w//2
        if a<0: o=o[-a:]; a=0
        y[a:a+len(o)]+=o[:max(0,N+w-a)]
    return y[:N]/1.5
def music(end):
    src,sr=sf.read(W0+'audio/music_full.wav'); assert sr==SR; N=int(T(end)*SR); y=np.zeros((N+SR,2)); xf=int(.010*SR)
    for b,n,k in MUSIC:
        if b>=end: continue
        a=int((SRC0+k*BAR)*SR); L=int(T(min(n,end-b))*SR); s=src[a-xf:a+L+xf].copy(); s[:2*xf]*=np.linspace(0,1,2*xf)[:,None]; s[-2*xf:]*=np.linspace(1,0,2*xf)[:,None]; o=int(T(b)*SR)-xf
        if o<0: s=s[-o:]; o=0
        s=s[:len(y)-o]; y[o:o+len(s)]+=s
    return y[:N]
class Bus:
    off=0.                                               # décalage de montage de la scène en cours (en temps)
    def __init__(s,N): s.x=np.zeros((N+4*SR,2)); s.dk=np.ones(N+4*SR)
    def add(s,b,x,g=1.,pan=0.,duck=0.,dt=0.):
        if x.ndim==1: x=st(x)
        o=int((T(b+s.off)+dt)*SR)
        if o<0: x=x[-o:]; o=0
        x=x[:len(s.x)-o]; p=(pan+1)*np.pi/4; s.x[o:o+len(x)]+=x*g*np.array([np.cos(p),np.sin(p)])*2**.5
        if duck: n=int(.42*SR); e=1-duck*np.exp(-np.arange(n)/(.13*SR)); q=s.dk[o:o+n]; s.dk[o:o+n]=np.minimum(q,e[:len(q)])
    def hache(s,b0,b1,pas,creux=.3):
        """la musique est hachée : elle s'efface juste avant chaque coup, pour qu'il claque"""
        n=int(T(pas)*SR); e=np.interp(np.linspace(0,1,n),[0,.45,.70,.96,1.],[1.,.95,creux,creux,1.])
        for b in np.arange(b0,b1-1e-6,pas): o=int(T(b)*SR); s.dk[o:o+n]=np.minimum(s.dk[o:o+n],e)
def punch(g=.9,f=150):
    """coup sec et court, pour les rafales"""
    d=.13; t=tt(d); x=glide(f,50,d,.35)*np.exp(-t/.042)*1.2+hp(noise(d),2200)*np.exp(-t/.005)*.9+bp(noise(d),220,1100)*np.exp(-t/.020)*.9; return st(fade(norm(sat(x,2.2),g),.0004,.02))
def splash(g=.5,f=900):
    d=.42; t=tt(d); x=sweepbp(noise(d),4200,f,.8)*np.exp(-t/.10)*(1-np.exp(-t/.004))+glide(260,620,d,.5)*np.exp(-t/.035)*.35; return rev(norm(x,g),IR_ROOM,.35)
def jet(d,g=.6):
    t=tt(d); x=sweepbp(noise(d),900,2600,.7)*1.1+lp(noise(d),220)*1.3; c=crackle(d,260,.5)[:len(x)]; e=np.clip(t/.05,0,1)*np.clip((d-t)/.25,0,1); y=st(norm(sat(x,1.6)*e,g),np.linspace(-.45,.15,len(x))); y[:len(c)]+=c*.5*e[:len(c),None]; return y
def wind(d,g=.5):
    """vent + eau qui défile sous la caméra"""
    t=tt(d); a=bp(noise(d),500,2400)*(.6+.4*np.sin(2*np.pi*3.1*t))+hp(noise(d),4200)*.55*(.5+.5*np.abs(np.sin(2*np.pi*6.3*t)))+lp(noise(d),130)*1.6; u=t/d; e=np.sin(np.pi*np.clip(u,0,1)**.7)**.8; q=st(norm(a*e,g)); q[:,1]=np.roll(q[:,1],311); return q
def night(d,g=.10):
    t=tt(d); x=lp(noise(d),420)*(.6+.4*np.sin(2*np.pi*.45*t+1))+bp(noise(d),900,2600)*.35*np.clip(np.sin(2*np.pi*.9*t),0,1)**3; return st(norm(x,g))
def sceneA(B):
    B.add(0,night(T(3)),1.); B.add(0,fuse(T(2.08)),.95,-.25); B.add(1.55,riser(T(.47),400,5200),.35)
    B.add(2.0,ignition(),1.0,-.15,.35); B.add(2.06,whoosh(.55,260,4600,.9,1),.9); B.add(2.1,jet(T(4.5)),.62); B.add(2.55,wind(T(4.1)),.75)
    for b,g in ((3.0,.30),(3.62,.22),(4.33,.26),(4.9,.2)): B.add(b,splash(.5,1200),g,np.sin(b*3)*.6)
    B.add(5.55,whoosh(.62,150,1500,1.,-1),1.0,0,.25); B.add(5.86,rev(lp(noise(.12),700)*np.hanning(n_(.12)),IR_BIG,1.2),.35)
    d=T(9.84-6.35); B.add(6.35,rocket_whistle(d),.46); B.add(6.2,riser(T(3.64),260,9500),.72); B.add(6.55,jet(T(3.0),.4),.35)
    B.add(10,boom(3.0),1.05,0,.55); B.add(10,subdrop(1.3,.9),.8); B.add(10.08,crackle(2.7,260,.6),.75)
    B.add(10.12,whoosh(.34,500,5200,.8,1),.6); B.add(10.42,impact(.95,140),.9,0,.3); B.add(10.42,sparkle(1.4,.35),.7)
    for bu in fw.showA():
        b=bu.t0/BEAT
        if b<10.2: continue
        p=float(np.clip(bu.c[0]/80,-.8,.8)); B.add(b,distant_boom(.55),.50*bu.pow,p); B.add(b+.12,crackle(1.5 if bu.kind=='willow' else .8,190,.5),.26*bu.pow,p)
    B.add(11,pop(420,.6),.6,-.4); B.add(10.88,whoosh(.2,700,4200,.5,-1),.45)
    for i in range(8): b=11.25+i*.125; B.add(b,impact(.6,190+14*i),.42,-.6+.17*i); B.add(b,splash(.6,900),.40,-.6+.17*i)
    B.add(12.3,sparkle(1.3,.3),.6)
# ================================================================ suite du film
import choreo
CH={}
def panof(sc,p,b):
    """position gauche/droite d'un point vu par la caméra de la scène"""
    if sc not in CH: CH[sc]=dict(np.load(f'{W0}b3d/choreo_{sc}.npz'))
    o=choreo.at(CH[sc],b); q=(np.asarray(p,float)-o['cam'])@o['R']; return float(np.clip(np.degrees(np.arctan2(q[0],abs(q[2])+1e-6))/45,-.85,.85))
def shells(B,sc,show,a,z,g=1.):
    for bu in show:
        b=bu.t0/BEAT
        if not a<=b<z or getattr(bu,'kind','o')=='o': continue
        p=panof(sc,bu.c,b); B.add(b,distant_boom(.55),.40*g*bu.pow,p); B.add(b+.12,crackle(1.5 if bu.kind=='willow' else .8,190,.5),.20*g*bu.pow,p)
GM=[1568.,1864.7,2349.3,2489.,3136.,3729.3,4698.6,6272.]          # sol mineur : la tonalité du morceau
def spark(d=1.2,g=.3,n=26):
    N=n_(d); out=np.zeros((N,2))
    for i in range(n):
        f=rng.choice(GM)*rng.uniform(.997,1.003); o=int(rng.uniform(0,.55)*N); L=N-o; t=np.arange(L)/SR; s=np.sin(2*np.pi*f*t)*np.exp(-t/rng.uniform(.08,.3))*rng.uniform(.3,1); p=(rng.uniform(-1,1)+1)*np.pi/4; out[o:,0]+=s*np.cos(p); out[o:,1]+=s*np.sin(p)
    return rev(norm(out,g),IR_BIG,.3)
def sizzle(d,g=.2):
    """le steak qui grésille"""
    t=tt(d); a=lp(noise(d),14); a=.6+.4*a/np.abs(a).max(); x=bp(noise(d),3600,11000)*a; k=np.zeros(len(t)); idx=rng.integers(0,len(t)-300,int(d*230)); k[idx]=rng.uniform(.3,1.7,len(idx))*rng.choice([-1,1],len(idx)); x=x*.28+hp(fftconvolve(k,np.exp(-np.arange(240)/26.)*rng.standard_normal(240))[:len(t)],2600)*.55; e=np.clip(t/.12,0,1)*np.clip((d-t)/.25,0,1); return st(norm(x*e,g),.25*np.sin(2*np.pi*.6*t))
def bag(g=.5,f=150):
    """sac en papier posé sur la pile"""
    d=.24; t=tt(d); a=.5+.5*np.abs(lp(noise(d),60)); a/=a.max(); x=glide(f,58,d,.4)*np.exp(-t/.055)*1.1+bp(noise(d),1100,6200)*(np.exp(-t/.014)+.45*np.exp(-t/.075)*a)*.75; return rev(fade(norm(sat(x,1.5),g),.0005,.02),IR_ROOM,.2)
def splashbig(d=1.9,g=.9):
    """le téléphone crève la surface de l'eau"""
    t=tt(d); x=sweepbp(noise(d),4200,700,.55)*np.exp(-t/.34)*(1-np.exp(-t/.005))*1.2+lp(noise(d),230)*np.exp(-t/.20)*1.7+glide(120,38,d,.4)*np.exp(-t/.22)*.8; y=st(norm(sat(x,1.5),1.),0)
    for i in range(46):
        o=n_(rng.uniform(.12,1.35)); L=n_(rng.uniform(.02,.05)); f0=rng.uniform(600,1500); s=glide(f0,f0*rng.uniform(1.6,2.6),L/SR,.6)[:L]; s=s*np.exp(-np.arange(len(s))/(.25*L))*rng.uniform(.05,.22); p=(rng.uniform(-1,1)+1)*np.pi/4; q=y[o:o+len(s)]; q[:,0]+=s[:len(q)]*np.cos(p); q[:,1]+=s[:len(q)]*np.sin(p)
    return rev(norm(y,g),IR_BIG,.22)
def rswell(d,g=.4,f=2600):
    """cymbale inversée : aspire vers le temps fort"""
    t=tt(d); e=np.exp((t-d)/(d*.30)); x=np.stack([hp(noise(d),f)*e,hp(noise(d),f)*e],1); x[-n_(.004):]*=np.linspace(1,0,n_(.004))[:,None]; return norm(x,g)
def buzz(d,g=.35):
    """néon qui grésille"""
    t=tt(d); x=np.sign(np.sin(2*np.pi*100*t))*.5+np.sign(np.sin(2*np.pi*200*t+.4))*.3+noise(d)*.25; return rev(fade(norm(bp(x,180,4200),g),.001,.004),IR_BIG,.25)
def vroum(d,ralenti=26.,regime=98.,g=.9,monte=.16,tient=.42,chute=.75):
    """coup d'accélérateur, « brrrr » : au ralenti on entend chaque explosion (les « r »), puis elles se serrent quand le régime monte"""
    t=tt(d); u=t/d; r=np.clip(u/monte,0,1)**.8*(1-chute*np.clip((u-monte-tient)/(1-monte-tient),0,1)**.9); w=lp(noise(d),18); f=ralenti*(regime/ralenti)**r*(1+.05*w/np.abs(w).max()); ph=2*np.pi*np.cumsum(f)/SR
    x=sum(np.sin(k*ph+k*k*.55)/k**.62 for k in range(1,30)); x=x/np.abs(x).max()*(1+.38*np.sin(ph/2)+.22*np.sin(ph/4+.6)); e=np.clip(np.cos(ph),0,1)**3
    x=sat(x*1.5,2.4)+(bp(noise(d),420,3600)*.95+bp(noise(d),130,420)*.8)*e; x=hp(x,62)+bp(x,170,520)*.7+bp(x,900,2400)*.75; x=lp(x,5200)*(.55+.45*r)*np.clip(t/.012,0,1)*np.clip((d-t)/.09,0,1); y=st(norm(sat(x/np.abs(x).max(),1.7),g),.18*np.sin(2*np.pi*1.7*t)); return rev(y,IR_ROOM,.22)
def birds(d,g=.12):
    """les oiseaux du matin"""
    N=n_(d); out=np.zeros((N,2)); o=.1
    while o<d-.5:
        f0=rng.uniform(2700,4700); p=(rng.uniform(-.9,.9)+1)*np.pi/4; w=rng.uniform(.5,1)
        for k in range(rng.integers(2,6)):
            L=rng.uniform(.05,.11); t=tt(L); r=rng.uniform(-900,1300); f=f0+r*t/L+rng.uniform(150,420)*np.sin(2*np.pi*rng.uniform(22,38)*t); s=np.sin(2*np.pi*np.cumsum(f)/SR)*np.sin(np.pi*t/L)**.8*w; a=n_(o); q=out[a:a+len(s)]; q[:,0]+=s[:len(q)]*np.cos(p); q[:,1]+=s[:len(q)]*np.sin(p); o+=L+rng.uniform(.03,.07)
            if o>d-.3: break
        o+=rng.uniform(.08,.42)
    return rev(norm(out,g),IR_BIG,.45)
def pad(d,notes,g=.3,att=.9,rel=1.2,f0=500,f1=3600):
    """nappe chaude qui s'ouvre avec le soleil"""
    t=tt(d); out=np.zeros((len(t),2))
    for i,f in enumerate(notes):
        for c in (0,1):
            for dt in (-.0035,.0,.0041): ph=(f*(1+dt*(1 if c else -1))*t+rng.random())%1; out[:,c]+=(2*ph-1)
    e=np.clip(t/att,0,1)**1.4*np.clip((d-t)/rel,0,1)**1.2; u=np.clip(t/att,0,1); y=tvf(out,f0*(f1/f0)**u,None,1024); return rev(norm(y*e[:,None],g),IR_BIG,.5)
def sceneB(B):
    import fxB
    B.add(15.55,rswell(T(.45),.30),1.); B.add(16.0,boom(2.3,.85),.85,0,.40); B.add(16.08,crackle(1.3,240,.55),.6); B.add(16.0,whoosh(.55,2600,240,.6,-1),.7)      # 31 éclate, DÉCEMBRE plonge
    B.add(16.04,jet(T(.98),.42),.75); B.add(16.0,riser(T(.98),500,8200),.55); B.add(16.35,spark(1.0,.25,18),.8)                                                     # 2026 tracé à l'étincelle
    B.add(17.0,impact(1.0,150),1.0,0,.40); B.add(17.0,boom(1.8,.7),.55); B.add(17.05,crackle(.9,230,.5),.5); B.add(17.12,pop(392,.6),.75,-.2)
    B.add(17.74,whoosh(.20,700,5600,.7,1),.9); B.add(17.90,glitch(.07,.35),.5,.2); B.add(18.0,impact(1.0,120),1.05,0,.45); B.add(18.0,boom(2.4,.9),.80); B.add(18.02,spark(1.5,.34),.8); B.add(18.05,pop(587.3,.6),.75,.2)                # 6 -> 7
    B.add(18.95,whoosh(T(1.45),170,2900,1.,1),.95); B.add(19.55,wind(T(1.0),.45),.6)                                                                                    # à travers le zéro
    B.add(20.12,whoosh(.20,900,4800,.5,-1),.7); B.add(20.30,impact(.62,210),.8,-.15,.18)
    for b,f,p,g in ((21.0,150,-.2,1.),(21.5,172,.2,.85),(22.0,150,-.2,.85),(22.5,128,.2,1.05)): B.add(b-.17,whoosh(.16,800,5000,.45,1 if p>0 else -1),.65); B.add(b,impact(.92,f),g,p,.30)
    B.add(22.5,spark(1.6,.30),.7); B.add(21.95,riser(T(1.2),150,3200),.42); B.add(22.95,spark(1.3,.26),.6)
    B.add(23.10,whoosh(.55,420,5400,.9,1),.85); B.add(23.2,riser(T(.8),700,9800),.70); B.add(23.45,rswell(T(.55),.42),1.)
    shells(B,'B',fxB.show(),16.05,23.9)
def sceneD(B):
    import fxD
    from prod2 import T0,NB,AC,RC0,RCP
    B.add(24,boom(2.4),.95,0,.50); B.add(24,subdrop(1.2,.8),.65); B.add(24.05,sizzle(T(9.7),.22),1.)
    for i,b in enumerate(T0):                              # un produit par temps : le filé, le choc, les étages qui sautent, le nom qui se plaque, le second coup
        sg=1 if i%2 else -1
        if i: B.add(b-.30,whoosh(.24,420,5200,.70,sg),.95)
        B.add(b+.005,impact(1.,(118,126,122,130)[i%4]),1.25,.08*sg,.42); B.add(b+.01,boom(.75,.55),.42,0,.10); B.add(b+.03,crackle(.55,230,.52),.62,.15*sg)
        if i<NB:
            for q in range(5): B.add(b+.045+.040*q,pop(262+58*q,.34),.55,.5*sg*(q/4-.5))
        else: B.add(b+.0,bag(.72,112+8*(i-NB)),.75,.12*sg)
        B.add(b+.17,impact(.42,300),.55,.10*sg); B.add(b+.16,pop(GM[(i*3)%8]/4,.4),.55,.2*sg)
        B.add(b+AC-.07,whoosh(.10,900,5600,.40,-sg),.55); B.add(b+AC,impact(.72,172),.85,-.12*sg,.24); B.add(b+AC+.02,crackle(.28,210,.42),.40,-.15*sg)
    B.add(31.70,whoosh(.24,420,5200,.70,1),.95); B.add(RC0,riser(T(1.95),220,9000),.34); B.hache(RC0,34.,RCP,.28)
    for k in range(8):                                     # la rafale : huit coups secs en doubles croches, de plus en plus haut
        b=RC0+k*RCP; sg=1 if k%2 else -1; B.add(b,punch(1.,150+13*k),1.45,.25*sg); B.add(b,pop(GM[k]/4,.5),.62,.35*sg)
        if k%4==0: B.add(b,impact(.95,120),.9,0,.25)
    shells(B,'D',fxD.show(),24,34,.8)
def sceneE(B):
    import fxE
    B.add(33.42,rswell(T(.58),.45),1.); B.add(33.5,riser(T(.5),500,8800),.55); B.add(34,boom(2.2,.9),.95,0,.45); B.add(34.0,impact(.95,140),.9); B.add(34.34,whoosh(.17,800,5200,.5,1),.7); B.add(34.5,impact(.92,160),.95,0,.30)
    B.add(35.0,pop(392,.5),.6)
    for j,(x,r,t0,rz) in enumerate(fxE.BAGS): B.add(t0,bag(.72,120+9*j),.78,float(np.clip(x*.32,-.7,.7)),.10)
    B.add(35.92,whoosh(.14,900,5600,.5,1),.7); B.add(36.12,impact(.90,150),.95,0,.30); B.add(36.12,crackle(.5,220,.5),.45); B.add(36.5,pop(587.3,.55),.7); B.add(36.5,impact(.5,240),.5); B.add(37.55,whoosh(.26,500,6200,.8,1),.85); B.add(37.5,rswell(T(.5),.35),1.)
    shells(B,'E',fxE.show(),34,38,.9)
def sceneF(B):
    import fxF
    B.add(38,switch_on(.8),.8); B.add(38,impact(.9,120),.9,0,.35); B.add(38.02,engine(T(1.75),.42),.62,-.15); B.add(38.9,shutter(.6),.6); B.add(38.88,whoosh(.22,600,5000,.6,1),.75); B.add(39.0,engine(T(1.0),.36),.45,.2)
    B.add(39.35,riser(T(.6),400,9000),.55); B.add(39.45,rswell(T(.5),.40),1.); B.add(39.95,boom(2.0,.9),.85,0,.35); B.add(39.97,crackle(.9,260,.55),.6); B.add(39.98,whoosh(.36,3000,260,.8,-1),.85)
    B.add(40.44,whoosh(.36,3000,260,.7,1),.8); B.add(40.46,crackle(.5,230,.5),.45); B.add(40.5,impact(1.,92),1.1,-.2,.42); B.add(40.52,crackle(.6,220,.5),.45,-.2); B.add(41.0,impact(1.,104),1.05,.25,.40); B.add(41.02,crackle(.6,220,.5),.45,.25)
    B.add(40.9,pop(392,.6),.7,-.1); B.add(41.4,pop(587.3,.6),.7,.1); B.add(41.25,honk(.5,415.),.42,-.3); B.add(41.5,impact(.55,150),.75,-.15,.2); B.add(41.62,honk(.5,466.),.38,.3); B.add(42.0,impact(.6,130),.7,.1)
    # panne : tout s'éteint
    B.add(42.02,switch_off(1.),.95); B.add(42.10,buzz(.034,.5),.7,-.3); B.add(42.26,buzz(.030,.42),.6,.35)
    import led
    for k,(mot,_,_,t0,_) in enumerate(led.PHRASE): p=(-.15,.12,-.10,0.)[k]; B.add(t0,buzz(.034,.5),.75,p); B.add(t0+.12,switch_on(.7),.85,p); B.add(t0+.12,impact((.62,.55,.68,.95)[k],(150,168,140,104)[k]),(.80,.70,.85,1.0)[k],p)      # chaque ligne s'allume comme un néon ; la dernière tombe plus lourd
    B.off=2.                                               # tout ce qui suit la panne : deux temps plus tard
    B.add(43.80,glitch(T(.30),.6),.7); B.add(44.10,impact(.8,200),.85,.15,.25); B.add(44.32,impact(.85,170),.9,.25,.25); B.add(44.40,whoosh(T(1.9),130,1100,.9,1),.80); B.add(44.45,wind(T(1.7),.38),.6)
    for t0,g in ((46.0,1.),(46.12,.55),(46.5,.62),(47.0,1.),(47.25,.40),(47.5,.40),(47.75,.40)): B.add(t0,switch_on(.62),.80*g,.05)
    B.add(46.55,engine(T(1.42),.8),1.15); B.add(45.6,riser(T(1.57),220,11000),.85); B.add(46.39,rswell(T(.78),.5),1.)      # démarreur puis montée en régime, seuls dans le silence
    B.add(48,boom(3.0),1.05,0,.55); B.add(48,subdrop(1.3,.9),.8); B.add(48.0,impact(1.,96),.9); B.add(48.02,jet(T(2.1),.42),.50); B.add(48.05,crackle(2.2,260,.6),.50); B.add(48.05,spark(1.5,.32),.55)
    B.add(48.0,vroum(T(.98),24.,96.),1.75,0,.30); B.add(49.0,vroum(T(.92),28.,112.,monte=.13,tient=.34),1.75,0,.30)          # « BRRRR » puis « BRRR »
    B.add(48.5,impact(.85,160),.75,0,.20); B.add(48.52,crackle(.6,220,.5),.35); B.add(49.0,impact(.8,120),.85,0,.25); B.add(49.5,impact(.5,150),.55,0,.12)
    B.off=0.; shells(B,'F',fxF.show(),38.05,48,.9)
def sceneH(B):
    import fxH; from site_ import P
    B.add(51.55,rswell(T(.45),.34),1.); B.add(51.93,splashbig(2.0,1.),1.15,0,.45); B.add(52.0,boom(1.8,.75),.65)
    for k in range(3): B.add(52.02+k*.13,whoosh(.15,500+250*k,3600,.6,(-1)**k),.70*(1-.22*k))
    B.add(52.45,splash(.8,900),.8); B.add(52.5,impact(.75,180),.85,0,.25); B.add(52.5,pop(392,.6),.7)
    for k,(b,quoi) in enumerate(P['carrousel']['actions']):          # les gestes : on fait tourner les burgers, puis on touche le burger
        if quoi=='suivant': B.add(b-.02,whoosh(.15,1400,6200,.5,-1 if k%2 else 1),.66); B.add(b+.02,tick(.5,2349.),.55)
        else: B.add(b,pop(587.3,.6),.80); B.add(b,tick(.6,1864.7),.5); [B.add(b+.10+q*.075,pop(GM[q]/4,.34),.55,(-.35,.35)[q%2]) for q in range(5)]      # les cinq étiquettes de la composition
    B.add(54.0,impact(.9,150),.95,0,.32); B.add(54.25,impact(.75,185),.8,0,.2)
    for i in range(9): B.add(54.25+i*.075,tick(.62,(1864.7,2349.3)[i%2]),.62,-.3+.075*i)                                                         # B U R T O S . F R
    B.add(54.94,ding(.5,1568.),.7,.3); B.add(54.84,whoosh(T(.55),260,3800,.8,1),.70)
    for k,(b,_) in enumerate(P['defile']): sg=1 if k%2 else -1; B.add(b-.05,whoosh(.26,5600,420,.75,sg),.95); B.add(b,tick(.6,2349.3),.5); B.add(b+.26,impact(.62,(170,190,150)[k]),.70,.12*sg,.18); B.add(b+.26,pop((392,466.2,587.3)[k],.5),.60)      # un coup de pouce, le site file, puis s'arrête net
    B.add(56.62,spark(.9,.20,12),.55)
    B.add(58.62,rswell(T(.36),.30),1.); B.add(59.0,boom(1.9,.85),.8,0,.38); B.add(58.95,whoosh(.32,340,4600,.85,-1),.85); B.add(59.02,crackle(.9,240,.55),.6); B.add(59.05,spark(1.1,.28),.6); B.add(59.05,sizzle(T(.9),.26),1.); B.add(59.0,impact(.7,185),.6)
    B.add(59.45,riser(T(.55),500,9000),.55); B.add(59.4,rswell(T(.6),.42),1.)
    shells(B,'H',fxH.show(),52.05,60,.85)
def sceneI(B):
    import fxI
    B.off=float(DECI)
    B.add(54.0,boom(2.0,.6),.55,0,.25); B.add(54.0,pad(T(6.0),[98.,146.83,196.,233.08,293.66,392.],.34,T(1.95),T(2.6)),.75); B.add(54.0,riser(T(1.95),170,6200),.42); B.add(54.1,birds(T(5.8),.16),.8)
    B.add(54.33,whoosh(.17,800,5000,.45,-1),.6); B.add(54.5,impact(.7,190),.8,0,.2); B.add(54.75,whoosh(.15,2600,500,.5,-1),.6); B.add(55.0,impact(.85,146),.9,-.35,.28); B.add(55.02,crackle(.45,210,.45),.4,-.35); B.add(55.25,pop(392,.55),.65)
    B.add(55.25,whoosh(.15,2600,500,.5,1),.6); B.add(55.5,impact(.85,152),.9,.35,.28); B.add(55.52,crackle(.45,210,.45),.4,.35); B.add(55.4,rswell(T(.6),.40),1.)
    B.add(56,boom(3.2),1.05,0,.45); B.add(56,subdrop(1.4,.9),.8); B.add(56,impact(1.,120),.8); B.add(56.05,crackle(2.4,250,.6),.6); B.add(56.02,spark(2.0,.36),.85); B.add(56.5,pop(587.3,.55),.6)
    for b,g in ((57,.55),(58,.42),(59,.30)): B.add(b,impact(.6,118),g); B.add(b+.01,spark(1.1,.24,12),g*.9)
    shells(B,'I',fxI.show(),54.05,59,.75); B.off=0.
def stutter(m,b0,b1,div,g0=1.,g1=1.):
    """répète la même tranche de musique : roulement avant l'impact"""
    a,z,L=int(T(b0)*SR),int(T(b1)*SR),int(T(div)*SR); s=m[a:a+L].copy(); f=int(.003*SR); s[:f]*=np.linspace(0,1,f)[:,None]; s[-f:]*=np.linspace(1,0,f)[:,None]; O=list(range(a,z,L))
    for i,o in enumerate(O): q=s[:min(L,z-o)]; m[o:o+len(q)]=q*(g0+(g1-g0)*i/max(1,len(O)-1))
def stop(m,b0,b1,power=1.4):
    """la musique ralentit et s'arrête (panne de courant)"""
    a,z=int(T(b0)*SR),int(T(b1)*SR); m[a:z]=tape_stop(m[a:z].copy(),power)
def master(y,tp=.80):
    """limiteur à anticipation, crêtes mesurées en suréchantillonnage x4 (vraies crêtes)"""
    from scipy.ndimage import maximum_filter1d as mx, uniform_filter1d as uf
    from scipy.signal import resample_poly
    for k in range(2):
        u=np.abs(resample_poly(y,4,1,axis=0)).max(1); u=u[:4*len(y)].reshape(-1,4).max(1); w=int(.007*SR)|1; g=np.minimum(1,tp/np.maximum(mx(u,5),1e-6)); g=uf(-mx(-g,w),w); y=y*g[:,None]
    return y
def glue(w,k=.85): return np.tanh(w*k)/k*.98                      # le bus des bruitages reste compact
LOC=[(0,430),(1.95,520),(2.0,17000),(2.35,9000),(3.4,1100),(5.6,850),(6.0,1300),(7.5,3200),(9.4,14000),(9.8,18000),(10,20000),(42.45,20000),(42.5,360),(45.9,520),(46.0,900),(48.0,3600),(49.7,17000),(49.9,20000),(51.60,20000),(51.90,520),(52.02,520),(52.34,9000),(52.6,20000),(59.96,20000),(60.0,900),(61.2,3200),(61.9,15000),(62,20000),(66,20000)]
HIC=[(0,20),(6.4,20),(8,110),(9.78,420),(9.99,420),(10,0),(23.0,0),(23.95,520),(24.0,0),(33.4,0),(33.97,600),(34,0),(46.0,30),(48,180),(49.8,900),(49.99,900),(50,0),(59.4,0),(59.97,420),(60,160),(61.5,140),(61.97,60),(62,0),(66,0)]
GAC=[(0,.62),(1.9,.75),(2.0,1.12),(3.2,.95),(6,.95),(9.7,.92),(9.80,.90),(9.83,.0),(9.985,.0),(10,1.),(42.48,1.),(42.5,.0),(42.62,1.35),(45.95,1.35),(46.0,.92),(49.14,.98),(49.18,.0),(49.985,.0),(50,1.),(50.12,.84),(51.85,.84),(52.0,1.),(59.96,1.),(60.0,.95),(62,1.05),(66,1.05)]
def build(end,scenes,out,gm=1.0):
    m=music(end); N=len(m)
    if end>24: stutter(m,23.5,23.75,.125,.9,1.); stutter(m,23.75,24,.0625,.9,1.05)
    if end>34: stutter(m,33.5,33.75,.125,.9,1.); stutter(m,33.75,34,.0625,.9,1.05)
    if end>43: stop(m,42.0,42.5)
    m=tvf(m,curve(LOC,N),curve(HIC,N)); m*=curve(GAC,N)[:,None]
    B=Bus(N); [s(B) for s in scenes]; w=B.x[:N]; y=m*gm*.72*B.dk[:N,None]+glue(w*.78)*.74; f=int(.02*SR); y[:f]*=np.linspace(0,1,f)[:,None]; y=master(y); sf.write(out,y,SR,subtype='PCM_24'); return y
ALL=[sceneA,sceneB,sceneD,sceneE,sceneF,sceneH,sceneI]
if __name__=='__main__':
    import time; t0=time.time(); y=build(END,ALL,W0+'audio/film.wav')
    if len(sys.argv)>4 and sys.argv[1]=='garder':          # mix.py garder ancien.wav b0 b1 : seul le passage b0-b1 change, le reste de la bande-son est repris tel quel
        r,_=sf.read(sys.argv[2]); b0,b1=float(sys.argv[3]),float(sys.argv[4]); w=curve([(0,0),(b0,0),(b0+.3,1),(b1-.4,1),(b1,0),(END,0)] if b1<END else [(0,0),(b0,0),(b0+.3,1),(END,1)],len(y))[:,None]; r=np.concatenate([r,np.zeros((max(0,len(y)-len(r)),2))]); y=r[:len(y)]*(1-w)+y*w; sf.write(W0+'audio/film.wav',y,SR,subtype='PCM_24')
    import subprocess; print('durée',len(y)/SR,'calcul',round(time.time()-t0,1),'s'); print(subprocess.run(['ffmpeg','-hide_banner','-i',W0+'audio/film.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
