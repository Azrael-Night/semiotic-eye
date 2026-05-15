"""Yuri Lotman — Cultural Semiosphere."""

from .base import BaseTheory, CardData, Finding

LOTMAN_PROMPT = """你是一位精通尤里·洛特曼（Yuri Lotman）文化符号圈（Semiosphere）理论的学者。观察上传的图像，运用洛特曼的理论框架进行分析。

分析维度：
1. 符号圈边界：该图像中哪些视觉元素标志着文化"边界"——即区分"我们"与"他者"的符号？
2. 中心与边缘：图像符号系统中，哪些处于"中心"（主流/正统文化符号），哪些处于"边缘"（亚文化/外来符号）？
3. 文化翻译：外来符号如何被本土文化"翻译"和改编？图像中是否存在文化符号的创造性转换？
4. 不对称性：图像中的符号系统是否存在权力不对称？哪些符号在文化对话中占主导？

返回纯 JSON（不要 markdown 代码块）：
{
  "boundary_markers": [
    {"marker": "边界符号名称", "description": "如何标记文化边界...", "side": "内部 / 外部 / 交界"}
  ],
  "center_periphery": {
    "center_symbols": ["中心符号1", "中心符号2"],
    "periphery_symbols": ["边缘符号1", "边缘符号2"],
    "dynamics": "中心与边缘之间的互动关系..."
  },
  "cultural_translation": {
    "source_symbol": "外来符号来源",
    "translation_process": "本土化的翻译过程...",
    "result": "翻译后的新符号形态..."
  },
  "asymmetry": "符号权力的不对称分析...",
  "semiosphere_summary": "对该图像符号圈的整体描述（2-3句话）"
}

只返回 JSON，不要任何其他文字。"""


class LotmanTheory(BaseTheory):
    name = "洛特曼 · 符号圈"
    icon = "\U0001F30D"
    category = "符号学"
    description = "文化符号圈边界/中心/边缘 + 文化翻译机制"

    def build_prompt(self, context: dict | None = None) -> str:
        return LOTMAN_PROMPT

    def parse_response(self, raw: dict) -> dict:
        raw.setdefault("boundary_markers", [])
        raw.setdefault("center_periphery", {
            "center_symbols": [], "periphery_symbols": [], "dynamics": ""
        })
        raw.setdefault("cultural_translation", {
            "source_symbol": "", "translation_process": "", "result": ""
        })
        raw.setdefault("asymmetry", "")
        raw.setdefault("semiosphere_summary", "")
        return raw

    def render_card(self, data: dict) -> CardData:
        cp = data.get("center_periphery", {})
        translation = data.get("cultural_translation", {})
        summary = data.get("semiosphere_summary", "")
        findings = []
        if cp.get("center_symbols"):
            findings.append(Finding(
                label="中心符号",
                value="、".join(cp["center_symbols"][:3])
            ))
        if translation.get("source_symbol"):
            findings.append(Finding(
                label=f"文化翻译: {translation['source_symbol']}",
                value=translation.get("result", "")[:60]
            ))
        if summary:
            short = (summary[:80] + "...") if len(summary) > 80 else summary
            findings.append(Finding(label="符号圈概述", value=short))
        keywords = cp.get("periphery_symbols", [])[:5]
        markers = data.get("boundary_markers", [])
        for m in markers[:3]:
            kw = m.get("marker", "")
            if kw:
                keywords.append(kw)

        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_lotman_detail(data),
        )


def _render_lotman_detail(data: dict) -> str:
    lines = ["### 洛特曼·符号圈分析\n"]
    markers = data.get("boundary_markers", [])
    if markers:
        lines.append("#### 符号圈边界")
        for m in markers:
            lines.append(f"- **{m.get('marker', '')}** ({m.get('side', '')})：{m.get('description', '')}")
        lines.append("")
    cp = data.get("center_periphery", {})
    if cp:
        lines.append("#### 中心与边缘")
        lines.append(f"- 中心：{' / '.join(cp.get('center_symbols', [])) or '无'}")
        lines.append(f"- 边缘：{' / '.join(cp.get('periphery_symbols', [])) or '无'}")
        if cp.get("dynamics"):
            lines.append(f"- 动态：{cp['dynamics']}")
        lines.append("")
    trans = data.get("cultural_translation", {})
    if trans.get("source_symbol"):
        lines.append("#### 文化翻译")
        lines.append(f"- 源符号：{trans['source_symbol']}")
        lines.append(f"- 过程：{trans.get('translation_process', '')}")
        lines.append(f"- 结果：{trans.get('result', '')}")
        lines.append("")
    if data.get("asymmetry"):
        lines.append(f"#### 符号权力不对称\n{data['asymmetry']}\n")
    if data.get("semiosphere_summary"):
        lines.append(f"**总体描述**：{data['semiosphere_summary']}")
    return "\n".join(lines)
