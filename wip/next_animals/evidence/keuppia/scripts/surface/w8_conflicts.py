"""w8: dot sizes by region, base colours, conflicts, not found"""
import sys, json, numpy as np; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/scripts/surface')
from db import *
d=load(); K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; R=d['recommendation']; C=R['colors']; CH=R['chromatophores']
base=json.load(open(K+'work_surface/base.json'))
lin=lambda c: np.where(np.array(c)/255<=.04045,np.array(c)/255/12.92,((np.array(c)/255+.055)/1.055)**2.4)
srgb=lambda l: np.where(l<=.0031308,12.92*l,1.055*np.clip(l,0,None)**(1/2.4)-.055)*255
kinds=[('yellow',.35,(.06,.12)),('orange',.30,(.06,.12)),('red_brown',.22,(.10,.20)),('dark_brown',.13,(.15,.30))]
# expected cover for the far half of the arm: 350 per mm2, dots 0.6 x, half open; Poisson cover per kind
T=1.; A=np.zeros(3)
for n,s,(lo,hi) in kinds:
    r2=((lo**2+lo*hi+hi**2)/3)*.36; c2=(.02**2+.02*.04+.04**2)/3; area=np.pi/4*(.5*r2+.5*c2); t=np.exp(-350*s*area*.55); A=A*t+(1-t)*lin(C['dots'][n]); T*=t
b=srgb((lin(C['arm_far_half']['value'])-A)/T); print('far half: light through',round(float(T),2),'base',np.round(b)); base['arm_far_half']=[int(np.clip(round(float(x)),0,255)) for x in b]
C['skin_between_dots']=dict(value=base,basis='estimated',confidence='low',source='computed: clear skin colour that, with the dots of the table chromatophores (discs 55 % opaque), averages to the colour above',note='Paint EITHER the average colours above without dots (for the far view) OR these base colours plus the dots. Never the average colours plus dots: that turns out far too dark.')
CH['regions']['arm_back_far'].update(all_per_mm2=350,dot_size_factor=0.6,reason='rises toward the tip while the dots get smaller')
CH['regions']['arm_tip'].update(dot_size_mm=dict(closed=[0.012,0.020],open=[0.03,0.05]),reason='1400 to 1750 per mm2 with 0.024 to 0.027 mm between them measured at the tip of O. vulgaris (arm_tip record); the open size is chosen so that they just touch')
CH['shares']=dict(yellow=0.35,orange=0.30,red_brown=0.22,dark_brown=0.13,basis='chosen',note='with 230 per mm2 this gives 30 dark brown and 50 red-brown ones per mm2 on the back; tested in figures/surface/recommended_colours_and_dots.png')
R['size_effects']['sign_of_true_size']='The colour dots do not grow with the animal. Seen from 0.3 m the skin of a 31 cm octopus is a fine grain of dots 0.1 to 0.3 mm wide about 0.16 mm apart. If the picture shows large cells or smooth paint, the animal looks like a giant or like rubber.'
FIG(d,K+'figures/surface/sucker_profile_recommended_over_sections.png','recommended sucker profiles (red) over the traced sections (grey)','check of recommendation.suckers')
FIG(d,K+'figures/surface/recommended_sucker_layout.png','sucker side of a 190 mm arm drawn from the recommended table','check of size, spacing and zigzag')
FIG(d,K+'figures/surface/recommended_colours_and_dots.png','recommended colours, and 12 x 12 mm skin patches with the recommended dots','check of colours; the last patch (arm tip) was drawn with the large dots and is too dark: use the small dots of the table')
def cf(topic,a,b,use,why): return dict(topic=topic,one=a,other=b,use=use,why=why)
d['conflicts']=[
 cf('suckers in pairs or in a zigzag (K. levante)','holotype SKETCH (Fuchs, Bracchi & Weis 2009, Fig. 2B): nearly side by side, shifted by 0.08 to 0.21 of the spacing','PHOTOGRAPH of specimen LI2011 (Fuchs et al. 2021 Fig. 1k, caption "arranged in zigzag patterns"): shifted by 0.31 and 0.34; Treatise 138 p. 41: "biserial or alternating"','a shift of 0.33: a loose zigzag','the photograph can be measured and the author changed his wording to zigzag; living octopuses alternate. "Aligned pairs" (task text) rests on the sketch alone.'),
 cf('sucker spacing','rings touch in the holotype sketch (spacing 1.0 x diameter)','LI2011: 1.8 x the preserved disc','1.2 near the mouth, 1.1 beyond','the disc of LI2011 may be only the cup without its soft rim, or the arm was stretched; living suckers nearly touch at rest'),
 cf('scale of the LI2011 picture','Treatise 73 Fig. 8c: "x 1.5"','Fuchs et al. 2021 Fig. 1k: bar 10 mm; the same arm then needs x 1.72','the bar','a printed bar shrinks with the page, a printed magnification does not; difference 15 %'),
 cf('sucker shape','relaxed sucker cut in a section (Tramacere 2013 Fig. 2A): height 1.11 x width, funnel 0.35 x width deep','sucker holding a wall (Fig. 4C): height 0.61 x, funnel 0.21 x','free: 0.30 deep; attached: 0.21','fixed tissue is deeper than a living free sucker looks in photographs; both outlines are stored'),
 cf('scale of the attached sucker','the bar in Tramacere 2013 Fig. 4C makes the sucker 39 mm wide','the text gives 13 +/- 7 mm for the suckers used','shape only (unit = width)','the bar must be wrong or belong to another panel'),
 cf('grooves on the sucker dish','published: 20 radial grooves (18 +/- 3 deg apart)','34 to 40 lines can be counted on the photograph','20 as modelled grooves, finer lines as bump','the photograph shows main grooves and the lines between them'),
 cf('sucker rows in Palaeoctopus','Woodward 1896: one row on each arm','later authors: two rows','two rows','an arm seen from the side hides its second row'),
 cf('sucker size against living species','Keuppia 0.027 to 0.031 x mantle length','living bottom octopuses 0.05 to 0.145 x','the fossil','measured on two specimens'),
 cf('eye size','capsules in the holotype sketch 15 mm (0.134 x mantle length)','living: 0.185 x in Tremoctopus, 20 mm in a 205 g O. vulgaris','15 mm','the fossil goes first; 17 mm is the upper limit'),
 cf('fins','Treatise 138: fins below the mantle end, in the diagnosis of the family; cartilage and "membranous fins" preserved','Wang et al. 2026 (Commun Biol): Keuppia grouped with animals that "lack fin structures"','fins present','the second is a data-sorting remark, not an observation; the fossil team has the last word'),
 cf('water depth at Hadjoula','not more than 100 m round the basins (Maksoud et al. 2025 preprint)','basins up to 270 m deep (Hueckel 1970), "several hundred metres" (Roger 1946)','30 to 40 m for the scene, water column above the rim','newest study; mixed shelf foraminifera in the turbidite layers'),
 cf('age','Middle Cenomanian (microfossils, Maksoud et al. 2025)','late Cenomanian: Metoicoceras geslinianum Zone (2009 caption), Guerangeri Zone (Lehmann et al. 2024 in Rowe et al. 2024)','late Cenomanian, about 95 million years','ammonites; no effect on the picture'),
 cf('sea temperature','Levant 29 to 33 deg C, late Cenomanian (oxygen isotopes, abstract)','tropical Atlantic 32 to 43 deg C (membrane lipids)','about 30 deg C','nearer in place'),
 cf('closed eye fold and mantle fusion in drawings','many reconstructions show a neck collar and a sagging round head','the fossils show head and mantle fused on the back (Treatise 73; Treatise 138)','no collar on the back, opening only below and at the sides','measured on fossils')]
d['not_found']=[
 'Fuchs D., Bracchi G., Weis R. 2009, New octopods ... of Hakel and Hadjoula, Palaeontology 52: 65-81 (original description): only its figure 2 was seen, as a web copy; its text on arms, suckers and skin was not opened',
 'Fuchs D., Wilby P. R. et al. 2016, PalZ 90: 299-305 (muscle of fossil coleoids): only the summary page was reached',
 'Lehmann et al. 2024 and Hueckel 1970 (age and basins of Hadjoula): read only through later papers',
 'Clements et al. 2017 (eyes and pigments of fossil cephalopods), Rowe et al. 2025: refused or unavailable',
 'any description of the SKIN of Keuppia, Styletoctopus or Palaeoctopus: none in the works opened',
 'Kier W. M., Smith A. M. 2002, The structure and adhesive mechanism of octopus suckers, Integr Comp Biol 42: 1146-1153: file could not be opened; the 1990 paper of the same authors was read',
 'Packard A., Sanders G. D. 1971 (body patterns, 230 colour organs per mm2, 300 um) and Packard 1985 (sizes of chromatophores): numbers only second-hand; the 1985 file is behind a robot check',
 'Packard A., Hochberg F. G. 1977 (skin patterning in Octopus: patch and groove): not opened; patches measured on a photograph instead',
 'Messenger J. B. 2001, Cephalopod chromatophores, Biol Rev 76: 473-528: only the summary page',
 'Froesch D., Messenger J. B. 1978 (white reflecting cells of O. vulgaris): not opened; no number for white spots',
 'Mathger L. M. et al. 2009, J R Soc Interface 6: S149-S163 (iridescence): no copy opened; the silver sheen is chosen',
 'scattering or absorption numbers for octopus or squid skin and muscle: none found; mammal muscle used as anchor',
 'thickness of the fin of a small round-finned squid, and of any octopus web: none found; Johnsen S., Kier W. M. 1993 (fin of the squid Sepioteuthis) may hold the fin sections, not opened',
 'lip and mouth opening sizes of a small octopus: none found',
 'sucker diameter along the arm of a living octopus as a table: none found; the shrink law comes from nerve segments (Olson et al. 2025) and from the holotype sketch',
 'temperature or oxygen measured at Hadjoula itself: none found',
 'the preserved colour of the ink or of the eye pigment in Keuppia: not described in the works opened']
save(d); print({k:len(x) for k,x in d.items()})
