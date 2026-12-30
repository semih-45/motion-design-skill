"""16-24 : 31 -> 2026 (light painting) -> 2027 -> on traverse le 0 -> ouvert de 19h au lever du soleil"""
exec(open('/work/burtos/b3d/base.py').read())
import digits as DG, fxB
# ---- fin de la scène A : 31, LE, DÉCEMBRE
T31=glyph('31',86,.30,bev=.030,neon=.012); TLE=glyph('LE',19,.26); DEC=[glyph(ch,19.5,.42,neon=.014) for ch in 'DÉCEMBRE']
wd_=[e['w']*19.5 for e in DEC]; gap=-.35; tot=sum(wd_)+gap*7; xx=-tot/2; DX=[]
for w_ in wd_: DX.append(xx+w_/2); xx+=w_+gap
# ---- 20 / 26-27
DIG=[]
for ch,cx,cz in DG.POS+[('7',DG.XD,DG.Z2)]:
    e=glyph(ch,DG.S,DG.DEP,bev=.026,neon=.0125,nmat='neon'); p=bpy.data.objects.new('piv',None); s.collection.objects.link(p); p.location=(cx,DG.Y0,cz+.265*DG.S); e.parent=p; e.location=(-e['cx']*DG.S,0,-.265*DG.S); p['g']=e; DIG.append(p)
for o_ in DIG[4]['g'].children: o_.data.materials[0]=MATS['neonb'] if 'neon' in o_.data.materials[0].name else o_.data.materials[0]
# tracé lumineux progressif
LINE=[]
for ch,cx,cz in DG.POS:
    for L in DG.loops(ch,cx,cz):
        L=np.concatenate([L,L[:1]]); c_=bpy.data.curves.new('trace','CURVE'); c_.dimensions='3D'; sp_=c_.splines.new('POLY'); sp_.points.add(len(L)-1); sp_.points.foreach_set('co',np.c_[L,np.ones(len(L))].ravel()); sp_.use_cyclic_u=False; c_.bevel_depth=.0135*DG.S; c_.bevel_resolution=1; c_.bevel_factor_mapping_end='SPLINE'; c_.bevel_factor_mapping_start='SPLINE'; c_.materials.append(MATS['neon']); o_=bpy.data.objects.new('trace',c_); s.collection.objects.link(o_); LINE.append(o_)
W1=glyph('ON TERMINE',7.2,.30,mat='t_blanc',neon=0); W2=glyph('ON CROQUE',8.2,.30,mat='t_jaune',neon=0)
# ---- titres sur les toits
CC=np.array([9.4,163.,40.]); az_=math.radians(32); PX=CC[0]+62*math.sin(az_); PY=CC[1]+62*math.cos(az_); ROT=-az_
def line(txt,width,mx,z,**k):
    e=glyph(txt,1,**k); q=min(mx,width/e['w']); e.scale=(q,)*3; e['q']=q; e['z']=z; e['ox']=-e['cx']*q; return e
STK=[line('EXCEPTIONNELLEMENT',46,7,91.4,mat='t_blanc',neon=0,depth=.3),line('OUVERT',45,17.2,79.4,neon=.013),line('DE 19H',45,18.0,67.4,neon=.013),line('AU LEVER',42,14.0,58.2,neon=.013),line('DU SOLEIL',41,13.6,49.4,neon=.013)]
ST0=[20.30,21.0,21.5,22.0,22.5]
print('pile',[(round(e['q'],1),round(e['w']*e['q'],1)) for e in STK])
# ---- le soleil est un pain burger
bun=raw('spicy_L_top','spicy',None); P,fa,zz=bun; P=P.copy(); w_=np.ptp(np.percentile(P[:,0],[.2,99.8])); P-=(np.percentile(P,.5,0)+np.percentile(P,99.5,0))/2; P/=w_; P[:,1]*=min(2.4,.92/np.ptp(np.percentile(P[:,1],[.5,99.5]))); SM=food_mat('spicy',2.4,key='soleil'); SUN=mk(P,fa,zz,'soleil',SM); SUN.rotation_euler=(0,0,ROT); SUN.visible_shadow=False
pn=[n for n in SM.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]; hs=[n for n in SM.node_tree.nodes if n.type=='HUE_SAT'][0]; hs.inputs['Value'].default_value=1.15
SHOW=fxB.show(); TR_=fxB.trails()
def pose(b,g_):
    # 31 : dernier battement puis éclate ; LE et DÉCEMBRE plongent
    p=1; q=b; k=1+.10*max(0,b-16)/.12; key(T31,g_,(0,177,72),(pi/2+math.radians(-6),0,math.radians(7*math.sin((q-11)*.9))),86*k); key(TLE,g_,(-33,171,137+1.2*math.sin(q*1.1)),(pi/2,0,math.radians(10)),19*max(.001,1-max(0,b-16)/.2))
    for i,e in enumerate(DEC): u=max(0,(b-16.0-.035*i)/.42); key(e,g_,(DX[i],158.5,.6-24*u*u+1.6*math.sin(min(1,u*3)*pi)*(u<.34)),(pi/2+math.radians(-40*min(1,u)),0,0),19.5)
    for i,p_ in enumerate(DIG):
        z0=[DG.Z1,DG.Z1,DG.Z2,DG.Z2,DG.Z2][i]+.265*DG.S; x0=[DG.XA,DG.XB,DG.XC,DG.XD,DG.XD][i]; pop=spring((b-17.0-.03*i)*BT,2.4,6.5) if i<4 else 1; hit=.05*math.exp(-max(0,b-18.0)*5)*(b>18.0)
        fl=ease((b-17.93)/.34)*180+(14*math.sin(min(1,max(0,(b-18.27)/.45))*2*pi)*math.exp(-max(0,b-18.27)*4) if b>18.27 else 0) if i>=3 else 0
        ry=fl if i==3 else fl-180 if i==4 else 3.0*math.sin((b-17)*1.5+i)
        key(p_,g_,(x0,DG.Y0,z0),(0,0,math.radians(ry)),(1+hit,max(.02,pop)*(1+hit),1+hit))
    u=np.clip((b-DG.T_DRAW[0])/(DG.T_DRAW[1]-DG.T_DRAW[0]),0,1); u=u*u*(3-2*u)
    for o_ in LINE: o_.data.bevel_factor_end=float(u); o_.data.keyframe_insert('bevel_factor_end',frame=g_)
    k=spring((b-17.12)*BT,2.2,6)*(1-ease((b-17.86)/.12)); key(W1,g_,(-W1['cx']*7.2,DG.Y0-9,50.6),(pi/2+math.radians(8),0,0),7.2*max(.001,k)); k=spring((b-18.02)*BT,2.2,5.5); key(W2,g_,(-W2['cx']*8.2,DG.Y0-9,50.6),(pi/2+math.radians(8),0,math.radians(-60*(1-min(1,max(0,(b-18.02)/.3))))),8.2*max(.001,k))
    for i,e in enumerate(STK):
        t=(b-ST0[i])*BT; k=spring(t,1.9,6.8); out_=max(0,(b-23.12-.05*(4-i))/.55); dx=(26*(1-min(1,max(0,t/.30)))**3)*(1 if i%2 else -1); z=e['z']+95*out_**2.2; ox=e['ox']+dx; fwd=-22*out_**1.6
        key(e,g_,(PX+ox*math.cos(ROT)-fwd*math.sin(ROT),PY+ox*math.sin(ROT)+fwd*math.cos(ROT),z),(pi/2+math.radians(4),0,ROT+math.radians(24*(1-min(1,max(0,k)))*(1 if i%2 else -1))),e['q']*max(.001,k))
    o=at(b); c_=o['cam']; el=fxB.sun_el(b); D=740.; wS=2*D*math.tan(math.radians(10.0)); key(SUN,g_,(c_[0]+D*math.sin(az_),c_[1]+D*math.cos(az_),c_[2]+D*math.tan(math.radians(el))),None,wS)
def after(b,f,t):
    k=ease((b-21.85)/1.35); city(1.0,k); s.render.film_exposure if False else None
    vis(T31,b<16.12); vis(TLE,b<16.2); [vis(e,b<16.6) for e in DEC]
    for i,p_ in enumerate(DIG): vis(p_,(17.0+.03*i<=b if i<3 else 17.09<=b<18.13 if i==3 else b>=17.95) and b<20.6)
    for o_ in LINE: o_.hide_render=not(16.02<b<17.12)
    vis(W1,17.12<b<17.99); vis(W2,18.02<b<20.4); [vis(e,b>ST0[i] and b<23.75) for i,e in enumerate(STK)]; SUN.hide_render=b<21.9
    pn.inputs['Emission Strength'].default_value=float(lerp(1.7,.75,ease((b-23.0)/.9)))
    fireworks(SHOW,TR_,t,gain=.9)
run(pose,after)
