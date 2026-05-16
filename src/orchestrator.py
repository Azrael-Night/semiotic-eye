"""Analysis pipeline orchestrator — iterates theory registry via Qwen-VL."""

import base64
import json
import os
from openai import OpenAI
from src.theories import get_enabled_theories, BaseTheory
from src.parser import extract_json


def _build_client(api_key: str) -> OpenAI:
    return OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )


def _encode_image(image_bytes: bytes, mime_type: str) -> str:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"


def _call_vision(client: OpenAI, system_prompt: str, image_url: str,
                 temperature: float = 0.3) -> str:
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
                    continue
            break

    msg = str(last_error) if last_error else "未知错误"
    if "quota" in msg.lower() or "insufficient" in msg.lower() or "balance" in msg.lower():
        raise RuntimeError("API 配额不足，请检查 DashScope 账户余额。")
    if "auth" in msg.lower() or "unauthorized" in msg.lower() or "invalid" in msg.lower():
        raise RuntimeError("API Key 无效，请检查 DASHSCOPE_API_KEY。")
    if "timeout" in msg.lower() or "timed out" in msg.lower():
        raise RuntimeError("API 请求超时，请稍后重试。")
    raise RuntimeError(f"API 调用失败：{last_error}")


def run_theory(theory: BaseTheory, client: OpenAI, image_url: str,
               context: dict) -> dict:
    """Execute a single theory: prompt → API → parse → return dict."""
    prompt = theory.build_prompt(context)
    raw = _call_vision(client, prompt, image_url)
    data = extract_json(raw)
    return theory.parse_response(data)


def run_pipeline(image_bytes: bytes, mime_type: str, api_key: str,
                 enabled_ids: set[str] | None = None) -> dict[str, dict]:
    """Execute all enabled theories in registration order, passing context forward.

    Returns:
        Dict mapping theory.name -> parsed result dict.
    """
    client = _build_client(api_key)
    image_url = _encode_image(image_bytes, mime_type)
    theories = get_enabled_theories(enabled_ids)

    context: dict = {}
    results: dict[str, dict] = {}

    for theory in theories:
        try:
            result = run_theory(theory, client, image_url, context)
            results[theory.name] = result
            if "signs" in result:
                context["signs"] = result["signs"]
            context.update(result)
        except Exception as e:
            results[theory.name] = {"_error": str(e)}

    return results


def run_pipeline_iter(image_bytes: bytes, mime_type: str, api_key: str,
                      enabled_ids: set[str] | None = None):
    """Execute enabled theories one at a time, yielding (name, result) as each completes.

    Yields:
        Tuple of (theory_name: str, result: dict) after each theory finishes.
    """
    client = _build_client(api_key)
    image_url = _encode_image(image_bytes, mime_type)
    theories = get_enabled_theories(enabled_ids)

    context: dict = {}
    for theory in theories:
        try:
            result = run_theory(theory, client, image_url, context)
            if "signs" in result:
                context["signs"] = result["signs"]
            context.update(result)
            yield (theory.name, result)
        except Exception as e:
            yield (theory.name, {"_error": str(e)})


def run_synthesis(client, image_url: str, results: dict[str, dict],
                  enabled_names: list[str]) -> str:
    """Generate a cross-theory synthesis summary."""
    # Build a compact summary of all results
    summaries = []
    for name in enabled_names:
        data = results.get(name, {})
        if isinstance(data, dict) and not data.get("_error"):
            # Extract key findings as text
            summaries.append(f"【{name}】{json.dumps(data, ensure_ascii=False)[:500]}")

    all_text = "\n".join(summaries)

    prompt = f"""你是一位符号学和视觉分析的资深学者。以下是对同一张图片从多个理论维度进行分析的结果：

{all_text}

请基于以上所有维度的分析，写一段 200 字以内的综合分析摘要，概括这张图片最核心的符号学意义、视觉策略和文化内涵。用中文回答，直接输出段落文字，不要 JSON。"""

    model = os.getenv("VISION_MODEL", "qwen-vl-plus")
    try:
        response = client.chat.completions.create(
            model=model,
            max_tokens=512,
            temperature=0.4,
            messages=[
                {"role": "system", "content": prompt},
                {
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": image_url}},
                        {"type": "text", "text": "请给出综合分析摘要。"},
                    ],
                },
            ],
        )
        return response.choices[0].message.content or ""
    except Exception:
        return ""
