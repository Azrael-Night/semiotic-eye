# 符号之眼 v0.2 — Dashboard 重构 + 理论插件化 设计文档

> 状态: 已确认  
> 日期: 2026-05-15  
> 版本: v0.2-design

## 一、目标

将当前单一报告流的 Streamlit 应用重构为：

1. **Dashboard 卡片式前端** — 凝练的视觉卡片网格，每卡只展示 2-3 条核心发现 + 关键词标签云，其余折叠
2. **理论插件化后台** — 每个符号学/视觉理论模块自包含（prompt + 解析 + 渲染），注册即用
3. **分批扩展理论库** — 先符号学纵深（格雷马斯/艾柯/洛特曼），再视觉分析（格式塔/色彩符号学）

## 二、架构

```
app.py (入口，薄层)
    │
    ├── src/theories/registry.py    # 理论注册中心，自动发现模块
    │       │
    │       ├── src/theories/base.py    # 基类接口
    │       ├── src/theories/saussure.py
    │       ├── src/theories/peirce_barthes.py
    │       ├── src/theories/hall.py
    │       ├── src/theories/greimas.py       [新增]
    │       ├── src/theories/eco.py           [新增]
    │       └── ...
    │
    ├── src/orchestrator.py          # 编排器，遍历注册表执行分析
    ├── src/dashboard.py             # Dashboard 卡片渲染 (新文件)
    ├── src/parser.py                # JSON 提取与校验 (保留)
    └── src/renderer.py             # Markdown 报告渲染 (保留)
```

## 三、理论基类接口

```python
class BaseTheory(ABC):
    name: str          # 中文名称，如 "索绪尔 · 能指所指"
    icon: str          # emoji，如 "🏷"
    category: str      # "符号学" / "视觉分析" / "传播学"
    description: str   # 一句话说明

    def build_prompt(self, image_context: dict) -> str: ...
    def parse_response(self, raw_json: dict) -> dict: ...
    def render_card_summary(self, data: dict) -> CardData: ...
    def render_card_detail(self, data: dict) -> str: ...
```

`CardData`:
- `title`: 卡片标题
- `findings`: list[Finding] — 最多 3 条核心发现（每条的 label + value）
- `keywords`: list[str] — 其余发现的关键词标签
- `detail_md`: str — 点击展开后的完整 Markdown

## 四、Dashboard 布局

### 上传区
- 页面顶部居中的 drag-drop / 点击上传区域
- 上传后显示缩略图

### 卡片网格
- 使用 `st.columns(3)` 实现 3 列网格
- 每张卡片是一块带边框的容器（`st.container` + `st.markdown` 内联 CSS）
- 卡片内容：
  - 顶部：icon + 理论名称
  - 中部：2-3 条核心发现（每条最多两行）
  - 底部：关键词标签云（`st.markdown` 渲染 inline chip）
  - 点击标签或"展开"按钮 → 进入该理论的完整详情

### 侧面板
- 隐式存在，需要时滑出
- 内容：理论选择（默认全选）、历史记录列表、导出按钮

### 导出
- JSON / Markdown / 未来 PDF
- 下载按钮在侧面板底部

## 五、理论扩展路线

### Phase 1 — 架构重构 + Dashboard UI（已完成 ✅）
- [x] 历史记录回溯
- [x] `src/theories/` 目录 + 基类 + 注册表
- [x] 迁移 4 个现有理论到新架构 (saussure, peirce_barthes, hall, 独立化)
- [x] `src/dashboard.py` — 卡片渲染
- [x] `app.py` 重写 — Dashboard 布局
- [x] 卡片 2-3 条发现 + 关键词标签折叠

### Phase 2 — 符号学纵深（已完成 ✅）
- [x] 格雷马斯符号矩阵 (greimas.py)
- [x] 艾柯开放文本 (eco.py)
- [x] 洛特曼文化符号圈 (lotman.py)

### Phase 3 — 视觉分析（已完成 ✅）
- [x] 格式塔视觉原则 (gestalt.py)
- [x] 色彩符号学 (color_semiotics.py)

### Phase 4 — 专业版（已完成 ✅）
- [x] 杂志式报告渲染
- [x] 对话式追问分析
- [x] 理论模块市场 / 用户自定义

## 六、文件变更清单

| 文件 | 操作 | 说明 |
|------|------|------|
| `app.py` | 重写 | Dashboard 布局，薄入口 |
| `src/theories/__init__.py` | 新增 | 注册表 + 自动发现 |
| `src/theories/base.py` | 新增 | 基类 + CardData |
| `src/theories/saussure.py` | 新增 | 迁移 app.py 中索绪尔逻辑 |
| `src/theories/peirce_barthes.py` | 新增 | 迁移+拆分皮尔士与巴特 |
| `src/theories/hall.py` | 新增 | 迁移霍尔逻辑 |
| `src/dashboard.py` | 新增 | Dashboard 卡片渲染引擎 |
| `src/orchestrator.py` | 重构 | 改为遍历注册表 |
| `src/prompts.py` | 重构 | 改为从 theories/ 各模块导出 |
| `src/parser.py` | 保留 | 通用 JSON 工具 |
| `src/renderer.py` | 保留 | Markdown 报告渲染 |

## 七、设计决策

- **不做 React 重写**：Streamlit 在当前阶段足够，columns + expander + 内联 CSS 可实现目标效果
- **不做用户系统**：单用户本地运行，数据存 `data/` 目录
- **API 层不变**：继续使用 DashScope Qwen-VL，`VISION_MODEL` 环境变量可配

## 八、待办：公开部署（Phase X）

### 目标
将应用部署为固定网址的公开站点，任何人可随时访问，不依赖本地终端。

### 方案：Streamlit Community Cloud（免费）

```
GitHub 仓库  ──→  Streamlit Cloud  ──→  https://xxx.streamlit.app
                          │
                     API Key 存为 Secrets
```

### 步骤

1. 将项目推送到 GitHub 公开/私有仓库
2. 前往 [share.streamlit.io](https://share.streamlit.io) 登录，授权 GitHub
3. 点击 "New app"，选择仓库、分支(master)、主文件(app.py)
4. 在 Advanced settings → Secrets 中配置：
   ```
   DASHSCOPE_API_KEY = "sk-xxx"
   VISION_MODEL = "qwen-vl-plus"
   ```
5. 点击 Deploy，等待 2-3 分钟
6. 获得 `https://<your-app>.streamlit.app` 固定网址

### 注意事项
- Streamlit Cloud 免费层：1 个私有应用，Community 资源（共享 CPU），足够轻度使用
- API 费用：DashScope Qwen-VL Plus 按 token 计费，约 ¥0.002/千 token
- 如需限制访问：可在 secrets 中加 `ACCESS_PASSWORD`，在 app.py 中加密码输入验证
- 数据存储：Streamlit Cloud 的 `data/` 目录不持久（重启丢失），可改用云存储
