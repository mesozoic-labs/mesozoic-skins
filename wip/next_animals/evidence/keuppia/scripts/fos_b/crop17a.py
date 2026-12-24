from PIL import Image
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
im=Image.open(K+'work_fossils/t73/p28-28.png'); s=im.size[0]/1610
b=[int(v*s) for v in (207,235,781,1296)]; c=im.crop(b); c.save(K+'figures/palaeoctopodid_small_hadjoula_internal_organs_x5.png'); print(im.size,s,c.size, 'mm on rock', [round(v/300*25.4/5,2) for v in c.size])
