# back-projection of roof edge, crest edge and tooth edge of the 2019 mount onto the half widths of my tables
import sys; sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts')
from head_mount_profile import *
v=np.load(B+'work_head/mount2019c.npy'); cL,cR=v[:7],v[7:14]
RID=M.I if False else None
ry=lambda x: float(np.interp(x,[190,205,230,255,280,310,340,370,400,430,460,490,515,540,565,585,605],[97,100,98,93,84,72,64,61,54,42,29,24,22,20,17,13,9]))
ty=lambda x: max(M.YW(x)-3,0)
def on(c,uv,yf,side,x0=400):
    x=x0
    for _ in range(60):
        p=back(c,uv,side*yf(x)); x=.5*x+.5*p[0]
    return round(p[0]),round(p[2])
ridL=[(302.5,692.5),(352.5,658),(415,623.75),(477.5,586),(515,577),(571,577),(602.5,589),(665,595.6),(706,560),(742,535),(778,512),(791,493)]
ridR=[(1082,596),(1045,566),(998,537),(971.6,540),(945,540),(919,527),(898,519)]
print('roof edge left photo ',[on(cL,p,ry,1,500) for p in ridL[:8]])
print('roof edge right photo',[on(cR,p,ry,-1,500) for p in ridR])
near=[(946.7,455.6),(920,463),(900,480),(870,500),(840,515),(815,528)]
print('near crest left photo',[on(cL,p,ry,1,200) for p in near])
nr=[(642.6,462.1),(660,470),(690,489),(715,505),(735,520),(760,530),(790,540)]
print('near crest right photo',[on(cR,p,ry,-1,200) for p in nr])
tl=[(280.5,1041),(311.3,1046),(347,1053.8),(383,1053.8),(413.8,1052.3),(465,1046),(501,1038.5),(526.7,1032.3),(567.7,1022),(598.5,1015.4),(634.4,1008.7),(670,997.4),(706,984.6),(747,964),(778,962.6)]
tr=[(1036,800.3),(1023,806),(1002.4,813.5),(990.6,826.8),(975.9,825.3),(961,823.8),(943.5,823.8),(925.9,823.8),(908,822.4),(880,818),(855,815.9),(837.6,813.5),(817,807.6),(799.4,800.3),(780,793)]
a=[on(cL,p,ty,1) for p in tl]; b=[on(cR,p,ty,-1) for p in tr]
print('tooth edge left (real maxilla)',a); print('tooth edge right (cast)',b)
print('tables',[(x,round(M.ZE(x))) for x in (590,565,540,520,500,480,450,420,390,360,330,300)])
