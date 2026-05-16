# 符号之眼 · Semiotic Eye

LLM 驱动的多模态符号学分析工作台。上传一张动漫/媒介图片，AI 自动从索绪尔、皮尔士、巴特、霍尔四种符号学理论视角进行深度分析，生成结构化报告。

## 可以用来干什么

- **动漫/游戏视觉分析** — 解读角色设计、场景构图中的符号系统与文化编码
- **广告/海报符号学批评** — 解构商业视觉中的意识形态与神话建构
- **跨文化媒介研究** — 对比同一视觉符号在日本与中国语境下的不同解码
- **学术教学辅助** — 为符号学、传播学、文化研究课程提供直观的演示工具
- **内容创作参考** — 了解视觉元素的符号学含义，辅助创作决策

## 理论覆盖

| 理论家 | 分析维度 | 说明 |
|--------|----------|------|
| 索绪尔 (Saussure) | 能指提取 | 识别图像中的视觉符号载体 |
| 皮尔士 (Peirce) | 符号三分法 | 像似符号 / 指示符号 / 规约符号 |
| 巴特 (Barthes) | 神话分析 | 揭示文化建构如何被"自然化" |
| 霍尔 (Hall) | 编码/解码 | 主导式 → 协商式 → 对抗式三种受众立场 |

## 项目结构

```
semiotic eye/
├── app.py                     # Streamlit Web UI 主入口
├── pyproject.toml             # 项目配置与依赖声明
├── .env                       # API Key 配置（不入库）
├── .env.template              # 环境变量模板
├── .gitignore                 # Git 忽略规则
├── README.md                  # 本文件
├── data/                      # 分析结果存档目录
│   └── .gitkeep
└── src/
    ├── __init__.py             # 包初始化
    ├── orchestrator.py        # 三阶段分析管线编排
    ├── prompts.py             # 各阶段 LLM 提示词模板
    ├── parser.py              # JSON 提取与校验
    └── renderer.py            # Markdown 报告渲染
```

## 快速开始

### 环境要求

- Python ≥ 3.11
- [DashScope](https://dashscope.aliyun.com/) API Key（使用 Qwen-VL 多模态模型）

### 安装与配置

```bash
# 1. 克隆项目
cd "semiotic eye"

# 2. 创建虚拟环境
python -m venv .venv
.venv\Scripts\activate     # Windows
# source .venv/bin/activate  # macOS / Linux

# 3. 安装依赖
pip install streamlit openai python-dotenv

# 4. 配置 API Key
cp .env.template .env
# 编辑 .env，填入你的 DashScope API Key
```

### 运行

```bash
streamlit run app.py
```

浏览器访问 `http://localhost:8501`，上传图片即可开始分析。

### 配置项

`.env` 文件支持的变量：

| 变量 | 说明 | 默认值 |
|------|------|--------|
| `DASHSCOPE_API_KEY` | DashScope API 密钥（必填） | — |
| `VISION_MODEL` | 视觉模型名称 | `qwen-vl-plus` |

## 使用流程

1. 在左侧上传一张图片（PNG/JPG/WebP）
2. 勾选需要启用的分析维度（默认全选）
3. 点击「开始分析」
4. 等待三阶段管线执行完毕（约 10-30 秒）
5. 查看生成的符号学分析报告
6. 可导出为 JSON 或 Markdown 文件

历史分析记录会自动保存到 `data/` 目录，可在侧边栏「历史记录」中回溯查看。
