# Hedging Kalshi Threshold Contracts with Deribit Call Spreads

Ralitsa Hovanessian, Hermione Cao, Olivia Duan
ECE/COS 473, Princeton University, Fall 2026

We test whether differences between Kalshi threshold prices and Deribit call spread prices on BTC and ETH can be traded profitably. The sample runs from February to December 2026.

The BTC strategy lost $18.88 per trade across 97 trades, and the ETH strategy lost $33.45 across 56. Most of the loss arose at settlement rather than entry. The two venues settle at different times on the late Kalshi ladder, and in 21% of BTC trades and 37% of ETH trades they settled on opposite sides of the threshold. The 48 trades on the aligned ladder also lost money, averaging −$16.58 per trade. The full results, including alternative entry rules and comparisons with spot trading, are discussed in the paper.

**Running the code**

```bash
pip install matplotlib
python reproduce.py
```

The script uses the files in `data/derived/` to print the report statistics and generate figures in `outputs/`. No API key is required. The ETH Sharpe calculation and placebo test require the original quote data.

To run the accounting and numerical checks:

```bash
python -m pytest tests
```

**Trading rules**

For BTC, we purchase 200 Yes contracts on Kalshi and short a Deribit call spread with strikes $1,000 above and below the threshold, at 0.1 BTC per leg. We examine four thresholds per ladder. Both option quotes must be no more than 60 seconds old and carry sufficient size. The estimated edge must exceed $1 after fees at both the signal and 60 seconds later, when the position is entered. Daily capital limits are $500 on Kalshi and $2,000 on Deribit.

For ETH, we use the nearest listed strikes around the threshold, with a maximum spread width of $50. The position size is 200 divided by the spread width, and the daily Deribit capital limit is $4,500.

**Data**

Kalshi prices come from the public API as one-minute candlesticks. Deribit quotes were purchased through CoinAPI for the hour preceding the 08:00 UTC expiry. Settlement prices come from the respective venues.

The original quote files are not included because of their size and licensing restrictions. The derived data used in the report are included. To download the original data, use the scripts in `src/downloaders/` and place the files in `data/raw/`. API keys are read from the PowerShell session.

Of the 265 BTC sample days, 95 produced trades. Some contracts returned no usable quotes, and the early ladder was unavailable on several dates. ETH coverage also has a gap between July 18 and August 3.

The backtest assumes execution at quoted bid and ask prices. Historical Kalshi depth is not verified, and the zero-maker-fee specification does not establish that passive orders would have filled. The trading rules were fixed following an initial pilot.

**Files**

- `reproduce.py` — Reproduces the principal results and figures.
- `analysis/` — Statistical analysis and figure generation.
- `data/derived/` — Inputs used to reproduce the report.
- `src/backtest/` — BTC and ETH backtest engines.
- `src/downloaders/` — Scripts used to obtain the original market data.
- `src/` — Data processing, robustness tests, and supplementary analyses.
- `tests/` — Numerical and accounting checks.
- `figures/` — Figures used in the paper.
- `report_numbers.md` — Report statistics and supplementary results.