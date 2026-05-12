"""Prompt templates for the three semiotic analysis stages."""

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

返回纯 JSON（不要 markdown 代码块），保持原有 signs 数组结构，为每个 sign 补充上述字段：

{{
  "signs": [
    {{
      "id": "s1",
      "signifier": "...",
      "location": "...",
      "type": "visual",
      "suggestion": "规约符号",
      "signified_denotation": "...",
      "signified_connotation": "...",
      "peirce_type": "规约符号",
      "barthes_myth": "...",
      "cross_cultural": {{
        "jp_context": "...",
        "cn_context": "..."
      }}
    }}
  ]
}}

只返回 JSON，不要任何其他文字。"""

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
