"""maquette du site affichée sur le téléphone géant (scène H). site(b) -> RGB uint8 590x1278. Uniquement des infos vraies (flyer + véhicules)."""
import numpy as np,cv2,skia,os,sys
W='/work/burtos/'; B=.569925; SW,SH=590,1278; PH=2790
TF=lambda n:skia.Typeface.MakeFromFile(W+'fonts/'+n); LG='LuckiestGuy-Regular.ttf'; BC='BarlowCondensed-Bold.ttf'
JA,NO,CR=(255,176,0),(14,10,9),(255,241,216)
def ease(x): x=float(np.clip(x,0,1)); return x*x*(3-2*x)
def cut(n,w):
    """produit officiel détouré, assemblé depuis ses couches (couleurs exactes de l'affiche)"""
    import json; J=json.load(open(f'{W}tex/{n}.json')); C=None
    for l in J['order']:
        q=cv2.imread(f'{W}tex/{n}_{l}.png',-1).astype(np.float32); a=q[...,3:]/255; p=np.concatenate([q[...,2::-1]*a,q[...,3:]],2); C=p if C is None else C*(1-a)+p
    y,x=np.nonzero(C[...,3]>40); C=C[y.min():y.max()+1,x.min():x.max()+1]; h=int(w*C.shape[0]/C.shape[1]); return skia.Image.fromarray(cv2.resize(C,(w,h),interpolation=cv2.INTER_AREA).round().clip(0,255).astype(np.uint8).copy(),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType)

def page():
    s=skia.Surface(SW,PH); c=s.getCanvas(); c.clear(skia.Color(*NO)); P=lambda col,a=255:skia.Paint(AntiAlias=True,Color=skia.Color(*col,a))
    def T(t,x,y,sz,col,f=LG,al='c',mw=None):
        F=skia.Font(TF(f),sz); w=F.measureText(t)
        if mw and w>mw: F=skia.Font(TF(f),sz*mw/w); w=mw
        c.drawString(t,x-(w/2 if al=='c' else 0),y,F,P(col)); return w
    # accueil
    c.save(); c.clipRect(skia.Rect(0,0,SW,770)); c.drawRect(skia.Rect(0,0,SW,770),P((255,150,6)))
    for i in range(18): a=i*2*np.pi/18; p=skia.Path(); p.moveTo(SW/2,470); p.lineTo(SW/2+1400*np.cos(a),470+1400*np.sin(a)); p.lineTo(SW/2+1400*np.cos(a+np.pi/18),470+1400*np.sin(a+np.pi/18)); c.drawPath(p,P((255,190,28)))
    T('LIVRAISON',SW/2,212,92,NO,mw=520); T('DE NUIT',SW/2,300,92,NO,mw=520); im=cut('bigstates',300); c.drawImage(im,SW/2-150,318); c.restore()
    c.drawRoundRect(skia.Rect(110,690,480,764),37,37,P(NO)); T('VOIR LA CARTE',SW/2,741,38,JA)
    # carte
    N=[('spicy','LE SPICY'),('bigstates','LE BIG STATES'),('montagnard','LE MONTAGNARD'),('mac10','LE MAC-10'),('curry','VIANDE POULET CURRY'),('merguez','POULET MERGUEZ'),('cordon','CORDON-BLEU')]
    T('LA CARTE',SW/2,860,70,JA)
    for i,(n,t) in enumerate(N[:6]):
        x=24+(i%2)*275; y=892+(i//2)*300; c.drawRoundRect(skia.Rect(x,y,x+266,y+284),26,26,P((40,29,20))); im=cut(n,150 if n in('spicy','bigstates','montagnard','mac10') else 214); k=min(1,196/im.height()); w,h=im.width()*k,im.height()*k; c.drawImageRect(im,skia.Rect(0,0,im.width(),im.height()),skia.Rect(x+133-w/2,y+112-h/2+6,x+133+w/2,y+112+h/2+6),skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)); T(t,x+133,y+262,33,CR,mw=240)
    # questions
    y=1880; T('UNE QUESTION ?',SW/2,y,74,JA,mw=520); y+=40
    for q,r in (('Vous livrez où ?','ORLÉANS ET ALENTOURS'),('Le 31, vous ouvrez quand ?','18H → LEVER DU SOLEIL'),('On est nombreux !','PRÉCOMMANDEZ')):
        c.drawRoundRect(skia.Rect(24,y,SW-24,y+176),28,28,P((40,29,20))); T(q,56,y+68,46,CR,BC,'l',mw=480)
        if '→' in r: a,b_=r.split(' → '); w=T(a,56,y+138,46,JA,al='l'); c.drawPath(arrow(56+w+18,y+122),P(JA)); T(b_,56+w+92,y+138,46,JA,al='l',mw=296)
        else: T(r,56,y+138,50,JA,al='l',mw=480)
        y+=196
    c.drawRoundRect(skia.Rect(24,y+10,SW-24,y+130),60,60,P(JA)); T('00 00 00 00 00',SW/2,y+94,64,NO,mw=480); T('Snapchat : VOTRE-COMPTE',SW/2,y+196,42,CR,BC)
    return s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].copy()
def arrow(x,y): p=skia.Path(); p.addRect(skia.Rect(x,y-6,x+38,y+6)); p.moveTo(x+32,y-22); p.lineTo(x+62,y); p.lineTo(x+32,y+22); p.close(); return p
def header():
    s=skia.Surface(SW,124); c=s.getCanvas(); c.clear(skia.Color(*NO)); q=cv2.cvtColor(cv2.imread(W+'b3d/tx/logo_disc.png',-1),cv2.COLOR_BGRA2RGBA).astype(np.float32); q[...,:3]*=q[...,3:]/255; L=skia.Image.fromarray(cv2.resize(q,(74,74),interpolation=cv2.INTER_AREA).clip(0,255).astype(np.uint8).copy(),colorType=skia.kRGBA_8888_ColorType); c.drawImage(L,20,44); c.drawString('BUR-TOS',108,100,skia.Font(TF(LG),50),skia.Paint(AntiAlias=True,Color=skia.Color(*JA)))
    for i in range(3): c.drawRoundRect(skia.Rect(SW-82,62+i*17,SW-30,70+i*17),4,4,skia.Paint(AntiAlias=True,Color=skia.Color(*CR)))
    c.drawRoundRect(skia.Rect(SW/2-70,10,SW/2+70,40),15,15,skia.Paint(AntiAlias=True,Color=skia.Color(0,0,0))); return s.toarray(colorType=skia.kRGBA_8888_ColorType)[...,:3].copy()
_p=None
def scroll(b):
    y=0.; 
    for t,d in ((50.95,740.),(51.45,320.),(51.95,452.)): u=np.clip((b-t)/.36,0,1); y+=d*(1-(1-u)**3)
    return min(y,PH-SH)
def site(b):
    global _p
    if _p is None: _p=(page(),header())
    y=scroll(b); M=np.float32([[1,0,0],[0,1,-y]]); x=cv2.warpAffine(_p[0],M,(SW,SH),flags=cv2.INTER_LINEAR); x[:124]=_p[1]; h=int(SH*SH/PH*.5); y0=int(130+(SH-150-h)*y/(PH-SH)); cv2.rectangle(x,(SW-10,y0),(SW-5,y0+h),(255,176,0),-1); return x
if __name__=='__main__':
    os.makedirs(W+'tmp/site',exist_ok=True); L={}
    for f in range(853,924): x=site(f/30/B); cv2.imwrite(f'{W}tmp/site/{f:05d}.png',cv2.resize(x,(295,639),interpolation=cv2.INTER_AREA)[...,::-1]); L[str(f)]=[float(v) for v in ((x/255.)**2.2).mean((0,1))]
    import json; json.dump(L,open(W+'tmp/site/lum.json','w')); p=page(); cv2.imwrite(W+'tmp/site.png',np.hstack([cv2.resize(p[:1395],(442,1046)),cv2.resize(p[1395:],(442,1046)),*[cv2.resize(site(b),(295*1046//639,1046)) for b in (50.5,51.4,52.5)]])[...,::-1])
