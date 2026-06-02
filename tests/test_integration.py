"""Integration tests — all 8 built-in theories meet BaseTheory contract."""
import pytest
from src.theories import get_all_theories
from src.theories.base import BaseTheory, CardData


BUILTIN_COUNT = 8


class TestAllBuiltinTheories:
    """Every built-in theory must fulfill the BaseTheory contract."""

    @pytest.fixture(scope="class")
    def theories(self):
        return [t for t in get_all_theories()
                if type(t).__module__.startswith("src.theories.")
                and not type(t).__name__ == "UserTheory"]

    def test_exactly_8_builtin_theories(self, theories):
        assert len(theories) == BUILTIN_COUNT, (
            f"Expected {BUILTIN_COUNT} built-in theories, got {len(theories)}"
        )

    def test_all_extend_base_theory(self, theories):
        for t in theories:
            assert isinstance(t, BaseTheory), f"{t.name} does not extend BaseTheory"

    def test_all_have_name(self, theories):
        for t in theories:
            assert isinstance(t.name, str) and len(t.name) > 2, (
                f"Theory {type(t).__name__} has invalid name: {t.name!r}"
            )

    def test_all_have_icon(self, theories):
        for t in theories:
            assert isinstance(t.icon, str) and len(t.icon) >= 1, (
                f"{t.name} has invalid icon"
            )

    def test_all_have_category(self, theories):
        valid = {"符号学", "视觉分析", "传播学"}
        for t in theories:
            assert t.category in valid, (
                f"{t.name} category {t.category!r} not in {valid}"
            )

    def test_all_have_description(self, theories):
        for t in theories:
            assert isinstance(t.description, str) and len(t.description) > 5, (
                f"{t.name} has short/missing description"
            )

    def test_build_prompt_returns_nonempty_string(self, theories):
        for t in theories:
            prompt = t.build_prompt()
            assert isinstance(prompt, str), f"{t.name} build_prompt() returned non-string"
            assert len(prompt) > 20, f"{t.name} build_prompt() too short: {len(prompt)} chars"

    def test_build_prompt_accepts_context(self, theories):
        ctx = {"signs": [{"id": "s1", "signifier": "test"}]}
        for t in theories:
            prompt = t.build_prompt(context=ctx)
            assert isinstance(prompt, str)

    def test_parse_response_handles_empty_dict(self, theories):
        for t in theories:
            result = t.parse_response({})
            assert isinstance(result, dict), (
                f"{t.name} parse_response({{}}) returned {type(result).__name__}"
            )

    def test_render_card_returns_card_data(self, theories):
        for t in theories:
            mock_data = t.parse_response({})
            card = t.render_card(mock_data)
            assert isinstance(card, CardData), (
                f"{t.name} render_card() returned {type(card).__name__}"
            )
            assert isinstance(card.title, str)
            assert isinstance(card.findings, list)
            assert isinstance(card.keywords, list)
            assert isinstance(card.detail_md, str)

    def test_all_unique_names(self, theories):
        names = [t.name for t in theories]
        assert len(names) == len(set(names)), f"Duplicate theory names: {names}"

    @pytest.mark.parametrize("theory_name", [
        "索绪尔 · 能指提取", "皮尔士 + 巴特 · 所指分析", "霍尔 · 编码/解码",
        "格雷马斯 · 符号矩阵", "艾柯 · 开放文本", "洛特曼 · 符号圈",
        "格式塔 · 视觉原则", "色彩符号学",
    ])
    def test_each_theory_by_name(self, theory_name):
        theories = get_all_theories()
        found = [t for t in theories if t.name == theory_name]
        assert len(found) == 1, f"Theory {theory_name!r} not found exactly once: {len(found)}"
