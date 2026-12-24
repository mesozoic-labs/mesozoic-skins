import subprocess,io
from PIL import Image, ImageDraw
R='/tmp/claude-0/s/175075497205/scratchpad/evidence/keuppia/'; V=R+'papers/bluecrab2025/s002.mp4'
c={12.8:(913,307),12.9:(913,292),13.0:(891,277),13.1:(902,233),13.2:(906,218),13.3:(917,225),13.4:(920,225),13.5:(957,225),13.6:(994,244),13.7:(1017,207),13.8:(1017,199),13.9:(1024,207),14.0:(1024,225),14.1:(1002,196),14.2:(1009,181),14.3:(1017,207),14.4:(1080,188),14.5:(1069,170),14.6:(1039,133),14.7:(1039,133)}
o=Image.new('RGB',(5*380,4*300))
for k,(t,(x,y)) in enumerate(c.items()):
    r=subprocess.run(['ffmpeg','-v','error','-threads','1','-ss',str(t),'-i',V,'-frames:v','1','-f','image2pipe','-vcodec','png','-'],capture_output=True).stdout
    a=Image.open(io.BytesIO(r)).convert('RGB').crop((x-110,y-70,x+80,y+80)).resize((380,300),Image.BICUBIC); d=ImageDraw.Draw(a); d.text((4,4),f'{t} s',fill=(255,255,0)); o.paste(a,((k%5)*380,(k//5)*300))
o.save(R+'work/crab2/mantle.png')
