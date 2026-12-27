import sys,time; sys.path.insert(0,'/work/burtos/b3d')
from city import *
T0=time.time(); reset()
OLD=sys.argv[-1]=='bench'
# ---------------- matériaux
texmat('stone','white_sandstone_blocks_02',3.2,(1.0,.93,.80),.55,.05,.9,.05); texmat('stoneC','sandstone_blocks_08',4.5,(1.25,1.12,.92),.35,.03,1,.0,sat=.75)
texmat('slate','roof_slates_03',2.6,(.62,.70,.86),.6,.03,.75,.0); texmat('plaster','plastered_wall',3.0,(1.05,1.0,.95),.3,.01); texmat('cobble','cobblestone_floor_08',2.4,(.60,.58,.58),.9,.05,.55,-.08)
texmat('wood','wood_planks_grey',1.6,(.9,.72,.55),.4,.01); texmat('brick','church_bricks_02' if os.path.exists(TEX+'church_bricks_02') else 'plastered_wall',2.0,(.55,.28,.2),.4,.02)
flat('trim',(1,1,1),.7); flat('white',(1,1,1),.5); flat('paint',(1,1,1),.45); flat('zinc',(.30,.34,.40),.38,.7); flat('lead',(.20,.24,.27),.45,.6); flat('gold',(1,.62,.16),.25,1); flat('metal',(.02,.02,.022),.35,.6); flat('bark',(.10,.075,.055),.85)
flat('dark',(.015,.02,.03),.12,spec=.8); emit('win',1.35,vary=.6,sample=True); emit('winf',1.5); emit('bulb',20,(1,.56,.22)); emit('lampg',30,(1,.58,.24)); flat('sand',(.42,.34,.23),.95); flat('grass',(.05,.07,.03),.95)
C=bpy.context.scene.collection
# ---------------- terre, quais
ZQ=5.0; g=MB()
def quay(x0,y0,x1,y1): g.box(x0,y0,-3,x1,y1,ZQ,'stone',skip='bt'); g.quad((x0,y0,ZQ),(x1,y0,ZQ),(x1,y1,ZQ),(x0,y1,ZQ),'cobble')
quay(38,-80,520,900); quay(-520,-80,-38,108); quay(-520,166,38,900)
for (x0,y0,x1,y1) in ((37.5,-80,38.6,166),(-38.6,-80,-37.5,108.4),(-520,107.5,-38,108.6),(-520,165.4,38,166.6)): g.box(x0,y0,ZQ-.35,x1,y1,ZQ+.28,'trim',(.86,.80,.70))
g.box(27,-60,-2,38,46,.95,'stone',skip='b'); g.quad((27,-60,.955),(38,-60,.955),(38,46,.955),(27,46,.955),'cobble'); g.box(26.6,-60,.72,27.2,46,1.0,'trim',(.8,.74,.64))
for i in range(12): g.box(33,40-.45*i-.45,-1,38,40-.45*i,.95+.34*(i+1),'stone')          # escalier du quai
for y in range(-50,46,8): g.cyl(28,y,.95,1.45,.14,.11,10,'metal'); g.cyl(28,y,1.45,1.55,.2,.16,10,'metal')
# bancs de sable de Loire
def bank(cx,cy,rx,ry,h,seed):
    r=random.Random(seed); n=40; v=[(cx,cy,h)]; rings=5
    for k in range(1,rings+1):
        for i in range(n): a=2*pi*i/n; q=k/rings; w=1+.18*math.sin(3*a+seed)+.09*math.sin(7*a+2*seed); v.append((cx+rx*q*w*math.cos(a),cy+ry*q*w*math.sin(a),h*(1-q**2.2)-.14*q))
    f=[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+(k-1)*n+i,1+k*n+i,1+k*n+(i+1)%n,1+(k-1)*n+(i+1)%n) for k in range(1,rings) for i in range(n)]; g.add(v,f,'sand',smooth=True)
bank(-29,30,6,24,.42,1); bank(-31,95,5,10,.35,5)
JX0,JX1,JY0,JY1,JZ=7.6,27.2,-8.2,-2.6,.80                           # la cale en pierre (départ de la fusée)
g.box(JX0,JY0,-2,JX1,JY1,JZ,'stone',skip='bt'); g.quad((JX0,JY0,JZ),(JX1,JY0,JZ),(JX1,JY1,JZ),(JX0,JY1,JZ),'cobble')
for x0_,y0_,x1_,y1_ in ((JX0-.12,JY0-.12,JX0+.42,JY1+.12),(JX0,JY1-.42,JX1,JY1+.12),(JX0,JY0-.12,JX1,JY0+.42)): g.box(x0_,y0_,JZ-.30,x1_,y1_,JZ+.05,'trim',(.78,.73,.64))
def GL(x,y,z): return 1.2 if (abs(x)<64 and y<262) or (abs(y-172)<9 and abs(x)<170) else 7.0
g.subdiv(GL).obj('ground')
# ---------------- pont
b=MB(); BR=bridge(b); b.subdiv(1.3).obj('bridge')
# ---------------- maisons des quais
def row(origin,ang,length,seed,flo=(2,4),plit=.5,name='row',shops=.7):
    r=random.Random(seed); mb=MB(); x=0; M=TR(*origin)@RZ(ang)
    while x<length-4:
        w=r.choice([6.2,7.4,8.6,9.8,11.2,5.4]); w=min(w,length-x); st=r.choice(['s','s','b','t','x','s']) if w<10 else r.choice('sbx'); mb.M=M@TR(x,r.uniform(-.15,.15)); house(mb,w,r.uniform(9,12),r.randint(*flo),r,st,r.random()<shops,plit); x+=w
    return mb.subdiv(1.5,('plaster','slate','paint')).obj(name)
row((52,66,ZQ),-90,112,3,name='rowR1'); row((52,163,ZQ),-90,76,8,name='rowR2'); row((-52,-46,ZQ),90,112,5,name='rowL1'); row((-52,86,ZQ),90,20,6,name='rowL2',flo=(2,3))
row((-150,180,ZQ),0,133,11,name='rowN1'); row((17,180,ZQ),0,34,12,name='rowN2',flo=(3,4)); row((-17,181,ZQ),90,54,21,name='rowS1',flo=(3,4),shops=1,plit=.6); row((17,236,ZQ),-90,54,22,name='rowS2',flo=(3,4),shops=1,plit=.6)
# ---------------- ville lointaine
bk=MB(); r=random.Random(77); cnt=0
def fill(x0,y0,x1,y1,step=16,dens=.92):
    global cnt
    y=y0
    while y<y1:
        x=x0+r.uniform(0,4)
        while x<x1:
            w=r.uniform(8,15); d=r.uniform(9,12); h=r.uniform(9,16.5)
            if r.random()<dens and not (abs(x+w/2)<33 and 172<y<362): bk.M=TR(x,y+r.uniform(-1.5,1.5),ZQ)@RZ(r.choice([0,0,0,90,-90]) if False else r.uniform(-5,5)); block(bk,w,d,h,r); cnt+=1
            x+=w+r.uniform(-.5,3.5)
        y+=step+r.uniform(-1,2)
fill(66,-40,200,168); fill(-200,-40,-66,92); fill(-230,194,230,420); fill(-330,420,330,640,20,.8); bk.subdiv(3.5,('plaster','slate')).obj('far'); print('blocs',cnt,len(bk.f))
# ---------------- cathédrale
c=MB(); c.M=TR(0,252,ZQ+.6); cathedral(c); c.subdiv(1.5).obj('cathedral'); print('cath',len(c.f))
# ---------------- lampadaires
lamp=[o for o in append(f'{W}/ph/mod/street_lamp_01/street_lamp_01.blend') if o.type=='MESH']
for o in lamp:
    bpy.context.scene.collection.objects.link(o); keep=[i for i,m in enumerate(o.data.materials) if not any(k in m.name for k in('glass','bulb'))]
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index not in keep],context='FACES'); bm.to_mesh(o.data); bm.free()
    md=o.modifiers.new('d','DECIMATE'); md.ratio=.18; bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); o.modifiers.clear(); o.data=me; me.materials.clear(); me.materials.append(MATS['metal']); 
    for p_ in me.polygons: p_.material_index=0
    print('lampe',len(me.polygons)); bpy.context.scene.collection.objects.unlink(o)
LP=[]
for y in range(-34,166,14): LP+=[(40.2,y,ZQ+.28),(-40.2,y,ZQ+.28)] if y<104 else [(40.2,y,ZQ+.28)]
for x in range(-146,36,14): LP.append((x,168,ZQ+.28))
for y in range(186,246,12): LP+=[(-11,y,ZQ),(11,y,ZQ)]
x0,sp,pr,n=BR
for j in range(n+1): xx=x0-pr/2+j*(sp+pr); LP+=[(xx,69.9,11.05),(xx,83.1,11.05)]
LP=[p for p in LP if not(abs(p[1]-76.5)<9 and abs(p[2]-5.28)<.1)]
for i,p in enumerate(LP):
    for o in lamp:
        q=o.copy(); q.location=Vector(p)+Vector(o.location); q.scale=(1.0,)*3; C.objects.link(q)
hl=max(o.dimensions.z for o in lamp); lg=MB()
for p in LP: lg.cyl(p[0],p[1],p[2]+hl*.845,p[2]+hl*.90,.07,.09,8,'lampg'); lg.cyl(p[0],p[1],p[2]+hl*.90,p[2]+hl*.93,.09,.02,8,'lampg')
lo=lg.obj('lampglow'); print('lamp h',hl,len(LP))
for p in LP: light('POINT',(p[0],p[1],p[2]+hl*.86),330,(1,.54,.22),.2,'lamp')
r_=random.Random(9)
for _ in range(420):
    x=r_.uniform(-230,230); y=r_.uniform(192,560)
    if abs(x)<22 and y<370: continue
    light('POINT',(x,y,ZQ+r_.uniform(5,8)),r_.uniform(700,1900),(1,.50,.20),.4,'rue')
for _ in range(110):
    s_=r_.choice((-1,1)); light('POINT',(s_*r_.uniform(66,190),r_.uniform(-30,165 if s_>0 else 92),ZQ+r_.uniform(5,8)),r_.uniform(700,1700),(1,.50,.20),.4,'rue')
# ---------------- arbres d'hiver + guirlandes
def tree(seed,H=9.0):
    r=random.Random(seed); m=MB(); pts=[]
    def seg(a,b,ra,rb,k=5):
        d=(b-a).normalized(); u=d.orthogonal().normalized(); v=d.cross(u); P=[a+(u*math.cos(2*pi*i/k)+v*math.sin(2*pi*i/k))*ra for i in range(k)]+[b+(u*math.cos(2*pi*i/k)+v*math.sin(2*pi*i/k))*rb for i in range(k)]
        m.add([tuple(p) for p in P],[(i,(i+1)%k,k+(i+1)%k,k+i) for i in range(k)],'bark',smooth=True)
    def grow(p,d,L,rad,dep):
        n=3 if dep<4 else 2; q=p
        for i in range(n):
            d=(d+Vector((r.gauss(0,.13),r.gauss(0,.13),r.gauss(.05,.08)))).normalized(); e=q+d*(L/n); seg(q,e,rad*(1-.25*i/n),rad*(1-.25*(i+1)/n),6 if dep<2 else 4)
            if dep>=1:
                for _ in range(2 if dep<3 else 1):
                    if r.random()<.75: t=r.random(); pts.append(q.lerp(e,t)+Vector((r.gauss(0,.04),r.gauss(0,.04),-.03)))
            q=e
        if dep<5:
            for i in range(r.choice([2,3,3]) if dep<4 else 2):
                ax=d.orthogonal().normalized(); ax.rotate(Matrix.Rotation(2*pi*(i/3+r.random()*.25),3,d)); nd=(d*r.uniform(.72,.95)+ax*r.uniform(.45,.85)).normalized(); nd.z=max(nd.z,-.05); grow(q,nd,L*r.uniform(.66,.82),rad*.62,dep+1)
    grow(Vector((0,0,0)),Vector((0,0,1)),H*.27,.21,0)
    for p in pts:
        s=.032; v=[(p.x+s,p.y,p.z),(p.x-s,p.y,p.z),(p.x,p.y+s,p.z),(p.x,p.y-s,p.z),(p.x,p.y,p.z+s),(p.x,p.y,p.z-s)]; m.add(v,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],'bulb')
    o=m.obj(f'tree{seed}'); print('arbre',len(m.f),len(pts)); return o
TV=[tree(s) for s in (1,2,3)]
TP=[(43.6,y+7,ZQ) for y in range(-34,160,14) if not 62<y+7<90]+[(-43.6,y+7,ZQ) for y in range(-34,100,14) if not 62<y+7<90]+[(x+7,171.5,ZQ) for x in range(-146,26,14) if abs(x+7)>9]
for i,p in enumerate(TP): o=TV[i%3].copy(); o.location=p; o.rotation_euler=(0,0,i*2.4); k=.85+.3*((i*7)%5)/5; o.scale=(k,k,k); C.objects.link(o)
for o in TV: o.location=(0,-400,-50)
# ---------------- guirlandes entre lampadaires
gl=MB()
def garland(a,b,sag=.9,n=22,s=.05,cols=None):
    a,b=Vector(a),Vector(b)
    for i in range(n+1):
        t=i/n; p=a.lerp(b,t); p.z-=sag*4*t*(1-t); c=(1,1,1) if cols is None else cols[i%len(cols)]
        v=[(p.x+s,p.y,p.z),(p.x-s,p.y,p.z),(p.x,p.y+s,p.z),(p.x,p.y-s,p.z),(p.x,p.y,p.z+s*1.3),(p.x,p.y,p.z-s*1.3)]; gl.add(v,[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],'bulb',c)
for y in range(-34,152,14):
    if not 60<y<90: garland((40.2,y,ZQ+4.1),(40.2,y+14,ZQ+4.1))
    if y<88 and not 60<y<90: garland((-40.2,y,ZQ+4.1),(-40.2,y+14,ZQ+4.1))
for x in range(-146,22,14): garland((x,168,ZQ+4.1),(x+14,168,ZQ+4.1))
for y in range(186,240,9): garland((-16.6,y,ZQ+9.5),(16.6,y+3,ZQ+9.5),2.4,34,.065,[(1,1,1),(1.0,.75,.35),(1,1,1),(1.3,.35,.2)])
for j in range(n): a=x0-pr/2+j*(sp+pr); garland((a,69.75,14.4),(a+sp+pr,69.75,14.4),1.9,40); garland((a,69.5,10.9),(a+sp+pr,69.5,10.9),.0,44,.045)
gl.obj('garlands')
# ---------------- toues de Loire
def boat(name,loc,ang,L=11,w=1.35,cab=True):
    m=MB(); n=16; v=[]; prof=[]
    for i in range(n+1):
        t=i/n; hw=w*(1-(abs(t-.42)/.62)**3.2*.75); bz=-.25+1.0*max(0,t-.72)**1.4*2.2; tz=.62+.75*max(0,t-.55)**1.8*2; x=-L/2+L*t; prof.append((x,hw,bz,tz)); v+=[(x,-hw*.8,bz),(x,hw*.8,bz),(x,-hw,tz),(x,hw,tz),(x,-hw+.12,tz),(x,hw-.12,tz),(x,-hw*.8+.1,bz+.18),(x,hw*.8-.1,bz+.18)]
    f=[]
    for i in range(n): a=8*i; e=a+8; f+=[(a,e,e+1,a+1),(a+2,e+2,e,a),(a+1,e+1,e+3,a+3),(a+4,e+4,e+2,a+2),(a+3,e+3,e+5,a+5),(a+6,e+6,e+4,a+4),(a+5,e+5,e+7,a+7),(a+7,e+7,e+6,a+6)]
    m.add(v,f+[(0,1,3,2)],'wood',(.42,.36,.32))
    if cab:
        m.box(-3.6,-.95,.1,-.6,.95,1.75,'wood',(.55,.42,.30),skip='b'); k=8; q=[(1.08*math.cos(pi*i/k),1.75+.42*math.sin(pi*i/k)) for i in range(k+1)]
        m.add([(x,-c,z) for x in(-3.8,-.4) for c,z in q],[(i,i+1,k+2+i,k+1+i) for i in range(k)]+[tuple(range(k+1)),tuple(range(2*k+1,k,-1))],'zinc',smooth=False)
        for x in (-3.0,-1.7):
            for s in (-1,1): m.quad((x,s*.965,.85),(x+.75,s*.965,.85),(x+.75,s*.965,1.42),(x,s*.965,1.42),'win',(1.6,.95,.42))
    m.cyl(1.2,0,.1,6.4,.075,.05,8,'wood',(.5,.4,.3)); s=.05
    for a,b in (((1.2,0,6.3),(L/2-.2,0,1.6)),((1.2,0,6.3),(-L/2+.2,0,1.1))):
        for i in range(17): t=i/16; p=[a[k]+(b[k]-a[k])*t for k in range(3)]; p[2]-=.5*4*t*(1-t)*.5; m.add([(p[0]+s,p[1],p[2]),(p[0]-s,p[1],p[2]),(p[0],p[1]+s,p[2]),(p[0],p[1]-s,p[2]),(p[0],p[1],p[2]+s),(p[0],p[1],p[2]-s)],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],'bulb')
    m.box(1.1,-.12,2.2,1.32,.12,2.52,'lampg',(.5,.5,.5)); o=m.obj(name); o.location=loc; o.rotation_euler=(0,0,math.radians(ang)); light('POINT',(loc[0],loc[1],loc[2]+2.3),60,(1,.55,.22),.12,'boat'); return o
boat('toue1',(23.8,22,0),86); boat('toue2',(24.2,38,0),93,9.5,1.2,False); boat('toue3',(-22.5,48,0),97); boat('toue4',(-33,150,0),12); boat('toue5',(14,158,0),4,12)
# ---------------- grande roue
def wheel():
    st=MB(); m=MB(); RR=21.; N=24; s=.13
    def bulb(x,y,z,c,s=s): m.add([(x+s,y,z),(x-s,y,z),(x,y+s,z),(x,y-s,z),(x,y,z+s),(x,y,z-s)],[(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)],'bulb',c)
    G,Wh,Re=(1,.85,.55),(1.25,1.5,1.9),(1.3,.16,.10)
    for y in (-1.1,1.1):
        for rr in (RR,RR*.93):
            for i in range(72): a,b=2*pi*i/72,2*pi*(i+1)/72; q=.09; m.add([(rr_*math.cos(t),y+e,rr_*math.sin(t)) for t,rr_,e in ((a,rr-q,-q),(b,rr-q,-q),(b,rr+q,-q),(a,rr+q,-q),(a,rr-q,q),(b,rr-q,q),(b,rr+q,q),(a,rr+q,q))],[(0,1,2,3),(5,4,7,6),(3,2,6,7),(1,0,4,5)],'white',(.6,.6,.62))
        for i in range(N):
            a=2*pi*i/N; ca,sa=math.cos(a),math.sin(a); q=.06; m.add([(r*ca-e*sa*q,y+f*q,r*sa+e*ca*q) for r in (1.0,RR) for e,f in ((-1,-1),(1,-1),(1,1),(-1,1))],[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'white',(.6,.6,.62))
            if y<0:
                for k in range(3,17): bulb(k/17*RR*ca,y-.15,k/17*RR*sa,(G if i%3 else Re) if (k+i)%2 else Wh,.11)
        if y<0:
            for i in range(N*6): a=2*pi*i/(N*6); bulb(RR*math.cos(a),y-.2,RR*math.sin(a),(G,G,Re)[(i//6)%3])
            for i in range(28): a=2*pi*i/28; bulb(2.6*math.cos(a),y-.4,2.6*math.sin(a),Re)
    for i in range(N):
        a=2*pi*(i+.5)/N; x,z=RR*1.0*math.cos(a),RR*math.sin(a); m.box(x-.75,-.8,z-1.6,x+.75,.8,z-.55,'paint',(.62,.05,.03) if i%2 else (.85,.55,.03)); m.box(x-.85,-.9,z+.35,x+.85,.9,z+.5,'white',(.85,.85,.85)); m.quad((x-.6,-.82,z-.5),(x+.6,-.82,z-.5),(x+.6,-.82,z+.3),(x-.6,-.82,z+.3),'win',(1.3,.8,.35))
    o=m.obj('wheel'); o.location=(-70,172.5,ZQ+24.5)
    for sx in (-1,1):
        for y in (-2.0,2.0): st.add([(sx*9-.35,y-.3,-24.5),(sx*9+.35,y-.3,-24.5),(.35,y-.3,.4),(-.35,y-.3,.4),(sx*9-.35,y+.3,-24.5),(sx*9+.35,y+.3,-24.5),(.35,y+.3,.4),(-.35,y+.3,.4)],[(0,1,2,3),(5,4,7,6),(1,5,6,2),(4,0,3,7)],'white',(.7,.7,.72))
    st.box(-10,-4,-24.5,10,4,-23.6,'wood'); q=st.obj('wheelbase'); q.location=o.location
wheel()
# ---------------- eau
w=MB(); s=700; 
MATS['_']=None; m,nt=newmat('water'); q=NT(nt); tc=q.n('ShaderNodeTexCoord').outputs['Object']; cam=q.n('ShaderNodeCameraData').outputs['View Distance']
tm=q.n('ShaderNodeValue'); tm.name='T'; tm.label='T'; T=tm.outputs[0]
def layer(f,L,ang,vx,vy,off):
    im=bpy.data.images.load(W+'/b3d/'+f,check_existing=True); im.colorspace_settings.name='Non-Color'; k=1/L
    mp=q.n('ShaderNodeMapping',i={'Vector':tc,'Scale':(k,k,k),'Rotation':(0,0,ang)}); mv=q.n('ShaderNodeCombineXYZ',i={0:q.m('MULTIPLY_ADD',T,vx*k,off),1:q.m('MULTIPLY_ADD',T,vy*k,off*1.7),2:0.0}); vv=q.n('ShaderNodeVectorMath',operation='ADD',i={0:mp.outputs[0],1:mv.outputs[0]}).outputs[0]
    t=q.n('ShaderNodeTexImage',image=im,extension='REPEAT'); q.nt.links.new(vv,t.inputs[0]); return t.outputs[0],ang
def scale(v,k): return q.n('ShaderNodeVectorMath',operation='SCALE',i={0:v,3:k}).outputs[0]
def addv(a,b): return q.n('ShaderNodeVectorMath',operation='ADD',i={0:a,1:b}).outputs[0]
fade=lambda d:q.m('DIVIDE',1.0,q.m('ADD',1.0,q.m('POWER',q.m('DIVIDE',cam,d),1.4)))
A1=layer('wa.exr',34.,0.,.35,-.9,0.)[0]; A2=layer('wa.exr',23.,2.2,-.5,.55,.37)[0]; B1=layer('wb.exr',7.,.4,.25,-.55,.11)[0]; B2=layer('wb.exr',4.3,1.9,-.35,.3,.63)[0]
sl=addv(scale(addv(A1,A2),q.m('MULTIPLY',.040,fade(170.))),scale(addv(B1,B2),q.m('MULTIPLY',.050,fade(16.))))
sp_=q.n('ShaderNodeSeparateXYZ',i={0:sl}); nrm=q.n('ShaderNodeVectorMath',operation='NORMALIZE',i={0:q.n('ShaderNodeCombineXYZ',i={0:q.m('MULTIPLY',sp_.outputs[0],-1.0),1:q.m('MULTIPLY',sp_.outputs[1],-1.0),2:1.0}).outputs[0]}).outputs[0]
rg=q.m('MINIMUM',q.m('ADD',.03,q.m('MULTIPLY',cam,.0012)),.16)
gl_=q.n('ShaderNodeBsdfGlossy',i={'Color':(1,1,1,1),'Roughness':rg,'Normal':nrm}).outputs[0]; body=q.n('ShaderNodeEmission',i={'Color':(.0016,.0042,.0075,1),'Strength':1.0}).outputs[0]
q.out(q.n('ShaderNodeMixShader',i={0:q.n('ShaderNodeFresnel',i={'IOR':1.42,'Normal':nrm}).outputs[0],1:body,2:gl_}).outputs[0])
w.quad((-s,-300,0),(s,-300,0),(s,220,0),(-s,220,0),'water'); w.obj('water')
# ---------------- éclairage des monuments
for sx in (-17.2,0,17.2):
    light('SPOT',(sx,232,ZQ+1.0),52000,(1,.62,.30),1.2,'cath',spot_size=math.radians(78),spot_blend=.8,target=(sx,252,48))
for sx in (-30,30): light('SPOT',(sx,226,ZQ+6),42000,(1,.70,.42),1.5,'cath2',spot_size=math.radians(70),spot_blend=.8,target=(sx*.45,254,62))
for s_ in (-1,1):
    for z,e in ((46,2600),(61,2200),(75.5,1800)): light('POINT',(s_*17.2,252+7.75,ZQ+.6+z),e,(1,.55,.20),1.0,'belfry')
for s_ in (-1,1):
    for a_ in range(4): X_=s_*17.2+15*math.cos(pi/4+a_*pi/2); Y_=259.75+15*math.sin(pi/4+a_*pi/2); light('SPOT',(X_,Y_,ZQ+58),5200,(1,.66,.34),.8,'crown',spot_size=math.radians(70),spot_blend=.8,target=(s_*17.2,259.75,ZQ+79))
for s_ in (-1,1): light('SPOT',(s_*34,300,ZQ+4),26000,(1,.60,.30),1.5,'nave',spot_size=math.radians(110),spot_blend=.9,target=(s_*9,300,34))
light('SPOT',(0,300,56),9000,(1,.75,.5),.8,'spire',spot_size=math.radians(50),spot_blend=.8,target=(0,314,100))
for j in range(n):
    cx=x0+sp/2+j*(sp+pr)
    for y in (69.4,83.6): light('SPOT',(cx,y+(-3.4 if y<76 else 3.4),.5),2100,(1,.58,.26),.5,'arch',spot_size=math.radians(150),spot_blend=.7,target=(cx,76.5,7.2))
    for s_ in (-1,1): light('POINT',(cx+s_*8.8,76.5,1.2),650,(1,.50,.18),.4,'intra')
for j in range(n+1): c_=x0-pr/2+j*(sp+pr); light('SPOT',(c_,61.5,.6),1500,(1,.62,.32),.4,'pier',spot_size=math.radians(80),spot_blend=.8,target=(c_,70,8))
light('SUN',(0,0,100),.16,(.42,.58,1),name='moon',angle=.02,rot=(math.radians(50),0,math.radians(-140)))
# ---------------- ciel
wd=bpy.data.worlds.new('W'); bpy.context.scene.world=wd; wd.use_nodes=True; nt=wd.node_tree; nt.nodes.clear(); q=NT(nt); d=q.n('ShaderNodeTexCoord').outputs['Generated']; sx=q.n('ShaderNodeSeparateXYZ',i={0:d}); z=q.m('MAXIMUM',sx.outputs[2],0.0)
rp=q.n('ShaderNodeValToRGB',i={0:q.m('POWER',z,.55)}); e=rp.color_ramp.elements; e[0].position=0; e[0].color=(.105,.050,.048,1); e[1].position=1; e[1].color=(.0022,.0040,.0150,1)
for p,cc in ((.22,(.050,.028,.052)),(.42,(.017,.016,.045)),(.68,(.0055,.0085,.030))): k=e.new(p); k.color=(*cc,1)
cl=q.n('ShaderNodeTexNoise',i={'Vector':q.n('ShaderNodeMapping',i={'Vector':d,'Scale':(1.2,1.2,4.5)}).outputs[0],'Scale':2.4,'Detail':5,'Roughness':.55}).outputs[0]
cm=q.m('MULTIPLY',q.m('SMOOTHSTEP' if False else 'MULTIPLY',q.m('MAXIMUM',q.m('SUBTRACT',cl,.50),0.0),2.2),q.m('SUBTRACT',1.0,z)); col=q.mixc(rp.outputs[0],(.060,.036,.052),cm,'ADD'); bgn=q.n('ShaderNodeBackground',i={'Color':col,'Strength':1.0}); bgn.name='BG'
q.n('ShaderNodeOutputWorld',i={0:bgn.outputs[0]})
bpy.ops.file.make_paths_absolute(); bpy.ops.wm.save_as_mainfile(filepath=W+'/b3d/city.blend',compress=False)
print('faces',sum(len(o.data.polygons) for o in bpy.data.objects if o.type=='MESH'),'objets',len(bpy.data.objects),'temps',round(time.time()-T0,1))
