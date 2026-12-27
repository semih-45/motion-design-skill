"""scène I (54-60) : le logo se lève comme le soleil, 3 burgers sur la cale, les infos"""
import numpy as np,fx,fxE
B=.569925; AZL=np.radians(-16.5); DL=600.; RL=np.tan(np.radians(11.8))*DL
DIR=np.array([np.sin(AZL),np.cos(AZL),0.]); RIG=np.array([np.cos(AZL),-np.sin(AZL),0.]); CE=np.array([11.25,-9.1,0.])
def ease(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def el(b):
    """hauteur du logo-soleil (degrés)"""
    u=np.clip((b-54.0)/2.0,0,1); return float(-12+41.0*(1-(1-u)**2.4)+(1.1*np.exp(-(b-56)*3.2)*np.sin((b-56)*9) if b>56 else 0))
def K(b): return float(.30+.52*ease((b-54.0)/1.9))
def center(b,c): return np.asarray(c)+DIR*DL+np.array([0,0,DL*np.tan(np.radians(el(b)))])
POS=[CE+DIR*2.50-RIG*.67,CE+DIR*2.50+RIG*.67,CE+DIR*2.40]            # gauche, droite, centre
LAND=[55.0,55.5,56.0]; TRIO=['spicy','montagnard','mac10']; LAR=[.46,.46,.46]      # les burgers officiels et leur largeur (m)
def saut(i,b):
    """hauteur au-dessus du sol : chute puis petits sauts sur les temps (comme avant)"""
    u=b-LAND[i]; v=max(0,-u)/.30; dz=2.6*min(1,v)**2 if u<0 else 0.; hop=0.
    for tb in (57,58,59): w=(b-tb)/.34; hop+=.10*4*w*(1-w)*(0<w<1)
    return dz+hop*(1. if i==2 else .6)
def show():
    b=lambda x:x*B; L=[]
    for i,(p,t) in enumerate(zip(POS,LAND)): L.append(fxE.Puff(b(t)+.004,(p[0],p[1]+.1,.83),.42,170 if i<2 else 260,3.2,seed=601+i,pow=.8))
    C=[(fx.GO,fx.WH),(fx.GO,None),(fx.OR,fx.GO)]
    for j,(t,a,z,D,R,k) in enumerate(((53.6,-38,96,230,34,'willow'),(54.3,5,120,260,36,'peony'),(55.0,-37,104,240,30,'peony'),(56.0,-37,128,240,40,'willow'),(56.0,5,132,250,40,'willow'),(57.0,8,104,250,30,'peony'))):
        a=np.radians(a); L.append(fx.Burst(b(t),(11+D*np.sin(a),-10+D*np.cos(a),z),R,k,C[j%3][0],C[j%3][1],n=190,seed=150+j,life=dict(peony=1.6,willow=2.4)[k],pow=.8))
    return L
