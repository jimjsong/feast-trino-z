from abc import ABC, abstractmethod
from enum import Enum
import pandas as pd

class Signal(Enum):
    BUY = "BUY"
    SELL = "SELL"
    HOLD = "HOLD"

class Strategy(ABC):
    """
    Abstract base class for trading strategies.
    """
    def __init__(self):
        pass

    @abstractmethod
    def generate_signal(self, row: pd.Series) -> Signal:
        """
        Generates a trading signal for a given data row (candle).

        Args:
            row: A pandas Series representing a single candle/time step.

        Returns:
            Signal: BUY, SELL, or HOLD.
        """
        pass

class SimpleStrategy(Strategy):
    """
    A simple strategy that buys when price < buy_threshold and sells when price > sell_threshold.
    Also considers volume if provided.
    """
    def __init__(self, buy_threshold: float = 0.40, sell_threshold: float = 0.60, volume_threshold: float = 0):
        super().__init__()
        self.buy_threshold = buy_threshold
        self.sell_threshold = sell_threshold
        self.volume_threshold = volume_threshold

    def generate_signal(self, row: pd.Series) -> Signal:
        price = row["price"]
        size = row.get("size", 0) # Use get with default 0 if size is missing

        # Example logic
        if price < self.buy_threshold and size > self.volume_threshold:
            return Signal.BUY
        elif price > self.sell_threshold:
            return Signal.SELL
        else:
            return Signal.HOLD

class MeanReversionStrategy(Strategy):
    """
    A simple mean reversion strategy.
    """
    def __init__(self, window: int = 20, std_dev: float = 2.0):
        super().__init__()
        self.window = window
        self.std_dev = std_dev
        self.prices = []

    def generate_signal(self, row: pd.Series) -> Signal:
        price = row["price"]
        self.prices.append(price)

        if len(self.prices) < self.window:
            return Signal.HOLD

        # Keep only recent prices
        if len(self.prices) > self.window:
            self.prices.pop(0)

        # Calculate MA and STD
        s = pd.Series(self.prices)
        mean = s.mean()
        std = s.std()

        if price < mean - self.std_dev * std:
            return Signal.BUY
        elif price > mean + self.std_dev * std:
            return Signal.SELL

        return Signal.HOLD
