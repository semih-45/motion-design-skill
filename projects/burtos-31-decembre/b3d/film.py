"""assemble le film : film.py seg LARGEUR [scènes] -> un segment quasi sans perte par scène ; film.py mux LARGEUR sortie.mp4 audio.wav crf preset [LARGEUR_SORTIE]"""
import sys,subprocess,os,time; from concurrent.futures import ProcessPoolExecutor as PE
sys.path.insert(0,'/work/burtos/b3d'); W0='/work/burtos/b3d/'; SD='seg%s'+os.environ.get('SEGSUF','')
SEG=[('A','P1',0,274),('B','PB',274,410),('D','PD3',410,581),('E','PE',581,650),('F','PF3',650,889),('H','PH3',889,1025),('I','PI2',923,1026)]    # la scène I garde sa numérotation d'origine (montée 102 images plus tard)
def one(a):
    import comp,comp2,cv2; global S; sh,d,f,W,H=a
    if 'S' not in globals():
        S={}; cv2.setNumThreads(1)                  # un fil par processus : pas de bousculade
        if comp.SRMIX>0: import torch; torch.set_num_threads(1)
    if sh not in S: S[sh]=comp.SHOTS[sh]()
    return comp.frame(S[sh],f,f'{W0}out/{d}/{f:05d}.exr',W,H).tobytes()
def seg(W,which,np_=4):
    H=W*16//9; os.makedirs(f'{W0}out/{SD%W}',exist_ok=True)
    for sh,d,a,b in SEG:
        if sh not in which: continue
        miss=[f for f in range(a,b) if not os.path.exists(f'{W0}out/{d}/{f:05d}.exr')]
        if miss: print(sh,'images manquantes',len(miss),miss[:5]); continue
        t=time.time(); o=f'{W0}out/{SD%W}/{sh}.mkv'; p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv','-c:v','libx264','-preset','ultrafast','-crf','5','-pix_fmt','yuv444p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',o+'.tmp.mkv'],stdin=subprocess.PIPE)
        with PE(np_) as ex:                          # un groupe par scène : fermé avant la fin d'ffmpeg (sinon il attend sans fin)
            for x in ex.map(one,[(sh,d,f,W,H) for f in range(a,b)],chunksize=1): p.stdin.write(x)
        p.stdin.close(); r=p.wait(); os.replace(o+'.tmp.mkv',o); print(sh,b-a,'images',round(time.time()-t),'s',os.path.getsize(o)//2**20,'Mo','code',r,flush=True)
def mux(W,out,aud,crf,preset,Wo=None):
    L=f'{W0}out/{SD%W}/list.txt'; open(L,'w').write(''.join(f"file '{W0}out/{SD%W}/{s[0]}.mkv'\n" for s in SEG if os.path.exists(f'{W0}out/{SD%W}/{s[0]}.mkv')))
    vf=f'scale={Wo}:{int(Wo)*16//9}:flags=lanczos,format=yuv420p' if Wo else 'format=yuv420p'
    m4=out+'.son.m4a'; subprocess.run(['fdkaac','-S','-b','320000','-w','20000','-o',m4,aud],check=True)      # l'encodeur AAC d'ffmpeg claque sur les attaques sèches
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',L,'-i',m4,'-map','0:v','-map','1:a','-vf',vf,'-c:v','libx264','-profile:v','high','-preset',preset,'-crf',crf,'-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-color_range','tv','-c:a','copy','-movflags','+faststart',out],check=True); os.remove(m4); print('ok',out,os.path.getsize(out)//2**20,'Mo')
if __name__=='__main__':
    if sys.argv[1]=='seg': seg(int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else 'ABDEFHI',int(sys.argv[4]) if len(sys.argv)>4 else 4)
    else: mux(int(sys.argv[2]),*sys.argv[3:])
