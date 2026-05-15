"""Greimas — Semiotic Square & Actantial Model."""

from .base import BaseTheory, CardData, Finding
from src.parser import extract_json


GREIMAS_PROMPT = """你是一位精通格雷马斯（A.J. Greimas）符号矩阵与叙事理论的学者。观察上传的图像，运用格雷马斯的符号矩阵（Semiotic Square）进行分析。

符号矩阵的四极结构：
- S1：核心主题（画面中最突出的正面价值/概念）
- S2：S1的对立面（与 S1 构成二元对立的概念）
- ~S1：非 S1（对 S1 的否定，但不等于 S2）
- ~S2：非 S2（对 S2 的否定，但不等于 S1）

同时分析行动元模型中的叙事角色（主体/客体、发送者/接收者、辅助者/反对者）。

返回纯 JSON（不要 markdown 代码块）：
{
  "semiotic_square": {
    "S1": { "label": "...", "description": "..." },
    "S2": { "label": "...", "description": "..." },
    "~S1": { "label": "...", "description": "..." },
    "~S2": { "label": "...", "description": "..." }
  },
  "narrative_tension": "矩阵中 S1 与 S2 的冲突如何推动画面叙事...",
  "actants": {
    "subject": "主体（渴望目标的行动者）",
    "object": "客体（被渴望的目标）",
    "sender": "发送者（赋予使命的力量）",
    "receiver": "接收者（获得客体的受益者）",
    "helper": "辅助者（帮助主体实现目标）",
    "opponent": "反对者（阻碍主体达成目标）"
  }
}

只返回 JSON，不要任何其他文字。"""


class GreimasTheory(BaseTheory):
    name = "格雷马斯 · 符号矩阵"
    icon = "◆"
    category = "符号学"
    description = "符号矩阵四极分析 + 行动元叙事模型"

    def build_prompt(self, context: dict | None = None) -> str:
        return GREIMAS_PROMPT

    def parse_response(self, raw: dict) -> dict:
        raw.setdefault("semiotic_square", {})
        raw.setdefault("narrative_tension", "")
        sq = raw["semiotic_square"]
        for pole in ["S1", "S2", "~S1", "~S2"]:
            if pole not in sq or not isinstance(sq[pole], dict):
                sq[pole] = {"label": "", "description": ""}
            sq[pole].setdefault("label", "")
            sq[pole].setdefault("description", "")
        raw.setdefault("actants", {})
        for role in ["subject", "object", "sender", "receiver", "helper", "opponent"]:
            raw["actants"].setdefault(role, "")
        return raw

    def render_card(self, data: dict) -> CardData:
        sq = data.get("semiotic_square", {})
        tension = data.get("narrative_tension", "")
        findings = []
        s1 = sq.get("S1", {})
        s2 = sq.get("S2", {})
        if s1.get("label"):
            findings.append(Finding(
                label=f"{s1['label']} ↔ {s2.get('label', '?')}",
                value=s1.get("description", "")[:60]
            ))
        if tension:
            short = (tension[:80] + "...") if len(tension) > 80 else tension
            findings.append(Finding(label="叙事冲突", value=short))
        not_s1 = sq.get("~S1", {})
        not_s2 = sq.get("~S2", {})
        keywords = []
        if not_s1.get("label"):
            keywords.append(not_s1["label"])
        if not_s2.get("label"):
            keywords.append(not_s2["label"])

        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_greimas_detail(data),
        )


def _render_greimas_detail(data: dict) -> str:
    lines = ["### 格雷马斯符号矩阵\n"]
    sq = data.get("semiotic_square", {})
    for pole, label in [("S1", "正项"), ("S2", "反项"),
                         ("~S1", "非正项"), ("~S2", "非反项")]:
        item = sq.get(pole, {})
        lines.append(f"- **{label}**：{item.get('label', '')}——{item.get('description', '')}")
    tension = data.get("narrative_tension", "")
    if tension:
        lines.append(f"\n### 叙事冲突\n{tension}")
    act = data.get("actants", {})
    if act:
        lines.append("\n### 行动元模型\n")
        role_labels = {
            "subject": "主体", "object": "客体",
            "sender": "发送者", "receiver": "接收者",
            "helper": "辅助者", "opponent": "反对者",
        }
        for role, label in role_labels.items():
            if act.get(role):
                lines.append(f"- **{label}**：{act[role]}")
    return "\n".join(lines)
