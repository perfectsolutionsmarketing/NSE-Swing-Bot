import sqlite3
import pandas as pd
from datetime import datetime

class PaperEngine:
    def __init__(self, db_path: str):
        self.db_path = db_path
        with self._conn() as con:
            con.execute("""CREATE TABLE IF NOT EXISTS pending (
                id INTEGER PRIMARY KEY, symbol TEXT, signal_date TEXT, signal_close REAL,
                stop REAL, target REAL, qty INTEGER, status TEXT DEFAULT 'PENDING')""")
            con.execute("""CREATE TABLE IF NOT EXISTS positions (
                id INTEGER PRIMARY KEY, symbol TEXT, entry_date TEXT, entry REAL,
                stop REAL, target REAL, qty INTEGER, status TEXT DEFAULT 'OPEN',
                exit_date TEXT, exit_price REAL, pnl REAL)""")

    def _conn(self):
        return sqlite3.connect(self.db_path)

    def queue_signal(self, symbol, signal_date, close, stop, target,
                     capital, risk_fraction, max_positions):
        with self._conn() as con:
            existing = con.execute(
                "SELECT 1 FROM pending WHERE symbol=? AND signal_date=? AND status='PENDING'",
                (symbol, signal_date)).fetchone()
            already_open = con.execute(
                "SELECT 1 FROM positions WHERE symbol=? AND status='OPEN'", (symbol,)).fetchone()
            open_count = con.execute("SELECT COUNT(*) FROM positions WHERE status='OPEN'").fetchone()[0]
            pending_count = con.execute("SELECT COUNT(*) FROM pending WHERE status='PENDING'").fetchone()[0]
            if existing or already_open or open_count + pending_count >= max_positions:
                return
            risk_per_share = close - stop
            if risk_per_share <= 0:
                return
            qty_by_risk = int((capital * risk_fraction) // risk_per_share)
            qty_by_cash = int(capital // close)
            qty = min(qty_by_risk, qty_by_cash)
            if qty > 0:
                con.execute("""INSERT INTO pending
                    (symbol, signal_date, signal_close, stop, target, qty)
                    VALUES (?, ?, ?, ?, ?, ?)""",
                    (symbol, signal_date, close, stop, target, qty))

    def process_pending_and_exits(self, fetch_daily):
        with self._conn() as con:
            pending = con.execute("SELECT id,symbol,signal_date,stop,target,qty FROM pending WHERE status='PENDING'").fetchall()
            for pid, symbol, signal_date, stop, target, qty in pending:
                df = fetch_daily(symbol)
                if df.empty:
                    continue
                later = df[df.index.date.astype(str) > signal_date]
                if later.empty:
                    continue
                bar = later.iloc[0]
                entry = float(bar["Open"])
                # Recalculate risk levels from actual simulated fill, preserving original stop distance.
                old_risk = max(0.01, float(df.loc[df.index.date.astype(str) == signal_date, "Close"].iloc[-1]) - stop)
                actual_stop = entry - old_risk
                actual_target = entry + 2 * old_risk
                con.execute("""INSERT INTO positions(symbol,entry_date,entry,stop,target,qty)
                    VALUES(?,?,?,?,?,?)""",
                    (symbol, str(later.index[0].date()), entry, actual_stop, actual_target, qty))
                con.execute("UPDATE pending SET status='FILLED' WHERE id=?", (pid,))

            positions = con.execute("SELECT id,symbol,entry_date,entry,stop,target,qty FROM positions WHERE status='OPEN'").fetchall()
            for pos_id, symbol, entry_date, entry, stop, target, qty in positions:
                df = fetch_daily(symbol)
                if df.empty:
                    continue
                bars = df[df.index.date.astype(str) >= entry_date]
                for idx, bar in bars.iterrows():
                    day = str(idx.date())
                    if day == entry_date:
                        continue
                    low, high = float(bar["Low"]), float(bar["High"])
                    exit_price = None
                    # Conservative assumption if both levels touched in same daily candle.
                    if low <= stop:
                        exit_price = stop
                    elif high >= target:
                        exit_price = target
                    if exit_price is not None:
                        pnl = (exit_price - entry) * qty
                        con.execute("""UPDATE positions SET status='CLOSED', exit_date=?,
                            exit_price=?, pnl=? WHERE id=?""", (day, exit_price, pnl, pos_id))
                        break

    def open_positions(self):
        with self._conn() as con:
            return pd.read_sql_query("SELECT symbol,entry_date,entry,stop,target,qty FROM positions WHERE status='OPEN'", con)

    def trade_history(self):
        with self._conn() as con:
            return pd.read_sql_query("SELECT symbol,entry_date,entry,exit_date,exit_price,qty,pnl FROM positions WHERE status='CLOSED' ORDER BY id DESC", con)

    def pending_signals(self):
        with self._conn() as con:
            return pd.read_sql_query("SELECT symbol,signal_date,signal_close,stop,target,qty FROM pending WHERE status='PENDING'", con)
