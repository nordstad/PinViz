"""Generate four wiring-guide studies and a local comparison page.

Run from the repository root:
    uv run python examples/wiring_guide_review_python.py
"""

from html import escape
from pathlib import Path

from clean_wiring_guide_python import render_guide

from pinviz.config_loader import ConfigLoader

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = Path("out/wiring-guide-review")


def main() -> None:
    loader = ConfigLoader()
    sensor = loader.load_from_file(ROOT / "examples/bh1750.yaml")
    sensor.title = "Light sensor · four connections"

    bus = loader.load_from_dict(
        {
            "title": "Shared I²C · light and climate",
            "board": "raspberry_pi_5",
            "devices": [
                {"type": "bh1750", "name": "Light sensor"},
                {"type": "bme280", "name": "Climate sensor"},
            ],
            "connections": [
                {"board_pin": board_pin, "device": name, "device_pin": pin}
                for name in ("Light sensor", "Climate sensor")
                for board_pin, pin in ((1, "VCC"), (6, "GND"), (5, "SCL"), (3, "SDA"))
            ],
        }
    )
    pico = loader.load_from_file(ROOT / "examples/pico_minimal.yaml")
    pico.title = "Pico · LED with current limiting"
    pico.show_title = True
    pico.show_board_name = True

    mixed = loader.load_from_file(ROOT / "examples/illustrated_devices.yaml")
    mixed.title = "Mixed devices · drivers and status"
    cases = [
        ("01-light-sensor", sensor, "Simple sensor: power, ground and two signal lines.", ""),
        ("02-shared-i2c", bus, "Two sensors sharing power and an I²C bus.", ""),
        (
            "03-pico-led",
            pico,
            "A horizontal board and an inline resistor.",
            "LED series resistor: 220Ω.",
        ),
        (
            "04-mixed-devices",
            mixed,
            "Illustrated and generic drivers with a status LED.",
            "Driver signal detail only; LED series resistor: 330Ω.",
        ),
    ]
    cards = []
    for slug, diagram, description, note in cases:
        render_guide(diagram, OUTPUT / f"{slug}.svg", note=note)
        cards.append(
            f"<section><h2>{escape(diagram.title)}</h2><p>{escape(description)}</p>"
            f'<a href="{slug}.svg"><img src="{slug}.svg" '
            f'alt="{escape(diagram.title)}"></a></section>'
        )
    (OUTPUT / "index.html").write_text(
        '<!doctype html><html lang="en"><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        "<title>Wiring guide design review</title>"
        "<style>body{margin:40px auto;padding:0 24px;max-width:1400px;"
        "font:16px system-ui;color:#24352c;background:#f4f6f3}"
        "main{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,520px),1fr));"
        "gap:32px}section{padding:24px;background:white}h2{font-size:20px}"
        "p{color:#526058}img{width:100%;height:auto}a{color:inherit}</style>"
        "<h1>Wiring guide design review</h1>"
        "<p>Four compositions in the same style. Click a diagram for the full SVG.</p>"
        "<main>" + "".join(cards) + "</main></html>"
    )
    print(OUTPUT / "index.html")


if __name__ == "__main__":
    main()
