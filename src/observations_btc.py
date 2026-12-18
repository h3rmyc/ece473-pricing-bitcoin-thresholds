import json,csv,os,glob
src=open('src/backtest/engine_btc.py').read().split('def build')[0]
exec(src)
EX=sorted(glob.glob('data/raw/cb500_0*/*/'))
obs=[]
for gname,ddir,plans in GROUPS:
    for plan,kdir in plans:
        for r in csv.DictReader(open(plan)):
            day=r['date'];K=int(r['threshold']);t=r['ticker'];lad=r['ladder']
            try:
                cand=json.load(open(f'{kdir}/{t}.candles.json'))['candlesticks'];m=json.load(open(f'{kdir}/{t}.market.json'));m=m.get('market',m)
            except FileNotFoundError:continue
            S=deliv[day];t0=ts(day+'T07:00:00Z');yes=1 if m['result']=='yes' else 0
            lo=dq(ddir,day,K-1000,False);hi=dq(ddir,day,K+1000,False)
            best=None
            for c in cand:
                T=c['end_period_ts']
                if not(t0<T<t0+3600):continue
                ya=g(c['yes_ask'],'close');yb=g(c['yes_bid'],'close');a=last(lo,T);b=last(hi,T)
                if not a or not b or not ya or yb is None or not(0<ya<1):continue
                if min(a[1],a[3],b[1],b[3])<=0:continue
                if max(T-a[0],T-b[0])>60:continue
                d=abs(T-(t0+1800))
                if best is None or d<best[0]:best=(d,T,ya,yb,a,b)
            if best:
                _,T,ya,yb,a,b=best;ix=S
                pk=(ya+yb)/2;pd=Q*ix*((a[1]+a[3])/2-(b[1]+b[3])/2)/N
                obs.append(dict(a='BTC',date=day,ladder=lad,K=K,pk=pk,pd=pd,yes=yes,yd=int(S>K),S=S,ya=ya,yb=yb))
json.dump(obs,open('obs_btc.json','w'));print(len(obs))
