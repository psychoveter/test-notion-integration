#!/usr/bin/env python3
"""
Example script demonstrating the ScenarioViewer.

Shows how to launch the interactive scenario graph viewer
that connects to your Notion database and visualizes scenarios.
"""

import os
from dotenv import load_dotenv
from scenario_viewer import ScenarioViewer

load_dotenv()


def main():
    """Launch the scenario viewer with the database from .env"""

    # Get database ID from environment
    database_id = os.getenv("NOTION_DATABASE_ID")

    if not database_id:
        print("Error: NOTION_DATABASE_ID not found in .env file")
        print("\nPlease add your database ID to .env:")
        print("NOTION_DATABASE_ID=your_database_id_here")
        return

    print("=" * 60)
    print(" SCENARIO VIEWER EXAMPLE")
    print("=" * 60)
    print(f"\nDatabase ID: {database_id}")
    print("\nFeatures:")
    print("  • Interactive graph visualization")
    print("  • Multiple layout algorithms")
    print("  • Click nodes to see details")
    print("  • Color-coded by scenario type")
    print("  • Shows incoming/outgoing connections")
    print("\n" + "=" * 60)

    # Create and launch viewer
    viewer = ScenarioViewer(database_id=database_id)
    viewer.show(debug=True, port=8050)


if __name__ == "__main__":
    main()
