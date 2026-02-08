import pandas as pd
import itertools
from typing import Dict, List, Type, Any
from .strategy import Strategy
from .backtester import Backtester

class ParameterSweeper:
    def __init__(self, data: pd.DataFrame, strategy_class: Type[Strategy], param_grid: Dict[str, List[Any]]):
        """
        Initializes the ParameterSweeper.

        Args:
            data: DataFrame containing historical data.
            strategy_class: The strategy class to instantiate.
            param_grid: Dictionary where keys are parameter names and values are lists of values to test.
                        Can also include 'slippage' to test different spreads.
        """
        self.data = data
        self.strategy_class = strategy_class
        self.param_grid = param_grid
        self.results = []

    def run(self) -> pd.DataFrame:
        """
        Runs the parameter sweep.

        Returns:
            pd.DataFrame: Results of the sweep including parameters and ROI.
        """
        keys = self.param_grid.keys()
        values = self.param_grid.values()
        combinations = list(itertools.product(*values))

        print(f"Running sweep for {len(combinations)} combinations...")

        for i, combo in enumerate(combinations):
            params = dict(zip(keys, combo))

            # Separate backtester params from strategy params
            backtester_params = {}
            strategy_params = params.copy()

            if "slippage" in params:
                backtester_params["slippage"] = params["slippage"]
                del strategy_params["slippage"]

            try:
                strategy = self.strategy_class(**strategy_params)
                backtester = Backtester(self.data, strategy, **backtester_params)
                final_value = backtester.run()

                roi = (final_value - backtester.initial_balance) / backtester.initial_balance

                result = params.copy()
                result["roi"] = roi
                result["final_value"] = final_value
                self.results.append(result)

            except Exception as e:
                print(f"Error with params {params}: {e}")

        return pd.DataFrame(self.results)
