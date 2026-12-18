import json,math,random,statistics as st,datetime
random.seed(7)
m=json.load(open('metrics_data.json')); T=m['t']; d1=set(m['d1']); d2=set(m['d2'])
btc={x['date']:x['delivery_price'] for x in json.load(open('data/raw/deribit_delivery_prices_btc.json'))}
eth={x['date']:x['delivery_price'] for x in json.load(open('data/raw/deribit_delivery_prices_eth.json'))}
def ret(px,d):
    p=(datetime.date.fromisoformat(d)-datetime.timedelta(1)).isoformat()
    return px[d]/px[p]-1 if d in px and p in px else None
def stats(rs,fee=0.0):
    rs=[r-fee/365 for r in rs]
    mu=st.mean(rs); sd=st.stdev(rs)
    eq=1; pk=1; dd=0
    for r in rs:
        eq*=1+r; pk=max(pk,eq); dd=min(dd,eq/pk-1)
    # bootstrap sharpe CI
    n=len(rs); sh=[]
    for _ in range(2000):
        s=[rs[random.randrange(n)] for _ in range(n)]
        sd2=st.stdev(s); sh.append(st.mean(s)/sd2*math.sqrt(365) if sd2>0 else 0)
    sh.sort()
    return dict(n=n,total=eq-1,vol=sd*math.sqrt(365),sharpe=mu/sd*math.sqrt(365),lo=sh[50],hi=sh[1949],mdd=dd)
def dr(a,b):
    d=datetime.date.fromisoformat(a); out=[]; e=datetime.date.fromisoformat(b)
    while d<=e: out.append(d.isoformat()); d+=datetime.timedelta(1)
    return out
wins={'Feb1-Jul31 (E window)':dr('2026-02-01','2026-07-31'),'Aug3-Dec14 (dev+Dec)':dr('2026-08-03','2026-12-14'),'Feb1-Dec16 all':dr('2026-02-01','2026-12-16'),
      'Strategy sample days (265)':sorted(d1|d2)}
print('=== BUY AND HOLD ===')
for name,days in wins.items():
    for asset,px in (('BTC',btc),('ETH',eth)):
        rs=[ret(px,d) for d in days]; rs=[r for r in rs if r is not None]
        s=stats(rs)
        print(f"{name:30s} {asset} n={s['n']} total={s['total']*100:6.1f}% vol={s['vol']*100:5.1f}% sharpe={s['sharpe']:5.2f} CI[{s['lo']:5.2f},{s['hi']:5.2f}] mdd={s['mdd']*100:6.1f}%")
    rs=[ret(btc,d) for d in days]; rs=[r for r in rs if r is not None]
    s=stats(rs,fee=0.0025)
    print(f"{name:30s} IBIT~ (BTC less 0.25%/yr) sharpe={s['sharpe']:5.2f} total={s['total']*100:6.1f}%")
# strategy daily sharpe on same sample days, base 2500
byd={}
for x in T: byd[x['date']]=byd.get(x['date'],0)+x['pnl']
def strat(days):
    rs=[byd.get(d,0)/2500 for d in days]
    return stats(rs)
for name,days in (('All 265 sample days',sorted(d1|d2)),('OOS Feb-Jul days',sorted(d2)),):
    s=strat(days); print(f"STRATEGY {name}: total={s['total']*100:.1f}% vol={s['vol']*100:.1f}% sharpe={s['sharpe']:.2f} CI[{s['lo']:.2f},{s['hi']:.2f}] mdd={s['mdd']*100:.1f}%")
print('\n=== BREAK-EVEN / EDGE ===')
P=[x['pnl'] for x in T]; print('n',len(T),'mean pnl',round(st.mean(P),2),'mean net entry edge',round(st.mean(x['edge'] for x in T),2),
      'mean settle',round(st.mean(x['settle'] for x in T),2),'mean delfee',round(st.mean(x['delfee'] for x in T),2),'mean gross',round(st.mean(x['gross'] for x in T),2))
print('edge needed extra to break even per trade (mean): ',round(-st.mean(P),2))
def boot(v):
    n=len(v); ms=sorted(st.mean(random.choices(v,k=n)) for _ in range(3000)); return ms[75],ms[2924]
print('edge>X  n  total  mean  win%  CI(mean)')
for X in (1,2,3,5,7,10,15,20,25):
    s=[x['pnl'] for x in T if x['edge']>X]
    if len(s)>=5:
        lo,hi=boot(s); print(f"{X:5d} {len(s):4d} {sum(s):8.1f} {st.mean(s):7.2f} {100*sum(1 for v in s if v>0)/len(s):5.0f}% [{lo:6.1f},{hi:6.1f}]")
    else: print(X,len(s))
# regression pnl on edge
xs=[x['edge'] for x in T]; ys=P
mx,my=st.mean(xs),st.mean(ys)
b=sum((a-mx)*(c-my) for a,c in zip(xs,ys))/sum((a-mx)**2 for a in xs); a0=my-b*mx
res=[c-(a0+b*a) for a,c in zip(xs,ys)]; se=math.sqrt(sum(r*r for r in res)/(len(xs)-2)/sum((a-mx)**2 for a in xs))
print(f"OLS pnl = {a0:.2f} + {b:.2f}*edge  (slope se {se:.2f})  -> implied break-even edge {(-a0/b if b>0 else float('nan')):.1f}")
# by edge bucket
print('edge quartiles',[round(q,1) for q in st.quantiles(xs,n=4)])
# simulation: win rate / payoff structure
w=[v for v in P if v>0]; l=[v for v in P if v<=0]
print('wins',len(w),round(st.mean(w),1),'losses',len(l),round(st.mean(l),1),'win rate',round(len(w)/len(P)*100))
