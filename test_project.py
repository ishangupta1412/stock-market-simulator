"""
test_project.py - Simple automated tests for the Stock Market Simulator.
Run with: python test_project.py
"""

import os
import tempfile
import unittest

import analysis
import data_handler
import setup_data
import trading


class TestSimulator(unittest.TestCase):
    def setUp(self):
        # Run every test inside a temporary folder so real data/ is never touched
        self.old_cwd = os.getcwd()
        self.tmp_dir = tempfile.TemporaryDirectory()
        os.chdir(self.tmp_dir.name)
        setup_data.create_default_data(days=15)

    def tearDown(self):
        os.chdir(self.old_cwd)
        self.tmp_dir.cleanup()

    def test_buy_and_portfolio(self):
        ok, _ = trading.buy_stock("demo", "AST", 10)
        self.assertTrue(ok)
        portfolio = trading.get_portfolio("demo")
        self.assertEqual(len(portfolio), 1)
        self.assertEqual(portfolio[0]["symbol"], "AST")
        self.assertEqual(portfolio[0]["quantity"], 10)

    def test_buy_insufficient_balance(self):
        ok, msg = trading.buy_stock("demo", "HZN", 10000)
        self.assertFalse(ok)
        self.assertIn("Insufficient balance", msg)

    def test_sell_updates_holdings(self):
        trading.buy_stock("demo", "AST", 10)
        ok, _ = trading.sell_stock("demo", "AST", 4)
        self.assertTrue(ok)
        holdings = data_handler.load_holdings("demo")
        self.assertEqual(holdings["AST"]["quantity"], 6)

    def test_sell_all_removes_holding(self):
        trading.buy_stock("demo", "AST", 5)
        ok, _ = trading.sell_stock("demo", "AST", 5)
        self.assertTrue(ok)
        holdings = data_handler.load_holdings("demo")
        self.assertNotIn("AST", holdings)

    def test_sell_more_than_owned_fails(self):
        trading.buy_stock("demo", "AST", 3)
        ok, msg = trading.sell_stock("demo", "AST", 5)
        self.assertFalse(ok)
        self.assertIn("only own 3", msg)

    def test_simulate_next_day_adds_prices(self):
        before = len(data_handler.load_price_history("AST"))
        new_date, changes = data_handler.simulate_next_day()
        after = len(data_handler.load_price_history("AST"))
        self.assertEqual(after, before + 1)
        self.assertEqual(len(changes), 8)
        self.assertEqual(data_handler.get_market_date(), new_date)

    def test_moving_average_and_signal(self):
        self.assertIsNone(analysis.moving_average([10, 20], 5))
        self.assertEqual(analysis.moving_average([10, 20, 30, 40, 50], 5), 30.0)
        sig, _ = analysis.get_signal("AST")
        self.assertIn(sig, ("Buy", "Sell", "Hold"))

    def test_risk_check_warns_above_40_percent(self):
        trading.buy_stock("demo", "AST", 10)  # 100% in one stock & sector
        warnings = analysis.check_risk("demo")
        self.assertTrue(any("WARNING" in w for w in warnings))

    def test_save_summary_report(self):
        trading.buy_stock("demo", "AST", 5)
        path = analysis.save_summary_report("demo")
        self.assertTrue(os.path.exists(path))


if __name__ == "__main__":
    unittest.main(verbosity=2)
