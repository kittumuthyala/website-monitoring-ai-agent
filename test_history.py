import json
import unittest
from unittest.mock import patch
from pathlib import Path

from history import save_history


class TestHistory(unittest.TestCase):

    def test_save_history(self):

        test_file = Path("test_history.json")

        results = {
            "check_status": {
                "status_code": 200
            },
            "check_response_time": {
                "response_time": 0.5
            }
        }

        try:
            with patch("history.HISTORY_FILE", test_file):

                save_history(
                    "https://example.com",
                    results
                )

                with open(test_file, "r", encoding="utf-8") as file:
                    history = json.load(file)

                self.assertEqual(len(history), 1)
                self.assertEqual(history[0]["url"], "https://example.com")
                self.assertEqual(history[0]["status_code"], 200)
                self.assertEqual(history[0]["response_time"], 0.5)

        finally:
            if test_file.exists():
                test_file.unlink()


if __name__ == "__main__":
    unittest.main(verbosity=2)