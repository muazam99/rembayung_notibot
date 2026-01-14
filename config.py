import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


class Config:
    """Configuration class for the bot."""

    BOT_TOKEN = os.getenv("BOT_TOKEN")
    CHAT_ID = os.getenv("CHAT_ID")

    PARTY_SIZE = int(os.getenv("PARTY_SIZE", 3))
    API_BASE_URL = os.getenv("API_BASE_URL", "https://letsumai.com/widget/api/v2/slots")
    BOOKING_BASE_URL = os.getenv("BOOKING_BASE_URL", "https://reservation.umai.io/en/widget/rembayung")
    VENUE_API_KEY = os.getenv("VENUE_API_KEY")

    CHECK_INTERVAL_MINUTES = int(os.getenv("CHECK_INTERVAL_MINUTES", 10))
    DAYS_TO_CHECK = int(os.getenv("DAYS_TO_CHECK", 7))

    # Use /app/data for state file in Docker, otherwise local directory
    STATE_DIR = os.getenv("STATE_DIR", ".")
    STATE_FILE = os.path.join(STATE_DIR, "slots_state.json")

    # API Headers
    API_HEADERS = {
        "authority": "letsumai.com",
        "accept": "application/json",
        "accept-language": "en-GB,en-US;q=0.9,en;q=0.8,ms;q=0.7,id;q=0.6",
        "origin": "https://reservation.umai.io",
        "referer": "https://reservation.umai.io/",
        "sec-ch-ua": '"Chromium";v="122", "Not(A:Brand";v="24", "Google Chrome";v="122"',
        "sec-ch-ua-mobile": "?0",
        "sec-ch-ua-platform": '"Windows"',
        "sec-fetch-dest": "empty",
        "sec-fetch-mode": "cors",
        "sec-fetch-site": "cross-site",
        "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36",
    }

    @classmethod
    def get_headers(cls):
        """Get API headers with venue API key."""
        headers = cls.API_HEADERS.copy()
        if cls.VENUE_API_KEY:
            headers["venue-api-key"] = cls.VENUE_API_KEY
        return headers

    @classmethod
    def validate(cls):
        """Validate that required configuration is present."""
        if not cls.BOT_TOKEN:
            raise ValueError("BOT_TOKEN is required. Please set it in .env file.")
        if not cls.CHAT_ID:
            raise ValueError("CHAT_ID is required. Please set it in .env file.")
        if not cls.VENUE_API_KEY:
            raise ValueError("VENUE_API_KEY is required. Please set it in .env file.")
        return True
