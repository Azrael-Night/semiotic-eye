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
from src.dashboard import render_card_grid, inject_theme

load_dotenv()

st.set_page_config(
    page_title="符号之眼 · Semiotic Eye",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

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
st.title("◈ 符号之眼")
st.caption("Semiotic Eye — 多维度符号学分析工作台")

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
                status.write(f"已选 {len(enabled_names)} 个理论维度，开始分析...")

                # Run pipeline once for all enabled theories
                results = run_pipeline(image_bytes, mime, api_key,
                                       enabled_ids=set(enabled_names))

                # Build cards from results
                cards = []
                for name in enabled_names:
                    theory_obj = next((t for t in all_theories
                                       if t.name == name), None)
                    parsed = results.get(name, {})
                    if theory_obj and isinstance(parsed, dict) and \
                       not parsed.get("_error"):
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
                safe_name = "".join(c if c.isalnum() else "_"
                                    for c in uploaded_file.name)
                out_path = DATA_DIR / f"{timestamp}_{safe_name}.json"
                out_path.write_text(json.dumps(results, ensure_ascii=False,
                                               indent=2), encoding="utf-8")

                st.session_state["history_file"] = None

                # Render card grid
                st.markdown("---")
                st.subheader(f"分析结果 · {len(cards)} 个维度")
                if cards:
                    render_card_grid(cards, cols=3)

                # Export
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
            theory_obj = next((t for t in all_theories
                               if t.name == theory_name), None)
            if theory_obj and isinstance(theory_data, dict) and \
               not theory_data.get("_error"):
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
    st.info("在左侧上传一张动漫或媒介图片，勾选理论维度，点击「开始分析」。")
    st.markdown("## 理论覆盖")
    st.caption("三大门类 · 八种视角")
    for t in all_theories:
        st.markdown(f"- {t.icon} **{t.name}** — _{t.description}_")
