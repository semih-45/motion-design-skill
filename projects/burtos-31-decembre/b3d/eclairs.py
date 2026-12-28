"""sécurité lumière : eclairs.py film.mp4 [première dernière]
La luminance moyenne d'un quart de l'image (fenêtre glissante) qui monte ET redescend d'au moins 10 % compte pour un éclair ; un simple mouvement ne compte pas.
À ne pas dépasser : 3 éclairs par seconde (personnes sensibles à la lumière)."""
import subprocess as sp,numpy as np,sys,cv2
w,h=54,96
def lire(p,a=0,z=None): return np.frombuffer(sp.run(['ffmpeg','-v','error',*(['-ss',f'{max(0,a/30-.001):.4f}'] if a else []),'-i',p,*(['-frames:v',str(z-a)] if z else []),'-vf',f'scale={w}:{h}:flags=area','-f','rawvideo','-pix_fmt','rgb24','-'],capture_output=True).stdout,np.uint8).reshape(-1,h,w,3)/255.
def lum(v): return np.where(v<=.04045,v/12.92,((v+.055)/1.055)**2.4)@np.array([.2126,.7152,.0722])
def compter(l,s=.10):
    """nombre d'éclairs dans la seconde qui commence à chaque image, dans la zone la plus touchée"""
    n=len(l); m=np.stack([cv2.blur(x,(w//2,h//2),borderType=cv2.BORDER_REFLECT)[h//4:-h//4:6,w//4:-w//4:4] for x in l]).reshape(n,-1); tot=np.zeros(n)
    for j in range(m.shape[1]):
        x=m[:,j]; E=np.zeros(n+30); sens=0; ext=x[0]
        for i in range(1,n):
            if sens<=0 and x[i]-ext>=s and ext<.8: E[i]=.5; sens=1; ext=x[i]
            elif sens>=0 and ext-x[i]>=s and x[i]<.8: E[i]=.5; sens=-1; ext=x[i]
            else: ext=max(ext,x[i]) if sens>0 else min(ext,x[i]) if sens<0 else (ext if abs(x[i]-ext)<s else x[i])
        tot=np.maximum(tot,np.convolve(E,np.ones(30))[29:29+n])
    return tot
if __name__=='__main__':
    a,z=(int(sys.argv[2]),int(sys.argv[3])) if len(sys.argv)>3 else (0,None); t=compter(lum(lire(sys.argv[1],a,z))); print(sys.argv[1].split('/')[-1],len(t),'images | éclairs au plus dans une seconde :',t.max(),'| secondes au-dessus de 3 :',[f'{(a+i)/30:.1f}' for i in np.nonzero(t>3)[0][::10]],'|',' '.join(f'{(a+i)/30:.0f}s:{t[i]:.1f}' for i in range(0,len(t),30)))
