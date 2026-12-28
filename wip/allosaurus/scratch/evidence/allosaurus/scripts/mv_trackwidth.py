# track width against stride in the 28 Swiss trackways (Razzolini et al. 2017, data table, sheet C): is a slow walk wider?
import openpyxl,numpy as np
f='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/papers/razzolini2017_megalosauripus/pone.0180289.s032.xlsx'
wb=openpyxl.load_workbook(f,data_only=True,read_only=True)
def num(x):
    try: return float(str(x).replace('*',''))
    except Exception: return None
ws=[w for w in wb.worksheets if w.title.startswith('C')][0]; R=[list(r)[:60] for r in ws.iter_rows(values_only=True)]; head=[str(x) for x in R[1]]
T=[]
for r in R[3:]:
    if r[0] and r[2]:
        d={h:num(v) for h,v in zip(head,r) if h!='None'}
        L,S,W=d.get('Length (PL)'),d.get('Stride (S)'),d.get('Width of the angulation pattern (WAP)')
        if L and S and W and L>=33: T.append((L,S,W,S/L,W/L,' '.join(map(str,r[:3]))))
T.sort(key=lambda t:t[3]); A=np.array([t[:5] for t in T],float)
for t in T: print('%5.1f %6.1f %5.1f  stride/foot %.2f  width/foot %.2f  width/hip(4.05) %.3f  %s'%(t[0],t[1],t[2],t[3],t[4],t[4]/4.05,t[5]))
print(len(T),'correlation width/foot with stride/foot',np.corrcoef(A[:,3],A[:,4])[0,1]); lo=A[A[:,3]<6]; print('stride/foot below 6: n',len(lo),'width/foot',lo[:,4].mean(),'at .42 m foot',.42*lo[:,4].mean()); b=np.polyfit(A[:,3],A[:,4],1); print('line',b,'at 4.76:',np.polyval(b,4.76)*.42,'at 5.16',np.polyval(b,5.16)*.42)
print('mean width/foot',A[:,4].mean(),'median',np.median(A[:,4]),'middle 80 %',np.percentile(A[:,4],[10,90]),'width/hip mean',(A[:,4]/4.05).mean())
