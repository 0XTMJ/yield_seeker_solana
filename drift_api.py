import requests
import pandas as pd
from typing import Optional, Dict, List, Any
import json
from datetime import datetime, timedelta
import time

# Simple cache for API responses
_api_cache = {}
_cache_timeout = 60  # Cache for 60 seconds

def get_drift_contracts():
    """
    Get all contracts from Drift API
    
    Returns:
        pd.DataFrame: DataFrame containing contract data with columns:
        - contract_index: Contract index
        - ticker_id: Ticker ID
        - base_currency: Base currency
        - quote_currency: Quote currency
        - last_price: Last price
        - base_volume: Base volume
        - quote_volume: Quote volume
        - high: High price
        - low: Low price
        - product_type: Product type (SPOT/PERP)
        - open_interest: Open interest
        - index_price: Index price
        - index_name: Index name
        - index_currency: Index currency
        - start_timestamp: Start timestamp
        - end_timestamp: End timestamp
        - funding_rate: Funding rate
        - next_funding_rate: Next funding rate
        - next_funding_rate_timestamp: Next funding rate timestamp
    """
    api_url = "https://data.api.drift.trade/contracts"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        
        data = response.json()
        
        if 'contracts' in data:
            df = pd.DataFrame(data['contracts'])
            
            # Convert funding rates to numeric for better analysis
            if 'funding_rate' in df.columns:
                df['funding_rate'] = pd.to_numeric(df['funding_rate'], errors='coerce')
            if 'next_funding_rate' in df.columns:
                df['next_funding_rate'] = pd.to_numeric(df['next_funding_rate'], errors='coerce')
            
            # Convert prices to numeric
            if 'last_price' in df.columns:
                df['last_price'] = pd.to_numeric(df['last_price'], errors='coerce')
            if 'index_price' in df.columns:
                df['index_price'] = pd.to_numeric(df['index_price'], errors='coerce')
            
            # Convert volumes to numeric
            if 'base_volume' in df.columns:
                df['base_volume'] = pd.to_numeric(df['base_volume'], errors='coerce')
            if 'quote_volume' in df.columns:
                df['quote_volume'] = pd.to_numeric(df['quote_volume'], errors='coerce')
            
            return df
        else:
            print("No contracts found in API response")
            return pd.DataFrame()
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to get Drift contracts: {e}")
        return pd.DataFrame()

def separate_contracts_by_type(contracts_df: pd.DataFrame):
    """
    Separate contracts into SPOT and PERP DataFrames
    
    Args:
        contracts_df (pd.DataFrame): DataFrame containing all contracts
        
    Returns:
        tuple: (spot_df, perp_df) - Two DataFrames for SPOT and PERP contracts
    """
    if contracts_df.empty:
        return pd.DataFrame(), pd.DataFrame()
    
    # Filter by product type
    spot_df = contracts_df[contracts_df['product_type'] == 'SPOT'].copy()
    perp_df = contracts_df[contracts_df['product_type'] == 'PERP'].copy()
    
    return spot_df, perp_df

def get_funding_rate_rankings(contracts_df: pd.DataFrame, product_type: str = 'PERP'):
    """
    Get top 10 and bottom 10 funding rates for a specific product type
    
    Args:
        contracts_df (pd.DataFrame): DataFrame containing contracts
        product_type (str): Product type to filter ('SPOT' or 'PERP')
        
    Returns:
        tuple: (top_10, bottom_10) - Two DataFrames with top and bottom funding rates
    """
    # Filter by product type
    filtered_df = contracts_df[contracts_df['product_type'] == product_type].copy()
    
    if filtered_df.empty:
        print(f"No {product_type} contracts found")
        return pd.DataFrame(), pd.DataFrame()
    
    # Remove contracts with no funding rate data
    funding_df = filtered_df[filtered_df['funding_rate'].notna()].copy()
    
    if funding_df.empty:
        print(f"No {product_type} contracts with funding rate data found")
        return pd.DataFrame(), pd.DataFrame()
    
    # Exclude BET contracts from analysis
    funding_df = funding_df[~funding_df['ticker_id'].str.endswith('BET', na=False)].copy()
    
    # Add annualized funding rate column
    funding_df['funding_rate_ann%'] = funding_df['funding_rate'] * 24 * 365
    if 'next_funding_rate' in funding_df.columns:
        funding_df['next_funding_rate_ann%'] = funding_df['next_funding_rate'] * 24 * 365
    
    # Sort by funding rate
    funding_df_sorted = funding_df.sort_values('funding_rate', ascending=False)
    
    # Get top 10 and bottom 10
    top_10 = funding_df_sorted.head(10)
    bottom_10 = funding_df_sorted.tail(10)
    
    return top_10, bottom_10

def analyze_drift_data():
    """
    Analyze Drift contract data and return comprehensive analysis
    
    Returns:
        dict: Dictionary containing analysis results
    """
    print("📊 Getting Drift contracts...")
    contracts_df = get_drift_contracts()
    
    if contracts_df.empty:
        print("❌ No contracts found")
        return {}
    
    print(f"✅ Found {len(contracts_df)} total contracts")
    
    # Separate by product type
    spot_df, perp_df = separate_contracts_by_type(contracts_df)
    
    # Add annualized funding rate column to both DataFrames
    if not spot_df.empty and 'funding_rate' in spot_df.columns:
        spot_df['funding_rate_ann%'] = spot_df['funding_rate'] * 24 * 365
        if 'next_funding_rate' in spot_df.columns:
            spot_df['next_funding_rate_ann%'] = spot_df['next_funding_rate'] * 24 * 365
    
    if not perp_df.empty and 'funding_rate' in perp_df.columns:
        perp_df['funding_rate_ann%'] = perp_df['funding_rate'] * 24 * 365
        if 'next_funding_rate' in perp_df.columns:
            perp_df['next_funding_rate_ann%'] = perp_df['next_funding_rate'] * 24 * 365
    
    print(f"📈 SPOT contracts: {len(spot_df)}")
    print(f"📊 PERP contracts: {len(perp_df)}")
    
    # Get funding rate rankings
    perp_top_10, perp_bottom_10 = get_funding_rate_rankings(contracts_df, 'PERP')
    spot_top_10, spot_bottom_10 = get_funding_rate_rankings(contracts_df, 'SPOT')
    
    return {
        'all_contracts': contracts_df,
        'spot_contracts': spot_df,
        'perp_contracts': perp_df,
        'perp_top_10': perp_top_10,
        'perp_bottom_10': perp_bottom_10,
        'spot_top_10': spot_top_10,
        'spot_bottom_10': spot_bottom_10
    }

def get_funding_rates(market_symbol='SOL-PERP'):
    """
    Get historical funding rates for a specific market
    
    Args:
        market_symbol (str): Market symbol (e.g., 'SOL-PERP')
        
    Returns:
        List: List of funding rate data for the last 30 days
    """
    url = f'https://data.api.drift.trade/fundingRates'
    params = {'marketName': market_symbol}

    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        return response.json()['fundingRates']
    except requests.exceptions.RequestException as e:
        print(f"Failed to get funding rates for {market_symbol}: {e}")
        return []

def calculate_historical_apr(funding_rates: List[Dict], days: int) -> Optional[float]:
    """
    Calculate annualized funding rate for a specific time period
    
    Args:
        funding_rates (List[Dict]): List of funding rate data
        days (int): Number of days to calculate for
        
    Returns:
        Optional[float]: Annualized percentage rate, or None if insufficient data
    """
    if not funding_rates:
        return None
    
    # Each funding rate is per hour, so we need 24 * days rates
    required_rates = 24 * days
    
    if len(funding_rates) < required_rates:
        return None
    
    # Take the last required_rates funding rates
    recent_rates = funding_rates[-required_rates:]
    
    total_funding_rate = 0.0
    
    for rate in recent_rates:
        try:
            # Convert funding rate to percentage
            funding_rate_pct = (float(rate['fundingRate']) / 1e9) / (float(rate['oraclePriceTwap']) / 1e6)
            total_funding_rate += funding_rate_pct
        except (KeyError, ValueError, ZeroDivisionError) as e:
            print(f"Error processing funding rate: {e}")
            continue
    
    # Convert to annualized rate
    # Sum of hourly rates * (365/days) to get annualized percentage
    annualized_rate = total_funding_rate * (365 / days) * 100
    
    return annualized_rate

def create_contract_index_mapping():
    """
    Create a dictionary mapping base_currency to contract_index and token address from contracts data
    Excludes any PERP contracts with "BET" in their ticker_id
    
    Returns:
        Dict: Dictionary with base_currency as key and (contract_index, token_address) as value
    """
    contracts_df = get_drift_contracts()
    if contracts_df.empty:
        return {}
    
    # Create mapping for PERP contracts only, excluding BET contracts
    perp_contracts = contracts_df[contracts_df['product_type'] == 'PERP']
    contract_mapping = {}
    
    for idx, row in perp_contracts.iterrows():
        base_currency = row.get('base_currency', '')
        contract_index = row.get('contract_index', '')
        ticker_id = row.get('ticker_id', '')
        
        # Skip contracts with "BET" in their ticker_id
        if 'BET' in ticker_id:
            continue
            
        if base_currency and contract_index is not None:
            # For Drift, we'll use the ticker_id as a proxy for token address
            # since Drift doesn't provide explicit token addresses in the contracts API
            token_address = ticker_id  # Using ticker_id as token identifier
            contract_mapping[base_currency] = (contract_index, token_address)
    
    return contract_mapping

def get_rate_history(market_index: int, rate_type: str = 'deposit'):
    """
    Get rate history for a specific market index
    
    Args:
        market_index (int): The market index
        rate_type (str): Type of rate (deposit, borrow, deposit_balance, borrow_balance)
        
    Returns:
        float: Most recent rate value, or 0 if no data
    """
    url = f"https://data.api.drift.trade/rateHistory"
    params = {
        'marketIndex': market_index,
        'type': rate_type
    }
    
    try:
        response = requests.get(url, params=params)
        response.raise_for_status()
        data = response.json()
        
        if data.get('success') and data.get('data'):
            # Get the most recent rate (last entry in the array)
            rate_data = data['data']
            if rate_data and len(rate_data) > 0:
                # The data is in format [timestamp, rate]
                # Sort by timestamp to ensure we get the most recent
                sorted_data = sorted(rate_data, key=lambda x: x[0])
                latest_entry = sorted_data[-1]
                latest_timestamp = latest_entry[0]
                latest_rate = latest_entry[1]
                
                # Convert timestamp to readable format for debugging (optional)
                # from datetime import datetime
                # timestamp_str = datetime.fromtimestamp(latest_timestamp / 1000).strftime('%Y-%m-%d %H:%M:%S')
                # print(f"Latest {rate_type} for market {market_index}: {latest_rate} (timestamp: {timestamp_str})")
                
                return float(latest_rate)
        
        return 0.0
    except requests.exceptions.RequestException as e:
        # Only print errors for markets that might have data (lower indices)
        if market_index < 50:
            print(f"Failed to get rate history for market {market_index}, type {rate_type}: {e}")
        return 0.0
    except (KeyError, IndexError, ValueError) as e:
        print(f"Error parsing rate data for market {market_index}, type {rate_type}: {e}")
        return 0.0

def get_spot_rate_history(ticker_id: str, rate_type: str = 'deposit'):
    """
    Get rate history for a specific SPOT ticker
    
    Args:
        ticker_id (str): The ticker ID (e.g., 'SOL')
        rate_type (str): Type of rate (deposit, borrow, deposit_balance, borrow_balance)
        
    Returns:
        float: Most recent rate value, or 0 if no data
    """
    url = f"https://data.api.drift.trade/stats/{ticker_id}/rateHistory/{rate_type}"
    
    try:
        response = requests.get(url)
        response.raise_for_status()
        data = response.json()
        
        if data.get('success') and data.get('rates'):
            # Get the most recent rate (last entry in the array)
            rates_data = data['rates']
            if rates_data and len(rates_data) > 0:
                # The data is in format [timestamp, rate]
                # Sort by timestamp to ensure we get the most recent
                sorted_data = sorted(rates_data, key=lambda x: x[0])
                latest_entry = sorted_data[-1]
                latest_timestamp = latest_entry[0]
                latest_rate = latest_entry[1]
                
                return float(latest_rate)
        
        return 0.0
    except requests.exceptions.RequestException as e:
        print(f"Failed to get rate history for {ticker_id}, type {rate_type}: {e}")
        return 0.0
    except (KeyError, IndexError, ValueError) as e:
        print(f"Error parsing rate data for {ticker_id}, type {rate_type}: {e}")
        return 0.0

def get_drift_spot_lending_borrowing_data():
    """
    Get comprehensive lending and borrowing data from Drift SPOT contracts
    
    Returns:
        pd.DataFrame: DataFrame with lending/borrowing data for all SPOT markets
    """
    print("📊 Getting Drift SPOT contracts for lending/borrowing data...")
    contracts_df = get_drift_contracts()
    
    if contracts_df.empty:
        print("❌ No contracts found")
        return pd.DataFrame()
    
    # Filter for SPOT contracts only
    spot_contracts = contracts_df[contracts_df['product_type'] == 'SPOT'].copy()
    
    if spot_contracts.empty:
        print("❌ No SPOT contracts found")
        return pd.DataFrame()
    
    print(f"✅ Found {len(spot_contracts)} SPOT contracts")
    
    results = []
    
    print(f"  Processing {len(spot_contracts)} SPOT markets...")
    for idx, row in spot_contracts.iterrows():
        ticker_id = row.get('ticker_id', '')
        base_currency = row.get('base_currency', '')
        last_price = row.get('last_price', 0)
        
        if not ticker_id or not base_currency:
            continue
        
        # Extract the base currency from ticker_id (e.g., 'SOL' from 'SOL-SPOT')
        if '-' in ticker_id:
            currency = ticker_id.split('-')[0]
        else:
            currency = ticker_id
        
        # Get deposit rate
        deposit_rate = get_spot_rate_history(currency, 'deposit')

        # Get borrow rate
        borrow_rate = get_spot_rate_history(currency, 'borrow')

        # Get deposit balance
        deposit_balance = get_spot_rate_history(currency, 'deposit_balance')

        # Get borrow balance
        borrow_balance = get_spot_rate_history(currency, 'borrow_balance')

        # Calculate utilization rate
        total_supply = deposit_balance + borrow_balance
        utilization_rate = (borrow_balance / total_supply * 100) if total_supply > 0 else 0
        
        # Calculate token amounts from USD values and prices
        total_supply_token = deposit_balance / last_price if last_price > 0 else 0
        total_borrow_token = borrow_balance / last_price if last_price > 0 else 0
        
        results.append({
            'token': base_currency,
            'token_address': ticker_id,  # Using ticker_id as token identifier
            'market_group': 'Drift Protocol SPOT',
            'lend_apr': deposit_rate * 100,  # Convert to percentage
            'borrow_apr': borrow_rate * 100,  # Convert to percentage
            'max_ltv': 0,  # Drift doesn't provide LTV in this API
            'total_supply_usd': deposit_balance,
            'total_borrow_usd': borrow_balance,
            'total_supply_token': total_supply_token,
            'total_borrow_token': total_borrow_token,
            'utilization_rate': utilization_rate,
            'staking_yield': 0,  # Drift doesn't have staking yields
            'price': last_price,
            'platform': 'Drift'
        })
    
    df = pd.DataFrame(results)
    
    return df

def get_drift_lending_borrowing_data():
    """
    Get comprehensive lending and borrowing data from Drift
    
    Returns:
        pd.DataFrame: DataFrame with lending/borrowing data for all markets
    """
    print("📊 Getting Drift contracts for rate mapping...")
    contract_mapping = create_contract_index_mapping()
    
    if not contract_mapping:
        print("❌ No contract mapping found")
        return pd.DataFrame()
    
    print(f"✅ Found {len(contract_mapping)} contract mappings")
    
    results = []
    
    print(f"  Processing {len(contract_mapping)} markets...")
    # Only process markets with lower indices (more likely to have data)
    active_markets = {k: v for k, v in contract_mapping.items() if v[0] < 50}
    print(f"  Focusing on {len(active_markets)} active markets...")
    for base_currency, (contract_index, token_address) in active_markets.items():
        # Get deposit rate
        deposit_rate = get_rate_history(contract_index, 'deposit')

        # Get borrow rate
        borrow_rate = get_rate_history(contract_index, 'borrow')

        # Get deposit balance
        deposit_balance = get_rate_history(contract_index, 'deposit_balance')

        # Get borrow balance
        borrow_balance = get_rate_history(contract_index, 'borrow_balance')

        # Calculate utilization rate
        total_supply = deposit_balance + borrow_balance
        utilization_rate = (borrow_balance / total_supply * 100) if total_supply > 0 else 0
        
        results.append({
            'token': base_currency,
            'token_address': token_address,
            'market_group': 'Drift Protocol',
            'lend_apr': deposit_rate * 100,  # Convert to percentage
            'borrow_apr': borrow_rate * 100,  # Convert to percentage
            'max_ltv': 0,  # Drift doesn't provide LTV in this API
            'total_supply_usd': deposit_balance,
            'total_borrow_usd': borrow_balance,
            'total_supply_token': 0,  # Will be calculated later if needed
            'total_borrow_token': 0,  # Will be calculated later if needed
            'utilization_rate': utilization_rate,
            'staking_yield': 0,  # Drift doesn't have staking yields
            'price': 0,  # Will be populated later if needed
            'platform': 'Drift'
        })
    
    df = pd.DataFrame(results)
    
    return df 

def get_drift_spot_lending_borrowing_data_for_ticker(ticker_id):
    """Fetch lending and borrowing data for a specific SPOT ticker from Drift API"""
    # Check cache first
    cache_key = f"lending_borrowing_{ticker_id}"
    current_time = time.time()
    
    if cache_key in _api_cache:
        cached_data, cache_time = _api_cache[cache_key]
        if current_time - cache_time < _cache_timeout:
            return cached_data
    
    try:
        # Use session for connection pooling
        session = requests.Session()
        session.headers.update({
            'User-Agent': 'Yield-Seeker/1.0',
            'Accept': 'application/json'
        })
        
        # Fetch all data concurrently
        urls = [
            f"https://data.api.drift.trade/stats/{ticker_id}/rateHistory/deposit",
            f"https://data.api.drift.trade/stats/{ticker_id}/rateHistory/borrow",
            f"https://data.api.drift.trade/stats/{ticker_id}/rateHistory/deposit_balance",
            f"https://data.api.drift.trade/stats/{ticker_id}/rateHistory/borrow_balance"
        ]
        
        # Make all requests concurrently
        responses = []
        for url in urls:
            try:
                response = session.get(url, timeout=5)  # Reduced timeout
                responses.append(response)
            except:
                responses.append(None)
        
        data = {
            'ticker_id': ticker_id,
            'deposit_rate': None,
            'borrow_rate': None,
            'deposit_balance': None,
            'borrow_balance': None
        }
        
        # Parse responses
        if len(responses) >= 4:
            # Parse deposit rates (get the latest rate)
            if responses[0] and responses[0].status_code == 200:
                deposit_data = responses[0].json()
                if deposit_data.get('success') and deposit_data.get('rates'):
                    latest_deposit = deposit_data['rates'][-1]
                    if len(latest_deposit) >= 2:
                        data['deposit_rate'] = float(latest_deposit[1]) * 100
            
            # Parse borrow rates (get the latest rate)
            if responses[1] and responses[1].status_code == 200:
                borrow_data = responses[1].json()
                if borrow_data.get('success') and borrow_data.get('rates'):
                    latest_borrow = borrow_data['rates'][-1]
                    if len(latest_borrow) >= 2:
                        data['borrow_rate'] = float(latest_borrow[1]) * 100
            
            # Parse deposit balance (get the latest balance)
            if responses[2] and responses[2].status_code == 200:
                deposit_balance_data = responses[2].json()
                if deposit_balance_data.get('success') and deposit_balance_data.get('rates'):
                    latest_deposit_balance = deposit_balance_data['rates'][-1]
                    if len(latest_deposit_balance) >= 2:
                        data['deposit_balance'] = float(latest_deposit_balance[1])
            
            # Parse borrow balance (get the latest balance)
            if responses[3] and responses[3].status_code == 200:
                borrow_balance_data = responses[3].json()
                if borrow_balance_data.get('success') and borrow_balance_data.get('rates'):
                    latest_borrow_balance = borrow_balance_data['rates'][-1]
                    if len(latest_borrow_balance) >= 2:
                        data['borrow_balance'] = float(latest_borrow_balance[1])
        
        # Cache the result
        _api_cache[cache_key] = (data, current_time)
        return data
        
    except Exception as e:
        print(f"Error fetching data for {ticker_id}: {e}")
        error_data = {
            'ticker_id': ticker_id,
            'deposit_rate': None,
            'borrow_rate': None,
            'deposit_balance': None,
            'borrow_balance': None
        }
        # Cache error result too (short timeout)
        _api_cache[cache_key] = (error_data, current_time)
        return error_data