import pickle,random,statistics as st,collections,json
exec(open('src/backtest/engine_btc.py').read().split('def build')[0])
rows=pickle.load(open('rows_all.pkl','rb'))
def dfee_(r):
    S=r['S'];return Q*sum(min(.00015*S,.125*max(S-x,0)) for x in (r['lo'],r['hi']))
def pnl(r):return r['edge']+r['settle']-dfee_(r)-1
idx={(r['ticker'],r['dir'],r['T']):r for r in rows if r['age']<=60}
def boot(v,d,B=4000,seed=1):
    random.seed(seed);bd=collections.defaultdict(list)
    for x,dd in zip(v,d):bd[dd].append(x)
    ks=list(bd);n=len(v);out=[]
    for _ in range(B):
        s=[];
        for k in random.choices(ks,k=len(ks)):s+=bd[k]
        out.append(sum(s)/len(s))
    out.sort();return out[int(.025*B)],out[int(.975*B)]
def rep(name,trs):
    for lad in ('all','early','late'):
        t=[x for x in trs if lad=='all' or x['ladder']==lad]
        if not t:print(name,lad,0);continue
        p=[pnl(x) for x in t];lo,hi=boot(p,[x['date'] for x in t])
        print(f"{name:34s}{lad:6s} n={len(t):4d} apparent edge ${st.mean(x['edge'] for x in t):6.2f} realised ${st.mean(p):7.2f} CI[{lo:7.2f},{hi:7.2f}] win {100*sum(q>0 for q in p)/len(p):4.1f}%")
# 1 first signal per ticker (either direction), no persistence, no delay, no caps
first={}
for r in sorted((r for r in idx.values() if r['edge']>1),key=lambda x:(x['T'],x['dir'])):
    first.setdefault(r['ticker'],r)
rep('first signal, enter at signal',list(first.values()))
# 2 first signal that persists 60s later, enter at +60 (baseline rule minus caps)
pers={}
for r in sorted((r for r in idx.values() if r['edge']>1),key=lambda x:(x['T'],x['dir'])):
    if r['ticker'] in pers:continue
    f=idx.get((r['ticker'],r['dir'],r['T']+60))
    if f is not None and f['edge']>1:pers[r['ticker']]=f
rep('first persistent signal, +60s',list(pers.values()))
# 3 signals that fail persistence (vanish within 60s)
van=[r for t,r in first.items() if not((t,r['dir'],r['T']+60) in idx and idx[(t,r['dir'],r['T']+60)]['edge']>1)]
rep('signals that vanish within 60s',van)
print('share of first signals that persist',round(100*(1-len(van)/len(first)),1),'%')
