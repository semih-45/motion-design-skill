"""agrandissement intelligent x4 (réseau compact) de l'image 3D, en tons mappés, avant les étincelles"""
import torch,numpy as np,cv2,os; from spandrel import ModelLoader
torch.set_grad_enabled(False); _m={}
BF16=any(k in open('/proc/cpuinfo').read() for k in ('amx_bf16','avx512_bf16')) if os.path.exists('/proc/cpuinfo') else False      # sans ces instructions, le calcul en bf16 est 4 fois plus lent que le calcul normal
W0='/work/burtos/'
def net(p='realesr-general-x4v3'):
    if p not in _m: _m[p]=ModelLoader().load_from_file(f'{W0}models/{p}.pth').model.eval().to(memory_format=torch.channels_last)
    return _m[p]
def x4(img,p='realesr-general-x4v3',T=240,P=24):
    """img HxWx3 entre 0 et 1 (gamma) -> 4H x 4W x 3 ; par tuiles (tient dans le cache : presque deux fois plus rapide)"""
    m=net(p); H,W=img.shape[:2]; x=torch.from_numpy(np.ascontiguousarray(img)).float().permute(2,0,1)[None]; o=np.empty((H*4,W*4,3),np.float32)
    for a in range(0,H,T):
        for b in range(0,W,T):
            y0,y1,x0,x1=max(0,a-P),min(H,a+T+P),max(0,b-P),min(W,b+T+P)
            with torch.autocast('cpu',dtype=torch.bfloat16,enabled=BF16): r=m(x[:,:,y0:y1,x0:x1].contiguous(memory_format=torch.channels_last))
            h,w=min(T,H-a),min(T,W-b); o[a*4:(a+h)*4,b*4:(b+w)*4]=r[0,:,(a-y0)*4:(a-y0+h)*4,(b-x0)*4:(b-x0+w)*4].float().permute(1,2,0).numpy()
    return o
def agrandir(x,W,H,mix=1.,p='realesr-general-x4v3'):
    """x linéaire HDR -> linéaire HDR (H,W)"""
    x=np.maximum(x,0); q=(x/(1+x))**(1/2.2); b=np.clip(cv2.resize(q,(W,H),interpolation=cv2.INTER_CUBIC),0,1)
    s=x4(q.astype(np.float32),p); s=cv2.resize(s,(W,H),interpolation=cv2.INTER_AREA) if s.shape[0]!=H else s
    # lumières vives : l'agrandissement classique garde leur vraie couleur
    m=cv2.resize(cv2.dilate(q.max(2),np.ones((3,3),np.uint8)),(W,H),interpolation=cv2.INTER_LINEAR); k=np.clip((m-.86)/.08,0,1); k=(mix*(1-k*k*(3-2*k)))[...,None]
    # jamais plus clair ni plus coloré que les points voisins de l'image 3D : aucune teinte inventée
    n=np.ones((3,3),np.uint8); lo,hi=[cv2.resize(g(q,n),(W,H),interpolation=cv2.INTER_LINEAR) for g in (cv2.erode,cv2.dilate)]; s=np.clip(s,lo,hi)
    y=np.clip(b+(s-b)*k,0,.9964)**2.2; return (y/(1-y)).astype(np.float32)
