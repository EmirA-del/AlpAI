"""Mean-reversion backtester for BTC/USDT daily data.

Strategy:
  - Compute the 20-day moving average and standard deviation of the close.
  - z-score = (close - average) / standard deviation
  - BUY (all-in) when z < -1.5  (price unusually far below its recent average)
  - SELL when z > 0             (price has recovered back to/above average)
  - STOP-LOSS: if price drops 10% below our entry price, sell immediately.
  - FEE: 0.1% of the trade value on every buy and every sell.

Trades execute at the daily close of the signal day. The stop-loss is checked
against each day's low, and fills at the stop price (or worse if the day
opened below the stop — a gap down).
"""

import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def run_backtest(df, lookback=20, entry_z=-1.5, exit_z=0.0,
                 stop_loss=0.10, fee=0.001, start_cash=10_000.0):
    df = df.copy().reset_index(drop=True)
    df["ma"] = df["close"].rolling(lookback).mean()
    df["sd"] = df["close"].rolling(lookback).std()
    df["z"] = (df["close"] - df["ma"]) / df["sd"]

    cash = start_cash
    btc = 0.0
    entry_price = None
    trades = []          # completed round-trips: dicts with entry/exit info
    buys, sells = [], [] # (date, price) for chart markers
    equity = []          # daily portfolio value

    for i, row in df.iterrows():
        # 1) Stop-loss check (intraday, using the day's low)
        if btc > 0:
            stop_price = entry_price * (1 - stop_loss)
            if row["low"] <= stop_price:
                fill = min(row["open"], stop_price)  # gap down fills worse
                cash = btc * fill * (1 - fee)
                trades.append({"entry": entry_price, "exit": fill,
                               "ret": cash / trades_entry_cost - 1,
                               "reason": "stop"})
                sells.append((row["date"], fill))
                btc, entry_price = 0.0, None

        z = row["z"]
        if pd.notna(z):
            # 2) Exit signal at the close
            if btc > 0 and z > exit_z:
                cash = btc * row["close"] * (1 - fee)
                trades.append({"entry": entry_price, "exit": row["close"],
                               "ret": cash / trades_entry_cost - 1,
                               "reason": "signal"})
                sells.append((row["date"], row["close"]))
                btc, entry_price = 0.0, None
            # 3) Entry signal at the close
            elif btc == 0 and z < entry_z:
                trades_entry_cost = cash
                btc = cash * (1 - fee) / row["close"]
                cash = 0.0
                entry_price = row["close"]
                buys.append((row["date"], row["close"]))

        equity.append(cash + btc * row["close"])

    df["equity"] = equity

    # Metrics — compare from the first day the strategy could trade (after warm-up)
    valid = df[df["z"].notna()]
    strat_return = df["equity"].iloc[-1] / start_cash - 1
    bh_return = valid["close"].iloc[-1] / valid["close"].iloc[0] - 1
    eq = df["equity"]
    max_dd = ((eq - eq.cummax()) / eq.cummax()).min()
    bh = valid["close"]
    bh_dd = ((bh - bh.cummax()) / bh.cummax()).min()
    wins = sum(1 for t in trades if t["ret"] > 0)

    return {
        "df": df, "trades": trades, "buys": buys, "sells": sells,
        "strat_return": strat_return, "bh_return": bh_return,
        "n_trades": len(trades), "wins": wins,
        "win_rate": wins / len(trades) if trades else float("nan"),
        "max_drawdown": max_dd, "bh_drawdown": bh_dd,
        "final_equity": df["equity"].iloc[-1],
        "open_position": btc > 0,
    }


def make_chart(result, path="backtest_chart.png"):
    df = result["df"]
    fig, (ax1, ax2) = plt.subplots(
        2, 1, figsize=(14, 9), sharex=True,
        gridspec_kw={"height_ratios": [2, 1]},
    )
    dates = pd.to_datetime(df["date"])

    ax1.plot(dates, df["close"], color="#555", lw=1, label="BTC price")
    ax1.plot(dates, df["ma"], color="#1f77b4", lw=1, alpha=0.7, label="20-day average")
    if result["buys"]:
        bd, bp = zip(*result["buys"])
        ax1.scatter(pd.to_datetime(bd), bp, marker="^", color="green", s=90,
                    zorder=5, label=f"Buy ({len(bd)})")
    if result["sells"]:
        sd, sp = zip(*result["sells"])
        ax1.scatter(pd.to_datetime(sd), sp, marker="v", color="red", s=90,
                    zorder=5, label=f"Sell ({len(sd)})")
    ax1.set_ylabel("Price (USDT)")
    ax1.set_title("Mean-reversion backtest — BTC/USDT daily")
    ax1.legend(loc="upper left")
    ax1.grid(alpha=0.3)

    start = df["equity"].iloc[0]
    ax2.plot(dates, df["equity"] / start * 100, color="purple", lw=1.2,
             label="Strategy")
    valid = df[df["z"].notna()]
    ax2.plot(pd.to_datetime(valid["date"]),
             valid["close"] / valid["close"].iloc[0] * 100,
             color="#999", lw=1.2, label="Buy & hold")
    ax2.set_ylabel("Growth of 100")
    ax2.legend(loc="upper left")
    ax2.grid(alpha=0.3)

    fig.tight_layout()
    fig.savefig(path, dpi=130)
    return path


if __name__ == "__main__":
    df = pd.read_csv("prices.csv")
    r = run_backtest(df)
    print(f"Period:            {df['date'].iloc[0]} to {df['date'].iloc[-1]}")
    print(f"Strategy return:   {r['strat_return']*100:+.1f}%  (final ${r['final_equity']:,.0f} from $10,000)")
    print(f"Buy & hold return: {r['bh_return']*100:+.1f}%")
    print(f"Trades (round-trips): {r['n_trades']}"
          + ("  (+1 position still open)" if r["open_position"] else ""))
    print(f"Win rate:          {r['win_rate']*100:.0f}%  ({r['wins']}/{r['n_trades']})")
    print(f"Max drawdown:      {r['max_drawdown']*100:.1f}%  (buy & hold: {r['bh_drawdown']*100:.1f}%)")
    stops = sum(1 for t in r["trades"] if t["reason"] == "stop")
    print(f"Stop-loss exits:   {stops}")
    make_chart(r)
    print("Chart saved to backtest_chart.png")
