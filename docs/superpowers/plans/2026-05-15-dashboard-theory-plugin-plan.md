# Dashboard 重构 + 理论插件化 实现计划

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 将符号之眼重构为 Dashboard 卡片式 UI + 理论插件化后台架构

**Architecture:** 每个符号学理论封装为独立模块（prompt + 解析 + 卡片渲染），注册表统一管理，编排器遍历执行，Dashboard 以 3 列卡片网格展示结果

**Tech Stack:** Python 3.13, Streamlit 1.57, DashScope Qwen-VL (OpenAI SDK), 现有项目目录

---

## File Structure

| 路径 | 操作 | 职责 |
|------|------|------|
| `src/theories/base.py` | 创建 | CardData/Finding 数据类 + BaseTheory 抽象基类 |
| `src/theories/__init__.py` | 创建 | 理论注册表 + 自动发现 + get_enabled_theories |
| `src/theories/saussure.py` | 创建 | 索绪尔能指提取（从 prompts.py 迁移） |
| `src/theories/peirce_barthes.py` | 创建 | 皮尔士分类 + 巴特神话（从 prompts.py 迁移） |
| `src/theories/hall.py` | 创建 | 霍尔编码/解码（从 prompts.py 迁移） |
| `src/dashboard.py` | 创建 | Dashboard 卡片网格渲染引擎 |
| `src/orchestrator.py` | 修改 | 改为遍历注册表执行，传递 context |
| `app.py` | 重写 | Dashboard 布局入口（上传区 + 卡片网格 + 侧边栏） |

---

### Task 1: 创建理论基类

**Files:**
- Create: `src/theories/base.py`

- [ ] **Step 1: 创建数据类和抽象基类**

```python
"""Theory plugin base classes."""

from dataclasses import dataclass, field
from abc import ABC, abstractmethod


@dataclass
class Finding:
    """A single key finding displayed on the card."""
    label: str          # e.g. "角色服饰"
    value: str          # e.g. "和服→传统/身份认同"


@dataclass
class CardData:
    """Data a theory returns for dashboard card rendering."""
    title: str = ""
    findings: list[Finding] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    detail_md: str = ""


class BaseTheory(ABC):
    """Abstract base for a semiotic/visual analysis theory module."""

    name: str = ""
    icon: str = ""
    category: str = ""       # "符号学" / "视觉分析" / "传播学"
    description: str = ""

    @abstractmethod
    def build_prompt(self, context: dict | None = None) -> str:
        """Build the prompt to send to the vision model."""

    @abstractmethod
    def parse_response(self, raw: dict) -> dict:
        """Parse and validate the LLM response for this theory."""

    @abstractmethod
    def render_card(self, data: dict) -> CardData:
        """Convert parsed data into card summary for dashboard display."""
```

- [ ] **Step 2: 验证导入**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.theories.base import BaseTheory, CardData, Finding; print('OK')"`

Expected: `OK`

---

### Task 2: 创建理论注册表

**Files:**
- Create: `src/theories/__init__.py`

**Prerequisite:** Task 3-5 中的具体理论类必须先创建完成。注册表在文件末尾显式导入并实例化各理论。

- [ ] **Step 1: 创建注册表（显式注册，无装饰器）**

```python
"""Theory registry — all semiotic analysis modules."""
from .base import BaseTheory

_theories: list[BaseTheory] = []


def register(theory: BaseTheory) -> BaseTheory:
    """Register a theory module. Use as decorator or direct call."""
    _theories.append(theory)
    return theory


def get_all_theories() -> list[BaseTheory]:
    """Return all registered theories in registration order."""
    return list(_theories)


def get_enabled_theories(enabled_ids: set[str] | None = None) -> list[BaseTheory]:
    """Return theories filtered by their category/name IDs, or all if None."""
    all_theories = get_all_theories()
    if enabled_ids is None:
        return all_theories
    return [t for t in all_theories if t.name in enabled_ids]
```

- [ ] **Step 2: 在具体理论文件中注册**

在 Task 3-5 完成后，`src/theories/__init__.py` 末尾追加导入，触发注册：

```python
# Auto-discover: import triggers @register
from .saussure import SaussureTheory  # noqa: F401
from .peirce_barthes import PeirceBarthesTheory  # noqa: F401
from .hall import HallTheory  # noqa: F401
```

---

### Task 3: 创建索绪尔理论模块

**Files:**
- Create: `src/theories/saussure.py`

从 `src/prompts.py` 迁移 `SIGNIFIER_PROMPT`，从 `src/parser.py` 的 `validate_stage1` 迁移校验逻辑。

- [ ] **Step 1: 实现 SaussureTheory**

```python
"""Saussure — Signifier extraction."""
from .base import BaseTheory, CardData, Finding
from src.parser import validate_stage1  # reuse existing validation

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
    icon = "\U0001F3F7"  # 🏷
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
```

- [ ] **Step 2: 验证导入**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.theories.saussure import SaussureTheory; t = SaussureTheory(); print(t.name); print(t.build_prompt()[:50])"`

Expected: prints name and first 50 chars of prompt

---

### Task 4: 创建皮尔士+巴特理论模块

**Files:**
- Create: `src/theories/peirce_barthes.py`

从 `src/prompts.py` 迁移 `SIGNIFIED_PROMPT`，从 `src/parser.py` 的 `validate_stage2` 迁移校验。

- [ ] **Step 1: 实现 PeirceBarthesTheory**

```python
"""Peirce + Barthes — Signified analysis."""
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
    icon = "\U0001F4D6"  # 📖
    category = "符号学"
    description = "皮尔士符号三分法 + 巴特神话分析 + 跨文化语境对比"

    def build_prompt(self, context: dict | None = None) -> str:
        import json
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
```

- [ ] **Step 2: 验证导入**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.theories.peirce_barthes import PeirceBarthesTheory; t = PeirceBarthesTheory(); print(t.name)"`

Expected: `皮尔士 + 巴特 · 所指分析`

---

### Task 5: 创建霍尔理论模块

**Files:**
- Create: `src/theories/hall.py`

从 `src/prompts.py` 迁移 `HALL_DECODING_PROMPT`，从 `src/parser.py` 的 `validate_stage3` 迁移校验。

- [ ] **Step 1: 实现 HallTheory**

```python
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
    icon = "\U0001F4E1"  # 📡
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
```

- [ ] **Step 2: 验证导入**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.theories.hall import HallTheory; t = HallTheory(); print(t.name)"`

Expected: `霍尔 · 编码/解码`

---

### Task 6: 补全注册表导入

**Files:**
- Modify: `src/theories/__init__.py`

在 `__init__.py` 末尾添加导入行，触发各理论注册。

- [ ] **Step 1: 添加自注册导入**

将 `src/theories/__init__.py` 完整内容替换为：

```python
"""Theory registry — all semiotic analysis modules."""
from .base import BaseTheory, CardData, Finding

_theories: list[BaseTheory] = []


def get_all_theories() -> list[BaseTheory]:
    return list(_theories)


def get_enabled_theories(enabled_ids: set[str] | None = None) -> list[BaseTheory]:
    all_theories = get_all_theories()
    if enabled_ids is None:
        return all_theories
    return [t for t in all_theories if t.name in enabled_ids]


# Auto-discover: import and instantiate each theory module
from .saussure import SaussureTheory  # noqa: E402
from .peirce_barthes import PeirceBarthesTheory  # noqa: E402
from .hall import HallTheory  # noqa: E402

_theories.extend([
    SaussureTheory(),
    PeirceBarthesTheory(),
    HallTheory(),
])
```

- [ ] **Step 2: 验证注册表**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.theories import get_all_theories; ts = get_all_theories(); print(len(ts)); [print(t.name) for t in ts]"`

Expected: `3` followed by three theory names

---

### Task 7: 重构编排器

**Files:**
- Modify: `src/orchestrator.py`

将 `run_stage1/2/3` 替换为通用的 `run_theory()` 和 `run_pipeline()`，遍历注册表。

- [ ] **Step 1: 重写 orchestrator.py**

```python
"""Analysis pipeline orchestrator — iterates theory registry via Qwen-VL."""

import base64
import json
import os
from openai import OpenAI
from src.theories import get_enabled_theories, BaseTheory
from src.parser import extract_json


def _build_client(api_key: str) -> OpenAI:
    return OpenAI(
        api_key=api_key,
        base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
    )


def _encode_image(image_bytes: bytes, mime_type: str) -> str:
    b64 = base64.b64encode(image_bytes).decode("utf-8")
    return f"data:{mime_type};base64,{b64}"


def _call_vision(client: OpenAI, system_prompt: str, image_url: str, temperature: float = 0.3) -> str:
    model = os.getenv("VISION_MODEL", "qwen-vl-plus")
    last_error = None
    for attempt in range(2):
        try:
            response = client.chat.completions.create(
                model=model,
                max_tokens=4096,
                temperature=temperature,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": [
                            {"type": "image_url", "image_url": {"url": image_url}},
                            {"type": "text", "text": "请按上述指令分析这张图像，返回纯 JSON。"},
                        ],
                    },
                ],
            )
            return response.choices[0].message.content or ""
        except Exception as e:
            last_error = e
            msg = str(e).lower()
            if "timeout" in msg or "timed out" in msg or "connection" in msg:
                if attempt == 0:
                    continue
            break

    msg = str(last_error) if last_error else "未知错误"
    if "quota" in msg.lower() or "insufficient" in msg.lower() or "balance" in msg.lower():
        raise RuntimeError("API 配额不足，请检查 DashScope 账户余额。")
    if "auth" in msg.lower() or "unauthorized" in msg.lower() or "invalid" in msg.lower():
        raise RuntimeError("API Key 无效，请检查 DASHSCOPE_API_KEY。")
    if "timeout" in msg.lower() or "timed out" in msg.lower():
        raise RuntimeError("API 请求超时，请稍后重试。")
    raise RuntimeError(f"API 调用失败：{last_error}")


def run_theory(theory: BaseTheory, client: OpenAI, image_url: str, context: dict) -> dict:
    """Execute a single theory: prompt → API → parse → return dict."""
    prompt = theory.build_prompt(context)
    raw = _call_vision(client, prompt, image_url)
    data = extract_json(raw)
    return theory.parse_response(data)


def run_pipeline(image_bytes: bytes, mime_type: str, api_key: str,
                 enabled_ids: set[str] | None = None) -> dict[str, dict]:
    """Execute all enabled theories in registration order, passing context forward.

    Returns:
        Dict mapping theory.name -> parsed result dict.
    """
    client = _build_client(api_key)
    image_url = _encode_image(image_bytes, mime_type)
    theories = get_enabled_theories(enabled_ids)

    context: dict = {}
    results: dict[str, dict] = {}

    for theory in theories:
        try:
            result = run_theory(theory, client, image_url, context)
            results[theory.name] = result
            # Accumulate context: merge signs array forward
            if "signs" in result:
                context["signs"] = result["signs"]
            context.update(result)
        except Exception as e:
            results[theory.name] = {"_error": str(e)}

    return results
```

- [ ] **Step 2: 验证导入**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.orchestrator import run_pipeline; print('OK')"`

Expected: `OK`

---

### Task 8: 创建 Dashboard 渲染器

**Files:**
- Create: `src/dashboard.py`

- [ ] **Step 1: 实现卡片渲染函数**

```python
"""Dashboard card grid renderer for Streamlit."""
import streamlit as st
from src.theories.base import CardData

_CARD_CSS = """
<style>
.semiotic-card {
    border: 1px solid #e0e0e0;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
    background: #fafafa;
    height: 100%;
}
.semiotic-card h4 {
    margin-top: 0;
    margin-bottom: 8px;
    font-size: 1rem;
}
.semiotic-finding {
    margin-bottom: 6px;
    font-size: 0.9rem;
}
.semiotic-finding .label {
    font-weight: 600;
    color: #333;
}
.semiotic-finding .value {
    color: #555;
    display: block;
    padding-left: 4px;
}
.semiotic-keyword {
    display: inline-block;
    background: #e8e8e8;
    border-radius: 12px;
    padding: 2px 10px;
    margin: 2px 4px 2px 0;
    font-size: 0.78rem;
    color: #555;
}
</style>
"""


def render_card_grid(cards: list[CardData], cols: int = 3):
    """Render a grid of semiotic analysis cards."""
    st.markdown(_CARD_CSS, unsafe_allow_html=True)

    for i in range(0, len(cards), cols):
        row_cards = cards[i:i + cols]
        columns = st.columns(cols)
        for j, card in enumerate(row_cards):
            with columns[j]:
                _render_one_card(card)


def _render_one_card(card: CardData):
    """Render a single theory card with findings and keyword tags."""
    # Card header
    st.markdown(f"<div class='semiotic-card'>", unsafe_allow_html=True)
    st.markdown(f"#### {card.title}")

    # Findings (2-3 items)
    for f in card.findings:
        st.markdown(
            f"<div class='semiotic-finding'>"
            f"<span class='label'>{f.label}</span>"
            f"<span class='value'>{f.value}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )

    # Keyword tags
    if card.keywords:
        tags_html = " ".join(
            f"<span class='semiotic-keyword'>{kw}</span>" for kw in card.keywords
        )
        st.markdown(f"<div style='margin-top:8px;'>{tags_html}</div>", unsafe_allow_html=True)

    # Expandable detail
    if card.detail_md:
        with st.expander("查看详情"):
            st.markdown(card.detail_md)

    st.markdown("</div>", unsafe_allow_html=True)


def render_upload_zone():
    """Render the top-center upload area."""
    st.markdown(
        "<div style='text-align:center; padding: 20px 0 10px 0;'>"
        "<p style='color:#888; font-size:0.9rem;'>"
        "上传一张动漫/媒介图片，AI 自动完成多维度符号学分析</p>"
        "</div>",
        unsafe_allow_html=True,
    )
```

- [ ] **Step 2: 验证导入**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.dashboard import render_card_grid, render_upload_zone; print('OK')"`

Expected: `OK`

---

### Task 9: 重写 app.py 为 Dashboard 入口

**Files:**
- Write: `app.py` (完全替换)

- [ ] **Step 1: 重写 app.py**

```python
"""符号之眼 · Semiotic Eye — Dashboard Web UI."""

import time
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import os
import streamlit as st

from src.orchestrator import run_pipeline
from src.theories import get_all_theories
from src.dashboard import render_card_grid, render_upload_zone

load_dotenv()

st.set_page_config(page_title="符号之眼 · Semiotic Eye", layout="wide")

DATA_DIR = Path("data")


def list_saved_analyses() -> list[dict]:
    DATA_DIR.mkdir(exist_ok=True)
    files = []
    for f in sorted(DATA_DIR.glob("*.json"), reverse=True):
        try:
            name = f.stem
            ts_str = name[:15]
            ts = datetime.strptime(ts_str, "%Y%m%d_%H%M%S")
            display_name = name[16:] if len(name) > 16 else name
            files.append({
                "path": f,
                "timestamp": ts,
                "display": f"{ts.strftime('%m-%d %H:%M')}  {display_name}",
            })
        except (ValueError, IndexError):
            files.append({
                "path": f,
                "timestamp": datetime.fromtimestamp(f.stat().st_mtime),
                "display": f.name,
            })
    return files


# --- Session state ---
if "history_file" not in st.session_state:
    st.session_state["history_file"] = None

all_theories = get_all_theories()

# --- Sidebar ---
with st.sidebar:
    st.title("符号之眼")
    st.caption("Semiotic Eye")

    st.subheader("上传图片")
    uploaded_file = st.file_uploader(
        "选择图片",
        type=["png", "jpg", "jpeg", "webp"],
        label_visibility="collapsed",
    )

    st.divider()

    st.subheader("理论维度")
    enabled_names = []
    for t in all_theories:
        if st.checkbox(f"{t.icon} {t.name}", value=True, help=t.description):
            enabled_names.append(t.name)

    st.divider()

    analyze_btn = st.button("开始分析", type="primary", use_container_width=True)

    st.divider()

    with st.expander("历史记录"):
        saved = list_saved_analyses()
        if not saved:
            st.caption("暂无历史分析记录")
        else:
            for item in saved:
                if st.button(item["display"], key=f"hist_{item['path'].stem}"):
                    st.session_state["history_file"] = str(item["path"])
            st.caption(f"共 {len(saved)} 条记录")


# --- Main area ---
st.title("符号之眼 · Semiotic Eye")
st.caption("上传一张动漫/媒介图片，AI 自动完成多维度符号学分析")

history_file = st.session_state.get("history_file")

if uploaded_file:
    image_bytes = uploaded_file.read()
    st.image(image_bytes, caption=uploaded_file.name, width=400)

    if analyze_btn:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            st.error("未配置 DASHSCOPE_API_KEY，请在 `.env` 文件中设置。")
        elif not enabled_names:
            st.warning("请至少选择一个分析维度。")
        else:
            progress = st.progress(0, "准备分析...")
            status = st.status("运行分析管线...", expanded=True)

            try:
                mime = f"image/{uploaded_file.type.split('/')[-1]}"
                total = len(enabled_names)

                # Run pipeline once for all enabled theories
                status.write(f"已选 {total} 个理论维度，开始分析...")
                results = run_pipeline(image_bytes, mime, api_key, enabled_ids=set(enabled_names))

                # Build cards from results
                cards = []
                for name in enabled_names:
                    theory_obj = next((t for t in all_theories if t.name == name), None)
                    parsed = results.get(name, {})
                    if theory_obj and isinstance(parsed, dict) and not parsed.get("_error"):
                        try:
                            card = theory_obj.render_card(parsed)
                            cards.append(card)
                        except Exception:
                            pass

                progress.progress(100, "分析完成")
                time.sleep(0.3)
                status.update(label="分析完成", state="complete")

                # Save to data/
                DATA_DIR.mkdir(exist_ok=True)
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                safe_name = "".join(c if c.isalnum() else "_" for c in uploaded_file.name)
                out_path = DATA_DIR / f"{timestamp}_{safe_name}.json"
                out_path.write_text(json.dumps(results, ensure_ascii=False, indent=2), encoding="utf-8")

                st.session_state["history_file"] = None

                # Render card grid
                st.markdown("---")
                st.subheader(f"分析结果（{len(cards)} 个维度）")
                if cards:
                    render_card_grid(cards, cols=3)

                # Export: full JSON download
                st.download_button(
                    "下载完整报告 (JSON)",
                    data=json.dumps(results, ensure_ascii=False, indent=2),
                    file_name=f"{timestamp}_{safe_name}.json",
                    mime="application/json",
                )

            except Exception as e:
                status.update(label="分析失败", state="error")
                st.error(f"分析过程出错：{e}")

elif history_file and Path(history_file).exists():
    try:
        saved_data = json.loads(Path(history_file).read_text(encoding="utf-8"))
        cards = []
        for theory_name, theory_data in saved_data.items():
            theory_obj = next((t for t in all_theories if t.name == theory_name), None)
            if theory_obj and isinstance(theory_data, dict) and not theory_data.get("_error"):
                try:
                    card = theory_obj.render_card(theory_data)
                    cards.append(card)
                except Exception:
                    pass
        st.info(f"正在查看历史分析：{Path(history_file).name}")
        if cards:
            render_card_grid(cards, cols=3)
        else:
            st.json(saved_data)
        st.download_button(
            "下载 JSON",
            data=json.dumps(saved_data, ensure_ascii=False, indent=2),
            file_name=Path(history_file).name,
            mime="application/json",
            key="hist_json",
        )
    except Exception as e:
        st.error(f"加载历史记录失败：{e}")

else:
    st.info("在左侧上传一张动漫/媒介图片，勾选理论维度，然后点击「开始分析」。")
    st.markdown("### 理论覆盖")
    for t in all_theories:
        st.markdown(f"- **{t.icon} {t.name}**：{t.description}")
```

- [ ] **Step 2: 验证语法**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "import ast; ast.parse(open('app.py', encoding='utf-8').read()); print('Syntax OK')"`

Expected: `Syntax OK`

- [ ] **Step 3: 验证完整导入链**

Run: `cd "C:/Users/10254/Desktop/Azraels working/semiotic eye" && .venv/Scripts/python.exe -c "from src.theories.base import BaseTheory, CardData, Finding; from src.theories import get_all_theories; ts = get_all_theories(); print(f'{len(ts)} theories loaded'); from src.dashboard import render_card_grid; from src.orchestrator import run_pipeline; print('All imports OK')"`

Expected: `3 theories loaded` then `All imports OK`

---

### Task 10: 提交

- [ ] **Step 1: 提交所有变更**

```bash
cd "C:/Users/10254/Desktop/Azraels working/semiotic eye"
git add src/theories/ src/dashboard.py src/orchestrator.py app.py docs/
git commit -m "feat: dashboard card UI + theory plugin architecture"
```
