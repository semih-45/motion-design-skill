import numpy as np, OpenEXR
def ocean(N,L,lmin,lmax,wd,spread,p,seed):
    """pentes (dh/dx, dh/dy) d'une surface d'eau périodique de côté L m"""
    r=np.random.default_rng(seed); k=2*np.pi*np.fft.fftfreq(N,L/N); kx,ky=np.meshgrid(k,k); K=np.hypot(kx,ky); K[0,0]=1; lam=2*np.pi/K
    c=np.abs((kx*np.cos(wd)+ky*np.sin(wd))/K)**spread; A=K**(-p)*np.sqrt(c+.12)*np.exp(-(lmin/lam)**2)*np.exp(-(lam/lmax)**2); A[0,0]=0
    H=A*(r.normal(size=(N,N))+1j*r.normal(size=(N,N))); sx=np.fft.ifft2(1j*kx*H).real; sy=np.fft.ifft2(1j*ky*H).real; s=np.sqrt((sx**2+sy**2).mean()/2); return sx/s,sy/s,np.fft.ifft2(H).real
def save(n,sx,sy,h): 
    h=(h-h.min())/(h.max()-h.min()); a=np.stack([sx,sy,h],-1).astype(np.float16)[::-1]; OpenEXR.File({'compression':OpenEXR.ZIP_COMPRESSION,'type':OpenEXR.scanlineimage},{'RGB':a.copy()}).write(n)
save('wa.exr',*ocean(2048,34.,.35,7.,1.2,1.6,2.0,3)); save('wb.exr',*ocean(2048,7.,.03,.9,.5,.8,1.8,8)); print('ok')
