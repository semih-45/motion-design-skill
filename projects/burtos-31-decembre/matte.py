import sys, time, numpy as np, onnxruntime as ort
from PIL import Image
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
sess=ort.InferenceSession('models/birefnet.onnx', so, providers=['CPUExecutionProvider'])
inp=sess.get_inputs()[0]; print(inp.name, inp.shape)
mean=np.array([.485,.456,.406]); std=np.array([.229,.224,.225])
for name in sys.argv[1:]:
    t=time.time()
    im=Image.open(name).convert('RGB'); W,H=im.size
    x=np.asarray(im.resize((1024,1024),Image.LANCZOS),dtype=np.float32)/255
    x=((x-mean)/std).transpose(2,0,1)[None].astype(np.float32)
    o=sess.run(None,{inp.name:x})[-1][0,0]
    o=1/(1+np.exp(-o)) if o.min()<0 or o.max()>1 else o
    m=Image.fromarray((np.clip(o,0,1)*255).astype(np.uint8)).resize((W,H),Image.LANCZOS)
    out='mattes/'+name.split('/')[-1].rsplit('.',1)[0]+'.png'; m.save(out)
    print(out, round(time.time()-t,1),'s', flush=True)
