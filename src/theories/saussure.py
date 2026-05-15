"""Saussure — Signifier extraction."""
from .base import BaseTheory, CardData, Finding
from src.parser import validate_stage1

SIGNIFIER_PROMPT = """你是一位精通索绪尔和皮尔士理论的符号学分析师。观察上传的图像，提取画面中所有显著的"能指"（signifier）。

对每个能指，给出：
- id: 唯一标识（如 "s1", "s2"）
- signifier: 能指的具体名称（中文）
- location: 在画面中的位置描述
- type: 符号的物质形态（"visual" / "textual" / "spatial" / "chromatic"）
- suggestion: 你初步推测的皮尔士符号类型（"像似符号" / "指示符号" / "规约符号"）

返回纯 JSON（不要 markdown 代码块），格式：
{
  "signs": [
    {"id": "s1", "signifier": "...", "location": "...", "type": "visual", "suggestion": "规约符号"}
  ]
}

提取 3-8 个最重要的能指。只返回 JSON，不要任何其他文字。"""


class SaussureTheory(BaseTheory):
    name = "索绪尔 · 能指提取"
    icon = "\U0001F3F7"
    category = "符号学"
    description = "识别图像中的显著能指（Signifier），提取视觉符号载体"

    def build_prompt(self, context: dict | None = None) -> str:
        return SIGNIFIER_PROMPT

    def parse_response(self, raw: dict) -> dict:
        return validate_stage1(raw)

    def render_card(self, data: dict) -> CardData:
        signs = data.get("signs", [])
        findings = []
        keywords = []
        for s in signs:
            sig = s.get("signifier", "")
            loc = s.get("location", "")
            tip = s.get("suggestion", "")
            if len(findings) < 3:
                findings.append(Finding(label=sig, value=f"{loc}（{tip}）"))
            else:
                keywords.append(sig)
        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_signs_detail(signs),
        )


def _render_signs_detail(signs: list[dict]) -> str:
    if not signs:
        return "（未提取到显著符号）"
    lines = ["### 能指提取详情\n"]
    for s in signs:
        lines.append(f"- **{s.get('signifier', '?')}** — 位置：{s.get('location', '')}，类型：{s.get('type', '')}，倾向：{s.get('suggestion', '')}")
    return "\n".join(lines)
