from database_manager import DatabaseManager
import os
from dotenv import load_dotenv
from notion_client import Client
from notion_client.errors import APIResponseError

load_dotenv()

NOTION_TOKEN = os.getenv("NOTION_TOKEN")
ROOT_PAGE_ID = os.getenv("ROOT_PAGE_ID")
DATABASE_ID = os.getenv("NOTION_DATABASE_ID")

notion = Client(auth=NOTION_TOKEN)
db_manager = DatabaseManager(notion_token=NOTION_TOKEN)

def create_diamond_scenario_graph(database_id):
    """
    Creates a diamond-shaped scenario graph demonstrating many-to-many relations.

    Graph structure:
                    A (Introduction)
                   / \
                  /   \
        B (Path 1)     C (Path 2)
                  \   /
                   \ /
              D (Convergence)

    This demonstrates:
    - A splits into two parallel paths (B and C)
    - Both paths converge back into D
    - D has two previous scenarios (many-to-many)
    - A has two next scenarios (many-to-many)

    Args:
        database_id: The ID of the database to create scenarios in

    Returns:
        Dictionary with page IDs: {"A": id, "B": id, "C": id, "D": id}
    """
    import time

    print("\n=== Creating Diamond Scenario Graph ===\n")

    # Step 1: Create scenario A (top of diamond)
    print("Creating Scenario A (Introduction - Top of Diamond)...")
    page_a = db_manager.create_scenario_page(
        database_id=database_id,
        name="Diamond-A: Introduction",
        description="""This is the starting point of the diamond graph.

**Motivation**
From here, learners can choose between two different learning paths.

**Next Steps**
- Path 1: Competitive approach (Diamond-B)
- Path 2: Collaborative approach (Diamond-C)""",
        tags=["Diamond-Graph", "Introduction", "Branching-Point"]
    )
    time.sleep(0.5)

    # Step 2: Create scenario B (left branch)
    print("Creating Scenario B (Path 1 - Competitive Approach)...")
    page_b = db_manager.create_scenario_page(
        database_id=database_id,
        name="Diamond-B: Competitive Path",
        description="""This path explores competitive multi-agent learning.

**Motivation**
Agents compete for resources and rewards, developing distinct strategies.

**Process**
- Independent learning
- Zero-sum reward structure
- Strategic adaptation

**Convergence**
This path leads to the convergence scenario (Diamond-D).""",
        tags=["Diamond-Graph", "Competition", "Path-1"]
    )
    time.sleep(0.5)

    # Step 3: Create scenario C (right branch)
    print("Creating Scenario C (Path 2 - Collaborative Approach)...")
    page_c = db_manager.create_scenario_page(
        database_id=database_id,
        name="Diamond-C: Collaborative Path",
        description="""This path explores collaborative multi-agent learning.

**Motivation**
Agents cooperate to achieve shared goals through communication and coordination.

**Process**
- Shared learning experiences
- Collective reward optimization
- Knowledge sharing protocols

**Convergence**
This path leads to the convergence scenario (Diamond-D).""",
        tags=["Diamond-Graph", "Collaboration", "Path-2"]

    )
    time.sleep(0.5)

    # Step 4: Create scenario D (bottom of diamond - convergence point)
    print("Creating Scenario D (Convergence - Bottom of Diamond)...")
    page_d = db_manager.create_scenario_page(
        database_id=database_id,
        name="Diamond-D: Convergence & Integration",
        description="""This scenario integrates insights from both paths.

**Motivation**
Compare and contrast the outcomes of competitive vs collaborative approaches.

**Key Questions**
- Which approach achieved better performance?
- What are the trade-offs between competition and collaboration?
- Can we combine insights from both paths?

**Previous Paths**
This scenario follows BOTH:
- Diamond-B (Competitive Path)
- Diamond-C (Collaborative Path)

**Analysis**
Evaluate the strengths and weaknesses of each approach and develop hybrid strategies.""",
        tags=["Diamond-Graph", "Convergence", "Analysis", "Integration"]
    )
    time.sleep(0.5)

    # Step 5: Update A with next scenarios (pointing to both B and C)
    print("\nUpdating Scenario A with forward links...")
    try:
        notion.pages.update(
            page_id=page_a,
            properties={ "Next": { "relation": [ {"id": page_b}, {"id": page_c} ] } }
        )
        notion.pages.update(
            page_id=page_b,
            properties={ "Next": { "relation": [{"id": page_d}]} }
        )
        notion.pages.update(
            page_id=page_c,
            properties={"Next": {"relation": [{"id": page_d}]}}
        )
        print("✓ Scenario A now points to both B and C")
    except APIResponseError as e:
        print(f"Error updating scenario A: {e}")

    time.sleep(0.5)

    # Step 6: Update B and C with forward links to D
    print("Updating Scenarios B and C with forward links to D...")
    try:
        notion.pages.update(
            page_id=page_b,
            properties={
                "Next": {
                    "relation": [{"id": page_d}]
                }
            }
        )
        print("✓ Scenario B now points to D")

        time.sleep(0.3)

        notion.pages.update(
            page_id=page_c,
            properties={
                "Next": {
                    "relation": [{"id": page_d}]
                }
            }
        )
        print("✓ Scenario C now points to D")
    except APIResponseError as e:
        print(f"Error updating scenarios B/C: {e}")

    print("\n=== Diamond Graph Created Successfully ===")
    print("\nRelationship Summary:")
    print("  A → [B, C]         (1-to-many)")
    print("  B → D, C → D       (many-to-1)")
    print("  D ← [B, C]         (many-to-1)")
    print("\nThis demonstrates full many-to-many relation support!\n")

    return {
        "A": page_a,
        "B": page_b,
        "C": page_c,
        "D": page_d
    }


if __name__ == "__main__":
    database_id = db_manager.create_scenarios_database()
    create_diamond_scenario_graph(database_id)
    print(f"Database ID: {database_id}")