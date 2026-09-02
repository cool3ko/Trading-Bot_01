"""
Historical price data via the Massive API.

NOT YET WIRED UP: BASE_URL and the response parsing below are placeholders.
Fill in once the actual docs/endpoint are confirmed - everything else in the
project (strategies, backtester) only depends on fetch_daily_prices()
returning a DataFrame with a DatetimeIndex and a "close" column, so this is
the only file that needs to change.
"""
import os

import pandas as pd
import requests
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ.get("MASSIVE_API_KEY")
BASE_URL = "https://api.massive.com"  # TODO: confirm against real docs


def fetch_daily_prices(symbol: str, start_date: str, end_date: str) -> pd.DataFrame:
    """
    Returns a DataFrame indexed by date with a "close" column, covering
    [start_date, end_date] (YYYY-MM-DD strings), for the given ticker.
    """
    if not API_KEY:
        raise RuntimeError("MASSIVE_API_KEY not set - add it to your .env file")

    response = requests.get(
        f"{BASE_URL}/v1/historical/{symbol}",  # TODO: confirm real path
        params={"start": start_date, "end": end_date},
        headers={"Authorization": f"Bearer {API_KEY}"},  # TODO: confirm real auth scheme
        timeout=10,
    )
    response.raise_for_status()
    payload = response.json()

    # TODO: confirm real response shape and adjust this parsing
    df = pd.DataFrame(payload["data"])
    df["date"] = pd.to_datetime(df["date"])
    df = df.set_index("date").sort_index()
    return df[["close"]]
