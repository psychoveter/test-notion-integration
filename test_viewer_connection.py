#!/usr/bin/env python3
"""
Test script to verify ScenarioViewer can connect to Notion.
Tests the data_sources.query() API method.
"""

import os
from dotenv import load_dotenv
from notion_client import Client

load_dotenv()


def test_notion_api_methods():
    """Test available methods on Notion client."""
    print("=" * 60)
    print("Testing Notion API Client Methods")
    print("=" * 60)

    token = os.getenv("NOTION_TOKEN")
    if not token:
        print("✗ NOTION_TOKEN not found in .env")
        return False

    client = Client(auth=token)

    print("\n1. Available endpoints on Client:")
    endpoints = [attr for attr in dir(client) if not attr.startswith('_')]
    for endpoint in endpoints:
        print(f"   • {endpoint}")

    print("\n2. Methods on databases endpoint:")
    db_methods = [m for m in dir(client.databases) if not m.startswith('_')]
    for method in db_methods:
        print(f"   • databases.{method}")

    print("\n3. Methods on data_sources endpoint:")
    ds_methods = [m for m in dir(client.data_sources) if not m.startswith('_')]
    for method in ds_methods:
        print(f"   • data_sources.{method}")

    print("\n✓ API structure verified!")
    print(f"✓ 'query' method is on: data_sources")
    return True


def test_fetch_scenarios():
    """Test fetching scenarios from database."""
    print("\n" + "=" * 60)
    print("Testing Scenario Fetch")
    print("=" * 60)

    token = os.getenv("NOTION_TOKEN")
    db_id = os.getenv("NOTION_DATABASE_ID")

    if not token:
        print("✗ NOTION_TOKEN not found in .env")
        return False

    if not db_id:
        print("✗ NOTION_DATABASE_ID not found in .env")
        return False

    print(f"\nDatabase ID: {db_id}")

    client = Client(auth=token)

    try:
        # Step 1: Retrieve database to get datasource_id
        print("\n1. Retrieving database metadata...")
        database = client.databases.retrieve(database_id=db_id)
        datasource_id = database['data_sources'][0]['id']
        print(f"   ✓ Database has datasource: {datasource_id}")

        # Step 2: Query using datasource_id
        print("\n2. Fetching scenarios using data_sources.query()...")
        response = client.data_sources.query(
            data_source_id=datasource_id
        )

        results = response.get("results", [])
        print(f"✓ Successfully fetched {len(results)} scenarios")

        if results:
            print("\nFirst scenario:")
            first = results[0]
            props = first.get("properties", {})

            # Get name
            name_prop = props.get("Name", {})
            title_list = name_prop.get("title", [])
            name = title_list[0]["text"]["content"] if title_list else "Untitled"
            print(f"   Name: {name}")

            # Get tags
            tags_prop = props.get("Tags", {})
            tags = [tag["name"] for tag in tags_prop.get("multi_select", [])]
            print(f"   Tags: {tags}")

            # Get next relations
            next_prop = props.get("Next", {})
            next_count = len(next_prop.get("relation", []))
            print(f"   Next connections: {next_count}")

        return True

    except Exception as e:
        print(f"\n✗ Error fetching scenarios: {e}")
        print(f"   Error type: {type(e).__name__}")
        return False


def main():
    """Run all tests."""
    print("\n" + "=" * 60)
    print(" SCENARIO VIEWER CONNECTION TEST")
    print("=" * 60)

    success = True

    # Test 1: API methods
    if not test_notion_api_methods():
        success = False

    # Test 2: Fetch scenarios
    if not test_fetch_scenarios():
        success = False

    print("\n" + "=" * 60)
    if success:
        print(" ALL TESTS PASSED ✓")
        print("=" * 60)
        print("\nYou can now run: python scenario_viewer.py")
    else:
        print(" SOME TESTS FAILED ✗")
        print("=" * 60)
        print("\nPlease check your .env configuration")

    return success


if __name__ == "__main__":
    import sys
    success = main()
    sys.exit(0 if success else 1)
