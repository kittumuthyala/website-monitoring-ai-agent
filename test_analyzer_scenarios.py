import unittest

from analyzer import analyze_results


class TestAnalyzerScenarios(unittest.TestCase):

    def test_http_404(self):

        results = {
            "check_status": {
                "status_code": 404
            }
        }

        report = analyze_results(results)

        self.assertIn(
            "The requested webpage was not found.",
            report["analysis"]
        )

    def test_http_500(self):

        results = {
            "check_status": {
                "status_code": 500
            }
        }

        report = analyze_results(results)

        self.assertIn(
            "The website returned a server error.",
            report["analysis"]
        )

    def test_high_response_time(self):

        results = {
            "check_response_time": {
                "response_time": 4.5
            }
        }

        report = analyze_results(results)

        self.assertIn(
            "Response time is relatively high.",
            report["analysis"]
        )


if __name__ == "__main__":
    unittest.main(verbosity=2)