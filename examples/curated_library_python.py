"""Render every curated module with a complete four-wire Raspberry Pi I2C example."""

from pathlib import Path

from pinviz.config_loader import ConfigLoader
from pinviz.device_library import DeviceLibrary, preview_package
from pinviz.render_svg import SVGRenderer


def main() -> None:
    library = DeviceLibrary()
    output = Path("out/curated-library")
    output.mkdir(parents=True, exist_ok=True)
    for path in sorted(library.builtin_root.glob("*.json")):
        if not path.stem.startswith(("adafruit_", "sparkfun_")):
            continue
        package = library.read(path)
        preview_package(package, output / f"{package.id}-preview.svg")
        pins = {pin.name: pin.role for pin in package.pins}
        supply = "VIN" if "VIN" in pins else "3V3"
        sda = next(name for name, role in pins.items() if role.value == "I2C_SDA")
        scl = next(name for name, role in pins.items() if role.value == "I2C_SCL")
        diagram = ConfigLoader().load_from_dict(
            {
                "title": f"{package.name} · I2C",
                "board": "raspberry_pi_5",
                "appearance": "illustrated",
                "devices": [{"package": package.id}],
                "connections": [
                    {"board_pin": number, "device": package.name, "device_pin": pin}
                    for number, pin in ((1, supply), (6, "GND"), (3, sda), (5, scl))
                ],
            }
        )
        SVGRenderer().render(diagram, output / f"{package.id}.svg")
        print(output / f"{package.id}.svg")


if __name__ == "__main__":
    main()
