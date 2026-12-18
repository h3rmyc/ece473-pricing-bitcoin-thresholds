import os,json,sys,collections
mode=sys.argv[1]
os.environ['W']='500' if mode=='500' else '1000';os.environ['QQ']='0.2' if mode=='500' else '0.1'
exec(open('src/backtest/engine_btc_width.py').read())
rows=build()
json.dump(rows,open(f'src/backtest/rows_w{mode}.json','w'))
print(mode,'rows',len(rows),'tickers',len({(r['date'],r['ticker']) for r in rows}))
