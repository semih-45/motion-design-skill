"""particules de la scène B (partagées Blender / compositing)"""
import numpy as np, fx, digits as DG, json
B=.569925
class Outline:
    """le contour d'un texte se désintègre en étincelles à t0"""
    def __init__(s,t0,pts,n=5200,spd=16.,seed=1,life=1.5,col=fx.GO,col2=fx.WH,k=1.6,g=.55,pow=1.0,push=(0,-6,3)):
        r=np.random.default_rng(seed); s.t0=t0; P=np.concatenate(pts); i=r.integers(0,len(P),n); s.x=P[i]+r.normal(0,.35,(n,3)); d=r.normal(size=(n,3)); d/=np.linalg.norm(d,axis=1,keepdims=True); s.v=d*(spd*r.gamma(2.2,.45,n))[:,None]+np.array(push); s.L=life*r.gamma(4,.25,n); s.k=k*r.uniform(.7,1.4,n); s.g=np.full(n,g); s.col=np.where(r.random((n,1))<.35,col2,col); s.br=r.gamma(2.,.5,n)*pow; s.n=n; s.c=P.mean(0); s.pow=pow; s.R=30; s.kind='o'
    def light(s,t): a=t-s.t0; return 0 if a<0 or a>1.2 else s.pow*np.exp(-a/.22)*1.2
    def segs(s,t):
        a=t-s.t0
        if a<=0 or a>s.L.max(): return None
        m=a<s.L; a_=np.full(m.sum(),a); p0=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],a_); p1=fx.pos(s.x[m],s.v[m],s.k[m],s.g[m],np.maximum(a_-.045,0)); f=1-a/s.L[m]; u=(1-f)[:,None]; c=(fx.WH*1.3*(1-u)**4+s.col[m]*(1-(1-u)**4))*(f**.8*s.br[m])[:,None]; ok=p0[:,2]>.05; return p0[ok],p1[ok],c[ok],np.full(ok.sum(),.9)
def pts31():
    G=DG.GL; w=.0; out=[]; S=86.; X=(G['3']['x1']-G['3']['x0']); Y=(G['1']['x1']-G['1']['x0']); tot=X+Y+.03
    for ch,cx in (('3',(-tot/2+X/2)*S),('1',(tot/2-Y/2)*S)):
        x0=(G[ch]['x0']+G[ch]['x1'])/2
        for l in G[ch]['loops']: l=np.array(l); q=np.concatenate([l+(np.roll(l,-1,0)-l)*u for u in np.linspace(0,1,6,False)]); out.append(np.stack([cx+S*(q[:,0]-x0),np.full(len(q),163.),72+S*q[:,1]],1))
    return out
def digit_pts(i):
    ch,cx,cz=(DG.POS+[('7',DG.XD,DG.Z2)])[i]; return [np.concatenate([l+(np.roll(l,-1,0)-l)*u for u in np.linspace(0,1,6,False)]) for l in DG.loops(ch,cx,cz)]
def show():
    b=lambda x:x*B; import fw; L=fw.showA()                      # fins de l'ouverture encore visibles (même ordre = même fumée)
    L.append(Outline(b(16.06),pts31(),5200,30.,1,1.7,pow=.95))
    L.append(Outline(b(17.0),sum([digit_pts(i) for i in range(4)],[]),4200,13.,2,.9,pow=1.15)); L.append(Outline(b(18.06),digit_pts(3)+digit_pts(4),3600,24.,3,1.3,pow=1.5,push=(0,-9,5)))
    for x,c,R,k,co,c2,sd,p in ((17.0,(-44,200,96),30,'peony',fx.RE,fx.GO,31,.9),(17.5,(46,206,104),32,'willow',fx.GO,None,32,.9),(18.0,(0,186,96),46,'peony',fx.GO,fx.WH,33,1.5),(18.04,(0,186,96),30,'ring',fx.WH,None,34,.9),(18.25,(-54,196,84),30,'willow',fx.GO,None,35,1.0),(18.5,(56,196,92),34,'peony',fx.VI,fx.WH,36,1.0),(19.0,(-26,206,112),36,'peony',fx.BL,fx.WH,37,1.0),(19.25,(40,214,118),30,'palm',fx.GO,None,38,.9),(19.5,(70,240,96),34,'peony',fx.RE,fx.GO,39,1.0),(20.5,(150,330,96),44,'peony',fx.GO,fx.RE,40,1.0),(21.0,(20,350,110),46,'willow',fx.GO,None,41,1.1),(21.25,(190,300,90),36,'peony',fx.VI,fx.WH,42,.8)):
        L.append(fx.Burst(b(x),c,R,k,co,c2,n=220 if k!='ring' else 110,seed=sd,life=dict(peony=1.7,willow=2.4,ring=1.4,palm=1.9)[k],pow=p))
    return L
def trails():
    T=[]; j=0
    for ch,cx,cz in DG.POS:
        for L in DG.loops(ch,cx,cz):
            f=lambda t,L=L:DG.head(L,t,B); T.append(fx.Trail(f,DG.T_DRAW[0]*B+.03,DG.T_DRAW[1]*B-.01,3600,seed=50+j,life=.62,spd=9.,cone=.85,k=1.5,g=.8,pow=1.25,inherit=.03,floor=.05)); j+=1
    return T
def sun_el(b): return float(np.interp(b,[21.9,22.3,22.9,23.4,24.0,24.4],[-7.5,-4.2,.2,2.4,4.6,4.7]))
def heads(t): return [DG.head(L,t,B)[0] for ch,cx,cz in DG.POS for L in DG.loops(ch,cx,cz)]
