import unittest
from pathlib import Path

from streamlit.testing.v1 import AppTest

from demo_analytics import COMPONENTS, build_portfolio, data_checks, holdings, performance, trade_history
from demo_data import ACCOUNTS


class PortfolioTests(unittest.TestCase):
    def setUp(self):
        self.snapshots, self.attribution = build_portfolio()

    def test_every_account_and_period_reconciles(self):
        for previous, current in zip(self.snapshots, self.snapshots[1:]):
            for account in ACCOUNTS:
                row = next(r for r in self.attribution
                           if r["date"] == current.day and r["account"] == account)
                change = current.value(account) - previous.value(account) - row["contribution"]
                self.assertAlmostEqual(change, sum(row[c] for c in COMPONENTS), places=7)

    def test_external_cash_alone_does_not_count_as_return(self):
        rows = performance(self.snapshots, self.attribution, ["reserve"])
        self.assertGreater(rows[-1]["External contribution (TWD)"], 0)
        self.assertEqual(rows[-1]["Cumulative TWR"], 0.0)

    def test_drawdown_has_a_trough_and_a_recovery(self):
        rows = performance(self.snapshots, self.attribution, ["local", "global"])
        self.assertLess(min(row["Drawdown"] for row in rows), 0.0)
        self.assertAlmostEqual(rows[-1]["Drawdown"], 0.0)

    def test_holdings_filter_excludes_closed_positions(self):
        latest = self.snapshots[-1]
        all_rows = holdings(latest)
        global_rows = holdings(latest, "global")
        self.assertGreater(len(all_rows), len(global_rows))
        self.assertEqual({row["Account"] for row in global_rows}, {"Global Brokerage"})
        self.assertNotIn("RDEM", {row["Symbol"] for row in all_rows})
        self.assertEqual(trade_history("global", "RDEM")[0].quantity, -12)

    def test_sample_warning_is_opt_in(self):
        latest = self.snapshots[-1]
        self.assertEqual(sum(count for _, _, count in data_checks(latest)), 0)
        self.assertEqual(sum(count for _, _, count in data_checks(latest, sample_stale=True)), 1)


class DemoUITests(unittest.TestCase):
    def test_tabs_account_filters_and_quality_alert(self):
        entry_point = Path(__file__).resolve().parents[1] / "app.py"
        app = AppTest.from_file(str(entry_point)).run()
        self.assertFalse(app.exception)
        self.assertEqual(app.tabs[0].label, "Overview")
        self.assertTrue(any(t.label == "Drawdowns" for t in app.tabs))
        app.selectbox(key="holdings_account").set_value("global")
        app.selectbox(key="trade_account").set_value("global")
        app.selectbox(key="performance_account").set_value("global")
        app.run()
        self.assertFalse(app.exception)
        holding_table = next(t.value for t in app.dataframe if "Market value (TWD)" in t.value
                             and "Units" in t.value)
        self.assertEqual(set(holding_table["Account"]), {"Global Brokerage"})
        app.selectbox(key="trade_symbol_global").set_value("RDEM")
        app.checkbox[0].check()
        app.run()
        self.assertFalse(app.exception)
        trades = next(t.value for t in app.dataframe if "Decision note" in t.value)
        self.assertEqual(list(trades["Symbol"]), ["RDEM"])
        self.assertTrue(any("needs review" in warning.value for warning in app.warning))


if __name__ == "__main__":
    unittest.main()
