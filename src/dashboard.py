"""Dashboard card grid renderer for Streamlit — Ink-Scholar theme."""

import streamlit as st
from src.theories.base import CardData


def inject_theme():
    """Load theme CSS from static file. Call once at app startup."""
    st.html(
        '<link rel="preconnect" href="https://fonts.googleapis.com">'
        '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
        '<link href="https://fonts.googleapis.com/css2?family='
        'Noto+Serif+SC:wght@400;600;700&display=swap" rel="stylesheet">'
        '<link rel="stylesheet" href="/app/static/theme.css">'
    )


def render_card_grid(cards: list[CardData], cols: int = 3):
    """Render a grid of semiotic analysis cards with staggered animation."""
    idx = 0
    for i in range(0, len(cards), cols):
        row_cards = cards[i:i + cols]
        columns = st.columns(cols)
        for j, card in enumerate(row_cards):
            with columns[j]:
                _render_one_card(card, delay=i + j, index=idx)
                idx += 1


def _render_one_card(card: CardData, delay: int = 0, index: int = 0):
    """Render a single theory card."""
    anim_style = f"animation-delay: {delay * 0.08}s;" if delay > 0 else ""
    st.markdown(f"<div class='semiotic-card' style='{anim_style}'>", unsafe_allow_html=True)
    st.markdown(f"<h4>{card.title}</h4>", unsafe_allow_html=True)

    for f in card.findings:
        st.markdown(
            f"<div class='semiotic-finding'>"
            f"<span class='label'>{f.label}</span>"
            f"<span class='value'>{f.value}</span>"
            f"</div>",
            unsafe_allow_html=True,
        )

    if card.keywords:
        tags_html = " ".join(
            f"<span class='semiotic-keyword'>{kw}</span>" for kw in card.keywords
        )
        st.markdown(f"<div style='margin-top:10px;'>{tags_html}</div>", unsafe_allow_html=True)

    if card.detail_md:
        with st.expander("查看详情"):
            st.markdown(card.detail_md)

    if st.button("💬 追问", key=f"chat_card_{index}_{delay}"):
        st.session_state["chat_context_label"] = card.title
        st.session_state["chat_session"] = None
        st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)
