"""Analysis pipeline orchestrator — three-stage semiotic analysis via Qwen-VL."""

import base64
import json
import os
from openai import OpenAI

from .prompts import SIGNIFIER_PROMPT, SIGNIFIED_PROMPT, HALL_DECODING_PROMPT
from .parser import extract_json, validate_stage1, validate_stage2, validate_stage3


def _build_client(api_key: str) -> OpenAI:
    return OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )


def _encode_image(image_bytes: bytes, mime_type: str) -> str:
    """Encode image bytes to OpenAI vision data-URL format."""
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"


def _call_vision(client: OpenAI, system_prompt: str, image_url: str, temperature: float = 0.3) -> str:
    """Single vision API call with image + system prompt. Retries once on timeout."""
    model = os.getenv("VISION_MODEL", "qwen-vl-plus")
    last_error = None
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=model,
                max_tokens=4096,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {"type": "image_url", "image_url": {"url": image_url}},
                            {"type": "text", "text": "请按上述指令分析这张图像，返回纯 JSON。"},
                        ],
                    },
                ],
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            last_error = e
            msg = str(e).lower()
            if "timeout" in msg or "timed out" in msg or "connection" in msg:
                if attempt == 0:
                    continue  # retry once
            break  # non-retryable or last attempt

    # Translate to user-friendly Chinese error
    msg = str(last_error) if last_error else "未知错误"
    if "quota" in msg.lower() or "insufficient" in msg.lower() or "balance" in msg.lower():
        raise RuntimeError("API 配额不足，请检查 DashScope 账户余额。")
    if "auth" in msg.lower() or "unauthorized" in msg.lower() or "invalid" in msg.lower():
        raise RuntimeError("API Key 无效，请检查 DASHSCOPE_API_KEY。")
    if "timeout" in msg.lower() or "timed out" in msg.lower():
        raise RuntimeError("API 请求超时，请稍后重试。")
    raise RuntimeError(f"API 调用失败：{last_error}")


def run_stage1(image_bytes: bytes, mime_type: str, api_key: str) -> dict:
    """Stage ①: Signifier extraction. Returns validated dict with 'signs' key."""
    client = _build_client(api_key)
    image_url = _encode_image(image_bytes, mime_type)
    raw = _call_vision(client, SIGNIFIER_PROMPT, image_url)
    data = extract_json(raw)
    return validate_stage1(data)


def run_stage2(image_bytes: bytes, mime_type: str, api_key: str, stage1_data: dict) -> dict:
    """Stage ②: Signified analysis. Returns validated dict extending stage1."""
    client = _build_client(api_key)
    image_url = _encode_image(image_bytes, mime_type)
    prompt = SIGNIFIED_PROMPT.format(signifier_json=json.dumps(stage1_data, ensure_ascii=False, indent=2))
    raw = _call_vision(client, prompt, image_url)
    data = extract_json(raw)
    return validate_stage2(data)


def run_stage3(image_bytes: bytes, mime_type: str, api_key: str, signs_data: dict) -> dict:
    """Stage ③: Hall decoding analysis. Returns validated dict."""
    client = _build_client(api_key)
    image_url = _encode_image(image_bytes, mime_type)
    full_context = json.dumps(signs_data, ensure_ascii=False, indent=2)
    prompt = HALL_DECODING_PROMPT.format(full_analysis_json=full_context)
    raw = _call_vision(client, prompt, image_url)
    data = extract_json(raw)
    return validate_stage3(data)


def run_pipeline(image_bytes: bytes, mime_type: str, api_key: str, dimensions: dict | None = None) -> dict:
    """Convenience wrapper: execute all enabled stages sequentially.

    Args:
        image_bytes: Raw image file bytes (JPEG/PNG).
        mime_type: Image MIME type, e.g. "image/jpeg".
        api_key: DashScope API key.
        dimensions: Optional dict of which dimensions to enable:
                   {"saussure": True, "peirce": True, "barthes": True, "hall": True}

    Returns:
        Combined analysis dict with keys: signs, hall_analysis, meta.
    """
    if dimensions is None:
        dimensions = {"saussure": True, "peirce": True, "barthes": True, "hall": True}

    stage1_data = run_stage1(image_bytes, mime_type, api_key)
    stage2_data = run_stage2(image_bytes, mime_type, api_key, stage1_data)

    signs = stage2_data if stage2_data.get("signs") else stage1_data

    hall_result = {}
    if dimensions.get("hall", True):
        try:
            hall_result = run_stage3(image_bytes, mime_type, api_key, signs)
        except Exception:
            hall_result = {"_error": "霍尔解码失败，已跳过"}

    return {
        "signs": signs.get("signs", []),
        "hall_analysis": hall_result,
        "meta": {"mime_type": mime_type, "dimensions": dimensions},
    }
