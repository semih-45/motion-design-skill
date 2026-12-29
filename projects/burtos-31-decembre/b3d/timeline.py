BAR=2.2797; BEAT=BAR/4; SRC0=.066; FPS=30
# scène : (début, fin) en battements ; temps forts : 10,14,18,...,42 puis 44,48,52,56
SC=dict(A=(0,16),B=(16,24),D=(24,34),E=(34,38),F=(38,52),H=(52,60),I=(54,60)); END=66
# la scène I garde son horloge d'origine (54-60) ; elle est montée 6 temps plus tard, de 60 à 66
DECI=6
# montage musical : (battement vidéo, nb de battements, mesure source)
MUSIC=[(0,2,59.5),(2,4,60),(6,4,63),(10,32,64),(42,4,72),(46,4,75),(50,16,79)]
def fr(b): return int(round(b*BEAT*FPS))
