"""
Historical daily price data via the Massive Stocks REST API.
Docs: https://massive.com/docs/rest/stocks/aggregates/custom-bars
"""
import os

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("MASSIVE_API_KEY")
BASE_URL = "https://api.massive.com"


def fetch_daily_prices(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Returns a DataFrame indexed by date with a "close" column, covering
    [start_date, end_date] (YYYY-MM-DD strings), for the given ticker.

    Uses the Custom Bars (OHLC) endpoint with a 1-day timespan. Pagination
    (via the response's next_url) isn't handled - a single request covers
    up to 50,000 daily bars, i.e. ~200 years of trading days, so this is
    fine for any realistic backtest date range.
    """
    if not API_KEY:
        raise RuntimeError("MASSIVE_API_KEY not set - add it to your .env file")

    url = f"{BASE_URL}/v2/aggs/ticker/{symbol}/range/1/day/{start_date}/{end_date}"
    response = requests.get(
        url,
        params={"adjusted": "true", "sort": "asc", "limit": 50000, "apiKey": API_KEY},
        timeout=10,
    )
    if not response.ok:
        # Raise the API's own message (e.g. "Your plan doesn't include this data
        # timeframe") rather than requests' default, which prints the full URL
        # including the API key
        try:
            message = response.json().get("message", response.reason)
        except ValueError:
            message = response.reason
        raise RuntimeError(f"Price request for {symbol} failed ({response.status_code}): {message}")
    payload = response.json()

    results = payload.get("results", [])
    if not results:
        raise ValueError(f"No price data returned for {symbol} between {start_date} and {end_date}")

    df = pd.DataFrame(results)
    df["date"] = pd.to_datetime(df["t"], unit="ms")
    df = df.rename(columns={"c": "close", "o": "open", "h": "high", "l": "low", "v": "volume"})
    df = df.set_index("date").sort_index()
    return df[["open", "high", "low", "close", "volume"]]
