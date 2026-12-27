# RGBA finaux (bords decontamines) + contours vectoriels + couches des burgers
import numpy as np, cv2, json, sys, os
def fill_edges(im,core,s=9):
    """couleur des pixels de bord = couleur interieure la plus proche (push-pull)"""
    out=im.astype(np.float32); w=core.astype(np.float32); acc=out*w[...,None]; a=w.copy(); res=np.where(core[...,None],out,0); done=core.copy()
    for k in (s,s*3,s*9):
        b=cv2.blur(acc,(k,k)); n=cv2.blur(a,(k,k)); m=(~done)&(n>1e-3); res[m]=(b/np.maximum(n,1e-6)[...,None])[m]; done|=m
    return res
def contour(m,minarea=.004):
    H,W=m.shape; g=cv2.GaussianBlur(m,(0,0),3.2); cs,_=cv2.findContours((g>120).astype(np.uint8),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_NONE); out=[]
    for c in cs:
        if cv2.contourArea(c)<minarea*H*W: continue
        p=c[:,0,:].astype(np.float32); n=len(p); k=11; q=np.stack([np.convolve(np.r_[p[-k:,i],p[:,i],p[:k,i]],np.ones(2*k+1)/(2*k+1),'valid') for i in (0,1)],1); st=max(1,n//420); out.append(q[::st].round(1).tolist())
    return sorted(out,key=len,reverse=True)
meta=json.load(open('cut/meta.json')) if os.path.exists('cut/meta.json') else {}
for n in sys.argv[1:]:
    im=cv2.imread(f'hd/{n}_x4.png'); m=cv2.imread(f'hd/{n}_m.png',0); H,W=m.shape
    if n in('burtos','le180'):   # pastille de prix du flyer qui mord sur le pain
        pass
    a=np.clip((m.astype(np.float32)-22)/(236-22),0,1); a=a*a*(3-2*a)
    k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(9,9)); core=cv2.erode((a>.97).astype(np.uint8),k)>0; col=fill_edges(im,core); col=np.where((a>.985)[...,None]&core[...,None],im,col)
    rgba=np.dstack([col.clip(0,255),a*255]).astype(np.uint8); ys,xs=np.where(a>.02); y0,y1,x0,x1=max(0,ys.min()-6),min(H,ys.max()+7),max(0,xs.min()-6),min(W,xs.max()+7); cv2.imwrite(f'cut/{n}.png',rgba[y0:y1,x0:x1]); meta[n]={'w':int(x1-x0),'h':int(y1-y0),'contour':contour((a*255).astype(np.uint8)[y0:y1,x0:x1])}
    L=[l for l in ('bot','patty2','patty1','rings','bacon','hash','jala','sauce','top') if os.path.exists(f'hd/{n}_L_{l}.png')]
    if L:
        ms=[cv2.morphologyEx(cv2.imread(f'hd/{n}_L_{l}.png',0),cv2.MORPH_OPEN,k) for l in L]; ms=[cv2.morphologyEx(x,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21))) for x in ms]
        # chaque pixel du sujet va a la couche la plus proche
        d=np.stack([cv2.distanceTransform((x<128).astype(np.uint8),cv2.DIST_L2,3) for x in ms]); lab=d.argmin(0); meta[n]['layers']=[]
        for i,l in enumerate(L):
            s=(lab==i).astype(np.float32); s=cv2.GaussianBlur(s,(0,0),1.6); la=np.minimum(a,np.clip((s-.25)/.5,0,1)); la=np.where(s>.75,a,la*a); nc,cc,stt,_=cv2.connectedComponentsWithStats((la>.3).astype(np.uint8)); 
            for q in range(1,nc):
                if stt[q,4]<900: la[cc==q]=0
            lc=fill_edges(im,(lab==i)&core); lcol=np.where(((lab==i)&core)[...,None],im,lc); ys,xs=np.where(la>.02); ya,yb,xa,xb=max(0,ys.min()-4),min(H,ys.max()+5),max(0,xs.min()-4),min(W,xs.max()+5)
            cv2.imwrite(f'cut/{n}_{l}.png',np.dstack([lcol.clip(0,255),la*255]).astype(np.uint8)[ya:yb,xa:xb]); meta[n]['layers'].append({'n':l,'x':int(xa-x0),'y':int(ya-y0),'w':int(xb-xa),'h':int(yb-ya)})
    print(n,meta[n]['w'],meta[n]['h'],len(meta[n]['contour']),[l['n'] for l in meta[n].get('layers',[])],flush=True)
json.dump(meta,open('cut/meta.json','w'))
