"""Marks on Kier 1989 Plate II: thickness of the fin muscle of Sepia officinalis. Page rendered at 220 dpi."""
import json
from PIL import Image, ImageDraw, ImageFont
K='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'
i=Image.open(K+'work_surface/kier1989/pl2.png').convert('RGB'); D=ImageDraw.Draw(i)
# a: bar 1277..1485 (crop x 937..1145 + 340); tops of the transverse bundles (crop y/3 + 405), bottoms ((y-355)/3 + 1120)
bara=(937+340,1145+340); tops=[118,120,110,138,140,115,100,122,108,92]; bots=[590,600,580,570,555,590,555,558,592,582]
ta=sum(tops)/len(tops)/3+405; ba=(sum(bots)/len(bots)-355)/3+1120
barb=(917+340,1142+340)
b=[]  # b: at crop x = 100, 500, 900, 1150: upper and lower dark sheet
for x,yu,yl in ((100,815,1490),(500,868,1235),(900,880,1290),(1150,890,1258)): b.append((x+340,(yu-710)/3+1240,(yl-1065)/3+1900))
pa=bara[1]-bara[0]; pb=barb[1]-barb[0]
r=dict(a_px_per_mm=pa,a_muscle_mm=round((ba-ta)/pa,2),a_skin_seen_above=round((ta-416)/pa,2),b_px_per_mm=pb,b_muscle_mm=[round((l-u)/pb,2) for _,u,l in b],b_skin_seen_below=round((2062-b[2][2])/pb,2),b_skin_seen_above=round((b[2][1]-1246)/pb,2)); print(r)
for x in (420,900,1400): D.line([(x,ta),(x,ba)],fill=(220,0,0),width=4); D.line([(x-14,ta),(x+14,ta)],fill=(220,0,0),width=4); D.line([(x-14,ba),(x+14,ba)],fill=(220,0,0),width=4)
for x,u,l in b: D.line([(x,u),(x,l)],fill=(0,60,220),width=4); D.line([(x-14,u),(x+14,u)],fill=(0,60,220),width=4); D.line([(x-14,l),(x+14,l)],fill=(0,60,220),width=4)
D.line([(bara[0],470),(bara[1],470)],fill=(220,0,0),width=3); D.line([(barb[0],1300),(barb[1],1300)],fill=(0,60,220),width=3)
i.crop((330,400,1555,2075)).save(K+'figures/surface/fin_sections_sepia_officinalis_kier1989_plate2_measured.png')
json.dump(r,open(K+'work_surface/kierfin.json','w'))
