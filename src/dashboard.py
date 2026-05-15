"""Dashboard card grid renderer for Streamlit — Ink-Scholar theme."""

import streamlit as st
from src.theories.base import CardData

# Noto Serif SC via Google Fonts for East Asian scholarly elegance
_GOOGLE_FONTS = (
    '<link rel="preconnect" href="https://fonts.googleapis.com">'
    '<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
    '<link href="https://fonts.googleapis.com/css2?family='
    'Noto+Serif+SC:wght@400;600;700&display=swap" rel="stylesheet">'
)

_CARD_CSS = """
<style>
/* ── Global Reset ── */
@import url('https://fonts.googleapis.com/css2?family=Noto+Serif+SC:wght@400;600;700&display=swap');

.stApp {
    background: #1a1a1f;
}

/* ── Typography ── */
h1, h2, h3, h4, h5, h6, p, span, div, li, a, label, button {
    font-family: 'Noto Serif SC', 'Source Han Serif SC', 'SimSun', serif !important;
}

.stApp h1 {
    color: #d4a853 !important;
    font-weight: 700 !important;
    letter-spacing: 0.04em !important;
    font-size: 2rem !important;
}

.stApp .stCaption {
    color: #8a8578 !important;
    font-size: 0.9rem !important;
    font-style: italic;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #141418 0%, #1a1a1f 100%);
    border-right: 1px solid #2a2a30;
}

[data-testid="stSidebar"] h1, [data-testid="stSidebar"] h2, [data-testid="stSidebar"] h3,
[data-testid="stSidebar"] label, [data-testid="stSidebar"] p, [data-testid="stSidebar"] span {
    color: #d0cbc0 !important;
}

[data-testid="stSidebar"] .stButton > button {
    background: #2a2a32 !important;
    color: #c9a96e !important;
    border: 1px solid #3a3a42 !important;
    border-radius: 6px !important;
    font-size: 0.82rem !important;
    padding: 4px 12px !important;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] .stButton > button:hover {
    background: #3a3a44 !important;
    border-color: #c9a96e !important;
}

/* ── Primary Button ── */
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #c9a96e 0%, #b8904a 100%) !important;
    color: #1a1a1f !important;
    border: none !important;
    font-weight: 700 !important;
    letter-spacing: 0.06em !important;
    border-radius: 8px !important;
    transition: all 0.3s ease !important;
}

.stButton > button[kind="primary"]:hover {
    box-shadow: 0 0 24px rgba(201, 169, 110, 0.30) !important;
    transform: translateY(-1px);
}

/* ── Checkbox ── */
.stCheckbox label span {
    font-size: 0.9rem !important;
}

/* ── Card Grid ── */
.semiotic-card {
    background: linear-gradient(135deg,
        rgba(40, 40, 48, 0.72) 0%,
        rgba(32, 32, 40, 0.80) 100%);
    border: 1px solid #2e2e38;
    border-radius: 14px;
    padding: 20px 20px 16px 20px;
    margin-bottom: 14px;
    backdrop-filter: blur(20px);
    -webkit-backdrop-filter: blur(20px);
    transition: border-color 0.3s ease, box-shadow 0.3s ease;
    animation: cardFadeIn 0.5s ease both;
    position: relative;
    overflow: hidden;
}

.semiotic-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    background: linear-gradient(90deg, transparent, #c9a96e44, transparent);
    opacity: 0;
    transition: opacity 0.3s ease;
}

.semiotic-card:hover {
    border-color: #3e3e4a;
    box-shadow: 0 4px 32px rgba(0, 0, 0, 0.30);
}

.semiotic-card:hover::before {
    opacity: 1;
}

@keyframes cardFadeIn {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Card Header ── */
.semiotic-card h4 {
    margin: 0 0 14px 0;
    font-size: 1rem;
    font-weight: 700;
    color: #d0cbc0;
    letter-spacing: 0.03em;
}

.semiotic-card h4 .card-icon {
    margin-right: 6px;
}

/* ── Findings ── */
.semiotic-finding {
    margin-bottom: 10px;
    padding-left: 10px;
    border-left: 2px solid #c9a96e40;
    transition: border-color 0.2s ease;
}

.semiotic-finding:hover {
    border-left-color: #c9a96e;
}

.semiotic-finding .label {
    font-weight: 600;
    color: #c9a96e;
    font-size: 0.85rem;
    display: block;
    margin-bottom: 2px;
}

.semiotic-finding .value {
    color: #a09888;
    font-size: 0.82rem;
    line-height: 1.5;
    display: block;
}

/* ── Keyword Tags ── */
.semiotic-keyword {
    display: inline-block;
    background: rgba(201, 169, 110, 0.08);
    border: 1px solid #c9a96e30;
    border-radius: 20px;
    padding: 3px 12px;
    margin: 3px 5px 3px 0;
    font-size: 0.75rem;
    color: #b8a878;
    transition: all 0.2s ease;
    cursor: default;
}

.semiotic-keyword:hover {
    background: rgba(201, 169, 110, 0.16);
    border-color: #c9a96e60;
    color: #d4b878;
}

/* ── Expander ── */
.streamlit-expanderHeader {
    color: #8a8578 !important;
    font-size: 0.82rem !important;
    border-top: 1px solid #2a2a32;
    margin-top: 12px;
    padding-top: 10px;
}

.streamlit-expanderHeader:hover {
    color: #c9a96e !important;
}

.streamlit-expanderContent {
    background: transparent !important;
    color: #b0a898 !important;
    font-size: 0.85rem !important;
    line-height: 1.7;
}

/* ── Image Container ── */
[data-testid="stImage"] img {
    border-radius: 12px;
    box-shadow: 0 4px 40px rgba(0, 0, 0, 0.40);
    border: 1px solid #2a2a32;
}

/* ── Progress Bar ── */
[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #c9a96e, #d4b878) !important;
}

/* ── Info / Warning / Error ── */
.stAlert {
    border-radius: 10px !important;
    border: 1px solid #2a2a32 !important;
    background: #1e1e26 !important;
    color: #c0b8a8 !important;
}

/* ── File Uploader ── */
[data-testid="stFileUploader"] section {
    border: 2px dashed #3a3a44 !important;
    border-radius: 12px !important;
    background: rgba(32, 32, 40, 0.60) !important;
    transition: border-color 0.3s ease;
}

[data-testid="stFileUploader"]:hover section {
    border-color: #c9a96e60 !important;
}

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #1a1a1f; }
::-webkit-scrollbar-thumb { background: #2e2e38; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #3e3e48; }
</style>
"""


def inject_theme():
    """Inject global CSS + Google Fonts. Call once at app startup."""
    st.markdown(_GOOGLE_FONTS + _CARD_CSS, unsafe_allow_html=True)


def render_card_grid(cards: list[CardData], cols: int = 3):
    """Render a grid of semiotic analysis cards with staggered animation."""
    for i in range(0, len(cards), cols):
        row_cards = cards[i:i + cols]
        columns = st.columns(cols)
        for j, card in enumerate(row_cards):
            with columns[j]:
                _render_one_card(card, delay=i + j)


def _render_one_card(card: CardData, delay: int = 0):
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

    st.markdown("</div>", unsafe_allow_html=True)
