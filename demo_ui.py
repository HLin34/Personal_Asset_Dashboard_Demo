"""English-only Streamlit interface for the public portfolio demo."""

import pandas as pd
import streamlit as st

from demo_analytics import COMPONENTS, build_portfolio, data_checks, holdings, performance, trade_history
from demo_data import ACCOUNTS, ASSETS, BROKER_FEES, POLICIES


def money(value):
    return f"NT$ {value:,.0f}"


def table(rows, **kwargs):
    st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch", **kwargs)


def account_label(key, all_label):
    if key is None:
        return all_label
    account = ACCOUNTS[key]
    return f"{account.name} · {account.institution}"


def account_picker(label, keys, widget_key, all_label="All accounts"):
    return st.selectbox(label, [None, *keys], format_func=lambda key: account_label(key, all_label),
                        key=widget_key)


def show_overview(snapshots):
    latest = snapshots[-1]
    total = sum(latest.value(key) for key in ACCOUNTS)
    cash = sum(latest.cash_value(key) for key in ACCOUNTS)
    for col, label, value in zip(st.columns(3), ["Total assets", "Cash", "Investments"],
                                  [total, cash, total - cash]):
        col.metric(label, money(value))
    st.subheader("Portfolio value over time")
    trend = [{"Date": snap.day, "Total assets (TWD)": sum(snap.value(key) for key in ACCOUNTS)}
             for snap in snapshots]
    st.area_chart(pd.DataFrame(trend), x="Date", y="Total assets (TWD)")
    st.subheader("Allocation by account")
    allocation = [{"Account": account.name, "Market value (TWD)": latest.value(key)}
                  for key, account in ACCOUNTS.items()]
    st.bar_chart(pd.DataFrame(allocation), x="Account", y="Market value (TWD)", horizontal=True)


def show_accounts(latest):
    accounts_tab, cash_tab, holdings_tab = st.tabs(["Account Directory", "Cash Balances", "Holdings"])
    with accounts_tab:
        st.subheader("Account directory")
        table([{"Account": account.name, "Institution": account.institution,
                "Currency": account.currency, "Included in TWR": account.investment}
               for account in ACCOUNTS.values()])
    with cash_tab:
        st.subheader("Current cash balances")
        table([{"Account": account.name, "Currency": account.currency, "Local balance": latest.cash[key],
                "Cash value (TWD)": latest.cash_value(key)} for key, account in ACCOUNTS.items()])
    with holdings_tab:
        st.subheader("Current non-cash holdings")
        choices = [key for key in ACCOUNTS if holdings(latest, key)]
        owner = account_picker("Holdings account", choices, "holdings_account")
        st.caption("This filter only changes the holdings table. Prices are shown in local currency.")
        table(holdings(latest, owner), column_config={
            "Unit price": st.column_config.NumberColumn(format="%.2f"),
            "Market value (TWD)": st.column_config.NumberColumn(format="%.2f"),
        })


def show_trade_review():
    st.subheader("Trade history and decision notes")
    st.caption("Includes closed positions. Execution value, fees, and taxes are in the trade currency.")
    left, right = st.columns(2)
    with left:
        owner = account_picker("Trade account", [key for key in ACCOUNTS if trade_history(key)],
                               "trade_account")
    with right:
        choices = sorted({trade.symbol for trade in trade_history(owner)})
        symbol = st.selectbox("Security", [None, *choices], format_func=lambda key:
                              f"{key} · {ASSETS[key].name}" if key else "All securities",
                              key=f"trade_symbol_{owner}")
    table([{
        "Date": trade.day, "Account": ACCOUNTS[trade.account].name, "Symbol": trade.symbol,
        "Side": "Buy" if trade.quantity > 0 else "Sell", "Units": abs(trade.quantity),
        "Unit price": trade.price, "Execution value": abs(trade.quantity) * trade.price,
        "Fees": trade.fee, "Taxes": trade.tax, "Currency": ASSETS[trade.symbol].currency,
        "Decision note": trade.note,
    } for trade in trade_history(owner, symbol)])


def return_chart(rows, name):
    data = pd.DataFrame(rows)[["Date", name]].copy()
    data[f"{name} (%)"] = data.pop(name) * 100
    st.line_chart(data, x="Date", y=f"{name} (%)")


def show_performance(snapshots, attribution):
    investment_keys = [key for key, account in ACCOUNTS.items() if account.investment]
    owner = account_picker("Performance scope", investment_keys, "performance_account",
                           "All investment accounts")
    selected = [owner] if owner is not None else investment_keys
    latest = snapshots[-1]
    rows = performance(snapshots, attribution, selected)
    returns, attribution_tab, risk, trades, drawdowns = st.tabs(
        ["Investment Returns", "Attribution", "Exposure Risk", "Trade Analysis", "Drawdowns"]
    )
    with returns:
        st.subheader("Time-weighted return")
        st.metric("Cumulative TWR", f"{rows[-1]['Cumulative TWR']:.2%}")
        st.caption("Cash transfers are treated as external flows at the start of the next period in this sample. Cash Reserve is outside the investment portfolio.")
        return_chart(rows, "Cumulative TWR")
        table([{"Period end": row["Date"], "Period return": f"{row['Period return']:.2%}",
                "External contribution (TWD)": row["External contribution (TWD)"]}
               for row in rows[1:]])
    with attribution_tab:
        st.subheader("What drove portfolio profit and loss?")
        attribution_rows = []
        for key in selected:
            totals = {component: sum(r[component] for r in attribution if r["account"] == key)
                      for component in COMPONENTS}
            attribution_rows.append({"Account": ACCOUNTS[key].name, **totals, "Net P&L": sum(totals.values())})
        st.metric("Net investment P&L", money(sum(row["Net P&L"] for row in attribution_rows)))
        st.caption("TWD amounts for the full sample period. Contributions are not investment profit.")
        chart = pd.DataFrame([{"Component": component, "TWD": sum(row[component] for row in attribution_rows)}
                              for component in COMPONENTS])
        st.bar_chart(chart, x="Component", y="TWD", horizontal=True)
        table(attribution_rows, column_config={label: st.column_config.NumberColumn(format="%.2f")
                                               for label in (*COMPONENTS, "Net P&L")})
    with risk:
        st.subheader("Position concentration and currency exposure")
        total = sum(latest.value(key) for key in selected)
        positions = [row for key in selected for row in holdings(latest, key)]
        grouped = pd.DataFrame(positions).groupby("Symbol")["Market value (TWD)"].sum().sort_values(ascending=False)
        st.metric("Largest position (% of portfolio)", f"{grouped.iloc[0] / total:.1%}")
        currencies = {ACCOUNTS[key].currency for key in selected}
        table([{"Currency": code, "Market value (TWD)": (value := sum(
            latest.value(key) for key in selected if ACCOUNTS[key].currency == code)),
            "Weight": f"{value / total:.1%}"}
               for code in sorted(currencies)])
        st.caption("Currency totals include cash and securities. Concentration uses the entire selected portfolio.")
        st.bar_chart((grouped / total * 100).rename("Portfolio weight (%)"))
    with trades:
        st.subheader("Trading activity and costs")
        all_trades = [trade for key in selected for trade in trade_history(key)]
        st.metric("Executions", len(all_trades))
        table([{
            "Currency": code, "Buys": sum(trade.quantity > 0 for trade in matches),
            "Sells": sum(trade.quantity < 0 for trade in matches),
            "Execution value": sum(abs(trade.quantity) * trade.price for trade in matches),
            "Fees and taxes": sum(trade.fee + trade.tax for trade in matches),
        } for code in sorted({ASSETS[trade.symbol].currency for trade in all_trades})
            if (matches := [trade for trade in all_trades if ASSETS[trade.symbol].currency == code])])
    with drawdowns:
        st.subheader("Drawdown from the prior portfolio peak")
        col1, col2 = st.columns(2)
        col1.metric("Maximum observed drawdown", f"{min(row['Drawdown'] for row in rows):.2%}")
        col2.metric("Latest drawdown", f"{rows[-1]['Drawdown']:.2%}")
        return_chart(rows, "Drawdown")
        st.caption("Calculated from monthly, cash-flow-adjusted observations. Intramonth drops are not measured.")


def show_market(latest):
    prices, fees, rates = st.tabs(["Prices", "Broker Fees", "Exchange Rates"])
    with prices:
        table([{"Symbol": symbol, "Asset": ASSETS[symbol].name, "Currency": ASSETS[symbol].currency,
                "Sample price": price} for symbol, price in latest.prices.items()])
    with fees:
        table([{"Brokerage account": owner, "Currency": code, "Sample fee schedule": fee}
               for owner, code, fee in BROKER_FEES])
    with rates:
        table([{"Currency": code, "TWD per unit": rate} for code, rate in latest.fx.items()])
    st.caption("These prices, schedules, and rates are fictional and are not fetched from live feeds.")


def show_data(latest):
    quality_tab, export_tab = st.tabs(["Data Quality", "Export"])
    with quality_tab:
        st.subheader("Portfolio data checks")
        stale = st.checkbox("Simulate a stale quote")
        checks = data_checks(latest, sample_stale=stale)
        if sum(check[2] for check in checks):
            st.warning("At least one check needs review. The sample data has not been changed.")
        else:
            st.success("No issues flagged in the bundled sample.")
        table([{"Area": area, "Check": check, "Flags": count} for area, check, count in checks])
    with export_tab:
        st.subheader("Download example holdings")
        st.caption("The export contains only the fictional holdings shown here.")
        st.download_button("Download sample holdings (CSV)",
                           pd.DataFrame(holdings(latest)).to_csv(index=False).encode("utf-8"),
                           "demo-holdings.csv", "text/csv")


def show_demo():
    snapshots, attribution = build_portfolio()
    latest = snapshots[-1]
    st.title("Personal Asset Dashboard")
    st.info("Portfolio demo · All accounts, securities, balances, and trades are fictional. No sign-in or database is used.")
    st.caption(f"Sample valuation as of {latest.day:%B %d, %Y} · Reporting currency: TWD")
    overview, accounts, insurance, trades, analysis, market, data = st.tabs(
        ["Overview", "Accounts", "Insurance", "Transactions", "Performance", "Quotes & Fees", "Data"]
    )
    with overview:
        show_overview(snapshots)
    with accounts:
        show_accounts(latest)
    with insurance:
        st.subheader("Illustrative insurance inventory")
        st.caption("Coverage amounts are not part of portfolio valuation or TWR.")
        table([{"Insurer": insurer, "Policy": name, "Currency": code,
                "Face amount": amount, "Status": status}
               for insurer, name, code, amount, status in POLICIES])
    with trades:
        show_trade_review()
    with analysis:
        show_performance(snapshots, attribution)
    with market:
        show_market(latest)
    with data:
        show_data(latest)
