import pickle,json,random,statistics as st,collections
exec(open('src/backtest/engine_btc.py').read())
old=pickle.load(open('rows_all.pkl','rb'));new=pickle.load(open('rows_exp.pkl','rb'))
def boot(v,d,B=5000):
    random.seed(1);bd=collections.defaultdict(list)
    for x,k in zip(v,d):bd[k].append(x)
    ks=list(bd);o=[]
    for _ in range(B):
        s=[]
        for k in random.choices(ks,k=len(ks)):s+=bd[k]
        o.append(sum(s)/len(s))
    o.sort();return o[int(.025*B)],o[int(.975*B)]
def rep(name,t):
    p=[x['pnl'] for x in t];lo,hi=boot(p,[x['date'] for x in t])
    print(f"{name:42s} n={len(t):3d} total {sum(p):8.1f} mean {st.mean(p):6.2f} CI[{lo:6.1f},{hi:6.1f}] win {100*sum(q>0 for q in p)/len(p):4.1f}% dates {len({x['date'] for x in t})}")
base=replay(old);ext=replay(old+new)
rep('baseline BTC early (30)',[x for x in base if x['ladder']=='early'])
rep('BTC early with 8 thresholds',[x for x in ext if x['ladder']=='early'])
rep('new thresholds only (own replay)',replay(new))
eth=json.load(open('src/backtest/eth_trades_AB.json'));ee=[x for x in eth if x['ladder']=='early']
print('ETH early',len(ee))
pool=[x for x in ext if x['ladder']=='early']+ee
rep('pooled early BTC8 + ETH',pool)
seen={'2026-03-01','2026-04-01','2026-05-01'}
rep('BTC8 early, Feb-Jul only',[x for x in ext if x['ladder']=='early' and x['date']<'2026-08-01'])
rep('BTC8 early, Aug-Dec only',[x for x in ext if x['ladder']=='early' and x['date']>='2026-08-01'])
# opposite-side settlement
e=[x for x in ext if x['ladder']=='early']
opp=sum(1 for x in e if (x['S']>x['Kd'])!=(x['yes']==1));print('early opposite-side',opp,'of',len(e))
json.dump(ext,open('trades_btc_ext8.json','w'))
