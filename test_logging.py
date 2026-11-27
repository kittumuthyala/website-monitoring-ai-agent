
import logging
import unittest

from logger_config import logger, LOG_FILE


class TestAgentLogging(unittest.TestCase):

    def test_logger_level(self):

        self.assertEqual(
            logger.level,
            logging.INFO
        )

    def test_file_handler_configured(self):

        file_handlers = [
            handler
            for handler in logger.handlers
            if isinstance(handler, logging.FileHandler)
        ]

        self.assertTrue(file_handlers)

    def test_log_message_written_to_file(self):

        test_message = "AGENT_LOGGING_TEST_SUCCESS"

        logger.info(test_message)

        # Flush the file handler before reading
        for handler in logger.handlers:
            handler.flush()

        self.assertTrue(LOG_FILE.exists())

        log_content = LOG_FILE.read_text(
            encoding="utf-8"
        )

        self.assertIn(test_message, log_content)


if __name__ == "__main__":
    unittest.main()
