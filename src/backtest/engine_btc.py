import json,csv,math,glob,os,datetime as dt,sys
from collections import defaultdict
import pandas as pd
Q=0.1;N=200
sr=pd.read_csv('data/raw/bm/inputs/settlement_risk_by_date.csv');deliv=dict(zip(sr.expiration_date,sr.deribit_delivery_usd))
deliv.update({x['date']:x['delivery_price'] for x in json.load(open('data/raw/kz/kalshi/deribit_delivery_prices.json'))['result']['data'] if x['date']>='2026-12-01'})
def ts(s):
    s=s.rstrip('Z');h,_,f=s.partition('.');return dt.datetime.strptime(h,'%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp()+float('0.'+f if f else 0)
GROUPS=[('A','data/raw/cq/coinapi',[('data/raw/kal/kalshi_plan.csv','data/raw/kz/kalshi'),('data/raw/r3/late_plan.csv','data/raw/kl/kalshi_late')]),
        ('B','data/raw/b1/coinapi_b1',[('data/raw/big/kalshi_batch1.csv','data/raw/b1k/kalshi_b1')]),
        ('C','data/raw/rest/coinapi_rest',[('data/raw/big/kalshi_rest.csv','data/raw/krest/kalshi_rest')]),
        ('D','data/raw/dc/coinapi_dec',[('data/raw/dec/dec_kalshi.csv','data/raw/dk3/kalshi_dec')])]
maxlag=[0.0]
import gzip,bisect
SRC=['coinapi']
def tq(day,k,capture):
    d=int(day[8:10]);f=f'data/raw/tn2/tardis_nov/{day}_BTC-{d}NOV26-{k}-C.csv.gz'
    if not os.path.exists(f):return []
    out=[]
    for r in csv.DictReader(gzip.open(f,'rt')):
        te=int(r['timestamp'])/1e6;tc=int(r['local_timestamp'])/1e6
        def fl(x):
            return float(x) if x not in ('',None) else -1.0
        out.append((max(te,tc) if capture else te,fl(r['bid_price']),fl(r['bid_amount']),fl(r['ask_price']),fl(r['ask_amount'])))
    out.sort();return out
def dq(ddir,day,k,capture):
    if SRC[0]=='tardis':return tq(day,k,capture)
    try:q=json.load(open(f'{ddir}/{day}_{k}.json'))
    except FileNotFoundError:return []
    out=[]
    for x in q:
        te=ts(x['time_exchange']);tc=ts(x['time_coinapi']);maxlag[0]=max(maxlag[0],tc-te)
        out.append((max(te,tc) if capture else te,x['bid_price'],x['bid_size'],x['ask_price'],x['ask_size']))
    out.sort();return out
def last(q,T):
    if not q:return None
    if not hasattr(last,'c'):last.c={}
    e=last.c.get(id(q))
    if e is None or e[0] is not q:e=last.c[id(q)]=(q,[x[0] for x in q])
    ks=e[1]
    i=bisect.bisect_right(ks,T)-1
    return q[i] if i>=0 else None
def g(o,k):
    for kk in (k+'_dollars',k):
        if kk in o and o[kk] is not None:return float(o[kk])
def kfee(n,p):
    c=n*p;return math.ceil((c+.07*n*p*(1-p))*10000-1e-8)/10000-c
def dfee(ix,pr):return Q*ix*min(.0003,.125*pr)
def build(capture=False):
    rows=[]
    for gname,ddir,plans in GROUPS:
        for plan,kdir in plans:
            for r in csv.DictReader(open(plan)):
                day=r['date'];K=int(r['threshold']);t=r['ticker'];lad=r['ladder']
                try:
                    cand=json.load(open(f'{kdir}/{t}.candles.json'))['candlesticks'];m=json.load(open(f'{kdir}/{t}.market.json'));m=m.get('market',m)
                except FileNotFoundError:continue
                S=deliv[day];t0=ts(day+'T07:00:00Z');yes=1 if m['result']=='yes' else 0
                lo=dq(ddir,day,K-1000,capture);hi=dq(ddir,day,K+1000,capture)
                for c in cand:
                    T=c['end_period_ts']
                    if not(t0<T<t0+3600):continue
                    ya=g(c['yes_ask'],'close');yb=g(c['yes_bid'],'close');a=last(lo,T);b=last(hi,T)
                    if not a or not b:continue
                    age=max(T-a[0],T-b[0]);ix=S
                    # direction 1: buy Yes + short spread (sell lo at bid, buy hi at ask)
                    if ya and 0<ya<1 and a[1]>0 and a[2]>=Q and b[3]>0 and b[4]>=Q:
                        gross=Q*a[1]*ix-Q*b[3]*ix-N*ya;fk=kfee(N,ya);fd=dfee(ix,a[1])+dfee(ix,b[3]);mark=(a[1]+a[3])/2 if a[3]>0 else a[1]
                        im=(max(.15-max(((K-1000)-ix)/ix,0),.10)+mark)*Q*ix
                        owed=Q*(max(S-(K-1000),0)-max(S-(K+1000),0))
                        rows.append(dict(g=gname,date=day,ladder=lad,ticker=t,dir='yes_short',K=K,T=int(T),age=age,edge=gross-fk-fd,gross=gross,fk=fk,fd=fd,kfund=N*ya+fk,dfund=im+b[3]*Q*ix+fd,settle=N*yes-owed,S=S,yes=yes,lo=K-1000,hi=K+1000))
                    # direction 2: buy No (cost 1-yes_bid) + long spread (buy lo at ask, sell hi at bid)
                    if yb is not None and 0<yb<1 and a[3]>0 and a[4]>=Q and b[1]>0 and b[2]>=Q:
                        pno=1-yb;gross=Q*b[1]*ix-Q*a[3]*ix-N*pno;fk=kfee(N,pno);fd=dfee(ix,b[1])+dfee(ix,a[3]);mark=(b[1]+b[3])/2 if b[3]>0 else b[1]
                        im=(max(.15-max(((K+1000)-ix)/ix,0),.10)+mark)*Q*ix
                        pay=Q*(max(S-(K-1000),0)-max(S-(K+1000),0))
                        rows.append(dict(g=gname,date=day,ladder=lad,ticker=t,dir='no_long',K=K,T=int(T),age=age,edge=gross-fk-fd,gross=gross,fk=fk,fd=fd,kfund=N*pno+fk,dfund=im+a[3]*Q*ix+fd,settle=N*(1-yes)+pay,S=S,yes=yes,lo=K-1000,hi=K+1000))
    return rows
def replay(rows,age=60,delay=60,cost=1,dirs=('yes_short','no_long'),delfee=True,early_from=0):
    idx={(r['ticker'],r['dir'],r['T']):r for r in rows if r['age']<=age and r['dir'] in dirs}
    by=defaultdict(list)
    for r in idx.values():
        if r['edge']>cost:by[r['date']].append(r)
    trades=[]
    for day,sig in sorted(by.items()):
        placed=set();uk=ud=0.0
        for r in sorted(sig,key=lambda x:(x['T'],x['ticker'],x['dir'])):
            if r['ticker'] in placed:continue
            if r['ladder']=='early' and r['T']<int(dt.datetime.fromisoformat(day+'T07:00:00+00:00').timestamp())+early_from*60:continue
            f=idx.get((r['ticker'],r['dir'],r['T']+delay))
            if f is None or f['edge']<=cost:continue
            k=f['kfund'];d=f['dfund']+cost
            if uk+k>500 or ud+d>2000:continue
            uk+=k;ud+=d;placed.add(r['ticker'])
            S=f['S'];fee=Q*sum(min(.00015*S,.125*max(S-x,0)) for x in (f['lo'],f['hi'])) if delfee else 0
            trades.append(dict(date=day,group=f['g'],ladder=f['ladder'],dir=f['dir'],K=f['K'],entry=dt.datetime.fromtimestamp(f['T'],dt.timezone.utc).strftime('%H:%M'),pnl=round(f['edge']+f['settle']-fee-cost,2),kcap=f['kfund'],dcap=f['dfund']+cost,gross=f['gross'],fk=f['fk'],fd=f['fd'],edge=f['edge'],settle=f['settle'],delfee=fee,S=f['S'],lo=f['lo'],hi=f['hi'],Kd=f['K'],yes=f['yes']))
    return trades
def summ(tr):return f'trades {len(tr):3d} losers {sum(t["pnl"]<0 for t in tr):3d} P&L {sum(t["pnl"] for t in tr):9.2f}'
