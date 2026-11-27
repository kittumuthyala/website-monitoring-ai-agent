import unittest

from analyzer import analyze_results


class TestAnalyzer(unittest.TestCase):

    def test_moderate_response_time(self):

        sample_results = {
            "check_status": {
                "status_code": 200
            },
            "check_response_time": {
                "response_time": 2.5,
                "unit": "seconds",
                "status_code": 200
            }
        }

        report = analyze_results(sample_results)

        self.assertIn(
            "Website is responding successfully.",
            report["analysis"]
        )

        self.assertIn(
            "Response time is moderate.",
            report["analysis"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)