import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tradingbot.backtester import count_trades, max_drawdown, run_backtest, sharpe_ratio, win_rate


def _prices(values):
    return pd.Series(values, index=pd.date_range("2024-01-01", periods=len(values)))


class TestRunBacktest:
    def test_always_long_matches_buy_and_hold_return(self):
        prices = _prices([100, 110, 121])
        positions = pd.Series([1, 1, 1], index=prices.index)
        result = run_backtest(prices, positions, initial_capital=10_000)
        assert abs(result.total_return - 0.21) < 1e-9

    def test_always_flat_has_zero_return(self):
        prices = _prices([100, 110, 90, 120])
        positions = pd.Series([0, 0, 0, 0], index=prices.index)
        result = run_backtest(prices, positions, initial_capital=10_000)
        assert result.total_return == 0.0
        assert result.equity_curve.iloc[-1] == 10_000

    def test_no_lookahead_bias(self):
        # Position flips to 1 on the same day as a big price jump - that
        # day's return must NOT be captured (only the day after).
        prices = _prices([100, 200, 200])
        positions = pd.Series([0, 1, 1], index=prices.index)
        result = run_backtest(prices, positions, initial_capital=10_000)
        assert result.equity_curve.iloc[1] == 10_000  # jump day: still flat
        assert result.equity_curve.iloc[2] == 10_000  # no further move


class TestMaxDrawdown:
    def test_no_drawdown_on_monotonic_rise(self):
        equity = pd.Series([100, 110, 120, 130])
        assert max_drawdown(equity) == 0.0

    def test_drawdown_from_peak(self):
        equity = pd.Series([100, 200, 100])
        assert abs(max_drawdown(equity) - (-0.5)) < 1e-9


class TestSharpeRatio:
    def test_zero_for_constant_returns(self):
        returns = pd.Series([0.0, 0.0, 0.0])
        assert sharpe_ratio(returns) == 0.0

    def test_positive_for_consistently_positive_returns(self):
        returns = pd.Series([0.01, 0.02, 0.015, 0.01])
        assert sharpe_ratio(returns) > 0


class TestWinRateAndTrades:
    def test_win_rate_counts_profitable_trades(self):
        # Trade 1: entry @100, exit (position drops to 0) @110 -> win.
        # Trade 2: entry @100, exit @90 -> loss.
        prices = _prices([100, 110, 110, 100, 90, 90])
        positions = pd.Series([1, 1, 0, 1, 1, 0], index=prices.index)
        assert win_rate(prices, positions) == 0.5
        assert count_trades(positions) == 2

    def test_win_rate_zero_trades(self):
        prices = _prices([100, 100, 100])
        positions = pd.Series([0, 0, 0], index=prices.index)
        assert win_rate(prices, positions) == 0.0
        assert count_trades(positions) == 0
