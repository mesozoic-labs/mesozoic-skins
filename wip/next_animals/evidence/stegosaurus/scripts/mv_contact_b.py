"""Same test with the plates moved to the vertebrae above which the two articulated finds have them (Gilmore 1914 p.100; quarry map fig 3 of Maidment 2015)."""
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/stegosaurus/scripts')
from mv_contact import *
cen=np.array([centre(k) if k!='Cd46' else 5.731 for k in VN])
def at(name,frac=0.0):
    i=VN.index(name); return cen[i]+(cen[i+1]-cen[i])*frac if frac>=0 else cen[i]+(cen[i]-cen[i-1])*frac
inplace={1:at('Axis'),2:at('C3'),3:at('C4'),4:at('C5'),5:at('C6'),6:at('C7'),7:at('C8',.3),8:at('C10',.2),9:at('C13',.25),10:at('D3',.7),11:at('D7'),12:at('D11'),13:at('Cd2'),14:at('Cd8'),15:at('Cd15'),16:at('Cd21',.5),17:at('Cd26'),18:at('Cd31'),19:at('Cd35')}
if __name__=='__main__':
    print({k:round(float(v),3) for k,v in inplace.items()})
    T=pose(np.zeros(len(JS)),'side')
    ext={n:(place(n,T,inplace[n])[0][:,0].min(),place(n,T,inplace[n])[0][:,0].max()) for n in inplace}
    for a in range(1,19): print(a,a+1,'overlap along column %.0f mm'%(1000*(ext[a][1]-ext[a+1][0])),end=' | ')
    print()
    oB=report(inplace,'B: plates above the vertebrae of the articulated finds'); json.dump(oB,open(M.OUT+'contact_inplace.json','w'),indent=0)
