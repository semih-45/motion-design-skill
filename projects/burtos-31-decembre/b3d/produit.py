"""produits officiels dans le film : chaque couche = la photo de l'affiche (x4) posée sur son relief, projetée par la caméra du film.
Vue de face, l'image est exactement celle de l'affiche ; quand la caméra tourne, la parallaxe est vraie. Dessiné directement en 4K."""
import numpy as np,cv2,skia,json,math
W_='/work/burtos/'
class Couche: pass
class Produit:
    def __init__(s,n,pas=26):
        J=json.load(open(f'{W_}tex/{n}.json')); s.n=n; s.cx=(J['x0']+J['x1'])/2; s.by=J['y1']; s.w=J['x1']-J['x0']; s.h=J['y1']-J['y0']; s.L=[]
        for l in J['order']:
            im=cv2.imread(f'{W_}tex/{n}_{l}.png',-1); a=im[...,3]; y,x=np.nonzero(a>4); x0,x1,y0,y1=max(0,x.min()-3),x.max()+4,max(0,y.min()-3),y.max()+4; im=im[y0:y1,x0:x1]; h,w=im.shape[:2]; k=im[...,3:].astype(np.float32)/255; p=np.concatenate([im[...,2::-1]*k,im[...,3:]],2).round().astype(np.uint8)
            q=Couche(); q.n=l; q.img=skia.Image.fromarray(p.copy(),colorType=skia.kRGBA_8888_ColorType,alphaType=skia.kPremul_AlphaType); q.sh=q.img.makeShader(skia.TileMode.kClamp,skia.TileMode.kClamp,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kNone)); q.shm=q.img.withDefaultMipmaps().makeShader(skia.TileMode.kClamp,skia.TileMode.kClamp,skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear))
            nx,ny=max(6,int(math.ceil(w/pas))),max(4,int(math.ceil(h/pas))); u,v=np.meshgrid(np.linspace(0,w,nx+1),np.linspace(0,h,ny+1)); Z=np.load(f'{W_}tex/{n}_{l}_z.npz'); M=Z['M']; G=int(Z['G']); gx=((u+x0)*M[0,0]+M[0,2])/512*G-.5; gy=((v+y0)*M[1,1]+M[1,2])/512*G-.5; zz=cv2.GaussianBlur(Z['z'],(0,0),7.,borderType=cv2.BORDER_REPLICATE); d=cv2.remap(zz,gx.astype(np.float32),gy.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
            q.U,q.V,q.D=u+x0,v+y0,d; q.tex=[skia.Point(float(a_),float(b_)) for a_,b_ in zip(u.ravel(),v.ravel())]; i=np.arange((nx+1)*(ny+1)).reshape(ny+1,nx+1); a_,b_,c_,d_=i[:-1,:-1].ravel(),i[:-1,1:].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(); q.quad=np.stack([a_,b_,c_,b_,d_,c_],1); q.cv=((u.mean()+x0),(v.mean()+y0)); s.L.append(q)
    def points(s,q,pl,an=None):
        """sommets monde ; pl = dict(x,y,z,w,yaw,dref,zref,kz) ; an = (dz, lacet, tangage, roulis, échelle, dx) de la couche"""
        k=pl['w']/s.w; X=(q.U-s.cx)*k; Z=(s.by-q.V)*k; d=q.D*k*pl.get('rel',1.); D=pl['dref']; t=d/D; P=np.stack([X*(1-t),-d,Z+(pl['zref']-Z)*t],-1).reshape(-1,3)
        if an is not None:
            dz,ya,ta,ro,sc,dx=an; c=np.array([(q.cv[0]-s.cx)*k,0,(s.by-q.cv[1])*k]); P=P-c; P=P*sc
            for ax,a in ((1,ro),(0,ta),(2,ya)):
                if a: ca,sa=math.cos(a),math.sin(a); i,j={0:(1,2),1:(2,0),2:(0,1)}[ax]; pi,pj=P[:,i]*ca-P[:,j]*sa,P[:,i]*sa+P[:,j]*ca; P=P.copy(); P[:,i],P[:,j]=pi,pj
            P=P+c+np.array([dx,0,dz])
        P=P*np.array([1,1,pl.get('kz',1.)]); f=pl['yaw']; ca,sa=math.cos(f),math.sin(f); return np.stack([P[:,0]*ca-P[:,1]*sa+pl['x'],P[:,0]*sa+P[:,1]*ca+pl['y'],P[:,2]+pl['z']],1)
    def geo(s,cam,pl,anim,miroir=None):
        O=[]
        for i,q in enumerate(s.L):
            P=s.points(q,pl,anim[i] if anim else None)
            if miroir is not None: P=P.copy(); P[:,2]=2*miroir-P[:,2]
            x,y,d=cam.proj(P); O.append((x,y,d))
        return O
    def draw(s,c,O,ox=0.,oy=0.,mip=False,ordre=None):
        x0,x1,_,_=etirer(O); mip=mip or (x1-x0)<.62*s.w                      # petit à l'écran : texture réduite proprement (pas de crénelage)
        for i in (ordre or range(len(s.L))):
            q=s.L[i]; x,y,d=O[i]
            if d.min()<.3: continue
            dc=d[q.quad].mean(1); idx=q.quad[np.argsort(-dc,kind='stable')].ravel(); v=skia.Vertices(skia.Vertices.VertexMode.kTriangles_VertexMode,[skia.Point(float(a),float(b)) for a,b in zip(x-ox,y-oy)],q.tex,None,idx.tolist()); p=skia.Paint(Shader=q.shm if mip else q.sh,AntiAlias=False); c.drawVertices(v,p,skia.BlendMode.kSrcOver)
def etirer(O): return min(o[0].min() for o in O),max(o[0].max() for o in O),min(o[1].min() for o in O),max(o[1].max() for o in O)
