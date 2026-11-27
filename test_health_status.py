import unittest
from analyzer import generate_health_status


class TestHealthStatus(unittest.TestCase):

    def test_healthy_website(self):
        results = {
            "check_status": {"status_code": 200},
            "check_response_time": {"response_time": 0.5}
        }

        self.assertEqual(
            generate_health_status(results),
            "HEALTHY"
        )

    def test_website_unavailable(self):
        results = {
            "check_status": {"error": "Connection failed"},
            "check_response_time": {"response_time": 0.5}
        }

        self.assertEqual(
            generate_health_status(results),
            "UNAVAILABLE"
        )

    def test_server_error(self):
        results = {
            "check_status": {"status_code": 500},
            "check_response_time": {"response_time": 0.5}
        }

        self.assertEqual(
            generate_health_status(results),
            "NEEDS ATTENTION"
        )

    def test_slow_website(self):
        results = {
            "check_status": {"status_code": 200},
            "check_response_time": {"response_time": 2.5}
        }

        self.assertEqual(
            generate_health_status(results),
            "PERFORMANCE NEEDS REVIEW"
        )

    def test_incomplete_check(self):
        results = {
            "check_status": {"status_code": 200},
            "check_response_time": {"error": "Timeout"}
        }

        self.assertEqual(
            generate_health_status(results),
            "INCOMPLETE CHECK"
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)