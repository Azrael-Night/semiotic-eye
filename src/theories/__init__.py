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
