import cv2,numpy as np,sys
W='/work/burtos/'
def L(f): return cv2.imread(f'{W}car/frames/{f:05d}.jpg'),cv2.imread(f'{W}car/m_{f}.png',0)
def H(a,b,ma,mb,rx):
    """homographie a->b avec des points pris dans la bande rx de b"""
    s=cv2.SIFT_create(6000,contrastThreshold=.012); ga,gb=(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)); mb=mb.copy(); mb[:,:rx[0]]=0; mb[:,rx[1]:]=0; ka,da=s.detectAndCompute(ga,cv2.dilate(ma,np.ones((9,9)))); kb,db=s.detectAndCompute(gb,mb)
    M=cv2.BFMatcher().knnMatch(db,da,k=2); g=[m for m,n in M if m.distance<.72*n.distance]; pb=np.float32([kb[m.queryIdx].pt for m in g]); pa=np.float32([ka[m.trainIdx].pt for m in g]); h,i=cv2.findHomography(pa,pb,cv2.RANSAC,3.); print('appariements',len(g),'retenus',int(i.sum())); return h
f0,fl,fr=26,30,22; b,mb=L(f0); l,ml=L(fl); r,mr=L(fr); pad=120; T=np.array([[1,0,pad],[0,1,0],[0,0,1]],float); S=(720+2*pad,1280)
HL=H(l,b,ml,mb,(0,300)); HR=H(r,b,mr,mb,(470,720)); wp=lambda x,h,i=cv2.INTER_CUBIC:cv2.warpPerspective(x,T@h,S,flags=i)
B,MB=wp(b,np.eye(3)),wp(mb,np.eye(3)); RL,RR,ML,MR=wp(l,HL),wp(r,HR),wp(ml,HL),wp(mr,HR); x=np.arange(S[0])[None].repeat(1280,0).astype(np.float32); wl=np.clip((pad+26-x)/20,0,1); wr=np.clip((x-(pad+720-26))/20,0,1)
o=B*(1-wl-wr)[...,None]+RL*wl[...,None]+RR*wr[...,None]; m=MB*(1-wl-wr)+ML*wl+MR*wr; m=(cv2.GaussianBlur(m,(0,0),1)>127).astype(np.uint8)*255
k,lb,st,_=cv2.connectedComponentsWithStats(m); m=np.where(lb==1+st[1:,4].argmax(),255,0).astype(np.uint8)
cv2.imwrite(W+'car/van.png',o.clip(0,255).astype(np.uint8)); cv2.imwrite(W+'car/van_m.png',m); print('étendue x',np.nonzero(m.any(0))[0][[0,-1]],'y',np.nonzero(m.any(1))[0][[0,-1]])
v=np.concatenate([o.clip(0,255).astype(np.uint8)[250:960],np.where(m[...,None]>0,o,200).clip(0,255).astype(np.uint8)[250:960]],1); cv2.imwrite(W+'tmp/van.png',v)
