# Trading Bot_01

A backtesting engine for simple algorithmic trading strategies: fetches historical daily prices, runs a strategy over them, and reports standard performance metrics (Sharpe ratio, max drawdown, win rate).

## Strategies

- **Moving average crossover** — long while a fast moving average is above a slow one, flat otherwise.
- **Mean reversion (Bollinger bands)** — enters long when price drops below the lower band, exits once price recovers to the rolling mean.

## Metrics

- Total return
- Sharpe ratio (annualized)
- Max drawdown
- Win rate (per-trade, not per-day)
- Number of trades

All positions are shifted by one day before applying returns, so the backtest never uses a day's own return to decide that day's position (no lookahead bias).

## Setup

```
python3.11 -m venv venv
./venv/bin/pip install -r requirements-dev.txt
cp .env.example .env   # then fill in your API key
```

## Run

```
./venv/bin/python src/main.py AAPL --strategy ma_crossover --plot
./venv/bin/python src/main.py AAPL --start 2025-01-01 --end 2026-01-01 --save-plot docs/equity_curve.png
```

`--start`/`--end` default to the last year. The free data plan only covers about two
years back, so older ranges return a clear "plan doesn't include this timeframe" error.

Example: 20/50-day moving average crossover on AAPL, 2025:

```
Strategy:      ma_crossover
Symbol:        AAPL (2025-01-01 to 2026-01-01)
Total return:  25.27%
Sharpe ratio:  1.56
Max drawdown:  -6.74%
Win rate:      50.00%
Num trades:    2
```

![AAPL moving-average crossover equity curve, 2025](docs/equity_curve.png)

*A single year and two trades is far too small a sample to judge a strategy. This shows
what the engine outputs, not that the strategy works.*

## Test

```
./venv/bin/python -m pytest tests/ -v
```

## Data source

[Massive](https://massive.com)'s Stocks REST API (Custom Bars / OHLC aggregates endpoint), adjusted daily closes.
