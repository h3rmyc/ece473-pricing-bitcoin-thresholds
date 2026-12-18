import os,sys,json,statistics as st,collections,math,random
random.seed(3)
exec(open('src/backtest/engine_eth_width.py').read())
plans=[('data/raw/ethk/kalshi_eth_plan_A.csv','data/raw/keth/kalshi_eth_A'),('data/raw/ethk/kalshi_eth_plan_B.csv','data/raw/keth_b2/kalshi_eth_B')]
rows,sk=build(plans);base=replay(rows)
P=[t['pnl'] for t in base];S=[t['settle'] for t in base]
print('STEP',STEP,'n',len(base),'total',round(sum(P),1),'mean',round(st.mean(P),1),'settle mean',round(st.mean(S),1),'net edge',round(st.mean(t['edge'] for t in base),1),'widths',collections.Counter(t['hi']-t['lo'] for t in base),'skipped bracket',sk['no bracket<=50'])
