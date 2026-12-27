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
    for i,(x,y) in enumerate(PD): L.append(Ring(b(T0[i]+(.10 if i<NB else .02)),(x,y,1.05),WD[i]*.62,440 if i<NB else 340,9.0 if i<NB else 7.5,200+i,pow=1.15 if i<NB else .9))
    C=[(fx.GO,fx.WH),(fx.RE,fx.GO),(fx.VI,fx.WH),(fx.GO,None),(fx.BL,fx.WH),(fx.OR,fx.GO)]
    for j,(t,x,y,z,R,k) in enumerate(((23.4,-30,250,120,40,'willow'),(24.0,46,240,120,38,'peony'),(24.75,-52,230,112,36,'peony'),(25.25,-20,250,128,40,'willow'),(26,60,236,110,36,'peony'),(26.5,-70,226,104,34,'peony'),(27,30,250,126,40,'willow'),(27.75,-44,236,118,36,'peony'),(28.25,-8,240,116,30,'ring'),(28.75,72,240,108,36,'peony'),(29.5,-66,240,112,40,'willow'),(30,50,232,116,38,'peony'),(30.5,-34,236,120,34,'peony'),(31,14,246,130,40,'willow'),(31.75,-80,236,104,36,'peony'),(32.25,64,242,114,36,'peony'),(33,-24,240,122,42,'willow'),(33.5,40,238,112,34,'peony'))): L.append(fx.Burst(b(t),(x,y,z),R,k,C[j%6][0],C[j%6][1],n=190 if k!='ring' else 100,seed=60+j,life=dict(peony=1.6,willow=2.4,ring=1.4)[k],pow=.85))
    return L
