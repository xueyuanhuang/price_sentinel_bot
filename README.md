# Price Sentinel (Price Watcher)

A CLI tool for monitoring cryptocurrency prices and sending Telegram alerts when thresholds are breached. Designed to be extensible for multiple exchanges and pairs.

## Features

- **Multi-Exchange Support**: Currently supports Binance, easily extensible.
- **Flexible Configuration**: Use CLI arguments or `config.yaml`.
- **Thresholds**: Support for absolute price ranges (`lower`/`upper`) or deviation from peg (`deviation`).
- **Telegram Alerts**: Instant notifications with cooldowns to prevent spam.
- **Recovery Notifications**: Notifies when price returns to normal range.
- **Robustness**: Automatic retries and error handling.

## How to Run / Installation

### 1. Create & Activate Virtual Environment

You **must** use a Python virtual environment to isolate dependencies.

**macOS / Linux**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Windows (PowerShell)**
```powershell
python -m venv venv
.\venv\Scripts\activate
```

> **Note**: After successful activation, your terminal prompt will show `(venv)`. All subsequent commands must be run in this state.

### 2. Install Dependencies

Install the required packages inside the virtual environment:

```bash
pip install -r requirements.txt
```

> ❌ **WARNING**: Do NOT use global `pip install`.
> ❌ **WARNING**: Do NOT run the application without activating the virtual environment.

### 3. Telegram Configuration

Set up your environment variables for alerts.

```bash
cp .env.example .env
```

Edit `.env` and fill in your credentials:
```ini
TG_BOT_TOKEN=YOUR_BOT_TOKEN
TG_CHAT_ID=YOUR_CHAT_ID
```
*   **Security**: Uses environment variables to avoid hardcoding secrets.
*   **Git**: `.env` is ignored by git to prevent accidental leaks.

### 4. Run Examples

**Quick Start (Binance · USD1/USDT)**
```bash
python main.py \
  --pairs USD1/USDT \
  --lower 0.999 \
  --upper 1.001 \
  --interval 60
```
*   **Behavior**: Polls price every 60 seconds.
*   **Alerts**: Sends a Telegram message if price < 0.999 or > 1.001.

**Using Configuration File (Recommended)**
```bash
cp config.example.yaml config.yaml
python main.py --config config.yaml
```
*   **Priority**: CLI arguments override settings in `config.yaml`.
*   **Use Case**: Ideal for long-term running or cloud deployments with complex threshold rules per pair.

### 5. Exit Virtual Environment

When you are done, exit the virtual environment:

```bash
deactivate
```

## Project Structure

```
price-watcher/
  main.py                # Entry point
  watcher/
    monitor.py           # Main loop logic
    alert.py             # Telegram alerting
    config.py            # Configuration handling
    state.py             # Alert state/cooldown tracking
  exchanges/
    base.py              # Exchange abstract base class
    binance.py           # Binance implementation
  requirements.txt
  .env.example
  config.example.yaml
```

## Extending (Adding New Exchanges)

The project uses an Adapter pattern. To add a new exchange (e.g., OKX):

1. **Create a new file** in `exchanges/` (e.g., `okx.py`).
2. **Inherit from `ExchangeClient`** and implement required methods:
   - `get_price(self, symbol: str) -> float`
   - `format_symbol(self, pair: str) -> str`
3. **Register the new class** in `exchanges/__init__.py`:
   ```python
   from .okx import OkxClient
   
   _REGISTRY = {
       "binance": BinanceClient,
       "okx": OkxClient
   }
   ```
4. You can now use `--exchange okx`.
