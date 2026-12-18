import sys, json, math, random, statistics as st, collections
sys.path.insert(0, str(__import__('pathlib').Path(__file__).resolve().parents[1]))
from config import DERIVED
B = json.load(open(DERIVED/'trades_btc.json')); E = json.load(open(DERIVED/'trades_eth.json'))
days = json.load(open(DERIVED/'sample_days_btc.json')); SD = sorted(set(days['d1']) | set(days['d2']))
def boot(x, n=4000, seed=1):
    random.seed(seed); m = sorted(st.mean(random.choices(x, k=len(x))) for _ in range(n)); return round(m[int(.025*n)], 1), round(m[int(.975*n)], 1)
def mis(t): return (t['S'] > t['K']) != (t['yes'] == 1)
m = lambda T, k: st.mean(t[k] for t in T)
print('== T1/T2 headline (per trade)')
for nm, T in (('BTC', B), ('ETH', E)):
    p = [t['pnl'] for t in T]
    print(f"{nm}: n={len(T)} total={sum(p):.0f} mean={st.mean(p):.2f} CI{boot(p)} win={sum(x>0 for x in p)/len(p):.0%} gross={m(T,'gross'):.2f} entry_fees={m(T,'fk')+m(T,'fd'):.2f} settle={m(T,'settle'):.2f} delivery+1={m(T,'delfee')+1:.2f}")
print('== T3 BTC Sharpe (daily P&L over the 265 sample days, $2,500 base, sqrt(365))')
pd = collections.defaultdict(float)
for t in B: pd[t['date']] += t['pnl']
x = [pd.get(d, 0)/2500 for d in SD]
sh = lambda v: st.mean(v)/st.pstdev(v)*math.sqrt(365)
random.seed(1); bs = sorted(sh(random.choices(x, k=len(x))) for _ in range(4000))
print(f"BTC Sharpe {sh(x):.2f} CI({bs[100]:.2f}, {bs[3900]:.2f}); vol {st.pstdev(x)*math.sqrt(365):.1%}")
print('== T4 early vs late')
for nm, T in (('BTC', B), ('ETH', E)):
    for lad in ('early', 'late'):
        L = [t for t in T if t['ladder'] == lad]
        print(f"{nm} {lad}: n={len(L)} mean={m(L,'pnl'):.1f} settle={m(L,'settle'):.1f} opposite-side={sum(map(mis,L))} ({sum(map(mis,L))/len(L):.0%})")
e = [t['pnl'] for t in B+E if t['ladder'] == 'early']
print(f"Early pooled: n={len(e)} mean={st.mean(e):.2f} CI{boot(e, seed=7)} win={sum(v>0 for v in e)/len(e):.0%}")
print('== T5 edge buckets (BTC)')
for th in (0, 10, 20):
    L = [t for t in B if t['edge'] > th]; p = [t['pnl'] for t in L]; print(f"edge>{th}: n={len(L)} mean={st.mean(p):.2f} CI{boot(p)}")
