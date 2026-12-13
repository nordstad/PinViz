"""Composition regressions: wiring to lower GPIO pins must not drag devices down."""

import pytest

from pinviz import boards
from pinviz.config_loader import ConfigLoader
from pinviz.layout import LayoutConfig
from pinviz.model import Device, Diagram
from pinviz.render_svg import SVGRenderer


def test_mixed_device_stack_is_balanced_beside_board(tmp_path):
    diagram = ConfigLoader().load_from_dict(
        {
            "title": "OpenCode MCP • mixed device appearances",
            "board": "raspberry_pi_5",
            "appearance": "illustrated",
            "devices": [
                {"package": "tmc2209_btt", "name": "Illustrated driver"},
                {"package": "tmc2209_btt", "name": "Generic driver", "appearance": "generic"},
            ],
            "connections": [
                {"board_pin": 36, "device": "Illustrated driver", "device_pin": "STEP"},
                {"board_pin": 37, "device": "Generic driver", "device_pin": "STEP"},
            ],
        }
    )
    SVGRenderer().render(diagram, tmp_path / "mixed.svg")
    top = min(d.position.y for d in diagram.devices)
    bottom = max(d.position.y + d.height for d in diagram.devices)
    device_center = (top + bottom) / 2
    board_center = (
        LayoutConfig().get_board_margin_top(diagram.show_title) + diagram.board.height / 2
    )
    assert abs(device_center - board_center) <= 20, (
        f"Device stack center {device_center:.1f} is detached from board center "
        f"{board_center:.1f}; lower GPIO pins must not dictate the whole stack's position"
    )


@pytest.mark.parametrize("count", [1, 2, 5, 12])
def test_tall_stacks_keep_spacing_and_fit_canvas(tmp_path, count):
    diagram = Diagram(
        board=boards.raspberry_pi_5(),
        devices=[Device(name=f"Module {i}", pins=[], width=140, height=160) for i in range(count)],
        connections=[],
        title="Tall devices",
    )
    renderer = SVGRenderer()
    result = renderer.layout_engine.layout_diagram(diagram)
    ordered = sorted(diagram.devices, key=lambda d: d.position.y)
    for first, second in zip(ordered, ordered[1:], strict=False):
        assert second.position.y - (first.position.y + first.height) >= 20
    assert ordered[-1].position.y + ordered[-1].height < result.canvas_height
    assert ordered[0].position.y >= result.board_margin_top
    assert (
        renderer.layout_engine.validate_layout(diagram, result.canvas_width, result.canvas_height)
        == []
    )


def test_oversized_canvas_is_rejected_instead_of_cropped(tmp_path):
    diagram = Diagram(
        title="Oversized diagram",
        board=boards.raspberry_pi_5(),
        devices=[Device(name="Tall module", pins=[], height=4000)],
        connections=[],
    )
    with pytest.raises(ValueError, match="refusing to crop"):
        SVGRenderer().render(diagram, tmp_path / "cropped.svg")
    assert not (tmp_path / "cropped.svg").exists()
