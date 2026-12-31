import streamlit as st
import pandas as pd
from pathlib import Path
from data_provider import fetch_daily
from strategy import add_indicators, make_signal
from paper_engine import PaperEngine
from config import *

st.set_page_config(page_title="NSE Swing Paper Bot", layout="wide")
st.title("NSE Swing Trading Bot — Paper Mode")
st.caption("EOD data only • No live orders • Educational testing build")

engine = PaperEngine(DB_PATH)

st.sidebar.header("Settings")
capital = st.sidebar.number_input("Paper capital (₹)", min_value=1000, value=50000, step=1000)
risk_pct = st.sidebar.number_input("Risk per trade (%)", min_value=0.1, max_value=2.0, value=0.5, step=0.1)
max_positions = st.sidebar.number_input("Maximum open positions", min_value=1, max_value=5, value=2)
st.sidebar.info("Signals are evaluated on completed daily candles. A signal is queued; simulated entry uses the next session's Open when that candle becomes available.")

symbols_path = Path("data/stocks.csv")
if not symbols_path.exists():
    symbols_path.write_text("Symbol\nRELIANCE\nSBIN\nITC\nONGC\nBEL\nRVNL\nSUZLON\nDBL\n", encoding="utf-8")

symbols_df = pd.read_csv(symbols_path)
symbols = symbols_df["Symbol"].dropna().astype(str).str.strip().str.upper().unique().tolist()

col1, col2 = st.columns([1, 1])
with col1:
    st.subheader("1) Daily EOD Scanner")
    st.write(f"Stocks in universe: **{len(symbols)}**")
    if st.button("Scan completed daily candles", type="primary"):
        rows, errors = [], []
        for sym in symbols:
            try:
                raw = fetch_daily(sym)
                if raw.empty or len(raw) < 80:
                    errors.append(f"{sym}: insufficient data")
                    continue
                df = add_indicators(raw)
                signal = make_signal(df)
                last = df.iloc[-1]
                rows.append({
                    "Symbol": sym,
                    "Date": str(df.index[-1].date()),
                    "Close": round(float(last["Close"]), 2),
                    "RSI": round(float(last["RSI"]), 1),
                    "EMA9": round(float(last["EMA9"]), 2),
                    "EMA21": round(float(last["EMA21"]), 2),
                    "EMA50": round(float(last["EMA50"]), 2),
                    "Volume ratio": round(float(last["VolumeRatio"]), 2),
                    "Signal": signal["side"],
                    "Reason": signal["reason"],
                    "Entry reference": round(float(last["Close"]), 2) if signal["side"] == "BUY" else None,
                    "Stop reference": round(float(signal["stop"]), 2) if signal["side"] == "BUY" else None,
                    "Target reference": round(float(signal["target"]), 2) if signal["side"] == "BUY" else None,
                })
                if signal["side"] == "BUY":
                    engine.queue_signal(sym, df.index[-1].date().isoformat(), float(last["Close"]),
                                        float(signal["stop"]), float(signal["target"]),
                                        capital, risk_pct / 100, int(max_positions))
            except Exception as exc:
                errors.append(f"{sym}: {exc}")
        result = pd.DataFrame(rows)
        if not result.empty:
            st.session_state["scan_result"] = result
        st.success("Scan finished. BUY signals, if any, were queued for next-session paper execution.")
        if errors:
            st.warning("Some symbols could not be scanned:\n\n" + "\n".join(errors[:15]))

if "scan_result" in st.session_state:
    st.dataframe(st.session_state["scan_result"], use_container_width=True, hide_index=True)

with col2:
    st.subheader("2) Paper portfolio")
    if st.button("Process latest available EOD candle"):
        engine.process_pending_and_exits(fetch_daily)
        st.success("Paper engine updated using available daily candles.")
    st.metric("Paper capital", f"₹{capital:,.0f}")
    st.caption("This is a simulator. It does not connect to Zerodha or place orders.")

st.divider()
st.subheader("Open paper positions")
open_df = engine.open_positions()
if open_df.empty:
    st.info("No open paper positions yet.")
else:
    st.dataframe(open_df, use_container_width=True, hide_index=True)

st.subheader("Trade history")
history = engine.trade_history()
if history.empty:
    st.info("No completed paper trades yet.")
else:
    st.dataframe(history, use_container_width=True, hide_index=True)

st.subheader("Pending signals")
pending = engine.pending_signals()
if pending.empty:
    st.info("No pending signals.")
else:
    st.dataframe(pending, use_container_width=True, hide_index=True)

st.warning("Safety: Paper mode only. Do not add broker credentials or enable real orders in this starter version.")
