import sys; sys.path.insert(0,'/work/burtos/b3d')
from lib import *
R=random.Random(45)
RZ=lambda a:Matrix.Rotation(math.radians(a),4,'Z'); TR=lambda x,y,z=0:Matrix.Translation((x,y,z))
def lin(h): h=h.lstrip('#'); return tuple(((int(h[i:i+2],16)/255)**2.2) for i in (0,2,4))
WARM=[(1,.60,.26),(1,.68,.36),(1,.52,.20),(1,.76,.50),(1,.64,.30)]
def wcol(r,p=.5,party=.06):
    if r.random()>p: return None
    c=r.choice(WARM) if r.random()>party else r.choice([(.45,.60,1),(1,.30,.62),(.62,.35,1),(.35,.85,1)])
    k=r.uniform(.35,1.25); return tuple(x*k for x in c)
# ---------------------------------------------------------------- briques d'architecture
def gothic(w,hs,n=6,k=1.0):
    r=w*k; a=math.acos((r-w/2)/r); p=[(-w/2,0),(-w/2,hs)]
    p+=[(r-w/2-r*math.cos(a*i/n),hs+r*math.sin(a*i/n)) for i in range(1,n+1)]
    q=[(-x,z) for x,z in p[:-1]][::-1]; return p+q
def round_arch(w,hs,h,n=14): return [(-w/2,0),(-w/2,hs)]+[(-w/2*math.cos(pi*i/n),hs+h*math.sin(pi*i/n)) for i in range(1,n)]+[(w/2,hs),(w/2,0)]
def band(mb,cx,cz,inner,t,y0,y1,mat,col=(1,1,1)):
    """encadrement en relief autour d'une ouverture (inner = contour ouvert en bas)"""
    n=len(inner); xs=[p[0] for p in inner]; zc=0; W2=max(xs); H=max(p[1] for p in inner); kx=(W2+t)/W2; kz=(H+t)/H
    o=[(x*kx,z*kz) for x,z in inner]
    vs=[(cx+x,y0,cz+z) for x,z in inner]+[(cx+x,y0,cz+z) for x,z in o]+[(cx+x,y1,cz+z) for x,z in inner]+[(cx+x,y1,cz+z) for x,z in o]
    f=[]
    for i in range(n-1): f+=[(i,i+1,n+i+1,n+i),(n+i,n+i+1,3*n+i+1,3*n+i),(i+1,i,2*n+i,2*n+i+1)]
    mb.add(vs,f,mat,col)
def arcade(mb,x0,x1,z0,z1,n,pier,hs,y,th,mat,shape='g',col=(1,1,1),rise=None,seg=7):
    """mur percé de n arcs ; faces avant/arrière + intrados"""
    W_=x1-x0; sp=(W_-pier)/n; w=sp-pier
    for j in range(n+1):
        a=x0+j*sp; mb.box(a,y,z0,a+pier,y+th,z1,mat,col,skip='bt')
    for j in range(n):
        cx=x0+pier+w/2+j*sp; p=gothic(w,hs,seg) if shape=='g' else round_arch(w,hs,rise or w/2,2*seg); p=p[1:-1]
        k=len(p); A=[(cx+x,y,z0+z) for x,z in p]; T=[(cx+x,y,z1) for x,z in p]; B=[(cx+x,y+th,z0+z) for x,z in p]; U=[(cx+x,y+th,z1) for x,z in p]
        vs=A+T+B+U; f=[]
        for i in range(k-1): f+=[(i,i+1,k+i+1,k+i),(2*k+i+1,2*k+i,3*k+i,3*k+i+1),(i+1,i,2*k+i,2*k+i+1)]
        mb.add(vs,f,mat,col)
def balustrade(mb,x0,x1,y,z,h=1.0,step=.55,mat='trim',col=(1,1,1),th=.22):
    mb.box(x0,y-th/2,z,x1,y+th/2,z+.12,mat,col); mb.box(x0,y-th/2,z+h-.14,x1,y+th/2,z+h,mat,col); n=max(2,int((x1-x0)/step))
    for i in range(n+1):
        x=x0+(x1-x0)*i/n; mb.cyl(x,y,z+.1,z+h-.1,.075,.075,5,mat,col,False)
def pinnacle(mb,x,y,z,s,h,mat,col=(1,1,1)):
    mb.box(x-s/2,y-s/2,z,x+s/2,y+s/2,z+h*.38,mat,col,skip='b'); 
    mb.box(x-s*.62,y-s*.62,z+h*.36,x+s*.62,y+s*.62,z+h*.42,mat,col); mb.cyl(x,y,z+h*.42,z+h,s*.62,0,4,mat,col,False,False,pi/4)
    for k in range(3): zz=z+h*(.52+.14*k); q=s*.62*(1-(.10+.14*k)/.58); mb.box(x-q*1.0,y-.06*s,zz,x+q*1.0,y+.06*s,zz+.08*s,mat,col); mb.box(x-.06*s,y-q,zz,x+.06*s,y+q,zz+.08*s,mat,col)
def window(mb,cx,zb,w,h,lit,frame,shut=None,arch=False,y=0,simple=False,wm='win'):
    if lit: mb.quad((cx-w/2,y-.015,zb),(cx+w/2,y-.015,zb),(cx+w/2,y-.015,zb+h),(cx-w/2,y-.015,zb+h),wm,lit)
    else: mb.quad((cx-w/2,y-.015,zb),(cx+w/2,y-.015,zb),(cx+w/2,y-.015,zb+h),(cx-w/2,y-.015,zb+h),'dark')
    if simple: return
    t=.13; mb.box(cx-w/2-t,y-.09,zb-.02,cx-w/2,y,zb+h,'trim',frame,skip='kb'); mb.box(cx+w/2,y-.09,zb-.02,cx+w/2+t,y,zb+h,'trim',frame,skip='kb')
    mb.box(cx-w/2-t-.04,y-.12,zb+h,cx+w/2+t+.04,y,zb+h+.2,'trim',frame,skip='k'); mb.box(cx-w/2-t-.06,y-.2,zb-.16,cx+w/2+t+.06,y,zb,'trim',frame,skip='k')
    mb.box(cx-.035,y-.05,zb,cx+.035,y,zb+h,'white',(.8,.8,.8),skip='kbt')
    for q in (.36,.70): mb.box(cx-w/2,y-.045,zb+h*q,cx+w/2,y,zb+h*q+.045,'white',(.8,.8,.8),skip='klr')
    if shut:
        for s in (-1,1): a=cx+s*(w/2+t+.02); b=a+s*w*.46; mb.box(min(a,b),y-.07,zb,max(a,b),y-.01,zb+h,'paint',shut,skip='k')
WALLS=[lin(c) for c in ('e9dcc3','efe6d2','d9c7a6','e6d3b5','f1e9dc','d8c3a5','e3d2c0','cdbb9d','ead9b8')]
SHUT=[lin(c) for c in ('5d6f7a','7b8f93','8a9a8a','a33b2e','f2efe6','3f5666','8f8468','6d2f28')]
TIMB=[lin(c) for c in ('5b2a1c','3c2417','7a3b22','2f3f45','6b1f1a','4b3a2a')]
def roofgable(mb,w,d,H,pitch,ov=.35,mat='slate',col=(1,1,1)):
    r=(d/2+ov)*math.tan(math.radians(pitch)); z0=H-ov*0
    mb.quad((-.05,-ov,z0),(w+.05,-ov,z0),(w+.05,d/2,z0+r),(-.05,d/2,z0+r),mat,col); mb.quad((w+.05,d+ov,z0),(-.05,d+ov,z0),(-.05,d/2,z0+r),(w+.05,d/2,z0+r),mat,col)
    for x in (0,w): mb.poly([(x,0,z0),(x,d,z0),(x,d/2,z0+r-.2)],'plaster',(.8,.72,.6))
    mb.box(-.05,d/2-.12,z0+r-.12,w+.05,d/2+.12,z0+r+.1,'zinc'); mb.box(-.02,-ov-.12,z0-.1,w+.02,-ov+.03,z0+.06,'zinc'); return r
def house(mb,w,d,fl,r,style=None,shop=True,plit=.5):
    h0,hf=4.0,3.15; H=h0+hf*fl; col=r.choice(WALLS); k=r.uniform(.75,1.0); col=tuple(c*k for c in col); frame=tuple(min(1,c*1.12) for c in col); style=style or r.choice('ssst')
    timb=r.choice(TIMB); mb.box(0,0,0,w,d,H,'plaster',col,skip='bt'); n=max(2,round(w/2.35)); sp=w/n; ww=min(1.2,sp*.52)
    if style=='t':                                  # maison à pans de bois
        for f in range(fl+1):
            z=h0+hf*f-.13; mb.box(0,-.14,z,w,0,z+.27,'paint',timb)
        for i in range(n+1):
            x=min(max(i*sp,.1),w-.1); mb.box(x-.1,-.10,h0,x+.1,0,H,'paint',timb,skip='kbt')
        for f in range(fl):
            z=h0+hf*f; mb.box(0,-.09,z+.78,w,0,z+.92,'paint',timb,skip='k')
            for i in range(n):
                x=(i+.5)*sp
                for s in (-1,1): a=x+s*sp*.44; b=x+s*ww*.62; mb.add([(a-.07,-.08,z+.1),(a+.07,-.08,z+.1),(b+.07,-.08,z+.8),(b-.07,-.08,z+.8)],[(0,1,2,3)],'paint',timb)
    for f in range(fl):
        z=h0+hf*f; hh=2.0 if f<fl-1 else 1.7; sh=r.choice(SHUT) if f==0 else sh
        if style!='t': mb.box(0,-.09,z-.1,w,0,z+.1,'trim',frame,skip='k')
        for i in range(n): window(mb,(i+.5)*sp,z+(.62 if style!='t' else .95),ww,hh if style!='t' else 1.7,wcol(r,plit),frame,sh if style=='s' and sp>2.1 else None)
        if style=='b' and f==0:
            mb.box(.4,-1.0,z-.05,w-.4,0,z+.1,'trim',frame); 
    if shop:                                         # rez-de-chaussée commerçant
        fc=r.choice(TIMB+[lin('1f2a33'),lin('7d1f1a'),lin('24382c'),lin('1a1a1a')]); g=r.choice(WARM); kk=r.uniform(.7,1.5); g=tuple(c*kk for c in g)
        mb.box(.25,-.16,0,w-.25,0,3.55,'paint',fc,skip='k'); m=max(2,round(w/1.7)); s2=(w-.8)/m
        for i in range(m): a=.4+i*s2+.08; b=a+s2-.16; mb.quad((a,-.175,.55 if i!=m//2 else .1),(b,-.175,.55 if i!=m//2 else .1),(b,-.175,2.7),(a,-.175,2.7),'win',g)
        if r.random()<.6:
            ac=[r.choice([lin('b3261e'),lin('1f4d3a'),lin('e0a400'),lin('2a3f66')]),lin('f1ece0')]; q=max(6,int(w/.45))
            for i in range(q): a=.3+(w-.6)*i/q; b=.3+(w-.6)*(i+1)/q; mb.quad((a,-1.35,2.55),(b,-1.35,2.55),(b,-.15,3.15),(a,-.15,3.15),'paint',ac[i%2]); mb.quad((a,-1.35,2.33),(b,-1.35,2.33),(b,-1.35,2.55),(a,-1.35,2.55),'paint',ac[i%2])
    else:
        for i in range(n):
            if i==n//2: mb.box((i+.5)*sp-.65,-.08,0,(i+.5)*sp+.65,0,2.7,'paint',r.choice(SHUT),skip='k')
            else: window(mb,(i+.5)*sp,1.1,ww,1.9,wcol(r,plit),frame)
    mb.box(-.02,-.3,H-.12,w+.02,.0,H+.12,'trim',frame,skip='k'); p=r.uniform(46,56); rr=roofgable(mb,w,d,H+.1,p)
    t=math.tan(math.radians(p)); nd=max(1,n-1) if r.random()<.7 else max(1,n//2)
    for i in range(nd):                              # lucarnes
        x=(i+1)*w/(nd+1); y0=.75; zb=H+.1+(y0+.35)*t-.25; dw,dh=1.25,1.55; ye=y0+dh/t+.3
        mb.box(x-dw/2,y0,zb-.5,x+dw/2,ye+.4,zb+dh,'zinc',(.9,.95,1),skip='bk'); window(mb,x,zb+.12,.85,1.25,wcol(r,plit*1.1),(.75,.72,.66),None,False,y0)
        for s in (-1,1): mb.add([(x+s*(dw/2+.15),y0-.2,zb+dh-.05),(x,y0-.2,zb+dh+.62),(x,ye+1.3,zb+dh+.62),(x+s*(dw/2+.15),ye+.9,zb+dh-.05)],[(0,1,2,3)],'slate')
        mb.poly([(x-dw/2-.1,y0-.05,zb+dh),(x+dw/2+.1,y0-.05,zb+dh),(x,y0-.05,zb+dh+.58)],'trim',frame)
    for x in (.35,w-.35):
        if r.random()<.75:
            y=d/2+r.uniform(-1.2,1.2); mb.box(x-.32,y-.75,H,x+.32,y+.75,H+rr+1.3,'brick',(1,1,1)); mb.box(x-.4,y-.83,H+rr+1.25,x+.4,y+.83,H+rr+1.42,'trim',(.6,.56,.5))
            for q in (-.45,0,.45): mb.cyl(x,y+q,H+rr+1.42,H+rr+1.85,.13,.10,6,'brick',(1.2,.8,.6))
    return H
def block(mb,w,d,h,r,plit=.42):
    """immeuble lointain simplifié"""
    c=r.choice(WALLS); k=r.uniform(.6,.9); mb.box(0,0,-3,w,d,h,'plaster',tuple(x*k for x in c),skip='b'); p=r.uniform(40,54); rr=roofgable(mb,w,d,h,p); fl=int(h/3.1); n=max(2,int(w/2.5)); m=max(2,int(d/2.8))
    for f in range(fl):
        z=.9+f*3.1
        for i in range(n): window(mb,(i+.5)*w/n,z,1.1,1.75,wcol(r,plit),None,simple=True,wm='winf')
        for i in range(m):
            y=(i+.5)*d/m
            for x,s in ((-.015,-1),(w+.015,1)):
                L=wcol(r,plit); q=[(x,y-.5,z),(x,y+.5,z),(x,y+.5,z+1.75),(x,y-.5,z+1.75)]; mb.add(q,[(0,1,2,3)],'winf' if L else 'dark',L or (1,1,1))
    t=math.tan(math.radians(p))
    for i in range(max(1,n//2)):
        x=(i+.5)*w/max(1,n//2); mb.box(x-.6,.9,h,x+.6,3.2,h+1.0*t+1.3,'zinc',(.9,.95,1),skip='bk'); window(mb,x,h+1.0*t-.2,.85,1.2,wcol(r,plit),None,y=.9,simple=True,wm='winf')
    mb.box(w-.9,d/2-.6,h,w-.3,d/2+.6,h+rr+1.2,'brick'); 
# ---------------------------------------------------------------- cathédrale Sainte-Croix
def rose(mb,cx,cz,rad,y,mat='stoneC'):
    N=48; P=[(cx+rad*math.cos(2*pi*i/N),cz+rad*math.sin(2*pi*i/N)) for i in range(N)]
    cols=[(.55,.75,1.6),(1.6,.5,.35),(1.7,1.05,.35),(.8,.55,1.7)]
    for i in range(N):
        a,b=P[i],P[(i+1)%N]; mid=lambda p,k:(cx+(p[0]-cx)*k,y-.05,cz+(p[1]-cz)*k); c1=cols[(i//4)%2]; c2=cols[2+(i//2)%2]
        mb.quad(mid(a,.45),mid(b,.45),mid(b,1),mid(a,1),'win',tuple(x*1.3 for x in c1)); mb.quad(mid(a,.02),mid(b,.02),mid(b,.45),mid(a,.45),'win',tuple(x*1.3 for x in c2))
    def ring(r0,r1,yy,th):
        n=N; v=[(cx+r*math.cos(2*pi*i/n),q,cz+r*math.sin(2*pi*i/n)) for r,q in ((r0,yy),(r1,yy),(r0,yy+th),(r1,yy+th)) for i in range(n)]
        mb.add(v,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[(n+i,n+(i+1)%n,3*n+(i+1)%n,3*n+i) for i in range(n)]+[((i+1)%n,i,2*n+i,2*n+(i+1)%n) for i in range(n)],mat)
    ring(rad,rad+.75,y-.75,.8); ring(rad*.96,rad*1.02,y-.4,.4); ring(rad*.42,rad*.50,y-.3,.3); ring(rad*.12,rad*.18,y-.3,.3)
    for i in range(12):
        a=2*pi*i/12; ca,sa=math.cos(a),math.sin(a); r0,r1,h=rad*.15,rad*.98,.10
        v=[(cx+r*ca-s*h*sa,q,cz+r*sa+s*h*ca) for q in (y-.28,y) for r,s in ((r0,-1),(r1,-1),(r1,1),(r0,1))]; mb.add(v,[(0,1,2,3),(0,4,5,1),(3,2,6,7)],mat)
        a+=pi/12; px,pz=cx+rad*.74*math.cos(a),cz+rad*.74*math.sin(a); n=14; q=rad*.17
        v=[(px+rr*math.cos(2*pi*k/n),y-.24,pz+rr*math.sin(2*pi*k/n)) for rr in (q,q*1.28) for k in range(n)]; mb.add(v,[(k,(k+1)%n,n+(k+1)%n,n+k) for k in range(n)],mat)
def tower_level(mb,cx,cy,s,z0,z1,n,pier,hs,th=.9,mat='stoneC',butt=1.6,pin=6):
    M0=mb.M
    for k in range(4):
        mb.M=(M0 or Matrix.Identity(4))@TR(cx,cy)@RZ(90*k); arcade(mb,-s/2,s/2,z0,z1,n,pier,hs,-s/2,th,mat)
        w=(s-pier)/n-pier
        for j in range(n):
            x=-s/2+pier+w/2+j*(s-pier)/n; band(mb,x,z0,[(a,b) for a,b in gothic(w,hs)],.28,-s/2-.28,-s/2+.05,mat); mb.box(x-.12,-s/2+.3,z0,x+.12,-s/2+.6,z0+hs+w*.5,mat,(1,1,1))
            for q in (.33,.66): mb.box(x-w/2,-s/2+.3,z0+hs*q,x+w/2,-s/2+.55,z0+hs*q+.25,mat)
            mb.poly([(x-w/2-.5,-s/2-.35,z0+hs+w*.55),(x+w/2+.5,-s/2-.35,z0+hs+w*.55),(x,-s/2-.35,z0+hs+w*1.75)],mat)   # gâble
        mb.box(-s/2-.35,-s/2-.35,z1-.5,s/2+.35,-s/2+.3,z1+.25,mat); balustrade(mb,-s/2,s/2,-s/2-.1,z1+.25,1.15,.62,mat)
        q=s/2+.1; mb.box(-q-butt*.55,-q-butt*.55,z0,-q+butt*.45,-q+butt*.45,z1+.2,mat); pinnacle(mb,-q,-q,z1+.2,butt*.8,pin,mat)
        for f in (.35,.7): zz=z0+(z1-z0)*f; mb.box(-q-butt*.7,-q-butt*.7,zz,-q+butt*.5,-q+butt*.5,zz+.35,mat)
    mb.M=M0
def cathedral(mb):
    m='stoneC'; S=15.5; TX=17.2; F=S/2           # demi-largeur des tours
    # socle + massif occidental
    mb.box(-TX-F-1.2,-1.2,-3,TX+F+1.2,20,.8,m); mb.box(-TX-F,0,0,TX+F,S,37,m,skip='b')
    for x in (-TX-F,-TX+F,TX-F,TX+F): 
        for z1,pr in ((16,3.0),(28,2.2),(37,1.4)): mb.box(x-1.1,-pr,0,x+1.1,0,z1,m,skip='bk'); mb.add([(x-1.1,-pr,z1),(x+1.1,-pr,z1),(x+1.1,0,z1+2),(x-1.1,0,z1+2)],[(0,1,2,3)],m)
        pinnacle(mb,x,-2.3,16,1.7,8,m); pinnacle(mb,x,-1.5,28,1.5,7,m)
    # cinq portails
    for x,w,hs in ((-TX,6.6,6.2),(-8.6 if 0 else -5.4,0,0),(0,8.4,7.2),(TX,6.6,6.2)):
        if not w: continue
        for k in range(4): g=gothic(w-k*1.0,hs-.1*k); band(mb,x,.8,g,.52,-1.6+.38*k,.1,m)
        g=gothic(w-3.4,hs-.35); mb.add([(x+a,-.10,.8+b) for a,b in g],[tuple(range(len(g)))],'win',(.8,.42,.16)); mb.box(x-w/2+1.7,-.2,.8,x+w/2-1.7,-.12,5.0,'wood',(.8,.45,.25)); mb.box(x-.25,-.5,.8,x+.25,-.1,5.4,m)
        h=.8+hs+w*.9; mb.poly([(x-w/2-1.1,-1.75,.8+hs+.6),(x+w/2+1.1,-1.75,.8+hs+.6),(x,-1.75,h+5.4)],m); rose(mb,x,.8+hs+w*.9+.9,1.0,-1.8); pinnacle(mb,x,-1.75,h+4.8,.7,3.2,m)
    mb.box(-TX-F-.4,-.8,17.4,TX+F+.4,.1,18.3,m); balustrade(mb,-TX-F,TX+F,-.6,18.3,1.3,.6,m)
    # rosaces
    for x,rd in ((-TX,3.7),(0,4.4),(TX,3.7)):
        rose(mb,x,25.2,rd,0); g=gothic(rd*2+3.0,4.6); band(mb,x,19.6,g,.5,-.55,.05,m)
    mb.box(-TX-F-.4,-.7,33.3,TX+F+.4,.1,34.1,m)
    arcade(mb,-TX-F,TX+F,34.1,40.6,21,.55,3.6,-.6,.7,m); mb.quad((-TX-F,.15,34.1),(TX+F,.15,34.1),(TX+F,.15,37),(-TX-F,.15,37),'win',(.75,.42,.17)); mb.box(-TX-F-.3,-.9,40.6,TX+F+.3,.4,41.3,m); balustrade(mb,-TX-F,TX+F,-.6,41.3,1.2,.6,m)
    for i in range(8): pinnacle(mb,-TX-F+(2*TX+2*F)*i/7,-.6,41.3,.8,4.4,m)
    # pignon de la nef entre les tours
    mb.poly([(-TX+F,2,40.6),(TX-F,2,40.6),(0,2,53)],m); rose(mb,0,45,2.2,2)
    # tours : deux étages ajourés + couronne
    for s in (-1,1):
        x=s*TX; mb.box(x-F,0,37,x+F,S,41,m,skip='b')
        tower_level(mb,x,F,S,41,57,3,1.5,8.2,butt=2.0,pin=8.5); mb.box(x-F,0,56.2,x+F,S,57,m); mb.box(x-4,F-4,41,x+4,F+4,42,m)
        tower_level(mb,x,F,S*.84,57,71,3,1.3,7.6,butt=1.7,pin=8); mb.box(x-F*.84,F-F*.84,70.2,x+F*.84,F+F*.84,71,m)
        n=16; r=4.9                               # la couronne : colonnade circulaire
        mb.cyl(x,F,71,72.2,r+.5,r+.5,32,m)
        for i in range(n): a=2*pi*i/n; mb.cyl(x+r*math.cos(a),F+r*math.sin(a),72.2,79.2,.34,.30,8,m,cap=False)
        mb.lathe(x,F,[(r+.55,79.0),(r+.7,79.4),(r+.7,80.1),(r+.35,80.3),(r-.4,80.3),(r-.4,79.0)],32,m); mb.cyl(x,F,72.2,79.6,2.2,2.2,12,m)
        for i in range(n): a=2*pi*(i+.5)/n; pinnacle(mb,x+r*math.cos(a),F+r*math.sin(a),80.2,.62,3.6,m)
        for i in range(n):                         # arceaux entre colonnes
            a0,a1=2*pi*i/n,2*pi*(i+1)/n; v=[]
            for k in range(7): t=k/6; a=a0+(a1-a0)*t; h=77.4+1.7*math.sin(pi*t)**.6; v+=[((r+.2)*math.cos(a)+x,(r+.2)*math.sin(a)+F,h),((r+.2)*math.cos(a)+x,(r+.2)*math.sin(a)+F,79.2)]
            mb.add(v,[(2*k,2*k+2,2*k+3,2*k+1) for k in range(6)],m)
    # nef, toits, arcs-boutants
    y0,y1=S,96; mb.box(-9,y0,0,9,y1,33,m,skip='bt'); mb.box(-21,y0,0,21,y1,15,m,skip='bt')
    for s in (-1,1): mb.quad((s*9.6,y0,33),(s*9.6,y1,33),(0,y1,49),(0,y0,49),'slate'); mb.quad((s*21.5,y0,15),(s*21.5,y1,15),(s*9,y1,20),(s*9,y0,20),'slate'); mb.M0=None
    mb.box(-.2,y0,48.9,.2,y1,49.5,'zinc')
    for i in range(11):
        y=y0+5+i*7.4
        for s in (-1,1):
            mb.box(s*21-1 if s>0 else -22,y-.7,0,s*21+1 if s>0 else -20,y+.7,23,m); pinnacle(mb,s*21,y,23,1.5,6.5,m); mb.box(s*9-.8 if s>0 else -9.2,y-.5,15,s*9+.2 if s>0 else -8.2,y+.5,34,m); pinnacle(mb,s*9.3,y,34,1.0,4,m)
            pts=[(s*(20-10.4*t),y-.35,21+8.5*t**.7) for t in [k/6 for k in range(7)]]; v=[]
            for p in pts: v+=[p,(p[0],p[1]+.7,p[2]),(p[0],p[1],p[2]-1.0),(p[0],p[1]+.7,p[2]-1.0)]
            mb.add(v,[q for k in range(6) for q in ((4*k,4*k+4,4*k+5,4*k+1),(4*k+2,4*k,4*k+4,4*k+6),(4*k+1,4*k+3,4*k+7,4*k+5))],m)
        if i<10:
            for s in (-1,1):
                yy=y+3.7
                for x,z,w,h in ((9.03,22,2.6,5.5),(21.03,4,2.8,6)):
                    g=gothic(w,h); mb.add([(s*x,yy+a,z+b) for a,b in g],[tuple(range(len(g)))],'win',(1.25,.62,.24))
    # flèche
    y=62; mb.lathe(0,y,[(3.6,45),(3.6,52),(3.0,53)],8,'lead',smooth=False); mb.lathe(0,y,[(2.5,53),(2.2,64),(2.6,64.6),(1.75,65.5),(1.0,82),(.42,98),(.05,108)],8,'lead',smooth=False)
    for i in range(8): a=2*pi*(i+.5)/8; pinnacle(mb,3.4*math.cos(a),y+3.4*math.sin(a),52.5,.55,7,'lead'); pinnacle(mb,2.4*math.cos(a),y+2.4*math.sin(a),64.4,.36,4.4,'lead')
    mb.box(-.06,y-.06,108,.06,y+.06,111,'gold'); mb.box(-.8,y-.06,109.6,.8,y+.06,109.75,'gold')
# ---------------------------------------------------------------- pont George-V
def bridge(mb,y0=70,y1=83,x0=-62,span=22.,pier=4.6,n=5,zt=9.2):
    m='stone'; L=n*span+(n-1)*pier; x0=-L/2; hs,ri=2.0,5.3; seg=20
    for j in range(n):
        cx=x0+span/2+j*(span+pier); p=[(-span/2*math.cos(pi*i/seg),hs+ri*math.sin(pi*i/seg)) for i in range(seg+1)]
        for y,sg in ((y0,1),(y1,-1)):
            v=[(cx+x,y,z) for x,z in p]+[(cx+x,y,zt) for x,z in p]; k=seg+1; mb.add(v,[(i,i+1,k+i+1,k+i) for i in range(seg)],m)
            q=[((x)*(1+.95/(span/2)),hs+(z-hs)*(1+.95/ri)) for x,z in p]; yy=y-.18*sg                      # claveaux
            for i in range(seg):
                e=.012; a,b,c,d=p[i],p[i+1],q[i+1],q[i]; g=lambda u,w,t:(cx+u[0]+(w[0]-u[0])*t,yy,u[1]+(w[1]-u[1])*t)
                mb.quad(g(a,b,.05),g(a,b,.95),g(d,c,.95),g(d,c,.05),'trim',(.92,.86,.74) if i%2 else (.82,.75,.63))
            v=[(cx+x,yy,z) for x,z in q]+[(cx+x,y,z) for x,z in q]; mb.add(v,[(i,i+1,k+i+1,k+i) for i in range(seg)],m)
        v=[(cx+x,y,z) for y in (y0-.18,y1+.18) for x,z in p]; k=seg+1; mb.add(v,[(i+1,i,k+i,k+i+1) for i in range(seg)],m,smooth=True)
    for j in range(n+1):
        a=x0-pier+j*(span+pier); b=a+pier; mb.box(a,y0,-2,b,y1,zt,m,skip='b'); c=(a+b)/2
        for y,sg in ((y0,-1),(y1,1)):
            N=10; pts=[(c-pier/2*math.cos(pi*i/N),y+sg*2.2*math.sin(pi*i/N)) for i in range(N+1)]
            v=[(x,yy,-2) for x,yy in pts]+[(x,yy,4.4) for x,yy in pts]; k=N+1; mb.add(v,[(i,i+1,k+i+1,k+i) for i in range(N)],m,smooth=True)
            v=[(c+(x-c)*1.08,y+(yy-y)*1.08,z) for z in (4.4,4.8) for x,yy in pts]+[(c+(x-c)*.35,y+(yy-y)*.15,6.6) for x,yy in pts]; mb.add(v,[(i,i+1,k+i+1,k+i) for i in range(N)]+[(k+i,k+i+1,2*k+i+1,2*k+i) for i in range(N)],'trim',(.9,.84,.72),smooth=False)
            # médaillon au-dessus des piles
            v=[(c+1.25*math.cos(2*pi*i/20),y+sg*.12,6.9+1.25*math.sin(2*pi*i/20)) for i in range(20)]
            if sg<0: mb.add(v,[tuple(range(20))],'trim',(.95,.88,.76)); mb.add([(c+(p[0]-c)*.72,y-.16,6.9+(p[2]-6.9)*.72) for p in v],[tuple(range(20))],'stone')
    X=L/2+pier; mb.box(-X-60,y0-.55,zt,X+60,y0+.4,zt+.55,'trim',(.95,.88,.76)); mb.box(-X-60,y1-.4,zt,X+60,y1+.55,zt+.55,'trim',(.95,.88,.76)); mb.box(-X-60,y0,zt-.2,X+60,y1,zt+.4,'cobble')
    M0=mb.M
    for y in (y0-.1,y1+.1):
        balustrade(mb,-X-10,X+10,y,zt+.5,1.15,.5,'trim',(.95,.88,.76))
        for j in range(n+1): c=x0-pier/2+j*(span+pier); mb.box(c-.75,y-.35,zt+.4,c+.75,y+.35,zt+1.85,'trim',(.95,.88,.76))
    for j in range(n+1): 
        c=x0-pier/2+j*(span+pier)
        if j<n: mb.box(c+pier/2+span/2-1.4,y0-.75,zt-.55,c+pier/2+span/2+1.4,y0-.1,zt+.6,'trim',(.95,.88,.76))
    mb.box(-X-60,y0-6,-2,-X-.01,y1+6,zt-.1,m); mb.box(X+.01,y0-6,-2,X+60,y1+6,zt-.1,m)
    return x0,span,pier,n
