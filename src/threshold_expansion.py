import json,pickle,collections
exec(open('src/backtest/engine_btc.py').read())
for x in json.load(open('data/raw/deribit_delivery_prices_btc.json')):deliv.setdefault(x['date'],x['delivery_price'])
GROUPS[:]=[('F','data/raw/expd/dmerge',[('data/raw/exp8/kalshi_exp_plan.csv','data/raw/expd/kalshi_exp')])]
rows=build();pickle.dump(rows,open('rows_exp.pkl','wb'))
print('rows',len(rows),'dates',len({r['date'] for r in rows}),'tickers',len({r['ticker'] for r in rows}))
old=pickle.load(open('rows_all.pkl','rb'))
for name,rr in [('new thresholds only',rows),('baseline+new',old+rows)]:
    tr=replay(rr);print(name,summ(tr))
    for lad in('early','late'):
        t=[x for x in tr if x['ladder']==lad];print('  ',lad,summ(t))
tr=replay(rows)
json.dump(tr,open('trades_exp_new.json','w'))
