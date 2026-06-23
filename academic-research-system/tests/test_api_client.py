import io
import json
import unittest
import urllib.error
from unittest.mock import Mock, patch

from src.models.api_client import APIModelError, OpenAICompatibleClient


class _Response:
    def __init__(self, content="ok"):
        self.body = json.dumps(
            {"choices": [{"message": {"content": content}}]}
        ).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.body


class APIClientTests(unittest.TestCase):
    def _client(self, max_retries=3):
        return OpenAICompatibleClient(
            "key",
            "https://api.example.test",
            "model",
            max_retries=max_retries,
            retry_backoff_seconds=0,
        )

    @patch("src.models.api_client.urllib.request.build_opener")
    @patch("src.models.api_client.urllib.request.urlopen")
    def test_tunnel_failure_switches_to_direct_connection(self, urlopen, build_opener):
        urlopen.side_effect = urllib.error.URLError(
            "Tunnel connection failed: 503 Service Unavailable"
        )
        direct = Mock()
        direct.open.return_value = _Response("direct ok")
        build_opener.return_value = direct

        self.assertEqual(self._client().chat([]), "direct ok")
        self.assertEqual(urlopen.call_count, 1)
        self.assertEqual(direct.open.call_count, 1)

    @patch("src.models.api_client.urllib.request.build_opener")
    @patch("src.models.api_client.urllib.request.urlopen")
    def test_routes_alternate_after_direct_connection_failure(
        self, urlopen, build_opener
    ):
        urlopen.side_effect = [
            urllib.error.URLError("Tunnel connection failed: 503 Service Unavailable"),
            _Response("recovered"),
        ]
        direct = Mock()
        direct.open.side_effect = urllib.error.URLError("temporary network failure")
        build_opener.return_value = direct

        self.assertEqual(self._client().chat([]), "recovered")
        self.assertEqual(urlopen.call_count, 2)
        self.assertEqual(direct.open.call_count, 1)

    @patch("src.models.api_client.urllib.request.build_opener")
    @patch("src.models.api_client.urllib.request.urlopen")
    def test_http_503_is_retried(self, urlopen, build_opener):
        urlopen.side_effect = urllib.error.HTTPError(
            "https://api.example.test", 503, "Unavailable", {}, io.BytesIO(b"")
        )
        direct = Mock()
        direct.open.return_value = _Response("recovered")
        build_opener.return_value = direct

        self.assertEqual(self._client().chat([]), "recovered")
        self.assertEqual(urlopen.call_count, 1)
        self.assertEqual(direct.open.call_count, 1)

    @patch("src.models.api_client.urllib.request.build_opener")
    @patch("src.models.api_client.urllib.request.urlopen")
    def test_http_400_is_not_retried(self, urlopen, build_opener):
        urlopen.side_effect = urllib.error.HTTPError(
            "https://api.example.test",
            400,
            "Bad Request",
            {},
            io.BytesIO(b'invalid model'),
        )

        with self.assertRaisesRegex(APIModelError, "API HTTP 400: invalid model"):
            self._client().chat([])
        self.assertEqual(urlopen.call_count, 1)


if __name__ == "__main__":
    unittest.main()
