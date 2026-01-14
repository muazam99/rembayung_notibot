# Rembayung Reservation Notification Bot

A Telegram bot that monitors restaurant reservation availability at Rembayung and sends notifications when slots become available or unavailable.

## Features

- 🔍 Automatically checks reservation slots every 10 minutes
- 🔔 Sends notifications when new slots become available
- ⚠️ Alerts when slots become fully booked
- 📅 Monitors availability for the next 7 days
- 💳 Configurable party size
- 🔗 Includes direct booking links in notifications
- 💾 Persistent state tracking across bot restarts
- 🎮 Interactive commands for manual checks and status updates

## Prerequisites

- Python 3.8 or higher
- Telegram Bot Token from [@BotFather](https://t.me/botfather)
- Your Telegram Chat ID

## Installation

1. **Clone or download this repository**

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Create configuration file:**
   - Copy `.env.template` to `.env`:
     ```bash
     cp .env.template .env
     ```

4. **Configure your bot:**
   - Edit the `.env` file with your settings:
     ```env
     BOT_TOKEN=your_bot_token_here
     CHAT_ID=your_chat_id_here
     PARTY_SIZE=3
     API_BASE_URL=https://letsumai.com/widget/api/v2/slots
     BOOKING_BASE_URL=https://reservation.umai.io/en/widget/rembayung
     CHECK_INTERVAL_MINUTES=10
     DAYS_TO_CHECK=7
     ```

### Getting Your Telegram Bot Token

1. Open Telegram and search for [@BotFather](https://t.me/botfather)
2. Send `/newbot` command
3. Follow the instructions to name your bot
4. Copy the bot token provided by BotFather
5. Paste it into your `.env` file as `BOT_TOKEN`

### Getting Your Chat ID

1. Start a conversation with your bot in Telegram
2. Send any message to your bot
3. Visit this URL in your browser:
   ```
   https://api.telegram.org/bot<YOUR_BOT_TOKEN>/getUpdates
   ```
   Replace `<YOUR_BOT_TOKEN>` with your actual bot token
4. Look for `"chat":{"id":123456789}` in the response
5. Copy that number and paste it into your `.env` file as `CHAT_ID`

## Usage

### Starting the Bot

Run the bot:
```bash
python main.py
```

The bot will:
1. Validate configuration
2. Perform an initial slot check
3. Send notifications if there are any changes
4. Start monitoring every 10 minutes
5. Run until you stop it with Ctrl+C

### Bot Commands

- `/start` - Show welcome message and current configuration
- `/status` - Display cached slot availability (from last check, no API call)
- `/check_now` - Force an immediate check for slot changes (makes live API calls and sends notifications for changes)
- `/check_today` - Check today's availability with detailed status (shows all time slots for today)
- `/help` - Show available commands and usage information

#### Command Differences

**`/status` vs `/check_now`:**
- `/status` shows the **last known availability** from cached state - fast, no API calls
- `/check_now` makes **live API checks** for all dates, detects changes, and sends notifications

**Use `/status` when:**
- You just want to quickly see what's available
- You don't need real-time data
- You want to avoid making API calls

**Use `/check_now` when:**
- You want to force an immediate refresh
- You suspect availability has changed
- You want to get notified of any changes

**Use `/check_today` when:**
- You only care about today's availability
- You want detailed time slot information for today
- You need a quick booking link for today

### Setting Up Bot Commands (BotFather)

To make your bot commands appear in Telegram's menu, you need to set them up via BotFather:

1. Open Telegram and chat with [@BotFather](https://t.me/botfather)
2. Send `/setcommands`
3. Select your bot from the list
4. Copy and paste the commands below:

```
start - Show welcome message and configuration
status - Display cached slot availability (from last check)
check_now - Force an immediate check for slot changes (live API)
check_today - Check today's availability with detailed status
help - Show available commands and usage information
```

5. Send the message and you should see "Success! Commands updated."

After this, users will see a menu of commands when they type `/` in your bot!

### Notification Examples

**When new slots become available:**
```
🔔 NEW SLOTS AVAILABLE!

📅 Date: 2026-01-17
⏰ Available Times:
  • 11:00
  • 11:15
  • 11:30

👥 Party Size: 3
🔗 Book Now: https://reservation.umai.io/en/widget/rembayung?date=2026-01-17&party_size=3
```

**When slots become unavailable:**
```
⚠️ SLOTS NO LONGER AVAILABLE

📅 Date: 2026-01-17
❌ These times are now fully booked:
  • 11:00
  • 11:15
```

## Configuration Options

| Option | Description | Default |
|--------|-------------|---------|
| `BOT_TOKEN` | Your Telegram bot token from BotFather | *Required* |
| `CHAT_ID` | Your Telegram chat ID | *Required* |
| `PARTY_SIZE` | Number of people for reservation | `3` |
| `API_BASE_URL` | API endpoint for checking slots | `https://letsumai.com/widget/api/v2/slots` |
| `BOOKING_BASE_URL` | Base URL for booking reservations | `https://reservation.umai.io/en/widget/rembayung` |
| `CHECK_INTERVAL_MINUTES` | How often to check for new slots | `10` |
| `DAYS_TO_CHECK` | Number of days ahead to monitor | `7` |

## Project Structure

```
rembayung_notibot/
├── main.py              # Bot entry point and scheduler
├── bot.py               # Telegram bot interface and commands
├── checker.py           # API integration and slot checking logic
├── state_manager.py     # State persistence and change detection
├── config.py            # Configuration management
├── requirements.txt     # Python dependencies
├── .env.template        # Configuration template
├── .env                 # Your configuration (not in git)
├── .gitignore          # Git ignore rules
├── slots_state.json    # Persistent state storage (auto-generated)
└── README.md           # This file
```

## How It Works

1. **Initialization**: Bot loads configuration and previous state
2. **Initial Check**: Performs an immediate check of all dates
3. **Comparison**: Compares current availability with previous state
4. **Notifications**: Sends alerts for any changes detected
5. **State Update**: Saves current state for next comparison
6. **Scheduled Checks**: Repeats every 10 minutes automatically

## Troubleshooting

### Bot not sending messages

1. Verify your `CHAT_ID` is correct
2. Make sure you've started a conversation with the bot
3. Try sending `/start` to the bot
4. Check console output for error messages

### "Configuration error" on startup

- Ensure `.env` file exists
- Verify all required fields are set (BOT_TOKEN, CHAT_ID)
- Check there are no extra spaces or quotes

### API errors

- Verify `API_BASE_URL` is correct
- Check your internet connection
- The API may be temporarily unavailable

### Import errors

- Make sure you've installed dependencies: `pip install -r requirements.txt`
- Verify you're using Python 3.8 or higher: `python --version`

## Development

### Running in Development Mode

The bot outputs detailed logs to the console, including:
- Configuration status
- API requests and responses
- State changes
- Notification confirmations

### State File

The `slots_state.json` file stores the last known availability state. This file:
- Is automatically created on first run
- Persists across bot restarts
- Can be deleted to reset the bot's memory
- Should NOT be edited manually

## License

This project is open source and available for personal use.

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review console logs for error messages
3. Verify your configuration in `.env`

---

**Enjoy automated reservation monitoring! 🎉**
