"""54-60 : lever du soleil sur la cale du début ; le soleil est le logo ; 3 burgers ; toutes les infos"""
exec(open('/work/burtos/b3d/base.py').read())
from prod import *
import fxI
from fxI import DIR,RIG,CE,DL,RL,POS,LAND
def V3(p): return Vector([float(q) for q in p])
# ---- logo-soleil
im=bpy.data.images.load(W3+'tx/logo_disc.png'); m,nt=newmat('logos'); g=NT(nt); t_=g.n('ShaderNodeTexImage',image=im,extension='CLIP',i={'Vector':g.n('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); g.out(g.n('ShaderNodeMixShader',i={0:t_.outputs[1],1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:g.n('ShaderNodeEmission',i={'Color':t_.outputs[0],'Strength':1.30}).outputs[0]}).outputs[0]); m.cycles.emission_sampling='NONE'
me=bpy.data.meshes.new('logo'); me.from_pydata([(-1,0,-1),(1,0,-1),(1,0,1),(-1,0,1)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
for i,p in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=p
me.materials.append(m); LOGO=bpy.data.objects.new('logo',me); s.collection.objects.link(LOGO); LOGO.visible_shadow=False
# ---- trois burgers sur la cale
COL=bpy.data.collections.new('trio'); s.collection.children.link(COL); PR=[]
for n_,w_ in (('mac10',.86),('burtos',.84),('bigstates',.74)):
    e=product(n_,emi=.20); e['w']=w_
    if n_=='bigstates':
        S=stack(1); L=sorted(e.children,key=lambda c_:c_['z0'])
        for o_,(q,z,t,a_) in zip(L,S): o_.location=(0,0,a_)
    for q in e.children: COL.objects.link(q)
    PR.append(e)
m,nt=newmat('omb'); g=NT(nt); X=g.n('ShaderNodeSeparateXYZ',i={0:g.n('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); r_=g.m('SQRT',g.m('ADD',g.m('MULTIPLY',X.outputs[0],X.outputs[0]),g.m('MULTIPLY',X.outputs[1],X.outputs[1]))); k_=g.m('MULTIPLY',g.n('ShaderNodeMapRange',interpolation_type='SMOOTHERSTEP',i={0:r_,1:.30,2:1.0,3:.90,4:0.}).outputs[0],g.n('ShaderNodeSeparateColor',i={0:g.n('ShaderNodeObjectInfo').outputs['Color']}).outputs[0]); t_=g.m('SUBTRACT',1,k_); g.out(g.n('ShaderNodeBsdfTransparent',i={0:g.n('ShaderNodeCombineColor',i={0:t_,1:t_,2:t_}).outputs[0]}).outputs[0]); OM=[]
for i,p in enumerate(POS):
    me=bpy.data.meshes.new('om'); me.from_pydata([(-1,-.72,0),(1,-.72,0),(1,.72,0),(-1,.72,0)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
    for j,q in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): uv.data[j].uv=q
    me.materials.append(m); o=bpy.data.objects.new('om',me); s.collection.objects.link(o); o.location=(p[0],p[1],.812+.002*i); o.rotation_euler=(0,0,-fxI.AZL); o.scale=(.62*PR[i]['w']/.8,)*3; o.visible_shadow=False; OM.append(o)
# ---- infos
for q in MATS['t_noir'].node_tree.nodes:                 # à l'aube, la face noire ne doit pas refléter le ciel clair
    if q.type=='BSDF_PRINCIPLED' and max(q.inputs['Base Color'].default_value[:3])<.05: q.inputs['Coat Weight'].default_value=.06; q.inputs['Specular IOR Level'].default_value=.10; q.inputs['Roughness'].default_value=.5
TA=-fxI.AZL; TC=CE+DIR*15.6
def ln(t,w_,mx,z,t0,**k): e=glyph(t,1,**k); e['q']=min(mx,w_/e['w']); e['z']=z; e['t0']=t0; return e
TX=[ln('31 DÉCEMBRE',11.0,2.4,4.20,54.5,neon=.016),ln('DE 18H AU LEVER DU SOLEIL',11.2,1.6,3.02,55.25,mat='t_jaune',neon=0,bev=.03),ln('00 00 00 00 00',10.2,2.2,1.55,56.0,mat='t_blanc',neon=0,bev=.03),ln('LIVRAISON · ORLÉANS ET ALENTOURS',10.4,1.0,.74,56.5,mat='t_jaune',neon=0,bev=.03)]
c1=V3(CE+DIR*3.6)+Vector((0,0,1.2)); P=lambda f_,r,z: tuple(V3(CE+DIR*f_+RIG*r)+Vector((0,0,z)))
K_=[light('AREA',P(.2,-2.4,3.6),95,(1,.86,.68),name='key',size=1.6,target=c1),light('AREA',P(7.6,-.6,3.4),260,(1,.62,.22),name='sol',size=1.8,target=c1),light('AREA',P(6.2,3.6,2.4),170,(1,.50,.28),name='rim',size=1.4,target=c1),light('AREA',P(.8,2.4,1.6),34,(1,.80,.66),name='fill',size=1.8,target=c1)]
for l_ in K_: l_.light_linking.receiver_collection=COL
SHOW=fxI.show()
for q_ in SHOW:                       # reflet discret des étincelles sur les pavés mouillés
    if q_.kind=='o': q_.br=q_.br*.30
def pose(b,g_):
    o=at(b); p=fxI.center(b,o['cam']); pu=1+.035*sum(math.exp(-(b-t)/.16) for t in (56,57,58,59) if b>=t); dv=np.asarray(p)-o['cam']; ct=float(dv@(-o['R'][:,2])/np.linalg.norm(dv)); key(LOGO,g_,V3(p),(math.radians(fxI.el(b)),0,-fxI.AZL),(RL*pu,RL*pu,RL*pu*ct))
    for i,(e,q,t0) in enumerate(zip(PR,POS,LAND)):
        u=b-t0; v=max(0,-u)/.30; dz=2.6*min(1,v)**2 if u<0 else 0; h_=max(0,u); sq=1-.14*math.exp(-h_*8)*math.sin(h_*24) if u>0 else 1.05; hop=0
        for tb in (57,58,59): w_=(b-tb)/.34; hop+=.10*4*w_*(1-w_)*(0<w_<1)
        key(e,g_,(q[0],q[1],.80+dz+hop*(i!=2)*.6+hop*(i==2)),(0,0,TA+math.radians((-16,14,0)[i]+26*min(1,v)*(1 if i%2 else -1)+5*math.sin((b-54)*1.3+i))),(e['w']*(2-sq)**.5,e['w']*(2-sq)**.5,e['w']*sq)); OM[i]['h']=dz+hop
    for e in TX:
        k=spring((b-e['t0'])*BT,2.3,7.6); q=e['q']; cx_=e['cx']*q; key(e,g_,(TC[0]-cx_*math.cos(TA),TC[1]-cx_*math.sin(TA),e['z']+.03*math.sin(b*1.7+e['z'])),(pi/2+math.radians(2-70*(1-min(1,max(0,k)))),0,TA),q*max(.001,k))
def after(b,f,t):
    city(1.0,fxI.K(b))
    for i,e in enumerate(PR): on=b>LAND[i]-.32; vis(e,on); OM[i].hide_render=not on; k=math.exp(-OM[i]['h']/.35); OM[i].color=(k,k,k,1)
    for e in TX: vis(e,b>e['t0'])
    fireworks(SHOW,(),t,gain=.35)
run(pose,after)
