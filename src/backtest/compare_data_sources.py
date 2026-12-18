import sys
exec(open('src/backtest/engine_btc_pilot.py').read())
D0,D1='2026-11-01','2026-11-10'
def sub(rows):return [r for r in rows if D0<=r['date']<=D1]
SRC[0]='coinapi';ca=sub(build())
SRC[0]='tardis';ta=sub(build())
print('market-minute rows  coinapi',len(ca),' tardis',len(ta))
def show(name,rows,**kw):
    tr=replay(rows,**kw);print(f'{name:42s}',summ(tr));return tr
for lab,rows in (('CoinAPI',ca),('Tardis',ta)):
    show(lab+' baseline (60s age, 60s delay)',rows)
    show(lab+' age<=180s',rows,age=180)
    show(lab+' age any (exploratory)',rows,age=1e9)
    show(lab+' age any, no delay',rows,age=1e9,delay=0)
tr=replay(ta,age=1e9)
import json
for t in tr:print(t)
json.dump(tr,open('tardis_nov_trades.json','w'))
