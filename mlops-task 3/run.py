import pandas as pd
import yaml
import json
import logging
import time
import csv

start = time.time()

logging.basicConfig(
    filename="run.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

try:
    logging.info("Job started")

    # Load config
    with open("config.yaml", "r") as f:
        config = yaml.safe_load(f)

    seed = config["seed"]
    window = config["window"]
    version = config["version"]

    # Read data
    data = pd.read_csv(
        "data.csv",
        sep=",",
        quoting=csv.QUOTE_NONE,
        engine="python"
    )

    # Clean column names
    data.columns = data.columns.str.strip().str.lower()

    # Debug output
    print(data.columns.tolist())

    # If file came as one single column, split it manually
    if len(data.columns) == 1:
        data = data.iloc[:, 0].str.split(",", expand=True)

        data.columns = [
            "timestamp",
            "open",
            "high",
            "low",
            "close",
            "volume_btc",
            "volume_usd"
        ]

    # Convert close to numeric
    data["close"] = pd.to_numeric(data["close"])

    # Rolling mean
    data["rolling_mean"] = data["close"].rolling(window=window).mean()

    # Signal generation
    data["signal"] = (
        data["close"] > data["rolling_mean"]
    ).astype(int)

    signal_rate = float(data["signal"].mean())
    latency = int((time.time() - start) * 1000)

    metrics = {
        "version": version,
        "rows_processed": len(data),
        "metric": "signal_rate",
        "value": signal_rate,
        "latency_ms": latency,
        "seed": seed,
        "status": "success"
    }

    with open("metrics.json", "w") as f:
        json.dump(metrics, f, indent=4)

    print(json.dumps(metrics, indent=4))

    logging.info("Job completed successfully")

except Exception as e:
    error = {
        "version": "v1",
        "status": "error",
        "error_message": str(e)
    }

    with open("metrics.json", "w") as f:
        json.dump(error, f, indent=4)

    print(json.dumps(error, indent=4))

    logging.error(str(e))