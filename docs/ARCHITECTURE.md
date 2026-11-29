# Architecture

The application loads fictional fixtures at startup, derives monthly portfolio snapshots in memory, and renders the results in Streamlit. The calculation layer does not import Streamlit, make network requests, or persist data.

## Valuation and attribution

- Positions and cash are valued in account currency and translated to TWD with the corresponding snapshot rate. In the fixture, each account holds assets in its own currency.
- Trades change units and cash together. Dividend income increases cash; broker fees and taxes reduce cash. The account snapshots and the trade review use the same fixtures.
- The attribution separates price P&L (including changes from trade execution price to period end), dividends, broker fees, taxes, and FX. Local-currency P&L is translated at the closing rate. The FX effect is the rate change on previous local value plus period-opening contributions.
- The sum of those five components reconciles to the ending TWD value less beginning TWD value and external contributions translated at the opening rate.

## Returns and risk

Cash Reserve is excluded from investment return calculations. The sample credits contributions at the start of each monthly return period, takes the ratio of ending value to opening value plus contributions, and chains the resulting growth factors. The same adjusted index is used for peak-to-trough drawdown. Concentration includes investments and cash in the denominator.

The formulas illustrate a known, fixed flow-timing convention. They are not intended to reproduce every production workflow or to estimate risk between monthly observations.
