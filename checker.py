import requests
from datetime import datetime, timedelta
from typing import Dict, List
from config import Config


def check_slots(date: str) -> List[str]:
    """
    Check available slots for a specific date.

    Args:
        date: Date string in format YYYY-MM-DD

    Returns:
        List of available time slots (e.g., ["11:00", "11:15"])
    """
    params = {
        "party_size": Config.PARTY_SIZE,
        "date": date
    }

    headers = Config.get_headers()

    try:
        response = requests.get(Config.API_BASE_URL, params=params, headers=headers, timeout=10)
        response.raise_for_status()
        data = response.json()
        return parse_available_slots(data)
    except requests.RequestException as e:
        print(f"Error checking slots for {date}: {e}")
        return []


def check_all_dates() -> Dict[str, List[str]]:
    """
    Check available slots for the next N days.

    Returns:
        Dictionary mapping dates to lists of available time slots
        e.g., {"2026-01-17": ["11:00", "11:15"], "2026-01-18": []}
    """
    results = {}
    today = datetime.now().date()

    for i in range(Config.DAYS_TO_CHECK):
        check_date = today + timedelta(days=i)
        date_str = check_date.strftime("%Y-%m-%d")
        slots = check_slots(date_str)
        results[date_str] = slots

        if slots:
            print(f"✓ {date_str}: Found {len(slots)} available slots")
        else:
            print(f"  {date_str}: No slots available")

    return results


def parse_available_slots(response_data: List[Dict]) -> List[str]:
    """
    Parse API response to extract available time slots.

    Args:
        response_data: JSON response from API

    Returns:
        List of available time slots sorted by time
    """
    available_slots = set()

    for session in response_data:
        # Skip if no slots available
        if session.get("no_slots") or session.get("no_availability"):
            continue

        pacings = session.get("pacings", [])
        if not pacings:
            continue

        # Find the date-specific pacing or default pacing
        date_specific_pacing = None
        default_pacing = None

        for pacing in pacings:
            if pacing.get("type") == "by_date" and pacing.get("date"):
                date_specific_pacing = pacing
            elif pacing.get("type") == "by_hour" or pacing.get("date") is None:
                default_pacing = pacing

        # Use date-specific if available, otherwise use default
        active_pacing = date_specific_pacing if date_specific_pacing else default_pacing

        if not active_pacing:
            continue

        # Extract available time slots from rules
        rules = active_pacing.get("rules", [])
        for rule in rules:
            # A slot is available if online=true AND is_enabled=true
            if rule.get("online") and rule.get("is_enabled"):
                time_slot = rule.get("time")
                if time_slot:
                    available_slots.add(time_slot)

    # Return sorted list of time slots
    return sorted(list(available_slots))
