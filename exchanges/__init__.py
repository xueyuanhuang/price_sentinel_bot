from .base import ExchangeClient
from .binance import BinanceClient

_REGISTRY = {
    "binance": BinanceClient
}

def get_exchange(name: str) -> ExchangeClient:
    """Factory to get exchange client by name."""
    client_cls = _REGISTRY.get(name.lower())
    if not client_cls:
        raise ValueError(f"Exchange '{name}' not supported. Available: {list(_REGISTRY.keys())}")
    return client_cls()
