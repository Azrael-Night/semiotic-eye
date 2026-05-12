"""符号之眼 · Semiotic Eye — Streamlit Web UI."""

import time
import json
from pathlib import Path
from dotenv import load_dotenv
import os
import streamlit as st

from src.orchestrator import run_pipeline
from src.renderer import render_report

load_dotenv()

st.set_page_config(page_title="符号之眼 · Semiotic Eye", layout="wide")

# --- Sidebar ---
with st.sidebar:
    st.title("符号之眼")
    st.caption("Semiotic Eye")

    uploaded_file = st.file_uploader(
        "上传图片",
        type=["png", "jpg", "jpeg", "webp"],
        help="支持 PNG / JPG / JPEG / WebP 格式",
    )

    st.divider()

    st.subheader("分析维度")
    saussure = st.checkbox("索绪尔 (能指/所指)", value=True)
    peirce = st.checkbox("皮尔士 (三元模型)", value=True)
    barthes = st.checkbox("巴特 (神话)", value=True)
    hall_check = st.checkbox("霍尔 (编码/解码)", value=True)

    st.divider()

    analyze_btn = st.button("开始分析", type="primary", use_container_width=True)

    # History section placeholder (Phase 2)
    with st.expander("历史记录"):
        st.caption("Phase 2 将支持历史记录回溯")

# --- Main area ---
st.title("符号之眼 · Semiotic Eye")
st.caption("LLM 驱动的多模态符号学分析工作台 — 索绪尔 × 皮尔士 × 巴特 × 霍尔")

if not uploaded_file:
    st.info("在左侧上传一张动漫/媒介图片，然后点击「开始分析」。")
    st.markdown("### 理论覆盖")
    st.markdown("- **索绪尔**：能指（Signifier）→ 所指（Signified）")
    st.markdown("- **皮尔士**：像似符号 / 指示符号 / 规约符号")
    st.markdown("- **巴特**：神话（Myth）——文化建构的自然化")
    st.markdown("- **霍尔**：主导式 → 协商式 → 对抗式 三种解码立场")
else:
    # Preview uploaded image
    image_bytes = uploaded_file.read()
    st.image(image_bytes, caption=uploaded_file.name, use_container_width=True)

    if analyze_btn:
        api_key = os.getenv("ANTHROPIC_API_KEY")
        if not api_key:
            st.error("未配置 ANTHROPIC_API_KEY，请在 `.env` 文件中设置。")
        else:
            mime = f"image/{uploaded_file.type.split('/')[-1]}"
            dims = {
                "saussure": saussure,
                "peirce": peirce,
                "barthes": barthes,
                "hall": hall_check,
            }

            progress = st.progress(0, "准备分析...")
            status = st.status("运行分析管线...", expanded=True)

            try:
                # Stage ①
                progress.progress(10, "Stage ①: 提取能指...")
                status.write("正在提取图像符号能指...")

                # Full pipeline (stages are sequential inside orchestrator)
                result = run_pipeline(image_bytes, mime, api_key, dims)

                progress.progress(50, "Stage ①② 完成")
                status.write("能指提取 + 所指分析完成")

                progress.progress(80, "Stage ③: 霍尔解码...")
                status.write("霍尔三种解码立场分析中...")

                progress.progress(100, "分析完成")
                status.write("报告生成完毕")
                time.sleep(0.3)

                status.update(label="分析完成", state="complete")

                # Save result to data/
                data_dir = Path("data")
                data_dir.mkdir(exist_ok=True)
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                safe_name = "".join(c if c.isalnum() else "_" for c in uploaded_file.name)
                out_path = data_dir / f"{timestamp}_{safe_name}.json"
                out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

                # Render report
                report = render_report(result)
                st.markdown(report)

                # Export buttons
                col1, col2 = st.columns(2)
                with col1:
                    st.download_button(
                        "导出 JSON",
                        data=json.dumps(result, ensure_ascii=False, indent=2),
                        file_name=f"{timestamp}_{safe_name}.json",
                        mime="application/json",
                    )
                with col2:
                    st.download_button(
                        "导出 Markdown",
                        data=report,
                        file_name=f"{timestamp}_{safe_name}.md",
                        mime="text/markdown",
                    )

            except Exception as e:
                status.update(label="分析失败", state="error")
                st.error(f"分析过程出错：{e}")
