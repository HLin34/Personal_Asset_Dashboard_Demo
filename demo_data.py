"""Deterministic, fictional positions, prices, cash flows, and trades."""

from dataclasses import dataclass
from datetime import date


MONTHS = tuple(date(2025, m, d) for m, d in (
    (1, 31), (2, 28), (3, 31), (4, 30), (5, 31), (6, 30), (7, 31)
))
FX = {"TWD": (1.0,) * len(MONTHS), "USD": (32.8, 32.6, 33.1, 32.4, 31.6, 31.1, 31.4)}


@dataclass(frozen=True)
class Account:
    name: str
    institution: str
    currency: str
    opening_cash: float
    investment: bool


@dataclass(frozen=True)
class Asset:
    name: str
    kind: str
    currency: str
    prices: tuple[float, ...]


@dataclass(frozen=True)
class Trade:
    day: date
    account: str
    symbol: str
    quantity: int  # Negative for a sale.
    price: float
    fee: float
    tax: float
    note: str


ACCOUNTS = {
    "local": Account("Taiwan Brokerage", "Formosa Demo Securities", "TWD", 44000, True),
    "global": Account("Global Brokerage", "Atlas Demo Securities", "USD", 2300, True),
    "reserve": Account("Cash Reserve", "Harbor Demo Bank", "TWD", 79000, False),
}
ASSETS = {
    "FMLT": Asset("Formosa Large Cap ETF", "ETF", "TWD", (104, 108, 99, 96, 111, 113, 118)),
    "JDEM": Asset("Jade Semiconductor", "Stock", "TWD", (73, 75, 68, 65, 77, 80, 85)),
    "WDEM": Asset("World Equity ETF", "ETF", "USD", (98, 101, 92, 89, 104, 109, 113)),
    "BDEM": Asset("Global Bond ETF", "ETF", "USD", (49, 50, 50, 52, 51, 51, 50)),
    "RDEM": Asset("River Software", "Stock", "USD", (43, 44, 40, 42, 46, 49, 50)),
}
OPENING_UNITS = {("local", "FMLT"): 750, ("local", "JDEM"): 410,
                 ("global", "WDEM"): 50, ("global", "BDEM"): 45, ("global", "RDEM"): 12}
TRADES = (
    Trade(date(2025, 2, 12), "global", "WDEM", 10, 99.50, 1, 0, "Added to the core allocation."),
    Trade(date(2025, 3, 14), "local", "FMLT", 150, 101, 22, 0, "Used part of the new contribution."),
    Trade(date(2025, 4, 9), "local", "JDEM", 100, 63, 20, 0, "Rebuilt a small position after the pullback."),
    Trade(date(2025, 5, 15), "global", "RDEM", -12, 45, 1, 0.50, "Closed this position to simplify the portfolio."),
    Trade(date(2025, 5, 21), "local", "JDEM", -90, 76, 20, 20.52, "Trimmed after the price recovered."),
    Trade(date(2025, 6, 20), "global", "BDEM", 12, 52, 1, 0, "Increased the bond allocation."),
    Trade(date(2025, 7, 14), "local", "FMLT", 75, 115, 20, 0, "Scheduled purchase."),
    Trade(date(2025, 7, 17), "global", "WDEM", -6, 110, 1, 0.55, "Reduced equity exposure slightly."),
)
# Key: (period end, account). Contributions occur at the prior valuation's FX rate.
CONTRIBUTIONS = {(MONTHS[2], "local"): 22000, (MONTHS[4], "global"): 650,
                 (MONTHS[6], "reserve"): 12000}
DIVIDENDS = {(MONTHS[3], "local"): 760, (MONTHS[5], "global"): 28}
BROKER_FEES = (("Taiwan Brokerage", "TWD", "0.1425% or TWD 20 minimum"),
               ("Global Brokerage", "USD", "USD 1 per demo trade"))
POLICIES = (("Harbor Demo Life", "Sample term life", "TWD", 1000000, "Active"),
            ("Atlas Demo Insurance", "Sample accident cover", "USD", 50000, "Active"))
