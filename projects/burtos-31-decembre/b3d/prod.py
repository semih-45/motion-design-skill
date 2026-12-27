"""les 10 produits : place, largeur, nom (partagé caméra / Blender / compositing)"""
import json,math
PI=json.load(open('/work/burtos/b3d/prod.json'))
FOODS=['spicy','bigstates','montagnard','mac10','burtos','le180','curry','viande_tenders','merguez','cordon']
NAMES=[['LE SPICY'],['LE BIG STATES'],['LE MONTAGNARD'],['LE MAC-10'],['LE BURTOS'],['LE 180'],['VIANDE HACHÉE','POULET CURRY'],['VIANDE TENDERS'],['POULET MERGUEZ'],['CORDON-BLEU','TENDERS']]
PD=[(-9,97.5),(8.5,104.5),(-8.5,111.5),(8.5,118.5),(-8.5,125.5),(8.5,132.5),(-8.5,139.5),(8,146),(-7.5,152.5),(4,158.5)]
WD=[5.0,5.1,5.1,5.3,5.2,5.2,5.4,5.4,5.4,5.4]; ZP=1.15; KA=.55
def stack(i):
    """couches triées de bas en haut -> [(nom, z éclaté, épaisseur, z assemblé)] en largeur"""
    L=sorted(PI[FOODS[i]]['lay'],key=lambda q:q[1]); za=[]
    for j,(n,z,t) in enumerate(L): za.append(t/2*.9 if j==0 else za[-1]+(L[j-1][2]+t)/2*KA)
    return [(n,z,t,a) for (n,z,t),a in zip(L,za)]
def top(i,k):
    """hauteur du produit (m) ; k=0 éclaté, 1 assemblé"""
    if i>2: return PI[FOODS[i]]['h']*WD[i]
    S=stack(i); return WD[i]*max((z*(1-k)+a*k)+t/2 for n,z,t,a in S)
SLAM=.46
SG=[1 if x<0 else -1 for x,y in PD]
