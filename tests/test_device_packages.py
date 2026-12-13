"""Package authoring is shared by CLI/MCP and preserves wiring geometry."""

import json
import xml.etree.ElementTree as ET
from copy import deepcopy
from pathlib import Path

import pytest
from typer.testing import CliRunner

from pinviz.breadboard import BreadboardRenderer, stepstick_seat
from pinviz.cli import app
from pinviz.config_loader import ConfigLoader
from pinviz.device_library import DeviceLibrary, export_package, preview_package
from pinviz.device_package import DevicePackage
from pinviz.mcp import package_tools
from pinviz.mcp.adapters import McpDeviceAdapter
from pinviz.model import Point
from pinviz.render_svg import SVGRenderer

ROOT = Path(__file__).parent.parent


@pytest.fixture
def library(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setenv("PINVIZ_DEVICE_LIBRARY", str(tmp_path / "personal"))
    return DeviceLibrary(tmp_path)


@pytest.fixture
def package():
    return DeviceLibrary.read(ROOT / "src/pinviz/device_configs/packages/tmc2209_btt.json")


def diagram_config(*devices, layout="schematic", appearance="generic"):
    return {
        "title": "Package integration",
        "board": "raspberry_pi_5",
        "layout": layout,
        "appearance": appearance,
        "devices": list(devices),
        "connections": [
            {"board_pin": 36 + i, "device": device["name"], "device_pin": "STEP"}
            for i, device in enumerate(devices)
        ],
    }


def test_draft_can_be_saved_and_previewed_but_not_wired(library, tmp_path):
    draft = DeviceLibrary.read(ROOT / "examples/device_packages/sensor_draft.json")
    library.save(draft)
    loaded = library.load(draft.id)
    assert loaded == draft
    ready = loaded.readiness()
    assert ready["preview_ready"]
    assert not ready["schematic_ready"]
    assert not ready["illustrated_ready"]
    assert not ready["breadboard_ready"]
    output = preview_package(loaded, tmp_path / "draft.svg")
    text = output.read_text()
    ET.fromstring(text)
    assert "DRAFT" in text
    assert "close-up" in text
    for appearance in ("generic", "illustrated"):
        with pytest.raises(ValueError, match="draft"):
            loaded.to_device(appearance)


def test_library_precedence_and_no_implicit_overwrite(library, package):
    user_package = package.model_copy(update={"name": "Personal"})
    project_package = package.model_copy(update={"name": "Project"})
    assert library.load(package.id).name == package.name
    library.save(user_package, "user")
    assert library.load(package.id).name == "Personal"
    path = library.save(project_package)
    assert library.load(package.id).name == "Project"
    entry = next(item for item in library.catalog()["devices"] if item["id"] == package.id)
    assert entry["scope"] == "project"
    with pytest.raises(FileExistsError):
        library.save(package)
    library.save(package, overwrite=True)
    assert library.load(package.id) == package
    assert json.loads(path.read_text())["format_version"] == 1


def test_malformed_local_override_is_not_silently_replaced_by_builtin(library, package):
    path = library.save(package)
    path.write_text('{"broken":')
    with pytest.raises(ValueError):
        library.load(package.id)
    assert library.catalog()["errors"][0]["path"] == str(path)


def test_explicit_file_reference_resolves_relative_to_diagram(library, package, tmp_path):
    folder = tmp_path / "project"
    folder.mkdir()
    (folder / "device.json").write_text(package.model_dump_json())
    config = diagram_config(
        {"package": "./device.json", "name": "Driver"}, appearance="illustrated"
    )
    (folder / "diagram.json").write_text(json.dumps(config))
    diagram = ConfigLoader().load_from_file(folder / "diagram.json")
    assert diagram.devices[0].illustration is not None
    assert diagram.devices[0].get_pin_by_name("STEP").position == Point(10, 130)


def test_subdirectory_resolves_enclosing_project_library(library, package, tmp_path):
    library.save(package.model_copy(update={"name": "Local driver"}))
    subdir = tmp_path / "examples"
    subdir.mkdir()
    assert DeviceLibrary(subdir).load(package.id).name == "Local driver"


def test_multiple_illustrations_and_generic_override(library, package, tmp_path):
    library.save(package)
    config = diagram_config(
        {"package": package.id, "name": "Detailed A"},
        {"package": package.id, "name": "Detailed B"},
        {"package": package.id, "name": "Simple", "appearance": "generic"},
        appearance="illustrated",
    )
    diagram = ConfigLoader().load_from_dict(config)
    assert [d.illustration is not None for d in diagram.devices] == [True, True, False]
    assert diagram.devices[0] is not diagram.devices[1]
    output = tmp_path / "mixed.svg"
    SVGRenderer().render(diagram, output)
    tree = ET.fromstring(output.read_text())
    assert len(tree.findall(".//{*}text")) > 16
    assert "STEPPER" in output.read_text()
    config["appearance"] = "generic"
    simple = ConfigLoader().load_from_dict(config)
    assert all(d.illustration is None for d in simple.devices)


def test_generic_fallback_without_artwork(library, package):
    data = package.model_dump(mode="json")
    data["illustration"] = None
    package = DevicePackage.model_validate(data)
    library.save(package)
    diagram = ConfigLoader().load_from_dict(
        diagram_config({"package": package.id, "name": "No artwork"}, appearance="illustrated")
    )
    assert diagram.devices[0].illustration is None


def test_legacy_and_package_mix_without_explicit_package_name(library, package):
    config = {
        "title": "Mixed",
        "appearance": "illustrated",
        "devices": [{"package": package.id}, {"type": "bme280", "name": "Sensor"}],
        "connections": [
            {"board_pin": 36, "device": package.name, "device_pin": "STEP"},
            {"board_pin": 1, "device": "Sensor", "device_pin": "VCC"},
        ],
    }
    diagram = ConfigLoader().load_from_dict(config)
    assert diagram.devices[0].illustration
    assert not diagram.devices[1].illustration


def test_unknown_appearance_is_rejected(library, package):
    with pytest.raises(ValueError, match="appearance"):
        ConfigLoader().load_from_dict(
            diagram_config({"package": package.id, "name": "Driver", "appearance": "photo"})
        )


def test_unknown_anchor_and_duplicate_pin_names_rejected(package):
    data = package.model_dump(mode="json")
    data["illustration"]["anchors"]["UNKNOWN"] = {"x": 20, "y": 20}
    with pytest.raises(ValueError, match="defined pins"):
        DevicePackage.model_validate(data)
    data = package.model_dump(mode="json")
    data["pins"][1]["name"] = data["pins"][0]["name"]
    with pytest.raises(ValueError, match="unique"):
        DevicePackage.model_validate(data)


@pytest.mark.parametrize("value", [float("nan"), float("inf"), -1, 0])
def test_invalid_art_dimensions_rejected(package, value):
    data = package.model_dump(mode="json")
    data["illustration"]["width"] = value
    with pytest.raises(ValueError):
        DevicePackage.model_validate(data)


def test_missing_anchor_blocks_illustrated_not_generic(package):
    data = package.model_dump(mode="json")
    del data["illustration"]["anchors"]["STEP"]
    partial = DevicePackage.model_validate(data)
    assert partial.readiness()["schematic_ready"]
    assert not partial.readiness()["illustrated_ready"]
    assert partial.to_device("generic")
    with pytest.raises(ValueError, match="STEP"):
        partial.to_device("illustrated")


def test_ambiguous_pin_anchor_is_rejected(package):
    data = package.model_dump(mode="json")
    data["illustration"]["anchors"]["STEP"] = data["illustration"]["anchors"]["DIR"]
    with pytest.raises(ValueError, match="distinct illustration anchors"):
        DevicePackage.model_validate(data)


def test_unresolved_electrical_question_blocks_confirmed_flags(package):
    data = package.model_dump(mode="json")
    data["questions"] = [{"area": "electrical", "question": "Which revision?"}]
    assert not DevicePackage.model_validate(data).readiness()["schematic_ready"]


@pytest.mark.parametrize("change", ["same_hole", "same_strip", "outside"])
def test_invalid_footprint_rejected(package, change):
    data = package.model_dump(mode="json")
    pins = data["footprint"]["pins"]
    if change == "same_hole":
        pins["MS1"] = pins["EN"]
    elif change == "same_strip":
        pins["MS1"] = {"column": "c", "row": 0}
    else:
        pins["MS1"] = {"column": "i", "row": 0}
    with pytest.raises(ValueError):
        DevicePackage.model_validate(data)


def test_mismatched_artwork_cannot_claim_breadboard_ready(package):
    data = package.model_dump(mode="json")
    data["illustration"]["anchors"]["STEP"]["y"] = 131
    changed = DevicePackage.model_validate(data)
    assert changed.readiness()["illustrated_ready"]
    assert not changed.readiness()["breadboard_ready"]


def test_breadboard_package_seats_and_render(library, package, tmp_path):
    config = diagram_config(
        {"package": package.id, "name": "Detailed"},
        {"package": package.id, "name": "Generic", "appearance": "generic"},
        layout="breadboard",
        appearance="illustrated",
    )
    diagram = ConfigLoader().load_from_dict(config)
    assert stepstick_seat(diagram.devices[0], "VDD") == ("f", 6)
    renderer = BreadboardRenderer()
    renderer.render(diagram, tmp_path / "breadboard.svg")
    x, y, row = renderer._module_pin_xy(diagram.devices[0], "STEP")
    assert x == renderer.geo.x["b"]
    assert row == renderer.module_row["Detailed"] + 6
    assert y == renderer.geo.y(row)
    assert "STEPPER" in (tmp_path / "breadboard.svg").read_text()
    tree = ET.parse(tmp_path / "breadboard.svg")
    labels = [node for node in tree.findall(".//{*}text") if node.text == "VDD"]
    assert labels[-1].attrib["text-anchor"] == "end"
    assert float(labels[-1].attrib["x"]) < renderer.geo.x["f"]


def test_breadboard_rejects_missing_footprint(library, package, tmp_path):
    data = package.model_dump(mode="json")
    data["footprint"] = None
    library.save(DevicePackage.model_validate(data))
    diagram = ConfigLoader().load_from_dict(
        diagram_config({"package": package.id, "name": "Driver"}, layout="breadboard")
    )
    with pytest.raises(ValueError, match="footprint is not ready"):
        BreadboardRenderer().render(diagram, tmp_path / "bad.svg")


def test_export_is_portable_and_requires_attribution(library, package, tmp_path):
    root = export_package(package, tmp_path / "export")
    assert library.read(root / f"{package.id}.json") == package
    assert ET.parse(root / "preview.svg")
    assert json.loads((root / "review.json").read_text())["readiness"]["schematic_ready"]
    with pytest.raises(FileExistsError):
        export_package(package, tmp_path / "export")
    with pytest.raises(ValueError, match="attribution"):
        export_package(package.model_copy(update={"attribution": None}), tmp_path / "other")


def test_mcp_save_load_render_export_round_trip(library, package, tmp_path):
    data = package.model_dump(mode="json")
    result = json.loads(package_tools.save_device_package(data))
    assert result["status"] == "saved"
    loaded = json.loads(package_tools.get_device_package(package.id))
    assert loaded["package"] == data
    assert json.loads(package_tools.list_device_packages(query="tmc"))["devices"]
    assert json.loads(package_tools.validate_device_package(data))["illustrated_ready"]
    assert json.loads(package_tools.get_device_package_schema())["properties"]["illustration"]
    config = diagram_config({"package": package.id, "name": "MCP"}, appearance="illustrated")
    rendered = json.loads(package_tools.render_package_diagram(config, str(tmp_path / "mcp.svg")))
    assert rendered["status"] == "rendered"
    assert "STEPPER" in Path(rendered["path"]).read_text()
    result = json.loads(package_tools.export_device_package(package.id, str(tmp_path / "export")))
    assert result["status"] == "exported"
    adapted = McpDeviceAdapter().adapt(
        {"package": package.id, "name": "Adapted", "appearance": "illustrated"}
    )
    assert adapted.name == "Adapted"
    assert adapted.illustration == package.illustration


def test_mcp_invalid_data_is_structured_error():
    response = json.loads(package_tools.validate_device_package({"id": "../escape"}))
    assert response["status"] == "error"
    response = json.loads(package_tools.get_device_package("missing-device"))
    assert response["status"] == "error"


def test_cli_import_preview_and_export(library, package, tmp_path):
    source = tmp_path / "input.json"
    source.write_text(package.model_dump_json())
    runner = CliRunner()
    for args in (
        ["library", "add", str(source)],
        ["library", "validate", package.id],
        ["library", "preview", package.id, "-o", str(tmp_path / "cli.svg")],
        ["library", "export", package.id, "-o", str(tmp_path / "export")],
    ):
        result = runner.invoke(app, args)
        assert result.exit_code == 0, result.output
    assert "STEPPER" in (tmp_path / "cli.svg").read_text()


def test_artwork_is_data_only_and_text_is_escaped(package, tmp_path):
    data = deepcopy(package.model_dump(mode="json"))
    data["illustration"]["elements"].append(
        {"kind": "text", "x": 70, "y": 20, "text": "<script>alert(1)</script>"}
    )
    output = preview_package(DevicePackage.model_validate(data), tmp_path / "escaped.svg")
    assert not ET.parse(output).findall(".//{*}script")
    data["illustration"]["elements"].append({"kind": "svg", "content": "<script/>"})
    with pytest.raises(ValueError):
        DevicePackage.model_validate(data)
