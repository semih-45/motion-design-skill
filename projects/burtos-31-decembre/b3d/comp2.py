"""compositing des scènes B..I"""
from comp import *
import comp, digits as DG, fxB
from timeline import BEAT,FPS,fr
def rgbL(*c): return np.array(c,np.float32)
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
class Base:
    N='B'; moon=True; line_k=.40; show=(); tr=(); smoke_k=1.0
    def __init__(s): s.C=dict(np.load(W0+f'choreo_{s.N}.npz')); s.setup()
    def setup(s): pass
    def night(s,b): return 1.0
    def extra(s,f,t,b,c,cam,Z,GL,e,k,txt): pass
    def smokes(s,t):
        L=[]
        for j,Bu in enumerate(s.show):
            a=t-Bu.t0
            if a<.12 or a>4.5 or Bu.kind=='o': continue
            r=np.random.default_rng(100+j); n=16; lit=sum((o.light(t)*o.col.mean(0)*np.exp(-np.linalg.norm(o.c-Bu.c)/70) for o in s.show),np.zeros(3))
            for i in range(n): q=Bu.c+fx.sphere(n,r)[i]*Bu.R*.55*(1-np.exp(-a*1.6))*r.uniform(.5,1.2)+np.array([2.0*a,0,-1.2*a]); L.append((q,Bu.R*(.34+.13*a)*r.uniform(.8,1.3),.085*s.smoke_k*min(1,(a-.12)/.3)*(1-a/4.5),lit*.20+np.array([.020,.017,.030]),r.uniform(0,360)+a*6,(i+j)%8))
        return L
    def draw(s,f,W,H,Z,cam,txt=None):
        t=f/30; b=t/B; a,sf=layer(W,H); c=sf.getCanvas(); k=6.; h,w=Z.shape; nk=s.night(b)
        if nk>.01:
            x,y,d=cam.proj(cam.c+ST*3000.); pt=skia.Paint(AntiAlias=True)
            for i in np.nonzero((d>0)&(x>0)&(x<W)&(y>0)&(y<H))[0]:
                if Z[int(y[i]*h/H),int(x[i]*w/W)]>1e4: q=nk*SC[i]*SB[i]*2.2*(.75+.25*np.sin(t*7+i))/Q; pt.setColor4f(skia.Color4f(*map(float,q),1.0),None); pt.setBlendMode(skia.BlendMode.kPlus); c.drawCircle(float(x[i]),float(y[i]),float(H*.00042*(1+SB[i]*3)),pt)
            if s.moon:
                az,el=np.radians(-16.5),np.radians(24.5); dm=np.array([np.sin(az)*np.cos(el),np.cos(az)*np.cos(el),np.sin(el)]); mx,my,md=cam.proj(cam.c+dm*2400.)
                if md>0 and 0<=mx<W and 0<=my<H and Z[int(my*h/H),int(mx*w/W)]>1e4:
                    R=62*cam.f/2400; up=cam.proj(cam.c+dm*2400.+np.array([0,0,60.])); an=np.degrees(np.arctan2(up[0]-mx,my-up[1])); p=skia.Path(); p.addCircle(0,0,1); q=skia.Path(); q.addCircle(.47,-.10,.97); p=skia.Op(p,q,skia.PathOp.kDifference_PathOp); m=skia.Matrix(); m.setRotate(float(an)-14); m.postScale(float(R),float(R)); m.postTranslate(float(mx),float(my)); p.transform(m); pt=skia.Paint(AntiAlias=True,BlendMode=skia.BlendMode.kPlus); pt.setColor4f(skia.Color4f(1.9/Q*nk,1.65/Q*nk,1.18/Q*nk,1.),None); c.drawPath(p,pt)
        P=s.smokes(t); e=max(1,H//960); hw,hh=W//e,H//e; SC_=np.zeros((hh,hw,3),np.float32); SA=np.zeros((hh,hw,1),np.float32); GL=np.zeros((hh,hw,3),np.float32)
        if P:
            q=np.array([p[0] for p in P]); x,y,d=cam.proj(q)
            for i in np.argsort(-d):
                if d[i]<.35: continue
                R=P[i][1]*cam.f/d[i]
                if x[i]<-R or x[i]>W+R or y[i]<-R or y[i]>H+R: continue
                xi,yi=int(np.clip(x[i]*w/W,0,w-1)),int(np.clip(y[i]*h/H,0,h-1))
                if Z[yi,xi]<d[i]-P[i][1]*.6: continue
                puff(SC_,SA,x[i]/e,y[i]/e,R/e,P[i][4],P[i][5],P[i][3],float(P[i][2]*sm(d[i],.6,4.0)))
        for Bu in s.show: lines(c,cam,Bu.segs(t),Z,k*(.20 if Bu.kind in('willow','palm') else .62 if Bu.kind=='o' else s.line_k),wk=.00068 if Bu.kind!='o' else .0006,mask=txt)
        if len(s.tr):
            c1=Cam(choreo.at(s.C,(t-1/50)/B),W,H)
            for T in s.tr: lines(c,cam,T.segs(t),Z,k*.62,wk=.00055,cam1=c1)
        for Bu in s.show:
            q=t-Bu.t0
            if 0<=q<.28 and Bu.kind!='o': s.glow(GL,cam,Bu.c,.048*Bu.R/40,(1,.82,.56),10*Bu.pow*np.exp(-q/.055),e)
        s.extra(f,t,b,c,cam,Z,GL,e,k,txt)
        return a[...,:3].astype(np.float32)*Q,SC_,SA,GL
    def glow(s,GL,cam,p,r,rgb,I,e):
        x,y,d=cam.proj(np.array(p,float))
        if d>.1: gauss(GL,float(x)/e,float(y)/e,r*GL.shape[0],np.array(rgb)*I)
def flash(x,k,col=(1,.93,.80)):
    '''éclair : surtout de la surexposition, très peu de voile (le ciel reste profond)'''
    c=np.array(col,np.float32); return x if k<=0 else x*(1+7*k*c)+c*k*.22
# ================================================================ B
class ShotB(Base):
    N='B'
    def setup(s): s.show=fxB.show(); s.tr=fxB.trails()
    zb=590.
    def K(s,b): return float(ease((b-21.85)/1.35))
    def night(s,b): return 1-s.K(b)
    def sun(s,b,cam):
        el=np.radians(fxB.sun_el(b)); a=np.radians(32); return np.array([np.sin(a)*np.cos(el),np.cos(a)*np.cos(el),np.sin(el)])
    def fog(s,f,rgb,Z,cam):
        k=s.K(f/30/B); Zf=np.where((Z>560)&(Z<1e4)&(Z>s.zb),20.,Z) if k>0 else Z; return comp.fog(rgb,Zf,cam,rgbL(.082,.047,.046)*(1-k)+rgbL(.62,.27,.16)*k,1.0+.6*k)
    def extra(s,f,t,b,c,cam,Z,GL,e,k,txt):
        if 16.0<b<17.03:
            for i,p in enumerate(fxB.heads(t)): s.glow(GL,cam,p,.030,(1,.62,.28),6*(.75+.5*np.random.default_rng(f*7+i).random()),e)
    def light(s,f,x,Z,cam,W,H,d):
        b=f/30/B
        if b>21.9:
            h,w=H//4,W//4; r=cam.rays(w,h); r=r/np.linalg.norm(r,axis=2,keepdims=True); a=np.degrees(np.arccos(np.clip(r@s.sun(b,cam),-1,1))); g=(1.25*np.exp(-(a/12.)**2)+.55*np.exp(-a/13.))*s.K(b); z=cv2.resize(Z,(w,h),interpolation=cv2.INTER_NEAREST); g=g*np.where(z>1e4,1.,np.where(z>s.zb,.10,.40)); g=cv2.resize(cv2.GaussianBlur(g.astype(np.float32),(0,0),1.2),(W,H),interpolation=cv2.INTER_LINEAR); x=x+g[...,None]*rgbL(1.0,.50,.17)
        x=flash(x,.20*np.exp(-(b-17.0)/.07) if b>=17.0 else 0,(1,.8,.5)); x=flash(x,.20*np.exp(-(b-18.0)/.07) if b>=18.0 else 0,(1,.86,.62)); return flash(x,.12*ease((b-23.84)/.16)**2,(1,.62,.25))
    def gr(s,f): k=s.K(f/30/B); return dict(ex=1.55-.45*k,sat=1.10+.04*k)
SHOTS['B']=ShotB
# ================================================================ D
import fxD
class ShotD(Base):
    N='D'; moon=False; line_k=.34; smoke_k=.8
    def setup(s): s.show=fxD.show()
    def light(s,f,x,Z,cam,W,H,d):
        b=f/30/B; x=flash(x,.42*np.exp(-max(0,b-24)/.12),(1,.60,.25)) if b>=23.96 else x; k=float(ease(1-(b-24)/.40)); x=x*(rgbL(1,1,1)*(1-k)+rgbL(1.45,1.02,.66)*k)
        from prod2 import T0
        for t in T0[1:]:
            q=b-t
            if 0<=q<.4: x=flash(x,.06*np.exp(-q/.06),(1,.75,.4))
        return x
    def gr(s,f): return dict(ex=1.45,sat=1.12)
    def post(s,f,y,W,H,cam):
        import scene_produits as SP
        if not hasattr(s,'SP'): s.SP=SP.Scene()
        return SP.pose_sur(s.SP,s.C,choreo,Cam,y,f,W,H)
SHOTS['D']=ShotD
# ================================================================ E
import fxE
class ShotE(Base):
    N='E'; line_k=.36
    def setup(s): s.show=fxE.show()
    def light(s,f,x,Z,cam,W,H,d):
        b=f/30/B
        for t,k in ((34.0,.10),(36.05,.08)): x=flash(x,k*np.exp(-max(0,b-t)/.07),(1,.78,.45)) if b>=t-.04 else x
        return x
    def gr(s,f): return dict(ex=1.5,sat=1.12)
SHOTS['E']=ShotE
# ================================================================ F
import fxF
class ShotF(Base):
    N='F'; moon=True; line_k=.42; smoke_k=.7; G=.95
    def setup(s): s.show=fxF.show(); s.tr=fxF.trails(); import led; s.led=led; s.q=np.array([(-6.75,200,29.9),(6.75,200,29.9),(6.75,200,5.9),(-6.75,200,5.9)],float)
    def mid(s,f,x,Z,cam,W,H,d):
        """remplace l'écran basse définition par la vidéo nette (projection exacte + trame LED + flou de mouvement)"""
        b=f/30/B
        if b>=45.76: return x
        A=next((v if v.ndim==2 else v[...,0] for q,v in d.items() if '.led' in q),None)
        if A is None or A.max()<.02: return x
        A=np.clip(cv2.resize(A.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),0,1); I=s.led.led(f).astype(np.float32)/255; LW,LH=s.led.LW,s.led.LH
        def corners(b_): c_=Cam(choreo.at(s.C,b_),W,H); X,Y,D=c_.proj(s.q); return np.stack([X,Y],1).astype(np.float32)
        q0=corners(b); mag=np.linalg.norm(q0[3]-q0[0])/LH; k=1
        if mag<.62: k=.5; I=cv2.resize(I,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        L=np.maximum(I,0)**2.2*s.G; dots=float(sm(mag,.72,1.0))
        if dots>0 and k==1: L=L*(1-.55*dots)+s.led.leds(L)*.55*dots
        mv=np.abs(corners(b+.5/30/B/2)-corners(b-.5/30/B/2)).max(); n=1 if mv<1.2 else int(min(28,2+mv/1.3)); acc=0; r=np.float32([(0,0),(LW*k,0),(LW*k,LH*k),(0,LH*k)])
        for i in range(n): b_=b+(((i+.5)/n-.5)*.5/30/B if n>1 else 0); acc=acc+cv2.warpPerspective(L,cv2.getPerspectiveTransform(r,corners(b_)),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return (x*(1-A[...,None])+acc/n*A[...,None]).astype(np.float32)
    def extra(s,f,t,b,c,cam,Z,GL,e,k,txt):
        if 45.9<b:                                            # halo des phares sous la bâche
            h=fxF.heads(b); a=np.radians(78); fw_=np.array([np.sin(a),-np.cos(a),0]); r_=np.array([np.cos(a),np.sin(a),0])
            for sx in (-1,1):
                p=np.array([*fxF.CAR,5.0])+(fw_*2.15+r_*sx*.56)*1.18+np.array([0,0,.66*1.18]); s.glow(GL,cam,p,.028,(1,.62,.25),1.5*h,e); s.glow(GL,cam,p,.12,(1,.55,.20),.22*h,e)
    def chut(s,b,x,Z,cam,W,H):
        """« CHUT... » projeté en lumière sur les pavés, un point à chaque appel de phares"""
        if not 46.5<=b<47.93: return x
        if not hasattr(s,'gp'):
            o=choreo.at(s.C,47.8); c_=Cam(o,1080,1920); pt=lambda x_,y_:(lambda r:o['cam']+r*(fxF.ZS-o['cam'][2])/r[2])(np.array([(x_-540)/c_.f,-(y_-960)/c_.f,-1.])@o['R'].T)
            s.gp=np.array([pt(205,1392),pt(885,1392),pt(955,1625),pt(125,1625)]); s.tx={}
        n=0 if b<47.0 else 1 if b<47.25 else 2 if b<47.5 else 3
        if n not in s.tx:
            w,h=1000,920; m=np.zeros((h+400,w+400,4),np.uint8); c=skia.Canvas(m); fo=skia.Font(skia.Typeface.MakeFromFile(W0+'../fonts/LuckiestGuy-Regular.ttf'),330); p=skia.Paint(AntiAlias=True,Color=0xFFFFFFFF); t='CHUT'; q=fo.measureText(t+'...'); k=940/q; c.save(); c.translate(230,200+h*.93); c.scale(k,k*2.35); c.drawString(t+'.'*n,0,0,fo,p); c.restore(); g=m[...,3].astype(np.float32)/255; s.tx[n]=cv2.GaussianBlur(g,(0,0),3.)+.22*cv2.GaussianBlur(g,(0,0),26.)
        T=s.tx[n]; X,Y,D_=cam.proj(s.gp)
        if D_.min()<.3: return x
        L=cv2.warpPerspective(T,cv2.getPerspectiveTransform(np.float32([(200,200),(1200,200),(1200,1120),(200,1120)]),np.stack([X,Y],1).astype(np.float32)),(W,H),flags=cv2.INTER_LINEAR)
        r=cam.rays(W//2,H//2); dz=(fxF.ZS-cam.c[2])/np.minimum(r[...,2],-1e-4); ok=(np.abs(cv2.resize(Z,(W//2,H//2),interpolation=cv2.INTER_NEAREST)-dz)<.35+.02*dz).astype(np.float32); L=L*cv2.resize(cv2.GaussianBlur(ok,(0,0),1.),(W,H))
        l=x@np.array([.3,.59,.11],np.float32); tx=np.clip(l/(cv2.GaussianBlur(l,(0,0),H*.012)+.002),.35,2.2); I=(.30+.55*min(1.2,float(fxF.heads(b))))*min(1.,(b-46.5)/.04)*(1 if b<47.75 else .5+.5*np.sin(b*150)**2)
        return x+(L*tx*I)[...,None]*rgbL(1.0,.66,.27)
    def light(s,f,x,Z,cam,W,H,d):
        b=f/30/B; x=s.chut(b,x,Z,cam,W,H)
        for t,k,q in ((38.0,.16,(1,.85,.6)),(39.95,.22,(1,.72,.35)),(41.0,.10,(1,.72,.35)),(48.0,.15,(1,.78,.46))): x=flash(x,k*np.exp(-(b-t)/.08),q) if b>=t else x
        return x
    def gr(s,f):
        b=f/30/B; k=float(ease((b-45.6)/.7)) if b<48 else 0.; return dict(ex=1.5*(1+1.75*k),sat=1.10)      # dans le noir : l'œil s'habitue, on devine la voiture
SHOTS['F']=ShotF
# ================================================================ H
import fxH
class ShotH(Base):
    N='H'; moon=False; line_k=.36; smoke_k=.8; G=.95
    def setup(s): s.show=fxH.show(); import site_ as st; s.st=st
    def mid(s,f,x,Z,cam,W,H,d):
        b=f/30/B; A=next((v if v.ndim==2 else v[...,0] for q,v in d.items() if '.led' in q),None)
        if A is None or A.max()<.02: return x
        A=np.clip(cv2.resize(A.astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC),0,1); I=s.st.site(b).astype(np.float32)/255; SW,SH=s.st.SW,s.st.SH
        e=float(ease((b-52.93)/.26))                       # l'écran s'éteint derrière le burger qui en sort (le numéro reste allumé)
        if e>0: I=I*(1-.86*e*(1-np.clip((np.arange(I.shape[0])-958)/40.,0,1))[:,None,None]).astype(np.float32)
        def corners(b_): c_=Cam(choreo.at(s.C,b_),W,H); X,Y,D=c_.proj(fxH.quad(b_)); return np.stack([X,Y],1).astype(np.float32),D
        q0,D0=corners(b)
        if D0.min()<.3: return x
        mag=np.linalg.norm(q0[3]-q0[0])/SH; k=1
        if mag<.62: k=.5; I=cv2.resize(I,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
        L=I**2.2*s.G; mv=np.abs(corners(b+.5/30/B/2)[0]-corners(b-.5/30/B/2)[0]).max(); sy=abs(s.st.scroll(b+.25/30/B)-s.st.scroll(b-.25/30/B))*mag; n=1 if max(mv,sy)<1.2 else int(min(28,2+max(mv,sy)/1.3)); acc=0; r=np.float32([(0,0),(SW*k,0),(SW*k,SH*k),(0,SH*k)])
        for i in range(n):
            b_=b+(((i+.5)/n-.5)*.5/30/B if n>1 else 0)
            if sy>1.2: L=s.st.site(b_).astype(np.float32)/255; L=(cv2.resize(L,None,fx=k,fy=k,interpolation=cv2.INTER_AREA) if k!=1 else L)**2.2*s.G
            acc=acc+cv2.warpPerspective(L,cv2.getPerspectiveTransform(r,corners(b_)[0]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        return (x*(1-A[...,None])+acc/n*A[...,None]).astype(np.float32)
    def light(s,f,x,Z,cam,W,H,d):
        b=f/30/B
        for t,k,q in ((50.0,.16,(1,.80,.50)),(52.0,.10,(1,.80,.50)),(53.0,.16,(1,.74,.36))): x=flash(x,k*np.exp(-(b-t)/.07),q) if b>=t else x
        return flash(x,.20*ease((b-53.80)/.20)**2,(1,.62,.25))
    def gr(s,f): return dict(ex=1.48,sat=1.12)
    def post(s,f,y,W,H,cam):
        import scene_produits as SP
        if not hasattr(s,'SP'): s.SP=SP.SceneH()
        return s.SP.sur(y,f,W,H,s.C,choreo,Cam)
SHOTS['H']=ShotH
# ================================================================ I
import fxI
class ShotI(ShotB):
    """lever du soleil : le logo fait office de soleil"""
    N='I'; moon=False; line_k=.40; smoke_k=.5
    def setup(s): s.show=fxI.show(); s.tr=()
    def K(s,b): return fxI.K(b)
    def night(s,b): return max(0.,1-1.25*s.K(b))
    def extra(s,*a): pass
    def light(s,f,x,Z,cam,W,H,d):
        """halo et rayons qui tournent derrière le logo (ciel seulement), voile doré devant"""
        b=f/30/B; k=s.K(b); h,w=H//2,W//2; r=cam.rays(w,h); r=r/np.linalg.norm(r,axis=2,keepdims=True); p=fxI.center(b,cam.c)-cam.c; p/=np.linalg.norm(p); rt=np.cross(p,[0,0,1.]); rt/=np.linalg.norm(rt); up=np.cross(rt,p); X=r@rt; Y=r@up; D=r@p; an=np.degrees(np.arctan2(np.hypot(X,Y),D)); th=np.arctan2(Y,X)
        z=cv2.resize(Z,(w,h),interpolation=cv2.INTER_NEAREST); sky=(z>1e4).astype(np.float32); sky=cv2.GaussianBlur(sky,(0,0),.8); pu=1+.5*sum(np.exp(-(b-t)/.20) for t in (56,57,58,59) if b>=t); n=14; ry=np.clip(np.sin(th*n+b*.55)*3.2,-1,1)*.5+.5
        q=np.maximum(an-11.3,0); hal=.62*np.exp(-q/2.6)+.20*np.exp(-q/14.); ray=ry*np.exp(-q/16.)*np.clip(q/1.2,0,1)*.30*(.6+.4*pu); T_=next((v if v.ndim==2 else v[...,0] for n_,v in d.items() if '.txt' in n_),None); T_=cv2.resize(T_.astype(np.float32),(w,h),interpolation=cv2.INTER_LINEAR) if T_ is not None else 0; g=(hal*(.7+.3*pu)+ray)*sky+(1-sky)*(1-np.clip(T_,0,1))*np.where(z>560,0,.055*np.exp(-an/16.)); g=cv2.resize((g*min(1,k*1.3)).astype(np.float32),(W,H),interpolation=cv2.INTER_LINEAR); x=x+g[...,None]*rgbL(1.0,.40,.075)
        x=flash(x,.24*np.exp(-(b-54)/.13),(1,.62,.25)); return flash(x,.08*np.exp(-(b-56)/.09),(1,.72,.36)) if b>=56 else x
    def gr(s,f): k=s.K(f/30/B); return dict(ex=1.52-.46*k,sat=1.10+.08*k,bl=.17-.06*k)
    def post(s,f,y,W,H,cam):
        import scene_produits as SP
        if not hasattr(s,'SP'): s.SP=SP.SceneI()
        return s.SP.sur(y,f,W,H,s.C,choreo,Cam)
SHOTS['I']=ShotI
