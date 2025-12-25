import time
from typing import Dict, Tuple

class AlertState:
    """
    Manages the state of alerts to handle cooldowns and deduplication.
    """
    def __init__(self):
        # Key: (exchange_name, pair, direction)
        # Value: timestamp of last alert
        self._last_alert_times: Dict[Tuple[str, str, str], float] = {}
        # Key: (exchange_name, pair)
        # Value: True if currently in alert state
        self._active_alerts: Dict[Tuple[str, str], bool] = {}

    def should_alert(self, exchange: str, pair: str, direction: str, cooldown: int) -> bool:
        """
        Checks if an alert should be sent based on cooldown.
        """
        key = (exchange, pair, direction)
        last_time = self._last_alert_times.get(key, 0)
        now = time.time()
        
        if now - last_time > cooldown:
            self._last_alert_times[key] = now
            return True
        return False
    
    def set_active_alert(self, exchange: str, pair: str, is_active: bool):
        key = (exchange, pair)
        self._active_alerts[key] = is_active

    def is_in_alert(self, exchange: str, pair: str) -> bool:
        return self._active_alerts.get((exchange, pair), False)
    
    def reset_alert(self, exchange: str, pair: str, direction: str):
        """
        Optional: Reset alert state (e.g. when manually cleared or if logic changes).
        Currently not strictly required by prompt but good for future.
        """
        key = (exchange, pair, direction)
        if key in self._last_alert_times:
            del self._last_alert_times[key]
