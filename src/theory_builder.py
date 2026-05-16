"""Theory builder — JSON editor for user-defined analysis modules."""
import json
from pathlib import Path

USER_THEORIES_DIR = Path("user_theories")

THEORY_TEMPLATE = json.dumps({
    "name": "我的理论 · 示例",
    "icon": "\U0001F527",
    "category": "视觉分析",
    "description": "一句话描述这个理论分析什么",
    "system_prompt": "你是一位[领域]专家。观察上传的图像，分析[具体内容]。\n\n返回纯 JSON（不要 markdown 代码块）：\n{\n  \"finding_1\": \"...\",\n  \"finding_2\": \"...\"\n}\n\n只返回 JSON，不要任何其他文字。",
    "output_schema": {
        "finding_1": "",
        "finding_2": ""
    }
}, ensure_ascii=False, indent=2)

SCHEMA = {
    "type": "object",
    "required": ["name", "system_prompt", "output_schema"],
    "properties": {
        "name": {"type": "string", "minLength": 1},
        "icon": {"type": "string", "maxLength": 4},
        "category": {"type": "string"},
        "description": {"type": "string"},
        "system_prompt": {"type": "string", "minLength": 10},
        "output_schema": {"type": "object"},
    },
}


def validate_theory_json(json_str: str) -> tuple[bool, str, dict | None]:
    """Validate a user theory JSON string. Returns (valid, message, parsed_dict)."""
    try:
        data = json.loads(json_str)
    except json.JSONDecodeError as e:
        return False, f"JSON 格式错误：{e}", None

    # Check required fields
    for field in SCHEMA["required"]:
        if field not in data:
            return False, f"缺少必填字段：{field}", None
    if not isinstance(data["name"], str) or not data["name"].strip():
        return False, "理论名称不能为空", None
    if not isinstance(data["system_prompt"], str) or len(data["system_prompt"].strip()) < 10:
        return False, "system_prompt 至少需要 10 个字符", None
    if not isinstance(data["output_schema"], dict) or len(data["output_schema"]) == 0:
        return False, "output_schema 必须是非空对象", None

    return True, "验证通过", data


def save_theory(data: dict) -> tuple[bool, str, Path | None]:
    """Save a validated theory to user_theories/ directory. Returns (success, message, path)."""
    USER_THEORIES_DIR.mkdir(exist_ok=True)
    # Generate safe filename from name
    safe_name = "".join(c if c.isalnum() or c in "_-" else "_"
                       for c in data["name"])
    path = USER_THEORIES_DIR / f"{safe_name}.json"
    try:
        path.write_text(json.dumps(data, ensure_ascii=False, indent=2),
                       encoding="utf-8")
        return True, f"已保存到 {path}", path
    except Exception as e:
        return False, f"保存失败：{e}", None


def delete_theory(name: str) -> bool:
    """Delete a user theory by name."""
    safe_name = "".join(c if c.isalnum() or c in "_-" else "_" for c in name)
    path = USER_THEORIES_DIR / f"{safe_name}.json"
    if path.exists():
        try:
            path.unlink()
            return True
        except OSError:
            return False
    return False


def list_user_theories() -> list[dict]:
    """List all saved user theories."""
    if not USER_THEORIES_DIR.exists():
        return []
    theories = []
    for f in sorted(USER_THEORIES_DIR.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
            data["_filename"] = f.stem
            theories.append(data)
        except Exception as e:
            import sys
            print(f"[theory_builder] 无法加载用户理论 {f.name}: {e}", file=sys.stderr)
    return theories
