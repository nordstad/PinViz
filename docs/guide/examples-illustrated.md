# Illustrated devices and the new wiring-guide design

These full-image screenshots show subdued unused GPIO pins, thinner wires,
lighter generic-device labels and compact example layouts. The connection keys
are generated from the same electrical models as the wires.

The compact spacing and connection keys belong to these example scripts;
they are not new global renderer defaults.

## Light sensor

A BH1750 with power, ground and two I²C signals.

![Raspberry Pi 5 connected to a BH1750 with a readable connection key](../assets/illustrated-devices/01-light-sensor.png)

## Shared I²C bus

A BH1750 and BME280 sharing power and bus connections. Duplicate-pin warnings
are expected for this example's intentional shared connections.

![Two sensors sharing the Raspberry Pi I²C bus with eight connections listed](../assets/illustrated-devices/02-shared-i2c.png)

## Pico LED

A horizontal Pico header layout with a 220Ω series resistor.

![Pico connected to an LED through a series resistor](../assets/illustrated-devices/03-pico-led.png)

## Mixed device appearances

An illustrated TMC2209, a generic TMC2209 and a status LED with a 330Ω resistor.
Only driver signal connections are shown; this is not a complete motor circuit.

![Mixed illustrated and generic drivers with a status LED](../assets/illustrated-devices/04-mixed-devices.png)

## Reproduce the screenshots

From a source checkout:

```bash
uv sync --dev --group visual
uv run --group visual playwright install chromium
uv run python examples/wiring_guide_review_python.py
uv run --group visual python scripts/check_svg_visuals.py \
  out/wiring-guide-review/01-light-sensor.svg \
  out/wiring-guide-review/02-shared-i2c.svg \
  out/wiring-guide-review/03-pico-led.svg \
  out/wiring-guide-review/04-mixed-devices.svg \
  --output-dir docs/assets/illustrated-devices
```

The script also creates `out/wiring-guide-review/index.html` for a local
side-by-side review. The browser checker writes uncropped PNGs and a
`report.json` with geometry-check results. Review the images as well as the
report before updating screenshots.

## Add your own illustrated device

Follow the [step-by-step authoring walkthrough](../features/illustrated-devices.md#walkthrough-add-your-own-illustrated-device)
to turn a photo into a reusable package, verify its pins and artwork, save it
locally, and optionally contribute it to the shared library.
