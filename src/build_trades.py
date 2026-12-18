import json,math,statistics as st,random,sys
sys.argv=['x']
exec(open('src/backtest/engine_btc.py').read())
for x in json.load(open('data/raw/deribit_delivery_prices_btc.json')):deliv.setdefault(x['date'],x['delivery_price'])
SRC[0]='coinapi'
r1=build();d1={r['date'] for r in r1};t1=replay(r1)
GROUPS[:]=[('E',f'data/raw/ce{b}/coinapi_ext_{b}',[('data/raw/ext/kalshi_ext_plan.csv','data/raw/kext/kalshi_ext')]) for b in 'abc']
r2=build();d2={r['date'] for r in r2};t2=replay(r2)
json.dump(dict(t=t1+t2,d1=sorted(d1),d2=sorted(d2)),open('src/backtest/metrics_data.json','w'))
print(len(d1),len(d2),len(t1),len(t2))
