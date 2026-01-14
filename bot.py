from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from typing import List, Dict
from config import Config
from checker import check_all_dates, check_slots
from state_manager import load_state, save_state, compare_states
from datetime import datetime


async def send_notification(application: Application, message: str) -> None:
    """
    Send a notification message to the configured chat.

    Args:
        application: Telegram application instance
        message: Message text to send
    """
    try:
        await application.bot.send_message(
            chat_id=Config.CHAT_ID,
            text=message,
            parse_mode='HTML'
        )
    except Exception as e:
        print(f"Error sending notification: {e}")


def format_availability_message(date: str, slots: List[str], status: str) -> str:
    """
    Format a notification message about slot availability.

    Args:
        date: Date string (YYYY-MM-DD)
        slots: List of time slots
        status: Either "new" or "gone"

    Returns:
        Formatted message string
    """
    if status == "new":
        # Create booking link
        booking_url = f"{Config.BOOKING_BASE_URL}?date={date}&party_size={Config.PARTY_SIZE}"

        times_str = "\n  • ".join(slots)

        message = f"""🔔 <b>NEW SLOTS AVAILABLE!</b>

📅 <b>Date:</b> {date}
⏰ <b>Available Times:</b>
  • {times_str}

👥 <b>Party Size:</b> {Config.PARTY_SIZE}
🔗 <a href="{booking_url}">Book Now</a>"""
    else:  # status == "gone"
        times_str = "\n  • ".join(slots)

        message = f"""⚠️ <b>SLOTS NO LONGER AVAILABLE</b>

📅 <b>Date:</b> {date}
❌ <b>These times are now fully booked:</b>
  • {times_str}"""

    return message


async def check_and_notify(application: Application) -> None:
    """
    Check for slot changes and send notifications.

    Args:
        application: Telegram application instance
    """
    print("\n" + "="*50)
    print("Checking for slot changes...")
    print("="*50)

    # Load previous state
    old_state, _ = load_state()

    # Check current availability
    new_state = check_all_dates()

    # Compare states
    has_changes, changes = compare_states(old_state, new_state)

    if has_changes:
        print(f"\n📢 Detected {len(changes)} change(s)!\n")

        for change in changes:
            message = format_availability_message(
                change["date"],
                change["slots"],
                change["status"]
            )
            await send_notification(application, message)

            # Log to console
            status_text = "NEW SLOTS" if change["status"] == "new" else "SLOTS GONE"
            print(f"  {change['date']}: {status_text} - {', '.join(change['slots'])}")
    else:
        print("\n✓ No changes detected.")

    # Save new state
    save_state(new_state)
    print("\n" + "="*50 + "\n")


async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /start command."""
    message = f"""👋 <b>Welcome to Rembayung Reservation Bot!</b>

I'll notify you when reservation slots become available at Rembayung.

<b>Configuration:</b>
• Party Size: {Config.PARTY_SIZE}
• Check Interval: Every {Config.CHECK_INTERVAL_MINUTES} minutes
• Days to Check: {Config.DAYS_TO_CHECK} days ahead

<b>Available Commands:</b>
/start - Show this welcome message
/status - Check current slot availability
/check_now - Force an immediate check
/help - Show available commands

I'll automatically check for slots every {Config.CHECK_INTERVAL_MINUTES} minutes and notify you of any changes!"""

    await update.message.reply_text(message, parse_mode='HTML')


async def status_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /status command."""
    await update.message.reply_text("🔍 Checking current availability...")

    state, last_checked = load_state()
    if not state:
        await update.message.reply_text("No availability data yet. Use /check_now to perform the first check.")
        return

    # Find dates with available slots
    available_dates = {date: slots for date, slots in state.items() if slots}

    if not available_dates:
        message = "📅 <b>Current Availability</b>\n\n❌ No slots available for the next 7 days."
    else:
        message = "📅 <b>Current Availability</b>\n\n✅ <b>Available Slots:</b>\n\n"
        for date, slots in sorted(available_dates.items()):
            times_str = ", ".join(slots)
            message += f"• {date}: {times_str}\n"

    # Add last checked time (convert to UTC+8)
    if last_checked:
        try:
            from datetime import datetime, timezone, timedelta
            checked_time = datetime.fromisoformat(last_checked)

            # Define UTC+8 timezone
            utc_plus_8 = timezone(timedelta(hours=8))

            # If the datetime is naive (no timezone), assume it's UTC and convert
            if checked_time.tzinfo is None:
                checked_time = checked_time.replace(tzinfo=timezone.utc).astimezone(utc_plus_8)
            else:
                # If it has timezone info, convert to UTC+8
                checked_time = checked_time.astimezone(utc_plus_8)

            time_str = checked_time.strftime("%Y-%m-%d %H:%M:%S %Z")
            message += f"\n🕒 <b>Last checked:</b> {time_str} (UTC+8)"
        except:
            message += f"\n🕒 <b>Last checked:</b> {last_checked}"
    else:
        message += "\n🕒 <b>Last checked:</b> Unknown"

    await update.message.reply_text(message, parse_mode='HTML')


async def check_now_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /check_now command."""
    await update.message.reply_text("🔄 Checking for slots now...")

    application = context.application
    await check_and_notify(application)

    await update.message.reply_text("✅ Check complete!")


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /help command."""
    message = """<b>Available Commands:</b>

/start - Show welcome message and configuration
/status - Display current slot availability
/check_now - Force an immediate slot check
/check_today - Check today's availability with detailed status
/help - Show this help message

<b>How it works:</b>
• I check for available slots every 10 minutes
• You'll get notified when new slots become available
• You'll also get notified when slots become unavailable
• State is preserved across bot restarts

<b>Configuration:</b>
• Checking {} days ahead
• Party size: {} people
• Booking link included in notifications""".format(
    Config.DAYS_TO_CHECK,
    Config.PARTY_SIZE
    )

    await update.message.reply_text(message, parse_mode='HTML')


async def check_today_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Handle the /check_today command - shows all time slots for today with availability status."""
    await update.message.reply_text("🔍 Checking today's availability...")

    # Get today's date
    today = datetime.now().strftime("%Y-%m-%d")

    # Check available slots
    available_slots = check_slots(today)

    # Create booking URL
    booking_url = f"{Config.BOOKING_BASE_URL}?date={today}&party_size={Config.PARTY_SIZE}"

    # Format the message
    message = f"📅 <b>Today's Availability - {today}</b>\n\n"
    message += f"👥 <b>Party Size:</b> {Config.PARTY_SIZE}\n"
    message += f"🔗 <a href=\"{booking_url}\">Book Here</a>\n\n"

    if available_slots:
        message += f"✅ <b>Available Slots ({len(available_slots)}):</b>\n"
        for slot in available_slots:
            message += f"  • {slot}\n"
    else:
        message += "❌ <b>No slots available</b>\n"

    message += "\n💡 <i>Use /check_now to refresh this data</i>"

    await update.message.reply_text(message, parse_mode='HTML')


def setup_bot():
    """
    Create and configure the Telegram bot application.

    Returns:
        Configured Application instance
    """
    # Create application
    application = Application.builder().token(Config.BOT_TOKEN).build()

    # Register command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("check_now", check_now_command))
    application.add_handler(CommandHandler("check_today", check_today_command))
    application.add_handler(CommandHandler("help", help_command))

    return application
