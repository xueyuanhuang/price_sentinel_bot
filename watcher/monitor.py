import time
import logging
from datetime import datetime
from .config import AppConfig, PairConfig
from .alert import TelegramAlerter
from exchanges import get_exchange

logger = logging.getLogger(__name__)

class PriceMonitor:
    def __init__(self, config: AppConfig):
        self.config = config
        self.exchange = get_exchange(config.exchange)
        self.alerter = TelegramAlerter()
        self.running = True

    def start(self):
        logger.info(f"Starting Price Sentinel on {self.config.exchange}...")
        logger.info(f"Monitoring {len(self.config.pairs)} pairs. Interval: {self.config.interval}s")
        
        try:
            while self.running:
                self.poll()
                time.sleep(self.config.interval)
        except KeyboardInterrupt:
            logger.info("Stopping monitor...")

    def poll(self):
        for pair_config in self.config.pairs:
            try:
                self.check_pair(pair_config)
            except Exception as e:
                logger.error(f"Error checking {pair_config.symbol}: {e}")

    def check_pair(self, pair_config: PairConfig):
        # Format symbol for exchange
        symbol = self.exchange.format_symbol(pair_config.symbol)
        
        # Get Price
        price = self.exchange.get_price(symbol)
        
        if price is None:
            # Exchange client should have logged the error
            return

        # Determine thresholds
        lower, upper = self._get_thresholds(pair_config)
        
        status = "OK"
        direction = None
        
        if lower is not None and price < lower:
            status = "ALERT"
            direction = "LOW"
        elif upper is not None and price > upper:
            status = "ALERT"
            direction = "HIGH"
            
        # Log to console
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        threshold_str = f"[{lower or '-'}, {upper or '-'}]"
        
        # Color output if possible (using ANSI codes for simple terminals)
        color = "\033[92m" if status == "OK" else "\033[91m"
        reset = "\033[0m"
        
        print(f"{timestamp} | {self.config.exchange} | {pair_config.symbol:10} | "
              f"Price: {price:.4f} | Range: {threshold_str} | {color}{status}{reset}")

        # Alerting Logic
        if status == "ALERT":
            self.alerter.state.set_active_alert(self.config.exchange, pair_config.symbol, True)
            self.alerter.send_alert(
                exchange=self.config.exchange,
                pair=pair_config.symbol,
                price=price,
                direction=direction,
                threshold_info=f"{threshold_str} (Dev: {pair_config.deviation})" if pair_config.deviation else threshold_str,
                cooldown=pair_config.cooldown
            )
        else:
            # Check for recovery
            if self.alerter.state.is_in_alert(self.config.exchange, pair_config.symbol):
                print(f"{timestamp} | {self.config.exchange} | {pair_config.symbol:10} | RECOVERY DETECTED")
                self.alerter.state.set_active_alert(self.config.exchange, pair_config.symbol, False)
                self.alerter.send_recovery(
                    exchange=self.config.exchange,
                    pair=pair_config.symbol,
                    price=price
                )

    def _get_thresholds(self, pair_config: PairConfig):
        if pair_config.deviation is not None:
            # Assuming peg is 1.0 based on prompt context "1.0 为 peg"
            # Could be improved to be configurable
            peg = 1.0
            return peg - pair_config.deviation, peg + pair_config.deviation
        return pair_config.lower, pair_config.upper
