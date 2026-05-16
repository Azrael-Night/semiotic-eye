# 符号之眼 v0.3 — Phase 4 专业版 设计文档

> 状态: 已完成
> 日期: 2026-05-16
> 版本: v0.3-design

## 一、目标

在 v0.2 Dashboard 重构基础上，新增三项专业版功能：

1. **杂志式报告渲染** — 应用内全屏杂志排版报告
2. **对话式追问分析** — 全局 + 卡内双模式追问
3. **用户自定义理论** — JSON 编辑器 + 自动注册

## 二、架构

```
app.py (入口，新增三种视图切换)
    │
    ├── src/magazine.py            # 杂志报告渲染引擎 [新增]
    ├── src/chat.py                # 对话追问模块 [新增]
    ├── src/theory_builder.py      # 用户自定义理论管理 [新增]
    ├── src/theories/
    │   ├── registry.py (__init__) # 修改：新增 user_theories 扫描
    │   ├── base.py                # 基类接口 (不变)
    │   ├── user_theory.py         # 用户理论动态类 [新增]
    │   └── ...
    ├── src/dashboard.py           # Dashboard 卡片渲染 (不变)
    ├── src/orchestrator.py        # 分析编排器 (不变)
    ├── src/parser.py              # JSON 提取 (不变)
    └── src/renderer.py            # Markdown 报告 (保留)
```

## 三、功能设计

### 3.1 杂志报告 (`src/magazine.py`)

**入口：** Dashboard 分析完成后，卡片网格上方显示「杂志视图」按钮。
**退出：** 顶部导航栏「← 返回 Dashboard」按钮。

**布局结构（自上而下）：**
- 封面区：缩略图（左）+ 标题/日期/维度列表（右）
- 理论章节区：每个已执行理论一个 section，含 icon + 名称 + 2-3 条发现 + 可折叠完整详情
- 底部综合区：所有理论关键词交集摘要
- 导出按钮：Markdown / JSON

**实现类：**
```python
class MagazineRenderer:
    def render_cover(image_bytes, timestamp, theory_names) -> str  # HTML
    def render_theory_section(theory_name, card_data, detail_md) -> str
    def render_synthesis(all_results) -> str
    def render_full(results, image_bytes) -> str  # 完整杂志 HTML
```

CSS 使用 Ink-Scholar 色彩体系（金/墨色），两栏自适应，首字下沉，色条装饰。

### 3.2 对话追问 (`src/chat.py`)

**两种模式：**

| 模式 | 入口 | 上下文 |
|------|------|--------|
| 全局对话 | 卡片网格下方「追问分析」面板 | 所有理论结果摘要（每理论 ≤200 字） |
| 卡内追问 | 每张卡片底部按钮 | 该理论的完整 prompt + 完整结果 |

**ChatSession 类：**
```python
class ChatSession:
    messages: list[dict]     # 对话历史（最多 10 轮）
    def send(user_msg, system_context, image_url=None) -> str
    def clear()
    def get_summary() -> str  # 用于构建 system prompt
```

- 复用 `orchestrator._build_client` 创建 Qwen-VL 客户端
- system_prompt 包含：角色设定 + 分析上下文 + 对话历史摘要
- 流式或非流式取决于响应速度

**UI 交互：**
- 全局：`st.chat_input` + `st.chat_message` 原生组件
- 卡内：按钮点击 → 设置 chat_context → 页面滚动到全局聊天 → 预填充上下文标签

### 3.3 理论构建器 (`src/theory_builder.py`)

**用户理论 JSON Schema：**
```json
{
  "name": "理论名称",
  "icon": "emoji",
  "category": "符号学 / 视觉分析 / 传播学",
  "description": "一句话说明",
  "system_prompt": "完整的 system prompt，可引用 {context} 占位符",
  "output_schema": { "field1": "description", ... }
}
```

**UI：**
- 侧边底部「自定义理论」expander
- 内含 `st.text_area` JSON 编辑器
- 「验证并保存」按钮 → `user_theories/<slug>.json`
- 已保存理论列表，支持删除

**自动注册：**
- `theories/__init__.py` 新增 `_scan_user_theories()`
- 启动时扫描 `user_theories/*.json`
- 动态创建 `UserTheory(BaseTheory)` 实例，加入注册表
- `output_schema` 用于自动生成 `parse_response`（设置默认值）

### 3.4 `app.py` 变更

新增 session state：
- `view_mode`: `"dashboard"` | `"magazine"`
- `chat_context`: `dict | None` — 卡内追问的预填充上下文
- `show_theory_builder`: `bool`

视图路由：
```
分析完成 → dashboard (默认，卡片网格)
         → magazine (按钮切换，全屏报告)
         → 追问面板 (卡片网格下方的全局聊天 + 卡内按钮)
```

## 四、文件变更清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `src/magazine.py` | 新增 | 杂志报告渲染引擎，~150 行 |
| `src/chat.py` | 新增 | 对话追问模块，~120 行 |
| `src/theory_builder.py` | 新增 | 用户自定义理论管理，~100 行 |
| `src/theories/user_theory.py` | 新增 | UserTheory 动态类，~40 行 |
| `src/theories/__init__.py` | 修改 | 新增 user_theories 扫描 |
| `user_theories/.gitkeep` | 新增 | 用户理论目录 |
| `static/theme.css` | 修改 | 新增杂志/聊天/构建器样式 |
| `app.py` | 修改 | 新增视图切换 + 构建器面板 |

## 五、设计决策

- **不做独立 HTML 导出**：用户选择应用内全屏视图，导出沿用现有 JSON/Markdown
- **不做流式聊天**：Qwen-VL 调用已有 2-5s 延迟，流式收益有限
- **不做在线理论市场**：JSON 编辑器已满足单用户需求
- **不修改编排器**：聊天直接调用 Qwen-VL，不经过 `run_pipeline`
