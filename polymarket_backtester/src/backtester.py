import pandas as pd
from typing import List, Dict, Any, Optional
from .strategy import Strategy, Signal

class Trade:
    def __init__(self, timestamp, side: str, price: float, size: float, fee: float):
        self.timestamp = timestamp
        self.side = side # BUY or SELL
        self.price = price
        self.size = size
        self.fee = fee

    def __repr__(self):
        return f"Trade(ts={self.timestamp}, side={self.side}, px={self.price}, sz={self.size}, fee={self.fee})"

class Backtester:
    def __init__(self, data: pd.DataFrame, strategy: Strategy, initial_balance: float = 10000.0, slippage: float = 0.01, max_risk_per_trade: float = 0.10):
        """
        Initializes the Backtester.

        Args:
            data: DataFrame containing historical data (timestamp, price, size, side).
            strategy: Strategy object.
            initial_balance: Starting portfolio balance.
            slippage: Slippage/fee percentage (e.g., 0.01 for 1%).
            max_risk_per_trade: Maximum percentage of portfolio to risk per trade (default 10%).
        """
        self.data = data.sort_values(by="timestamp").reset_index(drop=True)
        self.strategy = strategy
        self.initial_balance = initial_balance
        self.current_balance = initial_balance
        self.position_size = 0.0 # Number of shares held
        self.trade_history: List[Trade] = []
        self.slippage = slippage
        self.max_risk_per_trade = max_risk_per_trade
        self.portfolio_history: List[float] = []
        self.avg_entry_price = 0.0
        self.wins = 0
        self.losses = 0

    def _calculate_portfolio_value(self, current_price: float) -> float:
        return self.current_balance + (self.position_size * current_price)

    def buy(self, timestamp, price: float, amount_to_spend: float):
        """
        Executes a buy order.
        """
        if amount_to_spend > self.current_balance:
            amount_to_spend = self.current_balance

        if amount_to_spend <= 0:
            return

        # Apply slippage
        execution_price = price * (1 + self.slippage)
        shares = amount_to_spend / execution_price

        # Update avg entry price
        current_value = self.position_size * self.avg_entry_price
        new_cost = shares * execution_price
        self.position_size += shares
        self.avg_entry_price = (current_value + new_cost) / self.position_size if self.position_size > 0 else 0.0

        self.current_balance -= amount_to_spend

        trade = Trade(timestamp, "BUY", execution_price, shares, 0.0) # Fee is 0 because price adjusted
        self.trade_history.append(trade)
        # print(f"BUY at {execution_price:.4f}, size {shares:.2f}")

    def sell(self, timestamp, price: float, shares_to_sell: float):
        """
        Executes a sell order.
        """
        if shares_to_sell > self.position_size:
            shares_to_sell = self.position_size

        if shares_to_sell <= 0:
            return

        # Apply slippage
        execution_price = price * (1 - self.slippage)
        proceeds = shares_to_sell * execution_price

        # Calculate PnL for stats
        pnl = (execution_price - self.avg_entry_price) * shares_to_sell
        if pnl > 0:
            self.wins += 1
        elif pnl < 0:
            self.losses += 1

        self.current_balance += proceeds
        self.position_size -= shares_to_sell
        if self.position_size <= 1e-9: # Float tolerance
             self.position_size = 0.0
             self.avg_entry_price = 0.0

        trade = Trade(timestamp, "SELL", execution_price, shares_to_sell, 0.0)
        self.trade_history.append(trade)
        # print(f"SELL at {execution_price:.4f}, size {shares_to_sell:.2f}")

    def run(self):
        """
        Executes the backtest.
        """
        for index, row in self.data.iterrows():
            signal = self.strategy.generate_signal(row)
            price = row["price"]
            timestamp = row["timestamp"]

            # Simple logic: if BUY, buy max allowed (will refine in next step).
            # For now, buy with all cash if signal is BUY and no position.
            # If SELL, sell all position.

            if signal == Signal.BUY and self.position_size == 0:
                # Calculate max amount to spend based on risk management
                portfolio_value = self._calculate_portfolio_value(price)
                risk_amount = portfolio_value * self.max_risk_per_trade
                amount = min(self.current_balance, risk_amount)

                self.buy(timestamp, price, amount)

            elif signal == Signal.SELL and self.position_size > 0:
                amount = self.position_size
                self.sell(timestamp, price, amount)

            self.portfolio_history.append(self._calculate_portfolio_value(price))

        final_value = self._calculate_portfolio_value(self.data.iloc[-1]["price"])
        return final_value
