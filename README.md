# virginiana-inventory: an MCP server for small-business inventory

A [Model Context Protocol (MCP)](https://modelcontextprotocol.io) server that lets an AI assistant answer inventory questions from a live Google Sheet.

I built it for my small-batch cocktail bitters business, *virginiana* Bitters, so I can ask questions in plain English, like "How many 2 oz. bottles of #3 do I have?" or "What's running low before Saturday's market?", and get answers from current data instead of opening a spreadsheet.

## Example

> **Me:** How many 2 oz. bottles of #3 do I have?
>
> **Claude** *(calls `get_stock` with "#3")*: You have 17 two-ounce bottles of #3 House Aromatic Bitters, plus 5 four-ounce bottles, for 22 total.

## Tools

| Tool | What it does |
|---|---|
| `get_stock(product)` | Looks up one product by full or partial name and returns its 2 oz., 4 oz., and total counts |
| `list_low_stock(threshold=2)` | Lists every product at or below a bottle count, lowest first, for restock planning |

The AI decides when to call each tool from its name, its parameters, and its docstring, so the docstrings are written as instructions to the model.

## How it works

- **Python** with the official [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk) (`MCPServer`)
- Reads the Inventory sheet through Google's public visualization endpoint, so read-only access needs no credentials
- Returns structured JSON that the AI can reason over
- Runs locally over standard input/output (stdio), launched by the AI client

## Setup

Requires [uv](https://docs.astral.sh/uv/).

```bash
git clone https://github.com/benjiespence/virginiana-inventory-mcp.git
cd virginiana-inventory-mcp
uv sync
```

Connect it to Claude Code:

```bash
claude mcp add --scope user virginiana-inventory -- uv --directory /path/to/inventory-mcp run inventory-mcp
```

To use your own sheet, change `SHEET_ID` and `TAB` in `src/inventory_mcp/server.py`. The sheet needs these columns: Product, Type, 2 oz. in stock, 4 oz. in stock, and Total in stock. It must be shared as "Anyone with the link can view."

## Roadmap

- [ ] `record_sale` tool to update counts after a market (requires a Google service account for write access)
- [ ] Market-day summary: sales, low stock, and a restock list in one request

## Built with

Built with [Claude Code](https://claude.com/claude-code) as part of my hands-on AI development learning.

## License

MIT
