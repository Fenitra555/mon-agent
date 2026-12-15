import json
import os
import unittest
from unittest.mock import MagicMock, patch

from core.local_server import LocalServerManager


class TestLocalServerManager(unittest.TestCase):

    def setUp(self):
        self.server = LocalServerManager()

    @patch("core.local_server.urlopen")
    def test_is_ready_with_valid_model_list(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        response.read.return_value = json.dumps({
            "data": [{"id": "qwen-local"}]
        }).encode("utf-8")

        mock_urlopen.return_value.__enter__.return_value = response

        self.assertTrue(self.server.is_ready())
        mock_urlopen.assert_called_once_with(
            "http://127.0.0.1:8080/v1/models",
            timeout=2,
        )

    @patch("core.local_server.urlopen")
    def test_is_not_ready_with_empty_model_list(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        response.read.return_value = b'{"data": []}'

        mock_urlopen.return_value.__enter__.return_value = response

        self.assertFalse(self.server.is_ready())

    @patch("core.local_server.urlopen")
    def test_is_not_ready_with_invalid_json(self, mock_urlopen):
        response = MagicMock()
        response.status = 200
        response.read.return_value = b"not-json"

        mock_urlopen.return_value.__enter__.return_value = response

        self.assertFalse(self.server.is_ready())

    @patch("core.local_server.subprocess.Popen")
    def test_start_does_not_launch_if_server_is_ready(self, mock_popen):
        self.server.is_ready = lambda: True

        result = self.server.start()

        self.assertFalse(result)
        mock_popen.assert_not_called()
        self.assertIsNone(self.server.process)

    @patch.dict(os.environ, {
        "LOCAL_LLM_BASE_URL": "http://example.com:8080/v1"
    })
    def test_remote_base_url_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalServerManager()

    @patch.dict(os.environ, {
        "LOCAL_LLM_BASE_URL": "http://127.0.0.1:8081/v1",
        "LOCAL_LLM_PORT": "8080",
    })
    def test_mismatched_port_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalServerManager()

    def test_close_does_not_stop_external_server(self):
        self.server.process = None
        self.server.close()
        self.assertIsNone(self.server.process)

    @patch("core.local_server.subprocess.Popen")
    def test_stop_terminates_owned_process(self, mock_popen):
        process = MagicMock()
        process.poll.return_value = None
        mock_popen.return_value = process

        self.server.process = process
        self.server.stop()

        process.terminate.assert_called_once()
        process.wait.assert_called_once_with(timeout=5)
        self.assertIsNone(self.server.process)


if __name__ == "__main__":
    unittest.main()
