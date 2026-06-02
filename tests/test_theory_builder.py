"""Tests for src/theory_builder.py — validate, save, delete, list."""
import json
import pytest
from pathlib import Path
from src.theory_builder import (
    THEORY_TEMPLATE,
    validate_theory_json,
    save_theory,
    delete_theory,
    list_user_theories,
    USER_THEORIES_DIR,
)


class TestValidateTheoryJson:
    """JSON schema validation for user theories."""

    def test_valid_template_passes(self):
        ok, msg, data = validate_theory_json(THEORY_TEMPLATE)
        assert ok is True
        assert "通过" in msg
        assert data is not None

    def test_invalid_json_rejected(self):
        ok, msg, data = validate_theory_json("这不是 JSON")
        assert ok is False
        assert "格式错误" in msg
        assert data is None

    def test_missing_name_rejected(self):
        invalid = json.dumps({"system_prompt": "x" * 20, "output_schema": {"a": ""}})
        ok, msg, _ = validate_theory_json(invalid)
        assert ok is False
        assert "name" in msg

    def test_missing_system_prompt_rejected(self):
        invalid = json.dumps({"name": "Test", "output_schema": {"a": ""}})
        ok, msg, _ = validate_theory_json(invalid)
        assert ok is False

    def test_empty_name_rejected(self):
        invalid = json.dumps(
            {"name": "   ", "system_prompt": "x" * 20, "output_schema": {"a": ""}}
        )
        ok, msg, _ = validate_theory_json(invalid)
        assert ok is False
        assert "名称不能为空" in msg

    def test_short_system_prompt_rejected(self):
        invalid = json.dumps(
            {"name": "Test", "system_prompt": "short", "output_schema": {"a": ""}}
        )
        ok, msg, _ = validate_theory_json(invalid)
        assert ok is False
        assert "至少需要 10 个字符" in msg

    def test_empty_output_schema_rejected(self):
        invalid = json.dumps(
            {"name": "Test", "system_prompt": "x" * 20, "output_schema": {}}
        )
        ok, msg, _ = validate_theory_json(invalid)
        assert ok is False
        assert "output_schema" in msg

    def test_missing_output_schema_rejected(self):
        invalid = json.dumps({"name": "Test", "system_prompt": "x" * 20})
        ok, msg, _ = validate_theory_json(invalid)
        assert ok is False


class TestSaveDeleteList:
    """CRUD round-trip for user theories."""

    @pytest.fixture(autouse=True)
    def cleanup(self):
        """Remove test theories after each test."""
        yield
        for f in USER_THEORIES_DIR.glob("test_*.json"):
            f.unlink(missing_ok=True)

    def test_save_and_list_roundtrip(self):
        data = {
            "name": "test_roundtrip_theory",
            "icon": "\U0001F9EA",
            "category": "测试",
            "description": "A test theory",
            "system_prompt": "You are a test expert. Analyze the image.",
            "output_schema": {"result": "the analysis result"},
        }
        ok, msg, path = save_theory(data)
        assert ok is True
        assert path is not None
        assert path.exists()

        theories = list_user_theories()
        names = [t["name"] for t in theories]
        assert "test_roundtrip_theory" in names

    def test_delete_removes_file(self):
        data = {
            "name": "test_delete_theory",
            "icon": "\U0001F5D1",
            "category": "测试",
            "description": "To be deleted",
            "system_prompt": "Delete me please, test only.",
            "output_schema": {"x": ""},
        }
        save_theory(data)
        assert delete_theory("test_delete_theory") is True
        assert delete_theory("nonexistent_theory") is False

        theories = list_user_theories()
        names = [t["name"] for t in theories]
        assert "test_delete_theory" not in names

    def test_list_handles_missing_directory(self, monkeypatch):
        monkeypatch.setattr(
            "src.theory_builder.USER_THEORIES_DIR",
            Path("/nonexistent/path/12345"),
        )
        assert list_user_theories() == []

    def test_list_skips_invalid_json(self):
        bad_file = USER_THEORIES_DIR / "test_bad_format.json"
        bad_file.write_text("not valid json", encoding="utf-8")
        try:
            theories = list_user_theories()
            names = [t["name"] for t in theories]
            assert "test_bad_format" not in names
        finally:
            bad_file.unlink(missing_ok=True)
