"""Paper-trading agent v3 — FAKE money only. Daily BREAKOUT strategy with a
2-month coin-rotation "learning loop".

What it does:
  ROTATION (every ~2 months, and on first start):
    Rank all 12 coins in the universe by how much they rose over the previous
    2 months (momentum). Move the fake money into the top 3, splitting it
    equally. Every rotation decision and its reasoning is written to
    learning_journal.log — the agent's diary of what it "learned".

  TRADING (checked every hour, decisions on daily candles):
    For each selected coin, using DAILY candles:
      - not holding, and today's close is a new 20-day high -> BUY (momentum)
      - holding, and close falls below the 10-day low       -> SELL
      - holding, and price is 10% below entry               -> STOP-LOSS SELL
        (the stop is checked hourly against the live price, not just daily)
    0.1% fee on every fake trade.

  RECORDS: paper_state.json (portfolio), paper_trades.csv (every trade),
  paper_trader.log (hourly diary), learning_journal.log (rotation decisions).

Usage:
  python paper_trader.py --once     one check, then exit
  python paper_trader.py            run forever
  python paper_trader.py --status   print the current portfolio
"""

import csv
import json
import sys
import time
from datetime import datetime, timezone, date
from pathlib import Path

import requests

DIR = Path(__file__).parent
CONFIG = DIR / "config.json"
STATE = DIR / "paper_state.json"
TRADES = DIR / "paper_trades.csv"
LOG = DIR / "paper_trader.log"
JOURNAL = DIR / "learning_journal.log"

HOSTS = ["https://data-api.binance.vision", "https://api.binance.com"]


def _write(path, line):
    with open(path, "a") as f:
        f.write(line + "\n")


def log(msg):
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M:%S')} UTC  {msg}"
    print(line)
    _write(LOG, line)


def journal(msg):
    line = f"{datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M')} UTC  {msg}"
    _write(JOURNAL, line)
    log(f"[journal] {msg}")


def load_config():
    return json.loads(CONFIG.read_text())


def load_state():
    if STATE.exists():
        return json.loads(STATE.read_text())
    return {"active": [], "last_rotation": None, "buckets": {}}


def save_state(state):
    STATE.write_text(json.dumps(state, indent=2))


def record_trade(row):
    new = not TRADES.exists()
    with open(TRADES, "a", newline="") as f:
        w = csv.writer(f)
        if new:
            w.writerow(["time_utc", "symbol", "action", "price", "amount",
                        "value_usd", "reason"])
        w.writerow(row)


def fetch_candles(symbol, interval, limit):
    last_error = None
    for host in HOSTS:
        try:
            resp = requests.get(
                f"{host}/api/v3/klines",
                params={"symbol": symbol, "interval": interval, "limit": limit},
                timeout=30,
            )
            resp.raise_for_status()
            return resp.json()
        except Exception as e:
            last_error = e
    raise RuntimeError(f"Could not fetch {symbol}: {last_error}")


def live_price(symbol):
    return float(fetch_candles(symbol, "1m", 1)[-1][4])


def sell_bucket(state, sym, price, fee, reason):
    b = state["buckets"][sym]
    b["cash"] = b["coin"] * price * (1 - fee)
    pnl = b["cash"] / b["entry_cost"] - 1
    name = sym.replace("USDT", "")
    log(f"{name}: {reason.upper()} SELL at ${price:,.6g}  "
        f"trade P/L {pnl*100:+.2f}%  bucket ${b['cash']:,.2f}")
    record_trade([datetime.now(timezone.utc).isoformat(timespec="seconds"),
                  sym, "SELL", f"{price:.6g}", f"{b['coin']:.6f}",
                  f"{b['coin']*price:.2f}", reason])
    b["coin"], b["entry_price"], b["entry_cost"] = 0.0, None, None
    return pnl


def maybe_rotate(cfg, state):
    today = date.today()
    if state["last_rotation"]:
        elapsed = (today - date.fromisoformat(state["last_rotation"])).days
        if elapsed < cfg["rotation_days"]:
            return
        journal(f"Rotation due ({elapsed} days since last).")
    else:
        journal("First start — choosing the initial coin lineup.")

    # Rank universe by 2-month momentum
    mom = {}
    for sym in cfg["universe"]:
        candles = fetch_candles(sym, "1d", cfg["momentum_days"] + 2)
        closes = [float(c[4]) for c in candles]
        mom[sym] = closes[-1] / closes[0] - 1
    ranked = sorted(mom, key=mom.get, reverse=True)
    chosen = ranked[:cfg["n_select"]]

    rank_txt = ", ".join(f"{s.replace('USDT','')} {mom[s]*100:+.1f}%"
                         for s in ranked)
    journal(f"2-month momentum ranking: {rank_txt}")

    # Liquidate everything to cash, pool it, re-split equally
    total = 0.0
    for sym, b in state["buckets"].items():
        if b["coin"] > 0:
            price = live_price(sym)
            sell_bucket(state, sym, price, cfg["fee"], "rotation")
        total += b["cash"]
    if not state["buckets"]:
        total = cfg["start_cash"]

    per = total / len(chosen)
    state["buckets"] = {sym: {"cash": per, "coin": 0.0, "entry_price": None,
                              "entry_cost": None, "last_candle": None}
                        for sym in chosen}
    state["active"] = chosen
    state["last_rotation"] = today.isoformat()
    journal(f"Selected {', '.join(s.replace('USDT','') for s in chosen)}; "
            f"${per:,.2f} of fake money to each. Portfolio ${total:,.2f}.")


def check_symbol(cfg, state, sym):
    b = state["buckets"][sym]
    name = sym.replace("USDT", "")
    n = cfg["breakout_entry"] + 5
    candles = fetch_candles(sym, "1d", n)
    now_ms = time.time() * 1000
    closed = [c for c in candles if c[6] <= now_ms]
    closes = [float(c[4]) for c in closed]
    price = live_price(sym)
    holding = b["coin"] > 0

    # Hourly stop-loss check on the live price
    if holding and price <= b["entry_price"] * (1 - cfg["stop_loss"]):
        sell_bucket(state, sym, price, cfg["fee"], "stop-loss")
        return

    if len(closes) < cfg["breakout_entry"] + 1:
        log(f"{name}: not enough history, skipping.")
        return

    candle_id = closed[-1][6]
    last_close = closes[-1]
    high_n = max(closes[-(cfg["breakout_entry"] + 1):-1])
    low_n = min(closes[-(cfg["breakout_exit"] + 1):-1])

    if b["last_candle"] == candle_id:
        log(f"{name}: ${price:,.6g}  "
            f"({'HOLDING' if holding else 'waiting'}; needs close "
            f"{'<' + format(low_n, ',.6g') + ' to sell' if holding else '>' + format(high_n, ',.6g') + ' to buy'})")
        return

    if holding and last_close < low_n:
        sell_bucket(state, sym, last_close, cfg["fee"], "signal")
    elif not holding and last_close > high_n:
        b["entry_cost"] = b["cash"]
        b["coin"] = b["cash"] * (1 - cfg["fee"]) / last_close
        b["cash"] = 0.0
        b["entry_price"] = last_close
        log(f"{name}: BUY at ${last_close:,.6g} (new {cfg['breakout_entry']}-day high)  "
            f"bucket ${b['coin']*last_close:,.2f}")
        record_trade([datetime.now(timezone.utc).isoformat(timespec="seconds"),
                      sym, "BUY", f"{last_close:.6g}", f"{b['coin']:.6f}",
                      f"{b['coin']*last_close:.2f}", "signal"])
    else:
        log(f"{name}: new daily candle ${last_close:,.6g} — no signal "
            f"({'HOLDING' if holding else 'waiting'})")

    b["last_candle"] = candle_id


def check_once(cfg):
    state = load_state()
    maybe_rotate(cfg, state)
    total = 0.0
    for sym in state["active"]:
        try:
            check_symbol(cfg, state, sym)
        except Exception as e:
            log(f"{sym}: ERROR {e}")
        b = state["buckets"][sym]
        total += b["cash"] + b["coin"] * live_price(sym)
    save_state(state)
    log(f"TOTAL portfolio value: ${total:,.2f}")


def print_status(cfg):
    state = load_state()
    if not state["active"]:
        print("Not started yet — no coins selected.")
        return
    total = 0.0
    print(f"Lineup since {state['last_rotation']} "
          f"(next rotation ~{cfg['rotation_days']} days after that):")
    for sym in state["active"]:
        b = state["buckets"][sym]
        name = sym.replace("USDT", "")
        price = live_price(sym)
        value = b["cash"] + b["coin"] * price
        total += value
        if b["coin"] > 0:
            desc = f"holding since ${b['entry_price']:,.6g}, now ${price:,.6g}"
        else:
            desc = f"waiting for a breakout (now ${price:,.6g})"
        print(f"  {name:<6}{desc:<44}${value:>10,.2f}")
    pnl = total / cfg["start_cash"] - 1
    print(f"\nTOTAL: ${total:,.2f}  ({pnl*100:+.2f}% vs starting ${cfg['start_cash']:,.0f})")


def main():
    cfg = load_config()
    if "--status" in sys.argv:
        print_status(cfg)
        return
    if "--once" in sys.argv:
        check_once(cfg)
        return
    log(f"Paper trader v3 started: breakout strategy, "
        f"{len(cfg['universe'])}-coin universe, top {cfg['n_select']} by "
        f"momentum, rotation every {cfg['rotation_days']} days. FAKE MONEY ONLY.")
    while True:
        try:
            check_once(cfg)
        except Exception as e:
            log(f"ERROR: {e} — will retry")
        now = time.time()
        time.sleep(3600 - (now % 3600) + 20)  # hourly checks


if __name__ == "__main__":
    main()
