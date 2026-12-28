"""planche des 8 produits pour montrer le résultat (sans repères) : planche.py sortie DOSSIER LARGEUR COLONNES images SCENE"""
import sys,os; os.environ['SRMIX']='0'; sys.path.insert(0,'/work/burtos/b3d')
import cv2,numpy as np; from concurrent.futures import ProcessPoolExecutor as PE
def one(a):
    import comp,comp2; d,f,W,sh=a; S=comp.SHOTS[sh](); return comp.frame(S,f,f'{d}/{f:05d}.exr',W,W*16//9)[...,::-1].copy()
if __name__=='__main__':
    o,d,W,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); fs=[int(x) for x in sys.argv[5].split(',')]
    with PE(3) as ex: im=list(ex.map(one,[(d,f,W,sys.argv[6]) for f in fs]))
    im+=[np.zeros_like(im[0])]*((-len(im))%n)                        # dernière ligne complétée
    cv2.imwrite(o,np.vstack([np.hstack(im[i:i+n]) for i in range(0,len(im),n)]))
