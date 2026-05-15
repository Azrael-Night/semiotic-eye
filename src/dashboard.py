"""Dashboard card grid renderer for Streamlit."""
import streamlit as st
from src.theories.base import CardData

_CARD_CSS = """
<style>
.semiotic-card {
    border: 1px solid #e0e0e0;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
    background: #fafafa;
}
.semiotic-card h4 {
    margin-top: 0;
    margin-bottom: 8px;
    font-size: 1rem;
}
.semiotic-finding {
    margin-bottom: 6px;
    font-size: 0.9rem;
}
.semiotic-finding .label {
    font-weight: 600;
    color: #333;
}
.semiotic-finding .value {
    color: #555;
    display: block;
    padding-left: 4px;
}
.semiotic-keyword {
    display: inline-block;
    background: #e8e8e8;
    border-radius: 12px;
    padding: 2px 10px;
    margin: 2px 4px 2px 0;
    font-size: 0.78rem;
    color: #555;
}
</style>
"""


def render_card_grid(cards: list[CardData], cols: int = 3):
    """Render a grid of semiotic analysis cards."""
    st.markdown(_CARD_CSS, unsafe_allow_html=True)

    for i in range(0, len(cards), cols):
        row_cards = cards[i:i + cols]
        columns = st.columns(cols)
        for j, card in enumerate(row_cards):
            with columns[j]:
                _render_one_card(card)


def _render_one_card(card: CardData):
    """Render a single theory card with findings and keyword tags."""
    st.markdown("<div class='semiotic-card'>", unsafe_allow_html=True)
    st.markdown(f"#### {card.title}")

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
        st.markdown(f"<div style='margin-top:8px;'>{tags_html}</div>", unsafe_allow_html=True)

    if card.detail_md:
        with st.expander("查看详情"):
            st.markdown(card.detail_md)

    st.markdown("</div>", unsafe_allow_html=True)
