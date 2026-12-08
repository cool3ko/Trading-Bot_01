"""
Entry point: fetch historical prices, run a strategy through the backtester,
print the results, and plot the equity curve.
"""
import argparse
from datetime import date, timedelta

import matplotlib.pyplot as plt

from tradingbot.backtester import run_backtest
from tradingbot.data_fetcher import fetch_daily_prices
from tradingbot.strategies import mean_reversion, moving_average_crossover

STRATEGIES = {
    "ma_crossover": lambda prices: moving_average_crossover(prices, fast_window=20, slow_window=50),
    "mean_reversion": lambda prices: mean_reversion(prices, window=20, num_std=2.0),
}


def main():
    parser = argparse.ArgumentParser(description="Backtest a trading strategy on historical prices.")
    parser.add_argument("symbol", help="Ticker symbol, e.g. AAPL")
    # Default to the last year: the free data plan only covers about two years back
    today = date.today()
    parser.add_argument("--start", default=str(today - timedelta(days=365)))
    parser.add_argument("--end", default=str(today))
    parser.add_argument("--strategy", choices=STRATEGIES.keys(), default="ma_crossover")
    parser.add_argument("--capital", type=float, default=10_000.0)
    parser.add_argument("--plot", action="store_true", help="Show the equity curve chart")
    parser.add_argument("--save-plot", metavar="PATH", help="Save the equity curve chart to a PNG file")
    args = parser.parse_args()


    prices_df = fetch_daily_prices(args.symbol, args.start, args.end)
    prices = prices_df["close"]

    positions = STRATEGIES[args.strategy](prices)
    result = run_backtest(prices, positions, initial_capital=args.capital)

    print(f"Strategy:      {args.strategy}")
    print(f"Symbol:        {args.symbol} ({args.start} to {args.end})")
    print(f"Total return:  {result.total_return:.2%}")
    print(f"Sharpe ratio:  {result.sharpe_ratio:.2f}")
    print(f"Max drawdown:  {result.max_drawdown:.2%}")
    print(f"Win rate:      {result.win_rate:.2%}")
    print(f"Num trades:    {result.num_trades}")

    if args.plot or args.save_plot:
        result.equity_curve.plot(title=f"{args.symbol} - {args.strategy} equity curve")
        plt.ylabel("Portfolio value ($)")
        if args.save_plot:
            plt.savefig(args.save_plot, dpi=150, bbox_inches="tight")
        if args.plot:
            plt.show()


if __name__ == "__main__":
    main()
