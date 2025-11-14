# 🤖 Alpaca Trading Bot - Hourly Scheduler

This is an automated trading bot that runs **every hour on the hour** using APScheduler.

## 🆕 What's Changed?

The original script has been modified to run automatically every hour (1:00, 2:00, 3:00, etc.) instead of running once manually.

### Key Improvements:
✅ **Automatic hourly execution** - Runs at minute 0 of every hour  
✅ **Continuous operation** - Keeps running in the background  
✅ **Graceful shutdown** - Handle Ctrl+C cleanly  
✅ **Better logging** - Shows next scheduled run time  
✅ **No manual intervention** - Set it and forget it  

---

## 📦 Installation

### 1. Install Dependencies

```bash
pip install -r requirements_trading.txt
```

Or install manually:
```bash
pip install pandas numpy requests alpaca-py APScheduler
```

### 2. Set Environment Variables (Optional)

You can set your Alpaca API credentials as environment variables:

```bash
export ALPACA_API_KEY="your_api_key_here"
export ALPACA_API_SECRET="your_api_secret_here"
```

Or edit them directly in the script (they're already hardcoded in the current version).

---

## 🚀 Running the Bot

### Start the Scheduler:

```bash
python ai_alpaca_paper_modified_scheduled.py
```

### Expected Output:

```
======================================================================
⏰ ALPACA TRADING BOT - HOURLY SCHEDULER
======================================================================
Started at: 2025-01-15 14:23:45
Schedule: Every hour on the hour (e.g., 1:00, 2:00, 3:00...)
Press Ctrl+C to stop
======================================================================

⏰ Next scheduled run: 2025-01-15 15:00:00
⏳ Waiting for next hour...
```

The bot will now:
1. ⏰ Wait until the next hour (e.g., 15:00:00)
2. 🤖 Run the trading algorithm
3. ⏳ Wait for the next hour
4. 🔁 Repeat forever

---

## 🛑 Stopping the Bot

To stop the bot gracefully, press:

```
Ctrl + C
```

You'll see:
```
🛑 Shutdown signal received. Stopping scheduler...
✅ Scheduler stopped successfully
```

---

## ⚙️ Configuration

You can modify the schedule in the `main()` function:

### Current Configuration (Every Hour):
```python
scheduler.add_job(
    run_trading_algorithm,
    trigger=CronTrigger(minute=0),  # Runs at XX:00
    id='trading_job',
    name='Hourly Trading Algorithm'
)
```

### Other Schedule Options:

**Every 30 minutes:**
```python
trigger=CronTrigger(minute='0,30')
```

**Every 2 hours:**
```python
trigger=CronTrigger(minute=0, hour='*/2')
```

**Specific times (9 AM, 12 PM, 3 PM, 6 PM):**
```python
trigger=CronTrigger(minute=0, hour='9,12,15,18')
```

**Weekdays only at 9 AM:**
```python
trigger=CronTrigger(minute=0, hour=9, day_of_week='mon-fri')
```

---

## 📊 What the Bot Does

Each hour, the bot will:

1. **Check Account Balance** - Displays current equity and cash
2. **Close Profitable Positions** - Automatically closes positions with 3%+ profit
3. **Scan Tradable Stocks** - Filters stocks between $3-$20
4. **Analyze Price Trends** - Uses 7-day hourly data to calculate line of best fit
5. **Execute Trades** - Buys stocks that deviate significantly below their trend line
6. **Report Results** - Shows summary of trades executed

---

## 🔧 Troubleshooting

### Bot doesn't start:
```bash
# Install missing dependencies
pip install APScheduler
```

### API Connection Errors:
- Check your API keys in the script
- Verify your internet connection
- Ensure Alpaca paper trading is enabled

### Bot runs immediately:
- The bot waits for the next hour (XX:00:00)
- If you want to test immediately, run the original script:
  ```bash
  python ai_alpaca_paper_modified.py
  ```

---

## 📁 Files

- **ai_alpaca_paper_modified_scheduled.py** - New scheduled version (runs hourly)
- **ai_alpaca_paper_modified.py** - Original script (runs once)
- **requirements_trading.txt** - Python dependencies
- **TRADING_BOT_README.md** - This file

---

## 🎯 Key Differences from Original

| Feature | Original Script | Scheduled Version |
|---------|----------------|-------------------|
| **Execution** | Manual (run once) | Automatic (hourly) |
| **Scheduling** | None | APScheduler |
| **Continuous** | No | Yes |
| **Next Run Info** | No | Yes |
| **Graceful Shutdown** | N/A | Yes (Ctrl+C) |

---

## 🌐 Running as Background Service

### Using nohup (Linux/Mac):
```bash
nohup python ai_alpaca_paper_modified_scheduled.py > trading_bot.log 2>&1 &
```

### Using screen (Linux/Mac):
```bash
screen -S trading_bot
python ai_alpaca_paper_modified_scheduled.py
# Press Ctrl+A then D to detach
# Reconnect with: screen -r trading_bot
```

### Using systemd (Linux):
Create `/etc/systemd/system/trading-bot.service`:
```ini
[Unit]
Description=Alpaca Trading Bot
After=network.target

[Service]
Type=simple
User=your_username
WorkingDirectory=/path/to/bot
ExecStart=/usr/bin/python3 /path/to/bot/ai_alpaca_paper_modified_scheduled.py
Restart=always

[Install]
WantedBy=multi-user.target
```

Then:
```bash
sudo systemctl enable trading-bot
sudo systemctl start trading-bot
sudo systemctl status trading-bot
```

---

## ⚠️ Important Notes

- This is a **paper trading** bot (uses fake money)
- The bot runs **continuously** - keep it running in the background
- Market hours don't affect the schedule (runs every hour, 24/7)
- Check logs regularly to ensure everything is working
- Default investment: **$70 per trade**
- Default profit threshold: **3%**

---

## 📞 Support

For issues with:
- **Alpaca API**: Check [Alpaca Documentation](https://alpaca.markets/docs/)
- **APScheduler**: Check [APScheduler Documentation](https://apscheduler.readthedocs.io/)

---

**Happy Trading! 🚀📈**
