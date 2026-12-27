"""textures officielles des 8 produits : pour chaque couche, la photo x4 telle quelle, la partie cachée complétée, un bord propre (aucun liseré jaune)
-> tex/<produit>_<couche>.png (RGBA) + tex/<produit>.json (cadre, ordre de dessin)"""
import numpy as np,cv2,json,os,sys,time,onnxruntime as ort
from partage import *
os.makedirs('tex',exist_ok=True); so=ort.SessionOptions(); so.intra_op_num_threads=4; S=ort.InferenceSession('models/lama.onnx',so,providers=['CPUExecutionProvider'])
el=lambda r:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*r+1,)*2); dil=lambda m,r:cv2.dilate(m.astype(np.uint8),el(r))>0; ero=lambda m,r:cv2.erode(m.astype(np.uint8),el(r))>0
def hull(m): y,x=np.nonzero(m); z=np.zeros(m.shape,np.uint8); cv2.fillConvexPoly(z,cv2.convexHull(np.stack([x,y],1).astype(np.int32)),1); return z>0
def gros(m,k=.012):
    n,l,st,_=cv2.connectedComponentsWithStats(m.astype(np.uint8)); s=st[1:,4]; return np.isin(l,1+np.flatnonzero(s>k*s.max())) if n>1 else m
def pad(img,keep,sig=2.2,w=3.):
    d,l=cv2.distanceTransformWithLabels((~keep).astype(np.uint8),cv2.DIST_L2,5,labelType=cv2.DIST_LABEL_PIXEL); idx=np.zeros(l.max()+1,np.int64); k=np.flatnonzero(keep); idx[l.ravel()[k]]=k; q=img.reshape(-1,3)[idx[l]]; b=cv2.GaussianBlur(q,(0,0),sig); a=np.clip(d/w,0,1)[...,None]; return np.where(d[...,None]<.5,img,(q*(1-a)+b*a)).clip(0,255).astype(np.uint8)
def lama(img,hole):
    H,W=img.shape[:2]; y,x=np.nonzero(hole); s=max(512,x.max()-x.min()+80,y.max()-y.min()+80); cx,cy=(x.min()+x.max())//2,(y.min()+y.max())//2; P=s//2+8; I=cv2.copyMakeBorder(img,P,P,P,P,cv2.BORDER_REPLICATE); M=cv2.copyMakeBorder(hole.astype(np.uint8),P,P,P,P,cv2.BORDER_CONSTANT); x0,y0=cx+P-s//2,cy+P-s//2; c=cv2.resize(I[y0:y0+s,x0:x0+s],(512,512),interpolation=cv2.INTER_AREA); m=(cv2.resize(M[y0:y0+s,x0:x0+s],(512,512),interpolation=cv2.INTER_NEAREST)>0).astype(np.float32)
    o=S.run(None,{'image':c.transpose(2,0,1)[None].astype(np.float32)/255,'mask':m[None,None]})[0][0].transpose(1,2,0); o=o*255 if o.max()<=1.5 else o; I=I.astype(np.float32); I[y0:y0+s,x0:x0+s]=cv2.resize(o,(s,s),interpolation=cv2.INTER_CUBIC); r=I[P:P+H,P:P+W]; return np.where(hole[...,None],r,img).clip(0,255).astype(np.uint8)
def finir(n,im,LM,order):
    """im x4, LM = {couche: masque visible x4}, order = ordre de dessin (fond -> devant)"""
    H,W=im.shape[:2]; h,w=H//4,W//4; sm=lambda m:cv2.resize(m.astype(np.float32),(w,h),interpolation=cv2.INTER_AREA); V={}
    for k,l in enumerate(order):
        L=LM[l]; f=np.zeros((H,W),bool)
        for q in order[k+1:]: f|=LM[q]
        l4=sm(L)>.5; f4=sm(f)>.5; hid=(hull(l4)&dil(f4,1)&~l4) if f.any() else np.zeros_like(l4); vis=cv2.resize(im,(w,h),interpolation=cv2.INTER_AREA); base=pad(vis,ero(l4&~dil(hid,1),2) if ero(l4&~dil(hid,1),2).sum()>50 else l4)
        if hid.sum()>40: base=lama(base,hid)
        up=cv2.resize(base,(W,H),interpolation=cv2.INTER_CUBIC); hidx=cv2.resize(hid.astype(np.uint8),(W,H),interpolation=cv2.INTER_NEAREST)>0; sous=dil(L,18)&f                        # la couche passe un peu sous celles de devant
        A=L|hidx|sous; A=cv2.GaussianBlur(A.astype(np.float32),(0,0),2.6)>.5; bord=ero(A,3)                                                                                          # contour lissé, rogné de 3 px (bord mêlé au jaune)
        g=ero(L,7); t=np.where(g[...,None],im,up); a=cv2.GaussianBlur(g.astype(np.float32),(0,0),2.)[...,None]; t=im*np.where(L[...,None],a,0)+up*(1-np.where(L[...,None],a,0)); al=cv2.GaussianBlur(bord.astype(np.float32),(0,0),1.5)
        cv2.imwrite(f'tex/{n}_{l}.png',np.dstack([t.clip(0,255),al*255]).astype(np.uint8),[cv2.IMWRITE_PNG_COMPRESSION,1]); V[l]=(t,al)
    y,x=np.nonzero(sum((v[1]>.5).astype(int) for v in V.values())); json.dump(dict(W=W,H=H,x0=int(np.percentile(x,.05)),x1=int(np.percentile(x,99.95)),y0=int(y.min()),y1=int(y.max()),order=order),open(f'tex/{n}.json','w'))
    c=np.zeros((H,W,3),np.float32)+np.array((60,36,30)); 
    for l in order: t,a=V[l]; c=c*(1-a[...,None])+t*a[...,None]
    return c
if __name__=='__main__':
    R=[]; t0=time.time()
    for n in sys.argv[1:] or ['spicy','bigstates','montagnard','mac10','curry','viande_tenders','merguez','cordon']:
        if n in LAY:
            im,m,G,a,full,j=partage(n); full=gros(m>.5); lab=G.argmax(0); LM={}
            for k,l in enumerate(LAY[n]): q=full&(lab==k); LM[l]=gros(q,.02) & (~j if l=='jala' else True)
            reste=full&~sum((v for v in LM.values()),np.zeros_like(full)); 
            if n=='spicy': reste&=~j
            if reste.any():                                         # miettes : à la couche voisine la plus proche
                D=np.stack([cv2.distanceTransform((~v).astype(np.uint8),cv2.DIST_L2,3) for v in LM.values()]); w_=D.argmin(0)
                for k,l in enumerate(LAY[n]): LM[l]|=reste&(w_==k)
            order=LAY[n]
        elif n=='mac10':
            order=['bot','patty2','patty1','poulet','top','sauce']; im=cv2.imread('src/mac10.png')[315:1055,195:660]; X0,Y0=195,315; from upscale import up
            if not os.path.exists('hd/mac10_src_x4.png'): cv2.imwrite('hd/mac10_src_x4.png',(up(im,'RealESRGAN_x4plus')*.65+up(im,'remacri')*.35).clip(0,255).astype(np.uint8))
            im=cv2.imread('hd/mac10_src_x4.png'); H,W=im.shape[:2]; BXM={'top':(200,320),'sauce':(225,480),'goutte':(490,565),'poulet':(210,585),'patty1':(200,645),'patty2':(210,770),'bot':(215,850)}; G=[]
            for l in order+['goutte']: x0,y0=BXM[l]; G.append(cv2.warpAffine(np.load(f'tmp/mac_{l}.npy'),np.float32([[4/3,0,(x0-X0)*4+.17],[0,4/3,(y0-Y0)*4+.17]]),(W,H),flags=cv2.INTER_LINEAR,borderValue=-30.))
            G=np.stack(G); G[order.index('sauce')]=np.maximum(G[order.index('sauce')],G[-1]); G=G[:-1]; lab=G.argmax(0); full=cv2.morphologyEx((G.max(0)>0).astype(np.uint8),cv2.MORPH_CLOSE,el(9))>0; LM={l:gros(full&(lab==k)&(G.max(0)>-6),.02) for k,l in enumerate(order)}; reste=full&~np.any(list(LM.values()),0); w_=np.stack([cv2.distanceTransform((~v).astype(np.uint8),cv2.DIST_L2,3) for v in LM.values()]).argmin(0); LM={l:v|(reste&(w_==k)) for k,(l,v) in enumerate(LM.items())}
        else:
            im=cv2.imread(f'hd/{n}_x4.png'); m=cv2.imread(f'hd/{n}_m.png',0); order=['tout']; LM={'tout':gros(m>127)}
        c=finir(n,im,LM,order); h=900; R.append(cv2.resize(c,(int(c.shape[1]*h/c.shape[0]),h),interpolation=cv2.INTER_AREA)); print(n,order,round(time.time()-t0,1),'s',flush=True)
    cv2.imwrite('tmp/textures_a.png',np.hstack(R[:4]))
    if len(R)>4: w=max(r.shape[1] for r in R[4:]); cv2.imwrite('tmp/textures_b.png',np.hstack([cv2.resize(r,(int(r.shape[1]*.5),int(r.shape[0]*.5)),interpolation=cv2.INTER_AREA) for r in R[4:]]))
