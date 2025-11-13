# TestNotionIntegration - Project Documentation

## Overview

This is a Notion Database Integration Tool that automates the creation and management of research scenario databases in Notion. The tool parses text-based scenario definitions and creates a structured Notion database with relationships, tags, and embedded content.

**Primary Use Case**: Managing 25-30 research scenarios related to multi-agent systems, reinforcement learning, and collaborative learning experiments.

## Project Structure

```
TestNotionIntegration/
├── .env                          # Environment variables (credentials)
├── scenarios.txt                 # Source data: 467 lines of scenario definitions
├── scenario.py                   # Scenario and ScenarioSections data classes
├── scenario_parser.py            # Parses scenarios.txt into Scenario objects
├── database_manager.py           # Notion API operations (create DB, pages)
├── run_complete_setup.py         # Main orchestration script
├── scenario_viewer.py            # Interactive graph visualization (Dash+Cytoscape)
├── example_viewer.py             # Example usage of scenario viewer
├── test_database_manager.py      # Testing script with diamond graph example
├── test_scenario_class.py        # Unit tests for Scenario class
├── main.py                       # API reference/examples
├── requirements_viewer.txt       # Additional dependencies for viewer
├── backlog.md                    # Project planning notes
├── VIEWER_README.md              # Scenario viewer documentation
└── CLAUDE.md                     # This file - project documentation
```

## Core Components

### 1. `scenario.py` - Data Model Layer

**Purpose**: Defines the data classes for representing scenarios with type safety and helper methods.

**Key Classes**:

#### `ScenarioSections` (dataclass)
Represents structured sections within a scenario description.

**Attributes**:
- `motivation: Optional[str]` - Why this scenario is important
- `process: Optional[str]` - Steps to execute the scenario
- `metrics: Optional[str]` - Success criteria and measurements
- `shortcuts: Optional[str]` - Quick implementation approaches
- `constraints: Optional[str]` - Limitations and requirements

**Methods**:
- `to_dict()` - Convert to dictionary format

#### `Scenario` (dataclass)
Represents a complete research scenario with metadata and relationships.

**Attributes**:
- `id: str` - Unique identifier (e.g., "ST1", "ISKT2.1")
- `name: str` - Full scenario name/title
- `description: str` - Complete description text
- `tags: List[str]` - Categorization tags
- `previous: Optional[str]` - Previous scenario ID (single)
- `next: List[str]` - Next scenario IDs (many-to-many)
- `sections: ScenarioSections` - Structured content sections

**Properties**:
- `has_previous: bool` - Check if scenario has a previous scenario
- `has_next: bool` - Check if scenario has next scenarios
- `is_branching: bool` - Check if scenario branches into multiple paths
- `category: str` - Extract category from ID prefix (auto-derived)

**Methods**:
- `to_dict()` - Convert to dictionary for backward compatibility
- `from_dict(data)` - Create Scenario from dictionary (classmethod)
- `__repr__()` - Debug-friendly string representation
- `__str__()` - Human-readable string

**Example Usage**:
```python
from scenario import Scenario, ScenarioSections

# Create scenario
sections = ScenarioSections(
    motivation="Test competitive learning",
    process="Run agents in competition"
)

scenario = Scenario(
    id="COMP1",
    name="Competition Scenario 1",
    description="Agents compete for resources",
    tags=["Competition", "Multi-Agent"],
    previous=None,
    next=["COMP2"],
    sections=sections
)

# Use properties
print(scenario.category)      # "Competition"
print(scenario.is_branching)  # False
print(scenario.has_next)      # True

# Convert to/from dict
data = scenario.to_dict()
scenario2 = Scenario.from_dict(data)
```

**Why Use Classes Instead of Dicts?**
- Type safety with type hints
- Validation in `__post_init__`
- Convenient property methods (`is_branching`, `category`)
- Better IDE autocomplete
- Clearer API and documentation
- Backward compatible via `to_dict()` and `from_dict()`

### 2. `scenario_parser.py` - Data Extraction Layer

**Purpose**: Parses markdown-formatted scenarios from `scenarios.txt` into `Scenario` objects.

**Key Functions**:
- `parse_scenarios(file_path)` - Main parser, returns list of scenario objects
- `extract_tags(scenario_id, description)` - Auto-generates tags based on ID prefix and keywords
- `determine_previous(scenario_id)` - Calculates backward relationships
- `determine_next(scenario_id)` - Calculates forward relationships (supports branching)
- `extract_section(description, section_name)` - Extracts specific sections (Motivation, Process, etc.)

**Scenario Object Structure** (now using `Scenario` class):
```python
Scenario(
    id="ST1",                       # Unique scenario ID
    name="ST1 Full Name",           # Display name
    description="...",              # Full description text
    tags=["Student-Teacher", "RL"], # Auto-generated tags
    previous="ST0",                 # Single previous scenario ID (or None)
    next=["ST1.5", "ST1.75"],      # List of next scenario IDs (supports branching)
    sections=ScenarioSections(      # Extracted sections
        motivation="...",
        process="...",
        metrics="...",
        shortcuts="...",
        constraints="..."
    )
)
```

Access fields via attributes (not dictionary keys):
```python
scenario.id          # "ST1"
scenario.name        # "ST1 Full Name"
scenario.tags        # ["Student-Teacher", "RL"]
scenario.has_next    # True (property)
scenario.is_branching # True (property)
scenario.category    # "Student-Teacher" (property)
```

**Supported Scenario Categories**:
- **ST** → Student-Teacher scenarios
- **ISKT** → Knowledge-Transfer scenarios
- **CES** → Collective-Exploration scenarios
- **COMP** → Competition scenarios
- **CC** → Collaborative-Competition scenarios
- **CLP** → Coordination scenarios
- **T/T1C** → Trading scenarios

**Relationship Patterns**:
- Linear: `ST0 → ST1`
- Branching: `ST1 → [ST1.5, ST1.75]`
- Convergent: `[ST1.5, ST1.75] → ST3`
- Circular: `CES99 → CES0 → CES0.5 → ...`
- Nested: `ISKT2.1 → [ISKT2.1.1, ISKT2.1.2] → ISKT2.2`

### 2. `database_manager.py` - Notion API Operations

**Purpose**: Handles all Notion API interactions for database and page creation.

**Key Functions**:

#### `create_scenarios_database(parent_page_id=None)`
Creates a new Notion database with predefined schema.

**Schema Properties**:
- `Name` (title) - Scenario name
- `Description` (rich_text) - Brief description (max 2000 chars)
- `Status` (select) - Active/Archived/Draft
- `Tags` (multi_select) - Auto-generated tags
- `Next` (relation, dual_property) - Forward relationships to next scenarios

**Important Notes**:
- Only `Next` relation exists (no `Previous`)
- `Next` uses `dual_property` type, which automatically creates bidirectional links
- Database is created as a child of the specified parent page
- Returns `database_id` for subsequent operations

#### `create_scenario_page(database_id, name, description, tags=None, next_scenario_ids=None)`
Creates a single scenario page within the database.

**Parameters**:
- `database_id` - Target database ID
- `name` - Scenario name (displayed as page title)
- `description` - Full description text
- `tags` - List of tag names (optional)
- `next_scenario_ids` - List of next scenario page IDs (optional, many-to-many)

**Automatic Actions**:
1. Creates the scenario page with properties
2. Creates an inline "Runs/Experiments" database within the page
3. Adds formatted description blocks (headings, paragraphs, bullets)

**Inline Database Schema** (Runs/Experiments):
- `Name` (title)
- `Status` (select) - Planned/Running/Completed/Failed
- `Date` (date)
- `Results` (rich_text)
- `Metrics` (rich_text)

#### `add_description_blocks(page_id, description)`
Converts markdown-formatted description into Notion blocks.

**Supported Block Types**:
- Heading 2: Main "Description" header
- Heading 3: Section headers (text wrapped in `**...**`)
- Bulleted list items: Lines starting with `-`
- Paragraphs: Regular text

**Limitations**:
- Maximum 50 blocks per page (API constraint)
- Rich text limited to 2000 characters in Description property
- No support for code blocks, tables, or images

#### `create_runs_database(scenario_page_id)`
Creates the inline "Runs/Experiments" database within a scenario page. Called automatically by `create_scenario_page`.

### 4. `test_database_manager.py` - Testing & Examples

**Purpose**: Provides testing functions and examples for database operations.

**Key Function**:

#### `create_diamond_scenario_graph(database_id)`
Creates a diamond-shaped scenario graph demonstrating many-to-many relations.

**Graph Structure**:
```
        A (Introduction)
       / \
      /   \
     B     C   (Two parallel paths: Competitive vs Collaborative)
      \   /
       \ /
        D (Convergence)
```

**Demonstrates**:
- One-to-many: A → [B, C]
- Many-to-one: [B, C] → D
- Bidirectional automatic linking via `dual_property` relation type

**Usage**:
```bash
python test_database_manager.py
```

This creates a new database and populates it with the diamond graph structure, showing how to:
1. Create pages without relationships initially
2. Update relationships after all pages exist
3. Handle many-to-many relations with the Next property

### 4b. `test_scenario_class.py` - Scenario Class Unit Tests

**Purpose**: Comprehensive unit tests for the `Scenario` and `ScenarioSections` classes.

**Test Functions**:
1. `test_scenario_creation()` - Direct Scenario object creation
2. `test_scenario_from_dict()` - Creating scenarios from dictionaries
3. `test_scenario_to_dict()` - Converting scenarios to dictionaries
4. `test_parse_scenarios()` - Parsing scenarios from file
5. `test_scenario_properties()` - Testing property methods and category detection

**Usage**:
```bash
python test_scenario_class.py
```

**What It Tests**:
- Scenario object creation and validation
- Dictionary conversion (to_dict/from_dict)
- Property methods (has_previous, has_next, is_branching, category)
- Integration with scenario_parser
- Type checking (all parsed objects are Scenario instances)

### 5. `scenario_viewer.py` - Interactive Graph Visualization

**Purpose**: Web-based interactive visualization of scenario relationships using Dash and Cytoscape.

**Key Class**:

#### `ScenarioViewer`
Interactive graph viewer that connects to Notion and visualizes scenarios as nodes with directed edges.

**Features**:
- Fetches scenarios from Notion database in real-time
- Visualizes scenarios as nodes, relationships as edges
- Color-coded by scenario category (Student-Teacher, Knowledge-Transfer, etc.)
- Interactive: click nodes to see details
- Multiple layout algorithms (hierarchical, circular, force-directed, etc.)
- Shows incoming/outgoing connection counts
- Responsive design with side panel for details

**Key Methods**:
- `fetch_scenarios()` - Query Notion database and retrieve all scenarios
- `build_graph_data()` - Convert Notion data to Cytoscape nodes/edges format
- `create_app()` - Create Dash web application with callbacks
- `show(debug, port)` - Launch the web server

**Usage**:
```bash
# Install dependencies first
pip install -r requirements_viewer.txt

# Run viewer
python scenario_viewer.py

# Or with custom database ID
python scenario_viewer.py your_database_id
```

**Programmatic Usage**:
```python
from scenario_viewer import ScenarioViewer

viewer = ScenarioViewer(database_id="your_database_id")
viewer.show(debug=True, port=8050)
# Opens browser at http://127.0.0.1:8050
```

**Note**: The viewer accepts a `database_id` (the ID you get when creating a database) and automatically retrieves the internal `datasource_id` needed for querying.

**Graph Layouts**:
1. **Breadthfirst** - Hierarchical tree layout (default)
2. **Circle** - Circular arrangement
3. **Grid** - Grid pattern
4. **Concentric** - Concentric circles
5. **Cose** - Physics-based force-directed layout

**Color Scheme**:
- Blue: Student-Teacher scenarios
- Purple: Knowledge-Transfer scenarios
- Green: Collective-Exploration scenarios
- Red: Competition scenarios
- Orange: Diamond-Graph scenarios
- Dark Gray: Trading scenarios
- Light Gray (faded): Archived scenarios

**Dependencies**:
- `dash>=2.14.0` - Web application framework (uses `app.run()` instead of deprecated `app.run_server()`)
- `dash-cytoscape>=0.3.0` - Graph visualization component
- `notion-client` - Notion API access

**Technical Notes**:
- Compatible with Dash v2.14+ (uses new `app.run()` API)
- Automatically retrieves datasource ID from database metadata
- Supports custom host binding for production deployment

See `VIEWER_README.md` for detailed documentation.

### 6. `run_complete_setup.py` - Main Orchestration Script

**Purpose**: Coordinates the complete workflow from parsing to database population.

**Main Workflow** (`main()` function):

```
1. Use ROOT_PAGE_ID from env variable (must be set, no interactive prompt)
   ↓
2. Create database with schema
   ↓
3. Parse all scenarios from scenarios.txt
   ↓
4. Create all scenario pages (WITHOUT relationships)
   ↓
5. Update relationships between pages (set Next links)
   ↓
6. Display summary and optionally save database_id to .env
```

**Important**: Unlike earlier versions, this script does NOT prompt for parent page ID interactively. `ROOT_PAGE_ID` must be set in `.env` before running.

**Key Functions**:

#### `create_scenario_page(database_id, scenario: Scenario)`
Wrapper function that calls `database_manager.create_scenario_page()`.

**Parameters**:
- `database_id` - Target database ID
- `scenario` - `Scenario` object (not dictionary)

**Important**: Does NOT set relationships during page creation. Relationships are set later in step 5. The function extracts attributes from the Scenario object (scenario.name, scenario.description, scenario.tags) and passes them to the database manager.

#### `update_relationships(database_id, scenario_mapping)`
Updates `Next` relationships between all scenario pages after they're all created.

**Why Separate?**
- Pages must exist before we can reference them in relations
- We need all page IDs before creating relationships
- Allows for many-to-many relationships (multiple pages pointing to one, one pointing to multiple)

**Process**:
1. Iterate through all scenarios
2. For each scenario with `next` IDs:
   - Look up page IDs from `scenario_mapping`
   - Update the page's `Next` property with list of relation IDs
3. Rate limiting: 0.3s delay between updates

## Database Schema & Relations

### Current Schema (as of latest version)

**Database Properties**:
1. `Name` (title) - Scenario name/title
2. `Description` (rich_text) - Brief description (max 2000 chars)
3. `Status` (select) - Active, Archived, or Draft
4. `Tags` (multi_select) - Auto-generated tags based on scenario type
5. `Next` (relation, dual_property) - **ONLY forward relation property**

**Important**: There is NO `Previous` relation property in the current schema. The `dual_property` type on `Next` automatically creates bidirectional links.

### Relation Type: `dual_property`

The `Next` relation uses Notion's `dual_property` type, which provides **automatic bidirectional linking**.

**What This Means**:
- When you set `A.Next = [B, C]`, Notion automatically creates reverse links
- B and C will show A in their "related" pages
- No need to manually set "Previous" relations
- Supports many-to-many relationships

**Example**:
```python
# Create pages A, B, C, D
# Set relationships:
A.Next = [B, C]     # A points to B and C
B.Next = [D]        # B points to D
C.Next = [D]        # C points to D

# Result (automatic):
# D is related to B and C (reverse links)
# B is related to A
# C is related to A
```

### Why Only "Next" Relation?

**Previous Implementation** (commented out in code):
- Had both `Previous` and `Next` relations
- Required manual management of both directions
- More complex and error-prone

**Current Implementation**:
- Only `Next` relation with `dual_property` type
- Notion handles reverse relationships automatically
- Cleaner code, less API calls
- Still supports complex many-to-many graphs

**Note**: In `database_manager.py`, the `Previous` relation code is commented out (lines 74-80, 135-142) but preserved for reference. The function signature still mentions "previous and next scenarios" in the docstring (line 101), but only `next_scenario_ids` parameter is actually used.

## Data Flow

### Complete Setup Flow

```
┌─────────────────┐
│  scenarios.txt  │
│  (Raw Data)     │
└────────┬────────┘
         │
         ↓ parse_scenarios()
┌─────────────────────┐
│ Scenario Objects    │
│ (JSON with IDs,     │
│  names, relations)  │
└────────┬────────────┘
         │
         ↓ create_scenarios_database()
┌─────────────────────┐
│ Empty Notion DB     │
│ (Schema defined)    │
└────────┬────────────┘
         │
         ↓ Loop: create_scenario_page()
┌─────────────────────┐
│ Pages Created       │
│ (No relations yet)  │
└────────┬────────────┘
         │
         ↓ update_relationships()
┌─────────────────────┐
│ Complete Database   │
│ (Pages + Relations) │
└─────────────────────┘
```

### Scenario Page Creation Flow

```
create_scenario_page(db_id, scenario)
    ↓
1. Create page with properties:
   - Name (title)
   - Description (rich_text, max 2000 chars)
   - Status (select: "Active")
   - Tags (multi_select)
   - Next (relation: empty initially)
    ↓
2. Create inline "Runs/Experiments" database
    ↓
3. Add description blocks:
   - Parse description into sections
   - Create heading/paragraph/bullet blocks
   - Append to page content
    ↓
4. Return page_id
```

## Environment Variables

Required in `.env` file:

```env
# Notion API token (get from https://www.notion.so/my-integrations)
NOTION_TOKEN=secret_xxxxxxxxxxxxxxxxxxxxxxxxxxxxx

# Parent page ID where database will be created
# Format: Can be with or without prefix (e.g., "TestPage-2a80f3970d4b...")
ROOT_PAGE_ID=2a80f3970d4b8041b9b4f24d63d8d35e

# Database ID (auto-populated after first run)
NOTION_DATABASE_ID=29b0f3970d4b8022ba52eb6583c6b0aa
```

**UUID Format Handling**:
The code handles multiple UUID formats:
- 32-char without dashes: `2a80f3970d4b8041b9b4f24d63d8d35e`
- With dashes: `2a80f397-0d4b-8041-b9b4-f24d63d8d35e`
- With prefix: `TestPage-2a80f3970d4b8041b9b4f24d63d8d35e`

The parser automatically extracts and formats UUIDs correctly.

## Usage

### Complete Database Setup

```bash
# 1. Ensure .env is configured with NOTION_TOKEN and ROOT_PAGE_ID
# 2. Run the complete setup
python run_complete_setup.py

# Output:
# - Creates new database under ROOT_PAGE_ID
# - Parses all scenarios from scenarios.txt
# - Creates all scenario pages
# - Sets up relationships
# - Prompts to save database_id to .env
```

### Diamond Graph Example

```bash
# Run the diamond graph test/example
python test_database_manager.py

# Creates 4 scenarios in diamond pattern:
#        A
#       / \
#      B   C
#       \ /
#        D
```

### Testing the Parser

```bash
# Test scenario parsing without creating Notion pages
python scenario_parser.py

# Output: Prints first 3 parsed scenarios with metadata
```

## Common Tasks

### Add a New Scenario

1. **Edit `scenarios.txt`**:
   ```markdown
   ## NEW1 My New Scenario

   Description of the scenario.

   **Motivation**
   Why this scenario is important.

   **Process**
   - Step 1
   - Step 2
   ```

2. **Update `scenario_parser.py` relationships** (if needed):
   ```python
   # In determine_previous():
   if scenario_id == "NEW1":
       return "PREVIOUS_SCENARIO_ID"

   # In determine_next():
   if scenario_id == "PREVIOUS_SCENARIO_ID":
       next_scenarios.append("NEW1")
   ```

3. **Run setup**:
   ```bash
   python run_complete_setup.py
   ```

### Create Custom Scenario Graph

```python
from database_manager import create_scenarios_database, create_scenario_page
from notion_client import Client
import os
from dotenv import load_dotenv

load_dotenv()
notion = Client(auth=os.getenv("NOTION_TOKEN"))

# Create database
db_id = create_scenarios_database()

# Create scenarios
page_a = create_scenario_page(db_id, "Scenario A", "Description A", ["Tag1"])
page_b = create_scenario_page(db_id, "Scenario B", "Description B", ["Tag2"])
page_c = create_scenario_page(db_id, "Scenario C", "Description C", ["Tag3"])

# Set relationships using notion.pages.update()
notion.pages.update(
    page_id=page_a,
    properties={
        "Next": {
            "relation": [{"id": page_b}, {"id": page_c}]
        }
    }
)
```

### Query Existing Database

```python
from notion_client import Client
import os
from dotenv import load_dotenv

load_dotenv()
notion = Client(auth=os.getenv("NOTION_TOKEN"))
db_id = os.getenv("NOTION_DATABASE_ID")

# Query all pages in database (using data_sources endpoint)
results = notion.data_sources.query(data_source_id=db_id)

for page in results["results"]:
    title = page["properties"]["Name"]["title"][0]["text"]["content"]
    tags = [tag["name"] for tag in page["properties"]["Tags"]["multi_select"]]
    print(f"{title}: {tags}")
```

## Important Implementation Details

### Rate Limiting

The Notion API has rate limits. The code includes delays:
- **0.5 seconds** between page creations (`run_complete_setup.py:165`)
- **0.3 seconds** between relationship updates (`run_complete_setup.py:89`)

Adjust these if you encounter rate limit errors.

### Error Handling

- All API operations wrapped in try-catch blocks
- Errors printed but don't stop execution
- Summary shows success/failure counts
- Failed scenarios can be retried individually

### Content Limitations

**Notion API Constraints**:
- Rich text fields: 2000 characters max
- Blocks per page: 100 max (code limits to 50)
- API calls: ~3 requests per second

**Workarounds**:
- Long descriptions truncated in Description property
- Full content added as blocks
- Rate limiting to avoid API throttling

### Relationship Management Strategy

**Two-Phase Approach**:
1. **Phase 1**: Create all pages without relationships
2. **Phase 2**: Update relationships after all pages exist

**Why?**
- Can't reference a page that doesn't exist yet
- Need page IDs before creating relations
- Allows parsing relationships from text without knowing IDs
- Enables many-to-many relationships

### UUID Handling

The code is flexible with UUID formats:

```python
# All these work:
"2a80f3970d4b8041b9b4f24d63d8d35e"                    # 32 char
"2a80f397-0d4b-8041-b9b4-f24d63d8d35e"                # With dashes
"TestPage-2a80f3970d4b8041b9b4f24d63d8d35e"           # With prefix

# Code extracts UUID and formats as needed
# Functions: create_scenarios_database() handles UUID formatting internally
```

## Debugging Tips

### Enable Verbose Logging

Add print statements to track progress:

```python
# In create_scenario_page()
print(f"Creating: {name}")
print(f"  Tags: {tags}")
print(f"  Next IDs: {next_scenario_ids}")
```

### Validate Parsed Scenarios

```bash
python scenario_parser.py | head -50
```

Check:
- Are all scenarios parsed?
- Are relationships correct?
- Are tags appropriate?

### Test Single Scenario

```python
from database_manager import create_scenario_page
from dotenv import load_dotenv
import os

load_dotenv()
db_id = os.getenv("NOTION_DATABASE_ID")

# Test single page creation
page_id = create_scenario_page(
    db_id,
    "Test Scenario",
    "Test description",
    ["Test-Tag"]
)
print(f"Created: {page_id}")
```

### Common Errors

**Error**: `"body failed validation"`
- **Cause**: Invalid property types or values
- **Fix**: Check property names match schema, values are correct types

**Error**: `"path failed validation: path.page_id"`
- **Cause**: Invalid page ID format
- **Fix**: Ensure UUID is properly formatted (with dashes)

**Error**: `"Conflict occurred"`
- **Cause**: Rate limiting or concurrent updates
- **Fix**: Increase delays, retry operation

## Future Enhancements

### Potential Improvements

1. **Bidirectional Relations**: Add back "Previous" relation if needed for explicit backward links
2. **Bulk Operations**: Batch API calls to reduce latency
3. **Incremental Updates**: Update only changed scenarios instead of full rebuild
4. **Validation**: Pre-validate scenarios before creating pages
5. **Rollback**: Ability to delete created pages if setup fails
6. **Progress Bar**: Visual progress indicator for large datasets
7. **Dry Run Mode**: Preview changes without creating pages
8. **Export**: Export database back to text format

### Extension Ideas

1. **Web Interface**: Flask/FastAPI frontend for managing scenarios
2. **Scenario Templates**: Predefined templates for common scenario types
3. **Visualization**: Generate graph diagrams from relationships
4. **Search**: Full-text search across scenarios
5. **Analytics**: Track which scenarios are most used (via Runs database)

## Version History

- **v1.0** (Initial): Support for Previous and Next relations
- **v1.1** (Current): Simplified to only Next relation with dual_property type
  - Removed manual Previous relation management
  - Cleaner code, fewer API calls
  - Same functionality with automatic bidirectional links

## Contact & Resources

- **Notion API Docs**: https://developers.notion.com/
- **Python SDK**: https://github.com/ramnes/notion-sdk-py
- **API Reference**: https://developers.notion.com/reference/intro

## Quick Reference

### File Purposes
- `scenarios.txt` - Source data (scenario definitions)
- `scenario.py` - Scenario and ScenarioSections data classes
- `scenario_parser.py` - Parse scenarios → Scenario objects
- `database_manager.py` - Notion API operations (core functions)
- `run_complete_setup.py` - Complete workflow orchestration (main script)
- `scenario_viewer.py` - Interactive graph visualization (Dash+Cytoscape)
- `example_viewer.py` - Example usage of scenario viewer
- `test_database_manager.py` - Testing script with diamond graph example
- `test_scenario_class.py` - Unit tests for Scenario class
- `main.py` - API reference and examples
- `requirements_viewer.txt` - Additional dependencies for viewer
- `.env` - Credentials (never commit!)
- `VIEWER_README.md` - Scenario viewer documentation
- `CLAUDE.md` - This documentation file

### Key Concepts
- **Scenario**: A research experiment definition with metadata
- **Relation**: Link between scenarios (Next → forward link)
- **dual_property**: Notion relation type that auto-creates reverse links
- **Inline Database**: Database embedded within a page (Runs/Experiments)
- **Scenario Mapping**: Dictionary mapping scenario IDs to Notion page IDs

### Essential Commands
```bash
# Full setup (requires ROOT_PAGE_ID in .env)
python run_complete_setup.py

# Test parser (no Notion API calls)
python scenario_parser.py

# Test Scenario class
python test_scenario_class.py

# Diamond graph example/test
python test_database_manager.py

# Interactive graph viewer (requires dash, dash-cytoscape)
pip install -r requirements_viewer.txt
python scenario_viewer.py

# Viewer example
python example_viewer.py

# API reference examples
python main.py
```
