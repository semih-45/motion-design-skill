"""plan vidéo réel : images utilisées, plaque remplacée (suivi par homographie), masques des 2 véhicules"""
import cv2,numpy as np,sys,os
W='/work/burtos/'; os.makedirs(W+'car/use',exist_ok=True)
# image de sortie k (0..33) -> image source : 2 accélérations calées sur les battements
def src(k):
    if k<17: u=k/16; return int(round(2+56*(u**1.0)))
    u=(k-17)/16; return int(round(132+58*u))
def feat(g,mask=None): return cv2.SIFT_create(4000,contrastThreshold=.02).detectAndCompute(g,mask)
def H_to(ref,cur,poly):
    m=np.zeros(ref[2].shape,np.uint8); cv2.fillPoly(m,[poly.astype(np.int32)],255); k0,d0=feat(ref[2],m); k1,d1=cur; M=cv2.BFMatcher().knnMatch(d0,d1,k=2); g=[a for a,b in M if a.distance<.78*b.distance]
    if len(g)<12: return None,0
    A=np.float32([k0[a.queryIdx].pt for a in g]); B=np.float32([k1[a.trainIdx].pt for a in g]); H,i=cv2.findHomography(A,B,cv2.RANSAC,3.); return H,int(i.sum())
if __name__=='__main__':
    x=cv2.imread(W+'car/frames/00040.jpg'); y=cv2.imread(W+'car/frames/00160.jpg'); cv2.imwrite(W+'tmp/pl1.png',cv2.resize(x[540:760,20:420],None,fx=2.5,fy=2.5,interpolation=cv2.INTER_CUBIC)); cv2.imwrite(W+'tmp/pl2.png',cv2.resize(y[480:760,280:720],None,fx=2.3,fy=2.3,interpolation=cv2.INTER_CUBIC)); print([src(k) for k in range(34)])
    import skia,time
    sys.argv+=['']
    def plate(W_=1040,H_=220):
        s=skia.Surface(W_,H_); c=s.getCanvas(); c.clear(skia.Color(244,244,240)); p=skia.Paint(AntiAlias=True,Color=skia.Color(18,18,20),Style=skia.Paint.kStroke_Style,StrokeWidth=9); c.drawRoundRect(skia.Rect(5,5,W_-5,H_-5),16,16,p); b=skia.Paint(Color=skia.Color(20,70,170)); c.drawRect(skia.Rect(8,8,96,H_-8),b); c.drawRect(skia.Rect(W_-96,8,W_-8,H_-8),b)
        TF=lambda:skia.Typeface.MakeFromFile(W+'fonts/BarlowCondensed-Bold.ttf'); f=skia.Font(TF(),176); t='BUR-TOS'; w=f.measureText(t); f.setScaleX(min(1.25,780/w)); w=f.measureText(t); c.drawString(t,(W_-w)/2,174,f,skia.Paint(AntiAlias=True,Color=skia.Color(16,16,18))); g=skia.Font(TF(),64); w=g.measureText('45'); c.drawString('45',W_-52-w/2,190,g,skia.Paint(AntiAlias=True,Color=skia.ColorWHITE)); return s.toarray(colorType=skia.kBGRA_8888_ColorType)[...,:3].copy()
    PL=plate(); cv2.imwrite(W+'tmp/plaque.png',PL); hP,wP=PL.shape[:2]
    REF={0:(40,np.float32([(82.8,640),(178.8,650.8),(176,684),(78.8,672)]),np.float32([(60,420),(375,330),(375,735),(60,700)])),1:(160,np.float32([(359.6,569.1),(523.9,578.7),(520.4,616.1),(357,604.3)]),np.float32([(315,250),(715,215),(715,660),(310,600)]))}
    R={}
    for j,(f,q,poly) in REF.items(): im=cv2.imread(f'{W}car/frames/{f:05d}.jpg'); R[j]=(im,poly,cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),q)
    prev={}
    for k in range(34):
        f=src(k); j=0 if k<17 else 1; im=cv2.imread(f'{W}car/frames/{f:05d}.jpg'); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY); H,n=H_to(R[j],feat(g),R[j][1])
        if H is None: print('pas de suivi',f); continue
        q=cv2.perspectiveTransform(R[j][3][None],H)[0]; c=q.mean(0); Q=(q-c)*np.float32([1.05,1.12])+c; M=cv2.getPerspectiveTransform(np.float32([(0,0),(wP,0),(wP,hP),(0,hP)]),Q)
        ss=4; S_=np.diag([ss,ss,1.]).astype(np.float64); h,w=g.shape; x0,y0=np.floor(Q.min(0)-6).astype(int); x1,y1=np.ceil(Q.max(0)+6).astype(int); T=np.array([[1,0,-x0],[0,1,-y0],[0,0,1.]]); a=cv2.warpPerspective(PL,S_@T@M,((x1-x0)*ss,(y1-y0)*ss),flags=cv2.INTER_AREA); m=cv2.warpPerspective(np.full((hP,wP),255,np.uint8),S_@T@M,((x1-x0)*ss,(y1-y0)*ss)); a=cv2.resize(a,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32); m=cv2.resize(m,(x1-x0,y1-y0),interpolation=cv2.INTER_AREA).astype(np.float32)/255
        X0,Y0,X1,Y1=max(0,x0),max(0,y0),min(w,x1),min(h,y1)
        if X1>X0 and Y1>Y0: r=im[Y0:Y1,X0:X1].astype(np.float32); a_=a[Y0-y0:Y1-y0,X0-x0:X1-x0]; m_=m[Y0-y0:Y1-y0,X0-x0:X1-x0,None]; im[Y0:Y1,X0:X1]=(r*(1-m_)+cv2.GaussianBlur(a_*.93,(0,0),.6)*m_).clip(0,255)
        cv2.imwrite(f'{W}car/use/{k:02d}.png',im); print(k,f,n,q.round(0).tolist())
