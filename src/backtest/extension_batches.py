import sys,json,glob
exec(open('src/backtest/engine_btc_pilot.py').read())
for x in json.load(open('data/raw/deribit_delivery_prices_btc.json')):deliv.setdefault(x['date'],x['delivery_price'])
BATCH=sys.argv[1:]  # e.g. a b c
GROUPS[:]=[('E',f'data/raw/ce{b}/coinapi_ext_{b}',[('data/raw/ext/kalshi_ext_plan.csv','data/raw/kext/kalshi_ext')]) for b in BATCH]
SRC[0]='coinapi'
rows=build()
seen={'2026-03-01','2026-04-01','2026-05-01'}
ds=sorted({r['date'] for r in rows});print('dates with usable rows',len(ds),ds[0],ds[-1],'rows',len(rows))
def show(name,rr,**kw):
    tr=replay(rr,**kw);print(f'{name:44s}',summ(tr));return tr
base=show('baseline (60s age, 60s delay)',rows)
show('baseline excl. seen dates (Mar/Apr/May 1)',[r for r in rows if r['date'] not in seen])
show('no delivery fee',rows,delfee=False)
show('age<=180s',rows,age=180)
show('age<=10s',rows,age=10)
show('no delay (enter at signal)',rows,delay=0)
show('early ladder waits to 07:05',rows,early_from=5)
for lad in ('early','late'):
    t=[x for x in base if x['ladder']==lad];print(f'  {lad:5s}',summ(t))
import collections
bm=collections.defaultdict(list)
for t in base:bm[t['date'][:7]].append(t)
for m in sorted(bm):print('  ',m,summ(bm[m]))
print('both directions? ',collections.Counter(t['dir'] for t in base))
for t in base:print(t)
json.dump(base,open(f'src/backtest/trades_ext_{"".join(BATCH)}.json','w'))
