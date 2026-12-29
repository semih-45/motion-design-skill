import numpy as np,fx,math
B=.569925; PX,PY=0.,122.; SCW,SCH=5.0,10.83; BW,BH,BT_=5.36,11.19,.50     # écran, coque
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def spring(x,f=2.1,d=4.2): return 0. if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
def doux(b,K,V):
    """courbe lisse par points (Hermite, sans dépassement)"""
    if b<=K[0]: return float(V[0])
    if b>=K[-1]: return float(V[-1])
    i=int(np.searchsorted(K,b,side='right'))-1; h=np.diff(K); d=np.diff(V)/h; m=[0.]+[0. if d[j-1]*d[j]<=0 else 2*d[j-1]*d[j]/(d[j-1]+d[j]) for j in range(1,len(d))]+[0.]; m[0]=d[0]; m[-1]=d[-1]
    u=(b-K[i])/h[i]; return float((2*u**3-3*u**2+1)*V[i]+(u**3-2*u**2+u)*h[i]*m[i]+(3*u**2-2*u**3)*V[i+1]+(u**3-u**2)*h[i]*m[i+1])
# temps, azimut de la caméra, distance, hauteur : arrivée, titre, on s'approche pour la visite du site, on recule pour le burger
CAM=((52,-34,17.5,3.0),(52.4,-23,13.4,4.6),(54,1,12.1,5.8),(54.85,7,11.8,6.2),(55.35,8,7.95,7.0),(57,0,7.75,7.0),(58.75,-8,7.6,7.0),(59.15,3,11.7,6.4),(60,24,10.9,6.6),(60.3,29,10.4,6.6))
def az(b): return doux(b,[c[0] for c in CAM],[c[1] for c in CAM])
def visite(b):
    """0..1 : on est tout près de l'écran, pendant la visite du site"""
    return ease((b-54.88)/.42)*(1-ease((b-58.80)/.30))
def barre(b):
    """barre d'adresse : distance devant le téléphone, hauteur, échelle (plus petite et plus proche pendant la visite)"""
    v=visite(b); return 2.2-1.35*v,3.15-.10*v,1-.215*v
def phone(b):
    """position du centre + rotation (x,y,z) + échelle : il sort de la Loire en tournant puis suit la caméra"""
    k=spring((b-51.92)*B,1.55,5.2); z=-7.5+(7.15+7.5)*k; u=min(1,max(0,(b-51.92)/.70)); spin=-430*(1-u)**2.2; yw=az(b)*.52+spin; pu=sum(q*math.exp(-(b-t)/.13) for t,q in ((53,.030),(53.5,.030),(54,.030),(54.5,.024),(55,.018),(56,.010),(56.25,.012),(57,.010),(57.5,.014),(58,.012),(59,.032),(59.5,.030)) if b>=t)
    z+=.10*math.sin((b-52)*2.6)*u*(1-.6*visite(b)); return (PX,PY,z),(math.radians(-3.0*u),math.radians(3.5*(1-u)*math.sin(b*9)),math.radians(yw)),1+pu
def mat(r):
    x,y,z=r; cx,sx,cy,sy,cz,sz=math.cos(x),math.sin(x),math.cos(y),math.sin(y),math.cos(z),math.sin(z); Rx=np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]); Ry=np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]]); Rz=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]]); return Rz@Ry@Rx
def quad(b):
    """coins de l'écran (haut-gauche, haut-droit, bas-droit, bas-gauche) dans le monde"""
    p,r,k=phone(b); y=-BT_/2-.012; L=np.array([(-SCW/2,y,SCH/2),(SCW/2,y,SCH/2),(SCW/2,y,-SCH/2),(-SCW/2,y,-SCH/2)]); return np.array(p)+k*L@mat(r).T
def show():
    b=lambda x:x*B; L=[]
    L.append(Spr(b(52.02),(0,122,.12),2.3,760,11.5,501,.52,7.5)); L.append(Spr(b(52.45),(0,122,.10),2.6,420,9.,502,.36,4.)); L.append(Pop(b(58.98),(0,119.2,7.4),620,12.,503,1.15)); L.append(Pop(b(54.0),(0,120.6,3.4),260,8.,504,.8))
    C=[(fx.GO,fx.WH),(fx.VI,fx.WH),(fx.RE,fx.GO),(fx.GO,None),(fx.BL,fx.WH)]
    for j,(t,x,y,z,R,k) in enumerate(((51.4,-46,236,112,36,'willow'),(52,34,232,120,38,'peony'),(52.5,-28,238,128,36,'peony'),(53,58,236,108,34,'willow'),(53,-6,232,132,30,'ring'),(53.5,-62,232,108,36,'peony'),(54,18,236,130,42,'willow'),(54,-40,240,122,36,'peony'),(54.5,62,232,112,36,'peony'),(55,-66,236,116,38,'willow'),(55.5,40,236,122,36,'peony'),(56,-52,238,128,36,'peony'),(56.5,56,234,118,38,'willow'),(57,-30,236,132,34,'peony'),(57.5,34,238,126,36,'peony'),(58,-58,234,116,40,'willow'),(58,44,238,130,34,'peony'),(58.5,-20,236,134,34,'peony'),(59,-64,236,112,38,'willow'),(59,30,238,126,38,'peony'),(59.5,-18,236,134,36,'peony'))): L.append(fx.Burst(b(t),(x,y,z),R,k,C[j%5][0],C[j%5][1],n=190 if k!='ring' else 100,seed=120+j,life=dict(peony=1.6,willow=2.4,ring=1.4)[k],pow=.85))
    return L
class Spr:
    """gerbe d'eau dorée autour du téléphone"""
    kind='o'
    def __init__(s,t0,c,r,n,spd,seed,pow,up):
        q=np.random.default_rng(seed); a=q.uniform(0,2*np.pi,n); u=np.stack([np.cos(a),np.sin(a),np.zeros(n)],1); s.x=np.array(c)+u*r*q.uniform(.6,1.1,n)[:,None]; s.v=u*(spd*.45*q.gamma(3,.33,n))[:,None]+np.array([0,0,1.])*(up*1.5*q.gamma(4,.25,n))[:,None]; s.L=.62*q.gamma(4,.25,n); s.k=q.uniform(1.,2.2,n); s.g=np.full(n,1.); s.br=q.gamma(2,.5,n)*pow; s.col=np.where(q.random((n,1))<.5,fx.WH,fx.GO); s.t0=t0; s.c=np.array(c,float); s.R=6; s.pow=pow
    def light(s,t): return 0
    def segs(s,t):
        a=t-s.t0
        if a<=0 or a>s.L.max(): return None
        m=a<s.L; a_=np.full(m.sum(),a); p0=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],a_); p1=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],np.maximum(a_-.03,0)); f=1-a/s.L[m]; u=(1-f)[:,None]; c=(fx.WH*1.2*(1-u)**4+s.col[m]*(1-(1-u)**4))*(f**.8*s.br[m])[:,None]; ok=p0[:,2]>.03; return p0[ok],p1[ok],c[ok],np.full(ok.sum(),.8)
class Pop(Spr):
    """éclat vers la caméra"""
    def __init__(s,t0,c,n,spd,seed,pow):
        q=np.random.default_rng(seed); d=q.normal(0,1,(n,3)); d[:,1]=-np.abs(d[:,1])*.7; d/=np.linalg.norm(d,axis=1,keepdims=True); s.x=np.array(c)+d*1.2; s.v=d*(spd*q.gamma(3,.33,n))[:,None]; s.L=.5*q.gamma(4,.25,n); s.k=q.uniform(2.,3.5,n); s.g=np.full(n,.7); s.br=q.gamma(2,.5,n)*pow; s.col=np.where(q.random((n,1))<.4,fx.WH,fx.GO); s.t0=t0; s.c=np.array(c,float); s.R=6; s.pow=pow
