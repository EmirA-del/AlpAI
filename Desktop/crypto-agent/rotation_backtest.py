"""Test the coin-rotation idea before trusting it.

Rule tested: every ~2 months (61 days), rank all 12 coins by how much they
rose over the PREVIOUS 2 months (momentum), and give the portfolio's money
only to the top 3, trading each with the breakout strategy.

Compared against:
  - breakout on all 12 coins equally, no rotation
  - breakout on the original 6 coins equally
  - rotation into the WORST 3 recent coins (sanity check — if picking
    winners works, picking losers should be bad)

Note: portfolio math between rotations is an equal-weight approximation of
each selected coin's continuously-run breakout equity.
"""

import pandas as pd
import numpy as np

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT",
           "ADAUSDT", "LINKUSDT", "AVAXUSDT", "DOTUSDT", "LTCUSDT", "TRXUSDT"]
FEE = 0.001
STOP = 0.10
START = 10_000.0
WINDOW = 61
MOM = 61          # momentum lookback (previous 2 months)
TOP_N = 3


def breakout_equity(df):
    c = df["close"]
    high20 = c.rolling(20).max().shift(1)
    low10 = c.rolling(10).min().shift(1)
    cash, coin, entry_price = START, 0.0, None
    equity = []
    for i in range(len(df)):
        row = df.iloc[i]
        if coin > 0:
            stop_price = entry_price * (1 - STOP)
            if row["low"] <= stop_price:
                fill = min(row["open"], stop_price)
                cash = coin * fill * (1 - FEE)
                coin, entry_price = 0.0, None
        if i >= 20:
            if coin > 0 and c.iloc[i] < low10.iloc[i]:
                cash = coin * row["close"] * (1 - FEE)
                coin, entry_price = 0.0, None
            elif coin == 0 and c.iloc[i] > high20.iloc[i]:
                coin = cash * (1 - FEE) / row["close"]
                cash, entry_price = 0.0, row["close"]
        equity.append(cash + coin * row["close"])
    return pd.Series(equity)


closes, eqs = {}, {}
for sym in SYMBOLS:
    df = pd.read_csv(f"prices_daily_{sym}.csv")
    closes[sym] = df["close"]
    eqs[sym] = breakout_equity(df)
dates = pd.read_csv(f"prices_daily_{SYMBOLS[0]}.csv")["date"]
n_days = len(dates)


def rotate(pick_best=True):
    value = 1.0
    picks_log = []
    i = MOM + 20  # need momentum history + breakout warm-up
    while i + 30 < n_days:
        j = min(i + WINDOW, n_days - 1)
        mom = {s: closes[s].iloc[i] / closes[s].iloc[i - MOM] - 1 for s in SYMBOLS}
        ranked = sorted(mom, key=mom.get, reverse=pick_best)
        chosen = ranked[:TOP_N]
        growth = np.mean([eqs[s].iloc[j] / eqs[s].iloc[i] for s in chosen])
        value *= growth
        picks_log.append((dates.iloc[i], [c.replace("USDT", "") for c in chosen],
                          (growth - 1) * 100))
        i = j
    return value, picks_log


def no_rotation(symbols):
    i0 = MOM + 20
    return float(np.mean([eqs[s].iloc[-1] / eqs[s].iloc[i0] for s in symbols]))


best_val, best_log = rotate(pick_best=True)
worst_val, _ = rotate(pick_best=False)

print("Every 2 months, money moved into the 3 recently-strongest coins:")
for d, picks, ret in best_log:
    print(f"  {d}: {', '.join(picks):<18} -> {ret:+7.1f}% that period")

print(f"\nRESULTS (same ~2.7y period, after warm-up):")
print(f"  Rotation into recent TOP 3:    {(best_val-1)*100:+8.1f}%")
print(f"  Rotation into recent WORST 3:  {(worst_val-1)*100:+8.1f}%")
print(f"  No rotation, all 12 coins:     {(no_rotation(SYMBOLS)-1)*100:+8.1f}%")
print(f"  No rotation, original 6 coins: {(no_rotation(SYMBOLS[:6])-1)*100:+8.1f}%")
