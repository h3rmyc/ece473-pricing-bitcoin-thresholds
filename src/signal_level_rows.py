import json,glob,collections,pickle
exec(open('src/backtest/engine_btc.py').read())
for x in json.load(open('data/raw/deribit_delivery_prices_btc.json')):deliv.setdefault(x['date'],x['delivery_price'])
GROUPS+= [('E',f'data/raw/ce{b}/coinapi_ext_{b}',[('data/raw/ext/kalshi_ext_plan.csv','data/raw/kext/kalshi_ext')]) for b in 'abc']
rows=build()
seen={'2026-03-01','2026-04-01','2026-05-01'}
pickle.dump(rows,open('src/backtest/rows_all.pkl','wb'))
print(len(rows),len({r['date'] for r in rows}))
b=replay([r for r in rows if r['date'] not in seen]);print(summ(b))
b2=replay(rows);print(summ(b2))
