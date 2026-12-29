"""38-50 : l'écran géant devant la cathédrale, les 2 véhicules en sortent, panne, puis le 3e caché sous sa bâche"""
exec(open('/work/burtos/b3d/base.py').read())
import fxF,bmesh
from fxF import VAN,P207,CAR,GERB,ZS
v_=vl.aovs.add(); v_.name='led'; v_.type='VALUE'
for o in bpy.data.objects:
    if o.name.startswith('toue') : o.hide_render=True
# les guirlandes qui passeraient devant l'écran
me=bpy.data.objects['garlands'].data; bm=bmesh.new(); bm.from_mesh(me); dl=[f for f in bm.faces if (lambda c_:abs(c_.x)<13.5 and 182.5<c_.y<221.5 and c_.z>8.9)(f.calc_center_median())]; bmesh.ops.delete(bm,geom=dl,context='FACES'); bm.to_mesh(me); bm.free()
# ---- écran LED
LW,LH,LZ,LY=13.5,24.0,5.9,200.0; LEDG=.95; m,nt=newmat('led'); g=NT(nt); LIM=bpy.data.images.load(W+'/car/led/00650.png'); ti=g.n('ShaderNodeTexImage',image=LIM,extension='EXTEND',i={'Vector':g.n('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); g.out(g.n('ShaderNodeEmission',i={'Color':ti.outputs[0],'Strength':LEDG}).outputs[0]); a_=nt.nodes.new('ShaderNodeOutputAOV'); a_.aov_name='led'; a_.inputs[1].default_value=1.0; m.cycles.emission_sampling='NONE'
me=bpy.data.meshes.new('led'); me.from_pydata([(-LW/2,LY,LZ),(LW/2,LY,LZ),(LW/2,LY,LZ+LH),(-LW/2,LY,LZ+LH)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
for i,p in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=p
me.materials.append(m); led=bpy.data.objects.new('led',me); s.collection.objects.link(led)
flat('cadre',(.012,.012,.014),.28,.6,False); flat('tube',(.10,.10,.11),.30,1,False); flat('scene',(.016,.014,.018),.16,0,False,coat=1.); emit('ringn',5.0,(1,.52,.12),False); emit('ringv',4.0,(.62,.16,1),False)
b_=MB(); q=.28; X0,X1,Z0,Z1=-LW/2,LW/2,LZ,LZ+LH
for x0,z0,x1,z1 in ((X0-q,Z0-q,X1+q,Z0),(X0-q,Z1,X1+q,Z1+q),(X0-q,Z0,X0,Z1),(X1,Z0,X1+q,Z1)): b_.box(x0,LY-.10,z0,x1,LY+.55,z1,'cadre')
b_.box(X0-q,LY+.03,Z0-q,X1+q,LY+.5,Z1+q,'cadre'); b_.box(X0-.7,LY-1.3,ZS,X1+.7,LY+1.6,Z0-q,'scene'); b_.box(X0-.7,LY-1.33,Z0-q-.10,X1+.7,LY-1.30,Z0-q-.04,'ringn')
def tube(p,q_,r=.045,n=8,mat='tube'):
    p,q_=np.array(p,float),np.array(q_,float); d=q_-p; L=np.linalg.norm(d); d/=L; u=np.cross(d,[0,0,1.] if abs(d[2])<.9 else [1.,0,0]); u/=np.linalg.norm(u); w_=np.cross(d,u); vs=[tuple(c_+r*(math.cos(2*pi*i/n)*u+math.sin(2*pi*i/n)*w_)) for c_ in (p,q_) for i in range(n)]; b_.add(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,(1,1,1),True)
for sx in (-1,1):                                        # tours d'échafaudage
    x0=sx*(X1+q+.25); x1=x0+sx*.9
    for x in (x0,x1):
        for y in (LY-.1,LY+.9): tube((x,y,ZS),(x,y,Z1+.9),.055)
    for k in range(13):
        z=ZS+k*2.0; tube((x0,LY-.1,z),(x1,LY-.1,z)); tube((x0,LY+.9,z),(x1,LY+.9,z)); tube((x0,LY-.1,z),(x0,LY+.9,z)); tube((x1,LY-.1,z),(x1,LY+.9,z))
        if k<12: tube((x0,LY-.1,z),(x1,LY-.1,z+2),.03); tube((x1,LY-.1,z),(x1,LY+.9,z+2),.03)
b_.obj('ecran')
# ---- véhicules 3D (tes photos projetées sur le volume)
CARS=bpy.data.collections.new('vehicules'); s.collection.children.link(CARS)
def vehic(n,width):
    P,fa,z=raw(n,n,None); w_=np.ptp(P[:,0]); P=P/w_; P[:,0]-=(P[:,0].max()+P[:,0].min())/2; P[:,1]-=(P[:,1].max()+P[:,1].min())/2; P[:,2]-=np.percentile(P[:,2],.15); mt=food_mat(n,.07)
    for q in mt.node_tree.nodes:
        if q.type=='BSDF_PRINCIPLED': q.inputs['Coat Weight'].default_value=.6; q.inputs['Coat Roughness'].default_value=.10; q.inputs['Roughness'].default_value=.42
    o=mk(P.astype(np.float32),fa,z,n,mt); CARS.objects.link(o); o['w']=width; return o
def ombre(low,name):
    '''ombre de contact : plan qui assombrit le sol, ellipse calée sur l'empreinte (analyse en composantes principales)'''
    c_=low.mean(0); u,sv,vt=np.linalg.svd(low-c_,full_matrices=False); q=(low-c_)@vt.T; m0,m1=np.percentile(q,1,0),np.percentile(q,99,0); mid=(m0+m1)/2; hf=(m1-m0)/2*np.array([1.30,1.55]); pts=[mid+hf*np.array(k) for k in ((-1,-1),(1,-1),(1,1),(-1,1))]; W_=[tuple((c_+p@vt).tolist())+(0,) for p in pts]; me=bpy.data.meshes.new(name); me.from_pydata(W_,[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
    for i,p in enumerate(((-1,-1),(1,-1),(1,1),(-1,1))): uv.data[i].uv=p
    if 'omb' not in MATS:
        m,nt=newmat('omb'); g=NT(nt); X=g.n('ShaderNodeSeparateXYZ',i={0:g.n('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); r_=g.m('POWER',g.m('ADD',g.m('POWER',g.m('ABSOLUTE',X.outputs[0]),3.2),g.m('POWER',g.m('ABSOLUTE',X.outputs[1]),3.2)),.3125); k_=g.n('ShaderNodeMapRange',interpolation_type='SMOOTHERSTEP',i={0:r_,1:.42,2:1.0,3:.93,4:0.}).outputs[0]; k_=g.m('MULTIPLY',k_,g.n('ShaderNodeSeparateColor',i={0:g.n('ShaderNodeObjectInfo').outputs['Color']}).outputs[0]); t_=g.m('SUBTRACT',1,k_); g.out(g.n('ShaderNodeBsdfTransparent',i={0:g.n('ShaderNodeCombineColor',i={0:t_,1:t_,2:t_}).outputs[0]}).outputs[0])
    me.materials.append(MATS['omb']); o=bpy.data.objects.new(name,me); s.collection.objects.link(o); o.visible_shadow=False; return o
def low(o): v=np.array([q.co[:] for q in o.data.vertices]); return v[v[:,2]<.16*v[:,2].max()][:,:2]
V1=vehic('van',4.15); V2=vehic('p207',4.05)
def ring(r,t,mat,name): 
    k=MB(); k.lathe(0,0,[(r+t*math.cos(2*pi*j/8),t*math.sin(2*pi*j/8)) for j in range(9)],96,mat); return k.obj(name)
RG=[ring(1,.022,'ringn','rg1'),ring(1,.022,'ringv','rg2'),ring(1,.016,'ringn','rg3')]
# ---- la 3e, sous sa bâche
CC=bpy.data.collections.new('cachee'); s.collection.children.link(CC); E3=bpy.data.objects.new('E3',None); s.collection.objects.link(E3); K3=1.18
for o in append(W+'/ph/mod/covered_car/covered_car.blend'):
    if o.type!='MESH': continue
    s.collection.objects.link(o); CC.objects.link(o); o.parent=E3
    if o.name=='covered_car':
        src=o.data.materials[0]; mt=src.copy(); o.data.materials[0]=mt; nt=mt.node_tree; g=NT(nt); P_=next(q for q in nt.nodes if q.type=='BSDF_PRINCIPLED'); co_=g.n('ShaderNodeTexCoord').outputs['Object']; xyz=g.n('ShaderNodeSeparateXYZ',i={0:co_}); nx=g.n('ShaderNodeSeparateXYZ',i={0:g.n('ShaderNodeTexCoord').outputs['Normal']}).outputs[0]
        S_=.98; cy_,cz_=.10,.70; u_=g.m('MULTIPLY_ADD',xyz.outputs[1],-1/S_,cy_/S_+.5); vv=g.m('MULTIPLY_ADD',xyz.outputs[2],1/S_,.5-cz_/S_); im=bpy.data.images.load(W3+'tx/logo_disc.png'); tx=g.n('ShaderNodeTexImage',image=im,extension='CLIP',i={'Vector':g.n('ShaderNodeCombineXYZ',i={0:u_,1:vv}).outputs[0]}); mk_=g.m('MULTIPLY',tx.outputs[1],g.m('LESS_THAN',nx,-.25))
        bc=P_.inputs['Base Color']; old=bc.links[0].from_socket if bc.is_linked else None; base_=g.n('ShaderNodeHueSaturation',i={'Color':old,'Saturation':.55,'Value':1.5}).outputs[0] if old else (.03,.03,.035,1); nt.links.new(g.mixc(base_,tx.outputs[0],mk_,'MIX'),bc); P_.inputs['Roughness'].default_value=.55
        for l_ in list(P_.inputs['Roughness'].links): nt.links.remove(l_)
        hv=nt.nodes.new('ShaderNodeValue'); hv.name='HL'; hv.outputs[0].default_value=0; gs=None
        for sx in (-1,1):
            d2=None
            for ax,c0,r in ((0,sx*.56,.23),(1,-2.02,.40),(2,.60,.17)): t_=g.m('POWER',g.m('DIVIDE',g.m('SUBTRACT',xyz.outputs[ax],c0),r),2); d2=t_ if d2 is None else g.m('ADD',d2,t_)
            e_=g.m('EXPONENT',g.m('MULTIPLY',d2,-1)); gs=e_ if gs is None else g.m('ADD',gs,e_)
        nt.links.new(g.m('MULTIPLY',gs,hv.outputs[0]),P_.inputs['Emission Strength']); P_.inputs['Emission Color'].default_value=(1,.62,.22,1); mt.cycles.emission_sampling='NONE'; HL=hv
A3=math.radians(78); O1,O2=ombre(low(V1),'o1'),ombre(low(V2),'o2'); xx,yy=np.meshgrid(np.linspace(-.86,.86,12),np.linspace(-2.1,2.05,24)); O3=ombre(np.stack([xx.ravel(),yy.ravel()],1),'o3')
# ---- titres
CH=[]; az3=math.radians(25)                              # « BRRRR » puis « BRRR » : une lettre après l'autre
for r_,(mot,t0,sz,z0,dx) in enumerate(fxF.BRR):
    E=[glyph(q,1,.34,neon=.016) for q in mot]; x_=-(sum(e['w'] for e in E)+(len(E)-1)*fxF.BGAP)/2
    for j,e in enumerate(E): e['dx']=x_+e['w']/2; x_+=e['w']+fxF.BGAP; e['t0']=t0+j*fxF.BPAS; e['sz']=sz; e['z0']=z0; e['ox']=dx; e['n']=r_*10+j; CH.append(e)
# ---- lumières
def rig(L,col):
    for l_ in L: l_.light_linking.receiver_collection=col
    return L
c1=(.3,185.5,6.4); KEY=light('AREA',(-5.5,174.5,12.5),1350,(1,.88,.72),name='key',size=3.5,target=c1); K2=light('AREA',(7.5,176.5,8.0),620,(1,.55,.20),name='key2',size=2.5,target=c1); SCR=light('AREA',(0,199.0,15),2500,(1,1,1),name='scr',shape='RECTANGLE',size=12.5,size_y=17,target=(0,184,7)); RIM=light('AREA',(9.5,193,9),1500,(.62,.25,1),name='rim',size=2.5,target=c1); rig((KEY,K2,SCR,RIM),CARS)
c3=(*CAR,6.0); N1=light('AREA',(-9.5,229,11),900,(.34,.46,1),name='n1',size=3.,target=c3); N2=light('AREA',(5.5,229.5,8),520,(.40,.48,1),name='n2',size=2.,target=c3)
D1=light('AREA',(5.5,209.5,12.5),1500,(1,.84,.60),name='d1',size=3.,target=c3); D2=light('AREA',(-9,228,10),2600,(1,.46,.12),name='d2',size=2.6,target=c3); D3=light('AREA',(5.5,229.5,9),2200,(.62,.24,1),name='d3',size=2.4,target=c3); rig((N1,N2,D1,D2,D3),CC); SP=[]
for sx in (-1,1):
    f3=Vector((math.sin(A3),-math.cos(A3),0)); r3=Vector((math.cos(A3),math.sin(A3),0)); p=Vector((*CAR,ZS))+(f3*2.25+r3*sx*.56)*K3+Vector((0,0,.62*K3)); SP.append(light('SPOT',p,0,(1,.66,.28),.08,'ph%d'%sx,spot_size=math.radians(78),spot_blend=.8,target=p+f3*4-Vector((0,0,1.15))))
GL=[light('POINT',(x,y,ZS+1.9),0,(1,.60,.24),.5,'gerbe') for x,y in GERB]
SHOW=fxF.show(); TR=fxF.trails(); LUM=json.load(open(W+'/car/led/lum.json'))
def jump(b,t0,t1,P0,P1,h,yaw0,yaw1,big):
    """saut depuis l'écran puis rebonds en rythme -> position, rotation, échelles"""
    u=(b-t0)/(t1-t0); 
    if u<1: u_=max(0,u); p=[lerp(P0[i],P1[i],u_ if i<2 else u_**1.25) for i in range(3)]; p[2]+=h*4*u_*(1-u_); r=(math.radians(-16*(1-u_)),math.radians(10*math.sin(u_*pi)),math.radians(lerp(yaw0,yaw1,ease(u_)))); k=lerp(.30,1,ease(u_/.55)); return p,r,(k*.97,k*.97,k*1.06)
    v=(b-t1)*BT; sq=1-.17*math.exp(-v*9)*math.cos(v*30); z=0; r=[0,math.radians(3.0*math.exp(-v*6)*math.sin(v*26)),math.radians(yaw1)]
    for tb,hh in ((41.5,.42),(42.0,.30)):
        if tb>t1+.2: 
            q=(b-tb+.30)/.30
            if 0<q<1: z+=hh*4*q*(1-q); sq+=.05*math.sin(q*pi)
            elif q>=1: w_=(b-tb)*BT; sq-=.10*math.exp(-w_*10)*math.cos(w_*30)
    return [P1[0],P1[1],P1[2]+z],tuple(r),((2-sq)**.5,(2-sq)**.5,sq)
def pose(b,g_):
    p,r,k=jump(b,39.94,40.5,(-.3,199.3,13.0),(*VAN,ZS),3.4,-78,-6,1); key(V1,g_,p,r,tuple(V1['w']*q for q in k))
    p,r,k=jump(b,40.44,41.0,(.9,199.3,12.4),(*P207,ZS),3.4,-70,-14,1); key(V2,g_,p,r,tuple(V2['w']*q for q in k))
    for v_,o_ in ((V1,O1),(V2,O2)): key(o_,g_,(v_.location.x,v_.location.y,ZS+.014),(0,0,v_.rotation_euler.z),v_['w']); h_=max(0,v_.location.z-ZS); o_['h']=h_
    i=fxF.I(b)                                           # horloge d'origine pour tout ce qui suit la panne
    for o,t0,(x,y) in zip(RG,(40.5,41.0,48.0+fxF.DEC),(VAN,P207,CAR)): u=max(0,b-t0); key(o,g_,(x,y,ZS+.05),(0,0,0),(1.2+7.5*(1-math.exp(-u*2.6)),)*2+(1,))
    # la 3e : tremble puis bondit sur le drop
    z=0;ry=0
    for t0,h_,d_ in ((48.0,.62,.46),(48.5,.34,.40),(49.0,.42,.42),(49.5,.26,.38)):
        q=(i-t0)/d_
        if 0<q<1: z+=h_*4*q*(1-q); ry+=2.2*math.sin(q*pi)*(1 if t0 in(48.0,49.0) else -1)
    if 47.0<i<48: ry+=.9*math.sin(i*62)*(i-47); z+=.02*abs(math.sin(i*48))*(i-47)
    ga=fxF.gaz(i); ry+=.55*ga*math.sin(b*88)              # le moteur fait vibrer la carrosserie
    key(O3,g_,(*CAR,ZS+.014),(0,0,A3),K3); O3['h']=z
    key(E3,g_,(*CAR,ZS+z),(math.radians(ry*.5),math.radians(ry),A3),K3)
    for e in CH:                                         # chaque lettre claque puis tremble avec le régime du moteur
        k=spring((i-e['t0'])*BT,2.6,9.); n_=e['n']; tr=ga*.055; jx,jz,jr=tr*math.sin(b*97+n_*2.1),tr*math.sin(b*83+n_*3.7),ga*3.2*math.sin(b*91+n_*1.3); o_=e['ox']+e['sz']*(e['dx']-e['cx']*k)+jx
        key(e,g_,(CAR[0]+o_*math.cos(az3),CAR[1]-.25+o_*math.sin(az3),e['z0']+jz),(pi/2+math.radians(3),math.radians(jr),az3),e['sz']*max(.001,k))
def after(b,f,t):
    city(fxF.dim(b),0); i=fxF.I(b); p_=f'{W}/car/led/{min(max(f,649),818):05d}.png'
    if LIM.filepath!=p_: LIM.filepath=p_; LIM.reload()
    vis(V1,b>39.95); vis(V2,b>40.45); vis(RG[0],40.5<b<41.6); vis(RG[1],41.0<b<42.1); vis(RG[2],48.0<i<49.3); vis(E3,b>43.9); vis(O1,b>40.1); vis(O2,b>40.6); vis(O3,b>43.9)
    for o_ in (O1,O2,O3): k_=math.exp(-o_['h']/.9); o_.color=(k_,k_,k_,1)
    for e in CH: vis(e,i>e['t0'])
    k=1 if b<42 else 0; c_=LUM.get(str(min(max(f,649),818)),[0,0,0]); l_=max(c_)+1e-6; SCR.data.color=tuple(max(.02,q/l_) for q in c_); SCR.data.energy=5200*l_; SCR.hide_render=bool(i>46 or l_<.004)
    for l_ in (KEY,K2,RIM): l_.hide_render=not(39.9<b<42)
    N1.hide_render=N2.hide_render=not(43.9<i<48)
    for l_ in (D1,D2,D3): l_.hide_render=i<48
    h=float(fxF.heads(b)) if i>45.9 else 0.; HL.outputs[0].default_value=2.4*h
    for l_ in SP: l_.data.energy=520*h; l_.hide_render=bool(h<.01)
    for l_ in GL: l_.data.energy=230*min(1,max(0,(i-48)/.1))*(.85+.3*random.random()); l_.hide_render=i<48
    fireworks(SHOW,TR,t,gain=.7)
run(pose,after)
