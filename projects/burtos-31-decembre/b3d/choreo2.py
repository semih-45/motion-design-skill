"""trajectoires caméra des scènes B à I -> choreo_<X>.npz (240 Hz). Temps en battements."""
import numpy as np
from choreo import *
from timeline import SC
def shot(name,cam,tgt,roll,lens,amp,smc=.07,smt=.07,sma=.05,extra=None):
    b0,b1=SC[name]; b=np.arange(b0-.2,b1+.3,1/(HZ*BEAT)); c=track(cam,b,smc); T=track(tgt,b,smt); v=T-c; yaw=np.degrees(np.unwrap(np.arctan2(v[:,0],v[:,1]))); pit=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); yaw,pit=(gf(x,sma*HZ,mode='nearest') for x in (yaw,pit)); a=track(amp,b,.015); r=track(roll,b,.08)
    yaw+=a*.42*shake(b,11); pit+=a*.42*shake(b,12); r+=a*.30*shake(b,13); L=track(lens,b,.05); d=dict(b=b,cam=c,R=look(yaw,pit,r),lens=L); d.update(extra(b) if extra else {}); np.savez(f'choreo_{name}.npz',**d); return d
az=lambda c,a,D,z:(c[0]+D*np.sin(np.radians(a)),c[1]+D*np.cos(np.radians(a)),z)
AZS=32.                                              # azimut du lever de soleil
# ------------------------------------------------ B : 2026 -> 2027 -> ouvert de 18h au lever du soleil
def B():
    cam={15.8:(0,44.608,32.451),16.0:(0,44.166,32.268),16.15:(0,43.95,32.15),16.4:(-1,52,27.6),16.75:(-5,75,18.0),17.05:(-9.5,87,8.5),17.4:(-11.6,91.5,4),17.8:(-11.2,93,2.9),18.5:(-8.5,94,2.7),19.1:(-4.5,95.5,4.0),19.45:(.5,103,12),19.75:(5.5,118,26.5),19.95:(7.6,131,33.6),20.08:(7.7,140,34.4),20.25:(7.9,150,35.2),20.6:(8.6,158,37.5),21.5:(9.4,163,40),23.0:(10,167,42),24:(10.3,168.5,43),24.4:(10.3,168.7,43)}
    c=lambda t:np.array(cam[t],float)
    tgt={15.8:(-.06,142.31,53.81),16.0:(-.04,141.87,53.51),16.15:(0,141.5,53.0),16.5:(0,141,45),17:(0,141,31),17.5:(0,141,26.5),18:(0,141,28),19:(0,141,31),19.5:(5,146,34.5),19.8:(8.5,172,37.5),20.1:(18,204,43),20.6:az(c(20.6),AZS,60,47.5),21.5:az(c(21.5),AZS,60,50),23.0:az(c(23.0),AZS,60,51),23.5:az((10.1,167.7),AZS,60,49.5),24:az(c(24),AZS,60,47.83),24.4:az(c(24.4),AZS,60,47.83)}
    return shot('B',cam,tgt,{16:0,16.12:0,16.6:-4,17.2:3.5,18:1.0,19:-1.5,19.7:3,20.1:-5,20.7:0,24:0},{16:20.495,17:20,18:20,19.5:20,20.05:18,20.7:20,23.15:20.5,23.55:24,23.85:36,24.0:41,24.3:41},{16:.05,16.1:.08,16.5:.35,17:.3,17.05:.9,17.5:.12,18.0:.14,18.05:1.2,18.7:.2,19.4:.2,20:.45,20.4:.12,20.55:.12,21.0:.12,21.04:.6,21.5:.08,22.0:.08,22.04:.45,22.5:.06,24:.03})
# ------------------------------------------------ D : on contourne les 8 produits officiels
from prod2 import *
def D():
    """un produit par temps : arrivée en filé, recul au moment du choc, plongée vers le produit en le contournant, second choc au demi-temps ; puis la rafale"""
    sm=lambda x:(lambda t:t*t*(3-2*t))(min(1.,max(0.,x)))
    PC=lambda d:P(np.array(sorted(d),float),np.array([d[k] for k in sorted(d)],float),extrapolate=True)
    Rb=PC({-.3:9.0,0:9.0,.13:10.55,.47:9.5,.56:9.75,.80:8.75,1.1:7.9}); Rt=PC({-.3:7.9,0:7.9,.12:9.0,.47:8.35,.56:8.6,.80:7.85,1.1:7.2}); R0=PC({-.3:6.2,0:6.2,.16:10.4,.47:9.5,.56:9.75,.80:8.75,1.1:7.9})
    Zb=PC({-.3:3.5,0:3.5,.2:4.1,.8:5.2,1.1:5.4}); Zt=PC({-.3:2.7,0:2.7,.2:3.0,.8:3.7,1.1:3.8}); Z0=PC({-.3:8.9,0:8.9,.16:5.2,.8:5.2,1.1:5.4}); Af=PC({-.3:-3,0:4,.45:27,.80:47,1.1:60})
    def plan(i,u):
        s=SG[i]; x,y=PD[i]; bu=i<NB; a=np.radians(float(Af(u))*s); r=float((R0 if i==0 else Rb if bu else Rt)(u)); z=float((Z0 if i==0 else Zb if bu else Zt)(u)); m=(.55+sommet(i)+NOMZ[i]+NOMH[i]*(1+1.30*(len(NAMES[i])-1))+.25)/2
        return np.array([x+r*np.sin(a),y-r*np.cos(a),z]),np.array([x,y,m-(1.3 if bu else .5)*(1-sm(u/.20))])
    Ar=PC({31.7:-40,32:-36,33:6,34:46,34.3:56}); Rr=PC({31.7:9.6,32:9.6,32.9:9.0,33.1:8.8,34:7.0,34.3:6.4}); Zr=PC({31.7:4.4,32:4.4,33:4.9,34:3.9,34.3:3.7}); Tr=PC({31.7:5.3,32:5.3,32.95:5.2,33.15:4.35,34:4.2,34.3:4.2})
    def raf(b): x,y=PD[-1]; a=np.radians(float(Ar(b))); r=float(Rr(b)); return np.array([x+r*np.sin(a),y-r*np.cos(a),float(Zr(b))]),np.array([x,y,float(Tr(b))])
    cam={};tgt={};roll={};amp={};lens={}; W_=.79                                                             # W_ : départ du filé vers le produit suivant
    for b in np.arange(23.8,34.31,.02):
        i=int(np.clip(np.floor(b),24,31))-24; u=b-T0[i]
        if b>=RC0: c,t=raf(b)
        elif u<W_: c,t=plan(i,u)
        else:
            k=sm((u-W_)/(1-W_)); A=plan(i,u); Z=plan(i+1,u-1) if i<7 else raf(b); c,t=(p_*(1-k)+q_*k for p_,q_ in zip(A,Z))
        cam[round(float(b),4)]=tuple(c); tgt[round(float(b),4)]=tuple(t)
    for i,t0 in enumerate(T0):
        s=SG[i]; roll[t0-.02]=-6.*s if i else -2.; roll[t0+.22]=1.2*s; roll[t0+.80]=4.2*s
        for q,v in ((-.03,.30),(.015,2.7),(.12,1.0),(.30,.18),(.485,.14),(.52,1.5),(.62,.5),(.74,.16)): amp[t0+q]=v
        for q,v in ((-.05,22.3),(.03,22.3),(.13,25.2),(.42,24.0),(.49,24.0),(.555,25.9),(.80,23.6)): lens[t0+q]=v
    for k in range(8): b=RC0+k*RCP; amp[b-.02]=.5; amp[b+.015]=1.7+.12*k; amp[b+.11]=.6; lens[b]=23.2+.25*k; lens[b+.07]=24.8+.35*k
    roll[31.98]=5.; roll[32.4]=-2.5; roll[33.2]=3.; roll[34.2]=-5.; amp[34.2]=.8; lens[34.2]=26.
    b0,b1=SC['D']; b=np.arange(b0-.2,b1+.3,1/(HZ*BEAT)); c=track(cam,b,.020); T=track(tgt,b,.020); v=T-c; yaw=np.degrees(np.unwrap(np.arctan2(v[:,0],v[:,1]))); pit=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1]))); yaw,pit=(gf(x,.014*HZ,mode='nearest') for x in (yaw,pit))
    a=track(dict(sorted(amp.items())),b,.007); r=track(dict(sorted(roll.items())),b,.035)+a*.34*shake(b,13,12.); yaw+=a*.42*shake(b,11,12.); pit+=a*.50*shake(b,12,12.); L=track(dict(sorted(lens.items())),b,.014); d=dict(b=b,cam=c,R=look(yaw,pit,r),lens=L); np.savez('choreo_D.npz',**d); return d
# ------------------------------------------------ E : livraison dès 18h, précommande (la cale)
def E():
    cam={34:(16.6,-15.6,2.0),34.4:(16.2,-14.9,2.1),35.9:(14.9,-14.3,2.5),36.15:(14.5,-14.3,2.55),37.6:(13.2,-14.2,2.9),38:(12.4,-12.6,3.6),38.3:(11.5,-9,4.6)}
    tgt={34:(14.2,-4.0,3.5),36:(14.1,-4.0,3.35),38.3:(14.0,-4.0,3.6)}
    return shot('E',cam,tgt,{34:2.5,35:0,36:-1.2,38:1.5},{34:22,35:23,37.5:23.5,38.2:21},{34:.9,34.4:.12,34.5:.5,34.8:.1,35:.55,35.3:.1,35.5:.5,35.8:.1,36:.8,36.4:.1,37:.5,37.3:.08,38:.1})
# ------------------------------------------------ F : écran géant, 2 véhicules, puis le 3e caché
def F():
    """trajectoire d'origine (horloge 38-50) ; la dérive ralentit pendant la phrase (42,6 à 45), puis la caméra suit l'horloge de fxF.I : elle rattrape son temps dans le noir"""
    from fxF import DEC,I
    SC['F']=(38,50); d=F0(); SC['F']=(38,49); b0,q=d['b'],np.arange(37.8,49.3,1/(HZ*BEAT)); L=2.4; p1=45-DEC; u=np.clip((q-42.6)/L,0,1); h=(2*u**3-3*u**2+1)*42.6+(u**3-2*u**2+u)*L+(3*u**2-2*u**3)*p1+(u**3-u**2)*L
    w=np.where(q<=42.6,q,np.where(q>=45,np.array([I(float(x)) for x in q]),h)); assert (np.diff(w)>0).all(); i=np.clip((w-b0[0])*BEAT*HZ,0,len(b0)-1.001); j=i.astype(int); f=i-j; o=dict(b=q)
    for k,v in d.items():
        if k!='b': g=f.reshape(-1,*[1]*(v.ndim-1)); o[k]=v[j]*(1-g)+v[j+1]*g
    np.savez('choreo_F.npz',**o); return o
def F0():
    cam={38:(0,184.7,17.9),38.9:(.2,184.9,17.9),39.5:(.4,184.2,16.9),39.8:(.6,180.6,11.4),40.1:(.7,177.0,7.5),41:(.1,175.9,6.7),42:(-.35,176.0,6.5),42.5:(-.4,176.0,6.5),44:(-.1,176.5,6.5),44.35:(.3,176.9,6.5),45.0:(5.5,183.8,6.6),45.65:(8.5,194.3,6.8),46.3:(8.5,203.7,6.8),47.2:(5.0,211.2,6.5),47.9:(3.0,213.2,6.3),48.05:(2.8,213.2,6.25),49.2:(1.9,212.9,6.2),50:(1.0,213.7,6.3),50.3:(.4,214.6,6.35)}
    tgt={38:(0,200,17.9),38.9:(0,200,17.9),39.5:(0,200,16.9),40.1:(0,200,11.8),41:(0,200,11.2),42:(0,199,10.9),44:(0,199,10.6),44.4:(.3,200,10.2),45.0:(1.4,203,8.6),45.65:(.5,212,7.6),46.35:(-1.6,218,7.3),47.2:(-2.0,221.5,7.6),48:(-2.0,222,8.2),50.3:(-2.0,222,8.2)}
    return shot('F',cam,tgt,{38:0,39.6:0,40:-2.5,41:1.2,42:0,44.3:0,45.2:4,46.6:-3,48:0,50:0},{38:24,39.4:23,40:21,42:22,44:24,46:24,48:24,48.15:22.5,50:24},{38:.35,38.3:.05,38.9:.35,39.2:.06,39.8:.2,40:.8,40.3:.2,40.5:1.1,40.8:.12,41:.9,41.3:.12,42:.1,42.03:.6,42.4:.04,46:.05,47.9:.3,48.0:.3,48.05:1.5,48.9:.25,50:.1})
# ------------------------------------------------ H : le site, téléphone géant au-dessus de la Loire
def H():
    import fxH; P_=np.array([0,122.]); cam={}
    for t,a,r,z in fxH.CAM: cam[t]=(P_[0]+r*np.sin(np.radians(a)),P_[1]-r*np.cos(np.radians(a)),z)
    return shot('H',cam,{49:(0,122,6.6),49.6:(0,122,7.7),50.18:(0,122,7.75),50.68:(0,122,7.12),52.42:(0,122,7.12),52.85:(0,122,7.7),54.3:(0,122,7.8)},{49:-5,49.5:1.4,50.15:0,50.68:-1.2,51.6:.4,52.4:1.2,52.9:-.6,54:-1.6},{49:21,49.5:22,54.3:23},{49:.7,49.3:.1,49.4:1.0,49.75:.1,50:.3,50.2:.07,50.5:.30,50.75:.05,51:.30,51.28:.05,52:.30,52.28:.05,52.5:.30,52.75:.07,53:.9,53.4:.1,54:.05})
# ------------------------------------------------ I : lever du soleil-logo, sur la cale du début
def I():
    cam={54:(10.95,-10.35,1.70),54.5:(11.0,-10.15,1.75),56:(11.1,-9.75,1.90),57:(11.15,-9.55,1.95),60:(11.25,-9.1,2.05),60.3:(11.25,-9.05,2.05)}; c=np.array([10.9,-10.4]); g=lambda a,z:(c[0]+100*np.sin(np.radians(a)),c[1]+100*np.cos(np.radians(a)),z)
    return shot('I',cam,{54:g(-16.5,12),55.5:g(-16.5,17),57:g(-16.5,18.5),60.3:g(-16.5,18.5)},{54:-1.5,56:0,60:0},{54:20,56:21.5,60:22,60.3:22},{54:.15,55.9:.06,56.0:.06,56.05:.9,56.6:.12,58:.05,60:.03})
if __name__=='__main__':
    for f in (B,D,E,F,H,I):
        d=f(); v=np.linalg.norm(np.gradient(d['cam'],axis=0),axis=1)*HZ; print(f.__name__,len(d['b']),'vitesse max',v.max().round(0),'m/s moy',v.mean().round(1))
