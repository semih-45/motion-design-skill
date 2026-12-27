import torch, numpy as np, cv2, sys, time
from spandrel import ModelLoader
torch.set_num_threads(4); torch.set_grad_enabled(False)
_c={}
def model(p):
    if p not in _c: _c[p]=ModelLoader().load_from_file(f'models/{p}.pth').model.eval()
    return _c[p]
def up(img,p,tile=256,pad=16):
    """img BGR uint8 -> x4 BGR float"""
    m=model(p); H,W=img.shape[:2]; x=torch.from_numpy(img[:,:,::-1].copy()).float().permute(2,0,1)[None]/255; out=np.zeros((H*4,W*4,3),np.float32)
    for y in range(0,H,tile):
        for z in range(0,W,tile):
            y0,y1,x0,x1=max(0,y-pad),min(H,y+tile+pad),max(0,z-pad),min(W,z+tile+pad)
            r=m(x[:,:,y0:y1,x0:x1])[0].permute(1,2,0).numpy(); h,w=min(tile,H-y),min(tile,W-z)
            out[y*4:(y+h)*4,z*4:(z+w)*4]=r[(y-y0)*4:(y-y0+h)*4,(z-x0)*4:(z-x0+w)*4]
    return (out[:,:,::-1].clip(0,1)*255)
