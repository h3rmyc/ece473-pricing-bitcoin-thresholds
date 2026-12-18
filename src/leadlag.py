import json,csv,glob,random,statistics as st,collections,sys,os
def series_btc():
    src=open('src/backtest/engine_btc.py').read().split('def build')[0];ns={};exec(src,ns)
    out=[]
    for gname,ddir,plans in ns['GROUPS']:
        for plan,kdir in plans:
            for r in csv.DictReader(open(plan)):
                day=r['date'];K=int(r['threshold']);t=r['ticker']
                try:cand=json.load(open(f'{kdir}/{t}.candles.json'))['candlesticks']
                except FileNotFoundError:continue
                S=ns['deliv'][day];t0=ns['ts'](day+'T07:00:00Z');lo=ns['dq'](ddir,day,K-1000,False);hi=ns['dq'](ddir,day,K+1000,False)
                s=[]
                for c in cand:
                    T=c['end_period_ts']
                    if not(t0<T<=t0+3600):continue
                    ya=ns['g'](c['yes_ask'],'close');yb=ns['g'](c['yes_bid'],'close');a=ns['last'](lo,T);b=ns['last'](hi,T)
                    if not a or not b or not ya or yb is None:continue
                    if min(a[1],a[3],b[1],b[3])<=0 or max(T-a[0],T-b[0])>120:continue
                    s.append((int((T-t0)//60),(ya+yb)/2,.1*S*((a[1]+a[3])/2-(b[1]+b[3])/2)/200))
                out.append((day,t,r['ladder'],s))
    return out
def series_eth():
    os.chdir('data/raw/rethe');ns={};exec(open('src/backtest/engine_eth.py').read().split('def build')[0],ns)
    avail=collections.defaultdict(list)
    for (d,k),p in ns['QF'].items():
        if ns['dq'](d,k)[0]:avail[d].append(k)
    out=[]
    for plan,kdir in [('data/raw/ethk/kalshi_eth_plan_A.csv','data/raw/keth/kalshi_eth_A'),('data/raw/ethk/kalshi_eth_plan_B.csv','data/raw/keth_b2/kalshi_eth_B')]:
        for r in csv.DictReader(open(plan)):
            day=r['date'];K=int(r['threshold']);t=r['ticker']
            if day not in ns['deliv'] or day not in avail:continue
            lo=max([k for k in avail[day] if k<K],default=None);hi=min([k for k in avail[day] if k>K],default=None)
            if lo is None or hi is None or hi-lo>50:continue
            try:cand=json.load(open(f'{kdir}/{t}.candles.json'))['candlesticks']
            except FileNotFoundError:continue
            S=ns['deliv'][day];t0=ns['ts'](day+'T07:00:00Z');w=hi-lo;Q=200/w;ql=ns['dq'](day,lo);qh=ns['dq'](day,hi);s=[]
            for c in cand:
                T=c['end_period_ts']
                if not(t0<T<=t0+3600):continue
                ya=ns['g'](c['yes_ask'],'close');yb=ns['g'](c['yes_bid'],'close');a=ns['last'](ql,T);b=ns['last'](qh,T)
                if not a or not b or not ya or yb is None:continue
                if min(a[1],a[3],b[1],b[3])<=0 or max(T-a[0],T-b[0])>120:continue
                s.append((int((T-t0)//60),(ya+yb)/2,Q*S*((a[1]+a[3])/2-(b[1]+b[3])/2)/200))
            out.append((day,t,r['ladder'],s))
    return out
res={}
for nm,f in(('BTC',series_btc),('ETH',series_eth)):
    res[nm]=f();print(nm,len(res[nm]),'tickers; with >=5 pts',sum(len(x[3])>=5 for x in res[nm]))
json.dump(res,open('ll_series.json','w'))
