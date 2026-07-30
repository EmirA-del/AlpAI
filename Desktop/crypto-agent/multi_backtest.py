"""Run 3 strategies on 6 coins, then grade every strategy in 2-month periods.

Strategies (same rules as before, 0.1% fee, 10% stop-loss):
  - Breakout:       buy a new 20-day high, exit below the 10-day low
  - MA crossover:   buy when 20-day avg > 100-day avg, exit when it flips
  - Mean reversion: buy z < -1.5 (20d), exit z > 0

The 2-month grading: each strategy runs continuously over the full 3 years,
then we slice its equity curve into ~2-month (61-day) periods and ask, for
each period: did it make money? did it beat just holding the coin?
Consistency across periods matters more than one lucky total.
"""

import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

FEE = 0.001
STOP = 0.10
START = 10_000.0
SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "BNBUSDT", "XRPUSDT", "DOGEUSDT"]
WINDOW = 61  # ~2 months of daily candles


def run(df, entry_sig, exit_sig, warmup):
    cash, coin, entry_price, entry_cost = START, 0.0, None, None
    trades, equity = [], []
    for i in range(len(df)):
        row = df.iloc[i]
        if coin > 0:
            stop_price = entry_price * (1 - STOP)
            if row["low"] <= stop_price:
                fill = min(row["open"], stop_price)
                cash = coin * fill * (1 - FEE)
                trades.append(cash / entry_cost - 1)
                coin, entry_price = 0.0, None
        if i >= warmup:
            if coin > 0 and exit_sig.iloc[i]:
                cash = coin * row["close"] * (1 - FEE)
                trades.append(cash / entry_cost - 1)
                coin, entry_price = 0.0, None
            elif coin == 0 and entry_sig.iloc[i]:
                entry_cost = cash
                coin = cash * (1 - FEE) / row["close"]
                cash, entry_price = 0.0, row["close"]
        equity.append(cash + coin * row["close"])
    eq = pd.Series(equity, index=df.index)
    wins = sum(1 for t in trades if t > 0)
    return {
        "return_%": (eq.iloc[-1] / START - 1) * 100,
        "trades": len(trades),
        "win_rate_%": wins / len(trades) * 100 if trades else np.nan,
        "max_dd_%": ((eq - eq.cummax()) / eq.cummax()).min() * 100,
        "equity": eq,
        "warmup": warmup,
    }


def strategy_signals(df):
    c = df["close"]
    ma20, sd20 = c.rolling(20).mean(), c.rolling(20).std()
    z = (c - ma20) / sd20
    ma100 = c.rolling(100).mean()
    high20 = c.rolling(20).max().shift(1)
    low10 = c.rolling(10).min().shift(1)
    return {
        "Breakout": (c > high20, c < low10, 20),
        "MA crossover": (ma20 > ma100, ma20 < ma100, 100),
        "Mean reversion": (z < -1.5, z > 0, 20),
    }


def two_month_slices(eq, close, warmup):
    """Per ~2-month period: strategy return and buy&hold return."""
    out = []
    i = warmup
    while i + 30 < len(eq):  # require at least ~1 month in the last slice
        j = min(i + WINDOW, len(eq) - 1)
        out.append({
            "start": i, "end": j,
            "strat": eq.iloc[j] / eq.iloc[i] - 1,
            "bh": close.iloc[j] / close.iloc[i] - 1,
        })
        i = j
    return out


summary_rows = []
window_stats_rows = []
heatmap = {}      # coin -> list of breakout 2-month returns
heatmap_dates = None

for sym in SYMBOLS:
    df = pd.read_csv(f"prices_daily_{sym}.csv")
    c = df["close"]
    bh_total = (c.iloc[-1] / c.iloc[19] - 1) * 100  # from day 20 (min warm-up)
    for name, (esig, xsig, warm) in strategy_signals(df).items():
        r = run(df, esig, xsig, warm)
        summary_rows.append({
            "coin": sym.replace("USDT", ""), "strategy": name,
            "return_%": round(r["return_%"], 1),
            "bh_%": round(bh_total, 1),
            "trades": r["trades"],
            "max_dd_%": round(r["max_dd_%"], 1),
        })
        slices = two_month_slices(r["equity"], c, warm)
        pos = sum(1 for s in slices if s["strat"] > 0)
        beat = sum(1 for s in slices if s["strat"] > s["bh"])
        window_stats_rows.append({
            "coin": sym.replace("USDT", ""), "strategy": name,
            "periods": len(slices),
            "profitable_%": round(pos / len(slices) * 100),
            "beat_hold_%": round(beat / len(slices) * 100),
            "worst_2mo_%": round(min(s["strat"] for s in slices) * 100, 1),
            "best_2mo_%": round(max(s["strat"] for s in slices) * 100, 1),
        })
        if name == "Breakout":
            heatmap[sym.replace("USDT", "")] = [s["strat"] * 100 for s in slices]
            if heatmap_dates is None:
                heatmap_dates = [df["date"].iloc[s["start"]] for s in slices]

print("=== TOTAL over 3 years, per coin ===")
print(pd.DataFrame(summary_rows).to_string(index=False))
print("\n=== 2-MONTH report card (consistency) ===")
print(pd.DataFrame(window_stats_rows).to_string(index=False))

# Heatmap of breakout returns per coin per 2-month period
coins = list(heatmap.keys())
n = min(len(v) for v in heatmap.values())
data = np.array([heatmap[cn][:n] for cn in coins])
fig, ax = plt.subplots(figsize=(16, 5))
lim = np.abs(data).max()
im = ax.imshow(data, cmap="RdYlGn", vmin=-lim, vmax=lim, aspect="auto")
ax.set_yticks(range(len(coins)), coins)
labels = [str(d)[:7] for d in heatmap_dates[:n]]
ax.set_xticks(range(n), labels, rotation=45, ha="right", fontsize=8)
for yy in range(len(coins)):
    for xx in range(n):
        ax.text(xx, yy, f"{data[yy, xx]:+.0f}", ha="center", va="center",
                fontsize=7.5, color="black")
ax.set_title("Breakout strategy — return (%) in each 2-month period, per coin")
fig.colorbar(im, label="2-month return %")
fig.tight_layout()
fig.savefig("two_month_heatmap.png", dpi=130)
print("\nHeatmap saved to two_month_heatmap.png")

# Equal-weight portfolio: 1/6 of money in each coin, breakout strategy
eqs = []
for sym in SYMBOLS:
    df = pd.read_csv(f"prices_daily_{sym}.csv")
    esig, xsig, warm = strategy_signals(df)["Breakout"]
    eqs.append(run(df, esig, xsig, warm)["equity"])
port = sum(eqs) / len(eqs)
port_ret = (port.iloc[-1] / START - 1) * 100
port_dd = ((port - port.cummax()) / port.cummax()).min() * 100
print(f"\nEqual-weight 6-coin BREAKOUT portfolio: {port_ret:+.1f}% total, "
      f"max drawdown {port_dd:.1f}%")
