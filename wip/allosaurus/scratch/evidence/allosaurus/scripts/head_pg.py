# render one PDF page (or a clip) to PNG with PyMuPDF: head_pg.py pdf page dpi out [x0 y0 x1 y1 in fractions]
import sys, fitz
pdf,pg,dpi,out=sys.argv[1],int(sys.argv[2]),float(sys.argv[3]),sys.argv[4]
d=fitz.open(pdf); p=d[pg-1]
clip=None
if len(sys.argv)>5:
    f=[float(a) for a in sys.argv[5:9]]; r=p.rect
    clip=fitz.Rect(r.x0+f[0]*r.width,r.y0+f[1]*r.height,r.x0+f[2]*r.width,r.y0+f[3]*r.height)
pm=p.get_pixmap(dpi=int(dpi),clip=clip)
pm.save(out); print(out,pm.width,pm.height)
