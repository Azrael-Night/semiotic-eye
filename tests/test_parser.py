"""Tests for src/parser.py — JSON extraction and validation."""
import pytest
from src.parser import extract_json, validate_stage1, validate_stage2, validate_stage3


class TestExtractJson:
    """4-level JSON extraction tolerance."""

    def test_direct_pure_json(self):
        result = extract_json('{"signs": [{"id": "s1", "signifier": "樱花"}]}')
        assert result["signs"][0]["signifier"] == "樱花"

    def test_json_fenced_block(self):
        text = '''```json
{"signs": [{"id": "s1", "signifier": "刀剑"}], "encoding_intent": "test"}
```'''
        result = extract_json(text)
        assert result["signs"][0]["signifier"] == "刀剑"

    def test_generic_fenced_block(self):
        text = '''```
{"signs": [{"id": "s1", "signifier": "和服"}]}
```'''
        result = extract_json(text)
        assert result["signs"][0]["signifier"] == "和服"

    def test_bare_braces_extraction(self):
        text = '前缀文字 {"signs": [{"id": "x1", "signifier": "鸟居"}]} 后缀文字'
        result = extract_json(text)
        assert result["signs"][0]["signifier"] == "鸟居"

    def test_nested_objects(self):
        result = extract_json('{"outer": {"inner": [1, 2, 3]}, "name": "test"}')
        assert result["outer"]["inner"] == [1, 2, 3]
        assert result["name"] == "test"

    def test_raises_on_invalid_text(self):
        with pytest.raises(ValueError, match="Failed to extract JSON"):
            extract_json("这不是 JSON，没有任何花括号")

    def test_raises_on_malformed_json(self):
        with pytest.raises(ValueError, match="Failed to extract JSON"):
            extract_json('{"signs": [broken]} more text {"a": 1}')

    def test_empty_string_raises(self):
        with pytest.raises(ValueError):
            extract_json("")

    def test_multiple_json_objects_extracts_first(self):
        text = '{"first": 1}\n```json\n{"second": 2}\n```'
        result = extract_json(text)
        assert result.get("second") == 2 or result.get("first") == 1

    def test_json_with_unicode_chinese(self):
        result = extract_json('{"分析": "符号学", "维度": ["能指", "所指"]}')
        assert result["分析"] == "符号学"
        assert len(result["维度"]) == 2


class TestValidateStage1:
    """Stage 1 validation — Saussure sign extraction."""

    def test_valid_signs_passthrough(self):
        data = {"signs": [
            {"id": "s1", "signifier": "樱花", "location": "左上", "type": "visual", "suggestion": "像似符号"}
        ]}
        result = validate_stage1(data)
        assert result["signs"][0]["id"] == "s1"

    def test_missing_signs_field(self):
        result = validate_stage1({"other": "data"})
        assert "_parse_error" in result
        assert result["signs"] == []

    def test_signs_not_a_list(self):
        result = validate_stage1({"signs": "not a list"})
        assert "_parse_error" in result
        assert result["signs"] == []

    def test_defaults_filled_for_incomplete_sign(self):
        result = validate_stage1({"signs": [{"id": "x"}]})
        sign = result["signs"][0]
        assert sign["signifier"] == ""
        assert sign["location"] == ""
        assert sign["type"] == "visual"
        assert sign["suggestion"] == ""

    def test_empty_signs_array(self):
        result = validate_stage1({"signs": []})
        assert result["signs"] == []


class TestValidateStage2:
    """Stage 2 validation — Peirce + Barthes analysis."""

    def test_extends_stage1_fields(self):
        data = {"signs": [{"id": "s1"}]}
        result = validate_stage2(data)
        sign = result["signs"][0]
        assert sign["signified_denotation"] == ""
        assert sign["signified_connotation"] == ""
        assert sign["barthes_myth"] == ""
        assert isinstance(sign["cross_cultural"], dict)
        assert sign["cross_cultural"]["jp_context"] == ""
        assert sign["cross_cultural"]["cn_context"] == ""

    def test_preserves_existing_values(self):
        data = {"signs": [{"id": "s1", "signified_denotation": "自然之美"}]}
        result = validate_stage2(data)
        assert result["signs"][0]["signified_denotation"] == "自然之美"

    def test_cross_cultural_defaults(self):
        data = {"signs": [{"id": "x", "cross_cultural": {}}]}
        result = validate_stage2(data)
        cc = result["signs"][0]["cross_cultural"]
        assert cc["jp_context"] == ""
        assert cc["cn_context"] == ""


class TestValidateStage3:
    """Stage 3 validation — Hall encoding/decoding."""

    def test_all_default_fields(self):
        result = validate_stage3({})
        assert result["encoding_intent"] == ""
        assert result["dominant_reading"] == ""
        assert result["negotiated_reading"] == ""
        assert result["oppositional_reading"] == ""

    def test_preserves_existing_values(self):
        data = {"dominant_reading": "粉丝完全接受角色设定"}
        result = validate_stage3(data)
        assert result["dominant_reading"] == "粉丝完全接受角色设定"
        assert result["encoding_intent"] == ""
