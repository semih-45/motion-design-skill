"""50-54 : le téléphone géant sort de la Loire ; une question ? -> notre nouveau site ; le burger jaillit de l'écran"""
exec(open('/work/burtos/b3d/base.py').read())
import fxH
from fxH import SCW,SCH,BW,BH,BT_
v_=vl.aovs.add(); v_.name='led'; v_.type='VALUE'
for n_ in ('toue5',): bpy.data.objects[n_].hide_render=True
flat('coque',(1,.52,.08),.20,1,False); flat('verre',(.006,.006,.008),.06,0,False,coat=1.); flat('dos',(1,.50,.02),.24,0,False,coat=1.); flat('pilule',(1,.95,.86),.22,0,False,coat=1.); flat('noirb',(.012,.010,.010),.25,0,False,coat=1.); emit('ringn',5.0,(1,.52,.12),False)
TEL=bpy.data.collections.new('tel'); s.collection.children.link(TEL)
def link(o): TEL.objects.link(o); return o
# ---- écran (image par image, remplacé par la version nette au compositing)
m,nt=newmat('led'); g=NT(nt); LIM=bpy.data.images.load(W+'/tmp/site/00870.png'); ti=g.n('ShaderNodeTexImage',image=LIM,extension='EXTEND',i={'Vector':g.n('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); g.out(g.n('ShaderNodeEmission',i={'Color':ti.outputs[0],'Strength':.95}).outputs[0]); a_=nt.nodes.new('ShaderNodeOutputAOV'); a_.aov_name='led'; a_.inputs[1].default_value=1.0; m.cycles.emission_sampling='NONE'
def rr(w_,h_,r,n=10):
    """rectangle arrondi (x,z), sens trigo"""
    P=[]
    for cx_,cz_,a0 in ((w_/2-r,h_/2-r,0),(-w_/2+r,h_/2-r,90),(-w_/2+r,-h_/2+r,180),(w_/2-r,-h_/2+r,270)): P+=[(cx_+r*math.cos(math.radians(a0+90*i/n)),cz_+r*math.sin(math.radians(a0+90*i/n))) for i in range(n+1)]
    return P
TP=bpy.data.objects.new('TEL',None); s.collection.objects.link(TP)
b_=MB(); sec=[(-BT_/2,.11),(-BT_/2+.035,.045),(-BT_/2+.11,0),(BT_/2-.11,0),(BT_/2-.035,.045),(BT_/2,.11)]; R_=[[(x,y,z) for x,z in rr(BW-2*q,BH-2*q,.86-q)] for y,q in sec]; n_=len(R_[0])
for i in range(5): b_.add(R_[i]+R_[i+1],[(j,(j+1)%n_,n_+(j+1)%n_,n_+j) for j in range(n_)],'coque',(1,1,1),True)
b_.add(R_[0],[tuple(range(n_))],'verre'); b_.add(R_[5],[tuple(range(n_))[::-1]],'dos')
for z0,z1 in ((2.2,3.3),(.7,1.8)): b_.box(BW/2-.01,-.07,z0,BW/2+.05,.07,z1,'coque')
for zc in (4.35,3.05): b_.add([(1.55+.52*math.cos(2*pi*i/32),BT_/2+y,zc+.52*math.sin(2*pi*i/32)) for y in (0,.14) for i in range(32)],[(i,(i+1)%32,32+(i+1)%32,32+i) for i in range(32)]+[tuple(range(32,64))],'noirb')
o=link(b_.obj('coque')); o.parent=TP
pts=rr(SCW,SCH,.62); me=bpy.data.meshes.new('ecran'); me.from_pydata([(x,-BT_/2-.012,z) for x,z in pts],[],[tuple(range(len(pts)))]); uv=me.uv_layers.new(name='UVMap')
for li,(x,z) in enumerate(pts): uv.data[li].uv=(x/SCW+.5,z/SCH+.5)
me.materials.append(m); o=bpy.data.objects.new('ecran',me); s.collection.objects.link(o); o.parent=TP
# logo au dos
im=bpy.data.images.load(W3+'tx/logo_disc.png'); ml,nt=newmat('logod'); g=NT(nt); t_=g.n('ShaderNodeTexImage',image=im,extension='CLIP',i={'Vector':g.n('ShaderNodeUVMap',uv_map='UVMap').outputs[0]}); g.out(g.n('ShaderNodeMixShader',i={0:t_.outputs[1],1:g.n('ShaderNodeBsdfTransparent').outputs[0],2:g.n('ShaderNodeBsdfPrincipled',i={'Base Color':t_.outputs[0],'Roughness':.25,'Emission Color':t_.outputs[0],'Emission Strength':.15}).outputs[0]}).outputs[0])
me=bpy.data.meshes.new('ld'); q=1.75; me.from_pydata([(q,BT_/2+.01,-q-.9),(-q,BT_/2+.01,-q-.9),(-q,BT_/2+.01,q-.9),(q,BT_/2+.01,q-.9)],[],[(0,1,2,3)]); uv=me.uv_layers.new(name='UVMap')
for i,p in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=p
me.materials.append(ml); o=link(bpy.data.objects.new('ld',me)); s.collection.objects.link(o); o.parent=TP
# ---- barre de recherche + lettres tapées une à une (l'emplacement du lien)
BA=bpy.data.objects.new('BARRE',None); s.collection.objects.link(BA); b_=MB(); PWD,PH_,PD_=7.0,1.42,.34; sec=[(-PD_/2,.06),(-PD_/2+.06,0),(PD_/2-.06,0),(PD_/2,.06)]; R_=[[(x,y,z) for x,z in rr(PWD-2*q,PH_-2*q,PH_/2-q-.001,14)] for y,q in sec]; n_=len(R_[0])
for i in range(3): b_.add(R_[i]+R_[i+1],[(j,(j+1)%n_,n_+(j+1)%n_,n_+j) for j in range(n_)],'pilule',(1,1,1),True)
b_.add(R_[0],[tuple(range(n_))],'pilule'); b_.add(R_[3],[tuple(range(n_))[::-1]],'pilule')
lx,lz=PWD/2-.80,.05; rg=lambda r0,r1,y0:[(lx+r*math.cos(2*pi*i/40),y0,lz+.03+r*math.sin(2*pi*i/40)) for r in (r0,r1) for i in range(40)]
b_.add(rg(.25,.35,-PD_/2-.03),[(i,40+i,40+(i+1)%40,(i+1)%40) for i in range(40)],'noirb'); c_,s_=math.cos(-pi/4),math.sin(-pi/4); b_.add([(lx+c_*a-s_*d,-PD_/2-.03,lz+.03+s_*a+c_*d) for a,d in ((.33,-.06),(.60,-.06),(.60,.06),(.33,.06))],[(0,1,2,3)],'noirb')
o=link(b_.obj('barre')); o.parent=BA
WORD='BUR-TOS'; LT=[]; x=0
for ch in WORD: e=glyph(ch,1.0,.10,mat='t_noir',neon=0,bev=.02); e['x0']=x; LT.append(e); x+=e['w']+.085
LW_=x-.085
for e in LT: e.parent=BA; [link(q) for q in e.children]
# ---- titres, burger
Q1=glyph('UNE QUESTION ?',1,.32,neon=.016); N1=glyph('NOTRE NOUVEAU',1,.30,mat='t_blanc',neon=0,bev=.03); N2=glyph('SITE WEB',1,.34,neon=.016)
for t_,w_,mx in ((Q1,7.3,2.4),(N1,6.2,1.7),(N2,6.4,2.4)): t_['q']=min(mx,w_/t_['w'])
BG=product('burtos',emi=.24); BGC=bpy.data.collections.new('bg'); s.collection.children.link(BGC); [BGC.objects.link(q) for q in BG.children]
c1=(0,122,7); K=[light('AREA',(-8,109,13),2100,(1,.90,.78),name='key',size=3.6,target=c1),light('AREA',(9.5,126,10),2600,(.62,.24,1),name='rim1',size=3.,target=c1),light('AREA',(-9.5,127,6),2300,(1,.44,.10),name='rim2',size=3.,target=c1),light('AREA',(6,108,3),700,(1,.80,.62),name='fill',size=4.,target=c1)]
for l_ in K: l_.light_linking.receiver_collection=TEL
c2=(0,117.8,7.2); K2=[light('AREA',(-5,109,12),1100,(1,.90,.78),name='bk',size=2.6,target=c2),light('AREA',(6,120,10),1500,(.45,.40,1),name='br',size=2.4,target=c2),light('AREA',(-6,120,5),1100,(1,.44,.10),name='br2',size=2.4,target=c2)]
for l_ in K2: l_.light_linking.receiver_collection=BGC
SHOW=fxH.show()
for q_ in SHOW:                       # les étincelles proches se reflètent peu dans l'eau (sinon pavé blanc)
    if q_.kind=='o': q_.br=q_.br*.13
def face(t_,g_,b,z,t0,y=121.2,out=None):
    k=spring((b-t0)*BT,2.4,8); a=math.radians(fxH.az(b)*.9); q=t_['q']; k2=1 if out is None else max(.001,1-ease((b-out)/.14)); key(t_,g_,(-t_['cx']*q*math.cos(a),y-t_['cx']*q*math.sin(a),z+.05*math.sin(b*2.4+z)),(pi/2+math.radians(3),0,a+math.radians(-60*(1-min(1,max(0,k))))),q*max(.001,k)*k2)
def pose(b,g_):
    p,r,k=fxH.phone(b); key(TP,g_,p,r,k); face(Q1,g_,b,13.75,50.5,out=51.86); face(N1,g_,b,15.35,52.0); face(N2,g_,b,13.35,52.25)
    a=math.radians(fxH.az(b)*.75); k=spring((b-52.0)*BT,2.3,7.5); pu=1+.05*math.exp(-max(0,b-53.0)*7)*(b>=53); key(BA,g_,(2.2*math.sin(a),122-2.2*math.cos(a)-.2,3.15+.05*math.sin(b*2.2)),(math.radians(-2),0,a),max(.001,k)*pu)
    for i,e in enumerate(LT): t0=52.25+i*.10; kk=spring((b-t0)*BT,3.2,14); key(e,g_,(-PWD/2+.62+e['x0']*.93-e['cx']*.93+e['w']*.93/2,-PD_/2-.06,-.335),(pi/2,0,0),.93*max(.001,kk))
    u=(b-52.95)/.42; k=spring((b-52.95)*BT,1.9,6.5); a=math.radians(fxH.az(b)); d=lerp(.2,4.3,min(1,ease(u)*1.0)) if u>0 else .2; key(BG,g_,(d*math.sin(a),122-d*math.cos(a),lerp(8.6,5.55,ease(u))+1.5*math.sin(min(1,max(0,u))*pi)+.06*math.sin(b*3)),(math.radians(-6*max(0,1-u)),0,a+math.radians(-200*(1-min(1,max(0,u)))**2+10*math.sin((b-53)*2.2))),4.5*max(.001,k))
def after(b,f,t):
    p_=f'{W}/tmp/site/{min(max(f,853),923):05d}.png'
    if LIM.filepath!=p_: LIM.filepath=p_; LIM.reload()
    vis(Q1,50.5<b<52.0); vis(N1,b>52.0); vis(N2,b>52.25); vis(BA,b>52.0); vis(BG,b>52.95)
    for i,e in enumerate(LT): vis(e,b>52.25+i*.10)
    for l_ in K2: l_.hide_render=b<52.9
    fireworks(SHOW,(),t,gain=.8)
run(pose,after)
