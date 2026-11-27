import unittest
from analyzer import generate_health_summary


class TestHealthSummary(unittest.TestCase):

    def test_healthy_summary(self):

        results = {
            "check_status": {"status_code": 200},
            "check_response_time": {"response_time": 0.5}
        }

        summary = generate_health_summary(results)

        self.assertEqual(summary["health_status"], "HEALTHY")

        self.assertIn(
            "operating normally",
            summary["overall_message"]
        )

        self.assertTrue(summary["analysis"])
        self.assertTrue(summary["recommendations"])

    def test_unavailable_summary(self):

        results = {
            "check_status": {"error": "Connection failed"},
            "check_response_time": {"error": "Connection failed"}
        }

        summary = generate_health_summary(results)

        self.assertEqual(
            summary["health_status"],
            "UNAVAILABLE"
        )

    def test_slow_website_summary(self):

        results = {
            "check_status": {"status_code": 200},
            "check_response_time": {"response_time": 2.5}
        }

        summary = generate_health_summary(results)

        self.assertEqual(
            summary["health_status"],
            "PERFORMANCE NEEDS REVIEW"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)