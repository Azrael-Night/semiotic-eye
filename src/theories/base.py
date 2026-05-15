"""Theory plugin base classes."""

from dataclasses import dataclass, field
from abc import ABC, abstractmethod


@dataclass
class Finding:
    """A single key finding displayed on the card."""
    label: str          # e.g. "角色服饰"
    value: str          # e.g. "和服→传统/身份认同"


@dataclass
class CardData:
    """Data a theory returns for dashboard card rendering."""
    title: str = ""
    findings: list[Finding] = field(default_factory=list)
    keywords: list[str] = field(default_factory=list)
    detail_md: str = ""


class BaseTheory(ABC):
    """Abstract base for a semiotic/visual analysis theory module."""

    name: str = ""
    icon: str = ""
    category: str = ""       # "符号学" / "视觉分析" / "传播学"
    description: str = ""

    @abstractmethod
    def build_prompt(self, context: dict | None = None) -> str:
        """Build the prompt to send to the vision model."""

    @abstractmethod
    def parse_response(self, raw: dict) -> dict:
        """Parse and validate the LLM response for this theory."""

    @abstractmethod
    def render_card(self, data: dict) -> CardData:
        """Convert parsed data into card summary for dashboard display."""
