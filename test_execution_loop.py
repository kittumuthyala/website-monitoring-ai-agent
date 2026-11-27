import unittest
from unittest.mock import Mock, patch
import main


class TestExecutionLoop(unittest.TestCase):

    def setUp(self):

        self.plan = {
            "steps": [
                {
                    "step": 1,
                    "task": "Check website HTTP status",
                    "tool": "check_status"
                }
            ]
        }

    def test_success_without_retry(self):

        fake_tool = Mock(return_value={
            "status_code": 200,
            "message": "Website is responding"
        })

        with patch.dict(
            main.tools,
            {"check_status": fake_tool}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_tool.call_count, 1)
        self.assertEqual(
            results["check_status"]["status_code"],
            200
        )

    def test_retry_once_then_success(self):

        fake_tool = Mock(side_effect=[
            {"error": "Temporary connection failure"},
            {
                "status_code": 200,
                "message": "Website is responding"
            }
        ])

        with patch.dict(
            main.tools,
            {"check_status": fake_tool}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_tool.call_count, 2)
        self.assertEqual(
            results["check_status"]["status_code"],
            200
        )

    def test_stop_after_second_failure(self):

        fake_tool = Mock(side_effect=[
            {"error": "Temporary connection failure"},
            {"error": "Connection timed out"}
        ])

        with patch.dict(
            main.tools,
            {"check_status": fake_tool}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_tool.call_count, 2)
        self.assertIn(
            "error",
            results["check_status"]
        )

    def test_http_error_is_valid_observation(self):

        fake_tool = Mock(return_value={
            "status_code": 404,
            "error": "HTTP 404"
        })

        with patch.dict(
            main.tools,
            {"check_status": fake_tool}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_tool.call_count, 1)
        self.assertEqual(
            results["check_status"]["status_code"],
            404
        )

    def test_exception_is_retried(self):

        fake_tool = Mock(side_effect=[
            TimeoutError("Request timed out"),
            {
                "status_code": 200,
                "message": "Website is responding"
            }
        ])

        with patch.dict(
            main.tools,
            {"check_status": fake_tool}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_tool.call_count, 2)
        self.assertEqual(
            results["check_status"]["status_code"],
            200
        )
    
    def test_server_error_adds_response_time_check(self):

        fake_status = Mock(return_value={
            "status_code": 500,
            "message": "Server error"
        })

        fake_speed = Mock(return_value={
            "response_time": 0.8,
            "unit": "seconds"
        })

        test_plan = {
            "steps": [
                {
                    "step": 1,
                    "task": "Check website status",
                    "tool": "check_status"
                }
            ]
        }

        with patch.dict(
            main.tools,
            {
                "check_status": fake_status,
                "check_response_time": fake_speed
            }
        ):

            results = main.execute_plan(
                test_plan,
                "https://example.com"
            )

        self.assertEqual(fake_status.call_count, 1)
        self.assertEqual(fake_speed.call_count, 1)

        self.assertIn("check_status", results)
        self.assertIn("check_response_time", results)


    def test_slow_response_adds_status_check(self):

        fake_speed = Mock(return_value={
            "response_time": 4.5,
            "unit": "seconds"
        })

        fake_status = Mock(return_value={
            "status_code": 200,
            "message": "Website is responding"
        })

        test_plan = {
            "steps": [
                {
                    "step": 1,
                    "task": "Measure response time",
                    "tool": "check_response_time"
                }
            ]
        }

        with patch.dict(
            main.tools,
            {
                "check_response_time": fake_speed,
                "check_status": fake_status
            }
        ):

            results = main.execute_plan(
                test_plan,
                "https://example.com"
            )

        self.assertEqual(fake_speed.call_count, 1)
        self.assertEqual(fake_status.call_count, 1)

        self.assertIn("check_response_time", results)
        self.assertIn("check_status", results)


    def test_status_only_does_not_add_speed_check(self):

        fake_status = Mock(return_value={
            "status_code": 500,
            "message": "Server error"
        })

        fake_speed = Mock(return_value={
            "response_time": 0.8,
            "unit": "seconds"
        })

        test_plan = {
            "intent": "STATUS_ONLY",
            "steps": [
                {
                    "step": 1,
                    "task": "Check website status",
                    "tool": "check_status"
                }
            ]
        }

        with patch.dict(
            main.tools,
            {
                "check_status": fake_status,
                "check_response_time": fake_speed
            }
        ):

            results = main.execute_plan(
                test_plan,
                "https://example.com"
            )

        self.assertEqual(fake_status.call_count, 1)
        self.assertEqual(fake_speed.call_count, 0)
        self.assertIn("check_status", results)

    
    def test_invalid_status_code_is_retried(self):

        fake_status = Mock(side_effect=[
            {"status_code": "SUCCESS"},
            {
                "status_code": 200,
                "message": "Website is responding"
            }
        ])

        with patch.dict(
            main.tools,
            {"check_status": fake_status}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_status.call_count, 2)
        self.assertEqual(
            results["check_status"]["status_code"],
            200
        )


    def test_negative_response_time_is_retried(self):

        fake_speed = Mock(side_effect=[
            {"response_time": -0.5},
            {"response_time": 0.5, "unit": "seconds"}
        ])

        speed_plan = {
            "steps": [
                {
                    "step": 1,
                    "task": "Measure response time",
                    "tool": "check_response_time"
                }
            ]
        }

        with patch.dict(
            main.tools,
            {"check_response_time": fake_speed}
        ):
            results = main.execute_plan(
                speed_plan,
                "https://example.com"
            )

        self.assertEqual(fake_speed.call_count, 2)
        self.assertEqual(
            results["check_response_time"]["response_time"],
            0.5
        )


    def test_non_dictionary_result_is_retried(self):

        fake_status = Mock(side_effect=[
            None,
            {
                "status_code": 200,
                "message": "Website is responding"
            }
        ])

        with patch.dict(
            main.tools,
            {"check_status": fake_status}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_status.call_count, 2)
        self.assertEqual(
            results["check_status"]["status_code"],
            200
        )


    def test_missing_status_code_stops_after_retry(self):

        fake_status = Mock(return_value={
            "message": "No HTTP status returned"
        })

        with patch.dict(
            main.tools,
            {"check_status": fake_status}
        ):
            results = main.execute_plan(
                self.plan,
                "https://example.com"
            )

        self.assertEqual(fake_status.call_count, 2)
        self.assertNotIn(
            "status_code",
            results["check_status"]
        )



if __name__ == "__main__":
    unittest.main()