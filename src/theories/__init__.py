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
        except Exception:
            pass
    return theories


_user_theories = _scan_user_theories()
_theories.extend(_user_theories)
