"""Peirce + Barthes — Signified analysis."""
import json
from .base import BaseTheory, CardData, Finding
from src.parser import validate_stage2

SIGNIFIED_PROMPT = """你是一位精通索绪尔、皮尔士和巴特理论的符号学家。以下是一张图像的"能指提取"结果：

{signifier_json}

请对每个能指进行深度"所指"分析，为每个能指补充以下字段：

- signified_denotation: 外延/直接所指——该符号的字面意义
- signified_connotation: 内涵/含蓄意指——该符号的文化联想、情感色彩、意识形态暗示
- peirce_type: 皮尔士分类（"像似符号" / "指示符号" / "规约符号"），并简要说明理由
- barthes_myth: 巴特神话分析——该符号如何将文化建构"自然化"为常识
- cross_cultural: 跨文化语境对比，包含：
  - jp_context: 日本文化语境下的含义
  - cn_context: 中国文化语境下的接受与理解

返回纯 JSON（不要 markdown 代码块），保持原有 signs 数组结构，为每个 sign 补充上述字段。

只返回 JSON，不要任何其他文字。"""


class PeirceBarthesTheory(BaseTheory):
    name = "皮尔士 + 巴特 · 所指分析"
    icon = "\U0001F4D6"
    category = "符号学"
    description = "皮尔士符号三分法 + 巴特神话分析 + 跨文化语境对比"

    def build_prompt(self, context: dict | None = None) -> str:
        stage1 = context or {}
        return SIGNIFIED_PROMPT.format(
            signifier_json=json.dumps(stage1, ensure_ascii=False, indent=2)
        )

    def parse_response(self, raw: dict) -> dict:
        return validate_stage2(raw)

    def render_card(self, data: dict) -> CardData:
        signs = data.get("signs", [])
        findings = []
        keywords = []
        for s in signs:
            sig = s.get("signifier", "")
            ptype = s.get("peirce_type", "")
            myth = s.get("barthes_myth", "")
            if len(findings) < 3:
                short_myth = (myth[:50] + "...") if len(myth) > 50 else myth
                findings.append(Finding(label=f"{sig}（{ptype}）", value=short_myth))
            else:
                keywords.append(sig)
                if ptype and ptype not in keywords:
                    keywords.append(ptype)
        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_peirce_detail(signs),
        )


def _render_peirce_detail(signs: list[dict]) -> str:
    if not signs:
        return "（无分析数据）"
    lines = ["### 皮尔士 + 巴特 分析详情\n"]
    for s in signs:
        sig = s.get("signifier", "?")
        lines.append(f"#### {sig}")
        lines.append(f"- **外延**：{s.get('signified_denotation', '')}")
        lines.append(f"- **内涵**：{s.get('signified_connotation', '')}")
        lines.append(f"- **皮尔士分类**：{s.get('peirce_type', '')}")
        lines.append(f"- **巴特神话**：{s.get('barthes_myth', '')}")
        cc = s.get("cross_cultural", {})
        lines.append(f"- **日本语境**：{cc.get('jp_context', '')}")
        lines.append(f"- **中国语境**：{cc.get('cn_context', '')}")
        lines.append("")
    return "\n".join(lines)
