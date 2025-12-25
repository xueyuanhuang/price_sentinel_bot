from abc import ABC, abstractmethod
import logging

logger = logging.getLogger(__name__)

class ExchangeClient(ABC):
    """
    Abstract base class for exchange clients.
    """
    
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def get_price(self, symbol: str) -> float:
        """
        Fetch the current price for a given symbol.
        
        Args:
            symbol (str): The trading pair symbol (e.g., 'BTCUSDT').
            
        Returns:
            float: The current price.
            
        Raises:
            Exception: If the price cannot be fetched.
        """
        pass

    @abstractmethod
    def format_symbol(self, pair: str) -> str:
        """
        Convert a user-friendly pair (e.g., 'BTC/USDT') to the exchange's format.
        
        Args:
            pair (str): The pair string (e.g., 'BTC/USDT').
            
        Returns:
            str: The exchange-specific symbol (e.g., 'BTCUSDT').
        """
        pass
