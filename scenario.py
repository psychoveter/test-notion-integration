"""
Scenario data model for Notion database integration.
Represents a research scenario with metadata, relationships, and structured content.
"""

from typing import List, Optional, Dict
from dataclasses import dataclass, field


@dataclass
class ScenarioSections:
    """Structured sections within a scenario description."""
    motivation: Optional[str] = None
    process: Optional[str] = None
    metrics: Optional[str] = None
    shortcuts: Optional[str] = None
    constraints: Optional[str] = None

    def to_dict(self) -> Dict[str, Optional[str]]:
        """Convert sections to dictionary format."""
        return {
            "motivation": self.motivation,
            "process": self.process,
            "metrics": self.metrics,
            "shortcuts": self.shortcuts,
            "constraints": self.constraints
        }


@dataclass
class Scenario:
    """
    Represents a research scenario with metadata and relationships.

    Attributes:
        id: Unique scenario identifier (e.g., "ST1", "ISKT2.1")
        name: Full scenario name/title
        description: Complete scenario description text
        tags: List of categorization tags
        previous: Previous scenario ID (single, optional)
        next: List of next scenario IDs (many-to-many)
        sections: Structured content sections (motivation, process, etc.)
    """
    id: str
    name: str
    description: str
    tags: List[str] = field(default_factory=list)
    previous: Optional[str] = None
    next: List[str] = field(default_factory=list)
    sections: ScenarioSections = field(default_factory=ScenarioSections)

    def __post_init__(self):
        """Validate scenario data after initialization."""
        if not self.id:
            raise ValueError("Scenario ID cannot be empty")
        if not self.name:
            raise ValueError("Scenario name cannot be empty")

    @property
    def has_previous(self) -> bool:
        """Check if scenario has a previous scenario."""
        return self.previous is not None

    @property
    def has_next(self) -> bool:
        """Check if scenario has next scenarios."""
        return len(self.next) > 0

    @property
    def is_branching(self) -> bool:
        """Check if scenario branches into multiple next scenarios."""
        return len(self.next) > 1

    @property
    def category(self) -> str:
        """Extract category from scenario ID prefix."""
        if self.id.startswith("ST"):
            return "Student-Teacher"
        elif self.id.startswith("ISKT"):
            return "Knowledge-Transfer"
        elif self.id.startswith("CES"):
            return "Collective-Exploration"
        elif self.id.startswith("COMP"):
            return "Competition"
        elif self.id.startswith("CC"):
            return "Collaborative-Competition"
        elif self.id.startswith("CLP"):
            return "Coordination"
        elif self.id.startswith("T"):
            return "Trading"
        return "Unknown"

    def to_dict(self) -> Dict:
        """
        Convert scenario to dictionary format for backward compatibility.

        Returns:
            Dictionary representation of the scenario
        """
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "tags": self.tags,
            "previous": self.previous,
            "next": self.next,
            "sections": self.sections.to_dict()
        }

    @classmethod
    def from_dict(cls, data: Dict) -> 'Scenario':
        """
        Create a Scenario instance from a dictionary.

        Args:
            data: Dictionary containing scenario data

        Returns:
            Scenario instance
        """
        sections_data = data.get("sections", {})
        sections = ScenarioSections(
            motivation=sections_data.get("motivation"),
            process=sections_data.get("process"),
            metrics=sections_data.get("metrics"),
            shortcuts=sections_data.get("shortcuts"),
            constraints=sections_data.get("constraints")
        )

        return cls(
            id=data["id"],
            name=data["name"],
            description=data.get("description", ""),
            tags=data.get("tags", []),
            previous=data.get("previous"),
            next=data.get("next", []),
            sections=sections
        )

    def __repr__(self) -> str:
        """String representation of the scenario."""
        next_str = f"{len(self.next)} next" if self.next else "no next"
        prev_str = f"← {self.previous}" if self.previous else "no previous"
        return f"Scenario(id='{self.id}', name='{self.name[:30]}...', {prev_str}, {next_str})"

    def __str__(self) -> str:
        """Human-readable string representation."""
        return f"{self.id}: {self.name}"
