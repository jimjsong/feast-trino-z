import unittest
import pandas as pd
from polymarket_backtester.src.strategy import Strategy, Signal, SimpleStrategy
from polymarket_backtester.src.backtester import Backtester
from polymarket_backtester.src.dashboard import Dashboard

class MockStrategy(Strategy):
    def __init__(self, signals):
        self.signals = signals
        self.index = 0

    def generate_signal(self, row):
        if self.index < len(self.signals):
            sig = self.signals[self.index]
            self.index += 1
            return sig
        return Signal.HOLD

class TestBacktester(unittest.TestCase):
    def setUp(self):
        # Create dummy data
        data = {
            "timestamp": [1, 2, 3, 4, 5],
            "price": [0.50, 0.55, 0.60, 0.55, 0.50],
            "size": [100, 100, 100, 100, 100],
            "side": ["BUY", "BUY", "SELL", "SELL", "SELL"]
        }
        self.df = pd.DataFrame(data)

    def test_simple_strategy(self):
        # Buy < 0.52, Sell > 0.58
        strategy = SimpleStrategy(buy_threshold=0.52, sell_threshold=0.58)
        # 0.50 -> BUY
        # 0.55 -> HOLD
        # 0.60 -> SELL
        # 0.55 -> HOLD
        # 0.50 -> BUY

        # Using slippage 0 for easy calculation
        backtester = Backtester(self.df, strategy, initial_balance=1000, slippage=0.0, max_risk_per_trade=1.0) # 100% risk for this test to match simple logic expectation if default was 100%
        # But wait, default is 0.10. I override it to 1.0 to check trade counts easily if I assumed full logic,
        # or I accept 10% logic.
        # With 10% logic:
        # 1. BUY (10%)
        # 3. SELL (All)
        # 5. BUY (10%)
        # Still 3 trades.

        backtester.run()

        self.assertEqual(len(backtester.trade_history), 3)

    def test_risk_management(self):
        strategy = MockStrategy([Signal.BUY, Signal.HOLD, Signal.HOLD, Signal.HOLD, Signal.HOLD])
        backtester = Backtester(self.df, strategy, initial_balance=1000, slippage=0.0, max_risk_per_trade=0.10)
        backtester.run()

        # First trade should use 10% of balance (since pos is 0, portfolio value = balance)
        if backtester.trade_history:
            trade = backtester.trade_history[0]
            expected_cost = 1000 * 0.10
            actual_cost = trade.size * trade.price
            self.assertAlmostEqual(actual_cost, expected_cost)
        else:
            self.fail("No trades executed")

if __name__ == "__main__":
    unittest.main()
