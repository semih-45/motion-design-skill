"""Particules analytiques (même calcul pour les reflets Blender et le compositing). Temps en secondes."""
import numpy as np
G=np.array([0,0,-9.81])
def pos(x0,v0,k,g,a):
    """trajectoire avec frottement k et gravité g à l'âge a (vectorisé)"""
    a=np.maximum(a,0); k=np.asarray(k,float); e=(1-np.exp(-k*a))/k; return x0+v0*e[...,None]+(np.asarray(g,float)*((a-e)/k))[...,None]*G
def sphere(n,r): 
    i=np.arange(n)+.5; ph=np.arccos(1-2*i/n); th=np.pi*(1+5**.5)*i; p=np.stack([np.cos(th)*np.sin(ph),np.sin(th)*np.sin(ph),np.cos(ph)],1); p+=r.normal(0,.05,p.shape); return p/np.linalg.norm(p,axis=1,keepdims=True)
WH,GO,OR,RE,VI,BL,GR=(np.array(c,float) for c in ((1,.93,.80),(1,.53,.13),(1,.34,.06),(1,.10,.06),(.62,.16,1),(.16,.38,1),(.25,1,.35)))
class Burst:
    """bouquet : kind = peony | willow | ring | palm"""
    def __init__(s,t0,c,R,kind='peony',col=GO,col2=None,n=230,seed=0,life=1.9,pow=1.0,axis=None):
        r=np.random.default_rng(seed); s.t0,s.c,s.R,s.kind,s.life,s.pow=t0,np.array(c,float),R,kind,life,pow; s.k=dict(peony=2.1,willow=1.35,ring=2.0,palm=1.7)[kind]; v=R*s.k
        d=sphere(n,r)
        if kind=='ring': t=np.linspace(0,2*np.pi,n,False); ax=np.array(axis if axis is not None else (.25,-1,.35)); ax=ax/np.linalg.norm(ax); u=np.cross(ax,[0,0,1]); u/=np.linalg.norm(u); w=np.cross(ax,u); d=np.cos(t)[:,None]*u+np.sin(t)[:,None]*w
        if kind=='palm': d=d[r.permutation(n)[:n//6]]; d[:,2]=np.abs(d[:,2])*.8+.1; n=len(d)
        sp=r.normal(1,.035 if kind=='ring' else .075,n); s.v=d*v*sp[:,None]; s.n=n; s.L=life*r.uniform(.72,1.08,n); s.tw=r.uniform(0,6.28,n); s.fq=r.uniform(9,19,n)
        s.col=np.tile(col,(n,1)); 
        if col2 is not None: m=r.random(n)<.42; s.col[m]=col2
        s.g=dict(peony=.55,willow=1.0,ring=.45,palm=.95)[kind]; s.tr=dict(peony=.16,willow=.72,ring=.13,palm=.60)[kind]; s.ns=dict(peony=5,willow=14,ring=4,palm=12)[kind]; s.w=dict(peony=1.0,willow=.8,ring=1.0,palm=1.25)[kind]
    def flash(s,t): a=t-s.t0; return 0 if a<0 else s.pow*(np.exp(-a/.10)*1.6+np.exp(-a/.55)*.75)
    def light(s,t): a=t-s.t0; return 0 if a<0 or a>s.life else s.pow*(np.exp(-a/.09)*1.5+.8*np.exp(-a/.60))*(1-a/s.life)**.5
    def segs(s,t):
        """-> P0,P1 (positions), couleur*intensité, largeur relative"""
        a=t-s.t0
        if a<=0 or a>s.life*1.1+s.tr: return None
        q=np.linspace(0,1,s.ns+1); P=[];I=[]
        for u in q: P.append(pos(s.c,s.v,np.full(s.n,s.k),np.full(s.n,s.g),np.maximum(a-u*min(s.tr,a),0)))
        f=np.clip(1-a/s.L,0,1); head=f**.55*(1+.35*np.sin(s.fq*a*6.28+s.tw)*(a/s.life)); wh=np.exp(-a/.16)[None] if np.ndim(a) else np.exp(-a/.16); C=s.col*(1-wh)+WH*wh*1.4
        if s.kind in('willow','palm'): head=np.clip(1.15-a/s.L,0,1)**.8
        out=[]
        for j in range(s.ns):
            w=(1-j/s.ns)**1.5; sp=1.
            if s.kind in('willow','palm'): sp=.55+.75*(np.sin((s.tw*37+j*2.1+np.floor((a-j*.02)*40)*1.7))>.1); 
            aj=np.clip(1-(a-q[j]*s.tr)/s.L,0,1) if s.kind in('willow','palm') else head
            tl=np.array([1.,.80,.52])**(1.6*j/s.ns) if s.kind in('willow','palm') else 1.
            out.append((P[j],P[j+1],C*tl*(head*w*sp*(aj**.3))[:,None]*s.pow,np.full(s.n,s.w*(.45+.55*w))))
        return tuple(np.concatenate([o[i] for o in out]) for i in range(4))
class Trail:
    """étincelles d'une fusée : f(t) -> position, direction ; actif sur [t0,t1]"""
    def __init__(s,f,t0,t1,rate=1500,seed=1,life=.62,spd=6.5,cone=.33,k=2.2,g=.9,col=(GO,OR,WH),inherit=.12,floor=0.02,pow=1.0,tau=1/50):
        r=np.random.default_rng(seed); n=int((t1-t0)*rate); s.te=np.sort(r.uniform(t0,t1,n)); p=[f(t) for t in s.te]; s.x=np.array([q[0] for q in p]); d=np.array([q[1] for q in p]); vr=np.array([q[2] for q in p])
        s.v=-d*spd*r.uniform(.35,1.25,n)[:,None]+r.normal(0,1,(n,3))*spd*cone*r.uniform(.2,1.2,n)[:,None]+vr*inherit*r.uniform(0,1.6,n)[:,None]; s.L=life*r.gamma(3.2,.32,n); s.k=k*r.uniform(.6,1.5,n); s.g=g; s.fl=floor; s.pw=pow; s.tau=tau
        c=np.array(col); s.col=c[r.choice(len(c),n,p=[.55,.30,.15][:len(c)] if len(c)==3 else None)]; s.br=r.gamma(2.,.5,n); s.n=n
    def segs(s,t):
        a=t-s.te; m=(a>0)&(a<s.L)
        if not m.any(): return None
        a=a[m]; x,v,k,L=s.x[m],s.v[m],s.k[m],s.L[m]; g=np.full(len(a),s.g); p0=pos(x,v,k,g,a); p1=pos(x,v,k,g,np.maximum(a-s.tau,0)); ok=p0[:,2]>s.fl; f=(1-a/L); u=np.clip(a/L,0,1)[:,None]; c=(WH*1.3*(1-u)**4+s.col[m]*(1-(1-u)**4))*(f**.8*s.br[m])[:,None]*s.pw; c=c*np.where(u>.6,np.array([[1,.72,.55]]),1); return p0[ok],p1[ok],c[ok],np.full(ok.sum(),.8)
def merge(L):
    L=[x for x in L if x is not None and len(x[0])]; return None if not L else tuple(np.concatenate([x[i] for x in L]) for i in range(4))
