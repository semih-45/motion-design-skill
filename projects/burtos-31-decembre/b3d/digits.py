"""géométrie du bloc 20 / 26-27 (partagée Blender / compositing) : tracés lumineux et têtes d'étincelles"""
import numpy as np,json
GL=json.load(open('/work/burtos/b3d/glyphs.json')); S=40.; Y0=140.; DEP=.26; Z1,Z2=24.6,1.5; GAP=.035; T_DRAW=(16.0,17.0)
def wid(c): return GL[c]['x1']-GL[c]['x0']
def cxs(a,b): w=wid(a)+wid(b)+GAP; return (-w/2+wid(a)/2)*S,(w/2-wid(b)/2)*S
XA,XB=cxs('2','0'); XC,XD=cxs('2','6')
POS=[('2',XA,Z1),('0',XB,Z1),('2',XC,Z2),('6',XD,Z2)]
def loops(ch,cx,cz):
    x0=(GL[ch]['x0']+GL[ch]['x1'])/2; return [np.stack([cx+S*(np.array(l)[:,0]-x0),np.full(len(l),Y0-(DEP/2+.03)*S),cz+S*np.array(l)[:,1]],1) for l in GL[ch]['loops']]
def head(L,t,B):
    """position / direction / vitesse du point qui dessine la boucle L (fermée) à l'instant t (s)"""
    P=np.concatenate([L,L[:1]]); d=np.linalg.norm(np.diff(P,axis=0),axis=1); s=np.r_[0,np.cumsum(d)]; T0,T1=T_DRAW[0]*B,T_DRAW[1]*B
    def q(tt): u=np.clip((tt-T0)/(T1-T0),0,1); u=u*u*(3-2*u); x=u*s[-1]; return np.array([np.interp(x,s,P[:,i]) for i in range(3)])
    p=q(t); v=(q(t+.004)-q(t-.004))/.008; n=np.linalg.norm(v); return p,(v/n if n>1e-6 else np.array([0,0,1.])),v*0.02
