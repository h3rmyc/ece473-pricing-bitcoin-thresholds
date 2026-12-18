"""Round-trip cost of alternative ways to hold crypto, on the average BTC capital per trade.
Fee tiers as shown on the exchanges' fee pages on 2026-12-18 (taker, maker; fraction per side)."""
CAP=1353.0
tiers={'Coinbase entry':(0.0090,0.0050),'Coinbase Advanced 1':(0.0075,0.0035),'Coinbase Advanced 2':(0.0030,0.0015),
       'Coinbase Advanced 3':(0.0015,0.0010),'Coinbase VIP 1':(0.0010,0.0006),'Binance spot':(0.0010,0.0010),'Binance.US':(0.0002,0.0)}
print(f'Capital per trade: ${CAP:,.0f}   Hedge all-in cost (entry+delivery fees+$1): $7.20')
for k,(t,m) in tiers.items():
    print(f'{k:22s} taker ${2*t*CAP:6.2f}  maker ${2*m*CAP:6.2f}')
print(f'IBIT 0.25% annual sponsor fee: ${0.0025*CAP/365:.3f} per day (excludes bid-ask spread)')
