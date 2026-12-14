# Installation

PinViz requires Python 3.12 or later.

## Choose Your Install Method

| Method | Best for | Upgrade command |
| --- | --- | --- |
| `brew install pinviz` | macOS | `brew upgrade pinviz` |
| `uv tool install pinviz` | CLI and MCP server | `uv tool upgrade pinviz` |
| `pipx install pinviz` | CLI and MCP server | `pipx upgrade pinviz` |
| `uv add pinviz` | uv project | `uv add pinviz@latest` |
| `pip install pinviz` | Active venv | `pip install --upgrade pinviz` |

**Not sure?** Use `uv tool install pinviz` to put both commands on your PATH
without changing any project environment.

## Homebrew (macOS)

The easiest way to install on macOS:

```zsh
brew tap nordstad/pinviz
brew install pinviz
```

Shell completions for bash, zsh, and fish are installed automatically.

To upgrade:

```zsh
brew upgrade pinviz
```

## Standalone CLI and MCP Server

Install as a standalone tool using [uv](https://docs.astral.sh/uv/):

```bash
uv tool install pinviz
```

The `pinviz` package provides two executables: `pinviz` for the CLI and
`pinviz-mcp` for the [MCP server](../mcp-server/installation.md). Install and
upgrade them together using the package name `pinviz`:

```bash
uv tool upgrade pinviz
```

**Alternative:** You can also use `pipx` for isolated CLI tool installations:

```bash
pipx install pinviz
```

## As a Project Dependency

If you want to use PinViz as a library in your Python project:

```bash
uv add pinviz
```

```bash
pip install pinviz
```

!!! note
    If you install with `uv add`, run `uv run pinviz` or `uv run pinviz-mcp`
    from your project. For commands on your PATH, use `uv tool install` instead.

## Verify Installation

Check the installed package version:

```bash
pinviz --version
```

For a uv tool install, `uv tool list` shows both executables under `pinviz`.
`pinviz-mcp` does not support `--version` or `--help`; it starts the server
and waits for an MCP client on standard input.

!!! tip
    If you installed with `uv add`, use `uv run pinviz --version` instead.

## Development Installation

For contributing to PinViz, clone the repository and install in development mode:

```bash
# Clone repository
git clone https://github.com/nordstad/PinViz.git
cd PinViz

# Install dependencies
uv sync --dev

# Verify installation
uv run pinviz --help
```

## Requirements

- Python 3.12 or later
- Dependencies:
    - `drawsvg~=2.4` - SVG generation
    - `pyyaml>=6.0.1` - YAML configuration parsing
    - `typer>=0.12.0` - CLI framework
    - `rich>=13.7.0` - Terminal output formatting
    - `structlog>=24.1.0` - Structured logging

All dependencies are installed automatically when you install PinViz.

## Next Steps

- Continue to the [Quick Start Tutorial](quickstart.md)
- Learn about [CLI Usage](../guide/cli.md)
- Explore the [Python API](../guide/python-api.md)
