"""
Backtesting engine: turns a price series + position series into an equity
curve and standard performance metrics (Sharpe ratio, max drawdown, win rate).
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd


@dataclass
class BacktestResult:
    equity_curve: pd.Series
    strategy_returns: pd.Series
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    num_trades: int


def run_backtest(prices: pd.Series, positions: pd.Series, initial_capital: float = 10_000.0) -> BacktestResult:
    """
    positions[t] is the position held *during* the interval ending at t.
    Shifted by one so a position decided at close of day t only earns the
    return realised on day t+1 (no lookahead).
    """
    asset_returns = prices.pct_change().fillna(0)
    strategy_returns = positions.shift(1).fillna(0) * asset_returns

    equity_curve = initial_capital * (1 + strategy_returns).cumprod()

    return BacktestResult(
        equity_curve=equity_curve,
        strategy_returns=strategy_returns,
        total_return=total_return(equity_curve, initial_capital),
        sharpe_ratio=sharpe_ratio(strategy_returns),
        max_drawdown=max_drawdown(equity_curve),
        win_rate=win_rate(prices, positions),
        num_trades=count_trades(positions),
    )


def total_return(equity_curve: pd.Series, initial_capital: float) -> float:
    if len(equity_curve) == 0:
        return 0.0
    return (equity_curve.iloc[-1] / initial_capital) - 1


def sharpe_ratio(returns: pd.Series, risk_free_rate: float = 0.0, periods_per_year: int = 252) -> float:
    excess_returns = returns - (risk_free_rate / periods_per_year)
    std = excess_returns.std()
    if std == 0 or np.isnan(std):
        return 0.0
    return float((excess_returns.mean() / std) * np.sqrt(periods_per_year))


def max_drawdown(equity_curve: pd.Series) -> float:
    if len(equity_curve) == 0:
        return 0.0
    running_max = equity_curve.cummax()
    drawdown = (equity_curve - running_max) / running_max
    return float(drawdown.min())


def _trade_returns(prices: pd.Series, positions: pd.Series) -> list[float]:
    """Return the % return of each contiguous long position (entry to exit)."""
    trades = []
    entry_price = None

    for i in range(len(positions)):
        pos = positions.iloc[i]
        price = prices.iloc[i]

        if pos == 1 and entry_price is None:
            entry_price = price
        elif pos == 0 and entry_price is not None:
            trades.append((price / entry_price) - 1)
            entry_price = None

    if entry_price is not None:
        trades.append((prices.iloc[-1] / entry_price) - 1)

    return trades


def win_rate(prices: pd.Series, positions: pd.Series) -> float:
    trades = _trade_returns(prices, positions)
    if not trades:
        return 0.0
    wins = sum(1 for r in trades if r > 0)
    return wins / len(trades)


def count_trades(positions: pd.Series) -> int:
    entries = (positions == 1) & (positions.shift(1).fillna(0) == 0)
    return int(entries.sum())
