"""Stuart Hall — Encoding/Decoding analysis."""
import json
from .base import BaseTheory, CardData, Finding
from src.parser import validate_stage3

HALL_DECODING_PROMPT = """你是一位精通斯图尔特·霍尔"编码/解码"传播理论的学者。这是一张媒介图像的完整符号学分析结果：

{full_analysis_json}

请基于霍尔的三种解码立场，对这张图像进行受众解码分析。返回纯 JSON（不要 markdown 代码块）：

{{
  "encoding_intent": "编码者意图：作为编码者的创作者/制作者，试图通过这幅图像传达什么...",
  "dominant_reading": "主导-霸权式解码：假想的'理想受众'（如原作粉丝、御宅族）如何完全接受编码者的意图...",
  "negotiated_reading": "协商式解码：跨文化受众（如中国动漫爱好者）如何在接受整体框架的同时，根据自身情境进行局部调整...",
  "oppositional_reading": "对抗式解码：批评性受众（如文化研究者、女性主义者）如何以完全对立的框架理解该图像..."
}}

只返回 JSON，不要任何其他文字。"""


class HallTheory(BaseTheory):
    name = "霍尔 · 编码/解码"
    icon = "\U0001F4E1"
    category = "传播学"
    description = "编码者意图 + 主导/协商/对抗三种解码立场"

    def build_prompt(self, context: dict | None = None) -> str:
        full = context or {}
        return HALL_DECODING_PROMPT.format(
            full_analysis_json=json.dumps(full, ensure_ascii=False, indent=2)
        )

    def parse_response(self, raw: dict) -> dict:
        return validate_stage3(raw)

    def render_card(self, data: dict) -> CardData:
        dom = data.get("dominant_reading", "")
        neg = data.get("negotiated_reading", "")
        opp = data.get("oppositional_reading", "")
        findings = []
        if dom:
            short = (dom[:80] + "...") if len(dom) > 80 else dom
            findings.append(Finding(label="主导-霸权式解码", value=short))
        if neg:
            short = (neg[:80] + "...") if len(neg) > 80 else neg
            findings.append(Finding(label="协商式解码", value=short))
        keywords = []
        if opp:
            keywords.append("对抗式解码")
            if "女性" in opp or "性别" in opp:
                keywords.append("女性主义")
            if "文化" in opp:
                keywords.append("文化批判")
        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_hall_detail(data),
        )


def _render_hall_detail(data: dict) -> str:
    lines = ["### 霍尔编码/解码分析\n"]
    if data.get("encoding_intent"):
        lines.append(f"#### 编码者意图\n{data['encoding_intent']}\n")
    if data.get("dominant_reading"):
        lines.append(f"#### 主导-霸权式解码\n{data['dominant_reading']}\n")
    if data.get("negotiated_reading"):
        lines.append(f"#### 协商式解码\n{data['negotiated_reading']}\n")
    if data.get("oppositional_reading"):
        lines.append(f"#### 对抗式解码\n{data['oppositional_reading']}\n")
    return "\n".join(lines)
