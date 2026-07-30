"""Download ~2 years of HOURLY BTC/USDT candles from Binance's public API.

Same as download_prices.py but with 1-hour candles, saved to prices_1h.csv.
Hourly data is what a day-trading strategy needs — daily candles are too coarse.
"""

import time
import requests
import pandas as pd

HOSTS = ["https://data-api.binance.vision", "https://api.binance.com"]

SYMBOL = "BTCUSDT"
INTERVAL = "1h"
DAYS = 2 * 365  # ~17,500 hourly candles


def fetch_klines(host: str) -> pd.DataFrame:
    end_ms = int(time.time() * 1000)
    start_ms = end_ms - DAYS * 24 * 60 * 60 * 1000
    rows = []
    cursor = start_ms
    while cursor < end_ms:
        resp = requests.get(
            f"{host}/api/v3/klines",
            params={"symbol": SYMBOL, "interval": INTERVAL,
                    "startTime": cursor, "limit": 1000},
            timeout=30,
        )
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        rows.extend(batch)
        cursor = batch[-1][6] + 1
        if len(batch) < 1000:
            break
    df = pd.DataFrame(
        rows,
        columns=["open_time", "open", "high", "low", "close", "volume",
                 "close_time", "quote_volume", "trades",
                 "taker_base", "taker_quote", "ignore"],
    )
    df["date"] = pd.to_datetime(df["open_time"], unit="ms")  # full timestamp, not just the day
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)
    return df[["date", "open", "high", "low", "close", "volume"]]


def main():
    last_error = None
    for host in HOSTS:
        try:
            df = fetch_klines(host)
            if len(df) > 0:
                df.to_csv("prices_1h.csv", index=False)
                print(f"Downloaded {len(df)} hourly candles from {host}")
                print(f"Range: {df['date'].iloc[0]} to {df['date'].iloc[-1]}")
                return
        except Exception as e:
            last_error = e
            print(f"Host {host} failed ({e}), trying next...")
    raise SystemExit(f"All hosts failed. Last error: {last_error}")


if __name__ == "__main__":
    main()
