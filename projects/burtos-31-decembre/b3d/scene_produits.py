"""affichage 4K des produits officiels (image de l'affiche + relief) et de leurs noms (lettrage de l'affiche), par-dessus le décor 3D"""
import numpy as np,cv2,skia,json,math
from produit import *; from prod2 import *
BEAT=.569925
def ressort(x,f,d): return 0. if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
def lis(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
class Nom:
    """nom en 3D, même lettrage que dans l'aperçu : tranche noire, face blanche (seconde ligne jaune)"""
    F=None
    def __init__(s,tx,j):
        if Nom.F is None: Nom.F=skia.Font(skia.Typeface.MakeFromFile(W_+'fonts/LuckiestGuy-Regular.ttf'),300)
        F=Nom.F; r=skia.Rect.MakeEmpty(); w=F.measureText(tx,bounds=r); p=34; W,H=int(r.width())+2*p,int(r.height())+2*p; pa=skia.TextBlob.MakeFromString(tx,F); R=skia.Rect.MakeEmpty(); F.measureText('H',bounds=R); s.h0=R.height(); s.dy=(r.height()-R.height())/2; s.W,s.H=W,H
        def im(col,cerne,face):
            a,sf=surf(W,H); c=sf.getCanvas(); q=skia.Paint(AntiAlias=True,Color=skia.Color(*col),Style=skia.Paint.kStrokeAndFill_Style,StrokeWidth=cerne,StrokeJoin=skia.Paint.kRound_Join); c.drawTextBlob(pa,p-r.left(),p-r.top(),q)
            if face: c.drawTextBlob(pa,p-r.left(),p-r.top(),skia.Paint(AntiAlias=True,Color=skia.Color(*face)))
            return skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
        s.face=im((14,12,14),14,(255,250,240) if j==0 else (255,205,0)); s.dos=[im(c,14,None) for c in ((8,7,8),(16,13,14),(30,24,22),(44,34,28))]
    def draw(s,c,cam,o,ux,uz,nr,h,al=1.,ep=.30):
        """o = centre (monde), ux/uz = axes, nr = vers la caméra, h = hauteur des lettres (m)"""
        k=h/s.h0; w2,h2=s.W*k/2,s.H*k/2; o=o+uz*s.dy*k; N=13; sp=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
        for i in range(N+1):
            t=i/N; P=o+nr*(t-1)*ep; q=np.array([P-ux*w2+uz*h2,P+ux*w2+uz*h2,P+ux*w2-uz*h2,P-ux*w2-uz*h2]); x,y,d=cam.proj(q)
            if d.min()<.3: return
            m=skia.Matrix(); m.setPolyToPoly([skia.Point(0,0),skia.Point(s.W,0),skia.Point(s.W,s.H),skia.Point(0,s.H)],[skia.Point(float(a),float(b)) for a,b in zip(x,y)]); img=s.face if i==N else s.dos[3 if i==N-1 else 0 if i<3 else 1 if i<7 else 2]; p=skia.Paint(AntiAlias=True); p.setAlphaf(float(al)); c.save(); c.concat(m); c.drawImage(img,0,0,sp,p); c.restore()
class Scene:
    def __init__(s): s.P={}; s.N={}; s.C={}
    def prod(s,i):
        if i not in s.P:
            p=s.P[i]=Produit(FOODS[i]); s.N[i]=[Nom(t,j) for j,t in enumerate(NAMES[i])]
        return s.P[i]
    def pose(s,i,b):
        """place du produit i : image entière de l'affiche, posée sur son plateau ; petit battement sur le temps, rien d'autre"""
        x,y=PD[i]; u=(b-T0[i])*BEAT; H_=haut(i); bu=i<NB; k=1.
        for tb in ((0.,1.) if bu else (0.,)):
            v=u-tb*BEAT
            if v>=0: k+=(.045 if tb==0 else .03)*math.exp(-v/.09)
        return dict(x=x,y=y,z=ZP+LEV,w=WD[i]*k,yaw=math.radians(FACE*SG[i]),dref=9.35 if bu else 8.35,zref=(H_/2+.15) if bu else (H_/2+.85),kz=1.,rel=1.),None,1.,0.
    def scene(s,c,cam,b,ech):
        """dessine tout ce qui est visible à l'instant b"""
        L=[i for i in range(len(PD)) if (T0[i]-1.7<=b or i==0) and b<(T0[i+1]+.6 if i+1<len(PD) else 99)]
        if getattr(s,'vu',None): L=[i for i in L if i in s.vu]                # essais : seulement certains produits
        L.sort(key=lambda i:-np.linalg.norm(np.array(PD[i])-cam.c[:2]))
        for i in L:
            p=s.prod(i); pl,an,lum,ec=s.pose(i,b); x,y=PD[i]
            # reflet dans le plateau noir
            r=WD[i]*.62*.965; t=np.linspace(0,2*np.pi,72,endpoint=False); X,Y,D=cam.proj(np.stack([x+r*np.cos(t),y+r*np.sin(t),0*t+ZP],1))
            if D.min()>.3:
                O=p.geo(cam,{**pl,'rel':0.},an,miroir=ZP); pa=skia.Path(); pa.addPoly([skia.Point(float(a),float(b_)) for a,b_ in zip(X,Y)],True); c.save(); c.clipPath(pa,skia.ClipOp.kIntersect,True); y0=float(cam.proj(np.array([x,y,ZP]))[1]); q=skia.Paint(ImageFilter=skia.ImageFilters.Blur(7*ech,7*ech)); q.setAlphaf(.26*lum); c.saveLayer(None,q); p.draw(c,O,mip=True,ordre=range(len(p.L)-1,-1,-1) if i<NB else None); c.restore(); c.restore()
            O=p.geo(cam,pl,an); x0,x1,y0_,y1_=etirer(O)
            if lum<.999 or ec>.01:
                q=skia.Paint(); k=lum+ec*.75; a=ec*.22; q.setColorFilter(skia.ColorFilters.Matrix([k,0,0,0,a, 0,k,0,0,a*.86, 0,0,k,0,a*.55, 0,0,0,1,0])); c.saveLayer(None,q); p.draw(c,O); c.restore()
            else: p.draw(c,O)
            s.nom(c,cam,i,b,pl)
    def nom(s,c,cam,i,b,pl):
        u=(b-T0[i])*BEAT; v=math.radians(FACE*SG[i]); nr=np.array([math.sin(v),-math.cos(v),0.]); ux=np.array([math.cos(v),math.sin(v),0.]); uz=np.array([0,0,1.]); h=NOMH[i]; n=len(s.N[i]); zt=sommet(i)+NOMZ[i]; fin=(T0[i+1] if i+1<len(PD) else TF)-b
        for j,N in enumerate(s.N[i]):
            a=u-.05-.055*j; g=ressort(a,2.9,11.)
            if a<=0: continue
            pu=0.
            if i<NB: q=(b-T0[i]-1.0)*BEAT; pu=.05*math.exp(-q/.10) if q>=0 else 0.
            o=np.array([PD[i][0],PD[i][1],zt+(n-1-j)*h*1.30+h/2])+nr*NOMY; tl=math.radians(-34*(1-min(1,g))); uzz=uz*math.cos(tl)+nr*math.sin(tl); N.draw(c,cam,o,ux,uzz,nr,h*max(.02,g)*(1+pu),al=min(1,a/.04))
def surf(W,H): a=np.zeros((H,W,4),np.uint8); return a,skia.Surface(a,colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)
def camera(C,choreo,Cam,b,W,H): return Cam(choreo.at(C,b),W,H)
def sur(y,f,W,H,C,choreo,Cam,dessin,reperes,ob=.5):
    """ajoute des produits à l'image finale y (uint8) ; flou de mouvement par sous-images quand ça bouge vite. reperes(b) = points du monde suivis"""
    b=f/30/BEAT; db=ob/30/BEAT; mv=0.
    for A,Z in zip(reperes(b-db/2),reperes(b+db/2)):
        a0,a1=camera(C,choreo,Cam,b-db/2,W,H).proj(A),camera(C,choreo,Cam,b+db/2,W,H).proj(Z); mv=max(mv,float(np.hypot(a1[0]-a0[0],a1[1]-a0[1]).max()) if min(a0[2].min(),a1[2].min())>.3 else 400.)
    k=1 if mv<3.5*W/2160 else int(np.clip(math.ceil(mv/(5*W/2160)),2,72)); red=4 if mv>170*W/2160 else 2 if mv>60*W/2160 else 1; w,h=W//red,H//red; ac=None
    for j in range(k):
        bb=b+db*((j+.5)/k-.5); a,sf=surf(w,h); dessin(sf.getCanvas(),camera(C,choreo,Cam,bb,w,h),bb,w/2160); ac=a.astype(np.float32) if ac is None else ac+a
    ac/=k; ac=cv2.resize(ac,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,255) if red>1 else ac; o=y.astype(np.float32)*(1-ac[...,3:]/255)+ac[...,:3]; return np.clip(o+.5,0,255).astype(np.uint8)
def rep(x,y,z,h): return np.array([[x,y,z+h*t] for t in (0,.5,1.)])
def pose_sur(S,C,choreo,Cam,y,f,W,H):
    """scène D : les 8 produits"""
    i=max(k for k in range(len(PD)) if T0[k]-.18<=f/30/BEAT or k==0); return sur(y,f,W,H,C,choreo,Cam,S.scene,lambda b:[rep(*PD[i],ZP,haut(i))])
class Libre:
    """un produit officiel posé n'importe où dans une scène, toujours tourné vers la caméra (image exacte de l'affiche)"""
    def __init__(s,n): s.p=Produit(n); s.r=s.p.h/s.p.w
    def draw(s,c,cam,x,y,z,w,kz=1.,rot=0.):
        d=math.hypot(cam.c[0]-x,cam.c[1]-y); s.p.draw(c,s.p.geo(cam,dict(x=x,y=y,z=z,w=w,yaw=math.atan2(cam.c[0]-x,-(cam.c[1]-y))+rot,dref=d,zref=s.r*w/2,kz=kz,rel=1.),None))
class SceneH:
    """53 : un burger officiel jaillit du téléphone"""
    def __init__(s): s.L=Libre('spicy')
    def pl(s,b):
        import fxH; u=(b-52.95)/.42; e=lis(u); k=ressort((b-52.95)*BEAT,1.9,6.5); a=math.radians(float(fxH.az(b))); d=.2+4.1*e; return 0+d*math.sin(a),122-d*math.cos(a),7.4-2.35*e+1.1*math.sin(min(1,max(0,u))*math.pi)+.06*math.sin(b*3),3.15*max(.001,k)
    def scene(s,c,cam,b,ech):
        if b>52.96: s.L.draw(c,cam,*s.pl(b),rot=math.radians(26*(1-lis((b-52.95)/.42))+4*math.sin((b-53)*2.2)))
    def sur(s,y,f,W,H,C,choreo,Cam):
        if f/30/BEAT<52.95: return y
        g=lambda b:[rep(*(q:=s.pl(max(b,52.97)))[:3],s.L.r*q[3])]; return sur(y,f,W,H,C,choreo,Cam,s.scene,g)
class SceneI:
    """image finale : trois burgers officiels sur la cale"""
    def __init__(s): import fxI; s.fx=fxI; s.L=[Libre(n) for n in fxI.TRIO]
    def pl(s,i,b):
        p=s.fx.POS[i]; u=b-s.fx.LAND[i]; h=max(0,u); sq=1-.10*math.exp(-h*8)*math.sin(h*24) if u>0 else 1.03; k=(2-sq)**.5; return p[0],p[1],.835+s.fx.saut(i,b),s.fx.LAR[i]*k,sq/k
    def on(s,b): return [i for i in range(3) if b>s.fx.LAND[i]-.32]
    def scene(s,c,cam,b,ech):
        for i in s.on(b): x,y,z,w,kz=s.pl(i,b); s.L[i].draw(c,cam,x,y,z,w,kz)
    def sur(s,y,f,W,H,C,choreo,Cam):
        L=s.on(f/30/BEAT)
        if not L: return y
        return sur(y,f,W,H,C,choreo,Cam,s.scene,lambda b:[rep(*(q:=s.pl(i,b))[:3],s.L[i].r*q[3]) for i in L])
