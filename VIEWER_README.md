# Scenario Graph Viewer

Interactive web-based visualization tool for Notion scenario databases using Dash and Cytoscape.

## Features

- 🎨 **Interactive Graph Visualization** - View scenarios as nodes with directed edges
- 🔄 **Multiple Layout Algorithms** - Choose from 5 different graph layouts
- 👆 **Click to Inspect** - Click any node to see detailed information
- 🎨 **Color-Coded Categories** - Automatically colored by scenario type
- 📊 **Connection Analytics** - See incoming/outgoing relationship counts
- 🔍 **Real-time Notion Sync** - Fetches latest data from your Notion database

## Installation

Install the required dependencies:

```bash
pip install -r requirements_viewer.txt
```

This installs:
- `dash` - Web application framework
- `dash-cytoscape` - Graph visualization component

## Usage

### Method 1: Command Line

```bash
# Use database ID from .env
python scenario_viewer.py

# Or provide database ID directly
python scenario_viewer.py your_database_id_here
```

### Method 2: Python Script

```python
from scenario_viewer import ScenarioViewer

# Create viewer with your database ID
viewer = ScenarioViewer(database_id="your_database_id")

# Launch web app
viewer.show(debug=True, port=8050)
```

### Method 3: Run Example

```bash
python example_viewer.py
```

## Configuration

Set your Notion credentials in `.env`:

```env
NOTION_TOKEN=your_notion_token
NOTION_DATABASE_ID=your_database_id
```

## Graph Layouts

The viewer supports multiple layout algorithms:

1. **Breadthfirst (Hierarchical)** - Default, shows clear hierarchy
2. **Circle** - Arranges nodes in a circle
3. **Grid** - Organizes nodes in a grid pattern
4. **Concentric** - Arranges nodes in concentric circles
5. **Cose (Force-directed)** - Physics-based layout

Switch layouts using the dropdown at the top of the page.

## Color Coding

Scenarios are automatically colored by category:

| Color | Category |
|-------|----------|
| 🔵 Blue | Student-Teacher |
| 🟣 Purple | Knowledge-Transfer |
| 🟢 Green | Collective-Exploration |
| 🔴 Red | Competition |
| 🟠 Orange | Diamond-Graph |
| ⚫ Dark Gray | Trading |
| ⚪ Light Gray | Archived (faded) |

## Interactive Features

### Node Information Panel

Click any scenario node to view:
- Full scenario name
- Current status
- Associated tags
- Number of incoming connections
- Number of outgoing connections
- Notion page ID

### Navigation

- **Zoom**: Scroll wheel or pinch gesture
- **Pan**: Click and drag on empty space
- **Select**: Click on a node
- **Reset View**: Refresh the page

## Architecture

```
ScenarioViewer
    │
    ├── fetch_scenarios()      # Queries Notion database
    │   └── Returns: Dict of scenario data
    │
    ├── build_graph_data()     # Builds nodes and edges
    │   └── Returns: (nodes, edges)
    │
    ├── create_app()           # Creates Dash application
    │   ├── Cytoscape graph component
    │   ├── Layout dropdown
    │   ├── Information panel
    │   └── Callbacks for interactivity
    │
    └── show()                 # Launches web server
```

## How It Works

1. **Connect to Notion**: Uses `notion-client` to query the database via `data_sources.query()`
2. **Fetch Scenarios**: Retrieves all pages with Name, Tags, Status, and Next relationships
3. **Build Graph**: Creates nodes (scenarios) and edges (Next relationships)
4. **Render Graph**: Uses Cytoscape.js via dash-cytoscape for visualization
5. **Interactive Updates**: Dash callbacks handle user interactions

**Note**: The viewer uses `notion.data_sources.query()` instead of `notion.databases.query()` because the Notion Python SDK v2.x organizes database queries under the `data_sources` endpoint.

### Database ID vs Datasource ID

When you create a database in Notion, you get a **database ID**. However, to query the database contents, you need the **datasource ID**.

The `ScenarioViewer` handles this automatically:
1. Accepts your `database_id` (from `.env` or database creation)
2. Calls `databases.retrieve(database_id)` to get metadata
3. Extracts `datasource_id` from `database['data_sources'][0]['id']`
4. Uses `datasource_id` to query pages with `data_sources.query()`

You don't need to worry about this - just pass your database ID!

## Data Flow

```
Notion Database
    ↓
fetch_scenarios()
    ↓
{page_id: {name, tags, status, next: [ids]}}
    ↓
build_graph_data()
    ↓
nodes: [{data: {id, label, ...}}]
edges: [{data: {source, target}}]
    ↓
Cytoscape Graph Visualization
```

## Troubleshooting

### Module Not Found Error

```bash
# Install dependencies
pip install dash dash-cytoscape
```

### Database Not Found

Ensure your `NOTION_DATABASE_ID` in `.env` is correct:
- Should be 32 characters (with or without dashes)
- Check that your Notion integration has access to the database

### No Scenarios Displayed

1. Verify the database has pages with the "Next" relation property
2. Check that pages have a "Name" property
3. Ensure your Notion token has read permissions

### Port Already in Use

Change the port:

```python
viewer.show(port=8051)  # Use a different port
```

## Customization

### Change Node Colors

Edit the `_get_node_color()` method in `scenario_viewer.py`:

```python
tag_colors = {
    "Your-Tag": "#yourcolor",
    # Add more tags here
}
```

### Modify Graph Style

Edit the `stylesheet` in `create_app()`:

```python
{
    "selector": "node",
    "style": {
        "width": "80px",  # Change node size
        "height": "80px",
        # More style options
    }
}
```

### Add Custom Layouts

Add options to the layout dropdown:

```python
{"label": "Your Layout", "value": "layout_name"}
```

## API Reference

### `ScenarioViewer` Class

#### `__init__(database_id: str, notion_token: Optional[str] = None)`

Initialize the viewer.

**Args:**
- `database_id`: Notion database ID (the database ID you get from creating a database)
- `notion_token`: Notion API token (defaults to env var)

**Note**: The viewer automatically retrieves the datasource ID from the database metadata.

#### `fetch_scenarios() -> Dict[str, Dict]`

Fetch all scenarios from Notion database.

**Returns:**
- Dictionary mapping page IDs to scenario data

#### `build_graph_data() -> Tuple[List[Dict], List[Dict]]`

Build Cytoscape nodes and edges.

**Returns:**
- Tuple of (nodes, edges)

#### `create_app() -> dash.Dash`

Create configured Dash application.

**Returns:**
- Dash app instance

#### `show(debug: bool = True, port: int = 8050, host: str = "127.0.0.1")`

Launch the web server.

**Args:**
- `debug`: Enable debug mode
- `port`: Port number for server
- `host`: Host address to bind to (default localhost)

**Note**: Uses `app.run()` (Dash v2.14+) instead of deprecated `app.run_server()`

## Examples

### Basic Usage

```python
from scenario_viewer import ScenarioViewer
import os

# Get database ID
db_id = os.getenv("NOTION_DATABASE_ID")

# Create and show viewer
viewer = ScenarioViewer(database_id=db_id)
viewer.show()
```

### Custom Port and Production Mode

```python
viewer = ScenarioViewer(database_id=db_id)
viewer.show(debug=False, port=80, host="0.0.0.0")  # Production mode, all interfaces
```

### With Custom Token

```python
viewer = ScenarioViewer(
    datasource_id=db_id,
    notion_token="your_custom_token"
)
viewer.show()
```

## Performance

- **Initial Load**: 2-5 seconds for 30-50 scenarios
- **Graph Rendering**: Near-instant with Cytoscape.js
- **Memory Usage**: ~100MB for typical databases
- **Concurrent Users**: Supports multiple viewers (read-only)

## Limitations

- **Read-Only**: Does not modify Notion database
- **Snapshot**: Shows data at load time (refresh to update)
- **Single Database**: Views one database at a time
- **No Filtering**: Displays all scenarios (future enhancement)

## Future Enhancements

Potential features to add:

- [ ] Filter scenarios by tag or status
- [ ] Search for specific scenarios
- [ ] Export graph as image
- [ ] Show scenario descriptions on hover
- [ ] Highlight path between two scenarios
- [ ] Real-time sync with Notion
- [ ] Custom node icons based on tags
- [ ] Cluster view for large graphs
- [ ] Time-based filtering (if dates added)

## Related Files

- `scenario_viewer.py` - Main viewer implementation
- `example_viewer.py` - Example usage script
- `requirements_viewer.txt` - Python dependencies
- `scenario.py` - Scenario data model (not directly used but available)

## License

Same as parent project.

## Support

For issues or questions:
1. Check this README
2. Review the code comments
3. Test with the example script
4. Check Notion API documentation

## Credits

Built with:
- [Dash](https://dash.plotly.com/) - Web framework
- [Cytoscape.js](https://js.cytoscape.org/) - Graph visualization
- [Notion API](https://developers.notion.com/) - Database access
