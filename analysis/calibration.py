import sys,json,random,statistics as st,collections,math
sys.path.insert(0,str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from config import DERIVED
O=json.load(open(DERIVED/'obs_btc.json'))+json.load(open(DERIVED/'obs_eth.json'))
for o in O:o['pd']=min(max(o['pd'],0),1)
def br(p,y):return (p-y)**2
def ll(p,y):
    p=min(max(p,.01),.99);return -(y*math.log(p)+(1-y)*math.log(1-p))
def rep(name,S,ykey):
    n=len(S)
    bk=[br(o['pk'],o[ykey]) for o in S];bd=[br(o['pd'],o[ykey]) for o in S]
    diff=[a-b for a,b in zip(bk,bd)]  # >0: Kalshi worse
    dates=collections.defaultdict(list)
    for o,d in zip(S,diff):dates[o['date']].append(d)
    keys=list(dates);random.seed(11);bs=[]
    for _ in range(4000):
        s=[];[s.extend(dates[k]) for k in random.choices(keys,k=len(keys))];bs.append(st.mean(s))
    bs.sort()
    print(f'{name:26s} n={n:3d} Brier Kalshi {st.mean(bk):.4f} Deribit {st.mean(bd):.4f} diff(K-D) {st.mean(diff):+.4f} CI[{bs[100]:+.4f},{bs[3900]:+.4f}] | logloss K {st.mean(ll(o["pk"],o[ykey]) for o in S):.3f} D {st.mean(ll(o["pd"],o[ykey]) for o in S):.3f} | mean pk {st.mean(o["pk"] for o in S):.3f} pd {st.mean(o["pd"] for o in S):.3f} base {st.mean(o[ykey] for o in S):.3f}')
for ykey in('yes','yd'):
    print('--- outcome =',ykey)
    for nm,S in(('ALL',O),('BTC',[o for o in O if o['a']=='BTC']),('ETH',[o for o in O if o['a']=='ETH']),('early',[o for o in O if o['ladder']=='early']),('late',[o for o in O if o['ladder']=='late']),('BTC early',[o for o in O if o['a']=='BTC' and o['ladder']=='early']),('BTC late',[o for o in O if o['a']=='BTC' and o['ladder']=='late']),('ETH early',[o for o in O if o['a']=='ETH' and o['ladder']=='early']),('ETH late',[o for o in O if o['a']=='ETH' and o['ladder']=='late'])):
        if S:rep(nm,S,ykey)
# gap pd-pk and relation to outcome
print('mean pd-pk',round(st.mean(o['pd']-o['pk'] for o in O),4))
