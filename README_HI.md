# NSE Swing Paper Bot — शुरुआत

## यह build क्या करता है
- Yahoo Finance से दैनिक candles लेता है (EOD research data; exchange-authoritative या guaranteed real-time नहीं)।
- EMA 9/21/50, RSI, ATR, Volume और पिछले 20 दिन के breakout की जाँच करता है।
- BUY signal आने पर अगले उपलब्ध daily candle के Open पर simulated entry queue करता है।
- Paper positions, pending signals और completed trades SQLite में रखता है।
- Zerodha से connect नहीं होता और कोई वास्तविक order नहीं भेजता।

## Windows 11 / VS Code में चलाएँ
1. Python 3.11 या 3.12 install करें।
2. इस folder को VS Code में खोलें।
3. Terminal खोलें और चलाएँ:

```powershell
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

4. Browser में Streamlit dashboard खुलेगा।
5. पहले `Scan completed daily candles` दबाएँ।
6. अगली तारीख का daily candle data उपलब्ध होने पर `Process latest available EOD candle` दबाकर simulated fill/exit process करें।

## जरूरी सीमाएँ
- EOD mode intraday stop-loss execution नहीं कर सकता।
- Yahoo Finance data delayed, incomplete या बदल सकता है; इसे live trading input न मानें।
- इस starter में fees, slippage, taxes, corporate actions, gaps और partial fills का पूर्ण model नहीं है।
- Current starter is for paper testing only. No Zerodha credentials or live execution code is included.
- Signal thresholds शुरुआती hypothesis हैं; historical backtest और out-of-sample test जरूरी हैं।
- Daily bar में SL और target दोनों touch होने पर simulator SL को पहले मानता है (conservative assumption)।

## अगला विकास चरण
1. Data quality checks और benchmark backtest जोड़ना।
2. Walk-forward / out-of-sample testing।
3. Fees + slippage + gap handling।
4. Static IP, Zerodha current API rules और order safety review के बाद ही अलग live-execution module पर विचार।
