E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/'
def sub(f,pairs):
    s=open(E+f).read()
    for a,b in pairs: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(E+f,'w').write(s)
sub('sk_part_limbs.py',[("(no bony one is known)","(no bony one that is certain, see conflicts)"),
 ("p.cf('length of the middle foot bone'","p.cf('bony breastbone','three small triangular bones from Quarry 13, USNM 7618 to 7620, taken for breastbones of Stegosaurus (G14 pp. 65 to 66, figs 32 and 33)','none in life: neither this animal nor the type has one, the bone of fig 32 may be a neck rib of a sauropod (M15)','no bone, cartilage only','the two most complete skeletons lack them')\np.cf('length of the middle foot bone'")])
sub('sk_part_recommend.py',[("'the most complete Stegosaurus stenops: about 85 percent of the bones, 18 plates and 4 spikes of ONE animal'","'the most complete Stegosaurus stenops: nearly all body regions, 18 plates and 4 spikes of ONE animal (M15: substantially complete; only the hands and the root of the tail are missing altogether)'"),
 ("shape of the breastbone: no bony breastbone of Stegosaurus is known.","shape of the breastbone, which was cartilage (M15; three loose bones that G14 took for breastbones are doubtful)."),
 ("Belly ribs, collar bones, kneecaps: none known for Stegosaurus.","Belly ribs, collar bones, kneecaps: M15 describes none for this animal, and I found none in G14 (one 'clavicle (?)' in a list of field numbers)."),
 ("'no kneecap of bone is known'","'no kneecap of bone in M15'")])
