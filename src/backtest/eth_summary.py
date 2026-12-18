import sys,json,statistics as st,collections
exec(open('src/backtest/engine_eth.py').read())
plans=[('data/raw/ethk/kalshi_eth_plan_A.csv','data/raw/keth/kalshi_eth_A')]
rows,skipped=build(plans)
print('skipped',dict(skipped)); ds=sorted({r['date'] for r in rows}); print('dates with usable rows',len(ds),ds[0],ds[-1],'rows',len(rows))
print('width dist',collections.Counter(r['w'] for r in rows))
base=replay(rows);print('BASELINE',summ(base))
print('no cap:',summ(replay(rows,dcap=1e9)))
for lad in ('early','late'):print(' ',lad,summ([t for t in base if t['ladder']==lad]))
print('dirs',collections.Counter(t['dir'] for t in base))
if base:
    P=[t['pnl'] for t in base];print('mean',round(st.mean(P),2),'sd',round(st.stdev(P),2) if len(P)>1 else None,'win%',round(100*sum(p>0 for p in P)/len(P)))
    print('mean gross',round(st.mean(t['gross'] for t in base),2),'edge',round(st.mean(t['edge'] for t in base),2),'settle',round(st.mean(t['settle'] for t in base),2),'dcap',round(st.mean(t['dcap'] for t in base)),'kcap',round(st.mean(t['kcap'] for t in base)))
    print('widths',collections.Counter(t['hi']-t['lo'] for t in base))
for t in base[:60]:print(t['date'],t['ladder'],t['K'],t['lo'],t['hi'],round(t['Q'],1),t['entry'],t['pnl'],'edge',round(t['edge'],1),'settle',round(t['settle'],1),'S',t['S'],'yes',t['yes'])
json.dump(base,open('src/backtest/eth_trades_A.json','w'))
