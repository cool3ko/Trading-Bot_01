import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tradingbot.strategies import mean_reversion, moving_average_crossover


def _prices(values):
    return pd.Series(values, index=pd.date_range("2024-01-01", periods=len(values)))


class TestMovingAverageCrossover:
    def test_goes_long_when_fast_ma_above_slow_ma(self):
        # A steady uptrend: fast MA should overtake slow MA and stay long.
        prices = _prices([100 + i for i in range(60)])
        positions = moving_average_crossover(prices, fast_window=5, slow_window=20)
        assert positions.iloc[-1] == 1

    def test_flat_before_enough_data_for_slow_window(self):
        prices = _prices([100 + i for i in range(10)])
        positions = moving_average_crossover(prices, fast_window=5, slow_window=20)
        assert (positions == 0).all()

    def test_rejects_fast_window_not_smaller_than_slow(self):
        prices = _prices([100] * 10)
        try:
            moving_average_crossover(prices, fast_window=20, slow_window=20)
            assert False, "expected ValueError"
        except ValueError:
            pass


class TestMeanReversion:
    def test_enters_long_on_dip_below_lower_band(self):
        # Flat prices, then a sharp one-day drop, should trigger entry.
        values = [100] * 25 + [80]
        prices = _prices(values)
        positions = mean_reversion(prices, window=20, num_std=2.0)
        assert positions.iloc[-1] == 1

    def test_exits_once_price_recovers_to_mean(self):
        values = [100] * 25 + [80] + [100] * 5
        prices = _prices(values)
        positions = mean_reversion(prices, window=20, num_std=2.0)
        assert positions.iloc[-1] == 0

    def test_flat_before_enough_data(self):
        prices = _prices([100, 99, 101, 98, 102])
        positions = mean_reversion(prices, window=20, num_std=2.0)
        assert (positions == 0).all()
