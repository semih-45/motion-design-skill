"""ciel de l'aube (partagé : cuisson de lumière + rendu final)"""
import math
from lib import *
AZS=32.
def dawn_nodes(q,az=AZS,gain=1.0):
    """couleur du ciel au lever du soleil suivant la direction"""
    d=q.n('ShaderNodeTexCoord').outputs['Generated']; sx=q.n('ShaderNodeSeparateXYZ',i={0:d}); z=q.m('MAXIMUM',sx.outputs[2],0.0); p=q.m('POWER',z,.55)
    def ramp(L):
        r=q.n('ShaderNodeValToRGB',i={0:p}); e=r.color_ramp.elements; e[0].position=0; e[0].color=(*L[0][1],1); e[1].position=1; e[1].color=(*L[-1][1],1)
        for pos,c in L[1:-1]: k=e.new(pos); k.color=(*c,1)
        return r.outputs[0]
    near=ramp(((0,(1.55,.62,.20)),(.14,(1.45,.60,.24)),(.27,(1.05,.42,.27)),(.42,(.56,.28,.33)),(.62,(.20,.18,.34)),(1,(.055,.085,.22)))); far=ramp(((0,(.34,.20,.28)),(.25,(.26,.18,.32)),(.5,(.13,.14,.30)),(1,(.055,.085,.22))))
    a=math.radians(az); dt=q.m('ADD',q.m('MULTIPLY',sx.outputs[0],math.sin(a)),q.m('MULTIPLY',sx.outputs[1],math.cos(a))); w=q.m('POWER',q.m('MULTIPLY_ADD',dt,.5,.5,clamp=True),2.6)
    c=q.mixc(far,near,w,'MIX')
    # bandes de nuages rosés
    n=q.n('ShaderNodeTexNoise',i={'Vector':q.n('ShaderNodeMapping',i={'Vector':d,'Scale':(1.6,1.6,11.)}).outputs[0],'Scale':2.1,'Detail':5,'Roughness':.55}).outputs[0]; m=q.m('MULTIPLY',q.m('MULTIPLY',q.m('MAXIMUM',q.m('SUBTRACT',n,.52),0.0),3.2,clamp=True),q.m('MULTIPLY',w,q.m('SUBTRACT',1.0,z)))
    c=q.mixc(c,(1.7,.62,.34),m,'MIX')
    return q.n('ShaderNodeVectorMath',operation='SCALE',i={0:c,3:gain}).outputs[0]
