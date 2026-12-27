"""scène D : même trajet de caméra, mais les passages d'un produit à l'autre sont plus courts -> chaque produit reste net plus longtemps.
Le milieu de chaque plan est inchangé. Appelé par choreo2.D()."""
import numpy as np; from scipy.interpolate import CubicHermiteSpline as CHS; from prod2 import T0,NB
def courbe():
    x,y,m=[23.0],[23.0],[1.]
    def k(a,b,c): x.append(a); y.append(b); m.append(c)
    n=len(T0)
    for i,t in enumerate(T0):
        bu=i<NB
        if i: k(t+.07,t+(.17 if bu else .15),.5 if bu else .4)
        k(t+(.30 if bu else .22),t+(.30 if bu else .22),1.)
        if i<n-1: a=1.04 if bu else .50; k(t+a,t+a,1.); k(t+(1.33 if bu else .83),t+(1.145 if bu else .64),.25)
    k(35.,35.,1.); return CHS(x,y,m)
def refaire(src,dst):
    O=dict(np.load(src)); b=O['b']; w=courbe(); t=np.clip(w(b),b[0],b[-1]); assert (np.diff(t)>=0).all(); N=dict(b=b); same=np.abs(t-b)<1e-9
    for q,v in O.items():
        if q=='b': continue
        f=v.reshape(len(b),-1); z=np.stack([np.interp(t,b,f[:,j]) for j in range(f.shape[1])],1).reshape(v.shape); 
        if q=='R': u,_,vv=np.linalg.svd(z); z=u@vv
        z[same]=v[same]; N[q]=z
    np.savez(dst,**N); return w
