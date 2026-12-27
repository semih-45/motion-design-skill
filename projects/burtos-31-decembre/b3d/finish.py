"""city.blend + lumière précalculée -> city_night.blend (plus aucune lampe statique)"""
import sys,glob; sys.path.insert(0,'/work/burtos/b3d')
from lib import *
tag=sys.argv[-1]; bpy.ops.wm.open_mainfile(filepath=W+'/b3d/city.blend'); s=bpy.context.scene
done=set()
for f in glob.glob(f'{W}/b3d/lm/{tag}_*.npy'):
    n=f.split('/')[-1][len(tag)+1:-4]; o=bpy.data.objects[n]; me=o.data; v=np.load(f); a=me.attributes.new('lm','FLOAT_COLOR','CORNER'); q=np.ones((len(v),4),np.float32); lu=v.max(1,keepdims=True); v=v**1.35*.8 if n=='bridge' else v; lu=v.max(1,keepdims=True); q[:,:3]=v/(1+lu/(.34 if n=='bridge' else 1.3))*(.62 if n=='bridge' else 1.25 if n in('far','rowN1','rowN2','rowR1','rowL1') else 1.1); a.data.foreach_set('color',q.ravel()); done.add(n)
print('objets éclairés',len(done))
def baked(name,wet=0,amb=(0,0,0)):
    """albédo (texture x teinte) x lumière stockée, + lumières dynamiques (fusée, bouquets)"""
    m=bpy.data.materials.get(name)
    if m is None: return
    nt=m.node_tree; old={n.type:n for n in nt.nodes}; tex=m.get('tex'); g=NT(nt); col=None
    if not tex:                                     # couleur simple : on récupère la teinte d'origine
        p=old['BSDF_PRINCIPLED']; x=[n for n in nt.nodes if n.type=='MIX']; col=tuple(x[0].inputs[7].default_value[:3]) if x else tuple(p.inputs[0].default_value[:3]); att=bool(x)
    nt.nodes.clear()
    if tex:
        v=g.n('ShaderNodeMapping',i={'Vector':g.n('ShaderNodeUVMap',uv_map='uv').outputs[0],'Scale':(1/m['size'],)*3}).outputs[0]; p=TEX+tex+'/'; d=g.img(p+'diff.jpg',vec=v).outputs[0]
        if m['sat']!=1 or m['val']!=1: d=g.n('ShaderNodeHueSaturation',i={'Color':d,'Saturation':m['sat'],'Value':m['val']}).outputs[0]
        d=g.mixc(g.mixc(d,tuple(m['tint'])),g.attr('col').outputs[0])
    else: d=g.mixc(g.attr('col').outputs[0],col) if att else g.mixc((*col,1),(1,1,1))
    L=g.attr('lm').outputs[0]
    if any(amb): L=g.mixc(L,amb,1,'ADD')
    e=g.n('ShaderNodeEmission',i={'Color':g.mixc(d,L),'Strength':1.0}).outputs[0]; df=g.n('ShaderNodeBsdfDiffuse',i={'Color':d}).outputs[0]; sh=g.n('ShaderNodeAddShader',i={0:e,1:df}).outputs[0]
    if wet:
        h=g.img(TEX+tex+'/disp.jpg',True,v).outputs[0]; b=g.n('ShaderNodeBump',i={'Strength':.5,'Distance':.02,'Height':h}).outputs[0]
        gl=g.n('ShaderNodeBsdfGlossy',i={'Color':(1,1,1,1),'Roughness':.24,'Normal':b}).outputs[0]; sh=g.n('ShaderNodeMixShader',i={0:g.m('MULTIPLY',g.n('ShaderNodeFresnel',i={'IOR':1.45,'Normal':b}).outputs[0],wet),1:sh,2:gl}).outputs[0]
    g.out(sh); m.cycles.emission_sampling='NONE'
for n in ('stone','stoneC','slate','plaster','brick','wood','trim','white','paint','zinc','lead','gold','sand','grass'): baked(n)
baked('cobble',wet=1.0); 
for n,c in (('metal',(.012,.010,.012)),('bark',(.030,.020,.016))): baked(n,amb=c)
# objets non précalculés (arbres, roue, lampadaires) : lumière d'ambiance constante
for n in ('win','winf','bulb','lampg'): bpy.data.materials[n].cycles.emission_sampling='NONE'
for o in list(bpy.data.objects):
    if o.type=='LIGHT': bpy.data.objects.remove(o)
wh=bpy.data.objects['wheel'].data; a=wh.attributes.new('lm','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.tile(np.array([.40,.26,.16,1],np.float32),len(wh.loops)))
wd=s.world; wd.cycles_visibility.diffuse=False; wd.cycles.sampling_method='NONE'
bpy.ops.wm.save_as_mainfile(filepath=f'{W}/b3d/city_{tag}.blend',compress=False); print('OK')
