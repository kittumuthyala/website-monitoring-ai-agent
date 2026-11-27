import json
from pathlib import Path
from datetime import datetime


HISTORY_FILE = Path("monitoring_history.json")


def save_history(url, results):

    record = {
        "url": url,
        "timestamp": datetime.now().isoformat(timespec="seconds"),
        "status_code": None,
        "response_time": None
    }

    # Extract website status
    status_result = results.get("check_status", {})

    if "error" not in status_result:
        record["status_code"] = status_result.get("status_code")

    # Extract response time
    time_result = results.get("check_response_time", {})

    if "error" not in time_result:
        record["response_time"] = time_result.get("response_time")

    # Read existing history
    if HISTORY_FILE.exists():

        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            try:
                history = json.load(file)
            except json.JSONDecodeError:
                history = []

    else:
        history = []

    # Add new record
    history.append(record)

    # Save updated history
    with open(HISTORY_FILE, "w", encoding="utf-8") as file:
        json.dump(history, file, indent=4)

    print("\nMonitoring history saved successfully!")


def load_history():

    if not HISTORY_FILE.exists():
        return []

    try:
        with open(HISTORY_FILE, "r", encoding="utf-8") as file:
            history = json.load(file)

        if isinstance(history, list):
            return history

        return []

    except json.JSONDecodeError:
        return []


def compare_response_times(url):

    history = load_history()

    # Keep records for the requested URL only
    website_records = [
        record for record in history
        if record.get("url") == url
    ]

    # Ignore records without a valid response time
    valid_records = [
        record for record in website_records
        if isinstance(record.get("response_time"), (int, float))
    ]

    if not valid_records:
        return {
            "message": "No response-time measurements available."
        }

    # Sort records by timestamp
    valid_records.sort(key=lambda record: record["timestamp"])

    times = [
        record["response_time"] for record in valid_records
    ]

    average = sum(times) / len(times)
    latest = times[-1]

    if latest > average:
    	average_comparison = "Latest response time is above average."
    elif latest < average:
        average_comparison = "Latest response time is below average."
    else:
        average_comparison = "Latest response time equals the average."

    if len(times) < 2:
        trend = "Not enough measurements to identify a trend."
        change = None

    else:
        change = times[-1] - times[0]

        if change > 0:
            trend = "Response time increased."
        elif change < 0:
            trend = "Response time decreased."
        else:
            trend = "Response time remained unchanged."

    return {
        "url": url,
        "measurements": len(times),
        "average_response_time": round(average, 3),
        "first_response_time": times[0],
        "latest_response_time": times[-1],
        "change": round(change, 3) if change is not None else None,
        "trend": trend,
        "average_comparison": average_comparison
    }