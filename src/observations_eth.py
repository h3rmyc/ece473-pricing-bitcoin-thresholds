import json,csv
exec(open('src/backtest/engine_eth.py').read().split('def build')[0])
plans=[('data/raw/ethk/kalshi_eth_plan_A.csv','data/raw/keth/kalshi_eth_A'),('data/raw/ethk/kalshi_eth_plan_B.csv','data/raw/keth_b2/kalshi_eth_B')]
avail=defaultdict(list)
for (d,k),p in QF.items():
    if dq(d,k)[0]:avail[d].append(k)
obs=[]
for plan,kdir in plans:
    for r in csv.DictReader(open(plan)):
        day=r['date'];K=int(r['threshold']);t=r['ticker'];lad=r['ladder']
        if day not in deliv or day not in avail:continue
        lo=max([k for k in avail[day] if k<K],default=None);hi=min([k for k in avail[day] if k>K],default=None)
        if lo is None or hi is None or hi-lo>MAXW:continue
        try:
            cand=json.load(open(f'{kdir}/{t}.candles.json'))['candlesticks'];m=json.load(open(f'{kdir}/{t}.market.json'));m=m.get('market',m)
        except FileNotFoundError:continue
        S=deliv[day];t0=ts(day+'T07:00:00Z');yes=1 if m['result']=='yes' else 0;w=hi-lo;Q=N/w;ql=dq(day,lo);qh=dq(day,hi);best=None
        for c in cand:
            T=c['end_period_ts']
            if not(t0<T<t0+3600):continue
            ya=g(c['yes_ask'],'close');yb=g(c['yes_bid'],'close');a=last(ql,T);b=last(qh,T)
            if not a or not b or not ya or yb is None or not(0<ya<1):continue
            if min(a[1],a[3],b[1],b[3])<=0 or max(T-a[0],T-b[0])>60:continue
            d=abs(T-(t0+1800))
            if best is None or d<best[0]:best=(d,T,ya,yb,a,b)
        if best:
            _,T,ya,yb,a,b=best;pk=(ya+yb)/2;pd=Q*S*((a[1]+a[3])/2-(b[1]+b[3])/2)/N
            obs.append(dict(a='ETH',date=day,ladder=lad,K=K,pk=pk,pd=pd,yes=yes,yd=int(S>K),S=S,ya=ya,yb=yb,pos=(K-lo)/w))
json.dump(obs,open('src/obs_eth.json','w'));print(len(obs))
