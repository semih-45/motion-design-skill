"""affichage 4K des produits officiels (image de l'affiche + relief) et de leurs noms (lettrage de l'affiche), par-dessus le décor 3D"""
import numpy as np,cv2,skia,json,math
from produit import *; from prod2 import *
BEAT=.569925
def ressort(x,f,d): return 0. if x<=0 else 1-math.exp(-d*x)*math.cos(2*math.pi*f*x)
def lis(x): x=min(1.,max(0.,x)); return x*x*(3-2*x)
class Nom:
    """nom en 3D, même lettrage que dans l'aperçu : tranche noire, face blanche"""
    F=None
    def __init__(s,tx,j):
        if Nom.F is None: Nom.F=skia.Font(skia.Typeface.MakeFromFile(W_+'fonts/LuckiestGuy-Regular.ttf'),300)
        F=Nom.F; r=skia.Rect.MakeEmpty(); w=F.measureText(tx,bounds=r); p=34; W,H=int(r.width())+2*p,int(r.height())+2*p; pa=skia.TextBlob.MakeFromString(tx,F); R=skia.Rect.MakeEmpty(); F.measureText('H',bounds=R); s.h0=R.height(); s.dy=(r.height()-R.height())/2; s.W,s.H=W,H
        def im(col,cerne,face):
            a,sf=surf(W,H); c=sf.getCanvas(); q=skia.Paint(AntiAlias=True,Color=skia.Color(*col),Style=skia.Paint.kStrokeAndFill_Style,StrokeWidth=cerne,StrokeJoin=skia.Paint.kRound_Join); c.drawTextBlob(pa,p-r.left(),p-r.top(),q)
            if face: c.drawTextBlob(pa,p-r.left(),p-r.top(),skia.Paint(AntiAlias=True,Color=skia.Color(*face)))
            return skia.Image.fromarray(a.copy(),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType).withDefaultMipmaps()
        s.face=im((14,12,14),14,(255,255,255)); s.dos=[im(c,14,None) for c in ((8,7,8),(16,13,14),(30,24,22),(44,34,28))]
    def draw(s,c,cam,o,ux,uz,nr,h,al=1.,ep=.30):
        """o = centre (monde), ux/uz = axes, nr = vers la caméra, h = hauteur des lettres (m)"""
        k=h/s.h0; w2,h2=s.W*k/2,s.H*k/2; o=o+uz*s.dy*k; N=13; sp=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
        for i in range(N+1):
            t=i/N; P=o+nr*(t-1)*ep; q=np.array([P-ux*w2+uz*h2,P+ux*w2+uz*h2,P+ux*w2-uz*h2,P-ux*w2-uz*h2]); x,y,d=cam.proj(q)
            if d.min()<.3: return
            m=skia.Matrix(); m.setPolyToPoly([skia.Point(0,0),skia.Point(s.W,0),skia.Point(s.W,s.H),skia.Point(0,s.H)],[skia.Point(float(a),float(b)) for a,b in zip(x,y)]); img=s.face if i==N else s.dos[3 if i==N-1 else 0 if i<3 else 1 if i<7 else 2]; p=skia.Paint(AntiAlias=True); p.setAlphaf(float(al)); c.save(); c.concat(m); c.drawImage(img,0,0,sp,p); c.restore()
TW=[5.85,5.45,5.30,4.80]; TX=[-.03,-.20,-.24,-.38]                      # rafale : largeur (m) et décalage des 4 tacos, pour qu'ils restent entiers pendant que la caméra avance
TC=.955                                                                 # tacos un peu réduits : jamais collés au bord en fin de rotation
class Scene:
    def __init__(s): s.P={}; s.N={}; s.C={}
    def prod(s,i):
        if i not in s.P:
            p=s.P[i]=Produit(FOODS[i]); s.N[i]=[Nom(t,j) for j,t in enumerate(NAMES[i])]
        return s.P[i]
    def etages(s,i):
        """hauteur du centre de chaque couche au-dessus de celle du bas (m)"""
        if i not in s.C: p=s.prod(i); k=WD[i]/p.w; z=np.array([(p.by-q.cv[1])*k for q in p.L]); s.C[i]=z-z.min()
        return s.C[i]
    def pose(s,i,b):
        """place du produit i. Burger : il arrive serré, ses étages sautent sur le temps jusqu'à la place exacte de l'affiche, puis rebondissent au demi-temps.
        Taco : il tombe sur son plateau pile sur le temps, puis sursaute au demi-temps."""
        x,y=PD[i]; u=(b-T0[i])*BEAT; v=u-AC*BEAT; H_=haut(i); bu=i<NB; t=b*BEAT; ch=math.exp(-u/.055) if u>=0 else 0.; c2=math.exp(-v/.06) if v>=0 else 0.; k=1+.07*ch+.05*c2; kz=1.; dz0=0.; an=[]
        r2=lis((v+.028)/.028) if v<0 else math.exp(-v/.070)*math.cos(2*math.pi*3.4*v)                       # demi-temps : les étages se serrent d'un coup puis se relâchent
        saut=(.62*math.sin(math.pi*u/.21) if 0<u<.21 else 0.)+(.50*math.sin(math.pi*v/.17) if 0<v<.17 else 0.)
        if bu:
            z=s.etages(i); N=len(z); dz0=saut
            for j in range(N):
                g=ressort(u-.004*j,3.3,15.); f=1-g; sg=1 if j%2 else -1; am=min(1.,max(0.,(u-.16)/.12)); w=z[j]/max(z.max(),.1)
                an.append((-z[j]*(.52*f+.24*r2)+am*.030*math.sin(t*6.5+j*1.9),math.radians(sg*20*f+am*1.3*math.sin(t*5+j)),0.,math.radians(sg*(8.*f+3.2*r2*w)+am*.7*math.sin(t*5.6+j*2.3)),1.,sg*.08*r2*w))
        else:
            sg=SG[i]; ch0=max(0.,-u)/.13; dz0=5.0*min(1.,ch0)**1.7 if u<0 else .55*abs(math.exp(-u/.085)*math.sin(2*math.pi*2.6*u)); sq=1-.24*math.exp(-u*13)*math.cos(u*30) if u>=0 else 1.10; kz=sq; k*=TC; k*=(1/sq)**.42; h2=.62*max(0.,math.sin(math.pi*min(1.,v/.16))) if v>0 else 0.; sq2=1-.13*math.exp(-(v-.16)*14)*math.cos((v-.16)*30) if v>.16 else 1.; kz*=sq2; dz0+=h2
            an=[(0.,0.,0.,math.radians(sg*(13*min(1.,ch0) if u<0 else 7*math.exp(-u/.09)*math.sin(2*math.pi*3*u)+7*(h2/.62))),1.,0.)]*len(s.prod(i).L)
        return dict(x=x,y=y,z=ZP+LEV+dz0,w=WD[i]*k,yaw=math.radians(FACE*SG[i]),dref=9.35 if bu else 8.0,zref=(H_/2+.15) if bu else (H_/2+.55),kz=kz,rel=1.),an,1.,.24*ch
    def haut_(s,i,b):
        """de combien le haut du produit dépasse sa place (le nom suit)"""
        pl,an,_,_=s.pose(i,b); return pl['z']-ZP-LEV+(an[-1][0] if i<NB and FOODS[i]!='mac10' else an[-2][0] if i<NB else 0.)+haut(i)*(pl['w']/WD[i]*pl['kz']-1)
    def rafale(s,c,cam,b,ech,bc):
        """les 8 produits à toute vitesse sur le dernier plateau, toujours face à la caméra ; bc = milieu de l'image (un seul produit par image)"""
        k=int(np.clip((bc-RC0+.012)//RCP,0,7)); v=max(0.,(b-RC0-k*RCP)*BEAT); p=s.prod(k); x,y=PD[-1]; bu=k<NB; z=s.etages(k); e=math.exp(-v/.040); N=len(z); w=5.35 if bu else TW[k-NB]; dx=0. if bu else TX[k-NB]; ap=.24 if bu else .15; r=p.h/p.w; q=(b-RC0)/(RC1-RC0)
        an=[(-z[j]*.22*e,math.radians((1 if j%2 else -1)*7*e),0.,math.radians((1 if j%2 else -1)*4*e),1.,0.) for j in range(N)] if bu else [(0.,0.,0.,math.radians((9 if k%2 else -9)*e),1.,0.)]*N
        d=math.hypot(cam.c[0]-x,cam.c[1]-y); ya=math.atan2(cam.c[0]-x,-(cam.c[1]-y)); pl=dict(x=x+dx*math.cos(ya),y=y+dx*math.sin(ya),z=ZP+LEV+(.0 if bu else 1.60),w=w*(1+ap*e),yaw=ya+math.radians(17*(1-2*q)),dref=d,zref=r*w/2,kz=1.,rel=1.)
        s.poser(c,cam,p,pl,an,1.,.05*math.exp(-v/.045),x,y,w,ech,bu)              # pas d'éclat de lumière ici : 7 produits par seconde, cela ferait stroboscope
    def poser(s,c,cam,p,pl,an,lum,ec,x,y,w,ech,bu):
        """le reflet dans le plateau noir, puis le produit"""
        r=w*.62*.965; t=np.linspace(0,2*np.pi,72,endpoint=False); X,Y,D=cam.proj(np.stack([x+r*np.cos(t),y+r*np.sin(t),0*t+ZP],1))
        if D.min()>.3:
            O=p.geo(cam,{**pl,'rel':0.},an,miroir=ZP); pa=skia.Path(); pa.addPoly([skia.Point(float(a),float(b_)) for a,b_ in zip(X,Y)],True); c.save(); c.clipPath(pa,skia.ClipOp.kIntersect,True); q=skia.Paint(ImageFilter=skia.ImageFilters.Blur(7*ech,7*ech)); q.setAlphaf(.26*lum); c.saveLayer(None,q); p.draw(c,O,mip=True,ordre=range(len(p.L)-1,-1,-1) if bu else None); c.restore(); c.restore()
        O=p.geo(cam,pl,an)
        if lum<.999 or ec>.01:
            q=skia.Paint(); k=lum+ec*.75; a=ec*.22; q.setColorFilter(skia.ColorFilters.Matrix([k,0,0,0,a, 0,k,0,0,a*.86, 0,0,k,0,a*.55, 0,0,0,1,0])); c.saveLayer(None,q); p.draw(c,O); c.restore()
        else: p.draw(c,O)
    def scene(s,c,cam,b,ech):
        """dessine tout ce qui est visible à l'instant b"""
        bc=getattr(s,'bc',b)
        if bc>=RC0-.012: return s.rafale(c,cam,b,ech,bc)
        L=[i for i in range(len(PD)) if (T0[i]-1.2<=b or i==0) and b<(T0[i+1]+.6 if i+1<len(PD) else 99)]
        if getattr(s,'vu',None): L=[i for i in L if i in s.vu]                # essais : seulement certains produits
        L.sort(key=lambda i:-np.linalg.norm(np.array(PD[i])-cam.c[:2]))
        for i in L:
            p=s.prod(i); pl,an,lum,ec=s.pose(i,b); x,y=PD[i]; s.poser(c,cam,p,pl,an,lum,ec,x,y,WD[i],ech,i<NB); s.nom(c,cam,i,b,pl)
    def nom(s,c,cam,i,b,pl):
        """le nom arrive de la caméra et se plaque au-dessus du produit ; il est poussé par le pain du haut, et rebondit au demi-temps"""
        u=(b-T0[i])*BEAT; f=math.radians(FACE*SG[i]); az=math.atan2(cam.c[0]-PD[i][0],-(cam.c[1]-PD[i][1])); v=f*.42+az*.58; nr=np.array([math.sin(v),-math.cos(v),0.]); ux=np.array([math.cos(v),math.sin(v),0.]); uz=np.array([0,0,1.]); h=NOMH[i]; n=len(s.N[i]); hh=s.haut_(i,b); zt=sommet(i)+NOMZ[i]+(1.02*hh if hh>0 else .30*hh if u>.2 else 0.); q=u-AC*BEAT; pu=.085*math.exp(-q/.07) if q>=0 else 0.
        for j,N in enumerate(s.N[i]):
            a=u-.030-.045*j
            if a<=0: continue
            e=math.exp(-a/.036); o=np.array([PD[i][0],PD[i][1],zt+(n-1-j)*h*1.30+h/2])+nr*(NOMY+1.9*e); tl=math.radians(-20*e); uzz=uz*math.cos(tl)+nr*math.sin(tl); N.draw(c,cam,o,ux,uzz,nr,h*(1+.95*e)*(1+pu),al=min(1,a/.022))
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
    b0=f/30/BEAT; S.bc=b0; i=max(k for k in range(len(PD)) if T0[k]-.18<=b0 or k==0)
    def g(b):
        if b0>=RC0-.012: return [rep(*PD[-1],ZP,7.5)]
        z=S.haut_(i,b); return [rep(*PD[i],ZP,haut(i)),np.array([[*PD[i],ZP+haut(i)+z]])]
    return sur(y,f,W,H,C,choreo,Cam,S.scene,g)
class Libre:
    """un produit officiel posé n'importe où dans une scène, toujours tourné vers la caméra (image exacte de l'affiche)"""
    def __init__(s,n): s.p=Produit(n); s.r=s.p.h/s.p.w
    def draw(s,c,cam,x,y,z,w,kz=1.,rot=0.):
        d=math.hypot(cam.c[0]-x,cam.c[1]-y); s.p.draw(c,s.p.geo(cam,dict(x=x,y=y,z=z,w=w,yaw=math.atan2(cam.c[0]-x,-(cam.c[1]-y))+rot,dref=d,zref=s.r*w/2,kz=kz,rel=1.),None))
class SceneH:
    """59 : un burger officiel jaillit du téléphone"""
    T0=58.95
    def __init__(s): s.L=Libre('spicy')
    def pl(s,b):
        import fxH; u=(b-s.T0)/.42; e=lis(u); k=ressort((b-s.T0)*BEAT,1.9,6.5); a=math.radians(float(fxH.az(b))); d=.2+4.1*e; return 0+d*math.sin(a),122-d*math.cos(a),7.4-2.35*e+1.1*math.sin(min(1,max(0,u))*math.pi)+.06*math.sin(b*3),3.15*max(.001,k)
    def scene(s,c,cam,b,ech):
        if b>s.T0+.01: s.L.draw(c,cam,*s.pl(b),rot=math.radians(26*(1-lis((b-s.T0)/.42))+4*math.sin((b-s.T0-.05)*2.2)))
    def sur(s,y,f,W,H,C,choreo,Cam):
        if f/30/BEAT<s.T0: return y
        g=lambda b:[rep(*(q:=s.pl(max(b,s.T0+.02)))[:3],s.L.r*q[3])]; return sur(y,f,W,H,C,choreo,Cam,s.scene,g)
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
