# Numbers for the report (Kalshi vs Deribit threshold strategy)
Every figure below comes from our own replays. Sample: BTC Aug-Dec 2026 plus Feb-Jul extension; ETH Feb-Dec 2026.

## T1. Headline results (frozen rules, taker fills)
| | BTC | ETH |
|---|---|---|
| Trades | 97 (95 of 265 sample days) | 56 (201 usable dates) |
| Total P&L | -$1,831 | -$1,873 |
| Mean P&L per trade (95% CI) | -$18.88 (-33.1 to -4.9) | -$33.45 (-55.7 to -11.4) |
| Win rate | 59% | 54% |
| Avg win / avg loss | +$24 / -$80 | +$27.1 / -$103.3 |
| Worst trade | -$195.55 | n/a (not computed) |
| Out-of-sample only (Dec + Feb-Jul) | 64 trades, -$7.35 (CI -22.5 to +6.5) | whole sample is out of sample |

## T2. Where the money goes (per trade)
| | BTC | ETH |
|---|---|---|
| Gross entry edge | $20.02 | $23.05 |
| Net entry edge after fees | $15.14 | $14.26 |
| Entry fees (Kalshi + Deribit) | $4.9 | $8.8 |
| Settlement flows | -$31.70 (t = -4.3) | -$44.14 (t = -3.88) |
| Delivery fee + $1 | -$2.3 | -$3.6 |
| Net P&L | -$18.88 | -$33.45 |
Kalshi fee formula: round up(0.07 x C x P x (1-P)); max 1.75 cents per contract at 50 cents.

## T3. Capital, volatility, Sharpe
| | BTC | ETH |
|---|---|---|
| Capital per trade (Kalshi / Deribit margin) | $113 / $1,240 (about $1,353) | $116 / $2,125 |
| Capital base used for Sharpe | $2,500 | $5,000 |
| Annualized volatility | 33.9% | 14.1% |
| Annualized Sharpe (95% CI) | -2.98 (-4.70 to -1.03) | -3.1 (-4.51 to -1.36) |
| Max drawdown | -$1,831 | not computed |
Sharpe uses 0% risk-free, sqrt(365), daily P&L on the strategy's own sample days. Volatility depends on the assumed base.

## T4. Early vs late ladder, and benchmark disagreement (post hoc split)
| | BTC early | BTC late | ETH early | ETH late |
|---|---|---|---|---|
| Trades | 30 | 67 | 18 | 38 |
| Mean P&L | -$17.1 | -$19.7 | -$15.7 | -$41.9 |
| Mean settlement flow | -$40.0 | -$28.0 | -$34.6 | -$48.7 |
| Kalshi and Deribit settled on opposite sides | 1 (3%) | 14 (21%) | 0 | 14 (37%) |
| Mean settlement, disagreeing trades | | about -$163 (all BTC: 15 trades) | | about -$139 (14 trades) |
| P&L when both agreed (known only after the fact) | -$22.0 (29) | +$20.9 (53) | -$15.7 (18) | +$8.7 (24) |
Early ladder pooled (BTC + ETH): 48 trades, mean -$16.58, 95% CI -$30.6 to -$1.8, win rate 31%.
Late-ladder gains when both agreed cannot be traded on; it is an ex-post decomposition.

## T5. Does the apparent edge predict profit?
| Edge threshold (BTC) | Trades | Mean P&L (95% CI) |
|---|---|---|
| All | 97 | -$18.88 |
| > $10 | 60 | -$16.12 (-33 to -0.6) |
| > $20 | 26 | -$6.47 (-27 to +14.5) |
OLS (BTC): P&L = -23.24 + 0.29 x edge, slope se 0.65. ETH buckets: >$10 -$42.8; >$20 -$29.6.

## T6. Sensitivity (exploratory)
| Change | BTC (Feb-Jul extension) | ETH |
|---|---|---|
| Quote age <= 180 s | 90 trades, -$506 | 77 trades, -$2,130 |
| No 60 s entry delay | 94 trades, -$924 | 90 trades, -$2,378 |
| No delivery fee | 60 trades, -$470 | -$1,729 |
| Quote age <= 10 s | n/a | 29 trades, -$928 |
| Kalshi maker fee = 0 (no maker fee on crypto series), scenario | -$16.97 per trade (CI -31.7 to -2.9), total -$1,646 | -$30.62 (CI -51.5 to -9.1), total -$1,715 |
| Filters: Kalshi price 5-95c and entry >=30 min before expiry (post hoc) | -$15.23 (75 trades, CI -32.8 to +1.7) | -$38.82 (50 trades) |
| Profit horizon N95 = (1.645 sigma/mu)^2 | unreachable (mean < 0) | unreachable (mean < 0) |
Maker fills are a scenario, not verified: a resting order may not fill.

## T7. Calibration test (one observation per threshold at about 07:30 UTC; 133 BTC, 369 ETH)
| Subsample | n | Mean Kalshi prob. | Mean Deribit-implied prob. | Brier Kalshi | Brier Deribit | Difference (CI) |
|---|---|---|---|---|---|---|
| Early, vs Kalshi outcome | 91 | 0.853 | 0.846 | 0.0668 | 0.0824 | -0.0156 (-0.037 to +0.006) |
| Late, vs Kalshi outcome | 411 | 0.851 | 0.919 | 0.1028 | 0.1455 | -0.0427 (-0.061 to -0.026) |
| Late, vs Deribit outcome (S > K) | 411 | 0.851 | 0.919 | 0.0388 | 0.0384 | +0.0004 (-0.014 to +0.012) |
Deribit-implied probability = (mid of lower call - mid of upper call) / width; approximates a digital contract (BTC is symmetric, ETH is not). Base rate about 85% yes.

## T8. Placebo (random thresholds and entry times, same dates and counts, 5,000 draws)
| | Real | Placebo mean (95% range) |
|---|---|---|
| BTC | -$18.88 | -$38.66 (-56.8 to -20.5) |
| ETH | -$33.45 | -$114.07 (-168.4 to -67.9) |
The edge screen avoids the worst fills but does not produce a profit. Candidate rows with edge > $1: -$29.97 (BTC) vs -$34.89 otherwise.

## T9. Width test (exploratory, BTC, 97 dates)
| | K+-500 (0.2 BTC/leg, $4,000 cap) | K+-1000 (baseline) |
|---|---|---|
| Trades | 29 | 41 (same tickers) |
| Mean P&L | -$58.12 (CI -93 to -24) | -$32.06 (CI -58 to -9) |
| Net entry edge | $7.80 | $12.15 |
| Settlement flow | -$61.76 | -$41.81 |
Signal level (matched): settlement -$44.6 vs -$47.6. Narrower spread does not reduce the drift. ETH (earlier, Feb-Jul): $25-wide 40 trades -$34.7; $50-wide 36 trades -$58.7.

## T10. Costs of alternatives, round trip on $1,353 (our average BTC capital per trade)
| Route | Fee rate | Cost |
|---|---|---|
| Our Kalshi-Deribit trade | measured | $7.20 |
| Coinbase Intro tier (taker / maker) | 0.90% / 0.50% | $24.35 / $13.53 |
| Coinbase Advanced 2 (taker / maker) | 0.30% / 0.15% | $8.12 / $4.06 |
| Binance spot, regular | 0.1% | $2.71 |
| Binance.US (taker / maker) | 0.02% / 0% | $0.54 / $0 |
| IBIT | 0.25% per year | about $0.01 per day, plus spread |
Source for Coinbase tiers: coinbase.com/advanced-portfolio/fees, viewed by the user on Dec 18, 2026. Binance.US promotion ends Jan 15, 2027.

## T11. Buy-and-hold (contiguous windows)
| Window | BTC return, vol, Sharpe | ETH return, vol, Sharpe |
|---|---|---|
| Feb 1 - Jul 31 | -23.4%, 42.7%, -1.04 | -29.4%, 59.7%, -0.88 |
| Aug 3 - Dec 14 | -25.4%, 51.7%, -1.28 | -20.9%, 56.5%, -0.85 |
| Feb 1 - Dec 16 | -46.8%, 46.9%, -1.30 (CI -3.39 to +0.85) | -47.9%, 58.5%, -0.98 (CI -3.12 to +1.06) |
Strategy Sharpe is measured on its own sample days, so the comparison is not strictly like for like.

## Limits to state in the report
- Rules were chosen after the pilot, not preregistered; Aug-Nov is development data.
- Sample coverage: 95 of 265 BTC days with trades; the sample undercounts crash days; Mar 26, Apr 16, ETH Thursdays, and ETH Jul 18 - Aug 3 have holes.
- Early/late and agree/disagree splits were made after seeing results.
- Taker fills assumed; no market-impact or queue-position model; Kalshi depth not verified.

## T12. Robustness added Dec 18 (run: python reproduce.py)
| Check | Result |
|---|---|
| Early/late pattern, BTC development (Aug-Nov) | early 4 trades -$31.2; late 26 trades -$41.8, 31% opposite-side settlements |
| Early/late pattern, BTC out-of-sample | early 26 trades -$15.0; late 41 trades -$5.6, 15% opposite-side |
| Early/late pattern, ETH | early 18 trades -$15.7; late 38 trades -$41.9, 37% opposite-side |
| Coverage: mean daily move, all 319 days vs sample days | 1.71% vs 1.41% (sample undercounts big moves) |
| Mean BTC daily P&L, raw vs reweighted by move size | -$6.91 vs -$6.88 per day (95% CI -12.2 to -1.8) |
| Power, early ladder (n=48, sd $50.4) | detects about $20 per trade at 80% power; one-sided: profit above $1.7 per trade ruled out |
| Trades needed to confirm a $10 effect | about 460 (sd $76.7); about 1,850 for $5 |
| BTC out-of-sample strict (64 trades, excludes 3 pilot-date trades) | -$7.35, CI -22.5 to +6.5 (includes zero) |
| BTC out-of-sample + ETH pooled (67 + 56 trades) | -$20.27, CI -33.8 to -7.6 |

## T13 Signal-level view (BTC, exploratory, date-clustered bootstrap; no caps, contract-level)
| Rule | Ladder | n | Apparent edge | Realised P&L/trade | 95% CI | Win |
|---|---|---|---|---|---|---|
| First signal, enter at signal (no persistence/delay) | all | 222 | $15.46 | -$16.31 | -26.1 to -6.9 | 42% |
| | early | 126 | $20.73 | -$12.62 | -20.8 to -3.8 | 23% |
| | late | 96 | $8.55 | -$21.14 | -41.0 to -3.3 | 68% |
| First persistent signal, enter +60s (baseline rule, no caps) | all | 117 | $14.76 | -$18.24 | -33.8 to -4.3 | 58% |
| | early | 40 | $24.28 | -$11.97 | -26.3 to +4.2 | 25% |
| Signals that vanish within 60s | all | 146 | $16.33 | -$19.49 | -30.4 to -8.5 | 31% |
Only 34% of first signals persist 60s. Baseline replay reproduces 97 trades / -$1,831.11.

## T14 Why calendar days drop out (BTC, Feb 1-Dec 16 = 319 days)
| Cause | Days |
|---|---|
| Usable rows, trade placed | 95 |
| Usable rows, no trade (strict rules not met) | 170 |
| Files present but no overlapping quotes (empty Deribit quote files for far strikes, missing/empty Kalshi candles) | 32 |
| Not in any plan (17 are Thursdays: no 08:00 UTC early ladder; plus Aug 1, 2, Aug 6, Dec 1) | 20 |
| Kalshi data missing (Mar 26) | 1 |
| Deribit quotes missing (Apr 16) | 1 |

## T15 BTC early-ladder expansion (8 nearest thresholds/day instead of 4; same frozen rules; exploratory robustness row)
| Sample | n | Total | Per trade | 95% CI (date-clustered) | Win |
|---|---|---|---|---|---|
| Baseline BTC early (4 thresholds) | 30 | -$513.7 | -$17.12 | -32.4 to +0.3 | 20% |
| BTC early, 8 thresholds | 47 | -$700.9 | -$14.91 | -28.6 to -0.1 | 23% |
| Newly added thresholds only | 24 | -$215.4 | -$8.97 | -29.1 to +14.5 | 33% |
| Pooled early, BTC (8 thr.) + ETH | 65 | -$983.2 | -$15.13 | -28.6 to -0.8 | 31% |
| BTC8 early, Feb-Jul / Aug-Dec | 43 / 4 | -$576.3 / -$124.7 | -$13.40 / -$31.16 | -27.6 to +2.9 / n=4 | |
Notes: 942 planned Kalshi tickers, 688 returned data (254 returned 404, mostly Aug-Dec early tickers I generated from the naming pattern); Deribit quotes for 77 downloaded options were empty. Opposite-side settlements on early ladder: 2 of 47. Shared daily capital caps mean the pooled replay differs slightly from a sum of separate runs (late trades 67 -> 65 in the combined run).
