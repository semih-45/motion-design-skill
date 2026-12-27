import bpy, math, random, os, sys
import numpy as np
from mathutils import Matrix, Vector
W='/work/burtos'
TEX=W+'/ph/tex/'
pi=math.pi
MATS={}          # nom -> matériau
# ------------------------------------------------------------------ accumulateur de maillage
class MB:
    def __init__(s): s.v=[]; s.f=[]; s.m=[]; s.c=[]; s.names=[]; s.M=None; s.sm=[]
    def mi(s,n):
        if n not in s.names: s.names.append(n)
        return s.names.index(n)
    def add(s,vs,fs,mat,col=(1,1,1),smooth=False):
        o=len(s.v); M=s.M
        if M is None: s.v.extend(vs)
        else:
            a,b,c,d=M[0]; e,f,g,h=M[1]; i,j,k,l=M[2]
            s.v.extend([(a*x+b*y+c*z+d,e*x+f*y+g*z+h,i*x+j*y+k*z+l) for x,y,z in vs])
        m=s.mi(mat)
        for q in fs: s.f.append(tuple(o+i for i in q)); s.m.append(m); s.c.append(col); s.sm.append(smooth)
    def box(s,x0,y0,z0,x1,y1,z1,mat,col=(1,1,1),skip=''):
        vs=[(x0,y0,z0),(x1,y0,z0),(x1,y1,z0),(x0,y1,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        F={'b':(3,2,1,0),'t':(4,5,6,7),'f':(0,1,5,4),'r':(1,2,6,5),'k':(2,3,7,6),'l':(3,0,4,7)}
        s.add(vs,[q for k,q in F.items() if k not in skip],mat,col)
    def cyl(s,x,y,z0,z1,r0,r1,n,mat,col=(1,1,1),cap=True,smooth=True,ph=0):
        vs=[(x+r*math.cos(ph+2*pi*i/n),y+r*math.sin(ph+2*pi*i/n),z) for z,r in ((z0,r0),(z1,r1)) for i in range(n)]
        s.add(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,col,smooth)
        if cap:
            if r1>1e-4: s.add(vs[n:],[tuple(range(n))],mat,col)
    def lathe(s,x,y,prof,n,mat,col=(1,1,1),smooth=True):
        vs=[(x+r*math.cos(2*pi*i/n),y+r*math.sin(2*pi*i/n),z) for r,z in prof for i in range(n)]
        s.add(vs,[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(len(prof)-1) for i in range(n)],mat,col,smooth)
    def quad(s,a,b,c,d,mat,col=(1,1,1)): s.add([a,b,c,d],[(0,1,2,3)],mat,col)
    def poly(s,pts,mat,col=(1,1,1)): s.add(pts,[tuple(range(len(pts)))],mat,col)
    def extr(s,pts,y0,y1,mat,col=(1,1,1),front=True,back=False,smooth=False):   # polygone (x,z) extrudé suivant y
        n=len(pts); vs=[(x,y0,z) for x,z in pts]+[(x,y1,z) for x,z in pts]
        s.add(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,col,smooth)
        if front: s.add(vs[:n],[tuple(range(n))],mat,col)
        if back: s.add(vs[n:],[tuple(range(n))[::-1]],mat,col)
    def subdiv(s,L,mats=None):
        """découpe les grands quads pour pouvoir y stocker la lumière précalculée"""
        V=s.v; F=[];M_=[];C_=[];S_=[]; idx=None if mats is None else {s.names.index(m) for m in mats if m in s.names}
        for q,m,c,sm in zip(s.f,s.m,s.c,s.sm):
            if len(q)!=4 or (idx is not None and m not in idx): F.append(q);M_.append(m);C_.append(c);S_.append(sm); continue
            a,b,d,e=(V[i] for i in q); l=L((a[0]+d[0])/2,(a[1]+d[1])/2,(a[2]+d[2])/2) if callable(L) else L
            n1=max(1,math.ceil(max(math.dist(a,b),math.dist(e,d))/l)); n2=max(1,math.ceil(max(math.dist(b,d),math.dist(a,e))/l))
            if n1*n2==1: F.append(q);M_.append(m);C_.append(c);S_.append(sm); continue
            o=len(V)
            for j in range(n2+1):
                v=j/n2
                for i in range(n1+1): u=i/n1; V.append(tuple((a[k]*(1-u)+b[k]*u)*(1-v)+(e[k]*(1-u)+d[k]*u)*v for k in range(3)))
            for j in range(n2):
                for i in range(n1): t=o+j*(n1+1)+i; F.append((t,t+1,t+n1+2,t+n1+1));M_.append(m);C_.append(c);S_.append(sm)
        s.f,s.m,s.c,s.sm=F,M_,C_,S_; return s
    def obj(s,name,coll=None):
        me=bpy.data.meshes.new(name); me.from_pydata(s.v,[],s.f)
        for n in s.names: me.materials.append(MATS[n])
        me.polygons.foreach_set('material_index',s.m); me.polygons.foreach_set('use_smooth',s.sm)
        a=me.attributes.new('col','FLOAT_COLOR','FACE'); c=np.ones((len(s.c),4),np.float32); c[:,:3]=np.array([k[:3] for k in s.c],np.float32); a.data.foreach_set('color',c.ravel())
        me.update(); np_uv(me); o=bpy.data.objects.new(name,me); (coll or bpy.context.scene.collection).objects.link(o); return o
def np_uv(me):
    """UV en mètres, dans le plan de la face (u horizontal, v vers le haut de la pente)"""
    nl=len(me.loops); nf=len(me.polygons); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)
    no=np.empty(nf*3,np.float32); me.polygons.foreach_get('normal',no); no=no.reshape(-1,3); lt=np.empty(nf,np.int32); me.polygons.foreach_get('loop_total',lt); n=np.repeat(no,lt,0); p=co[vi]
    flat=np.abs(n[:,2])>.9; u=np.stack([-n[:,1],n[:,0],np.zeros(nl)],1); L=np.linalg.norm(u,axis=1,keepdims=True); u=np.where(flat[:,None],[1,0,0],u/np.maximum(L,1e-6)); v=np.where(flat[:,None],[0,1,0],np.cross(n,u))
    uv=np.stack([(p*u).sum(1),(p*v).sum(1)],1).astype(np.float32); l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',uv.ravel())
# ------------------------------------------------------------------ matériaux
def newmat(name):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; nt.nodes.clear(); MATS[name]=m; return m,nt
class NT:
    """petit raccourci pour écrire les graphes de nœuds"""
    def __init__(s,nt): s.nt=nt
    def n(s,t,**k):
        a=s.nt.nodes.new(t); inp=k.pop('i',{})
        for p,v in k.items(): setattr(a,p,v)
        for p,v in inp.items():
            if isinstance(v,bpy.types.NodeSocket): s.nt.links.new(v,a.inputs[p])
            else: a.inputs[p].default_value=v
        return a
    def m(s,op,a,b=None,c=None,clamp=False):
        i={0:a}
        if b is not None: i[1]=b
        if c is not None: i[2]=c
        return s.n('ShaderNodeMath',operation=op,use_clamp=clamp,i=i).outputs[0]
    def attr(s,n): return s.n('ShaderNodeAttribute',attribute_name=n)
    def img(s,path,nc=False,vec=None,proj='FLAT',ext='REPEAT'):
        im=bpy.data.images.load(path,check_existing=True)
        if nc: im.colorspace_settings.name='Non-Color'
        t=s.n('ShaderNodeTexImage',image=im,projection=proj,extension=ext)
        if proj=='BOX': t.projection_blend=.12
        if vec is not None: s.nt.links.new(vec,t.inputs[0])
        return t
    def mixc(s,a,b,f=1,t='MULTIPLY'):
        x=s.n('ShaderNodeMix',data_type='RGBA',blend_type=t); x.inputs[0].default_value=f if not isinstance(f,bpy.types.NodeSocket) else 0
        if isinstance(f,bpy.types.NodeSocket): s.nt.links.new(f,x.inputs[0])
        for k,v in ((6,a),(7,b)):
            if isinstance(v,bpy.types.NodeSocket): s.nt.links.new(v,x.inputs[k])
            else: x.inputs[k].default_value=(*v[:3],1)
        return x.outputs[2]
    def out(s,sh): s.n('ShaderNodeOutputMaterial',i={0:sh})
def texmat(name,tid,size,tint=(1,1,1),bump=.4,dist=.03,rmul=1,radd=0,metal=0,spec=.5,sat=1,val=1):
    m,nt=newmat(name); g=NT(nt); v=g.n('ShaderNodeUVMap',uv_map='uv').outputs[0]; v=g.n('ShaderNodeMapping',i={'Vector':v,'Scale':(1/size,)*3}).outputs[0]
    m['tex']=tid; m['size']=size; m['tint']=tint; m['sat']=sat; m['val']=val
    p=TEX+tid+'/'; d=g.img(p+'diff.jpg',vec=v,proj='FLAT').outputs[0]
    if sat!=1 or val!=1: d=g.n('ShaderNodeHueSaturation',i={'Color':d,'Saturation':sat,'Value':val}).outputs[0]
    d=g.mixc(g.mixc(d,tint),g.attr('col').outputs[0]); r=g.img(p+'rough.jpg',True,v,'FLAT').outputs[0]; h=g.img(p+'disp.'+('jpg' if os.path.exists(p+'disp.jpg') else 'png'),True,v,'FLAT').outputs[0]
    b=g.n('ShaderNodeBump',i={'Strength':bump,'Distance':dist,'Height':h}).outputs[0]
    g.out(g.n('ShaderNodeBsdfPrincipled',i={'Base Color':d,'Roughness':g.m('MULTIPLY_ADD',r,rmul,radd,clamp=True),'Normal':b,'Metallic':metal,'Specular IOR Level':spec}).outputs[0]); return m
def flat(name,col=(1,1,1),rough=.6,metal=0,useattr=True,spec=.5,coat=0):
    m,nt=newmat(name); g=NT(nt); c=g.mixc(g.attr('col').outputs[0],col) if useattr else (*col,1)
    g.out(g.n('ShaderNodeBsdfPrincipled',i={'Base Color':c,'Roughness':rough,'Metallic':metal,'Specular IOR Level':spec,'Coat Weight':coat}).outputs[0]); return m
def emit(name,strength=1,col=(1,1,1),useattr=True,vary=0,sample=False):
    m,nt=newmat(name); g=NT(nt); c=g.mixc(g.attr('col').outputs[0],col) if useattr else (*col,1); s=strength
    if vary:
        v=g.n('ShaderNodeTexCoord').outputs['Object']; n=g.n('ShaderNodeTexNoise',i={'Vector':v,'Scale':1.3,'Detail':2}).outputs[0]; s=g.m('MULTIPLY',g.m('MULTIPLY_ADD',n,2*vary,1-vary),strength)
    g.out(g.n('ShaderNodeEmission',i={'Color':c,'Strength':s}).outputs[0])
    if not sample: m.cycles.emission_sampling='NONE'
    return m
def light(kind,loc,energy,col=(1,.62,.3),radius=.25,name='L',**k):
    d=bpy.data.lights.new(name,kind); d.energy=energy; d.color=col
    if kind in('POINT','SPOT'): d.shadow_soft_size=radius
    for a,v in k.items():
        if a not in('rot','target'): setattr(d,a,v)
    o=bpy.data.objects.new(name,d); o.location=loc
    if 'target' in k: o.rotation_euler=(Vector(k['target'])-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    elif 'rot' in k: o.rotation_euler=k['rot']
    bpy.context.scene.collection.objects.link(o); return o
def append(path,names=None):
    with bpy.data.libraries.load(path,link=False) as (a,b): b.objects=[n for n in a.objects if names is None or n in names]
    return [o for o in b.objects if o]
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
def setup(w,h,spp,fps=30,exr=True,den=True,thr=.03,threads=0,bounces=4):
    s=bpy.context.scene; s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=thr; c.adaptive_min_samples=max(4,spp//4)
    c.use_denoising=den; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'
    try: c.denoising_quality='BALANCED'
    except Exception: pass
    c.max_bounces=bounces; c.diffuse_bounces=1; c.glossy_bounces=3; c.transmission_bounces=3; c.volume_bounces=0; c.transparent_max_bounces=8
    c.sample_clamp_indirect=4; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.blur_glossy=.5; c.light_sampling_threshold=.02
    r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.fps=fps; r.use_persistent_data=True; r.film_transparent=False
    if threads: r.threads_mode='FIXED'; r.threads=threads
    r.image_settings.file_format='OPEN_EXR' if exr else 'PNG'
    if exr: r.image_settings.color_depth='16'; r.image_settings.exr_codec='ZIP'
    s.view_settings.view_transform='Standard'
    return s
