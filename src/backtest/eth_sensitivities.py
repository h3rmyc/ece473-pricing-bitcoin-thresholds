import sys,json,statistics as st,collections,random,math,datetime
random.seed(11)
exec(open('src/backtest/engine_eth.py').read())
plans=[('data/raw/ethk/kalshi_eth_plan_A.csv','data/raw/keth/kalshi_eth_A'),('data/raw/ethk/kalshi_eth_plan_B.csv','data/raw/keth_b2/kalshi_eth_B')]
rows,skipped=build(plans)
print('skipped',dict(skipped))
ds=sorted({r['date'] for r in rows}); print('dates with usable rows',len(ds),ds[0],ds[-1],'rows',len(rows))
base=replay(rows);print('BASELINE',summ(base))
print('no cap:',summ(replay(rows,dcap=1e9)))
for lad in ('early','late'):print(' ',lad,summ([t for t in base if t['ladder']==lad]))
print('dirs',collections.Counter(t['dir'] for t in base))
bm=collections.defaultdict(list)
for t in base:bm[t['date'][:7]].append(t)
for m in sorted(bm):print('  ',m,summ(bm[m]))
P=[t['pnl'] for t in base];n=len(P)
def boot(v,k=4000):
    ms=sorted(st.mean(random.choices(v,k=len(v))) for _ in range(k));return ms[int(.025*k)],ms[int(.975*k)]
lo,hi=boot(P)
print('n',n,'total',round(sum(P),1),'mean',round(st.mean(P),2),'sd',round(st.stdev(P),2),'CI95',round(lo,1),round(hi,1),'win%',round(100*sum(p>0 for p in P)/n),'avg win',round(st.mean([p for p in P if p>0]),1),'avg loss',round(st.mean([p for p in P if p<=0]),1))
print('gross',round(st.mean(t['gross'] for t in base),2),'fk',round(st.mean(t['fk'] for t in base),2),'fd',round(st.mean(t['fd'] for t in base),2),'net edge',round(st.mean(t['edge'] for t in base),2),'settle',round(st.mean(t['settle'] for t in base),2),'delfee',round(st.mean(t['delfee'] for t in base),2))
S=[t['settle'] for t in base];print('settle t-stat',round(st.mean(S)/(st.stdev(S)/math.sqrt(n)),2))
print('capital per trade: kalshi',round(st.mean(t['kcap'] for t in base)),'deribit',round(st.mean(t['dcap'] for t in base)),'max d',round(max(t['dcap'] for t in base)))
print('fees share of gross', round((sum(t['fk']+t['fd']+t['delfee']+1 for t in base))/sum(t['gross'] for t in base)*100),'%')
# between/above outcome
c=collections.defaultdict(list)
for t in base:
    c['below lo' if t['S']<t['lo'] else 'above hi' if t['S']>=t['hi'] else 'between'].append(t)
for k,v in c.items():print(k,len(v),'mean settle',round(st.mean(x['settle'] for x in v),1),'mean pnl',round(st.mean(x['pnl'] for x in v),1))
for y in (0,1):
    v=[t for t in base if t['yes']==y];print('yes=',y,len(v),'mean settle',round(st.mean(x['settle'] for x in v),1))
# daily sharpe, base 5000 over contiguous Feb4..last usable date
byd=collections.defaultdict(float)
for t in base:byd[t['date']]+=t['pnl']
d0=datetime.date.fromisoformat(ds[0]);d1=datetime.date.fromisoformat(ds[-1])
days=[(d0+datetime.timedelta(i)).isoformat() for i in range((d1-d0).days+1)]
rs=[byd.get(d,0)/5000 for d in days]
sh=[];
for _ in range(3000):
    s=[rs[random.randrange(len(rs))] for _ in rs];sd=st.stdev(s);sh.append(st.mean(s)/sd*math.sqrt(365) if sd>0 else 0)
sh.sort();print('days',len(days),'trade days',len(byd),'daily Sharpe (base $5,000)',round(st.mean(rs)/st.stdev(rs)*math.sqrt(365),2),'CI',round(sh[75],2),round(sh[2924],2),'vol',round(st.stdev(rs)*math.sqrt(365)*100,1),'%')
# edge buckets
print('edge>X n mean')
for X in (1,5,10,15,20):
    s=[t['pnl'] for t in base if t['edge']>X];print(X,len(s),round(st.mean(s),1) if s else None)
json.dump(base,open('src/backtest/eth_trades_AB.json','w'))
# sensitivity
for name,kw in (('age<=180',dict(age=180)),('age<=10',dict(age=10)),('no delay',dict(delay=0)),('no delivery fee',dict(delfee=False))):
    print(name,summ(replay(rows,**kw)))
