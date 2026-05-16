"""Conversational follow-up analysis — global + per-card chat."""

import os
import openai
from openai import OpenAI


def _build_client(api_key: str) -> OpenAI:
    return OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )


class ChatSession:
    """Manages a follow-up conversation with Qwen-VL context."""

    def __init__(self, api_key: str, system_context: str,
                 image_url: str | None = None):
        self.client = _build_client(api_key)
        self.system_context = system_context
        self.image_url = image_url
        self.messages: list[dict] = []

    def send(self, user_msg: str) -> str:
        model = os.getenv("VISION_MODEL", "qwen-vl-plus")
        msgs = [{"role": "system", "content": self._build_system_prompt()}]
        # Include last 6 messages for context (3 rounds)
        for m in self.messages[-6:]:
            msgs.append(m)
        # Build user message
        user_content = []
        if self.image_url:
            user_content.append(
                {"type": "image_url", "image_url": {"url": self.image_url}}
            )
        user_content.append({"type": "text", "text": user_msg})
        msgs.append({"role": "user", "content": user_content})

        try:
            response = self.client.chat.completions.create(
                model=model,
                max_tokens=4096,
                temperature=0.5,
                messages=msgs,
            )
        except (openai.APIError, Exception) as e:
            error_msg = f"[API Error] {e}"
            self.messages.append({"role": "user", "content": user_msg})
            self.messages.append({"role": "assistant", "content": error_msg})
            return error_msg

        if not response.choices:
            error_msg = "[API Error] No response choices returned"
            self.messages.append({"role": "user", "content": user_msg})
            self.messages.append({"role": "assistant", "content": error_msg})
            return error_msg

        reply = response.choices[0].message.content or ""
        self.messages.append({"role": "user", "content": user_msg})
        self.messages.append({"role": "assistant", "content": reply})
        return reply

    def _build_system_prompt(self) -> str:
        return f"""你是一位精通符号学和视觉分析的学者，正在与用户讨论一张图片的符号学分析结果。

{self.system_context}

请根据上述分析结果，专业、深入地回答用户的追问。回答请简洁有力，控制在 200 字以内，除非用户要求详细展开。
使用中文回答。"""

    def clear(self):
        self.messages = []

    def get_history(self) -> list[dict]:
        return list(self.messages)


def build_global_context(results: dict[str, dict], all_theories: list) -> str:
    """Build a summary of all theory results for global chat context."""
    parts = []
    for t in all_theories:
        data = results.get(t.name, {})
        if isinstance(data, dict) and not data.get("_error"):
            card = t.render_card(data)
            summary = "；".join(
                f"{f.label}: {f.value[:80]}" for f in card.findings
            )
            parts.append(f"【{t.name}】{summary}")
    return "\n\n".join(parts)


def build_card_context(theory_name: str, theory_prompt: str,
                       theory_result: dict) -> str:
    """Build context for a single-theory card chat."""
    import json
    result_json = json.dumps(theory_result, ensure_ascii=False, indent=2)
    return f"""理论：{theory_name}

原始分析 Prompt：
{theory_prompt}

该理论的分析结果：
{result_json}"""
