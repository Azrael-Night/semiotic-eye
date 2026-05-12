"""Analysis pipeline orchestrator — drives the three-stage semiotic analysis."""

import base64
import json
from anthropic import Anthropic

from .prompts import SIGNIFIER_PROMPT, SIGNIFIED_PROMPT, HALL_DECODING_PROMPT
from .parser import extract_json, validate_stage1, validate_stage2, validate_stage3


def _encode_image(image_bytes: bytes, mime_type: str) -> dict:
    """Convert image bytes to Claude Vision API content block."""
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return {
        "type": "image",
        "source": {
            "type": "base64",
            "media_type": mime_type,
            "data": b64,
        },
    }


def _call_claude(api_key: str, system_prompt: str, image_block: dict, temperature: float = 0.3) -> str:
    """Single Claude API call with an image and system prompt."""
    client = Anthropic(api_key=api_key)
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4096,
        temperature=temperature,
        system=system_prompt,
        messages=[
            {
                "role": "user",
                "content": [
                    image_block,
                    {"type": "text", "text": "请按上述指令分析这张图像，返回纯 JSON。"},
                ],
            }
        ],
    )
    content = response.content
    if isinstance(content, list):
        return "".join(b.text for b in content if hasattr(b, "text"))
    return str(content)


def run_pipeline(image_bytes: bytes, mime_type: str, api_key: str, dimensions: dict | None = None) -> dict:
    """Execute the full three-stage semiotic analysis pipeline.

    Args:
        image_bytes: Raw image file bytes (JPEG/PNG).
        mime_type: Image MIME type, e.g. "image/jpeg".
        api_key: Anthropic API key.
        dimensions: Optional dict of which dimensions to enable:
                   {"saussure": True, "peirce": True, "barthes": True, "hall": True}

    Returns:
        Combined analysis dict with keys: signs, hall_analysis, meta.
    """
    if dimensions is None:
        dimensions = {"saussure": True, "peirce": True, "barthes": True, "hall": True}

    image_block = _encode_image(image_bytes, mime_type)

    # --- Stage ①: Signifier extraction ---
    raw1 = _call_claude(api_key, SIGNIFIER_PROMPT, image_block)
    stage1 = extract_json(raw1)
    stage1 = validate_stage1(stage1)

    # --- Stage ②: Signified analysis ---
    signified_prompt = SIGNIFIED_PROMPT.format(signifier_json=json.dumps(stage1, ensure_ascii=False, indent=2))
    raw2 = _call_claude(api_key, signified_prompt, image_block)
    stage2 = extract_json(raw2)
    stage2 = validate_stage2(stage2)

    # Merge stage1 + stage2 (stage2 should be a superset)
    signs = stage2 if stage2.get("signs") else stage1

    # --- Stage ③: Hall decoding ---
    full_context = json.dumps(signs, ensure_ascii=False, indent=2)
    hall_prompt = HALL_DECODING_PROMPT.format(full_analysis_json=full_context)
    raw3 = _call_claude(api_key, hall_prompt, image_block)
    stage3 = extract_json(raw3)
    stage3 = validate_stage3(stage3)

    return {
        "signs": signs.get("signs", []),
        "hall_analysis": stage3,
        "meta": {"mime_type": mime_type, "dimensions": dimensions},
    }
