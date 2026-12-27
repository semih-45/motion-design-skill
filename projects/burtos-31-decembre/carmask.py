import sys,cv2,numpy as np,torch,time; torch.set_num_threads(2)
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f,*a,**k: f
from sam2.build_sam import build_sam2; from sam2.sam2_image_predictor import SAM2ImagePredictor as P
from carseg import src,feat,H_to,W
pr=P(build_sam2('configs/sam2.1/sam2.1_hiera_s.yaml',W+'models/sam2.1_s.pt',device='cpu'))
REF={0:(40,np.float32([(60,420),(375,330),(375,735),(60,700)]),[(215,520),(500,520),(300,600),(620,560)],[(600,90),(360,1150),(60,150)]),1:(160,np.float32([(315,250),(715,215),(715,660),(310,600)]),[(500,380),(600,450),(450,520),(400,300)],[(300,90),(200,1100),(110,450)])}
def best(p,n):
    pts=np.array(p+n,float); lab=np.array([1]*len(p)+[0]*len(n)); m,s,l=pr.predict(pts,lab,multimask_output=True); i=s.argmax(); m2,s2,_=pr.predict(pts,lab,mask_input=l[i][None],multimask_output=False); return m2[0],float(s2[0])
def big(m): k,lb,st,_=cv2.connectedComponentsWithStats((m>0).astype(np.uint8)); return (lb==1+st[1:,4].argmax()) if k>1 else m>0
with torch.no_grad():
    for k in range(int(sys.argv[1]),34,int(sys.argv[2])):
        t=time.time(); f=src(k); j=0 if k<17 else 1; r,poly,pos,neg=REF[j]; im=cv2.imread(f'{W}car/frames/{f:05d}.jpg'); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); rg=cv2.cvtColor(cv2.imread(f'{W}car/frames/{r:05d}.jpg'),cv2.COLOR_BGR2GRAY); H,n=H_to((None,None,rg),feat(g),poly); q=cv2.perspectiveTransform(np.float32(pos)[None],H)[0]; q=[tuple(map(float,p)) for p in q if 8<p[0]<712 and 8<p[1]<1272]
        pr.set_image(im[...,::-1].copy()); m,s=best(q,neg); o=np.zeros((1280,720,3),np.uint8); o[...,2]=big(m)*255; s2=0
        if j: m2,s2=best([(150,440),(110,500)]+([(260,480)] if k>=25 else []),[(560,450),(100,100),(150,820)]); o[...,1]=big(m2)*255
        cv2.imwrite(f'{W}car/use/m{k:02d}.png',o); print(k,f,round(s,3),round(s2,3),(o[...,2]>0).mean().round(3),(o[...,1]>0).mean().round(3),round(time.time()-t,1),'s',flush=True)
