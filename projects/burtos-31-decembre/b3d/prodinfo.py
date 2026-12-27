import sys,json; sys.path.insert(0,'/work/burtos/b3d'); from food import *
reset(); O={}
for n in FOOD:
    e=product(n); L=[(c.name.split('_L_')[-1].split('.')[0],round(c['z0'],3),round(c['th'],3)) for c in e.children]; za=[]
    for i,(q,z,t) in enumerate(L): za.append(t/2 if i==0 else za[-1]+(L[i-1][2]+t)/2*.74)
    H=max(z+t/2 for z,(q,_,t) in zip(za,L)); O[n]=dict(h=round(e['h'],3),lay=L,za=[round(z,3) for z in za],ha=round(H,3) if len(L)>1 else round(e['h'],3)); print(n,O[n])
json.dump(O,open(W+'/b3d/prod.json','w'))
