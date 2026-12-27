import numpy as np,fx
B=.569925
# sacs : (x en largeurs, rangée, instant d'atterrissage, rotation)
ROW=[[-2,-1,0,1,2],[-1.5,-.5,.5,1.5],[-1,0,1]]
_o=[(0,2),(0,1),(0,3),(0,0),(0,4),(1,1),(1,2),(1,0),(1,3),(2,1),(2,0),(2,2)]
BAGS=[(ROW[r][c],r,35.0+j*.0833,(-7,5,-3,8,-5,4)[j%6]) for j,(r,c) in enumerate(_o)]
class Puff:
    kind='o'
    def __init__(s,t0,c,wx,n=90,spd=3.6,seed=1,pow=.7):
        q=np.random.default_rng(seed); s.x=np.array(c)+np.stack([q.uniform(-wx,wx,n),q.uniform(-.5,-.3,n),np.zeros(n)],1); s.v=np.stack([q.normal(0,1,n),-np.abs(q.normal(.6,.7,n)),np.abs(q.normal(.5,.6,n))],1)*spd; s.L=.34*q.gamma(4,.25,n); s.k=q.uniform(2,4,n); s.g=np.full(n,.9); s.br=q.gamma(2,.5,n)*pow; s.col=np.where(q.random((n,1))<.4,fx.WH,fx.GO); s.t0=t0; s.c=np.array(c,float); s.R=3; s.pow=pow
    def light(s,t): return 0
    def segs(s,t):
        a=t-s.t0
        if a<=0 or a>s.L.max(): return None
        m=a<s.L; a_=np.full(m.sum(),a); p0=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],a_); p1=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],np.maximum(a_-.03,0)); f=1-a/s.L[m]; c=(s.col[m]*(f**.8*s.br[m])[:,None]); return p0,p1,c,np.full(len(p0),.7)
def show():
    b=lambda x:x*B; L=[Puff(b(t0),(14.0+x*1.34*1.03,-4.9-.42,.82+r*1.59),.6,seed=300+i) for i,(x,r,t0,rz) in enumerate(BAGS)]
    L.append(Puff(b(36.12),(14.0,-9.3,.65),2.2,420,6.,seed=330,pow=1.2)); L.append(Puff(b(34.02),(14,-5.4,8.9),4.,420,7.,seed=331,pow=1.2)); L.append(Puff(b(34.52),(14,-5.4,6.6),4.,420,7.,seed=332,pow=1.2))
    C=[(fx.GO,fx.WH),(fx.RE,fx.GO),(fx.VI,fx.WH),(fx.GO,None)]
    for j,(t,x,y,z,R,k) in enumerate(((33.6,-46,190,96,40,'willow'),(34,6,182,112,44,'peony'),(34.5,52,196,92,36,'peony'),(35,-60,200,110,38,'willow'),(35.5,24,190,124,36,'peony'),(36,-12,180,104,46,'peony'),(36.02,-12,180,104,30,'ring'),(36.5,60,200,112,38,'willow'),(37,-48,190,96,38,'peony'),(37.5,20,188,118,40,'peony'))): L.append(fx.Burst(b(t),(x,y,z),R,k,C[j%4][0],C[j%4][1],n=200 if k!='ring' else 100,seed=80+j,life=dict(peony=1.6,willow=2.4,ring=1.4)[k],pow=.95))
    return L
