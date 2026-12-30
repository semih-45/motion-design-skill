"""produits BUR-TOS en volume : photo projetée sur la reconstruction ; repère : face avant = -y, base z=0, largeur = 1"""
import sys,os; sys.path.insert(0,'/work/burtos/b3d')
from lib import *
R=W+'/tsr/'; F_=.5*512/math.tan(math.radians(20))
LAY=dict(spicy=['bot','patty2','patty1','bacon','jala','sauce','top'],bigstates=['bot','rings','bacon','patty2','patty1','top'],montagnard=['bot','patty2','patty1','hash','sauce','top'],mac10=['bot','patty2','patty1','poulet','sauce','top'])
FOOD=['spicy','bigstates','montagnard','mac10','burtos','le180','curry','viande_tenders','merguez','cordon']
def food_mat(n,emi=.30,key=None):
    nm='food_'+(key or n)
    if nm in MATS: return MATS[nm]
    m,nt=newmat(nm); g=NT(nt); t=g.img(f'{W}/hd/{n}_x4.png',vec=g.n('ShaderNodeUVMap',uv_map='uv').outputs[0],ext='EXTEND').outputs[0]; col=g.mixc(g.attr('vc').outputs[0],t,g.attr('pw').outputs[2],'MIX'); col=g.n('ShaderNodeHueSaturation',i={'Color':col,'Saturation':1.08,'Value':1.0}).outputs[0]
    bw=g.n('ShaderNodeRGBToBW',i={0:col}).outputs[0]; b=g.n('ShaderNodeBump',i={'Strength':.35,'Distance':.012,'Height':bw}).outputs[0]
    g.out(g.n('ShaderNodeBsdfPrincipled',i={'Base Color':col,'Roughness':.36,'Specular IOR Level':.45,'Normal':b,'Emission Color':col,'Emission Strength':emi}).outputs[0]); m.cycles.emission_sampling='NONE'; return m
def raw(f,n,mat):
    """un volume, en pixels photo (x droite, y vers le fond, z haut)"""
    z=np.load(R+f+'_p.npz'); q=np.load(R+f+'.npz'); M=q['M']; v,fa=z['v'],z['f']; D,k,dx,dy=z['p']; s=M[0,0]; a=F_*k/(D*s); cx,cy=(256+dx-M[0,2])/s,(256+dy-M[1,2])/s
    P=np.stack([cx+a*v[:,1],-a*v[:,0],-cy+a*v[:,2]],1).astype(np.float32); return P,fa,z
def mk(P,fa,z,name,mat):
    if name.startswith('mac10_L_top'):                      # dessus du pain hors photo : dorure unie (pas de fausses lettres)
        z=dict(z); c0=z['c'].copy(); w0=z['w']; h_=P[:,2]; hi=h_>np.percentile(h_,45); lum=c0.sum(1); g_=np.median(c0[hi&(lum>np.percentile(lum[hi],45))],0); k_=np.clip((h_-np.percentile(h_,35))/(np.ptp(h_)*.12),0,1)[:,None]; d_=np.clip((1.-c0.sum(1)/g_.sum())/.12,0,1)[:,None]; z['c']=c0*(1-k_*np.maximum(d_,.55))+g_*k_*np.maximum(d_,.55)
    me=bpy.data.meshes.new(name); n=len(fa); me.vertices.add(len(P)); me.vertices.foreach_set('co',P.ravel()); me.loops.add(n*3); me.loops.foreach_set('vertex_index',fa.ravel()); me.polygons.add(n); me.polygons.foreach_set('loop_start',np.arange(0,n*3,3)); me.polygons.foreach_set('loop_total',np.full(n,3)); me.polygons.foreach_set('use_smooth',np.ones(n,bool)); me.update(calc_edges=True); me.validate()
    a=me.attributes.new('vc','FLOAT_COLOR','POINT'); c=np.ones((len(P),4),np.float32); c[:,:3]=z['c']**2.2; a.data.foreach_set('color',c.ravel()); a=me.attributes.new('pw','FLOAT','POINT'); a.data.foreach_set('value',z['w']); u=me.uv_layers.new(name='uv'); u.data.foreach_set('uv',z['uv'][fa.ravel()].ravel()); me.materials.append(mat); o=bpy.data.objects.new(name,me); bpy.context.scene.collection.objects.link(o); return o
def product(n,emi=.30,depth=.86):
    """-> objet vide parent ; e['h'] hauteur ; enfants = couches (de bas en haut) avec o['z0'] position de repos"""
    e=bpy.data.objects.new('P_'+n,None); bpy.context.scene.collection.objects.link(e); L=[f'{n}_L_{l}' for l in LAY[n]] if n in LAY else [n]; ML=[food_mat(f if os.path.exists(f'{W}/hd/{f}_x4.png') else n,emi) for f in L]; G=[raw(f,n,None) for f in L]
    allx=np.concatenate([g[0][:,0] for g in G]); x0,x1=np.percentile(allx,[.05,99.95]); w=x1-x0; zb=min(np.percentile(g[0][:,2],.1) for g in G); zt=max(np.percentile(g[0][:,2],99.9) for g in G); e['h']=float((zt-zb)/w)
    for (P,fa,z),f,mat in zip(G,L,ML):
        P=P.copy(); P[:,0]=(P[:,0]-(x0+x1)/2)/w; P[:,1]/=w; P[:,2]=(P[:,2]-zb)/w
        lx=np.ptp(np.percentile(P[:,0],[.5,99.5])); ly=np.ptp(np.percentile(P[:,1],[.5,99.5])); k=max(1.,min(2.4,depth*lx/max(ly,1e-6))) if n in LAY or n in('mac10','burtos','le180') else 1.; P[:,1]=(P[:,1]-np.median(P[:,1]) if n in LAY else P[:,1])*k
        c=float((np.percentile(P[:,2],2)+np.percentile(P[:,2],98))/2); P[:,2]-=c; o=mk(P,fa,z,f,mat); o.parent=e; o.location=(0,0,c); o['z0']=c; o['th']=float(np.ptp(np.percentile(P[:,2],[2,98])))
    return e
if __name__=='__main__':
    a=sys.argv[sys.argv.index('--')+1:]; names=a[1:]; reset(); A=[-50,0,50]; nx=len(names); s=setup(240*nx,360*3,8,exr=False,threads=3,bounces=2)
    for j,n in enumerate(names):
        e=product(n,emi=.12)
        for i,t in enumerate(A):
            x=e if i==0 else e.copy()
            if i:
                s.collection.objects.link(x)
                for c in e.children: q=c.copy(); s.collection.objects.link(q); q.parent=x
            x.location=(j*1.3,0,-i*1.95-e['h']/2); x.rotation_euler=(0,0,math.radians(t))
        print(n,'h',round(e['h'],2),len(e.children))
    cd=bpy.data.cameras.new('c'); c=bpy.data.objects.new('c',cd); s.collection.objects.link(c); s.camera=c; cd.type='ORTHO'; cd.sensor_fit='HORIZONTAL'; cd.ortho_scale=1.3*nx; c.location=((nx-1)*.65,-9,-1.95); c.rotation_euler=(pi/2,0,0); light('SUN',(-3,-6,6),2.6,(1,.95,.9),angle=.3,target=(0,0,0)); wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; wd.node_tree.nodes['Background'].inputs[0].default_value=(.22,.20,.30,1); s.render.filepath=a[0]; bpy.ops.render.render(write_still=True)
