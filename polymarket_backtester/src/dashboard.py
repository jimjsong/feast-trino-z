import pandas as pd
import matplotlib.pyplot as plt
from .backtester import Backtester

class Dashboard:
    def __init__(self, backtester: Backtester):
        self.backtester = backtester

    def calculate_metrics(self):
        trades = self.backtester.trade_history
        # ROI
        initial = self.backtester.initial_balance
        # Calculate final value. Use the last available price in data.
        # If data is empty, final = current_balance
        if not self.backtester.data.empty:
            last_price = self.backtester.data.iloc[-1]["price"]
        else:
            last_price = 0.0

        final = self.backtester.current_balance + (self.backtester.position_size * last_price)
        roi = (final - initial) / initial

        # Win Rate
        total_closed = self.backtester.wins + self.backtester.losses
        win_rate = self.backtester.wins / total_closed if total_closed > 0 else 0.0

        # Drawdown
        portfolio_values = pd.Series(self.backtester.portfolio_history)
        if not portfolio_values.empty:
            peak = portfolio_values.cummax()
            drawdown = (portfolio_values - peak) / peak
            max_drawdown = drawdown.min()
        else:
            max_drawdown = 0.0

        return {
            "ROI": roi,
            "Win Rate": win_rate,
            "Max Drawdown": max_drawdown,
            "Final Value": final,
            "Total Trades": len(trades)
        }

    def plot_equity_curve(self, filename: str = "equity_curve.png"):
        if not self.backtester.portfolio_history:
            print("No portfolio history to plot.")
            return

        plt.figure(figsize=(10, 6))
        plt.plot(self.backtester.portfolio_history, label="Portfolio Value")
        plt.title("Equity Curve")
        plt.xlabel("Time Steps")
        plt.ylabel("Value ($)")
        plt.legend()
        plt.grid(True)
        plt.savefig(filename)
        plt.close()
        print(f"Equity curve saved to {filename}")
