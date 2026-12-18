import json,os,random,statistics as st,collections
os.environ['W']='1000';os.environ['QQ']='0.1'
CAP=float(os.environ.get('CAP','2000'))
src=open('src/backtest/engine_btc.py').read().replace('ud+d>2000','ud+d>CAP');exec(src)
r5=json.load(open('rows_w500.json'));r10=json.load(open('rows_w1000.json'))
keys5={(r['date'],r['ticker']) for r in r5}
m10=[r for r in r10 if (r['date'],r['ticker']) in keys5]
def run(rows,Q_):
    globals()['Q']=Q_
    return replay(rows,dirs=('yes_short',))
def boot(x,n=4000):
    random.seed(1);m=[st.mean(random.choices(x,k=len(x))) for _ in range(n)];m.sort();return m[int(.025*n)],m[int(.975*n)]
def rep(name,t):
    p=[x['pnl'] for x in t]
    lo,hi=boot(p) if len(p)>2 else (0,0)
    print(f"{name:28s} n={len(t):3d} mean={st.mean(p):7.2f} CI[{lo:.1f},{hi:.1f}] gross={st.mean(x['gross'] for x in t):.2f} fees={st.mean(x['fk']+x['fd']+x['delfee'] for x in t):.2f} netedge={st.mean(x['edge'] for x in t):.2f} settle={st.mean(x['settle'] for x in t):.2f} sd_settle={st.pstdev([x['settle'] for x in t]):.1f} dcap={st.mean(x['dcap'] for x in t):.0f}")
    return t
a=run(r5,0.2);b=run(m10,0.1);c=run(r10,0.1)
globals()['Q']=0.2
rep('W=500 (Q=.2) $500 data',a);globals()['Q']=0.1
rep('W=1000 matched tickers',b);rep('W=1000 all tickers',c)
da={(t['date'],t['K']) for t in a};db={(t['date'],t['K']) for t in b}
print('overlap trades',len(da&db))
ov=da&db
for nm,t in(('500',a),('1000',b)):
    rep(nm+' overlap only',[x for x in t if (x['date'],x['K']) in ov])
print('dates in 500 rows',len({r['date'] for r in r5}),min(r['date'] for r in r5),max(r['date'] for r in r5))
print(collections.Counter(r['dir'] for r in r5))
json.dump(a,open('trades_w500.json','w'));json.dump(b,open('trades_w1000_matched.json','w'))
