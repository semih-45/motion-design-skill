import sys,os,time; sys.path.insert(0,'/work/burtos/b3d')
import numpy as np,cv2,skia,exr,fx,fw,choreo
cv2.setNumThreads(1)
W0='/work/burtos/b3d/'; B=fw.B; Q=64.
def aces(x): return np.clip((x*(2.51*x+.03))/(x*(2.43*x+.59)+.14),0,1)
def sm(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
class Cam:
    def __init__(s,o,W,H): s.c,s.R,s.f,s.W,s.H=o['cam'],o['R'],float(o['lens'])/36*H,W,H
    def proj(s,p):
        q=(np.asarray(p)-s.c)@s.R; d=-q[...,2]; z=np.maximum(d,1e-3); return s.W/2+s.f*q[...,0]/z,s.H/2-s.f*q[...,1]/z,d
    def rays(s,w,h):
        f=s.f*h/s.H; x,y=np.meshgrid((np.arange(w)+.5-w/2)/f,-(np.arange(h)+.5-h/2)/f); return x[...,None]*s.R[:,0]+y[...,None]*s.R[:,1]-s.R[:,2]
def layer(W,H): a=np.zeros((H,W,4),np.float16); return a,skia.Surface(a,colorType=skia.kRGBA_F16_ColorType)
def puffs(n=8,N=256):
    r=np.random.default_rng(5); out=[]; yy,xx=np.mgrid[:N,:N]/(N/2)-1; rad=np.hypot(xx,yy)
    for i in range(n):
        s=0
        for k,a in ((3,1.),(6,.6),(12,.36),(24,.2),(48,.1)): s=s+a*cv2.resize(r.normal(size=(k+3,k+3)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC)
        s=(s-s.mean())/s.std(); out.append((np.clip(np.clip(1-rad,0,1)**1.1*(1.05+.62*s),0,1)*np.clip((1-rad)*3,0,1)).astype(np.float32))
    return out
PUFF=[skia.Image.fromarray((np.repeat((p*255)[...,None],4,2)).astype(np.uint8),colorType=skia.kRGBA_8888_ColorType) for p in puffs()]
PF=puffs(N=160)
def puff(C,A,x,y,R,rot,v,rgb,a):
    h,w=C.shape[:2]; R=max(R,1.); x0,x1,y0,y1=max(0,int(x-R)),min(w,int(x+R)+2),max(0,int(y-R)),min(h,int(y+R)+2)
    if x1<=x0 or y1<=y0 or a<=.002: return
    N=PF[v].shape[0]; M=cv2.getRotationMatrix2D((N/2,N/2),rot,2*R/N); M[:,2]+=(x-x0-N/2,y-y0-N/2); m=cv2.warpAffine(PF[v],M,(x1-x0,y1-y0),flags=cv2.INTER_LINEAR if R<N else cv2.INTER_CUBIC)[...,None]*a; m=np.clip(m,0,1); C[y0:y1,x0:x1]=C[y0:y1,x0:x1]*(1-m)+m*np.asarray(rgb,np.float32); A[y0:y1,x0:x1]=A[y0:y1,x0:x1]*(1-m)+m
def gauss(G,x,y,r,rgb):
    h,w=G.shape[:2]; R=r*3; x0,x1,y0,y1=max(0,int(x-R)),min(w,int(x+R)+2),max(0,int(y-R)),min(h,int(y+R)+2)
    if x1<=x0 or y1<=y0: return
    yy,xx=np.mgrid[y0:y1,x0:x1]; q=((xx-x)**2+(yy-y)**2)/(r*r); f=.85*np.exp(-q*11)+.10/(1+q*5)**2*np.clip(1-q/9,0,1)**2; G[y0:y1,x0:x1]+=(f[...,None]*rgb).astype(np.float32)
def lines(c,cam,S,Z,k,wk=.0011,minw=.55,gain=1.0,mask=None,cam1=None):
    if S is None: return
    p0,p1,col,wd=S; x0,y0,d0=cam.proj(p0); x1,y1,d1=(cam1 or cam).proj(p1); W,H=cam.W,cam.H; h,w=Z.shape
    ok=(d0>.12)&(d1>.12)&(np.minimum(x0,x1)<W+60)&(np.maximum(x0,x1)>-60)&(np.minimum(y0,y1)<H+60)&(np.maximum(y0,y1)>-60)
    xi=np.clip((x0*w/W).astype(int),0,w-1); yi=np.clip((y0*h/H).astype(int),0,h-1); ok&=Z[yi,xi]>d0-.35
    if mask is not None: ok&=mask[yi,xi]<.5
    I=col.max(1)>.012; ok&=I; pt=skia.Paint(AntiAlias=True,Style=skia.Paint.kStroke_Style,StrokeCap=skia.Paint.kRound_Cap,BlendMode=skia.BlendMode.kPlus)
    for i in np.nonzero(ok)[0]:
        rw=wd[i]*max(H*wk,min(H*.0034,cam.f*.0045/d0[i])); g=gain*k/Q*min(1.,(d0[i]/2.2)**1.5)
        if rw<minw: g*=rw/minw; rw=minw
        pt.setStrokeWidth(float(rw)); L=np.hypot(x1[i]-x0[i],y1[i]-y0[i]); q=col[i]*g*min(1.,(rw+6*H/1920)/(rw+.35*L)*1.3 if L>8*H/1920 else 1.); pt.setColor4f(skia.Color4f(float(q[0]),float(q[1]),float(q[2]),1.0),None)
        X0,Y0,X1,Y1=float(x0[i]),float(y0[i]),float(x1[i]),float(y1[i])
        if L<.5: c.drawLine(X0,Y0,X0+.01,Y0,pt)
        elif cam1 is None or L<rw*2.5: c.drawLine(X0,Y0,X1,Y1,pt)
        else:                                        # traînée effilée : tête vive, queue qui s'éteint
            for u0,u1,e,ww in ((0,.30,1.35,1.),(.30,.62,.62,.8),(.62,1.,.24,.55)):
                pt.setStrokeWidth(float(max(rw*ww,.45))); pt.setColor4f(skia.Color4f(float(q[0]*e),float(q[1]*e),float(q[2]*e),1.0),None); c.drawLine(X0+(X1-X0)*u0,Y0+(Y1-Y0)*u0,X0+(X1-X0)*u1,Y0+(Y1-Y0)*u1,pt)
def sprite(c,x,y,r,rot,img,rgb,a,add=False):
    m=skia.Matrix(); s=2*r/img.width(); m.setScale(s,s); m.postTranslate(-r,-r); m.postRotate(rot); m.postTranslate(x,y)
    p=skia.Paint(AntiAlias=False,BlendMode=skia.BlendMode.kPlus if add else skia.BlendMode.kSrcOver); p.setAlphaf(1.0)
    p.setColorFilter(skia.ColorFilters.Matrix([0,0,0,rgb[0]/Q*a,0, 0,0,0,rgb[1]/Q*a,0, 0,0,0,rgb[2]/Q*a,0, 0,0,0,a,0]) if False else skia.ColorFilters.Blend(skia.Color4f(rgb[0]/Q,rgb[1]/Q,rgb[2]/Q,a),None,skia.BlendMode.kSrcIn)); c.save(); c.concat(m); c.drawImage(img,0,0,skia.SamplingOptions(skia.FilterMode.kLinear),p); c.restore()
_r=np.random.default_rng(12); ST=_r.normal(size=(900,3)); ST[:,2]=np.abs(ST[:,2]); ST/=np.linalg.norm(ST,axis=1,keepdims=True); SB=_r.pareto(2.4,900)*.05+.012; SC=np.array([(1,.86,.7),(.8,.9,1),(1,1,1)])[_r.integers(0,3,900)]
class ShotA:
    def __init__(s): s.C=dict(np.load(W0+'choreo_A.npz')); s.show=fw.showA(); s.tr=fw.trails(s.C,choreo); s.fn=fw.rocketfn(s.C,choreo); s.fuse=np.load(W0+'fuse.npy') if os.path.exists(W0+'fuse.npy') else None
    def sm_list(s,t,cam):
        """bouffées de fumée : (pos, rayon, alpha, couleur, rotation, variante)"""
        L=[]; b=t/B
        for i,te in enumerate(np.arange(2.03*B,9.85*B,1/75)):
            a=t-te
            if a<=0 or a>3.4: continue
            r=np.random.default_rng(i); p,d,v=s.fn(te); q=p-d*(.7+1.3*r.random())*(1-np.exp(-a*3))+r.normal(0,1,3)*(.08+.20*a)+np.array([.25*a,-.1*a,.22*a]); q[2]=max(q[2],.12); R=(.13+.62*(1-np.exp(-a*1.5))+.22*a)*r.uniform(.8,1.3); al=.34*min(1,a/.04)*(1-a/3.4)**1.6
            if te<2.4*B: R*=1.25; al*=1.25
            lit=np.exp(-a/.13); c=np.array([1.9,.85,.28])*lit*1.5+np.array([.050,.043,.058])*(1+.8*np.exp(-a/.5)); L.append((q,R,al,c,r.uniform(0,360)+a*25*r.choice((-1,1)),i%8))
        for j,Bu in enumerate(s.show):
            a=t-Bu.t0
            if a<.12 or a>4.5: continue
            r=np.random.default_rng(100+j); n=16; lit=sum((o.light(t)*o.col.mean(0)*np.exp(-np.linalg.norm(o.c-Bu.c)/70) for o in s.show),np.zeros(3))
            for i in range(n): d=fx.sphere(n,r)[i]; q=Bu.c+d*Bu.R*.55*(1-np.exp(-a*1.6))*r.uniform(.5,1.2)+np.array([2.0*a,0,-1.2*a]); L.append((q,Bu.R*(.34+.13*a)*r.uniform(.8,1.3),.085*min(1,(a-.12)/.3)*(1-a/4.5),lit*.20+np.array([.020,.017,.030]),r.uniform(0,360)+a*6,(i+j)%8))
        return L
    def pre(s,f,rgb,Z,cam):
        b=f/30/B
        if not 5.0<b<6.6: return rgb
        h,w=Z.shape; P=cam.c+cam.rays(w,h)*np.minimum(Z,300.)[...,None]; m=sm(P[...,1],70.2,71.4)*(1-sm(P[...,1],83.0,83.4))*sm(P[...,2],1.2,3.4)*(P[...,2]<9.15); l=rgb@np.array([.2126,.7152,.0722]); k=.24+.12*np.clip(l/.8,0,1); return rgb*(1-m*(1-k))[...,None]
    def fuse_sparks(s,t):
        b=t/B
        if s.fuse is None or b>2.12: return None
        n=int(900*2.3*B); r=np.random.default_rng(3); te=np.sort(r.uniform(-.4,2.06*B,n)); a=t-te; L=.24*r.gamma(3,.33,n); m=(a>0)&(a<L); u=np.clip(te/B/2.02,0,1); x=s.fuse[((1-u)*(len(s.fuse)-1)).astype(int)]; d=r.normal(size=(n,3)); d[:,2]=np.abs(d[:,2])*.9+.15; d/=np.linalg.norm(d,axis=1,keepdims=True); v=d*(1.9*r.gamma(3,.33,n))[:,None]
        if not m.any(): return None
        a,x,v,L=a[m],x[m],v[m],L[m]; k=np.full(len(a),3.2); g=np.full(len(a),.8); p0=fx.pos(x,v,k,g,a); p1=fx.pos(x,v,k,g,np.maximum(a-.014,0)); f=(a/L)[:,None]; return p0,p1,(fx.WH*(1-f)**2*1.4+fx.GO*f)*((1-f)**.6)*1.5,np.full(len(a),.55)
    def draw(s,f,W,H,Z,cam,txt=None):
        t=f/30; b=t/B; a,sf=layer(W,H); c=sf.getCanvas(); k=6.
        # étoiles
        x,y,d=cam.proj(cam.c+ST*3000.); h,w=Z.shape; pt=skia.Paint(AntiAlias=True)
        for i in np.nonzero((d>0)&(x>0)&(x<W)&(y>0)&(y<H))[0]:
            if Z[int(y[i]*h/H),int(x[i]*w/W)]>1e4: q=SC[i]*SB[i]*2.2*(.75+.25*np.sin(t*7+i))/Q; pt.setColor4f(skia.Color4f(*map(float,q),1.0),None); pt.setBlendMode(skia.BlendMode.kPlus); c.drawCircle(float(x[i]),float(y[i]),float(H*.00042*(1+SB[i]*3)),pt)
        # croissant de lune (celui du logo)
        az,el=np.radians(-16.5),np.radians(24.5); dm=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)]); mx,my,md=cam.proj(cam.c+dm*2400.)
        if md>0 and -99<mx<W+99 and -99<my<H+99:
            R=62*cam.f/2400; up=cam.proj(cam.c+dm*2400.+np.array([0,0,60.])); an=np.degrees(np.arctan2(up[0]-mx,my-up[1])); vis=Z[int(np.clip(my*h/H,0,h-1)),int(np.clip(mx*w/W,0,w-1))]>1e4
            if vis:
                p=skia.Path(); p.addCircle(0,0,1); q=skia.Path(); q.addCircle(.47,-.10,.97); p=skia.Op(p,q,skia.PathOp.kDifference_PathOp); m=skia.Matrix(); m.setRotate(float(an)-14); m.postScale(float(R),float(R)); m.postTranslate(float(mx),float(my)); p.transform(m); bl=H*.0020*np.clip((3.-b)/1.,0,1)
                pt=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus); pt.setColor4f(skia.Color4f(1.9/Q,1.65/Q,1.18/Q,1.),None)
                if bl>.6: pt.setMaskFilter(skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,float(bl)))
                c.drawPath(p,pt)
        # fumée (loin -> près)
        P=s.sm_list(t,cam); e=max(1,H//960); hw,hh=W//e,H//e; SC_=np.zeros((hh,hw,3),np.float32); SA=np.zeros((hh,hw,1),np.float32); GL=np.zeros((hh,hw,3),np.float32)
        if P:
            q=np.array([p[0] for p in P]); x,y,d=cam.proj(q)
            for i in np.argsort(-d):
                if d[i]<.35: continue
                R=P[i][1]*cam.f/d[i]
                if x[i]<-R or x[i]>W+R or y[i]<-R or y[i]>H+R: continue
                xi,yi=int(np.clip(x[i]*w/W,0,w-1)),int(np.clip(y[i]*h/H,0,h-1))
                if Z[yi,xi]<d[i]-P[i][1]*.6: continue
                puff(SC_,SA,x[i]/e,y[i]/e,R/e,P[i][4],P[i][5],P[i][3],float(P[i][2]*sm(d[i],.6,4.0)))
        for Bu in s.show:
            lines(c,cam,Bu.segs(t),Z,k*(.20 if Bu.kind in('willow','palm') else .40),wk=.00068,mask=txt)
        c1=Cam(choreo.at(s.C,(t-1/50)/B),W,H)
        for T in s.tr: lines(c,cam,T.segs(t),Z,k*.62,wk=.00055,cam1=c1)
        lines(c,cam,s.fuse_sparks(t),Z,k*.9,wk=.0005,cam1=cam)
        # éclats ponctuels
        def glow(p,r,rgb,I):
            x,y,d=cam.proj(np.array(p,float))
            if d<.1: return
            gauss(GL,float(x)/e,float(y)/e,r*hh,np.array(rgb)*I); return
            R=float(r*H); q=[float(v*I/Q) for v in rgb]; g=skia.GradientShader.MakeRadial((float(x),float(y)),R,[skia.Color4f(*q,1.),skia.Color4f(*[v*.22 for v in q],1.),skia.Color4f(*[v*.05 for v in q],1.),skia.Color4f(0,0,0,1.)],None,[0,.18,.45,1.]) if False else None
            for rr,ii in ((R,.05),(R*.5,.14),(R*.22,.45),(R*.09,1.6)):
                pt=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,rr*.42)); pt.setColor4f(skia.Color4f(*[v*ii for v in q],1.),None); c.drawCircle(float(x),float(y),rr*.55,pt)
        if s.fuse is not None and b<2.05: u=np.clip(b/2.02,0,1); glow(s.fuse[int((1-u)*(len(s.fuse)-1))],.030,(1,.60,.24),5*(.8+.4*np.random.default_rng(f).random()))
        if 2.0<b<9.95: p,d,v=s.fn(t); glow(p-d*.35,.034+.05*np.exp(-(b-2.0)*4),(1,.55,.20),7*(.8+.4*np.random.default_rng(f).random())*min(1,(9.95-b)/.3))
        for Bu in s.show:
            q=t-Bu.t0
            if 0<=q<.28: glow(Bu.c,.048*Bu.R/40,(1,.82,.56),10*Bu.pow*np.exp(-q/.055))
        return a[...,:3].astype(np.float32)*Q,SC_,SA,GL
SHOTS={'A':ShotA}
def fog(rgb,Z,cam,col=(.082,.047,.046),k=1.0):
    h,w=Z.shape; r=cam.rays(w,h); D=np.minimum(Z,1500.); dist=D*np.linalg.norm(r,axis=2); zc=cam.c[2]; dz=r[...,2]*D; hs=16.; e0=np.exp(-zc/hs); zp=np.maximum(zc+dz,0); e1=np.exp(-zp/hs); m=np.where(np.abs(dz)>.05,hs*(e0-e1)/np.where(np.abs(dz)>.05,dz,1),e0)*dist*.0016; F=1-np.exp(-(m+np.where(Z<1e4,dist*.00042,0))*k); F=np.clip(F,0,.78)[...,None]; return rgb*(1-F)+np.array(col)*F
def bloom(x,H):
    s=max(1,H//960); y=cv2.resize(np.minimum(x,60),(x.shape[1]//s,x.shape[0]//s),interpolation=cv2.INTER_AREA); h=y.shape[0]; acc=0
    for k,g in ((.0022,.42),(.007,.27),(.02,.18),(.055,.13)):
        d=max(1,int(h*k/2.2)); z=cv2.resize(y,(y.shape[1]//d,y.shape[0]//d),interpolation=cv2.INTER_AREA) if d>1 else y; z=cv2.GaussianBlur(z,(0,0),h*k/d); acc=acc+g*cv2.resize(z,(y.shape[1],y.shape[0]),interpolation=cv2.INTER_LINEAR)
    return cv2.resize(acc,(x.shape[1],x.shape[0]),interpolation=cv2.INTER_LINEAR)
def grade(x,f,ex=1.55,sat=1.10,vig=.30,grain=.006,bl=.17,up=1.0,net=None):
    """net : masque d'un écran filmé, où le halo ne doit pas voiler les textes (même exposition, sans le voile)"""
    H,W=x.shape[:2]; x=x*ex; h_=bloom(x,H); h_=h_ if net is None else h_+(x-h_)*net[...,None]; x=x*(1-bl)+h_*bl*1.7; yy,xx=np.mgrid[:H,:W].astype(np.float32); r=((xx/W-.5)**2*1.1+(yy/H-.5)**2*1.0)/.5; x=x*(1-vig*np.clip(r,0,1)**1.3)[...,None]
    y=aces(x*.92); l=y@np.array([.2126,.7152,.0722],np.float32); y=l[...,None]+(y-l[...,None])*sat; y=np.clip(y,0,1)**(1/2.2); y=y*(1+.05*(y-.5)*2*(1-np.abs(2*y-1)))+np.array([.004,.004,.010])*(1-y)
    if up>1.05:                                      # netteté : compense l'agrandissement du rendu 3D
        y=y.astype(np.float32); q=y@np.array([.3,.59,.11],np.float32); dl=q-cv2.GaussianBlur(q,(0,0),.62*up); y=np.clip(y+np.clip(dl*min(.95,.30+.22*up),-.09,.09)[...,None],0,1)
    n=np.random.default_rng(f).normal(0,grain,(H//2+1,W//2+1)).astype(np.float32); y=y+cv2.resize(n,(W,H))[...,None]*(1.1-y); return (np.clip(y,0,1)*255+.5).astype(np.uint8)
def net_z(Z):
    """profondeur nettoyée : sur les bords flous (mouvement), Blender la rend en pointillés ; on n'y garde que la valeur dominante"""
    q=np.minimum(Z,1e5).astype(np.float32); m3=cv2.medianBlur(q,3); b=(np.abs(q-m3)>.08*m3).astype(np.float32); k=cv2.blur(b,(7,7))>.12
    return np.where(k,cv2.medianBlur(m3,5),q)
SRMIX=float(__import__('os').environ.get('SRMIX','0.8'))
def frame(shot,f,path,W,H,**kw):
    d=exr.read(path); g=lambda s:next((v for k,v in d.items() if k.endswith(s)),None); rgb=g('Combined'); rgb=rgb[...,:3]; Z=next(v for k,v in d.items() if 'Depth' in k); Z=net_z(Z if Z.ndim==2 else Z[...,0])
    cam=Cam(choreo.at(shot.C,f/30/B),W,H)
    if hasattr(shot,'pre'): rgb=shot.pre(f,rgb,Z,cam)
    x=shot.fog(f,rgb,Z,cam) if hasattr(shot,'fog') else fog(rgb,Z,cam)
    up=H/x.shape[0]
    if up>1.9 and SRMIX>0:
        import sr; x=sr.agrandir(x,W,H,SRMIX); up=1.      # réseau d'agrandissement : matières et bords nets en 4K
    elif x.shape[0]!=H: x=np.maximum(x,0); x=x/(1+x); x=np.clip(cv2.resize(x,(W,H),interpolation=cv2.INTER_CUBIC),0,.992); x=x/(1-x)      # agrandi en « tons mappés » : bords des néons lisses
    if hasattr(shot,'mid'): x=shot.mid(f,x,Z,cam,W,H,d)
    T=next((v if v.ndim==2 else v[...,0] for q,v in d.items() if '.txt' in q),None); fxl,sc,sa,gl=shot.draw(f,W,H,Z,cam,T); u=lambda q:cv2.resize(q,(W,H),interpolation=cv2.INTER_LINEAR) if q.shape[0]!=H else q
    sc,sa,gl=u(sc),u(sa).reshape(H,W,1),u(gl)
    if T is not None: m=1-.94*np.clip(cv2.resize(T.astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR),0,1)[...,None]; sc=sc*m; sa=sa*m; gl=gl*(.35+.65*m)
    x=x*(1-sa)+sc+gl+fxl; x=x.astype(np.float32)
    if hasattr(shot,'light'): x=shot.light(f,x,Z,cam,W,H,d)
    if hasattr(shot,'gr'): kw={**shot.gr(f),**kw}
    y=grade(x,f,up=up,**kw); return shot.post(f,y,W,H,cam) if hasattr(shot,'post') else y
def over(x,c,a): return x*(1-np.clip(a,0,1))[...,None]+c
