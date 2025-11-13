#!/usr/bin/env python3

"""
Complete Notion Database Setup and Population Script
Creates a new database with properties and populates it with parsed scenarios.
"""
import os
import sys
import time
from dotenv import load_dotenv
from notion_client import Client
from notion_client.errors import APIResponseError
from scenario_parser import parse_scenarios
from scenario import Scenario
from database_manager import DatabaseManager

load_dotenv()

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
ROOT_PAGE_ID = os.getenv("ROOT_PAGE_ID")

if not NOTION_TOKEN:
    print("Error: NOTION_TOKEN not found in .env file")
    sys.exit(1)

notion = Client(auth=NOTION_TOKEN)
db_manager = DatabaseManager(notion_token=NOTION_TOKEN)

def update_relationships(database_id, scenario_mapping):
    """
    Updates Next relationships between scenario pages.
    Note: Previous relationships are automatically managed by Notion's dual_property relation type.
    """
    print("\nUpdating relationships between scenarios...")

    updated_count = 0
    scenarios = parse_scenarios()

    for scenario in scenarios:
        if scenario.id not in scenario_mapping:
            continue

        page_id = scenario_mapping[scenario.id]
        updates = {}

        # Next relationships - set forward links
        if scenario.has_next:
            next_pages = []
            for next_id in scenario.next:
                if next_id in scenario_mapping:
                    next_pages.append({"id": scenario_mapping[next_id]})

            if next_pages:
                updates["Next"] = {
                    "relation": next_pages
                }

        if updates:
            try:
                notion.pages.update(
                    page_id=page_id,
                    properties=updates
                )
                updated_count += 1
                print(f"  ✓ Updated relationships for {scenario.id}")
                time.sleep(0.3)
            except Exception as e:
                print(f"  ⚠ Could not update relationships for {scenario.id}: {e}")

    print(f"✓ Updated relationships for {updated_count} scenarios")

def create_scenario_page(database_id, scenario: Scenario):
    """
    Creates a scenario page using the DatabaseManager.
    Note: Relationships (Previous/Next) are set separately in update_relationships()
    after all pages are created, since we need all page IDs first.

    Args:
        database_id: The ID of the database to create the page in
        scenario: Scenario object from parse_scenarios() with attributes:
            - id: scenario ID (e.g., "ST1", "ISKT2.1")
            - name: full scenario name
            - description: scenario description text
            - tags: list of tag names
            - previous: previous scenario ID (not used here)
            - next: list of next scenario IDs (not used here)

    Returns:
        The created page ID
    """
    return db_manager.create_scenario_page(
        database_id=database_id,
        name=scenario.name,
        description=scenario.description,
        tags=scenario.tags,
        next_scenario_ids=None  # Relationships set later in update_relationships()
    )

def main():
    """
    Main function that orchestrates the complete setup process.
    """
    print("\n" + "=" * 60)
    print(" COMPLETE NOTION SCENARIOS DATABASE SETUP")
    print("=" * 60)

    # Step 1: Get parent page ID
    print("\n1. Setting up parent page...")
    parent_page_id = ROOT_PAGE_ID

    if not parent_page_id:
        print("✗ Error: No valid parent page ID provided")
        return None

    print(f"  ✓ Using parent page: {parent_page_id}")

    # Step 2: Create database with properties
    print("\n2. Creating database with properties...")
    database_id = db_manager.create_scenarios_database(parent_page_id)

    if not database_id:
        print("✗ Failed to create database")
        return None

    # Step 3: Parse scenarios
    print("\n3. Parsing scenarios...")
    scenarios = parse_scenarios()
    print(f"  ✓ Parsed {len(scenarios)} scenarios")

    # Step 4: Populate database
    print(f"\n4. Populating database with scenarios...")
    print("=" * 60)

    scenario_mapping = {}
    for i, scenario in enumerate(scenarios, 1):
        print(f"[{i}/{len(scenarios)}] Creating: {scenario.id} - {scenario.name[:40]}...")

        try:
            page_id = create_scenario_page(database_id, scenario)
            scenario_mapping[scenario.id] = page_id
            print(f"  ✓ Created: {page_id[:8]}...")
            time.sleep(0.5)  # Rate limiting
        except Exception as e:
            print(f"  ✗ Error: {e}")

    # Step 5: Update relationships between scenarios
    if scenario_mapping:
        print(f"\n5. Updating relationships...")
        print("=" * 60)
        update_relationships(database_id, scenario_mapping)

    # Summary
    print("\n" + "=" * 60)
    print(" SUMMARY")
    print("=" * 60)
    print(f"✓ Database created: {database_id}")
    print(f"✓ Parent page: {parent_page_id}")
    print(f"✓ Scenarios created: {len(scenario_mapping)}/{len(scenarios)}")

    if len(scenario_mapping) < len(scenarios):
        failed = [s.id for s in scenarios if s.id not in scenario_mapping]
        print(f"⚠ Failed scenarios: {', '.join(failed)}")

    # Save database ID to .env
    print("\n" + "=" * 60)
    response = input("\nSave new database ID to .env file? (y/n): ")
    if response.lower() == 'y':
        update_env_file(database_id)

    print("\n📍 Setup complete! Check your Notion to see the database and scenarios.")

    return {
        'database_id': database_id,
        'parent_page_id': parent_page_id,
        'scenarios_created': len(scenario_mapping),
        'total_scenarios': len(scenarios)
    }

def update_env_file(database_id):
    """
    Updates the .env file with the new database ID.
    """
    try:
        with open('.env', 'r') as f:
            lines = f.readlines()

        updated = False
        with open('.env', 'w') as f:
            for line in lines:
                if line.startswith('NOTION_DATABASE_ID='):
                    f.write(f'NOTION_DATABASE_ID={database_id}\n')
                    updated = True
                else:
                    f.write(line)

            # Add if not exists
            if not updated:
                f.write(f'\nNOTION_DATABASE_ID={database_id}\n')

        print("✓ Updated .env file with new database ID")
    except Exception as e:
        print(f"⚠ Could not update .env file: {e}")
        print(f"  Please add manually: NOTION_DATABASE_ID={database_id}")

if __name__ == "__main__":
    result = main()
    if result:
        print(f"\n✅ Success! Created {result['scenarios_created']}/{result['total_scenarios']} scenarios")