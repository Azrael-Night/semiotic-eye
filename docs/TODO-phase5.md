# Phase 5 — 待办改进清单

> 日期: 2026-05-16
> 状态: 进行中 — 代码质量三项已完成

---

## 代码质量

### 3. Widget key 去碰撞 ✅ (e7ec368)
- `chat_card_{hash(card.title)}_{delay}` — hash 确保唯一性
- `del_{hash(t['name'])}` — fallback 防止空串

### 4. 静默异常处理 ✅ (c2acca6)
- `app.py` 4 处 → `st.warning()` + 异常信息
- `theory_builder.py` → `print(..., sys.stderr)`
- `theories/__init__.py` → `print(..., sys.stderr)`

### 5. CSS 色彩对齐 ✅ (5f207c4)
- 纯灰度 → Ink-Scholar 暖灰 (`#8a8578`, `#c0b8a8`, `#b0a898`)
- 对话 badge 绿色 → 金色半透明
- 对话面板 `#0d0d0d` → `#141418`
- magazine-tag 增加 hover 过渡动画

---

## 用户体验

### 6. 分析管线实时进度 ✅ (f12e77f)
- `orchestrator.py` 新增 `run_pipeline_iter` 生成器，逐理论 yield
- `app.py` 用 `st.empty()` + `results_container.container()` 逐步渲染
- 进度条实时更新 `已分析 i/total 个维度`

### 7. Markdown 报告导出
- 目前只导出 JSON，利用 `src/renderer.py` 生成 Markdown 下载
- 在导出区增加「下载 Markdown」按钮

### 8. 历史记录管理
- 删除单条记录 (删除 `data/*.json`)
- 批量清空
- 给记录加备注名

### 9. 历史记录支持杂志视图
- 点击历史记录后，也出现「杂志视图」按钮
- 需要在 `elif history_file` 分支存储 `_last_results`

---

## 功能扩展

### 10. 图片 URL 输入
- 侧边新增 `st.text_input` 输入图片 URL
- 用 `requests.get()` 下载，其余流程不变

### 11. 综合分析摘要
- 所有理论完成后，额外调用 Qwen-VL 生成跨维度综合结论
- 显示在卡片网格上方或杂志报告底部

### 12. 理论预设配置
- 「动漫模式」「摄影模式」「广告模式」「电影模式」
- 每种模式预设不同的理论 checkbox 默认值
- 一键切换全选/全不选

### 13. Phase X 部署
- GitHub 公开仓库 + Streamlit Cloud
- API Key → Secrets
- 详见设计文档: `docs/superpowers/specs/2026-05-15-dashboard-theory-plugin-design.md` 第八节
