import cv2,numpy as np
W='/work/burtos/'
def L(f): return cv2.imread(f'{W}car/frames/{f:05d}.jpg'),cv2.imread(f'{W}car/m_{f}_p.png',0)
def H(a,b,ma,mb,rx,thr=2.5):
    s=cv2.SIFT_create(8000,contrastThreshold=.006); a,b=(cv2.resize(x,None,fx=2,fy=2,interpolation=cv2.INTER_CUBIC) for x in (a,b)); ma,mb=(cv2.resize(x,None,fx=2,fy=2) for x in (ma,mb)); ga,gb=(cv2.cvtColor(x,cv2.COLOR_BGR2GRAY) for x in (a,b)); mb=mb.copy(); mb[:,:rx[0]*2]=0; mb[:,rx[1]*2:]=0; ka,da=s.detectAndCompute(ga,ma); kb,db=s.detectAndCompute(gb,mb)
    M=cv2.BFMatcher().knnMatch(db,da,k=2); g=[m for m,n in M if m.distance<.74*n.distance]; pb=np.float32([kb[m.queryIdx].pt for m in g])/2; pa=np.float32([ka[m.trainIdx].pt for m in g])/2; h,i=cv2.findHomography(pa,pb,cv2.RANSAC,thr); print('appariements',len(g),'retenus',int(i.sum())); return h
b,mb=L(192); l,ml=L(160); r,mr=L(212); pad=160; T=np.array([[1,0,pad],[0,1,0],[0,0,1]],float); S=(720,1280)
HL=H(l,b,ml,mb,(0,170)); HR=H(r,b,mr,mb,(200,380)); wp=lambda x,h:cv2.warpPerspective(x,T@h,S,flags=cv2.INTER_CUBIC)
B,MB=wp(b,np.eye(3)),wp(mb,np.eye(3)); RL,RR,ML,MR=wp(l,HL),wp(r,HR),wp(ml,HL),wp(mr,HR); x=np.arange(S[0])[None].repeat(1280,0).astype(np.float32); wl=np.clip((pad+24-x)/16,0,1); wr=np.clip((x-(pad+322))/14,0,1)
o=B*(1-wl-wr)[...,None]+RL*wl[...,None]+RR*wr[...,None]; m=MB*(1-wl-wr)+ML*wl+MR*wr; m=(cv2.GaussianBlur(m,(0,0),1)>127).astype(np.uint8)*255
k,lb,st,_=cv2.connectedComponentsWithStats(m); m=np.where(lb==1+st[1:,4].argmax(),255,0).astype(np.uint8); m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((7,7)))
cv2.imwrite(W+'car/p207.png',o.clip(0,255).astype(np.uint8)); cv2.imwrite(W+'car/p207_m.png',m); print('étendue x',np.nonzero(m.any(0))[0][[0,-1]],'y',np.nonzero(m.any(1))[0][[0,-1]])
c=slice(330,660); v=np.concatenate([o.clip(0,255).astype(np.uint8)[c],np.where(m[...,None]>0,o,200).clip(0,255).astype(np.uint8)[c]],1); cv2.imwrite(W+'tmp/p207s.png',v)
