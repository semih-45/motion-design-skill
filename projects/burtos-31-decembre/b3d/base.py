"""socle commun des scènes B..I (exécuté dans Blender)"""
import sys,time,json; sys.path.insert(0,'/work/burtos/b3d')
import numpy as np
from lib import *
from food import product,FOOD,LAY,raw,mk,food_mat
import fx
from timeline import *
a=sys.argv[sys.argv.index('--')+1:]; shot,w,h,spp,out=a[0],int(a[1]),int(a[2]),int(a[3]),a[4]; F=a[5]; TH=int(a[6]) if len(a)>6 else 0
frames=[int(x) for x in F.split(',')] if ',' in F or ':' not in F else list(range(*[int(x) for x in F.split(':')]))
os.makedirs(out,exist_ok=True); frames=[f for f in frames if not os.path.exists(f'{out}/{f:05d}.exr')]
if not frames: print('RIEN A FAIRE'); sys.exit()
BT=BEAT; W3=W+'/b3d/'; DAWN=os.path.exists(W3+'city_all.blend'); bpy.ops.wm.open_mainfile(filepath=W3+('city_all.blend' if DAWN else 'city_night.blend')); MATS.clear(); MATS.update({m.name:m for m in bpy.data.materials})
s=setup(w,h,spp,FPS,threads=TH); c=s.cycles; c.diffuse_bounces=0; c.glossy_bounces=2; c.max_bounces=3; c.transparent_max_bounces=6; c.use_light_tree=False; c.sample_clamp_indirect=12; c.blur_glossy=0
vl=s.view_layers[0]; vl.use_pass_z=True
for n_ in ('water','txt'): v_=vl.aovs.add(); v_.name=n_; v_.type='VALUE'
n=MATS['water'].node_tree.nodes.new('ShaderNodeOutputAOV'); n.aov_name='water'; n.inputs[1].default_value=1.0
im=s.render.image_settings; im.media_type='MULTI_LAYER_IMAGE'; im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
C=dict(np.load(f'{W3}choreo_{shot}.npz'))
def at(b):
    i=min(max((b-C['b'][0])*BT*240,0),len(C['b'])-1.001); j=int(i); f=i-j; o={k:(v[j]*(1-f)+v[j+1]*f) for k,v in C.items()}; u,_,vv=np.linalg.svd(o['R']); o['R']=u@vv; return o
cd=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cd); s.collection.objects.link(co); s.camera=co; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.03; cd.clip_end=4000; co.rotation_mode='QUATERNION'
for n_ in('wheel','wheelbase'): bpy.data.objects[n_].location.x=-49
_q=[None]
def camkey(b,f):
    o=at(b); co.location=o['cam']; q=Matrix(o['R'].tolist()).to_quaternion()
    if _q[0] is not None and q.dot(_q[0])<0: q.negate()
    _q[0]=q; co.rotation_quaternion=q; cd.lens=float(o['lens']); co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_quaternion',frame=f); cd.keyframe_insert('lens',frame=f)
def key(o,f,loc=None,rot=None,sc=None):
    if loc is not None: o.location=loc; o.keyframe_insert('location',frame=f)
    if rot is not None: o.rotation_mode='XYZ'; o.rotation_euler=rot; o.keyframe_insert('rotation_euler',frame=f)
    if sc is not None: o.scale=(sc,)*3 if np.isscalar(sc) else sc; o.keyframe_insert('scale',frame=f)
def spring(x,f=2.1,d=4.2): return 0.0 if x<=0 else 1-math.exp(-d*x)*math.cos(2*pi*f*x)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
def lerp(a,b,t): return a+(b-a)*t
def kf(d,b):
    """interpolation douce (Hermite) d'une table {battement: valeur}"""
    k=sorted(d); 
    if b<=k[0]: return np.array(d[k[0]],float)
    if b>=k[-1]: return np.array(d[k[-1]],float)
    for i in range(len(k)-1):
        if b<=k[i+1]: t=(b-k[i])/(k[i+1]-k[i]); t=t*t*(3-2*t); return np.array(d[k[i]],float)*(1-t)+np.array(d[k[i+1]],float)*t
def vis(o,on):
    for q in [o,*o.children_recursive]: q.hide_render=not bool(on)
# ---- lettres 3D
FONT=bpy.data.fonts.load(W+'/fonts/LuckiestGuy-Regular.ttf')
def tmat(name,face,rim,glow=.0,fr=.16,femi=0,metal=1.0):
    """face avant (couleur, émission) / flancs + biseau"""
    m,nt=newmat(name); g=NT(nt); n=g.n('ShaderNodeSeparateXYZ',i={0:g.n('ShaderNodeTexCoord').outputs['Normal']}).outputs[2]; k=g.m('GREATER_THAN',n,.97)
    a=g.n('ShaderNodeBsdfPrincipled',i={'Base Color':(*face,1),'Roughness':fr,'Coat Weight':1.0,'Coat Roughness':.04,'Emission Color':(*face,1),'Emission Strength':femi}).outputs[0]; b_=g.n('ShaderNodeBsdfPrincipled',i={'Base Color':(*rim,1),'Roughness':.24,'Metallic':metal,'Emission Color':(1,.42,.05,1),'Emission Strength':glow}).outputs[0]
    g.out(g.n('ShaderNodeMixShader',i={0:k,1:b_,2:a}).outputs[0]); m.cycles.emission_sampling='NONE'; return m
tmat('t_noir',(.010,.009,.010),(1,.60,.13),glow=.13); tmat('t_blanc',(1,.90,.74),(.015,.013,.014),femi=.86,metal=0.,fr=.4); tmat('t_jaune',(1,.47,.015),(.015,.013,.014),femi=1.15,metal=0.,fr=.4); emit('neon',4.6,(1,.58,.17),False); emit('neonb',3.6,(1,.93,.82),False); emit('neonr',4.2,(1,.12,.05),False)
def glyph(txt,size,depth=.26,mat='t_noir',bev=.028,neon=.013,nmat='neon',space=1.0,line=None):
    """texte 3D : objet vide parent + volume + filet lumineux ; origine = centre bas ; face vers -y"""
    e=bpy.data.objects.new('T_'+txt,None); s.collection.objects.link(e)
    def mk_(fill,ext,bv,mt,z):
        c_=bpy.data.curves.new('t','FONT'); c_.body=txt; c_.font=FONT; c_.size=1; c_.align_x='CENTER'; c_.space_character=space; c_.fill_mode=fill; c_.extrude=ext; c_.bevel_depth=bv; c_.bevel_resolution=2; c_.resolution_u=8; ob=bpy.data.objects.new('tmp',c_); s.collection.objects.link(ob); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); me.materials.clear(); me.materials.append(MATS[mt]); o_=bpy.data.objects.new('t_'+txt,me); s.collection.objects.link(o_); o_.parent=e; o_.location=(0,0,z); return o_
    v=mk_('BOTH',depth/2,bev,mat,0)
    if neon: mk_('NONE',0,neon,nmat,depth/2+bev*1.02)
    e.scale=(size,)*3; e.rotation_mode='XYZ'; e.rotation_euler=(pi/2,0,0); X=np.array([q.co.x for q in v.data.vertices]); e['w']=float(np.ptp(X)); e['cx']=float((X.max()+X.min())/2); return e
def aov_txt():
    for n_ in ('t_noir','t_blanc','t_jaune','neon','neonb','neonr'):
        nt_=MATS[n_].node_tree
        if not any(q.type=='OUTPUT_AOV' for q in nt_.nodes): a_=nt_.nodes.new('ShaderNodeOutputAOV'); a_.aov_name='txt'; a_.inputs[1].default_value=1.0
aov_txt()
# ---- feux d'artifice : lumières + reflets
m=newmat('spark')[0]; g=NT(m.node_tree); g.out(g.n('ShaderNodeEmission',i={'Color':g.attr('scol').outputs[0],'Strength':1.0}).outputs[0]); m.cycles.emission_sampling='NONE'; s.cycles_curves.shape='RIBBONS'
FL=[light('POINT',(0,166,142),0,(1,1,1),7.0,name=f'fw{i}') for i in range(3)]
def sparks(S,scale=1.0,vis=False):
    old=bpy.data.objects.get('sparks')
    if old: d=old.data; bpy.data.objects.remove(old); bpy.data.hair_curves.remove(d)
    if S is None: return
    p0,p1,col,wd=S; n=len(p0); hc=bpy.data.hair_curves.new('sparks'); hc.add_curves([2]*n); P=np.empty((2*n,3),np.float32); P[0::2]=p0; P[1::2]=p1+(np.linalg.norm(p1-p0,axis=1)<1e-4)[:,None]*np.array([0,0,.02]); hc.attributes['position'].data.foreach_set('vector',P.ravel())
    d=np.linalg.norm(p0-np.array(co.location),axis=1); r=np.clip(d*.0011,.004,.16)*wd*scale; R=np.repeat(r,2).astype(np.float32); at_=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); at_.data.foreach_set('value',R)
    q=np.ones((2*n,4),np.float32); q[:,:3]=np.repeat(col,2,0)*22; hc.attributes.new('scol','FLOAT_COLOR','POINT').data.foreach_set('color',q.ravel()); hc.materials.append(MATS['spark']); o=bpy.data.objects.new('sparks',hc); s.collection.objects.link(o); o.visible_camera=vis; o.visible_shadow=False; o.visible_diffuse=False
def fireworks(show,trails,t,gain=1.0):
    L=sorted(((B.light(t),B) for B in show),key=lambda x:-x[0])[:3]
    for l in FL: l.hide_render=True
    for l,(e,B) in zip(FL,L): l.data.energy=e*2.6e5*gain*(B.R/40)**1.3; l.hide_render=bool(e<.02); l.location=B.c; cc=np.minimum(B.col.mean(0)*.75+.25,1); l.data.color=tuple(cc/cc.max())
    sparks(fx.merge([B.segs(t) for B in show]+[T.segs(t) for T in trails]))
def city(dim=1.0,k=0.0):
    """intensité des lumières de la ville (0 = panne) et passage nuit -> aube"""
    for m in bpy.data.materials:
        if not m.use_nodes: continue
        N=m.node_tree.nodes
        if 'DIM' in N: N['DIM'].outputs[0].default_value=dim
        if 'K' in N: N['K'].outputs[0].default_value=k
    for n_,v in (('win',1.35),('winf',1.5),('bulb',20),('lampg',30)):
        for q in MATS[n_].node_tree.nodes:
            if q.type=='EMISSION':
                S=q.inputs['Strength']
                if S.is_linked: 
                    src=S.links[0].from_node
                    if src.type=='MATH' and not src.inputs[1].is_linked: src.inputs[1].default_value=v*dim*(1-.45*k)
                else: S.default_value=v*dim*(1-.45*k)
    N=s.world.node_tree.nodes
    if 'K' in N: N['K'].outputs[0].default_value=k
    if 'BG' in N and 'K' not in N: N['BG'].inputs[1].default_value=.35+.65*dim
def run(pose,after=None):
    """pose(b,f) place tout pour l'instant b et pose les clefs à l'image f ; after(b,f,t) : réglages non animés"""
    for g_ in range(min(frames)-int(os.environ.get('PRE',0)),min(frames)-1): b=g_/FPS/BT; camkey(b,g_); pose(b,g_)      # reprise en cours de scène : mêmes courbes de mouvement que si l'on était parti du début
    for f in frames:
        t0=time.time()
        for g_ in (f-1,f+1,f): b=g_/FPS/BT; camkey(b,g_); pose(b,g_)
        t=f/FPS; b=t/BT; s.frame_set(f); bpy.data.materials['water'].node_tree.nodes['T'].outputs[0].default_value=t+3
        if after: after(b,f,t)
        s.render.filepath=f'{out}/{f:05d}.exr'; bpy.ops.render.render(write_still=True); print('IMG',f,round(b,2),round(time.time()-t0,1),'s',flush=True)
