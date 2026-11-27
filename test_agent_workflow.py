import sqlite3
import unittest
from unittest.mock import Mock, patch

import main


class TestAgentWorkflow(unittest.TestCase):

    def test_full_check_workflow(self):

        url = "https://example.com"

        status_result = {
            "status_code": 200,
            "message": "Website is responding successfully"
        }

        speed_result = {
            "response_time": 0.25,
            "unit": "seconds"
        }

        fake_status = Mock(return_value=status_result)
        fake_speed = Mock(return_value=speed_result)

        with patch(
            "main.detect_intent_with_llm",
            return_value="SPEED"
        ), patch.dict(
            main.tools,
            {
                "check_status": fake_status,
                "check_response_time": fake_speed
            }
        ), patch(
            "main.save_monitoring_result"
        ) as save_memory, patch(
            "main.generate_final_report"
        ) as report:

            main.run_agent(
                "check website status and speed",
                url
            )

        fake_status.assert_called_once_with(url)
        fake_speed.assert_called_once_with(url)

        self.assertEqual(
            save_memory.call_count,
            1
        )

        report.assert_called_once()


    def test_status_only_respects_user_request(self):

        url = "https://example.com"

        fake_status = Mock(return_value={
            "status_code": 500,
            "message": "Server error"
        })

        fake_speed = Mock(return_value={
            "response_time": 0.8,
            "unit": "seconds"
        })

        with patch(
            "main.detect_intent_with_llm",
            return_value="STATUS_ONLY"
        ), patch.dict(
            main.tools,
            {
                "check_status": fake_status,
                "check_response_time": fake_speed
            }
        ), patch(
            "main.save_monitoring_result"
        ), patch(
            "main.generate_final_report"
        ):

            main.run_agent(
                "check availability only",
                url
            )

        fake_status.assert_called_once_with(url)
        fake_speed.assert_not_called()


    def test_history_request_uses_sqlite_memory(self):

        url = "https://example.com"

        history_result = {
            "url": url,
            "measurements": 2,
            "average_response_time": 0.2
        }

        with patch(
            "main.detect_intent_with_llm",
            return_value="SPEED"
        ), patch(
            "main.compare_todays_response_times_db",
            return_value=history_result
        ) as history_memory, patch(
            "main.execute_plan"
        ) as execute, patch(
            "main.save_monitoring_result"
        ) as save_memory:

            main.run_agent(
                "compare today's speed with previous checks",
                url
            )

        history_memory.assert_called_once_with(url)
        execute.assert_not_called()
        save_memory.assert_not_called()

    def test_qwen_unknown_uses_python_fallback(self):

        url = "https://example.com"

        fake_status = Mock(return_value={
            "status_code": 200,
            "message": "Website is responding"
        })

        with patch(
            "main.detect_intent_with_llm",
            return_value="UNKNOWN"
        ), patch(
            "main.detect_intent",
            return_value="STATUS"
        ), patch.dict(
            main.tools,
            {"check_status": fake_status}
        ), patch(
            "main.save_monitoring_result"
        ), patch(
            "main.generate_final_report"
        ):

            main.run_agent(
                "is the site online",
                url
            )

        fake_status.assert_called_once_with(url)


    
    def test_database_save_failure_is_handled(self):

        with patch(
            "main.save_monitoring_result",
            side_effect=sqlite3.OperationalError(
                "Database is locked"
            )
        ):

            result = main.save_monitoring_safely(
                "https://example.com",
                {}
            )

        self.assertFalse(result)


    def test_historical_retrieval_failure_is_handled(self):

        with patch(
            "main.compare_response_times_db",
            side_effect=sqlite3.OperationalError(
                "Database unavailable"
            )
        ):

            result = main.retrieve_history_safely(
                "https://example.com"
            )

        self.assertTrue(result["database_error"])

        self.assertIn(
            "database error",
            result["message"]
        )


    def test_today_history_failure_is_handled(self):

        with patch(
            "main.compare_todays_response_times_db",
            side_effect=sqlite3.OperationalError(
                "Database unavailable"
            )
        ):

            result = main.retrieve_history_safely(
                "https://example.com",
                today_only=True
            )

        self.assertTrue(result["database_error"])

        self.assertIn(
            "database error",
            result["message"]
        )



if __name__ == "__main__":
    unittest.main()
