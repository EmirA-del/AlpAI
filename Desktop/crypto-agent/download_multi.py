"""Download ~3 years of daily candles for several major coins (vs USDT).

Saves one file per coin: prices_daily_BTCUSDT.csv, prices_daily_ETHUSDT.csv, ...
"""

import time
import requests
import pandas as pd

HOSTS = ["https://data-api.binance.vision", "https://api.binance.com"]
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT",
           "ADAUSDT", "LINKUSDT", "AVAXUSDT", "DOTUSDT", "LTCUSDT", "TRXUSDT"]
DAYS = 3 * 365 + 30


def fetch(symbol):
    end_ms = int(time.time() * 1000)
    start_ms = end_ms - DAYS * 24 * 60 * 60 * 1000
    last_error = None
    for host in HOSTS:
        try:
            rows, cursor = [], start_ms
            while cursor < end_ms:
                resp = requests.get(
                    f"{host}/api/v3/klines",
                    params={"symbol": symbol, "interval": "1d",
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
            df["date"] = pd.to_datetime(df["open_time"], unit="ms").dt.date
            for col in ["open", "high", "low", "close", "volume"]:
                df[col] = df[col].astype(float)
            return df[["date", "open", "high", "low", "close", "volume"]]
        except Exception as e:
            last_error = e
    raise RuntimeError(f"{symbol}: all hosts failed ({last_error})")


for sym in SYMBOLS:
    df = fetch(sym)
    df.to_csv(f"prices_daily_{sym}.csv", index=False)
    print(f"{sym}: {len(df)} days, {df['date'].iloc[0]} to {df['date'].iloc[-1]}, "
          f"latest ${df['close'].iloc[-1]:,.4g}")
