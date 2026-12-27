import OpenEXR,numpy as np
def read(p):
    f=OpenEXR.File(p); o={}
    for i,q in enumerate(f.parts):
        for k,c in q.channels.items(): o[k if k not in o else f'{k}#{i}']=np.asarray(c.pixels,np.float32)
        if len(f.parts)>1:
            n=q.name() if callable(getattr(q,'name',None)) else str(i)
            for k in list(q.channels): o[f'{n}|{k}']=np.asarray(q.channels[k].pixels,np.float32)
    return o
def rgb(p):
    d=read(p)
    for k,v in d.items():
        if v.ndim==3: return v[...,:3]
