import sys,subprocess,numpy as np,os; from concurrent.futures import ProcessPoolExecutor as PE
sys.path.insert(0,'/work/burtos/b3d')
def one(a):
    import comp,comp2; global S; d,f,W,H,sh=a
    if 'S' not in globals(): S=comp.SHOTS[sh]()
    return comp.frame(S,f,f'{d}/{f:05d}.exr',W,H).tobytes()
if __name__=='__main__':
    out,d,W,fps,a,b,st,sh=sys.argv[1],sys.argv[2],int(sys.argv[3]),sys.argv[4],*map(int,sys.argv[5:8]),sys.argv[8]; H=W*16//9; aud=sys.argv[9:10]
    p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',fps,'-i','-']+(['-i',aud[0],'-c:a','aac','-b:a','256k','-shortest'] if aud else [])+['-c:v','libx264','-preset','medium','-crf','17','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
    with PE(4) as ex:
        for x in ex.map(one,[(d,f,W,H,sh) for f in range(a,b,st)],chunksize=2): p.stdin.write(x)
    p.stdin.close(); p.wait(); print('ok',out,os.path.getsize(out)//1024,'Ko')
