"""JSON extraction and validation for LLM responses."""

import json
import re

def extract_json(text: str) -> dict:
    """Extract JSON dict from LLM response text.

    Tries, in order:
    1. Direct json.loads (if the response is pure JSON)
    2. Extract from ```json ... ``` fenced block
    3. Extract from ``` ... ``` generic fenced block
    4. Find first { ... } pair via regex

    Returns the parsed dict, or raises ValueError with the original text.
    """
    text = text.strip()

    # Attempt 1: direct parse
    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    # Attempt 2: ```json ... ``` fence
    m = re.search(r"```json\s*([\s\S]*?)\s*```", text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass

    # Attempt 3: ``` ... ``` generic fence
    m = re.search(r"```\s*([\s\S]*?)\s*```", text)
    if m:
        try:
            return json.loads(m.group(1))
        except json.JSONDecodeError:
            pass

    # Attempt 4: find outermost { ... } pair
    start = text.find("{")
    end = text.rfind("}")
    if start != -1 and end != -1 and end > start:
        try:
            return json.loads(text[start:end + 1])
        except json.JSONDecodeError:
            pass

    raise ValueError(f"Failed to extract JSON from LLM response:\n{text[:500]}")


def validate_stage1(data: dict) -> dict:
    """Validate Stage 1 output has required structure."""
    if "signs" not in data or not isinstance(data["signs"], list):
        data.clear()
        data.update({"signs": [], "_parse_error": "Missing 'signs' array"})
    for sign in data.get("signs", []):
        sign.setdefault("id", "unknown")
        sign.setdefault("signifier", "")
        sign.setdefault("location", "")
        sign.setdefault("type", "visual")
        sign.setdefault("suggestion", "")
    return data


# Legacy: still used by PeirceBarthesTheory (peirce_barthes.py)
def validate_stage2(data: dict) -> dict:
    """Validate Stage 2 output extends Stage 1 fields."""
    data = validate_stage1(data)
    for sign in data.get("signs", []):
        sign.setdefault("signified_denotation", "")
        sign.setdefault("signified_connotation", "")
        sign.setdefault("peirce_type", sign.get("suggestion", ""))
        sign.setdefault("barthes_myth", "")
        if not isinstance(sign.get("cross_cultural"), dict):
            sign["cross_cultural"] = {"jp_context": "", "cn_context": ""}
        sign["cross_cultural"].setdefault("jp_context", "")
        sign["cross_cultural"].setdefault("cn_context", "")
    return data


# Legacy: still used by HallTheory (hall.py)
def validate_stage3(data: dict) -> dict:
    """Validate Stage 3 output has required fields."""
    data.setdefault("encoding_intent", "")
    data.setdefault("dominant_reading", "")
    data.setdefault("negotiated_reading", "")
    data.setdefault("oppositional_reading", "")
    return data
