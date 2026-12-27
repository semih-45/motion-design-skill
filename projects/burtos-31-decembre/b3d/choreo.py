"""Chorégraphie : positions caméra / fusée, partagée entre Blender et le compositing. Temps en battements (b)."""
import numpy as np
from scipy.interpolate import PchipInterpolator as P, CubicSpline as CS
from scipy.ndimage import gaussian_filter1d as gf
BEAT=.569925; HZ=240
def keys(d): b=np.array(sorted(d)); return b,np.array([d[k] for k in b],float)
def track(d,b,sm=.10,kind=P):
    k,v=keys(d); y=kind(k,v,axis=0)(np.clip(b,k[0],k[-1])); return gf(y,sm/BEAT*BEAT*HZ,axis=0,mode='nearest') if sm else y
def look(yaw,pitch,roll):
    """matrice monde de la caméra (colonnes = droite, haut, arrière)"""
    y,p,r=(np.radians(a) for a in (yaw,pitch,roll)); f=np.stack([np.sin(y)*np.cos(p),np.cos(y)*np.cos(p),np.sin(p)],-1); R=np.stack([np.cos(y),-np.sin(y),0*y],-1); U=np.cross(R,f)
    c,s=np.cos(r)[:,None],np.sin(r)[:,None]; R2=R*c+U*s; U2=U*c-R*s; return np.stack([R2,U2,-f],-1)
def shake(b,seed,f=9.):
    t=b*BEAT; r=np.random.default_rng(seed); return sum(np.sin(2*np.pi*f*k*t+r.uniform(0,6.28))*a for k,a in ((.37,.5),(1.,.35),(1.9,.2)))
def shotA():
    b=np.arange(-.2,16.6,1/(HZ*BEAT)); D0=np.array([-.13,.84,.52]); D0/=np.linalg.norm(D0); P0=np.array([9.45,-4.30,1.44]); T0=2.12
    rk={T0:P0,T0+.16:P0+D0*.55,T0+.34:P0+D0*2.4,2.75:(8.0,2.4,3.0),3.2:(6.4,14.5,2.75),3.8:(4.0,30.5,1.95),4.5:(1.9,47,1.65),5.2:(.5,63.5,2.0),5.8:(-.3,78,2.6),6.4:(-.7,92.5,4.6),6.95:(-.5,107,14.5),7.55:(.4,121,37),8.25:(1.2,137,71),9.0:(.5,151,103),9.6:(0,160.5,126),10:(0,166,140),16.6:(0,166,142)}
    k,v=keys(rk); r=P(k,v,axis=0)(np.clip(b,k[0],k[-1])); sm=gf(r,.035*HZ,axis=0,mode='nearest'); w=np.clip((b-T0-.3)/.6,0,1)[:,None]; r=r*(1-w)+sm*w
    sw=np.clip((b-6.5)/1.2,0,1)*np.clip((9.9-b)/2,0,1); r[:,0]+=sw*1.1*np.sin((b-6.5)*2.6); r[:,1]+=sw*.9*np.cos((b-6.5)*2.6)          # petite vrille en montant
    d=np.gradient(r,axis=0); n=np.linalg.norm(d,axis=1,keepdims=True); d=np.where(n>1e-4,d/np.maximum(n,1e-9),0); mv=(b>T0+.02)[:,None]&(n>2e-3); 
    dr=np.where(mv,d,0); last=D0.copy()
    for i in range(len(b)):
        if mv[i,0]: last=dr[i]
        dr[i]=last
    dr=gf(dr,.02*HZ,axis=0,mode='nearest'); dr/=np.linalg.norm(dr,axis=1,keepdims=True)
    cam={-.2:(11.42,-7.62,1.80),1.0:(11.25,-7.33,1.73),2.1:(11.07,-7.05,1.66),2.6:(10.62,-5.7,1.62),3.1:(9.35,-1.2,1.32),3.5:(7.0,12.0,.82),4.2:(4.3,31.5,.50),4.9:(2.3,49.0,.50),5.5:(1.0,64.5,.66),6.05:(.3,78.0,1.15),6.6:(0,90,3.0),7.15:(-.3,100,11.5),7.8:(-.6,107,28),8.6:(-.4,110.5,45),9.4:(0,109.5,56.5),10:(0,107,61),10.6:(0,102.5,60.5),12:(0,80,51.5),13.6:(0,56,39),15:(0,47,33.5),16.6:(0,43.5,32)}
    c=track(cam,b,.075); v=r-c; yaw=np.degrees(np.arctan2(v[:,0],v[:,1])); pit=np.degrees(np.arctan2(v[:,2],np.hypot(v[:,0],v[:,1])))
    y=track({-.2:0,2.2:0,3.0:1.0,10:1.0,11.0:0,16.6:0},b,.05); y0=track({-.2:-18.5,1:-18.9,2.1:-19.5,2.6:-17,3.2:-13,16.6:0},b,.05); yaw=gf(y0*(1-y)+np.clip(yaw,-14,14)*.8*y,.10*HZ,mode='nearest')
    off=track({-.2:0,2.4:0,3.2:1.5,5.5:1.0,6.3:-1,7.0:8,7.8:13,8.6:17.5,9.4:20.5,10:22,16.6:22},b,.08); pk=track({-.2:-7.0,1:-6.4,2.1:-4.5,2.6:1.5,3.2:2.5,10:28,12:20,13.6:14.5,15:12.6,16.6:12.2},b,.08); q=track({-.2:0,2.4:0,3.2:1,9.9:1,10.9:0,16.6:0},b,.05); pitch=gf(pk*(1-q)+(pit-off)*q,.10*HZ,mode='nearest')
    vx=np.gradient(c[:,0])*HZ; roll=gf(np.clip(np.gradient(vx)*HZ*-.055,-7,7),.16*HZ)+track({-.2:-1.5,2:-1,3:3.5,4.2:2,5.4:-2.4,6.6:0,7.6:2.8,9:-1.5,10:0,16.6:0},b,.12)
    amp=track({-.2:.05,2.0:.06,2.13:.55,2.6:.35,3.4:.22,5.6:.26,6.2:.45,7:.28,9.9:.16,10.0:.14,10.05:1.1,10.8:.3,12:.08,16.6:.05},b,.02)
    yaw+=amp*.42*shake(b,1); pitch+=amp*.42*shake(b,2); roll+=amp*.30*shake(b,3); lens=track({-.2:24,2.1:23.5,3.2:18,6:17,7.3:19,10:20,16.6:20.5},b,.12)
    return dict(b=b,rocket=r,rdir=dr,cam=c,R=look(yaw,pitch,roll),lens=lens)
def at(C,b):
    i=np.clip((b-C['b'][0])*BEAT*HZ,0,len(C['b'])-1.001); j=int(i); f=i-j; o={k:(v[j]*(1-f)+v[j+1]*f) for k,v in C.items()}; u,_,w=np.linalg.svd(o['R']); o['R']=u@w; return o
if __name__=='__main__':
    C=shotA(); np.savez('choreo_A.npz',**C)
    for b in (0,2,2.5,3,3.5,4.2,5,5.8,6.4,7,8,9,10,12,14,16):
        o=at(C,b); print(f"b{b:5.1f} cam {o['cam'].round(1)} fusee {o['rocket'].round(1)} dist {np.linalg.norm(o['rocket']-o['cam']):.1f} visée {(-o['R'][:,2]).round(2)}")
