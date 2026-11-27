import unittest

from intent_validator import validate_intent


class TestIntentValidator(unittest.TestCase):

    
    def test_combined_status_and_speed(self):
        self.assertEqual(
            validate_intent("check website status and speed","SPEED"),
            "FULL_CHECK"
        )

    def test_status_intent(self):
        self.assertEqual(
            validate_intent("Is the site online?", "UNKNOWN"),
            "STATUS"
        )

    def test_customer_access(self):
        self.assertEqual(
            validate_intent("Can customers open this website?", "UNKNOWN"),
            "STATUS"
        )

    def test_speed_intent(self):
        self.assertEqual(
            validate_intent("How long does this page take to load?", "UNKNOWN"),
            "SPEED"
        )

    def test_history_intent(self):
        self.assertEqual(
            validate_intent(
                "Review my website's performance over time.",
                "UNKNOWN"
            ),
            "HISTORY"
        )

    def test_full_check(self):
        self.assertEqual(
            validate_intent("Run a full diagnostic on my website.", "UNKNOWN"),
            "FULL_CHECK"
        )

    def test_status_only(self):
        self.assertEqual(
            validate_intent("Check availability only.", "UNKNOWN"),
            "STATUS_ONLY"
        )

    def test_llm_fallback(self):
        self.assertEqual(
            validate_intent("Check my website.", "SPEED"),
            "SPEED"
        )

    def test_invalid_llm_intent(self):
        self.assertEqual(
            validate_intent("Check my website.", "INVALID"),
            "UNKNOWN"
        )


if __name__ == "__main__":
    unittest.main()