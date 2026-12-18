import sys;sys.argv=['x']
exec(open('src/backtest/engine_btc_pilot.py').read())
import datetime as dt
# 1) update counts in 07:00-08:00 per option
import collections
tot=collections.defaultdict(lambda:[0,0,0,0]);pairs=0
import re
for f in sorted(glob.glob('data/raw/rest/coinapi_rest/2026-11-*.json')):
    m=re.search(r'(2026-11-\d\d)_(\d+)\.json',f);day,k=m.group(1),int(m.group(2))
    if day>'2026-11-10':continue
    t0=ts(day+'T07:00:00Z')
    c=[x for x in dq('data/raw/rest/coinapi_rest',day,k,False) if t0<=x[0]<t0+3600]
    SRC[0]='tardis';t=[x for x in tq(day,k,False) if t0<=x[0]<t0+3600];SRC[0]='coinapi'
    if not t and not c:continue
    pairs+=1;tot['n'][0]+=len(c);tot['n'][1]+=len(t)
    print(day,k,'coinapi',len(c),'tardis',len(t))
print('pairs',pairs,'total coinapi',tot['n'][0],'tardis',tot['n'][1])
