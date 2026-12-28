import numpy as np,fx
from prod2 import *
B=.569925
class Ring:
    """couronne d'étincelles qui part du bord du plateau"""
    kind='o'
    def __init__(s,t0,c,r,n=420,spd=8.,seed=1,life=.55,pow=1.):
        q=np.random.default_rng(seed); a=q.uniform(0,2*np.pi,n); d=np.stack([np.cos(a),np.sin(a),np.zeros(n)],1); s.x=np.array(c)+d*r; s.v=d*(spd*q.gamma(3,.33,n))[:,None]*.8+np.array([0,0,1.])*(spd*q.gamma(3,.33,n))[:,None]*.75; s.L=life*q.gamma(4,.25,n); s.k=q.uniform(1.5,3.,n); s.g=np.full(n,1.); s.br=q.gamma(2,.5,n)*pow; s.col=np.where(q.random((n,1))<.4,fx.WH,fx.GO); s.t0=t0; s.n=n; s.c=np.array(c,float); s.R=6; s.pow=pow
    def light(s,t): return 0
    def segs(s,t):
        a=t-s.t0
        if a<=0 or a>s.L.max(): return None
        m=a<s.L; a_=np.full(m.sum(),a); p0=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],a_); p1=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],np.maximum(a_-.03,0)); f=1-a/s.L[m]; u=(1-f)[:,None]; c=(fx.WH*1.2*(1-u)**4+s.col[m]*(1-(1-u)**4))*(f**.8*s.br[m])[:,None]; ok=p0[:,2]>.03; return p0[ok],p1[ok],c[ok],np.full(ok.sum(),.8)
def show():
    b=lambda x:x*B; L=[]
    for i,(x,y) in enumerate(PD): L.append(Ring(b(T0[i]+.02),(x,y,1.05),WD[i]*.62,480,11.0,200+i,pow=1.4)); L.append(Ring(b(T0[i]+AC),(x,y,1.05),WD[i]*.62,220,7.5,230+i,pow=.9))
    x,y=PD[-1]
    for k in range(8): L.append(Ring(b(RC0+k*RCP),(x,y,1.05),WD[-1]*.60,200,10.5,260+k,life=.38,pow=1.05))
    C=[(fx.GO,fx.WH),(fx.RE,fx.GO),(fx.VI,fx.WH),(fx.GO,None),(fx.BL,fx.WH),(fx.OR,fx.GO)]
    F=[(23.4,(-30,250,120),40,'willow',1.)]                                       # celui de la scène d'avant, qui finit de tomber
    for i,(x,y) in enumerate(PD):
        for t,az,co,R,k,po in ((T0[i],22,1,38,'peony',1.),(T0[i]+AC,36,-1,30,'ring' if i in (3,) else 'peony',.75)):
            a=np.radians(-az*SG[i]+co*15*SG[i]); D=138.; F.append((t,(x+D*np.sin(a),y+D*np.cos(a),(92 if i<NB else 84)+(6 if co<0 else 0)),R,k,po))
    x,y=PD[-1]
    for k,(a,R) in enumerate(((22,40),(6,34),(-24,42),(-38,36))): a=np.radians(a); F.append((RC0+.5*k,(x+138*np.sin(a),y+138*np.cos(a),92),R,'peony',1.))
    for j,(t,c,R,k,po) in enumerate(F): L.append(fx.Burst(b(t),c,R,k,C[j%6][0],C[j%6][1],n=190 if k!='ring' else 100,seed=60+j,life=dict(peony=1.35,willow=2.4,ring=1.3)[k],pow=.85*po))
    return L
