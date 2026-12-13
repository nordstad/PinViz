"""Compact mixed-appearance design study with an explicit connection key."""

from pathlib import Path
from xml.etree import ElementTree as ET

from pinviz.config_loader import ConfigLoader
from pinviz.layout import LayoutConfig
from pinviz.model import Diagram
from pinviz.render_svg import SVGRenderer


def main() -> None:
    diagram = ConfigLoader().load_from_dict(
        {
            "title": "Two drivers · STEP connections",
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
    render_guide(
        diagram,
        Path("out/visual-check/clean-wiring-guide.svg"),
        note="Signal detail only — power and ground wiring not shown.",
    )


def render_guide(diagram: Diagram, output: Path, *, note: str = "") -> None:
    """Render a compact study with a connection key derived from its model."""
    output.parent.mkdir(parents=True, exist_ok=True)
    SVGRenderer(
        LayoutConfig(title_height=25, title_margin=15, device_area_left=370, min_canvas_height=0)
    ).render(diagram, output)

    # This study's connection key is outside the hardware and routing area.
    # Keep it derived from the same electrical model as the wires.
    namespace = "http://www.w3.org/2000/svg"
    ET.register_namespace("", namespace)
    tree = ET.parse(output)
    root = tree.getroot()
    _, _, width, height = map(float, root.attrib["viewBox"].split())
    extra_height = 50 + len(diagram.connections) * 19
    root.set("viewBox", f"0 0 {width} {height + extra_height}")
    root.set("height", str(height + extra_height))
    background = root.find(f"{{{namespace}}}rect")
    background.set("height", str(height + extra_height))

    def text(content: str, x: float, y: float, size: int, color: str) -> None:
        element = ET.SubElement(
            root,
            f"{{{namespace}}}text",
            {
                "x": str(x),
                "y": str(y),
                "font-size": str(size),
                "font-family": "Arial, sans-serif",
                "fill": color,
                "data-pinviz-role": "pin-label",
            },
        )
        element.text = content

    ET.SubElement(
        root,
        f"{{{namespace}}}line",
        {
            "x1": "40",
            "x2": str(width - 40),
            "y1": str(height - 8),
            "y2": str(height - 8),
            "stroke": "#D6DDD8",
        },
    )
    text("CONNECTION KEY", 40, height + 12, 9, "#526058")
    for index, connection in enumerate(diagram.connections):
        pin = diagram.board.get_pin_by_number(connection.board_pin)
        source = f"GPIO{pin.gpio_bcm}" if pin.gpio_bcm is not None else pin.name
        text(
            f"{source} · pin {pin.number}  →  "
            f"{connection.device_name} / {connection.device_pin_name}",
            40,
            height + 34 + index * 19,
            11,
            "#24352C",
        )
    if note:
        text(note, 40, height + extra_height - 13, 9, "#526058")
    tree.write(output, encoding="unicode")
    print(output)


if __name__ == "__main__":
    main()
