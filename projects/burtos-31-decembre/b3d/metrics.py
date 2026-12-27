import sys,json; sys.path.insert(0,'/work/burtos/b3d'); from lib import *
reset(); s=bpy.context.scene; F=bpy.data.fonts.load(W+'/fonts/LuckiestGuy-Regular.ttf'); O={}
def poly(txt,res=8):
    c=bpy.data.curves.new('t','FONT'); c.body=txt; c.font=F; c.size=1; c.align_x='CENTER'; c.resolution_u=res; o=bpy.data.objects.new('t',c); s.collection.objects.link(o); bpy.context.view_layer.update(); cu=o.to_curve(bpy.context.evaluated_depsgraph_get()); L=[]
    for sp in cu.splines:
        if sp.type!='BEZIER': L.append([tuple(p.co)[:2] for p in sp.points]); continue
        P=sp.bezier_points; n=len(P); q=[]
        for i in range(n):
            a,b=P[i],P[(i+1)%n]
            for k in range(res): t=k/res; u=1-t; v=a.co*u**3+a.handle_right*3*u*u*t+b.handle_left*3*u*t*t+b.co*t**3; q.append((v.x,v.y))
        L.append(q)
    o.to_curve_clear(); bpy.data.objects.remove(o); return L
for ch in "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZÉÈ?!'-→:.": 
    L=poly(ch)
    if not L: print('vide',ch); continue
    a=np.concatenate([np.array(l) for l in L]); O[ch]=dict(x0=float(a[:,0].min()),x1=float(a[:,0].max()),y0=float(a[:,1].min()),y1=float(a[:,1].max()),loops=[[list(map(float,p)) for p in l] for l in L])
json.dump(O,open(W+'/b3d/glyphs.json','w')); print({k:(round(v['x1']-v['x0'],3),round(v['y0'],3),round(v['y1'],3),len(v['loops'])) for k,v in O.items()})
