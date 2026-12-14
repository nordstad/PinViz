import xml.etree.ElementTree as ET
from itertools import pairwise
from pathlib import Path

import pytest

from pinviz import CableConnection, SVGRenderer, load_diagram
from pinviz.config_loader import ConfigLoader
from pinviz.layout import LayoutConfig, LayoutEngine
from pinviz.model import ConnectorEdge

EXAMPLES = Path(__file__).resolve().parents[1] / "examples"


@pytest.mark.parametrize(("board", "camera_port"), [("pi4", "csi"), ("pi5", "cam_disp0")])
def test_mixed_diagram_uses_board_edges_and_preserves_gpio_routing(tmp_path, board, camera_port):
    diagram = load_diagram(EXAMPLES / f"{board}_connectors.yaml")
    mixed = LayoutEngine().layout_diagram(diagram)

    output = tmp_path / "workbench.svg"
    SVGRenderer().render(diagram, output)
    svg = ET.parse(output)
    assert {
        group.attrib["data-board-port"]
        for group in svg.findall(".//{*}g[@data-pinviz-role='cable']")
    } == {"hdmi0", camera_port, "ethernet", "usb3_1"}

    config = LayoutConfig()
    cable_bottom = max(cable.card.y + cable.height for cable in mixed.routed_cables)
    table_top = cable_bottom + config.specs_table_top_margin
    table = next(rect for rect in svg.findall("./{*}rect") if float(rect.attrib["y"]) == table_top)
    assert float(table.attrib["x"]) == config.board_margin_left
    assert float(table.attrib["x"]) + float(table.attrib["width"]) == pytest.approx(
        mixed.canvas_width - config.canvas_padding
    )

    diagram.cables = []
    gpio_only = LayoutEngine().layout_diagram(diagram)
    shift = mixed.board_position.x - gpio_only.board_position.x
    assert shift > 0
    for mixed_wire, gpio_wire in zip(mixed.routed_wires, gpio_only.routed_wires, strict=True):
        assert mixed_wire.connection == gpio_wire.connection
        assert mixed_wire.color == gpio_wire.color
        for actual, original in zip(mixed_wire.path_points, gpio_wire.path_points, strict=True):
            assert actual.x == pytest.approx(original.x + shift)
            assert actual.y == pytest.approx(original.y)

    for cable in mixed.routed_cables:
        anchor_x = cable.port.housing_center_x or cable.port.position.x
        assert cable.start.x == mixed.board_position.x + anchor_x
        assert cable.start.y == mixed.board_position.y + cable.port.position.y
        if cable.port.edge == ConnectorEdge.LEFT:
            assert cable.end.x < mixed.board_position.x
        else:
            assert cable.card.y > mixed.board_position.y + diagram.board.height
        assert cable.card.x + cable.width < mixed.canvas_width
        assert cable.card.y + cable.height < mixed.canvas_height


@pytest.mark.parametrize(("board", "left_count"), [("rpi4", 3), ("rpi5", 4)])
def test_all_sockets_can_be_used_at_once(board, left_count):
    diagram = ConfigLoader().load_from_dict({"board": board})
    diagram.cables = [
        CableConnection(port, f"Peripheral {port}") for port in diagram.board.connectors
    ]
    layout = LayoutEngine().layout_diagram(diagram)

    left = [cable for cable in layout.routed_cables if cable.port.edge == ConnectorEdge.LEFT]
    bottom = [cable for cable in layout.routed_cables if cable.port.edge == ConnectorEdge.BOTTOM]
    assert len(left) == left_count
    assert len(bottom) == 5
    for cable in bottom:
        assert cable.start.x == layout.board_position.x + cable.port.position.x
    for first, second in pairwise(left):
        assert first.card.y + first.height < second.card.y
    for first, second in pairwise(bottom):
        assert first.start.x < second.start.x
        assert first.card.x + first.width < second.card.x


@pytest.mark.parametrize(
    ("board", "layout", "ports", "error"),
    [
        ("rpi5", "schematic", ["bad_port"], "Unknown board port 'bad_port'"),
        ("pico", "schematic", ["usb3_1"], "Available ports: none"),
        ("rpi5", "schematic", ["hdmi0", "hdmi0"], "already has a cable"),
        ("rpi5", "breadboard", ["hdmi0"], "only supported in schematic"),
    ],
)
def test_invalid_cable_endpoints_are_rejected(board, layout, ports, error):
    config = {
        "board": board,
        "layout": layout,
        "cables": [{"board_port": port, "device": "Peripheral"} for port in ports],
    }
    with pytest.raises(ValueError, match=error):
        ConfigLoader().load_from_dict(config)
