
import argparse, json, logging, time, sys
from pathlib import Path
import pandas as pd
import numpy as np
import yaml

def setup_logger(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s | %(levelname)s | %(message)s"
    )

def write_metrics(path, payload):
    with open(path, "w") as f:
        json.dump(payload, f, indent=2)

def load_config(path):
    with open(path) as f:
        cfg = yaml.safe_load(f)

    required = ["seed", "window", "version"]
    for field in required:
        if field not in cfg:
            raise ValueError(f"Missing config field: {field}")

    if int(cfg["window"]) <= 0:
        raise ValueError("window must be positive")

    return cfg

def load_dataset(path):
    if not Path(path).exists():
        raise FileNotFoundError(f"Input file not found: {path}")

    try:
        df = pd.read_csv(path)
    except Exception as e:
        raise ValueError(f"Invalid CSV format: {e}")

    if len(df.columns) == 1 and "," in df.columns[0]:
        df = pd.read_csv(path, sep=",")

    if df.empty:
        raise ValueError("Input file is empty")

    cols = {c.lower(): c for c in df.columns}
    if "close" not in cols:
        raise ValueError("Missing required column: close")

    return df, cols["close"]

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)
    args = parser.parse_args()

    version = "v1"
    start = time.perf_counter()
    setup_logger(args.log_file)

    try:
        logging.info("Job started")

        cfg = load_config(args.config)
        seed = int(cfg["seed"])
        window = int(cfg["window"])
        version = str(cfg["version"])

        np.random.seed(seed)
        logging.info(f"Config validated | seed={seed} window={window} version={version}")

        df, close_col = load_dataset(args.input)
        logging.info(f"Rows loaded={len(df)}")

        df["rolling_mean"] = df[close_col].rolling(window=window).mean()
        logging.info("Rolling mean computed")

        df["signal"] = (df[close_col] > df["rolling_mean"]).astype(int)
        logging.info("Signal generation completed")

        metrics = {
            "version": version,
            "rows_processed": int(len(df)),
            "metric": "signal_rate",
            "value": round(float(df["signal"].mean()), 4),
            "latency_ms": int((time.perf_counter()-start)*1000),
            "seed": seed,
            "status": "success"
        }

        write_metrics(args.output, metrics)
        logging.info(f"Metrics summary: {metrics}")
        logging.info("Job completed successfully")

        print(json.dumps(metrics, indent=2))
        return 0

    except Exception as e:
        payload = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        write_metrics(args.output, payload)
        logging.exception("Pipeline failed")
        print(json.dumps(payload, indent=2))
        return 1

if __name__ == "__main__":
    sys.exit(main())
