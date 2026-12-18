import json,math,statistics as st,random,datetime as dt
D=json.load(open('src/backtest/metrics_data.json'));T=D['t'];d1,d2=D['d1'],D['d2']
seen={'2026-03-01','2026-04-01','2026-05-01'}
def sh(daily,ann=365):
    m=st.mean(daily);s=st.stdev(daily);return m/s*math.sqrt(ann) if s>0 else float('nan')
def boot(daily,n=4000):
    random.seed(7);out=[]
    for _ in range(n):
        x=random.choices(daily,k=len(daily));s=st.stdev(x)
        if s>0:out.append(st.mean(x)/s*math.sqrt(365))
    out.sort();return out[int(.025*len(out))],out[int(.975*len(out))]
def mdd(series):
    pk=0;c=0;dd=0
    for v in series:
        c+=v;pk=max(pk,c);dd=min(dd,c-pk)
    return dd
def report(name,trades,days):
    days=sorted(days);by={}
    for t in trades:by[t['date']]=by.get(t['date'],0)+t['pnl']
    daily_pnl=[by.get(d,0.0) for d in days]
    capk=[t['kcap'] for t in trades];capd=[t['dcap'] for t in trades];cap=[a+b for a,b in zip(capk,capd)]
    roc=[t['pnl']/c for t,c in zip(trades,cap)]
    base=2500.0
    daily_ret=[p/base for p in daily_pnl]
    # trade-day Sharpe on deployed capital
    td=[(by[d]/sum(t['kcap']+t['dcap'] for t in trades if t['date']==d)) for d in by]
    print(f'\n== {name}: {len(trades)} trades on {len(by)} of {len(days)} sample days')
    print(f' total P&L ${sum(t["pnl"] for t in trades):,.2f}; mean/trade ${st.mean(t["pnl"] for t in trades):.2f}; sd/trade ${st.stdev(t["pnl"] for t in trades):.2f}; worst trade ${min(t["pnl"] for t in trades):.2f}; best ${max(t["pnl"] for t in trades):.2f}')
    print(f' capital per trade: Kalshi mean ${st.mean(capk):.0f} (max {max(capk):.0f}); Deribit margin mean ${st.mean(capd):.0f} (max {max(capd):.0f}); total mean ${st.mean(cap):.0f}')
    print(f' return on capital per trade: mean {st.mean(roc)*100:.2f}% sd {st.stdev(roc)*100:.2f}%; per-trade Sharpe {st.mean(roc)/st.stdev(roc):.3f}')
    lo,hi=boot(daily_ret)
    print(f' daily return on $2,500 base (zeros on no-trade days): mean {st.mean(daily_ret)*100:.4f}%/day sd {st.stdev(daily_ret)*100:.3f}%/day; annualized return {st.mean(daily_ret)*365*100:.1f}%; annualized vol {st.stdev(daily_ret)*math.sqrt(365)*100:.1f}%; Sharpe {sh(daily_ret):.2f} (95% CI {lo:.2f}..{hi:.2f})')
    print(f' trade-days only, return on deployed capital: Sharpe(ann, 365) {sh(td):.2f}')
    print(f' max drawdown (cumulative P&L, date order) ${mdd([by.get(d,0) for d in days]):.2f}; worst day ${min(daily_pnl):.2f}')
    g=sum(t['gross'] for t in trades);fk=sum(t['fk'] for t in trades);fd=sum(t['fd'] for t in trades);dl=sum(t['delfee'] for t in trades)
    e=sum(t['edge'] for t in trades);se=sum(t['settle'] for t in trades);extra=len(trades)*1.0
    print(f' decomposition: gross entry edge ${g:,.2f}; Kalshi fees ${fk:,.2f}; Deribit entry fees ${fd:,.2f} => net entry edge ${e:,.2f}; settlement flows ${se:,.2f}; delivery fee ${dl:,.2f}; extra cost ${extra:,.2f}; total ${e+se-dl-extra:,.2f}')
    print(f' fees as share of gross edge: {(fk+fd+dl+extra)/g*100:.0f}%  (gross edge/trade ${g/len(trades):.2f}, all-in fees/trade ${(fk+fd+dl+extra)/len(trades):.2f})')
    return daily_pnl
alld=set(d1)|set(d2)
oos_days=[d for d in d1 if d>='2026-12-02']+[d for d in d2 if d not in seen]
report('ALL 97 trades',T,alld)
oos=[t for t in T if (t['date']>='2026-12-02' or '2026-02-01'<=t['date']<='2026-07-31') and t['date'] not in seen]
report('OUT-OF-SAMPLE (Dec + Feb-Jul unseen)',oos,oos_days)
dev=[t for t in T if '2026-08-01'<=t['date']<='2026-11-30'];report('DEVELOPMENT Aug-Nov',dev,[d for d in d1 if d<'2026-12-02'])
