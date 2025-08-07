# Telegram Bot Setup Guide

## Prerequisites

1. **Create a Telegram Bot**
   - Message @BotFather on Telegram
   - Send `/newbot`
   - Follow the instructions to create your bot
   - Save the bot token (looks like: `123456789:ABCdefGHIjklMNOpqrSTUvwxYZ`)

2. **Get Your Chat ID**
   - Message your bot
   - Visit: `https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates`
   - Look for the `"chat":{"id":123456789}` in the response
   - Save the chat ID number

## Environment Variables

Set these environment variables before running the script:

```bash
export TELEGRAM_BOT_TOKEN="your_bot_token_here"
export TELEGRAM_CHAT_ID="your_chat_id_here"
```

Or create a `.env` file in the project directory:

```
TELEGRAM_BOT_TOKEN=your_bot_token_here
TELEGRAM_CHAT_ID=your_chat_id_here
```

## Usage

Run the Telegram sender script:

```bash
python3 telegram_sender.py
```

## Features

- ✅ Runs both `drift.py` and `kamino.py` scripts
- ✅ Captures and formats output for Telegram
- ✅ Sends formatted message with key highlights
- ✅ Saves full report to local file
- ✅ Error handling and timeout protection
- ✅ HTML formatting for better readability

## Message Format

The Telegram message includes:
- 📅 Timestamp
- 🚀 Drift Protocol Analysis (top/bottom funding rates)
- 🏦 Kamino Protocol Analysis (yields and lending/borrowing rates)
- ✅ Success/failure status for each script

## File Output

The script also saves a complete report to:
`yield_seeker_report_YYYYMMDD_HHMMSS.txt`

## Troubleshooting

1. **"Missing Telegram credentials"**
   - Check that environment variables are set correctly
   - Verify bot token and chat ID

2. **"Failed to send Telegram message"**
   - Check internet connection
   - Verify bot token is correct
   - Make sure you've messaged the bot first

3. **Script timeout**
   - Increase timeout in `run_script_and_capture_output` function
   - Check if drift.py or kamino.py are hanging

## Automation

To run this automatically, you can:

1. **Cron job** (Linux/Mac):
   ```bash
   # Run every hour
   0 * * * * cd /path/to/project && python3 telegram_sender.py
   ```

2. **Systemd timer** (Linux):
   Create a service file and timer for systemd

3. **GitHub Actions**:
   Create a workflow to run on schedule 