"""partage de chaque pixel des burgers officiels entre leurs couches (x4) : logits SAM2 + détourage BiRefNet"""
import numpy as np,cv2
W='/work/burtos/'
LAY=dict(spicy=['bot','patty2','patty1','bacon','jala','sauce','top'],bigstates=['bot','rings','bacon','patty2','patty1','top'],montagnard=['bot','patty2','patty1','hash','sauce','top'])
CR={'spicy':(225,315,640,960),'bigstates':(190,310,670,1030),'montagnard':(185,305,670,1000)}; BX={'spicy':(215,305,645,965),'bigstates':(180,300,680,1045),'montagnard':(180,300,680,1010)}
def partage(n):
    im=cv2.imread(f'{W}hd/{n}_x4.png'); H,Wd=im.shape[:2]; m=cv2.imread(f'{W}hd/{n}_m.png',0).astype(np.float32)/255; z=np.load(f'{W}tmp/sam_{n}.npz'); x0,y0,x1,y1=CR[n]; X0,Y0,_,_=BX[n]; G=[]
    M=np.float32([[4/3,0,(X0-x0)*4+.5*(4/3-1)],[0,4/3,(Y0-y0)*4+.5*(4/3-1)]])
    for l in LAY[n]: G.append(cv2.warpAffine(z[l],M,(Wd,H),flags=cv2.INTER_LINEAR,borderValue=-30.))
    G=np.stack(G); any_=(G.max(0)>0); hs=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); jaune=(hs[...,1]>238)&(hs[...,0]>=21)&(hs[...,0]<=27)&(hs[...,2]>225)      # fond jaune de l'affiche (H OpenCV 0-180)
    full=(m>.5)|any_; return im,m,G,any_,full,jaune
if __name__=='__main__':
    C=np.array([(60,60,255),(60,255,60),(255,120,60),(60,220,255),(255,60,255),(255,255,60),(160,160,255)]); R=[]
    for n in LAY:
        im,m,G,a,full,j=partage(n); lab=G.argmax(0); v=im*.45; v=np.where(full[...,None],im*.5+C[lab]*.5,v); seul=(m>.5)&~a; plus=a&(m<=.5); v[seul]=(255,255,255); v[plus]=(0,0,0); v[(j&full)]=(0,0,255); print(n,'silhouette sans couche',round(seul.mean()*100,2),'% ; couche hors silhouette',round(plus.mean()*100,2),'% ; jaune du fond dedans',round((j&full).mean()*100,2),'%',{l:int((lab[full]==k).sum()/16) for k,l in enumerate(LAY[n])}); h=1000; R.append(cv2.resize(v.astype(np.uint8),(int(v.shape[1]*h/v.shape[0]),h),interpolation=cv2.INTER_AREA))
    cv2.imwrite(W+'tmp/partage.png',np.hstack(R))
