"""Browser-level geometry checks, enabled in CI and with PINVIZ_VISUAL_TESTS=1."""

import os
import struct
from pathlib import Path

import pytest

from pinviz.config_loader import ConfigLoader
from pinviz.device_library import DeviceLibrary, preview_package
from pinviz.render_svg import SVGRenderer
from pinviz.visual_check import inspect_svg

pytestmark = pytest.mark.skipif(
    os.environ.get("PINVIZ_VISUAL_TESTS") != "1",
    reason="Run with PINVIZ_VISUAL_TESTS=1 uv run --group visual pytest tests/visual",
)
ROOT = Path(__file__).parents[2]


@pytest.fixture(scope="module")
def page():
    playwright = pytest.importorskip("playwright.sync_api")
    with playwright.sync_playwright() as driver:
        browser = driver.chromium.launch()
        yield browser.new_page()
        browser.close()


@pytest.mark.parametrize(
    "filename",
    [
        "illustrated_devices.yaml",
        "illustrated_breadboard.yaml",
        "illustrated_cables.yaml",
        "pi4_connectors.yaml",
        "birdbox.yaml",
        "bh1750.yaml",
        "pico_minimal.yaml",
        "multi_level_branching.yaml",
    ],
)
def test_diagram_has_no_clipping_or_collisions(page, tmp_path, filename):
    output = Path(os.environ.get("PINVIZ_VISUAL_OUTPUT", tmp_path))
    output.mkdir(parents=True, exist_ok=True)
    name = Path(filename).stem
    svg, png = output / f"{name}.svg", output / f"{name}.png"
    diagram = ConfigLoader().load_from_file(ROOT / "examples" / filename)
    SVGRenderer().render(diagram, svg)
    result = inspect_svg(page, svg, png)
    assert result["errors"] == []
    width, height = struct.unpack(">II", png.read_bytes()[16:24])
    assert abs(width / height - result["width"] / result["height"]) < 0.002


def test_draft_preview_is_not_clipped(page, tmp_path):
    package = DeviceLibrary.read(ROOT / "examples/device_packages/sensor_draft.json")
    svg = preview_package(package, tmp_path / "draft.svg")
    result = inspect_svg(page, svg, tmp_path / "draft.png")
    assert result["errors"] == []


def test_checker_rejects_clipping_and_label_overlap(page, tmp_path):
    svg = tmp_path / "broken.svg"
    svg.write_text(
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100">'
        '<rect x="20" y="80" width="50" height="50"/>'
        '<text x="10" y="20" data-pinviz-role="pin-label">SDA</text>'
        '<text x="10" y="20" data-pinviz-role="pin-label">SCL</text>'
        "</svg>"
    )
    result = inspect_svg(page, svg, tmp_path / "broken.png")
    assert {error["kind"] for error in result["errors"]} == {"outside-canvas", "overlapping-labels"}
