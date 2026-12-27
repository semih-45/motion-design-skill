import numpy as np, cv2, sys, time, onnxruntime as ort
so=ort.SessionOptions(); so.intra_op_num_threads=4; so.enable_cpu_mem_arena=False; so.enable_mem_pattern=False
sess=ort.InferenceSession('models/birefnet.onnx',so,providers=['CPUExecutionProvider']); mean=np.array([.485,.456,.406]); std=np.array([.229,.224,.225])
n=sys.argv[1]; im=cv2.imread(f'hd/{n}_x4.png'); H,W=im.shape[:2]
x=cv2.resize(im,(1024,1024),interpolation=cv2.INTER_AREA)[:,:,::-1].astype(np.float32)/255; x=((x-mean)/std).transpose(2,0,1)[None].astype(np.float32)
o=sess.run(None,{sess.get_inputs()[0].name:x})[-1][0,0]
if o.min()<0 or o.max()>1: o=1/(1+np.exp(-o))
cv2.imwrite(f'hd/{n}_m.png',(cv2.resize(o,(W,H),interpolation=cv2.INTER_CUBIC).clip(0,1)*255).astype(np.uint8)); print('matte',n,flush=True)
