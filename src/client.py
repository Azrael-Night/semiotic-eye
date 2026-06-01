"""Shared Qwen-VL API client utilities."""
import base64
import os
from openai import OpenAI


def build_client(api_key: str) -> OpenAI:
    """Create an OpenAI-compatible client for DashScope Qwen-VL."""
    return OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )


def encode_image(image_bytes: bytes, mime_type: str) -> str:
    """Encode image bytes to a data URI for the vision API."""
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"
