import sys,cv2,numpy as np,time; from concurrent.futures import ProcessPoolExecutor as PE
sys.path.insert(0,'/work/burtos/b3d')
def one(a):
    import comp,comp2; d,f,W,H,sh=a; S=comp.SHOTS[sh](); t=time.time(); im=comp.frame(S,f,f'{d}/{f:05d}.exr',W,H)[...,::-1].copy(); cv2.putText(im,f'{f/30/.569925:.2f}',(8,24),0,.6,(255,255,255),1); return im,time.time()-t
if __name__=='__main__':
    out,d,W,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fs=[int(x) for x in sys.argv[5].split(',')]
    with PE(4) as ex: r=list(ex.map(one,[(d,f,W,W*16//9,sys.argv[6] if len(sys.argv)>6 else 'A') for f in fs]))
    im=[x[0] for x in r]; im+=[np.zeros_like(im[0])]*((-len(im))%n); cv2.imwrite(out,np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)])); print('s/image',round(np.mean([x[1] for x in r]),2))
