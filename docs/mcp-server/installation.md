# PinViz MCP Server Installation Guide

Install the PinViz MCP server and connect it to Claude Code, Claude Desktop,
Codex, OpenCode, GitHub Copilot, or another client that supports local stdio.

## Prerequisites

- Python 3.12 or higher
- pip or uv package manager
- An MCP-compatible client (e.g., Claude Desktop, Cline, etc.)

## Installation Methods

Install the `pinviz` package to get both `pinviz` (the CLI) and `pinviz-mcp`
(the server). Pass `pinviz` to uv for both installation and
[upgrades](#updating); `pinviz-mcp` is an executable in that package.

### Using uv (Recommended)

1. **Install uv** (if not already installed):

   ```bash
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

2. **Install PinViz:**

   ```bash
   uv tool install pinviz
   ```

3. **Verify the installation:**

   ```bash
   uv tool list
   pinviz --version
   ```

   `uv tool list` should show `pinviz` and `pinviz-mcp` under the `pinviz`
   package. `pinviz --version` reports the package version.

### Using pip

```bash
pip install pinviz
pinviz --version
```

### From source (For contributors)

1. **Clone the repository:**

   ```bash
   git clone https://github.com/nordstad/PinViz.git
   cd PinViz
   ```

2. **Install dependencies:**

   ```bash
   uv sync --dev
   ```

3. **Check the package version:**

   ```bash
   uv run pinviz --version
   ```

## Configuration for MCP Clients

With `uv tool install pinviz` or a `pip` install on your PATH, configure the
client to launch `pinviz-mcp` directly. For a source checkout or a project
dependency installed with `uv add`, use `uv run --directory` with the
absolute path to the checkout or project:

```bash
uv run --directory "/absolute/path/to/PinViz" pinviz-mcp
```

### Claude Code

```bash
claude mcp add --transport stdio pinviz -- pinviz-mcp
claude mcp list
```

For a source checkout, use this registration command instead:

```bash
claude mcp add --transport stdio pinviz -- \
  uv run --directory "/absolute/path/to/PinViz" pinviz-mcp
```

### Claude Desktop

Open **Settings → Developer → Edit Config** and add PinViz under `mcpServers`
in `claude_desktop_config.json`:

```json
{
  "mcpServers": {
    "pinviz": {
      "command": "pinviz-mcp"
    }
  }
}
```

**For a source checkout**, use `uv` as the command and pass these arguments
instead:

```json
{
  "mcpServers": {
    "pinviz": {
      "command": "uv",
      "args": ["run", "--directory", "/absolute/path/to/PinViz", "pinviz-mcp"]
    }
  }
}
```

Quit and reopen Claude Desktop for the changes to take effect.

### Codex

After installing PinViz, register it with the [Codex CLI][codex-mcp]:

```bash
codex mcp add pinviz -- pinviz-mcp
codex mcp list
```

For a source checkout, use this registration command instead:

```bash
codex mcp add pinviz -- uv run --directory "/absolute/path/to/PinViz" pinviz-mcp
```

The CLI and IDE extension share the same user configuration. Start a new
Codex session and use `/mcp` to check that PinViz is available.

[codex-mcp]: https://developers.openai.com/codex/mcp

### OpenCode

After installing PinViz, register it with the [OpenCode v2 CLI][opencode-mcp]:

```bash
opencode mcp add pinviz --global -- pinviz-mcp
opencode mcp list
```

Omit `--global` to configure PinViz only for the current project. Look for
`pinviz` marked as connected in the list or under `/mcps` in OpenCode.

For a source checkout, run this from the workspace where you'll use PinViz:

```bash
opencode mcp add pinviz -- uv run --directory "/absolute/path/to/PinViz" pinviz-mcp
```

[opencode-mcp]: https://opencode.ai/docs/mcp-servers

### GitHub Copilot (VS Code)

After installing PinViz, add the following to your workspace's
[`.mcp.json`](https://code.visualstudio.com/docs/agents/reference/mcp-configuration#_portable-configuration):

```json
{
  "mcpServers": {
    "pinviz": {
      "type": "stdio",
      "command": "pinviz-mcp",
      "tools": ["*"]
    }
  }
}
```

For a source checkout, set `"command": "uv"` and add
`"args": ["run", "--directory", "/absolute/path/to/PinViz", "pinviz-mcp"]`
to the `pinviz` entry.

In Copilot Chat, ask: “Use PinViz to list available Raspberry Pi devices.”

### Other MCP Clients

Configure a local stdio server named `pinviz` using your client's MCP settings.
For an installed copy, use `pinviz-mcp` as the executable. For a source
checkout, use `uv` as the executable with `run`, `--directory`, the absolute
checkout path, and `pinviz-mcp` as separate arguments.

## Set Up With a Coding Agent

Paste this prompt into Claude Code, Codex, OpenCode, or another coding agent
with terminal access on the machine where the client runs:

```text
Set up the PinViz MCP server for this client. Check `uv tool list` first.
If PinViz isn't installed as a uv tool, run `uv tool install pinviz`.
Use `pinviz --version` to check the installed version.

Check the client's existing MCP configuration. If PinViz isn't configured,
register `pinviz-mcp` as a local stdio server named `pinviz`:
- Claude Code: `claude mcp add --transport stdio pinviz -- pinviz-mcp`
- Codex: `codex mcp add pinviz -- pinviz-mcp`
- OpenCode v2: `opencode mcp add pinviz --global -- pinviz-mcp`

Preserve existing MCP entries and ask before replacing a PinViz entry.
Verify registration with the client's `mcp list` command. If the PinViz
tools are available in this session, call `list_devices` and report the
result. Otherwise, tell me how to check the connection from the client.
```

The agent may need approval to install the package or write to your user
configuration.

## Optional Skill for Device Illustration

The MCP server can generate wiring diagrams without any agent skills.
If you want your assistant to create reusable device illustrations from photos,
follow the [illustrate-device skill installation](../features/illustrated-devices.md#install-the-optional-illustrate-device-skill).
The `skills` CLI installs just that skill without a manual PinViz checkout.

## Verifying the Installation

Use `pinviz --version` for the shared package version. `pinviz-mcp` does not
support `--version` or `--help`; it starts the stdio server and waits for
requests. To verify the server itself, connect an MCP client and try a tool.

### Test 1: Check MCP Server Communication

1. Open Claude Desktop
2. Start a new conversation
3. Type: "List available Raspberry Pi devices"
4. Claude should respond with a list of devices from the PinViz database

### Test 2: Generate a Simple Diagram

1. In Claude Desktop, type: "Connect a BME280 sensor to my Raspberry Pi"
2. Claude should generate a wiring diagram showing the connections

### Test 3: Use MCP Tools Directly

In Claude Desktop, you can inspect available MCP tools:

1. Type: "What MCP tools are available?"
2. Look for PinViz tools like:
   - `list_devices`
   - `get_device_info`
   - `generate_diagram`
   - `search_devices_by_tags`
   - `parse_device_from_url`

## Troubleshooting

### Issue: "Command not found: pinviz-mcp"

**Solution:** The installation directory is not in your PATH.

**For pip users:**

```bash
# Find where pip installed the script
pip show pinviz | grep Location
# Add to PATH or use full path in config
```

**For uv users:**

If you used `uv tool install pinviz`, check `uv tool list` for both executables.
Run `uv tool update-shell` and reopen your terminal if uv's executable
directory is missing from your PATH. If your MCP client cannot find
`pinviz-mcp`, use its absolute path in the client config. Run
`uv tool dir --bin` to find the directory (`pinviz-mcp.exe` on Windows).

### Issue: Claude Desktop doesn't show PinViz tools

**Solution:** Check the Claude Desktop logs for errors.

**macOS/Linux:**

```bash
tail -f ~/Library/Logs/Claude/mcp*.log
```

**Windows:**

```
%APPDATA%\Claude\logs\mcp*.log
```

Common issues:

- Python version too old (need 3.12+)
- Missing dependencies (run `pip install pinviz` again)
- Incorrect path in config file

### Issue: "Module not found" errors

**Solution:** Ensure all dependencies are installed:

```bash
pip install pinviz --upgrade
```

For a uv tool install, use `uv tool upgrade pinviz --reinstall`. For a source
checkout, run:

```bash
uv sync
```

### Issue: MCP server starts but tools fail

**Solution:** Check that the device database is accessible:

```bash
python -c "from pinviz.mcp.device_manager import DeviceManager; dm = DeviceManager(); print(f'Loaded {len(dm.devices)} devices')"
```

You should see "Loaded 25 devices" (or more if you've added custom devices).

## Environment Variables

The PinViz MCP server supports the following environment variables:

- `ANTHROPIC_API_KEY`: Required for natural language parsing and URL-based device parsing
  - Get your API key from: https://console.anthropic.com/
  - Set in your shell config or `.env` file

Example:

```bash
export ANTHROPIC_API_KEY="sk-ant-..."
```

For Claude Desktop, add to your config:

```json
{
  "mcpServers": {
    "pinviz": {
      "command": "pinviz-mcp",
      "env": {
        "ANTHROPIC_API_KEY": "sk-ant-..."
      }
    }
  }
}
```

## Updating

Update the `pinviz` package to upgrade both executables:

```bash
# Using uv (recommended)
uv tool upgrade pinviz

# OR using pip
pip install --upgrade pinviz
```

### From source

```bash
cd PinViz
git pull
uv sync
```

## Next Steps

- Read the [Usage Guide](usage.md) for examples
- Learn how to [contribute devices](contributing.md)
- Explore the [device database](https://github.com/nordstad/PinViz/blob/main/src/pinviz/mcp/devices/database.json)

## Support

- Report issues: https://github.com/nordstad/PinViz/issues
- Documentation: https://nordstad.github.io/PinViz/
- MCP Specification: https://spec.modelcontextprotocol.io/
