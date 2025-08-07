import pandas as pd
from drift_api import get_drift_lending_borrowing_data

def main():
    """Main function to analyze Drift lending and borrowing data"""
    
    print("🏦 Drift Lending & Borrowing Analysis")
    print("=" * 50)
    
    # Get lending and borrowing data
    lending_borrowing_df = get_drift_lending_borrowing_data()
    
    if not lending_borrowing_df.empty:
        print(f"\n✅ Found {len(lending_borrowing_df)} markets with lending/borrowing data")
        
        # Display the comprehensive table
        print(f"\n📊 Drift Lending & Borrowing Rates:")
        print("-" * 50)
        
        # Format the display
        display_df = lending_borrowing_df.copy()
        
        # Format rates to 2 decimal places
        rate_columns = ['lending_rate_pct', 'borrow_rate_pct', 'utilization_rate']
        for col in rate_columns:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: f"{x:.2f}%" if pd.notna(x) else "0.00%")
        
        # Format balances to readable format
        balance_columns = ['deposit_balance', 'borrow_balance']
        for col in balance_columns:
            if col in display_df.columns:
                display_df[col] = display_df[col].apply(lambda x: f"${x:,.0f}" if pd.notna(x) and x > 0 else "$0")
        
        # Select and display columns
        display_columns = ['base_currency', 'lending_rate_pct', 'borrow_rate_pct', 'deposit_balance', 'borrow_balance', 'utilization_rate']
        available_columns = [col for col in display_columns if col in display_df.columns]
        
        print(display_df[available_columns].to_string(index=False))
        
        # Show summary statistics
        print(f"\n📈 Summary Statistics:")
        print("-" * 30)
        
        # Average rates
        if 'lending_rate_pct' in lending_borrowing_df.columns:
            avg_lending = lending_borrowing_df['lending_rate_pct'].mean()
            print(f"Average Lending Rate: {avg_lending:.2f}%")
        
        if 'borrow_rate_pct' in lending_borrowing_df.columns:
            avg_borrow = lending_borrowing_df['borrow_rate_pct'].mean()
            print(f"Average Borrow Rate: {avg_borrow:.2f}%")
        
        # Total balances
        if 'deposit_balance' in lending_borrowing_df.columns:
            total_deposits = lending_borrowing_df['deposit_balance'].sum()
            print(f"Total Deposits: ${total_deposits:,.0f}")
        
        if 'borrow_balance' in lending_borrowing_df.columns:
            total_borrows = lending_borrowing_df['borrow_balance'].sum()
            print(f"Total Borrows: ${total_borrows:,.0f}")
        
        # Top lending rates
        print(f"\n🏆 Top 5 Highest Lending Rates:")
        top_lending = lending_borrowing_df.nlargest(5, 'lending_rate_pct')[['base_currency', 'lending_rate_pct', 'deposit_balance', 'utilization_rate']]
        for idx, row in top_lending.iterrows():
            utilization = f"{row['utilization_rate']:.1f}%" if pd.notna(row['utilization_rate']) else "0.0%"
            print(f"  {row['base_currency']}: {row['lending_rate_pct']:.2f}% (Deposits: ${row['deposit_balance']:,.0f}, Utilization: {utilization})")
        
        # Top borrowing rates
        print(f"\n💰 Top 5 Highest Borrowing Rates:")
        top_borrowing = lending_borrowing_df.nlargest(5, 'borrow_rate_pct')[['base_currency', 'borrow_rate_pct', 'borrow_balance', 'utilization_rate']]
        for idx, row in top_borrowing.iterrows():
            utilization = f"{row['utilization_rate']:.1f}%" if pd.notna(row['utilization_rate']) else "0.0%"
            print(f"  {row['base_currency']}: {row['borrow_rate_pct']:.2f}% (Borrows: ${row['borrow_balance']:,.0f}, Utilization: {utilization})")
        
        # Cheapest borrowing rates
        print(f"\n💸 Top 5 Cheapest Borrowing Rates:")
        cheapest_borrowing = lending_borrowing_df.nsmallest(5, 'borrow_rate_pct')[['base_currency', 'borrow_rate_pct', 'borrow_balance', 'utilization_rate']]
        for idx, row in cheapest_borrowing.iterrows():
            utilization = f"{row['utilization_rate']:.1f}%" if pd.notna(row['utilization_rate']) else "0.0%"
            print(f"  {row['base_currency']}: {row['borrow_rate_pct']:.2f}% (Borrows: ${row['borrow_balance']:,.0f}, Utilization: {utilization})")
        
    else:
        print("❌ No lending and borrowing data found")

if __name__ == "__main__":
    main() 