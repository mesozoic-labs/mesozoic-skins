import sys,re,statistics as st
sys.path.insert(0,'/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/scripts/check')
from xlsxread import load
b=load('/tmp/claude-0/s/175075497205/scratchpad/evidence/allosaurus/papers/razzolini2017/pone.0180289.s032.xlsx')
for name,rows in b:
    print('##',name,len(rows))
    for r in rows[:4]: print(r)
print('=====')
def f(x):
    try: return float(x)
    except Exception: return None
C=[r for r in b if r[0].startswith('C.')][0][1]
rows=[r[1] for r in C[3:]]
def stats(rs,tag):
    g=lambda k:[f(r.get(k)) for r in rs if f(r.get(k)) is not None]
    print(tag,'n',len(rs),'foot',round(st.mean(g('H')),1),'stride',round(st.mean(g('V')),1),min(g('V')),max(g('V')))
    q=[f(r['V'])/f(r['H']) for r in rs if f(r.get('V')) and f(r.get('H'))]
    print('  stride/foot',round(st.mean(q),2),round(min(q),2),round(max(q),2),'WAP',round(st.mean(g('W')),1),round(min(g('W')),1),round(max(g('W')),1),'pace',round(st.mean(g('AB')),1),min(g('AB')),max(g('AB')),'spread',round(st.mean(g('S')),1))
    w=[f(r['W'])/f(r['H']) for r in rs if f(r.get('W')) is not None and f(r.get('H'))]
    w.sort(); print('  width/foot',round(st.mean(w),2),'10-90',round(w[int(.1*len(w))],2),round(w[int(.9*len(w))-0],2))
for lim in (30,33,35):
    rs=[r for r in rows if f(r.get('H')) and f(r['H'])>=lim and f(r.get('V'))]
    stats(rs,'foot >= %d'%lim)
