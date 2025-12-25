import yaml
import os
import logging
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

logger = logging.getLogger(__name__)

@dataclass
class PairConfig:
    symbol: str
    lower: Optional[float] = None
    upper: Optional[float] = None
    deviation: Optional[float] = None
    cooldown: int = 600

@dataclass
class AppConfig:
    exchange: str
    interval: int
    pairs: List[PairConfig]
    
    @classmethod
    def load(cls, args):
        """
        Load configuration from YAML and override with CLI arguments.
        """
        config_data = {}
        
        # Load from YAML if provided
        config_path = getattr(args, 'config', None)
        if config_path and os.path.exists(config_path):
            try:
                with open(config_path, 'r') as f:
                    config_data = yaml.safe_load(f) or {}
            except Exception as e:
                logger.error(f"Failed to load config file {config_path}: {e}")
        
        # Defaults
        default_interval = 60
        default_cooldown = 600
        default_exchange = "binance"
        
        # Resolve global settings
        exchange = args.exchange or config_data.get('exchange', default_exchange)
        interval = args.interval or config_data.get('interval', default_interval)
        cooldown = args.cooldown or config_data.get('cooldown', default_cooldown)
        
        # Resolve pairs
        pairs_config = []
        
        # 1. From CLI
        if args.pairs:
            pair_list = args.pairs.split(',')
            for p in pair_list:
                p = p.strip()
                pairs_config.append(PairConfig(
                    symbol=p,
                    lower=args.lower,
                    upper=args.upper,
                    deviation=args.deviation,
                    cooldown=cooldown
                ))
        
        # 2. From Config (if CLI pairs not provided, or maybe merge? Prompt implies CLI overrides)
        # "命令行参数优先级高于 config（CLI 覆盖 config）"
        # If CLI specifies pairs, we probably use CLI pairs. 
        # But if CLI provides NO pairs, we look at config.
        elif 'pairs' in config_data:
            for p_data in config_data['pairs']:
                # p_data can be a string or a dict
                if isinstance(p_data, str):
                    pairs_config.append(PairConfig(symbol=p_data, cooldown=cooldown))
                elif isinstance(p_data, dict):
                    pairs_config.append(PairConfig(
                        symbol=p_data['symbol'],
                        lower=p_data.get('lower'),
                        upper=p_data.get('upper'),
                        deviation=p_data.get('deviation'),
                        cooldown=p_data.get('cooldown', cooldown)
                    ))
        
        # Fallback default if nothing provided
        if not pairs_config:
            # Default to Binance USD1/USDT as per prompt if nothing specified
            # "默认 Binance 的 USD1/USDT"
            pairs_config.append(PairConfig(
                symbol="USD1/USDT",
                lower=None,
                upper=None,
                cooldown=cooldown
            ))

        return cls(
            exchange=exchange,
            interval=interval,
            pairs=pairs_config
        )
