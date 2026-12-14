# PinViz MCP server

The PinViz server uses the [Model Context Protocol](https://modelcontextprotocol.io/)
to let an AI assistant look up devices, render wiring diagrams, and work with
illustrated device packages. It runs locally over standard input and output
(stdio).

## Quick start

1. Install the package with `uv tool install pinviz`. This provides both
   `pinviz` and the `pinviz-mcp` server command.
2. Follow the [MCP installation guide](installation.md#configuration-for-mcp-clients)
   to connect Claude Code, Claude Desktop, Codex, OpenCode, GitHub Copilot,
   or another compatible client.
3. Ask the assistant to use PinViz to list available devices. Then try:

   > Use PinViz to draw a Raspberry Pi 5 connected to a BME280 by I²C.
   > Show me the SVG and tell me which physical pins it uses.

## Choose a workflow

| I want to… | Where to start |
|---|---|
| Describe a wiring diagram in plain language | [MCP usage guide](usage.md) |
| Render a diagram with exact package IDs, pins, or board ports | Use `render_package_diagram` with an explicit config. See the [tool reference](mcp-tools.md). |
| Create a reusable illustration from a device photo | [Illustrated-device walkthrough](../features/illustrated-devices.md#walkthrough-add-your-own-illustrated-device) |
| Add a device to the legacy MCP catalog | [Contributing devices](contributing.md) |

Use `pinviz --version` to check the package version and `uv tool upgrade
pinviz` to upgrade the CLI and server together.
