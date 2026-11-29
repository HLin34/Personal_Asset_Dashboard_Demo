# Personal Asset Dashboard — Portfolio Demo

[![Tests](https://github.com/HLin34/Personal_Asset_Dashboard_Demo/actions/workflows/tests.yml/badge.svg)](https://github.com/HLin34/Personal_Asset_Dashboard_Demo/actions/workflows/tests.yml)

An interactive, English-language demo of a multi-currency portfolio dashboard built with **Python, Streamlit, and pandas**. It runs on a bundled fictional portfolio. No account, database, API key, or market-data connection is required.

## YOLO Quick Start

New to the dashboard? Follow [Run locally](#run-locally) to launch it, then try this short tour. No sign-in, API keys, or real financial data are needed.

1. **Accounts → Holdings:** Change **Holdings account** from **All accounts** to **Global Brokerage**. Only the holdings table is filtered; the Overview totals stay the same.
2. **Transactions:** Choose **Global Brokerage** and then **RDEM · River Software** to find a closed position and read the note attached to the sale.
3. **Performance:** Set **Performance scope** to **Global Brokerage**. Open **Attribution** to see what drove the result, then **Drawdowns** to see declines from prior peaks.
4. **Data → Data Quality:** Turn on **Simulate a stale quote** to see a warning without changing the sample data. In **Export**, download the sample holdings CSV.

## What to try

| View | Example |
| --- | --- |
| Overview | See the TWD valuation and compare brokerage and cash balances. |
| Accounts → Holdings | Switch from all holdings to a single brokerage without changing portfolio totals. |
| Transactions | Filter by account and security to read trade notes, including for closed positions. |
| Performance | Compare TWR, price/FX/income/cost attribution, exposure, trading costs, and drawdown. |
| Quotes & Fees | Review the sample prices, broker fees, and exchange rates behind the valuation. |
| Data | Simulate a stale quote in Data Quality, or download a fictional holdings CSV. |

The insurance view is an illustrative inventory and is not part of portfolio valuation or TWR. The demo is read-only: it does not accept uploads, connect to financial accounts, or persist edits.

## Run locally

Use Python 3.11 or later:

```bash
git clone https://github.com/HLin34/Personal_Asset_Dashboard_Demo.git
cd Personal_Asset_Dashboard_Demo
python -m venv .venv
# macOS/Linux:
source .venv/bin/activate
# Windows PowerShell: .venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the URL printed by Streamlit (usually [http://localhost:8501](http://localhost:8501)). Keep the terminal running while you use the app.

For a hosted portfolio link, deploy this public repository with `app.py` as the entry point. Leave Secrets empty; the demo uses only bundled fixtures.

```bash
python -m unittest discover -s tests -v
```

## Design

- `demo_data.py` defines the fictional fixtures: opening balances, holdings, trades, quotes, FX rates, contributions, and dividends.
- `demo_analytics.py` derives monthly snapshots, TWR, P&L attribution, and data-quality results without external services.
- `demo_ui.py` presents the dashboard and its filters. `app.py` is the Streamlit entry point.

In this demonstration, external contributions are placed at the start of each monthly return period. The attribution reconciles to the change in TWD value minus contributions, with fees and taxes separated from price P&L. Drawdown uses the resulting monthly TWR index and will not capture intramonth moves. See [Architecture](docs/ARCHITECTURE.md) for details.

The production project uses a separate authenticated backend. No private records, credentials, production configuration, or private app links are part of this release. The earlier public architecture edition remains in [Git history](https://github.com/HLin34/Personal_Asset_Dashboard_Demo/tree/41ac60a86ca862667dd9c91b4c9984118df5b82e).

No license is granted for reuse unless one is added later.
