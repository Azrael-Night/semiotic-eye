"""Umberto Eco — Open Text & Encyclopedia Competence."""

from .base import BaseTheory, CardData, Finding

ECO_PROMPT = """你是一位精通翁贝托·艾柯（Umberto Eco）符号学与文本理论的学者。观察上传的图像，运用艾柯的"开放文本"（Open Text）和"百科全书能力"（Encyclopedia Competence）理论进行分析。

分析维度：
1. 开放与封闭：该图像作为视觉文本，在多大程度上是"开放的"（允许读者多元解读）还是"封闭的"（引导特定解读）？
2. 作者意图 vs 读者解读：图像编码者试图传达什么？不同文化背景的读者可能如何"误读"或创造性解读？
3. 百科全书能力：理解这个图像需要哪些文化预设、符号知识和互文性知识？
4. 文化预设：图像中哪些符号依赖于特定文化群体的"百科全书"？

返回纯 JSON（不要 markdown 代码块）：
{
  "openness": {
    "level": "高度开放 / 中度开放 / 偏封闭 / 高度封闭",
    "reasoning": "判断依据..."
  },
  "author_intent": "编码者的意图分析...",
  "reader_positions": [
    {"reader_type": "理想读者", "interpretation": "..."},
    {"reader_type": "跨文化读者", "interpretation": "..."},
    {"reader_type": "批评性读者", "interpretation": "..."}
  ],
  "encyclopedia": {
    "required_knowledge": ["需要了解的知识1", "知识2"],
    "cultural_presuppositions": "该图像依赖的文化预设..."
  },
  "intertextuality": "与哪些文本/图像/文化产品存在互文关系..."
}

只返回 JSON，不要任何其他文字。"""


class EcoTheory(BaseTheory):
    name = "艾柯 · 开放文本"
    icon = "\U0001F4D8"
    category = "符号学"
    description = "开放/封闭文本分析 + 百科全书能力 + 读者解读立场"

    def build_prompt(self, context: dict | None = None) -> str:
        return ECO_PROMPT

    def parse_response(self, raw: dict) -> dict:
        raw.setdefault("openness", {"level": "", "reasoning": ""})
        raw.setdefault("author_intent", "")
        raw.setdefault("reader_positions", [])
        raw.setdefault("encyclopedia", {"required_knowledge": [],
                                         "cultural_presuppositions": ""})
        raw.setdefault("intertextuality", "")
        return raw

    def render_card(self, data: dict) -> CardData:
        openness = data.get("openness", {})
        author = data.get("author_intent", "")
        enc = data.get("encyclopedia", {})
        findings = []
        if openness.get("level"):
            findings.append(Finding(
                label="开放程度",
                value=f"{openness['level']} — {openness.get('reasoning', '')[:50]}"
            ))
        if author:
            short = (author[:80] + "...") if len(author) > 80 else author
            findings.append(Finding(label="作者意图", value=short))
        keywords = enc.get("required_knowledge", [])[:5]
        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_eco_detail(data),
        )


def _render_eco_detail(data: dict) -> str:
    lines = ["### 艾柯·开放文本分析\n"]
    openness = data.get("openness", {})
    if openness:
        lines.append(f"**开放程度**：{openness.get('level', '')}")
        lines.append(f"{openness.get('reasoning', '')}\n")
    if data.get("author_intent"):
        lines.append(f"### 作者意图\n{data['author_intent']}\n")
    readers = data.get("reader_positions", [])
    if readers:
        lines.append("### 读者解读立场\n")
        for r in readers:
            lines.append(f"- **{r.get('reader_type', '')}**：{r.get('interpretation', '')}")
    enc = data.get("encyclopedia", {})
    if enc:
        lines.append(f"\n### 百科全书能力")
        for k in enc.get("required_knowledge", []):
            lines.append(f"- {k}")
        if enc.get("cultural_presuppositions"):
            lines.append(f"\n{enc['cultural_presuppositions']}")
    if data.get("intertextuality"):
        lines.append(f"\n### 互文性\n{data['intertextuality']}")
    return "\n".join(lines)
