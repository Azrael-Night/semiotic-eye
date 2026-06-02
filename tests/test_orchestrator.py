"""Tests for src/client.py and src/orchestrator.py shared utilities."""
import pytest
from unittest.mock import patch, MagicMock
from src.client import build_client, encode_image


class TestBuildClient:
    """Shared API client construction."""

    def test_returns_openai_client(self):
        client = build_client("sk-test-key")
        assert client is not None
        assert client.api_key == "sk-test-key"
        assert "dashscope.aliyuncs.com" in str(client.base_url)

    def test_different_api_keys(self):
        client1 = build_client("key-a")
        client2 = build_client("key-b")
        assert client1.api_key == "key-a"
        assert client2.api_key == "key-b"


class TestEncodeImage:
    """Image encoding to data URI."""

    def test_returns_data_uri_format(self):
        result = encode_image(b"\x89PNG\r\n\x1a\n", "image/png")
        assert result.startswith("data:image/png;base64,")

    def test_jpeg_mime_type(self):
        result = encode_image(b"\xff\xd8\xff", "image/jpeg")
        assert result.startswith("data:image/jpeg;base64,")

    def test_empty_bytes(self):
        result = encode_image(b"", "image/webp")
        assert result == "data:image/webp;base64,"

    def test_base64_valid(self):
        import base64
        data = b"hello world"
        result = encode_image(data, "image/png")
        prefix = "data:image/png;base64,"
        decoded = base64.b64decode(result[len(prefix):])
        assert decoded == data
