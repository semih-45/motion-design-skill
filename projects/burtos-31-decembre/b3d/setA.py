"""premier plan : rampe, fusée BUR-TOS, sac, lanterne, mèche"""
from city import *
TX=W+'/b3d/tx/'
def rocket():
    M=[]; 
    def mt(n,**k): M.append(n); return k
    m,nt=newmat('r_label'); g=NT(nt); im=bpy.data.images.load(TX+'label.png'); t=g.n('ShaderNodeTexImage',image=im,i={'Vector':g.n('ShaderNodeUVMap',uv_map='lab').outputs[0]}).outputs[0]
    g.out(g.n('ShaderNodeBsdfPrincipled',i={'Base Color':t,'Roughness':.32,'Coat Weight':.6,'Coat Roughness':.08}).outputs[0])
    flat('r_gold',(1,.60,.14),.22,1,False); flat('r_black',(.012,.012,.013),.28,0,False,coat=.5); flat('r_wood',(.50,.31,.15),.6,0,False); flat('r_red',(.75,.03,.02),.3,0,False,coat=.6); flat('r_cord',(.55,.47,.33),.8,0,False); flat('r_foil',(.9,.9,.92),.25,1,False)
    b=MB(); r=.115; L=.40; n=64
    vs=[(r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z) for z in (-L+.055,L-.055) for i in range(n)]; b.add(vs,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],'r_label',smooth=True); nlab=n
    for z0,z1 in ((-L,-L+.055),(L-.055,L)): b.lathe(0,0,[(r,z0),(r+.006,z0+.004),(r+.006,z1-.004),(r,z1)],n,'r_black')
    b.lathe(0,0,[(r+.022,L),(r+.024,L+.012),(r+.004,L+.05),(r*.80,L+.15),(r*.42,L+.27),(r*.10,L+.36),(.0,L+.385)],n,'r_gold'); b.lathe(0,0,[(0,L-.001),(r+.022,L)],n,'r_gold')
    b.lathe(0,0,[(r,-L),(r*.72,-L-.012),(r*.55,-L-.05),(r*.40,-L-.05),(r*.35,-L)],n,'r_foil')
    for k in range(3):                              # ailettes rouges
        a=2*pi*k/3+pi/2+pi/3; ca,sa=math.cos(a),math.sin(a); w=.007; P=[(r*.98,-L+.30),(r+.125,-L+.05),(r+.135,-L-.10),(r*.98,-L+.03)]
        v=[(x*ca-s*w*sa,x*sa+s*w*ca,z) for s in(-1,1) for x,z in P]; b.add(v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3)],'r_red')
    b.cyl(0,r+.018,-1.55,.12,.014,.014,10,'r_wood')
    for z in (-.18,.05): b.lathe(0,0,[(r+.030,z),(r+.034,z+.012),(r+.030,z+.024)],n,'r_black') if False else None
    o=b.obj('rocket'); me=o.data; uv=me.uv_layers.new(name='lab'); co=me.vertices
    for p in me.polygons[:nlab]:
        for li in p.loop_indices:
            v=co[me.loops[li].vertex_index].co; th=math.atan2(v.y,v.x)%(2*pi)
            if p.index==nlab-1 and th<.01: th=2*pi
            uv.data[li].uv=((v.z+L)/(2*L),(-th/(2*pi))%1.0 if not(p.index==nlab-1 and th>6.28) else 0.0)
            if p.index==0 and th<.01: uv.data[li].uv=(uv.data[li].uv[0],1.0)
    return o
def frame(d):
    """repère local : z = axe de vol, y = vers le bas"""
    d=Vector(d).normalized(); y=d.cross(Vector((1,0,0))).normalized(); x=y.cross(d); return Matrix((x,y,d)).transposed()
def props(P0,D0):
    Q=frame(D0); M=Matrix.Translation(P0)@Q.to_4x4(); flat('s_wood',(.42,.25,.12),.6); flat('kraft',(.52,.34,.17),.75,0,False); flat('iron',(.02,.02,.02),.4,.8,False)
    b=MB(); 
    for s in (-1,1): b.M=M@Matrix.Rotation(s*math.radians(43),4,'Z'); b.box(-.095,.119,-1.25,.095,.143,.34,'s_wood',(1,.95,.9)); b.box(-.10,.143,-1.0,.10,.165,-.93,'s_wood',(.6,.55,.5)); b.box(-.10,.143,.10,.10,.165,.17,'s_wood',(.6,.55,.5))
    b.M=None
    for t,w in ((.14,.16),(-.97,.16)):
        c=M@Vector((0,.19,t)); 
        for s in (-1,1): b.box(c.x+s*w-.03,c.y-.03,.80,c.x+s*w+.03,c.y+.03,c.z+.05,'s_wood',(.8,.75,.7))
        b.box(c.x-w-.06,c.y-.025,c.z-.10,c.x+w+.06,c.y+.025,c.z-.03,'s_wood',(.7,.65,.6)); b.box(c.x-w-.05,c.y-.02,.86,c.x+w+.05,c.y+.02,.92,'s_wood',(.7,.65,.6))
    # caisse de fusées
    cx,cy,cz=8.25,-3.75,.80; b.M=TR(cx,cy,cz)@RZ(24)
    for z in (0,.13,.26):
        for s in (-1,1): b.box(-.36,s*.24-.012,z+.01,.36,s*.24+.012,z+.115,'s_wood'); b.box(s*.36-.012,-.24,z+.01,s*.36+.012,.24,z+.115,'s_wood',(.92,.9,.85))
    b.box(-.35,-.23,.0,.35,.23,.02,'s_wood')
    for i,(x,y,c) in enumerate(((-.22,-.10,'r_red'),(-.05,.08,'r_black'),(.12,-.09,'r_gold'),(.25,.10,'r_red'),(-.20,.13,'r_gold'))):
        b.cyl(x,y,.03,.50,.055,.055,24,c); b.lathe(x,y,[(.062,.50),(.030,.60),(0,.67)],24,'r_gold' if c!='r_gold' else 'r_red'); b.cyl(x,y,.30,.36,.0565,.0565,24,'r_gold' if c!='r_gold' else 'r_black',cap=False)
    b.M=None; o=b.obj('props')
    # sac BUR-TOS
    m,nt=newmat('sac'); g=NT(nt); im=bpy.data.images.load(TX+'logo_disc.png'); t=g.n('ShaderNodeTexImage',image=im,extension='CLIP',i={'Vector':g.n('ShaderNodeUVMap',uv_map='bag').outputs[0]}); nz=g.n('ShaderNodeTexNoise',i={'Vector':g.n('ShaderNodeTexCoord').outputs['Object'],'Scale':9.,'Detail':4}).outputs[0]; c=g.mixc((.50,.32,.155),t.outputs[0],t.outputs[1],'MIX')
    g.out(g.n('ShaderNodeBsdfPrincipled',i={'Base Color':c,'Roughness':.72,'Normal':g.n('ShaderNodeBump',i={'Strength':.5,'Distance':.03,'Height':nz}).outputs[0]}).outputs[0])
    w,d,h=.19,.115,.46; s=MB(); s.M=TR(10.92,-3.55,.80)@RZ(7); N=14; r=random.Random(4)
    def shell(z): 
        k=1-.05*(z/h)**2; zz=.012*math.sin(z*30); return [(-w*k,-d*k+zz),(0,-d*k-.012+zz*.6),(w*k,-d*k-zz),(w*k-.012*(z/h)*1.6,0),(w*k,d*k),(0,d*k+.01),(-w*k,d*k),(-w*k+.012*(z/h)*1.6,0)]
    vs=[(x,y,h*i/N) for i in range(N+1) for x,y in shell(h*i/N)]; s.add(vs,[(8*i+j,8*i+(j+1)%8,8*(i+1)+(j+1)%8,8*(i+1)+j) for i in range(N) for j in range(8)],'sac',smooth=False)
    s.box(-w*.96,-.012,h-.005,w*.96,.012,h+.055,'sac'); s.quad((-w*.95,-d*.95,h),(w*.95,-d*.95,h),(w*.95,0,h+.02),(-w*.95,0,h+.02),'sac'); s.quad((-w*.95,0,h+.02),(w*.95,0,h+.02),(w*.95,d*.95,h),(-w*.95,d*.95,h),'sac')
    q=s.obj('bag'); me=q.data; uv=me.uv_layers.new(name='bag'); iM=s.M.inverted()
    for p in me.polygons:
        n=iM.to_3x3()@p.normal
        for li in p.loop_indices: v=iM@me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv=((v.x/.31+.5),((v.z-.235)/.31+.5)) if n.y<-.75 and p.index<8*N else (-5,-5)
    return o,q
def fuse_curve(P0,D0):
    """mèche : de la tuyère au sol, vers la caméra"""
    Q=frame(D0); M=Matrix.Translation(P0)@Q.to_4x4(); a=M@Vector((0,0,-.45)); pts=[a,a+Vector((.05,-.10,-.14)),Vector((a.x+.17,a.y-.20,.835)),Vector((a.x+.34,a.y-.42,.815)),Vector((a.x+.50,a.y-.55,.815)),Vector((a.x+.74,a.y-.60,.815)),Vector((a.x+.92,a.y-.76,.815))]
    out=[]
    for i in range(len(pts)-1):
        p0=pts[max(i-1,0)];p1=pts[i];p2=pts[i+1];p3=pts[min(i+2,len(pts)-1)]
        for k in range(12): t=k/12; out.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t**3))
    return out+[pts[-1]]
def tube(name,pts,r,mat,n=8):
    b=MB(); k=len(pts); v=[]
    for i,p in enumerate(pts):
        d=(pts[min(i+1,k-1)]-pts[max(i-1,0)]).normalized(); u=d.cross(Vector((0,0,1)));u=u.normalized() if u.length>1e-3 else Vector((1,0,0)); w=d.cross(u); v+=[tuple(p+(u*math.cos(2*pi*j/n)+w*math.sin(2*pi*j/n))*r) for j in range(n)]
    b.add(v,[(n*i+j,n*i+(j+1)%n,n*(i+1)+(j+1)%n,n*(i+1)+j) for i in range(k-1) for j in range(n)]+[tuple(range(n)),tuple(range(n*(k-1),n*k))],mat,smooth=True); return b.obj(name)
