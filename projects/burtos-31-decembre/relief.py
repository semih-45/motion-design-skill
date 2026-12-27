"""relief de chaque couche officielle : volume TripoSR -> profondeur de la face avant, sur une grille calée sur la photo -> tex/<n>_<l>_z.npz"""
import sys,os,json,time; W='/work/burtos/'; sys.path[:0]=[W+'tsr',W]
import numpy as np,cv2,torch,rec3d
from scipy.optimize import minimize
torch.set_num_threads(int(os.environ.get('TH','4'))); F=.5*512/np.tan(np.radians(20)); m=rec3d.model(); t0=time.time()
for n in sys.argv[1:] or ['spicy','bigstates','montagnard','mac10','curry','viande_tenders','merguez','cordon']:
    J=json.load(open(f'{W}tex/{n}.json'))
    for l in J['order']:
        o=f'{W}tex/{n}_{l}_z.npz'; im=cv2.imread(f'{W}tex/{n}_{l}.png',-1); 
        if os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(f'{W}tex/{n}_{l}.png'): continue
        rgb,al,M=rec3d.prep(im[...,[2,1,0,3]].copy())
        with torch.no_grad(): code=m([rgb.astype(np.float32)],'cpu')
        v,f,c=rec3d.fine(m,code[0],res=176,co=60); A=al>.5; ys,xs=np.nonzero(A); T=np.r_[np.percentile(xs,[.05,99.95]),np.percentile(ys,[.05,99.95])]; D=1.75
        pj=lambda q,v:(np.stack([256+q[1]+F*q[0]*v[:,1]/(D-v[:,0]),256+q[2]-F*q[0]*v[:,2]/(D-v[:,0])],1),D-v[:,0]); sub=v[np.random.default_rng(0).permutation(len(v))[:6000]]
        r=minimize(lambda q:((np.r_[np.percentile((p:=pj(q,sub)[0])[:,0],[.2,99.8]),np.percentile(p[:,1],[.2,99.8])]-T)**2).sum(),[1.,0,0],method='Nelder-Mead',options=dict(xatol=1e-3,fatol=1e-2,maxiter=300)).x
        p,d=pj(r,v); iM=cv2.invertAffineTransform(M); s=M[0,0]; a=F*r[0]/(D*s); G=96; gx=np.clip((p[:,0]/512*G).astype(int),0,G-1); gy=np.clip((p[:,1]/512*G).astype(int),0,G-1); B=np.full((G,G),1e9); np.minimum.at(B,(gy,gx),d); ok=B<1e8; val=np.where(ok,D-B,0)*a                 # px de la photo, positif vers la caméra
        A2=cv2.resize(A.astype(np.float32),(G,G),interpolation=cv2.INTER_AREA)>.35; w=(ok&A2).astype(np.float32); N=lambda sg:(cv2.GaussianBlur(val*w,(0,0),sg),cv2.GaussianBlur(w,(0,0),sg)); z=None
        for sg in (12.,5.,2.2,1.1): q,k=N(sg); e=q/np.maximum(k,1e-6); z=e if z is None else np.where(k>.12,z*(1-np.clip(k*1.6,0,1))+e*np.clip(k*1.6,0,1),z)
        lx=np.ptp(np.percentile(v[:,1],[.5,99.5])); ly=np.ptp(np.percentile(v[:,0],[.5,99.5])); k_=float(np.clip(.86*lx/ly,1,2.3)) if l!='tout' else 1.; z=(z-np.median(z[A2]))*k_
        # carte : z(u,v) sur l'image entière, échantillonnée en bilinéaire
        np.savez(o,z=z.astype(np.float32),M=M,G=G,k=k_); print(n,l,'relief',round(float(np.ptp(np.percentile(z[A2],[2,98]))/(np.ptp(xs)/s)),2),'de la largeur ; étirement',round(k_,2),round(time.time()-t0,1),'s',flush=True)
