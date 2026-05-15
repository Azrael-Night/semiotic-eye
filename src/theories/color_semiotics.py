"""Color Semiotics — Hue-Emotion Mapping & Cultural Color Coding."""

from .base import BaseTheory, CardData, Finding

COLOR_SEMIOTICS_PROMPT = """你是一位精通色彩符号学的视觉分析专家。观察上传的图像，进行系统性的色彩符号学分析。

分析维度：
1. 主色调识别：提取画面中的 3-5 个主导色彩
2. 色相-情绪映射：每种颜色在心理学层面唤起的情感
3. 饱和度修辞：高饱和度 vs 低饱和度的符号学效果（如高饱和→活力/夸张，低饱和→忧伤/怀旧）
4. 中日色彩文化对比：每种颜色在日本文化（如和色传统）与中国文化（如五行色彩）中的符号含义对比
5. 整体色彩叙事：画面整体的配色策略传达了什么故事/氛围

返回纯 JSON（不要 markdown 代码块）：
{
  "palette": [
    {
      "color_name": "色彩名称（中文）",
      "hex_approx": "#近似色值",
      "area": "大面积 / 点缀 / 中等",
      "emotion": "该颜色唤起的情感...",
      "jp_meaning": "日本文化中的含义...",
      "cn_meaning": "中国文化中的含义..."
    }
  ],
  "saturation_analysis": "饱和度运用的符号学解读...",
  "color_narrative": "整体配色叙事（2-3句话）..."
}

只返回 JSON，不要任何其他文字。"""


class ColorSemioticsTheory(BaseTheory):
    name = "色彩符号学"
    icon = "\U0001F3A8"
    category = "视觉分析"
    description = "色相-情绪映射 + 中日文化色彩编码 + 饱和度修辞"

    def build_prompt(self, context: dict | None = None) -> str:
        return COLOR_SEMIOTICS_PROMPT

    def parse_response(self, raw: dict) -> dict:
        raw.setdefault("palette", [])
        raw.setdefault("saturation_analysis", "")
        raw.setdefault("color_narrative", "")
        for c in raw.get("palette", []):
            c.setdefault("color_name", "")
            c.setdefault("hex_approx", "")
            c.setdefault("area", "")
            c.setdefault("emotion", "")
            c.setdefault("jp_meaning", "")
            c.setdefault("cn_meaning", "")
        return raw

    def render_card(self, data: dict) -> CardData:
        palette = data.get("palette", [])
        findings = []
        for c in palette[:2]:
            name = c.get("color_name", "")
            emotion = c.get("emotion", "")
            if name:
                short = (emotion[:60] + "...") if len(emotion) > 60 else emotion
                findings.append(Finding(
                    label=f"{name} ({c.get('area', '')})",
                    value=short
                ))

        narrative = data.get("color_narrative", "")
        if narrative and len(findings) < 2:
            short = (narrative[:80] + "...") if len(narrative) > 80 else narrative
            findings.append(Finding(label="色彩叙事", value=short))

        keywords = [c.get("color_name", "") for c in palette[2:5]]
        keywords = [k for k in keywords if k]
        sat = data.get("saturation_analysis", "")
        if len(sat) > 0:
            keywords.append("饱和度")

        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=_render_color_detail(data),
        )


def _render_color_detail(data: dict) -> str:
    lines = ["### 色彩符号学分析\n"]
    palette = data.get("palette", [])
    if palette:
        lines.append("#### 调色板\n")
        for c in palette:
            hex_val = c.get("hex_approx", "")
            name = c.get("color_name", "")
            lines.append(f"- **{name}** {hex_val}（{c.get('area', '')}）")
            lines.append(f"  - 情绪：{c.get('emotion', '')}")
            lines.append(f"  - 日本语境：{c.get('jp_meaning', '')}")
            lines.append(f"  - 中国语境：{c.get('cn_meaning', '')}")
        lines.append("")
    if data.get("saturation_analysis"):
        lines.append(f"#### 饱和度修辞\n{data['saturation_analysis']}\n")
    if data.get("color_narrative"):
        lines.append(f"#### 色彩叙事\n{data['color_narrative']}")
    return "\n".join(lines)
