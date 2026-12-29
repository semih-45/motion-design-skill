import numpy as np,fx
B=.569925; DEC=34/30/B                              # la panne dure 34 images (2 temps) de plus que dans la première chorégraphie
def I(b):
    """temps du film -> horloge d'origine de la scène (tout ce qui suit la panne est décalé d'un bloc)"""
    return b if b<=44 else max(44.,b-DEC)
ZS=5.0                                   # sol de la place
class Spray:
    """gerbe d'étincelles : départ sur un disque, direction principale + cône ; sol à ZS"""
    kind='o'
    def __init__(s,t0,c,d,r,n=420,spd=9.,cone=.55,seed=1,life=.6,pow=1.,k=(1.5,3.),up=0.,g=1.,flat=False):
        q=np.random.default_rng(seed); a=q.uniform(0,2*np.pi,n); d=np.array(d,float)
        if flat: u=np.stack([np.cos(a),np.sin(a),np.zeros(n)],1); s.x=np.array(c)+u*r; s.v=u*(spd*q.gamma(3,.33,n))[:,None]+np.array([0,0,1.])*(up*q.gamma(3,.33,n))[:,None]
        else: s.x=np.array(c)+q.normal(0,1,(n,3))*np.array(r)*.5; w=d+q.normal(0,cone,(n,3)); s.v=w*(spd*q.gamma(3,.33,n))[:,None]+np.array([0,0,up])
        s.L=life*q.gamma(4,.25,n); s.k=q.uniform(*k,n); s.g=np.full(n,g); s.br=q.gamma(2,.5,n)*pow; s.col=np.where(q.random((n,1))<.4,fx.WH,fx.GO); s.t0=t0; s.n=n; s.c=np.array(c,float); s.R=6; s.pow=pow
    def light(s,t): return 0
    def segs(s,t):
        a=t-s.t0
        if a<=0 or a>s.L.max(): return None
        m=a<s.L; a_=np.full(m.sum(),a); p0=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],a_); p1=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],np.maximum(a_-.03,0)); f=1-a/s.L[m]; u=(1-f)[:,None]; c=(fx.WH*1.2*(1-u)**4+s.col[m]*(1-(1-u)**4))*(f**.8*s.br[m])[:,None]; ok=p0[:,2]>ZS+.03; return p0[ok],p1[ok],c[ok],np.full(ok.sum(),.8)
VAN=(-.80,184.0); P207=(1.95,187.8); CAR=(-2.0,222.0)
# « BRRRR BRRR » : deux coups d'accélérateur, les lettres arrivent une à une (horloge d'origine) : (mot, début, taille, hauteur, décalage)
BRR=(('BRRRR',48.0,2.05,9.72,.10),('BRRR',49.0,2.05,8.02,.10)); BPAS=.055; BGAP=.055
def gaz(b):
    """régime du moteur (0..1) : deux montées, calées sur les deux mots"""
    return sum(min(1.,max(0.,(b-t)/.10))*np.exp(-max(0.,b-t-d)/.16) for t,d in ((48.0,.62),(49.0,.55)) if b>=t)
GERB=((-6.4,219.6),(-5.6,227.0),(1.9,227.4),(2.9,221.2))
def show():
    b=lambda x:x*B; L=[]
    L.append(Spray(b(39.96),(0,199.2,14.5),(0,-1,.1),(5.5,.2,5.5),560,13.,.50,seed=401,pow=1.2,life=.42)); L.append(Spray(b(40.46),(.8,199.2,14.0),(.1,-1,.1),(4.5,.2,4.5),300,13.,.50,seed=402,pow=1.0,life=.36))
    for j,(t,(x,y),p) in enumerate(((40.5,VAN,1.3),(41.0,P207,1.2),(41.5,VAN,.5),(41.5,P207,.5),(42.0,VAN,.6),(42.0,P207,.6))): L.append(Spray(b(t)+.005,(x,y,ZS+.06),None,2.0,400 if p>1 else 180,8.5*p**.5,seed=410+j,pow=p*.72,up=3.4,flat=True))
    L.append(Spray(b(48.0+DEC),(*CAR,ZS+.08),None,2.6,480,11.,seed=420,pow=.5,up=4.5,flat=True)); L.append(Spray(b(48.5+DEC),(-2.0,221.6,9.6),(0,-.6,.5),(6.,.3,.8),420,6.,.6,seed=421,pow=1.1))
    C=[(fx.GO,fx.WH),(fx.RE,fx.GO),(fx.VI,fx.WH),(fx.GO,None),(fx.BL,fx.WH)]
    for j,(t,x,y,z,R,k) in enumerate(((37.6,30,262,92,26,'willow'),(38.6,-32,262,88,24,'peony'),(39.3,34,268,96,26,'peony'),(39.75,-30,258,96,26,'willow'),(40.0,27,250,84,24,'peony'),(40.5,-29,252,82,24,'peony'),(41.0,31,258,98,26,'willow'),(41.0,-33,262,104,22,'ring'),(41.5,-25,250,92,24,'peony'))): L.append(fx.Burst(b(t),(x,y,z),R,k,C[j%5][0],C[j%5][1],n=170 if k!='ring' else 90,seed=90+j,life=dict(peony=1.35,willow=1.9,ring=1.2)[k],pow=.85))
    return L
def trails():
    d=np.array([0,0,-1.]); z=np.zeros(3); L=[]
    for j,(x,y) in enumerate(GERB): L.append(fx.Trail(lambda t,x=x,y=y:(np.array([x,y,ZS+.35]),d,z),(48.0+DEC)*B,(50.3+DEC)*B,rate=1500,seed=440+j,life=.62,spd=12.5,cone=.085,k=1.5,g=1.0,floor=ZS+.03,pow=.85,tau=1/40))
    return L
def heads(b):
    """allumage des phares sous la bâche (0..1.3)"""
    b=I(b)
    if b>=48: return 1.0+.45*sum(np.exp(-(b-t)/.16) for t in (48,48.5,49,49.5) if b>=t)
    return float(sum(k*np.exp(-(b-t)/d) for t,d,k in ((46.0,.09,1.),(46.12,.05,.5),(46.5,.09,1.),(47.0,.08,1.),(47.25,.07,1.),(47.5,.07,1.1),(47.75,.07,1.2)) if b>=t))
def dim(b):
    """éclairage de la ville : coupure à 42, retour à 48 (horloge d'origine)"""
    b=I(b)
    if b<42: return 1.0
    if b<48: return .35 if 42.10<b<42.16 else .22 if 42.26<b<42.31 else .035
    return 1.0+.35*np.exp(-(b-48)/.12)
