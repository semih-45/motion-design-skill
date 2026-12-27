"""34-38 : la cale, les sacs s'empilent en rythme ; livraison dès 18h, précommande"""
exec(open('/work/burtos/b3d/base.py').read())
import fxE; TX=W+'/b3d/tx/'
flat('kraft',(.52,.34,.17),.75,0,False)
def sacmat():
    m,nt=newmat('sac'); g=NT(nt); im=bpy.data.images.load(TX+'logo_disc.png'); t=g.n('ShaderNodeTexImage',image=im,extension='CLIP',i={'Vector':g.n('ShaderNodeUVMap',uv_map='bag').outputs[0]}); nz=g.n('ShaderNodeTexNoise',i={'Vector':g.n('ShaderNodeTexCoord').outputs['Object'],'Scale':9.,'Detail':4}).outputs[0]; c_=g.mixc((.50,.32,.155),t.outputs[0],t.outputs[1],'MIX')
    g.out(g.n('ShaderNodeBsdfPrincipled',i={'Base Color':c_,'Roughness':.68,'Emission Color':c_,'Emission Strength':.05,'Normal':g.n('ShaderNodeBump',i={'Strength':.5,'Distance':.03,'Height':nz}).outputs[0]}).outputs[0]); m.cycles.emission_sampling='NONE'
sacmat()
def sac(name,seed):
    w_,d,h_=.19,.115,.46; m=MB(); N=14; r=random.Random(seed); ph=r.uniform(0,6)
    def shell(z): k=1-.05*(z/h_)**2; zz=.010*math.sin(z*30+ph); return [(-w_*k,-d*k+zz),(0,-d*k-.012+zz*.6),(w_*k,-d*k-zz),(w_*k-.012*(z/h_)*1.6,0),(w_*k,d*k),(0,d*k+.01),(-w_*k,d*k),(-w_*k+.012*(z/h_)*1.6,0)]
    vs=[(x,y,h_*i/N) for i in range(N+1) for x,y in shell(h_*i/N)]; m.add(vs,[(8*i+j,8*i+(j+1)%8,8*(i+1)+(j+1)%8,8*(i+1)+j) for i in range(N) for j in range(8)],'sac')
    m.box(-w_*.96,-.012,h_-.005,w_*.96,.012,h_+.055,'sac'); m.quad((-w_*.95,-d*.95,h_),(w_*.95,-d*.95,h_),(w_*.95,0,h_+.02),(-w_*.95,0,h_+.02),'sac'); m.quad((-w_*.95,0,h_+.02),(w_*.95,0,h_+.02),(w_*.95,d*.95,h_),(-w_*.95,d*.95,h_),'sac'); q=m.obj(name); me=q.data; uv=me.uv_layers.new(name='bag')
    for p in me.polygons:
        for li in p.loop_indices: v=me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((v.x/.31+.5),((v.z-.235)/.31+.5)) if p.normal.y<-.75 and p.index<8*N else (-5,-5)
    return q
S0=3.35; WB=.40*S0; HB=.475*S0; CX,CY,ZJ=14.0,-4.9,.80; col=bpy.data.collections.new('sacs'); s.collection.children.link(col); BG_=[]; src=[sac('sac%d'%i,i) for i in range(3)]
for q in src: q.location=(0,-500,-50)
from fxE import BAGS
for i,(x,row,t0,rz) in enumerate(BAGS): q=src[i%3].copy(); s.collection.objects.link(q); col.objects.link(q); q.scale=(S0,)*3; BG_.append((q,CX+x*WB*1.03,CY+.10*((i*7)%3-1),ZJ+row*HB*1.0,t0,rz))
def txt(t,width,mx,x,y,z,**k): e=glyph(t,1,**k); q=min(mx,width/e['w']); e['q']=q; e['p']=(x-e['cx']*q,y,z); return e
L1=txt('LIVRAISON',6.7,2.5,CX,-4.6,8.25,neon=.016); L2=txt('DÈS 18H',6.6,3.7,CX,-4.6,6.10,mat='t_noir',neon=.014)
FY=-9.0; K1=txt('VOUS ÊTES NOMBREUX ?',3.6,1.3,14.75,FY,.55,mat='t_blanc',neon=0); K2=txt('PRÉCOMMANDEZ !',3.6,1.6,14.0,FY,.62,mat='t_jaune',neon=0); K3=txt('00 00 00 00 00',3.2,1.2,13.95,FY,.02,mat='t_blanc',neon=0)
# lumières : dorée devant, froide derrière, lanternes
l1=light('AREA',(9.2,-12.5,6.0),540,(1,.84,.62),name='key',size=3.,target=(CX,CY,2.8)); l2=light('AREA',(20.5,.5,7.0),1500,(.42,.52,1),name='rim',size=3.,target=(CX,CY,3.0)); l3=light('AREA',(8.5,.0,5.0),900,(1,.42,.10),name='rim2',size=2.,target=(CX,CY,3.0))
for l_ in (l1,l2,l3): l_.light_linking.receiver_collection=col
flat('l_iron',(.03,.03,.03),.35,.8,False); emit('l_glow',30,(1,.50,.17),False); lm_=MB()
for lx,ly in ((9.4,-6.4),(18.9,-6.4),(10.4,-3.1),(18.2,-3.1)):
    k=2.0; lm_.cyl(lx,ly,.80,.80+.06*k,.085*k,.085*k,24,'l_iron'); lm_.cyl(lx,ly,.80+.06*k,.80+.32*k,.05*k,.05*k,20,'l_glow'); lm_.lathe(lx,ly,[(.10*k,.80+.32*k),(.07*k,.80+.38*k),(.03*k,.80+.42*k),(.0,.80+.44*k)],24,'l_iron'); light('POINT',(lx,ly,.80+.2*k),26,(1,.52,.18),.1,'lan')
SHOW=fxE.show()
def pose(b,g_):
    o_=at(b); c_=o_['cam']; d_=-o_['R'][:,2]; xc=c_[0]+d_[0]/d_[1]*(FY-c_[1])      # textes du bas toujours centrés dans l'image
    for e in (K1,K2,K3): e['p']=(xc-e['cx']*e['q'],e['p'][1],e['p'][2])
    for e,t0 in ((L1,34.0),(L2,34.5)):
        k=spring((b-t0)*BT,2.2,7); p=min(1,max(0,(b-t0)/.22)); y0=e['p'][1]-7*(1-p)**2; out_=max(0,b-37.72)/.28; key(e,g_,(e['p'][0],y0,e['p'][2]+14*out_**2),(pi/2+math.radians(3-30*(1-p)),0,0),e['q']*max(.001,k))
    for q,x,y,z,t0,rz in BG_:
        u=(b-t0)*BT; h_=9.0; d=.16; zz=z+(h_*(1-min(1,max(0,(u+d)/d))**2) if u<0 else .16*abs(math.sin(min(u/.16,1)*pi))*math.exp(-u*5)); sq=1-.14*math.exp(-max(0,u)*16)*math.cos(max(0,u)*50) if u>0 else 1.06; key(q,g_,(x,y,zz),(0,0,math.radians(rz)),(S0*(2-sq)**.5,S0*(2-sq)**.5,S0*sq))
    a=(b-35.96)/.16; r1=90*min(1,max(0,a)); key(K1,g_,K1['p'],(pi/2-math.radians(r1),0,0),K1['q']*max(.001,min(1.02,spring((b-35.0)*BT,2.2,9)))); r2=90*(1-min(1,max(0,a-.55)/.9)); q=K2['q']*(1+.05*math.exp(-max(0,b-36.12)*6)); key(K2,g_,K2['p'],(pi/2+math.radians(r2),0,0),q)
    k=spring((b-36.5)*BT,2.2,7); key(K3,g_,K3['p'],(pi/2,0,0),K3['q']*max(.001,k))
def after(b,f,t):
    vis(L1,b>=34.0); vis(L2,b>34.5); vis(K1,35.0<b<36.05); vis(K2,b>=36.03); vis(K3,b>36.5)
    for q,x,y,z,t0,rz in BG_: q.hide_render=bool(b<t0-.30)
    fireworks(SHOW,(),t,gain=.9)
run(pose,after)
