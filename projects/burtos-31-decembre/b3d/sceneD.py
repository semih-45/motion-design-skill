"""24-34 : la Loire, les plateaux lumineux et la ville ; les produits officiels et leurs noms sont ajoutés au compositing (photos exactes)"""
exec(open('/work/burtos/b3d/base.py').read())
from prod2 import *
import fxD
flat('pl_noir',(.010,.008,.010),.14,0,False,coat=1.); emit('ringn',5.0,(1,.52,.12),False)
for n_ in ('toue5','toue4'): bpy.data.objects[n_].hide_render=True
def ring(b_,r,z,q,mat,n=96,m=8): b_.lathe(0,0,[(r+q*math.cos(2*pi*j/m),z+q*math.sin(2*pi*j/m)) for j in range(m+1)],n,mat)
for i,n_ in enumerate(FOODS):
    x,y=PD[i]; r=WD[i]*.62; b_=MB(); b_.lathe(0,0,[(r*1.05,-.5),(r*1.05,.22),(r*.98,.30),(r*.98,.80),(r*1.0,.86),(r*1.0,1.04),(r*.97,ZP-.01),(0,ZP)],96,'pl_noir'); ring(b_,r*1.0,.95,.055,'ringn'); ring(b_,r*1.055,.12,.05,'ringn'); p=b_.obj('pl_'+n_); p.location=(x,y,0)
SHOW=fxD.show()
RN=[q for q in MATS['ringn'].node_tree.nodes if q.type=='EMISSION'][0]
def pulse(b):
    """les anneaux des plateaux s'allument plus fort à chaque coup, comme un haut-parleur"""
    v=0.
    for t0,g in [(t_,1.) for t_ in T0]+[(t_+AC,.55) for t_ in T0]+[(RC0+k*RCP,.8) for k in range(8)]:
        if b>=t0-.02: v=max(v,g*math.exp(-max(0,b-t0)*BT/.085))
    return v
def after(b,f,t): RN.inputs['Strength'].default_value=5.*(1+1.5*pulse(b)); fireworks(SHOW,(),t,gain=1.0)
run(lambda b,g_:None,after)
