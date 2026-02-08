import requests
import pandas as pd
import time
from typing import Optional
import csv
import datetime
import os

def fetch_candles(token_id: str, start_time: int, end_time: int) -> pd.DataFrame:
    """
    Fetches historical candles from Polymarket CLOB API.

    Args:
        token_id: The market token ID.
        start_time: Start timestamp (Unix seconds).
        end_time: End timestamp (Unix seconds).

    Returns:
        pd.DataFrame: DataFrame with columns: timestamp, price, size, side.
    """
    url = "https://clob.polymarket.com/prices-history"
    params = {
        "market": token_id,
        "startTs": start_time,
        "endTs": end_time
    }

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()

        records = data.get("history", [])

        if not records:
            return pd.DataFrame(columns=["timestamp", "price", "size", "side"])

        df = pd.DataFrame(records)

        # Mapping API keys to expected columns
        rename_map = {
            "t": "timestamp",
            "p": "price",
            "s": "size" # 's' might not exist
        }
        df.rename(columns=rename_map, inplace=True)

        # Add missing columns if they don't exist
        if "size" not in df.columns:
            df["size"] = 1.0 # Default size if not provided by API

        if "side" not in df.columns:
            # Infer side from price change? Or leave as None.
            # Strategy might depend on side, but with only OHLC(ish) data, it's hard.
            # We can leave it as None or "UNKNOWN"
            df["side"] = "UNKNOWN"

        required_cols = ["timestamp", "price", "size", "side"]
        df = df[required_cols]

        return df

    except requests.exceptions.RequestException as e:
        print(f"Error fetching data: {e}")
        return pd.DataFrame(columns=["timestamp", "price", "size", "side"])

class LiveRecorder:
    def __init__(self, token_id: str, output_file: str = "live_data.csv"):
        self.token_id = token_id
        self.output_file = output_file
        self.running = False

    def fetch_book(self):
        url = "https://clob.polymarket.com/book"
        params = {"token_id": self.token_id}
        try:
            r = requests.get(url, params=params)
            r.raise_for_status()
            return r.json()
        except Exception as e:
            print(f"Error fetching book: {e}")
            return None

    def start(self, interval: int = 5, duration: Optional[int] = None):
        """
        Starts the live recording.

        Args:
            interval: Seconds between snapshots.
            duration: Total duration to record in seconds. If None, runs indefinitely.
        """
        print(f"Starting live recorder for {self.token_id} to {self.output_file}")
        self.running = True
        start_time = time.time()

        # Check if file exists to write header
        file_exists = os.path.exists(self.output_file)

        with open(self.output_file, "a", newline="") as f:
            writer = csv.writer(f)
            if not file_exists:
                writer.writerow(["timestamp", "best_bid", "best_ask", "spread"])

            while self.running:
                if duration and (time.time() - start_time > duration):
                    break

                book = self.fetch_book()
                if book:
                    bids = book.get("bids", [])
                    asks = book.get("asks", [])

                    # Ensure bids/asks are not empty
                    best_bid = float(bids[0]["price"]) if bids else None
                    best_ask = float(asks[0]["price"]) if asks else None

                    if best_bid is not None and best_ask is not None:
                        spread = best_ask - best_bid
                        ts = datetime.datetime.now().isoformat()
                        writer.writerow([ts, best_bid, best_ask, spread])
                        f.flush()
                        print(f"Recorded: {ts} Bid: {best_bid} Ask: {best_ask}")

                time.sleep(interval)
        print("Live recorder stopped.")
