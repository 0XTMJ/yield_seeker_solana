import subprocess
import requests
import json
from datetime import datetime
import os
from typing import Optional

class TelegramSender:
    def __init__(self, bot_token: str, chat_id: str):
        """
        Initialize Telegram sender
        
        Args:
            bot_token (str): Telegram bot token
            chat_id (str): Telegram chat ID to send messages to
        """
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
    
    def send_message(self, text: str, parse_mode: str = "HTML") -> bool:
        """
        Send a message to Telegram
        
        Args:
            text (str): Message text
            parse_mode (str): Parse mode (HTML or Markdown)
            
        Returns:
            bool: True if successful, False otherwise
        """
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": self.chat_id,
            "text": text,
            "parse_mode": parse_mode
        }
        
        try:
            response = requests.post(url, data=data)
            response.raise_for_status()
            return True
        except requests.exceptions.RequestException as e:
            print(f"Failed to send Telegram message: {e}")
            return False
    
    def send_file(self, file_path: str, caption: str = "") -> bool:
        """
        Send a file to Telegram
        
        Args:
            file_path (str): Path to file to send
            caption (str): Caption for the file
            
        Returns:
            bool: True if successful, False otherwise
        """
        url = f"{self.base_url}/sendDocument"
        
        try:
            with open(file_path, 'rb') as file:
                files = {'document': file}
                data = {
                    "chat_id": self.chat_id,
                    "caption": caption
                }
                response = requests.post(url, data=data, files=files)
                response.raise_for_status()
                return True
        except (requests.exceptions.RequestException, FileNotFoundError) as e:
            print(f"Failed to send file to Telegram: {e}")
            return False

def run_script_and_capture_output(script_name: str) -> tuple[str, bool]:
    """
    Run a Python script and capture its output
    
    Args:
        script_name (str): Name of the script to run
        
    Returns:
        tuple: (output_text, success_status)
    """
    try:
        result = subprocess.run(
            ['python3', script_name],
            capture_output=True,
            text=True,
            timeout=300  # 5 minute timeout
        )
        
        if result.returncode == 0:
            return result.stdout, True
        else:
            error_msg = f"Script {script_name} failed with return code {result.returncode}\n"
            error_msg += f"Error output: {result.stderr}"
            return error_msg, False
            
    except subprocess.TimeoutExpired:
        return f"Script {script_name} timed out after 5 minutes", False
    except Exception as e:
        return f"Failed to run script {script_name}: {str(e)}", False

def format_message_for_telegram(drift_output: str, kamino_output: str, drift_success: bool, kamino_success: bool) -> str:
    """
    Format the combined output for Telegram
    
    Args:
        drift_output (str): Output from drift.py
        kamino_output (str): Output from kamino.py
        drift_success (bool): Whether drift.py ran successfully
        kamino_success (bool): Whether kamino.py ran successfully
        
    Returns:
        str: Formatted message for Telegram
    """
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    message = f"🤖 <b>Yield Seeker Report</b>\n"
    message += f"📅 <b>{timestamp}</b>\n\n"
    
    # Drift section
    message += "🚀 <b>DRIFT PROTOCOL ANALYSIS</b>\n"
    message += "=" * 40 + "\n"
    
    if drift_success:
        # Extract key information from drift output
        lines = drift_output.split('\n')
        relevant_lines = []
        
        for line in lines:
            if any(keyword in line for keyword in [
                'Top 10 Highest PERP Funding Rates',
                'Bottom 10 Lowest PERP Funding Rates',
                'KMNO-PERP:', 'PUMP-PERP:', 'IO-PERP:', 'ZEX-PERP:',
                'FWOG-PERP:', 'BERA-PERP:', 'MICHI-PERP:', 'IP-PERP:'
            ]):
                relevant_lines.append(line.strip())
        
        if relevant_lines:
            message += '\n'.join(relevant_lines[:30])  # Limit to first 30 relevant lines
        else:
            message += "✅ Drift analysis completed successfully\n"
    else:
        message += f"❌ Drift analysis failed:\n{drift_output[:500]}...\n"
    
    message += "\n\n"
    
    # Kamino section
    message += "🏦 <b>KAMINO PROTOCOL ANALYSIS</b>\n"
    message += "=" * 40 + "\n"
    
    if kamino_success:
        # Extract key information from kamino output
        lines = kamino_output.split('\n')
        relevant_lines = []
        
        for line in lines:
            if any(keyword in line for keyword in [
                'Top 10 Highest Yields',
                'Top 10 Highest Lending APRs',
                'Top 10 Highest Borrowing APRs',
                'Market Summary',
                '✅', '❌', '📊', '🏆', '📉'
            ]):
                relevant_lines.append(line.strip())
        
        if relevant_lines:
            message += '\n'.join(relevant_lines[:30])  # Limit to first 30 relevant lines
        else:
            message += "✅ Kamino analysis completed successfully\n"
    else:
        message += f"❌ Kamino analysis failed:\n{kamino_output[:500]}...\n"
    
    message += "\n\n"
    message += "🔗 <i>Generated by Yield Seeker Bot</i>"
    
    return message

def main():
    """Main function to run scripts and send Telegram messages"""
    
    # Get Telegram credentials from environment variables
    bot_token = os.getenv('TELEGRAM_BOT_TOKEN')
    chat_id = os.getenv('TELEGRAM_CHAT_ID')
    
    if not bot_token or not chat_id:
        print("❌ Missing Telegram credentials!")
        print("Please set the following environment variables:")
        print("  - TELEGRAM_BOT_TOKEN: Your Telegram bot token")
        print("  - TELEGRAM_CHAT_ID: Your Telegram chat ID")
        return
    
    print("🤖 Starting Yield Seeker Telegram Bot...")
    
    # Initialize Telegram sender
    telegram = TelegramSender(bot_token, chat_id)
    
    # Run drift.py script
    print("📊 Running Drift analysis...")
    drift_output, drift_success = run_script_and_capture_output('drift.py')
    
    # Run kamino.py script
    print("🏦 Running Kamino analysis...")
    kamino_output, kamino_success = run_script_and_capture_output('kamino.py')
    
    # Format message for Telegram
    message = format_message_for_telegram(drift_output, kamino_output, drift_success, kamino_success)
    
    # Send to Telegram
    print("📤 Sending to Telegram...")
    if telegram.send_message(message):
        print("✅ Message sent successfully!")
    else:
        print("❌ Failed to send message to Telegram")
    
    # Also save to file for backup
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"yield_seeker_report_{timestamp}.txt"
    
    with open(filename, 'w') as f:
        f.write("=" * 50 + "\n")
        f.write("DRIFT ANALYSIS\n")
        f.write("=" * 50 + "\n")
        f.write(drift_output)
        f.write("\n\n")
        f.write("=" * 50 + "\n")
        f.write("KAMINO ANALYSIS\n")
        f.write("=" * 50 + "\n")
        f.write(kamino_output)
    
    print(f"💾 Report saved to {filename}")

if __name__ == "__main__":
    main() 