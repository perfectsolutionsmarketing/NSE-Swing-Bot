# NSE Swing Trading Bot (Paper Mode)

[![Streamlit App](https://static.streamlit.io/badges/streamlit_badge_black_white.svg)](https://nse-swing-bot.streamlit.app/)
![Python](https://img.shields.io/badge/Python-3.x-blue)
![Status](https://img.shields.io/badge/Mode-Paper%20Trading%20%2F%20EOD-orange)

A Streamlit-based **NSE Swing Trading Scanner & Paper Trading Bot** designed for educational testing and strategy research using completed daily (EOD) candles.

> **Live App:** https://nse-swing-bot.streamlit.app/

## Features

- **Daily EOD Scanner:** Scans a configurable universe of NSE stocks from `data/stocks.csv`.
- **Strategy Engine:** Evaluates swing signals using RSI, Volume Multiple, ATR Stop-Loss, and Risk-Reward rules (`config.py` / `strategy.py`).
- **Paper Trading Engine:** Simulates trade entries, exits, and position tracking using SQLite (`paper_trades.sqlite3`) with zero real orders.
- **Risk Controls:** Configurable paper capital (₹), risk per trade (%), and maximum open positions directly from the sidebar.

## Project Structure

```text
NSE-Swing-Bot/
├── app.py              # Main Streamlit dashboard
├── config.py           # Strategy & paper-trading parameters
├── data_provider.py    # EOD market data fetcher (yfinance)
├── strategy.py         # Signal evaluation logic
├── paper_engine.py     # Paper trade execution & SQLite tracking
├── data/
│   └── stocks.csv      # NSE stock universe
├── requirements.txt    # Python dependencies
└── README_HI.md        # Hindi documentation
