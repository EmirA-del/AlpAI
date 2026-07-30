"""Download ~3 years of daily BTC/USDT candles from Binance's public API.

No API key needed — this uses the public market-data endpoint.
Saves the result to prices.csv (one row per day).
"""

import time
import requests
import pandas as pd

# data-api.binance.vision is Binance's official public market-data mirror.
# If it fails we fall back to the main api.binance.com host.
HOSTS = ["https://data-api.binance.vision", "https://api.binance.com"]

SYMBOL = "BTCUSDT"
INTERVAL = "1d"
DAYS = 3 * 365 + 30  # ~3 years, plus a little extra so the 20-day average has warm-up data


def fetch_klines(host: str) -> pd.DataFrame:
    end_ms = int(time.time() * 1000)
    start_ms = end_ms - DAYS * 24 * 60 * 60 * 1000
    rows = []
    cursor = start_ms
    while cursor < end_ms:
        resp = requests.get(
            f"{host}/api/v3/klines",
            params={
                "symbol": SYMBOL,
                "interval": INTERVAL,
                "startTime": cursor,
                "limit": 1000,  # Binance max per request
            },
            timeout=30,
        )
        resp.raise_for_status()
        batch = resp.json()
        if not batch:
            break
        rows.extend(batch)
        cursor = batch[-1][6] + 1  # continue after the last candle's close time
        if len(batch) < 1000:
            break
    df = pd.DataFrame(
        rows,
        columns=[
            "open_time", "open", "high", "low", "close", "volume",
            "close_time", "quote_volume", "trades",
            "taker_base", "taker_quote", "ignore",
        ],
    )
    df["date"] = pd.to_datetime(df["open_time"], unit="ms").dt.date
    for col in ["open", "high", "low", "close", "volume"]:
        df[col] = df[col].astype(float)
    return df[["date", "open", "high", "low", "close", "volume"]]


def main():
    last_error = None
    for host in HOSTS:
        try:
            df = fetch_klines(host)
            if len(df) > 0:
                df.to_csv("prices.csv", index=False)
                print(f"Downloaded {len(df)} daily candles from {host}")
                print(f"Date range: {df['date'].iloc[0]} to {df['date'].iloc[-1]}")
                print(f"Latest close: ${df['close'].iloc[-1]:,.2f}")
                return
        except Exception as e:
            last_error = e
            print(f"Host {host} failed ({e}), trying next...")
    raise SystemExit(f"All hosts failed. Last error: {last_error}")


if __name__ == "__main__":
    main()
