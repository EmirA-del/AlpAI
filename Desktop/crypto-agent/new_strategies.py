"""Three new strategy ideas, tested on the same 3 years of daily BTC data.

The lesson so far: mean reversion fights Bitcoin's tendency to TREND.
So these ideas either follow the trend or only buy dips when the big
trend is up:

1. TREND FILTER: same mean reversion as before (20d, z<-1.5), but only
   allowed to buy when price is ABOVE its 200-day average (big trend is up).
2. MA CROSSOVER: classic trend following. Buy when the 20-day average
   crosses above the 100-day average, sell when it crosses back below.
3. BREAKOUT: buy when price makes a new 20-day high (momentum),
   sell when it falls below its 10-day low.

All use the same 0.1% fee and 10% stop-loss as before.
"""

import pandas as pd

FEE = 0.001
STOP = 0.10
START = 10_000.0


def run(df, entry_sig, exit_sig, warmup):
    """Generic engine: entry_sig/exit_sig are True/False per day."""
    cash, btc, entry_price, entry_cost = START, 0.0, None, None
    trades, equity = [], []
    for i in range(len(df)):
        row = df.iloc[i]
        if btc > 0:
            stop_price = entry_price * (1 - STOP)
            if row["low"] <= stop_price:
                fill = min(row["open"], stop_price)
                cash = btc * fill * (1 - FEE)
                trades.append(cash / entry_cost - 1)
                btc, entry_price = 0.0, None
        if i >= warmup:
            if btc > 0 and exit_sig.iloc[i]:
                cash = btc * row["close"] * (1 - FEE)
                trades.append(cash / entry_cost - 1)
                btc, entry_price = 0.0, None
            elif btc == 0 and entry_sig.iloc[i]:
                entry_cost = cash
                btc = cash * (1 - FEE) / row["close"]
                cash, entry_price = 0.0, row["close"]
        equity.append(cash + btc * row["close"])
    eq = pd.Series(equity)
    wins = sum(1 for t in trades if t > 0)
    return {
        "return_%": round((eq.iloc[-1] / START - 1) * 100, 1),
        "trades": len(trades),
        "win_rate_%": round(wins / len(trades) * 100) if trades else None,
        "max_dd_%": round(((eq - eq.cummax()) / eq.cummax()).min() * 100, 1),
    }


df = pd.read_csv("prices.csv")
c = df["close"]

# Shared indicators
ma20 = c.rolling(20).mean()
sd20 = c.rolling(20).std()
z = (c - ma20) / sd20
ma100 = c.rolling(100).mean()
ma200 = c.rolling(200).mean()
high20 = c.rolling(20).max().shift(1)   # yesterday's 20-day high
low10 = c.rolling(10).min().shift(1)    # yesterday's 10-day low

results = {}

# 1. Mean reversion + 200-day trend filter
results["MR + trend filter"] = run(
    df, (z < -1.5) & (c > ma200), z > 0, warmup=200)

# 2. MA crossover (20/100)
results["MA crossover 20/100"] = run(
    df, ma20 > ma100, ma20 < ma100, warmup=100)

# 3. 20-day breakout
results["Breakout 20d high"] = run(
    df, c > high20, c < low10, warmup=20)

# Baselines on the same data
results["Old MR (20d, -1.5)"] = run(df, z < -1.5, z > 0, warmup=20)

table = pd.DataFrame(results).T
print(table.to_string())
bh = (c.iloc[-1] / c.iloc[199] - 1) * 100
print(f"\nBuy & hold (from day 200, same start as trend filter): {bh:+.1f}%")
bh_full = (c.iloc[-1] / c.iloc[19] - 1) * 100
print(f"Buy & hold (from day 20): {bh_full:+.1f}%")
