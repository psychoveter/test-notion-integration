"""
Scenario Viewer - Interactive graph visualization of scenario relationships.
Uses Dash and Cytoscape to display scenarios and their connections.
"""

import os
from typing import List, Dict, Tuple, Optional
from dotenv import load_dotenv
import dash
from dash import html, dcc, Input, Output
import dash_cytoscape as cyto
from database_manager import DatabaseManager
from scenario import Scenario

load_dotenv()


class ScenarioViewer:
    """
    Interactive viewer for scenario graphs using Dash and Cytoscape.

    Connects to a Notion database and visualizes scenarios as nodes
    with their "Next" relationships as edges.
    """

    def __init__(self, database_id: str, notion_token: Optional[str] = None):
        """
        Initialize the scenario viewer.

        Args:
            database_id: Notion database ID to visualize
            notion_token: Notion API token (defaults to NOTION_TOKEN env var)
        """
        self.database_id = database_id
        self.notion_token = notion_token or os.getenv("NOTION_TOKEN")

        if not self.notion_token:
            raise ValueError("NOTION_TOKEN not provided and not found in environment")

        self.db_manager = DatabaseManager(notion_token=self.notion_token)
        self.scenarios = []  # List of Scenario objects
        self.scenario_map = {}  # Map of page_id -> Scenario for quick lookup
        self.edges = []      # List of edge data

    def fetch_scenarios(self) -> List[Scenario]:
        """
        Fetch all scenarios from the Notion database using DatabaseManager.

        Returns:
            List of Scenario objects
        """
        return self.db_manager.fetch_scenarios_from_database(self.database_id)

    def build_graph_data(self) -> Tuple[List[Dict], List[Dict]]:
        """
        Build Cytoscape-compatible nodes and edges from scenarios.

        Returns:
            Tuple of (nodes, edges) for Cytoscape
        """
        self.scenarios = self.fetch_scenarios()
        nodes = []
        edges = []

        # Build scenario_map for quick lookup by page_id
        self.scenario_map = {s._notion_page_id: s for s in self.scenarios}

        # Create nodes
        for scenario in self.scenarios:
            page_id = scenario._notion_page_id

            # Determine node color based on tags/category
            color = self._get_node_color(scenario.tags)

            # Determine node shape based on status (not currently stored in Scenario)
            # Default to "Active" for now
            status = "Active"

            # Extract scenario ID from name (first word) or use scenario.id
            scenario_id = scenario.id

            node = {
                "data": {
                    "id": page_id,
                    "label": scenario_id,
                    "full_name": scenario.name,
                    "tags": ", ".join(scenario.tags),
                    "status": status
                },
                "classes": f"status-{status.lower()}"
            }
            nodes.append(node)

        # Create edges based on Next relationships
        edge_id = 0
        for scenario in self.scenarios:
            page_id = scenario._notion_page_id
            for next_page_id in scenario._next_page_ids:
                if next_page_id in self.scenario_map:  # Only create edge if target exists
                    edge = {
                        "data": {
                            "id": f"edge-{edge_id}",
                            "source": page_id,
                            "target": next_page_id
                        }
                    }
                    edges.append(edge)
                    edge_id += 1

        print(f"✓ Built graph: {len(nodes)} nodes, {len(edges)} edges")
        return nodes, edges

    def _get_node_color(self, tags: List[str]) -> str:
        """Determine node color based on tags."""
        tag_colors = {
            "Student-Teacher": "#3498db",      # Blue
            "Knowledge-Transfer": "#9b59b6",   # Purple
            "Collective-Exploration": "#2ecc71", # Green
            "Competition": "#e74c3c",          # Red
            "Collaborative-Competition": "#f39c12", # Orange
            "Coordination": "#1abc9c",         # Teal
            "Trading": "#34495e",              # Dark gray
            "Diamond-Graph": "#e67e22"         # Dark orange
        }

        for tag in tags:
            if tag in tag_colors:
                return tag_colors[tag]

        return "#95a5a6"  # Default gray

    def create_app(self) -> dash.Dash:
        """
        Create and configure the Dash application.

        Returns:
            Configured Dash app
        """
        # Fetch data
        nodes, edges = self.build_graph_data()
        elements = nodes + edges

        # Create Dash app
        app = dash.Dash(__name__, suppress_callback_exceptions=True)

        # Define stylesheet for Cytoscape
        stylesheet = [
            # Default node style
            {
                "selector": "node",
                "style": {
                    "label": "data(label)",
                    "background-color": "#3498db",
                    "color": "#fff",
                    "font-size": "12px",
                    "text-valign": "center",
                    "text-halign": "center",
                    "width": "60px",
                    "height": "60px",
                    "border-width": "2px",
                    "border-color": "#2c3e50"
                }
            },
            # Student-Teacher nodes
            {
                "selector": "[tags *= 'Student-Teacher']",
                "style": {"background-color": "#3498db"}
            },
            # Knowledge-Transfer nodes
            {
                "selector": "[tags *= 'Knowledge-Transfer']",
                "style": {"background-color": "#9b59b6"}
            },
            # Collective-Exploration nodes
            {
                "selector": "[tags *= 'Collective-Exploration']",
                "style": {"background-color": "#2ecc71"}
            },
            # Competition nodes
            {
                "selector": "[tags *= 'Competition']",
                "style": {"background-color": "#e74c3c"}
            },
            # Diamond-Graph nodes
            {
                "selector": "[tags *= 'Diamond-Graph']",
                "style": {"background-color": "#e67e22"}
            },
            # Trading nodes
            {
                "selector": "[tags *= 'Trading']",
                "style": {"background-color": "#34495e"}
            },
            # Archived nodes
            {
                "selector": ".status-archived",
                "style": {
                    "background-color": "#95a5a6",
                    "opacity": 0.6
                }
            },
            # Edge style
            {
                "selector": "edge",
                "style": {
                    "curve-style": "bezier",
                    "target-arrow-shape": "triangle",
                    "target-arrow-color": "#2c3e50",
                    "line-color": "#2c3e50",
                    "width": 2,
                    "arrow-scale": 1.5
                }
            },
            # Selected node style
            {
                "selector": ":selected",
                "style": {
                    "border-width": "4px",
                    "border-color": "#f39c12",
                    "background-color": "#f39c12"
                }
            }
        ]

        # Layout
        app.layout = html.Div([
            html.Div([
                html.H1("Scenario Graph Viewer", style={"textAlign": "center", "color": "#2c3e50"}),
                html.P(
                    f"Visualizing {len(nodes)} scenarios with {len(edges)} connections",
                    style={"textAlign": "center", "color": "#7f8c8d"}
                )
            ], style={"padding": "20px", "backgroundColor": "#ecf0f1"}),

            html.Div([
                # Graph visualization
                html.Div([
                    cyto.Cytoscape(
                        id="scenario-graph",
                        elements=elements,
                        style={"width": "100%", "height": "700px"},
                        layout={
                            "name": "breadthfirst",
                            "directed": True,
                            "spacingFactor": 1.5,
                            "animate": True,
                            "animationDuration": 500
                        },
                        stylesheet=stylesheet,
                        responsive=True
                    )
                ], style={"width": "70%", "display": "inline-block", "verticalAlign": "top"}),

                # Info panel
                html.Div([
                    html.Div(id="node-info", style={
                        "padding": "20px",
                        "backgroundColor": "#fff",
                        "borderRadius": "5px",
                        "boxShadow": "0 2px 4px rgba(0,0,0,0.1)",
                        "minHeight": "200px"
                    })
                ], style={"width": "28%", "display": "inline-block", "verticalAlign": "top", "marginLeft": "2%"})
            ], style={"padding": "20px"}),

            # Controls
            html.Div([
                html.Label("Layout:", style={"marginRight": "10px", "fontWeight": "bold"}),
                dcc.Dropdown(
                    id="layout-dropdown",
                    options=[
                        {"label": "Breadthfirst (Hierarchical)", "value": "breadthfirst"},
                        {"label": "Circle", "value": "circle"},
                        {"label": "Grid", "value": "grid"},
                        {"label": "Concentric", "value": "concentric"},
                        {"label": "Cose (Force-directed)", "value": "cose"}
                    ],
                    value="breadthfirst",
                    style={"width": "300px", "display": "inline-block"}
                )
            ], style={"padding": "20px", "backgroundColor": "#ecf0f1"}),

            # Legend
            html.Div([
                html.H3("Legend", style={"color": "#2c3e50"}),
                html.Div([
                    html.Span("● ", style={"color": "#3498db", "fontSize": "20px"}),
                    html.Span("Student-Teacher"),
                    html.Br(),
                    html.Span("● ", style={"color": "#9b59b6", "fontSize": "20px"}),
                    html.Span("Knowledge-Transfer"),
                    html.Br(),
                    html.Span("● ", style={"color": "#2ecc71", "fontSize": "20px"}),
                    html.Span("Collective-Exploration"),
                    html.Br(),
                    html.Span("● ", style={"color": "#e74c3c", "fontSize": "20px"}),
                    html.Span("Competition"),
                    html.Br(),
                    html.Span("● ", style={"color": "#e67e22", "fontSize": "20px"}),
                    html.Span("Diamond-Graph"),
                    html.Br(),
                    html.Span("● ", style={"color": "#34495e", "fontSize": "20px"}),
                    html.Span("Trading"),
                    html.Br(),
                    html.Span("● ", style={"color": "#95a5a6", "fontSize": "20px"}),
                    html.Span("Archived (faded)")
                ])
            ], style={"padding": "20px", "backgroundColor": "#ecf0f1"})
        ])

        # Callbacks
        @app.callback(
            Output("scenario-graph", "layout"),
            Input("layout-dropdown", "value")
        )
        def update_layout(layout_name):
            """Update graph layout when dropdown changes."""
            return {
                "name": layout_name,
                "directed": True,
                "spacingFactor": 1.5,
                "animate": True,
                "animationDuration": 500
            }

        @app.callback(
            Output("node-info", "children"),
            Input("scenario-graph", "tapNodeData")
        )
        def display_node_info(node_data):
            """Display info about selected node."""
            if not node_data:
                return html.Div([
                    html.H4("Scenario Details", style={"color": "#2c3e50"}),
                    html.P("Click on a node to see details", style={"color": "#7f8c8d"})
                ])

            node_id = node_data["id"]
            scenario = self.scenario_map.get(node_id)

            if not scenario:
                return html.Div("Scenario not found")

            # Count incoming and outgoing connections
            outgoing = len(scenario._next_page_ids)
            incoming = sum(1 for s in self.scenarios if node_id in s._next_page_ids)

            return html.Div([
                html.H4(node_data["label"], style={"color": "#2c3e50"}),
                html.Hr(),
                html.P([
                    html.Strong("Full Name: "),
                    html.Span(node_data["full_name"])
                ]),
                html.P([
                    html.Strong("Status: "),
                    html.Span(node_data["status"], style={
                        "backgroundColor": "#2ecc71" if node_data["status"] == "Active" else "#95a5a6",
                        "color": "white",
                        "padding": "2px 8px",
                        "borderRadius": "3px"
                    })
                ]),
                html.P([
                    html.Strong("Tags: "),
                    html.Span(node_data["tags"] or "None")
                ]),
                html.Hr(),
                html.P([
                    html.Strong("Connections:"),
                    html.Br(),
                    f"→ Outgoing: {outgoing}",
                    html.Br(),
                    f"← Incoming: {incoming}"
                ]),
                html.P([
                    html.Strong("Node ID: "),
                    html.Code(node_id, style={"fontSize": "10px", "color": "#7f8c8d"})
                ])
            ])

        return app

    def show(self, debug: bool = True, port: int = 8050, host: str = "127.0.0.1"):
        """
        Launch the scenario viewer web app.

        Args:
            debug: Enable debug mode (default True)
            port: Port to run the server on (default 8050)
            host: Host to run the server on (default 127.0.0.1)
        """
        print("\n" + "=" * 60)
        print(" SCENARIO GRAPH VIEWER")
        print("=" * 60)

        app = self.create_app()

        print(f"\n🚀 Starting server on http://{host}:{port}")
        print("   Press CTRL+C to stop")
        print("=" * 60 + "\n")

        app.run(debug=debug, port=port, host=host)


def main():
    """CLI entry point for scenario viewer."""
    import sys

    # Get database ID from .env or command line
    database_id = os.getenv("NOTION_DATABASE_ID")

    if len(sys.argv) > 1:
        database_id = sys.argv[1]

    if not database_id:
        print("Error: No database ID provided")
        print("\nUsage:")
        print("  python scenario_viewer.py [DATABASE_ID]")
        print("\nOr set NOTION_DATABASE_ID in .env file")
        sys.exit(1)

    # Create and show viewer
    viewer = ScenarioViewer(database_id=database_id)
    viewer.show()


if __name__ == "__main__":
    main()
