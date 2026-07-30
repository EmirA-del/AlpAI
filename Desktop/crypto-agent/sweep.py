"""Step 2: try different parameter combinations of the mean-reversion strategy.

Tests every combination of:
  entry z-score: -1.0, -1.5, -2.0   (how far below average before we buy)
  lookback:      10, 20, 30 days    (how many days the average covers)

Everything else stays the same (exit at z > 0, 10% stop-loss, 0.1% fee).
"""

import pandas as pd
from backtest import run_backtest

df = pd.read_csv("prices.csv")

results = []
for lookback in [10, 20, 30]:
    for entry_z in [-1.0, -1.5, -2.0]:
        r = run_backtest(df, lookback=lookback, entry_z=entry_z)
        results.append({
            "lookback": lookback,
            "entry_z": entry_z,
            "return_%": round(r["strat_return"] * 100, 1),
            "trades": r["n_trades"],
            "win_rate_%": round(r["win_rate"] * 100) if r["n_trades"] else None,
            "max_dd_%": round(r["max_drawdown"] * 100, 1),
        })

table = pd.DataFrame(results).sort_values("return_%", ascending=False)
print(table.to_string(index=False))
bh = run_backtest(df)["bh_return"] * 100
print(f"\nBuy & hold over same period: {bh:+.1f}%")
