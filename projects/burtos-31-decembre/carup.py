import cv2,numpy as np,time,torch,sys; sys.argv=['x']; exec(open('upscale.py').read().split('if __name__')[0]); torch.set_num_threads(3)
W='/work/burtos/'
for n in ('van','p207'):
    t=time.time(); im=cv2.imread(f'{W}car/{n}.png'); m=cv2.imread(f'{W}car/{n}_m.png',0); ys,xs=np.nonzero(m); x0,x1,y0,y1=max(0,xs.min()-14),xs.max()+14,ys.min()-14,ys.max()+14; c=im[y0:y1,x0:x1]; mc=m[y0:y1,x0:x1]
    u=up(c,'realesr-general-x4v3'); u=u*.8+cv2.resize(c,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC)*.2; mu=cv2.GaussianBlur(cv2.resize(mc,None,fx=4,fy=4,interpolation=cv2.INTER_CUBIC),(0,0),3); cv2.imwrite(f'{W}hd/{n}_x4.png',u.clip(0,255).astype(np.uint8)); cv2.imwrite(f'{W}hd/{n}_m.png',((mu.astype(float)-90)/60).clip(0,1)*255); print(n,'crop',x0,y0,c.shape,u.shape,round(time.time()-t,1))
u=cv2.imread(W+'hd/van_x4.png'); x,y=(130-86)*4,(660-323)*4; cv2.imwrite(W+'tmp/plate.png',u[y-60:y+280,max(0,x-80):x+460]); print(x,y,u.shape); v=cv2.imread(W+'hd/p207_x4.png'); cv2.imwrite(W+'tmp/plate2.png',v[330:560,0:260])
