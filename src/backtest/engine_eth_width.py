import json,csv,math,glob,os,bisect,datetime as dt,sys
from collections import defaultdict
STEP=int(os.environ.get('STEP','25')); N=200; KCAP=500; DCAP=float(os.environ.get('DCAP','4500')); MAXW=50
deliv={x['date']:x['delivery_price'] for x in json.load(open('data/raw/deribit_delivery_prices_eth.json'))}
def ts(s):
    s=s.rstrip('Z');h,_,f=s.partition('.');return dt.datetime.strptime(h,'%Y-%m-%dT%H:%M:%S').replace(tzinfo=dt.timezone.utc).timestamp()+float('0.'+f if f else 0)
# CoinAPI ETH quote files: {date}_{strike}.json across batches
QF={}
for p in glob.glob('data/raw/ceth*/*/*.json'):
    b=os.path.basename(p)
    if b=='summary.json':continue
    d,k=b[:-5].split('_');QF[(d,int(k))]=p
QC={}
def dq(day,k):
    key=(day,k)
    if key in QC:return QC[key]
    p=QF.get(key);out=[]
    if p:
        try:q=json.load(open(p))
        except Exception:q=[]
        for x in q:
            te=ts(x['time_exchange']);tc=ts(x['time_coinapi'])
            out.append((max(te,tc),x['bid_price'],x['bid_size'],x['ask_price'],x['ask_size']))
        out.sort()
    QC[key]=(out,[x[0] for x in out]);return QC[key]
def last(e,T):
    q,ks=e
    if not q:return None
    i=bisect.bisect_right(ks,T)-1
    return q[i] if i>=0 else None
def g(o,k):
    for kk in (k+'_dollars',k):
        if kk in o and o[kk] is not None:return float(o[kk])
def kfee(n,p):
    c=n*p;return math.ceil((c+.07*n*p*(1-p))*10000-1e-8)/10000-c
def dfee(Q,ix,pr):return Q*ix*min(.0003,.125*pr)
def build(plans):
    rows=[];skipped=defaultdict(int)
    avail=defaultdict(list)
    for (d,k),p in QF.items():
        if dq(d,k)[0] and k%STEP==0:avail[d].append(k)
    for plan,kdir in plans:
        for r in csv.DictReader(open(plan)):
            day=r['date'];K=int(r['threshold']);t=r['ticker'];lad=r['ladder']
            if day not in deliv or day not in avail:skipped['no deribit data/day']+=1;continue
            lo=max([k for k in avail[day] if k<K],default=None);hi=min([k for k in avail[day] if k>K],default=None)
            if lo is None or hi is None or hi-lo>MAXW:skipped['no bracket<=50']+=1;continue
            try:
                cand=json.load(open(f'{kdir}/{t}.candles.json'))['candlesticks'];m=json.load(open(f'{kdir}/{t}.market.json'));m=m.get('market',m)
            except FileNotFoundError:skipped['no kalshi file']+=1;continue
            S=deliv[day];t0=ts(day+'T07:00:00Z');yes=1 if m['result']=='yes' else 0
            w=hi-lo;Q=N/w;qlo=dq(day,lo);qhi=dq(day,hi)
            for c in cand:
                T=c['end_period_ts']
                if not(t0<T<t0+3600):continue
                ya=g(c['yes_ask'],'close');yb=g(c['yes_bid'],'close');a=last(qlo,T);b=last(qhi,T)
                if not a or not b:continue
                age=max(T-a[0],T-b[0]);ix=S
                base=dict(g='ETH',date=day,ladder=lad,ticker=t,K=K,T=int(T),age=age,S=S,yes=yes,lo=lo,hi=hi,Q=Q,w=w)
                if ya and 0<ya<1 and a[1]>0 and a[2]>=Q and b[3]>0 and b[4]>=Q:
                    gross=Q*a[1]*ix-Q*b[3]*ix-N*ya;fk=kfee(N,ya);fd=dfee(Q,ix,a[1])+dfee(Q,ix,b[3]);mark=(a[1]+a[3])/2 if a[3]>0 else a[1]
                    im=(max(.15-max((lo-ix)/ix,0),.10)+mark)*Q*ix;owed=Q*(max(S-lo,0)-max(S-hi,0))
                    rows.append(dict(base,dir='yes_short',edge=gross-fk-fd,gross=gross,fk=fk,fd=fd,kfund=N*ya+fk,dfund=im+b[3]*Q*ix+fd,settle=N*yes-owed))
                if yb is not None and 0<yb<1 and a[3]>0 and a[4]>=Q and b[1]>0 and b[2]>=Q:
                    pno=1-yb;gross=Q*b[1]*ix-Q*a[3]*ix-N*pno;fk=kfee(N,pno);fd=dfee(Q,ix,b[1])+dfee(Q,ix,a[3]);mark=(b[1]+b[3])/2 if b[3]>0 else b[1]
                    im=(max(.15-max((hi-ix)/ix,0),.10)+mark)*Q*ix;pay=Q*(max(S-lo,0)-max(S-hi,0))
                    rows.append(dict(base,dir='no_long',edge=gross-fk-fd,gross=gross,fk=fk,fd=fd,kfund=N*pno+fk,dfund=im+a[3]*Q*ix+fd,settle=N*(1-yes)+pay))
    return rows,skipped
def replay(rows,age=60,delay=60,cost=1,dirs=('yes_short','no_long'),delfee=True,dcap=None):
    dcap=dcap or DCAP
    idx={(r['ticker'],r['dir'],r['T']):r for r in rows if r['age']<=age and r['dir'] in dirs}
    by=defaultdict(list)
    for r in idx.values():
        if r['edge']>cost:by[r['date']].append(r)
    trades=[]
    for day,sig in sorted(by.items()):
        placed=set();uk=ud=0.0
        for r in sorted(sig,key=lambda x:(x['T'],x['ticker'],x['dir'])):
            if r['ticker'] in placed:continue
            f=idx.get((r['ticker'],r['dir'],r['T']+delay))
            if f is None or f['edge']<=cost:continue
            k=f['kfund'];d=f['dfund']+cost
            if uk+k>KCAP or ud+d>dcap:continue
            uk+=k;ud+=d;placed.add(r['ticker'])
            S=f['S'];fee=f['Q']*sum(min(.00015*S,.125*max(S-x,0)) for x in (f['lo'],f['hi'])) if delfee else 0
            trades.append(dict(date=day,ladder=f['ladder'],dir=f['dir'],K=f['K'],lo=f['lo'],hi=f['hi'],Q=f['Q'],entry=dt.datetime.fromtimestamp(f['T'],dt.timezone.utc).strftime('%H:%M'),pnl=round(f['edge']+f['settle']-fee-cost,2),kcap=f['kfund'],dcap=f['dfund']+cost,gross=f['gross'],fk=f['fk'],fd=f['fd'],edge=f['edge'],settle=f['settle'],delfee=fee,S=S,yes=f['yes']))
    return trades
def summ(tr):return f'trades {len(tr):3d} losers {sum(t["pnl"]<0 for t in tr):3d} P&L {sum(t["pnl"] for t in tr):9.2f}'
