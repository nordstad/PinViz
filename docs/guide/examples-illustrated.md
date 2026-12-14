# Illustrated diagram examples

These screenshots come from diagrams rendered by PinViz. Follow the source
links for the examples, or expand the details to reproduce the images.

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

Source for all four wiring guides: [`wiring_guide_review_python.py`][wiring-python].

??? example "How the wiring-guide images were made"

    From the repository root, render the four SVGs with the Python example.
    It adds the connection keys and compact spacing shown above.

    ```bash
    uv run python examples/wiring_guide_review_python.py
    ```

    Open `out/wiring-guide-review/index.html` to view the diagrams together.
    To capture the same PNGs, install Chromium once and run:

    ```bash
    uv run --group visual playwright install chromium
    uv run --group visual python scripts/check_svg_visuals.py \
      out/wiring-guide-review/*.svg --output-dir out/wiring-guide-screenshots
    ```

    The screenshots and a browser layout report are saved to
    `out/wiring-guide-screenshots/`.

## Board cables and BirdBox

### Pi 4 workbench

USB, CSI, HDMI, and Ethernet cables share the diagram with a GPIO light sensor.

![Pi 4 workbench showing four cable types alongside GPIO wiring](../assets/board-connectors/01-pi4-board-connectors.png)

Source: [`pi4_connectors.yaml`][pi4-yaml].

### Pi 5 workbench

An InnoMaker USB camera, a CSI camera, a monitor, and a network switch connect
alongside the BH1750, IR LED ring, and DS18B20 GPIO devices.

![Pi 5 workbench showing four cable types and three GPIO devices](../assets/board-connectors/02-pi5-workbench.png)

Source: [`pi5_connectors.yaml`][pi5-yaml].

### BirdBox

The waterproof DS18B20 probe and DFR0055 terminal adapter are shown as one
assembly, alongside the InnoMaker USB camera.

![BirdBox with an illustrated waterproof probe and a USB camera](../assets/board-connectors/03-birdbox-probe-and-camera.png)

Source: [`birdbox.yaml`][birdbox-yaml].

### BirdBox weather variant

The weather variant adds an illustrated BME280 breakout on the I²C header.

![BirdBox weather variant with the BME280 above the DS18B20 probe](../assets/board-connectors/04-birdbox-weather-variant.png)

Source: [`birdbox_variants/weather.yaml`][weather-yaml].

??? example "How the workbench and BirdBox images were made"

    From the repository root, run `pinviz render` on any of these YAML
    examples. Open the resulting SVG in your browser.

    ```bash
    uv run pinviz render examples/pi4_connectors.yaml -o out/pi4-connectors.svg
    uv run pinviz render examples/pi5_connectors.yaml -o out/pi5-connectors.svg
    uv run pinviz render examples/birdbox.yaml -o out/birdbox.svg
    uv run pinviz render examples/birdbox_variants/weather.yaml -o out/birdbox-weather.svg
    ```

    BirdBox uses `appearance: illustrated` and the built-in
    `dfrobot_ds18b20_kit0021` package. Edit the YAML to try a different device.

    To save a PNG like the BirdBox image above, install Chromium once and run:

    ```bash
    uv run --group visual playwright install chromium
    uv run --group visual python scripts/check_svg_visuals.py out/birdbox.svg
    ```

    The PNG is saved as `out/visual-check/birdbox.png`.

## Add your own illustrated device

Follow the [step-by-step authoring walkthrough](../features/illustrated-devices.md#walkthrough-add-your-own-illustrated-device)
to turn a photo into a reusable package, verify its pins and artwork, save it
locally, and optionally contribute it to the shared library.

[wiring-python]: https://github.com/nordstad/PinViz/blob/main/examples/wiring_guide_review_python.py
[pi4-yaml]: https://github.com/nordstad/PinViz/blob/main/examples/pi4_connectors.yaml
[pi5-yaml]: https://github.com/nordstad/PinViz/blob/main/examples/pi5_connectors.yaml
[birdbox-yaml]: https://github.com/nordstad/PinViz/blob/main/examples/birdbox.yaml
[weather-yaml]: https://github.com/nordstad/PinViz/blob/main/examples/birdbox_variants/weather.yaml
