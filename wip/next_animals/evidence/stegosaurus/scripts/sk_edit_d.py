E='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts/'
def sub(f,pairs):
    s=open(E+f).read()
    for a,b in pairs: assert s.count(a)==1,(f,s.count(a),a[:80]); s=s.replace(a,b)
    open(E+f,'w').write(s)
sub('sk_part_recommend.py',[("'plate bases thicker and spongy, plates with thicker bone near the base'","'plates in the same proportion: length of plate 13 is 0.68 of the thigh bone in Sophie (584 of 863 mm) and in the type (695 of 1,025 mm)','spikes relatively longer: 0.52 of the thigh bone in the type, 0.44 in Sophie; base of the spikes rough in adults, smooth in young animals (G14 pp. 95 to 96)'"),
 ("Not opened; the statement that adult plates have thicker, spongy bases rests on quotations.","Not opened; how plates and spikes changed with age is known here only from the abstract that the surface researcher read.")])
