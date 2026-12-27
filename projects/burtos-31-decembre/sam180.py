import cv2,numpy as np,torch; torch.set_num_threads(3)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f,*a,**k: f
from sam2.build_sam import build_sam2; from sam2.sam2_image_predictor import SAM2ImagePredictor as P
W='/work/burtos/'; pr=P(build_sam2('configs/sam2.1/sam2.1_hiera_l.yaml',W+'models/sam2.1_l.pt',device='cpu')); im=cv2.imread(W+'hd/le180_x4.png')[...,::-1].copy()
with torch.no_grad():
    pr.set_image(im); M=0
    for p,n in (([(320,120),(320,290),(320,370),(180,390),(450,400),(100,320)],[(30,60),(560,130),(320,470),(30,420)]),([(150,395),(440,405),(250,425),(110,380),(530,360)],[(320,300),(30,440),(320,475)])):
        m,s,l=pr.predict(np.array(p+n,float),np.array([1]*len(p)+[0]*len(n)),multimask_output=True); i=s.argmax(); m2,s2,_=pr.predict(np.array(p+n,float),np.array([1]*len(p)+[0]*len(n)),mask_input=l[i][None],multimask_output=False); print(s2.round(3),m2.mean().round(3)); M=np.maximum(M,m2[0])
M=(M*255).astype(np.uint8); M=cv2.morphologyEx(M,cv2.MORPH_CLOSE,np.ones((15,15))); M=cv2.morphologyEx(M,cv2.MORPH_OPEN,np.ones((9,9))); M=cv2.GaussianBlur(M,(0,0),1.5); cv2.imwrite(W+'hd/le180_m.png',M); a=im[...,::-1]; cv2.imwrite(W+'tmp/le180.png',np.where(M[...,None]>127,a,60).astype(np.uint8))
