import pandas as pd
import concurrent.futures
import threading
from drift_api import analyze_drift_data, get_funding_rates, calculate_historical_apr, get_drift_spot_lending_borrowing_data_for_ticker

def main():
    """Main function to analyze Drift contract data"""
    
    print("🚀 Drift Protocol Analysis")
    print("=" * 50)
    
    # Get comprehensive analysis
    analysis = analyze_drift_data()
    
    if not analysis:
        print("❌ Failed to get analysis data")
        return
    
    # Display summary
    all_contracts = analysis['all_contracts']
    spot_contracts = analysis['spot_contracts']
    perp_contracts = analysis['perp_contracts']
    
    print(f"\n📊 Summary:")
    print(f"  Total contracts: {len(all_contracts)}")
    print(f"  SPOT contracts: {len(spot_contracts)}")
    print(f"  PERP contracts: {len(perp_contracts)}")
    
    print("\n" + "=" * 50)
    
    # Display PERP funding rate analysis
    print("📈 PERP Contracts Funding Rate Analysis")
    print("-" * 50)
    
    perp_top_10 = analysis['perp_top_10']
    perp_bottom_10 = analysis['perp_bottom_10']
    
    if not perp_top_10.empty:
        print(f"\n🏆 Top 10 Highest PERP Funding Rates (Predicted):")
        for idx, row in perp_top_10.iterrows():
            next_funding_rate_ann = row['next_funding_rate_ann%'] if pd.notna(row['next_funding_rate_ann%']) else 0
            price = row['last_price'] if pd.notna(row['last_price']) else 0
            print(f"  {row['ticker_id']}: {next_funding_rate_ann:.2f}% (Price: ${price:.2f})")
    
    if not perp_bottom_10.empty:
        print(f"\n📉 Bottom 10 Lowest PERP Funding Rates (Predicted):")
        # Reverse the order so most negative is at top
        for idx, row in perp_bottom_10.iloc[::-1].iterrows():
            next_funding_rate_ann = row['next_funding_rate_ann%'] if pd.notna(row['next_funding_rate_ann%']) else 0
            price = row['last_price'] if pd.notna(row['last_price']) else 0
            print(f"  {row['ticker_id']}: {next_funding_rate_ann:.2f}% (Price: ${price:.2f})")
    
    print("\n" + "=" * 50)
    
    # Display SPOT funding rate analysis
    print("💎 SPOT Contracts Funding Rate Analysis")
    print("-" * 50)
    
    spot_top_10 = analysis['spot_top_10']
    spot_bottom_10 = analysis['spot_bottom_10']
    
    if not spot_top_10.empty:
        print(f"\n🏆 Top 10 Highest SPOT Funding Rates (Predicted):")
        for idx, row in spot_top_10.iterrows():
            next_funding_rate_ann = row['next_funding_rate_ann%'] if pd.notna(row['next_funding_rate_ann%']) else 0
            price = row['last_price'] if pd.notna(row['last_price']) else 0
            print(f"  {row['ticker_id']}: {next_funding_rate_ann:.2f}% (Price: ${price:.2f})")
    
    if not spot_bottom_10.empty:
        print(f"\n📉 Bottom 10 Lowest SPOT Funding Rates (Predicted):")
        # Reverse the order so most negative is at top
        for idx, row in spot_bottom_10.iloc[::-1].iterrows():
            next_funding_rate_ann = row['next_funding_rate_ann%'] if pd.notna(row['next_funding_rate_ann%']) else 0
            price = row['last_price'] if pd.notna(row['last_price']) else 0
            print(f"  {row['ticker_id']}: {next_funding_rate_ann:.2f}% (Price: ${price:.2f})")
    
    print("\n" + "=" * 50)
    
    # Display detailed tables
    print("📋 Detailed Contract Tables")
    print("-" * 50)
    
    # PERP table - filtered for specific instruments
    if not perp_contracts.empty:
        # Filter for specific base currencies
        selected_currencies = ["SOL", "BTC", "ETH", "JTO", "1MBONK", "MOTHER", "KMNO", "PUMP"]
        filtered_perp = perp_contracts[perp_contracts['base_currency'].isin(selected_currencies)].copy()
        
        if not filtered_perp.empty:
            print("📊 Calculating historical funding rates for selected instruments...")
            
            # Add historical APR columns
            print("  Calculating historical funding rates...")
            for idx, row in filtered_perp.iterrows():
                ticker_id = row['ticker_id']
                
                # Get historical funding rates
                funding_rates = get_funding_rates(ticker_id)
                
                if funding_rates:
                    # Calculate historical APRs for different periods
                    apr_1d = calculate_historical_apr(funding_rates, 1)
                    apr_3d = calculate_historical_apr(funding_rates, 3)
                    apr_5d = calculate_historical_apr(funding_rates, 5)
                    apr_10d = calculate_historical_apr(funding_rates, 10)
                    apr_20d = calculate_historical_apr(funding_rates, 20)
                    
                    # Add to DataFrame
                    filtered_perp.loc[idx, 'apr_1d'] = apr_1d
                    filtered_perp.loc[idx, 'apr_3d'] = apr_3d
                    filtered_perp.loc[idx, 'apr_5d'] = apr_5d
                    filtered_perp.loc[idx, 'apr_10d'] = apr_10d
                    filtered_perp.loc[idx, 'apr_20d'] = apr_20d
                else:
                    # Set to None if no data
                    filtered_perp.loc[idx, 'apr_1d'] = None
                    filtered_perp.loc[idx, 'apr_3d'] = None
                    filtered_perp.loc[idx, 'apr_5d'] = None
                    filtered_perp.loc[idx, 'apr_10d'] = None
                    filtered_perp.loc[idx, 'apr_20d'] = None
            
            print(f"\n📊 PERP Contracts Table (Selected Instruments with Historical APRs - Predicted Rates):")
            display_columns = ['ticker_id', 'base_currency', 'last_price', 'next_funding_rate', 'next_funding_rate_ann%', 'apr_1d', 'apr_3d', 'apr_5d', 'apr_10d', 'apr_20d', 'base_volume', 'open_interest', 'open_interest_usdc']
            available_columns = [col for col in display_columns if col in filtered_perp.columns]
            
            # Format the display DataFrame with 2 decimal places for rate columns
            display_df = filtered_perp[available_columns].copy()
            
            # Add open_interest_usdc column
            if 'open_interest' in display_df.columns and 'last_price' in display_df.columns:
                display_df['open_interest_usdc'] = pd.to_numeric(display_df['open_interest'], errors='coerce') * pd.to_numeric(display_df['last_price'], errors='coerce')
            
            # Format rate columns to 2 decimal places (except next_funding_rate which gets 4)
            rate_columns = ['next_funding_rate_ann%', 'apr_1d', 'apr_3d', 'apr_5d', 'apr_10d', 'apr_20d', 'open_interest', 'open_interest_usdc']
            for col in rate_columns:
                if col in display_df.columns:
                    # Convert to numeric first, then format
                    display_df[col] = pd.to_numeric(display_df[col], errors='coerce')
                    display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}" if pd.notna(x) else "NaN")
            
            # Format next_funding_rate to 4 decimal places
            if 'next_funding_rate' in display_df.columns:
                display_df['next_funding_rate'] = pd.to_numeric(display_df['next_funding_rate'], errors='coerce')
                display_df['next_funding_rate'] = display_df['next_funding_rate'].apply(lambda x: f"{x:.4f}" if pd.notna(x) else "NaN")
            
            print(display_df.to_string(index=False))
            
            print("\n" + "=" * 50)
        else:
            print(f"\n📊 PERP Contracts Table (Selected Instruments):")
            print("No contracts found for selected currencies")
    else:
        print(f"\n📊 PERP Contracts Table (Selected Instruments):")
        print("No PERP contracts available")
    
    # SPOT Lending & Borrowing Analysis
    print("\n" + "=" * 50)
    print("🏦 Drift SPOT Lending & Borrowing Analysis")
    print("-" * 50)
    
    if not spot_contracts.empty:
        # Add USDC asset to spot_contracts
        usdc_price = None
        for idx, row in spot_contracts.iterrows():
            if row['ticker_id'] == 'USDC-1':
                usdc_price = row['last_price']
                break
        
        if usdc_price is not None:
            # Create USDC row
            usdc_row = pd.DataFrame([{
                'ticker_id': 'USDC',
                'last_price': usdc_price,
                'product_type': 'SPOT'
            }])
            spot_contracts = pd.concat([spot_contracts, usdc_row], ignore_index=True)
            print(f"📊 Added USDC asset with price ${usdc_price:.2f}")
        
        print(f"📊 Processing {len(spot_contracts)} SPOT contracts for lending/borrowing data...")
        
        lending_borrowing_results = []
        
        # Prepare data for parallel processing
        ticker_data = []
        for idx, row in spot_contracts.iterrows():
            ticker_id = row['ticker_id']
            price = row['last_price'] if pd.notna(row['last_price']) else 0
            ticker_data.append((ticker_id, price))
        
        # Process in parallel with ThreadPoolExecutor
        with concurrent.futures.ThreadPoolExecutor(max_workers=10) as executor:
            # Submit all tasks
            future_to_ticker = {
                executor.submit(get_drift_spot_lending_borrowing_data_for_ticker, ticker_id): (ticker_id, price)
                for ticker_id, price in ticker_data
            }
            
            # Collect results as they complete
            completed = 0
            total = len(ticker_data)
            
            print(f"  🚀 Starting parallel processing with {total} contracts...")
            
            for future in concurrent.futures.as_completed(future_to_ticker):
                ticker_id, price = future_to_ticker[future]
                completed += 1
                
                try:
                    lending_data = future.result()
                    
                    # Only add to results if we have some data
                    if any(lending_data[key] is not None for key in ['deposit_rate', 'borrow_rate', 'deposit_balance', 'borrow_balance']):
                        # Determine market group and clean token name based on ticker_id
                        if '-' in ticker_id:
                            parts = ticker_id.split('-')
                            # Handle special cases like PT-dSOL-30JUN25-3
                            if ticker_id.startswith('PT-') and len(parts) > 3:
                                # Remove the last number for PT assets
                                token_name = '-'.join(parts[:-1])  # PT-dSOL-30JUN25
                                market_group = parts[-1] if parts[-1].isdigit() else 'Main'
                            else:
                                # Regular case: extract number after last dash
                                if len(parts) > 1 and parts[-1].isdigit():
                                    token_name = '-'.join(parts[:-1])  # Remove the number
                                    market_group = parts[-1]
                                else:
                                    token_name = ticker_id
                                    market_group = 'Main'
                        else:
                            token_name = ticker_id
                            market_group = 'Main'
                        
                        # Get token amounts from API (these are already in token amounts, not USD)
                        total_supply_token = lending_data['deposit_balance'] or 0
                        total_borrow_token = lending_data['borrow_balance'] or 0
                        
                        # Calculate USD amounts by multiplying token amounts by price
                        total_supply_usd = total_supply_token * price if price > 0 else 0
                        total_borrow_usd = total_borrow_token * price if price > 0 else 0
                        
                        # Calculate utilization rate
                        utilization_rate = (total_borrow_token / total_supply_token * 100) if total_supply_token > 0 else 0
                        
                        lending_borrowing_results.append({
                            'token': token_name,
                            'token_address': '',  # Leave blank as requested
                            'market_group': market_group,
                            'lend_apr': lending_data['deposit_rate'],
                            'borrow_apr': lending_data['borrow_rate'],
                            'max_ltv': 0,  # Drift doesn't provide LTV in this API
                            'total_supply_usd': total_supply_usd,
                            'total_borrow_usd': total_borrow_usd,
                            'total_supply_token': total_supply_token,
                            'total_borrow_token': total_borrow_token,
                            'utilization_rate': utilization_rate,
                            'staking_yield': 0,  # Drift doesn't have staking yields
                            'price': price,
                            'platform': 'Drift'
                        })
                    
                    # Progress bar
                    progress = (completed / total) * 100
                    bar_length = 30
                    filled_length = int(bar_length * completed // total)
                    bar = '█' * filled_length + '░' * (bar_length - filled_length)
                    print(f"  {bar} {progress:.1f}% ({completed}/{total}) - {ticker_id}")
                    
                except Exception as e:
                    print(f"  ❌ Error processing {ticker_id}: {e}")
        
        if lending_borrowing_results:
            # Create DataFrame
            lending_df = pd.DataFrame(lending_borrowing_results)
            
            print(f"\n✅ Found lending/borrowing data for {len(lending_df)} SPOT contracts")
            
            # Format the display DataFrame with same columns as Kamino
            display_columns = [
                'token', 'token_address', 'market_group', 'lend_apr', 'borrow_apr', 
                'max_ltv', 'total_supply_usd', 'total_borrow_usd', 'total_supply_token', 
                'total_borrow_token', 'utilization_rate', 'staking_yield', 'price', 'platform'
            ]
            available_columns = [col for col in display_columns if col in lending_df.columns]
            
            # Format the display
            display_df = lending_df[available_columns].copy()
            
            # Format rates to 2 decimal places
            rate_columns = ['lend_apr', 'borrow_apr', 'utilization_rate', 'staking_yield']
            for col in rate_columns:
                if col in display_df.columns:
                    display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}%" if pd.notna(x) else "0.00%")
            
            # Format balances to readable format
            balance_columns = ['total_supply_usd', 'total_borrow_usd']
            for col in balance_columns:
                if col in display_df.columns:
                    display_df[col] = display_df[col].apply(lambda x: f"${x:,.0f}" if pd.notna(x) and x > 0 else "$0")
            
            # Format token amounts
            token_columns = ['total_supply_token', 'total_borrow_token']
            for col in token_columns:
                if col in display_df.columns:
                    display_df[col] = display_df[col].apply(lambda x: f"{x:,.0f}" if pd.notna(x) and x > 0 else "0")
            
            # Format price
            if 'price' in display_df.columns:
                display_df['price'] = display_df['price'].apply(lambda x: f"${x:.2f}" if pd.notna(x) else "$0")
            
            # Display the table
            print(f"\n📊 SPOT Lending & Borrowing Data (Drift Protocol):")
            print("-" * 50)
            print(display_df.to_string(index=False))
            
            # Show summary statistics
            print(f"\n📈 Summary Statistics:")
            print("-" * 30)
            
            # Average rates
            if 'lend_apr' in lending_df.columns:
                avg_lend = lending_df['lend_apr'].mean()
                print(f"Average Lend APR: {avg_lend:.2f}%")
            
            if 'borrow_apr' in lending_df.columns:
                avg_borrow = lending_df['borrow_apr'].mean()
                print(f"Average Borrow APR: {avg_borrow:.2f}%")
            
            # Total balances
            if 'total_supply_usd' in lending_df.columns:
                total_deposits = lending_df['total_supply_usd'].sum()
                print(f"Total Supply: ${total_deposits:,.0f}")
            
            if 'total_borrow_usd' in lending_df.columns:
                total_borrows = lending_df['total_borrow_usd'].sum()
                print(f"Total Borrows: ${total_borrows:,.0f}")
            
            # Market group summary
            if 'market_group' in lending_df.columns:
                print(f"\n📊 Market Group Summary:")
                market_summary = lending_df.groupby('market_group').agg({
                    'token': 'count',
                    'total_supply_usd': 'sum',
                    'total_borrow_usd': 'sum',
                    'lend_apr': 'mean',
                    'borrow_apr': 'mean'
                }).round(2)
                market_summary.columns = ['Tokens', 'Total Supply USD', 'Total Borrow USD', 'Avg Lend APR', 'Avg Borrow APR']
                print(market_summary)
            
        else:
            print("❌ No lending and borrowing data found for SPOT contracts")
    else:
        print("❌ No SPOT contracts available for lending/borrowing analysis")
    

    


if __name__ == "__main__":
    main() 