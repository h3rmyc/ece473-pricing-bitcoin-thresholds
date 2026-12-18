import sys,json,statistics as st,random,collections,math,datetime as dt
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from config import DERIVED
B=json.load(open(DERIVED/'trades_btc.json'));E=json.load(open(DERIVED/'trades_eth.json'))
def boot(x,n=4000,seed=1):
    random.seed(seed);m=sorted(st.mean(random.choices(x,k=len(x))) for _ in range(n));return round(m[100],1),round(m[3900],1)
def mis(t):return (t['S']>t['K'])!=(t['yes']==1)
def grp(nm,T):
    for lad in('early','late'):
        L=[t for t in T if t['ladder']==lad]
        if not L:print(f' {nm:22s}{lad:6s} n=0');continue
        p=[t['pnl'] for t in L];print(f' {nm:22s}{lad:6s} n={len(L):3d} mean={st.mean(p):7.1f} CI{boot(p) if len(L)>3 else ""} disagree={sum(mis(t) for t in L)/len(L):.0%} settle={st.mean(t["settle"] for t in L):.1f}')
dev=[t for t in B if '2026-08-03'<=t['date']<='2026-11-30'];oos=[t for t in B if t not in dev]
print('(a) replication of early/late pattern');grp('BTC dev Aug-Nov',dev);grp('BTC out-of-sample',oos);grp('ETH (all OOS)',E)
# (c) power / detectable effect, early pooled
e=[t['pnl'] for t in B+E if t['ladder']=='early'];sd=st.pstdev(e);n=len(e)
print('(c) early pooled n',n,'sd',round(sd,1),'se',round(sd/math.sqrt(n),2),'mean',round(st.mean(e),2),'minimum detectable effect 80% power two-sided ~',round(2.8*sd/math.sqrt(n),1))
allp=[t['pnl'] for t in B+E];sd2=st.pstdev(allp);print(' all trades sd',round(sd2,1),'n for +-$10:',math.ceil((2.8*sd2/10)**2),'for $5:',math.ceil((2.8*sd2/5)**2))
oo=[t['pnl'] for t in oos];print(' BTC oos n',len(oo),'mean',round(st.mean(oo),2),boot(oo),'| pooled BTC-oos+ETH',round(st.mean(oo+[t['pnl'] for t in E]),2),boot(oo+[t['pnl'] for t in E]))
# trades per early day
print(' early trades per sample-day-ish: BTC',sum(t['ladder']=='early' for t in B),'ETH',sum(t['ladder']=='early' for t in E))

print('\n== Coverage check: do missing days (crash days) change the BTC conclusion?')
SDJ=json.load(open(DERIVED/'sample_days_btc.json'));days=set(SDJ['d1'])|set(SDJ['d2']);deliv=json.load(open(DERIVED/'deribit_delivery_btc.json'))
alld=[];d=dt.date(2026,2,1)
while d<=dt.date(2026,12,16):alld.append(d.isoformat());d+=dt.timedelta(1)
mv={x:abs(deliv[x]/deliv[(dt.date.fromisoformat(x)-dt.timedelta(1)).isoformat()]-1) for x in alld}
vals=sorted(mv.values());q1,q2=vals[len(vals)//3],vals[2*len(vals)//3]
s=lambda x:0 if mv[x]<=q1 else 1 if mv[x]<=q2 else 2
allc=collections.Counter(s(x) for x in mv)
print('mean |daily move| all days',round(st.mean(mv.values())*100,2),'% vs sample days',round(st.mean(mv[x] for x in days)*100,2),'%')
pdy=collections.defaultdict(float)
for t in B:pdy[t['date']]+=t['pnl']
sd=sorted(days);strat=collections.defaultdict(list)
for x in sd:strat[s(x)].append(pdy.get(x,0))
print('mean day P&L raw',round(st.mean(pdy.get(x,0) for x in sd),2),'| reweighted to all 319 days by |move| tercile',round(sum(allc[k]/len(mv)*st.mean(strat[k]) for k in strat),2))
random.seed(4);bs=[]
for _ in range(4000):
    g=collections.defaultdict(list)
    for x in [random.choice(sd) for _ in sd]:g[s(x)].append(pdy.get(x,0))
    bs.append(sum(allc[k]/len(mv)*st.mean(g[k]) for k in g))
bs.sort();print('reweighted 95% CI',round(bs[100],2),round(bs[3900],2))
