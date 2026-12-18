"""Inventory MCP server for virginiana Bitters.

Gives an AI assistant (like Claude Code) tools to read the business's
Inventory Google Sheet, so you can ask questions like
"How many #2 Orange are left?" in plain English.
"""

import json

import httpx
from mcp.server.mcpserver import MCPServer

# The Inventory sheet is shared as "Anyone with the link can view", so it can
# be read without a password through Google's public "gviz" endpoint.
SHEET_ID = "1gwZtf2W5FsF-CHQZiF0qJPjppsDoci4cfTQnlKMUqgY"
TAB = "Inventory"
URL = f"https://docs.google.com/spreadsheets/d/{SHEET_ID}/gviz/tq"

server = MCPServer(
    "virginiana-inventory",
    instructions=(
        "Tools for checking virginiana Bitters stock. Counts are bottles. "
        "Bitters come in 2 oz. and 4 oz. bottles; extracts come in 2 oz. only."
    ),
)


def to_int(value) -> int | None:
    """Turn a sheet cell into a whole number, or None if the cell is empty."""
    return None if value is None else int(value)


def fetch_inventory() -> list[dict]:
    """Download the Inventory sheet and return one dictionary per product."""
    response = httpx.get(
        URL,
        params={"tqx": "out:json", "headers": "1", "sheet": TAB},
        timeout=15,
        follow_redirects=True,
    )
    response.raise_for_status()

    # Google wraps the JSON in a JavaScript call, so cut out just the {...} part.
    text = response.text
    data = json.loads(text[text.index("{") : text.rindex("}") + 1])

    products = []
    for row in data["table"]["rows"]:
        cells = [cell["v"] if cell else None for cell in row["c"]]
        if not cells[0]:
            continue  # skip blank rows
        products.append(
            {
                "product": cells[0],
                "type": cells[1],
                "two_oz": to_int(cells[2]),
                "four_oz": to_int(cells[3]),
                "total": to_int(cells[4]) or 0,
            }
        )
    return products


@server.tool()
def get_stock(product: str) -> dict:
    """Look up how many bottles of a product are in stock.

    Args:
        product: Full or partial product name, such as "#2 Orange" or "lavender".
    """
    query = product.lower().strip()
    matches = [p for p in fetch_inventory() if query in p["product"].lower()]
    if not matches:
        raise ValueError(f"No product matches '{product}'.")
    return {"matches": matches}


@server.tool()
def list_low_stock(threshold: int = 2) -> dict:
    """List products that are sold out or running low, lowest first.

    Use this to plan what to make or restock before a market.

    Args:
        threshold: Include products with this many bottles or fewer in total.
            Defaults to 2.
    """
    low = sorted(
        (p for p in fetch_inventory() if p["total"] <= threshold),
        key=lambda p: (p["total"], p["product"]),
    )
    return {"threshold": threshold, "count": len(low), "low_stock": low}


def main() -> None:
    """Start the server. It talks to the AI over standard input/output."""
    server.run()
