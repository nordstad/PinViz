"""MCP tools for the shared device-package authoring workflow."""

import json
from pathlib import Path

from ..device_library import DeviceLibrary, export_package, preview_package
from ..device_package import DevicePackage


def get_device_package_schema() -> str:
    """Get the authoring schema. The client interprets photos; PinViz renders structured geometry.

    Never mark pins/specifications confirmed based on an unreadable image. Save
    unresolved questions in the package, preview drafts, and ask for evidence.
    For cable peripherals, use illustration.connectors for named USB, CSI, HDMI
    or Ethernet sockets. A cable-only package does not need GPIO pins.
    """
    return json.dumps(DevicePackage.model_json_schema())


def list_device_packages(project_dir: str | None = None, query: str = "") -> str:
    """List built-in, personal and project packages, including draft readiness and load errors."""
    catalog = DeviceLibrary(project_dir).catalog()
    catalog["devices"] = [
        d
        for d in catalog["devices"]
        if query.lower() in f"{d['id']} {d['name']} {d['category']}".lower()
    ]
    return json.dumps(catalog, indent=2)


def get_device_package(reference: str, project_dir: str | None = None) -> str:
    """Read a package ID or JSON path, preserving its questions and artwork for editing."""
    try:
        package = DeviceLibrary(project_dir).load(
            reference, base_dir=Path(project_dir) if project_dir else None
        )
        return json.dumps(
            {"package": package.model_dump(mode="json"), "readiness": package.readiness()}, indent=2
        )
    except (ValueError, OSError) as exc:
        return _error(exc)


def validate_device_package(package_data: dict) -> str:
    """Validate a draft and report readiness for pin wiring, cable artwork, and breadboards.

    Passing structural validation does not independently verify the author's pinout.
    """
    try:
        package = DevicePackage.model_validate(package_data)
        return json.dumps({"status": "valid", **package.readiness()}, indent=2)
    except ValueError as exc:
        return _error(exc)


def save_device_package(
    package_data: dict,
    scope: str = "project",
    project_dir: str | None = None,
    overwrite: bool = False,
) -> str:
    """Save a reusable package or incomplete draft. Scope: project or user.

    Read an existing package before editing; overwrite must be explicitly requested.
    This does not publish to the built-in library or create a PR.
    """
    try:
        package = DevicePackage.model_validate(package_data)
        path = DeviceLibrary(project_dir).save(package, scope, overwrite=overwrite)
        return json.dumps(
            {"status": "saved", "path": str(path), "readiness": package.readiness()}, indent=2
        )
    except (ValueError, OSError) as exc:
        return _error(exc)


def preview_device_package(package_data: dict, output_path: str) -> str:
    """Render a labeled SVG preview, including unresolved questions. Drafts are allowed.

    output_path is an SVG file to show the user. This does not confirm electrical
    data or save the package in a library.
    """
    try:
        package = DevicePackage.model_validate(package_data)
        path = preview_package(package, output_path)
        return json.dumps(
            {"status": "preview", "path": str(path.resolve()), "readiness": package.readiness()},
            indent=2,
        )
    except (ValueError, OSError) as exc:
        return _error(exc)


def export_device_package(reference: str, output_dir: str, project_dir: str | None = None) -> str:
    """Export a PR-ready folder containing package JSON, preview SVG and review metadata.

    Requires resolved electrical data and references/license/attribution. Does not
    submit a PR. The user can use the local package before any contribution merges.
    """
    try:
        package = DeviceLibrary(project_dir).load(
            reference, base_dir=Path(project_dir) if project_dir else None
        )
        path = export_package(package, output_dir)
        return json.dumps({"status": "exported", "path": str(path.resolve())})
    except (ValueError, OSError) as exc:
        return _error(exc)


def render_package_diagram(config: dict, output_path: str, project_dir: str | None = None) -> str:
    """Render an explicit diagram with any mix of generic and illustrated devices.

    Use `package` for a library ID or JSON path and `type` for legacy devices.
    Top-level `appearance` defaults to generic; each device can override it.
    `layout` independently selects schematic or breadboard. Draft electrical
    definitions cannot be wired. Use this instead of natural-language generation
    for exact variants, custom packages, mixed appearances and physical footprints.
    For an illustrated cable on Pi 4 or Pi 5, put `board_port`, `device`, `package`
    and `device_port` in a `cables` entry. `device_port` names an illustration connector.
    """
    from ..config_loader import ConfigLoader
    from ..render_svg import SVGRenderer

    try:
        loader = ConfigLoader(emit_validation_output=False, base_dir=project_dir)
        diagram = loader.load_from_dict(config)
        path = Path(output_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        SVGRenderer().render(diagram, path)
        return json.dumps({"status": "rendered", "path": str(path.resolve())})
    except (ValueError, OSError) as exc:
        return _error(exc)


def _error(exc: Exception) -> str:
    return json.dumps({"status": "error", "error": str(exc)})


def check_diagram_visuals(svg_path: str, png_path: str) -> str:
    """Check actual browser geometry and create an uncropped PNG preview.

    Reports clipping, overlapping devices and overlapping labels. Requires the
    optional Playwright visual dependencies and Chromium on the server. These
    checks are provider-independent. Inspect the PNG as well: passing geometry
    checks does not prove that the visual composition or hardware is correct.
    """
    from ..visual_check import check_svg_file

    try:
        result = check_svg_file(svg_path, png_path)
        return json.dumps({"status": "fail" if result["errors"] else "pass", **result}, indent=2)
    except Exception as exc:
        # Includes optional browser installation/startup errors from Playwright.
        return _error(exc)


def register_package_tools(server) -> None:
    for tool in (
        get_device_package_schema,
        list_device_packages,
        get_device_package,
        validate_device_package,
        save_device_package,
        preview_device_package,
        export_device_package,
        render_package_diagram,
        check_diagram_visuals,
    ):
        server.tool()(tool)
