"""brouillon rapide de la scène D sans rendu 3D (décor schématique) : animatique.py sortie.png LARGEUR COLONNES a:b[:pas] ; vérifie aussi que les noms restent dans l'image"""
import sys,numpy as np,cv2; sys.path.insert(0,'/work/burtos/b3d'); from concurrent.futures import ProcessPoolExecutor as PE
def one(a):
    global S; f,W=a; import comp,choreo,scene_produits as SP; from prod2 import PD,WD,ZP; from comp import Cam; cv2.setNumThreads(1)
    if 'S' not in globals(): S=SP.Scene()
    H=W*16//9; C=dict(np.load('choreo_D.npz')); b=f/30/SP.BEAT; cam=Cam(choreo.at(C,b),W,H); r=cam.rays(W,H); r=r/np.linalg.norm(r,axis=2,keepdims=True); y=np.zeros((H,W,3),np.float32); up=r[...,2]; y[:]=np.array([28,24,52],np.float32); g=up<-.002
    t=np.where(g,-cam.c[2]/np.minimum(up,-.002),0); P=cam.c[:2]+r[...,:2]*t[...,None]; k=((np.floor(P[...,0]/3)+np.floor(P[...,1]/3))%2); y[g]=np.where(k[g][:,None]>0,np.array([52,42,34],np.float32),np.array([34,28,26],np.float32))
    az=np.degrees(np.arctan2(r[...,0],r[...,1])); m=(up>=-.002)&(up<.10+.05*((np.floor(az/6)%3)==0)+.12*(np.abs(az)<5)); y[m]=np.where(((np.floor(az[m]/3))%2)[:,None]>0,np.array([120,82,40],np.float32),np.array([150,105,52],np.float32)); y=y.astype(np.uint8)
    q=np.linspace(0,2*np.pi,48)
    for (x_,y_),w in zip(PD,WD):
        for z,rr,co in ((ZP,1.,(20,18,20)),(.95,1.,(255,205,90)),(.12,1.055,(255,205,90))):
            X,Y,D=cam.proj(np.stack([x_+w*.62*rr*np.cos(q),y_+w*.62*rr*np.sin(q),0*q+z],1))
            if D.min()>.4: p=np.stack([X,Y],1).round().astype(np.int32)[None]; (cv2.fillPoly(y,p,co) if z==ZP else cv2.polylines(y,p,True,co,max(1,W//130)))
    return SP.pose_sur(S,C,choreo,Cam,y,f,W,H)[...,::-1].copy()
if __name__=='__main__':
    o,W,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); a=[int(v) for v in sys.argv[4].split(':')]; F=list(range(*a))
    with PE(4) as ex: I=list(ex.map(one,[(f,W) for f in F]))
    for f,i in zip(F,I): cv2.putText(i,str(f),(5,i.shape[0]-7),0,W/480,(255,255,255),1+W//400)
    I+=[np.zeros_like(I[0])]*((-len(I))%n); cv2.imwrite(o,np.vstack([np.hstack(I[j:j+n]) for j in range(0,len(I),n)]))
