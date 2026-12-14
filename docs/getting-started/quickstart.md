# Quick start

Render a built-in wiring diagram, then make one from your own YAML file.

## Step 1: Try a built-in example

With [uv](https://docs.astral.sh/uv/) installed, run:

```bash
uv tool install pinviz
pinviz example bh1750 -o bh1750.svg
```

Open `bh1750.svg` in your browser. You'll see a Raspberry Pi 5 and a BH1750
light sensor connected by color-coded wires.

Use `pinviz list` to see the available examples, device templates, and boards.
For Homebrew, pip, and other install methods, see
[Installation](installation.md). If you installed with `uv add`, prefix
the commands below with `uv run`.

## Step 2: Create your own diagram

Save this as `light-sensor.yaml`:

```yaml
title: "BH1750 Light Sensor Wiring"
board: raspberry_pi_5
devices:
  - type: bh1750
    name: BH1750
connections:
  - {board_pin: 1, device: BH1750, device_pin: VCC}
  - {board_pin: 6, device: BH1750, device_pin: GND}
  - {board_pin: 5, device: BH1750, device_pin: SCL}
  - {board_pin: 3, device: BH1750, device_pin: SDA}
```

```bash
pinviz render light-sensor.yaml -o light-sensor.svg
```

Open `light-sensor.svg` in your browser. `board_pin` refers to the physical
header pin number. Each `device` value must match the name under `devices`.

## Next steps

- [Browse diagrams you can adapt](../guide/examples.md), including
  [illustrated devices](../features/illustrated-devices.md).
- [Customize wire colors and add inline components](../guide/yaml-config.md).
- [Render diagrams from Python](../guide/python-api.md).
- [Use PinViz from an AI assistant](../mcp-server/installation.md).
