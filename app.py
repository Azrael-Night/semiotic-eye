"""符号之眼 · Semiotic Eye — Streamlit Web UI."""

import time
import json
from pathlib import Path
from dotenv import load_dotenv
import os
import streamlit as st

from src.orchestrator import run_stage1, run_stage2, run_stage3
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
    enable_signifier = st.checkbox("索绪尔 (能指提取)", value=True)
    enable_signified = st.checkbox("皮尔士 + 巴特 (所指分析)", value=True)
    enable_hall = st.checkbox("霍尔 (编码/解码)", value=True)

    st.divider()

    analyze_btn = st.button("开始分析", type="primary", use_container_width=True)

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
    image_bytes = uploaded_file.read()
    st.image(image_bytes, caption=uploaded_file.name, use_container_width=True)

    if analyze_btn:
        api_key = os.getenv("DASHSCOPE_API_KEY")
        if not api_key:
            st.error("未配置 DASHSCOPE_API_KEY，请在 `.env` 文件中设置。")
        elif not enable_signifier and not enable_signified and not enable_hall:
            st.warning("请至少选择一个分析维度。")
        else:
            mime = f"image/{uploaded_file.type.split('/')[-1]}"
            dims = {
                "saussure": enable_signifier,
                "peirce": enable_signified,
                "barthes": enable_signified,
                "hall": enable_hall,
            }

            total_steps = sum([enable_signifier, enable_signified, enable_hall])
            step = 0

            progress = st.progress(0, "准备分析...")
            status = st.status("运行分析管线...", expanded=True)

            stage1_data = None
            stage2_data = None
            stage3_data = {}

            try:
                # --- Stage ①: Signifier extraction ---
                if enable_signifier:
                    step += 1
                    progress.progress(int(step / total_steps * 100), f"Stage ①: 提取能指 ({step}/{total_steps})")
                    status.write("正在提取图像符号能指...")
                    try:
                        stage1_data = run_stage1(image_bytes, mime, api_key)
                        status.write(f"提取到 {len(stage1_data.get('signs', []))} 个能指")
                    except Exception as e:
                        status.update(label="Stage ① 失败", state="error")
                        st.error(f"能指提取失败：{e}")
                        stage1_data = {"signs": [], "_parse_error": str(e)}
                else:
                    stage1_data = {"signs": [], "_skipped": "索绪尔维度已关闭"}

                # --- Stage ②: Signified analysis ---
                if enable_signified and stage1_data.get("signs"):
                    step += 1
                    progress.progress(int(step / total_steps * 100), f"Stage ②: 所指分析 ({step}/{total_steps})")
                    status.write("正在进行皮尔士 + 巴特符号学分析...")
                    try:
                        stage2_data = run_stage2(image_bytes, mime, api_key, stage1_data)
                        status.write("所指分析完成")
                    except Exception as e:
                        status.update(label="Stage ② 失败", state="error")
                        st.error(f"所指分析失败：{e}")
                        stage2_data = stage1_data
                elif not enable_signified:
                    stage2_data = stage1_data
                    status.write("跳过 Stage ②（维度已关闭）")
                else:
                    stage2_data = stage1_data

                # --- Stage ③: Hall decoding ---
                if enable_hall:
                    step += 1
                    progress.progress(int(step / total_steps * 100), f"Stage ③: 霍尔解码 ({step}/{total_steps})")
                    status.write("正在进行霍尔三种解码立场分析...")
                    signs_for_hall = stage2_data if stage2_data.get("signs") else stage1_data
                    try:
                        stage3_data = run_stage3(image_bytes, mime, api_key, signs_for_hall)
                        status.write("霍尔解码分析完成")
                    except Exception as e:
                        status.update(label="Stage ③ 失败", state="error")
                        st.error(f"霍尔解码失败：{e}")
                        stage3_data = {"encoding_intent": "", "dominant_reading": "", "negotiated_reading": "", "oppositional_reading": "", "_error": str(e)}
                else:
                    stage3_data = {"_skipped": "霍尔维度已关闭"}

                progress.progress(100, "分析完成")
                time.sleep(0.3)
                status.update(label="分析完成", state="complete")

                # --- Assemble result ---
                signs = (stage2_data or stage1_data or {}).get("signs", [])
                result = {
                    "signs": signs,
                    "hall_analysis": stage3_data,
                    "meta": {"mime_type": mime, "dimensions": dims},
                }

                # Save to data/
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
