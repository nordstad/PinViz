# PinViz

<p align="center">
  <img src="assets/logo_512.png" alt="PinViz Logo" width="120">
</p>

<p align="center">
  <a href="https://github.com/nordstad/PinViz/actions/workflows/ci.yml"><img src="https://github.com/nordstad/PinViz/actions/workflows/ci.yml/badge.svg" alt="CI"></a>
  <a href="https://nordstad.github.io/PinViz/"><img src="https://img.shields.io/badge/docs-mkdocs-blue" alt="Documentation"></a>
  <a href="https://opensource.org/licenses/MIT"><img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="License: MIT"></a>
  <a href="https://www.python.org/downloads/"><img src="https://img.shields.io/badge/python-3.12+-blue.svg" alt="Python 3.12+"></a>
  <a href="https://pypi.org/project/pinviz/"><img src="https://img.shields.io/pypi/v/pinviz.svg" alt="PyPI version"></a>
  <a href="https://pepy.tech/projects/pinviz"><img src="https://static.pepy.tech/personalized-badge/pinviz?period=total&units=international_system&left_color=black&right_color=green&left_text=downloads" alt="PyPI Downloads"></a>
</p>

PinViz renders SVG wiring diagrams for Raspberry Pi and ESP32/ESP8266
projects from YAML, JSON, or Python.

## Start here

- **[Render your first diagram](getting-started/quickstart.md)** — install
  PinViz and open a finished SVG in your browser.
- **[Use illustrated devices](features/illustrated-devices.md)** — render a
  detailed device or make a reusable illustration from a photo.
- **[Connect an AI assistant](mcp-server/installation.md)** — use PinViz from
  Claude Code, Codex, OpenCode, or another MCP client.

## See it in action

<p align="center">
  <img src="https://raw.githubusercontent.com/nordstad/PinViz/main/scripts/demos/output/quick_demo.gif" alt="PinViz Quick Demo" width="800">
</p>

## Features

- **Declarative Configuration**: Define diagrams using YAML or JSON
- **Programmatic API**: Create diagrams with Python code
- **Automatic Wire Routing**: Smart wire routing with configurable styles (orthogonal, curved, mixed)
- **Inline Components**: Add resistors, capacitors, and diodes directly on wires
- **Color-Coded Wires**: Automatic color assignment based on pin function (I2C, SPI, power, ground, etc.)
- **Built-in Templates**: Pre-configured boards (Raspberry Pi 4, 5, Pico, ESP32, ESP8266) and common devices (BH1750, IR LED rings, etc.)
- **Board Cables**: USB, CSI, HDMI, and Ethernet alongside GPIO wiring on
  Pi 4 and Pi 5 schematics
- **Hardware Validation**: Catch wiring mistakes before building (pin conflicts, voltage mismatches, I2C address collisions)
- **MCP Server**: Generate diagrams and manage device packages from
  compatible AI assistants
- **Structured Logging**: Professional logging with contextual information using structlog
- **SVG Output**: Scalable, high-quality vector graphics

## Example diagrams

Browse complete, runnable configurations by board, layout, and capability in the
[diagram gallery](guide/examples.md).

<div class="grid cards" markdown>

-   [![BH1750 light sensor wiring diagram](https://raw.githubusercontent.com/nordstad/PinViz/main/images/bh1750.svg){ loading=lazy }](guide/examples-raspberry-pi.md#bh1750-light-sensor)

    ### [I²C light sensor](guide/examples-raspberry-pi.md#bh1750-light-sensor)

    Raspberry Pi 5 · BH1750 · I²C wiring

-   [![ESP32 weather station wiring diagram](https://raw.githubusercontent.com/nordstad/PinViz/main/images/esp32_weather_station.svg){ loading=lazy }](guide/examples-esp.md#esp32-weather-station)

    ### [ESP32 weather station](guide/examples-esp.md#esp32-weather-station)

    ESP32 DevKit V1 · BME280 · OLED · shared I²C

-   [![TMC2209 breadboard layout](assets/breadboard/stepstick.svg){ loading=lazy }](features/breadboard-layout.md)

    ### [Breadboard layout](features/breadboard-layout.md)

    Raspberry Pi 4 or 5 · TMC2209 · experimental

</div>

**[Browse all diagram examples →](guide/examples.md)**

## Reference

- [CLI reference](guide/cli.md) and [YAML configuration](guide/yaml-config.md)
- [Python guide](guide/python-api.md) and [API reference](api/index.md)
- [Validation guide](validation.md) and [release notes](changelog.md)

## License

MIT License - See [LICENSE](https://github.com/nordstad/PinViz/blob/main/LICENSE) for details.

## Contributing

Contributions are welcome! See our [Contributing Guide](development/contributing.md) for details.
