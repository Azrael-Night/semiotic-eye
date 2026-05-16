"""User-defined theory — loaded from JSON config."""
import json
from pathlib import Path
from .base import BaseTheory, CardData, Finding


class UserTheory(BaseTheory):
    """A theory defined by a user via JSON config."""

    def __init__(self, config_path: Path):
        with open(config_path, "r", encoding="utf-8") as f:
            cfg = json.load(f)
        self.name = cfg.get("name", config_path.stem)
        self.icon = cfg.get("icon", "\U0001F527")
        self.category = cfg.get("category", "自定义")
        self.description = cfg.get("description", "")
        self._system_prompt = cfg.get("system_prompt", "")
        self._output_schema = cfg.get("output_schema", {})
        self._config_path = config_path

    def build_prompt(self, context: dict | None = None) -> str:
        prompt = self._system_prompt
        if context:
            prompt = prompt.replace("{context}", json.dumps(context, ensure_ascii=False))
        return prompt

    def parse_response(self, raw: dict) -> dict:
        for key, desc in self._output_schema.items():
            raw.setdefault(key, desc if isinstance(desc, (str, int, float)) else "")
        return raw

    def render_card(self, data: dict) -> CardData:
        findings = []
        keywords = []
        for key in self._output_schema:
            val = data.get(key, "")
            if isinstance(val, str) and len(val) > 0:
                short = (val[:80] + "...") if len(val) > 80 else val
                if len(findings) < 3:
                    findings.append(Finding(label=key, value=short))
                else:
                    keywords.append(key)
            elif isinstance(val, list):
                for item in val[:2]:
                    if isinstance(item, dict):
                        for v in item.values():
                            if isinstance(v, str) and len(v) > 0:
                                findings.append(Finding(
                                    label=item.get("name", key),
                                    value=v[:80]
                                ))
                                break
                    elif isinstance(item, str):
                        keywords.append(item[:20])
        if not findings:
            findings.append(Finding(label="分析完成", value="点击查看详情"))
        import json as _json
        detail = "### 自定义理论分析\n```json\n" + \
                 _json.dumps(data, ensure_ascii=False, indent=2) + "\n```"
        return CardData(
            title=self.name,
            findings=findings,
            keywords=keywords,
            detail_md=detail,
        )
