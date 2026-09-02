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
./venv/bin/python src/main.py AAPL --start 2023-01-01 --end 2024-01-01 --strategy ma_crossover --plot
```

## Test

```
./venv/bin/python -m pytest tests/ -v
```

## Status

`src/tradingbot/data_fetcher.py` is not yet wired up to a real data provider — see the `TODO`s in that file. Everything else (strategies, backtester, CLI) is complete and tested against synthetic data.
