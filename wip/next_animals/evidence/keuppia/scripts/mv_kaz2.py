import pymupdf
d=pymupdf.open('/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/papers/kazakidi2015/paper.pdf')
o='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/work/kaz/'
for n in (3,4):
    p=d[n]
    for i,im in enumerate(p.get_images(full=True)):
        r=p.get_image_rects(im[0]); pix=pymupdf.Pixmap(d,im[0]); 
        if pix.n-pix.alpha>3: pix=pymupdf.Pixmap(pymupdf.csRGB,pix)
        pix.save(o+f'p{n+1}_{i:02d}.png'); print(n+1,i,im[2],im[3],[tuple(round(v) for v in x) for x in r])
