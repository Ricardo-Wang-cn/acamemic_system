import os
import unittest
from unittest.mock import patch

from src.core.config import AppConfig


class ConfigTests(unittest.TestCase):
    def test_deepseek_settings_are_read_from_environment(self):
        values = {
            "DEEPSEEK_API_KEY": "test-key",
            "DEEPSEEK_BASE_URL": "https://api.example.test/v1",
            "DEEPSEEK_MODEL": "deepseek-v4-test",
        }
        with patch.dict(os.environ, values, clear=False):
            config = AppConfig.load("/tmp/nonexistent-academic-config.yaml")
        self.assertEqual(config.api.api_key, "test-key")
        self.assertEqual(config.api.base_url, "https://api.example.test/v1")
        self.assertEqual(config.api.model, "deepseek-v4-test")


if __name__ == "__main__":
    unittest.main()
