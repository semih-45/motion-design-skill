# separe les couches des burgers eclates avec SAM2 (points d'amorcage) -> masques pleine resolution
import numpy as np, torch, cv2, sys, time
if not hasattr(torch.jit,"script"): torch.jit.script=lambda f,*a,**k: f
from sam2.build_sam import build_sam2
from sam2.sam2_image_predictor import SAM2ImagePredictor
torch.set_num_threads(4); torch.set_grad_enabled(False)
m=build_sam2('configs/sam2.1/sam2.1_hiera_l.yaml','models/sam2.1_l.pt',device='cpu'); P=SAM2ImagePredictor(m)
# coordonnees dans l'image d'origine 864x1232 ; (x0,y0) = coin du crop, x4
B={'spicy':((225,315),{
  'top':([(430,420),(300,450),(560,450)],[(430,520),(430,600)]),
  'sauce':([(340,520),(430,535),(520,520),(560,525)],[(430,470),(330,600),(420,615)]),
  'jala':([(325,608),(418,612),(535,602),(390,575),(470,590)],[(430,540),(430,700),(330,680)]),
  'bacon':([(300,680),(400,670),(500,700),(560,690),(530,655)],[(420,612),(430,750),(330,765),(540,740)]),
  'patty1':([(330,770),(530,770),(430,745),(445,790),(290,745)],[(330,815),(530,825),(400,690),(430,900)]),
  'patty2':([(330,828),(540,830),(440,850),(290,800)],[(330,765),(530,765),(430,900),(430,740)]),
  'bot':([(430,900),(300,890),(560,890),(430,925)],[(440,845),(330,830),(530,830)])}),
 'bigstates':((190,310),{
  'top':([(430,420),(290,440),(570,440)],[(430,520),(430,560)]),
  'patty1':([(300,560),(560,560),(430,540),(445,580),(330,520)],[(300,630),(560,640),(430,460),(420,650)]),
  'patty2':([(320,640),(560,640),(400,650),(610,600)],[(300,560),(560,560),(300,690),(560,700)]),
  'bacon':([(300,690),(240,705),(560,690),(600,700),(540,720)],[(400,650),(310,770),(430,750),(560,790)]),
  'rings':([(290,790),(440,740),(560,800),(600,770),(360,740)],[(300,690),(560,700),(430,860),(330,765),(500,770)]),
  'bot':([(430,870),(430,960),(280,930),(590,930),(330,880),(560,900)],[(300,800),(560,810),(440,740)])}),
 'montagnard':((185,305),{
  'top':([(430,410),(300,440),(570,440),(430,480)],[(430,540),(430,570)]),
  'sauce':([(300,560),(430,570),(560,555),(350,585)],[(430,480),(430,640),(300,650)]),
  'hash':([(300,650),(430,660),(570,640),(430,625)],[(430,560),(430,730),(330,590)]),
  'patty1':([(320,770),(560,740),(430,720),(470,780)],[(300,650),(330,840),(560,820)]),
  'patty2':([(300,835),(560,820),(350,850),(620,790)],[(320,770),(560,740),(430,920)]),
  'bot':([(430,930),(300,930),(590,900),(430,955)],[(350,850),(300,830),(560,820)])})}
for n in sys.argv[1:]:
    (x0,y0),L=B[n]; im=cv2.imread(f'hd/{n}_x4.png')[:,:,::-1].copy(); H,W=im.shape[:2]; t=time.time(); P.set_image(im); print(n,'encode',round(time.time()-t,1),'s',flush=True)
    vis=(im[:,:,::-1]*.45).astype(np.uint8); cols=[(60,60,255),(60,255,60),(255,120,60),(60,220,255),(255,60,255),(255,255,60),(160,160,255)]
    for k,(ln,(pos,neg)) in enumerate(L.items()):
        pt=np.array([((x-x0)*4,(y-y0)*4) for x,y in pos+neg],np.float32); lb=np.array([1]*len(pos)+[0]*len(neg))
        ms,sc,lg=P.predict(pt,lb,multimask_output=True); i=int(np.argmax(sc)); ms2,sc2,_=P.predict(pt,lb,mask_input=lg[i:i+1],multimask_output=False); M=ms2[0]>0
        cv2.imwrite(f'hd/{n}_L_{ln}.png',(M*255).astype(np.uint8)); vis[M]=(vis[M]*.6+np.array(cols[k%7])*.4+im[:,:,::-1][M]*.25).clip(0,255).astype(np.uint8); print(' ',ln,round(float(sc2[0]),3),round(M.mean()*100,1),'%')
    cv2.imwrite(f'hd/{n}_layers.png',cv2.resize(vis,(W//3,H//3),interpolation=cv2.INTER_AREA))
