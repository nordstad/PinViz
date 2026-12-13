"""Local device-library authoring commands, using the same operations as MCP."""

import json
from pathlib import Path
from typing import Annotated

import typer

from ...device_library import DeviceLibrary, export_package, preview_package
from ...device_package import DevicePackage

app = typer.Typer(help="Create, preview and share portable device packages.", no_args_is_help=True)


@app.command("list")
def list_packages() -> None:
    """List packages and readiness as JSON (project > user > built-in)."""
    typer.echo(json.dumps(DeviceLibrary().catalog(), indent=2))


@app.command("schema")
def schema() -> None:
    """Print the package JSON schema for AI-assisted or manual authoring."""
    typer.echo(json.dumps(DevicePackage.model_json_schema(), indent=2))


@app.command("validate")
def validate(reference: str) -> None:
    """Validate a file or package ID; report unresolved information as JSON."""
    package = DeviceLibrary().load(reference)
    typer.echo(json.dumps(package.readiness(), indent=2))


@app.command("add")
def add(
    path: Path,
    scope: Annotated[str, typer.Option(help="project or user")] = "project",
    overwrite: Annotated[bool, typer.Option(help="Replace an existing package")] = False,
) -> None:
    """Import a package (including an incomplete draft) from JSON."""
    library = DeviceLibrary()
    result = library.save(library.read(path), scope, overwrite=overwrite)
    typer.echo(str(result))


@app.command("preview")
def preview(reference: str, output: Annotated[Path, typer.Option("-o", "--output")]) -> None:
    """Render a device-only SVG; incomplete drafts show their unresolved questions."""
    typer.echo(str(preview_package(DeviceLibrary().load(reference), output)))


@app.command("export")
def export(reference: str, output: Annotated[Path, typer.Option("-o", "--output")]) -> None:
    """Prepare a contribution folder without opening a PR."""
    typer.echo(str(export_package(DeviceLibrary().load(reference), output)))
