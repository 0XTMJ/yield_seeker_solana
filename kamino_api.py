# Kamino market public keys dictionary
KAMINO_MARKETS = {
    "Main market": "7u3HeHxYDLhnCoErrtycNokbQYbWGzLs6JSDqGAv5PfF",
    "Maple market": "6WEGfej9B9wjxRs6t4BYpb9iCXd8CpTpJ8fVSNzHCC5y",
    "xStocks market": "5wJeMrUYECGq41fxRESKALVcHnNX26TAWy4W98yULsua",
    "Jito market": "H6rHXmXoCQvq8Ue81MqNh7ow5ysPa1dSozwW3PU1dDH6",
    "JLP market": "DxXdAyU3kCjnyggvHmY5nAwg5cRbbmdyX3npfDMjjMek",
    "Exponent PT-SOL market": "F4Pn9mAvbUazDmWET5yYATTiyLHLaCRTWgGex4tiMXAs",
    "Marinade market": "GVDUXFwS8uvBG35RjZv6Y8S1AkV5uASiMJ9qTUKqb5PL",
    "Sanctum market": "eNLm5e5KVDX2vEcCkt75PpZ2GMfXcZES3QrFshgpVzp",
    "Solblaze market": "C7h9YnjPrDvNhe2cWWDhCu4CZEB1XTTH4RzjmsHuengV",
    "Adrena market": "CTthJu49dgPkCgu9TKQProuaQnkHsRPQV33sSJ96vxpG",
    "Fartcoin market": "4UwtBqa8DDtcWV6nWFregeMVkGdfWfiYeFxoHaR2hm9c",
    "Bonk market": "7WQeTuLsFrZsgnHW7ddFdNfhfJAViqH4mvcFZPQ5zuQ9",
    "Zeus bitcoin market": "E6Tq3XV4Dgqx1QwEUT1u4goM7794sPmb1cGvr7V4Xf6J",
    "Bitcoin Market": "GMqmFygF5iSm5nkckYU6tieggFcR42SyjkkhK5rswFRs",
    "rstSOL leverage market": "SZ8MbzSojH84K41jYGUvMJDSCTCWgemh3vanWtCx181",
    "Jto market": "9wmqLq3n3KdQBbNfwqrF3PwcLgZ9edZ7hW5TsaC3o6uj",
    "Jupiter market": "3EZEy7vBTJ8Q9PWxKwdLVULRdsvVLT51rpBG3gH1TSJ5",
    "Ethena market": "BJnbcRHqvppTyGesLzWASGKnmnF1wq9jZu6ExrjT7wvF",
    "Altcoins market": "ByYiZxp8QrdN9qbdtaAiePN8AAr3qvTPppNJDpf5DVJ5",
    "Apollo market": "3koBPZPPV4Ag4DPWCyTdAVGxzxABWw9vEZ9vX8sjbbM2"
}

import requests
import pandas as pd
from typing import Optional, Dict, List, Any
import json

# Simple functions for the two main endpoints
def get_staking_yields():
    """
    Get all staking yields from Kamino Finance API
    
    Returns:
        pd.DataFrame: DataFrame containing staking yields with columns:
        - apy: Annual Percentage Yield
        - tokenMint: Token mint address
    """
    api_url = "https://api.kamino.finance/v2/staking-yields"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        
        data = response.json()
        df = pd.DataFrame(data)
        
        # Convert apy to numeric for better analysis
        if 'apy' in df.columns:
            df['apy'] = pd.to_numeric(df['apy'], errors='coerce')
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to get staking yields: {e}")
        return pd.DataFrame()

def get_prices():
    """
    Get all prices from Kamino Finance API
    
    Returns:
        pd.DataFrame: DataFrame containing token prices with columns:
        - usdPrice: Price in USD
        - token: Token symbol (e.g., SOL, ETH)
        - mint: Token mint address
    """
    api_url = "https://api.kamino.finance/prices?env=mainnet-beta&source=scope"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        
        data = response.json()
        df = pd.DataFrame(data)
        
        # Convert usdPrice to numeric for better analysis
        if 'usdPrice' in df.columns:
            df['usdPrice'] = pd.to_numeric(df['usdPrice'], errors='coerce')
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to get prices: {e}")
        return pd.DataFrame()

def get_tokens():
    """
    Get all tokens from Kamino Finance API
    
    Returns:
        pd.DataFrame: DataFrame containing token information with columns:
        - address: Token address (mint address)
        - chainId: Chain ID
        - name: Token name
        - symbol: Token symbol
        - verified: Whether token is verified
        - decimals: Token decimals
        - holders: Number of holders
        - logoURI: Logo URL
        - tags: Token tags
        - extensions: Token extensions
        - source: Token source
    """
    api_url = "https://api.kamino.finance/tokens"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        
        data = response.json()
        df = pd.DataFrame(data)
        
        return df
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to get tokens: {e}")
        return pd.DataFrame()

def get_market_metrics(market_pubkey: str):
    """
    Get metrics for a specific market
    
    Args:
        market_pubkey (str): Market public key
        
    Returns:
        Dict: Market metrics data
    """
    api_url = f"https://api.kamino.finance/kamino-market/{market_pubkey}/reserves/metrics"
    
    try:
        response = requests.get(api_url)
        response.raise_for_status()
        
        data = response.json()
        return data
        
    except requests.exceptions.RequestException as e:
        print(f"Failed to get metrics for {market_pubkey}: {e}")
        return {"error": str(e)}

def get_all_market_metrics():
    """
    Get metrics for all available markets
    
    Returns:
        pd.DataFrame: DataFrame containing metrics for all markets
    """
    print("🔍 Getting market public keys...")
    
    # Use all known market public keys
    market_keys = list(KAMINO_MARKETS.values())
    
    print(f"\n📊 Getting metrics for {len(market_keys)} markets...")
    
    all_metrics = []
    
    for i, market_key in enumerate(market_keys):
        market_name = [k for k, v in KAMINO_MARKETS.items() if v == market_key][0]
        print(f"  Processing {i+1}/{len(market_keys)}: {market_name} ({market_key[:8]}...)")
        
        metrics = get_market_metrics(market_key)
        
        if "error" not in metrics:
            # Add market key and name to each reserve metric
            for reserve_metric in metrics:
                reserve_metric['market_pubkey'] = market_key
                reserve_metric['market_name'] = market_name
            
            all_metrics.extend(metrics)
            print(f"    ✅ Success - Found {len(metrics)} reserves")
        else:
            print(f"    ❌ Failed: {metrics['error']}")
    
    if all_metrics:
        # Convert to DataFrame
        df = pd.DataFrame(all_metrics)
        print(f"\n✅ Successfully retrieved metrics for {len(df)} reserves")
        return df
    else:
        print("❌ No market metrics retrieved")
        return pd.DataFrame()

def get_lending_borrowing_data():
    """
    Get lending and borrowing data from all Kamino markets
    
    Returns:
        pd.DataFrame: DataFrame with columns: token, market_group, lend_apr, borrow_apr
    """
    print("🏦 Getting lending and borrowing data...")
    
    # Get the market metrics from all markets
    market_metrics_df = get_all_market_metrics()
    
    if not market_metrics_df.empty:
        print(f"📊 Found {len(market_metrics_df)} reserve metrics")
        
        # Create lending/borrowing dataframe
        lending_borrowing_data = []
        
        for idx, row in market_metrics_df.iterrows():
            # Extract data
            token = row.get('liquidityToken', 'Unknown')
            liquidity_token_mint = row.get('liquidityTokenMint', '')
            borrow_apr = row.get('borrowApy', 0)
            supply_apr = row.get('supplyApy', 0)
            max_ltv = row.get('maxLtv', 0)
            total_supply_usd = row.get('totalSupplyUsd', 0)
            total_borrow_usd = row.get('totalBorrowUsd', 0)
            market_name = row.get('market_name', 'Unknown Market')
            
            # Convert APY to percentage
            borrow_apr_pct = float(borrow_apr) * 100 if borrow_apr else 0
            supply_apr_pct = float(supply_apr) * 100 if supply_apr else 0
            
            lending_borrowing_data.append({
                'token': token,
                'token_address': liquidity_token_mint,
                'market_group': market_name,
                'lend_apr': supply_apr_pct,
                'borrow_apr': borrow_apr_pct,
                'max_ltv': float(max_ltv) * 100 if max_ltv else 0,
                'total_supply_usd': float(total_supply_usd),
                'total_borrow_usd': float(total_borrow_usd),
                'utilization_rate': (float(total_borrow_usd) / float(total_supply_usd) * 100) if float(total_supply_usd) > 0 else 0
            })
        
        result_df = pd.DataFrame(lending_borrowing_data)
        
        if not result_df.empty:
            print(f"✅ Created lending/borrowing dataframe with {len(result_df)} tokens")
            return result_df
        else:
            print("❌ No valid lending/borrowing data found")
            return pd.DataFrame(columns=['token', 'market_group', 'lend_apr', 'borrow_apr'])
    
    else:
        print("❌ No market metrics found")
        return pd.DataFrame(columns=['token', 'market_group', 'lend_apr', 'borrow_apr'])

 