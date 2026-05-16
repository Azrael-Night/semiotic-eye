"""Theory registry — all semiotic analysis modules."""
from .base import BaseTheory, CardData, Finding

_theories: list[BaseTheory] = []


def get_all_theories() -> list[BaseTheory]:
    return list(_theories)


def get_enabled_theories(enabled_ids: set[str] | None = None) -> list[BaseTheory]:
    all_theories = get_all_theories()
    if enabled_ids is None:
        return all_theories
    return [t for t in all_theories if t.name in enabled_ids]


from .saussure import SaussureTheory  # noqa: E402
from .peirce_barthes import PeirceBarthesTheory  # noqa: E402
from .hall import HallTheory  # noqa: E402
from .greimas import GreimasTheory  # noqa: E402
from .eco import EcoTheory  # noqa: E402
from .lotman import LotmanTheory  # noqa: E402
from .gestalt import GestaltTheory  # noqa: E402
from .color_semiotics import ColorSemioticsTheory  # noqa: E402

_theories.extend([
    SaussureTheory(),
    PeirceBarthesTheory(),
    HallTheory(),
    GreimasTheory(),
    EcoTheory(),
    LotmanTheory(),
    GestaltTheory(),
    ColorSemioticsTheory(),
])

# -- User-defined theories --
import json as _json
from pathlib import Path as _Path
from .user_theory import UserTheory as _UserTheory

USER_THEORIES_DIR = _Path(__file__).parent.parent.parent / "user_theories"


def _scan_user_theories() -> list[BaseTheory]:
    theories = []
    if not USER_THEORIES_DIR.exists():
        return theories
    for f in sorted(USER_THEORIES_DIR.glob("*.json")):
        try:
            theories.append(_UserTheory(f))
        except Exception as e:
            import sys
            print(f"[registry] 无法加载用户理论 {f.name}: {e}", file=sys.stderr)
    return theories


def register_user_theory(config_path):
    """Dynamically register a single user theory from a JSON config path.

    Call this after saving a new theory to make it available immediately
    without page refresh.
    """
    global _theories
    from .user_theory import UserTheory
    theory = UserTheory(config_path)
    # Replace existing theory with same name, or append new one
    for i, t in enumerate(_theories):
        if t.name == theory.name:
            _theories[i] = theory
            return theory
    _theories.append(theory)
    return theory


def unregister_user_theory(name):
    """Remove a user theory from the registry by name."""
    global _theories
    _theories[:] = [t for t in _theories if t.name != name]


_user_theories = _scan_user_theories()
_theories.extend(_user_theories)
