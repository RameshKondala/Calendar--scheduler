"""Offline compatibility regression for the installed OpenAI HTTP client."""

from openai import OpenAI


def test_openai_sdk_initializes_with_installed_httpx():
    """Catch incompatible constructor arguments without an API request."""
    client = OpenAI(api_key="test-only")
    client.close()
