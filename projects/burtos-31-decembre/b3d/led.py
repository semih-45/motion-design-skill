"""contenu de l'écran géant (scène F) : vraie vidéo des véhicules en motion design, puis messages. led(f) -> RGB uint8 1080x1920"""
import numpy as np,cv2,skia,os,sys
W='/work/burtos/'; B=.569925; LW,LH=1080,1920
TF=lambda n:skia.Typeface.MakeFromFile(W+'fonts/'+n); LG='LuckiestGuy-Regular.ttf'
def ease(x): x=float(np.clip(x,0,1)); return x*x*(3-2*x)
def spring(x,f=2.2,d=7.): return 0. if x<=0 else 1-np.exp(-d*x)*np.cos(2*np.pi*f*x)
DEC=17/30/B                                              # la panne dure 17 images de plus : la suite est décalée d'un bloc
# la phrase de la panne, ligne par ligne : (texte, taille, hauteur, arrivée, couleur)
CREME,ROUGE=(255,240,215),(255,46,24)
PHRASE=(('EN CAS',258,330,42.42,CREME),('DE BESOIN,',178,540,42.66,CREME),('IL COUVRE',192,772,43.00,CREME),('NOS ARRIÈRES',145,962,43.30,CREME)); FIN=43.88+DEC
def neon(b,t0):
    """une ligne s'allume comme un néon : deux ratés très courts puis pleine puissance"""
    u=(b-t0)*B; return 0. if u<0 else .55 if u<.034 else .12 if u<.068 else 1.
def rays(t,c0,c1,cx=540,cy=900,n=16,sp=.35):
    yy,xx=np.mgrid[:LH//2,:LW//2].astype(np.float32)*2; a=np.arctan2(yy-cy,xx-cx)+t*sp; r=np.hypot(xx-cx,yy-cy)/1100; m=np.clip(np.sin(a*n)*7,-1,1)*.5+.5; g=np.clip(1.15-r*.85,.12,1.2)[...,None]; x=(np.array(c0)*(1-m[...,None])+np.array(c1)*m[...,None])*g; return cv2.resize(x.astype(np.float32),(LW,LH),interpolation=cv2.INTER_LINEAR)
def text(img,L):
    """L : (texte, taille, x, y, échelle, rotation, remplissage|None, contour, épaisseur, alpha)"""
    a=np.zeros((LH,LW,4),np.uint8); a[...,:3]=np.clip(img,0,255); a[...,3]=255; s=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType); c=s.getCanvas()
    for t,sz,x,y,k,rot,fill,st,w,al in L:
        if k<=.01 or al<=0: continue
        f=skia.Font(TF(LG),sz); b=skia.Rect(); wd=f.measureText(t); c.save(); c.translate(x,y); c.rotate(rot); c.scale(k,k); m=f.getMetrics(); yb=-(m.fAscent*.74)/2
        if st is not None: c.drawString(t,-wd/2,yb,f,skia.Paint(AntiAlias=True,Color=skia.Color(*st,int(255*al)),Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeJoin=skia.Paint.kRound_Join))
        if fill is not None: c.drawString(t,-wd/2,yb,f,skia.Paint(AntiAlias=True,Color=skia.Color(*fill,int(255*al))))
        c.restore()
    s.flushAndSubmit() if hasattr(s,'flushAndSubmit') else None; return a[...,:3].astype(np.float32)
_c={}
def src(k):
    if k not in _c: _c[k]=(cv2.imread(f'{W}car/use/{k:02d}.png')[...,::-1].astype(np.float32),cv2.imread(f'{W}car/use/m{k:02d}.png').astype(np.float32)/255)
    return _c[k]
def warp(x,z,cx,cy,rot=0,interp=cv2.INTER_CUBIC): M=cv2.getRotationMatrix2D((cx,cy),rot,z*LW/720); M[:,2]+=(LW/2-cx,LH*.47-cy); return cv2.warpAffine(x,M,(LW,LH),flags=interp,borderMode=cv2.BORDER_REPLICATE if x.ndim==3 and x.shape[2]==3 and x.max()>2 else cv2.BORDER_CONSTANT)
def footage(b):
    A=b<38.9; k=int(np.clip((b-38)*17.1,0,16)) if A else 17+int(np.clip((b-38.9)*17.1,0,16)); im,m=src(k); u=(b-38) if A else (b-38.9); p=np.exp(-u*7)
    if A: z,cx,cy=1.0+.30*p+.10*u,360,560; mv=m[...,2]; other=None
    else: q=ease(u/.45); z=1.08+.25*p+.62*q; cx,cy=360-165*q,520-22*q; mv=np.maximum(m[...,1],m[...,2])
    rot=(-5 if A else 4)*p; x=warp(im,z,cx,cy,rot); mk=np.clip(warp(mv,z,cx,cy,rot,cv2.INTER_LINEAR),0,1); ml=mk if A else np.clip(warp(m[...,1],z,cx,cy,rot,cv2.INTER_LINEAR),0,1)
    bg=rays(b*2,(26,8,62),(74,18,120)) if A else rays(-b*2,(60,6,10),(140,22,12)); g=cv2.cvtColor(x/255,cv2.COLOR_RGB2GRAY)[...,None]; yy=np.linspace(0,1,LH,dtype=np.float32)[:,None,None]; fl=np.clip((yy-.52)/.10,0,1); bg=bg*(1-fl)+(g*np.array([90,60,150] if A else [170,60,50]))*fl*.75
    bg=text(bg,[('1' if A else '2',1500,LW*.5+(60 if A else 160),LH*.40,1+.25*p,-6 if A else 6,None,(255,190,30),26,1.),('1' if A else '2',1500,LW*.5+(60 if A else 160),LH*.40,1+.25*p,-6 if A else 6,(255,176,14),(10,6,14),0.01,.92)])
    c=np.clip((x-128)*1.16+134,0,255); l=c.mean(2,keepdims=True); c=np.clip(l+(c-l)*1.22,0,255); 
    if not A: c=c*(.42+.58*ml[...,None])                         # la 207 en vedette
    # échos de contour (images précédentes) + contour néon
    o=bg
    for d,col in ((3,(120,30,255)),(2,(255,40,30)),(1,(255,120,10))):
        k2=k-d
        if (k2>=0 if A else k2>=17): m2=src(k2)[1]; m2=m2[...,2] if A else m2[...,1]; e=np.clip(warp(m2,z*1.012**d,cx,cy,rot,cv2.INTER_LINEAR),0,1); e=np.abs(cv2.GaussianBlur(e,(0,0),2)-.5); e=np.clip(1-e/.16,0,1); o=o+e[...,None]*np.array(col,np.float32)*(.9-.2*d)
    sh=cv2.GaussianBlur(mk,(0,0),40)[...,None]; o=o*(1-.55*sh); o=o*(1-mk[...,None])+c*mk[...,None]
    s_=cv2.GaussianBlur(ml,(0,0),2.2); e=np.clip(1-np.abs(s_-.5)/.30,0,1); gl=cv2.GaussianBlur(e,(0,0),9)*2.2+cv2.GaussianBlur(e,(0,0),30)*2.2; o=o+gl[...,None]*np.array([255,140,20],np.float32)*.55; o=o*(1-e[...,None])+np.array([255,236,190],np.float32)*e[...,None]
    y0=(b*1.7%1)*LH; sc=np.exp(-((np.arange(LH)-y0)/26)**2)[:,None,None]; o=o+sc*np.array([120,90,40]); return o+255*np.exp(-u*16)*.8
def led(f):
    b=f/30/B; t=f/30
    if b<39.62: x=footage(b)
    elif b<42.0:
        o=footage(min(b,39.62)); p=ease((b-39.6)/.35); g=rays(b*1.3,(255,150,6),(255,196,30)) ; x=o*(1-p)+g*p*.86
        u=b-40.98; k1=spring((b-40.9)*B); k2=spring((b-41.4)*B); L=[('2',840,540,500,k1,-5*(1-min(1,k1)),(16,10,12),(255,255,255),40,1),('VOITURES',188,540,985,k1,0,(16,10,12),None,0,1),('EN LIVRAISON',128,540,1175,k2,0,(16,10,12),None,0,1)]; x=text(x,L)
    elif b<44.12+DEC:
        r=np.random.default_rng(f); x=np.zeros((LH,LW,3),np.float32)+np.array([6,3,9])
        x=text(x,[(t_,sz,540,y,1+.16*np.exp(-max(0,b-t0)*B/.045),0,col,None,0,neon(b,t0)) for t_,sz,y,t0,col in PHRASE])
        gl=cv2.GaussianBlur(cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA),(0,0),9); x=x+cv2.resize(gl,(LW,LH))*.75; x=x*(1-ease((b-FIN)/.22))
        if b<42.35 or b>43.80+DEC:                              # parasites
            for i in range(7): y=r.integers(0,LH-90); h=r.integers(12,90); x[y:y+h]=np.roll(x[y:y+h],int(r.integers(-160,160)),1)+np.array(r.uniform(0,60,3))*(r.random()<.4)
    elif b<45.75+DEC:                                        # la flèche qui emmène la caméra derrière l'écran
        b=b-DEC; x=np.zeros((LH,LW,3),np.float32)+np.array([5,3,8]); k1=spring((b-44.10)*B,2.6,9); k2=spring((b-44.32)*B,2.6,9); a=1-ease((b-45.55)/.18); a_=np.zeros((LH,LW,4),np.uint8); a_[...,3]=255; sf=skia.Surface(a_,colorType=skia.kRGBA_8888_ColorType); c=sf.getCanvas()
        for i in range(5):                                   # chevrons qui défilent vers la droite
            u=((b-44.4)*1.9+i/5)%1; X=-160+u*1400; al=min(1,u*6)*min(1,(1-u)*6)*a*(b>44.2); p=skia.Path(); p.moveTo(X,1560); p.lineTo(X+150,1690); p.lineTo(X,1820); c.drawPath(p,skia.Paint(AntiAlias=True,Color=skia.Color(255,176,14,int(255*al)),Style=skia.Paint.kStroke_Style,StrokeWidth=64,StrokeCap=skia.Paint.kRound_Cap,StrokeJoin=skia.Paint.kRound_Join))
        x=x+a_[...,:3].astype(np.float32); x=text(x,[('REGARDE',174,604,1150,k1,0,(255,240,215),None,0,a),('DERRIÈRE',174,604,1350,k2,0,(255,46,24),None,0,a)]); gl=cv2.GaussianBlur(cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA),(0,0),9); x=x+cv2.resize(gl,(LW,LH))*.7
    else: x=np.zeros((LH,LW,3),np.float32)+np.array([3,2,5])
    return np.clip(x,0,255).astype(np.uint8)
_g=None
def leds(x):
    """trame de LED"""
    global _g
    if _g is None: q=5; yy,xx=np.mgrid[:LH,:LW]; r=np.hypot((xx%q)-(q-1)/2,(yy%q)-(q-1)/2)/(q/2); _g=(1.32*np.clip(1.35-r**2*.95,.30,1))[...,None].astype(np.float32)
    return x*_g
if __name__=='__main__':
    from concurrent.futures import ProcessPoolExecutor as PE
    def one(f): x=led(f); cv2.imwrite(f'{W}car/led/{f:05d}.png',cv2.resize(x,(270,480),interpolation=cv2.INTER_AREA)[...,::-1]); return cv2.resize(x,(216,384),interpolation=cv2.INTER_AREA)[...,::-1] if f in S else None
    os.makedirs(W+'car/led',exist_ok=True); S=(716,727,731,737,742,760,770,775,790)
    with PE(2) as ex: r=[x for x in ex.map(one,[f for f in range(int(sys.argv[1]) if len(sys.argv)>1 else 649,819)]) if x is not None]
    import json; json.dump({str(f):[float(v) for v in ((cv2.imread(f'{W}car/led/{f:05d}.png')[...,::-1]/255.)**2.2).mean((0,1))] for f in range(649,819)},open(W+'car/led/lum.json','w')); cv2.imwrite(W+'tmp/led.png',np.hstack(r))
