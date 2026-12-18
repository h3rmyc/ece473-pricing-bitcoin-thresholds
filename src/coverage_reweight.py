import json,statistics as st,collections,datetime as dt,random,math
M=json.load(open('src/backtest/metrics_data.json'));B=M['t'];days=set(M['d1'])|set(M['d2'])
ns={};exec(open('src/backtest/engine_btc.py').read().split('def build')[0],ns)
deliv=dict(ns['deliv']);deliv.update({x['date']:x['delivery_price'] for x in json.load(open('data/raw/deribit_delivery_prices_btc.json'))} if True else {})
alld=[]
d=dt.date(2026,2,1)
while d<=dt.date(2026,12,16):
    alld.append(d.isoformat());d+=dt.timedelta(1)
mv={}
for i,x in enumerate(alld):
    p=deliv.get(x);q=deliv.get((dt.date.fromisoformat(x)-dt.timedelta(1)).isoformat())
    if p and q:mv[x]=abs(p/q-1)
print('all days',len(alld),'with move',len(mv),'sample days',len(days),'sample with move',len([x for x in days if x in mv]))
vals=sorted(mv.values());q1,q2=vals[len(vals)//3],vals[2*len(vals)//3]
def s(x):return 0 if mv[x]<=q1 else 1 if mv[x]<=q2 else 2
allc=collections.Counter(s(x) for x in mv);smp=collections.Counter(s(x) for x in days if x in mv)
print('tercile cutoffs',round(q1*100,2),round(q2*100,2),'% | share all',{k:round(v/len(mv),2) for k,v in sorted(allc.items())},'share sample',{k:round(v/sum(smp.values()),2) for k,v in sorted(smp.items())})
print('mean |move| all days',round(st.mean(mv.values())*100,2),'% sample days',round(st.mean(mv[x] for x in days if x in mv)*100,2),'%')
pd=collections.defaultdict(float)
for t in B:pd[t['date']]+=t['pnl']
sd=[x for x in days if x in mv]
strat=collections.defaultdict(list)
for x in sd:strat[s(x)].append(pd.get(x,0))
for k in sorted(strat):print(' stratum',k,'sample days',len(strat[k]),'mean day P&L',round(st.mean(strat[k]),2),'trade days',sum(1 for x in sd if s(x)==k and x in pd))
raw=st.mean(pd.get(x,0) for x in sd)
w=sum(allc[k]/len(mv)*st.mean(strat[k]) for k in strat)
print('raw mean day P&L',round(raw,2),'| reweighted to all days',round(w,2))
random.seed(4);bs=[]
for _ in range(4000):
    b=[random.choice(sd) for _ in sd];g=collections.defaultdict(list)
    for x in b:g[s(x)].append(pd.get(x,0))
    bs.append(sum(allc[k]/len(mv)*st.mean(g[k]) for k in g if g[k]))
bs.sort();print(' reweighted CI',round(bs[100],2),round(bs[3900],2))
