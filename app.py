"""符号之眼 · Semiotic Eye — Dashboard Web UI."""

import time
import base64
import json
from pathlib import Path
from datetime import datetime
from dotenv import load_dotenv
import os
import streamlit as st
import requests

from src.orchestrator import run_pipeline, run_pipeline_iter, run_synthesis
from src.client import build_client, encode_image
from src.theories import get_all_theories
from src.dashboard import render_card_grid, inject_theme
from src.renderer import render_full_report
from src.magazine import MagazineRenderer
from src.chat import ChatSession, build_global_context, build_card_context
from src.theory_builder import (
    THEORY_TEMPLATE, validate_theory_json, save_theory,
    delete_theory, list_user_theories,
)

load_dotenv()

st.set_page_config(
    page_title="符号之眼 · Semiotic Eye",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

inject_theme()

DATA_DIR = Path("data")

MAX_IMAGE_SIZE_MB = 10
MAX_IMAGE_SIZE_BYTES = MAX_IMAGE_SIZE_MB * 1024 * 1024
ALLOWED_MIME_TYPES = {"image/png", "image/jpeg", "image/webp", "image/jpg"}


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

if "view_mode" not in st.session_state:
    st.session_state["view_mode"] = "dashboard"
if "chat_session" not in st.session_state:
    st.session_state["chat_session"] = None
if "chat_context_label" not in st.session_state:
    st.session_state["chat_context_label"] = ""

all_theories = get_all_theories()


def _render_results_area(results, image_bytes, mime, timestamp, enabled_names, synthesis_text=""):
    """Render card grid, export, magazine button, and chat panel."""
    all_theories = get_all_theories()
    api_key = os.getenv("DASHSCOPE_API_KEY")

    # Synthesis summary
    if synthesis_text:
        st.markdown("### 综合分析")
        st.info(synthesis_text)
        st.markdown("---")

    # Build cards
    cards = []
    for name in enabled_names:
        theory_obj = next((t for t in all_theories if t.name == name), None)
        parsed = results.get(name, {})
        if theory_obj and isinstance(parsed, dict) and not parsed.get("_error"):
            try:
                card = theory_obj.render_card(parsed)
                cards.append(card)
            except Exception as e:
                st.warning(f"渲染 {name} 卡片失败：{e}")

    st.markdown("---")
    st.subheader(f"分析结果 · {len(cards)} 个维度")
    if cards:
        render_card_grid(cards, cols=3)

    # Export + Magazine button
    safe_name = "".join(c if c.isalnum() else "_" for c in "analysis")
    col_json, col_md, col_mag = st.columns(3)
    with col_json:
        st.download_button(
            "下载 JSON",
            data=json.dumps(results, ensure_ascii=False, indent=2),
            file_name=f"{timestamp}_{safe_name}.json",
            mime="application/json",
            use_container_width=True,
        )
    with col_md:
        md_report = render_full_report(results, all_theories, safe_name)
        st.download_button(
            "下载 Markdown",
            data=md_report,
            file_name=f"{timestamp}_{safe_name}.md",
            mime="text/markdown",
            use_container_width=True,
        )
    with col_mag:
        if st.button("📰 杂志视图", use_container_width=True, key=f"mag_btn_{timestamp}"):
            st.session_state["view_mode"] = "magazine"
            st.rerun()

    # Chat Panel
    if api_key:
        st.markdown("---")
        st.subheader("💬 追问分析")
        _render_chat_panel(api_key, results, all_theories, image_bytes, mime)


def _render_magazine_view():
    if st.button("← 返回 Dashboard"):
        st.session_state["view_mode"] = "dashboard"
        st.rerun()

    results = st.session_state.get("_last_results")
    if not results:
        st.warning("没有可用的分析结果，请先运行分析。")
        return

    image_b64 = st.session_state.get("_last_image_b64", "")
    timestamp = st.session_state.get("_last_timestamp", "")
    enabled_names = st.session_state.get("_last_enabled_names", [])

    renderer = MagazineRenderer()
    st.markdown(renderer.render_cover(image_b64, timestamp, enabled_names), unsafe_allow_html=True)

    all_keywords = []
    for name in enabled_names:
        theory_obj = next((t for t in get_all_theories() if t.name == name), None)
        if theory_obj is None:
            continue
        data = results.get(name, {})
        if not isinstance(data, dict) or data.get("_error"):
            continue
        try:
            card = theory_obj.render_card(data)
            all_keywords.extend(card.keywords)
            st.markdown(
                renderer.render_theory_section(
                    theory_obj.icon, theory_obj.name, theory_obj.category,
                    card.detail_md, card.keywords,
                ),
                unsafe_allow_html=True,
            )
        except Exception as e:
            st.warning(f"渲染 {theory_obj.name} 杂志段落失败：{e}")

    unique_kw = list(dict.fromkeys(all_keywords))
    st.markdown(renderer.render_synthesis(unique_kw, len(enabled_names)), unsafe_allow_html=True)
    st.markdown(renderer.render_footer(), unsafe_allow_html=True)


def _render_chat_panel(api_key, results, all_theories, image_bytes, mime):
    ctx_label = st.session_state.get("chat_context_label", "")
    if ctx_label:
        st.markdown(
            f"<div class='chat-context-badge'>📌 正在追问：{ctx_label}</div>",
            unsafe_allow_html=True,
        )
        if st.button("清除上下文", key="clear_chat_ctx"):
            st.session_state["chat_context_label"] = ""
            st.session_state["chat_session"] = None
            st.rerun()

    if not api_key:
        return

    if st.session_state.get("chat_session") is None:
        if ctx_label:
            theory_obj = next((t for t in all_theories if t.name == ctx_label), None)
            if theory_obj:
                ctx = build_card_context(
                    theory_obj.name,
                    theory_obj.build_prompt(),
                    results.get(theory_obj.name, {}),
                )
            else:
                ctx = build_global_context(results, all_theories)
        else:
            ctx = build_global_context(results, all_theories)

        image_url = encode_image(image_bytes, mime)
        st.session_state["chat_session"] = ChatSession(api_key, ctx, image_url)

    chat = st.session_state["chat_session"]
    for msg in chat.get_history():
        with st.chat_message(msg["role"]):
            st.write(msg["content"])

    if user_input := st.chat_input("对分析结果提问..."):
        with st.chat_message("user"):
            st.write(user_input)
        with st.chat_message("assistant"):
            with st.spinner("思考中..."):
                reply = chat.send(user_input)
            st.write(reply)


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

    st.caption("或粘贴图片链接")
    image_url = st.text_input(
        "图片 URL",
        placeholder="https://example.com/image.jpg",
        label_visibility="collapsed",
        key="img_url",
    )

    st.divider()

    st.subheader("理论维度")

    # Preset buttons
    presets = {
        "🎬 动漫": ["索绪尔 · 能指提取", "皮尔士 + 巴特 · 所指分析", "格雷马斯 · 符号矩阵",
                    "艾柯 · 开放文本", "格式塔 · 视觉原则", "色彩符号学"],
        "📷 摄影": ["索绪尔 · 能指提取", "皮尔士 + 巴特 · 所指分析", "霍尔 · 编码/解码",
                    "格式塔 · 视觉原则", "色彩符号学"],
        "📢 广告": ["索绪尔 · 能指提取", "皮尔士 + 巴特 · 所指分析", "霍尔 · 编码/解码",
                    "格雷马斯 · 符号矩阵", "洛特曼 · 符号圈"],
        "🎥 电影": ["索绪尔 · 能指提取", "格雷马斯 · 符号矩阵", "艾柯 · 开放文本",
                    "洛特曼 · 符号圈", "格式塔 · 视觉原则", "色彩符号学"],
    }

    preset_cols = st.columns(4)
    selected_preset = st.session_state.get("selected_preset", None)
    for i, (label, names) in enumerate(presets.items()):
        with preset_cols[i]:
            if st.button(label, use_container_width=True,
                        type="primary" if selected_preset == label else "secondary",
                        key=f"preset_{label}"):
                st.session_state["selected_preset"] = label
                st.session_state["preset_enabled"] = names
                st.rerun()

    if st.button("全选 / 重置", use_container_width=True):
        st.session_state["selected_preset"] = None
        st.session_state.pop("preset_enabled", None)
        st.rerun()

    # Checkboxes — use preset defaults if set
    preset_enabled = st.session_state.get("preset_enabled", None)
    enabled_names = []
    for t in get_all_theories():
        default = True if preset_enabled is None else (t.name in preset_enabled)
        if st.checkbox(f"{t.icon} {t.name}", value=default, help=t.description):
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
                col_hist, col_del = st.columns([4, 1])
                with col_hist:
                    if st.button(item["display"], key=f"hist_{item['path'].stem}"):
                        st.session_state["history_file"] = str(item["path"])
                with col_del:
                    if st.button("🗑", key=f"hdel_{item['path'].stem}", help="删除此记录"):
                        try:
                            item["path"].unlink()
                            st.rerun()
                        except OSError:
                            st.warning("删除失败")
            st.caption(f"共 {len(saved)} 条记录")

    st.divider()
    with st.expander("🛠 自定义理论"):
        tab1, tab2 = st.tabs(["新建", "已保存"])
        with tab1:
            json_input = st.text_area(
                "编辑 JSON",
                value=THEORY_TEMPLATE,
                height=300,
                key="theory_json_editor",
            )
            col1, col2 = st.columns(2)
            with col1:
                if st.button("验证并保存", use_container_width=True, key="sb_save"):
                    ok, msg, data = validate_theory_json(json_input)
                    if ok:
                        success, save_msg, path = save_theory(data)
                        if success:
                            from src.theories import register_user_theory
                            register_user_theory(path)
                            st.session_state["all_theories"] = get_all_theories()
                            st.success(save_msg)
                            st.rerun()
                        else:
                            st.error(save_msg)
                    else:
                        st.error(msg)
            with col2:
                if st.button("重置模板", use_container_width=True, key="sb_reset"):
                    st.session_state["theory_json_editor"] = THEORY_TEMPLATE
                    st.rerun()
        with tab2:
            saved = list_user_theories()
            if not saved:
                st.caption("暂无自定义理论")
            else:
                for t in saved:
                    st.caption(f"{t.get('icon', '🔧')} {t['name']}")
                    if st.button("删除", key=f"del_{t.get('_filename') or hash(t['name'])}"):
                        from src.theories import unregister_user_theory
                        delete_theory(t["name"])
                        unregister_user_theory(t["name"])
                        st.session_state["all_theories"] = get_all_theories()
                        st.rerun()


# --- Main area ---
st.title("◈ 符号之眼")
st.caption("Semiotic Eye — 多维度符号学分析工作台")

if st.session_state["view_mode"] == "magazine":
    _render_magazine_view()
    st.stop()

history_file = st.session_state.get("history_file")

# Handle URL image download
url_image_bytes = None
url_image_mime = None
url_image_name = None
if not uploaded_file and st.session_state.get("img_url"):
    try:
        resp = requests.get(st.session_state["img_url"], timeout=15,
                          headers={"User-Agent": "SemioticEye/0.3"})
        resp.raise_for_status()
        ct = resp.headers.get("Content-Type", "")
        if ct.startswith("image/"):
            url_image_bytes = resp.content
            url_image_mime = ct
            url_image_name = st.session_state["img_url"].split("/")[-1].split("?")[0] or "url_image"
        else:
            st.error("URL 指向的不是图片文件，请检查链接。")
    except Exception as e:
        st.error(f"下载图片失败：{e}")

if uploaded_file or url_image_bytes:
    if uploaded_file:
        if uploaded_file.type not in ALLOWED_MIME_TYPES:
            st.error(f"不支持的图片格式：{uploaded_file.type}。请上传 PNG、JPEG 或 WebP 格式。")
            st.stop()
        if uploaded_file.size > MAX_IMAGE_SIZE_BYTES:
            st.error(f"图片过大（{uploaded_file.size / 1024 / 1024:.1f}MB），请上传小于 {MAX_IMAGE_SIZE_MB}MB 的图片。")
            st.stop()
        image_bytes = uploaded_file.read()
        image_name = uploaded_file.name
        mime_base = f"image/{uploaded_file.type.split('/')[-1]}"
    else:
        if len(url_image_bytes) > MAX_IMAGE_SIZE_BYTES:
            st.error(f"图片过大（{len(url_image_bytes) / 1024 / 1024:.1f}MB），请使用小于 {MAX_IMAGE_SIZE_MB}MB 的图片链接。")
            st.stop()
        if url_image_mime not in ALLOWED_MIME_TYPES:
            st.error(f"不支持的图片格式：{url_image_mime}。请使用 PNG、JPEG 或 WebP 格式的图片链接。")
            st.stop()
        image_bytes = url_image_bytes
        image_name = url_image_name
        mime_base = url_image_mime

    st.image(image_bytes, caption=image_name, width=400)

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
                mime = mime_base
                status.write(f"已选 {len(enabled_names)} 个理论维度，开始分析...")

                # Stream each theory result, render card as each completes
                total = len(enabled_names)
                results = {}
                cards = []
                progress_bar = st.progress(0, "准备分析...")
                results_container = st.empty()

                for i, (name, result) in enumerate(run_pipeline_iter(
                    image_bytes, mime, api_key, enabled_ids=set(enabled_names)
                )):
                    results[name] = result
                    progress_bar.progress((i + 1) / total, f"已完成 {name}")

                    # Build card for this theory
                    if not result.get("_error"):
                        theory_obj = next((t for t in all_theories if t.name == name), None)
                        if theory_obj:
                            try:
                                card = theory_obj.render_card(result)
                                cards.append(card)
                            except Exception as e:
                                st.warning(f"渲染 {name} 卡片失败：{e}")

                    # Show streaming progress as simple text list, not full cards
                    with results_container.container():
                        for c in cards:
                            finding_preview = c.findings[0].value[:40] if c.findings else "..."
                            st.markdown(f"✅ {c.title} — *{finding_preview}*")
                        st.caption(f"已分析 {i+1}/{total} 个维度")

                progress_bar.progress(100, "分析完成")
                status.update(label="分析完成", state="complete")

                # Save to data/
                DATA_DIR.mkdir(exist_ok=True)
                timestamp = time.strftime("%Y%m%d_%H%M%S")
                safe_name = "".join(c if c.isalnum() else "_"
                                    for c in image_name)
                out_path = DATA_DIR / f"{timestamp}_{safe_name}.json"
                out_path.write_text(json.dumps(results, ensure_ascii=False,
                                               indent=2), encoding="utf-8")

                st.session_state["history_file"] = None

                st.session_state["_last_results"] = results
                st.session_state["_last_image_b64"] = base64.b64encode(image_bytes).decode("utf-8")
                st.session_state["_last_image_bytes"] = image_bytes
                st.session_state["_last_mime"] = mime
                st.session_state["_last_timestamp"] = timestamp
                st.session_state["_last_enabled_names"] = enabled_names
                st.session_state["chat_session"] = None
                st.session_state["chat_context_label"] = ""

                # Cross-theory synthesis
                synthesis_text = ""
                try:
                    status.write("生成综合分析摘要...")
                    client = build_client(api_key)
                    image_url = encode_image(image_bytes, mime)
                    synthesis_text = run_synthesis(
                        client, image_url, results, enabled_names
                    )
                    st.session_state["_synthesis_text"] = synthesis_text
                except Exception:
                    synthesis_text = st.session_state.get("_synthesis_text", "")

                results_container.empty()
                _render_results_area(results, image_bytes, mime, timestamp, enabled_names, synthesis_text)

            except Exception as e:
                status.update(label="分析失败", state="error")
                st.error(f"分析过程出错：{e}")

    if st.session_state.get("_last_results") and not analyze_btn:
        results = st.session_state["_last_results"]
        image_bytes = st.session_state["_last_image_bytes"]
        timestamp = st.session_state["_last_timestamp"]
        enabled_names = st.session_state["_last_enabled_names"]
        synthesis_text = st.session_state.get("_synthesis_text", "")
        _render_results_area(results, image_bytes,
                            st.session_state.get("_last_mime", "image/png"),
                            timestamp, enabled_names, synthesis_text)

elif history_file and Path(history_file).exists():
    try:
        saved_data = json.loads(Path(history_file).read_text(encoding="utf-8"))
        enabled_names = [k for k, v in saved_data.items()
                        if isinstance(v, dict) and not v.get("_error")]
        st.info(f"正在查看历史分析：{Path(history_file).name}")

        # Store in session state for magazine view
        st.session_state["_last_results"] = saved_data
        st.session_state["_last_image_b64"] = ""
        st.session_state["_last_image_bytes"] = b""
        st.session_state["_last_mime"] = "image/png"
        st.session_state["_last_timestamp"] = Path(history_file).stem[:15]
        st.session_state["_last_enabled_names"] = enabled_names

        ts = st.session_state.get("_last_timestamp", "unknown")
        _render_results_area(saved_data, b"", "image/png", ts, enabled_names)
    except Exception as e:
        st.error(f"加载历史记录失败：{e}")

else:
    st.info("在左侧上传一张动漫或媒介图片，勾选理论维度，点击「开始分析」。")
    st.markdown("## 理论覆盖")
    st.caption("三大门类 · 八种视角")
    for t in get_all_theories():
        st.markdown(f"- {t.icon} **{t.name}** — _{t.description}_")
