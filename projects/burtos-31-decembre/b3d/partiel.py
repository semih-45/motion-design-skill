"""refait seulement certaines images d'une scène déjà assemblée : partiel.py LARGEUR SCENE a:b[,c:d...] (bornes hautes exclues) ; les autres sont reprises du fichier existant"""
import sys,subprocess as sp,os,time; from concurrent.futures import ProcessPoolExecutor as PE; import film
ENC=['-c:v','libx264','-preset','ultrafast','-crf','5','-pix_fmt','yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709']
def nb(p): return int(sp.run(['ffprobe','-v','error','-count_packets','-select_streams','v','-show_entries','stream=nb_read_packets','-of','csv=p=0',p],capture_output=True,text=True).stdout.strip().strip(','))
def main(W,sh,R,np_=4):
    H=W*16//9; D=f'{film.W0}out/{film.SD%W}/'; _,d,a,b=next(q for q in film.SEG if q[0]==sh); src=D+sh+'.mkv'; P=[]; p=a
    for r in R.split(','):
        x,y=map(int,r.split(':')); assert p<=x<y<=b
        if x>p: P.append(('garde',p,x))
        P.append(('neuf',x,y)); p=y
    if p<b: P.append(('garde',p,b))
    miss=[f for k,x,y in P if k=='neuf' for f in range(x,y) if not os.path.exists(f'{film.W0}out/{d}/{f:05d}.exr')]; assert not miss,miss
    N=[]
    for i,(k,x,y) in enumerate(P):
        o=f'{D}{sh}_part{i}.mkv'; N.append(o); t=time.time()
        if k=='garde' and x==a and nb(src)==y-x: sp.run(['ffmpeg','-y','-loglevel','error','-i',src,'-c','copy',o],check=True)      # début déjà fait (calcul interrompu) : repris tel quel
        elif k=='garde': sp.run(['ffmpeg','-y','-loglevel','error','-i',src,'-vf',f'trim=start_frame={x-a}:end_frame={y-a},setpts=PTS-STARTPTS',*ENC,o],check=True)
        else:
            q=sp.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv',*ENC,o],stdin=sp.PIPE)
            with PE(np_) as ex:
                for im in ex.map(film.one,[(sh,d,f,W,H) for f in range(x,y)],chunksize=1): q.stdin.write(im)
            q.stdin.close(); assert q.wait()==0
        print(k,x,y-1,round(time.time()-t),'s',flush=True)
    L=D+sh+'_parts.txt'; open(L,'w').write(''.join(f"file '{o}'\n" for o in N)); sp.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',L,'-c','copy',src+'.tmp.mkv'],check=True)
    n=nb(src+'.tmp.mkv'); assert n==b-a,(n,b-a)
    os.replace(src+'.tmp.mkv',src); [os.remove(o) for o in N+[L]]; print(sh,'assemblée :',n,'images')
if __name__=='__main__': main(int(sys.argv[1]),*sys.argv[2:4])
