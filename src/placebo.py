import json,random,statistics as st,collections,sys
def dlv(Q,S,lo,hi):return Q*sum(min(.00015*S,.125*max(S-x,0)) for x in (lo,hi))
def prep(rows,Qf):
    out=[]
    for r in rows:
        if r['dir']!='yes_short' or r['age']>60:continue
        Q=Qf(r);r=dict(r);r['pnl']=r['edge']+r['settle']-dlv(Q,r['S'],r['lo'],r['hi'])-1;out.append(r)
    return out
btc=prep(json.load(open('src/backtest/rows_w1000.json')),lambda r:0.1)
sys.path.insert(0,'data/raw/rethe')
import os
os.chdir('data/raw/rethe')
exec(open('src/backtest/engine_eth.py').read().split('def replay')[0])
er,_=build([('data/raw/ethk/kalshi_eth_plan_A.csv','data/raw/keth/kalshi_eth_A'),('data/raw/ethk/kalshi_eth_plan_B.csv','data/raw/keth_b2/kalshi_eth_B')])
eth=prep(er,lambda r:r['Q'])
real={'BTC':json.load(open('src/backtest/metrics_data.json'))['t'],'ETH':json.load(open('src/backtest/eth_trades_AB.json'))}
for name,rows in(('BTC',btc),('ETH',eth)):
    R=real[name];cnt=collections.Counter(t['date'] for t in R)
    byd=collections.defaultdict(lambda:collections.defaultdict(list))
    for r in rows:byd[r['date']][r['ticker']].append(r)
    obs=st.mean(t['pnl'] for t in R)
    random.seed(21);dist=[]
    for _ in range(5000):
        s=[]
        for d,n in cnt.items():
            tk=list(byd.get(d,{}))
            if not tk:continue
            for k in random.sample(tk,min(n,len(tk))):s.append(random.choice(byd[d][k])['pnl'])
        dist.append(st.mean(s))
    dist.sort()
    allp=[r['pnl'] for r in rows]
    print(name,'real mean',round(obs,2),'| placebo mean',round(st.mean(dist),2),'95% range',round(dist[125],1),round(dist[4875],1),'| frac placebo<=real',round(sum(d<=obs for d in dist)/len(dist),3),'| all candidate rows mean',round(st.mean(allp),2),len(allp),'rows')
    # edge-sign split among all rows
    pos=[r['pnl'] for r in rows if r['edge']>1];neg=[r['pnl'] for r in rows if r['edge']<=1]
    print('   rows edge>1:',len(pos),round(st.mean(pos),2),'| rows edge<=1:',len(neg),round(st.mean(neg),2))
