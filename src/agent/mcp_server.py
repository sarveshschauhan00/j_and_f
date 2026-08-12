import sys
import os
from pathlib import Path

# Ensure we can import part 1 modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from mcp.server.fastmcp import FastMCP
from agent.tools import (
    get_panel_data,
    list_all_panels,
    validate_panels,
    quantities,
    clearance_check,
    check_all_clearances
)

# Initialize FastMCP Server
mcp = FastMCP("BuildTwin_Eval_Tools")

@mcp.tool()
def get_panel_data_mcp(panel_id: str) -> str:
    """Gets the raw dimensions, name, and openings data for a specific panel."""
    return get_panel_data(panel_id)

@mcp.tool()
def list_all_panels_mcp() -> str:
    """Lists all panel IDs and their names from the dataset."""
    return list_all_panels()

@mcp.tool()
def validate_panels_mcp(panel_ids: list[str]) -> str:
    """Returns validation defects for specific panels."""
    return validate_panels(panel_ids)

@mcp.tool()
def quantities_mcp(panel_id: str, union_overlapping: bool = True) -> str:
    """Computes quantities (gross area, net area, volume, weight) for a panel."""
    return quantities(panel_id, union_overlapping)

@mcp.tool()
def clearance_check_mcp(panel_id: str, min_clearance_mm: float) -> str:
    """Checks if openings in a panel meet a custom minimum edge clearance."""
    return clearance_check(panel_id, min_clearance_mm)

@mcp.tool()
def check_all_clearances_mcp(min_clearance_mm: float) -> str:
    """Checks ALL panels in the dataset against a minimum clearance."""
    return check_all_clearances(min_clearance_mm)

if __name__ == "__main__":
    mcp.run()
