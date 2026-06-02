"""Tests for src/theories/__init__.py — theory registry."""
import pytest
from src.theories import (
    get_all_theories,
    get_enabled_theories,
    register_user_theory,
    unregister_user_theory,
)
from src.theories.base import BaseTheory


class TestGetAllTheories:
    """Registry enumeration."""

    def test_returns_non_empty_list(self):
        theories = get_all_theories()
        assert len(theories) >= 8

    def test_all_theories_have_names(self):
        theories = get_all_theories()
        for t in theories:
            assert isinstance(t.name, str) and len(t.name) > 0

    def test_all_theories_have_category(self):
        theories = get_all_theories()
        for t in theories:
            assert isinstance(t.category, str) and len(t.category) > 0

    def test_builtin_theory_names(self):
        theories = get_all_theories()
        names = {t.name for t in theories}
        assert "索绪尔 · 能指提取" in names
        assert "皮尔士 + 巴特 · 所指分析" in names
        assert "霍尔 · 编码/解码" in names
        assert "格雷马斯 · 符号矩阵" in names
        assert "艾柯 · 开放文本" in names
        assert "洛特曼 · 符号圈" in names
        assert "格式塔 · 视觉原则" in names
        assert "色彩符号学" in names


class TestGetEnabledTheories:
    """Filtering by enabled_ids."""

    def test_none_returns_all(self):
        result = get_enabled_theories(None)
        assert len(result) == len(get_all_theories())

    def test_filters_by_name(self):
        result = get_enabled_theories({"索绪尔 · 能指提取"})
        assert len(result) == 1
        assert result[0].name == "索绪尔 · 能指提取"

    def test_empty_set_returns_empty(self):
        result = get_enabled_theories(set())
        assert result == []

    def test_nonexistent_name_ignored(self):
        result = get_enabled_theories({"不存在的理论"})
        assert result == []

    def test_multiple_filters(self):
        result = get_enabled_theories({"索绪尔 · 能指提取", "色彩符号学"})
        assert len(result) == 2
        names = {t.name for t in result}
        assert names == {"索绪尔 · 能指提取", "色彩符号学"}


class TestUserTheoryRegistration:
    """Dynamic register/unregister cycle."""

    def _make_config(self, tmp_path, name="test_reg_theory"):
        import json
        config = tmp_path / "test_theory.json"
        config.write_text(json.dumps({
            "name": name,
            "icon": "\U0001F9EA",
            "category": "测试",
            "description": "Registry test theory",
            "system_prompt": "You are a test expert. Return JSON.",
            "output_schema": {"result": ""},
        }), encoding="utf-8")
        return config

    def test_register_new_theory(self, tmp_path):
        config = self._make_config(tmp_path)
        theory = register_user_theory(config)
        assert theory.name == "test_reg_theory"

        all_names = {t.name for t in get_all_theories()}
        assert "test_reg_theory" in all_names

        unregister_user_theory("test_reg_theory")

    def test_unregister_removes_theory(self, tmp_path):
        config = self._make_config(tmp_path, "test_unreg_theory")
        register_user_theory(config)

        unregister_user_theory("test_unreg_theory")
        all_names = {t.name for t in get_all_theories()}
        assert "test_unreg_theory" not in all_names

    def test_register_replaces_existing(self, tmp_path):
        config1 = self._make_config(tmp_path, "test_replace_theory")
        config2 = self._make_config(tmp_path, "test_replace_theory")

        t1 = register_user_theory(config1)
        t2 = register_user_theory(config2)

        count = sum(1 for t in get_all_theories() if t.name == "test_replace_theory")
        assert count == 1

        unregister_user_theory("test_replace_theory")

    def test_unregister_nonexistent_no_error(self):
        unregister_user_theory("definitely_not_a_theory_xyz")
