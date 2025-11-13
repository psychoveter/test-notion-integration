import re
from typing import List, Dict, Optional
from scenario import Scenario, ScenarioSections

def parse_scenarios(file_path: str = "scenarios.txt") -> List[Scenario]:
    """
    Parses scenarios.txt file and returns a list of Scenario objects with properties
    required to create scenario pages in Notion.

    Returns:
        List of Scenario objects
    """
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()

    # Split by scenario headers (lines starting with ##)
    scenario_pattern = r'^##\s+(.+?)$'
    scenarios = []

    # Find all scenario sections
    sections = re.split(r'^(?=##\s+)', content, flags=re.MULTILINE)

    for section in sections:
        if not section.strip() or not section.startswith('##'):
            continue

        # Extract scenario ID and name
        header_match = re.match(r'^##\s+(.+?)$', section, re.MULTILINE)
        if not header_match:
            continue

        full_header = header_match.group(1).strip()

        # Parse scenario ID and name
        scenario_id = full_header.split()[0] if full_header else ""
        scenario_name = full_header

        # Extract description (everything after the header)
        description_lines = section.split('\n')[1:]
        description_parts = []
        current_section = []

        for line in description_lines:
            # Skip empty lines at the beginning
            if not description_parts and not current_section and not line.strip():
                continue
            current_section.append(line)

        description = '\n'.join(current_section).strip()

        # Extract tags based on content patterns
        tags = extract_tags(scenario_id, description)

        # Determine relationships
        previous = determine_previous(scenario_id)
        next_scenarios = determine_next(scenario_id)

        # Extract specific sections from description
        motivation = extract_section(description, "Motivation")
        process = extract_section(description, "Process")
        metrics = extract_section(description, "Metrics")
        shortcuts = extract_section(description, "Shortcuts")
        constraints = extract_section(description, "Constraints")

        # Create ScenarioSections object
        sections = ScenarioSections(
            motivation=motivation,
            process=process,
            metrics=metrics,
            shortcuts=shortcuts,
            constraints=constraints
        )

        # Create Scenario object
        scenario_obj = Scenario(
            id=scenario_id,
            name=scenario_name,
            description=description,
            tags=tags,
            previous=previous,
            next=next_scenarios,
            sections=sections
        )

        scenarios.append(scenario_obj)

    return scenarios


def extract_tags(scenario_id: str, description: str) -> List[str]:
    """
    Extracts relevant tags based on scenario ID and description content.
    """
    tags = []

    # Tag based on scenario prefix
    if scenario_id.startswith("ST"):
        tags.append("Student-Teacher")
    elif scenario_id.startswith("ISKT"):
        tags.append("Knowledge-Transfer")
    elif scenario_id.startswith("CES"):
        tags.append("Collective-Exploration")
    elif scenario_id.startswith("COMP"):
        tags.append("Competition")
    elif scenario_id.startswith("CC"):
        tags.append("Collaborative-Competition")
    elif scenario_id.startswith("CLP"):
        tags.append("Coordination")
    elif scenario_id.startswith("T"):
        tags.append("Trading")

    # Check for archived status
    if "(archived)" in description.lower():
        tags.append("Archived")

    # Check for specific keywords
    if "RL" in description or "reinforcement" in description.lower():
        tags.append("RL")
    if "communication" in description.lower():
        tags.append("Communication")
    if "multi" in description.lower() or "multiple" in description.lower():
        tags.append("Multi-Agent")
    if "leader" in description.lower():
        tags.append("Leadership")
    if "cooperation" in description.lower() or "collaborative" in description.lower():
        tags.append("Cooperation")

    return tags

def determine_previous(scenario_id: str) -> Optional[str]:
    """
    Determines the previous scenario based on ID patterns.
    """
    # Extract numeric parts for versioning
    if scenario_id.startswith("ST"):
        if scenario_id == "ST1":
            return "ST0"
        elif scenario_id == "ST1.5":
            return "ST1"
        elif scenario_id == "ST1.75":
            return "ST1.5"
        elif scenario_id == "ST3":
            return "ST1.75"
    elif scenario_id.startswith("ISKT"):
        # Handle new ISKT2.x numbering
        if scenario_id == "ISKT1":
            return None
        elif scenario_id == "ISKT2.0":
            return "ISKT1"
        elif scenario_id == "ISKT2.1":
            return "ISKT2.0"
        elif scenario_id == "ISKT2.1.1":
            return "ISKT2.1"
        elif scenario_id == "ISKT2.1.2":
            return "ISKT2.1"
        elif scenario_id == "ISKT2.2":
            return "ISKT2.1.2"
        elif scenario_id == "ISKT2.3":
            return "ISKT2.2"
        elif scenario_id == "ISKT2.4":
            return "ISKT2.3"
        elif scenario_id == "ISKT2.5":
            return "ISKT2.4"
        elif scenario_id == "ISKT2.6":
            return "ISKT2.5"
        elif scenario_id == "ISKT3":
            return "ISKT2.6"
        elif scenario_id == "ISKT4":
            return "ISKT3"
    elif scenario_id.startswith("CES"):
        if scenario_id == "CES0":
            return "CES99"
        elif scenario_id == "CES0.5":
            return "CES0"
        elif scenario_id == "CES1":
            return "CES0.5"
        elif scenario_id == "CES2":
            return "CES1"
    elif scenario_id.startswith("COMP"):
        num = re.search(r'\d+', scenario_id)
        if num:
            n = int(num.group())
            if n > 1:
                return f"COMP{n-1}"
    elif scenario_id.startswith("T1C"):
        num = re.search(r'T1C(\d+)', scenario_id)
        if num:
            n = int(num.group(1))
            if n == 1:
                return "T1"
            else:
                return f"T1C{n-1}"

    return None

def determine_next(scenario_id: str) -> List[str]:
    """
    Determines the next scenarios based on ID patterns.
    """
    next_scenarios = []

    if scenario_id == "ST0":
        next_scenarios.append("ST1")
    elif scenario_id == "ST1":
        next_scenarios.extend(["ST1.5", "ST1.75"])
    elif scenario_id == "ST1.5":
        next_scenarios.append("ST3")
    elif scenario_id == "ST1.75":
        next_scenarios.append("ST3")
    elif scenario_id.startswith("ISKT"):
        # Handle new ISKT2.x numbering
        if scenario_id == "ISKT1":
            next_scenarios.append("ISKT2.0")
        elif scenario_id == "ISKT2.0":
            next_scenarios.append("ISKT2.1")
        elif scenario_id == "ISKT2.1":
            next_scenarios.extend(["ISKT2.1.1", "ISKT2.1.2"])
        elif scenario_id == "ISKT2.1.1":
            next_scenarios.append("ISKT2.2")
        elif scenario_id == "ISKT2.1.2":
            next_scenarios.append("ISKT2.2")
        elif scenario_id == "ISKT2.2":
            next_scenarios.append("ISKT2.3")
        elif scenario_id == "ISKT2.3":
            next_scenarios.append("ISKT2.4")
        elif scenario_id == "ISKT2.4":
            next_scenarios.append("ISKT2.5")
        elif scenario_id == "ISKT2.5":
            next_scenarios.append("ISKT2.6")
        elif scenario_id == "ISKT2.6":
            next_scenarios.append("ISKT3")
        elif scenario_id == "ISKT3":
            next_scenarios.append("ISKT4")
    elif scenario_id == "CES99":
        next_scenarios.append("CES0")
    elif scenario_id == "CES0":
        next_scenarios.append("CES0.5")
    elif scenario_id == "CES0.5":
        next_scenarios.append("CES1")
    elif scenario_id == "CES1":
        next_scenarios.append("CES2")
    elif scenario_id.startswith("COMP"):
        num = re.search(r'\d+', scenario_id)
        if num:
            n = int(num.group())
            if n < 3:
                next_scenarios.append(f"COMP{n+1}")
    elif scenario_id == "T1":
        next_scenarios.append("T1C1")
    elif scenario_id.startswith("T1C"):
        num = re.search(r'T1C(\d+)', scenario_id)
        if num:
            n = int(num.group(1))
            if n < 4:
                next_scenarios.append(f"T1C{n+1}")

    return next_scenarios

def extract_section(description: str, section_name: str) -> Optional[str]:
    """
    Extracts a specific section from the description.
    """
    pattern = rf'\*\*{section_name}\*\*\s*\n(.*?)(?=\*\*|\Z)'
    match = re.search(pattern, description, re.DOTALL | re.IGNORECASE)

    if match:
        return match.group(1).strip()

    return None

def format_scenario_for_notion(scenario: Scenario) -> Dict:
    """
    Formats a parsed scenario object for Notion page creation.

    Args:
        scenario: Scenario object

    Returns:
        Dictionary with formatted scenario data for Notion
    """
    formatted_description = scenario.description

    # Add sections to description if they exist
    if scenario.sections.motivation:
        formatted_description += f"\n\n**Motivation**\n{scenario.sections.motivation}"
    if scenario.sections.process:
        formatted_description += f"\n\n**Process**\n{scenario.sections.process}"
    if scenario.sections.metrics:
        formatted_description += f"\n\n**Metrics**\n{scenario.sections.metrics}"

    return {
        "name": scenario.name,
        "description": formatted_description,
        "tags": scenario.tags,
        "previous": scenario.previous,
        "next": scenario.next
    }

if __name__ == "__main__":
    # Test the parser
    scenarios = parse_scenarios()

    print(f"Parsed {len(scenarios)} scenarios")

    # Print first few scenarios as example
    for i, scenario in enumerate(scenarios[:3]):
        print(f"\nScenario {i+1}:")
        print(f"  ID: {scenario.id}")
        print(f"  Name: {scenario.name}")
        print(f"  Category: {scenario.category}")
        print(f"  Tags: {scenario.tags}")
        print(f"  Previous: {scenario.previous}")
        print(f"  Next: {scenario.next}")
        print(f"  Is branching: {scenario.is_branching}")
        print(f"  Description length: {len(scenario.description)} chars")
        print(f"  Repr: {repr(scenario)}")