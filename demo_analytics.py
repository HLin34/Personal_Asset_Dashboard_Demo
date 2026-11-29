"""Calculation layer for the demonstration. No external I/O."""

from dataclasses import dataclass
from datetime import date

from demo_data import ACCOUNTS, ASSETS, CONTRIBUTIONS, DIVIDENDS, FX, MONTHS, OPENING_UNITS, TRADES


@dataclass(frozen=True)
class Snapshot:
    day: date
    cash: dict[str, float]
    units: dict[tuple[str, str], int]
    fx: dict[str, float]
    prices: dict[str, float]

    def cash_value(self, account):
        return self.cash[account] * self.fx[ACCOUNTS[account].currency]

    def position_value(self, account, symbol):
        return self.units[(account, symbol)] * self.prices[symbol] * self.fx[ASSETS[symbol].currency]

    def value(self, account):
        return self.cash_value(account) + sum(
            self.position_value(owner, symbol) for owner, symbol in self.units if owner == account
        )


def build_portfolio():
    cash = {key: account.opening_cash for key, account in ACCOUNTS.items()}
    units = OPENING_UNITS.copy()
    snapshots, attribution = [], []
    for i, day in enumerate(MONTHS):
        fx = {code: rates[i] for code, rates in FX.items()}
        prices = {key: asset.prices[i] for key, asset in ASSETS.items()}
        if i:
            previous = snapshots[-1]
            for key, account in ACCOUNTS.items():
                flow = CONTRIBUTIONS.get((day, key), 0)
                dividend = DIVIDENDS.get((day, key), 0)
                fees = taxes = 0.0
                profit = sum(
                    amount * (prices[symbol] - previous.prices[symbol])
                    for (owner, symbol), amount in units.items() if owner == key
                )
                cash[key] += flow + dividend
                for trade in TRADES:
                    if trade.account != key or not previous.day < trade.day <= day:
                        continue
                    position = (key, trade.symbol)
                    units[position] = units.get(position, 0) + trade.quantity
                    cash[key] -= trade.quantity * trade.price + trade.fee + trade.tax
                    profit += trade.quantity * (prices[trade.symbol] - trade.price)
                    fees += trade.fee
                    taxes += trade.tax
                rate, old_rate = fx[account.currency], previous.fx[account.currency]
                attribution.append({
                    "account": key,
                    "date": day,
                    "contribution": flow * old_rate,
                    "Price P&L": profit * rate,
                    "FX effect": (previous.value(key) / old_rate + flow) * (rate - old_rate),
                    "Dividends": dividend * rate,
                    "Broker fees": -fees * rate,
                    "Taxes": -taxes * rate,
                })
        snapshots.append(Snapshot(day, cash.copy(), units.copy(), fx, prices))
    return snapshots, attribution


COMPONENTS = ("Price P&L", "FX effect", "Dividends", "Broker fees", "Taxes")


def holdings(snapshot, account=None):
    return [
        {
            "Account": ACCOUNTS[owner].name,
            "Symbol": symbol,
            "Asset": ASSETS[symbol].name,
            "Asset class": ASSETS[symbol].kind,
            "Currency": ASSETS[symbol].currency,
            "Units": units,
            "Unit price": snapshot.prices[symbol],
            "Market value (TWD)": snapshot.position_value(owner, symbol),
        }
        for (owner, symbol), units in snapshot.units.items()
        if units > 0 and (account is None or owner == account)
    ]


def trade_history(account=None, symbol=None):
    return [
        trade for trade in reversed(TRADES)
        if (account is None or trade.account == account)
        and (symbol is None or trade.symbol == symbol)
    ]


def performance(snapshots, attribution, accounts):
    """Chain each period's return with cash flows at the start of the period."""
    growth = high_water = 1.0
    rows = [{"Date": snapshots[0].day, "Period return": None, "Cumulative TWR": 0.0, "Drawdown": 0.0}]
    for start, end in zip(snapshots, snapshots[1:]):
        flow = sum(row["contribution"] for row in attribution
                   if row["date"] == end.day and row["account"] in accounts)
        capital = sum(start.value(key) for key in accounts) + flow
        if capital <= 0:
            raise ValueError("Invested capital must be positive.")
        ending_value = sum(end.value(key) for key in accounts)
        change = ending_value / capital - 1.0
        growth *= 1 + change
        high_water = max(high_water, growth)
        rows.append({
            "Date": end.day, "Period return": change, "Cumulative TWR": growth - 1,
            "Drawdown": growth / high_water - 1, "External contribution (TWD)": flow,
        })
    return rows


def data_checks(snapshot, sample_stale=False):
    identities = [(t.day, t.account, t.symbol, t.quantity, t.price) for t in TRADES]
    quote_ages = {symbol: (9 if sample_stale and symbol == "BDEM" else 0) for symbol in snapshot.prices}
    return [
        ("Cash balances", "Negative cash balance", sum(v < 0 for v in snapshot.cash.values())),
        ("Quotes", "Quote older than seven days", sum(age > 7 for age in quote_ages.values())),
        ("Trades", "Potential duplicate executions", len(identities) - len(set(identities))),
        ("Holdings", "Negative position quantity", sum(v < 0 for v in snapshot.units.values())),
    ]
