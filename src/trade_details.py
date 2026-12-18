import json,math,statistics as st,random,datetime as dt,sys
sys.argv=['x']
exec(open('src/backtest/engine_btc.py').read())
for x in json.load(open('data/raw/deribit_delivery_prices_btc.json')):deliv.setdefault(x['date'],x['delivery_price'])
GA=list(GROUPS)
SRC[0]='coinapi'
t_old=replay(build())                       # Aug-Dec (groups A-D)
GROUPS[:]=[('E',f'data/raw/ce{b}/coinapi_ext_{b}',[('data/raw/ext/kalshi_ext_plan.csv','data/raw/kext/kalshi_ext')]) for b in 'abc']
t_new=replay(build())
allt=t_old+t_new
json.dump(allt,open('src/backtest/trades_full_detail.json','w'))
print(len(t_old),len(t_new),len(allt))
