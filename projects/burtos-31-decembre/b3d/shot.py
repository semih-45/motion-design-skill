import sys,time; sys.path.insert(0,'/work/burtos/b3d')
import numpy as np
class _C:                                            # choreo.at sans scipy
    pass
from setA import *
import fx,fw
a=sys.argv[sys.argv.index('--')+1:]; shot,w,h,spp,out=a[0],int(a[1]),int(a[2]),int(a[3]),a[4]; F=a[5]; TH=int(a[6]) if len(a)>6 else 0
frames=[int(x) for x in F.split(',')] if ',' in F or ':' not in F else list(range(*[int(x) for x in F.split(':')]))
FPS=30; BT=fw.B; bpy.ops.wm.open_mainfile(filepath=W+'/b3d/city_night.blend'); MATS.update({m.name:m for m in bpy.data.materials})
s=setup(w,h,spp,FPS,threads=TH); c=s.cycles; c.diffuse_bounces=0; c.glossy_bounces=2; c.max_bounces=3; c.transparent_max_bounces=6; c.use_light_tree=False; c.sample_clamp_indirect=12; c.blur_glossy=0
vl=s.view_layers[0]; vl.use_pass_z=True; av=vl.aovs.add(); av.name='water'; av.type='VALUE'; av2=vl.aovs.add(); av2.name='txt'; av2.type='VALUE'; nt=bpy.data.materials['water'].node_tree; n=nt.nodes.new('ShaderNodeOutputAOV'); n.aov_name='water'; n.inputs[1].default_value=1.0
im=s.render.image_settings
try: im.media_type='MULTI_LAYER_IMAGE'
except Exception as e: print(e)
im.file_format='OPEN_EXR_MULTILAYER'; im.color_depth='16'; im.exr_codec='ZIP'
s.render.use_motion_blur=True; s.render.motion_blur_shutter=.5
C=dict(np.load(W+'/b3d/choreo_A.npz'))
def at(b):
    i=min(max((b-C['b'][0])*BT*240,0),len(C['b'])-1.001); j=int(i); f=i-j; o={k:(v[j]*(1-f)+v[j+1]*f) for k,v in C.items()}; u,_,vv=np.linalg.svd(o['R']); o['R']=u@vv; return o
_C.at=staticmethod(lambda C_,b:at(b))
cd=bpy.data.cameras.new('cam'); co=bpy.data.objects.new('cam',cd); s.collection.objects.link(co); s.camera=co; cd.sensor_fit='VERTICAL'; cd.sensor_height=36; cd.clip_start=.03; cd.clip_end=4000; co.rotation_mode='QUATERNION'
def camkey(f,prev=None):
    o=at(f/FPS/BT); co.location=o['cam']; q=Matrix(o['R'].tolist()).to_quaternion()
    if prev is not None and q.dot(prev)<0: q.negate()
    co.rotation_quaternion=q; cd.lens=float(o['lens']); co.keyframe_insert('location',frame=f); co.keyframe_insert('rotation_quaternion',frame=f); cd.keyframe_insert('lens',frame=f); return q
for n_ in('wheel','wheelbase'): bpy.data.objects[n_].location.x=-49
P0,D0=C['rocket'][0],C['rdir'][0]; rk=rocket(); props(P0,D0); rk.rotation_mode='QUATERNION'
o0=at(0); iq=frame(D0).transposed(); vc=iq@(Vector(o0['cam'])-Vector(P0)); ROT0=math.atan2(vc.y,vc.x)+pi/2   # une face de l'étiquette vers la caméra
def rkey(f,prev=None):
    b=f/FPS/BT; o=at(b); sp=max(0,b-2.3)*BT*2*pi*.9; q=(frame(o['rdir']).to_4x4()@Matrix.Rotation(ROT0+sp,4,'Z')).to_quaternion()
    if prev is not None and q.dot(prev)<0: q.negate()
    rk.location=o['rocket']; rk.rotation_quaternion=q; rk.keyframe_insert('location',frame=f); rk.keyframe_insert('rotation_quaternion',frame=f); return q
qa=qb=None
for f in sorted({g+d for g in frames for d in (-1,0,1)}): qa=camkey(f,qa); qb=rkey(f,qb)
for ob in (co,rk,cd):
    for fc in (ob.animation_data.action.fcurves if hasattr(ob.animation_data.action,'fcurves') else [x for l in ob.animation_data.action.layers for st in l.strips for cb in st.channelbags for x in cb.fcurves]):
        for k in fc.keyframe_points: k.interpolation='LINEAR'
FC=fuse_curve(P0,D0); fuse=None; np.save(W+'/b3d/fuse.npy',np.array([tuple(p) for p in FC]))
exec(open(W+'/b3d/titles.py').read())
# lumières du premier plan
key=light('AREA',(14.2,-7.6,4.4),80,(1,.80,.60),name='key',size=1.0,target=tuple(P0)); rim=light('AREA',(5.2,.5,4.2),120,(.42,.58,1),name='rim',size=1.6,target=tuple(P0)); lan=light('POINT',(10.52,-3.02,1.18),16,(1,.52,.18),.05,name='lan')
lt=append(f'{W}/ph/mod/street_lamp_01/street_lamp_01.blend') if False else None
lm_=MB(); flat('l_iron',(.03,.03,.03),.35,.8,False); emit('l_glow',38,(1,.50,.17),False); lm_.cyl(10.52,-3.02,.80,.86,.085,.085,24,'l_iron'); lm_.cyl(10.52,-3.02,.86,1.12,.05,.05,20,'l_glow'); lm_.lathe(10.52,-3.02,[(.10,1.12),(.07,1.18),(.03,1.22),(.0,1.24)],24,'l_iron')
for i in range(4): a_=pi/4+i*pi/2; lm_.cyl(10.52+.078*math.cos(a_),-3.02+.078*math.sin(a_),.86,1.13,.006,.006,6,'l_iron')
lm_.obj('lantern')
lc=bpy.data.collections.new('fusee')
for n_ in ('rocket','props','bag'): lc.objects.link(bpy.data.objects[n_])
for l_ in (key,rim): l_.light_linking.receiver_collection=lc
# croissant de lune
def moon(az,el,D,r):
    d_=Vector((math.sin(math.radians(az))*math.cos(math.radians(el)),math.cos(math.radians(az))*math.cos(math.radians(el)),math.sin(math.radians(el)))); emit('lune',2.6,(1,.90,.70),False); N=48; pts=[(math.cos(a_),math.sin(a_)) for a_ in [math.radians(-62+k*(360-2*(-62+90)+0-0)/N) if False else 0 for k in range(1)]]
    o_=[(math.cos(math.radians(50+260*k/N)),math.sin(math.radians(50+260*k/N))) for k in range(N+1)]; p0,p1=o_[-1],o_[0]; cx_=.46; R_=math.hypot(p1[0]-cx_,p1[1]); a0=math.atan2(p0[1],p0[0]-cx_); a1=math.atan2(p1[1],p1[0]-cx_); a0+=2*pi if a0<0 else 0
    in_=[(cx_+R_*math.cos(a0+(a1-a0)*k/N),R_*math.sin(a0+(a1-a0)*k/N)) for k in range(N+1)]; b_=MB(); v=[(x,y,0) for x,y in o_]+[(x,y,0) for x,y in in_[::-1]]; b_.add(v,[(k,k+1,N+1+k+1,N+1+k) for k in range(N)],'lune'); q=b_.obj('lune'); q.location=d_*D; q.scale=(r,)*3; q.rotation_mode='QUATERNION'; q.rotation_quaternion=(-d_).to_track_quat('Z','Y')@Matrix.Rotation(math.radians(-28),4,'Z').to_quaternion(); return q
fl=light('POINT',tuple(P0),0,(1,.55,.20),.05,name='fuse'); jet=light('POINT',tuple(P0),0,(1,.56,.22),.12,name='jet'); FL=[light('POINT',(0,166,142),0,(1,1,1),7.0,name=f'fw{i}') for i in range(3)]
emit('spark',1.0,(1,1,1)); m=bpy.data.materials['spark']; nt=m.node_tree; nt.nodes.clear(); g=NT(nt); g.out(g.n('ShaderNodeEmission',i={'Color':g.attr('scol').outputs[0],'Strength':1.0}).outputs[0]); m.cycles.emission_sampling='NONE'
s.cycles_curves.shape='RIBBONS'
fm,nt=newmat('flame'); g=NT(nt); lw=g.n('ShaderNodeLayerWeight',i={0:.5}).outputs[1]; zz=g.n('ShaderNodeSeparateXYZ',i={0:g.n('ShaderNodeTexCoord').outputs['Object']}).outputs[2]; k=g.m('MULTIPLY',g.m('POWER',g.m('SUBTRACT',1.0,lw),1.6),1.0); mx=g.mixc((1,.36,.06),(1,.86,.60),g.m('SMOOTH_MIN' if False else 'MAXIMUM',g.m('ADD',1.0,g.m('MULTIPLY',zz,1.3)),0.0),'MIX')
g.out(g.n('ShaderNodeMixShader',i={0:k,1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:g.n('ShaderNodeEmission',i={'Color':mx,'Strength':20.}).outputs[0]}).outputs[0]); fm.cycles.emission_sampling='NONE'
fb=MB(); fb.lathe(0,0,[(0,.02),(.05,0),(.085,-.10),(.080,-.25),(.055,-.55),(.022,-.90),(0,-1.15)],24,'flame'); flame=fb.obj('flameobj'); flame.rotation_mode='QUATERNION'
SHOW=fw.showA(); TR_=fw.trails(C,_C)
def segs_to_curves(S,scale=1.0,vis=False):
    old=bpy.data.objects.get('sparks')
    if old: d=old.data; bpy.data.objects.remove(old); bpy.data.hair_curves.remove(d)
    if S is None: return
    p0,p1,col,wd=S; n=len(p0); hc=bpy.data.hair_curves.new('sparks'); hc.add_curves([2]*n); P=np.empty((2*n,3),np.float32); P[0::2]=p0; P[1::2]=p1+(np.linalg.norm(p1-p0,axis=1)<1e-4)[:,None]*np.array([0,0,.02]); hc.attributes['position'].data.foreach_set('vector',P.ravel())
    d=np.linalg.norm(p0-np.array(co.location),axis=1); r=np.clip(d*.0011,.004,.16)*wd*scale; R=np.repeat(r,2).astype(np.float32); at_=hc.attributes.get('radius') or hc.attributes.new('radius','FLOAT','POINT'); at_.data.foreach_set('value',R)
    q=np.ones((2*n,4),np.float32); q[:,:3]=np.repeat(col,2,0)*22; hc.attributes.new('scol','FLOAT_COLOR','POINT').data.foreach_set('color',q.ravel()); hc.materials.append(m); o=bpy.data.objects.new('sparks',hc); s.collection.objects.link(o); o.visible_camera=vis; o.visible_shadow=False; o.visible_diffuse=False
rng=lambda f,k:np.random.default_rng(f*13+k).random()
for f in frames:
    t0=time.time(); t=f/FPS; b=t/BT; s.frame_set(f); bpy.data.materials['water'].node_tree.nodes['T'].outputs[0].default_value=t+3
    o=at(b); d=o['rdir']; noz=o['rocket']-d*.45
    cd.dof.use_dof=b<3.0; cd.dof.focus_distance=max(.5,float(np.linalg.norm(P0-o['cam'])-.25)); cd.dof.aperture_fstop=.42+6*max(0,b-2.2)**2
    fo=max(0,min(1,(3.4-b)/.9)); key.data.energy=330*fo; rim.data.energy=150*fo; lan.data.energy=16*(.85+.3*rng(f,1)); key.hide_render=rim.hide_render=bool(fo<=0); lan.hide_render=bool(b>4.5)
    titles(b,f)
    # mèche
    u=min(1,max(0,b/2.02)); i=int((1-u)*(len(FC)-1)); sp=FC[i]
    if fuse: q=fuse.data; bpy.data.objects.remove(fuse); bpy.data.meshes.remove(q); fuse=None
    if i>1 and b<2.05: fuse=tube('fuse',FC[:i+1],.0085,'r_cord'); fl.location=sp+Vector((0,0,.06)); fl.data.energy=9*(.6+.8*rng(f,2)); fl.hide_render=False
    else: fl.hide_render=True
    ig=min(1,max(0,(b-2.0)/.12))*min(1,max(0,(9.98-b)/.3)); jet.location=noz-d*.35; jet.data.energy=(620+980*min(1,max(0,b-2.3)))*ig*(.75+.5*rng(f,3)); jet.hide_render=flame.hide_render=bool(ig<=0); rk.hide_render=bool(b>=9.98)
    flame.location=noz; flame.rotation_quaternion=frame(d).to_quaternion(); k=(.75+.5*rng(f,4))*ig; flame.scale=(k**.5,k**.5,k*(1.35 if b>2.4 else .8))
    # bouquets : les 3 plus lumineux éclairent la ville
    L=sorted(((B.light(t)*(.42 if B.t0<10.1*BT else 1),B) for B in SHOW),key=lambda x:-x[0])[:3]
    for l,(e,B) in zip(FL,L): l.data.energy=e*2.6e5*(B.R/40)**1.3; l.hide_render=bool(e<.02); l.location=B.c; cc=np.minimum(B.col.mean(0)*.75+.25,1); l.data.color=tuple(cc/cc.max())
    S=fx.merge([B.segs(t) for B in SHOW]+[T.segs(t) for T in TR_]); segs_to_curves(S)
    s.render.filepath=f'{out}/{f:05d}.exr'; bpy.ops.render.render(write_still=True); print('IMG',f,round(b,2),round(time.time()-t0,1),'s',flush=True)
