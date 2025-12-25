import os
import requests
import logging
import time
from typing import Optional
from .state import AlertState

logger = logging.getLogger(__name__)

class TelegramAlerter:
    def __init__(self, token: Optional[str] = None, chat_id: Optional[str] = None):
        self.token = token or os.getenv("TG_BOT_TOKEN")
        self.chat_id = chat_id or os.getenv("TG_CHAT_ID")
        self.state = AlertState()
        
        if not self.token or not self.chat_id:
            logger.warning("Telegram configuration missing. Alerts will only be logged to console.")

    def send_alert(self, exchange: str, pair: str, price: float, 
                   direction: str, threshold_info: str, cooldown: int = 600):
        """
        Sends an alert via Telegram if cooldown permits.
        """
        # Check cooldown
        if not self.state.should_alert(exchange, pair, direction, cooldown):
            logger.info(f"Alert suppressed due to cooldown: {exchange} {pair} {direction}")
            return

        message = (
            f"🚨 **PRICE ALERT** 🚨\n\n"
            f"**Exchange**: {exchange}\n"
            f"**Pair**: {pair}\n"
            f"**Price**: {price}\n"
            f"**Direction**: {direction}\n"
            f"**Threshold**: {threshold_info}\n"
            f"**Time**: {time.strftime('%Y-%m-%d %H:%M:%S')}"
        )

        self._send_message(message)

    def send_recovery(self, exchange: str, pair: str, price: float):
        """
        Sends a recovery notification (optional).
        """
        # For recovery, we might not want strict cooldowns, or we might.
        # The prompt implies: "Recovered to normal range (Optional: also TG notification)"
        # I'll implement it as a simple message without cooldown tracking for now, 
        # or maybe we only send if we recently alerted? 
        # For simplicity and "nice to have", I'll just send it.
        
        message = (
            f"✅ **PRICE RECOVERY** ✅\n\n"
            f"**Exchange**: {exchange}\n"
            f"**Pair**: {pair}\n"
            f"**Price**: {price}\n"
            f"**Time**: {time.strftime('%Y-%m-%d %H:%M:%S')}"
        )
        self._send_message(message)

    def _send_message(self, text: str):
        if not self.token or not self.chat_id:
            return

        url = f"https://api.telegram.org/bot{self.token}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": "Markdown"
        }
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            response.raise_for_status()
        except requests.RequestException as e:
            logger.error(f"Failed to send Telegram message: {e}")
