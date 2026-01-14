import asyncio
import signal
import sys
from telegram.ext import Application, CommandHandler
from apscheduler.schedulers.background import BackgroundScheduler
from config import Config
from bot import check_and_notify, start_command, status_command, check_now_command, check_today_command, help_command


def main():
    """Main entry point for the bot."""
    print("="*50)
    print("🤖 Rembayung Reservation Bot")
    print("="*50)

    # Validate configuration
    try:
        Config.validate()
        print("✓ Configuration loaded successfully")
    except ValueError as e:
        print(f"❌ Configuration error: {e}")
        sys.exit(1)

    # Build application
    application = Application.builder().token(Config.BOT_TOKEN).build()

    # Register handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("status", status_command))
    application.add_handler(CommandHandler("check_now", check_now_command))
    application.add_handler(CommandHandler("check_today", check_today_command))
    application.add_handler(CommandHandler("help", help_command))

    print("✓ Bot initialized")

    # Setup scheduler (background scheduler runs in separate thread)
    scheduler = BackgroundScheduler()

    # Create an async wrapper for the check function
    def check_wrapper():
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        try:
            loop.run_until_complete(check_and_notify(application))
        finally:
            # Don't close the loop - let it be garbage collected
            pass

    scheduler.add_job(
        check_wrapper,
        'interval',
        minutes=Config.CHECK_INTERVAL_MINUTES,
        id='check_slots'
    )
    scheduler.start()
    print(f"✓ Scheduler started (checking every {Config.CHECK_INTERVAL_MINUTES} minutes)")

    print("\n" + "="*50)
    print("Bot is running! Press Ctrl+C to stop.")
    print("="*50 + "\n")

    # Perform initial check using the same wrapper as scheduler
    print("Performing initial check...")
    check_wrapper()
    print()

    # Signal handler for graceful shutdown
    def signal_handler(signum, frame):
        print("\n\nShutting down gracefully...")
        scheduler.shutdown()
        sys.exit(0)

    signal.signal(signal.SIGINT, signal_handler)
    signal.signal(signal.SIGTERM, signal_handler)

    # Start bot (blocking - runs in main thread)
    try:
        application.run_polling(drop_pending_updates=True)
    except KeyboardInterrupt:
        print("\n\nShutting down gracefully...")
        scheduler.shutdown()
        sys.exit(0)



if __name__ == "__main__":
    main()
