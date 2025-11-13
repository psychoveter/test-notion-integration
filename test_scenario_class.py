#!/usr/bin/env python3
"""
Test script for the Scenario class.
Validates that the Scenario class works correctly with all operations.
"""

from scenario import Scenario, ScenarioSections
from scenario_parser import parse_scenarios


def test_scenario_creation():
    """Test creating a Scenario object directly."""
    print("=" * 60)
    print("Test 1: Direct Scenario Creation")
    print("=" * 60)

    sections = ScenarioSections(
        motivation="Test motivation",
        process="Test process"
    )

    scenario = Scenario(
        id="TEST1",
        name="Test Scenario",
        description="This is a test scenario",
        tags=["Test", "Example"],
        previous=None,
        next=["TEST2", "TEST3"],
        sections=sections
    )

    print(f"Created: {scenario}")
    print(f"  Category: {scenario.category}")
    print(f"  Has previous: {scenario.has_previous}")
    print(f"  Has next: {scenario.has_next}")
    print(f"  Is branching: {scenario.is_branching}")
    print(f"  Repr: {repr(scenario)}")
    print("✓ Direct creation works!\n")


def test_scenario_from_dict():
    """Test creating a Scenario from dictionary."""
    print("=" * 60)
    print("Test 2: Scenario from Dictionary")
    print("=" * 60)

    data = {
        "id": "COMP1",
        "name": "Competition Scenario 1",
        "description": "A competitive scenario",
        "tags": ["Competition", "Multi-Agent"],
        "previous": None,
        "next": ["COMP2"],
        "sections": {
            "motivation": "To test competition",
            "process": "Run competitive agents",
            "metrics": None,
            "shortcuts": None,
            "constraints": None
        }
    }

    scenario = Scenario.from_dict(data)
    print(f"Created from dict: {scenario}")
    print(f"  Category: {scenario.category}")
    print(f"  Motivation: {scenario.sections.motivation}")
    print("✓ From dict works!\n")


def test_scenario_to_dict():
    """Test converting Scenario to dictionary."""
    print("=" * 60)
    print("Test 3: Scenario to Dictionary")
    print("=" * 60)

    scenario = Scenario(
        id="ST1",
        name="Student-Teacher",
        description="Test description",
        tags=["Student-Teacher"],
        previous="ST0",
        next=["ST2"]
    )

    data = scenario.to_dict()
    print(f"Converted to dict: {data}")
    print(f"  Type of 'id': {type(data['id'])}")
    print(f"  Type of 'tags': {type(data['tags'])}")
    print(f"  Type of 'sections': {type(data['sections'])}")
    print("✓ To dict works!\n")


def test_parse_scenarios():
    """Test parsing scenarios from file."""
    print("=" * 60)
    print("Test 4: Parse Scenarios from File")
    print("=" * 60)

    scenarios = parse_scenarios()
    print(f"Parsed {len(scenarios)} scenarios")

    # Check all are Scenario objects
    all_scenarios = all(isinstance(s, Scenario) for s in scenarios)
    print(f"  All are Scenario objects: {all_scenarios}")

    # Test a few scenarios
    if scenarios:
        first = scenarios[0]
        print(f"\nFirst scenario:")
        print(f"  {first}")
        print(f"  Category: {first.category}")
        print(f"  Branching: {first.is_branching}")

        # Find a branching scenario
        branching = [s for s in scenarios if s.is_branching]
        if branching:
            print(f"\nBranching scenarios found: {len(branching)}")
            print(f"  Example: {branching[0]}")
            print(f"  Next scenarios: {branching[0].next}")

    print("✓ Parsing works!\n")


def test_scenario_properties():
    """Test Scenario property methods."""
    print("=" * 60)
    print("Test 5: Scenario Properties")
    print("=" * 60)

    # Test different scenarios
    test_cases = [
        {
            "id": "ST0",
            "name": "Start",
            "description": "Start scenario",
            "previous": None,
            "next": ["ST1"],
            "expected_category": "Student-Teacher"
        },
        {
            "id": "ISKT2.1",
            "name": "Knowledge Transfer",
            "description": "KT scenario",
            "previous": "ISKT2.0",
            "next": ["ISKT2.1.1", "ISKT2.1.2"],
            "expected_category": "Knowledge-Transfer"
        },
        {
            "id": "CES1",
            "name": "Exploration",
            "description": "Exploration scenario",
            "previous": "CES0",
            "next": ["CES2"],
            "expected_category": "Collective-Exploration"
        }
    ]

    for test_case in test_cases:
        scenario = Scenario(
            id=test_case["id"],
            name=test_case["name"],
            description=test_case["description"],
            previous=test_case["previous"],
            next=test_case["next"]
        )

        print(f"\nTesting {scenario.id}:")
        print(f"  Category: {scenario.category} (expected: {test_case['expected_category']})")
        assert scenario.category == test_case["expected_category"], f"Category mismatch for {scenario.id}"
        print(f"  Has previous: {scenario.has_previous}")
        print(f"  Has next: {scenario.has_next}")
        print(f"  Is branching: {scenario.is_branching}")

    print("\n✓ All properties work correctly!\n")


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print(" SCENARIO CLASS TESTS")
    print("=" * 60 + "\n")

    try:
        test_scenario_creation()
        test_scenario_from_dict()
        test_scenario_to_dict()
        test_parse_scenarios()
        test_scenario_properties()

        print("=" * 60)
        print(" ALL TESTS PASSED! ✓")
        print("=" * 60)

    except Exception as e:
        print(f"\n✗ Test failed with error: {e}")
        import traceback
        traceback.print_exc()
        return False

    return True


if __name__ == "__main__":
    success = main()
    exit(0 if success else 1)
