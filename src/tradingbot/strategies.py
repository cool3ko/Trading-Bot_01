"""
Trading strategies: each takes a price series and returns a position series
(1 = fully long, 0 = flat) aligned to the same index, so the backtester can
apply any strategy the same way.
"""
import pandas as pd


def moving_average_crossover(prices: pd.Series, fast_window: int = 20, slow_window: int = 50) -> pd.Series:
    """Long while the fast moving average is above the slow one, flat otherwise."""
    if fast_window >= slow_window:
        raise ValueError("fast_window must be smaller than slow_window")

    fast_ma = prices.rolling(window=fast_window).mean()
    slow_ma = prices.rolling(window=slow_window).mean()

    positions = (fast_ma > slow_ma).astype(int)
    positions[fast_ma.isna() | slow_ma.isna()] = 0
    return positions


def mean_reversion(prices: pd.Series, window: int = 20, num_std: float = 2.0) -> pd.Series:
    """
    Bollinger-band mean reversion: go long when price drops below the lower
    band, exit back to flat once price recovers to the rolling mean.
    """
    rolling_mean = prices.rolling(window=window).mean()
    rolling_std = prices.rolling(window=window).std()
    lower_band = rolling_mean - num_std * rolling_std

    positions = pd.Series(0, index=prices.index)
    in_position = False

    for i in range(len(prices)):
        if rolling_mean.iloc[i] != rolling_mean.iloc[i] or rolling_std.iloc[i] != rolling_std.iloc[i]:
            positions.iloc[i] = 0
            continue

        if not in_position and prices.iloc[i] < lower_band.iloc[i]:
            in_position = True
        elif in_position and prices.iloc[i] >= rolling_mean.iloc[i]:
            in_position = False

        positions.iloc[i] = 1 if in_position else 0

    return positions
