"""Test the mean-reversion strategy on HOURLY data (day-trading speed).

Tries combinations of:
  lookback: 12, 24, 48 hours   (how far back the "average" looks)
  entry z:  -1.5, -2.0, -2.5   (how extreme the dip must be before buying)

Also re-runs the best combination with zero fees, to show how much of the
result is eaten by the 0.1%-per-trade fee — the silent killer of day-trading.
"""

import pandas as pd
from backtest import run_backtest

df = pd.read_csv("prices_1h.csv")

results = []
for lookback in [12, 24, 48]:
    for entry_z in [-1.5, -2.0, -2.5]:
        r = run_backtest(df, lookback=lookback, entry_z=entry_z)
        results.append({
            "lookback_h": lookback,
            "entry_z": entry_z,
            "return_%": round(r["strat_return"] * 100, 1),
            "trades": r["n_trades"],
            "win_rate_%": round(r["win_rate"] * 100) if r["n_trades"] else None,
            "max_dd_%": round(r["max_drawdown"] * 100, 1),
        })

table = pd.DataFrame(results).sort_values("return_%", ascending=False)
print(table.to_string(index=False))

bh = run_backtest(df)["bh_return"] * 100
print(f"\nBuy & hold over same 2 years: {bh:+.1f}%")

best = table.iloc[0]
r_fees = run_backtest(df, lookback=int(best["lookback_h"]), entry_z=best["entry_z"])
r_free = run_backtest(df, lookback=int(best["lookback_h"]), entry_z=best["entry_z"], fee=0.0)
print(f"\nBest combo (lookback {int(best['lookback_h'])}h, entry {best['entry_z']}):")
print(f"  with 0.1% fees: {r_fees['strat_return']*100:+.1f}%")
print(f"  with zero fees: {r_free['strat_return']*100:+.1f}%")
print(f"  -> fees cost {(r_free['strat_return']-r_fees['strat_return'])*100:.1f} percentage points over {r_fees['n_trades']} trades")
