import sqlite3
from datetime import datetime

DB_NAME = "monitoring.db"


def initialize_database():

    connection = sqlite3.connect(DB_NAME)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS monitoring_history (

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                url TEXT NOT NULL,

                timestamp TEXT NOT NULL,

                status_code INTEGER,

                response_time REAL

            )
        """)

        connection.execute("""
            CREATE INDEX IF NOT EXISTS
            idx_monitoring_history_url
            ON monitoring_history(url)
        """)

        connection.commit()

    finally:
        connection.close()

    print("Database initialized successfully.")



def save_monitoring_result(url, results):

    # Extract website status
    status_result = results.get("check_status") or {}

    status_code = status_result.get("status_code")

    if type(status_code) is not int:
        status_code = None

    # Extract response time
    time_result = results.get("check_response_time") or {}

    response_time = time_result.get("response_time")

    if (
        isinstance(response_time, bool)
        or not isinstance(response_time, (int, float))
        or response_time < 0
    ):
        response_time = None

    # Generate timestamp
    timestamp = datetime.now().astimezone().isoformat(
        timespec="seconds"
    )

    # Ensure database and table exist
    initialize_database()

    connection = sqlite3.connect(DB_NAME)

    try:

        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO monitoring_history (
                url,
                timestamp,
                status_code,
                response_time
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                url,
                timestamp,
                status_code,
                response_time
            )
        )

        connection.commit()

        record_id = cursor.lastrowid

    finally:
        connection.close()

    print("Monitoring result saved to SQLite.")

    return record_id



def get_monitoring_history(url, limit=10, date_filter=None):

    if (
        isinstance(limit, bool)
        or not isinstance(limit, int)
        or limit <= 0
    ):
        raise ValueError("Limit must be a positive integer.")

    # Validate date format when a date is supplied
    if date_filter is not None:
        try:
            datetime.strptime(date_filter, "%Y-%m-%d")
        except (TypeError, ValueError):
            raise ValueError(
                "Date must use YYYY-MM-DD format."
            )

    initialize_database()

    connection = sqlite3.connect(DB_NAME)

    try:
        cursor = connection.cursor()

        if date_filter is None:

            cursor.execute(
                """
                SELECT id, url, timestamp, status_code, response_time
                FROM monitoring_history
                WHERE url = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (url, limit)
            )

        else:

            cursor.execute(
                """
                SELECT id, url, timestamp, status_code, response_time
                FROM monitoring_history
                WHERE url = ?
                AND substr(timestamp, 1, 10) = ?
                ORDER BY id DESC
                LIMIT ?
                """,
                (url, date_filter, limit)
            )

        rows = cursor.fetchall()

        history = []

        for row in rows:
            history.append({
                "id": row[0],
                "url": row[1],
                "timestamp": row[2],
                "status_code": row[3],
                "response_time": row[4]
            })

        return history

    finally:
        connection.close()



def compare_response_times_db(
    url,
    limit=1000,
    date_filter=None
):

    history = get_monitoring_history(
        url,
        limit,
        date_filter
    )

    # Convert newest-first records into chronological order
    history.reverse()

    measurements = []

    for record in history:

        response_time = record["response_time"]

        if (
            isinstance(response_time, bool)
            or not isinstance(response_time, (int, float))
            or response_time < 0
        ):
            continue

        measurements.append(response_time)

    if not measurements:
        return {
            "url": url,
            "measurements": 0,
            "message": "No response-time measurements available."
        }

    average_time = round(
        sum(measurements) / len(measurements),
        3
    )

    first_time = measurements[0]
    latest_time = measurements[-1]

    change = round(latest_time - first_time, 3)

    if change > 0:
        trend = "Response time increased."

    elif change < 0:
        trend = "Response time decreased."

    else:
        trend = "Response time remained stable."

    if latest_time > average_time:
        average_comparison = (
            "Latest response time is above average."
        )

    elif latest_time < average_time:
        average_comparison = (
            "Latest response time is below average."
        )

    else:
        average_comparison = (
            "Latest response time is equal to average."
        )

    return {
        "url": url,
        "measurements": len(measurements),
        "average_response_time": average_time,
        "first_response_time": first_time,
        "latest_response_time": latest_time,
        "change": change,
        "trend": trend,
        "average_comparison": average_comparison
    }



def compare_todays_response_times_db(url):

    today = datetime.now().astimezone().date().isoformat()

    report = compare_response_times_db(
        url,
        date_filter=today
    )

    report["date"] = today

    return report



if __name__ == "__main__":

    initialize_database()
