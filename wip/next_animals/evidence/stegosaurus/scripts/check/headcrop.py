from PIL import Image
B='/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/'
im=Image.open(B+'papers/maidment2015/figs/g001.png').convert('RGB'); print(im.size)
w,h=im.size; s=w/1749
a=im.crop((int(1540*s),int(660*s),int(1725*s),int(840*s))); a=a.resize((a.width*5,a.height*5),3)
b=im.crop((int(1540*s),int(1760*s),int(1749*s),int(2070*s))); b=b.resize((b.width*3,b.height*3),3)
c=Image.open(B+'papers/lautenschlager2016_figs/s4-31.png').convert('RGB').crop((150,560,520,740)); c=c.resize((c.width*3,c.height*3),3)
W=max(a.width+b.width+10,c.width); S=Image.new('RGB',(W,max(a.height,b.height)+c.height+10),'white'); S.paste(a,(0,0)); S.paste(b,(a.width+10,0)); S.paste(c,(0,max(a.height,b.height)+10)); S.thumbnail((1700,1700)); S.save(B+'work_check/look/heads.png'); print(S.size)
