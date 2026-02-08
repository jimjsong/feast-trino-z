import argparse
import pandas as pd
import time
from polymarket_backtester.src.data_downloader import fetch_candles
from polymarket_backtester.src.strategy import SimpleStrategy, MeanReversionStrategy
from polymarket_backtester.src.backtester import Backtester
from polymarket_backtester.src.dashboard import Dashboard
from polymarket_backtester.src.sweeper import ParameterSweeper

def main():
    parser = argparse.ArgumentParser(description="Polymarket Backtester")
    parser.add_argument("--token_id", type=str, default="111128191581505463501777127559667396812474366956707382672202929745167742497287", help="Market Token ID")
    parser.add_argument("--days", type=int, default=7, help="Number of days to backtest")
    args = parser.parse_args()

    token_id = args.token_id
    print(f"Fetching data for token {token_id}...")

    # Last N days
    end_time = int(time.time())
    start_time = end_time - args.days * 24 * 3600

    df = fetch_candles(token_id, start_time, end_time)
    print(f"Fetched {len(df)} candles.")

    if df.empty:
        print("No data fetched. Exiting.")
        return

    # Run single backtest
    print("\nRunning Single Backtest (Simple Strategy)...")
    # Buy low, sell high
    strategy = SimpleStrategy(buy_threshold=0.30, sell_threshold=0.70)
    backtester = Backtester(df, strategy, initial_balance=10000, slippage=0.01)
    final_value = backtester.run()

    dashboard = Dashboard(backtester)
    metrics = dashboard.calculate_metrics()

    print("Metrics:")
    for k, v in metrics.items():
        print(f"  {k}: {v}")

    dashboard.plot_equity_curve("equity_curve.png")

    # Run Parameter Sweep
    print("\nRunning Parameter Sweep (Mean Reversion)...")
    param_grid = {
        "window": [10, 20, 50],
        "std_dev": [1.5, 2.0, 2.5],
        "slippage": [0.005, 0.01, 0.02]
    }

    sweeper = ParameterSweeper(df, MeanReversionStrategy, param_grid)
    results = sweeper.run()

    if not results.empty:
        print("\nTop 5 Results:")
        print(results.sort_values(by="roi", ascending=False).head())
        results.to_csv("sweep_results.csv", index=False)
        print("Sweep results saved to sweep_results.csv")
    else:
        print("No results from sweep.")

if __name__ == "__main__":
    main()
