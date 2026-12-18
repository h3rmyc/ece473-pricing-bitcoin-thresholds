import json,statistics as st,math,random
exec(open('src/backtest/engine_btc_initial.py').read())
rows=build();old=replay(rows)
new=json.load(open('src/backtest/trades_ext_abc.json'))
seen={'2026-03-01','2026-04-01','2026-05-01'}
dev=[t for t in old if t['date']<'2026-12-02'];dec=[t for t in old if t['date']>='2026-12-02']
nw=[t for t in new if t['date'] not in seen];ns=[t for t in new if t['date'] in seen]
def s(n,tr):
    p=[t['pnl'] for t in tr];m=sum(p)/len(p);sd=st.stdev(p);se=sd/math.sqrt(len(p))
    w=[x for x in p if x>0];l=[x for x in p if x<=0]
    random.seed(1);bs=sorted(sum(random.choices(p,k=len(p)))/len(p) for _ in range(5000))
    print(f'{n:34s} n={len(p):3d} total={sum(p):9.2f} mean={m:7.2f} t={m/se:5.2f} 95%CI[{bs[125]:.1f},{bs[4875]:.1f}] win%={len(w)/len(p):.0%} avgwin={sum(w)/len(w):.1f} avgloss={sum(l)/len(l):.1f}')
s('development Aug-Nov',dev);s('Dec holdout',dec);s('Feb-Jul new (unseen)',nw);s('Seen Mar/Apr/May 1',ns)
s('all out-of-sample (Dec+Feb-Jul)',dec+nw);s('everything',dev+dec+new)
for lad in('early','late'):
    s(f'{lad} ladder, all',[t for t in dev+dec+new if t['ladder']==lad])
import csv
seen_d=seen
out=[]
for t in dev:out.append(dict(sample='development Aug-Nov',**t))
for t in dec:out.append(dict(sample='Dec holdout',**t))
for t in new:out.append(dict(sample='seen pilot date (Mar/Apr/May 1)' if t['date'] in seen else 'Feb-Jul unseen',**t))
with open('src/backtest/all_baseline_trades_pooled.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=['sample','date','ladder','dir','K','entry','pnl']);w.writeheader()
    for r in out:w.writerow({k:r[k] for k in w.fieldnames})
print(len(out))
