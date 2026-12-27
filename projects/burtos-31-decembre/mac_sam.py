"""couches du MAC-10 officiel : masques SAM2, un recadrage par couche (bords plus fins)"""
import numpy as np, torch, cv2, sys, time
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f,*a,**k: f
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
torch.set_num_threads(4); torch.set_grad_enabled(False)
P_=SAM2ImagePredictor(build_sam2('configs/sam2.1/sam2.1_hiera_l.yaml','models/sam2.1_l.pt',device='cpu'))
im=cv2.imread('src/mac10.png')[:,:,::-1].copy(); H,W=im.shape[:2]
L={ # couche : (recadrage x0,y0,x1,y1), points +, points -
 'top':((200,320,650,560),[(425,430),(300,420),(560,430),(300,490),(560,510),(420,350),(470,640-100),(330,510)],[(420,505),(340,560),(500,555),(460,600),(210,350)]),
 'sauce':((225,480,610,655),[(290,560),(260,575),(400,560),(455,580),(420,520),(500,545),(580,565),(370,610),(395,630)],[(330,480),(560,510),(300,640),(480,620),(400,590),(550,540),(330,565)]),
 'goutte':((490,565,580,625),[(534,598)],[(534,580),(505,612),(570,605)]),
 'poulet':((210,585,655,715),[(300,640),(450,630),(560,615),(280,680),(460,665),(610,630),(350,690),(240,660)],[(390,630),(534,598),(560,690),(240,700),(500,600-8),(400,720-8)]),
 'patty1':((200,645,660,870),[(300,770),(420,790),(590,750),(400,720),(260,740),(520,700),(490,790),(486,845),(560,770),(330,755),(240,720)],[(420,675),(400,840),(560,820),(300,690),(260,840),(486,868)]),
 'patty2':((210,770,665,925),[(260,850),(400,830),(560,815),(420,890),(540,880),(320,880),(635,815),(620,840),(320,905),(300,850),(450,870)],[(490,850),(486,820),(420,795),(330,790),(590,775),(430,918),(560,905)]),
 'bot':((215,850,665,1055),[(430,1000),(300,990),(600,960),(430,930),(290,930),(620,890),(560,920),(480,1020)],[(320,905),(430,890),(560,875),(480,900),(230,900)])}
vis=(im*.35).astype(np.uint8); C=[(60,60,255),(255,120,60),(60,220,255),(60,255,60),(255,60,255),(255,255,60),(160,160,255)]; rows=[]
for k,(n,((x0,y0,x1,y1),pos,neg)) in enumerate(L.items()):
    t=time.time(); c=cv2.resize(im[y0:y1,x0:x1],None,fx=3,fy=3,interpolation=cv2.INTER_CUBIC); P_.set_image(c); pt=np.array([((x-x0)*3,(y-y0)*3) for x,y in pos+neg],np.float32); lb=np.array([1]*len(pos)+[0]*len(neg))
    ms,sc,lg=P_.predict(pt,lb,multimask_output=True); i=int(np.argmax(sc)); lo=lg[i:i+1]
    for _ in range(2): ms2,sc2,lo=P_.predict(pt,lb,mask_input=lo,multimask_output=False,return_logits=True)
    g=ms2[0].astype(np.float32); np.save(f'tmp/mac_{n}.npy',g); m=g>0; print(n,'score',round(float(sc2[0]),3),'surface',int(m.sum()/9),'px',round(time.time()-t,1),'s',flush=True)
    o=c.copy().astype(float); o[~m]=o[~m]*.25+np.array((20,20,60))*.75; r=o.clip(0,255).astype(np.uint8)
    for (px,py),l in zip(pt.astype(int),lb): cv2.circle(r,(int(px),int(py)),6,(0,255,0) if l else (255,0,0),-1)
    rows.append(r[:,:,::-1])
w=max(r.shape[1] for r in rows); rows=[cv2.copyMakeBorder(r,0,6,0,w-r.shape[1],cv2.BORDER_CONSTANT) for r in rows]; cv2.imwrite('tmp/mac_s1.png',np.vstack(rows[:4])); cv2.imwrite('tmp/mac_s2.png',np.vstack(rows[4:]))
