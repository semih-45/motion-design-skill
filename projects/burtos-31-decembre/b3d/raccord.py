"""refait une scène en reprenant les images qui n'ont pas changé dans l'ancien assemblage, même si elles ont été décalées dans le temps :
raccord.py LARGEUR SCENE ANCIEN.mkv PREMIERE_IMAGE_DE_L_ANCIEN 650:717=650,717:789,789:855=755,855:889   (a:b=x : images a..b-1 reprises de l'ancien à partir de son image x ; a:b seul : recalculées)"""
import sys,subprocess as sp,os,time; from concurrent.futures import ProcessPoolExecutor as PE; import film; from partiel import ENC,nb
def main(W,sh,src,s0,R,np_=4):
    H=W*16//9; D=f'{film.W0}out/{film.SD%W}/'; _,d,a,b=next(q for q in film.SEG if q[0]==sh); P=[]; p=a; s0=int(s0)
    for r in R.split(','):
        r,_,o=r.partition('='); x,y=map(int,r.split(':')); assert x==p and y>x,(x,p); P.append((x,y,int(o) if o else None)); p=y
    assert p==b,(p,b); n0=nb(src); assert all(o is None or 0<=o-s0 and o-s0+y-x<=n0 for x,y,o in P)
    miss=[f for x,y,o in P if o is None for f in range(x,y) if not os.path.exists(f'{film.W0}out/{d}/{f:05d}.exr')]; assert not miss,miss
    N=[]
    for i,(x,y,o) in enumerate(P):
        q_=f'{D}{sh}_part{i}.mkv'; N.append(q_); t=time.time()
        if o is not None: sp.run(['ffmpeg','-y','-loglevel','error','-i',src,'-vf',f'trim=start_frame={o-s0}:end_frame={o-s0+y-x},setpts=PTS-STARTPTS',*ENC,q_],check=True)
        else:
            q=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',*ENC,q_],stdin=sp.PIPE)
            with PE(np_) as ex:
                for im in ex.map(film.one,[(sh,d,f,W,H) for f in range(x,y)],chunksize=1): q.stdin.write(im)
            q.stdin.close(); assert q.wait()==0
        assert nb(q_)==y-x,(q_,nb(q_),y-x); print('repris' if o is not None else 'neuf',x,y-1,round(time.time()-t),'s',flush=True)
    L=D+sh+'_parts.txt'; open(L,'w').write(''.join(f"file '{o}'\n" for o in N)); T=D+sh+'.mkv.tmp.mkv'; sp.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',L,'-c','copy',T],check=True)
    n=nb(T); assert n==b-a,(n,b-a); os.replace(T,D+sh+'.mkv'); [os.remove(o) for o in N+[L]]; print(sh,'assemblée :',n,'images')
if __name__=='__main__': main(int(sys.argv[1]),*sys.argv[2:6])
