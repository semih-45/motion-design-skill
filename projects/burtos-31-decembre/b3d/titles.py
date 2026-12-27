
# ---- titres 3D posés dans la ville
FONT=bpy.data.fonts.load(W+'/fonts/LuckiestGuy-Regular.ttf')
def tmat(name,face=(.010,.009,.010),rim=(1,.60,.13),glow=.13,fr=.16):
    m,nt=newmat(name); g=NT(nt); n=g.n('ShaderNodeSeparateXYZ',i={0:g.n('ShaderNodeTexCoord').outputs['Normal']}).outputs[2]; k=g.m('GREATER_THAN',n,.97)
    a=g.n('ShaderNodeBsdfPrincipled',i={'Base Color':(*face,1),'Roughness':fr,'Coat Weight':1.0,'Coat Roughness':.04}).outputs[0]; b_=g.n('ShaderNodeBsdfPrincipled',i={'Base Color':(*rim,1),'Roughness':.24,'Metallic':1.0,'Emission Color':(1,.42,.05,1),'Emission Strength':glow}).outputs[0]
    g.out(g.n('ShaderNodeMixShader',i={0:k,1:b_,2:a}).outputs[0]); m.cycles.emission_sampling='NONE'; return m
tmat('t_noir'); tmat('t_or',face=(1,.55,.06),rim=(.02,.015,.012),glow=.0); emit('neon',4.6,(1,.58,.17),False)
def glyph(txt,size,depth,mat='t_noir',bev=.028,neon=.013):
    """lettre(s) 3D : objet vide parent + volume + filet lumineux ; origine = centre bas"""
    e=bpy.data.objects.new('T_'+txt,None); s.collection.objects.link(e)
    def mk(fill,ext,bv,mt,z):
        c_=bpy.data.curves.new('t','FONT'); c_.body=txt; c_.font=FONT; c_.size=1; c_.align_x='CENTER'; c_.fill_mode=fill; c_.extrude=ext; c_.bevel_depth=bv; c_.bevel_resolution=3; c_.resolution_u=10; ob=bpy.data.objects.new('tmp',c_); s.collection.objects.link(ob); bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(ob.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(ob); me.materials.clear(); me.materials.append(MATS[mt]); o_=bpy.data.objects.new('t_'+txt,me); s.collection.objects.link(o_); o_.parent=e; o_.location=(0,0,z); return o_
    v=mk('BOTH',depth/2,bev,mat,0); n=mk('NONE',0,neon,'neon',depth/2+bev*1.02) if neon else None
    e.scale=(size,)*3; e.rotation_mode='XYZ'; e.rotation_euler=(pi/2,0,0); e['w']=v.dimensions.x/1.0; return e
def spring(x,f=2.1,d=4.2): return 0.0 if x<=0 else 1-math.exp(-d*x)*math.cos(2*pi*f*x)
def ease(x): x=min(1,max(0,x)); return x*x*(3-2*x)
T31=glyph('31',86,.30,bev=.030,neon=.012); TLE=glyph('LE',19,.26); DEC=[glyph(ch,19.5,.42,neon=.014) for ch in 'DÉCEMBRE']
def gw(e): X_=[v.co.x for ob in e.children for v in ob.data.vertices]; return (max(X_)-min(X_))*e.scale[0]
wd_=[gw(e) for e in DEC]; gap=-.35; tot=sum(wd_)+gap*7; xx=-tot/2; DX=[]
for w_ in wd_: DX.append(xx+w_/2); xx+=w_+gap
print('largeur DECEMBRE',round(tot,1),'31',round(gw(T31),1))
for n_ in ('t_noir','t_or','neon'):
    nt_=MATS[n_].node_tree; a_=nt_.nodes.new('ShaderNodeOutputAOV'); a_.aov_name='txt'; a_.inputs[1].default_value=1.0
def hide(e,h):
    for o_ in e.children: o_.hide_render=bool(h)
def titles(b,f):
    global KEYED
    for g_,q in ((f-1,b-1/FPS/BT),(f,b),(f+1,b+1/FPS/BT)):
        k=spring((q-10.10)*BT,1.7,4.6); p=min(1,max(0,(q-10.1)/.55)); p=1-(1-p)**3; T31.location=(0,166+11*p,142+(72-142)*p); z=max(.001,k*86); T31.scale=(z,z,z); T31.rotation_euler=(pi/2+math.radians(-6),0,math.radians(200*(1-p)**1.5+7*math.sin((q-11)*.9)*ease((q-11)/1.2)))
        k=spring((q-11.0)*BT,2.2,6); z=max(.001,19*k); TLE.scale=(z,z,z); TLE.location=(-33,171,137+1.2*math.sin(q*1.1)); TLE.rotation_euler=(pi/2,0,math.radians(10))
        for i,e in enumerate(DEC):
            t_=(q-11.25-i*.125)*BT; k=spring(t_,1.9,5.0); e.location=(DX[i],158.5,-17+17.6*k); e.rotation_euler=(pi/2+math.radians(-38*(1-min(1,max(0,k)))),0,0)
        for e in (T31,TLE,*DEC): e.keyframe_insert('location',frame=g_); e.keyframe_insert('scale',frame=g_); e.keyframe_insert('rotation_euler',frame=g_)
    hide(T31,b<10.1); hide(TLE,b<11.0)
    for i,e in enumerate(DEC): hide(e,b<11.2+i*.125)
    s.frame_set(f)
