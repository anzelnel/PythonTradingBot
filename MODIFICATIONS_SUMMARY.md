# Trading Script Modifications Summary

## File Created
- **New file**: `ai_alpaca_paper_modified.py`
- **Original file**: `ai_alpaca_paper.py` (from user upload)

## Key Changes Implemented

### 1. Configuration Updates
- ✅ Changed `MIN_STOCK_PRICE` from $5.0 to **$3.0**
- ✅ Changed `MAX_STOCK_PRICE` from $15.0 to **$20.0**
- ✅ Added `PROFIT_THRESHOLD = 0.02` (2% profit threshold)
- ✅ Added `MIN_ACCOUNT_BALANCE = 20.0` (stop trading if below $20)
- ✅ Added `TRADE_AMOUNT_USD = 100.0` (amount to invest per trade)
- ✅ Increased `BAR_LIMIT` to 168 (7 days × 24 hours for hourly data)

### 2. New Functions Added

#### `get_open_positions()` 
- Retrieves all current open positions
- Calculates profit percentage for each position (handles both long and short)
- Returns list of position dictionaries with symbol, qty, side, prices, and profit%

#### `close_profitable_positions(profit_threshold=0.02)`
- Checks all open positions
- Closes positions with profit ≥ 2%
- **Does NOT remove from list** - returns closed symbols for tracking
- Prints detailed information about each closed position

#### `calculate_line_of_best_fit(df)`
- Takes 7 days of hourly price data
- Calculates linear regression (line of best fit)
- Computes difference between each price point and the line
- Calculates average absolute distance from the line
- Returns analysis dictionary with:
  - Latest price position (above/below line)
  - Latest difference from line
  - Whether it exceeds average distance

#### `place_order(symbol, side, notional)`
- Places market order with specified dollar amount
- Prints detailed trade information:
  - ✓ Time of trade
  - ✓ Stock name
  - ✓ Direction (BUY/SHORT)
  - ✓ Amount invested ($)
  - ✓ Order ID

#### `process_stock_for_trading(symbol, open_position_symbols, account_balance)`
- Comprehensive stock processing function that checks:
  1. ✅ Stock NOT in open positions list
  2. ✅ Stock is shortable (from asset list)
  3. ✅ Latest data < 2 hours old
  4. ✅ Price between $3-$20
  5. ✅ No open trade on the stock currently
  6. ✅ Account balance ≥ $20
- Gets 7 days of hourly data
- Calculates line of best fit and average distance
- **Trading Logic**:
  - If latest price **ABOVE** line AND difference > avg distance → **SHORT**
  - If latest price **BELOW** line AND difference > avg distance → **BUY**
- Executes trade and prints details

### 3. Main Function Logic Updated

The main execution flow now:

1. **Get account info** and check balance ≥ $20
2. **Close profitable positions** (≥2% profit) but keep in list
3. **Get current open positions** (after closing)
4. **Get tradable & shortable stocks** from Alpaca
5. **Process each stock**:
   - Skip if in open positions
   - Skip if not shortable
   - Skip if data > 2 hours old
   - Skip if price not in $3-$20 range
   - Skip if already has open trade
   - Get 7-day hourly data
   - Calculate line of best fit
   - Check if deviation > average
   - Execute trade if conditions met
   - Print trade details
6. **Stop conditions**:
   - Market is closed (no recent data after timeout)
   - Account balance < $20
7. **Final summary** with statistics

### 4. Enhanced Output

The script now provides:
- Account balance and cash available
- Detailed position closing information
- Progress indicators during stock processing
- Trade execution details (time, symbol, direction, amount)
- Real-time updates on stocks checked and trades executed
- Final session summary

## Usage

```bash
# Set environment variables (recommended)
export ALPACA_API_KEY="your_key_here"
export ALPACA_API_SECRET="your_secret_here"

# Run the script
python ai_alpaca_paper_modified.py
```

Or the script will use the hardcoded credentials if environment variables are not set.

## Configuration Options

You can adjust these constants at the top of the file:
- `MIN_STOCK_PRICE`: Minimum stock price ($3)
- `MAX_STOCK_PRICE`: Maximum stock price ($20)
- `MAX_DATA_AGE_HOURS`: Maximum age of stock data (2 hours)
- `PROFIT_THRESHOLD`: Profit threshold for closing positions (2%)
- `MIN_ACCOUNT_BALANCE`: Minimum balance to continue trading ($20)
- `TRADE_AMOUNT_USD`: Dollar amount to invest per trade ($100)
- `LOOKBACK_DAYS`: Days of historical data to analyze (7)
- `MARKET_CHECK_TIMEOUT`: Timeout for market check (120 seconds)

## Important Notes

1. **Paper Trading**: This script uses Alpaca's paper trading API
2. **Line of Best Fit**: Uses linear regression (numpy.polyfit) on 7 days of hourly data
3. **Shorting**: The script can SHORT stocks when price is above the trend line
4. **Risk Management**: Stops trading when account balance falls below $20
5. **Market Hours**: Automatically detects when market is closed
6. **Position Tracking**: Prevents opening duplicate positions on the same stock

## Dependencies

All required dependencies should already be installed. If not:
```bash
pip install alpaca-py pandas numpy requests
```
