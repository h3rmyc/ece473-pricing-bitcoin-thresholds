import json,statistics as st,random,collections,math
B=json.load(open('src/backtest/metrics_data.json'))['t'];E=json.load(open('src/backtest/eth_trades_AB.json'))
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
