import argparse
import logging
import os
import sys
from dotenv import load_dotenv

from watcher.config import AppConfig
from watcher.monitor import PriceMonitor

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout)
        ]
    )

def parse_args():
    parser = argparse.ArgumentParser(description="Price Sentinel - Crypto Price Monitor CLI")
    
    parser.add_argument("--config", type=str, help="Path to config.yaml file")
    
    parser.add_argument("--exchange", type=str, default=None, help="Exchange name (default: binance)")
    parser.add_argument("--pairs", type=str, help="Comma-separated list of pairs (e.g. USD1/USDT,BTC/USDT)")
    parser.add_argument("--interval", type=int, help="Polling interval in seconds")
    parser.add_argument("--cooldown", type=int, help="Alert cooldown in seconds")
    
    # Thresholds
    parser.add_argument("--lower", type=float, help="Lower price threshold")
    parser.add_argument("--upper", type=float, help="Upper price threshold")
    parser.add_argument("--deviation", type=float, help="Deviation from 1.0 peg (e.g. 0.002)")
    
    return parser.parse_args()

def main():
    # Load env vars
    load_dotenv()
    
    setup_logging()
    
    args = parse_args()
    
    try:
        config = AppConfig.load(args)
        monitor = PriceMonitor(config)
        monitor.start()
    except ValueError as e:
        logging.error(f"Configuration Error: {e}")
        sys.exit(1)
    except Exception as e:
        logging.exception(f"Unexpected Error: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
