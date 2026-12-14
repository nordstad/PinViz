"""Shared package storage for CLI, Python and MCP.

Precedence: explicit file, project, user, built-in. Legacy device definitions
remain supported by their existing adapters.
"""

import json
import os
import tempfile
import textwrap
from pathlib import Path

import drawsvg as draw
from platformdirs import user_data_path

from .device_package import DevicePackage


class DeviceLibrary:
    def __init__(self, project_dir: str | Path | None = None):
        project = Path(project_dir or Path.cwd()).resolve()
        # A diagram in examples/ can still use the enclosing project's library.
        for parent in (project, *project.parents):
            if (parent / ".pinviz").is_dir() or (parent / ".git").exists():
                project = parent
                break
        self.project_root = project / ".pinviz" / "devices"
        self.user_root = Path(
            os.environ.get("PINVIZ_DEVICE_LIBRARY", user_data_path("pinviz") / "devices")
        )
        self.builtin_root = Path(__file__).parent / "device_configs" / "packages"

    def catalog(self) -> dict:
        devices = {}
        errors = []
        for scope, root in (
            ("builtin", self.builtin_root),
            ("user", self.user_root),
            ("project", self.project_root),
        ):
            for path in sorted(root.glob("*.json")):
                try:
                    package = self.read(path)
                    if package.id != path.stem:
                        raise ValueError("Package ID must match its library filename")
                    devices[package.id] = {
                        "id": package.id,
                        "name": package.name,
                        "category": package.category,
                        "scope": scope,
                        "path": str(path),
                        "readiness": package.readiness(),
                    }
                except (ValueError, OSError) as exc:
                    errors.append({"path": str(path), "error": str(exc)})
        return {"devices": list(devices.values()), "errors": errors}

    @staticmethod
    def read(path: str | Path) -> DevicePackage:
        path = Path(path)
        if path.stat().st_size > 2 * 1024 * 1024:
            raise ValueError("Device package exceeds 2 MB")
        return DevicePackage.model_validate_json(path.read_text())

    def load(self, reference: str, *, base_dir: Path | None = None) -> DevicePackage:
        if reference.endswith(".json") or "/" in reference or "\\" in reference:
            path = Path(reference).expanduser()
            return self.read(path if path.is_absolute() else (base_dir or Path.cwd()) / path)
        # Validate before constructing a path from a client-supplied ID.
        from pydantic import TypeAdapter

        from .device_package import Identifier

        device_id = TypeAdapter(Identifier).validate_python(reference)
        for root in (self.project_root, self.user_root, self.builtin_root):
            path = root / f"{device_id}.json"
            if path.exists():
                package = self.read(path)
                if package.id != device_id:
                    raise ValueError(f"{path}: package ID must match filename")
                return package
        raise FileNotFoundError(
            f"No device package '{reference}' in project, user or built-in library"
        )

    def save(
        self, package: DevicePackage, scope: str = "project", *, overwrite: bool = False
    ) -> Path:
        if scope not in ("project", "user"):
            raise ValueError("Save scope must be project or user; built-ins are added through PRs")
        root = self.project_root if scope == "project" else self.user_root
        root.mkdir(parents=True, exist_ok=True)
        path = root / f"{package.id}.json"
        content = package.model_dump_json(indent=2) + "\n"
        if not overwrite:
            with path.open("x") as stream:
                stream.write(content)
        else:
            with tempfile.NamedTemporaryFile(mode="w", dir=root, delete=False) as stream:
                temporary = Path(stream.name)
                stream.write(content)
            try:
                temporary.replace(path)
            finally:
                temporary.unlink(missing_ok=True)
        return path


def preview_package(package: DevicePackage, output: str | Path) -> Path:
    """Render a labeled draft without making it available for electrical wiring."""
    from .component_renderer import ComponentRenderer
    from .model import Point
    from .theme import Theme, get_color_scheme

    device = package.to_device("illustrated", preview=True)
    device.position = Point(40, 60)
    width = max(device.width + 80, 520)
    readiness = package.readiness()
    blockers = readiness["blockers"]
    connectors = package.illustration.connectors if package.illustration else {}
    if connectors and not package.pins:
        blockers = {
            area: messages
            for area, messages in blockers.items()
            if area in ("appearance", "connector")
        }
    notes = [
        line
        for area, messages in blockers.items()
        for message in messages
        for line in textwrap.wrap(f"{area}: {message}", width=85)
    ]
    height = device.height + 110 + 16 * (len(notes) + len(connectors))
    canvas = draw.Drawing(width, height)
    canvas.append(draw.Rectangle(0, 0, width, height, fill="#FFFFFF"))
    ComponentRenderer(get_color_scheme(Theme.LIGHT)).draw_device(canvas, device)
    for i, (name, connector) in enumerate(connectors.items(), start=1):
        x = device.position.x + connector.position.x
        y = device.position.y + connector.position.y
        canvas.append(draw.Circle(x, y, 7, fill="#1762A9", stroke="#FFFFFF"))
        canvas.append(draw.Text(str(i), 9, x, y + 3, text_anchor="middle", fill="#FFFFFF"))
        canvas.append(
            draw.Text(
                f"{i}. {name} ({connector.kind})",
                11,
                20,
                device.height + 74 + i * 16,
                fill="#333333",
                font_family="Arial, sans-serif",
            )
        )
    for i, note in enumerate(notes):
        canvas.append(
            draw.Text(
                f"DRAFT — {note}",
                10,
                20,
                device.height + 90 + (i + len(connectors)) * 16,
                fill="#9B3F14",
                font_family="Arial, sans-serif",
            )
        )
    path = Path(output)
    path.parent.mkdir(parents=True, exist_ok=True)
    canvas.save_svg(str(path))
    return path


def export_package(package: DevicePackage, directory: str | Path) -> Path:
    """Prepare a reviewable contribution folder; never commit or open a PR."""
    readiness = package.readiness()
    cable_only = not package.pins and package.illustration and package.illustration.connectors
    if cable_only and not readiness["cable_ready"]:
        raise ValueError("Resolve connector and artwork blockers before exporting")
    if not cable_only and not readiness["schematic_ready"]:
        raise ValueError("Resolve electrical blockers before exporting a library contribution")
    if not cable_only and package.illustration and not readiness["illustrated_ready"]:
        raise ValueError("Resolve illustration blockers before exporting")
    if package.footprint and not readiness["breadboard_ready"]:
        raise ValueError("Resolve footprint blockers before exporting")
    if not package.references or not package.license or not package.attribution:
        raise ValueError("Contributions require references, license and attribution")
    if package.illustration and not package.variant:
        raise ValueError("Illustrated contributions require an explicit board variant")
    root = Path(directory) / package.id
    root.mkdir(parents=True, exist_ok=False)
    (root / f"{package.id}.json").write_text(package.model_dump_json(indent=2) + "\n")
    preview_package(package, root / "preview.svg")
    (root / "review.json").write_text(
        json.dumps(
            {
                "install_to": f"src/pinviz/device_configs/packages/{package.id}.json",
                "readiness": readiness,
                "references": package.references,
                "note": "Confirmation is supplied by the author, not independently verified by AI.",
            },
            indent=2,
        )
        + "\n"
    )
    return root
