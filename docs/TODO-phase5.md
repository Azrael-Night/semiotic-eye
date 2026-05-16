# Phase 5 — 待办改进清单

> 日期: 2026-05-16
> 状态: 待规划

---

## 代码质量

### 3. Widget key 去碰撞
- `chat_card_{card.title}_{delay}` — 同名片理论或同位置卡片可能 key 冲突
- `del_{t.get('_filename', '')}` — `_filename` 缺失时退化为空串
- 建议: key 加入 hash 或 id() 后缀

### 4. 静默异常处理
- `app.py` 多处 `except Exception: pass` 无日志
- `src/theories/__init__.py` `_scan_user_theories()` 静默跳过损坏 JSON
- 建议: 至少 `st.warning()` 或 `print()` 通知

### 5. CSS 色彩对齐
- 杂志视图用纯灰度 (`#6b6b6b`, `#c0c0c0`)，主题是暖灰 (`#8a8578`, `#c0b8a8`)
- 对话面板 `#0d0d0d` 过暗，绿色 badge 不协调
- 建议: 替换为 Ink-Scholar 暖灰色系 + 金色 badge

---

## 用户体验

### 6. 分析管线实时进度
- 现在是全部理论分析完才一次性显示卡片
- 改进: `run_pipeline` 中逐个理论完成后 yield 结果，app.py 用 `st.empty()` 逐步渲染
- 预估: ~30 行变更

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
