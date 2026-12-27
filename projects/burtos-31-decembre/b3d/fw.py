"""programme des feux d'artifice de l'ouverture (temps en battements), partagé rendu / compositing"""
import numpy as np, fx
B=.569925
def showA():
    b=lambda x:x*B; L=[]
    L.append(fx.Burst(b(10.0),(0,166,142),58,'willow',fx.GO,fx.WH,n=420,seed=1,life=3.2,pow=1.7))
    L.append(fx.Burst(b(10.03),(0,166,142),34,'peony',fx.WH,fx.GO,n=260,seed=2,life=1.5,pow=1.3))
    L.append(fx.Burst(b(10.02),(0,166,142),43,'ring',fx.OR,fx.GO,n=150,seed=3,life=1.7,axis=(.3,-1,.5)))
    for x,c,R,k,co,c2,sd,p in ((10.75,(-46,186,104),30,'peony',fx.RE,fx.GO,5,.9),(11,(50,196,116),34,'peony',fx.VI,fx.WH,6,.95),(11.5,(-66,214,132),34,'willow',fx.GO,None,7,.9),(12,(26,214,150),40,'peony',fx.GO,fx.RE,8,1.15),(12,(-30,200,96),22,'ring',fx.WH,None,9,.7),(12.5,(70,190,92),26,'palm',fx.GO,None,10,.9),(13,(-52,190,122),36,'peony',fx.BL,fx.WH,11,1.0),(13.5,(56,214,138),36,'willow',fx.GO,None,12,.9),(13.5,(8,230,104),24,'peony',fx.RE,None,13,.8),(14,(-18,206,156),44,'peony',fx.GO,fx.WH,14,1.25),(14,(-78,200,100),26,'palm',fx.OR,None,15,.9),(14.5,(74,204,120),32,'peony',fx.VI,fx.GO,16,.95),(15,(-44,210,140),36,'willow',fx.GO,None,17,.95),(15,(34,190,100),24,'ring',fx.RE,fx.WH,18,.75),(15.5,(16,216,146),38,'peony',fx.WH,fx.BL,19,1.05),(15.75,(-70,192,112),30,'peony',fx.RE,fx.GO,20,.9)):
        L.append(fx.Burst(b(x),c,R,k,co,c2,n=230 if k!='ring' else 110,seed=sd,life=dict(peony=1.75,willow=2.7,ring=1.5,palm=2.0)[k],pow=p))
    return L
def rocketfn(C,choreo):
    """t -> position de la tuyère, direction, vitesse"""
    def f(t):
        b=t/B; o=choreo.at(C,b); o2=choreo.at(C,b+.02); d=o['rdir']; return o['rocket']-d*.45,d,(o2['rocket']-o['rocket'])/(.02*B)
    return f
def trails(C,choreo):
    f=rocketfn(C,choreo); b=lambda x:x*B; T=[]
    T.append(fx.Trail(f,b(2.02),b(2.45),15000,seed=1,life=.55,spd=8.5,cone=.42,k=2.6,g=.8,pow=1.25,floor=.82))          # allumage : gerbe sur la cale
    T.append(fx.Trail(f,b(2.45),b(6.6),9000,seed=2,life=.60,spd=7.,cone=.26,k=2.0,g=.9,pow=1.1,floor=.02))             # au ras de l'eau
    T.append(fx.Trail(f,b(6.6),b(9.9),5200,seed=3,life=1.15,spd=7.,cone=.30,k=1.4,g=.75,pow=1.25,inherit=.05))        # montée
    return T
