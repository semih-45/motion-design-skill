"""boîte englobante des titres (calque txt) en pixels 1080x1920, pour vérifier les zones sûres"""
import sys,numpy as np,os; sys.path.insert(0,'/work/burtos/b3d'); import exr; from concurrent.futures import ProcessPoolExecutor as PE
def one(a):
    d,f=a; p=f'out/{d}/{f:05d}.exr'
    if not os.path.exists(p): return f,None
    q=exr.read(p); T=next((v if v.ndim==2 else v[...,0] for n,v in q.items() if '.txt' in n),None)
    if T is None: return f,None
    h,w=T.shape; m=T>.5; ys=np.nonzero(m.sum(1)>w*.004)[0]; xs=np.nonzero(m.sum(0)>h*.0015)[0]
    return (f,None) if len(ys)<3 or len(xs)<3 else (f,(int(xs[0]*1080/w),int(xs[-1]*1080/w),int(ys[0]*1920/h),int(ys[-1]*1920/h)))
if __name__=='__main__':
    d=sys.argv[1]; fs=[x for q in sys.argv[2].split(',') for x in (range(*map(int,q.split(':'))) if ':' in q else [int(q)])]
    with PE(2) as ex:
        for f,b in ex.map(one,[(d,f) for f in fs]): print(f'{f} b={f/30/.569925:.2f}',b,'' if b is None else ' '.join(n for n,c in (('GAUCHE',b[0]<40),('DROITE',b[1]>1040),('HAUT',b[2]<150),('BAS',b[3]>1600)) if c))
