import sys,time; sys.path.insert(0,'/work/burtos/b3d')
from lib import *
a=sys.argv[sys.argv.index('--')+1:]; tag=a[0]; spp=int(a[1]); th=int(a[2]); names=a[3:]
bpy.ops.wm.open_mainfile(filepath=W+'/b3d/city.blend')
if tag=='dawn':
    from sky import *
    for o in list(bpy.data.objects):
        if o.type=='LIGHT': bpy.data.objects.remove(o)
    for n_ in ('win','winf','bulb','lampg'):
        m=bpy.data.materials[n_]; m.node_tree.nodes.clear(); q=NT(m.node_tree); q.out(q.n('ShaderNodeBsdfDiffuse',i={'Color':(.2,.2,.2,1)}).outputs[0])
    nt=bpy.context.scene.world.node_tree; nt.nodes.clear(); q=NT(nt); q.n('ShaderNodeOutputWorld',i={0:q.n('ShaderNodeBackground',i={'Color':dawn_nodes(q),'Strength':1.0}).outputs[0]})
    el,az=math.radians(7.),math.radians(14.); light('SUN',(0,0,100),3.4,(1,.52,.24),name='soleil',angle=math.radians(1.2),target=(-math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el),100-math.sin(el)))
s=setup(64,64,spp,den=False,threads=th); c=s.cycles; c.use_adaptive_sampling=False; c.diffuse_bounces=2; c.max_bounces=3; c.sample_clamp_indirect=3; c.samples=spp
s.render.bake.target='VERTEX_COLORS'; s.render.bake.use_pass_direct=True; s.render.bake.use_pass_indirect=True; s.render.bake.use_pass_color=False
for n in names:
    t=time.time(); o=bpy.data.objects[n]; me=o.data; at=me.color_attributes.new('lm','FLOAT_COLOR','CORNER'); me.color_attributes.active_color=at
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'DIRECT','INDIRECT'}); nl=len(me.loops); v=np.empty(nl*4,np.float32); me.color_attributes['lm'].data.foreach_get('color',v); v=v.reshape(-1,4)[:,:3]
    # moyenne des coins partageant position + orientation (réduit le bruit)
    vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); co=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',co); co=co.reshape(-1,3)[vi]; no=np.empty(len(me.polygons)*3,np.float32); me.polygons.foreach_get('normal',no); lt=np.empty(len(me.polygons),np.int32); me.polygons.foreach_get('loop_total',lt); no=np.repeat(no.reshape(-1,3),lt,0)
    k=np.concatenate([np.round(co*50),np.round(no*4)],1).astype(np.int64); h=(k*np.array([73856093,19349663,83492791,15485863,32452843,49979687])).sum(1); u,inv=np.unique(h,return_inverse=True); cnt=np.bincount(inv); v=np.stack([np.bincount(inv,v[:,i])/cnt for i in range(3)],1)[inv].astype(np.float32)
    np.save(f'{W}/b3d/lm/{tag}_{n}.npy',v); print('BAKE',n,nl,round(time.time()-t,1),'s moyenne',v.mean(0).round(3),'max',v.max().round(1),flush=True)
