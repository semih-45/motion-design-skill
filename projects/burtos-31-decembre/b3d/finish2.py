"""city_night.blend -> city_all.blend : interrupteurs DIM (panne de lumière) et K (nuit -> aube)"""
import sys,glob; sys.path.insert(0,'/work/burtos/b3d')
from sky import *
bpy.ops.wm.open_mainfile(filepath=W+'/b3d/city_night.blend'); s=bpy.context.scene; done=set()
for f in glob.glob(f'{W}/b3d/lm/dawn_*.npy'):
    n=f.split('/')[-1][5:-4]; o=bpy.data.objects[n]; me=o.data; v=np.load(f); lu=v.max(1,keepdims=True); v=v/(1+lu/1.6)*1.15; a=me.attributes.new('lm2','FLOAT_COLOR','CORNER'); q=np.ones((len(v),4),np.float32); q[:,:3]=v; a.data.foreach_set('color',q.ravel()); done.add(n)
print('aube',sorted(done))
wh=bpy.data.objects['wheel'].data; a=wh.attributes.new('lm2','FLOAT_COLOR','CORNER'); a.data.foreach_set('color',np.tile(np.array([.36,.27,.28,1],np.float32),len(wh.loops)))
for m in bpy.data.materials:
    if not m.use_nodes: continue
    nt=m.node_tree; g=NT(nt); L=[n for n in nt.nodes if n.type=='ATTRIBUTE' and n.attribute_name=='lm']
    for n in L:
        to=[l.to_socket for l in n.outputs[0].links]; D=g.n('ShaderNodeValue'); D.name='DIM'; D.outputs[0].default_value=1.0; K=g.n('ShaderNodeValue'); K.name='K'; K.outputs[0].default_value=0.0
        nf=g.m('MULTIPLY',D.outputs[0],g.m('SUBTRACT',1.0,g.m('MULTIPLY',K.outputs[0],.55))); A=g.n('ShaderNodeVectorMath',operation='SCALE',i={0:n.outputs[0],3:nf}).outputs[0]; B=g.n('ShaderNodeVectorMath',operation='SCALE',i={0:g.attr('lm2').outputs[0],3:K.outputs[0]}).outputs[0]
        if m.name in('bark','metal'): B=g.n('ShaderNodeVectorMath',operation='SCALE',i={0:g.n('ShaderNodeRGB').outputs[0],3:K.outputs[0]}).outputs[0]; B.node.inputs[0].links[0].from_node.outputs[0].default_value=(.16,.11,.12,1)
        S=g.n('ShaderNodeVectorMath',operation='ADD',i={0:A,1:B}).outputs[0]
        for t in to: nt.links.new(S,t)
nt=s.world.node_tree; g=NT(nt); bg=nt.nodes['BG']; src=bg.inputs[0].links[0].from_socket; K=g.n('ShaderNodeValue'); K.name='K'; D=g.n('ShaderNodeValue'); D.name='DIM'; D.outputs[0].default_value=1.0
nt.links.new(g.mixc(g.n('ShaderNodeVectorMath',operation='SCALE',i={0:src,3:g.m('MULTIPLY_ADD',D.outputs[0],.55,.45)}).outputs[0],dawn_nodes(g),K.outputs[0],'MIX'),bg.inputs[0])
bpy.ops.wm.save_as_mainfile(filepath=f'{W}/b3d/city_all.blend',compress=False); print('OK')
