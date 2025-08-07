# Kamino Finance API Functions

This project contains comprehensive functions to interact with the [Kamino Finance API](https://github.com/Kamino-Finance/kamino-api-docs).

## 📁 Files Overview

### 1. `kamino_api.py` - General API Client
Complete API client with functions for all documented endpoints.

**Key Functions:**
- `KaminoAPI()` - Main API client class
- `get_staking_yields()` - Get staking yields v2
- `get_median_staking_yields()` - Get median staking yields
- `get_limo_trades()` - Get Limo trading data
- `get_limo_transactions()` - Get bulk Limo transactions (requires auth)
- `test_connection()` - Test API connectivity

### 2. `kamino_prices.py` - Comprehensive Price Data
Explores all possible endpoints for price-related data.

**Key Functions:**
- `KaminoPrices()` - Price data client
- `get_all_prices()` - Explore all endpoints for price data
- `get_staking_prices()` - Get staking yields as price data
- `get_trade_prices()` - Get trade prices from Limo
- `get_comprehensive_prices()` - Get all available price data

### 3. `kamino_prices_simple.py` - Simple Price Functions ⭐
**The main file you requested** - focused functions to get all prices from Kamino.

**Key Functions:**
- `get_kamino_prices()` - Get all token prices
- `get_token_price_by_symbol(symbol)` - Get price by token symbol
- `get_token_price_by_mint(mint_address)` - Get price by mint address
- `get_top_tokens_by_price(limit)` - Get top tokens by price
- `get_price_summary()` - Get price statistics
- `display_prices()` - Display formatted price data

## 🚀 Quick Start

### Get All Prices (Main Function)
```python
from kamino_prices_simple import get_kamino_prices

# Get all prices
prices_df = get_kamino_prices()
print(f"Found {len(prices_df)} token prices")
```

### Get Specific Token Price
```python
from kamino_prices_simple import get_token_price_by_symbol

# Get SOL price
sol_price = get_token_price_by_symbol('SOL')
print(f"SOL price: ${sol_price:,.2f}")
```

### Display Formatted Prices
```python
from kamino_prices_simple import display_prices

# Show all prices with summary
display_prices()
```

## 📊 Available Data

Based on the API exploration, here's what's available:

### ✅ Working Endpoints
- `/prices` - **281 token prices** (usdPrice, token, mint)
- `/v2/staking-yields` - 31 staking yields
- `/v2/staking-yields/median` - 31 median yields
- `/limo/trades` - 500 recent trades
- `/tokens` - 4066 token metadata
- `/strategies` - 5581 strategy data

### ❌ Non-working Endpoints
- `/v1/prices` - 404 Not Found
- `/v2/prices` - 404 Not Found
- `/markets` - 404 Not Found
- `/whirlpools` - 404 Not Found

## 💰 Price Data Structure

The `/prices` endpoint returns:
```json
{
  "usdPrice": "177.2613928",
  "token": "SOL",
  "mint": "So11111111111111111111111111111111111111112"
}
```

## 📈 Example Output

```
📊 Kamino Finance Token Prices (281 tokens)
============================================================

🏆 Top 10 Tokens by Price:
  zenBTC: $  117,896.73
    xBTC: $  117,732.99
   cbBTC: $  117,727.18
     BTC: $  117,596.37
    TBTC: $  117,596.37
    wBTC: $  117,521.43
  SolBTC: $  117,521.43
    zBTC: $  117,512.04
  wfragBTC: $  116,737.53
   21BTC: $  116,713.81

📈 Price Summary:
  Total tokens: 215
  Average price: $5549.70
  Median price: $0.63
  Price range: $0.00 - $117896.73
```

## 🔧 Installation

The required libraries are already installed:
```bash
pip3 install requests pandas
```

## 🎯 Main Function for Prices

The function you requested to "get all prices from Kamino" is:

```python
def get_kamino_prices() -> pd.DataFrame:
    """
    Get all prices from Kamino Finance API
    
    Returns:
        pd.DataFrame: DataFrame containing token prices with columns:
        - usdPrice: Price in USD
        - token: Token symbol (e.g., SOL, ETH)
        - mint: Token mint address
    """
```

This function successfully retrieves **281 token prices** from the Kamino Finance API.

## 📝 Usage Examples

```python
# Import the main function
from kamino_prices_simple import get_kamino_prices, get_token_price_by_symbol

# Get all prices
prices = get_kamino_prices()

# Get specific token price
sol_price = get_token_price_by_symbol('SOL')  # Returns ~$177.26
eth_price = get_token_price_by_symbol('ETH')  # Returns ~$3770.98

# Display formatted output
from kamino_prices_simple import display_prices
display_prices()
``` 