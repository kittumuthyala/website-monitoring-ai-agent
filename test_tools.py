import unittest
from unittest.mock import patch, MagicMock
from tools import validate_url, check_status
from tools import check_response_time


class TestURLValidation(unittest.TestCase):

    def test_valid_https_url(self):
        self.assertTrue(validate_url("https://example.com"))

    def test_valid_http_url(self):
        self.assertTrue(validate_url("http://google.com"))

    def test_invalid_url(self):
        self.assertFalse(validate_url("hello"))

    def test_missing_protocol(self):
        self.assertFalse(validate_url("example.com"))

    def test_missing_hostname(self):
        self.assertFalse(validate_url("https://"))

    def test_localhost_url(self):
        self.assertTrue(validate_url("http://localhost"))


class TestWebsiteStatus(unittest.TestCase):

    @patch("tools.requests.get")
    def test_successful_website(self, mock_get):

        fake_response = MagicMock()
        fake_response.status_code = 200

        # Configure the context manager
        mock_get.return_value.__enter__.return_value = fake_response

        result = check_status("https://example.com")

        self.assertEqual(result["status_code"], 200)

    @patch("tools.requests.get")
    def test_server_error(self, mock_get):

        fake_response = MagicMock()
        fake_response.status_code = 500

        # Configure the context manager
        mock_get.return_value.__enter__.return_value = fake_response

        result = check_status("https://example.com")

        self.assertEqual(result["status_code"], 500)


class TestResponseTime(unittest.TestCase):

    @patch("tools.time.perf_counter")
    @patch("tools.requests.get")
    def test_response_time(self, mock_get, mock_timer):

        fake_response = MagicMock()
        fake_response.status_code = 200

        mock_get.return_value.__enter__.return_value = fake_response

        # Simulate start time and end time
        mock_timer.side_effect = [1.0, 1.5]

        result = check_response_time("https://example.com")

        self.assertEqual(result["response_time"], 0.5)
        self.assertEqual(result["status_code"], 200)

if __name__ == "__main__":
    unittest.main(verbosity=2)