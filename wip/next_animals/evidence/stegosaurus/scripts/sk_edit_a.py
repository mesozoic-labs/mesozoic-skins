E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/'
def sub(f,pairs):
    s=open(E+f).read()
    for a,b in pairs: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(E+f,'w').write(s)
sub('sk_part_armour.py',[("the Swiss skeleton Sarah has 18 plates in place and was given 19 by Mallison.'","ML14 worked from the first published quarry map of this same animal (Sarah was its first nickname), counts 18 plates and 4 spikes, most of them in place, and also arrives at 19.'"),
 ("f3=lambda v:None if v is None else round(v,3)","""p.cf('where the bony buttons sat','underside of the neck (diagnosis of the species in M15; Denver skeleton DMNH 2818, below the lower jaw)','sides of the neck from the foot of the plates downward, perhaps also the top of the head (G14 p. 91 and p. 124, type USNM 4934)','throat and lower sides of the neck, thinning out upward','DMNH 2818 was found less disturbed than the type; G14 himself calls the evidence not conclusive. Sophie has none: leaving them out is also right')
f3=lambda v:None if v is None else round(v,3)""")])
s=open(E+'sk_part_sources.py').read(); i=s.index("p.st('accuracy of the scan'"); j=s.index("\n",i); print(s[i:j][:1400])
