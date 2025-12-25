import requests
import time
import logging
from typing import Optional
from .base import ExchangeClient

logger = logging.getLogger(__name__)

class BinanceClient(ExchangeClient):
    """
    Binance exchange implementation.
    """
    BASE_URL = "https://api.binance.com"

    def __init__(self):
        super().__init__(name="Binance")
        self.session = requests.Session()

    def format_symbol(self, pair: str) -> str:
        """
        Converts 'BTC/USDT' to 'BTCUSDT'.
        """
        return pair.replace("/", "").upper()

    def get_price(self, symbol: str) -> Optional[float]:
        """
        Fetches the current price for a symbol from Binance with retries.
        Returns None if all retries fail.
        """
        url = f"{self.BASE_URL}/api/v3/ticker/price"
        params = {"symbol": symbol}
        
        max_retries = 3
        for attempt in range(1, max_retries + 1):
            try:
                response = self.session.get(url, params=params, timeout=10)
                response.raise_for_status()
                data = response.json()
                return float(data["price"])
            except requests.RequestException as e:
                logger.warning(f"Attempt {attempt}/{max_retries} failed for {symbol}: {e}")
                if attempt < max_retries:
                    time.sleep(1 * attempt)  # Simple backoff
                else:
                    logger.error(f"All {max_retries} attempts failed for {symbol}.")
                    return None
            except (KeyError, ValueError) as e:
                logger.error(f"Failed to parse response for {symbol}: {e}")
                return None
        return None
