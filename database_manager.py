"""
Database Manager for Notion Scenarios Database.
Encapsulates all database operations for creating and managing scenario databases.
"""

import os
from typing import List, Optional, Dict
from dotenv import load_dotenv
from notion_client import Client
from notion_client.errors import APIResponseError
from scenario import Scenario, ScenarioSections

load_dotenv()


class DatabaseManager:
    """
    Manages Notion database operations for scenarios.

    Provides methods for:
    - Creating databases with proper schema
    - Creating scenario pages
    - Fetching scenarios from database
    - Managing relationships between scenarios
    """

    def __init__(self, notion_token: Optional[str] = None):
        """
        Initialize the database manager.

        Args:
            notion_token: Notion API token (defaults to NOTION_TOKEN env var)
        """
        self.notion_token = notion_token or os.getenv("NOTION_TOKEN")

        if not self.notion_token:
            raise ValueError("NOTION_TOKEN not provided and not found in environment")

        self.notion = Client(auth=self.notion_token)

    def create_scenarios_database(self, parent_page_id: Optional[str] = None) -> str:
        """
        Creates a Notion database for scenarios with the required properties.

        Args:
            parent_page_id: Parent page ID (defaults to ROOT_PAGE_ID from env)

        Returns:
            Database ID of the created database
        """
        try:
            # Use provided parent_page_id or default to ROOT_PAGE_ID
            page_id = parent_page_id or os.getenv("ROOT_PAGE_ID")

            if not page_id:
                raise ValueError("No parent page ID provided and ROOT_PAGE_ID not set in environment")

            # Extract UUID from ROOT_PAGE_ID if it contains prefix
            if "-" in page_id and len(page_id) > 32:
                # Extract the UUID part after the prefix
                page_id = page_id.split("-", 1)[1] if "-" in page_id else page_id

            # Format UUID with dashes if needed
            if len(page_id) == 32 and "-" not in page_id:
                page_id = f"{page_id[:8]}-{page_id[8:12]}-{page_id[12:16]}-{page_id[16:20]}-{page_id[20:]}"

            database = self.notion.databases.create(
                parent={"type": "page_id", "page_id": page_id},
                title=[{
                    "type": "text",
                    "text": {"content": "Scenarios Database"}
                }],
                initial_data_source={
                    "properties": {
                        "Name": {
                            "title": {}
                        },
                        "Description": {
                            "rich_text": {}
                        },
                        "Status": {
                            "select": {
                                "options": [
                                    {"name": "Active", "color": "green"},
                                    {"name": "Archived", "color": "gray"},
                                    {"name": "Draft", "color": "yellow"}
                                ]
                            }
                        },
                        "Tags": {
                            "multi_select": {
                                "options": []
                            }
                        }
                    }
                }
            )
            database_id = database['id']
            print(f"Created database with ID: {database_id}")

            datasource_id = database['data_sources'][0]['id']
            self.notion.data_sources.update(datasource_id,
                properties={
                    "Next": {
                        "relation": {
                            "data_source_id": datasource_id,
                            "type": "dual_property",
                            "dual_property": {}
                        }
                    }
                }
            )

            return database_id

        except APIResponseError as e:
            print(f"Error creating database: {e}")
            raise

    def create_scenario_page(self, database_id: str, name: str, description: str,
                            tags: Optional[List[str]] = None,
                            next_scenario_ids: Optional[List[str]] = None) -> str:
        """
        Creates a scenario page in the database with the given properties.

        Args:
            database_id: The ID of the database to create the page in
            name: The name of the scenario
            description: The description text
            tags: List of tag names
            next_scenario_ids: List of next scenario page IDs (many-to-many)

        Returns:
            The page ID of the created scenario
        """
        try:
            properties = {
                "Name": {
                    "title": [
                        {"text": {"content": name}}
                    ]
                },
                "Description": {
                    "rich_text": [
                        {"text": {"content": description[:2000] if description else ""}}
                    ]
                },
                "Status": {
                    "select": {"name": "Active"}
                }
            }

            if tags:
                properties["Tags"] = {
                    "multi_select": [{"name": tag} for tag in tags]
                }

            # Support many-to-many relations for Next scenarios
            if next_scenario_ids:
                if isinstance(next_scenario_ids, str):
                    # Handle backward compatibility if a single ID is passed as string
                    next_scenario_ids = [next_scenario_ids]
                properties["Next"] = {
                    "relation": [{"id": page_id} for page_id in next_scenario_ids]
                }

            page = self.notion.pages.create(
                parent={"database_id": database_id},
                properties=properties
            )

            page_id = page["id"]

            # Create inline database for runs/experiments
            self.create_runs_database(page_id)

            # Add description content to the page
            if description:
                self.add_description_blocks(page_id, description)

            return page_id

        except APIResponseError as e:
            print(f"Error creating scenario page: {e}")
            raise

    def create_runs_database(self, scenario_page_id: str) -> str:
        """
        Creates an inline database for runs/experiments within a scenario page.

        Args:
            scenario_page_id: The page ID of the scenario

        Returns:
            The database ID of the created runs database
        """
        try:
            inline_db = self.notion.databases.create(
                parent={
                    "type": "page_id",
                    "page_id": scenario_page_id
                },
                is_inline=True,
                title=[{
                    "type": "text",
                    "text": {"content": "Runs/Experiments"}
                }],
                properties={
                    "Name": {"title": {}},
                    "Status": {
                        "select": {
                            "options": [
                                {"name": "Planned", "color": "gray"},
                                {"name": "Running", "color": "yellow"},
                                {"name": "Completed", "color": "green"},
                                {"name": "Failed", "color": "red"}
                            ]
                        }
                    },
                    "Date": {"date": {}},
                    "Results": {"rich_text": {}},
                    "Metrics": {"rich_text": {}}
                }
            )

            return inline_db["id"]

        except APIResponseError as e:
            print(f"Error creating inline database: {e}")
            raise

    def add_description_blocks(self, page_id: str, description: str):
        """
        Adds description content as blocks to the scenario page.

        Args:
            page_id: The page ID to add blocks to
            description: The description text to add
        """
        try:
            blocks = []

            # Add heading
            blocks.append({
                "object": "block",
                "type": "heading_2",
                "heading_2": {
                    "rich_text": [{"type": "text", "text": {"content": "Description"}}]
                }
            })

            # Split description into paragraphs and add them
            paragraphs = description.split('\n\n')
            for paragraph in paragraphs:
                if paragraph.strip():
                    # Check if it's a heading (starts with **)
                    if paragraph.startswith('**') and paragraph.endswith('**'):
                        heading_text = paragraph.strip('*').strip()
                        blocks.append({
                            "object": "block",
                            "type": "heading_3",
                            "heading_3": {
                                "rich_text": [{"type": "text", "text": {"content": heading_text}}]
                            }
                        })
                    # Check if it's a bullet point
                    elif paragraph.strip().startswith('-'):
                        # Split into individual bullet points
                        bullets = [b.strip() for b in paragraph.split('\n') if b.strip().startswith('-')]
                        for bullet in bullets:
                            bullet_text = bullet.lstrip('-').strip()
                            blocks.append({
                                "object": "block",
                                "type": "bulleted_list_item",
                                "bulleted_list_item": {
                                    "rich_text": [{"type": "text", "text": {"content": bullet_text}}]
                                }
                            })
                    else:
                        blocks.append({
                            "object": "block",
                            "type": "paragraph",
                            "paragraph": {
                                "rich_text": [{"type": "text", "text": {"content": paragraph}}]
                            }
                        })

            if blocks:
                self.notion.blocks.children.append(
                    block_id=page_id,
                    children=blocks
                )

        except APIResponseError as e:
            print(f"Error adding description blocks: {e}")
            raise

    def fetch_scenarios_from_database(self, database_id: str) -> List[Scenario]:
        """
        Fetches all scenarios from a Notion database and converts them to Scenario objects.

        Args:
            database_id: The database ID to fetch scenarios from

        Returns:
            List of Scenario objects
        """
        print(f"Fetching scenarios from database: {database_id}")

        # First, retrieve the database to get the datasource_id
        database = self.notion.databases.retrieve(database_id=database_id)
        datasource_id = database['data_sources'][0]['id']
        print(f"  ✓ Found datasource: {datasource_id}")

        scenarios = []
        has_more = True
        start_cursor = None
        page_count = 0

        while has_more:
            # Query database with pagination using datasource_id
            response = self.notion.data_sources.query(
                data_source_id=datasource_id,
                start_cursor=start_cursor
            )

            for page in response["results"]:
                page_id = page["id"]
                properties = page["properties"]

                # Extract name/title
                name_prop = properties.get("Name", {})
                title_list = name_prop.get("title", [])
                name = title_list[0]["text"]["content"] if title_list else "Untitled"

                # Extract scenario ID from name (first word)
                scenario_id = name.split()[0] if name else page_id[:8]

                # Extract description
                desc_prop = properties.get("Description", {})
                desc_list = desc_prop.get("rich_text", [])
                description = desc_list[0]["text"]["content"] if desc_list else ""

                # Extract tags
                tags_prop = properties.get("Tags", {})
                tags = [tag["name"] for tag in tags_prop.get("multi_select", [])]

                # Extract status
                status_prop = properties.get("Status", {})
                status = status_prop.get("select", {}).get("name", "Active")

                # Extract Next relationships
                next_prop = properties.get("Next", {})
                next_relations = [rel["id"] for rel in next_prop.get("relation", [])]

                # Create Scenario object
                # Note: We don't have previous/sections info from database
                # Those would need to be computed or fetched separately
                scenario = Scenario(
                    id=scenario_id,
                    name=name,
                    description=description,
                    tags=tags,
                    previous=None,  # Not available from database
                    next=[]  # We have page IDs, not scenario IDs
                )

                # Store the Notion page ID for relationship mapping
                scenario._notion_page_id = page_id
                scenario._next_page_ids = next_relations

                scenarios.append(scenario)
                page_count += 1

            has_more = response["has_more"]
            start_cursor = response.get("next_cursor")

        print(f"✓ Fetched {page_count} scenarios")

        # Build mapping of page_id to scenario_id
        page_to_scenario = {s._notion_page_id: s.id for s in scenarios}

        # Update next relationships with scenario IDs
        for scenario in scenarios:
            scenario.next = [
                page_to_scenario[page_id]
                for page_id in scenario._next_page_ids
                if page_id in page_to_scenario
            ]

        return scenarios

    def update_scenario_relationships(self, database_id: str, scenario_id: str,
                                     next_scenario_ids: List[str],
                                     page_id_mapping: Dict[str, str]):
        """
        Updates the Next relationships for a scenario.

        Args:
            database_id: The database ID
            scenario_id: The scenario ID
            next_scenario_ids: List of next scenario IDs
            page_id_mapping: Dictionary mapping scenario IDs to page IDs
        """
        if scenario_id not in page_id_mapping:
            print(f"⚠ Scenario {scenario_id} not found in mapping")
            return

        page_id = page_id_mapping[scenario_id]

        # Convert scenario IDs to page IDs
        next_page_ids = [
            page_id_mapping[next_id]
            for next_id in next_scenario_ids
            if next_id in page_id_mapping
        ]

        if next_page_ids:
            try:
                self.notion.pages.update(
                    page_id=page_id,
                    properties={
                        "Next": {
                            "relation": [{"id": pid} for pid in next_page_ids]
                        }
                    }
                )
                print(f"  ✓ Updated relationships for {scenario_id}")
            except APIResponseError as e:
                print(f"  ⚠ Error updating {scenario_id}: {e}")


if __name__ == "__main__":
    # Example usage
    manager = DatabaseManager()
    database_id = manager.create_scenarios_database()
    print(f"Database ID: {database_id}")
