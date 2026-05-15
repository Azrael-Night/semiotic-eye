"""Gestalt Psychology — Visual Perception Principles."""

from .base import BaseTheory, CardData, Finding

GESTALT_PROMPT = """你是一位精通格式塔心理学（Gestalt Psychology）的视觉分析专家。观察上传的图像，运用格式塔视觉组织原则进行分析。

核心原则：
1. 相似性原则（Similarity）：相似的元素被知觉为一组
2. 接近性原则（Proximity）：空间上靠近的元素被知觉为一组
3. 闭合性原则（Closure）：不完整的图形被自动补全
4. 连续性原则（Continuity）：沿平滑路径排列的元素被知觉为连续
5. 图底关系（Figure-Ground）：前景与背景的分离与转换
6. 共同命运（Common Fate）：朝同一方向运动的元素被知觉为一组

分析时请识别图像中起主导作用的 2-4 个原则，并说明它们在视觉传达中的效果。

返回纯 JSON（不要 markdown 代码块）：
{
  "principles": [
    {
      "name": "相似性 / 接近性 / 闭合性 / 连续性 / 图底关系 / 共同命运",
      "evidence": "画面中的具体表现...",
      "visual_effect": "该原则对观者知觉的影响..."
    }
  ],
  "overall_organization": "对该图像视觉组织的整体评价（2-3句话）",
  "attention_guide": "视觉元素如何引导观者注意力..."
}

只返回 JSON，不要任何其他文字。"""


class GestaltTheory(BaseTheory):
    name = "格式塔 · 视觉原则"
    icon = "\U0001F441"
    category = "视觉分析"
    description = "格式塔视觉组织原则：相似/接近/闭合/连续/图底"

    def build_prompt(self, context: dict | None = None) -> str:
        return GESTALT_PROMPT

    def parse_response(self, raw: dict) -> dict:
        raw.setdefault("principles", [])
        raw.setdefault("overall_organization", "")
        raw.setdefault("attention_guide", "")
        for p in raw.get("principles", []):
            p.setdefault("name", "")
            p.setdefault("evidence", "")
            p.setdefault("visual_effect", "")
        return raw

    def render_card(self, data: dict) -> CardData:
        principles = data.get("principles", [])
        findings = []
        for p in principles[:2]:
            name = p.get("name", "")
            effect = p.get("visual_effect", "")
            short = (effect[:60] + "...") if len(effect) > 60 else effect
            if name:
                findings.append(Finding(label=name, value=short))

        overall = data.get("overall_organization", "")
        if overall and len(findings) < 2:
            short = (overall[:80] + "...") if len(overall) > 80 else overall
            findings.append(Finding(label="视觉组织", value=short))

        keywords = [p.get("name", "") for p in principles[2:]]
        keywords = [k for k in keywords if k]

        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_gestalt_detail(data),
        )


def _render_gestalt_detail(data: dict) -> str:
    lines = ["### 格式塔·视觉原则分析\n"]
    principles = data.get("principles", [])
    if principles:
        lines.append("#### 识别到的原则\n")
        for p in principles:
            lines.append(f"- **{p.get('name', '')}**")
            lines.append(f"  - 表现：{p.get('evidence', '')}")
            lines.append(f"  - 效果：{p.get('visual_effect', '')}")
        lines.append("")
    if data.get("overall_organization"):
        lines.append(f"#### 整体视觉组织\n{data['overall_organization']}\n")
    if data.get("attention_guide"):
        lines.append(f"#### 注意力引导\n{data['attention_guide']}")
    return "\n".join(lines)
