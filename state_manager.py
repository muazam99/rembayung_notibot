import json
import os
from typing import Dict, List, Tuple, Optional
from datetime import datetime
from config import Config


STATE_FILE = Config.STATE_FILE


def load_state() -> Tuple[Dict[str, List[str]], Optional[str]]:
    """
    Load previous state from file.

    Returns:
        Tuple of (dictionary mapping dates to lists of available slots, last_check_timestamp)
    """
    if not os.path.exists(STATE_FILE):
        return {}, None

    try:
        with open(STATE_FILE, 'r') as f:
            data = json.load(f)
            # Return state and timestamp (if exists)
            timestamp = data.pop("_last_checked", None)
            return data, timestamp
    except (json.JSONDecodeError, IOError) as e:
        print(f"Error loading state file: {e}")
        return {}, None


def save_state(state: Dict[str, List[str]]) -> None:
    """
    Save current state to file.

    Args:
        state: Dictionary mapping dates to lists of available slots
    """
    try:
        # Add timestamp to state
        state_with_timestamp = state.copy()
        state_with_timestamp["_last_checked"] = datetime.now().isoformat()

        with open(STATE_FILE, 'w') as f:
            json.dump(state_with_timestamp, f, indent=2)
    except IOError as e:
        print(f"Error saving state file: {e}")


def compare_states(
    old_state: Dict[str, List[str]],
    new_state: Dict[str, List[str]]
) -> Tuple[bool, List[Dict]]:
    """
    Compare old and new states to detect changes.

    Args:
        old_state: Previous availability state
        new_state: Current availability state

    Returns:
        Tuple of (changes_detected, notifications_list)
        notifications_list contains dicts with:
        - date: str
        - slots: List[str]
        - status: "new" or "gone"
    """
    changes = []
    all_dates = set(old_state.keys()) | set(new_state.keys())

    for date in all_dates:
        old_slots = set(old_state.get(date, []))
        new_slots = set(new_state.get(date, []))

        # Detect new available slots (unavailable -> available)
        new_available = new_slots - old_slots
        if new_available:
            changes.append({
                "date": date,
                "slots": sorted(list(new_available)),
                "status": "new"
            })

        # Detect slots that became unavailable (available -> unavailable)
        gone = old_slots - new_slots
        if gone:
            changes.append({
                "date": date,
                "slots": sorted(list(gone)),
                "status": "gone"
            })

    return (len(changes) > 0, changes)
