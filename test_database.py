
import os
import sqlite3
import tempfile
import unittest
from unittest.mock import patch
import database
from datetime import datetime, timedelta


class TestDatabase(unittest.TestCase):

    def setUp(self):

        self.temp_dir = tempfile.TemporaryDirectory()

        self.db_path = os.path.join(
            self.temp_dir.name,
            "test_monitoring.db"
        )

        self.db_patcher = patch.object(
            database,
            "DB_NAME",
            self.db_path
        )

        self.db_patcher.start()

    def tearDown(self):

        self.db_patcher.stop()
        self.temp_dir.cleanup()

    def test_database_initialization(self):

        database.initialize_database()

        self.assertTrue(os.path.exists(self.db_path))

        connection = sqlite3.connect(self.db_path)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'monitoring_history'
        """)

        table = cursor.fetchone()

        connection.close()

        self.assertIsNotNone(table)

    def test_database_initialization_is_repeatable(self):

        database.initialize_database()
        database.initialize_database()

        connection = sqlite3.connect(self.db_path)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name = 'monitoring_history'
        """)

        table = cursor.fetchone()

        connection.close()

        self.assertIsNotNone(table)
    
    def test_save_complete_monitoring_result(self):

        results = {
            "check_status": {
                "status_code": 200
            },
            "check_response_time": {
                "response_time": 0.139
            }
        }

        record_id = database.save_monitoring_result(
            "https://example.com",
            results
        )

        self.assertIsNotNone(record_id)

        connection = sqlite3.connect(self.db_path)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT url, timestamp, status_code, response_time
            FROM monitoring_history
            WHERE id = ?
        """, (record_id,))

        record = cursor.fetchone()

        connection.close()

        self.assertEqual(record[0], "https://example.com")
        self.assertTrue(record[1])
        self.assertEqual(record[2], 200)
        self.assertEqual(record[3], 0.139)


    def test_save_partial_monitoring_result(self):

        results = {
            "check_status": {
                "status_code": 200
            }
        }

        record_id = database.save_monitoring_result(
            "https://example.com",
            results
        )

        connection = sqlite3.connect(self.db_path)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT status_code, response_time
            FROM monitoring_history
            WHERE id = ?
        """, (record_id,))

        record = cursor.fetchone()

        connection.close()

        self.assertEqual(record[0], 200)
        self.assertIsNone(record[1])


    def test_save_failed_monitoring_result(self):

        results = {
            "check_status": {
                "error": "Connection timed out"
            },
            "check_response_time": {
                "error": "Connection timed out"
            }
        }

        record_id = database.save_monitoring_result(
            "https://example.com",
            results
        )

        connection = sqlite3.connect(self.db_path)

        cursor = connection.cursor()

        cursor.execute("""
            SELECT status_code, response_time
            FROM monitoring_history
            WHERE id = ?
        """, (record_id,))

        record = cursor.fetchone()

        connection.close()

        self.assertIsNone(record[0])
        self.assertIsNone(record[1])
    
    def test_retrieve_history_newest_first(self):

        url = "https://example.com"

        first_id = database.save_monitoring_result(
            url,
            {
                "check_status": {"status_code": 200},
                "check_response_time": {"response_time": 0.15}
            }
        )

        second_id = database.save_monitoring_result(
            url,
            {
                "check_status": {"status_code": 500},
                "check_response_time": {"response_time": 1.40}
            }
        )

        history = database.get_monitoring_history(url)

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["id"], second_id)
        self.assertEqual(history[1]["id"], first_id)
        self.assertEqual(history[0]["status_code"], 500)


    def test_retrieve_only_requested_url(self):

        database.save_monitoring_result(
            "https://example.com",
            {"check_status": {"status_code": 200}}
        )

        database.save_monitoring_result(
            "https://google.com",
            {"check_status": {"status_code": 200}}
        )

        history = database.get_monitoring_history(
            "https://example.com"
        )

        self.assertEqual(len(history), 1)
        self.assertEqual(
            history[0]["url"],
            "https://example.com"
        )


    def test_retrieve_history_with_limit(self):

        url = "https://example.com"

        for response_time in [0.15, 0.22, 0.35]:

            database.save_monitoring_result(
                url,
                {
                    "check_response_time": {
                        "response_time": response_time
                    }
                }
            )

        history = database.get_monitoring_history(
            url,
            limit=2
        )

        self.assertEqual(len(history), 2)
        self.assertEqual(history[0]["response_time"], 0.35)
        self.assertEqual(history[1]["response_time"], 0.22)


    def test_retrieve_empty_history(self):

        history = database.get_monitoring_history(
            "https://newwebsite.com"
        )

        self.assertEqual(history, [])
    
    def test_compare_increased_response_time(self):

        url = "https://example.com"

        for response_time in [0.15, 0.22, 0.35]:

            database.save_monitoring_result(
                url,
                {
                    "check_response_time": {
                        "response_time": response_time
                    }
                }
            )

        report = database.compare_response_times_db(url)

        self.assertEqual(report["measurements"], 3)
        self.assertEqual(report["average_response_time"], 0.24)
        self.assertEqual(report["first_response_time"], 0.15)
        self.assertEqual(report["latest_response_time"], 0.35)
        self.assertEqual(report["change"], 0.2)
        self.assertEqual(
            report["trend"],
            "Response time increased."
        )


    def test_compare_decreased_response_time(self):

        url = "https://example.com"

        for response_time in [0.35, 0.25, 0.15]:

            database.save_monitoring_result(
                url,
                {
                    "check_response_time": {
                        "response_time": response_time
                    }
                }
            )

        report = database.compare_response_times_db(url)

        self.assertEqual(report["measurements"], 3)
        self.assertEqual(report["average_response_time"], 0.25)
        self.assertEqual(
            report["trend"],
            "Response time decreased."
        )


    def test_compare_without_history(self):

        report = database.compare_response_times_db(
            "https://newwebsite.com"
        )

        self.assertEqual(report["measurements"], 0)
        self.assertIn("message", report)


    def test_compare_ignores_missing_response_times(self):

        url = "https://example.com"

        database.save_monitoring_result(
            url,
            {
                "check_status": {
                    "status_code": 200
                }
            }
        )

        database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.20
                }
            }
        )

        report = database.compare_response_times_db(url)

        self.assertEqual(report["measurements"], 1)
        self.assertEqual(report["average_response_time"], 0.20)

    
    def test_date_filter_excludes_old_records(self):

        url = "https://example.com"

        old_id = database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.5
                }
            }
        )

        database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.2
                }
            }
        )

        yesterday = (
            datetime.now().astimezone() - timedelta(days=1)
        ).isoformat(timespec="seconds")

        connection = sqlite3.connect(self.db_path)

        connection.execute(
            """
            UPDATE monitoring_history
            SET timestamp = ?
            WHERE id = ?
            """,
            (yesterday, old_id)
        )

        connection.commit()
        connection.close()

        today = datetime.now().astimezone().date().isoformat()

        history = database.get_monitoring_history(
            url,
            date_filter=today
        )

        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["response_time"], 0.2)


    def test_compare_only_today_measurements(self):

        url = "https://example.com"

        old_id = database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.9
                }
            }
        )

        database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.2
                }
            }
        )

        database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.4
                }
            }
        )

        yesterday = (
            datetime.now().astimezone() - timedelta(days=1)
        ).isoformat(timespec="seconds")

        connection = sqlite3.connect(self.db_path)

        connection.execute(
            """
            UPDATE monitoring_history
            SET timestamp = ?
            WHERE id = ?
            """,
            (yesterday, old_id)
        )

        connection.commit()
        connection.close()

        today = datetime.now().astimezone().date().isoformat()

        report = database.compare_response_times_db(
            url,
            date_filter=today
        )

        self.assertEqual(report["measurements"], 2)
        self.assertEqual(report["average_response_time"], 0.3)
        self.assertEqual(report["first_response_time"], 0.2)
        self.assertEqual(report["latest_response_time"], 0.4)


    def test_compare_todays_history(self):

        url = "https://example.com"

        database.save_monitoring_result(
            url,
            {
                "check_response_time": {
                    "response_time": 0.25
                }
            }
        )

        report = database.compare_todays_response_times_db(url)

        today = datetime.now().astimezone().date().isoformat()

        self.assertEqual(report["date"], today)
        self.assertEqual(report["measurements"], 1)
        self.assertEqual(report["average_response_time"], 0.25)


    def test_invalid_date_filter(self):

        with self.assertRaises(ValueError):

            database.get_monitoring_history(
                "https://example.com",
                date_filter="invalid-date"
            )


if __name__ == "__main__":
    unittest.main()
