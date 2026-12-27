"""image détourée -> volume 3D (TripoSR, licence MIT, sur processeur)"""
import sys,os,time; R='/work/burtos/tsr/'; sys.path[:0]=[R+'stub',R+'src']
import numpy as np,torch,cv2; torch.set_num_threads(int(os.environ.get('TH','2')))
from skimage.measure import marching_cubes
from tsr.system import TSR
from PIL import Image
def model():
    from omegaconf import OmegaConf; cfg=OmegaConf.load(R+'config.yaml'); OmegaConf.resolve(cfg); m=TSR(cfg); ck=torch.load(R+'model.ckpt',map_location='cpu',weights_only=True); mk=set(m.state_dict())
    import re
    def rn(k):
        k=re.sub(r'model\.encoder\.layer\.(\d+)\.',r'model.layers.\1.',k)
        for a,b in (('attention.attention.query','attention.q_proj'),('attention.attention.key','attention.k_proj'),('attention.attention.value','attention.v_proj'),('attention.output.dense','attention.o_proj'),('intermediate.dense','mlp.fc1'),('.output.dense','.mlp.fc2')): k=k.replace(a,b)
        return k
    ck={rn(k):v for k,v in ck.items()}
    if set(ck)!=mk: print('clefs manquantes',len(mk-set(ck)),list(mk-set(ck))[:6],'en trop',list(set(ck)-mk)[:6])
    m.load_state_dict(ck); m.eval(); m.renderer.set_chunk_size(65536*2); return m
def prep(rgba,ratio=.85,S=512):
    a=rgba[...,3]>127; ys,xs=np.nonzero(a); x0,x1,y0,y1=xs.min(),xs.max()+1,ys.min(),ys.max()+1; w,h=x1-x0,y1-y0; k=max(w,h)/ratio; cx,cy=(x0+x1)/2,(y0+y1)/2
    M=np.array([[S/k,0,S/2-cx*S/k],[0,S/k,S/2-cy*S/k]],float); q=rgba.astype(np.float32)/255; q[...,:3]*=q[...,3:]; o=cv2.warpAffine(q,M,(S,S),flags=cv2.INTER_AREA if S/k<1 else cv2.INTER_CUBIC); im=np.clip(o[...,:3]+.5*(1-o[...,3:]),0,1); return im,o[...,3],M
def fine(m,code,res=288,co=72,thr=25.):
    r=m.renderer.cfg.radius
    def q(p):
        with torch.no_grad(): return m.renderer.query_triplane(m.decoder,torch.from_numpy(p.astype(np.float32)),code)
    ax=np.linspace(-r,r,co); g=np.stack(np.meshgrid(ax,ax,ax,indexing='ij'),-1).reshape(-1,3); d=q(g)['density_act'].numpy().reshape(co,co,co); occ=(d>thr*.25).astype(np.uint8)
    from scipy.ndimage import binary_dilation as bd, zoom
    occ=bd(occ,iterations=2); inn=~bd(~(d>thr*4),iterations=2); need=occ&~inn; axf=np.linspace(-r,r,res); idx=np.clip(np.round((axf+r)/(2*r)*(co-1)).astype(int),0,co-1); N=need[np.ix_(idx,idx,idx)]; D=np.where(inn[np.ix_(idx,idx,idx)],thr*8,0.).astype(np.float32); ii=np.argwhere(N); print('points',len(ii)); P=axf[ii]; D[tuple(ii.T)]=q(P)['density_act'].numpy()[:,0]
    v,f,_,_=marching_cubes(D,thr); v=v/(res-1)*2*r-r; c=q(v)['color'].numpy(); return v,f[:,::-1],c
if __name__=='__main__':
    names=sys.argv[1:]; t=time.time(); m=model(); print('modèle',round(time.time()-t,1)); W='/work/burtos/'
    for n in names:
        if os.path.exists(f'{R}{n.replace(":","_L_")}.npz'): continue
        t=time.time(); base=n.split(':')[0]; p=f'{W}hd/{base}_x4.png'; q_=f'{W}hd/{n.replace(":","_L_")}_x4.png'; p=q_ if os.path.exists(q_) else p; im=cv2.imread(p)[...,:3][...,::-1]; a=cv2.imread(f'{W}hd/{n.replace(":","_L_")}_m.png' if ':' not in n else f'{W}hd/{n.replace(":","_L_")}.png',0); n=n.replace(':','_L_')
        if a.shape!=im.shape[:2]: a=cv2.resize(a,(im.shape[1],im.shape[0]))
        rgb,al,M=prep(np.dstack([im,a]))
        with torch.no_grad(): code=m([rgb.astype(np.float32)],'cpu')
        print(n,'codes',round(time.time()-t,1)); v,f,c=fine(m,code[0]); np.savez(f'{R}{n}.npz',v=v.astype(np.float32),f=f.astype(np.int32),c=c.astype(np.float32),M=M,shape=im.shape[:2]); print(n,len(v),len(f),v.min(0).round(2),v.max(0).round(2),round(time.time()-t,1),'s',flush=True)
