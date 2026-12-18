import pickle,csv,glob,os,json,datetime as dt,collections
exec(open('src/backtest/engine_btc.py').read().split('def build')[0])
for x in json.load(open('data/raw/deribit_delivery_prices_btc.json')):deliv.setdefault(x['date'],x['delivery_price'])
GROUPS+= [('E',f'data/raw/ce{b}/coinapi_ext_{b}',[('data/raw/ext/kalshi_ext_plan.csv','data/raw/kext/kalshi_ext')]) for b in 'abc']
rows=pickle.load(open('rows_all.pkl','rb'));rd={r['date'] for r in rows}
trades=json.load(open('metrics_data.json'))['t'];td={t['date'] for t in trades}
plan=collections.defaultdict(list)  # date -> (ticker,kdir,ddirs,K)
for gname,ddir,plans in GROUPS:
    for p,kdir in plans:
        for r in csv.DictReader(open(p)):plan[r['date']].append((r['ticker'],kdir,ddir,int(r['threshold'])))
days=[];d=dt.date(2026,2,1)
while d<=dt.date(2026,12,16):days.append(d.isoformat());d+=dt.timedelta(1)
cause=collections.Counter();ex=collections.defaultdict(list)
for day in days:
    if day in rd:
        c='has usable rows, trade placed' if day in td else 'has usable rows, no trade (rules not met)'
    elif day not in deliv: c='no Deribit delivery price'
    elif day not in plan: c='not in any download plan'
    else:
        kok=any(os.path.exists(f'{k}/{t}.candles.json') and os.path.exists(f'{k}/{t}.market.json') for t,k,_,_ in plan[day])
        dok=any(os.path.exists(f'{dd}/{day}_{K-1000}.json') and os.path.exists(f'{dd}/{day}_{K+1000}.json') for t,k,dd,K in plan[day])
        c=('Kalshi data missing' if not kok else '')+(' + ' if (not kok and not dok) else '')+('Deribit quotes missing' if not dok else '')
        if kok and dok:c='both present but no overlapping quotes in 07-08 UTC window'
    cause[c]+=1;ex[c].append(day)
print(len(days),'calendar days')
for c,n in cause.most_common():print(f'{n:4d}  {c}  e.g. {ex[c][:4]}')
json.dump({c:ex[c] for c in ex},open('gap_days.json','w'))
