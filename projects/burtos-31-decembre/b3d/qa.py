"""contrôle du fichier final : qa.py film.mp4 -> durée, images figées ou noires, raccords, son, planche témoin (une image par temps)"""
import sys,subprocess as sp,json,numpy as np,cv2; B=.569925; F=sys.argv[1]; W0='/work/burtos/'; sys.path.insert(0,W0+'b3d'); from film import SEG; from timeline import END
J=json.loads(sp.run(['ffprobe','-v','error','-show_streams','-show_format','-of','json',F],capture_output=True,text=True).stdout)
for s in J['streams']: print(s['codec_type'],s['codec_name'],s.get('profile'),s.get('width',''),s.get('height',''),s.get('pix_fmt',''),s.get('avg_frame_rate',''),'durée',s.get('duration'),'images',s.get('nb_frames'),'débit',int(s.get('bit_rate',0))//1000,'kb/s',s.get('color_space',''))
print('fichier',round(int(J['format']['size'])/1e6,1),'Mo',J['format']['duration'],'s')
w,h=270,480; p=sp.Popen(['ffmpeg','-v','error','-i',F,'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','bgr24','-'],stdout=sp.PIPE); X=[]
while True:
    b=p.stdout.read(w*h*3)
    if len(b)<w*h*3: break
    X.append(np.frombuffer(b,np.uint8).reshape(h,w,3))
X=np.stack(X); n=len(X); L=X.astype(np.float32).mean((1,2,3)); D=np.array([np.abs(X[i].astype(np.int16)-X[i-1]).mean() for i in range(1,n)])
print('images lues',n,'| luminosité min',round(L.min(),1),'à',int(L.argmin()),'| max',round(L.max(),1),'à',int(L.argmax()))
fr=[i+1 for i in range(n-1) if D[i]<.06]; print('images figées',len(fr),fr[:12]); print('images noires',[i for i in range(n) if L[i]<3][:12])
print('raccords (écart avant / au raccord / après) :',{q:tuple(round(float(D[i-1]),1) for i in (q-1,q,q+1)) for q in np.cumsum([z-a for _,_,a,z in SEG])[:-1].tolist()})
r=sp.run(['ffmpeg','-nostats','-i',F,'-map','0:a','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr.split('Summary:')[-1]; print(' '.join(r.split()))
# accord image / son : pics d'image les plus proches des temps forts
a=sp.run(['ffmpeg','-v','error','-i',F,'-map','0:a','-ac','1','-ar','6000','-f','f32le','-'],capture_output=True).stdout; a=np.frombuffer(a,np.float32); e=np.array([np.sqrt((a[int(i*200):int(i*200)+200]**2).mean()+1e-9) for i in range(min(n,len(a)//200))]); de=np.maximum(0,np.diff(np.log(e+1e-3))); dv=D[:len(de)]; dv=np.maximum(0,dv-cv2.blur(dv[:,None],(1,9))[:,0])
c=[(k,float(np.corrcoef(de[10:-10],np.roll(dv,-k)[10:-10])[0,1])) for k in range(-5,6)]; k=max(c,key=lambda q:q[1]); print('décalage image/son le plus probable :',k[0],'image(s), corr',round(k[1],3))
ims=[]
for b in np.arange(.5,END,1.):
    f=min(n-1,round(b*B*30)); i=X[f].copy(); cv2.putText(i,f'{f/30:.1f}s',(6,20),0,.55,(255,255,255),1); ims.append(cv2.resize(i,(180,320),interpolation=cv2.INTER_AREA))
cv2.imwrite(W0+'tmp/planche'+('_4K' if '4K' in F else '')+'.png',np.vstack([np.hstack(ims[i:i+11]) for i in range(0,len(ims)//11*11,11)]))
