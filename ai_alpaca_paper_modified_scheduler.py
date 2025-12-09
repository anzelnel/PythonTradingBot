import os
import pandas as pd
import numpy as np
import requests
import time
from datetime import datetime, timedelta
from typing import List, Optional, Dict
from apscheduler.schedulers.blocking import BlockingScheduler
from apscheduler.triggers.cron import CronTrigger
import signal
import sys

from alpaca.trading.client import TradingClient
from alpaca.data.historical.stock import StockHistoricalDataClient
from alpaca.data.timeframe import TimeFrame, TimeFrameUnit
from alpaca.data.requests import StockBarsRequest
from alpaca.trading.enums import OrderSide, TimeInForce
from alpaca.trading.requests import MarketOrderRequest

# Configuration Constants
MIN_STOCK_PRICE = 3.0
MAX_STOCK_PRICE = 20.0
MAX_DATA_AGE_HOURS = 2
LOOKBACK_DAYS = 20
BAR_LIMIT = 480  # 20 days * 24 hours for hourly data
TIMEFRAME_AMOUNT = 1
TIMEFRAME_UNIT = TimeFrameUnit.Hour
MARKET_CHECK_TIMEOUT = 180  # 3 minutes in seconds
PROFIT_THRESHOLD = 0.02  # 2% profit threshold for closing positions
MIN_PROFIT_AMOUNT = 1.1  # Minimum profit amount in dollars for closing positions
MIN_ACCOUNT_BALANCE = 20.0  # Minimum account balance to continue trading
TRADE_AMOUNT_USD = 40.0  # Amount to invest per trade (adjust as needed)

# Telegram Configuration
TELEGRAM_BOT_TOKEN = "8504022022:AAGWPurms1GYMT2CUyVllj0iq3X_cs_juts"
TELEGRAM_CHAT_ID = "1363607770"

def send_telegram_message(message: str) -> bool:
    """Send a message via Telegram bot"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": message,
            "parse_mode": "HTML"
        }
        response = requests.post(url, json=payload, timeout=10)
        response.raise_for_status()
        return True
    except Exception as e:
        print(f"Failed to send Telegram message: {e}")
        return False

class AlpacaPaperTrader:
    """Paper trading client for Alpaca API"""

    def __init__(self, api_key: str, api_secret: str, base_url: str = 'https://paper-api.alpaca.markets/v2'):
        """Initialize the paper trader with API credentials"""
        self.api_key = api_key
        self.api_secret = api_secret
        self.base_url = base_url

        self.trading_client = TradingClient(api_key, api_secret, paper=True)
        self.stock_data_client = StockHistoricalDataClient(api_key, api_secret)

    def get_account_info(self) -> Optional[dict]:
        """Get account information and display balance changes"""
        try:
            account = self.trading_client.get_account()
            balance_change = float(account.equity) - float(account.last_equity)

            print(f"\n{'='*50}")
            print(f"Account Balance: ${float(account.equity):,.2f}")
            print(f"Cash Available: ${float(account.cash):,.2f}")
            print(f"Today's Change: ${balance_change:,.2f}")
            print(f"{'='*50}\n")

            return account
        except Exception as e:
            print(f"Error retrieving account information: {e}")
            return None

    def get_open_positions(self) -> List[Dict]:
        """Get all open positions"""
        try:
            positions = self.trading_client.get_all_positions()
            position_list = []

            for position in positions:
                entry_price = float(position.avg_entry_price)
                current_price = float(position.current_price)
                qty = float(position.qty)

                # Calculate profit percentage
                if position.side == 'long':
                    profit_pct = ((current_price - entry_price) / entry_price) * 100
                else:  # short position
                    profit_pct = ((entry_price - current_price) / entry_price) * 100

                position_list.append({
                    'symbol': position.symbol,
                    'qty': qty,
                    'side': position.side,
                    'entry_price': entry_price,
                    'current_price': current_price,
                    'profit_pct': profit_pct,
                    'market_value': float(position.market_value)
                })

            return position_list
        except Exception as e:
            print(f"Error retrieving positions: {e}")
            return []

    def close_profitable_positions(self, profit_threshold: float = PROFIT_THRESHOLD, min_profit_amount: float = MIN_PROFIT_AMOUNT) -> List[str]:
        """Close positions with profit >= threshold OR profit amount >= min_profit_amount, return list of closed symbols"""
        try:
            positions = self.get_open_positions()
            closed_symbols = []

            if not positions:
                print("No open positions to check.")
                return closed_symbols

            print(f"\n{'='*50}")
            print(f"Checking {len(positions)} open positions for {profit_threshold*100}%+ profit OR ${min_profit_amount}+ profit...")
            print(f"{'='*50}")

            for pos in positions:
                # Calculate profit in dollars
                profit_dollars = (pos['current_price'] - pos['entry_price']) * pos['qty']
                if pos['side'] == 'short':
                    profit_dollars = (pos['entry_price'] - pos['current_price']) * pos['qty']
                
                # Check if either condition is met: percentage threshold OR minimum dollar amount
                if pos['profit_pct'] >= (profit_threshold * 100) or profit_dollars >= min_profit_amount:
                    try:
                        # Close the position
                        self.trading_client.close_position(pos['symbol'])
                        closed_symbols.append(pos['symbol'])

                        print(f"✓ CLOSED {pos['symbol']}: {pos['side'].upper()} | "
                              f"Entry: ${pos['entry_price']:.2f} | "
                              f"Current: ${pos['current_price']:.2f} | "
                              f"Profit: {pos['profit_pct']:.2f}% (${profit_dollars:.2f})")
                        
                        # Send Telegram notification
                        telegram_message = (
                            f"🔔 <b>Trade Closed</b>\n\n"
                            f"📊 <b>Asset:</b> {pos['symbol']}\n"
                            f"💰 <b>Profit:</b> {pos['profit_pct']:.2f}% (${profit_dollars:.2f})\n"
                            f"📈 <b>Entry Price:</b> ${pos['entry_price']:.2f}\n"
                            f"📉 <b>Exit Price:</b> ${pos['current_price']:.2f}\n"
                            f"🔢 <b>Quantity:</b> {pos['qty']:.4f}\n"
                            f"⏰ <b>Time:</b> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}"
                        )
                        send_telegram_message(telegram_message)
                        
                    except Exception as e:
                        print(f"✗ Failed to close {pos['symbol']}: {e}")
                else:
                    print(f"  {pos['symbol']}: {pos['side'].upper()} | "
                          f"Profit: {pos['profit_pct']:.2f}% (${profit_dollars:.2f}) (below threshold)")

            if closed_symbols:
                print(f"\nClosed {len(closed_symbols)} profitable position(s)")
            else:
                print(f"\nNo positions met the {profit_threshold*100}% profit OR ${min_profit_amount} profit threshold")

            return closed_symbols
        except Exception as e:
            print(f"Error closing positions: {e}")
            return []

    def get_tradable_stocks(self) -> List[str]:
        """Fetch list of active, tradable, and shortable stocks"""
        try:
            asset_url = f"{self.base_url}/assets"
            headers = {
                "accept": "application/json",
                "APCA-API-KEY-ID": self.api_key,
                "APCA-API-SECRET-KEY": self.api_secret
            }

            response = requests.get(asset_url, headers=headers)
            response.raise_for_status()
            asset_data = response.json()

            stocks = [
                asset['symbol']
                for asset in asset_data
                if asset.get('status') == 'active'
                and asset.get('tradable') == True
                and asset.get('fractionable') ==True
                #and asset.get('shortable') == True
            ]

            print(f"Found {len(stocks)} tradable and shortable stocks")
            return stocks

        except requests.exceptions.RequestException as e:
            print(f"Error retrieving asset data: {e}")
            return []

    def get_latest_price(self, symbol: str) -> Optional[tuple]:
        """Fetch only the most recent bar data for a given stock symbol (FAST)"""
        try:
            now = datetime.now()
            req = StockBarsRequest(
                symbol_or_symbols=symbol,
                timeframe=TimeFrame(amount=TIMEFRAME_AMOUNT, unit=TIMEFRAME_UNIT),
                start=now - timedelta(hours=6),
                limit=1,
            )

            bars = self.stock_data_client.get_stock_bars(req).df

            if bars is not None and not bars.empty:
                bars = bars.reset_index()
                latest_price = bars['close'].iloc[-1]
                latest_timestamp = bars['timestamp'].iloc[-1]
                return latest_price, latest_timestamp

            return None

        except Exception as e:
            return None

    def get_stock_data(self, symbol: str, lookback_days: int = LOOKBACK_DAYS,
                       limit: int = BAR_LIMIT) -> Optional[pd.DataFrame]:
        """Fetch full historical bar data for a given stock symbol (for analysis)"""
        try:
            now = datetime.now()
            req = StockBarsRequest(
                symbol_or_symbols=symbol,
                timeframe=TimeFrame(amount=TIMEFRAME_AMOUNT, unit=TIMEFRAME_UNIT),
                start=now - timedelta(days=lookback_days),
                limit=limit,
            )

            bars = self.stock_data_client.get_stock_bars(req).df

            if bars is not None and not bars.empty:
                bars = bars.reset_index()
                return bars
            return None

        except Exception as e:
            return None

    def is_data_recent(self, timestamp, hours: int = 2) -> bool:
        """Check if timestamp is within the last N hours"""
        if timestamp is None:
            return False

        if timestamp.tzinfo is None:
            timestamp = timestamp.replace(tzinfo=None)
            now = datetime.now()
        else:
            now = datetime.now(timestamp.tzinfo)

        time_diff = now - timestamp
        return time_diff.total_seconds() <= (hours * 3600)

    def calculate_line_of_best_fit(self, df: pd.DataFrame) -> Optional[Dict]:
        """Calculate line of best fit and average distance from the line"""
        if df is None or df.empty or len(df) < 2:
            return None

        try:
            # Get close prices
            prices = df['close'].values
            x = np.arange(len(prices))

            # Calculate line of best fit (linear regression)
            # y = mx + b
            m, b = np.polyfit(x, prices, deg=1)

            # Calculate predicted values on the line
            line_values = m * x + b

            # Calculate differences (distances) from the line
            differences = prices - line_values

            # Calculate average absolute distance
            avg_distance = np.mean(np.abs(differences))

            # Get latest values
            latest_price = prices[-1]
            latest_line_value = line_values[-1]
            latest_difference = differences[-1]

            return {
                'slope': m,
                'intercept': b,
                'avg_distance': avg_distance,
                'latest_price': latest_price,
                'latest_line_value': latest_line_value,
                'latest_difference': latest_difference,
                'is_above_line': latest_difference > 0,
                'exceeds_avg_distance': np.abs(latest_difference) > avg_distance
            }
        except Exception as e:
            print(f"Error calculating line of best fit: {e}")
            return None

    def place_order(self, symbol: str, side: OrderSide, notional: float) -> bool:
        """Place a market order with specified dollar amount"""

        try:
            order_data = MarketOrderRequest(
                symbol=symbol,
                notional=notional,
                side=side,
                time_in_force=TimeInForce.DAY
            )

            order = self.trading_client.submit_order(order_data)

            # Print trade details
            direction = "SHORT" if side == OrderSide.SELL else "BUY"
            print(f"\n{'='*60}")
            print(f"✓ TRADE EXECUTED")
            print(f"Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
            print(f"Stock: {symbol}")
            print(f"Direction: {direction}")
            print(f"Amount Invested: ${notional:.2f}")
            print(f"Order ID: {order.id}")
            print(f"{'='*60}\n")

            return True
        except Exception as e:
            print(f"✗ Error placing order for {symbol}: {e}")
            return False

    def process_stock_for_trading(self, symbol: str, open_position_symbols: List[str],
                                   account_balance: float) -> bool:
        """Process a single stock and execute trade if conditions are met"""
        # Skip if stock is in open positions
        if symbol in open_position_symbols:
            return False

        # Check account balance
        if account_balance < MIN_ACCOUNT_BALANCE:
            print(f"\n⚠ Account balance (${account_balance:.2f}) below minimum (${MIN_ACCOUNT_BALANCE:.2f}). Stopping.")
            return False

        # Get latest price for quick filtering
        price_data = self.get_latest_price(symbol)
        if price_data is None:
            return False

        current_price, latest_timestamp = price_data

        # Check if data is recent
        if not self.is_data_recent(latest_timestamp, hours=MAX_DATA_AGE_HOURS):
            return False

        # Check price range
        if not (MIN_STOCK_PRICE <= current_price <= MAX_STOCK_PRICE):
            return False

        # Get full 7-day hourly data
        df = self.get_stock_data(symbol)
        if df is None or len(df) < 10:  # Need enough data points
            return False

        # Calculate line of best fit analysis
        analysis = self.calculate_line_of_best_fit(df)
        if analysis is None:
            return False

        # Trading logic: Check if latest difference exceeds average distance
        if not analysis['exceeds_avg_distance']:
            return False

        # Execute trade based on position relative to line
        trade_executed = False
        '''
        if analysis['is_above_line']:
            # Price is above the line AND exceeds average distance → SHORT
            print(f"\n🔻 {symbol}: Price ${current_price:.2f} above line of best fit "
                  f"(${analysis['latest_line_value']:.2f}) by ${analysis['latest_difference']:.2f} "
                  f"(avg: ${analysis['avg_distance']:.2f}) → SHORTING")
            trade_executed = self.place_order(symbol, OrderSide.SELL, TRADE_AMOUNT_USD)
        '''
        if not analysis['is_above_line']:
            # Price is below the line AND exceeds average distance → BUY
            print(f"\n🔺 {symbol}: Price ${current_price:.2f} below line of best fit "
                  f"(${analysis['latest_line_value']:.2f}) by ${abs(analysis['latest_difference']):.2f} "
                  f"(avg: ${analysis['avg_distance']:.2f}) → BUYING")
            trade_executed = self.place_order(symbol, OrderSide.BUY, TRADE_AMOUNT_USD)

        return trade_executed

def run_trading_algorithm():
    """Main execution function - runs every hour"""

    print(f"\n{'='*70}")
    print(f"🤖 Running Trading Algorithm at {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"{'='*70}\n")

    # Load API credentials from environment variables
    api_key = os.getenv('ALPACA_API_KEY', 'PKK0J2XLL6X9MMIXKE28')
    api_secret = os.getenv('ALPACA_API_SECRET', 'k4hm00PTXapAxjCOqfuGg8zXmdQKHprHqXK48crv')

    # Initialize trader
    trader = AlpacaPaperTrader(api_key, api_secret)

    # Get account information
    account = trader.get_account_info()
    if account is None:
        print("❌ Failed to connect to Alpaca. Check your credentials.")
        return

    account_balance = float(account.cash)

    # Step 1: Close profitable positions (but keep them in the list)
    closed_symbols = trader.close_profitable_positions(PROFIT_THRESHOLD)

    # Check if account balance is sufficient
    if account_balance < MIN_ACCOUNT_BALANCE:
        print(f"⚠ Account balance (${account_balance:.2f}) below minimum (${MIN_ACCOUNT_BALANCE:.2f}). Exiting.")
        return

    # Step 2: Get current open positions (after closing profitable ones)
    open_positions = trader.get_open_positions()
    open_position_symbols = [pos['symbol'] for pos in open_positions]

    print(f"\nCurrent open positions: {len(open_positions)}")
    if open_position_symbols:
        print(f"Symbols: {', '.join(open_position_symbols)}")

    # Step 3: Get list of tradable and shortable stocks
    stocks = trader.get_tradable_stocks()
    if not stocks:
        print("❌ No tradable stocks found.")
        return

    # Step 4: Process each stock and trade if conditions are met
    print(f"\n{'='*70}")
    print(f"Processing stocks for trading opportunities...")
    print(f"Criteria: ${MIN_STOCK_PRICE}-${MAX_STOCK_PRICE}, data < {MAX_DATA_AGE_HOURS}h old, "
          f"deviation > avg from 7-day trend")
    print(f"{'='*70}\n")

    trades_executed = 0
    stocks_checked = 0
    start_time = time.time()

    for symbol in stocks:
        # Check market timeout
        elapsed_time = time.time() - start_time
        if elapsed_time > MARKET_CHECK_TIMEOUT and trades_executed == 0 and stocks_checked > 50:
            print(f"\n⚠ No valid stocks found after {int(elapsed_time)}s.")
            print("The market appears to be closed. Ending process.")
            break

        # Process stock
        stocks_checked += 1

        # Get updated account balance
        current_account = trader.get_account_info()
        if current_account:
            account_balance = float(current_account.cash)

        # Check if balance is sufficient
        if account_balance < MIN_ACCOUNT_BALANCE:
            print(f"\n⚠ Account balance (${account_balance:.2f}) below minimum. Stopping trading.")
            break

        # Try to execute trade
        if trader.process_stock_for_trading(symbol, open_position_symbols, account_balance):
            trades_executed += 1
            # Update open positions list
            open_positions = trader.get_open_positions()
            open_position_symbols = [pos['symbol'] for pos in open_positions]

        # Progress indicator
        if stocks_checked % 100 == 0:
            print(f"  ... checked {stocks_checked} stocks, executed {trades_executed} trades "
                  f"({int(elapsed_time)}s elapsed)")

    # Final summary
    elapsed_time = time.time() - start_time
    print(f"\n{'='*70}")
    print(f"✅ TRADING SESSION COMPLETE")
    print(f"{'='*70}")
    print(f"Total stocks checked: {stocks_checked}")
    print(f"Total trades executed: {trades_executed}")
    print(f"Time elapsed: {elapsed_time:.1f}s")
    print(f"Final account balance: ${account_balance:.2f}")
    print(f"{'='*70}\n")

def signal_handler(signum, frame):
    """Handle graceful shutdown on Ctrl+C"""
    print("\n\n" + "="*70)
    print("🛑 Shutdown signal received. Stopping scheduler...")
    print("="*70 + "\n")
    sys.exit(0)

def main():
    """Initialize and start the scheduler"""
    
    # Register signal handler for graceful shutdown
    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)
    
    print("\n" + "="*70)
    print("⏰ ALPACA TRADING BOT - HOURLY SCHEDULER")
    print("="*70)
    print(f"Started at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Schedule: Every hour on the hour (e.g., 1:00, 2:00, 3:00...)")
    print(f"Press Ctrl+C to stop")
    print("="*70 + "\n")
    
    # Create scheduler
    scheduler = BlockingScheduler()
    
    # Schedule the job to run every hour at minute 0
    # This will run at 1:00, 2:00, 3:00, etc.
    scheduler.add_job(
        run_trading_algorithm,
        trigger=CronTrigger(minute=1),  # Run at minute 1 of every hour
        id='trading_job',
        name='Hourly Trading Algorithm',
        replace_existing=True
    )
    
    # Calculate and show next scheduled run
    now = datetime.now()
    next_hour = (now + timedelta(hours=1)).replace(minute=0, second=0, microsecond=0)
    if now.minute == 0 and now.second < 30:
        next_hour = now.replace(minute=0, second=0, microsecond=0)
    
    print(f"⏰ Next scheduled run: {next_hour.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"⏳ Waiting for next hour...\n")
    
    try:
        # Start the scheduler (blocks until interrupted)
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        print("\n\n" + "="*70)
        print("✅ Scheduler stopped successfully")
        print("="*70 + "\n")

if __name__ == "__main__":
    main()
