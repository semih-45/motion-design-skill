"""24-34 : slalom sur la Loire autour des 10 produits"""
exec(open('/work/burtos/b3d/base.py').read())
from prod import *
import fxD
flat('pl_noir',(.010,.008,.010),.14,0,False,coat=1.); flat('pl_or',(1,.58,.14),.22,1,False); emit('ringn',5.0,(1,.52,.12),False)
for n_ in ('toue5','toue4'): bpy.data.objects[n_].hide_render=True
PR=[];NM=[];RIG=[]
def fix_bun(e):
    '''pain du bas du Montagnard (photo incomplète) : même pain que le Spicy'''
    o_=[c_ for c_ in e.children if c_.name.startswith('montagnard_L_bot')][0]; v0=np.array([v.co[:] for v in o_.data.vertices]); P,fa,zz=raw('spicy_L_bot','spicy',None); P=P-(np.percentile(P,1,0)+np.percentile(P,99,0))/2; P=P/np.ptp(np.percentile(P[:,0],[1,99])); P[:,1]*=.92/np.ptp(np.percentile(P[:,1],[1,99])); P=P*np.ptp(np.percentile(v0[:,0],[1,99]))*1.02; q=mk(P.astype(np.float32),fa,zz,'montagnard_L_bot',food_mat('spicy',.26)); q.parent=e; q.location=o_.location; q['z0']=o_['z0']; q['th']=o_['th']; bpy.data.objects.remove(o_)
def ring(b_,r,z,q,mat,n=96,m=8): b_.lathe(0,0,[(r+q*math.cos(2*pi*j/m),z+q*math.sin(2*pi*j/m)) for j in range(m+1)],n,mat)
for i,n_ in enumerate(FOODS):
    x,y=PD[i]; w_=WD[i]; col=bpy.data.collections.new('c_'+n_); s.collection.children.link(col) if False else None
    e=product(n_,emi=.26); (fix_bun(e) if n_=='montagnard' else None); e.scale=(w_,)*3; e.location=(x,y,ZP); L=sorted(e.children,key=lambda c_:c_['z0']); S=stack(i); e['i']=i; PR.append((e,L,S))
    r=w_*.62; b_=MB(); b_.lathe(0,0,[(r*1.05,-.5),(r*1.05,.22),(r*.98,.30),(r*.98,.80),(r*1.0,.86),(r*1.0,1.04),(r*.97,ZP-.01),(0,ZP)],96,'pl_noir'); ring(b_,r*1.0,.95,.055,'ringn'); ring(b_,r*1.055,.12,.05,'ringn'); p=b_.obj('pl_'+n_); p.location=(x,y,0)
    T=[]
    for j,tx in enumerate(NAMES[i]):
        t_=glyph(tx,1,.30,mat='t_blanc' if j==0 else 't_jaune',neon=0,bev=.03); q=min(2.05 if len(NAMES[i])==1 else 1.55,(5.3 if i<3 else 4.7)/t_['w']); t_['q']=q; T.append(t_)
    NM.append(T)
    for q in L: col.objects.link(q)
    a_=math.radians(28*SG[i]); cz=ZP+2.2; f=lambda az,r_,z_:(x+r_*math.sin(a_+math.radians(az)),y-r_*math.cos(a_+math.radians(az)),z_)
    cr=((.30,.45,1),(1,.40,.10)) if i%2==0 else ((.62,.22,1),(1,.46,.10))
    R_=[light('AREA',f(-38,9.,8.5),780,(1,.90,.78),name='key',size=3.2,target=(x,y,cz)),light('AREA',f(150,8.,6.0),1150,cr[0],name='rim1',size=2.6,target=(x,y,cz)),light('AREA',f(-125,8.,4.5),800,cr[1],name='rim2',size=2.4,target=(x,y,cz)),light('AREA',f(20,9.5,1.6),170,(1,.80,.62),name='fill',size=4.,target=(x,y,cz))]
    for l_ in R_: l_.light_linking.receiver_collection=col; l_.visible_glossy=False if False else True
    RIG.append(R_)
SHOW=fxD.show()
def camaz(b,i): o=at(b)['cam']; x,y=PD[i]; return math.atan2(o[0]-x,-(o[1]-y))
def pose(b,g_):
    for i,(e,L,S) in enumerate(PR):
        u=b-24-i; sg=SG[i]; x,y=PD[i]
        if not -1.6<u<1.5: 
            if abs(u)<3 or b<24.1: key(e,g_,(x,y,ZP),(0,0,0),WD[i])
            continue
        if i<3:
            k=spring((u-SLAM)*BT,2.6,9) if u>SLAM else 0.; k0=max(0,min(1.06,k)); phi=sg*26+ (0 if i else 4)
            for j,(o_,(n_,z,t,a)) in enumerate(zip(L,S)):
                hov=.022*math.sin(b*3.1+j*1.7)*(1-min(1,k0)); pre=-.05*ease((SLAM-u)/.0001 if False else 0); lift=.10*ease((u-SLAM+.16)/.14)*(1-k0)*(j/len(S)); d_=.022*(j)
                kk=spring((u-SLAM-.0*j)*BT,2.6,9) if u>SLAM else 0.; key(o_,g_,(0,0,z*(1-kk)+a*kk+hov+lift),(0,0,math.radians((16*math.sin(j*2.1+b*1.2))*(1-min(1,kk)))))
            sq=1-.07*math.exp(-max(0,u-SLAM-.05)*9)*math.sin(max(0,u-SLAM-.05)*26) if u>SLAM+.05 else 1; key(e,g_,(x,y,ZP),(0,0,math.radians(phi)),(WD[i],WD[i],WD[i]*sq))
            zt=ZP+WD[i]*max(o_.location.z+t/2 for o_,(n_,z,t,a) in zip(L,S))+.42
        else:
            phi=(40 if sg>0 else -6) if i>5 else sg*26; h0=2.6; v=max(0,-u+.02)/.30; dz=h0*min(1,v)**2 if u<.02 else 0; q=max(0,u-.02); sq=1-.13*math.exp(-q*8)*math.sin(q*24)-(.0) if u>.02 else 1.05
            key(e,g_,(x,y,ZP+dz),(0,0,math.radians(phi+18*min(1,v)*sg)),(WD[i]*(2-sq)**.5,WD[i]*(2-sq)**.5,WD[i]*sq)); zt=ZP+top(i,1)+.42+dz
        az=camaz(b,i); pop=spring((u-(-.10 if i else .22))*BT,2.4,8); T=NM[i]; nl=len(T)
        for j,t_ in enumerate(T):
            q=t_['q']; zz=zt+(nl-1-j)*1.02; key(t_,g_,(x-t_['cx']*q*math.cos(az),y-t_['cx']*q*math.sin(az),zz),(pi/2+math.radians(3),0,az*.93+math.radians(-50*sg*(1-min(1,max(0,pop))))),q*max(.001,pop))
def after(b,f,t):
    for i in range(10):
        u=b-24-i; on=-.45<u<1.25
        for l_ in RIG[i]: l_.hide_render=not on
        for t_ in NM[i]: vis(t_,-.12<u<1.12 if i else .2<u<1.12)
        e=PR[i][0]; vis(e,-3.2<u<2.0)
    fireworks(SHOW,(),t,gain=.8)
run(pose,after)
