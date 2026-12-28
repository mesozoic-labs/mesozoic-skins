# within-trackway variation of large Late Jurassic theropod trackways (Razzolini et al. 2017, S1 table, sheets C and D)
import openpyxl,json,statistics as st
f='/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/papers/razzolini2017_megalosauripus/pone.0180289.s032.xlsx'
wb=openpyxl.load_workbook(f,data_only=True,read_only=True)
def num(x):
    try: return float(str(x).replace('*',''))
    except Exception: return None
def rows(title):
    ws=[w for w in wb.worksheets if w.title.startswith(title)][0]
    R=[list(r)[:60] for r in ws.iter_rows(values_only=True)]
    head=[str(x) for x in R[1]]; out={}
    for r in R[3:]:
        if r[0] and r[2]: out[(r[0],r[1],r[2])]={h:num(v) for h,v in zip(head,r) if h!='None'}
    return head,out
hc,C=rows('C'); hd,D=rows('D')
print([h for h in hc if h!='None'][:45]); 
res=[]
for k,c in C.items():
    if not c.get('Length (PL)') or c['Length (PL)']<33: continue
    d=D.get(k,{}); n=c.get('No of tracks')
    row=dict(k=' '.join(map(str,k)),n=n,PL=c['Length (PL)'],S=c.get('Stride (S)'),sS=d.get('Stride (S)'),sWAP=d.get('Width of the angulation pattern (WAP)'),sLp=d.get('Left pace'),sRp=d.get('Right pace'),Lp=c.get('Left pace'),Rp=c.get('Right pace'),sLr=d.get('Left rotation'),sRr=d.get('Right rotation'),sPL=d.get('Length (PL)'))
    if row['sS'] and n and n>=6: res.append(row); print(row)
cv=[r['sS']/r['S'] for r in res if r['S']]; print('n',len(cv),'CV stride mean',st.mean(cv),'median',st.median(cv),min(cv),max(cv))
for k in ('sWAP','sLp','sRp','sLr','sRr'):
    v=[r[k] for r in res if r[k]]; print(k,len(v),round(st.mean(v),2),round(st.median(v),2),min(v),max(v))
cp=[r['sLp']/r['Lp'] for r in res if r['sLp'] and r['Lp']]+[r['sRp']/r['Rp'] for r in res if r['sRp'] and r['Rp']]; print('CV pace',len(cp),st.mean(cp),st.median(cp))
json.dump(res,open('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/papers/razzolini2017_megalosauripus/mv_sd.json','w'),indent=0)
