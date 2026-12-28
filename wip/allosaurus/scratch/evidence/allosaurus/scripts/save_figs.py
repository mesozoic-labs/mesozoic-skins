from PIL import Image
H='papers/hendrickx2022/figs/'
def c(src,box,out,k=1):
    im=Image.open(H+src).convert('RGB'); im=im.crop(box) if box else im
    if k!=1: im=im.resize((int(im.width*k),int(im.height*k)),Image.LANCZOS)
    im.save('figures/'+out); print(out,im.size)
c('p16-000.png',None,'skin_allosaurus_all_panels_hendrickx2022_fig8.png')
c('p17-000.png',None,'skin_concavenator_tail_foot_hendrickx2022_fig9.png')
c('p15-000.jpg',None,'skin_carnotaurus_hendrickx2022_fig7.png')
c('p19-000.png',None,'skin_gorgosaurus_albertosaurus_hendrickx2022_fig11.png')
c('p20-000.png',None,'skin_daspletosaurus_tarbosaurus_tyrannosaurus_track_hendrickx2022_fig12.png')
c('p8-000.jpg',None,'scale_types_hendrickx2022_fig2.png')
