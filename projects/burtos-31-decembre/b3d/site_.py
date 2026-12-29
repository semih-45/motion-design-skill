"""ce que montre le téléphone géant (scène H) : une visite du VRAI site burtos.fr, filmé image par image (../site/tournage.js) puis monté sur les temps de la musique.
site(f) -> RGB uint8 SW x SH ; site_flou(f) -> lumière linéaire avec le filé du défilement"""
import numpy as np,cv2,skia,os,sys,json
W='/work/burtos/'; D=W+'site/film/'; B=.569925; P=json.load(open(W+'b3d/visite.json')); K=P['finesse']; SW=P['largeur']*K; ET=P['etat']*K; HV=P['hauteur']*K; SH=ET+HV; NAV=72*K
TF=lambda n:skia.Typeface.MakeFromFile(W+'fonts/'+n)
def ease(x): x=float(np.clip(x,0,1)); return x*x*(3-2*x)
DUR=.38                                                  # durée d'un coup de pouce (en temps)
def scroll(b):
    """hauteur de page (points) : un coup de pouce par temps fort, puis une dérive lente pour que l'arrêt reste vivant"""
    y=float(P['carrousel']['y']); t0=None
    for t,c in P['defile']:
        if b<t: break
        u=min(1.,(b-t)/DUR); e=1-(1-u)**3.6*(1+.0*u); e+=.004*np.sin(np.pi*min(1,max(0,(b-t-DUR*.55)/.5)))*(b-t>DUR*.55); y=y+(c-y)*e; t0=t
    return y if t0 is None else y+9.*max(0.,b-t0-DUR*.8)
_=None
def charge():
    global _
    if _ is None:
        n=cv2.imread(D+'nav.png',-1).astype(np.float32); a=n[...,3:]/255; _=dict(bande=np.load(D+'bande.npy',mmap_mode='r'),nav=(n[:NAV,:,2::-1]*a[:NAV],a[:NAV]),etat=etat(),j=json.load(open(D+'bande.json')))
    return _
def etat():
    """barre d'état du téléphone : 18:00, l'heure d'ouverture du 31"""
    s=skia.Surface(SW,ET); c=s.getCanvas(); c.clear(skia.Color(4,4,4)); w=skia.Paint(AntiAlias=True,Color=skia.Color(255,255,255)); f=skia.Font(TF('BarlowCondensed-Bold.ttf'),23*K); f.setEmbolden(False); c.drawString('18:00',52*K,33*K,f,w); c.drawRoundRect(skia.Rect(SW/2-54*K,9*K,SW/2+54*K,39*K),15*K,15*K,skia.Paint(AntiAlias=True,Color=skia.Color(0,0,0)))
    x0=SW-82*K; [c.drawRoundRect(skia.Rect(x0+i*6*K,(30-4-3*i)*K,x0+(i*6+4)*K,30*K),K,K,w) for i in range(4)]; q=skia.Paint(AntiAlias=True,Color=skia.Color(255,255,255,150),Style=skia.Paint.kStroke_Style,StrokeWidth=1.2*K); c.drawRoundRect(skia.Rect(SW-52*K,18*K,SW-28*K,30*K),3.5*K,3.5*K,q); c.drawRoundRect(skia.Rect(SW-50*K,20*K,SW-32*K,28*K),2*K,2*K,w); return s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].astype(np.float32)
def image(nom,f):
    a,b=P[nom]['images']; p=f"{D}{dict(carrousel='car',carte='carte',commande='com')[nom]}_{min(max(f,a),b-1)}.png"; return cv2.imread(p)[...,::-1]
def lignes(y0,n,f):
    """n lignes de la page (en pixels) à partir de y0 : la bande fixe, plus les passages filmés en mouvement"""
    S=charge(); T=S['bande']; H=T.shape[0]; i=np.clip(np.arange(y0,y0+n),0,H-1); x=np.array(T[i[0]:i[-1]+1]); x=x if len(x)==n else np.concatenate([x,np.repeat(x[-1:],n-len(x),0)]); b=f/30/B
    def colle(q,h0):
        a,z=max(y0,h0),min(y0+n,h0+len(q))
        if z>a: x[a-y0:z-y0]=q[a-h0:z-h0]
    t1,t2=(t for t,_ in P['defile'])                       # les deux coups de pouce : burgers -> carte, carte -> commande
    if b<t1+DUR+.05: colle(image('carrousel',f),P['carrousel']['y']*K)
    if t1-.05<b<t2+DUR+.05: colle(image('carte',f),int(round(S['j']['carte'][0]*K)))
    if b>t2-.05: colle(image('commande',f)[NAV:],P['commande']['y']*K+NAV)
    return x
def doigt(x,f):
    """le toucher : un rond discret là où on appuie sur le burger"""
    b=f/30/B; u=(b-P['carrousel']['actions'][-1][0]+.07)/.42
    if not 0<u<1: return x
    cx,cy=SW/2,ET+(75+150)*K; r=(20+34*ease(u))*K; yy,xx=np.mgrid[int(cy-r-8):int(cy+r+8),int(cx-r-8):int(cx+r+8)]; d=np.hypot(xx-cx,yy-cy); a=np.clip(r-d,0,1)*.42*(1-u)+np.clip(1-np.abs(d-r)/(2.2*K),0,1)*.9*(1-u); q=x[yy.min():yy.max()+1,xx.min():xx.max()+1]; q[:]=q*(1-a[...,None])+255*a[...,None]; return x
def ecran(x,sous):
    """pose la barre du haut (translucide, comme sur le site) et la barre d'état"""
    S=charge(); o=np.empty((SH,SW,3),np.float32); o[ET:]=x; v=cv2.resize(cv2.GaussianBlur(cv2.resize(sous,(SW//8,NAV//8),interpolation=cv2.INTER_AREA),(0,0),14*K/8),(SW,NAV),interpolation=cv2.INTER_LINEAR); n,a=S['nav']; h=v*.18+7*.82; h[-K:]+=248*.08; o[ET:ET+NAV]=h*(1-a)+n; o[:ET]=S['etat']; return o
def site(f):
    y=int(round(scroll(f/30/B)*K)); x=lignes(y,HV,f).astype(np.float32); return np.clip(doigt(ecran(x,x[:NAV]),f),0,255).astype(np.uint8)
def site_flou(f,ob=.5):
    """moyenne de la page pendant l'ouverture de l'obturateur (filé vertical exact), en lumière linéaire 0..1"""
    b=f/30/B; h=ob/30/B/2; y0,y1=int(round(scroll(b-h)*K)),int(round(scroll(b+h)*K)); n=y1-y0
    if abs(n)<3: return (site(f).astype(np.float32)/255)**2.2
    a=min(y0,y1); n=abs(n); x=(lignes(a,HV+n,f).astype(np.float32)/255)**2.2; x=cv2.blur(x,(1,n),anchor=(0,0),borderType=cv2.BORDER_REPLICATE)[:HV]; g=lambda q:np.power(np.clip(q,0,1),1/2.2)*255; return (np.clip(ecran(g(x),g(x[:NAV])),0,255)/255)**2.2
def lumiere(L,blanc=.94,ex=1.48,sat=1.12,bl=.17):
    """lumière à donner à l'écran pour que, après l'étalonnage du film (comp.grade, scène H), le site garde ses vraies couleurs (son jaune surtout) : courbe inverse"""
    y=np.clip(L,0,1)*blanc**2.2; l=(y@np.array([.2126,.7152,.0722],np.float32))[...,None]; y=np.clip(l+(y-l)/sat,0,.97).astype(np.float32); a=2.51-2.43*y; b=.03-.59*y; x=(-b+np.sqrt(b*b+.56*a*y))/(2*a); return x/(.92*ex*(1-bl+1.7*bl))
def bande():
    """assemble la page entière à partir des photos (les arrêts de la visite par-dessus)"""
    J=json.load(open(D+'bande.json')); T=np.zeros((J['H']*K,SW,3),np.uint8)
    for n,y in J['L']: i=cv2.imread(D+n)[...,::-1]; y=int(round(y*K)); z=min(len(T),y+len(i)); T[y:z]=i[:z-y]
    np.save(D+'bande.npy',T); print('bande',T.shape,round(T.nbytes/2**20),'Mo')
if __name__=='__main__':
    if sys.argv[1:]==['bande']: bande(); sys.exit()
    from concurrent.futures import ProcessPoolExecutor as PE
    def un(f): cv2.setNumThreads(1); x=lumiere(cv2.resize(site_flou(f),(295,639),interpolation=cv2.INTER_AREA)); cv2.imwrite(f'{W}tmp/site/{f:05d}.png',(np.clip(x/.95,0,1)**(1/2.2)*255).round().astype(np.uint8)[...,::-1]); return [float(v) for v in x.mean((0,1))]
    os.makedirs(W+'tmp/site',exist_ok=True); F=range(*P['images'])
    with PE(3) as ex: L=dict(zip(map(str,F),ex.map(un,F,chunksize=4)))
    json.dump(L,open(W+'tmp/site/lum.json','w')); print(len(L),'images d ecran')
