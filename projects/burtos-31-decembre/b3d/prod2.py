"""les 8 produits officiels (affiches BUR-TOS) : ordre, moment d'arrivée, place sur la Loire, taille. Partagé caméra / Blender / compositing / son."""
import json,os
_W='/work/burtos/'
FOODS=['spicy','bigstates','montagnard','mac10','curry','viande_tenders','merguez','cordon']; NB=4            # NB premiers = burgers en couches
NAMES=[['LE SPICY'],['LE BIG STATES'],['LE MONTAGNARD'],['LE MAC-10'],['VIANDE HACHÉE','POULET CURRY'],['VIANDE TENDERS'],['POULET MERGUEZ'],['CORDON-BLEU','TENDERS']]
T0=[24,25,26,27,28,29,30,31]; TF=32                                                                      # un produit par temps (grosse caisse), second accent au demi-temps (caisse claire)
AC=.5; RC0,RC1,RCP=32.,34.,.25                                                                               # rafale : les 8 produits en doubles croches sur le dernier plateau
PD=[(-9,97.5),(8.5,104.5),(-8.5,111.5),(8.5,118.5),(-8.5,125.5),(8.5,132.5),(-8.5,139.5),(8,146)]
WD=[5.0,5.1,5.1,5.0,5.7,5.7,5.7,5.7]; ZP=1.15; LEV=.16                                                       # LEV : le produit flotte juste au-dessus du plateau
SG=[1 if x<0 else -1 for x,y in PD]; FACE=26.                                                                # azimut de la face avant (x SG)
JS=[json.load(open(f'{_W}tex/{n}.json')) for n in FOODS]
def haut(i): j=JS[i]; return WD[i]*(j['y1']-j['y0'])/(j['x1']-j['x0'])
def dur(i): return (T0+[TF])[i+1]-T0[i]
TIT=1.42                                                                                                      # hauteur d'une ligne de nom
def sommet(i): return ZP+LEV+haut(i)
NOMY=.35                                                                                                      # le nom, un peu devant le produit
def _larg():
    p=_W+'tex/asp_noms.json'
    if not os.path.exists(p):
        from PIL import ImageFont; F=ImageFont.truetype(_W+'fonts/LuckiestGuy-Regular.ttf',300); bb=lambda t:F.getbbox(t); hc=bb('H')[3]-bb('H')[1]; json.dump({t:(bb(t)[2]-bb(t)[0])/hc for n in NAMES for t in n},open(p,'w'))
    return json.load(open(p))
_A=_larg(); NOMH=[min(1.22,(5.6 if i<NB else 5.0)/max(_A[t] for t in NAMES[i])) for i in range(len(FOODS))]; NOMZ=[.42]*len(FOODS)      # hauteur des lettres, écart au-dessus du produit
def bloc(i): return NOMZ[i]+NOMH[i]*(1+1.30*(len(NAMES[i])-1))
