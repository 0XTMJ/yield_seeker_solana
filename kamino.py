import pandas as pd
from kamino_api import get_staking_yields, get_prices, get_tokens, get_lending_borrowing_data

# Get staking yields
print("📊 Getting staking yields...")
staking_df = get_staking_yields()
if not staking_df.empty:
    print(f"Found {len(staking_df)} staking yields")
    print(staking_df.head())
else:
    print("No staking yields found")

print("\n" + "="*50 + "\n")

# Get tokens
print("🪙 Getting tokens...")
tokens_df = get_tokens()
if not tokens_df.empty:
    print(f"Found {len(tokens_df)} tokens")
    print(tokens_df.head())
else:
    print("No tokens found")

print("\n" + "="*50 + "\n")

# Match staking yields with token information
if not staking_df.empty and not tokens_df.empty:
    print("🔗 Matching staking yields with token information...")
    
    # Merge staking_df with tokens_df on tokenMint = address
    merged_df = staking_df.merge(
        tokens_df[['address', 'name', 'symbol', 'verified', 'decimals', 'logoURI']], 
        left_on='tokenMint', 
        right_on='address', 
        how='left'
    )
    
    # Add a new column for token name/symbol
    merged_df['token_info'] = merged_df['symbol'].fillna('Unknown') + ' (' + merged_df['name'].fillna('Unknown') + ')'
    
    print(f"Successfully matched {len(merged_df)} staking yields with token information")
    print("\n📈 Staking Yields with Token Information:")
    print(merged_df[['apy', 'tokenMint', 'token_info', 'verified', 'decimals']].head(10))
    
    # Show summary statistics
    print(f"\n📊 Summary:")
    print(f"  Total staking yields: {len(staking_df)}")
    print(f"  Successfully matched: {len(merged_df[merged_df['symbol'].notna()])}")
    print(f"  Unmatched: {len(merged_df[merged_df['symbol'].isna()])}")
    
    # Show complete staking yields list sorted by APY (highest to lowest)
    print(f"\n📈 Staking Yields (Complete List - Highest to Lowest):")
    sorted_yields = merged_df.sort_values('apy', ascending=False)[['apy', 'token_info', 'verified']]
    for idx, row in sorted_yields.iterrows():
        verified_status = "✅" if row['verified'] else "❌"
        apy_percentage = row['apy'] * 100
        print(f"  {verified_status} {apy_percentage:.2f}% - {row['token_info']}")

print("\n" + "="*50 + "\n")

# Get lending/borrowing data
print("🏦 Getting lending and borrowing data...")
lending_borrowing_df = get_lending_borrowing_data()
if not lending_borrowing_df.empty:
    print(f"Found {len(lending_borrowing_df)} lending/borrowing markets")
    
    # Get prices data
    prices_df = get_prices()
    
    # Create price mapping
    price_map = {}
    if not prices_df.empty:
        for idx, row in prices_df.iterrows():
            token = row.get('token', '')
            price = row.get('usdPrice', 0)
            if token and price:
                price_map[token] = price
    
    # Create staking yield mapping from merged_df using tokenMint
    staking_yield_map = {}
    if not merged_df.empty:
        for idx, row in merged_df.iterrows():
            token_mint = row['tokenMint']  # Use the actual mint address
            staking_apy = row['apy'] * 100  # Convert to percentage
            staking_yield_map[token_mint] = staking_apy
    
    # Add new columns to lending_borrowing_df
    # Note: token_address is already populated from the API via liquidityTokenMint
    lending_borrowing_df['staking_yield'] = lending_borrowing_df['token_address'].map(staking_yield_map).fillna(0)
    lending_borrowing_df['price'] = lending_borrowing_df['token'].map(price_map)
    lending_borrowing_df['platform'] = 'Kamino'
    
    # Calculate token amounts from USD values and prices
    lending_borrowing_df['total_supply_token'] = lending_borrowing_df.apply(
        lambda row: row['total_supply_usd'] / row['price'] if row['price'] and row['price'] > 0 else 0, axis=1
    )
    lending_borrowing_df['total_borrow_token'] = lending_borrowing_df.apply(
        lambda row: row['total_borrow_usd'] / row['price'] if row['price'] and row['price'] > 0 else 0, axis=1
    )
    
    print("\n📊 Complete Lending/Borrowing Data:")
    display_columns = [
        'token', 'token_address', 'market_group', 'lend_apr', 'borrow_apr', 
        'max_ltv', 'total_supply_usd', 'total_borrow_usd', 'total_supply_token', 
        'total_borrow_token', 'utilization_rate', 'staking_yield', 'price', 'platform'
    ]
    available_columns = [col for col in display_columns if col in lending_borrowing_df.columns]
    print(lending_borrowing_df[available_columns].to_string(index=False))
    
    # Show summary statistics
    print(f"\n📈 Market Summary:")
    market_summary = lending_borrowing_df.groupby('market_group').agg({
        'token': 'count',
        'total_supply_usd': 'sum',
        'total_borrow_usd': 'sum',
        'lend_apr': 'mean',
        'borrow_apr': 'mean'
    }).round(2)
    market_summary.columns = ['Tokens', 'Total Supply USD', 'Total Borrow USD', 'Avg Lend APR', 'Avg Borrow APR']
    print(market_summary)
    
    # Calculate combined rates (staking yield + lending/borrowing rates)
    print(f"\n🎯 Combined Rates Analysis (Staking Yield + Lending/Borrowing):")
    
    # Create a mapping of token mint to staking yield
    staking_yield_map = {}
    for idx, row in merged_df.iterrows():
        token_mint = row['tokenMint']
        staking_apy = row['apy'] * 100  # Convert to percentage
        staking_yield_map[token_mint] = staking_apy
    
    # Add staking yields to lending/borrowing data
    # Create a mapping from token name to staking yield
    token_to_staking_map = {}
    for idx, row in merged_df.iterrows():
        token_name = row['token_info'].split(' (')[0]  # Extract token name from token_info
        staking_apy = row['apy'] * 100  # Convert to percentage
        token_to_staking_map[token_name] = staking_apy
    
    # Add staking yields to lending/borrowing data
    lending_borrowing_df['staking_apy'] = lending_borrowing_df['token'].map(token_to_staking_map)
    lending_borrowing_df['combined_lend_rate'] = lending_borrowing_df['lend_apr'] + lending_borrowing_df['staking_apy'].fillna(0)
    lending_borrowing_df['combined_borrow_rate'] = lending_borrowing_df['borrow_apr'] + lending_borrowing_df['staking_apy'].fillna(0)  # Changed to add staking yield
    

    

    
else:
    print("No lending/borrowing data found")

print("\n" + "="*50 + "\n")

# Get prices
print("💰 Getting token prices...")
prices_df = get_prices()
if not prices_df.empty:
    print(f"Found {len(prices_df)} token prices")
    print(prices_df)
else:
    print("No prices found")
