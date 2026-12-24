# recommended colours: one table for the plan picture and for the recommendation. sRGB 0..1
import math
def lin(c): return c/12.92 if c<=.04045 else ((c+.055)/1.055)**2.4
def lab(c):
    r,g,b=[lin(v) for v in c]; X=(.4124*r+.3576*g+.1805*b)/.95047; Y=.2126*r+.7152*g+.0722*b; Z=(.0193*r+.1192*g+.9505*b)/1.08883
    f=lambda t: t**(1/3) if t>.008856 else 7.787*t+16/116
    L=116*f(Y)-16; a=500*(f(X)-f(Y)); bb=200*(f(Y)-f(Z)); return round(L,1),round(math.hypot(a,bb),1),round(math.degrees(math.atan2(bb,a))%360),round(100*Y,1)
def hx(c): return '#%02x%02x%02x'%tuple(int(round(v*255)) for v in c)
C=dict(
 back_strip=(.285,.205,.155), back=(.335,.250,.190), flank=(.42,.325,.25), flank_low=(.50,.405,.315), belly=(.60,.51,.405),
 leg_upper=(.385,.295,.228), leg_lower=(.33,.262,.212), foot_skin=(.30,.245,.20), leg_inner=(.50,.41,.325),
 head_mask=(.25,.187,.15), cheek=(.37,.285,.22), throat=(.56,.47,.365), neck_ossicle=(.50,.42,.335), large_scale=(.385,.30,.232),
 tail_under=(.53,.435,.34), tail_end=(.30,.225,.175), collar=(.30,.22,.165),
 plate_base=(.33,.24,.17), plate_centre=(.50,.365,.235), plate_streak=(.34,.235,.155), plate_upper=(.58,.455,.305), plate_edge=(.68,.57,.41), plate_rim=(.74,.65,.50), plate_centre_inner=(.46,.33,.21),
 spike_base=(.40,.315,.235), spike_middle=(.62,.53,.405), spike_tip=(.30,.24,.19),
 hoof=(.28,.24,.205), hoof_rim=(.45,.39,.31), beak=(.26,.215,.175), beak_edge=(.46,.385,.29),
 iris=(.52,.33,.14), iris_rim=(.30,.185,.085), pupil=(.02,.018,.015), lid_rim=(.16,.125,.105), nostril=(.14,.095,.08), mouth=(.50,.35,.32),
 dust=(.62,.535,.42), mud_dry=(.40,.385,.31), mud_wet=(.22,.21,.165))
if __name__=='__main__':
    for k,v in C.items(): print('%-20s %s %s L* %.0f C* %.0f h %3d  Y %.1f %%'%((k,v,hx(v))+lab(v)))
