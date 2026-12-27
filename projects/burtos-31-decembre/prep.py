# produit -> crop -> x4 -> matte fin -> RGBA decontamine
import numpy as np, cv2, sys, time, gc
from upscale import up
PROD={ # nom:(fichier, boite x0,y0,x1,y1, melange remacri)
 'spicy':('clean/spicy.png',(225,315,640,960),.35),'bigstates':('clean/bigstates.png',(190,310,670,1030),.35),'montagnard':('clean/montagnard.png',(185,305,670,1000),.35),
 'merguez':('clean/merguez.png',(100,430,768,825),.35),'viande_tenders':('clean/viande_tenders.png',(95,420,770,830),.35),'cordon':('clean/cordon.png',(80,405,798,868),.35),'curry':('clean/curry.png',(62,420,842,850),.35),
 'mac10':('src/flyer.jpg',(108,585,318,718),0),'burtos':('src/flyer.jpg',(358,585,535,718),0),'le180':('src/flyer.jpg',(815,590,975,712),0)}
for n in sys.argv[1:]:
    f,(x0,y0,x1,y1),b=PROD[n]; t=time.time(); im=cv2.imread(f)[y0:y1,x0:x1]
    r=up(im,'RealESRGAN_x4plus'); 
    if b: r=r*(1-b)+up(im,'remacri')*b
    cv2.imwrite(f'hd/{n}_x4.png',r.clip(0,255).astype(np.uint8)); print(n,r.shape,round(time.time()-t,1),'s',flush=True)
